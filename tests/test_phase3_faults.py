"""Tests for Phase 3 fault injection, isolation, combined RC1/RC2 runs, and RCAs."""
from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class TestPhase3Faults(unittest.TestCase):
    def setUp(self) -> None:
        self.bundle = json.loads((ROOT / "showcase" / "data" / "showcase_bundle.json").read_text(encoding="utf-8"))
        self.runs_dir = ROOT / "runs"

    def _find_latest_run(self, prefix: str) -> Path:
        matches = sorted(self.runs_dir.glob(f"run-{prefix}-*"))
        self.assertTrue(matches, f"Missing run matching {prefix}")
        return matches[-1]

    def test_control_and_isolated_fault_detection(self) -> None:
        ctrl = json.loads((self._find_latest_run("iso-control") / "defects.json").read_text(encoding="utf-8"))
        self.assertEqual(ctrl["defects"], [])
        for bug in ("bug_001", "bug_002", "bug_003", "bug_004"):
            expected_id = bug.upper().replace("_", "-")
            defs = json.loads((self._find_latest_run(f"iso-only_{bug}") / "defects.json").read_text(encoding="utf-8"))
            self.assertEqual([d["id"] for d in defs["defects"]], [expected_id])

    def test_rc1_simultaneous_faults_and_distinct_defect_counts(self) -> None:
        rc1 = self.bundle["runs"]["rc1"]
        bug_ids = {d["id"] for d in rc1["defects"]}
        self.assertEqual(bug_ids, {"BUG-001", "BUG-002", "BUG-003", "BUG-004"})
        # BUG-003 causes multiple failed checks (core rollback cells + server + TC-022)
        bug003 = next(d for d in rc1["defects"] if d["id"] == "BUG-003")
        self.assertGreater(bug003["failed_case_count"], 1)
        self.assertNotEqual(len(rc1["defects"]), rc1["assessment"]["metrics"]["failed"])

    def test_rc2_retains_bug004_as_failed_even_after_acceptance(self) -> None:
        rc2 = self.bundle["runs"]["rc2"]
        self.assertEqual([d["id"] for d in rc2["defects"]], ["BUG-004"])
        tc024 = next(r for r in rc2["results"] if r["case_id"] == "TC-024")
        self.assertEqual(tc024["status"], "failed")
        self.assertEqual(rc2["assessment_before_review"]["recommendation"], "HOLD")
        self.assertEqual(rc2["assessment_after_review"]["recommendation"], "CONDITIONAL GO")

    def test_rcas_contain_rejected_hypotheses_with_evidence(self) -> None:
        rcas = self.bundle["runs"]["rc1"]["rcas"]
        self.assertEqual({r["id"] for r in rcas}, {"RCA-001", "RCA-003"})
        for rca in rcas:
            rejected = [h for h in rca["competing_hypotheses"] if h["status"] == "REJECTED"]
            self.assertGreaterEqual(len(rejected), 1, rca["id"])
            self.assertTrue(all(len(h["evidence"]) > 10 for h in rejected))


if __name__ == "__main__":
    unittest.main()
