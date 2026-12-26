"""Tests for Phase 7 end-to-end verification, checksums, and privacy/boundary scan."""
from __future__ import annotations

import unittest
from pathlib import Path

from lab.verify import run_full_verification


ROOT = Path(__file__).resolve().parent.parent


class TestPhase7Verify(unittest.TestCase):
    def test_full_verification_passes(self) -> None:
        report = run_full_verification(ROOT)
        self.assertEqual(report["overall_status"], "PASS", report)
        for name, detail in report["checks"].items():
            self.assertTrue(detail["passed"], f"Check failed: {name} -> {detail}")


if __name__ == "__main__":
    unittest.main()
