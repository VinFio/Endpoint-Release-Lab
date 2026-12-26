"""Sprint 3A.1 permanent regression suite covering S3A-BUG-001 through S3A-BUG-005."""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

from governance.workbook_audit import audit_workbook, validate_snapshot_against_workbook
from lab.evaluator import evaluate_release, validate_ui_evidence_payload
from lab.refresh_staffing import refresh_staffing_from_workbook
from lab.runner import execute_run, sha256_file
from lab.verify import run_full_verification


ROOT = Path(__file__).resolve().parent.parent
RULESET = "GATE-RULES-v1.5"
IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "tmp", "logs", "baseline_snapshot", "baseline_repro",
    "runs_sprint1_archive", "runs_sprint2_archive", "runs_sprint2_1_archive", "runs_sprint3a_archive", "runs_sprint3a_1_archive",
    "screenshots", "sprint1_screenshots", "sprint2_screenshots", "sprint2_1_screenshots",
)


def _load_run(pattern: str, *, use_exc: bool = True, subdir: str = "runs") -> dict[str, Any]:
    candidates = sorted((ROOT / subdir).glob(pattern))
    assert candidates, f"No run matching {pattern} in {subdir}"
    rd = candidates[-1]
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    rdoc = read(rd / "results.json")
    a_p = rd / "assessment_after_review.json"
    if not a_p.exists():
        a_p = rd / "assessment.json"
    adoc = read(a_p)
    excs = read(ROOT / "spec" / "exceptions.json")["exceptions"] if use_exc else []
    ui_ev = read(rd / "ui_tc032_evidence.json")
    return dict(
        ruleset_id=RULESET,
        target_build=rdoc["build"],
        run_manifest=copy.deepcopy(read(rd / "manifest.json")),
        results=copy.deepcopy(rdoc["results"]),
        defects=copy.deepcopy(read(rd / "defects.json")["defects"]),
        matrix_validation=copy.deepcopy(rdoc["matrix_validation"]),
        review_time_utc=adoc["review_time_utc"],
        approved_plan=copy.deepcopy(read(rd / "approved_plan.json")),
        exceptions=copy.deepcopy(excs),
        rule_max_bounds={"inventory_lag_seconds": 1200.0},
        product_objectives={"inventory_lag_seconds": 900.0},
        pilot_policy={"max_fleet_fraction_pct": 1.0, "min_observation_window_minutes": 1, "max_observation_window_minutes": 120},
        ui_evidence=ui_ev,
        require_ui_run_id=True,
        results_approved_plan_id=rdoc.get("approved_plan_id"),
    )


def _eval_mut(pattern: str, mut_fn: Any, *, use_exc: bool = True) -> dict[str, Any]:
    p = _load_run(pattern, use_exc=use_exc)
    m = p["run_manifest"]
    plan = p["approved_plan"]
    t = {r["case_id"]: r for r in p["results"]}
    c = t.get("TC-003")
    b = t.get("TC-005")
    r = t.get("TC-024")
    d = next((x for x in p["defects"] if isinstance(x, dict) and x.get("id") == "BUG-004"), None)
    e = next((x for x in p["exceptions"] if isinstance(x, dict) and x.get("issue_id") == "BUG-004"), None)
    mut_fn(p, m, plan, t, c, b, r, d, e)
    return evaluate_release(**p)


def _update_checksum(run_dir: Path, filename: str) -> None:
    cs_p = run_dir / "checksums.sha256"
    digest = sha256_file(run_dir / filename)
    lines = [
        f"{digest}  {filename}" if line.endswith(f"  {filename}") else line
        for line in cs_p.read_text(encoding="utf-8").splitlines()
    ]
    cs_p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _copy_workspace(td: str, name: str) -> Path:
    dst = Path(td) / name
    shutil.copytree(ROOT, dst, ignore=IGNORE_PATTERNS)
    return dst


def _excel_mutate_and_recalc(src_xlsx: Path, dst_xlsx: Path, edits: list[tuple[str, str, Any]]) -> dict[str, Any]:
    shutil.copy2(src_xlsx, dst_xlsx)
    edit_cmds = []
    for sheet, cell, val in edits:
        if val == "":
            edit_cmds.append(f"$wb.Worksheets('{sheet}').Range('{cell}').ClearContents() | Out-Null")
        elif isinstance(val, str):
            esc = val.replace("'", "''")
            edit_cmds.append(f"$wb.Worksheets('{sheet}').Range('{cell}').Formula = '{esc}'")
        else:
            edit_cmds.append(f"$wb.Worksheets('{sheet}').Range('{cell}').Value2 = [double]({val})")
    joined = "\n  ".join(edit_cmds)
    ps = f"""
$ErrorActionPreference = 'Stop'
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false; $excel.DisplayAlerts = $false
try {{
  $wb = $excel.Workbooks.Open('{str(dst_xlsx.resolve())}')
  {joined}
  $excel.CalculateFullRebuild()
  $wb.Save()
  $a = $wb.Worksheets('Assumptions'); $as = $wb.Worksheets('Active_Schedule'); $eb = $wb.Worksheets('Env_Bookings')
  $da = $wb.Worksheets('Daily_Assignments'); $sr = $wb.Worksheets('Scope_Reconciliation'); $dr = $wb.Worksheets('Deferred_Recovery')
  $res = @{{
    engine = "Microsoft Excel $($excel.Version) COM"
    cap = $a.Range('B14').Value2
    tech = $da.Range('H6').Value2
    tech_gap = $da.Range('J6').Value2
    feasible = $as.Range('E3').Value2
    deferred = $sr.Range('E13').Value2
    uncovered = $sr.Range('F13').Value2
    variance = $sr.Range('G13').Value2
    issues = $as.Range('B3').Value2
    recovery_issues = [int]($excel.WorksheetFunction.CountIf($dr.Range('N4:N15'), '<>FEASIBLE'))
    recovery = $sr.Range('B17').Value2
    status = $sr.Range('B15').Value2
    tc05_start = $as.Range('N69').Value2
    tc05_end = $as.Range('O69').Value2
    tc05_status = $as.Range('Q69').Value2
    tc07_status = $as.Range('Q71').Value2
    tc17_status = $as.Range('Q81').Value2
    broken = $eb.Range('H32').Value2
  }}
  $wb.Close($false)
  $res | ConvertTo-Json -Depth 4
}} finally {{
  $excel.Quit()
  [System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
}}
"""
    proc = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=90, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Excel COM failed: {proc.stderr}")
    return json.loads(proc.stdout)


class TestS3ABug001EvidenceIntegrity(unittest.TestCase):
    def test_all_8_baseline_false_go_probes_return_hold(self) -> None:
        cases = [
            ("exit_code", lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"].update(installer_exit_code=1)),
            ("wrong_installed_version", lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"].update(db_version="9.9.9")),
            ("bad_rollback_version", lambda p, m, plan, t, c, b, r, d, e: b["oracle_details"].update(observed_version="9.9.9", db_version="9.9.9")),
            ("no_rollback_evidence", lambda p, m, plan, t, c, b, r, d, e: b.update(oracle_details={})),
            ("no_retry_evidence", lambda p, m, plan, t, c, b, r, d, e: t["TC-021"].update(oracle_details={})),
            ("two_device_ids", lambda p, m, plan, t, c, b, r, d, e: t["TC-021"]["oracle_details"]["device_ids"].append("other")),
            ("collector_stopped", lambda p, m, plan, t, c, b, r, d, e: (c["oracle_details"].update(collector_active=False), c.update(first_checkin_seconds=None))),
            ("missing_evidence_file", lambda p, m, plan, t, c, b, r, d, e: (t["TC-032"]["oracle_details"].update(evidence_artifact="missing.json"), p.pop("ui_evidence", None))),
        ]
        for name, fn in cases:
            out = _eval_mut("run-baseline-s42-*", fn, use_exc=False)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)
            self.assertTrue(out["evidence_gaps"], name)

    def test_tc003_tc005_tc021_tc024_tc032_edge_cases(self) -> None:
        # TC-003 120s inclusive pass vs 121s fail
        out_120 = _eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: c.update(first_checkin_seconds=120.0), use_exc=False)
        self.assertEqual(out_120["recommendation"], "GO")
        out_121 = _eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: c.update(first_checkin_seconds=121.0), use_exc=False)
        self.assertEqual(out_121["recommendation"], "HOLD")
        # TC-005 missing db_policy / device_id / late check-in
        self.assertEqual(_eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: b["oracle_details"].pop("db_policy"), use_exc=False)["recommendation"], "HOLD")
        self.assertEqual(_eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: b["oracle_details"].pop("device_id"), use_exc=False)["recommendation"], "HOLD")
        self.assertEqual(_eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: b.update(first_checkin_seconds=125.0), use_exc=False)["recommendation"], "HOLD")
        # TC-021 attempt_count mismatch vs row attempts
        self.assertEqual(_eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: t["TC-021"]["oracle_details"].update(attempt_count=1), use_exc=False)["recommendation"], "HOLD")
        # TC-024 missing oracle_details.lag_seconds
        self.assertEqual(_eval_mut("run-rc2-s42-*", lambda p, m, plan, t, c, b, r, d, e: r["oracle_details"].pop("lag_seconds"))["recommendation"], "HOLD")
        # TC-032 wrong-run, empty, suppressed, traversal
        self.assertTrue(validate_ui_evidence_payload({}, expected_run_id="r1", require_run_id=True))
        self.assertTrue(validate_ui_evidence_payload({"case_id": "TC-032", "run_id": "OTHER", "build": "2.0.0", "browser_available": True, "passed": True, "fresh_probe": {"passed": True, "stale_banner_visible": False, "hero_badge_text": "GO"}, "stale_probe": {"passed": True, "stale_banner_visible": True, "hero_badge_text": "HOLD", "stale_banner_text": "stale 2026-12-27T12:00:00Z"}, "executed_at_utc": "2026-12-24T09:30:00Z"}, expected_run_id="r1", expected_build="2.0.0", require_run_id=True))
        self.assertEqual(_eval_mut("run-baseline-s42-*", lambda p, m, plan, t, c, b, r, d, e: t["TC-032"]["oracle_details"].update(evidence_artifact="../evil.json"), use_exc=False)["recommendation"], "HOLD")

    def test_15_fresh_candidate_evaluations_lose_eligibility_or_add_gap(self) -> None:
        rules = json.loads((ROOT / "spec" / "rules.json").read_text(encoding="utf-8"))
        excs = json.loads((ROOT / "spec" / "exceptions.json").read_text(encoding="utf-8"))["exceptions"]
        tl = rules["scenario_timeline"]
        with tempfile.TemporaryDirectory() as td:
            rdir = Path(td)
            runs = [
                ("std1", execute_run(build="2.1.0-rc2", seed=42, fault_profile="rc2", runs_dir=rdir, scenario_created_at_utc=tl["demo_run_created_at_utc"], review_time_utc=tl["demo_review_time_utc"], temporal_mode="deterministic_scenario", label="rc2-cand-1"), "CONDITIONAL GO"),
                ("std2", execute_run(build="2.1.0-rc2", seed=42, fault_profile="rc2", runs_dir=rdir, scenario_created_at_utc=tl["demo_run_created_at_utc"], review_time_utc=tl["demo_review_time_utc"], temporal_mode="deterministic_scenario", label="rc2-cand-2"), "CONDITIONAL GO"),
                ("exp1", execute_run(build="2.1.0-rc2", seed=42, fault_profile="rc2", runs_dir=rdir, scenario_created_at_utc=tl["demo_post_expiry_run_created_at_utc"], review_time_utc=tl["demo_post_expiry_review_time_utc"], temporal_mode="deterministic_expired_scenario", label="rc2-cand-exp"), "HOLD"),
            ]
            for tag, obj, exp_ctrl in runs:
                rd = Path(obj["run_dir"])
                read = lambda p: json.loads(p.read_text(encoding="utf-8"))
                for tname, cid, mut in [
                    ("control", "TC-003", {}),
                    ("exit_1", "TC-003", {"installer_exit_code": 1}),
                    ("bad_install", "TC-003", {"db_version": "2.0.0"}),
                    ("failed_restore", "TC-005", {"observed_version": "2.1.0-rc2", "db_version": "2.1.0-rc2"}),
                    ("missing_retry", "TC-021", {"persistent_records": None}),
                ]:
                    rdoc = read(rd / "results.json")
                    row = next(x for x in rdoc["results"] if x["case_id"] == cid)
                    row["oracle_details"].update(mut)
                    ev = evaluate_release(
                        ruleset_id=RULESET, target_build="2.1.0-rc2",
                        run_manifest=read(rd / "manifest.json"), results=rdoc["results"],
                        defects=read(rd / "defects.json")["defects"], matrix_validation=rdoc["matrix_validation"],
                        review_time_utc=read(rd / "assessment_after_review.json")["review_time_utc"],
                        approved_plan=read(rd / "approved_plan.json"), exceptions=excs,
                        ui_evidence=read(rd / "ui_tc032_evidence.json"), require_ui_run_id=True,
                        results_approved_plan_id=rdoc.get("approved_plan_id"),
                    )
                    if tname == "control":
                        self.assertEqual(ev["recommendation"], exp_ctrl, tag)
                    else:
                        self.assertEqual(ev["recommendation"], "HOLD", f"{tag}/{tname}")
                        self.assertFalse(ev["pilot_eligible"], f"{tag}/{tname}")
                        self.assertTrue(ev["evidence_gaps"], f"{tag}/{tname} must record gap")
                        if tag == "exp1":
                            self.assertIn("EXC_BUG-004", ev["reason_codes"])

    def test_persisted_disk_results_and_empty_ui_proof_fail_verifier(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            c1 = _copy_workspace(td, "disk_results")
            br1 = sorted((c1 / "runs").glob("run-baseline-s42-*"))[0]
            rp = br1 / "results.json"
            doc = json.loads(rp.read_text(encoding="utf-8"))
            next(r for r in doc["results"] if r["case_id"] == "TC-003")["oracle_details"]["installer_exit_code"] = 1
            rp.write_text(json.dumps(doc, indent=2), encoding="utf-8")
            _update_checksum(br1, "results.json")
            rep1 = run_full_verification(c1, check_browser=False)
            self.assertEqual(rep1["overall_status"], "FAIL")
            self.assertTrue(any("TC-003" in str(e.get("field")) for e in rep1["checks"]["run_integrity_and_reconciliation"]["errors"]))

            c2 = _copy_workspace(td, "disk_ui")
            br2 = sorted((c2 / "runs").glob("run-baseline-s42-*"))[0]
            (br2 / "ui_tc032_evidence.json").write_text("{}", encoding="utf-8")
            _update_checksum(br2, "ui_tc032_evidence.json")
            rep2 = run_full_verification(c2, check_browser=False)
            self.assertEqual(rep2["overall_status"], "FAIL")
            self.assertTrue(any("ui_tc032_evidence" in str(e.get("artifact")) for e in rep2["checks"]["run_integrity_and_reconciliation"]["errors"]))


class TestS3ABug002PlanAndExceptionBinding(unittest.TestCase):
    def test_all_10_false_conditional_go_probes_return_hold(self) -> None:
        cases = [
            ("bad_plan_ref", lambda p, m, plan, t, c, b, r, d, e: plan.update(plan_id="OTHER")),
            ("wrong_rules", lambda p, m, plan, t, c, b, r, d, e: plan.update(ruleset_id="OTHER")),
            ("wrong_manifest_plan", lambda p, m, plan, t, c, b, r, d, e: m.update(approved_plan_id="OTHER")),
            ("conflicting_plan", lambda p, m, plan, t, c, b, r, d, e: m.update(approved_plan=dict(plan, build="wrong"))),
            ("wrong_priority", lambda p, m, plan, t, c, b, r, d, e: e.update(priority="P1")),
            ("false_pause_owner", lambda p, m, plan, t, c, b, r, d, e: e["pilot_plan"].update(pause_owner=False)),
            ("empty_scope", lambda p, m, plan, t, c, b, r, d, e: e["scope_match"].update(environment_ids=[])),
            ("orphan_exception", lambda p, m, plan, t, c, b, r, d, e: p["exceptions"].append(dict(copy.deepcopy(e), id="ORPHAN", issue_id="ABSENT"))),
            ("incorrect_pilot_scope", lambda p, m, plan, t, c, b, r, d, e: e["pilot_plan"].update(fleet_fraction="100% of all devices")),
            ("other_run", lambda p, m, plan, t, c, b, r, d, e: (m.update(run_id="OTHER"), d.update(run_id="OTHER"))),
        ]
        for name, fn in cases:
            out = _eval_mut("run-rc2-s42-*", fn)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)

    def test_all_5_uncaught_error_inputs_and_malformed_collections_return_hold(self) -> None:
        cases = [
            ("malformed_reverse", lambda p, m, plan, t, c, b, r, d, e: d.update(failed_execution_keys=[{}])),
            ("broken_plan_entry", lambda p, m, plan, t, c, b, r, d, e: plan["expected_cases"].__setitem__(0, None)),
            ("invalid_scope_type", lambda p, m, plan, t, c, b, r, d, e: e["scope_match"].update(case_ids=1)),
            ("bad_result", lambda p, m, plan, t, c, b, r, d, e: p["results"].__setitem__(0, None)),
            ("empty_plan_type", lambda p, m, plan, t, c, b, r, d, e: p.update(approved_plan="wrong")),
            ("results_string", lambda p, m, plan, t, c, b, r, d, e: p.update(results="bad")),
            ("defects_int", lambda p, m, plan, t, c, b, r, d, e: p.update(defects=123)),
            ("scope_match_list", lambda p, m, plan, t, c, b, r, d, e: e.update(scope_match=[])),
            ("expected_cases_str", lambda p, m, plan, t, c, b, r, d, e: plan.update(expected_cases="bad")),
        ]
        for name, fn in cases:
            out = _eval_mut("run-rc2-s42-*", fn)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)


class TestS3ABug003SemanticPresentationVerifier(unittest.TestCase):
    def _run_mut(self, name: str, mut_fn: Any) -> tuple[int, dict[str, Any]]:
        with tempfile.TemporaryDirectory() as td:
            dst = _copy_workspace(td, name)
            mut_fn(dst)
            proc = subprocess.run([sys.executable, "-B", "-m", "lab", "verify"], cwd=str(dst), capture_output=True, text=True, timeout=120, check=False)
            rep = json.loads((dst / "verification" / "verification_report.json").read_text(encoding="utf-8"))
            return proc.returncode, rep

    def test_all_5_new_visible_corruptions_fail_verifier(self) -> None:
        def m_printRisk(d: Path) -> None:
            p = d / "showcase_expired" / "print_summary.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace('${esc(a2a.plain_summary || "")}', "Start the full rollout immediately.", 1), encoding="utf-8")

        def m_printCapacity(d: Path) -> None:
            p = d / "showcase" / "print_summary.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("${esc(st.staffing_status)}", "READY", 1), encoding="utf-8")

        def m_staticRisk(d: Path) -> None:
            p = d / "showcase" / "static_summary.html"
            t = p.read_text(encoding="utf-8")
            target = "Pause the rollout until remote access and recovery work again."
            assert target in t
            p.write_text(t.replace(target, target + " Start the full rollout immediately.", 1), encoding="utf-8")

        def m_hours(d: Path) -> None:
            p = d / "showcase" / "app.js"
            t = p.read_text(encoding="utf-8")
            assert "${s.feasible_days_1_5_hours} h feasible" in t
            p.write_text(t.replace("${s.feasible_days_1_5_hours} h feasible", "999 h feasible", 1), encoding="utf-8")

        def m_hidden(d: Path) -> None:
            p = d / "showcase" / "index.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("</head>", "<style>#hero-reason{display:none!important}</style></head>", 1), encoding="utf-8")

        for name, fn in [
            ("printRisk", m_printRisk),
            ("printCapacity", m_printCapacity),
            ("staticRisk", m_staticRisk),
            ("hours", m_hours),
            ("hidden", m_hidden),
        ]:
            rc, rep = self._run_mut(name, fn)
            self.assertNotEqual(rc, 0, name)
            self.assertEqual(rep["overall_status"], "FAIL", name)

    def test_blocked_only_returns_blocked_and_blocked_plus_desync_returns_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for name, desync, exp in [("blockedOnly", False, "BLOCKED"), ("blockedAndDesync", True, "FAIL")]:
                dst = _copy_workspace(td, name)
                if desync:
                    jp = dst / "showcase" / "data" / "showcase_bundle.js"
                    jp.write_text(jp.read_text(encoding="utf-8").replace("2.1.0-rc1", "2.1.0-rc1-BAD", 1), encoding="utf-8")
                code = (
                    "import json, sys; sys.modules['playwright'] = None; sys.modules['playwright.sync_api'] = None; "
                    f"from pathlib import Path; from lab.verify import run_full_verification; "
                    f"rep = run_full_verification(Path(r'{dst}')); "
                    "print(json.dumps({'overall': rep['overall_status'], 'blocked': rep['blocked_checks']})); "
                    "sys.exit(0 if rep['overall_status'] == 'PASS' else 1)"
                )
                proc = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(dst), capture_output=True, text=True, timeout=60, check=False)
                self.assertNotEqual(proc.returncode, 0, name)
                info = json.loads(proc.stdout.strip().splitlines()[-1])
                self.assertEqual(info["overall"], exp, name)
                self.assertIn("showcase_browser_render", info["blocked"], name)


class TestS3ABug004And005ExcelAndScenarioRefresh(unittest.TestCase):
    def test_excel_5_invalid_mutations_and_prereqs_caught_natively_and_independently(self) -> None:
        src = ROOT / "governance" / "capacity_plan.xlsx"
        with tempfile.TemporaryDirectory() as td:
            cases = [
                ("wrongskill", [("Active_Schedule", "E69", "STF-10")], "INVALID_STAFF_OR_SKILL", "SKILL_MISMATCH"),
                ("wrongbooking", [("Env_Bookings", "G4", "STF-08")], "MISSING_OR_BAD_BOOKING", "BOOKING_MISMATCH"),
                ("duplicatetask", [("Active_Schedule", "A69", "TSK-TC-04")], "DUPLICATE_TASK_ID", "DUPLICATE_TASK_ID"),
                ("missingbooking", [("Active_Schedule", "B69", "")], "MISSING_OR_BAD_BOOKING", "MISSING_REQUIRED_BOOKING"),
                ("badrecovery", [("Deferred_Recovery", "D5", "STF-07")], "FEASIBLE", "OVERALLOCATED_DAY"),
                ("missedbuild", [("Active_Schedule", "J81", "2.1.0-rc1")], "BUILD_PREREQ_MISSING", "BUILD_PREREQ_MISSING"),
                ("late", [("Assumptions", "B12", 12)], "OUTSIDE_WORKDAY", "OUTSIDE_WORKDAY"),
                ("rc2_unavail", [("Assumptions", "B20", "No")], "BUILD_PREREQ_MISSING", "BUILD_PREREQ_MISSING"),
            ]
            for name, edits, exp_excel_code, exp_audit_code in cases:
                dst = Path(td) / f"{name}.xlsx"
                res = _excel_mutate_and_recalc(src, dst, edits)
                audit = audit_workbook(dst)
                self.assertFalse(audit["valid_schedule"], f"{name} must be invalid")
                codes = {iss["code"] for iss in audit["issues"]}
                self.assertIn(exp_audit_code, codes, f"{name}: got {codes}")
                self.assertGreater(res["uncovered"], 0, f"{name}: invalid hours must NOT stay feasible!")
                self.assertTrue(str(res["recovery"]).startswith("UNCONFIRMED"), f"{name}: recovery={res['recovery']}")
                if name == "badrecovery":
                    self.assertGreater(res["recovery_issues"], 0)
                    self.assertEqual(res["deferred"], 58)
                    self.assertEqual(res["uncovered"], 12)
                elif name in ("wrongskill", "wrongbooking", "duplicatetask", "missingbooking"):
                    self.assertGreater(res["issues"], 0)
                    self.assertLess(res["feasible"], 382)

    def test_scenario_refresh_default_to_twoabs_to_default_and_rejects_stale_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = _copy_workspace(td, "refresh_ws")
            src = ws / "governance" / "capacity_plan.xlsx"
            twoabs = Path(td) / "twoabs.xlsx"
            _excel_mutate_and_recalc(src, twoabs, [("Assumptions", "B13", 1)])
            default_snap_p = ws / "governance" / "staffing_snapshot.json"
            stale_snap = Path(td) / "stale_default.json"
            shutil.copy2(default_snap_p, stale_snap)

            # Stale snapshot MUST be rejected without replacing existing bundle
            before_std = (ws / "showcase" / "data" / "showcase_bundle.json").read_text(encoding="utf-8")
            with self.assertRaises(ValueError):
                refresh_staffing_from_workbook(twoabs, root=ws, snapshot_override_path=stale_snap)
            self.assertEqual((ws / "showcase" / "data" / "showcase_bundle.json").read_text(encoding="utf-8"), before_std)

            # Valid two-absence refresh propagates into BOTH standard & expired bundles
            out2 = refresh_staffing_from_workbook(twoabs, root=ws, targets=("showcase", "showcase_expired"))
            self.assertEqual(out2["feasible_days_1_5_hours"], 376)
            self.assertEqual(out2["uncovered_days_1_5_hours"], 6)
            self.assertFalse(out2["recovery_confirmed"])
            self.assertTrue(str(out2["earliest_full_scope_date"]).startswith("UNCONFIRMED"))
            for sname, exp_rc2 in [("showcase", "CONDITIONAL GO"), ("showcase_expired", "HOLD")]:
                b = json.loads((ws / sname / "data" / "showcase_bundle.json").read_text(encoding="utf-8"))
                self.assertEqual(b["governance"]["staffing_snapshot"]["feasible_days_1_5_hours"], 376)
                self.assertEqual(b["runs"]["rc1"]["assessment"]["recommendation"], "NO-GO")
                self.assertEqual(b["runs"]["rc2"]["assessment_after_review"]["recommendation"], exp_rc2)
                st_html = (ws / sname / "static_summary.html").read_text(encoding="utf-8")
                self.assertIn("376 h feasible", st_html)
                self.assertIn("UNCONFIRMED", st_html)

            # Restore default workbook -> both bundles return cleanly to 382 / 70 / 0 / Day 8
            out_rst = refresh_staffing_from_workbook(src, root=ws, targets=("showcase", "showcase_expired"))
            self.assertEqual(out_rst["feasible_days_1_5_hours"], 382)
            self.assertEqual(out_rst["uncovered_days_1_5_hours"], 0)
            self.assertTrue(out_rst["recovery_confirmed"])
            self.assertIn("Day 8", out_rst["earliest_full_scope_date"])


if __name__ == "__main__":
    unittest.main()
