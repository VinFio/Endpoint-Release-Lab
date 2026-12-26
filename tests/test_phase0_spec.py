"""Tests for Phase 0 specification, failing fixtures, and forward/reverse traceability."""
from __future__ import annotations

import unittest
from pathlib import Path

from lab.trace import build_traceability_graph, navigate_forward, navigate_reverse
from spec.validate_spec import load_and_validate_spec_dir, validate_fixture_file


ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"


class TestPhase0Spec(unittest.TestCase):
    def test_release_brief_contains_required_elements(self) -> None:
        text = (SPEC / "release_brief.md").read_text(encoding="utf-8")
        for needle in ("10,000", "five business days", "2.0.0", "2.1.0-rc1", "2.1.0-rc2", "Explicit exclusions", "AI assistance"):
            self.assertIn(needle, text)

    def test_spec_validates_with_zero_errors(self) -> None:
        errors = load_and_validate_spec_dir(SPEC)
        self.assertEqual(errors, [])

    def test_failing_fixture_duplicate_id(self) -> None:
        errs = validate_fixture_file(SPEC / "fixtures" / "invalid_duplicate_id.json")
        self.assertTrue(any(e.startswith("DUPLICATE_ID") for e in errs), errs)

    def test_failing_fixture_broken_ref(self) -> None:
        errs = validate_fixture_file(SPEC / "fixtures" / "invalid_broken_ref.json")
        self.assertTrue(any(e.startswith("BROKEN_REF") for e in errs), errs)

    def test_failing_fixture_uncovered_p0(self) -> None:
        errs = validate_fixture_file(SPEC / "fixtures" / "invalid_uncovered_p0.json")
        self.assertTrue(any(e.startswith("UNCOVERED_P0") for e in errs), errs)

    def test_traceability_forward_and_reverse(self) -> None:
        graph = build_traceability_graph(spec_dir=SPEC)
        fwd = navigate_forward(graph, "REQ-003")
        self.assertEqual(fwd[0], "REQ-003")
        self.assertIn("RSK-002", fwd)
        self.assertIn("TC-003", fwd)
        self.assertIn("ENV-02", fwd)
        self.assertIn("BUG-001", fwd)
        self.assertIn("RCA-001", fwd)
        rev = navigate_reverse(graph, fwd[-1])
        self.assertEqual(rev[-1], "REQ-003")
        self.assertEqual(list(reversed(rev)), fwd)


if __name__ == "__main__":
    unittest.main()
