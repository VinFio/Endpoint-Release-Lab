"""Tests for Phase 2 core matrix uniqueness, boundaries, evidence gap vs timeout, and compat fixtures."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from lab.compat import evaluate_checkin_measurement, expected_core_keys, load_compat_fixtures, validate_core_matrix


ROOT = Path(__file__).resolve().parent.parent


class TestPhase2Matrix(unittest.TestCase):
    def test_healthy_12_keys_and_duplicate_detection(self) -> None:
        keys = expected_core_keys("2.1.0-rc2")
        self.assertEqual(len(keys), 12)
        rows = [{"execution_key": k, "core_matrix": True} for k in keys]
        self.assertTrue(validate_core_matrix(rows, "2.1.0-rc2")["valid"])

        # Replace one row with a duplicate -> count remains 12, two affected keys detected
        dup_rows = rows[:-1] + [{"execution_key": keys[0], "core_matrix": True}]
        self.assertEqual(len(dup_rows), 12)
        check = validate_core_matrix(dup_rows, "2.1.0-rc2")
        self.assertFalse(check["valid"])
        self.assertEqual(len(check["affected_keys"]), 2)
        self.assertIn(keys[0], check["duplicate_keys"])
        self.assertIn(keys[-1], check["missing_keys"])

    def test_checkin_boundaries_and_invalid_inputs(self) -> None:
        self.assertEqual(evaluate_checkin_measurement(120)["status"], "passed")
        r121 = evaluate_checkin_measurement(121)
        self.assertEqual(r121["status"], "failed")
        self.assertEqual(r121["classification"], "product_timeout")
        for bad in (-1, "45", None, float("nan"), float("inf")):
            res = evaluate_checkin_measurement(bad)
            self.assertEqual(res["status"], "blocked", f"Expected blocked for {bad!r}")

    def test_evidence_gap_distinct_from_product_timeout(self) -> None:
        gap = evaluate_checkin_measurement(None, collector_active=False)
        self.assertEqual(gap["classification"], "evidence_gap")
        timeout = evaluate_checkin_measurement(121, collector_active=True)
        self.assertEqual(timeout["classification"], "product_timeout")

    def test_bad_installer_version_or_identity_fails_even_if_timely(self) -> None:
        self.assertEqual(evaluate_checkin_measurement(30, installer_exit_code=1)["status"], "failed")
        self.assertEqual(evaluate_checkin_measurement(30, version_matches=False)["status"], "failed")
        self.assertEqual(evaluate_checkin_measurement(30, identity_matches=False)["status"], "failed")

    def test_compat_fixtures_186s_and_52s(self) -> None:
        fixtures = {f["id"]: f for f in load_compat_fixtures(ROOT / "spec")}
        r186 = evaluate_checkin_measurement(fixtures["COMPAT-186S"]["first_checkin_seconds"])
        r52 = evaluate_checkin_measurement(fixtures["COMPAT-52S"]["first_checkin_seconds"])
        self.assertEqual(r186["status"], "failed")
        self.assertEqual(r52["status"], "passed")

    def test_case_inventory_count_30_to_40_and_p0_dual_paths(self) -> None:
        cases = json.loads((ROOT / "spec" / "cases.json").read_text(encoding="utf-8"))["cases"]
        self.assertGreaterEqual(len(cases), 30)
        self.assertLessEqual(len(cases), 40)
        for req_id in ("REQ-001", "REQ-003", "REQ-006"):
            paths = {c["path_type"] for c in cases if c["requirement_id"] == req_id}
            self.assertIn("positive", paths, req_id)
            self.assertIn("failure_path", paths, req_id)


if __name__ == "__main__":
    unittest.main()
