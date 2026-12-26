"""Tests for Phase 5 & Sprint 3A.2 authoritative decision evaluator (GATE-RULES-v1.5)."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from lab.evaluator import compute_metrics, evaluate_release
from lab.plan import freeze_approved_plan


ROOT = Path(__file__).resolve().parent.parent
RULESET = "GATE-RULES-v1.5"


def make_valid_oracle_details(case_id: str, op: str, build: str, *, fail_tc24: bool = False) -> tuple[dict, float | None, float | None, int]:
    """Return consistent (oracle_details, first_checkin_seconds, inventory_lag_seconds, attempts)."""
    if case_id == "TC-001":
        return {"db_verified": True, "health": "healthy"}, 25.0, None, 1
    if case_id in ("TC-002", "TC-003", "TC-006", "TC-007", "TC-010", "TC-011", "TC-014"):
        return {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "db_version": build,
            "policy_drift": False,
            "device_id": f"dev-{case_id.lower()}",
            "checkin_eval": {"status": "passed", "classification": "verified_pass"},
        }, 45.0, None, 1
    if case_id in ("TC-004", "TC-005", "TC-008", "TC-009", "TC-012", "TC-013", "TC-015"):
        return {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": f"dev-{case_id.lower()}",
        }, 40.0, None, 1
    if case_id == "TC-016":
        return {"checkin_elapsed_seconds": 65.0}, 65.0, None, 1
    if case_id == "TC-017":
        return {"status_code": 409, "db_version": "2.0.0"}, None, None, 1
    if case_id == "TC-018":
        return {"status_code": 400, "db_version": "2.0.0"}, None, None, 1
    if case_id == "TC-019":
        return {"post_restart_health": "healthy"}, 20.0, None, 1
    if case_id == "TC-020":
        return {"attempt_count": 2, "first_status": 504}, 50.0, None, 2
    if case_id == "TC-021":
        return {"persistent_records": 1, "attempt_count": 2, "device_ids": ["dev-tc021"]}, None, None, 2
    if case_id == "TC-022":
        return {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "observed_policy_revision": "rev-1",
            "agent_state": "healthy",
            "device_id": "dev-tc022",
            "rollback_id": "rb-tc022",
            "request_id": "req-tc022",
            "correlation_id": "corr-tc022",
        }, 42.0, None, 1
    if case_id == "TC-023":
        return {"initial_drift": True, "resolved_drift": False, "device_id": "dev-tc023"}, None, None, 1
    if case_id == "TC-024":
        lag = 1140.0 if fail_tc24 else 300.0
        return {"lag_seconds": lag, "objective_seconds": 900, "pilot_bound_seconds": 1200}, None, lag, 1
    if case_id == "TC-025":
        return {"agent_state": "awaiting_reboot"}, None, None, 1
    if case_id == "TC-026":
        return {"deduplicated": True}, None, None, 1
    if case_id == "TC-027":
        return {
            "hb_health": "recovery_required",
            "oracle": {
                "status": "failed",
                "classification": "product_failure",
                "reasons": ["version_mismatch"],
            },
        }, 42.0, None, 1
    if case_id == "TC-028":
        return {
            "verified_status": "recovery_required",
            "api_reported_status": "interrupted_recovery_required",
            "agent_state": "recovery_required",
            "observed_version": build,
            "rollback_id": "rb-tc028",
            "request_id": "req-tc028",
            "correlation_id": "corr-tc028",
        }, None, None, 1
    if case_id == "TC-029":
        return {"status": "passed", "classification": "verified_pass"}, 120.0, None, 1
    if case_id == "TC-030":
        return {"status": "failed", "classification": "product_timeout"}, 121.0, None, 1
    if case_id == "TC-031":
        return {"status": "blocked", "classification": "evidence_gap"}, None, None, 1
    if case_id == "TC-032":
        return {
            "browser_available": True,
            "fresh_probe_passed": True,
            "stale_probe_passed": True,
            "evidence_artifact": "ui_tc032_evidence.json",
        }, None, None, 1
    return {"fixture_id": case_id}, None, None, 1


def _make_clean_rows(plan: dict, build: str, *, fail_tc24: bool = False) -> list[dict]:
    rows = []
    for c in plan["expected_cases"]:
        is_24 = fail_tc24 and c["case_id"] == "TC-024"
        od, ci, lag, att = make_valid_oracle_details(c["case_id"], c["operation"], build, fail_tc24=fail_tc24)
        rows.append({
            "case_id": c["case_id"],
            "execution_key": c["execution_key"],
            "build": build,
            "env_id": c["env_id"],
            "os_family": "windows" if c["env_id"] in ("ENV-01", "ENV-02") else ("windows_server" if c["env_id"] in ("ENV-03", "ENV-04") else ("linux" if c["env_id"] in ("ENV-05", "ENV-06") else "macos")),
            "network_mode": "direct" if c["env_id"] in ("ENV-01", "ENV-04", "ENV-05", "ENV-07") else "proxy",
            "operation": c["operation"],
            "priority": c["priority"],
            "core_matrix": c["core_matrix"],
            "test_classification": c["test_classification"],
            "requirement_id": c["requirement_id"],
            "risk_id": c["risk_id"],
            "status": "failed" if is_24 else "passed",
            "defect_id": "BUG-004" if is_24 else None,
            "first_checkin_seconds": ci,
            "inventory_lag_seconds": lag,
            "attempts": att,
            "oracle_details": od,
            "actual": "1140 s lag" if is_24 else "ok",
        })
    return rows


def _make_valid_ui_evidence(build: str, run_id: str) -> dict:
    return {
        "case_id": "TC-032",
        "run_id": run_id,
        "build": build,
        "executed_at_utc": "2026-12-24T09:30:00Z",
        "browser_available": True,
        "passed": True,
        "fresh_probe": {"passed": True, "stale_banner_visible": False, "hero_badge_text": "GO"},
        "stale_probe": {"passed": True, "stale_banner_visible": True, "hero_badge_text": "HOLD", "stale_banner_text": 'Evidence freshness alert: assessment status is "stale". Review timestamp: 2026-12-27T12:00:00Z.'},
    }


class TestPhase5Decisions(unittest.TestCase):
    def setUp(self) -> None:
        self.exc = json.loads((ROOT / "spec" / "exceptions.json").read_text(encoding="utf-8"))["exceptions"][0]
        self.ok_matrix = {"valid": True, "duplicate_keys": [], "missing_keys": [], "unexpected_keys": []}

    def test_zero_denominators_return_no_data(self) -> None:
        m = compute_metrics([], planned_count=0)
        self.assertEqual(m["completion"]["display"], "No data")
        self.assertEqual(m["pass_rate"]["display"], "No data")
        self.assertEqual(m["p0_coverage"]["display"], "No data")

    def test_broken_manifest_returns_hold(self) -> None:
        out = evaluate_release(
            ruleset_id=RULESET, target_build="2.1.0-rc2",
            run_manifest=None, results=None, defects=[], matrix_validation=None,
            review_time_utc="2026-12-24T10:00:00Z",
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("BROKEN_EVIDENCE", out["reason_codes"])

    def test_blocker_survives_simultaneous_evidence_gap(self) -> None:
        out = evaluate_release(
            ruleset_id=RULESET, target_build="2.1.0-rc1",
            run_manifest={"run_id": "r1", "build": "2.1.0-rc1", "created_at_utc": "2026-12-24T09:00:00Z"},
            results=[{"case_id": "TC-003", "execution_key": "ENV-02:upgrade:2.1.0-rc1", "env_id": "ENV-02", "status": "failed", "priority": "P0", "core_matrix": True, "defect_id": "BUG-001", "actual": "HTTP 407", "oracle_details": {"proxy_auth_status": 407, "installer_exit_code": 0, "db_version": "2.1.0-rc1"}}],
            defects=[{"id": "BUG-001", "severity": "Critical", "status": "open", "build": "2.1.0-rc1", "run_id": "r1", "title": "Proxy lost", "failed_case_ids": ["TC-003"], "failed_execution_keys": ["ENV-02:upgrade:2.1.0-rc1"], "failed_case_count": 1}],
            matrix_validation={"valid": False, "duplicate_keys": [], "missing_keys": ["ENV-05:upgrade:2.1.0-rc1"], "unexpected_keys": []},
            review_time_utc="2026-12-24T10:00:00Z",
        )
        self.assertEqual(out["recommendation"], "NO-GO")
        self.assertTrue(out["evidence_gaps"])
        self.assertTrue(out["blockers"])

    def test_wrong_build_and_stale_evidence_return_hold(self) -> None:
        wrong = evaluate_release(
            ruleset_id=RULESET, target_build="2.1.0-rc2",
            run_manifest={"run_id": "r1", "build": "2.1.0-rc1", "created_at_utc": "2026-12-24T09:00:00Z"},
            results=[], defects=[], matrix_validation=self.ok_matrix, review_time_utc="2026-12-24T10:00:00Z",
        )
        self.assertEqual(wrong["recommendation"], "HOLD")
        stale = evaluate_release(
            ruleset_id=RULESET, target_build="2.1.0-rc2",
            run_manifest={"run_id": "run-test", "build": "2.1.0-rc2", "created_at_utc": "2026-12-24T09:00:00Z"},
            results=[], defects=[], matrix_validation=self.ok_matrix,
            review_time_utc="2026-12-27T10:00:00Z", freshness_window_hours=24.0,
        )
        self.assertEqual(stale["recommendation"], "HOLD")
        self.assertEqual(stale["evidence_currency"], "stale")

    def test_expired_exception_returns_hold(self) -> None:
        plan = freeze_approved_plan(spec_dir=ROOT / "spec", build="2.1.0-rc2", ruleset_id=RULESET, plan_id="PLAN-run-test", created_at_utc="2026-12-24T09:00:00Z")
        manifest = {"run_id": "run-test", "build": "2.1.0-rc2", "ruleset_id": RULESET, "approved_plan_id": plan["plan_id"], "created_at_utc": "2026-12-24T09:00:00Z", "real_executed_at_utc": "2026-12-24T09:00:05Z"}
        res = _make_clean_rows(plan, "2.1.0-rc2", fail_tc24=True)
        tc24_key = next(c["execution_key"] for c in plan["expected_cases"] if c["case_id"] == "TC-024")
        defs = [{"id": "BUG-004", "severity": "Medium", "priority": "P2", "status": "open", "requirement_id": "REQ-004", "build": "2.1.0-rc2", "run_id": "run-test", "title": "Inventory delay", "failed_case_ids": ["TC-024"], "failed_execution_keys": [tc24_key], "failed_case_count": 1}]
        valid = evaluate_release(
            ruleset_id=RULESET, target_build="2.1.0-rc2",
            run_manifest=manifest, results=res, defects=defs, matrix_validation=self.ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", exceptions=[self.exc], approved_plan=plan,
            ui_evidence=_make_valid_ui_evidence("2.1.0-rc2", "run-test"),
        )
        self.assertEqual(valid["recommendation"], "CONDITIONAL GO", valid["reason_codes"])
        expired = evaluate_release(
            ruleset_id=RULESET, target_build="2.1.0-rc2",
            run_manifest=manifest, results=res, defects=defs, matrix_validation=self.ok_matrix,
            review_time_utc="2026-12-28T12:00:00Z", exceptions=[self.exc], approved_plan=plan,
            ui_evidence=_make_valid_ui_evidence("2.1.0-rc2", "run-test"),
        )
        self.assertEqual(expired["recommendation"], "HOLD")
        self.assertFalse(valid["general_rollout_approved"])

    def test_clean_control_with_complete_approved_plan_returns_go(self) -> None:
        plan = freeze_approved_plan(spec_dir=ROOT / "spec", build="2.0.0", ruleset_id=RULESET, plan_id="PLAN-r0", created_at_utc="2026-12-24T09:00:00Z")
        manifest = {"run_id": "r0", "build": "2.0.0", "ruleset_id": RULESET, "approved_plan_id": plan["plan_id"], "created_at_utc": "2026-12-24T09:00:00Z"}
        res = _make_clean_rows(plan, "2.0.0", fail_tc24=False)
        out = evaluate_release(
            ruleset_id=RULESET, target_build="2.0.0",
            run_manifest=manifest, results=res, defects=[], matrix_validation=self.ok_matrix,
            review_time_utc="2026-12-24T10:00:00Z", approved_plan=plan,
            ui_evidence=_make_valid_ui_evidence("2.0.0", "r0"),
        )
        self.assertEqual(out["recommendation"], "GO", out["reason_codes"])
        self.assertEqual(out["metrics"]["planned"], 29)
        self.assertEqual(out["metrics"]["total_defined_cases"], 34)


if __name__ == "__main__":
    unittest.main()
