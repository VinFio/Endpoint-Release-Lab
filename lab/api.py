"""Loopback FastAPI service for the Endpoint Release Readiness Laboratory (Phase 1).

Provides:
- Run creation and strict run-scoped persistence in SQLite
- Registration, deployment, heartbeat, inventory, policy sync, rollback, status endpoints
- Read-only showcase endpoints serving precomputed offline bundles and allowlisted artifacts
- Explicit loopback-only binding when launched via uvicorn (127.0.0.1)
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from lab.clock import utc_now_iso
from lab.db import LabDB
from lab.faults import resolve_fault_profile
from lab.models import (
    AgentState,
    CreateRunRequest,
    DeployRequest,
    HeartbeatRequest,
    InventoryRequest,
    PolicySyncRequest,
    RegisterRequest,
    RollbackRequest,
)
from lab.state_machine import evaluate_endpoint_health


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ALLOWED_ARTIFACTS = {
    "manifest.json",
    "approved_plan.json",
    "inputs.json",
    "events.jsonl",
    "results.json",
    "junit.xml",
    "ui_tc032_evidence.json",
    "defects.json",
    "rcas.json",
    "assessment.json",
    "assessment_before_review.json",
    "assessment_after_review.json",
    "summary.md",
    "checksums.sha256",
}


def _new_request_id() -> str:
    return f"req-{uuid.uuid4().hex[:12]}"


def create_app(
    *,
    db_path: Path | None = None,
    runs_dir: Path | None = None,
    showcase_dir: Path | None = None,
) -> FastAPI:
    resolved_runs = Path(runs_dir) if runs_dir else (PROJECT_ROOT / "runs")
    resolved_showcase = Path(showcase_dir) if showcase_dir else (PROJECT_ROOT / "showcase")
    resolved_db = Path(db_path) if db_path else (resolved_runs / "lab_live.sqlite")
    db = LabDB(resolved_db)

    app = FastAPI(
        title="Endpoint Release Readiness Laboratory API",
        version="1.0.0",
        description="Local loopback simulator API for fictional endpoint-management release QA.",
    )
    app.state.db = db
    app.state.runs_dir = resolved_runs
    app.state.showcase_dir = resolved_showcase

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        req_id = _new_request_id()
        return JSONResponse(
            status_code=422,
            content={
                "error_code": "INVALID_PAYLOAD",
                "message": "Request validation failed; no database rows were written.",
                "request_id": req_id,
                "details": {"errors": exc.errors()},
            },
        )

    @app.exception_handler(HTTPException)
    async def http_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
        req_id = _new_request_id()
        detail = exc.detail if isinstance(exc.detail, dict) else {"message": str(exc.detail)}
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error_code": detail.get("error_code", "HTTP_ERROR"),
                "message": detail.get("message", str(exc.detail)),
                "request_id": req_id,
                "details": detail.get("details", {}),
            },
        )

    def _require_run(run_id: str) -> dict[str, Any]:
        run = db.get_run(run_id)
        if not run:
            raise HTTPException(
                status_code=404,
                detail={"error_code": "RUN_NOT_FOUND", "message": f"Run '{run_id}' does not exist"},
            )
        return run

    def _require_device(run_id: str, device_id: str) -> dict[str, Any]:
        dev = db.get_endpoint(run_id, device_id)
        if not dev:
            raise HTTPException(
                status_code=404,
                detail={"error_code": "DEVICE_NOT_FOUND", "message": f"Device '{device_id}' not found in run '{run_id}'"},
            )
        return dev

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "mode": "local_loopback_simulator",
            "binding": "127.0.0.1",
            "db_path": str(db.db_path.name),
            "timestamp_utc": utc_now_iso(),
        }

    @app.post("/api/runs", status_code=201)
    def create_run(payload: CreateRunRequest) -> dict[str, Any]:
        profile = resolve_fault_profile(payload.build, payload.fault_profile)
        run_id = payload.run_id or f"run-{uuid.uuid4().hex[:10]}"
        if db.get_run(run_id):
            raise HTTPException(
                status_code=409,
                detail={"error_code": "RUN_EXISTS", "message": f"Run '{run_id}' already exists"},
            )
        created = db.create_run(run_id, payload.build, payload.seed, profile.name, payload.notes)
        created["fault_flags"] = profile.to_dict()
        created["request_id"] = _new_request_id()
        return created

    @app.get("/api/runs")
    def list_runs() -> dict[str, Any]:
        return {"runs": db.list_runs(), "count": len(db.list_runs())}

    @app.post("/api/runs/{run_id}/register")
    def register_endpoint(run_id: str, payload: RegisterRequest) -> JSONResponse:
        run = _require_run(run_id)
        profile = resolve_fault_profile(run["build"], run["fault_profile"])
        req_id = _new_request_id()
        corr_id = payload.correlation_id or f"corr-reg-{uuid.uuid4().hex[:8]}"
        now = utc_now_iso()

        with db._connect() as conn:
            existing = conn.execute(
                "SELECT * FROM endpoints WHERE run_id = ? AND stable_device_key = ? ORDER BY created_at_utc ASC",
                (run_id, payload.stable_device_key),
            ).fetchall()

            duplicate_created = 0
            if existing and not profile.bug_002_duplicate_id_on_retry:
                # Normal idempotent behavior: return the single logical endpoint
                device_id = existing[0]["device_id"]
                status_code = 200
                reused = True
            else:
                # New registration OR simulated BUG-002 defect assigning a second logical identity on retry
                if existing and profile.bug_002_duplicate_id_on_retry:
                    duplicate_created = 1
                device_id = f"dev-{uuid.uuid4().hex[:12]}"
                conn.execute(
                    """
                    INSERT INTO endpoints (
                        device_id, run_id, stable_device_key, hostname, env_id, os_family, network_mode,
                        desired_version, reported_version, desired_policy_revision, reported_policy_revision,
                        inventory_revision, inventory_updated_sim_s, proxy_configured,
                        agent_state, health_state, created_at_utc, updated_at_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        device_id,
                        run_id,
                        payload.stable_device_key,
                        payload.hostname,
                        payload.env_id,
                        payload.os_family,
                        payload.network_mode,
                        payload.agent_version,
                        payload.agent_version,
                        payload.policy_revision,
                        payload.policy_revision,
                        payload.inventory_revision,
                        payload.sim_elapsed_seconds,
                        1 if payload.proxy_configured else 0,
                        AgentState.REGISTERED.value,
                        AgentState.REGISTERED.value,
                        now,
                        now,
                    ),
                )
                status_code = 201
                reused = False

            delivered = 0 if payload.simulate_lost_response else 1
            conn.execute(
                """
                INSERT INTO registration_attempts (
                    run_id, stable_device_key, assigned_device_id, idempotency_key,
                    response_delivered, duplicate_created, request_id, correlation_id,
                    sim_elapsed_seconds, recorded_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    payload.stable_device_key,
                    device_id,
                    payload.idempotency_key,
                    delivered,
                    duplicate_created,
                    req_id,
                    corr_id,
                    payload.sim_elapsed_seconds,
                    now,
                ),
            )
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component="registration_service",
                event_name="endpoint_registration_attempt",
                sim_elapsed_seconds=payload.sim_elapsed_seconds,
                details={
                    "stable_device_key": payload.stable_device_key,
                    "assigned_device_id": device_id,
                    "reused_existing": reused,
                    "duplicate_created": bool(duplicate_created),
                    "response_delivered": bool(delivered),
                    "request_id": req_id,
                },
            )

        if payload.simulate_lost_response:
            # Record persisted before simulating network response drop
            return JSONResponse(
                status_code=504,
                content={
                    "error_code": "SIMULATED_LOST_RESPONSE",
                    "message": "Server persisted registration state but HTTP response was lost in transit.",
                    "request_id": req_id,
                    "details": {"correlation_id": corr_id, "retry_expected": True},
                },
            )

        return JSONResponse(
            status_code=status_code,
            content={
                "request_id": req_id,
                "correlation_id": corr_id,
                "run_id": run_id,
                "device_id": device_id,
                "stable_device_key": payload.stable_device_key,
                "reused_existing": reused,
                "agent_state": AgentState.REGISTERED.value,
            },
        )

    @app.post("/api/runs/{run_id}/deploy")
    def deploy_build(run_id: str, payload: DeployRequest) -> JSONResponse:
        _require_run(run_id)
        dev = _require_device(run_id, payload.device_id)
        req_id = _new_request_id()
        corr_id = payload.correlation_id or f"corr-dep-{uuid.uuid4().hex[:8]}"
        now = utc_now_iso()

        with db._connect() as conn:
            # Idempotent repeated deployment check
            prior = conn.execute(
                "SELECT * FROM deployments WHERE run_id = ? AND idempotency_key = ?",
                (run_id, payload.idempotency_key),
            ).fetchone()
            if prior:
                db.log_event(
                    conn,
                    run_id=run_id,
                    correlation_id=corr_id,
                    component="deployment_service",
                    event_name="deployment_deduplicated",
                    sim_elapsed_seconds=payload.sim_elapsed_seconds,
                    details={"device_id": payload.device_id, "deployment_id": prior["deployment_id"]},
                )
                return JSONResponse(
                    status_code=200,
                    content={
                        "request_id": req_id,
                        "deployment_id": prior["deployment_id"],
                        "status": prior["status"],
                        "deduplicated": True,
                        "target_version": prior["target_version"],
                    },
                )

            # Pre-flight validation: invalid package hash or insufficient disk
            if not payload.package_hash.startswith("sha256:synthetic-valid"):
                dep_id = f"dep-{uuid.uuid4().hex[:10]}"
                conn.execute(
                    """
                    INSERT INTO deployments (
                        deployment_id, run_id, device_id, idempotency_key, target_version, package_hash,
                        free_disk_mb, installer_exit_code, status, reason, sim_elapsed_seconds, recorded_at_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        dep_id, run_id, payload.device_id, payload.idempotency_key, payload.target_version,
                        payload.package_hash, payload.free_disk_mb, 1603, "rejected", "invalid_package_signature",
                        payload.sim_elapsed_seconds, now,
                    ),
                )
                db.log_event(
                    conn,
                    run_id=run_id,
                    correlation_id=corr_id,
                    component="deployment_service",
                    event_name="package_rejected_invalid_signature",
                    sim_elapsed_seconds=payload.sim_elapsed_seconds,
                    details={"device_id": payload.device_id, "deployment_id": dep_id, "reason": "invalid_package_signature"},
                )
                return JSONResponse(
                    status_code=400,
                    content={
                        "error_code": "INVALID_PACKAGE_SIGNATURE",
                        "message": "Synthetic package hash failed validation; endpoint remains on prior version.",
                        "request_id": req_id,
                        "details": {"deployment_id": dep_id, "retained_version": dev["reported_version"]},
                    },
                )

            if payload.free_disk_mb < 500:
                dep_id = f"dep-{uuid.uuid4().hex[:10]}"
                conn.execute(
                    """
                    INSERT INTO deployments (
                        deployment_id, run_id, device_id, idempotency_key, target_version, package_hash,
                        free_disk_mb, installer_exit_code, status, reason, sim_elapsed_seconds, recorded_at_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        dep_id, run_id, payload.device_id, payload.idempotency_key, payload.target_version,
                        payload.package_hash, payload.free_disk_mb, 112, "aborted", "insufficient_disk_space",
                        payload.sim_elapsed_seconds, now,
                    ),
                )
                db.log_event(
                    conn,
                    run_id=run_id,
                    correlation_id=corr_id,
                    component="deployment_service",
                    event_name="deployment_aborted_disk_shortage",
                    sim_elapsed_seconds=payload.sim_elapsed_seconds,
                    details={"device_id": payload.device_id, "free_disk_mb": payload.free_disk_mb},
                )
                return JSONResponse(
                    status_code=409,
                    content={
                        "error_code": "INSUFFICIENT_DISK_SPACE",
                        "message": "Free disk below 500 MB threshold; upgrade safely aborted.",
                        "request_id": req_id,
                        "details": {"deployment_id": dep_id, "retained_version": dev["reported_version"]},
                    },
                )

            dep_id = f"dep-{uuid.uuid4().hex[:10]}"
            new_state = AgentState.AWAITING_REBOOT.value if payload.pending_reboot else AgentState.UPDATING.value
            conn.execute(
                """
                INSERT INTO deployments (
                    deployment_id, run_id, device_id, idempotency_key, target_version, package_hash,
                    free_disk_mb, installer_exit_code, status, reason, sim_elapsed_seconds, recorded_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dep_id, run_id, payload.device_id, payload.idempotency_key, payload.target_version,
                    payload.package_hash, payload.free_disk_mb, 0, "installed_pending_verification",
                    "pending_reboot" if payload.pending_reboot else "", payload.sim_elapsed_seconds, now,
                ),
            )
            conn.execute(
                """
                UPDATE endpoints
                SET desired_version = ?, desired_policy_revision = ?, agent_state = ?, updated_at_utc = ?
                WHERE run_id = ? AND device_id = ?
                """,
                (payload.target_version, payload.desired_policy_revision, new_state, now, run_id, payload.device_id),
            )
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component="deployment_service",
                event_name="deployment_accepted",
                sim_elapsed_seconds=payload.sim_elapsed_seconds,
                details={
                    "device_id": payload.device_id,
                    "deployment_id": dep_id,
                    "target_version": payload.target_version,
                    "pending_reboot": payload.pending_reboot,
                },
            )

        return JSONResponse(
            status_code=202,
            content={
                "request_id": req_id,
                "correlation_id": corr_id,
                "deployment_id": dep_id,
                "deduplicated": False,
                "status": "installed_pending_verification",
                "agent_state": new_state,
                "note": "Installer step alone does not establish endpoint health; awaiting verified heartbeat.",
            },
        )

    @app.post("/api/runs/{run_id}/heartbeat")
    def receive_heartbeat(run_id: str, payload: HeartbeatRequest) -> JSONResponse:
        _require_run(run_id)
        dev = _require_device(run_id, payload.device_id)
        req_id = _new_request_id()
        corr_id = payload.correlation_id or f"corr-hb-{uuid.uuid4().hex[:8]}"
        now = utc_now_iso()

        computed_state, reasons = evaluate_endpoint_health(
            installer_exit_code=payload.installer_exit_code,
            desired_version=dev["desired_version"],
            reported_version=payload.reported_version,
            expected_identity=dev["stable_device_key"],
            reported_identity=payload.identity_echo if payload.identity_echo is not None else dev["stable_device_key"],
            proxy_auth_status=payload.proxy_auth_status,
            checkin_elapsed_seconds=payload.elapsed_since_restart_seconds,
            deadline_seconds=120.0,
            collector_active=payload.collector_active,
        )
        accepted = 1 if (payload.proxy_auth_status == 200 and payload.collector_active) else 0

        with db._connect() as conn:
            conn.execute(
                """
                INSERT INTO heartbeats (
                    run_id, device_id, reported_version, reported_policy_revision,
                    installer_exit_code, proxy_auth_status, collector_active,
                    elapsed_since_restart_seconds, sim_elapsed_seconds, accepted,
                    computed_health, reasons_json, request_id, correlation_id, recorded_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id, payload.device_id, payload.reported_version, payload.reported_policy_revision,
                    payload.installer_exit_code, payload.proxy_auth_status, 1 if payload.collector_active else 0,
                    payload.elapsed_since_restart_seconds, payload.sim_elapsed_seconds, accepted,
                    computed_state.value, json.dumps(reasons), req_id, corr_id, now,
                ),
            )
            if payload.collector_active and payload.proxy_auth_status == 200:
                conn.execute(
                    """
                    UPDATE endpoints
                    SET reported_version = ?, reported_policy_revision = ?,
                        agent_state = ?, health_state = ?,
                        last_heartbeat_sim_s = ?, last_checkin_elapsed_s = ?, updated_at_utc = ?
                    WHERE run_id = ? AND device_id = ?
                    """,
                    (
                        payload.reported_version, payload.reported_policy_revision,
                        computed_state.value, computed_state.value,
                        payload.sim_elapsed_seconds, payload.elapsed_since_restart_seconds, now,
                        run_id, payload.device_id,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE endpoints
                    SET agent_state = ?, health_state = ?, updated_at_utc = ?
                    WHERE run_id = ? AND device_id = ?
                    """,
                    (computed_state.value, computed_state.value, now, run_id, payload.device_id),
                )
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component="checkin_service",
                event_name="heartbeat_received" if accepted else "heartbeat_rejected_or_gap",
                sim_elapsed_seconds=payload.sim_elapsed_seconds,
                details={
                    "device_id": payload.device_id,
                    "proxy_auth_status": payload.proxy_auth_status,
                    "collector_active": payload.collector_active,
                    "elapsed_since_restart_seconds": payload.elapsed_since_restart_seconds,
                    "computed_health": computed_state.value,
                    "reasons": reasons,
                },
            )

        http_status = 407 if payload.proxy_auth_status == 407 else 200
        return JSONResponse(
            status_code=http_status,
            content={
                "request_id": req_id,
                "correlation_id": corr_id,
                "accepted": bool(accepted),
                "computed_health": computed_state.value,
                "reasons": reasons,
                "elapsed_since_restart_seconds": payload.elapsed_since_restart_seconds,
            },
        )

    @app.post("/api/runs/{run_id}/inventory")
    def record_inventory(run_id: str, payload: InventoryRequest) -> dict[str, Any]:
        _require_run(run_id)
        _require_device(run_id, payload.device_id)
        req_id = _new_request_id()
        corr_id = payload.correlation_id or f"corr-inv-{uuid.uuid4().hex[:8]}"
        within = 1 if payload.lag_seconds <= 900.0 else 0
        now = utc_now_iso()

        with db._connect() as conn:
            conn.execute(
                """
                INSERT INTO inventory_snapshots (
                    run_id, device_id, inventory_revision, reported_version,
                    lag_seconds, within_objective, sim_elapsed_seconds, recorded_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id, payload.device_id, payload.inventory_revision, payload.reported_version,
                    payload.lag_seconds, within, payload.sim_elapsed_seconds, now,
                ),
            )
            conn.execute(
                "UPDATE endpoints SET inventory_revision = ?, inventory_updated_sim_s = ?, updated_at_utc = ? WHERE run_id = ? AND device_id = ?",
                (payload.inventory_revision, payload.sim_elapsed_seconds, now, run_id, payload.device_id),
            )
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component="inventory_service",
                event_name="inventory_snapshot_recorded",
                sim_elapsed_seconds=payload.sim_elapsed_seconds,
                details={
                    "device_id": payload.device_id,
                    "inventory_revision": payload.inventory_revision,
                    "lag_seconds": payload.lag_seconds,
                    "within_900s_objective": bool(within),
                },
            )
        return {
            "request_id": req_id,
            "inventory_revision": payload.inventory_revision,
            "lag_seconds": payload.lag_seconds,
            "within_objective": bool(within),
        }

    @app.get("/api/runs/{run_id}/inventory/{device_id}")
    def get_inventory(run_id: str, device_id: str) -> dict[str, Any]:
        _require_run(run_id)
        _require_device(run_id, device_id)
        return {"snapshots": db.get_inventory_snapshots(run_id, device_id)}

    @app.post("/api/runs/{run_id}/policy")
    def record_policy_sync(run_id: str, payload: PolicySyncRequest) -> dict[str, Any]:
        _require_run(run_id)
        _require_device(run_id, payload.device_id)
        req_id = _new_request_id()
        corr_id = payload.correlation_id or f"corr-pol-{uuid.uuid4().hex[:8]}"
        drift = 1 if payload.reported_policy_revision != payload.desired_policy_revision else 0
        now = utc_now_iso()

        with db._connect() as conn:
            conn.execute(
                """
                INSERT INTO policy_snapshots (
                    run_id, device_id, desired_policy_revision, reported_policy_revision,
                    drift_detected, sim_elapsed_seconds, recorded_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id, payload.device_id, payload.desired_policy_revision,
                    payload.reported_policy_revision, drift, payload.sim_elapsed_seconds, now,
                ),
            )
            conn.execute(
                "UPDATE endpoints SET desired_policy_revision = ?, reported_policy_revision = ?, updated_at_utc = ? WHERE run_id = ? AND device_id = ?",
                (payload.desired_policy_revision, payload.reported_policy_revision, now, run_id, payload.device_id),
            )
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component="policy_service",
                event_name="policy_drift_detected" if drift else "policy_synced",
                sim_elapsed_seconds=payload.sim_elapsed_seconds,
                details={
                    "device_id": payload.device_id,
                    "desired_policy_revision": payload.desired_policy_revision,
                    "reported_policy_revision": payload.reported_policy_revision,
                    "drift_detected": bool(drift),
                },
            )
        return {
            "request_id": req_id,
            "desired_policy_revision": payload.desired_policy_revision,
            "reported_policy_revision": payload.reported_policy_revision,
            "drift_detected": bool(drift),
        }

    @app.get("/api/runs/{run_id}/policy/{device_id}")
    def get_policy(run_id: str, device_id: str) -> dict[str, Any]:
        _require_run(run_id)
        _require_device(run_id, device_id)
        return {"snapshots": db.get_policy_snapshots(run_id, device_id)}

    @app.post("/api/runs/{run_id}/rollback")
    def rollback_endpoint(run_id: str, payload: RollbackRequest) -> dict[str, Any]:
        run = _require_run(run_id)
        dev = _require_device(run_id, payload.device_id)
        profile = resolve_fault_profile(run["build"], run["fault_profile"])
        req_id = _new_request_id()
        corr_id = payload.correlation_id or f"corr-rb-{uuid.uuid4().hex[:8]}"
        rb_id = f"rb-{uuid.uuid4().hex[:10]}"
        now = utc_now_iso()

        if payload.interrupted:
            observed_ver = dev["reported_version"]
            observed_pol = dev["reported_policy_revision"]
            api_status = "interrupted_recovery_required"
            verified_status = "recovery_required"
            new_state = AgentState.RECOVERY_REQUIRED.value
        elif profile.bug_003_false_success_rollback:
            # Simulated BUG-003: API reports success prematurely while device stays on candidate build!
            observed_ver = payload.observed_version_after_restart or dev["reported_version"]
            observed_pol = payload.observed_policy_after_restart or dev["reported_policy_revision"]
            api_status = "succeeded"
            verified_status = "failed_version_mismatch" if observed_ver != payload.target_version else "verified"
            new_state = AgentState.RECOVERY_REQUIRED.value if observed_ver != payload.target_version else AgentState.HEALTHY.value
        else:
            observed_ver = payload.observed_version_after_restart or payload.target_version
            observed_pol = payload.observed_policy_after_restart or payload.target_policy_revision
            ok = (
                observed_ver == payload.target_version
                and observed_pol == payload.target_policy_revision
                and (payload.checkin_elapsed_seconds is None or payload.checkin_elapsed_seconds <= 120.0)
            )
            api_status = "succeeded" if ok else "failed"
            verified_status = "verified" if ok else "recovery_required"
            new_state = AgentState.HEALTHY.value if ok else AgentState.RECOVERY_REQUIRED.value

        with db._connect() as conn:
            conn.execute(
                """
                INSERT INTO rollbacks (
                    rollback_id, run_id, device_id, idempotency_key, target_version,
                    target_policy_revision, api_reported_status, observed_version,
                    observed_policy_revision, verified_status, checkin_elapsed_seconds,
                    sim_elapsed_seconds, recorded_at_utc
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rb_id, run_id, payload.device_id, payload.idempotency_key, payload.target_version,
                    payload.target_policy_revision, api_status, observed_ver, observed_pol,
                    verified_status, payload.checkin_elapsed_seconds, payload.sim_elapsed_seconds, now,
                ),
            )
            conn.execute(
                """
                UPDATE endpoints
                SET desired_version = ?, reported_version = ?,
                    desired_policy_revision = ?, reported_policy_revision = ?,
                    agent_state = ?, health_state = ?, updated_at_utc = ?
                WHERE run_id = ? AND device_id = ?
                """,
                (
                    payload.target_version, observed_ver,
                    payload.target_policy_revision, observed_pol,
                    new_state, new_state, now, run_id, payload.device_id,
                ),
            )
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component="rollback_service",
                event_name="rollback_completed" if verified_status == "verified" else "rollback_unverified_or_failed",
                sim_elapsed_seconds=payload.sim_elapsed_seconds,
                details={
                    "device_id": payload.device_id,
                    "rollback_id": rb_id,
                    "target_version": payload.target_version,
                    "api_reported_status": api_status,
                    "observed_version": observed_ver,
                    "observed_policy_revision": observed_pol,
                    "verified_status": verified_status,
                },
            )

        return {
            "request_id": req_id,
            "correlation_id": corr_id,
            "rollback_id": rb_id,
            "api_reported_status": api_status,
            "observed_version": observed_ver,
            "observed_policy_revision": observed_pol,
            "verified_status": verified_status,
            "agent_state": new_state,
        }

    @app.get("/api/runs/{run_id}/devices")
    def list_devices(run_id: str) -> dict[str, Any]:
        _require_run(run_id)
        devs = db.list_endpoints(run_id)
        return {"run_id": run_id, "devices": devs, "count": len(devs)}

    @app.get("/api/runs/{run_id}/devices/{device_id}")
    def get_device(run_id: str, device_id: str) -> dict[str, Any]:
        _require_run(run_id)
        dev = _require_device(run_id, device_id)
        return {
            "device": dev,
            "heartbeats": db.get_heartbeats(run_id, device_id),
            "inventory_snapshots": db.get_inventory_snapshots(run_id, device_id),
            "policy_snapshots": db.get_policy_snapshots(run_id, device_id),
            "rollbacks": db.get_rollbacks(run_id, device_id),
            "registration_attempts": db.get_registration_attempts(run_id, dev["stable_device_key"]),
        }

    @app.get("/api/runs/{run_id}/events")
    def list_events(run_id: str, correlation_id: str | None = Query(None)) -> dict[str, Any]:
        _require_run(run_id)
        events = db.get_events(run_id)
        if correlation_id:
            events = [e for e in events if e["correlation_id"] == correlation_id]
        return {"run_id": run_id, "events": events, "count": len(events)}

    # --- Read-only Showcase Endpoints (no mutating actions allowed) ---
    @app.get("/api/showcase/bundle")
    def get_showcase_bundle() -> JSONResponse:
        bundle_path = resolved_showcase / "data" / "showcase_bundle.json"
        if not bundle_path.exists():
            raise HTTPException(
                status_code=503,
                detail={"error_code": "ASSESSMENT_UNAVAILABLE", "message": "Precomputed showcase assessment bundle is missing."},
            )
        try:
            data = json.loads(bundle_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail={"error_code": "ASSESSMENT_CORRUPTED", "message": f"Assessment bundle could not be parsed: {exc}"},
            )
        return JSONResponse(status_code=200, content=data)

    @app.get("/api/showcase/runs/{run_id}/artifact/{artifact_name}")
    def download_artifact(run_id: str, artifact_name: str) -> FileResponse:
        if artifact_name not in ALLOWED_ARTIFACTS:
            raise HTTPException(
                status_code=403,
                detail={"error_code": "ARTIFACT_NOT_ALLOWED", "message": f"Artifact '{artifact_name}' is not in the approved read-only allowlist."},
            )
        if "/" in run_id or "\\" in run_id or ".." in run_id:
            raise HTTPException(status_code=400, detail={"error_code": "INVALID_RUN_ID", "message": "Invalid run identifier."})
        target = (resolved_runs / run_id / artifact_name).resolve()
        if not str(target).startswith(str(resolved_runs.resolve())) or not target.exists():
            raise HTTPException(status_code=404, detail={"error_code": "ARTIFACT_NOT_FOUND", "message": "Artifact not found."})
        return FileResponse(path=str(target), filename=f"{run_id}_{artifact_name}")

    if resolved_showcase.exists():
        app.mount("/", StaticFiles(directory=str(resolved_showcase), html=True), name="showcase")

    return app
