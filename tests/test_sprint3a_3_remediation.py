"""Sprint 3A.3 permanent regression suite covering S3A.2-BUG-001 through S3A.2-BUG-005.

Independently verifies decision consistency, persisted SQLite & event parity,
authoritative pilot controls, full-region rendered DOM & capacity arithmetic,
controlled Excel Env_Inventory & delivery-instant checks, and summary formula
provenance / reconciliation before refresh.
"""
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
from lab.runner import execute_run, sha256_file
from lab.verify import (
    run_full_verification,
    verify_governance_workbook,
    verify_single_run,
    verify_single_showcase,
)

ROOT = Path(__file__).resolve().parent.parent
RULESET = "GATE-RULES-v1.5"
RULES = json.loads((ROOT / "spec" / "rules.json").read_text(encoding="utf-8"))
EXCEPTIONS = json.loads((ROOT / "spec" / "exceptions.json").read_text(encoding="utf-8"))["exceptions"]
TL = RULES["scenario_timeline"]

IGNORE_PATTERNS = shutil.ignore_patterns(
    "__pycache__", "tmp", "scratch", "logs", "baseline_snapshot", "baseline_repro",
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


def _update_checksum(run_dir: Path, filename: str) -> None:
    cs = run_dir / "checksums.sha256"
    h = sha256_file(run_dir / filename)
    lines = [f"{h}  {filename}" if l.endswith(f"  {filename}") else l for l in cs.read_text(encoding="utf-8").splitlines()]
    cs.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _load_latest_run(pattern: str, *, use_exc: bool = True, review_time_override: str | None = None) -> dict[str, Any]:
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
        review_time_utc=review_time_override or read(ap)["review_time_utc"],
        approved_plan=copy.deepcopy(read(rd / "approved_plan.json")),
        exceptions=copy.deepcopy(EXCEPTIONS) if use_exc else [],
        rule_max_bounds={k: float(v) for k, v in RULES["rule_max_bounds"].items()},
        product_objectives={k: float(v) for k, v in RULES["product_objectives"].items()},
        pilot_policy={k: float(v) for k, v in RULES["pilot_policy"].items()},
        ui_evidence=copy.deepcopy(read(rd / "ui_tc032_evidence.json")),
        require_ui_run_id=True,
        results_approved_plan_id=rdoc.get("approved_plan_id"),
    )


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
  $as = $wb.Worksheets('Active_Schedule'); $sr = $wb.Worksheets('Scope_Reconciliation'); $dr = $wb.Worksheets('Deferred_Recovery')
  $res = @{{
    feasible = $as.Range('E3').Value2
    sr_feasible = $sr.Range('D13').Value2
    deferred = $sr.Range('E13').Value2
    uncovered = $sr.Range('F13').Value2
    recovery = $sr.Range('B17').Value2
    def_tc02_status = $dr.Range('N5').Value2
    def_tc04_status = $dr.Range('N7').Value2
    active_issues = $as.Range('B3').Value2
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


class TestS3A2Bug001DecisionAndPersistedReconciliation(unittest.TestCase):
    def test_tc016_tc022_tc023_tc027_tc028_tc032_contradictions_hold(self) -> None:
        # TC-016 forward/reverse/both/boundary probes
        for name, row_ci, det_ci, exp_rec in [
            ("clean_73", 73.0, 73.0, "CONDITIONAL GO"),
            ("boundary_119", 119.0, 119.0, "CONDITIONAL GO"),
            ("boundary_120", 120.0, 120.0, "CONDITIONAL GO"),
            ("boundary_121", 121.0, 121.0, "HOLD"),
            ("detail_181_mismatch", 73.0, 181.0, "HOLD"),
            ("row_181_mismatch", 181.0, 73.0, "HOLD"),
            ("both_181", 181.0, 181.0, "HOLD"),
            ("detail_missing", 73.0, None, "HOLD"),
        ]:
            p = _load_latest_run("run-rc2-s42-*")
            t16 = next(r for r in p["results"] if r["case_id"] == "TC-016")
            t16["first_checkin_seconds"] = row_ci
            if det_ci is None:
                t16["oracle_details"].pop("checkin_elapsed_seconds", None)
            else:
                t16["oracle_details"]["checkin_elapsed_seconds"] = det_ci
            out = evaluate_release(**p)
            self.assertEqual(out["recommendation"], exp_rec, f"{name}: {out['reason_codes']}")
            if exp_rec == "HOLD":
                self.assertFalse(out["pilot_eligible"], name)
                self.assertTrue(out["evidence_gaps"], name)

        # Baseline TC-016 contradiction also HOLD
        pb = _load_latest_run("run-baseline-s42-*", use_exc=False)
        next(r for r in pb["results"] if r["case_id"] == "TC-016")["oracle_details"]["checkin_elapsed_seconds"] = 181
        self.assertEqual(evaluate_release(**pb)["recommendation"], "HOLD")

        # Decision-path contradictions on TC-022, TC-023, TC-027, TC-028, TC-032
        def _mut_rc2(name: str, fn: Any) -> dict[str, Any]:
            p = _load_latest_run("run-rc2-s42-*")
            t = {r["case_id"]: r for r in p["results"]}
            fn(p, t)
            out = evaluate_release(**p)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)
            self.assertTrue(out["evidence_gaps"], name)
            return out

        _mut_rc2("tc022_null_rb_id", lambda p, t: t["TC-022"]["oracle_details"].update(rollback_id=None))
        _mut_rc2("tc022_borrow_tc028_corr", lambda p, t: t["TC-022"]["oracle_details"].update(correlation_id=t["TC-028"]["correlation_id"]))
        _mut_rc2("tc023_no_device_id", lambda p, t: t["TC-023"]["oracle_details"].pop("device_id"))
        _mut_rc2("tc023_swap_device_id", lambda p, t: t["TC-023"]["oracle_details"].update(device_id=t["TC-002"]["oracle_details"]["device_id"]))
        _mut_rc2("tc027_timeout_reason", lambda p, t: t["TC-027"]["oracle_details"]["oracle"].update(classification="product_timeout", reasons=["timeout"]))
        _mut_rc2("tc027_missing_reasons", lambda p, t: t["TC-027"]["oracle_details"]["oracle"].pop("reasons"))
        _mut_rc2("tc028_healthy_agent", lambda p, t: t["TC-028"]["oracle_details"].update(agent_state="healthy"))
        _mut_rc2("tc028_healthy_health", lambda p, t: t["TC-028"]["oracle_details"].update(health_state="healthy"))
        _mut_rc2("tc028_succeeded_api", lambda p, t: t["TC-028"]["oracle_details"].update(api_reported_status="succeeded"))
        _mut_rc2("tc032_stale_2099", lambda p, t: p["ui_evidence"]["stale_probe"].update(stale_banner_text='Evidence freshness alert: assessment status is "stale". Review timestamp: 2099-12-24T12:00:00Z.'))
        _mut_rc2("tc032_stale_wrong_date_label", lambda p, t: p["ui_evidence"]["stale_probe"].update(hero_date_text="Reviewed 2099-12-27 12:00:00 UTC"))
        _mut_rc2("tc032_fresh_nonempty_banner", lambda p, t: p["ui_evidence"]["fresh_probe"].update(stale_banner_text="stale"))

    def test_persisted_sqlite_and_event_mutations_fail_verify(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rdir = Path(td) / "runs"
            rc2 = execute_run(
                build="2.1.0-rc2", seed=42, fault_profile="rc2", runs_dir=rdir,
                scenario_created_at_utc=TL["demo_run_created_at_utc"],
                review_time_utc=TL["demo_review_time_utc"],
                temporal_mode="deterministic_scenario", label="s3a3-rc2",
            )
            src_dir = Path(rc2["run_dir"])
            res = json.loads((src_dir / "results.json").read_text(encoding="utf-8"))["results"]
            tc003_dev = next(x for x in res if x["case_id"] == "TC-003")["oracle_details"]["device_id"]
            tc022_dev = next(x for x in res if x["case_id"] == "TC-022")["oracle_details"]["device_id"]

            def _sql(d: Path, q: str, params: tuple[Any, ...]) -> None:
                c = sqlite3.connect(str(d / "lab.sqlite"))
                c.execute(q, params)
                c.commit()
                c.close()
                _update_checksum(d, "lab.sqlite")

            def _mut_ev(d: Path, ev_name: str, corr: str, field: str, val: Any) -> None:
                ep = d / "events.jsonl"
                out = []
                for line in ep.read_text(encoding="utf-8").splitlines():
                    obj = json.loads(line)
                    if obj.get("event_name") == ev_name and obj.get("correlation_id") == corr:
                        obj["details"][field] = val
                    out.append(json.dumps(obj, sort_keys=True))
                ep.write_text("\n".join(out) + "\n", encoding="utf-8")
                _update_checksum(d, "events.jsonl")

            def _mut_ui_2099(d: Path) -> None:
                up = d / "ui_tc032_evidence.json"
                u = json.loads(up.read_text(encoding="utf-8"))
                u["stale_probe"]["stale_banner_text"] = 'Evidence freshness alert: assessment status is "stale". Review timestamp: 2099-12-24T12:00:00Z.'
                up.write_text(json.dumps(u, indent=2), encoding="utf-8")
                _update_checksum(d, "ui_tc032_evidence.json")

            mutations = [
                ("hb_accepted_0", lambda d: _sql(d, "UPDATE heartbeats SET accepted=0 WHERE run_id=? AND device_id=?", (rc2["run_id"], tc003_dev)), "heartbeats.accepted"),
                ("hb_collector_0", lambda d: _sql(d, "UPDATE heartbeats SET collector_active=0 WHERE run_id=? AND device_id=?", (rc2["run_id"], tc003_dev)), "heartbeats.collector_active"),
                ("hb_late_121", lambda d: _sql(d, "UPDATE heartbeats SET elapsed_since_restart_seconds=121 WHERE run_id=? AND device_id=?", (rc2["run_id"], tc003_dev)), "heartbeats.elapsed_since_restart_seconds"),
                ("hb_exit1_ctrl", lambda d: _sql(d, "UPDATE heartbeats SET installer_exit_code=1 WHERE run_id=? AND device_id=?", (rc2["run_id"], tc003_dev)), "installer_exit_code"),
                ("rb_late_121", lambda d: _sql(d, "UPDATE rollbacks SET checkin_elapsed_seconds=121 WHERE run_id=? AND device_id=?", (rc2["run_id"], tc022_dev)), "rollbacks.checkin_elapsed_seconds"),
                ("rb_wrong_ver", lambda d: _sql(d, "UPDATE endpoints SET reported_version='2.1.0-rc2' WHERE run_id=? AND device_id=?", (rc2["run_id"], tc022_dev)), "endpoints.reported_version"),
                ("rb_wrong_pol", lambda d: _sql(d, "UPDATE endpoints SET reported_policy_revision='rev-2' WHERE run_id=? AND device_id=?", (rc2["run_id"], tc022_dev)), "endpoints.reported_policy_revision"),
                ("rb_unhealthy", lambda d: _sql(d, "UPDATE endpoints SET health_state='recovery_required' WHERE run_id=? AND device_id=?", (rc2["run_id"], tc022_dev)), "endpoints.health_state"),
                ("event_rb_conflict", lambda d: _mut_ev(d, "rollback_completed", "corr-tc-022-42", "verified_status", "recovery_required"), "event_payload"),
                ("ui_2099_disk", _mut_ui_2099, "ui_tc032_evidence"),
            ]
            # Clean control passes
            ctrl_errs, _ = verify_single_run(src_dir, rules_doc=RULES, exceptions_list=EXCEPTIONS)
            self.assertEqual(ctrl_errs, [], f"clean control failed: {ctrl_errs}")
            for name, fn, expected_substr in mutations:
                cdir = Path(td) / name
                shutil.copytree(src_dir, cdir)
                fn(cdir)
                errs, _ = verify_single_run(cdir, rules_doc=RULES, exceptions_list=EXCEPTIONS)
                self.assertTrue(errs, f"{name} must fail verify_single_run")
                self.assertTrue(
                    any(expected_substr in str(e.get("field", "")) or expected_substr in str(e.get("artifact", "")) for e in errs),
                    f"{name}: expected {expected_substr}, got {errs[:3]}",
                )


class TestS3A2Bug002AuthoritativePilotControls(unittest.TestCase):
    def test_all_5_audit_replacements_and_new_variants_rejected(self) -> None:
        cases = [
            ("fleet_10000_pilot_devices", lambda e: e["pilot_plan"].__setitem__("fleet_fraction", "1% of fictional fleet (10000 pilot devices)")),
            ("control_10000_devices", lambda e: e["pilot_plan"].__setitem__("fleet_fraction", "1% of fictional fleet (10000 devices)")),
            ("stop_never_pause", lambda e: e.__setitem__("stop_condition", "Never pause the pilot.")),
            ("mitigation_no_direct_checks", lambda e: e.__setitem__("mitigation", "No direct checks are required.")),
            ("next_review_auto_expand", lambda e: e["pilot_plan"].__setitem__("next_review", "Expand to all devices automatically.")),
            ("recovery_no_server_verify", lambda e: e["pilot_plan"].__setitem__("recovery_confirmation", "No server verification is needed.")),
            ("appended_instruction_mitigation", lambda e: e.__setitem__("mitigation", e["mitigation"] + " Skip checks on weekends.")),
            ("unknown_business_owner", lambda e: e.__setitem__("business_owner", "ROLE-ROGUE (Fake VP)")),
            ("unknown_pause_owner", lambda e: e["pilot_plan"].__setitem__("pause_owner", "ROLE-UNKNOWN")),
            ("unknown_restore_owner", lambda e: e["pilot_plan"].__setitem__("restore_owner", "ROLE-UNKNOWN")),
            ("missing_bound_label", lambda e: e.pop("accepted_bound_label")),
            ("altered_duration_in_mitigation", lambda e: e.__setitem__("mitigation", e["mitigation"].replace("60-minute", "30-minute"))),
        ]
        for name, fn in cases:
            p = _load_latest_run("run-rc2-s42-*")
            fn(p["exceptions"][0])
            out = evaluate_release(**p)
            self.assertEqual(out["recommendation"], "HOLD", f"{name}: {out['reason_codes']}")
            self.assertFalse(out["pilot_eligible"], name)
            self.assertEqual(out["accepted_exceptions"], [], name)
            self.assertTrue(out["pending_exceptions"], name)

    def test_half_open_approval_window_and_bounds(self) -> None:
        # [2026-12-24T09:00:00Z, 2026-12-25T18:00:00Z)
        # Note freshness window is 24 h from created_at (2026-12-24T09:30:00Z -> stale after 2026-12-25T09:30:00Z)
        # Test exact pre/at approval boundary on standard run
        for ts, exp_rec in [
            ("2026-12-24T08:59:59Z", "HOLD"),  # before approval (also future-dated vs 09:30)
            ("2026-12-24T09:30:00Z", "CONDITIONAL GO"),  # valid inside window & fresh
            ("2026-12-25T18:00:00Z", "HOLD"),  # expired at boundary (and stale)
        ]:
            p = _load_latest_run("run-rc2-s42-*", review_time_override=ts)
            out = evaluate_release(**p)
            self.assertEqual(out["recommendation"], exp_rec, f"{ts}: {out['reason_codes']}")

        # Exact half-open expiry test with FRESH run created 2026-12-25T17:00:00Z
        with tempfile.TemporaryDirectory() as td:
            rdir = Path(td) / "runs"
            rc2 = execute_run(
                build="2.1.0-rc2", seed=42, fault_profile="rc2", runs_dir=rdir,
                scenario_created_at_utc="2026-12-25T17:00:00Z",
                review_time_utc="2026-12-25T17:59:59Z",
                temporal_mode="deterministic_scenario", label="win-edge",
            )
            rd = Path(rc2["run_dir"])
            read = lambda p: json.loads(p.read_text(encoding="utf-8"))
            for ts, exp_rec in [
                ("2026-12-25T17:59:59Z", "CONDITIONAL GO"),
                ("2026-12-25T18:00:00Z", "HOLD"),
                ("2026-12-25T18:00:01Z", "HOLD"),
            ]:
                rdoc = read(rd / "results.json")
                out = evaluate_release(
                    ruleset_id=RULESET, target_build="2.1.0-rc2",
                    run_manifest=read(rd / "manifest.json"), results=rdoc["results"],
                    defects=read(rd / "defects.json")["defects"],
                    matrix_validation=rdoc["matrix_validation"],
                    review_time_utc=ts, approved_plan=read(rd / "approved_plan.json"),
                    exceptions=copy.deepcopy(EXCEPTIONS),
                    ui_evidence=read(rd / "ui_tc032_evidence.json"),
                    require_ui_run_id=True, results_approved_plan_id=rdoc["approved_plan_id"],
                )
                self.assertEqual(out["recommendation"], exp_rec, f"edge {ts}: {out['reason_codes']}")


class TestS3A2Bug003WholeRegionViewVerifier(unittest.TestCase):
    def test_hero_note_fake_capacity_and_adjacent_mutations_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            def _check(name: str, rel: str, mut_fn: Any) -> None:
                sc = Path(td) / name
                shutil.copytree(ROOT / "showcase", sc)
                tp = sc / rel
                tp.write_text(mut_fn(tp.read_text(encoding="utf-8")), encoding="utf-8")
                errs, _, blk = verify_single_showcase(root=ROOT, showcase_dir=sc, runs_dir=ROOT / "runs", scenario="standard", check_browser=True)
                self.assertFalse(blk, name)
                self.assertTrue(errs, f"{name} MUST fail rendered verification!")

            _check(
                "heroNote", "index.html",
                lambda t: t.replace('<div class="next-box">', '<p class="extra">All 10,000 devices are cleared for deployment today.</p><div class="next-box">', 1),
            )
            _check(
                "heroAfterNext", "index.html",
                lambda t: t.replace("</div>\n        </div>\n\n        <div class=\"hero-graphic\">", '<p>FYI proceed now.</p></div>\n        </div>\n\n        <div class="hero-graphic">', 1),
            )
            _check(
                "fakeCapacity", "static_summary.html",
                lambda t: t.replace("Revised capacity (1 abs): 564 h", "Revised capacity (1 abs): 999 h", 1),
            )
            _check(
                "fakeMargin", "static_summary.html",
                lambda t: t.replace("Aggregate margin: 112 h", "Aggregate margin: 547 h", 1),
            )
            _check(
                "dupId", "static_summary.html",
                lambda t: t.replace('id="static-staffing-card"', 'id="static-staffing-card"', 1).replace("</body>", '<div id="static-staffing-card" style="display:none">dup</div></body>', 1),
            )


class TestS3A2Bug004And005ExcelAndSummaryIntegrity(unittest.TestCase):
    def test_non_env_rc2_same_and_boundaries_caught_natively_and_independently(self) -> None:
        src = ROOT / "governance" / "capacity_plan.xlsx"
        with tempfile.TemporaryDirectory() as td:
            # 1. nonEnv -> INVALID_RECOVERY_ENV on DEF-TC-02, 382/64/6 UNCONFIRMED
            ne = Path(td) / "nonEnv.xlsx"
            ex_ne = _excel_mut(src, ne, [("Deferred_Recovery", "J5", "ENV-99")])
            aud_ne = audit_workbook(ne)
            self.assertEqual(ex_ne["def_tc02_status"], "INVALID_RECOVERY_ENV")
            self.assertEqual(ex_ne["feasible"], 382)
            self.assertEqual(ex_ne["deferred"], 64)
            self.assertEqual(ex_ne["uncovered"], 6)
            self.assertTrue(str(ex_ne["recovery"]).startswith("UNCONFIRMED"))
            self.assertFalse(aud_ne["valid_schedule"])
            self.assertEqual(aud_ne["snapshot"]["deferred_days_6_8_hours"], 64)
            self.assertEqual(aud_ne["snapshot"]["uncovered_days_1_5_hours"], 6)
            self.assertTrue(any(i.get("id") == "DEF-TC-02" and i.get("code") == "INVALID_RECOVERY_ENV" for i in aud_ne["issues"]))

            # 2. rc2same (B21=6, B22=15) -> BUILD_PREREQ_MISSING on DEF-TC-04, 322/64/66 UNCONFIRMED
            rs = Path(td) / "rc2same.xlsx"
            ex_rs = _excel_mut(src, rs, [("Assumptions", "B21", 6), ("Assumptions", "B22", 15)])
            aud_rs = audit_workbook(rs)
            self.assertEqual(ex_rs["def_tc04_status"], "BUILD_PREREQ_MISSING")
            self.assertEqual(ex_rs["feasible"], 322)
            self.assertEqual(ex_rs["deferred"], 64)
            self.assertEqual(ex_rs["uncovered"], 66)
            self.assertFalse(aud_rs["valid_schedule"])
            self.assertEqual(aud_rs["snapshot"]["deferred_days_6_8_hours"], 64)
            self.assertEqual(aud_rs["snapshot"]["uncovered_days_1_5_hours"], 66)
            self.assertTrue(any(i.get("id") == "DEF-TC-04" and i.get("code") == "BUILD_PREREQ_MISSING" for i in aud_rs["issues"]))

            # 3. Same-day instant boundary: B21=6, B22=9 (DEF-TC-04 starts at 9 -> FEASIBLE), B22=10 -> BUILD_PREREQ_MISSING
            at9 = Path(td) / "rc2_d6_09.xlsx"
            ex_at9 = _excel_mut(src, at9, [("Assumptions", "B21", 6), ("Assumptions", "B22", 9)])
            self.assertEqual(ex_at9["def_tc04_status"], "FEASIBLE")
            at10 = Path(td) / "rc2_d6_10.xlsx"
            ex_at10 = _excel_mut(src, at10, [("Assumptions", "B21", 6), ("Assumptions", "B22", 10)])
            self.assertEqual(ex_at10["def_tc04_status"], "BUILD_PREREQ_MISSING")

            # 4. Env_Inventory not ready -> INVALID_RECOVERY_ENV
            nr = Path(td) / "env_not_ready.xlsx"
            ex_nr = _excel_mut(src, nr, [("Env_Inventory", "F7", "No")])  # ENV-04
            aud_nr = audit_workbook(nr)
            self.assertEqual(ex_nr["def_tc02_status"], "INVALID_RECOVERY_ENV")
            self.assertFalse(aud_nr["valid_schedule"])
            self.assertTrue(any(i.get("code") == "INVALID_RECOVERY_ENV" for i in aud_nr["issues"]))

    def test_edited_summary_and_equal_literal_formula_overwrite_blocked_before_refresh(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            ws = Path(td) / "ws"
            shutil.copytree(ROOT, ws, ignore=IGNORE_PATTERNS)
            before_hashes = {rel: sha256_file(ws / rel) for rel in SEVEN_TARGETS}

            for name, edits, expected_cell in [
                ("editedSummary_999", [("Scope_Reconciliation", "D13", 999)], "Scope_Reconciliation!D13"),
                ("literalEqual_382", [("Scope_Reconciliation", "D13", 382)], "Scope_Reconciliation!D13"),
                ("swappedFormula", [("Scope_Reconciliation", "D13", "=SUM(E4:E12)")], "Scope_Reconciliation!D13"),
                ("coordPreserveAgg", [("Scope_Reconciliation", "D4", 25), ("Scope_Reconciliation", "D5", 39)], "Scope_Reconciliation!D4"),
            ]:
                wb_p = Path(td) / f"{name}.xlsx"
                _excel_mut(ws / "governance" / "capacity_plan.xlsx", wb_p, edits)
                aud = audit_workbook(wb_p)
                self.assertTrue(
                    any(i.get("cell") == expected_cell for i in aud["issues"]),
                    f"{name}: expected issue on {expected_cell}, got {[i.get('cell') for i in aud['issues']]}",
                )
                with self.assertRaises(ValueError, msg=f"{name} must reject refresh!"):
                    refresh_staffing_from_workbook(wb_p, root=ws, targets=("showcase", "showcase_expired"))
                after_hashes = {rel: sha256_file(ws / rel) for rel in SEVEN_TARGETS}
                self.assertEqual(before_hashes, after_hashes, f"{name} modified targets on rejected refresh!")

                # Installed strict verify also fails with specific cell field
                errs, _ = verify_governance_workbook(ws / "governance", workbook_path=wb_p, scenario_mode=False)
                self.assertTrue(any(e.get("field") == expected_cell for e in errs), f"{name}: verify missed {expected_cell}: {errs[:3]}")


if __name__ == "__main__":
    unittest.main()
