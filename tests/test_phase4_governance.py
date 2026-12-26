"""Tests for Phase 4 & Sprint 3A S2.1-BUG-004 / S2.1-BUG-005 workbook & snapshot."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent.parent
GOV = ROOT / "governance"


class TestPhase4Governance(unittest.TestCase):
    def test_workbook_verification_reconciles(self) -> None:
        v = json.loads((GOV / "workbook_verification.json").read_text(encoding="utf-8"))
        self.assertTrue(v["passed"])
        self.assertTrue(v["native_recalculation_performed"])
        self.assertIn("Microsoft Excel", v["engine"])
        self.assertEqual(v["active_schedule_row_count"], 78)
        self.assertEqual(v["deferred_recovery_row_count"], 12)
        d = v["default_1day_abs"]
        self.assertEqual(d["baseline_cap"], 570)
        self.assertEqual(d["planned"], 452)
        self.assertEqual(d["headroom"], 118)
        self.assertEqual(d["revised_cap"], 564)
        self.assertEqual(d["revised_margin"], 112)
        self.assertEqual(d["tech_avail"], 114)
        self.assertEqual(d["tech_req"], 184)
        self.assertEqual(d["tech_balance"], -70)
        self.assertEqual(d["feasible_total"], 382)
        self.assertEqual(d["deferred_total"], 70)
        self.assertEqual(d["uncovered_total"], 0)
        self.assertEqual(d["reconc_variance"], 0)
        self.assertEqual(d["active_schedule_issues"], 0)
        self.assertEqual(d["recovery_issues"], 0)
        self.assertEqual(d["env_conflicts"], 0)
        self.assertEqual(d["person_conflicts"], 0)
        self.assertEqual(d["broken_links"], 0)
        self.assertEqual(d["s2_bug_004_a"], "PERSON_CONFLICT")
        self.assertEqual(d["s2_bug_004_b"], "PERSON_CONFLICT")
        self.assertEqual(d["tc05_eff_start_delay4"], 13)
        self.assertEqual(d["tc05_eff_end_delay4"], 19)
        self.assertEqual(d["tc07_feas_1abs"], "FEASIBLE")
        # 0/0/4
        s0 = v["scenario_0_0_4"]
        self.assertEqual(s0["total_cap"], 570)
        self.assertEqual(s0["tech_avail"], 120)
        self.assertEqual(s0["tech_unused"], 6)
        self.assertEqual(s0["tech_gap"], -64)
        # 1/1/4
        s2 = v["scenario_1_1_4"]
        self.assertEqual(s2["total_cap"], 558)
        self.assertEqual(s2["tech_avail"], 108)
        self.assertEqual(s2["tech_gap"], -76)
        self.assertEqual(s2["tc07_feas"], "INFEASIBLE_ABSENT")
        self.assertEqual(s2["feasible"], 376)
        self.assertEqual(s2["uncovered"], 6)
        self.assertTrue(str(s2["recovery"]).startswith("UNCONFIRMED"))
        # 1/0/0
        sd = v["scenario_1_0_0"]
        self.assertEqual(sd["tc05_eff_start"], 9)
        self.assertEqual(sd["tc05_eff_end"], 15)
        self.assertEqual(sd["dep_tasks_delayed"], 0)
        # 1/0/12 (late RC1)
        sl = v["scenario_1_0_12"]
        self.assertEqual(sl["tc05_feas"], "OUTSIDE_WORKDAY")
        self.assertGreater(sl["uncovered"], 0)
        self.assertTrue(str(sl["recovery"]).startswith("UNCONFIRMED"))
        # RC2 unavailable
        sr2 = v["scenario_rc2_unavailable"]
        self.assertEqual(sr2["tc17_feas"], "BUILD_PREREQ_MISSING")
        self.assertGreater(sr2["uncovered"], 0)
        self.assertTrue(str(sr2["recovery"]).startswith("UNCONFIRMED"))
        # conflict injection
        ci = v["conflict_injection_probe"]
        self.assertGreaterEqual(ci["injected_issues"], 2)
        self.assertEqual(ci["restored_issues"], 0)
        self.assertFalse(v["macros_present"])
        self.assertFalse(v["external_links_present"])

    def test_xlsx_all_452_hours_listed_and_no_rc2_before_day5(self) -> None:
        wb = load_workbook(GOV / "capacity_plan.xlsx", data_only=True)
        self.assertEqual(len(wb.sheetnames), 13)
        self.assertIn("Task_Catalog", wb.sheetnames)
        self.assertIn("Env_Inventory", wb.sheetnames)
        ws_as = wb["Active_Schedule"]
        active_sum = 0.0
        for r in range(6, 6 + 78):
            hrs = ws_as.cell(r, 11).value
            day = ws_as.cell(r, 6).value
            item = ws_as.cell(r, 3).value
            rc2_req = ws_as.cell(r, 13).value
            active_sum += float(hrs)
            if rc2_req == "Yes":
                self.assertEqual(day, 5, f"RC2 row {r} scheduled before Day 5!")
            if item == "Fix verification":
                self.assertEqual(day, 5, f"Fix verification row {r} scheduled before Day 5!")
        self.assertEqual(active_sum, 382.0)

        ws_dr = wb["Deferred_Recovery"]
        def_sum = sum(float(ws_dr.cell(r, 9).value) for r in range(4, 4 + 12))
        self.assertEqual(def_sum, 70.0)
        self.assertEqual(active_sum + def_sum, 452.0)

    def test_staffing_snapshot_matches_workbook(self) -> None:
        snap = json.loads((GOV / "staffing_snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual(snap["feasible_days_1_5_hours"], 382)
        self.assertEqual(snap["deferred_days_6_8_hours"], 70)
        self.assertEqual(snap["planned_effort_hours"], 452)
        self.assertEqual(snap["technical_shortfall_hours"], 70)
        self.assertEqual(snap["staffing_status"], "HOLD (Staffing Shortfall)")

    def test_all_five_scripted_events_have_owners_and_decisions(self) -> None:
        data = json.loads((GOV / "capacity_baseline.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["scripted_events"]), 5)
        for ev in data["scripted_events"]:
            self.assertTrue(ev["owner"])
            self.assertTrue(ev["decision"])
            self.assertTrue(ev["revised_forecast"])


if __name__ == "__main__":
    unittest.main()
