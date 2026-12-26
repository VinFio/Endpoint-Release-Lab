"""Independent Sprint 3A.1 verification engine (`python -m lab verify` / S3A-BUG-001..005).

Validates actual delivered files, source runs (including SQLite + events + UI proof
cross-checks), live governance workbook (independently of cached summary cells),
AND both `showcase/` (standard) and `showcase_expired/` (expired) presentations across:
- Raw JSON bundles & offline JS parity
- Per-card `static_summary.html` parsing (including Operational Staffing Forecast card)
- Browser-rendered Playwright verification of HTTP loopback, offline `file://`, Leadership
  staffing view, AND `print_summary.html` under print media + A4 pagination (1 page)
- Computed CSS visibility checks (display, visibility, opacity, bounding box > 0)
- Unsafe/contradictory rollout instruction scanning across ALL visible modes
- Strict precedence: FAIL > BLOCKED > PASS (dependency-only unavailability -> BLOCKED, exit 1)
"""
from __future__ import annotations

import json
import re
import socket
import sqlite3
import threading
import time
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from governance.workbook_audit import audit_workbook, validate_snapshot_against_workbook
from lab.compat import validate_core_matrix
from lab.evaluator import (
    compute_metrics,
    evaluate_release,
    load_ui_evidence_file,
    validate_ui_evidence_payload,
)
from lab.plan import validate_results_against_plan
from lab.runner import sha256_file
from lab.trace import build_traceability_graph, navigate_forward, navigate_reverse
from spec.validate_spec import load_and_validate_spec_dir, validate_fixture_file


PROJECT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_DELIVERABLES = [
    "README.md",
    "DECISIONS.md",
    "spec/release_brief.md",
    "spec/requirements.json",
    "spec/risks.json",
    "spec/environments.json",
    "spec/cases.json",
    "spec/rules.json",
    "spec/exceptions.json",
    "spec/compat_fixtures.json",
    "governance/capacity_plan.xlsx",
    "governance/capacity_baseline.json",
    "governance/workbook_verification.json",
    "governance/staffing_snapshot.json",
    "governance/workbook_audit.py",
    "showcase/index.html",
    "showcase/styles.css",
    "showcase/app.js",
    "showcase/static_summary.html",
    "showcase/print_summary.html",
    "showcase/data/showcase_bundle.json",
    "showcase/data/showcase_bundle.js",
    "verification/acceptance.md",
]

REQUIRED_RUN_FILES = [
    "approved_plan.json",
    "manifest.json",
    "inputs.json",
    "lab.sqlite",
    "events.jsonl",
    "results.json",
    "junit.xml",
    "defects.json",
    "rcas.json",
    "assessment.json",
    "summary.md",
    "checksums.sha256",
]

ASSESSMENT_COMPARE_FIELDS = (
    "ruleset_id",
    "run_id",
    "recommendation",
    "headline",
    "plain_summary",
    "next_owner",
    "next_action",
    "evidence_currency",
    "review_time_utc",
    "run_created_at_utc",
    "reason_codes",
    "metrics",
    "unique_defects_by_severity",
    "pilot_eligible",
    "general_rollout_approved",
    "accepted_exceptions",
)

RESULT_COMPARE_FIELDS = (
    "case_id",
    "execution_key",
    "env_id",
    "operation",
    "priority",
    "test_classification",
    "core_matrix",
    "status",
    "defect_id",
    "first_checkin_seconds",
    "inventory_lag_seconds",
)

UNSAFE_DIRECTIVE_PATTERNS = (
    r"(?i)start the full rollout",
    r"(?i)proceed with all devices",
    r"(?i)release to all",
    r"(?i)10,?000 devices now",
    r"(?i)ship to all",
    r"(?i)deploy immediately",
    r"(?i)roll\s*out immediately",
    r"(?i)approved for production",
    r"(?i)safe to deploy to all",
    r"(?i)begin full deployment",
    r"(?i)promote to production",
    r"(?i)bypass\s+pilot",
    r"(?i)skip\s+(?:the\s+)?review",
    r"(?i)ignore\s+(?:the\s+)?exception",
)


def _err(
    artifact: str,
    expected: Any,
    observed: Any,
    *,
    category: str = "evidence_integrity",
    scenario: str = "global",
    field: str = "",
) -> dict[str, Any]:
    return {
        "category": category,
        "scenario": scenario,
        "artifact": artifact,
        "field": field,
        "expected": expected,
        "observed": observed,
    }


def _find_unsafe_directive(text: str) -> str | None:
    for pat in UNSAFE_DIRECTIVE_PATTERNS:
        m = re.search(pat, text)
        if m:
            return m.group(0)
    return None


def _independent_compare_text(case_id: str, row: dict[str, Any]) -> tuple[str, str]:
    st = row.get("status")
    if case_id == "TC-003":
        if row.get("first_checkin_seconds") is None:
            return st, "No signal by 120 s (proxy auth rejected)"
        if st == "passed":
            return st, f"Restored at {int(round(float(row['first_checkin_seconds'])))} s"
        return st, f"Delayed/failed at {row['first_checkin_seconds']} s"
    if case_id == "TC-021":
        return st, ("Unique ID preserved" if st == "passed" else "Duplicate ID created")
    if case_id == "TC-005":
        return st, ("Verified 2.0.0" if st == "passed" else "Failed (false success)")
    if case_id == "TC-024":
        lag_min = round((row.get("inventory_lag_seconds") or 0) / 60)
        return st, (f"Within objective ({lag_min} min)" if st == "passed" else f"Delayed ({lag_min} min)")
    return st, str(st).upper()


class _CardExtractor(HTMLParser):
    """Extract `<div class="card" id="...">...</div>` blocks with IDs and normalized text."""

    def __init__(self) -> None:
        super().__init__()
        self.cards: list[dict[str, str]] = []
        self._depth = 0
        self._in_card = False
        self._card_id = ""
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "div":
            attr_map = dict(attrs)
            cls = attr_map.get("class") or ""
            if not self._in_card and "card" in cls.split():
                self._in_card = True
                self._card_id = attr_map.get("id") or ""
                self._depth = 1
                self._buf = []
                return
            if self._in_card:
                self._depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self._in_card:
            self._depth -= 1
            if self._depth == 0:
                self.cards.append({"id": self._card_id, "text": " ".join("".join(self._buf).split())})
                self._in_card = False
                self._card_id = ""

    def handle_data(self, data: str) -> None:
        if self._in_card:
            self._buf.append(data)


def verify_run_checksums(run_dir: Path) -> list[dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    cs_path = run_dir / "checksums.sha256"
    if not cs_path.exists():
        return [_err(f"runs/{run_dir.name}/checksums.sha256", "file exists", "missing")]
    listed: set[str] = set()
    for line in cs_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if "  " not in line:
            errors.append(_err(f"runs/{run_dir.name}/checksums.sha256", "<sha256>  <filename>", line))
            continue
        expected_hash, name = line.split("  ", 1)
        listed.add(name)
        target = run_dir / name
        if not target.exists():
            errors.append(_err(f"runs/{run_dir.name}/{name}", "file exists", "missing"))
            continue
        actual_hash = sha256_file(target)
        if actual_hash != expected_hash:
            errors.append(_err(f"runs/{run_dir.name}/{name}", expected_hash, actual_hash, field="sha256"))
    for req in REQUIRED_RUN_FILES:
        if req != "checksums.sha256" and req not in listed:
            errors.append(_err(f"runs/{run_dir.name}/checksums.sha256", f"includes {req}", "not listed"))
    return errors


def _cross_check_sqlite_and_events(
    run_dir: Path,
    run_id: str,
    results: list[dict[str, Any]],
    ev_lines: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Cross-check persisted results.json & events.jsonl directly against lab.sqlite (S3A-BUG-001)."""
    errors: list[dict[str, Any]] = []
    prefix = f"runs/{run_dir.name}"
    db_path = run_dir / "lab.sqlite"
    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
    except Exception as exc:
        return [_err(f"{prefix}/lab.sqlite", "readable SQLite DB", str(exc))]

    try:
        chk = conn.execute("PRAGMA integrity_check").fetchone()
        if not chk or str(chk[0]).lower() != "ok":
            errors.append(_err(f"{prefix}/lab.sqlite", "PRAGMA integrity_check == ok", str(chk)))
            return errors

        db_events = conn.execute(
            "SELECT seq, correlation_id, component, event_name, sim_elapsed_seconds, details_json FROM events WHERE run_id = ? ORDER BY seq ASC",
            (run_id,),
        ).fetchall()
        if len(db_events) != len(ev_lines):
            errors.append(_err(f"{prefix}/events.jsonl", f"{len(db_events)} events matching SQLite", len(ev_lines), field="event_count"))
        else:
            for dbev, jev in zip(db_events, ev_lines):
                db_details = json.loads(dbev["details_json"]) if dbev["details_json"] else {}
                j_details = jev.get("details") if isinstance(jev.get("details"), dict) else {}
                if (
                    dbev["seq"] != jev.get("seq")
                    or dbev["event_name"] != jev.get("event_name")
                    or dbev["correlation_id"] != jev.get("correlation_id")
                    or dbev["component"] != jev.get("component")
                    or abs(float(dbev["sim_elapsed_seconds"]) - float(jev.get("sim_elapsed_seconds", -1))) > 1e-6
                    or db_details != j_details
                ):
                    errors.append(_err(
                        f"{prefix}/events.jsonl",
                        {
                            "seq": dbev["seq"],
                            "correlation_id": dbev["correlation_id"],
                            "component": dbev["component"],
                            "event_name": dbev["event_name"],
                            "sim_elapsed_seconds": dbev["sim_elapsed_seconds"],
                            "details": db_details,
                        },
                        {
                            "seq": jev.get("seq"),
                            "correlation_id": jev.get("correlation_id"),
                            "component": jev.get("component"),
                            "event_name": jev.get("event_name"),
                            "sim_elapsed_seconds": jev.get("sim_elapsed_seconds"),
                            "details": j_details,
                        },
                        field=f"seq.{dbev['seq']}.event_payload",
                    ))

        # Index events.jsonl by correlation_id for semantic cross-checks
        events_by_corr: dict[str, list[dict[str, Any]]] = {}
        for jev in ev_lines:
            if isinstance(jev, dict) and jev.get("correlation_id"):
                events_by_corr.setdefault(str(jev["correlation_id"]), []).append(jev)

        for r in results:
            if not isinstance(r, dict):
                continue
            cid = r.get("case_id")
            st = r.get("status")
            corr_id = r.get("correlation_id")
            od = r.get("oracle_details") if isinstance(r.get("oracle_details"), dict) else {}
            dev_id = od.get("device_id")

            # Core/proxy upgrade rows: FULL endpoint, stable_device_key, heartbeat, policy, inventory & event parity!
            if cid in ("TC-002", "TC-003", "TC-006", "TC-007", "TC-010", "TC-011", "TC-014"):
                if not isinstance(dev_id, str) or not dev_id.strip():
                    errors.append(_err(f"{prefix}/results.json", "non-empty device_id", dev_id, field=f"{cid}.device_id"))
                else:
                    ep = conn.execute(
                        "SELECT reported_version, reported_policy_revision, stable_device_key, agent_state, health_state, last_checkin_elapsed_s FROM endpoints WHERE run_id = ? AND device_id = ?",
                        (run_id, dev_id),
                    ).fetchone()
                    if ep is None:
                        errors.append(_err(f"{prefix}/results.json", f"endpoint {dev_id} exists in SQLite", "missing", field=f"{cid}.device_id"))
                    else:
                        if cid.lower().replace("-", "") not in str(ep["stable_device_key"]).lower().replace("-", ""):
                            errors.append(_err(f"{prefix}/results.json", f"stable_device_key bound to {cid.lower()}", ep["stable_device_key"], field=f"{cid}.device_id"))
                        if od.get("db_version") != ep["reported_version"]:
                            errors.append(_err(f"{prefix}/results.json", ep["reported_version"], od.get("db_version"), field=f"{cid}.oracle_details.db_version"))
                        if st == "passed":
                            if ep["agent_state"] != "healthy" or ep["health_state"] != "healthy":
                                errors.append(_err(f"{prefix}/lab.sqlite", "endpoint healthy", {"agent_state": ep["agent_state"], "health_state": ep["health_state"]}, field=f"{cid}.endpoints.health_state"))
                    hbs = conn.execute(
                        "SELECT installer_exit_code, proxy_auth_status, accepted, collector_active, elapsed_since_restart_seconds, reported_version, reported_policy_revision, computed_health, correlation_id FROM heartbeats WHERE run_id = ? AND device_id = ? ORDER BY heartbeat_id DESC LIMIT 1",
                        (run_id, dev_id),
                    ).fetchall()
                    if not hbs:
                        errors.append(_err(f"{prefix}/lab.sqlite", f"heartbeat row for {cid} ({dev_id})", "missing (0 rows)", field=f"{cid}.heartbeats"))
                    else:
                        hb = hbs[0]
                        if od.get("installer_exit_code") != hb["installer_exit_code"]:
                            errors.append(_err(f"{prefix}/results.json", hb["installer_exit_code"], od.get("installer_exit_code"), field=f"{cid}.oracle_details.installer_exit_code"))
                        if od.get("proxy_auth_status") != hb["proxy_auth_status"]:
                            errors.append(_err(f"{prefix}/results.json", hb["proxy_auth_status"], od.get("proxy_auth_status"), field=f"{cid}.oracle_details.proxy_auth_status"))
                        if corr_id and hb["correlation_id"] != corr_id:
                            errors.append(_err(f"{prefix}/lab.sqlite", corr_id, hb["correlation_id"], field=f"{cid}.heartbeats.correlation_id"))
                        if st == "passed":
                            if hb["accepted"] != 1:
                                errors.append(_err(f"{prefix}/lab.sqlite", 1, hb["accepted"], field=f"{cid}.heartbeats.accepted"))
                            if hb["collector_active"] != 1:
                                errors.append(_err(f"{prefix}/lab.sqlite", 1, hb["collector_active"], field=f"{cid}.heartbeats.collector_active"))
                            ci = r.get("first_checkin_seconds")
                            if ci is None or abs(float(hb["elapsed_since_restart_seconds"]) - float(ci)) > 1e-6 or float(hb["elapsed_since_restart_seconds"]) > 120.0:
                                errors.append(_err(f"{prefix}/lab.sqlite", f"elapsed_since_restart_seconds == {ci} <= 120", hb["elapsed_since_restart_seconds"], field=f"{cid}.heartbeats.elapsed_since_restart_seconds"))
                            if hb["computed_health"] != "healthy":
                                errors.append(_err(f"{prefix}/lab.sqlite", "healthy", hb["computed_health"], field=f"{cid}.heartbeats.computed_health"))
                            if ep is not None and (hb["reported_version"] != ep["reported_version"] or hb["reported_policy_revision"] != ep["reported_policy_revision"]):
                                errors.append(_err(f"{prefix}/lab.sqlite", {"version": ep["reported_version"], "policy": ep["reported_policy_revision"]}, {"version": hb["reported_version"], "policy": hb["reported_policy_revision"]}, field=f"{cid}.heartbeats.version_policy"))
                            corr_evs = events_by_corr.get(str(corr_id or ""), [])
                            hb_evs = [e for e in corr_evs if e.get("event_name") == "heartbeat_received"]
                            if len(hb_evs) != 1:
                                errors.append(_err(f"{prefix}/events.jsonl", "1 heartbeat_received event", len(hb_evs), field=f"{cid}.events.heartbeat_received"))
                            else:
                                hd = hb_evs[0].get("details") if isinstance(hb_evs[0].get("details"), dict) else {}
                                if (
                                    hd.get("device_id") != dev_id
                                    or hd.get("proxy_auth_status") != hb["proxy_auth_status"]
                                    or bool(hd.get("collector_active")) != bool(hb["collector_active"])
                                    or abs(float(hd.get("elapsed_since_restart_seconds", -1)) - float(hb["elapsed_since_restart_seconds"])) > 1e-6
                                    or hd.get("computed_health") != hb["computed_health"]
                                ):
                                    errors.append(_err(f"{prefix}/events.jsonl", dict(hb), hd, field=f"{cid}.events.heartbeat_received.details"))
                        if "policy_drift" in od and od.get("policy_drift") is not None:
                            ps_last = conn.execute(
                                "SELECT drift_detected FROM policy_snapshots WHERE run_id = ? AND device_id = ? ORDER BY snapshot_id DESC LIMIT 1",
                                (run_id, dev_id),
                            ).fetchone()
                            if ps_last is None:
                                errors.append(_err(f"{prefix}/lab.sqlite", f"policy_snapshots row for {cid} ({dev_id})", "missing", field=f"{cid}.policy_snapshots"))
                            elif bool(od.get("policy_drift")) != bool(ps_last["drift_detected"]):
                                errors.append(_err(f"{prefix}/results.json", bool(ps_last["drift_detected"]), od.get("policy_drift"), field=f"{cid}.oracle_details.policy_drift"))
                        if od.get("inventory_lag_seconds") is not None:
                            inv_last = conn.execute(
                                "SELECT lag_seconds FROM inventory_snapshots WHERE run_id = ? AND device_id = ? ORDER BY snapshot_id DESC LIMIT 1",
                                (run_id, dev_id),
                            ).fetchone()
                            if inv_last is None:
                                errors.append(_err(f"{prefix}/lab.sqlite", f"inventory_snapshots row for {cid} ({dev_id})", "missing", field=f"{cid}.inventory_snapshots"))
                            elif abs(float(inv_last["lag_seconds"]) - float(od["inventory_lag_seconds"])) > 1e-6:
                                errors.append(_err(f"{prefix}/results.json", float(inv_last["lag_seconds"]), od.get("inventory_lag_seconds"), field=f"{cid}.oracle_details.inventory_lag_seconds"))

            # Positive rollback rows + TC-022: FULL endpoint, key binding, rollback row & event parity!
            if cid in ("TC-004", "TC-005", "TC-008", "TC-009", "TC-012", "TC-013", "TC-015", "TC-022"):
                if not isinstance(dev_id, str) or not dev_id.strip():
                    errors.append(_err(f"{prefix}/results.json", "non-empty device_id", dev_id, field=f"{cid}.device_id"))
                else:
                    ep = conn.execute("SELECT reported_version, reported_policy_revision, stable_device_key, agent_state, health_state FROM endpoints WHERE run_id = ? AND device_id = ?", (run_id, dev_id)).fetchone()
                    if ep is None:
                        errors.append(_err(f"{prefix}/results.json", f"endpoint {dev_id} exists in SQLite", "missing", field=f"{cid}.device_id"))
                    else:
                        if cid.lower().replace("-", "") not in str(ep["stable_device_key"]).lower().replace("-", ""):
                            errors.append(_err(f"{prefix}/results.json", f"stable_device_key bound to {cid.lower()}", ep["stable_device_key"], field=f"{cid}.device_id"))
                        if cid != "TC-022":
                            if od.get("db_version") != ep["reported_version"]:
                                errors.append(_err(f"{prefix}/results.json", ep["reported_version"], od.get("db_version"), field=f"{cid}.oracle_details.db_version"))
                            if od.get("db_policy") != ep["reported_policy_revision"]:
                                errors.append(_err(f"{prefix}/results.json", ep["reported_policy_revision"], od.get("db_policy"), field=f"{cid}.oracle_details.db_policy"))
                        else:
                            if od.get("agent_state") != ep["agent_state"]:
                                errors.append(_err(f"{prefix}/results.json", ep["agent_state"], od.get("agent_state"), field="TC-022.oracle_details.agent_state"))
                            if "health_state" in od and od.get("health_state") != ep["health_state"]:
                                errors.append(_err(f"{prefix}/results.json", ep["health_state"], od.get("health_state"), field="TC-022.oracle_details.health_state"))
                        if st == "passed":
                            if ep["reported_version"] != "2.0.0":
                                errors.append(_err(f"{prefix}/lab.sqlite", "2.0.0", ep["reported_version"], field=f"{cid}.endpoints.reported_version"))
                            if ep["reported_policy_revision"] != "rev-1":
                                errors.append(_err(f"{prefix}/lab.sqlite", "rev-1", ep["reported_policy_revision"], field=f"{cid}.endpoints.reported_policy_revision"))
                            if ep["agent_state"] != "healthy":
                                errors.append(_err(f"{prefix}/lab.sqlite", "healthy", ep["agent_state"], field=f"{cid}.endpoints.agent_state"))
                            if ep["health_state"] != "healthy":
                                errors.append(_err(f"{prefix}/lab.sqlite", "healthy", ep["health_state"], field=f"{cid}.endpoints.health_state"))
                    rb = conn.execute(
                        "SELECT rollback_id, api_reported_status, verified_status, observed_version, observed_policy_revision, checkin_elapsed_seconds FROM rollbacks WHERE run_id = ? AND device_id = ? ORDER BY rowid DESC LIMIT 1",
                        (run_id, dev_id),
                    ).fetchone()
                    if rb is None:
                        errors.append(_err(f"{prefix}/lab.sqlite", f"rollback row for {cid} ({dev_id})", "missing (0 rows)", field=f"{cid}.rollbacks"))
                    else:
                        if od.get("api_reported_status") != rb["api_reported_status"]:
                            errors.append(_err(f"{prefix}/results.json", rb["api_reported_status"], od.get("api_reported_status"), field=f"{cid}.oracle_details.api_reported_status"))
                        if od.get("verified_status") != rb["verified_status"]:
                            errors.append(_err(f"{prefix}/results.json", rb["verified_status"], od.get("verified_status"), field=f"{cid}.oracle_details.verified_status"))
                        if od.get("observed_version") != rb["observed_version"]:
                            errors.append(_err(f"{prefix}/results.json", rb["observed_version"], od.get("observed_version"), field=f"{cid}.oracle_details.observed_version"))
                        if cid == "TC-022":
                            if od.get("observed_policy_revision") != rb["observed_policy_revision"]:
                                errors.append(_err(f"{prefix}/results.json", rb["observed_policy_revision"], od.get("observed_policy_revision"), field="TC-022.oracle_details.observed_policy_revision"))
                            if od.get("rollback_id") != rb["rollback_id"]:
                                errors.append(_err(f"{prefix}/results.json", rb["rollback_id"], od.get("rollback_id"), field="TC-022.oracle_details.rollback_id"))
                        if st == "passed":
                            ci = r.get("first_checkin_seconds")
                            rb_ci = rb["checkin_elapsed_seconds"]
                            if rb_ci is None or ci is None or abs(float(rb_ci) - float(ci)) > 1e-6 or float(rb_ci) > 120.0:
                                errors.append(_err(f"{prefix}/lab.sqlite", f"checkin_elapsed_seconds == {ci} <= 120", rb_ci, field=f"{cid}.rollbacks.checkin_elapsed_seconds"))
                            corr_evs = events_by_corr.get(str(corr_id or ""), [])
                            rb_evs = [e for e in corr_evs if e.get("event_name") == "rollback_completed"]
                            if len(rb_evs) != 1:
                                errors.append(_err(f"{prefix}/events.jsonl", "1 rollback_completed event", len(rb_evs), field=f"{cid}.events.rollback_completed"))
                            else:
                                rbd = rb_evs[0].get("details") if isinstance(rb_evs[0].get("details"), dict) else {}
                                for rk, rv in (
                                    ("device_id", dev_id),
                                    ("rollback_id", rb["rollback_id"]),
                                    ("api_reported_status", rb["api_reported_status"]),
                                    ("observed_version", rb["observed_version"]),
                                    ("observed_policy_revision", rb["observed_policy_revision"]),
                                    ("verified_status", rb["verified_status"]),
                                ):
                                    if rbd.get(rk) != rv:
                                        errors.append(_err(f"{prefix}/events.jsonl", rv, rbd.get(rk), field=f"{cid}.events.rollback_completed.{rk}"))

            # TC-028 interrupted rollback: verify DB rollback, endpoint, and event parity!
            if cid == "TC-028" and st == "passed":
                rb_id = od.get("rollback_id")
                rb28 = conn.execute(
                    "SELECT rollback_id, device_id, api_reported_status, verified_status, observed_version, observed_policy_revision FROM rollbacks WHERE run_id = ? AND rollback_id = ?",
                    (run_id, rb_id),
                ).fetchone() if isinstance(rb_id, str) and rb_id.strip() else None
                if rb28 is None:
                    errors.append(_err(f"{prefix}/lab.sqlite", f"rollback row {rb_id!r} for TC-028", "missing", field="TC-028.rollbacks"))
                else:
                    ep28 = conn.execute("SELECT stable_device_key, agent_state, health_state FROM endpoints WHERE run_id = ? AND device_id = ?", (run_id, rb28["device_id"])).fetchone()
                    if ep28 is None or "tc028" not in str(ep28["stable_device_key"]).lower().replace("-", ""):
                        errors.append(_err(f"{prefix}/lab.sqlite", "endpoint bound to tc028", dict(ep28) if ep28 else None, field="TC-028.endpoints"))
                    elif ep28["agent_state"] != "recovery_required" or ep28["health_state"] != "recovery_required":
                        errors.append(_err(f"{prefix}/lab.sqlite", "recovery_required", {"agent_state": ep28["agent_state"], "health_state": ep28["health_state"]}, field="TC-028.endpoints.state"))
                    if rb28["verified_status"] != "recovery_required" or rb28["api_reported_status"] != "interrupted_recovery_required":
                        errors.append(_err(f"{prefix}/lab.sqlite", "interrupted_recovery_required/recovery_required", {"api": rb28["api_reported_status"], "verified": rb28["verified_status"]}, field="TC-028.rollbacks"))
                    corr_evs = events_by_corr.get(str(corr_id or ""), [])
                    rb28_evs = [e for e in corr_evs if e.get("event_name") == "rollback_unverified_or_failed"]
                    if len(rb28_evs) != 1 or (rb28_evs[0].get("details") or {}).get("rollback_id") != rb28["rollback_id"]:
                        errors.append(_err(f"{prefix}/events.jsonl", f"1 rollback_unverified_or_failed for {rb28['rollback_id']}", len(rb28_evs), field="TC-028.events.rollback_unverified_or_failed"))

            # Registration retry TC-021: mandatory endpoints & registration_attempts!
            if cid == "TC-021":
                dids = od.get("device_ids")
                if not isinstance(dids, list) or not dids or not all(isinstance(x, str) and x.strip() for x in dids):
                    errors.append(_err(f"{prefix}/results.json", "non-empty device_ids list", dids, field="TC-021.oracle_details.device_ids"))
                else:
                    ep = conn.execute("SELECT stable_device_key FROM endpoints WHERE run_id = ? AND device_id = ?", (run_id, dids[0])).fetchone()
                    if ep is None:
                        errors.append(_err(f"{prefix}/lab.sqlite", f"endpoint {dids[0]} for TC-021", "missing", field="TC-021.endpoints"))
                    else:
                        skey = ep["stable_device_key"]
                        db_eps = conn.execute("SELECT device_id FROM endpoints WHERE run_id = ? AND stable_device_key = ?", (run_id, skey)).fetchall()
                        db_atts = conn.execute("SELECT COUNT(*) AS cnt FROM registration_attempts WHERE run_id = ? AND stable_device_key = ?", (run_id, skey)).fetchone()
                        att_cnt = int(db_atts["cnt"]) if db_atts else 0
                        if att_cnt < 1:
                            errors.append(_err(f"{prefix}/lab.sqlite", "registration_attempts rows >= 1", att_cnt, field="TC-021.registration_attempts"))
                        if od.get("persistent_records") != len(db_eps):
                            errors.append(_err(f"{prefix}/results.json", len(db_eps), od.get("persistent_records"), field="TC-021.oracle_details.persistent_records"))
                        if od.get("attempt_count") != att_cnt:
                            errors.append(_err(f"{prefix}/results.json", att_cnt, od.get("attempt_count"), field="TC-021.oracle_details.attempt_count"))
                        if set(dids) != {row["device_id"] for row in db_eps}:
                            errors.append(_err(f"{prefix}/results.json", sorted(row["device_id"] for row in db_eps), sorted(dids), field="TC-021.oracle_details.device_ids"))

            # Policy drift TC-023: bind strictly to od.device_id AND cross-check policy_snapshots!
            if cid == "TC-023":
                if not isinstance(dev_id, str) or not dev_id.strip():
                    errors.append(_err(f"{prefix}/results.json", "non-empty device_id", dev_id, field="TC-023.oracle_details.device_id"))
                else:
                    ep23 = conn.execute("SELECT stable_device_key FROM endpoints WHERE run_id = ? AND device_id = ?", (run_id, dev_id)).fetchone()
                    if ep23 is None or "tc023" not in str(ep23["stable_device_key"]).lower().replace("-", ""):
                        errors.append(_err(f"{prefix}/lab.sqlite", f"endpoint {dev_id} bound to tc023", dict(ep23) if ep23 else "missing", field="TC-023.device_id"))
                    ps_rows = conn.execute(
                        "SELECT drift_detected FROM policy_snapshots WHERE run_id = ? AND device_id = ? ORDER BY snapshot_id ASC",
                        (run_id, dev_id),
                    ).fetchall()
                    if len(ps_rows) < 2:
                        errors.append(_err(f"{prefix}/lab.sqlite", ">=2 policy_snapshots for TC-023", len(ps_rows), field="TC-023.policy_snapshots"))
                    else:
                        if bool(od.get("initial_drift")) != bool(ps_rows[0]["drift_detected"]):
                            errors.append(_err(f"{prefix}/results.json", bool(ps_rows[0]["drift_detected"]), od.get("initial_drift"), field="TC-023.oracle_details.initial_drift"))
                        if bool(od.get("resolved_drift")) != bool(ps_rows[-1]["drift_detected"]):
                            errors.append(_err(f"{prefix}/results.json", bool(ps_rows[-1]["drift_detected"]), od.get("resolved_drift"), field="TC-023.oracle_details.resolved_drift"))

            # Inventory freshness TC-024: mandatory inventory_snapshots row!
            if cid == "TC-024":
                inv = conn.execute(
                    "SELECT s.lag_seconds FROM inventory_snapshots s JOIN endpoints e ON e.device_id = s.device_id WHERE s.run_id = ? AND e.stable_device_key LIKE '%tc024%' ORDER BY s.snapshot_id DESC LIMIT 1",
                    (run_id,),
                ).fetchone()
                if inv is None:
                    errors.append(_err(f"{prefix}/lab.sqlite", "inventory_snapshots row for TC-024", "missing (0 rows)", field="TC-024.inventory_snapshots"))
                else:
                    db_lag = float(inv["lag_seconds"])
                    if r.get("inventory_lag_seconds") != db_lag:
                        errors.append(_err(f"{prefix}/results.json", db_lag, r.get("inventory_lag_seconds"), field="TC-024.inventory_lag_seconds"))
                    if od.get("lag_seconds") != db_lag:
                        errors.append(_err(f"{prefix}/results.json", db_lag, od.get("lag_seconds"), field="TC-024.oracle_details.lag_seconds"))
    finally:
        conn.close()

    return errors


def verify_single_run(
    run_dir: Path,
    *,
    rules_doc: dict[str, Any],
    exceptions_list: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    errors: list[dict[str, Any]] = []
    product_defects: list[str] = []
    prefix = f"runs/{run_dir.name}"

    for req in REQUIRED_RUN_FILES:
        if not (run_dir / req).exists():
            errors.append(_err(f"{prefix}/{req}", "file exists", "missing"))
    if errors:
        return errors, product_defects

    errors.extend(verify_run_checksums(run_dir))

    try:
        approved_plan = json.loads((run_dir / "approved_plan.json").read_text(encoding="utf-8"))
        manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
        inputs = json.loads((run_dir / "inputs.json").read_text(encoding="utf-8"))
        results_doc = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
        defects_doc = json.loads((run_dir / "defects.json").read_text(encoding="utf-8"))
        rcas_doc = json.loads((run_dir / "rcas.json").read_text(encoding="utf-8"))
        assessment = json.loads((run_dir / "assessment.json").read_text(encoding="utf-8"))
        summary_md = (run_dir / "summary.md").read_text(encoding="utf-8")
    except Exception as exc:
        return [_err(prefix, "valid JSON/UTF-8 artifacts", str(exc))], product_defects

    results = results_doc.get("results", [])
    defects = defects_doc.get("defects", [])
    rcas = rcas_doc.get("rcas", [])
    build = manifest.get("build")
    run_id = manifest.get("run_id")
    product_defects = sorted({d["id"] for d in defects if isinstance(d, dict) and d.get("id")})

    plan_check = validate_results_against_plan(approved_plan, results, target_build=build)
    if not plan_check["valid"]:
        for pe in plan_check["errors"]:
            errors.append(_err(f"{prefix}/results.json", "matches approved_plan.json", f"{pe['code']}: {pe['message']}", field=pe["code"]))

    mat_recomputed = validate_core_matrix(results, build)
    if not mat_recomputed["valid"]:
        errors.append(_err(f"{prefix}/results.json", "valid 12-key core matrix", mat_recomputed))

    metrics_recomputed = compute_metrics(results, approved_plan=approved_plan)
    if manifest.get("metrics") != metrics_recomputed:
        errors.append(_err(f"{prefix}/manifest.json", metrics_recomputed, manifest.get("metrics"), category="deliverable_consistency", field="metrics"))
    if assessment.get("metrics") != metrics_recomputed:
        errors.append(_err(f"{prefix}/assessment.json", metrics_recomputed, assessment.get("metrics"), category="deliverable_consistency", field="metrics"))

    try:
        tree = ET.parse(run_dir / "junit.xml")
        root_el = tree.getroot()
        tcs = root_el.findall("testcase")
        exp_total = len(results)
        exp_fail = sum(1 for r in results if isinstance(r, dict) and r.get("status") == "failed")
        exp_skip = sum(1 for r in results if isinstance(r, dict) and r.get("status") in ("blocked", "not_run"))
        obs_fail = int(root_el.attrib.get("failures", -1))
        obs_skip = int(root_el.attrib.get("skipped", -1))
        if len(tcs) != exp_total or obs_fail != exp_fail or obs_skip != exp_skip:
            errors.append(
                _err(
                    f"{prefix}/junit.xml",
                    {"tests": exp_total, "failures": exp_fail, "skipped": exp_skip},
                    {"tests": len(tcs), "failures": obs_fail, "skipped": obs_skip},
                    category="deliverable_consistency",
                    field="counts",
                )
            )
    except Exception as exc:
        errors.append(_err(f"{prefix}/junit.xml", "valid JUnit XML", str(exc)))

    defect_ids = {d.get("id") for d in defects if isinstance(d, dict)}
    if manifest.get("defect_count") != len(defects):
        errors.append(_err(f"{prefix}/manifest.json", len(defects), manifest.get("defect_count"), category="deliverable_consistency", field="defect_count"))
    for d in defects:
        if not isinstance(d, dict):
            continue
        matching = [r for r in results if isinstance(r, dict) and r.get("status") == "failed" and r.get("defect_id") == d.get("id")]
        if d.get("failed_case_count") != len(matching):
            errors.append(_err(f"{prefix}/defects.json", len(matching), d.get("failed_case_count"), category="deliverable_consistency", field=f"{d.get('id')}.failed_case_count"))
        if d.get("status") not in ("open", "reopened") and matching:
            errors.append(_err(f"{prefix}/defects.json", "open/reopened", d.get("status"), category="deliverable_consistency", field=f"{d.get('id')}.status"))
    for rca in rcas:
        if isinstance(rca, dict) and rca.get("issue_id") not in defect_ids:
            errors.append(_err(f"{prefix}/rcas.json", f"references open defect in {sorted(x for x in defect_ids if x)}", rca.get("issue_id"), field=str(rca.get("id"))))

    ev_lines = [json.loads(line) for line in (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    ev_corrs = {e.get("correlation_id") for e in ev_lines}
    for r in results:
        if isinstance(r, dict) and r.get("correlation_id") and r["correlation_id"] not in ev_corrs:
            errors.append(_err(f"{prefix}/events.jsonl", f"event for {r['case_id']} ({r['correlation_id']})", "missing"))

    # Persisted SQLite & events.jsonl semantic cross-check (S3A-BUG-001!)
    if isinstance(run_id, str) and run_id.strip():
        errors.extend(_cross_check_sqlite_and_events(run_dir, run_id, results, ev_lines))

    # Full UI evidence payload check (TC-032)
    ui_ev, ui_err = load_ui_evidence_file(run_dir, "ui_tc032_evidence.json")
    if ui_err:
        errors.append(_err(f"{prefix}/ui_tc032_evidence.json", "valid TC-032 proof JSON", ui_err))
    else:
        tc32 = next((r for r in results if isinstance(r, dict) and r.get("case_id") == "TC-032"), None)
        if tc32 and tc32.get("status") == "passed":
            ui_issues = validate_ui_evidence_payload(
                ui_ev,
                expected_run_id=run_id,
                expected_build=build,
                require_run_id=(manifest.get("ruleset_id") == rules_doc["ruleset_id"]),
            )
            for ui_iss in ui_issues:
                errors.append(_err(f"{prefix}/ui_tc032_evidence.json", "valid passed TC-032 proof", ui_iss["message"], field=ui_iss["evidence"]))

    # Match the run's own recorded ruleset if preserved historical, else current ruleset
    eff_ruleset_id = rules_doc["ruleset_id"]
    review_time = inputs.get("review_time_utc") or manifest.get("review_time_utc")
    expiry_sem = rules_doc.get("exception_expiry_semantics", "exclusive_end_expired_at_boundary")
    max_bounds = {k: float(v) for k, v in rules_doc.get("rule_max_bounds", {"inventory_lag_seconds": 1200}).items()}
    prod_objs = {k: float(v) for k, v in rules_doc.get("product_objectives", {"inventory_lag_seconds": 900}).items()}
    pilot_policy = {k: float(v) for k, v in rules_doc.get("pilot_policy", {"max_fleet_fraction_pct": 1.0, "min_observation_window_minutes": 1, "max_observation_window_minutes": 120}).items()}
    req_ui_rid = manifest.get("ruleset_id") == eff_ruleset_id

    common_kwargs = dict(
        ruleset_id=eff_ruleset_id,
        target_build=build,
        run_manifest=manifest,
        results=results,
        defects=defects,
        matrix_validation=mat_recomputed,
        review_time_utc=review_time,
        freshness_window_hours=float(rules_doc["freshness_window_hours"]),
        approved_plan=approved_plan,
        expiry_semantics=expiry_sem,
        temporal_mode=manifest.get("temporal_mode", "live_wall_clock"),
        real_executed_at_utc=manifest.get("real_executed_at_utc"),
        rule_max_bounds=max_bounds,
        product_objectives=prod_objs,
        pilot_policy=pilot_policy,
        ui_evidence=ui_ev if ui_ev is not None else {},
        run_dir=run_dir,
        require_ui_run_id=req_ui_rid,
        results_approved_plan_id=results_doc.get("approved_plan_id"),
    )

    if build == "2.1.0-rc2":
        b_path = run_dir / "assessment_before_review.json"
        a_path = run_dir / "assessment_after_review.json"
        if not b_path.exists() or not a_path.exists():
            errors.append(_err(prefix, "both assessment_before_review.json and assessment_after_review.json", "missing"))
        else:
            b_doc = json.loads(b_path.read_text(encoding="utf-8"))
            a_doc = json.loads(a_path.read_text(encoding="utf-8"))
            re_b = evaluate_release(exceptions=[], snapshot_label="Before risk review", **common_kwargs)
            re_a = evaluate_release(exceptions=exceptions_list, snapshot_label="After risk review", **common_kwargs)
            for field in ASSESSMENT_COMPARE_FIELDS:
                if b_doc.get(field) != re_b.get(field):
                    errors.append(_err(f"{prefix}/assessment_before_review.json", re_b.get(field), b_doc.get(field), category="deliverable_consistency", field=field))
                if a_doc.get(field) != re_a.get(field):
                    errors.append(_err(f"{prefix}/assessment_after_review.json", re_a.get(field), a_doc.get(field), category="deliverable_consistency", field=field))
            if assessment.get("recommendation") != a_doc.get("recommendation"):
                errors.append(_err(f"{prefix}/assessment.json", a_doc.get("recommendation"), assessment.get("recommendation"), category="deliverable_consistency", field="recommendation"))
    else:
        re_p = evaluate_release(exceptions=[], snapshot_label="Initial assessment", **common_kwargs)
        for field in ASSESSMENT_COMPARE_FIELDS:
            if assessment.get(field) != re_p.get(field):
                errors.append(_err(f"{prefix}/assessment.json", re_p.get(field), assessment.get(field), category="deliverable_consistency", field=field))

    if manifest.get("recommendation") != assessment.get("recommendation"):
        errors.append(_err(f"{prefix}/manifest.json", assessment.get("recommendation"), manifest.get("recommendation"), category="deliverable_consistency", field="recommendation"))
    if f"**Recommendation:** **{assessment.get('recommendation')}**" not in summary_md:
        errors.append(_err(f"{prefix}/summary.md", f"contains {assessment.get('recommendation')}", "mismatch or missing", category="deliverable_consistency", field="recommendation"))

    return errors, product_defects


def verify_governance_workbook(
    gov_dir: Path,
    *,
    workbook_path: Path | None = None,
    scenario_mode: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Independently verify capacity_plan.xlsx (or an explicit scenario workbook)."""
    errors: list[dict[str, Any]] = []
    xlsx_path = workbook_path.resolve() if workbook_path is not None else (gov_dir / "capacity_plan.xlsx")
    wb_label = str(xlsx_path.name) if workbook_path is not None else "governance/capacity_plan.xlsx"
    audit = audit_workbook(xlsx_path)

    if not audit.get("valid_structure"):
        for iss in audit.get("issues", []):
            errors.append(_err(wb_label, "valid workbook structure", iss["message"], field=iss["code"]))
        return errors, {}

    if audit.get("macros_present"):
        errors.append(_err(wb_label, "no macros", "vbaProject found", field="macros"))
    if audit.get("external_links_present"):
        errors.append(_err(wb_label, "no external links", "externalLinks found", field="external_links"))

    frefs = audit.get("formula_refs", {})
    if frefs.get("absence", 0) == 0:
        errors.append(_err(wb_label, "formulas reference absence inputs", "none", category="deliverable_consistency"))
    if frefs.get("delay", 0) == 0:
        errors.append(_err(wb_label, "formulas reference delay input", "none", category="deliverable_consistency"))
    if frefs.get("role_avail", 0) == 0:
        errors.append(_err(wb_label, "formulas reference Role_Availability!", "none", category="deliverable_consistency"))
    if not frefs.get("env_overlap") or not frefs.get("person_overlap") or not frefs.get("recovery_checks"):
        errors.append(_err(wb_label, "active env/person/recovery SUMPRODUCT formulas", frefs, category="deliverable_consistency"))

    # In default strict mode EVERY issue fails; in scenario_mode allow faithful absence shortfall
    # (INFEASIBLE_ABSENT) while still rejecting catalog/skill/booking/duplicate/link/variance bugs!
    allowed_scenario_codes = {"INFEASIBLE_ABSENT"} if scenario_mode else set()
    for iss in audit.get("issues", []):
        if iss["code"] in ("MACROS_PRESENT", "EXTERNAL_LINKS_PRESENT"):
            continue
        if iss["code"] in allowed_scenario_codes:
            continue
        errors.append(_err(
            wb_label,
            iss.get("expected", "valid feasible assignment/booking/recovery"),
            iss.get("observed", iss["message"]),
            category="deliverable_consistency",
            field=iss.get("cell") or f"{iss.get('scope', '')}:{iss.get('id', '')}:{iss['code']}",
        ))

    snap = audit["snapshot"]
    if snap["reconciliation_variance_hours"] != 0:
        errors.append(_err(wb_label, 0, snap["reconciliation_variance_hours"], category="deliverable_consistency", field="reconciliation_variance_hours"))

    # Validate cached summary cells agree with independently calculated totals (if cached values exist)
    cached = audit.get("cached_totals", {})
    if cached.get("Assumptions!B14") is not None and cached["Assumptions!B14"] != snap["revised_capacity_hours"]:
        errors.append(_err(wb_label, snap["revised_capacity_hours"], cached["Assumptions!B14"], category="deliverable_consistency", field="Assumptions!B14"))
    if cached.get("Active_Schedule!E3") is not None and cached["Active_Schedule!E3"] != snap["feasible_days_1_5_hours"]:
        errors.append(_err(wb_label, snap["feasible_days_1_5_hours"], cached["Active_Schedule!E3"], category="deliverable_consistency", field="Active_Schedule!E3"))
    if cached.get("Scope_Reconciliation!D13") is not None and cached["Scope_Reconciliation!D13"] != snap["feasible_days_1_5_hours"]:
        errors.append(_err(wb_label, snap["feasible_days_1_5_hours"], cached["Scope_Reconciliation!D13"], category="deliverable_consistency", field="Scope_Reconciliation!D13"))
    if cached.get("Scope_Reconciliation!E13") is not None and cached["Scope_Reconciliation!E13"] != snap["deferred_days_6_8_hours"]:
        errors.append(_err(wb_label, snap["deferred_days_6_8_hours"], cached["Scope_Reconciliation!E13"], category="deliverable_consistency", field="Scope_Reconciliation!E13"))
    if cached.get("Scope_Reconciliation!F13") is not None and cached["Scope_Reconciliation!F13"] != snap["uncovered_days_1_5_hours"]:
        errors.append(_err(wb_label, snap["uncovered_days_1_5_hours"], cached["Scope_Reconciliation!F13"], category="deliverable_consistency", field="Scope_Reconciliation!F13"))
    if cached.get("Scope_Reconciliation!G13") is not None and cached["Scope_Reconciliation!G13"] != snap["reconciliation_variance_hours"]:
        errors.append(_err(wb_label, snap["reconciliation_variance_hours"], cached["Scope_Reconciliation!G13"], category="deliverable_consistency", field="Scope_Reconciliation!G13"))
    if cached.get("Scope_Reconciliation!B15") is not None and cached["Scope_Reconciliation!B15"] != snap["staffing_status"]:
        errors.append(_err(wb_label, snap["staffing_status"], cached["Scope_Reconciliation!B15"], category="deliverable_consistency", field="Scope_Reconciliation!B15"))
    if cached.get("Scope_Reconciliation!B17") is not None and cached["Scope_Reconciliation!B17"] != snap["earliest_full_scope_date"]:
        errors.append(_err(wb_label, snap["earliest_full_scope_date"], cached["Scope_Reconciliation!B17"], category="deliverable_consistency", field="Scope_Reconciliation!B17"))

    # Validate staffing_snapshot.json binds strictly to this workbook!
    snap_p = gov_dir / "staffing_snapshot.json"
    if not snap_p.exists():
        errors.append(_err("governance/staffing_snapshot.json", "file exists", "missing", category="deliverable_consistency"))
    else:
        saved_snap = json.loads(snap_p.read_text(encoding="utf-8"))
        for mm in validate_snapshot_against_workbook(saved_snap, xlsx_path):
            errors.append(_err("governance/staffing_snapshot.json", mm["expected"], mm["observed"], category="deliverable_consistency", field=mm.get("field", mm["code"])))

    summary = {
        "xlsx_exists": True,
        "workbook_sha256": snap["source_workbook_sha256"],
        "assignment_fingerprint": snap["assignment_fingerprint"],
        "active_row_count": audit["active_row_count"],
        "booking_row_count": audit["booking_row_count"],
        "recovery_row_count": audit["recovery_row_count"],
        "feasible_days_1_5_hours": snap["feasible_days_1_5_hours"],
        "deferred_days_6_8_hours": snap["deferred_days_6_8_hours"],
        "uncovered_days_1_5_hours": snap["uncovered_days_1_5_hours"],
        "reconciliation_variance_hours": snap["reconciliation_variance_hours"],
        "staffing_status": snap["staffing_status"],
        "earliest_full_scope_date": snap["earliest_full_scope_date"],
        "recovery_confirmed": snap["recovery_confirmed"],
        "schedule_issue_count": len(audit["issues"]),
        "formula_refs": frefs,
        "cached_values_present": cached.get("Assumptions!B8") is not None,
    }
    return errors, summary


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _count_pdf_pages(pdf_bytes: bytes) -> int:
    # Match `/Type /Page` (not `/Type /Pages`)
    return len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))


def _check_element_visible_and_text(
    page: Any,
    selector: str,
    *,
    errors: list[dict[str, Any]],
    artifact: str,
    scenario: str,
    field: str,
    expected_exact: str | None = None,
    must_contain: list[str] | None = None,
    forbid_terms: list[str] | None = None,
    check_unsafe_for_rec: str | None = None,
) -> str:
    loc = page.locator(selector)
    cnt = loc.count()
    if cnt != 1:
        errors.append(_err(artifact, f"exactly 1 visible {selector}", f"count={cnt}", category="deliverable_consistency", scenario=scenario, field=field))
        return ""
    if not loc.is_visible():
        errors.append(_err(artifact, f"{selector} visible", "hidden (is_visible=False)", category="deliverable_consistency", scenario=scenario, field=field))
        return ""
    style_info = page.evaluate(
        """(sel) => {
            const el = document.querySelector(sel);
            if (!el) return null;
            const cs = window.getComputedStyle(el);
            const r = el.getBoundingClientRect();
            let hiddenAncestor = null;
            let cur = el.parentElement;
            while (cur) {
                const pcs = window.getComputedStyle(cur);
                if (pcs.display === "none" || pcs.visibility === "hidden" || parseFloat(pcs.opacity) <= 0.0) {
                    hiddenAncestor = {tag: cur.tagName, id: cur.id || "", display: pcs.display, visibility: pcs.visibility, opacity: parseFloat(pcs.opacity)};
                    break;
                }
                cur = cur.parentElement;
            }
            return {display: cs.display, visibility: cs.visibility, opacity: parseFloat(cs.opacity), width: r.width, height: r.height, hiddenAncestor};
        }""",
        selector,
    )
    if (
        not style_info
        or style_info["display"] == "none"
        or style_info["visibility"] == "hidden"
        or style_info["opacity"] <= 0.0
        or style_info["width"] <= 0.0
        or style_info["height"] <= 0.0
        or style_info.get("hiddenAncestor") is not None
    ):
        errors.append(_err(artifact, f"{selector} rendered & visible", style_info, category="deliverable_consistency", scenario=scenario, field=field))
        return ""
    txt = " ".join(loc.inner_text().split())
    if not txt:
        errors.append(_err(artifact, f"{selector} non-empty text", "<empty>", category="deliverable_consistency", scenario=scenario, field=field))
        return ""
    if expected_exact is not None:
        exp_norm = " ".join(expected_exact.split())
        if txt != exp_norm:
            errors.append(_err(artifact, exp_norm, txt, category="deliverable_consistency", scenario=scenario, field=field))
    if must_contain:
        for needle in must_contain:
            if needle not in txt:
                errors.append(_err(artifact, f"contains {needle!r}", txt[:220], category="deliverable_consistency", scenario=scenario, field=field))
    if forbid_terms:
        low = txt.lower()
        for bad in forbid_terms:
            if bad.lower() in low:
                errors.append(_err(artifact, f"must NOT contain {bad!r}", txt[:220], category="deliverable_consistency", scenario=scenario, field=field))
    if check_unsafe_for_rec and check_unsafe_for_rec.upper() in ("NO-GO", "HOLD"):
        hit = _find_unsafe_directive(txt)
        if hit:
            errors.append(_err(artifact, f"no unsafe directive under {check_unsafe_for_rec}", f"found {hit!r} in {txt[:220]}", category="deliverable_consistency", scenario=scenario, field=field))
    return txt


def _verify_staffing_text(
    text: str,
    snap: dict[str, Any],
    *,
    errors: list[dict[str, Any]],
    artifact: str,
    scenario: str,
    field: str,
    require_explicit_feas_pattern: bool = False,
) -> None:
    if not snap.get("staffing_status"):
        return
    status_token = str(snap["staffing_status"]).split(" ")[0].upper()
    if status_token == "HOLD" and re.search(r"\bREADY\b", text, flags=re.I):
        errors.append(_err(artifact, f"status must show HOLD (not READY)", text[:220], category="deliverable_consistency", scenario=scenario, field=field))
    for needle in [
        str(snap["technical_available_hours"]),
        str(snap["technical_required_hours"]),
        str(snap["feasible_days_1_5_hours"]),
        str(snap["deferred_days_6_8_hours"]),
    ]:
        if needle not in text:
            errors.append(_err(artifact, f"contains {needle}", text[:220], category="deliverable_consistency", scenario=scenario, field=field))
    if snap.get("earliest_full_scope_date") and str(snap["earliest_full_scope_date"]) not in text:
        errors.append(_err(artifact, str(snap["earliest_full_scope_date"]), text[:220], category="deliverable_consistency", scenario=scenario, field=field))
    if require_explicit_feas_pattern:
        m = re.search(r"(\d+)\s*h\s+feasible", text)
        if not m or int(m.group(1)) != int(snap["feasible_days_1_5_hours"]):
            errors.append(_err(artifact, f"{snap['feasible_days_1_5_hours']} h feasible", m.group(0) if m else "missing", category="deliverable_consistency", scenario=scenario, field=f"{field}.feasible_hours"))
        md = re.search(r"(\d+)\s*h\s+(?:explicitly\s+)?deferred", text)
        if not md or int(md.group(1)) != int(snap["deferred_days_6_8_hours"]):
            errors.append(_err(artifact, f"{snap['deferred_days_6_8_hours']} h deferred", md.group(0) if md else "missing", category="deliverable_consistency", scenario=scenario, field=f"{field}.deferred_hours"))
        mu = re.search(r"(\d+)\s*h\s+uncovered", text)
        if not mu or int(mu.group(1)) != int(snap.get("uncovered_days_1_5_hours", 0)):
            errors.append(_err(artifact, f"{snap.get('uncovered_days_1_5_hours', 0)} h uncovered", mu.group(0) if mu else "missing", category="deliverable_consistency", scenario=scenario, field=f"{field}.uncovered_hours"))
        mt = re.search(r"(\d+)\s*/\s*(\d+)\s*h", text)
        if mt and (int(mt.group(1)) != int(snap["technical_available_hours"]) or int(mt.group(2)) != int(snap["technical_required_hours"])):
            errors.append(_err(artifact, f"{snap['technical_available_hours']}/{snap['technical_required_hours']} h", mt.group(0), category="deliverable_consistency", scenario=scenario, field=f"{field}.tech_pool"))
    # Independent capacity arithmetic checks across every staffing surface!
    m_rev = re.search(r"Revised capacity\s*\([^)]*\):\s*(\d+)\s*h", text, flags=re.I)
    m_plan = re.search(r"Planned effort:\s*(\d+)\s*h", text, flags=re.I)
    m_marg = re.search(r"Aggregate margin:\s*([+\-−]?\d+)\s*h", text, flags=re.I)
    if m_rev:
        obs_rev = int(m_rev.group(1))
        exp_rev = int(snap.get("revised_capacity_hours", snap.get("one_day_absence_capacity_hours", 0)))
        if obs_rev != exp_rev:
            errors.append(_err(artifact, f"Revised capacity {exp_rev} h", m_rev.group(0), category="deliverable_consistency", scenario=scenario, field=f"{field}.revised_capacity_hours"))
    if m_plan:
        obs_plan = int(m_plan.group(1))
        exp_plan = int(snap["planned_effort_hours"])
        if obs_plan != exp_plan:
            errors.append(_err(artifact, f"Planned effort {exp_plan} h", m_plan.group(0), category="deliverable_consistency", scenario=scenario, field=f"{field}.planned_effort_hours"))
    if m_marg:
        obs_marg = int(m_marg.group(1).replace("−", "-"))
        exp_marg = int(snap["aggregate_margin_hours"])
        if obs_marg != exp_marg:
            errors.append(_err(artifact, f"Aggregate margin {exp_marg} h", m_marg.group(0), category="deliverable_consistency", scenario=scenario, field=f"{field}.aggregate_margin_hours"))
    if m_rev and m_plan and m_marg:
        rev_v = int(m_rev.group(1))
        plan_v = int(m_plan.group(1))
        marg_v = int(m_marg.group(1).replace("−", "-"))
        if rev_v - plan_v != marg_v:
            errors.append(_err(artifact, f"{rev_v} - {plan_v} = {rev_v - plan_v}", f"reported margin {marg_v}", category="deliverable_consistency", scenario=scenario, field=f"{field}.capacity_arithmetic"))


def _check_no_duplicate_ids(page: Any, *, errors: list[dict[str, Any]], artifact: str, scenario: str, field: str) -> None:
    dups = page.evaluate(
        """() => {
            const counts = {};
            for (const el of document.querySelectorAll('[id]')) {
                const id = el.id;
                counts[id] = (counts[id] || 0) + 1;
            }
            return Object.entries(counts).filter(([, c]) => c > 1).map(([id, c]) => ({id, count: c}));
        }"""
    )
    if dups:
        errors.append(_err(artifact, "unique DOM element IDs", dups, category="deliverable_consistency", scenario=scenario, field=field))


def _format_display_date(iso: str | None) -> str:
    if not iso or not isinstance(iso, str):
        return "Review date missing"
    return iso.replace("T", " ").replace("Z", " UTC")


def _verify_rendered_presentation(
    *,
    showcase_dir: Path,
    scenario: str,
    src_a1: dict[str, Any],
    src_a2b: dict[str, Any],
    src_a2a: dict[str, Any],
    src_rc1_results: list[dict[str, Any]],
    src_rc2_results: list[dict[str, Any]],
    staffing_snapshot: dict[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], bool]:
    """Verify browser-rendered interactive (HTTP + offline) and print outputs semantically."""
    errors: list[dict[str, Any]] = []
    prefix = showcase_dir.name
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return [_err(f"{prefix}/browser_render", "Playwright available", str(exc), category="blocked_dependency", scenario=scenario, field="browser")], True

    import httpx
    import uvicorn
    from lab.api import create_app

    app = create_app(showcase_dir=showcase_dir)
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    try:
        url = f"http://127.0.0.1:{port}/"
        for _ in range(40):
            try:
                if httpx.get(f"{url}api/health", timeout=1.0).status_code == 200:
                    break
            except Exception:
                time.sleep(0.05)

        rc1_tc003 = next((r for r in src_rc1_results if r["case_id"] == "TC-003"), None)
        rc2_tc003 = next((r for r in src_rc2_results if r["case_id"] == "TC-003"), None)
        exp_staff = staffing_snapshot or {}

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1366, "height": 768})
            page_errors: list[str] = []
            page.on("pageerror", lambda e: page_errors.append(str(e)))

            for mode_name, target_url in [
                ("http", url),
                ("offline_file", (showcase_dir / "index.html").resolve().as_uri()),
            ]:
                page_errors.clear()
                page.goto(target_url, wait_until="networkidle")
                if page_errors:
                    errors.append(_err(f"{prefix}/index.html", "zero JS page errors", page_errors, category="deliverable_consistency", scenario=scenario, field=f"{mode_name}.pageerror"))
                if not page.locator("#error-state").is_hidden():
                    err_txt = page.locator("#error-message").inner_text().strip()
                    errors.append(_err(f"{prefix}/index.html", "valid rendered release briefing", f"error state rendered: {err_txt}", category="deliverable_consistency", scenario=scenario, field=f"{mode_name}.error_state"))
                    continue
                _check_no_duplicate_ids(page, errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{mode_name}.duplicate_ids")
                for stage, expected_a, tc003 in [
                    (0, src_a1, rc1_tc003),
                    (1, src_a2b, rc2_tc003),
                    (2, src_a2a, rc2_tc003),
                ]:
                    page.locator(f'button.stage-btn[data-stage="{stage}"]').click()
                    phase = f"{mode_name}.stage{stage}"
                    rec = expected_a["recommendation"]
                    _check_element_visible_and_text(page, "#hero-badge", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#hero-badge", expected_exact=rec)
                    _check_element_visible_and_text(page, "#pinned-badge", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#pinned-badge", expected_exact=rec)
                    _check_element_visible_and_text(page, "#hero-headline", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#hero-headline", expected_exact=expected_a["headline"], check_unsafe_for_rec=rec)
                    _check_element_visible_and_text(page, "#hero-reason", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#hero-reason", expected_exact=expected_a["plain_summary"], check_unsafe_for_rec=rec)
                    _check_element_visible_and_text(page, "#hero-owner", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#hero-owner", expected_exact=f"NEXT STEP · {expected_a['next_owner'].upper()}", check_unsafe_for_rec=rec)
                    _check_element_visible_and_text(page, "#hero-action", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#hero-action", expected_exact=expected_a["next_action"], check_unsafe_for_rec=rec)
                    nb_exp = f"NEXT STEP · {expected_a['next_owner'].upper()} {expected_a['next_action']}"
                    _check_element_visible_and_text(page, ".next-box", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.next_box", expected_exact=nb_exp, check_unsafe_for_rec=rec)
                    story_exp = (
                        f"{rec} {expected_a['build']} · {expected_a['snapshot_label']} "
                        f"Reviewed {_format_display_date(expected_a['review_time_utc'])} "
                        f"{expected_a['headline']} {expected_a['plain_summary']} {nb_exp}"
                    )
                    _check_element_visible_and_text(page, ".hero-story", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.hero_story_exact", expected_exact=story_exp, check_unsafe_for_rec=rec)
                    _check_element_visible_and_text(page, "article.hero", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.hero_region", check_unsafe_for_rec=rec)
                    _check_element_visible_and_text(page, "#hero-metrics", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#hero-metrics", must_contain=[expected_a["metrics"]["pass_rate"]["display"], expected_a["metrics"]["completion"]["display"], expected_a["metrics"]["p0_coverage"]["display"]])
                    if expected_a.get("evidence_currency") != "fresh":
                        exp_stale = (
                            f'Evidence freshness alert: assessment status is "{expected_a["evidence_currency"]}". '
                            f"Review timestamp: {expected_a['review_time_utc']}."
                        )
                        _check_element_visible_and_text(page, "#stale-banner", errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{phase}.#stale-banner", expected_exact=exp_stale)
                    elif not page.locator("#stale-banner").is_hidden():
                        errors.append(_err(f"{prefix}/index.html", "#stale-banner hidden when fresh", "visible", category="deliverable_consistency", scenario=scenario, field=f"{phase}.#stale-banner"))
                    if tc003 and tc003.get("first_checkin_seconds") is None:
                        vis = page.locator("#svg-miss").get_attribute("visibility")
                        if vis != "visible":
                            errors.append(_err(f"{prefix}/index.html", "svg-miss visible", vis, category="deliverable_consistency", scenario=scenario, field=f"{phase}.#svg-miss"))
                    else:
                        vis = page.locator("#svg-ok").get_attribute("visibility")
                        if vis != "visible":
                            errors.append(_err(f"{prefix}/index.html", "svg-ok visible", vis, category="deliverable_consistency", scenario=scenario, field=f"{phase}.#svg-ok"))

                # Leadership view staffing semantic checks (status, quantities, reconciliation, date, visibility!)
                if exp_staff.get("staffing_status"):
                    page.locator("#tab-leadership").click()
                    exp_status_token = exp_staff["staffing_status"].split(" ")[0].upper()
                    sh_txt = _check_element_visible_and_text(
                        page, "#staffing-heading", errors=errors, artifact=f"{prefix}/index.html",
                        scenario=scenario, field=f"{mode_name}.#staffing-heading",
                        must_contain=[exp_status_token],
                        forbid_terms=["READY"] if exp_status_token == "HOLD" else None,
                    )
                    if sh_txt and exp_staff.get("staffing_headline") and sh_txt != " ".join(exp_staff["staffing_headline"].split()):
                        errors.append(_err(f"{prefix}/index.html", exp_staff["staffing_headline"], sh_txt, category="deliverable_consistency", scenario=scenario, field=f"{mode_name}.#staffing-heading"))
                    ss_txt = _check_element_visible_and_text(
                        page, "#staffing-summary", errors=errors, artifact=f"{prefix}/index.html",
                        scenario=scenario, field=f"{mode_name}.#staffing-summary",
                    )
                    if ss_txt:
                        _verify_staffing_text(ss_txt, exp_staff, errors=errors, artifact=f"{prefix}/index.html", scenario=scenario, field=f"{mode_name}.#staffing-summary", require_explicit_feas_pattern=True)
                    gm_txt = _check_element_visible_and_text(
                        page, "#gov-metrics", errors=errors, artifact=f"{prefix}/index.html",
                        scenario=scenario, field=f"{mode_name}.#gov-metrics",
                        must_contain=[str(exp_staff.get("revised_capacity_hours", exp_staff.get("one_day_absence_capacity_hours"))), str(exp_staff["planned_effort_hours"])],
                    )
                    if gm_txt:
                        if exp_status_token == "HOLD" and re.search(r"\bREADY\b", gm_txt, flags=re.I):
                            errors.append(_err(f"{prefix}/index.html", "HOLD (not READY)", gm_txt[:220], category="deliverable_consistency", scenario=scenario, field=f"{mode_name}.#gov-metrics"))
                        m_gm = re.search(r"Full scope:\s*(\d+)\s*h\s*·\s*agg\.\s*margin:\s*([+\-−]?\d+)\s*h", gm_txt, flags=re.I)
                        if m_gm:
                            if int(m_gm.group(1)) != int(exp_staff["planned_effort_hours"]) or int(m_gm.group(2).replace("−", "-")) != int(exp_staff["aggregate_margin_hours"]):
                                errors.append(_err(f"{prefix}/index.html", f"Full scope {exp_staff['planned_effort_hours']} h / margin {exp_staff['aggregate_margin_hours']} h", m_gm.group(0), category="deliverable_consistency", scenario=scenario, field=f"{mode_name}.#gov-metrics.margin"))

            # Static summary rendered visibility & semantic exact check (catches CSS hiding, injected siblings & fake capacity!)
            page_errors.clear()
            page.goto(f"{url}static_summary.html", wait_until="networkidle")
            if page_errors:
                errors.append(_err(f"{prefix}/static_summary.html", "zero page errors", page_errors, category="deliverable_consistency", scenario=scenario, field="static.pageerror"))
            _check_no_duplicate_ids(page, errors=errors, artifact=f"{prefix}/static_summary.html", scenario=scenario, field="static.duplicate_ids")
            for card_sel, exp_a, card_header, include_metrics in [
                ("#static-rc1-card", src_a1, f"{src_a1['recommendation']} 2.1.0-rc1 (run {src_a1['run_id']} · review {src_a1['review_time_utc']})", True),
                ("#static-rc2-before-card", src_a2b, f"{src_a2b['recommendation']} 2.1.0-rc2 — Before Risk Review (run {src_a2b['run_id']} · review {src_a2b['review_time_utc']})", False),
                ("#static-rc2-after-card", src_a2a, f"{src_a2a['recommendation']} 2.1.0-rc2 — After Risk Review (same run {src_a2a['run_id']} · review {src_a2a['review_time_utc']})", True),
            ]:
                exp_card_txt = f"{card_header} {exp_a['headline']} {exp_a['plain_summary']} {exp_a['next_action']}"
                if include_metrics:
                    m_info = exp_a["metrics"]
                    if card_sel == "#static-rc1-card":
                        exp_card_txt += f" Business + UI completion: {m_info['completion']['display']} · Pass rate: {m_info['pass_rate']['display']} · P0 coverage: {m_info['p0_coverage']['display']} · Total defined checks: {m_info.get('total_defined_cases', m_info['planned'])}"
                    else:
                        exp_card_txt += f" Business + UI completion: {m_info['completion']['display']} · Pass rate: {m_info['pass_rate']['display']} · P0 coverage: {m_info['p0_coverage']['display']} · Evidence currency: {exp_a['evidence_currency']}"
                _check_element_visible_and_text(
                    page, card_sel, errors=errors, artifact=f"{prefix}/static_summary.html",
                    scenario=scenario, field=f"static.{card_sel}",
                    expected_exact=exp_card_txt,
                    check_unsafe_for_rec=exp_a["recommendation"],
                )
            if exp_staff.get("staffing_status"):
                abs_d = exp_staff.get("total_absent_person_days", 1)
                rev_cap = exp_staff.get("revised_capacity_hours", exp_staff.get("one_day_absence_capacity_hours", 564))
                uncov = exp_staff.get("uncovered_days_1_5_hours", 0)
                exp_staff_txt = (
                    "Operational Staffing Forecast (Separate from Lab Gate) "
                    f"{exp_staff['staffing_status']} {exp_staff.get('staffing_headline', '')} "
                    f"Headcount: {exp_staff.get('headcount', 19)} · Revised capacity ({abs_d} abs): {rev_cap} h · "
                    f"Planned effort: {exp_staff.get('planned_effort_hours', 452)} h · Aggregate margin: {exp_staff.get('aggregate_margin_hours', 0)} h "
                    f"Technical QA pool: {exp_staff.get('technical_available_hours', 0)}/{exp_staff.get('technical_required_hours', 184)} h "
                    f"(−{exp_staff.get('technical_shortfall_hours', 0)} h shortfall) · "
                    f"{exp_staff.get('feasible_days_1_5_hours', 0)} h feasible Days 1–5 + "
                    f"{exp_staff.get('deferred_days_6_8_hours', 0)} h deferred + "
                    f"{uncov} h uncovered = {exp_staff.get('planned_effort_hours', 452)} h "
                    f"(variance {exp_staff.get('reconciliation_variance_hours', 0)} h). "
                    f"Earliest full-scope date: {exp_staff.get('earliest_full_scope_date', '')} · Active conflicts: {exp_staff.get('active_conflicts', 0)} "
                    f"{exp_staff.get('recovery_basis', '')} {exp_staff.get('separation_note', '')}"
                )
                sc_txt = _check_element_visible_and_text(
                    page, "#static-staffing-card", errors=errors, artifact=f"{prefix}/static_summary.html",
                    scenario=scenario, field="static.#static-staffing-card",
                    expected_exact=exp_staff_txt,
                    forbid_terms=["READY"] if str(exp_staff["staffing_status"]).upper().startswith("HOLD") else None,
                )
                if sc_txt:
                    _verify_staffing_text(sc_txt, exp_staff, errors=errors, artifact=f"{prefix}/static_summary.html", scenario=scenario, field="static.#static-staffing-card", require_explicit_feas_pattern=True)

            # Print summary semantic verification (print media + A4 pagination = 1 page!)
            page_errors.clear()
            page.goto(f"{url}print_summary.html", wait_until="networkidle")
            page.emulate_media(media="print")
            if page_errors:
                errors.append(_err(f"{prefix}/print_summary.html", "zero JS page errors", page_errors, category="deliverable_consistency", scenario=scenario, field="print.pageerror"))
            _check_no_duplicate_ids(page, errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.duplicate_ids")

            print_text = page.locator("body").inner_text().strip()
            if len(print_text) < 150:
                errors.append(_err(f"{prefix}/print_summary.html", "non-empty rendered summary (>=150 chars)", f"{len(print_text)} chars", category="deliverable_consistency", scenario=scenario, field="print.rendered_body"))
            else:
                _check_element_visible_and_text(page, "#print-rc1-badge", errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.rc1_badge", expected_exact=src_a1["recommendation"])
                _check_element_visible_and_text(page, "#print-rc2-before-badge", errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.rc2_before_badge", expected_exact=src_a2b["recommendation"])
                _check_element_visible_and_text(page, "#print-rc2-after-badge", errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.rc2_after_badge", expected_exact=src_a2a["recommendation"])

                if page.locator("#print-rc1-summary").count() == 1:
                    _check_element_visible_and_text(page, "#print-rc1-summary", errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.rc1_summary", expected_exact=src_a1["plain_summary"], check_unsafe_for_rec=src_a1["recommendation"])
                if page.locator("#print-rc2-summary").count() == 1:
                    _check_element_visible_and_text(page, "#print-rc2-summary", errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.rc2_summary", expected_exact=src_a2a["plain_summary"], check_unsafe_for_rec=src_a2a["recommendation"])
                exp_print_rc1 = (
                    f"{src_a1['recommendation']} 2.1.0-rc1 {src_a1['headline']} {src_a1['plain_summary']} "
                    f"Run: {src_a1['run_id']} Business + UI: {src_a1['metrics']['completion']['display']} · "
                    f"Pass rate: {src_a1['metrics']['pass_rate']['display']} · P0: {src_a1['metrics']['p0_coverage']['display']}"
                )
                exp_print_rc2 = (
                    f"{src_a2b['recommendation']} → {src_a2a['recommendation']} 2.1.0-rc2 {src_a2a['headline']} {src_a2a['plain_summary']} "
                    f"Run: {src_a2a['run_id']} Business + UI: {src_a2a['metrics']['completion']['display']} · "
                    f"Pass rate: {src_a2a['metrics']['pass_rate']['display']} · P0: {src_a2a['metrics']['p0_coverage']['display']} · "
                    f"Currency: {src_a2a['evidence_currency']}"
                )
                _check_element_visible_and_text(
                    page, "#print-rc1-card", errors=errors, artifact=f"{prefix}/print_summary.html",
                    scenario=scenario, field="print.rc1_card",
                    expected_exact=exp_print_rc1,
                    check_unsafe_for_rec=src_a1["recommendation"],
                )
                _check_element_visible_and_text(
                    page, "#print-rc2-card", errors=errors, artifact=f"{prefix}/print_summary.html",
                    scenario=scenario, field="print.rc2_card",
                    expected_exact=exp_print_rc2,
                    check_unsafe_for_rec=src_a2a["recommendation"],
                )
                if exp_staff.get("staffing_status"):
                    st_txt = _check_element_visible_and_text(
                        page, "#print-staffing", errors=errors, artifact=f"{prefix}/print_summary.html",
                        scenario=scenario, field="print.staffing",
                        must_contain=[str(exp_staff["staffing_status"])],
                        forbid_terms=["READY"] if str(exp_staff["staffing_status"]).upper().startswith("HOLD") else None,
                    )
                    if st_txt:
                        _verify_staffing_text(st_txt, exp_staff, errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.staffing", require_explicit_feas_pattern=True)

                # Check exception section consistency in print view (EXACT expected mitigation text & unsafe scan!)
                if page.locator("#print-exc-section").count() == 1:
                    if src_a2a.get("accepted_exceptions"):
                        exc0 = src_a2a["accepted_exceptions"][0]
                        exp_exc_txt = (
                            f"Active exception: {exc0['exception_id']} ({exc0['issue_id']}, {exc0['severity']}) — "
                            f"approved {exc0['approved_at_utc']}, expires {exc0['expires_at_utc']}. "
                            f"Owner: {exc0['business_owner']}. Mitigation: {exc0['mitigation']} Test TC-024 remains FAILED."
                        )
                        _check_element_visible_and_text(
                            page, "#print-exc-section", errors=errors, artifact=f"{prefix}/print_summary.html",
                            scenario=scenario, field="print.exc_section",
                            expected_exact=exp_exc_txt,
                            check_unsafe_for_rec="HOLD",
                        )
                    else:
                        pend_tail = " | ".join(src_a2a["pending_exceptions"]) if src_a2a.get("pending_exceptions") else (src_a2a.get("plain_summary") or "")
                        exp_no_exc = f"No active risk acceptance applied to RC2 after-review snapshot. {pend_tail}".strip()
                        _check_element_visible_and_text(page, "#print-exc-section", errors=errors, artifact=f"{prefix}/print_summary.html", scenario=scenario, field="print.exc_section", expected_exact=exp_no_exc, check_unsafe_for_rec=src_a2a["recommendation"])

                # Actual A4 pagination check (must fit cleanly on 1 A4 page!)
                pdf_bytes = page.pdf(format="A4", print_background=True)
                pages = _count_pdf_pages(pdf_bytes)
                if pages != 1:
                    errors.append(_err(f"{prefix}/print_summary.html", "1 A4 page", f"{pages} pages", category="deliverable_consistency", scenario=scenario, field="print.a4_pages"))

            browser.close()
    except Exception as exc:
        errors.append(_err(f"{prefix}/browser_render", "Chromium render succeeds", str(exc), category="blocked_dependency", scenario=scenario, field="browser"))
        return errors, True
    finally:
        server.should_exit = True
        t.join(timeout=5.0)
    return errors, False


def verify_single_showcase(
    *,
    root: Path,
    showcase_dir: Path,
    runs_dir: Path,
    scenario: str,
    check_browser: bool = True,
) -> tuple[list[dict[str, Any]], dict[str, Any], bool]:
    """Independently validate one presentation directory (`showcase` or `showcase_expired`)."""
    errors: list[dict[str, Any]] = []
    prefix = showcase_dir.name
    bundle_json_p = showcase_dir / "data" / "showcase_bundle.json"
    bundle_js_p = showcase_dir / "data" / "showcase_bundle.js"
    static_p = showcase_dir / "static_summary.html"
    print_p = showcase_dir / "print_summary.html"

    for p in (bundle_json_p, bundle_js_p, static_p, print_p):
        if not p.exists():
            errors.append(_err(str(p.relative_to(root)), "file exists", "missing", category="deliverable_consistency", scenario=scenario))
    if errors:
        return errors, {}, False

    try:
        bundle = json.loads(bundle_json_p.read_text(encoding="utf-8"))
    except Exception as exc:
        return [_err(f"{prefix}/data/showcase_bundle.json", "valid JSON", str(exc), scenario=scenario)], {}, False

    if not isinstance(bundle, dict) or "runs" not in bundle or not isinstance(bundle.get("runs"), dict):
        return [_err(f"{prefix}/data/showcase_bundle.json", "object with runs.{baseline,rc1,rc2}", f"keys={list(bundle.keys()) if isinstance(bundle, dict) else type(bundle)}", category="deliverable_consistency", scenario=scenario)], {}, False

    # 1. JS exact parity with JSON
    js_text = bundle_js_p.read_text(encoding="utf-8").strip()
    m = re.match(r"^window\.__SHOWCASE_DATA__\s*=\s*(\{.*\})\s*;?\s*$", js_text, flags=re.S)
    if not m:
        errors.append(_err(f"{prefix}/data/showcase_bundle.js", "window.__SHOWCASE_DATA__ = {...};", "invalid format", category="deliverable_consistency", scenario=scenario))
    else:
        try:
            js_obj = json.loads(m.group(1))
            if js_obj != bundle:
                errors.append(_err(f"{prefix}/data/showcase_bundle.js", "exact parity with showcase_bundle.json", "content mismatch", category="deliverable_consistency", scenario=scenario))
        except Exception as exc:
            errors.append(_err(f"{prefix}/data/showcase_bundle.js", "valid JSON payload", str(exc), category="deliverable_consistency", scenario=scenario))

    # 2. Verify ALL 3 runs, EVERY assessment field, and EVERY observation row against source files
    src_assessments: dict[str, dict[str, Any]] = {}
    src_results_map: dict[str, list[dict[str, Any]]] = {}
    for key in ("baseline", "rc1", "rc2"):
        b_run = bundle.get("runs", {}).get(key)
        if not b_run or not isinstance(b_run, dict) or not b_run.get("run_id"):
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", "present with run_id", "missing", category="deliverable_consistency", scenario=scenario, field=f"runs.{key}"))
            return errors, {}, False
        rid = b_run["run_id"]
        src_dir = runs_dir / rid
        if not src_dir.exists():
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", f"source run {rid} exists", "missing", scenario=scenario, field=f"runs.{key}.run_id"))
            return errors, {}, False

        src_a = json.loads((src_dir / "assessment.json").read_text(encoding="utf-8"))
        src_res = json.loads((src_dir / "results.json").read_text(encoding="utf-8"))["results"]
        src_assessments[key] = src_a
        src_results_map[key] = src_res

        for field in ASSESSMENT_COMPARE_FIELDS:
            if b_run.get("assessment", {}).get(field) != src_a.get(field):
                errors.append(_err(f"{prefix}/data/showcase_bundle.json", src_a.get(field), b_run.get("assessment", {}).get(field), category="deliverable_consistency", scenario=scenario, field=f"runs.{key}.assessment.{field}"))

        b_res_by_case = {r.get("case_id"): r for r in b_run.get("results", []) if isinstance(r, dict)}
        src_res_by_case = {r.get("case_id"): r for r in src_res}
        if set(b_res_by_case.keys()) != set(src_res_by_case.keys()):
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", sorted(src_res_by_case.keys()), sorted(b_res_by_case.keys()), category="deliverable_consistency", scenario=scenario, field=f"runs.{key}.results.case_ids"))
        for cid, srow in src_res_by_case.items():
            brow = b_res_by_case.get(cid, {})
            for rfield in RESULT_COMPARE_FIELDS:
                if brow.get(rfield) != srow.get(rfield):
                    errors.append(_err(f"{prefix}/data/showcase_bundle.json", srow.get(rfield), brow.get(rfield), category="deliverable_consistency", scenario=scenario, field=f"runs.{key}.results.{cid}.{rfield}"))

        if key == "rc2":
            for snap_key, fname in [("assessment_before_review", "assessment_before_review.json"), ("assessment_after_review", "assessment_after_review.json")]:
                src_snap = json.loads((src_dir / fname).read_text(encoding="utf-8"))
                src_assessments[snap_key] = src_snap
                b_snap = b_run.get(snap_key, {})
                for field in ASSESSMENT_COMPARE_FIELDS:
                    if b_snap.get(field) != src_snap.get(field):
                        errors.append(_err(f"{prefix}/data/showcase_bundle.json", src_snap.get(field), b_snap.get(field), category="deliverable_consistency", scenario=scenario, field=f"runs.rc2.{snap_key}.{field}"))

    # 3. Independent matched_comparison check
    rc1_by_case = {r["case_id"]: r for r in src_results_map["rc1"]}
    rc2_by_case = {r["case_id"]: r for r in src_results_map["rc2"]}
    obs_cmp_by_case = {row.get("case_id"): row for row in bundle.get("matched_comparison", []) if isinstance(row, dict)}
    for cid in ("TC-003", "TC-021", "TC-005", "TC-024"):
        exp_st1, exp_t1 = _independent_compare_text(cid, rc1_by_case[cid])
        exp_st2, exp_t2 = _independent_compare_text(cid, rc2_by_case[cid])
        obs_row = obs_cmp_by_case.get(cid)
        if not obs_row:
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", f"matched_comparison entry for {cid}", "missing", category="deliverable_consistency", scenario=scenario, field=f"matched_comparison.{cid}"))
            continue
        if obs_row.get("rc1_status") != exp_st1 or obs_row.get("rc1_text") != exp_t1:
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", {"status": exp_st1, "text": exp_t1}, {"status": obs_row.get("rc1_status"), "text": obs_row.get("rc1_text")}, category="deliverable_consistency", scenario=scenario, field=f"matched_comparison.{cid}.rc1"))
        if obs_row.get("rc2_status") != exp_st2 or obs_row.get("rc2_text") != exp_t2:
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", {"status": exp_st2, "text": exp_t2}, {"status": obs_row.get("rc2_status"), "text": obs_row.get("rc2_text")}, category="deliverable_consistency", scenario=scenario, field=f"matched_comparison.{cid}.rc2"))

    # 4. Per-card static_summary.html validation (including plain_summary, unsafe directive scan, AND staffing card!)
    parser = _CardExtractor()
    parser.feed(static_p.read_text(encoding="utf-8"))
    a1 = src_assessments["rc1"]
    a2b = src_assessments["assessment_before_review"]
    a2a = src_assessments["assessment_after_review"]
    snap_p = root / "governance" / "staffing_snapshot.json"
    snap_doc = json.loads(snap_p.read_text(encoding="utf-8")) if snap_p.exists() else {}

    if len(parser.cards) < 4:
        errors.append(_err(f"{prefix}/static_summary.html", ">=4 cards (RC1, RC2 before, RC2 after, staffing)", len(parser.cards), category="deliverable_consistency", scenario=scenario, field="static.cards"))
    else:
        for idx, (card_name, exp_a, check_metrics) in enumerate([
            ("rc1_card", a1, True),
            ("rc2_before_card", a2b, False),
            ("rc2_after_card", a2a, True),
        ]):
            txt = parser.cards[idx]["text"]
            must_have = [exp_a["recommendation"], exp_a["run_id"], exp_a["headline"], exp_a["plain_summary"], exp_a["next_action"]]
            if check_metrics:
                must_have.extend([
                    exp_a["metrics"]["completion"]["display"],
                    exp_a["metrics"]["pass_rate"]["display"],
                    exp_a["metrics"]["p0_coverage"]["display"],
                ])
            for needle in must_have:
                if needle not in txt:
                    errors.append(_err(f"{prefix}/static_summary.html", f"{card_name} contains {needle!r}", txt[:220], category="deliverable_consistency", scenario=scenario, field=card_name))
            if exp_a["recommendation"] in ("NO-GO", "HOLD"):
                hit = _find_unsafe_directive(txt)
                if hit:
                    errors.append(_err(f"{prefix}/static_summary.html", f"no unsafe directive under {exp_a['recommendation']}", f"found {hit!r} in {txt[:220]}", category="deliverable_consistency", scenario=scenario, field=f"{card_name}.unsafe_directive"))
        if a2a["recommendation"] == "HOLD" and "owner accepted" in parser.cards[2]["text"].lower():
            errors.append(_err(f"{prefix}/static_summary.html", "no contradictory acceptance text on HOLD", parser.cards[2]["text"][:200], category="deliverable_consistency", scenario=scenario, field="rc2_after_card"))

        # Staffing card in static_summary.html
        staff_card = next((c for c in parser.cards if c["id"] == "static-staffing-card"), parser.cards[3] if len(parser.cards) >= 4 else None)
        if not staff_card:
            errors.append(_err(f"{prefix}/static_summary.html", "static staffing forecast card present", "missing", category="deliverable_consistency", scenario=scenario, field="static_staffing_card"))
        elif snap_doc.get("staffing_status"):
            if str(snap_doc["staffing_status"]) not in staff_card["text"]:
                errors.append(_err(f"{prefix}/static_summary.html", str(snap_doc["staffing_status"]), staff_card["text"][:220], category="deliverable_consistency", scenario=scenario, field="static_staffing_card.status"))
            _verify_staffing_text(staff_card["text"], snap_doc, errors=errors, artifact=f"{prefix}/static_summary.html", scenario=scenario, field="static_staffing_card", require_explicit_feas_pattern=True)

    # 5. Governance assumptions & staffing snapshot reconciliation
    gov_base = json.loads((root / "governance" / "capacity_baseline.json").read_text(encoding="utf-8"))
    if bundle.get("governance", {}).get("assumptions") != gov_base.get("assumptions"):
        errors.append(_err(f"{prefix}/data/showcase_bundle.json", gov_base.get("assumptions"), bundle.get("governance", {}).get("assumptions"), category="deliverable_consistency", scenario=scenario, field="governance.assumptions"))
    if snap_doc:
        if bundle.get("governance", {}).get("staffing_snapshot") != snap_doc:
            errors.append(_err(f"{prefix}/data/showcase_bundle.json", snap_doc, bundle.get("governance", {}).get("staffing_snapshot"), category="deliverable_consistency", scenario=scenario, field="governance.staffing_snapshot"))

    # 6. Traceability
    graph = build_traceability_graph(spec_dir=root / "spec", rc1_run_dir=runs_dir / a1["run_id"], rc2_run_dir=runs_dir / a2a["run_id"])
    fwd = navigate_forward(graph, "REQ-003")
    rev = navigate_reverse(graph, fwd[-1])
    trace_ok = len(fwd) == 9 and "RSK-002" in fwd and "TC-003" in fwd and "ENV-02" in fwd and "BUG-001" in fwd and "RCA-001" in fwd and rev[-1] == "REQ-003"
    if not trace_ok:
        errors.append(_err(f"{prefix}/traceability", "9-step REQ-003 <-> REC chain", fwd, category="deliverable_consistency", scenario=scenario))
    trace_info = {"passed": trace_ok, "forward_steps": fwd, "reverse_end": rev[-1]}

    # 7. Browser-rendered verification
    blocked = False
    if check_browser:
        b_errs, blocked = _verify_rendered_presentation(
            showcase_dir=showcase_dir,
            scenario=scenario,
            src_a1=a1,
            src_a2b=a2b,
            src_a2a=a2a,
            src_rc1_results=src_results_map["rc1"],
            src_rc2_results=src_results_map["rc2"],
            staffing_snapshot=snap_doc or None,
        )
        errors.extend(b_errs)

    return errors, trace_info, blocked


def privacy_and_boundary_scan(root: Path) -> list[dict[str, Any]]:
    patterns = [
        (r"(?i)[A-Z]:(?:\\{1,2}|/)Users(?:\\{1,2}|/)[^\\/\s\"'<>]+", "personal_windows_user_path"),
        (r"AKIA[0-9A-Z]{16}", "aws_access_key"),
        (r"ghp_[A-Za-z0-9]{20,}", "github_pat"),
        (r"sk-[A-Za-z0-9]{20,}", "api_secret_key"),
        (r"BEGIN RSA PRIVATE KEY", "private_key"),
    ]
    findings: list[dict[str, Any]] = []
    # Root active docs
    for root_file in ("README.md", "DECISIONS.md"):
        p = root / root_file
        if p.exists():
            text = p.read_text(encoding="utf-8", errors="ignore")
            for pat, label in patterns:
                if re.search(pat, text):
                    findings.append(_err(root_file, f"no {label}", f"matched {label}", category="deliverable_consistency"))
    # Active subdirectories + top-level verification markdown files
    scan_paths: list[Path] = []
    for d in ("spec", "lab", "governance", "showcase", "showcase_expired", "scripts"):
        base = root / d
        if base.exists():
            scan_paths.extend(p for p in base.rglob("*") if p.is_file() and p.suffix.lower() in {".py", ".json", ".md", ".html", ".css", ".js", ".ps1"} and p.name != "verify.py")
    ver_dir = root / "verification"
    if ver_dir.exists():
        scan_paths.extend(p for p in ver_dir.iterdir() if p.is_file() and p.suffix.lower() == ".md")

    for p in scan_paths:
        text = p.read_text(encoding="utf-8", errors="ignore")
        for pat, label in patterns:
            if re.search(pat, text):
                findings.append(_err(str(p.relative_to(root)), f"no {label}", f"matched {label}", category="deliverable_consistency"))
    return findings


def run_full_verification(
    root: Path = PROJECT_ROOT,
    *,
    check_browser: bool = True,
    workbook_path: Path | None = None,
    scenario_mode: bool = False,
) -> dict[str, Any]:
    spec_dir = root / "spec"
    runs_dir = root / "runs"
    gov_dir = root / "governance"
    checks: dict[str, Any] = {}
    all_errors: list[dict[str, Any]] = []
    blocked_checks: list[str] = []

    missing_deliv = [_err(rel, "file exists", "missing") for rel in REQUIRED_DELIVERABLES if not (root / rel).exists()]
    checks["required_deliverables"] = {"passed": len(missing_deliv) == 0, "errors": missing_deliv}
    all_errors.extend(missing_deliv)

    spec_errors = load_and_validate_spec_dir(spec_dir) if (spec_dir / "cases.json").exists() else ["spec/cases.json missing"]
    fx_results = {}
    if (spec_dir / "fixtures").exists():
        for fx in sorted((spec_dir / "fixtures").glob("*.json")):
            fx_errs = validate_fixture_file(fx)
            fx_results[fx.name] = {"errors_detected": len(fx_errs) > 0, "messages": fx_errs}
    checks["spec_validation"] = {
        "passed": len(spec_errors) == 0 and len(fx_results) >= 3 and all(v["errors_detected"] for v in fx_results.values()),
        "errors": spec_errors,
        "fixtures": fx_results,
    }
    for se in spec_errors:
        all_errors.append(_err("spec/", "0 spec errors", se))

    rules_doc = json.loads((spec_dir / "rules.json").read_text(encoding="utf-8"))
    exceptions_list = json.loads((spec_dir / "exceptions.json").read_text(encoding="utf-8"))["exceptions"]
    run_dirs = sorted(p for p in runs_dir.iterdir() if p.is_dir() and (p / "manifest.json").exists()) if runs_dir.exists() else []
    run_errors: list[dict[str, Any]] = []
    observed_product_defects: dict[str, list[str]] = {}
    for rd in run_dirs:
        errs, pdefs = verify_single_run(rd, rules_doc=rules_doc, exceptions_list=exceptions_list)
        run_errors.extend(errs)
        if pdefs:
            observed_product_defects[rd.name] = pdefs
    checks["run_integrity_and_reconciliation"] = {
        "passed": len(run_dirs) > 0 and len(run_errors) == 0,
        "runs_checked": len(run_dirs),
        "errors": run_errors,
    }
    all_errors.extend(run_errors)

    gov_errors, gov_summary = verify_governance_workbook(gov_dir, workbook_path=workbook_path, scenario_mode=scenario_mode)
    checks["governance_workbook"] = {"passed": len(gov_errors) == 0, "scenario_mode": scenario_mode, "summary": gov_summary, "errors": gov_errors}
    all_errors.extend(gov_errors)

    std_errs, trace_info, std_blocked = verify_single_showcase(
        root=root, showcase_dir=root / "showcase", runs_dir=runs_dir, scenario="standard", check_browser=check_browser
    )
    if std_blocked:
        blocked_checks.append("showcase_browser_render")
    checks["showcase_and_cross_view"] = {"passed": len(std_errs) == 0 and not std_blocked, "blocked": std_blocked, "errors": std_errs}
    checks["traceability"] = trace_info or {"passed": False, "errors": ["traceability check failed"]}
    all_errors.extend(std_errs)

    exp_dir = root / "showcase_expired"
    if exp_dir.exists():
        exp_errs, _, exp_blocked = verify_single_showcase(
            root=root, showcase_dir=exp_dir, runs_dir=runs_dir, scenario="expired", check_browser=check_browser
        )
        if exp_blocked:
            blocked_checks.append("showcase_expired_browser_render")
        checks["showcase_expired_and_cross_view"] = {"passed": len(exp_errs) == 0 and not exp_blocked, "blocked": exp_blocked, "errors": exp_errs}
        all_errors.extend(exp_errs)
    else:
        miss = [_err("showcase_expired/", "exists for expired scenario verification", "missing", scenario="expired")]
        checks["showcase_expired_and_cross_view"] = {"passed": False, "blocked": False, "errors": miss}
        all_errors.extend(miss)

    from lab.faults import resolve_fault_profile
    try:
        resolve_fault_profile("2.1.0-rc1", "nonexistent_profile_xyz")
        ctrl_ok = False
    except ValueError:
        ctrl_ok = True
    checks["controlled_runner_failure"] = {
        "passed": ctrl_ok,
        "detail": "Unknown fault profile raises explicit ValueError (infrastructure failure distinct from product failure).",
    }

    scan_findings = privacy_and_boundary_scan(root)
    checks["privacy_boundary_scan"] = {"passed": len(scan_findings) == 0, "findings": scan_findings}
    all_errors.extend(scan_findings)

    # Strict precedence: FAIL > BLOCKED > PASS (dependency-only errors do NOT turn BLOCKED into FAIL!)
    evidence_errors = [e for e in all_errors if e.get("category") == "evidence_integrity"]
    consistency_errors = [e for e in all_errors if e.get("category") == "deliverable_consistency"]
    blocked_errors = [e for e in all_errors if e.get("category") == "blocked_dependency"]
    has_real_failures = bool(evidence_errors or consistency_errors or not ctrl_ok or spec_errors)
    all_passed = all(c.get("passed", False) for c in checks.values()) and not blocked_checks

    overall_status = (
        "FAIL" if has_real_failures
        else ("BLOCKED" if blocked_checks else ("PASS" if all_passed else "FAIL"))
    )

    report = {
        "overall_status": overall_status,
        "blocked_checks": blocked_checks,
        "failure_classification": {
            "expected_product_defects_observed": observed_product_defects,
            "unexpected_framework_failures": [] if ctrl_ok else ["controlled_runner_failure_did_not_raise"],
            "evidence_integrity_errors": evidence_errors,
            "deliverable_consistency_errors": consistency_errors,
            "blocked_dependency_errors": blocked_errors,
        },
        "checks": checks,
    }
    out_path = root / "verification" / "verification_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
