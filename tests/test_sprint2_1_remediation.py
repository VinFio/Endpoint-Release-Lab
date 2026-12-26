"""Sprint 2.1 remediation regression tests (S2-BUG-001, S2-BUG-002, S2-BUG-003)."""
from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from lab.evaluator import evaluate_release
from lab.verify import run_full_verification


ROOT = Path(__file__).resolve().parent.parent


def _load_rc2_inputs() -> dict:
    # Prefer a fresh Sprint 3A RC2 run; fall back to archived Sprint 2.1 run only if before demo
    candidates = sorted((ROOT / "runs").glob("run-rc2-s42-*"))
    if not candidates:
        candidates = sorted((ROOT / "runs_sprint2_1_archive").glob("run-rc2-s42-*"))
    run = candidates[-1]
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    results_doc = read(run / "results.json")
    defects = read(run / "defects.json")["defects"]
    for d in defects:
        d.setdefault("status", "open")
    ui_ev = read(run / "ui_tc032_evidence.json")
    return dict(
        ruleset_id="GATE-RULES-v1.5",
        target_build=results_doc["build"],
        run_manifest=read(run / "manifest.json"),
        results=results_doc["results"],
        defects=defects,
        matrix_validation=results_doc["matrix_validation"],
        review_time_utc=read(run / "assessment.json")["review_time_utc"],
        approved_plan=read(run / "approved_plan.json"),
        exceptions=read(ROOT / "spec" / "exceptions.json")["exceptions"],
        rule_max_bounds={"inventory_lag_seconds": 1200.0},
        product_objectives={"inventory_lag_seconds": 900.0},
        ui_evidence=ui_ev,
    )


def _probe(fn):
    payload = _load_rc2_inputs()
    d = next(x for x in payload["defects"] if x["id"] == "BUG-004")
    e = next(x for x in payload["exceptions"] if x["issue_id"] == "BUG-004")
    r = next(x for x in payload["results"] if x["case_id"] == "TC-024")
    fn(payload, d, e, r)
    return evaluate_release(**payload)


class TestS2Bug001DefectIntegrity(unittest.TestCase):
    def test_valid_baseline_control_conditional_go(self) -> None:
        out = _probe(lambda p, d, e, r: None)
        self.assertEqual(out["recommendation"], "CONDITIONAL GO")
        self.assertTrue(out["pilot_eligible"])

    def test_missing_null_blank_and_unknown_severity_return_hold(self) -> None:
        for fn in [
            lambda p, d, e, r: d.pop("severity"),
            lambda p, d, e, r: d.update(severity=None),
            lambda p, d, e, r: d.update(severity="   "),
            lambda p, d, e, r: d.update(severity="unknown"),
        ]:
            out = _probe(fn)
            self.assertEqual(out["recommendation"], "HOLD")
            self.assertFalse(out["pilot_eligible"])
            self.assertIn("INVALID_DEFECT_SEVERITY", out["reason_codes"])

    def test_defect_build_mismatch_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: d.update(build="2.1.0-rc1"))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("DEFECT_BUILD_MISMATCH", out["reason_codes"])

    def test_closed_defect_with_active_failure_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: d.update(status="closed"))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("DEFECT_STATUS_CONTRADICTION", out["reason_codes"])

    def test_defect_wrong_failed_case_link_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: d.update(failed_case_ids=["TC-003"]))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("DEFECT_LINK_MISMATCH", out["reason_codes"])

    def test_duplicate_defect_record_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: p["defects"].append(copy.deepcopy(d)))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("DUPLICATE_DEFECT_ID", out["reason_codes"])

    def test_result_env_mismatch_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: r.update(env_id="ENV-08"))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("ENV_MISMATCH", out["reason_codes"])

    def test_result_missing_priority_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: r.pop("priority"))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertIn("PRIORITY_MISMATCH", out["reason_codes"])

    def test_verified_blocker_survives_malformed_defect(self) -> None:
        def mutate(p, d, e, r):
            d.pop("severity")  # gap on BUG-004
            tc3 = next(x for x in p["results"] if x["case_id"] == "TC-003")
            tc3["status"] = "failed"
            tc3["defect_id"] = "BUG-001"
            p["defects"].append({
                "id": "BUG-001", "severity": "Critical", "status": "open",
                "build": "2.1.0-rc2", "run_id": p["run_manifest"]["run_id"],
                "title": "Proxy lost", "failed_case_ids": ["TC-003"],
                "failed_execution_keys": [tc3["execution_key"]], "failed_case_count": 1,
            })
        out = _probe(mutate)
        self.assertEqual(out["recommendation"], "NO-GO")
        self.assertFalse(out["pilot_eligible"])
        self.assertIn("INVALID_DEFECT_SEVERITY", out["reason_codes"])


class TestS2Bug002ExceptionValidation(unittest.TestCase):
    def test_signed_string_false_and_non_bool_controls_return_hold(self) -> None:
        out1 = _probe(lambda p, d, e, r: e.update(signed="false"))
        self.assertEqual(out1["recommendation"], "HOLD")
        self.assertFalse(out1["pilot_eligible"])
        out2 = _probe(lambda p, d, e, r: e.update(pilot_controls_ready=1))
        self.assertEqual(out2["recommendation"], "HOLD")

    def test_requirement_mismatch_returns_hold(self) -> None:
        out = _probe(lambda p, d, e, r: e.update(requirement_id="REQ-001"))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertTrue(any("requirement_mismatch" in x for x in out["pending_exceptions"]))

    def test_missing_bound_never_bypasses_check(self) -> None:
        out1 = _probe(lambda p, d, e, r: e.pop("accepted_bound_seconds", None))
        self.assertEqual(out1["recommendation"], "HOLD")
        out2 = _probe(lambda p, d, e, r: (e.pop("accepted_bound_seconds", None), r.update(inventory_lag_seconds=1800)))
        self.assertEqual(out2["recommendation"], "HOLD")

    def test_bound_boundaries_1199_1200_1201(self) -> None:
        for lag, expected in [(1199.0, "CONDITIONAL GO"), (1200.0, "CONDITIONAL GO"), (1201.0, "HOLD")]:
            def mut(p, d, e, r, v=lag):
                r["inventory_lag_seconds"] = v
                if isinstance(r.get("oracle_details"), dict):
                    r["oracle_details"]["lag_seconds"] = v
            out = _probe(mut)
            self.assertEqual(out["recommendation"], expected, f"lag={lag}")
            # Technical test TC-024 stays FAILED even when accepted!
            self.assertEqual(out["metrics"]["failed"], 1)

    def test_invalid_observations_rejected(self) -> None:
        for bad in [-100, float("nan"), float("inf"), "1140", None, True]:
            out = _probe(lambda p, d, e, r, v=bad: r.update(inventory_lag_seconds=v))
            self.assertEqual(out["recommendation"], "HOLD", f"bad={bad!r}")
            self.assertFalse(out["pilot_eligible"])

    def test_bound_exceeding_rule_max_rejected(self) -> None:
        out = _probe(lambda p, d, e, r: e.update(accepted_bound_seconds=1500))
        self.assertEqual(out["recommendation"], "HOLD")
        self.assertTrue(any("exceeds_rule_max" in x for x in out["pending_exceptions"]))

    def test_approval_and_expiry_boundaries(self) -> None:
        for created, rev, expected in [
            ("2026-12-24T07:30:00Z", "2026-12-24T08:00:00Z", "HOLD"),          # before approval
            ("2026-12-24T08:30:00Z", "2026-12-24T09:00:00Z", "CONDITIONAL GO"), # exact approval start
            ("2026-12-24T09:30:00Z", "2026-12-24T12:00:00Z", "CONDITIONAL GO"), # inside window
            ("2026-12-25T12:00:00Z", "2026-12-25T18:00:00Z", "HOLD"),          # exact expiry (exclusive)
            ("2026-12-26T09:00:00Z", "2026-12-26T10:00:00Z", "HOLD"),          # after expiry
        ]:
            def mut(p, d, e, r, c=created, rv=rev):
                p["run_manifest"]["created_at_utc"] = c
                if isinstance(p.get("approved_plan"), dict):
                    p["approved_plan"]["frozen_at_utc"] = c
                p["review_time_utc"] = rv
            out = _probe(mut)
            self.assertEqual(out["recommendation"], expected, f"rev={rev}")


class TestS2Bug003CrossViewVerifier(unittest.TestCase):
    def _make_copy(self, td: str, name: str) -> Path:
        dst = Path(td) / name
        shutil.copytree(
            ROOT, dst,
            ignore=shutil.ignore_patterns("__pycache__", "tmp", "logs", "baseline_snapshot", "baseline_repro", "runs_sprint1_archive", "runs_sprint2_archive", "runs_sprint2_1_archive", "runs_sprint3a_archive", "runs_sprint3a_1_archive", "screenshots", "sprint1_screenshots", "sprint2_screenshots", "sprint2_1_screenshots"),
        )
        return dst

    def _write_both(self, dst: Path, rel_sub: str, fn) -> None:
        jp = dst / rel_sub / "data" / "showcase_bundle.json"
        jsp = dst / rel_sub / "data" / "showcase_bundle.js"
        data = json.loads(jp.read_text(encoding="utf-8"))
        fn(data)
        txt = json.dumps(data, indent=2)
        jp.write_text(txt, encoding="utf-8")
        jsp.write_text(f"window.__SHOWCASE_DATA__ = {txt};\n", encoding="utf-8")

    def test_all_8_audit_mutations_fail_verifier(self) -> None:
        mutations = [
            ("empty_print_body", lambda d: (d / "showcase" / "print_summary.html").write_text("<!doctype html><html><body></body></html>", encoding="utf-8"), True),
            ("empty_expired_json", lambda d: (d / "showcase_expired" / "data" / "showcase_bundle.json").write_text("{}", encoding="utf-8"), False),
            ("tamper_rc1_next_action", lambda d: self._write_both(d, "showcase", lambda j: j["runs"]["rc1"]["assessment"].update(next_action="Proceed with all devices immediately.")), False),
            ("tamper_tc003_checkin_5s", lambda d: self._write_both(d, "showcase", lambda j: next(r for r in j["runs"]["rc1"]["results"] if r["case_id"] == "TC-003").update(first_checkin_seconds=5)), False),
            ("tamper_static_rc1_100pct", lambda d: (d / "showcase" / "static_summary.html").write_text((d / "showcase" / "static_summary.html").read_text(encoding="utf-8").replace("17/29 (58.6%)", "29/29 (100.0%)"), encoding="utf-8"), False),
            ("desync_js", lambda d: (d / "showcase" / "data" / "showcase_bundle.js").write_text("window.__SHOWCASE_DATA__ = {};\n", encoding="utf-8"), False),
            ("tamper_rc2_after_go", lambda d: self._write_both(d, "showcase", lambda j: j["runs"]["rc2"]["assessment_after_review"].update(recommendation="GO")), False),
            ("delete_print_file", lambda d: (d / "showcase" / "print_summary.html").unlink(), False),
        ]
        for name, fn, need_browser in mutations:
            with tempfile.TemporaryDirectory() as td:
                c = self._make_copy(td, name)
                fn(c)
                rep = run_full_verification(c, check_browser=need_browser)
                self.assertEqual(rep["overall_status"], "FAIL", f"Mutation {name} unexpectedly returned {rep['overall_status']}!")


if __name__ == "__main__":
    unittest.main()
