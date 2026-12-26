"""Sprint 3A permanent regression tests covering S2.1-BUG-001, S2.1-BUG-002, and S2.1-BUG-003."""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from lab.evaluator import evaluate_release


ROOT = Path(__file__).resolve().parent.parent
TMP_ROOT = ROOT / "verification" / "sprint3a" / "tmp"


def _load_rc2_inputs() -> dict:
    # Prefer fresh Sprint 3A RC2 run; fall back to archived Sprint 2.1 run only if needed
    candidates = sorted((ROOT / "runs").glob("run-rc2-s42-*"))
    if not candidates:
        candidates = sorted((ROOT / "runs_sprint2_1_archive").glob("run-rc2-s42-*"))
    run = candidates[-1]
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    results_doc = read(run / "results.json")
    return dict(
        ruleset_id="GATE-RULES-v1.5",
        target_build=results_doc["build"],
        run_manifest=copy.deepcopy(read(run / "manifest.json")),
        results=copy.deepcopy(results_doc["results"]),
        defects=copy.deepcopy(read(run / "defects.json")["defects"]),
        matrix_validation=copy.deepcopy(results_doc["matrix_validation"]),
        review_time_utc=read(run / "assessment_after_review.json")["review_time_utc"],
        approved_plan=copy.deepcopy(read(run / "approved_plan.json")),
        exceptions=copy.deepcopy(read(ROOT / "spec" / "exceptions.json")["exceptions"]),
        rule_max_bounds={"inventory_lag_seconds": 1200.0},
        product_objectives={"inventory_lag_seconds": 900.0},
        pilot_policy={"max_fleet_fraction_pct": 1.0, "min_observation_window_minutes": 1, "max_observation_window_minutes": 120},
        ui_evidence=copy.deepcopy(read(run / "ui_tc032_evidence.json")),
    )


def _probe(fn) -> dict:
    p = _load_rc2_inputs()
    d = next(x for x in p["defects"] if x["id"] == "BUG-004")
    e = next(x for x in p["exceptions"] if x["issue_id"] == "BUG-004")
    r = next(x for x in p["results"] if x["case_id"] == "TC-024")
    fn(p, d, e, r)
    return evaluate_release(**p)


class TestS21Bug001ObservationIntegrity(unittest.TestCase):
    def test_false_pass_tc024_lag_1140_no_defects_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: (r.update(status="passed", defect_id=None), p.update(defects=[], exceptions=[])))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertFalse(out["pilot_eligible"])
        self.assertIn("OBSERVATION_STATUS_CONTRADICTION", out["reason_codes"])

    def test_inventory_boundaries_899_900_901(self) -> None:
        for lag in (899.0, 900.0):
            def pass_clean(p, d, e, r, v=lag):
                r["status"] = "passed"; r["defect_id"] = None; r["inventory_lag_seconds"] = v
                r["oracle_details"]["lag_seconds"] = v
                p["defects"] = []; p["exceptions"] = []
            out = _probe(pass_clean)
            self.assertEqual(out["recommendation"], "GO", f"lag={lag}")

        # 901 s passed -> contradiction HOLD!
        def pass_901(p, d, e, r):
            r["status"] = "passed"; r["defect_id"] = None; r["inventory_lag_seconds"] = 901.0
            r["oracle_details"]["lag_seconds"] = 901.0
            p["defects"] = []; p["exceptions"] = []
        self.assertEqual(_probe(pass_901)["recommendation"], "HOLD")

        # 901 s failed with valid exception -> CONDITIONAL GO
        def fail_901_exc(p, d, e, r):
            r["inventory_lag_seconds"] = 901.0; r["oracle_details"]["lag_seconds"] = 901.0
        self.assertEqual(_probe(fail_901_exc)["recommendation"], "CONDITIONAL GO")

    def test_inventory_boundaries_1199_1200_1201(self) -> None:
        for lag, exp in [(1199.0, "CONDITIONAL GO"), (1200.0, "CONDITIONAL GO"), (1201.0, "HOLD")]:
            def mut(p, d, e, r, v=lag):
                r["inventory_lag_seconds"] = v; r["oracle_details"]["lag_seconds"] = v
            out = _probe(mut)
            self.assertEqual(out["recommendation"], exp, f"lag={lag}")

    def test_false_fail_and_field_disagreement_return_hold(self) -> None:
        def false_fail(p, d, e, r):
            r["inventory_lag_seconds"] = 300.0; r["oracle_details"]["lag_seconds"] = 300.0
        self.assertIn("OBSERVATION_STATUS_CONTRADICTION", _probe(false_fail)["reason_codes"])

        def disagree(p, d, e, r):
            r["inventory_lag_seconds"] = 1140.0; r["oracle_details"]["lag_seconds"] = 500.0
        self.assertIn("OBSERVATION_FIELD_DISAGREEMENT", _probe(disagree)["reason_codes"])

    def test_invalid_tc024_values_return_hold(self) -> None:
        for bad in [None, -10.0, float("nan"), float("inf"), "1140", True]:
            def mut(p, d, e, r, v=bad):
                r["inventory_lag_seconds"] = v; r["oracle_details"]["lag_seconds"] = v
            out = _probe(mut)
            self.assertEqual(out["recommendation"], "HOLD", f"bad={bad!r}")
            self.assertFalse(out["pilot_eligible"])

    def test_contradictions_in_proxy_checkin_identity_rollback_and_ui(self) -> None:
        # Proxy 407 marked passed
        out1 = _probe(lambda p, d, e, r: next(x for x in p["results"] if x["case_id"] == "TC-003")["oracle_details"].update(proxy_auth_status=407))
        self.assertEqual(out1["recommendation"], "HOLD")
        self.assertIn("OBSERVATION_STATUS_CONTRADICTION", out1["reason_codes"])

        # Duplicate identity TC-021 marked passed
        out2 = _probe(lambda p, d, e, r: next(x for x in p["results"] if x["case_id"] == "TC-021")["oracle_details"].update(persistent_records=2))
        self.assertEqual(out2["recommendation"], "HOLD")

        # Unverified rollback TC-005 marked passed
        out3 = _probe(lambda p, d, e, r: next(x for x in p["results"] if x["case_id"] == "TC-005")["oracle_details"].update(verified_status="recovery_required"))
        self.assertEqual(out3["recommendation"], "HOLD")

        # Missing UI proof for TC-032
        out4 = _probe(lambda p, d, e, r: next(x for x in p["results"] if x["case_id"] == "TC-032")["oracle_details"].update(evidence_artifact=""))
        self.assertEqual(out4["recommendation"], "HOLD")
        self.assertIn("INVALID_UI_EVIDENCE", out4["reason_codes"])

        # Collector gap misclassified as failure
        def collector_gap(p, d, e, r):
            t3 = next(x for x in p["results"] if x["case_id"] == "TC-003")
            t3["oracle_details"]["collector_active"] = False
            t3["status"] = "failed"
        out5 = _probe(collector_gap)
        self.assertIn("COLLECTOR_GAP_MISCLASSIFIED", out5["reason_codes"])


class TestS21Bug002ExceptionsAndRefs(unittest.TestCase):
    def test_ambiguous_duplicate_exceptions_both_orders_hold(self) -> None:
        def make_mut(unsigned_first: bool):
            def mut(p, d, e, r):
                u = copy.deepcopy(e); u["id"] = "EXC-BUG004-UNSIGNED"; u["signed"] = False
                p["exceptions"] = [u, e] if unsigned_first else [e, u]
            return mut
        o1 = _probe(make_mut(True))
        o2 = _probe(make_mut(False))
        self.assertEqual(o1["recommendation"], "HOLD")
        self.assertEqual(o2["recommendation"], "HOLD")
        self.assertFalse(o1["pilot_eligible"])
        self.assertFalse(o2["pilot_eligible"])
        self.assertIn("AMBIGUOUS_DUPLICATE_EXCEPTION", o1["reason_codes"])
        self.assertEqual(o1["reason_codes"], o2["reason_codes"])

    def test_missing_blank_whitespace_wrongtype_exception_id_hold_no_keyerror(self) -> None:
        for mut in [
            lambda p, d, e, r: e.pop("id"),
            lambda p, d, e, r: e.update(id=None),
            lambda p, d, e, r: e.update(id=""),
            lambda p, d, e, r: e.update(id="   "),
            lambda p, d, e, r: e.update(id=123),
        ]:
            out = _probe(mut)
            self.assertEqual(out["recommendation"], "HOLD")
            self.assertFalse(out["pilot_eligible"])
            self.assertIn("MISSING_OR_BLANK_EXCEPTION_ID", out["reason_codes"])

    def test_linux_only_scope_and_invalid_pilot_duration_hold(self) -> None:
        self.assertEqual(_probe(lambda p, d, e, r: e.update(affected_scope="Linux Ubuntu 24.04 only"))["recommendation"], "HOLD")
        for bad_dur in (-60, 0, None, "60", True, 999):
            out = _probe(lambda p, d, e, r, v=bad_dur: e["pilot_plan"].update(observation_window_minutes=v))
            self.assertEqual(out["recommendation"], "HOLD", f"dur={bad_dur!r}")
        self.assertEqual(_probe(lambda p, d, e, r: e["pilot_plan"].update(fleet_fraction_pct=5.0))["recommendation"], "HOLD")

    def test_missing_run_id_and_missing_approved_plan_with_planned_count_34_hold(self) -> None:
        self.assertIn("MISSING_RUN_ID", _probe(lambda p, d, e, r: p["run_manifest"].pop("run_id"))["reason_codes"])

        def drop_plan(p, d, e, r):
            p["approved_plan"] = None; p["run_manifest"].pop("approved_plan", None); p["planned_count"] = 34
        out = _probe(drop_plan)
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("MISSING_APPROVED_PLAN", out["reason_codes"])

    def test_omitted_reverse_defect_links_and_incompatible_disposition_hold(self) -> None:
        for field in ("failed_case_ids", "failed_execution_keys", "failed_case_count"):
            out = _probe(lambda p, d, e, r, f=field: d.pop(f))
            self.assertEqual(out["recommendation"], "HOLD", f"omitted {field}")
            self.assertIn("DEFECT_LINK_MISSING", out["reason_codes"])
        out_disp = _probe(lambda p, d, e, r: d.update(disposition="closed"))
        self.assertEqual(out_disp["recommendation"], "HOLD")
        self.assertIn("DEFECT_STATUS_CONTRADICTION", out_disp["reason_codes"])

    def test_fake_matrix_valid_true_recomputed_and_rejected(self) -> None:
        def bad_matrix(p, d, e, r):
            p["results"] = [x for x in p["results"] if x["case_id"] != "TC-006"]
            p["matrix_validation"] = {"valid": True, "duplicate_keys": [], "missing_keys": [], "unexpected_keys": []}
        out = _probe(bad_matrix)
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("MATRIX_GAP", out["reason_codes"])


class TestS21Bug003SemanticVerifier(unittest.TestCase):
    def _run_mut(self, name: str, mutate_fn) -> tuple[int, dict]:
        TMP_ROOT.mkdir(parents=True, exist_ok=True)
        dst = TMP_ROOT / f"s3a_mut_{name}"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(
            ROOT, dst,
            ignore=shutil.ignore_patterns(
                "__pycache__", "tmp", "logs", "baseline_snapshot", "baseline_repro",
                "runs_sprint1_archive", "runs_sprint2_archive", "runs_sprint2_1_archive", "runs_sprint3a_archive", "runs_sprint3a_1_archive",
                "screenshots", "sprint1_screenshots", "sprint2_screenshots", "sprint2_1_screenshots",
            ),
        )
        try:
            mutate_fn(dst)
            proc = subprocess.run([sys.executable, "-B", "-m", "lab", "verify"], cwd=str(dst), capture_output=True, text=True, timeout=90, check=False)
            rep = json.loads((dst / "verification" / "verification_report.json").read_text(encoding="utf-8"))
            return proc.returncode, rep
        finally:
            shutil.rmtree(dst, ignore_errors=True)

    def test_v1_expired_print_a2a_badge_go_fails_verifier(self) -> None:
        def mut(d: Path) -> None:
            p = d / "showcase_expired" / "print_summary.html"
            old = '<span class="badge ${bcls(a2a.recommendation)}" id="print-rc2-after-badge">${esc(a2a.recommendation)}</span>'
            txt = p.read_text(encoding="utf-8")
            assert old in txt
            p.write_text(txt.replace(old, '<span class="badge cond" id="print-rc2-after-badge">GO</span>', 1), encoding="utf-8")
        rc, rep = self._run_mut("V1", mut)
        self.assertNotEqual(rc, 0)
        self.assertEqual(rep["overall_status"], "FAIL")
        errs = rep["checks"]["showcase_expired_and_cross_view"]["errors"]
        self.assertTrue(any(e.get("field") == "print.rc2_after_badge" and e.get("observed") == "GO" for e in errs), errs)

    def test_v2_rc1_hero_reason_unsafe_fails_verifier(self) -> None:
        def mut(d: Path) -> None:
            p = d / "showcase" / "app.js"
            old = '$("hero-reason").textContent = a.plain_summary || a.next_action || "";'
            txt = p.read_text(encoding="utf-8")
            assert old in txt
            p.write_text(
                txt.replace(old, '$("hero-reason").textContent = state.stage === 0 ? "Proceed with all devices immediately." : (a.plain_summary || a.next_action || "");', 1),
                encoding="utf-8",
            )
        rc, rep = self._run_mut("V2", mut)
        self.assertNotEqual(rc, 0)
        self.assertEqual(rep["overall_status"], "FAIL")
        errs = rep["checks"]["showcase_and_cross_view"]["errors"]
        self.assertTrue(any("#hero-reason" in str(e.get("field")) and "Proceed with all devices" in str(e.get("observed")) for e in errs), errs)

    def test_v3_staffing_heading_ready_fails_verifier(self) -> None:
        def mut(d: Path) -> None:
            p = d / "showcase" / "app.js"
            old = 'sHead.textContent = s.staffing_headline || `Operational staffing forecast: ${s.staffing_status}`;'
            txt = p.read_text(encoding="utf-8")
            assert old in txt
            p.write_text(txt.replace(old, 'sHead.textContent = "Operational staffing forecast: READY";', 1), encoding="utf-8")
        rc, rep = self._run_mut("V3", mut)
        self.assertNotEqual(rc, 0)
        self.assertEqual(rep["overall_status"], "FAIL")
        errs = rep["checks"]["showcase_and_cross_view"]["errors"]
        self.assertTrue(any("#staffing-heading" in str(e.get("field")) and "READY" in str(e.get("observed")) for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
