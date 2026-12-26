"""Sprint 3A.2 permanent regression suite covering S3A.1-BUG-001 through S3A.1-BUG-005."""
from __future__ import annotations

import copy
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest.mock import patch

from governance.workbook_audit import audit_workbook
from lab.evaluator import evaluate_release
from lab.refresh_staffing import refresh_staffing_from_workbook
from lab.runner import sha256_file
from lab.verify import run_full_verification


ROOT = Path(__file__).resolve().parent.parent
RULESET = "GATE-RULES-v1.5"
IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "tmp", "tmp_repro", "logs", "baseline_snapshot", "baseline_repro",
    "runs_sprint1_archive", "runs_sprint2_archive", "runs_sprint2_1_archive",
    "runs_sprint3a_archive", "runs_sprint3a_1_archive",
    "screenshots", "sprint1_screenshots", "sprint2_screenshots", "sprint2_1_screenshots",
)

SEVEN_TARGETS = (
    "governance/staffing_snapshot.json",
    "showcase/data/showcase_bundle.json",
    "showcase/data/showcase_bundle.js",
    "showcase/static_summary.html",
    "showcase_expired/data/showcase_bundle.json",
    "showcase_expired/data/showcase_bundle.js",
    "showcase_expired/static_summary.html",
)


def _load_run(pattern: str, *, use_exc: bool = True) -> dict[str, Any]:
    candidates = sorted((ROOT / "runs").glob(pattern))
    assert candidates, f"No run matching {pattern}"
    rd = candidates[-1]
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    rdoc = read(rd / "results.json")
    ap = rd / "assessment_after_review.json"
    if not ap.exists():
        ap = rd / "assessment.json"
    return dict(
        ruleset_id=RULESET,
        target_build=rdoc["build"],
        run_manifest=copy.deepcopy(read(rd / "manifest.json")),
        results=copy.deepcopy(rdoc["results"]),
        defects=copy.deepcopy(read(rd / "defects.json")["defects"]),
        matrix_validation=copy.deepcopy(rdoc["matrix_validation"]),
        review_time_utc=read(ap)["review_time_utc"],
        approved_plan=copy.deepcopy(read(rd / "approved_plan.json")),
        exceptions=copy.deepcopy(read(ROOT / "spec" / "exceptions.json")["exceptions"]) if use_exc else [],
        rule_max_bounds={"inventory_lag_seconds": 1200.0},
        product_objectives={"inventory_lag_seconds": 900.0},
        pilot_policy={"max_fleet_fraction_pct": 1.0, "min_observation_window_minutes": 1, "max_observation_window_minutes": 120},
        ui_evidence=copy.deepcopy(read(rd / "ui_tc032_evidence.json")),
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
    cs = run_dir / "checksums.sha256"
    h = sha256_file(run_dir / filename)
    lines = [f"{h}  {filename}" if l.endswith(f"  {filename}") else l for l in cs.read_text(encoding="utf-8").splitlines()]
    cs.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _copy_ws(td: str, name: str) -> Path:
    dst = Path(td) / name
    shutil.copytree(ROOT, dst, ignore=IGNORE_PATTERNS)
    return dst


def _excel_mut(src_xlsx: Path, dst_xlsx: Path, edits: list[tuple[str, str, Any]]) -> dict[str, Any]:
    shutil.copy2(src_xlsx, dst_xlsx)
    cmds = []
    for sh, cell, val in edits:
        if val == "":
            cmds.append(f"$wb.Worksheets('{sh}').Range('{cell}').ClearContents() | Out-Null")
        elif isinstance(val, str):
            esc = val.replace("'", "''")
            cmds.append(f"$wb.Worksheets('{sh}').Range('{cell}').Formula = '{esc}'")
        else:
            cmds.append(f"$wb.Worksheets('{sh}').Range('{cell}').Value2 = [double]({val})")
    joined = "\n  ".join(cmds)
    ps = f"""
$ErrorActionPreference = 'Stop'
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false; $excel.DisplayAlerts = $false; $excel.AutomationSecurity = 3
try {{
  $wb = $excel.Workbooks.Open('{str(dst_xlsx.resolve())}', 0, $false)
  {joined}
  $excel.CalculateFullRebuild()
  $wb.Save()
  $a = $wb.Worksheets('Assumptions'); $as = $wb.Worksheets('Active_Schedule'); $eb = $wb.Worksheets('Env_Bookings')
  $da = $wb.Worksheets('Daily_Assignments'); $sr = $wb.Worksheets('Scope_Reconciliation'); $dr = $wb.Worksheets('Deferred_Recovery')
  $res = @{{
    cap = $a.Range('B14').Value2
    tech = $da.Range('H6').Value2
    feasible = $as.Range('E3').Value2
    deferred = $sr.Range('E13').Value2
    uncovered = $sr.Range('F13').Value2
    active_issues = $as.Range('B3').Value2
    recovery_issues = [int]($excel.WorksheetFunction.CountIf($dr.Range('N4:N15'), '<>FEASIBLE'))
    recovery = $sr.Range('B17').Value2
    tc05_status = $as.Range('Q69').Value2
    tc17_status = $as.Range('Q81').Value2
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
        raise RuntimeError(proc.stderr)
    return json.loads(proc.stdout)


class TestS3A1Bug001RecoveryEvidence(unittest.TestCase):
    def test_all_direct_recovery_identity_drift_and_ui_probes_hold(self) -> None:
        cases = [
            ("tc022_unhealthy_base", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: t["TC-022"]["oracle_details"].update(agent_state="recovery_required")),
            ("tc022_unhealthy_rc2", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: t["TC-022"]["oracle_details"].update(agent_state="recovery_required")),
            ("tc022_missing_agent_state", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: t["TC-022"]["oracle_details"].pop("agent_state")),
            ("tc022_health_state_bad", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: t["TC-022"]["oracle_details"].update(health_state="recovery_required")),
            ("tc005_api_failed", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: b["oracle_details"].update(api_reported_status="failed")),
            ("tc005_api_missing", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: b["oracle_details"].pop("api_reported_status")),
            ("tc023_resolved_drift", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: t["TC-023"]["oracle_details"].update(resolved_drift=True)),
            ("tc023_initial_drift_false", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: t["TC-023"]["oracle_details"].update(initial_drift=False)),
            ("tc003_missing_device_id", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"].pop("device_id")),
            ("tc003_missing_policy_drift", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"].pop("policy_drift")),
            ("tc003_swap_device", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"].update(device_id=t["TC-002"]["oracle_details"]["device_id"])),
            ("tc003_checkin_eval_blocked", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"]["checkin_eval"].update(status="blocked")),
            ("tc003_missing_checkin_eval", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c["oracle_details"].pop("checkin_eval")),
            ("tc032_missing_payload_canonical", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p.pop("ui_evidence")),
            ("tc032_wrong_build", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p["ui_evidence"].update(build="2.1.0-rc1")),
            ("tc032_wrong_run", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: p["ui_evidence"].update(run_id="run-rc1-fake")),
            ("tc032_stale_badge_go", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p["ui_evidence"]["stale_probe"].update(hero_badge_text="GO")),
            ("tc032_stale_banner_no_ts", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p["ui_evidence"]["stale_probe"].update(stale_banner_text="stale")),
            ("tc032_future_ts", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p["ui_evidence"].update(executed_at_utc="2050-01-01T10:00:00Z")),
            ("tc032_missing_path_with_payload", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: t["TC-032"]["oracle_details"].update(evidence_artifact="missing.json")),
        ]
        for name, pat, use_exc, fn in cases:
            out = _eval_mut(pat, fn, use_exc=use_exc)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)
            self.assertTrue(out["evidence_gaps"], name)

    def test_durable_sqlite_and_disk_contradictions_fail_verifier(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            # 1. durable_unhealthy (TC-022 agent_state)
            d1 = _copy_ws(td, "durable_unhealthy")
            rd1 = sorted((d1 / "runs").glob("run-rc2-s42-*"))[-1]
            rp1 = rd1 / "results.json"
            doc1 = json.loads(rp1.read_text(encoding="utf-8"))
            next(x for x in doc1["results"] if x["case_id"] == "TC-022")["oracle_details"]["agent_state"] = "recovery_required"
            rp1.write_text(json.dumps(doc1, indent=2), encoding="utf-8")
            _update_checksum(rd1, "results.json")
            rep1 = run_full_verification(d1, check_browser=False)
            self.assertEqual(rep1["overall_status"], "FAIL")

            # 2. missingRollback
            d2 = _copy_ws(td, "missingRollback")
            rd2 = sorted((d2 / "runs").glob("run-baseline-s42-*"))[-1]
            dev2 = next(x for x in json.loads((rd2 / "results.json").read_text(encoding="utf-8"))["results"] if x["case_id"] == "TC-005")["oracle_details"]["device_id"]
            conn = sqlite3.connect(str(rd2 / "lab.sqlite"))
            conn.execute("DELETE FROM rollbacks WHERE device_id = ?", (dev2,))
            conn.commit(); conn.close()
            _update_checksum(rd2, "lab.sqlite")
            rep2 = run_full_verification(d2, check_browser=False)
            self.assertEqual(rep2["overall_status"], "FAIL")

            # 3. missingHeartbeat
            d3 = _copy_ws(td, "missingHeartbeat")
            rd3 = sorted((d3 / "runs").glob("run-baseline-s42-*"))[-1]
            dev3 = next(x for x in json.loads((rd3 / "results.json").read_text(encoding="utf-8"))["results"] if x["case_id"] == "TC-003")["oracle_details"]["device_id"]
            conn = sqlite3.connect(str(rd3 / "lab.sqlite"))
            conn.execute("DELETE FROM heartbeats WHERE device_id = ?", (dev3,))
            conn.commit(); conn.close()
            _update_checksum(rd3, "lab.sqlite")
            rep3 = run_full_verification(d3, check_browser=False)
            self.assertEqual(rep3["overall_status"], "FAIL")

            # 4. missingRetry (TC-021 registration_attempts deleted)
            d4 = _copy_ws(td, "missingRetry")
            rd4 = sorted((d4 / "runs").glob("run-baseline-s42-*"))[-1]
            conn = sqlite3.connect(str(rd4 / "lab.sqlite"))
            conn.execute("DELETE FROM registration_attempts WHERE stable_device_key LIKE '%tc021%'")
            conn.commit(); conn.close()
            _update_checksum(rd4, "lab.sqlite")
            rep4 = run_full_verification(d4, check_browser=False)
            self.assertEqual(rep4["overall_status"], "FAIL")

            # 5. swapDeviceDisk (TC-003 borrows TC-002 device_id)
            d5 = _copy_ws(td, "swapDeviceDisk")
            rd5 = sorted((d5 / "runs").glob("run-baseline-s42-*"))[-1]
            rp5 = rd5 / "results.json"
            doc5 = json.loads(rp5.read_text(encoding="utf-8"))
            tc2_dev = next(x for x in doc5["results"] if x["case_id"] == "TC-002")["oracle_details"]["device_id"]
            next(x for x in doc5["results"] if x["case_id"] == "TC-003")["oracle_details"]["device_id"] = tc2_dev
            rp5.write_text(json.dumps(doc5, indent=2), encoding="utf-8")
            _update_checksum(rd5, "results.json")
            rep5 = run_full_verification(d5, check_browser=False)
            self.assertEqual(rep5["overall_status"], "FAIL")


class TestS3A1Bug002AuthorizedPolicyAndInputs(unittest.TestCase):
    def test_all_policy_exception_and_malformed_nested_probes_hold(self) -> None:
        cases = [
            ("tc024_status_list", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: r.update(status=["failed"])),
            ("tc024_case_id_list", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: r.update(case_id=["TC-024"])),
            ("tc024_env_id_list", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: r.update(env_id=["ENV-01"])),
            ("unbound_rule_all_other", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: (p.update(ruleset_id="OTHER"), m.update(ruleset_id="OTHER"), plan.update(ruleset_id="OTHER"))),
            ("unbound_rule_caller_only", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: p.update(ruleset_id="OTHER")),
            ("unbound_rule_manifest_only", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: m.update(ruleset_id="OTHER")),
            ("unbound_rule_plan_only", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: plan.update(ruleset_id="OTHER")),
            ("risk_ref_invalid", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c.update(risk_id="RSK-999")),
            ("risk_ref_missing", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: c.pop("risk_id")),
            ("matrix_valid_str_false", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p["matrix_validation"].update(valid="false")),
            ("matrix_valid_int_1", "run-baseline-s42-*", False, lambda p, m, plan, t, c, b, r, d, e: p["matrix_validation"].update(valid=1)),
            ("exc_scope_expansion", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e["scope_match"]["environment_ids"].append("ENV-08")),
            ("exc_fleet_10000_devices", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e["pilot_plan"].update(fleet_fraction="1% of fictional fleet (10000 devices)")),
            ("exc_duration_120_conflict", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e["pilot_plan"].update(observation_window_minutes=120)),
            ("exc_pilot_in_progress", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e["pilot_plan"].update(status="IN_PROGRESS")),
            ("exc_pilot_missing_status", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e["pilot_plan"].pop("status")),
            ("exc_bound_label_90m", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e.update(accepted_bound_label="90 minutes")),
            ("exc_stop_condition_600s", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: e.update(stop_condition="Pause if inventory lag exceeds 10 minutes (600 s).")),
            ("tc024_pilot_bound_500", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: r["oracle_details"].update(pilot_bound_seconds=500)),
            ("tc024_objective_600", "run-rc2-s42-*", True, lambda p, m, plan, t, c, b, r, d, e: r["oracle_details"].update(objective_seconds=600)),
        ]
        for name, pat, use_exc, fn in cases:
            out = _eval_mut(pat, fn, use_exc=use_exc)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)


class TestS3A1Bug003VisibleInstructions(unittest.TestCase):
    def _run_mut(self, name: str, mut_fn: Any) -> tuple[int, dict[str, Any]]:
        with tempfile.TemporaryDirectory() as td:
            dst = _copy_ws(td, name)
            mut_fn(dst)
            proc = subprocess.run([sys.executable, "-B", "-m", "lab", "verify"], cwd=str(dst), capture_output=True, text=True, timeout=120, check=False)
            rep = json.loads((dst / "verification" / "verification_report.json").read_text(encoding="utf-8"))
            return proc.returncode, rep

    def test_sibling_printscope_staticinvisible_staticswap_and_variants_fail(self) -> None:
        def m_sibling(d: Path) -> None:
            p = d / "showcase" / "index.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace('<p id="hero-action"></p>', '<p id="hero-action"></p><strong id="extra-step">Start the full rollout immediately.</strong>', 1), encoding="utf-8")

        def m_printScope(d: Path) -> None:
            p = d / "showcase" / "print_summary.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("${esc(a2a.accepted_exceptions[0].mitigation)}", "Release to all 10,000 devices now.", 1), encoding="utf-8")

        def m_staticInvisible(d: Path) -> None:
            p = d / "showcase" / "static_summary.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("</head>", "<style>#static-staffing-card{display:none!important}</style></head>", 1), encoding="utf-8")

        def m_staticSwap(d: Path) -> None:
            p = d / "showcase" / "static_summary.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("382 h feasible Days 1–5 + 70 h deferred", "70 h feasible Days 1–5 + 382 h deferred", 1), encoding="utf-8")

        def m_printSwap(d: Path) -> None:
            p = d / "showcase" / "print_summary.html"
            t = p.read_text(encoding="utf-8")
            p.write_text(t.replace("${esc(st.feasible_days_1_5_hours)} h feasible Days 1–5 + ${esc(st.deferred_days_6_8_hours)} h deferred", "70 h feasible Days 1–5 + 382 h deferred", 1), encoding="utf-8")

        for name, fn in [
            ("sibling", m_sibling),
            ("printScope", m_printScope),
            ("staticInvisible", m_staticInvisible),
            ("staticSwap", m_staticSwap),
            ("printSwap", m_printSwap),
        ]:
            rc, rep = self._run_mut(name, fn)
            self.assertNotEqual(rc, 0, name)
            self.assertEqual(rep["overall_status"], "FAIL", name)


class TestS3A1Bug004ExcelCatalogAndAudit(unittest.TestCase):
    def test_all_new_excel_scenarios_caught_natively_and_independently(self) -> None:
        src = ROOT / "governance" / "capacity_plan.xlsx"
        cases = [
            ("wrongrole", [("Active_Schedule", "E69", "STF-10"), ("Active_Schedule", "D69", "automation")]),
            ("reqflag", [("Active_Schedule", "J81", "2.1.0-rc1"), ("Active_Schedule", "M81", "No")]),
            ("rc1wrong", [("Active_Schedule", "J69", "2.0.0")]),
            ("gapenv", [("Deferred_Recovery", "J5", "")]),
            ("workmix", [("Active_Schedule", "C69", "Integration")]),
            ("bookingtime", [("Env_Bookings", "E4", 11)]),
            ("cancelled", [("Env_Bookings", "H4", "CANCELLED")]),
            ("lateRC2", [("Assumptions", "B21", 7)]),
            ("wrongday", [("Deferred_Recovery", "E4", 10)]),
            ("noavailability", [("Role_Availability", "J11", 0)]),
            ("crossid", [("Deferred_Recovery", "A5", "TSK-TC-05")]),
            ("invalidshift", [("Assumptions", "B18", 17)]),
        ]
        with tempfile.TemporaryDirectory() as td:
            for name, edits in cases:
                dst = Path(td) / f"{name}.xlsx"
                res = _excel_mut(src, dst, edits)
                audit = audit_workbook(dst)
                self.assertFalse(audit["valid_schedule"], f"{name}: audit must fail")
                self.assertEqual(res["feasible"], audit["snapshot"]["feasible_days_1_5_hours"], f"{name}: feas parity")
                self.assertEqual(res["deferred"], audit["snapshot"]["deferred_days_6_8_hours"], f"{name}: def parity")
                self.assertEqual(res["uncovered"], audit["snapshot"]["uncovered_days_1_5_hours"], f"{name}: uncov parity")
                self.assertGreater(res["uncovered"], 0, f"{name}: uncovered must be > 0")
                self.assertTrue(str(res["recovery"]).startswith("UNCONFIRMED"), f"{name}: recovery={res['recovery']}")


class TestS3A1Bug005AtomicRefreshAndScenarioMode(unittest.TestCase):
    def test_badheadline_rejected_and_noavailability_honored(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = _copy_ws(td, "refresh_s3a2")
            src = ws / "governance" / "capacity_plan.xlsx"
            snap = json.loads((ws / "governance" / "staffing_snapshot.json").read_text(encoding="utf-8"))

            # badheadline override rejected
            bad = copy.deepcopy(snap)
            bad["staffing_headline"] = "Operational staffing forecast: READY"
            bad_p = Path(td) / "bad_headline.json"
            bad_p.write_text(json.dumps(bad, indent=2), encoding="utf-8")
            with self.assertRaises(ValueError):
                refresh_staffing_from_workbook(src, root=ws, snapshot_override_path=bad_p)

            # noavailability (Role_Availability!J11=0) honored -> 376/70/6 UNCONFIRMED
            na = Path(td) / "noavail.xlsx"
            _excel_mut(src, na, [("Role_Availability", "J11", 0)])
            out = refresh_staffing_from_workbook(na, root=ws, targets=("showcase", "showcase_expired"))
            self.assertEqual(out["feasible_days_1_5_hours"], 376)
            self.assertEqual(out["deferred_days_6_8_hours"], 70)
            self.assertEqual(out["uncovered_days_1_5_hours"], 6)
            self.assertFalse(out["recovery_confirmed"])
            self.assertTrue(str(out["earliest_full_scope_date"]).startswith("UNCONFIRMED"))

    def test_all_7_interrupted_replacement_boundaries_rollback_byte_identically(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = _copy_ws(td, "rollback_ws")
            twoabs = Path(td) / "twoabs.xlsx"
            _excel_mut(ws / "governance" / "capacity_plan.xlsx", twoabs, [("Assumptions", "B13", 1)])
            before_hashes = {rel: sha256_file(ws / rel) for rel in SEVEN_TARGETS}
            real_replace = os.replace

            for fail_idx in range(1, 8):
                counter = {"n": 0}

                def flaky(src_p: Any, dst_p: Any, fi: int = fail_idx) -> None:
                    counter["n"] += 1
                    if counter["n"] == fi:
                        raise OSError(f"simulated write failure at boundary {fi}")
                    real_replace(src_p, dst_p)

                with patch("lab.refresh_staffing.os.replace", side_effect=flaky):
                    with self.assertRaises(OSError):
                        refresh_staffing_from_workbook(twoabs, root=ws, targets=("showcase", "showcase_expired"))

                after_hashes = {rel: sha256_file(ws / rel) for rel in SEVEN_TARGETS}
                self.assertEqual(before_hashes, after_hashes, f"boundary {fail_idx} left partial state!")

            # Successful retry updates all 7 files cleanly
            out = refresh_staffing_from_workbook(twoabs, root=ws, targets=("showcase", "showcase_expired"))
            self.assertEqual(out["files_replaced"], 7)
            self.assertEqual(out["feasible_days_1_5_hours"], 376)

            # Scenario mode verifies faithful twoabs HOLD scenario cleanly
            rep_scen = run_full_verification(ws, check_browser=False, workbook_path=twoabs, scenario_mode=True)
            self.assertEqual(rep_scen["overall_status"], "PASS", rep_scen["checks"]["governance_workbook"])
            # Strict default mode still flags twoabs as FAIL
            rep_strict = run_full_verification(ws, check_browser=False, workbook_path=twoabs, scenario_mode=False)
            self.assertEqual(rep_strict["overall_status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
