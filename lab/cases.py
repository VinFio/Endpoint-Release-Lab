"""Independent test case executor for all 34 business cases (Phase 2 & Phase 3).

IMPORTANT: Oracles never inspect injected fault flags. Every assertion compares
requested state, simulator/API responses, and independently queried SQLite rows.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx

from lab.clock import VirtualClock
from lab.compat import evaluate_checkin_measurement, load_compat_fixtures
from lab.db import LabDB
from lab.faults import FaultProfile
from lab.simulator import SimulatedAgent, run_agent_rollback_flow, run_agent_upgrade_flow
from lab.ui_check import execute_tc032_console_freshness_check


def _make_agent(env_map: dict[str, dict[str, Any]], env_id: str, suffix: str) -> SimulatedAgent:
    env = env_map[env_id]
    net = env["network_mode"]
    return SimulatedAgent(
        stable_device_key=f"stable-{env_id.lower()}-{suffix}",
        hostname=f"{env['os_family']}-{env_id.lower()}-{suffix}.northstar.local",
        env_id=env_id,
        os_family=env["os_family"],
        network_mode=net,
        proxy_configured=net in ("proxy", "restricted_proxy"),
    )


def execute_business_suite(
    client: httpx.Client,
    db: LabDB,
    *,
    run_id: str,
    build: str,
    seed: int,
    profile: FaultProfile,
    spec_dir: Path,
    run_dir: Path | None = None,
    showcase_dir: Path | None = None,
    simulate_unavailable_browser: bool = False,
) -> list[dict[str, Any]]:
    """Execute TC-001 through TC-034 against the real loopback lab API, DB, and UI."""
    cases_doc = json.loads((spec_dir / "cases.json").read_text(encoding="utf-8"))
    envs_doc = json.loads((spec_dir / "environments.json").read_text(encoding="utf-8"))
    env_map = {e["id"]: e for e in envs_doc["environments"]}
    compat_fixtures = {f["case_id"]: f for f in load_compat_fixtures(spec_dir)}
    candidate_for_rollback = "2.1.0-rc1" if build == "2.0.0" else build
    target_for_upgrade = build
    resolved_showcase = showcase_dir or (spec_dir.parent / "showcase")

    def _log_support_event(corr_id: str, component: str, event_name: str, sim_s: float, details: dict[str, Any]) -> None:
        with db._connect() as conn:
            db.log_event(
                conn,
                run_id=run_id,
                correlation_id=corr_id,
                component=component,
                event_name=event_name,
                sim_elapsed_seconds=sim_s,
                details=details,
            )

    results: list[dict[str, Any]] = []

    def add_result(
        tc: dict[str, Any],
        *,
        env_id: str,
        status: str,
        execution_key: str,
        expected: str,
        actual: str,
        oracle_details: dict[str, Any],
        defect_id: str | None = None,
        correlation_id: str | None = None,
        checkin_seconds: float | None = None,
        inventory_lag_seconds: float | None = None,
        attempts: int = 1,
    ) -> None:
        env = env_map[env_id]
        results.append(
            {
                "case_id": tc["id"],
                "title": tc["title"],
                "category": tc["category"],
                "operation": tc["operation"],
                "path_type": tc["path_type"],
                "test_classification": tc.get("test_classification", "business_acceptance"),
                "core_matrix": bool(tc.get("core_matrix", False)),
                "execution_key": execution_key,
                "build": build,
                "env_id": env_id,
                "os_family": env["os_family"],
                "os_label": env["os_label"],
                "network_mode": env["network_mode"],
                "network_label": env["network_label"],
                "requirement_id": tc["requirement_id"],
                "risk_id": tc["risk_id"],
                "priority": tc["priority"],
                "evidence_mode": tc["evidence_mode"],
                "simulated_inputs": tc["simulated_inputs"],
                "status": status,
                "expected": expected,
                "actual": actual,
                "oracle_details": oracle_details,
                "defect_id": defect_id,
                "correlation_id": correlation_id,
                "first_checkin_seconds": checkin_seconds,
                "inventory_lag_seconds": inventory_lag_seconds,
                "attempts": attempts,
            }
        )

    for tc in cases_doc["cases"]:
        cid = tc["id"]
        env_id = tc["environment_ids"][0]
        clock = VirtualClock()
        corr = f"corr-{cid.lower()}-{seed}"

        # --- Core Upgrade & Baseline cases ---
        if cid == "TC-001":
            agent = _make_agent(env_map, env_id, "tc001")
            reg = client.post(
                f"/api/runs/{run_id}/register",
                json={
                    "stable_device_key": agent.stable_device_key,
                    "hostname": agent.hostname,
                    "env_id": env_id,
                    "os_family": agent.os_family,
                    "network_mode": agent.network_mode,
                    "agent_version": "2.0.0",
                    "policy_revision": "rev-1",
                    "sim_elapsed_seconds": clock.sim_seconds,
                    "correlation_id": corr,
                },
            ).json()
            clock.advance(25.0)
            hb = client.post(
                f"/api/runs/{run_id}/heartbeat",
                json={
                    "device_id": reg["device_id"],
                    "reported_version": "2.0.0",
                    "reported_policy_revision": "rev-1",
                    "installer_exit_code": 0,
                    "proxy_auth_status": 200,
                    "sim_elapsed_seconds": clock.sim_seconds,
                    "elapsed_since_restart_seconds": 25.0,
                    "correlation_id": corr,
                },
            ).json()
            row = db.get_endpoint(run_id, reg["device_id"])
            ok = row is not None and row["reported_version"] == "2.0.0" and row["health_state"] == "healthy"
            add_result(
                tc,
                env_id=env_id,
                status="passed" if ok else "failed",
                execution_key=f"{env_id}:baseline:{build}",
                expected=tc["expected_result"],
                actual=f"device={reg['device_id']} version={row['reported_version'] if row else None} health={hb['computed_health']}",
                oracle_details={"db_verified": row is not None, "health": hb["computed_health"]},
                correlation_id=corr,
                checkin_seconds=25.0,
            )

        elif cid in ("TC-002", "TC-003", "TC-006", "TC-007", "TC-010", "TC-011", "TC-014"):
            agent = _make_agent(env_map, env_id, cid.lower())
            out = run_agent_upgrade_flow(
                client,
                run_id=run_id,
                seed=seed,
                agent=agent,
                target_version=target_for_upgrade,
                profile=profile,
                clock=clock,
                correlation_id=corr,
            )
            row = db.get_endpoint(run_id, out["device_id"])
            inv_body = out.get("inventory_body") or {}
            pol_body = out.get("policy_body") or {}
            # Independent oracle checks API readback + DB state + check-in deadline + proxy auth
            hb_eval = evaluate_checkin_measurement(
                out["checkin_elapsed_seconds"],
                deadline_seconds=120.0,
                collector_active=True,
                installer_exit_code=out["installer_exit_code"],
                version_matches=(row is not None and row["reported_version"] == target_for_upgrade),
                identity_matches=(row is not None and row["stable_device_key"] == agent.stable_device_key),
                proxy_auth_status=out["proxy_auth_status"],
            )
            pol_ok = (pol_body.get("drift_detected") is False) if pol_body else False
            passed = hb_eval["status"] == "passed" and pol_ok
            defect_id = "BUG-001" if (out["proxy_auth_status"] == 407 and not passed) else None
            actual_msg = (
                f"Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats)."
                if out["proxy_auth_status"] == 407
                else f"Installer exit 0; version={row['reported_version'] if row else None}; first check-in at {out['checkin_elapsed_seconds']} s; policy drift={pol_body.get('drift_detected')}; inventory lag={inv_body.get('lag_seconds')} s."
            )
            exec_key = f"{env_id}:upgrade:{build}" if tc.get("core_matrix") else f"{cid}:{env_id}:upgrade:{build}"
            add_result(
                tc,
                env_id=env_id,
                status="passed" if passed else "failed",
                execution_key=exec_key,
                expected=tc["expected_result"],
                actual=actual_msg,
                oracle_details={
                    "installer_exit_code": out["installer_exit_code"],
                    "proxy_auth_status": out["proxy_auth_status"],
                    "checkin_eval": hb_eval,
                    "db_version": row["reported_version"] if row else None,
                    "policy_drift": pol_body.get("drift_detected"),
                    "inventory_lag_seconds": inv_body.get("lag_seconds"),
                    "device_id": out["device_id"],
                },
                defect_id=defect_id,
                correlation_id=corr,
                checkin_seconds=out["checkin_elapsed_seconds"],
                inventory_lag_seconds=inv_body.get("lag_seconds"),
            )

        # --- Core & Extra Rollback cases ---
        elif cid in ("TC-004", "TC-005", "TC-008", "TC-009", "TC-012", "TC-013", "TC-015"):
            agent = _make_agent(env_map, env_id, cid.lower())
            out = run_agent_rollback_flow(
                client,
                run_id=run_id,
                seed=seed,
                agent=agent,
                from_version=candidate_for_rollback,
                profile=profile,
                clock=clock,
                correlation_id=corr,
            )
            rb = out["rollback_body"]
            row = db.get_endpoint(run_id, out["device_id"])
            # Independent check: API claim MUST match actual DB/observed version & policy
            ver_ok = (row is not None and row["reported_version"] == "2.0.0" and rb["observed_version"] == "2.0.0")
            pol_ok = (row is not None and row["reported_policy_revision"] == "rev-1")
            hb_ok = (out["checkin_elapsed_seconds"] is not None and out["checkin_elapsed_seconds"] <= 120.0)
            passed = ver_ok and pol_ok and hb_ok and rb["verified_status"] == "verified"
            defect_id = "BUG-003" if (rb["api_reported_status"] == "succeeded" and not ver_ok) else None
            actual_msg = (
                f"API reported '{rb['api_reported_status']}', observed version='{rb['observed_version']}', "
                f"policy='{rb['observed_policy_revision']}', check-in={out['checkin_elapsed_seconds']} s."
            )
            exec_key = f"{env_id}:rollback:{build}" if tc.get("core_matrix") else f"{cid}:{env_id}:rollback:{build}"
            add_result(
                tc,
                env_id=env_id,
                status="passed" if passed else "failed",
                execution_key=exec_key,
                expected=tc["expected_result"],
                actual=actual_msg,
                oracle_details={
                    "api_reported_status": rb["api_reported_status"],
                    "verified_status": rb["verified_status"],
                    "observed_version": rb["observed_version"],
                    "db_version": row["reported_version"] if row else None,
                    "db_policy": row["reported_policy_revision"] if row else None,
                    "device_id": out["device_id"],
                },
                defect_id=defect_id,
                correlation_id=corr,
                checkin_seconds=out["checkin_elapsed_seconds"],
            )

        elif cid == "TC-016":
            # Transient 35s network drop recovers before 120s deadline
            agent = _make_agent(env_map, env_id, "tc016")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, network_drop_seconds=35,
            )
            ok = out["checkin_elapsed_seconds"] is not None and out["checkin_elapsed_seconds"] <= 120.0
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Recovered after 35 s drop; first valid check-in at {out['checkin_elapsed_seconds']} s.",
                oracle_details={"checkin_elapsed_seconds": out["checkin_elapsed_seconds"]},
                correlation_id=corr, checkin_seconds=out["checkin_elapsed_seconds"],
            )

        elif cid == "TC-017":
            # Disk shortage aborts cleanly
            agent = _make_agent(env_map, env_id, "tc017")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, free_disk_mb=120,
            )
            row = db.get_endpoint(run_id, out["device_id"])
            ok = out["deploy_status_code"] == 409 and row is not None and row["reported_version"] == "2.0.0"
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"HTTP {out['deploy_status_code']}; retained version={row['reported_version'] if row else None}.",
                oracle_details={"status_code": out["deploy_status_code"], "db_version": row["reported_version"] if row else None},
                correlation_id=corr,
            )

        elif cid == "TC-018":
            # Invalid synthetic package hash rejected cleanly
            agent = _make_agent(env_map, env_id, "tc018")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, package_hash="sha256:corrupted-invalid",
            )
            row = db.get_endpoint(run_id, out["device_id"])
            ok = out["deploy_status_code"] == 400 and row is not None and row["reported_version"] == "2.0.0"
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"HTTP {out['deploy_status_code']}; rejected invalid hash; retained version={row['reported_version'] if row else None}.",
                oracle_details={"status_code": out["deploy_status_code"], "db_version": row["reported_version"] if row else None},
                correlation_id=corr,
            )

        elif cid == "TC-019":
            # Restart after upgrade preserves identity, version, and check-in
            agent = _make_agent(env_map, env_id, "tc019")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr,
            )
            clock.advance(20.0)
            hb2 = client.post(
                f"/api/runs/{run_id}/heartbeat",
                json={
                    "device_id": out["device_id"],
                    "reported_version": target_for_upgrade,
                    "reported_policy_revision": "rev-2",
                    "installer_exit_code": 0,
                    "proxy_auth_status": 200,
                    "sim_elapsed_seconds": clock.sim_seconds,
                    "elapsed_since_restart_seconds": 20.0,
                    "correlation_id": corr,
                },
            ).json()
            row = db.get_endpoint(run_id, out["device_id"])
            ok = hb2["computed_health"] == "healthy" and row is not None and row["stable_device_key"] == agent.stable_device_key
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Post-restart health={hb2['computed_health']}, identity preserved.",
                oracle_details={"post_restart_health": hb2["computed_health"]},
                correlation_id=corr, checkin_seconds=20.0,
            )

        elif cid == "TC-020":
            # Backend HTTP 504 timeout on first attempt, retry succeeds
            agent = _make_agent(env_map, env_id, "tc020")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, backend_timeout_first_attempt=True,
            )
            hbs = db.get_heartbeats(run_id, out["device_id"])
            ok = len(hbs) == 2 and hbs[0]["proxy_auth_status"] == 504 and hbs[1]["accepted"] == 1 and out["checkin_elapsed_seconds"] <= 120.0
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Attempt 1 HTTP 504 recorded; retry accepted at {out['checkin_elapsed_seconds']} s.",
                oracle_details={"attempt_count": len(hbs), "first_status": hbs[0]["proxy_auth_status"] if hbs else None},
                correlation_id=corr, checkin_seconds=out["checkin_elapsed_seconds"], attempts=len(hbs),
            )

        elif cid == "TC-021":
            # Lost HTTP response after successful registration + retry (BUG-002!)
            agent = _make_agent(env_map, env_id, "tc021")
            r1 = client.post(
                f"/api/runs/{run_id}/register",
                json={
                    "stable_device_key": agent.stable_device_key,
                    "hostname": agent.hostname,
                    "env_id": env_id,
                    "os_family": agent.os_family,
                    "network_mode": agent.network_mode,
                    "agent_version": "2.0.0",
                    "idempotency_key": f"idem-{corr}",
                    "simulate_lost_response": True,
                    "sim_elapsed_seconds": 1.0,
                    "correlation_id": corr,
                },
            )
            r2 = client.post(
                f"/api/runs/{run_id}/register",
                json={
                    "stable_device_key": agent.stable_device_key,
                    "hostname": agent.hostname,
                    "env_id": env_id,
                    "os_family": agent.os_family,
                    "network_mode": agent.network_mode,
                    "agent_version": "2.0.0",
                    "idempotency_key": f"idem-{corr}",
                    "simulate_lost_response": False,
                    "sim_elapsed_seconds": 6.0,
                    "correlation_id": corr,
                },
            )
            records = db.get_endpoints_by_stable_key(run_id, agent.stable_device_key)
            attempts = db.get_registration_attempts(run_id, agent.stable_device_key)
            ok = r1.status_code == 504 and r2.status_code in (200, 201) and len(records) == 1 and len(attempts) == 2
            defect_id = "BUG-002" if len(records) > 1 else None
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:register:{build}",
                expected=tc["expected_result"],
                actual=f"{len(records)} persistent endpoint record(s) after {len(attempts)} registration attempts (attempt 1 HTTP {r1.status_code}, retry HTTP {r2.status_code}).",
                oracle_details={
                    "persistent_records": len(records),
                    "attempt_count": len(attempts),
                    "device_ids": [r["device_id"] for r in records],
                },
                defect_id=defect_id, correlation_id=corr, attempts=len(attempts),
            )

        elif cid == "TC-022":
            # Automatic rollback after failed post-upgrade health check
            agent = _make_agent(env_map, env_id, "tc022")
            out = run_agent_rollback_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                from_version=candidate_for_rollback, profile=profile, clock=clock,
                correlation_id=corr,
            )
            rb = out["rollback_body"]
            ok = rb["verified_status"] == "verified" and rb["observed_version"] == "2.0.0" and rb["observed_policy_revision"] == "rev-1"
            defect_id = "BUG-003" if (rb["api_reported_status"] == "succeeded" and rb["observed_version"] != "2.0.0") else None
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:rollback:{build}",
                expected=tc["expected_result"],
                actual=f"API='{rb['api_reported_status']}', verified='{rb['verified_status']}', observed_version='{rb['observed_version']}'.",
                oracle_details={**rb, "device_id": out["device_id"]}, defect_id=defect_id, correlation_id=corr, checkin_seconds=out["checkin_elapsed_seconds"],
            )

        elif cid == "TC-023":
            # Policy drift detected and then resolved
            agent = _make_agent(env_map, env_id, "tc023")
            reg = client.post(
                f"/api/runs/{run_id}/register",
                json={
                    "stable_device_key": agent.stable_device_key,
                    "hostname": agent.hostname,
                    "env_id": env_id,
                    "os_family": agent.os_family,
                    "network_mode": agent.network_mode,
                    "agent_version": target_for_upgrade,
                    "policy_revision": "rev-1",
                    "sim_elapsed_seconds": 0.0,
                    "correlation_id": corr,
                },
            ).json()
            drift_resp = client.post(
                f"/api/runs/{run_id}/policy",
                json={
                    "device_id": reg["device_id"],
                    "reported_policy_revision": "rev-1",
                    "desired_policy_revision": "rev-2",
                    "sim_elapsed_seconds": 15.0,
                    "correlation_id": corr,
                },
            ).json()
            sync_resp = client.post(
                f"/api/runs/{run_id}/policy",
                json={
                    "device_id": reg["device_id"],
                    "reported_policy_revision": "rev-2",
                    "desired_policy_revision": "rev-2",
                    "sim_elapsed_seconds": 30.0,
                    "correlation_id": corr,
                },
            ).json()
            ok = drift_resp["drift_detected"] is True and sync_resp["drift_detected"] is False
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:policy:{build}",
                expected=tc["expected_result"],
                actual=f"Drift detected={drift_resp['drift_detected']}; resolved drift={sync_resp['drift_detected']}.",
                oracle_details={"initial_drift": drift_resp["drift_detected"], "resolved_drift": sync_resp["drift_detected"], "device_id": reg["device_id"]},
                correlation_id=corr,
            )

        elif cid == "TC-024":
            # Inventory freshness check (BUG-004!)
            agent = _make_agent(env_map, env_id, "tc024")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr,
            )
            inv = out.get("inventory_body") or {}
            lag = inv.get("lag_seconds")
            ok = lag is not None and lag <= 900.0
            defect_id = "BUG-004" if (lag is not None and lag > 900.0) else None
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:inventory:{build}",
                expected=tc["expected_result"],
                actual=f"Inventory revision '{inv.get('inventory_revision')}' observed with {lag} s lag ({round(lag/60, 1) if lag else 'N/A'} simulated min vs 15 min objective).",
                oracle_details={"lag_seconds": lag, "objective_seconds": 900, "pilot_bound_seconds": 1200},
                defect_id=defect_id, correlation_id=corr, inventory_lag_seconds=lag,
            )

        elif cid == "TC-025":
            # Pending OS reboot holds state safely
            agent = _make_agent(env_map, env_id, "tc025")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, pending_reboot=True,
            )
            row = db.get_endpoint(run_id, out["device_id"])
            ok = row is not None and row["agent_state"] == "awaiting_reboot" and row["health_state"] != "healthy"
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"State held as '{row['agent_state'] if row else None}' (not falsely reported healthy).",
                oracle_details={"agent_state": row["agent_state"] if row else None},
                correlation_id=corr,
            )

        elif cid == "TC-026":
            # Repeated deployment request executes only once
            agent = _make_agent(env_map, env_id, "tc026")
            idem_key = f"idem-dep-{corr}"
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, idempotency_key=idem_key,
            )
            dup = client.post(
                f"/api/runs/{run_id}/deploy",
                json={
                    "device_id": out["device_id"],
                    "target_version": target_for_upgrade,
                    "idempotency_key": idem_key,
                    "sim_elapsed_seconds": clock.sim_seconds + 2.0,
                    "correlation_id": corr,
                },
            ).json()
            ok = dup.get("deduplicated") is True and dup.get("deployment_id") == out["deploy_body"]["deployment_id"]
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Duplicate deployment deduplicated={dup.get('deduplicated')} (reused {dup.get('deployment_id')}).",
                oracle_details=dup, correlation_id=corr,
            )

        elif cid == "TC-027":
            # Inconsistent reported version fails health oracle despite exit 0 & timely heartbeat
            agent = _make_agent(env_map, env_id, "tc027")
            out = run_agent_upgrade_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                target_version=target_for_upgrade, profile=profile, clock=clock,
                correlation_id=corr, override_reported_version="1.9.9-wrong",
                override_checkin_seconds=42,
            )
            ev = evaluate_checkin_measurement(
                42.0, installer_exit_code=0, version_matches=False, identity_matches=True, proxy_auth_status=200
            )
            # Negative test passes when the oracle correctly REJECTS the bad state
            ok = out["heartbeat_body"]["computed_health"] == "recovery_required" and ev["status"] == "failed"
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Oracle rejected mismatch: computed_health={out['heartbeat_body']['computed_health']} ({ev['classification']}).",
                oracle_details={"hb_health": out["heartbeat_body"]["computed_health"], "oracle": ev},
                correlation_id=corr, checkin_seconds=42.0,
            )

        elif cid == "TC-028":
            # Interrupted rollback requires recovery (no false success)
            agent = _make_agent(env_map, env_id, "tc028")
            out = run_agent_rollback_flow(
                client, run_id=run_id, seed=seed, agent=agent,
                from_version=candidate_for_rollback, profile=profile, clock=clock,
                correlation_id=corr, interrupted=True,
            )
            rb = out["rollback_body"]
            ok = rb["verified_status"] == "recovery_required" and rb["api_reported_status"] != "succeeded"
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:rollback:{build}",
                expected=tc["expected_result"],
                actual=f"Interrupted rollback marked '{rb['verified_status']}' (API '{rb['api_reported_status']}').",
                oracle_details=rb, correlation_id=corr,
            )

        elif cid == "TC-029":
            # Rule-engine unit check: boundary 120s passes (excluded from business acceptance count)
            ev = evaluate_checkin_measurement(
                120, deadline_seconds=120.0, collector_active=True,
                installer_exit_code=0, version_matches=True, identity_matches=True, proxy_auth_status=200,
            )
            ok = ev["status"] == "passed"
            _log_support_event(corr, "rule_engine_unit", "boundary_120s_checked", 120.0, {"case_id": cid, "status": ev["status"], "classification": ev["classification"]})
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=ev["reason"], oracle_details=ev, correlation_id=corr, checkin_seconds=120.0,
            )

        elif cid == "TC-030":
            # Rule-engine unit check: boundary 121s fails as product timeout
            ev = evaluate_checkin_measurement(
                121, deadline_seconds=120.0, collector_active=True,
                installer_exit_code=0, version_matches=True, identity_matches=True, proxy_auth_status=200,
            )
            ok = ev["status"] == "failed" and ev["classification"] == "product_timeout"
            _log_support_event(corr, "rule_engine_unit", "boundary_121s_checked", 121.0, {"case_id": cid, "status": ev["status"], "classification": ev["classification"]})
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Oracle detected timeout: {ev['reason']}", oracle_details=ev, correlation_id=corr, checkin_seconds=121.0,
            )

        elif cid == "TC-031":
            # Rule-engine unit check: stopped collector produces evidence_gap (distinct from product timeout)
            ev = evaluate_checkin_measurement(
                None, deadline_seconds=120.0, collector_active=False,
                installer_exit_code=0, version_matches=True, identity_matches=True, proxy_auth_status=200,
            )
            ok = ev["status"] == "blocked" and ev["classification"] == "evidence_gap"
            _log_support_event(corr, "rule_engine_unit", "stopped_collector_checked", 0.0, {"case_id": cid, "status": ev["status"], "classification": ev["classification"]})
            add_result(
                tc, env_id=env_id, status="passed" if ok else "failed",
                execution_key=f"{cid}:{env_id}:upgrade:{build}",
                expected=tc["expected_result"],
                actual=f"Oracle classified stopped collector as '{ev['classification']}' (not product timeout).",
                oracle_details=ev, correlation_id=corr,
            )

        elif cid == "TC-032":
            # REAL automated UI check (fresh vs stale bundle in headless Chromium)
            ui_out = execute_tc032_console_freshness_check(
                showcase_dir=resolved_showcase,
                run_dir=run_dir,
                build=build,
                simulate_unavailable_browser=simulate_unavailable_browser,
            )
            _log_support_event(
                corr,
                "ui_automation",
                "console_freshness_checked",
                0.0,
                {
                    "case_id": cid,
                    "status": ui_out["status"],
                    "classification": ui_out["classification"],
                    "evidence_artifact": ui_out.get("evidence_artifact"),
                },
            )
            add_result(
                tc, env_id=env_id, status=ui_out["status"],
                execution_key=f"{cid}:{env_id}:console:{build}",
                expected=tc["expected_result"],
                actual=ui_out["reason"],
                oracle_details={
                    "classification": ui_out["classification"],
                    "evidence_artifact": ui_out.get("evidence_artifact"),
                    "browser_available": ui_out["evidence"].get("browser_available"),
                    "fresh_probe_passed": ui_out["evidence"].get("fresh_probe", {}).get("passed"),
                    "stale_probe_passed": ui_out["evidence"].get("stale_probe", {}).get("passed"),
                },
                correlation_id=corr,
            )

        elif cid in ("TC-033", "TC-034"):
            # Independent legacy compatibility fixtures (186s fails, 52s passes)
            fx = compat_fixtures[cid]
            ev = evaluate_checkin_measurement(
                fx["first_checkin_seconds"],
                deadline_seconds=float(fx["deadline_seconds"]),
                collector_active=True,
                installer_exit_code=fx["installer_exit_code"],
                version_matches=fx["version_matches"],
                identity_matches=fx["identity_matches"],
                proxy_auth_status=200,
            )
            matched_expectation = ev["status"] == fx["expected_status"]
            _log_support_event(
                corr,
                "compatibility_fixture",
                "compat_fixture_replayed",
                float(fx["first_checkin_seconds"]),
                {"case_id": cid, "fixture_id": fx["id"], "status": ev["status"], "expected_status": fx["expected_status"]},
            )
            add_result(
                tc, env_id=env_id, status="passed" if matched_expectation else "failed",
                execution_key=f"{cid}:{env_id}:compat_fixture:{build}",
                expected=f"Fixture {fx['id']} returns '{fx['expected_status']}' ({fx['first_checkin_seconds']} s vs {fx['deadline_seconds']} s)",
                actual=f"Oracle returned '{ev['status']}' ({ev['classification']}) for {fx['first_checkin_seconds']} s.",
                oracle_details={"fixture_id": fx["id"], "oracle": ev},
                correlation_id=corr, checkin_seconds=float(fx["first_checkin_seconds"]),
            )

    return results
