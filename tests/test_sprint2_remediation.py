"""Comprehensive Sprint 2 remediation regression & negative tests (F1, F2, F3, F4)."""
from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from lab.bundle import build_showcase_bundle
from lab.evaluator import evaluate_release
from lab.plan import freeze_approved_plan
from lab.ui_check import execute_tc032_console_freshness_check
from lab.verify import run_full_verification


ROOT = Path(__file__).resolve().parent.parent


RULESET = "GATE-RULES-v1.5"


def _build_rc2_inputs() -> tuple[dict, dict, list[dict], list[dict], dict, dict]:
    from tests.test_phase5_decisions import make_valid_oracle_details
    plan = freeze_approved_plan(spec_dir=ROOT / "spec", build="2.1.0-rc2", ruleset_id=RULESET, plan_id="PLAN-run-s2-probe", created_at_utc="2026-12-24T07:00:00Z")
    manifest = {
        "run_id": "run-s2-probe",
        "build": "2.1.0-rc2",
        "created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T09:30:05Z",
        "ruleset_id": RULESET,
        "approved_plan_id": plan["plan_id"],
    }
    results = []
    for c in plan["expected_cases"]:
        is_24 = c["case_id"] == "TC-024"
        od, ci, lag, att = make_valid_oracle_details(c["case_id"], c["operation"], "2.1.0-rc2", fail_tc24=True)
        results.append({
            "case_id": c["case_id"],
            "execution_key": c["execution_key"],
            "build": "2.1.0-rc2",
            "env_id": c["env_id"],
            "os_family": "windows" if c["env_id"] in ("ENV-01", "ENV-02") else ("windows_server" if c["env_id"] in ("ENV-03", "ENV-04") else ("linux" if c["env_id"] in ("ENV-05", "ENV-06") else "macos")),
            "network_mode": "direct" if c["env_id"] in ("ENV-01", "ENV-04", "ENV-05", "ENV-07") else "proxy",
            "operation": c["operation"],
            "priority": c["priority"],
            "core_matrix": c["core_matrix"],
            "test_classification": c["test_classification"],
            "status": "failed" if is_24 else "passed",
            "defect_id": "BUG-004" if is_24 else None,
            "requirement_id": c["requirement_id"],
            "risk_id": c["risk_id"],
            "first_checkin_seconds": ci,
            "inventory_lag_seconds": lag,
            "attempts": att,
            "oracle_details": od,
            "actual": "1140 s lag" if is_24 else "ok",
        })
    tc24_key = next(c["execution_key"] for c in plan["expected_cases"] if c["case_id"] == "TC-024")
    defects = [
        {
            "id": "BUG-004",
            "severity": "Medium",
            "priority": "P2",
            "status": "open",
            "requirement_id": "REQ-004",
            "build": "2.1.0-rc2",
            "run_id": "run-s2-probe",
            "title": "Post-upgrade inventory refresh misses 15-minute objective",
            "failed_case_ids": ["TC-024"],
            "failed_execution_keys": [tc24_key],
            "failed_case_count": 1,
        }
    ]
    ok_matrix = {"valid": True, "duplicate_keys": [], "missing_keys": [], "unexpected_keys": []}
    exc = json.loads((ROOT / "spec" / "exceptions.json").read_text(encoding="utf-8"))["exceptions"][0]
    return plan, manifest, results, defects, ok_matrix, exc


class TestF1DecisionEngineHardening(unittest.TestCase):
    def test_f1_probe_1_unexplained_failed_check_cannot_go(self) -> None:
        plan, manifest, results, _, ok_matrix, _ = _build_rc2_inputs()
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=[], matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("UNEXPLAINED_FAILURE", out["reason_codes"])

    def test_f1_probe_2_empty_plan_and_results_cannot_go(self) -> None:
        _, manifest, _, _, _, _ = _build_rc2_inputs()
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=[], defects=[], matrix_validation=None,
            review_time_utc="2026-12-24T12:00:00Z", approved_plan={"expected_cases": []},
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertEqual(out["metrics"]["completion"]["display"], "No data")

    def test_f1_probe_3_duplicate_tc025_replacing_tc024_yields_hold(self) -> None:
        plan, manifest, results, _, ok_matrix, _ = _build_rc2_inputs()
        tampered = [r for r in results if r["case_id"] != "TC-024"]
        tampered.append(copy.deepcopy(next(r for r in results if r["case_id"] == "TC-025")))
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=tampered, defects=[], matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("MISSING_EXECUTIONS", out["reason_codes"])
        self.assertIn("DUPLICATE_EXECUTIONS", out["reason_codes"])

    def test_f1_probe_4_missing_p0_preserves_denominator(self) -> None:
        plan, manifest, results, defects, ok_matrix, _ = _build_rc2_inputs()
        expected_p0 = plan["business_p0_count"]
        one_p0 = next(r for r in results if r["priority"] == "P0" and r["test_classification"] == "business_acceptance")
        reduced = [r for r in results if r["case_id"] != one_p0["case_id"]]
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=reduced, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertEqual(out["metrics"]["p0_coverage"]["denominator"], expected_p0)
        self.assertEqual(out["metrics"]["p0_coverage"]["numerator"], expected_p0 - 1)

    def test_f1_probe_5_missing_created_at_yields_hold(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        manifest.pop("created_at_utc", None)
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", exceptions=[exc], approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("MISSING_TIMESTAMP", out["reason_codes"])

    def test_f1_probe_6_review_before_approval_yields_hold(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        manifest["created_at_utc"] = "2026-12-24T07:30:00Z"  # fresh at 08:00 review
        plan["frozen_at_utc"] = "2026-12-24T07:30:00Z"
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T08:00:00Z", exceptions=[exc], approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertTrue(any("not_yet_approved" in p for p in out["pending_exceptions"]))

    def test_f1_probe_7_observed_lag_exceeds_accepted_bound(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        exc["accepted_bound_seconds"] = 1080
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", exceptions=[exc], approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertTrue(any("bound_exceeded" in p for p in out["pending_exceptions"]))

    def test_f1_probe_8_incomplete_exception_yields_hold(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        exc.pop("affected_scope", None)
        exc.pop("residual_impact", None)
        exc.pop("pilot_plan", None)
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", exceptions=[exc], approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertTrue(any("missing_scope" in p for p in out["pending_exceptions"]))
        self.assertTrue(any("missing_residual_impact" in p for p in out["pending_exceptions"]))
        self.assertTrue(any("missing_pilot_plan" in p for p in out["pending_exceptions"]))

    def test_f1_future_dated_evidence_yields_hold(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        manifest["created_at_utc"] = "2026-12-24T15:00:00Z"  # after 12:00 review
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", exceptions=[exc], approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("FUTURE_DATED_EVIDENCE", out["reason_codes"])

    def test_f1_exception_cannot_override_mandatory_blocker(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        # Add Critical BUG-001 failure alongside accepted BUG-004
        tc3 = next(r for r in results if r["case_id"] == "TC-003")
        tc3["status"] = "failed"
        tc3["defect_id"] = "BUG-001"
        tc3["first_checkin_seconds"] = None
        tc3["oracle_details"] = {"proxy_auth_status": 407, "installer_exit_code": 0}
        tc3["actual"] = "HTTP 407"
        defects.append({
            "id": "BUG-001", "severity": "Critical", "priority": "P0", "status": "open",
            "build": "2.1.0-rc2", "run_id": manifest["run_id"], "title": "Proxy lost",
            "failed_case_ids": ["TC-003"], "failed_execution_keys": [tc3["execution_key"]], "failed_case_count": 1,
        })
        out = evaluate_release(
            ruleset_id="GATE-RULES-v1.5", target_build="2.1.0-rc2",
            run_manifest=manifest, results=results, defects=defects, matrix_validation=ok_matrix,
            review_time_utc="2026-12-24T12:00:00Z", exceptions=[exc], approved_plan=plan,
        )
        self.assertEqual(out["recommendation"], "NO-GO")


class TestF2TemporalScenarios(unittest.TestCase):
    def test_all_temporal_boundaries(self) -> None:
        plan, manifest, results, defects, ok_matrix, exc = _build_rc2_inputs()
        cases = [
            # (label, created_at, review_at, expected_rec)
            ("before_approval", "2026-12-24T07:30:00Z", "2026-12-24T08:00:00Z", "HOLD"),
            ("inside_window", "2026-12-24T09:30:00Z", "2026-12-24T12:00:00Z", "CONDITIONAL GO"),
            ("one_sec_before_expiry", "2026-12-25T12:00:00Z", "2026-12-25T17:59:59Z", "CONDITIONAL GO"),
            ("exact_expiry_boundary", "2026-12-25T12:00:00Z", "2026-12-25T18:00:00Z", "HOLD"),
            ("after_expiry", "2026-12-26T09:00:00Z", "2026-12-26T10:00:00Z", "HOLD"),
            ("later_calendar_date", "2027-03-15T09:00:00Z", "2027-03-15T10:00:00Z", "HOLD"),
            ("invalid_timestamp", "not-a-date", "2026-12-24T12:00:00Z", "HOLD"),
        ]
        for label, created_at, rev_at, expected in cases:
            m = copy.deepcopy(manifest)
            pl = copy.deepcopy(plan)
            m["created_at_utc"] = created_at
            if created_at != "not-a-date":
                pl["frozen_at_utc"] = created_at
            out = evaluate_release(
                ruleset_id=RULESET, target_build="2.1.0-rc2",
                run_manifest=m, results=results, defects=defects, matrix_validation=ok_matrix,
                review_time_utc=rev_at, exceptions=[exc], approved_plan=pl,
                ui_evidence={"case_id": "TC-032", "run_id": "run-s2-probe", "build": "2.1.0-rc2", "executed_at_utc": "2026-12-24T09:30:00Z", "browser_available": True, "passed": True, "fresh_probe": {"passed": True, "stale_banner_visible": False, "hero_badge_text": "GO"}, "stale_probe": {"passed": True, "stale_banner_visible": True, "hero_badge_text": "HOLD", "stale_banner_text": 'Evidence freshness alert: assessment status is "stale". Review timestamp: 2026-12-27T12:00:00Z.'}},
            )
            self.assertEqual(out["recommendation"], expected, f"Scenario {label} failed: {out['reason_codes']}")


class TestF3TC032RealUIEvidence(unittest.TestCase):
    def test_tc032_passes_real_fresh_and_stale_checks(self) -> None:
        out = execute_tc032_console_freshness_check(
            showcase_dir=ROOT / "showcase", run_dir=None, build="2.1.0-rc2",
        )
        self.assertEqual(out["status"], "passed", out)
        self.assertTrue(out["evidence"]["browser_available"])
        self.assertTrue(out["evidence"]["fresh_probe"]["passed"])
        self.assertTrue(out["evidence"]["stale_probe"]["passed"])

    def test_tc032_detects_suppressed_freshness_indicator(self) -> None:
        out = execute_tc032_console_freshness_check(
            showcase_dir=ROOT / "showcase", run_dir=None, build="2.1.0-rc2",
            suppress_freshness_indicator=True,
        )
        self.assertEqual(out["status"], "failed", out)
        self.assertFalse(out["evidence"]["stale_probe"]["passed"])

    def test_tc032_reports_blocked_when_browser_unavailable(self) -> None:
        out = execute_tc032_console_freshness_check(
            showcase_dir=ROOT / "showcase", run_dir=None, build="2.1.0-rc2",
            simulate_unavailable_browser=True,
        )
        self.assertEqual(out["status"], "blocked")
        self.assertEqual(out["classification"], "evidence_gap")


class TestF4NegativeVerifier(unittest.TestCase):
    def _make_copy(self, td: str, name: str) -> Path:
        dst = Path(td) / name
        shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns("__pycache__", "tmp", "logs", "baseline_snapshot", "baseline_repro", "screenshots", "sprint1_screenshots", "sprint2_screenshots", "sprint2_1_screenshots", "runs_sprint1_archive", "runs_sprint2_archive", "runs_sprint2_1_archive", "runs_sprint3a_archive", "runs_sprint3a_1_archive"))
        return dst

    def test_f4_detects_missing_xlsx(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c = self._make_copy(td, "no_xlsx")
            (c / "governance" / "capacity_plan.xlsx").unlink()
            rep = run_full_verification(c)
            self.assertEqual(rep["overall_status"], "FAIL")
            self.assertFalse(rep["checks"]["governance_workbook"]["passed"])

    def test_f4_detects_bad_comparison_text(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c = self._make_copy(td, "bad_cmp")
            bp = c / "showcase" / "data" / "showcase_bundle.json"
            b = json.loads(bp.read_text(encoding="utf-8"))
            b["matched_comparison"][0]["rc1_text"] = "Perfect connection"
            bp.write_text(json.dumps(b, indent=2), encoding="utf-8")
            rep = run_full_verification(c)
            self.assertEqual(rep["overall_status"], "FAIL")
            self.assertFalse(rep["checks"]["showcase_and_cross_view"]["passed"])

    def test_f4_detects_tampered_rc2_after_review_recommendation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c = self._make_copy(td, "bad_rc2_after")
            bp = c / "showcase" / "data" / "showcase_bundle.json"
            b = json.loads(bp.read_text(encoding="utf-8"))
            b["runs"]["rc2"]["assessment_after_review"]["recommendation"] = "GO"
            bp.write_text(json.dumps(b, indent=2), encoding="utf-8")
            rep = run_full_verification(c)
            self.assertEqual(rep["overall_status"], "FAIL")
            self.assertFalse(rep["checks"]["showcase_and_cross_view"]["passed"])

    def test_f4_detects_js_bundle_desync(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c = self._make_copy(td, "bad_js")
            jsp = c / "showcase" / "data" / "showcase_bundle.js"
            jsp.write_text("window.__SHOWCASE_DATA__ = {};\n", encoding="utf-8")
            rep = run_full_verification(c)
            self.assertEqual(rep["overall_status"], "FAIL")
            self.assertFalse(rep["checks"]["showcase_and_cross_view"]["passed"])

    def test_f4_detects_inconsistent_defect_count(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c = self._make_copy(td, "bad_def_count")
            rc1_dirs = sorted((c / "runs").glob("run-rc1-*"))
            mf = rc1_dirs[0] / "manifest.json"
            m = json.loads(mf.read_text(encoding="utf-8"))
            m["defect_count"] = 99
            mf.write_text(json.dumps(m, indent=2), encoding="utf-8")
            rep = run_full_verification(c)
            self.assertEqual(rep["overall_status"], "FAIL")
            self.assertFalse(rep["checks"]["run_integrity_and_reconciliation"]["passed"])

    def test_f4_detects_missing_static_summary(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c = self._make_copy(td, "no_static")
            (c / "showcase" / "static_summary.html").unlink()
            rep = run_full_verification(c)
            self.assertEqual(rep["overall_status"], "FAIL")
            self.assertFalse(rep["checks"]["showcase_and_cross_view"]["passed"])


if __name__ == "__main__":
    unittest.main()
