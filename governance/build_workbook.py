"""Build Sprint 3A.2 fully reconciled, catalog-bound, dynamically feasible XLSX workbook.

Every single one of the 452 baseline person-hours has an explicit row with a stable Task ID
bound to the immutable `Task_Catalog` sheet and `governance/task_definitions.json`:
- 382 h in `Active_Schedule` (Days 1-5, 78 rows, dynamically checked against `Task_Catalog`
  for canonical work_item, skill, dep_rc1, rc2_req, expected_build, and requires_env, plus
  duplicate Task IDs across periods, staff existence & skill, actual Role_Availability cells,
  workday bounds, RC2 delivery/availability, bidirectional BOOKED Env_Bookings parity including
  eff_start/eff_end/status, daily cap, env overlap, and person overlap)
- 70 h in `Deferred_Recovery` (Days 6-8 Mon-Wed Week 2, 12 rows, dynamically checked against
  `Task_Catalog`, non-blank valid Env ID, recovery day window [eval_days+1, eval_days+recovery_days],
  RC2 delivery day & availability, workday bounds, daily cap, env & person overlap)
- 12 sheets (adds `Task_Catalog`). Zero macros, zero external links, zero circular references.
- Variance = 0 for all 9 planning items and all 5 skill pools!
- Exports `governance/task_definitions.json` and `governance/staffing_snapshot.json` directly
  via independent `governance/workbook_audit.py`.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from governance.workbook_audit import audit_workbook


DATA_PATH = HERE / "capacity_baseline.json"
ENV_PATH = HERE.parent / "spec" / "environments.json"
OUT_XLSX = HERE / "capacity_plan.xlsx"
OUT_VERIFY = HERE / "workbook_verification.json"
OUT_SNAPSHOT = HERE / "staffing_snapshot.json"
OUT_CATALOG = HERE / "task_definitions.json"

NAVY = "112F40"
SLATE = "EEF2F0"
INPUT_BG = "FFF7DC"
WARN_BG = "FFEDE5"
BORDER_COLOR = "C9D3CE"

THIN = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)
HDR_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
HDR_FILL = PatternFill("solid", fgColor=NAVY)
INPUT_FILL = PatternFill("solid", fgColor=INPUT_BG)
SUB_FILL = PatternFill("solid", fgColor=SLATE)
WARN_FILL = PatternFill("solid", fgColor=WARN_BG)
BOLD = Font(name="Calibri", size=11, bold=True, color="142F3E")
REG = Font(name="Calibri", size=11, color="142F3E")
TITLE = Font(name="Calibri", size=14, bold=True, color=NAVY)


def style_header_row(ws: Any, row: int, ncols: int) -> None:
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = HDR_FONT
        cell.fill = HDR_FILL
        cell.border = THIN
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 24


def auto_widths(ws: Any, widths: list[int]) -> None:
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w


def _build_active_schedule_rows() -> list[tuple[Any, ...]]:
    """Return 100%-traceable Days 1-5 schedule totaling EXACTLY 382 person-hours."""
    rows: list[tuple[Any, ...]] = []

    # --- LEADERSHIP (56 h: Planning 24 h + Reporting 32 h) ---
    rows.extend([
        ("TSK-LD-01", "N/A", "Planning and review", "lead", "STF-01", 1, 9.0, 15.0, 6.0, "DESK", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-LD-02", "N/A", "Planning and review", "lead", "STF-02", 1, 9.0, 15.0, 6.0, "DESK", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-LD-03", "N/A", "Planning and review", "lead", "STF-11", 1, 9.0, 15.0, 6.0, "DESK", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-LD-04", "N/A", "Planning and review", "lead", "STF-01", 2, 9.0, 11.0, 2.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-LD-05", "N/A", "Planning and review", "lead", "STF-02", 2, 9.0, 11.0, 2.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-LD-06", "N/A", "Planning and review", "lead", "STF-11", 2, 9.0, 11.0, 2.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
    ])
    rows.extend([
        ("TSK-LD-07", "N/A", "Reporting and coordination", "lead", "STF-01", 3, 9.0, 15.0, 6.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-LD-08", "N/A", "Reporting and coordination", "lead", "STF-01", 4, 9.0, 15.0, 6.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-LD-09", "N/A", "Reporting and coordination", "lead", "STF-01", 5, 9.0, 13.0, 4.0, "DESK", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
        ("TSK-LD-10", "N/A", "Reporting and coordination", "lead", "STF-02", 4, 9.0, 13.0, 4.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-LD-11", "N/A", "Reporting and coordination", "lead", "STF-02", 5, 9.0, 13.0, 4.0, "DESK", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
        ("TSK-LD-12", "N/A", "Reporting and coordination", "lead", "STF-11", 4, 9.0, 13.0, 4.0, "DESK", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-LD-13", "N/A", "Reporting and coordination", "lead", "STF-11", 5, 9.0, 13.0, 4.0, "DESK", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
    ])

    # --- TESTOPS (40 h: Environment preparation — 1-to-1 Booking IDs!) ---
    rows.extend([
        ("TSK-TO-01", "BK-01", "Environment preparation", "testops", "STF-09", 1, 9.0, 15.0, 6.0, "ENV-02", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-TO-02", "BK-02", "Environment preparation", "testops", "STF-18", 1, 9.0, 15.0, 6.0, "ENV-05", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-TO-03", "BK-03", "Environment preparation", "testops", "STF-09", 2, 13.0, 17.0, 4.0, "ENV-03", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TO-04", "BK-04", "Environment preparation", "testops", "STF-18", 2, 13.0, 17.0, 4.0, "ENV-04", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TO-05", "BK-05", "Environment preparation", "testops", "STF-09", 3, 9.0, 15.0, 6.0, "ENV-03", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TO-06", "BK-06", "Environment preparation", "testops", "STF-18", 3, 9.0, 15.0, 6.0, "ENV-04", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TO-07", "BK-07", "Environment preparation", "testops", "STF-09", 4, 9.0, 13.0, 4.0, "ENV-03", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TO-08", "BK-08", "Environment preparation", "testops", "STF-18", 4, 9.0, 13.0, 4.0, "ENV-04", "2.1.0-rc1", "No", "No", "SCHEDULED"),
    ])

    # --- FUNCTIONAL (172 h: Exploratory 32 h + Smoke 20 h + Regression 120 h) ---
    for i, stf in enumerate(("STF-03", "STF-04", "STF-05", "STF-06", "STF-12", "STF-13", "STF-14", "STF-15"), start=1):
        rows.append((f"TSK-FN-E{i}", "N/A", "Exploratory sessions", "functional", stf, 1, 9.0, 13.0, 4.0, "DESK", "2.0.0", "No", "No", "SCHEDULED"))
    for i, stf in enumerate(("STF-03", "STF-04", "STF-05", "STF-06"), start=1):
        rows.append((f"TSK-FN-S{i}", "N/A", "Smoke checks", "functional", stf, 2, 9.0, 12.0, 3.0, "DESK", "2.1.0-rc1", "Yes", "No", "SCHEDULED"))
    for i, stf in enumerate(("STF-12", "STF-13"), start=5):
        rows.append((f"TSK-FN-S{i}", "N/A", "Smoke checks", "functional", stf, 2, 9.0, 13.0, 4.0, "DESK", "2.1.0-rc1", "Yes", "No", "SCHEDULED"))
    cnt = 1
    for day, end_h, hrs in [(3, 15.0, 6.0), (4, 15.0, 6.0), (5, 12.0, 3.0)]:
        for stf in ("STF-03", "STF-04", "STF-05", "STF-06", "STF-12", "STF-13", "STF-14", "STF-15"):
            rows.append((f"TSK-FN-R{cnt:02d}", "N/A", "Functional regression", "functional", stf, day, 9.0, end_h, hrs, "DESK", "2.1.0-rc2" if day == 5 else "2.1.0-rc1", "No", "Yes" if day == 5 else "No", "SCHEDULED"))
            cnt += 1

    # --- TECHNICAL (114 h feasible at 1 absence: Upgrade/RB 66 h + Integration 30 h + Fix Verif 18 h strictly Day 5!) ---
    rows.extend([
        ("TSK-TC-01", "BK-09", "Upgrade and rollback", "technical", "STF-07", 1, 9.0, 15.0, 6.0, "ENV-01", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-TC-02", "BK-10", "Upgrade and rollback", "technical", "STF-08", 1, 9.0, 15.0, 6.0, "ENV-06", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-TC-03", "BK-11", "Upgrade and rollback", "technical", "STF-16", 1, 9.0, 15.0, 6.0, "ENV-07", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-TC-04", "BK-12", "Upgrade and rollback", "technical", "STF-17", 1, 9.0, 15.0, 6.0, "ENV-08", "2.0.0", "No", "No", "SCHEDULED"),
        ("TSK-TC-05", "BK-13", "Upgrade and rollback", "technical", "STF-07", 2, 9.0, 15.0, 6.0, "ENV-02", "2.1.0-rc1", "Yes", "No", "SCHEDULED"),
        ("TSK-TC-06", "BK-14", "Upgrade and rollback", "technical", "STF-16", 2, 9.0, 15.0, 6.0, "ENV-07", "2.1.0-rc1", "Yes", "No", "SCHEDULED"),
        ("TSK-TC-07", "BK-15", "Integration", "technical", "STF-17", 2, 9.0, 15.0, 6.0, "ENV-08", "2.1.0-rc1", "Yes", "No", "SCHEDULED"),
        ("TSK-TC-08", "BK-16", "Upgrade and rollback", "technical", "STF-07", 3, 9.0, 15.0, 6.0, "ENV-01", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-09", "BK-17", "Upgrade and rollback", "technical", "STF-08", 3, 9.0, 15.0, 6.0, "ENV-02", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-10", "BK-18", "Upgrade and rollback", "technical", "STF-16", 3, 9.0, 15.0, 6.0, "ENV-05", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-11", "BK-19", "Upgrade and rollback", "technical", "STF-17", 3, 9.0, 15.0, 6.0, "ENV-06", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-12", "BK-20", "Upgrade and rollback", "technical", "STF-07", 4, 9.0, 15.0, 6.0, "ENV-01", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-13", "BK-21", "Integration", "technical", "STF-08", 4, 9.0, 15.0, 6.0, "ENV-02", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-14", "BK-22", "Integration", "technical", "STF-16", 4, 9.0, 15.0, 6.0, "ENV-05", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-15", "BK-23", "Integration", "technical", "STF-17", 4, 9.0, 15.0, 6.0, "ENV-06", "2.1.0-rc1", "No", "No", "SCHEDULED"),
        ("TSK-TC-16", "BK-24", "Integration", "technical", "STF-07", 5, 9.0, 15.0, 6.0, "ENV-01", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
        ("TSK-TC-17", "BK-25", "Fix verification", "technical", "STF-08", 5, 9.0, 15.0, 6.0, "ENV-02", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
        ("TSK-TC-18", "BK-26", "Fix verification", "technical", "STF-16", 5, 9.0, 15.0, 6.0, "ENV-05", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
        ("TSK-TC-19", "BK-27", "Fix verification", "technical", "STF-17", 5, 9.0, 15.0, 6.0, "ENV-06", "2.1.0-rc2", "No", "Yes", "SCHEDULED"),
    ])
    return rows


def _build_deferred_recovery_rows() -> list[tuple[Any, ...]]:
    """Return explicit Week 2 recovery schedule totaling EXACTLY 70 deferred technical hours."""
    return [
        ("DEF-TC-01", "Upgrade and rollback", "technical", "STF-07", 6, "Mon Wk2", 9.0, 15.0, 6.0, "ENV-03", "QA Lead", "Technical pool capped at 114/184 h inside Days 1-5"),
        ("DEF-TC-02", "Upgrade and rollback", "technical", "STF-08", 6, "Mon Wk2", 9.0, 15.0, 6.0, "ENV-04", "QA Lead", "Technical pool capped at 114/184 h inside Days 1-5"),
        ("DEF-TC-03", "Integration", "technical", "STF-16", 6, "Mon Wk2", 9.0, 15.0, 6.0, "ENV-06", "QA Lead", "Extended non-P0 integration deferred past Day 5"),
        ("DEF-TC-04", "Fix verification", "technical", "STF-17", 6, "Mon Wk2", 9.0, 15.0, 6.0, "ENV-02", "QA Lead", "Follow-on full RC2 regression cycle"),
        ("DEF-TC-05", "Upgrade and rollback", "technical", "STF-07", 7, "Tue Wk2", 9.0, 15.0, 6.0, "ENV-03", "QA Lead", "Extended server soak & repeat rollback"),
        ("DEF-TC-06", "Upgrade and rollback", "technical", "STF-08", 7, "Tue Wk2", 9.0, 15.0, 6.0, "ENV-04", "QA Lead", "Extended server soak & repeat rollback"),
        ("DEF-TC-07", "Integration", "technical", "STF-16", 7, "Tue Wk2", 9.0, 15.0, 6.0, "ENV-08", "QA Lead", "Extended edge proxy/policy integration"),
        ("DEF-TC-08", "Fix verification", "technical", "STF-17", 7, "Tue Wk2", 9.0, 15.0, 6.0, "ENV-01", "QA Lead", "Follow-on full RC2 regression cycle"),
        ("DEF-TC-09", "Upgrade and rollback", "technical", "STF-07", 8, "Wed Wk2", 9.0, 15.0, 6.0, "ENV-02", "QA Lead", "Final rollback verification batch"),
        ("DEF-TC-10", "Integration", "technical", "STF-08", 8, "Wed Wk2", 9.0, 15.0, 6.0, "ENV-05", "QA Lead", "Final integration verification batch"),
        ("DEF-TC-11", "Fix verification", "technical", "STF-16", 8, "Wed Wk2", 9.0, 15.0, 6.0, "ENV-06", "QA Lead", "Follow-on full RC2 regression sign-off"),
        ("DEF-TC-12", "Fix verification", "technical", "STF-17", 8, "Wed Wk2", 9.0, 13.0, 4.0, "ENV-07", "QA Lead", "Final macOS/Linux regression wrap-up"),
    ]


def build_workbook(out_xlsx: Path = OUT_XLSX) -> dict[str, Any]:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    env_defs = json.loads(ENV_PATH.read_text(encoding="utf-8"))["environments"]
    last_env_inv = 3 + len(env_defs)
    active_rows = _build_active_schedule_rows()
    deferred_rows = _build_deferred_recovery_rows()

    assert sum(r[8] for r in active_rows) == 382.0, f"Active sum != 382: {sum(r[8] for r in active_rows)}"
    assert sum(r[8] for r in deferred_rows) == 70.0, f"Deferred sum != 70: {sum(r[8] for r in deferred_rows)}"

    # --- Controlled Task_Catalog (immutable canonical definitions for all 90 tasks!) ---
    catalog_entries: list[dict[str, Any]] = []
    for row in active_rows:
        tid, _bid, item, sk, _staff, _day, _st, _en, hrs, env, build, dep_rc1, rc2_req, _status = row
        catalog_entries.append({
            "task_id": tid,
            "period": "active",
            "work_item": item,
            "skill": sk,
            "expected_build": build,
            "dep_rc1": dep_rc1,
            "rc2_req": rc2_req,
            "requires_env": "No" if env == "DESK" else "Yes",
            "hours": hrs,
        })
    for row in deferred_rows:
        tid, item, sk, _staff, _day, _lbl, _st, _en, hrs, env, _owner, _reason = row
        catalog_entries.append({
            "task_id": tid,
            "period": "recovery",
            "work_item": item,
            "skill": sk,
            "expected_build": "2.1.0-rc2" if item == "Fix verification" else "2.1.0-rc1",
            "dep_rc1": "No",
            "rc2_req": "Yes" if item == "Fix verification" else "No",
            "requires_env": "No" if env == "DESK" else "Yes",
            "hours": hrs,
        })
    OUT_CATALOG.write_text(json.dumps({"schema_version": "5.0", "tasks": catalog_entries}, indent=2), encoding="utf-8")

    wb = Workbook()

    # --- Sheet 1: Assumptions (preserving B5:B16 exact coordinates, adding B17:B25!) ---
    ws_a = wb.active
    ws_a.title = "Assumptions"
    ws_a["A1"] = "Endpoint Agent 2.1.0 — QA Capacity Planning Model (Sprint 3A.2 Catalog-Bound & Validated)"
    ws_a["A1"].font = TITLE
    ws_a["A2"] = "Editable yellow cells drive availability, workday bounds, build delivery prerequisites, feasibility, and recovery confirmation live. Lab gate is tracked separately."
    ws_a["A2"].font = Font(name="Calibri", size=10, italic=True, color="48616B")
    for i, h in enumerate(["Parameter", "Value", "Unit", "Notes"], 1):
        ws_a.cell(4, i, h)
    style_header_row(ws_a, 4, 4)

    a_rows = [
        ("Team headcount", 19, "people", "1 QA Lead + Squad A (9) + Squad B (9); lead hours counted once"),
        ("Evaluation window", 5, "business days", "Mon–Fri release readiness window"),
        ("Net productive hours per person-day", 6, "hours/person-day", "Meetings/ceremonies already excluded"),
        ("Baseline aggregate capacity", "=B5*B6*B7", "person-hours", "570 h (0 absences)"),
        ("Planned baseline effort", "=Work_Estimates!B13", "person-hours", "Linked directly to Work_Estimates total (452 h)"),
        ("Baseline unallocated headroom", "=B8-B9", "person-hours", "Aggregate margin only (118 h) — hides skill shortages!"),
        ("Day 2 technical absence (STF-08)", 1, "person-day", "Editable (0 or 1); drives Role_Availability!E11"),
        ("Day 2 RC1 build delivery delay", 4, "elapsed hours", "Editable; shifts dependent Day 2 Eff. Start times"),
        ("Day 2 extra tech absence (STF-17)", 0, "person-day", "Editable (0 or 1); set to 1 to test 2 absent days"),
        ("Revised total net capacity", "=Role_Availability!K23", "person-hours", "Live sum of 19 staff × 5 days after absences"),
        ("Revised aggregate margin", "=B14-B9", "person-hours", "Live aggregate margin (+112 h at 1 absence)"),
        ("Timezone overlap window", "09:00–15:00 CET", "local window", "6-hour shared core overlap across both squads (not shift end)"),
        ("Working day window start", 9, "hour (0-24)", "Editable individual shift start (CET); distinct from shared overlap"),
        ("Working day window end", 19, "hour (0-24)", "Editable individual shift end (CET); tasks past 19:00 or 24:00 fail"),
        ("RC1 delivery base start (Day 2)", 9, "hour (0-24)", "Base Day 2 start before Assumptions!B12 delay shift"),
        ("RC2 build available?", "Yes", "Yes/No", "Editable; 'No' blocks all RC2-dependent verification tasks"),
        ("RC2 delivery day", 5, "day number", "Editable; moving past Day 5 blocks Day 5 RC2 tasks"),
        ("RC2 delivery start hour", 9, "hour (0-24)", "Editable earliest start hour for RC2 tasks on delivery day"),
        ("Recovery window days (Wk 2)", 3, "business days", "Mon–Wed Week 2 (Days 6–8)"),
        ("Recovery qualified tech testers", 4, "people", "STF-07, STF-08, STF-16, STF-17 (assumes zero Wk 2 absences)"),
        ("Recovery capacity through Day 8", "=B23*B24*B7", "person-hours", "Max 72 h technical recovery capacity across Days 6–8"),
    ]
    for idx, (p, val, unit, note) in enumerate(a_rows, start=5):
        ws_a.cell(idx, 1, p).font = REG
        c_val = ws_a.cell(idx, 2, val)
        is_formula = isinstance(val, str) and val.startswith("=")
        c_val.font = BOLD if is_formula else REG
        if not is_formula and idx != 16:
            c_val.fill = INPUT_FILL
        ws_a.cell(idx, 3, unit).font = REG
        ws_a.cell(idx, 4, note).font = REG
        for c in range(1, 5):
            ws_a.cell(idx, c).border = THIN

    dv_abs = DataValidation(type="whole", operator="between", formula1="0", formula2="1")
    ws_a.add_data_validation(dv_abs)
    dv_abs.add("B11")
    dv_abs.add("B13")
    dv_yesno = DataValidation(type="list", formula1='"Yes,No"')
    ws_a.add_data_validation(dv_yesno)
    dv_yesno.add("B20")
    auto_widths(ws_a, [36, 20, 20, 68])

    # --- Sheet 2: Role_Availability ---
    ws_r = wb.create_sheet("Role_Availability")
    ws_r["A1"] = "Role Availability Matrix (Dynamic Net Productive Hours — Absences Counted Once)"
    ws_r["A1"].font = TITLE
    r_hdr = ["Staff ID", "Fictional Role", "Squad", "Skill Group", "Day 2 Absence (d)", "Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "Total (h)", "Status"]
    for i, h in enumerate(r_hdr, 1):
        ws_r.cell(3, i, h)
    style_header_row(ws_r, 3, len(r_hdr))
    for i, role in enumerate(data["roles"], start=4):
        ws_r.cell(i, 1, role["id"]).font = REG
        ws_r.cell(i, 2, role["role"]).font = REG
        ws_r.cell(i, 3, role["squad"]).font = REG
        ws_r.cell(i, 4, role["skill"]).font = REG
        abs_val: Any = "=Assumptions!$B$11" if role["id"] == "STF-08" else ("=Assumptions!$B$13" if role["id"] == "STF-17" else 0)
        c_abs = ws_r.cell(i, 5, abs_val)
        c_abs.font = BOLD if isinstance(abs_val, str) else REG
        if not isinstance(abs_val, str):
            c_abs.fill = INPUT_FILL
        for d_idx in range(1, 6):
            col = 5 + d_idx
            ws_r.cell(i, col, f"=MAX(0,Assumptions!$B$7-MIN(1,E{i})*Assumptions!$B$7)" if d_idx == 2 else "=Assumptions!$B$7").font = REG
        ws_r.cell(i, 11, f"=SUM(F{i}:J{i})").font = BOLD
        ws_r.cell(i, 12, f'=IF(E{i}>0,"ABSENT_D2","OK")').font = BOLD
        for c in range(1, 13):
            ws_r.cell(i, c).border = THIN
    ws_r.cell(23, 2, "TOTAL (19 Staff)").font = BOLD
    ws_r.cell(23, 5, "=SUM(E4:E22)").font = BOLD
    for col in range(6, 12):
        ltr = get_column_letter(col)
        ws_r.cell(23, col, f"=SUM({ltr}4:{ltr}22)").font = BOLD
    for c in range(1, 13):
        ws_r.cell(23, c).fill = SUB_FILL
        ws_r.cell(23, c).border = THIN
    auto_widths(ws_r, [10, 26, 13, 13, 18, 8, 8, 8, 8, 8, 11, 14])

    # --- Sheet 3: Work_Estimates ---
    ws_w = wb.create_sheet("Work_Estimates")
    ws_w["A1"] = "Baseline Scope Estimates (452 Person-Hours) & RC1 Build Delay"
    ws_w["A1"].font = TITLE
    for i, h in enumerate(["Planning Item", "Initial Estimate (h)", "Primary Owner", "Skill Needed", "Depends on RC1 Build?", "Dependent Delay (h)", "Critical Path?", "Notes"], 1):
        ws_w.cell(3, i, h)
    style_header_row(ws_w, 3, 8)
    dep_flags = {
        "Planning and review": ("No", "No"),
        "Environment preparation": ("No", "Yes"),
        "Smoke checks": ("Yes", "Yes"),
        "Functional regression": ("Yes", "Yes"),
        "Upgrade and rollback": ("Yes", "Yes"),
        "Integration": ("Yes", "Yes"),
        "Exploratory sessions": ("No", "No"),
        "Fix verification": ("Yes", "Yes"),
        "Reporting and coordination": ("No", "No"),
    }
    for idx, item in enumerate(data["work_items"], start=4):
        dep, crit = dep_flags[item["item"]]
        ws_w.cell(idx, 1, item["item"]).font = REG
        c = ws_w.cell(idx, 2, item["hours"])
        c.fill = INPUT_FILL
        c.font = REG
        ws_w.cell(idx, 3, item["squad"]).font = REG
        ws_w.cell(idx, 4, item["primary_skill"]).font = REG
        ws_w.cell(idx, 5, dep).font = REG
        ws_w.cell(idx, 6, f'=IF(E{idx}="Yes",Assumptions!$B$12,0)').font = BOLD
        ws_w.cell(idx, 7, crit).font = REG
        ws_w.cell(idx, 8, "Counted once; delay shifts dependent Day 2 tasks only").font = REG
        for col in range(1, 9):
            ws_w.cell(idx, col).border = THIN
    ws_w.cell(13, 1, "Total Planned Effort").font = BOLD
    ws_w.cell(13, 2, "=SUM(B4:B12)").font = BOLD
    ws_w.cell(13, 6, "=SUM(F4:F12)").font = BOLD
    for col in range(1, 9):
        ws_w.cell(13, col).fill = SUB_FILL
        ws_w.cell(13, col).border = THIN
    ws_w.cell(15, 1, "Dependent Tasks Delayed").font = BOLD
    ws_w.cell(15, 2, '=COUNTIF(F4:F12,">0")').font = BOLD
    ws_w.cell(16, 1, "Independent Tasks Delayed").font = BOLD
    ws_w.cell(16, 2, '=COUNTIFS(E4:E12,"No",F4:F12,">0")').font = BOLD
    auto_widths(ws_w, [30, 20, 14, 14, 21, 19, 14, 46])

    # --- Sheet 4: Active_Schedule (ALL 382 h traceable + full live catalog & booking validation!) ---
    ws_as = wb.create_sheet("Active_Schedule")
    ws_as["A1"] = "Unified Active 5-Day Schedule (ALL 382 Scheduled Hours — Catalog-Bound & Feasibility-Checked)"
    ws_as["A1"].font = TITLE
    last_r = 5 + len(active_rows)
    last_cat = 3 + len(catalog_entries)
    env_rows = [r for r in active_rows if r[1] != "N/A"]
    last_e = 3 + len(env_rows)

    ws_as["A3"] = "Total Active Conflicts / Infeasible Rows:"
    ws_as["A3"].font = BOLD
    ws_as["B3"] = f'=COUNTIF(Q6:Q{last_r},"<>FEASIBLE")'
    ws_as["B3"].font = BOLD
    ws_as["D3"] = "Total Feasible Hours (Days 1–5):"
    ws_as["D3"].font = BOLD
    ws_as["E3"] = f"=SUM(R6:R{last_r})"
    ws_as["E3"].font = BOLD
    ws_as["G3"] = "Total Uncovered Hours (Days 1–5):"
    ws_as["G3"].font = BOLD
    ws_as["H3"] = f"=SUM(S6:S{last_r})"
    ws_as["H3"].font = BOLD

    as_hdr = [
        "Task ID", "Booking ID", "Work Item", "Skill", "Staff ID", "Day",
        "Plan Start", "Plan End", "Env ID", "Build", "Hours", "Dep RC1?", "RC2 Req?",
        "Eff Start", "Eff End", "Staff Day Avail", "Feasibility", "Feasible (h)", "Uncovered (h)", "Delay Note"
    ]
    for i, h in enumerate(as_hdr, 1):
        ws_as.cell(5, i, h)
    style_header_row(ws_as, 5, len(as_hdr))

    for off, row in enumerate(active_rows):
        r = 6 + off
        tid, bid, item, sk, staff, day_num, st, en, hrs, env, build, dep_rc1, rc2_req, _st = row
        for c_i, val in enumerate([tid, bid, item, sk, staff, day_num, st, en, env, build, hrs, dep_rc1, rc2_req], start=1):
            ws_as.cell(r, c_i, val).font = REG
            ws_as.cell(r, c_i).border = THIN
        # Use Task_Catalog canonical dep_rc1 (col F) & rc2_req (col G) so edited flags cannot bypass delays/prereqs!
        cat_dep = f'INDEX(Task_Catalog!$F$4:$F${last_cat},MATCH(A{r},Task_Catalog!$A$4:$A${last_cat},0))'
        cat_rc2 = f'INDEX(Task_Catalog!$G$4:$G${last_cat},MATCH(A{r},Task_Catalog!$A$4:$A${last_cat},0))'
        cat_match = (
            f'COUNTIFS(Task_Catalog!$A$4:$A${last_cat},A{r},'
            f'Task_Catalog!$B$4:$B${last_cat},"active",'
            f'Task_Catalog!$C$4:$C${last_cat},C{r},'
            f'Task_Catalog!$D$4:$D${last_cat},D{r},'
            f'Task_Catalog!$E$4:$E${last_cat},J{r},'
            f'Task_Catalog!$F$4:$F${last_cat},L{r},'
            f'Task_Catalog!$G$4:$G${last_cat},M{r},'
            f'Task_Catalog!$I$4:$I${last_cat},K{r})<>1'
        )
        ws_as.cell(
            r, 14,
            f'=IF(AND(F{r}=2,IFERROR({cat_dep},L{r})="Yes"),MAX(G{r},Assumptions!$B$19+Assumptions!$B$12),IF(AND(IFERROR({cat_rc2},M{r})="Yes",F{r}=Assumptions!$B$21),MAX(G{r},Assumptions!$B$22),G{r}))',
        ).font = REG
        ws_as.cell(r, 15, f"=N{r}+K{r}").font = REG
        ws_as.cell(r, 16, f"=IFERROR(INDEX(Role_Availability!$F$4:$J$22,MATCH(E{r},Role_Availability!$A$4:$A$22,0),F{r}),0)").font = REG
        # Full dynamic feasibility check (zero circular references! Env_Bookings!H is static BOOKED input!)
        feas_f = (
            f'=IF(OR(A{r}="",COUNTIF($A$6:$A${last_r},A{r})+COUNTIF(Deferred_Recovery!$A$4:$A$15,A{r})>1),"DUPLICATE_TASK_ID",'
            f'IF({cat_match},"CATALOG_MISMATCH",'
            f'IF(COUNTIFS(Role_Availability!$A$4:$A$22,E{r},Role_Availability!$D$4:$D$22,D{r})=0,"INVALID_STAFF_OR_SKILL",'
            f'IF(P{r}=0,"INFEASIBLE_ABSENT",'
            f'IF(OR(F{r}<1,F{r}>Assumptions!$B$6,N{r}<Assumptions!$B$17,O{r}>Assumptions!$B$18,O{r}>24,O{r}<=N{r},ABS((H{r}-G{r})-K{r})>0.001),"OUTSIDE_WORKDAY",'
            f'IF(AND(IFERROR({cat_rc2},M{r})="Yes",OR(Assumptions!$B$20<>"Yes",F{r}<Assumptions!$B$21,AND(F{r}=Assumptions!$B$21,N{r}<Assumptions!$B$22),J{r}<>"2.1.0-rc2")),"BUILD_PREREQ_MISSING",'
            f'IF(AND(I{r}<>"DESK",COUNTIFS(Env_Inventory!$A$4:$A${last_env_inv},I{r},Env_Inventory!$F$4:$F${last_env_inv},"Yes")<>1),"INVALID_ENV_ID",'
            f'IF(AND(I{r}<>"DESK",OR(B{r}="",B{r}="N/A",COUNTIFS(Env_Bookings!$A$4:$A${last_e},B{r},Env_Bookings!$B$4:$B${last_e},A{r},Env_Bookings!$C$4:$C${last_e},I{r},Env_Bookings!$D$4:$D${last_e},F{r},Env_Bookings!$E$4:$E${last_e},N{r},Env_Bookings!$F$4:$F${last_e},O{r},Env_Bookings!$G$4:$G${last_e},E{r},Env_Bookings!$H$4:$H${last_e},"BOOKED")<>1)),"MISSING_OR_BAD_BOOKING",'
            f'IF(SUMIFS($K$6:$K${last_r},$E$6:$E${last_r},E{r},$F$6:$F${last_r},F{r})>P{r},"OVERALLOCATED_DAY",'
            f'IF(AND(I{r}<>"DESK",SUMPRODUCT(($I$6:$I${last_r}=I{r})*($F$6:$F${last_r}=F{r})*($N$6:$N${last_r}<O{r})*($O$6:$O${last_r}>N{r}))>1),"ENV_OVERLAP_CONFLICT",'
            f'IF(SUMPRODUCT(($E$6:$E${last_r}=E{r})*($F$6:$F${last_r}=F{r})*($N$6:$N${last_r}<O{r})*($O$6:$O${last_r}>N{r}))>1,"PERSON_CONFLICT","FEASIBLE")))))))))))'
        )
        ws_as.cell(r, 17, feas_f).font = BOLD
        ws_as.cell(r, 18, f'=IF(Q{r}="FEASIBLE",K{r},0)').font = BOLD
        ws_as.cell(r, 19, f"=K{r}-R{r}").font = BOLD
        ws_as.cell(r, 20, f'=IF(N{r}>G{r},"SHIFTED_+"&TEXT(N{r}-G{r},"0")&"h","ON_TIME")').font = REG
        for c_i in range(14, 21):
            ws_as.cell(r, c_i).border = THIN
    auto_widths(ws_as, [11, 10, 26, 11, 9, 6, 10, 9, 8, 10, 7, 9, 9, 9, 9, 13, 24, 11, 12, 13])

    # --- Sheet 5: Env_Bookings (1-to-1 bidirectional match; H is editable BOOKED/CANCELLED input, zero cycle!) ---
    ws_e = wb.create_sheet("Env_Bookings")
    ws_e["A1"] = "Environment Bookings (1-to-1 Bidirectionally Reconciled With Active_Schedule)"
    ws_e["A1"].font = TITLE
    for i, h in enumerate(["Booking ID", "Task ID", "Env ID", "Day", "Eff Start", "Eff End", "Staff ID", "Status", "Env Overlap", "Person Overlap", "Link Check"], 1):
        ws_e.cell(3, i, h)
    style_header_row(ws_e, 3, 11)
    for off, row in enumerate(env_rows):
        r = 4 + off
        as_row_num = 6 + active_rows.index(row)
        ws_e.cell(r, 1, f"=Active_Schedule!B{as_row_num}").font = REG
        ws_e.cell(r, 2, f"=Active_Schedule!A{as_row_num}").font = REG
        ws_e.cell(r, 3, f"=Active_Schedule!I{as_row_num}").font = REG
        ws_e.cell(r, 4, f"=Active_Schedule!F{as_row_num}").font = REG
        ws_e.cell(r, 5, f"=Active_Schedule!N{as_row_num}").font = REG
        ws_e.cell(r, 6, f"=Active_Schedule!O{as_row_num}").font = REG
        ws_e.cell(r, 7, f"=Active_Schedule!E{as_row_num}").font = REG
        c_st = ws_e.cell(r, 8, "BOOKED")
        c_st.font = REG
        c_st.fill = INPUT_FILL
        ws_e.cell(r, 9, f'=IF(H{r}<>"BOOKED","N/A",IF(SUMPRODUCT(($C$4:$C${last_e}=C{r})*($D$4:$D${last_e}=D{r})*($H$4:$H${last_e}="BOOKED")*($E$4:$E${last_e}<F{r})*($F$4:$F${last_e}>E{r}))>1,"OVERLAP_CONFLICT","OK"))').font = BOLD
        ws_e.cell(r, 10, f'=IF(H{r}<>"BOOKED","N/A",IF(SUMPRODUCT(($G$4:$G${last_e}=G{r})*($D$4:$D${last_e}=D{r})*($H$4:$H${last_e}="BOOKED")*($E$4:$E${last_e}<F{r})*($F$4:$F${last_e}>E{r}))>1,"PERSON_CONFLICT","OK"))').font = BOLD
        ws_e.cell(
            r, 11,
            f'=IF(AND(H{r}="BOOKED",A{r}<>"",A{r}<>"N/A",COUNTIF($A$4:$A${last_e},A{r})=1,COUNTIFS(Active_Schedule!$B$6:$B${last_r},A{r},Active_Schedule!$A$6:$A${last_r},B{r},Active_Schedule!$I$6:$I${last_r},C{r},Active_Schedule!$F$6:$F${last_r},D{r},Active_Schedule!$E$6:$E${last_r},G{r},Active_Schedule!$N$6:$N${last_r},E{r},Active_Schedule!$O$6:$O${last_r},F{r})=1),"LINKED","BROKEN_LINK")',
        ).font = BOLD
        for col in range(1, 12):
            ws_e.cell(r, col).border = THIN
    dv_bk = DataValidation(type="list", formula1='"BOOKED,CANCELLED,RELEASED,VOID"')
    ws_e.add_data_validation(dv_bk)
    dv_bk.add(f"H4:H{last_e}")
    summary_row = last_e + 2
    ws_e.cell(summary_row, 1, "Active Env Conflicts:").font = BOLD
    ws_e.cell(summary_row, 2, f'=COUNTIF(I4:I{last_e},"OVERLAP_CONFLICT")').font = BOLD
    ws_e.cell(summary_row, 4, "Active Person Conflicts:").font = BOLD
    ws_e.cell(summary_row, 5, f'=COUNTIF(J4:J{last_e},"PERSON_CONFLICT")').font = BOLD
    ws_e.cell(summary_row, 7, "Broken Links:").font = BOLD
    ws_e.cell(summary_row, 8, f'=COUNTIF(K4:K{last_e},"BROKEN_LINK")').font = BOLD
    auto_widths(ws_e, [11, 11, 9, 6, 10, 9, 10, 11, 18, 18, 13])

    # --- Sheet 6: Deferred_Recovery (EXACT 70 h Days 6-8 + CATALOG, ENV, WINDOW & RC2 CHECKS!) ---
    ws_dr = wb.create_sheet("Deferred_Recovery")
    ws_dr["A1"] = "Explicit Post-Day-5 Recovery Schedule (ALL 70 Deferred Technical Hours — Catalog-Bound & Validated)"
    ws_dr["A1"].font = TITLE
    dr_hdr = ["Task ID", "Work Item", "Skill", "Staff ID", "Day Num", "Label", "Start", "End", "Hours", "Env ID", "Owner", "Reason", "Staff Avail (h)", "Feasibility", "Feasible (h)", "Invalid (h)"]
    for i, h in enumerate(dr_hdr, 1):
        ws_dr.cell(3, i, h)
    style_header_row(ws_dr, 3, len(dr_hdr))
    last_dr = 3 + len(deferred_rows)
    for off, row in enumerate(deferred_rows):
        r = 4 + off
        for c_i, val in enumerate(row, start=1):
            ws_dr.cell(r, c_i, val).font = REG
            ws_dr.cell(r, c_i).border = THIN
        dr_cat_match = (
            f'COUNTIFS(Task_Catalog!$A$4:$A${last_cat},A{r},'
            f'Task_Catalog!$B$4:$B${last_cat},"recovery",'
            f'Task_Catalog!$C$4:$C${last_cat},B{r},'
            f'Task_Catalog!$D$4:$D${last_cat},C{r},'
            f'Task_Catalog!$I$4:$I${last_cat},I{r})<>1'
        )
        dr_cat_env = f'INDEX(Task_Catalog!$H$4:$H${last_cat},MATCH(A{r},Task_Catalog!$A$4:$A${last_cat},0))'
        dr_cat_rc2 = f'INDEX(Task_Catalog!$G$4:$G${last_cat},MATCH(A{r},Task_Catalog!$A$4:$A${last_cat},0))'
        ws_dr.cell(r, 13, f"=IF(COUNTIF(Role_Availability!$A$4:$A$22,D{r})=1,Assumptions!$B$7,0)").font = REG
        dr_feas_f = (
            f'=IF(OR(A{r}="",COUNTIF($A$4:$A${last_dr},A{r})+COUNTIF(Active_Schedule!$A$6:$A${last_r},A{r})>1),"DUPLICATE_TASK_ID",'
            f'IF({dr_cat_match},"CATALOG_MISMATCH",'
            f'IF(COUNTIFS(Role_Availability!$A$4:$A$22,D{r},Role_Availability!$D$4:$D$22,C{r})=0,"INVALID_STAFF_OR_SKILL",'
            f'IF(OR(E{r}<=Assumptions!$B$6,E{r}>(Assumptions!$B$6+Assumptions!$B$23)),"INVALID_RECOVERY_DAY",'
            f'IF(AND(IFERROR({dr_cat_env},"Yes")="Yes",OR(J{r}="",J{r}="DESK",COUNTIFS(Env_Inventory!$A$4:$A${last_env_inv},J{r},Env_Inventory!$F$4:$F${last_env_inv},"Yes")<>1)),"INVALID_RECOVERY_ENV",'
            f'IF(OR(G{r}<Assumptions!$B$17,H{r}>Assumptions!$B$18,H{r}>24,H{r}<=G{r},ABS((H{r}-G{r})-I{r})>0.001),"OUTSIDE_WORKDAY",'
            f'IF(AND(IFERROR({dr_cat_rc2},"No")="Yes",OR(Assumptions!$B$20<>"Yes",E{r}<Assumptions!$B$21,AND(E{r}=Assumptions!$B$21,G{r}<Assumptions!$B$22))),"BUILD_PREREQ_MISSING",'
            f'IF(SUMIFS($I$4:$I${last_dr},$D$4:$D${last_dr},D{r},$E$4:$E${last_dr},E{r})>M{r},"OVERALLOCATED_DAY",'
            f'IF(AND(J{r}<>"DESK",SUMPRODUCT(($J$4:$J${last_dr}=J{r})*($E$4:$E${last_dr}=E{r})*($G$4:$G${last_dr}<H{r})*($H$4:$H${last_dr}>G{r}))>1),"ENV_OVERLAP_CONFLICT",'
            f'IF(SUMPRODUCT(($D$4:$D${last_dr}=D{r})*($E$4:$E${last_dr}=E{r})*($G$4:$G${last_dr}<H{r})*($H$4:$H${last_dr}>G{r}))>1,"PERSON_CONFLICT","FEASIBLE"))))))))))'
        )
        ws_dr.cell(r, 14, dr_feas_f).font = BOLD
        ws_dr.cell(r, 15, f'=IF(N{r}="FEASIBLE",I{r},0)').font = BOLD
        ws_dr.cell(r, 16, f"=I{r}-O{r}").font = BOLD
        for c_i in range(13, 17):
            ws_dr.cell(r, c_i).border = THIN
    ws_dr.cell(last_dr + 1, 1, "TOTAL DEFERRED").font = BOLD
    ws_dr.cell(last_dr + 1, 9, f"=SUM(I4:I{last_dr})").font = BOLD
    ws_dr.cell(last_dr + 1, 14, f'=COUNTIF(N4:N{last_dr},"<>FEASIBLE")&" issues"').font = BOLD
    ws_dr.cell(last_dr + 1, 15, f"=SUM(O4:O{last_dr})").font = BOLD
    ws_dr.cell(last_dr + 1, 16, f"=SUM(P4:P{last_dr})").font = BOLD
    for col in range(1, 17):
        ws_dr.cell(last_dr + 1, col).fill = SUB_FILL
        ws_dr.cell(last_dr + 1, col).border = THIN
    auto_widths(ws_dr, [11, 24, 11, 9, 8, 10, 7, 7, 7, 8, 10, 48, 14, 24, 11, 10])

    # --- Sheet 7: Daily_Assignments (5-Day Skill-Pool Balance — Dynamic!) ---
    ws_d = wb.create_sheet("Daily_Assignments")
    ws_d["A1"] = "5-Day Skill-Pool Capacity vs Full 452 h Demand & Feasible Scheduled Load"
    ws_d["A1"].font = TITLE
    for i, h in enumerate(["Skill Group", "People", "Day 1", "Day 2", "Day 3", "Day 4", "Day 5", "5-Day Avail", "Full Req", "Theo. Gap", "Feasible D1-5", "Deferred", "Uncovered", "Unused Pool"], 1):
        ws_d.cell(3, i, h)
    style_header_row(ws_d, 3, 14)
    for idx, skill in enumerate(("lead", "functional", "technical", "testops", "automation"), start=4):
        ws_d.cell(idx, 1, skill).font = REG
        ws_d.cell(idx, 2, f"=COUNTIF(Role_Availability!$D$4:$D$22,A{idx})").font = REG
        for d_i, r_col in enumerate(("F", "G", "H", "I", "J"), start=3):
            ws_d.cell(idx, d_i, f"=SUMIFS(Role_Availability!{r_col}$4:{r_col}$22,Role_Availability!$D$4:$D$22,$A{idx})").font = REG
        ws_d.cell(idx, 8, f"=SUM(C{idx}:G{idx})").font = BOLD
        ws_d.cell(idx, 9, f"=SUMIFS(Work_Estimates!$B$4:$B$12,Work_Estimates!$D$4:$D$12,$A{idx})").font = BOLD
        ws_d.cell(idx, 10, f"=H{idx}-I{idx}").font = BOLD
        ws_d.cell(idx, 11, f"=SUMIFS(Active_Schedule!$R$6:$R${last_r},Active_Schedule!$D$6:$D${last_r},$A{idx})").font = BOLD
        ws_d.cell(idx, 12, f"=SUMIFS(Deferred_Recovery!$O$4:$O${last_dr},Deferred_Recovery!$C$4:$C${last_dr},$A{idx})").font = BOLD
        ws_d.cell(idx, 13, f"=SUMIFS(Active_Schedule!$S$6:$S${last_r},Active_Schedule!$D$6:$D${last_r},$A{idx})+SUMIFS(Deferred_Recovery!$P$4:$P${last_dr},Deferred_Recovery!$C$4:$C${last_dr},$A{idx})").font = BOLD
        ws_d.cell(idx, 14, f"=H{idx}-K{idx}").font = BOLD
        for col in range(1, 15):
            ws_d.cell(idx, col).border = THIN
    ws_d.cell(9, 1, "TOTAL").font = BOLD
    for col in range(2, 15):
        ltr = get_column_letter(col)
        ws_d.cell(9, col, f"=SUM({ltr}4:{ltr}8)").font = BOLD
    for col in range(1, 15):
        ws_d.cell(9, col).fill = SUB_FILL
        ws_d.cell(9, col).border = THIN
    auto_widths(ws_d, [13, 8, 7, 7, 7, 7, 7, 12, 10, 10, 13, 10, 11, 12])

    # --- Sheet 8: Scope_Reconciliation (100% Formula-Derived + Honest Recovery Confirmation!) ---
    ws_sr = wb.create_sheet("Scope_Reconciliation")
    ws_sr["A1"] = "452-Hour Scope Reconciliation (Derived Live From Valid Task Rows — Zero Hardcoded Totals)"
    ws_sr["A1"].font = TITLE
    for i, h in enumerate(["Planning Item", "Skill", "Required (h)", "Feasible D1-5 (h)", "Deferred D6-8 (h)", "Uncovered (h)", "Variance (h)"], 1):
        ws_sr.cell(3, i, h)
    style_header_row(ws_sr, 3, 7)
    for idx, item in enumerate(data["work_items"], start=4):
        ws_sr.cell(idx, 1, item["item"]).font = REG
        ws_sr.cell(idx, 2, item["primary_skill"]).font = REG
        ws_sr.cell(idx, 3, f"=Work_Estimates!B{idx}").font = BOLD
        ws_sr.cell(idx, 4, f"=SUMIFS(Active_Schedule!$R$6:$R${last_r},Active_Schedule!$C$6:$C${last_r},$A{idx})").font = BOLD
        ws_sr.cell(idx, 5, f"=SUMIFS(Deferred_Recovery!$O$4:$O${last_dr},Deferred_Recovery!$B$4:$B${last_dr},$A{idx})").font = BOLD
        ws_sr.cell(idx, 6, f"=SUMIFS(Active_Schedule!$S$6:$S${last_r},Active_Schedule!$C$6:$C${last_r},$A{idx})+SUMIFS(Deferred_Recovery!$P$4:$P${last_dr},Deferred_Recovery!$B$4:$B${last_dr},$A{idx})").font = BOLD
        ws_sr.cell(idx, 7, f"=C{idx}-(D{idx}+E{idx}+F{idx})").font = BOLD
        for col in range(1, 8):
            ws_sr.cell(idx, col).border = THIN
    ws_sr.cell(13, 1, "TOTAL").font = BOLD
    for col in range(3, 8):
        ltr = get_column_letter(col)
        ws_sr.cell(13, col, f"=SUM({ltr}4:{ltr}12)").font = BOLD
    for col in range(1, 8):
        ws_sr.cell(13, col).fill = SUB_FILL
        ws_sr.cell(13, col).border = THIN
    ws_sr.cell(15, 1, "Operational Staffing Forecast Status").font = BOLD
    ws_sr.cell(15, 2, f'=IF(OR(E13>0,F13>0,Active_Schedule!B3>0,COUNTIF(Deferred_Recovery!N4:N{last_dr},"<>FEASIBLE")>0),"HOLD (Staffing Shortfall)","READY")').font = BOLD
    ws_sr.cell(16, 1, "Technical Shortfall Hours (live)").font = BOLD
    ws_sr.cell(16, 2, "=MAX(0,-Daily_Assignments!J6)").font = BOLD
    ws_sr.cell(17, 1, "Earliest Full-Scope Date (verified)").font = BOLD
    ws_sr.cell(
        17, 2,
        f'=IF(OR(F13>0,Active_Schedule!B3>0,COUNTIF(Deferred_Recovery!N4:N{last_dr},"<>FEASIBLE")>0),'
        f'IF((E13+F13)>Assumptions!B25,"UNCONFIRMED (Exceeds Day "&(Assumptions!B6+Assumptions!B23)&" cap: "&(E13+F13)&" h vs "&Assumptions!B25&" h max)",'
        f'"UNCONFIRMED (Invalid/unscheduled: "&F13&" h uncovered)"),'
        f'IF(E13>0,"Day "&MAX(Deferred_Recovery!E4:E{last_dr})&" (Week 2, scheduled)","Day "&Assumptions!B6&" (in window)"))',
    ).font = BOLD
    ws_sr.cell(18, 1, "Recovery Schedule Basis").font = BOLD
    ws_sr.cell(18, 2, '=Assumptions!B24&" named tech testers × "&Assumptions!B7&" h/day, Days "&(Assumptions!B6+1)&"-"&(Assumptions!B6+Assumptions!B23)&" (max "&Assumptions!B25&" h; assumes zero Wk2 absences)"').font = REG
    auto_widths(ws_sr, [32, 12, 14, 18, 18, 14, 14])

    # --- Sheet 9: Scenario_Comparison ---
    ws_s = wb.create_sheet("Scenario_Comparison")
    ws_s["A1"] = "Capacity & Staffing Scenario Comparison (0 / 1 / 2 Absences)"
    ws_s["A1"].font = TITLE
    for i, h in enumerate(["Scenario", "Total Avail (h)", "Full Scope (h)", "Agg Margin (h)", "Tech Avail (h)", "Tech Gap (h)", "Staffing Status"], 1):
        ws_s.cell(3, i, h)
    style_header_row(ws_s, 3, 7)
    scen = [
        ("0 absent person-days", "=Assumptions!B8", "=Work_Estimates!B13", "=B4-C4", "=20*Assumptions!B7", "=E4-Daily_Assignments!I6", '=IF(F4<0,"HOLD (-"&(-F4)&" tech h)","READY")'),
        ("1 absent person-day (STF-08)", "=Assumptions!B8-Assumptions!B7", "=Work_Estimates!B13", "=B5-C5", "=19*Assumptions!B7", "=E5-Daily_Assignments!I6", '=IF(F5<0,"HOLD (-"&(-F5)&" tech h)","READY")'),
        ("2 absent person-days (STF-08 + STF-17)", "=Assumptions!B8-2*Assumptions!B7", "=Work_Estimates!B13", "=B6-C6", "=18*Assumptions!B7", "=E6-Daily_Assignments!I6", '=IF(F6<0,"HOLD (-"&(-F6)&" tech h)","READY")'),
        ("Current Live Model", "=Role_Availability!K23", "=Work_Estimates!B13", "=B7-C7", "=Daily_Assignments!H6", "=Daily_Assignments!J6", '=Scope_Reconciliation!B15'),
    ]
    for idx, row in enumerate(scen, start=4):
        for col, val in enumerate(row, start=1):
            ws_s.cell(idx, col, val).font = REG
            ws_s.cell(idx, col).border = THIN
    auto_widths(ws_s, [38, 16, 15, 15, 15, 14, 28])

    # --- Sheet 10: Baseline_Audit_Fixtures ---
    ws_b = wb.create_sheet("Baseline_Audit_Fixtures")
    ws_b["A1"] = "Preserved Negative Audit Fixtures (Excluded From Active Totals)"
    ws_b["A1"].font = TITLE
    for i, h in enumerate(["Env ID", "Day", "Start", "End", "Person", "Status", "Finding", "Formula Check"], 1):
        ws_b.cell(3, i, h)
    style_header_row(ws_b, 3, 8)
    for off, row in enumerate([
        ("ENV-03", 2, 13.0, 17.0, "STF-09", "BOOKED", "S2-BUG-004 original double booking A"),
        ("ENV-04", 2, 13.0, 17.0, "STF-09", "BOOKED", "S2-BUG-004 original double booking B"),
    ]):
        r = 4 + off
        for c_i, val in enumerate(row, start=1):
            ws_b.cell(r, c_i, val).fill = WARN_FILL
            ws_b.cell(r, c_i).font = REG
            ws_b.cell(r, c_i).border = THIN
        ws_b.cell(r, 8, f'=IF(SUMPRODUCT(($E$4:$E$5=E{r})*($B$4:$B$5=B{r})*($F$4:$F$5="BOOKED")*($C$4:$C$5<D{r})*($D$4:$D$5>C{r}))>1,"PERSON_CONFLICT","OK")').fill = WARN_FILL
        ws_b.cell(r, 8).font = BOLD
        ws_b.cell(r, 8).border = THIN
    ws_b.cell(7, 1, "S2.1-BUG-004 Historical Gap").font = BOLD
    ws_b.cell(7, 2, "Sprint 2.1 listed 62 h vs 382 h claimed scheduled (320 h untraced gap). Fixed: all 382 h listed in Active_Schedule.").font = REG
    auto_widths(ws_b, [12, 7, 8, 8, 9, 10, 42, 20])

    # --- Sheet 11: Decision_Log ---
    ws_l = wb.create_sheet("Decision_Log")
    ws_l["A1"] = "Scripted Day 1–5 Governance Decision Log"
    ws_l["A1"].font = TITLE
    l_hdr = ["Day", "Event", "Affected Tasks", "Decision", "Owner", "Revised Forecast", "Remaining Risk"]
    for i, h in enumerate(l_hdr, 1):
        ws_l.cell(3, i, h)
    style_header_row(ws_l, 3, len(l_hdr))
    for idx, ev in enumerate(data["scripted_events"], start=4):
        for col, val in enumerate([ev["date_label"], ev["event"], ev["affected_tasks"], ev["decision"], ev["owner"], ev["revised_forecast"], ev["remaining_risk"]], start=1):
            c = ws_l.cell(idx, col, val)
            c.font = REG
            c.border = THIN
            c.alignment = Alignment(vertical="top", wrap_text=True)
        ws_l.row_dimensions[idx].height = 54
    auto_widths(ws_l, [14, 34, 28, 42, 22, 34, 30])

    # --- Sheet 12: Task_Catalog (controlled immutable work definitions) ---
    ws_tc = wb.create_sheet("Task_Catalog")
    ws_tc["A1"] = "Controlled Task Catalog (Canonical Work Definitions — Do Not Alter Per-Scenario)"
    ws_tc["A1"].font = TITLE
    tc_hdr = ["Task ID", "Period", "Work Item", "Skill", "Expected Build", "Dep RC1?", "RC2 Req?", "Requires Env?", "Canonical Hours"]
    for i, h in enumerate(tc_hdr, 1):
        ws_tc.cell(3, i, h)
    style_header_row(ws_tc, 3, len(tc_hdr))
    for off, ent in enumerate(catalog_entries):
        r = 4 + off
        for c_i, val in enumerate([ent["task_id"], ent["period"], ent["work_item"], ent["skill"], ent["expected_build"], ent["dep_rc1"], ent["rc2_req"], ent["requires_env"], ent["hours"]], start=1):
            ws_tc.cell(r, c_i, val).font = REG
            ws_tc.cell(r, c_i).border = THIN
    auto_widths(ws_tc, [12, 11, 26, 12, 14, 10, 10, 14, 15])

    # --- Sheet 13: Env_Inventory (controlled approved environment registry from spec/environments.json) ---
    ws_ei = wb.create_sheet("Env_Inventory")
    ws_ei["A1"] = "Controlled Environment Inventory (Canonical Membership & Readiness — Mirrors spec/environments.json)"
    ws_ei["A1"].font = TITLE
    ei_hdr = ["Env ID", "Name", "OS Family", "Network Mode", "Execution Mode", "Ready?"]
    for i, h in enumerate(ei_hdr, 1):
        ws_ei.cell(3, i, h)
    style_header_row(ws_ei, 3, len(ei_hdr))
    for off, env in enumerate(env_defs):
        r = 4 + off
        for c_i, val in enumerate([env["id"], env["name"], env["os_family"], env["network_mode"], env["execution_mode"], "Yes"], start=1):
            ws_ei.cell(r, c_i, val).font = REG
            ws_ei.cell(r, c_i).border = THIN
    auto_widths(ws_ei, [10, 32, 16, 18, 20, 10])

    wb.save(out_xlsx)

    excel_audit = _recalc_and_verify_with_excel(out_xlsx, len(active_rows), len(env_rows), len(deferred_rows))
    independent = audit_workbook(out_xlsx)

    verification = {
        "workbook": out_xlsx.name,
        "headcount": 19,
        "baseline_capacity_hours": 570,
        "planned_effort_hours": 452,
        "unallocated_headroom_hours": 118,
        "one_day_tech_absence_capacity_hours": 564,
        "two_day_tech_absence_capacity_hours": 558,
        "active_schedule_row_count": len(active_rows),
        "booking_row_count": len(env_rows),
        "deferred_recovery_row_count": len(deferred_rows),
        "sheets": wb.sheetnames,
        "macros_present": independent["macros_present"],
        "external_links_present": independent["external_links_present"],
        "independent_audit_valid_schedule": independent["valid_schedule"],
        "independent_audit_issues": independent["issues"],
        **excel_audit,
    }
    verification["passed"] = bool(excel_audit.get("passed")) and independent["valid_schedule"] and not independent["macros_present"] and not independent["external_links_present"]
    OUT_VERIFY.write_text(json.dumps(verification, indent=2), encoding="utf-8")

    # Export single authoritative staffing snapshot directly via independent workbook audit!
    snapshot = independent["snapshot"]
    snapshot["calculation_engine"] = excel_audit.get("engine", "Microsoft Excel COM")
    OUT_SNAPSHOT.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    return verification


def _recalc_and_verify_with_excel(xlsx_path: Path, n_active: int, n_env: int, n_dr: int) -> dict[str, Any]:
    abs_path = str(xlsx_path.resolve())
    last_e = 3 + n_env
    sum_e = last_e + 2
    last_r = 5 + n_active
    last_dr = 3 + n_dr
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false; $excel.DisplayAlerts = $false
try {{
  $ver = "Microsoft Excel $($excel.Version) COM"
  $wb = $excel.Workbooks.Open('{abs_path}')
  $excel.CalculateFullRebuild()
  $wb.Save()
  $a = $wb.Worksheets('Assumptions'); $as = $wb.Worksheets('Active_Schedule'); $e = $wb.Worksheets('Env_Bookings')
  $d = $wb.Worksheets('Daily_Assignments'); $sr = $wb.Worksheets('Scope_Reconciliation'); $b = $wb.Worksheets('Baseline_Audit_Fixtures')
  $w = $wb.Worksheets('Work_Estimates'); $dr = $wb.Worksheets('Deferred_Recovery')
  $tc05_row = 69; $tc07_row = 71; $tc17_row = 81; $to04_row = 22
  $res = @{{
    engine = $ver
    native_recalculation_performed = $true
    default_1day_abs = @{{
      baseline_cap = $a.Range('B8').Value2
      planned = $a.Range('B9').Value2
      headroom = $a.Range('B10').Value2
      revised_cap = $a.Range('B14').Value2
      revised_margin = $a.Range('B15').Value2
      tech_avail = $d.Range('H6').Value2
      tech_req = $d.Range('I6').Value2
      tech_balance = $d.Range('J6').Value2
      tech_unused_pool = $d.Range('N6').Value2
      feasible_total = $as.Range('E3').Value2
      uncovered_total = $sr.Range('F13').Value2
      deferred_total = $sr.Range('E13').Value2
      reconc_variance = $sr.Range('G13').Value2
      staffing_status = $sr.Range('B15').Value2
      earliest_full_date = $sr.Range('B17').Value2
      active_schedule_issues = $as.Range('B3').Value2
      recovery_issues = [int]($excel.WorksheetFunction.CountIf($dr.Range('N4:N{last_dr}'), '<>FEASIBLE'))
      env_conflicts = $e.Cells({sum_e}, 2).Value2
      person_conflicts = $e.Cells({sum_e}, 5).Value2
      broken_links = $e.Cells({sum_e}, 8).Value2
      s2_bug_004_a = $b.Range('H4').Value2
      s2_bug_004_b = $b.Range('H5').Value2
      tc05_eff_start_delay4 = $as.Cells($tc05_row, 14).Value2
      tc05_eff_end_delay4 = $as.Cells($tc05_row, 15).Value2
      tc07_feas_1abs = $as.Cells($tc07_row, 17).Value2
      tc17_feas = $as.Cells($tc17_row, 17).Value2
      dep_tasks_delayed = $w.Range('B15').Value2
      indep_tasks_delayed = $w.Range('B16').Value2
    }}
  }}
  # Scenario 0/0/4
  $a.Range('B11').Value2 = 0; $a.Range('B13').Value2 = 0; $a.Range('B12').Value2 = 4; $excel.CalculateFull()
  $res.scenario_0_0_4 = @{{ total_cap=$a.Range('B14').Value2; tech_avail=$d.Range('H6').Value2; tech_unused=$d.Range('N6').Value2; tech_gap=$d.Range('J6').Value2; feasible=$as.Range('E3').Value2; deferred=$sr.Range('E13').Value2; uncovered=$sr.Range('F13').Value2; recovery=$sr.Range('B17').Value2; status=$sr.Range('B15').Value2 }}
  # Scenario 1/1/4 (two absences -> 76 h outstanding > 72 h Day 8 cap -> UNCONFIRMED!)
  $a.Range('B11').Value2 = 1; $a.Range('B13').Value2 = 1; $a.Range('B12').Value2 = 4; $excel.CalculateFull()
  $res.scenario_1_1_4 = @{{ total_cap=$a.Range('B14').Value2; tech_avail=$d.Range('H6').Value2; tech_gap=$d.Range('J6').Value2; feasible=$as.Range('E3').Value2; deferred=$sr.Range('E13').Value2; uncovered=$sr.Range('F13').Value2; tc07_feas=$as.Cells($tc07_row, 17).Value2; recovery=$sr.Range('B17').Value2; status=$sr.Range('B15').Value2 }}
  # Scenario 1/0/0 (delay removed -> TSK-TC-05 Eff Start drops 13 -> 9!)
  $a.Range('B11').Value2 = 1; $a.Range('B13').Value2 = 0; $a.Range('B12').Value2 = 0; $excel.CalculateFull()
  $res.scenario_1_0_0 = @{{ total_cap=$a.Range('B14').Value2; tech_avail=$d.Range('H6').Value2; tc05_eff_start=$as.Cells($tc05_row, 14).Value2; tc05_eff_end=$as.Cells($tc05_row, 15).Value2; dep_tasks_delayed=$w.Range('B15').Value2; feasible=$as.Range('E3').Value2; status=$sr.Range('B15').Value2 }}
  # Scenario 1/0/12 (late RC1 delay -> 21-27 OUTSIDE_WORKDAY!)
  $a.Range('B12').Value2 = 12; $excel.CalculateFull()
  $res.scenario_1_0_12 = @{{ tc05_start=$as.Cells($tc05_row, 14).Value2; tc05_end=$as.Cells($tc05_row, 15).Value2; tc05_feas=$as.Cells($tc05_row, 17).Value2; issues=$as.Range('B3').Value2; uncovered=$sr.Range('F13').Value2; recovery=$sr.Range('B17').Value2 }}
  # Restore delay=4 and check RC2 unavailable (B20='No')
  $a.Range('B12').Value2 = 4; $a.Range('B20').Value2 = 'No'; $excel.CalculateFull()
  $res.scenario_rc2_unavailable = @{{ tc17_feas=$as.Cells($tc17_row, 17).Value2; issues=$as.Range('B3').Value2; uncovered=$sr.Range('F13').Value2; recovery=$sr.Range('B17').Value2 }}
  # Restore B20='Yes', check conflict injection (TSK-TO-04 -> STF-09)
  $a.Range('B20').Value2 = 'Yes'; $excel.CalculateFull()
  $as.Cells($to04_row, 5).Value2 = 'STF-09'; $excel.CalculateFull()
  $inj = $as.Range('B3').Value2
  $as.Cells($to04_row, 5).Value2 = 'STF-18'; $excel.CalculateFull()
  $rst = $as.Range('B3').Value2
  $res.conflict_injection_probe = @{{ injected_issues=$inj; restored_issues=$rst }}
  $wb.Close($false)
  $res | ConvertTo-Json -Depth 5
}} finally {{
  $excel.Quit()
  [System.Runtime.Interopservices.Marshal]::ReleaseComObject($excel) | Out-Null
}}
"""
    proc = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, check=False, timeout=90)
    if proc.returncode != 0:
        return {"engine": "unavailable", "native_recalculation_performed": False, "error": proc.stderr.strip(), "passed": False}
    out = json.loads(proc.stdout)
    d = out["default_1day_abs"]
    s0 = out["scenario_0_0_4"]
    s2 = out["scenario_1_1_4"]
    sd = out["scenario_1_0_0"]
    sl = out["scenario_1_0_12"]
    sr2 = out["scenario_rc2_unavailable"]
    ci = out["conflict_injection_probe"]
    out["passed"] = (
        d["baseline_cap"] == 570 and d["planned"] == 452 and d["revised_cap"] == 564
        and d["tech_avail"] == 114 and d["tech_req"] == 184 and d["tech_balance"] == -70
        and d["feasible_total"] == 382 and d["deferred_total"] == 70 and d["uncovered_total"] == 0 and d["reconc_variance"] == 0
        and d["active_schedule_issues"] == 0 and d["recovery_issues"] == 0
        and d["env_conflicts"] == 0 and d["person_conflicts"] == 0 and d["broken_links"] == 0
        and d["s2_bug_004_a"] == "PERSON_CONFLICT" and d["s2_bug_004_b"] == "PERSON_CONFLICT"
        and d["tc05_eff_start_delay4"] == 13 and d["tc05_eff_end_delay4"] == 19 and d["tc07_feas_1abs"] == "FEASIBLE"
        and "Day 8" in str(d["earliest_full_date"])
        and s0["total_cap"] == 570 and s0["tech_avail"] == 120 and s0["tech_unused"] == 6 and s0["tech_gap"] == -64
        and s2["total_cap"] == 558 and s2["tech_avail"] == 108 and s2["tech_gap"] == -76
        and s2["tc07_feas"] == "INFEASIBLE_ABSENT" and s2["feasible"] == 376 and s2["uncovered"] == 6
        and str(s2["recovery"]).startswith("UNCONFIRMED")
        and sd["tc05_eff_start"] == 9 and sd["tc05_eff_end"] == 15 and sd["dep_tasks_delayed"] == 0
        and sl["tc05_feas"] == "OUTSIDE_WORKDAY" and sl["uncovered"] > 0 and str(sl["recovery"]).startswith("UNCONFIRMED")
        and sr2["tc17_feas"] == "BUILD_PREREQ_MISSING" and sr2["uncovered"] > 0 and str(sr2["recovery"]).startswith("UNCONFIRMED")
        and ci["injected_issues"] >= 2 and ci["restored_issues"] == 0
    )
    return out


if __name__ == "__main__":
    result = build_workbook()
    print(json.dumps(result, indent=2))
    if not result["passed"]:
        raise SystemExit(1)
