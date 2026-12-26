"""Independent audit, reconciliation, and snapshot export for capacity_plan.xlsx (S3A-BUG-004 & S3A-BUG-005).

Validates every row in Active_Schedule, Env_Bookings, and Deferred_Recovery directly
from the workbook without trusting cached summary cells or previously exported JSON.
Reconciles all 9 work items and 5 skill pools, enforces qualification, booking parity,
daily capacity, workday bounds, build prerequisites, and recovery confirmation.
"""
from __future__ import annotations

import hashlib
import json
import math
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import openpyxl

REQUIRED_XLSX_SHEETS = (
    "Assumptions",
    "Role_Availability",
    "Work_Estimates",
    "Active_Schedule",
    "Env_Bookings",
    "Deferred_Recovery",
    "Daily_Assignments",
    "Scope_Reconciliation",
    "Scenario_Comparison",
    "Baseline_Audit_Fixtures",
    "Decision_Log",
    "Task_Catalog",
    "Env_Inventory",
)

SKILLS = ("lead", "functional", "technical", "testops", "automation")
ACTIVE_BOOKING_STATUS = "BOOKED"
INACTIVE_BOOKING_STATUSES = frozenset({"CANCELLED", "RELEASED", "INACTIVE", "VOID"})
CATALOG_DEFAULT_PATH = Path(__file__).resolve().parent / "task_definitions.json"
ENV_INVENTORY_DEFAULT_PATH = Path(__file__).resolve().parent.parent / "spec" / "environments.json"


def _load_env_inventory(xlsx_path: Path) -> dict[str, dict[str, Any]]:
    candidates = [xlsx_path.parent.parent / "spec" / "environments.json", ENV_INVENTORY_DEFAULT_PATH]
    for p in candidates:
        if p.exists():
            doc = json.loads(p.read_text(encoding="utf-8"))
            return {e["id"]: e for e in doc.get("environments", []) if isinstance(e, dict) and e.get("id")}
    return {}


def _load_task_catalog(xlsx_path: Path) -> dict[str, dict[str, Any]]:
    candidates = [xlsx_path.parent / "task_definitions.json", CATALOG_DEFAULT_PATH]
    for p in candidates:
        if p.exists():
            doc = json.loads(p.read_text(encoding="utf-8"))
            return {t["task_id"]: t for t in doc.get("tasks", []) if isinstance(t, dict) and t.get("task_id")}
    return {}


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _num(v: Any) -> float | None:
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) else None
    try:
        fv = float(str(v).strip())
        return fv if math.isfinite(fv) else None
    except Exception:
        return None


def _norm_str(v: Any) -> str:
    return "" if v is None else str(v).strip()


def _intervals_overlap(s1: float, e1: float, s2: float, e2: float) -> bool:
    """Half-open interval overlap [s1, e1) vs [s2, e2). Adjacent slots do NOT overlap."""
    return s1 < e2 and e1 > s2


def _fmt_int_if_whole(v: float) -> int | float:
    return int(round(v)) if abs(v - round(v)) < 1e-9 else round(v, 2)


def audit_workbook(xlsx_path: Path) -> dict[str, Any]:
    """Independently parse and validate an Excel capacity workbook."""
    issues: list[dict[str, Any]] = []
    if not xlsx_path.exists():
        return {"valid_structure": False, "issues": [{"code": "WORKBOOK_MISSING", "scope": "file", "message": f"{xlsx_path} missing"}], "snapshot": None}

    macros_present = False
    external_links_present = False
    try:
        with zipfile.ZipFile(xlsx_path, "r") as zf:
            names = zf.namelist()
            if any("vbaproject" in n.lower() for n in names):
                macros_present = True
                issues.append({"code": "MACROS_PRESENT", "scope": "file", "message": "Workbook contains vbaProject macros."})
            if any("externallinks" in n.lower() for n in names):
                external_links_present = True
                issues.append({"code": "EXTERNAL_LINKS_PRESENT", "scope": "file", "message": "Workbook contains externalLinks."})
    except Exception as exc:
        return {"valid_structure": False, "issues": [{"code": "INVALID_XLSX", "scope": "file", "message": str(exc)}], "snapshot": None}

    wb_val = openpyxl.load_workbook(xlsx_path, data_only=True)
    wb_frm = openpyxl.load_workbook(xlsx_path, data_only=False)
    missing_sheets = [s for s in REQUIRED_XLSX_SHEETS if s not in wb_val.sheetnames]
    if missing_sheets:
        issues.append({"code": "MISSING_SHEETS", "scope": "structure", "message": f"Missing required sheets: {missing_sheets}"})
        return {"valid_structure": False, "issues": issues, "snapshot": None}

    ws_a = wb_val["Assumptions"]
    headcount = int(_num(ws_a["B5"].value) or 19)
    eval_days = int(_num(ws_a["B6"].value) or 5)
    hrs_per_day = float(_num(ws_a["B7"].value) or 6.0)
    stf08_abs = int(_num(ws_a["B11"].value) or 0)
    rc1_delay_h = float(_num(ws_a["B12"].value) or 0.0)
    stf17_abs = int(_num(ws_a["B13"].value) or 0)
    workday_start = float(_num(ws_a["B17"].value) if _num(ws_a["B17"].value) is not None else 9.0)
    workday_end = float(_num(ws_a["B18"].value) if _num(ws_a["B18"].value) is not None else 19.0)
    rc1_base_start = float(_num(ws_a["B19"].value) if _num(ws_a["B19"].value) is not None else 9.0)
    rc2_avail_raw = _norm_str(ws_a["B20"].value) or "Yes"
    rc2_available = rc2_avail_raw.lower() == "yes"
    rc2_delivery_day = int(_num(ws_a["B21"].value) if _num(ws_a["B21"].value) is not None else 5)
    rc2_delivery_start = float(_num(ws_a["B22"].value) if _num(ws_a["B22"].value) is not None else 9.0)
    recovery_days = int(_num(ws_a["B23"].value) if _num(ws_a["B23"].value) is not None else 3)
    recovery_tech_testers = int(_num(ws_a["B24"].value) if _num(ws_a["B24"].value) is not None else 4)
    recovery_cap_h = recovery_days * recovery_tech_testers * hrs_per_day

    # 1. Read Role_Availability (read ACTUAL daily cells so literal overrides like J11=0 are honored!)
    ws_r = wb_val["Role_Availability"]
    staff_dir: dict[str, dict[str, Any]] = {}
    pool_avail_5d: dict[str, float] = {s: 0.0 for s in SKILLS}
    availability_issues: list[dict[str, Any]] = []
    for r in range(4, 23):
        sid = _norm_str(ws_r.cell(r, 1).value)
        if not sid:
            continue
        role_name = _norm_str(ws_r.cell(r, 2).value)
        squad = _norm_str(ws_r.cell(r, 3).value)
        skill = _norm_str(ws_r.cell(r, 4).value)
        if sid == "STF-08":
            d2_abs = max(0, min(1, stf08_abs))
        elif sid == "STF-17":
            d2_abs = max(0, min(1, stf17_abs))
        else:
            d2_abs = max(0, min(1, int(_num(ws_r.cell(r, 5).value) or 0)))
        days_avail: dict[int, float] = {}
        ws_r_frm = wb_frm["Role_Availability"]
        for d in range(1, eval_days + 1):
            expected_d = max(0.0, hrs_per_day - d2_abs * hrs_per_day) if d == 2 else hrs_per_day
            cell_v = _num(ws_r.cell(r, 5 + d).value)
            frm_v = ws_r_frm.cell(r, 5 + d).value
            if cell_v is not None:
                # Honor actual numeric cell value when present (e.g. Role_Availability!J11=0 override!)
                days_avail[d] = max(0.0, cell_v)
            elif frm_v is None or (isinstance(frm_v, str) and not frm_v.strip()):
                # Blank/cleared cell evaluates as 0 in Excel numeric formulas
                days_avail[d] = 0.0
            else:
                # Uncached formula before Excel recalc: compute expected from Assumptions
                days_avail[d] = expected_d
            if abs(days_avail[d] - expected_d) > 1e-6:
                availability_issues.append({
                    "code": "AVAILABILITY_OVERRIDE",
                    "scope": "Role_Availability",
                    "id": sid,
                    "message": f"{sid} Day {d} cell value {days_avail[d]:g} h differs from assumption {expected_d:g} h (actual cell value honored).",
                })
        eff_abs_days = sum(1 for d in range(1, eval_days + 1) if days_avail[d] <= 0.0)
        staff_dir[sid] = {"id": sid, "role": role_name, "squad": squad, "skill": skill, "days": days_avail, "d2_abs": d2_abs, "abs_days": eff_abs_days}
        if skill in pool_avail_5d:
            pool_avail_5d[skill] += sum(days_avail.values())

    # 1b. Load immutable controlled task definitions & check Task_Catalog sheet integrity
    task_catalog = _load_task_catalog(xlsx_path)
    ws_tc = wb_val["Task_Catalog"]
    sheet_catalog_ids: set[str] = set()
    for r in range(4, ws_tc.max_row + 1):
        ctid = _norm_str(ws_tc.cell(r, 1).value)
        if not ctid:
            continue
        sheet_catalog_ids.add(ctid)
        ref = task_catalog.get(ctid)
        if ref is None:
            issues.append({"code": "CATALOG_TAMPERED", "scope": "Task_Catalog", "id": ctid, "message": f"Unexpected Task_Catalog entry '{ctid}'."})
        else:
            checks = [
                ("period", _norm_str(ws_tc.cell(r, 2).value)),
                ("work_item", _norm_str(ws_tc.cell(r, 3).value)),
                ("skill", _norm_str(ws_tc.cell(r, 4).value)),
                ("expected_build", _norm_str(ws_tc.cell(r, 5).value)),
                ("dep_rc1", _norm_str(ws_tc.cell(r, 6).value)),
                ("rc2_req", _norm_str(ws_tc.cell(r, 7).value)),
                ("requires_env", _norm_str(ws_tc.cell(r, 8).value)),
            ]
            for fld, obs in checks:
                if obs != _norm_str(ref.get(fld)):
                    issues.append({"code": "CATALOG_TAMPERED", "scope": "Task_Catalog", "id": ctid, "message": f"Task_Catalog {ctid}.{fld}='{obs}' != reference '{ref.get(fld)}'."})
            obs_h = _num(ws_tc.cell(r, 9).value)
            if obs_h is None or abs(obs_h - float(ref["hours"])) > 1e-6:
                issues.append({"code": "CATALOG_TAMPERED", "scope": "Task_Catalog", "id": ctid, "message": f"Task_Catalog {ctid}.hours={obs_h!r} != reference {ref['hours']}."})
    if task_catalog and sheet_catalog_ids != set(task_catalog.keys()):
        missing_cat = sorted(set(task_catalog.keys()) - sheet_catalog_ids)
        if missing_cat:
            issues.append({"code": "CATALOG_TAMPERED", "scope": "Task_Catalog", "message": f"Missing Task_Catalog entries: {missing_cat[:10]}"})

    # 1c. Load controlled environment inventory & check Env_Inventory sheet integrity
    env_defs = _load_env_inventory(xlsx_path)
    ws_ei = wb_val["Env_Inventory"]
    sheet_env_ready: dict[str, bool] = {}
    for r in range(4, ws_ei.max_row + 1):
        eid = _norm_str(ws_ei.cell(r, 1).value)
        if not eid:
            continue
        ready_s = _norm_str(ws_ei.cell(r, 6).value)
        sheet_env_ready[eid] = ready_s.lower() == "yes"
        ref_e = env_defs.get(eid)
        if ref_e is None:
            issues.append({"code": "ENV_INVENTORY_TAMPERED", "scope": "Env_Inventory", "id": eid, "cell": f"Env_Inventory!A{r}", "message": f"Unexpected Env_Inventory entry '{eid}'."})
        else:
            for fld, obs in (
                ("os_family", _norm_str(ws_ei.cell(r, 3).value)),
                ("network_mode", _norm_str(ws_ei.cell(r, 4).value)),
                ("execution_mode", _norm_str(ws_ei.cell(r, 5).value)),
            ):
                if obs != _norm_str(ref_e.get(fld)):
                    issues.append({"code": "ENV_INVENTORY_TAMPERED", "scope": "Env_Inventory", "id": eid, "cell": f"Env_Inventory!A{r}", "message": f"Env_Inventory {eid}.{fld}='{obs}' != reference '{ref_e.get(fld)}'."})
    if env_defs and set(sheet_env_ready.keys()) != set(env_defs.keys()):
        missing_envs = sorted(set(env_defs.keys()) - set(sheet_env_ready.keys()))
        if missing_envs:
            issues.append({"code": "ENV_INVENTORY_TAMPERED", "scope": "Env_Inventory", "message": f"Missing Env_Inventory entries: {missing_envs}"})

    def _is_valid_ready_env(eid: str) -> bool:
        if not eid or eid.upper() == "DESK":
            return False
        if env_defs and eid not in env_defs:
            return False
        if eid not in sheet_env_ready or not sheet_env_ready[eid]:
            return False
        return True

    baseline_cap = headcount * eval_days * hrs_per_day
    revised_cap = sum(pool_avail_5d.values())

    # 2. Read Work_Estimates (9 planning items)
    ws_w = wb_val["Work_Estimates"]
    work_items: dict[str, dict[str, Any]] = {}
    pool_req: dict[str, float] = {s: 0.0 for s in SKILLS}
    for r in range(4, ws_w.max_row + 1):
        name = _norm_str(ws_w.cell(r, 1).value)
        if not name or name.lower().startswith("total"):
            break
        hrs = _num(ws_w.cell(r, 2).value) or 0.0
        sk = _norm_str(ws_w.cell(r, 4).value)
        work_items[name] = {"item": name, "required": hrs, "skill": sk}
        if sk in pool_req:
            pool_req[sk] += hrs
    planned_effort = sum(w["required"] for w in work_items.values())

    # 3. Read Env_Bookings (raw table before cross-checking Active_Schedule)
    ws_e = wb_val["Env_Bookings"]
    bookings: list[dict[str, Any]] = []
    bookings_by_id: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in range(4, ws_e.max_row + 1):
        bid = _norm_str(ws_e.cell(r, 1).value)
        if not bid or bid.lower().startswith("active env conflicts"):
            break
        b_row = {
            "row": r,
            "booking_id": bid,
            "task_id": _norm_str(ws_e.cell(r, 2).value),
            "env_id": _norm_str(ws_e.cell(r, 3).value),
            "day": int(_num(ws_e.cell(r, 4).value)) if _num(ws_e.cell(r, 4).value) is not None else None,
            "eff_start": _num(ws_e.cell(r, 5).value),
            "eff_end": _num(ws_e.cell(r, 6).value),
            "staff_id": _norm_str(ws_e.cell(r, 7).value),
            "status": _norm_str(ws_e.cell(r, 8).value),
        }
        bookings.append(b_row)
        bookings_by_id[bid].append(b_row)

    # Check duplicate booking IDs
    booking_issues: list[dict[str, Any]] = []
    for bid, group in sorted(bookings_by_id.items()):
        if len(group) > 1:
            booking_issues.append({
                "code": "DUPLICATE_BOOKING_ID",
                "scope": "Env_Bookings",
                "id": bid,
                "message": f"Duplicate booking ID '{bid}' appears {len(group)} times (rows {[g['row'] for g in group]}).",
            })

    # 4. Read Active_Schedule & independently compute effective intervals
    ws_as = wb_val["Active_Schedule"]
    active_rows: list[dict[str, Any]] = []
    for r in range(6, ws_as.max_row + 1):
        tid = _norm_str(ws_as.cell(r, 1).value)
        item = _norm_str(ws_as.cell(r, 3).value)
        if not tid and not item:
            continue
        bid = _norm_str(ws_as.cell(r, 2).value)
        skill = _norm_str(ws_as.cell(r, 4).value)
        staff_id = _norm_str(ws_as.cell(r, 5).value)
        day_num = int(_num(ws_as.cell(r, 6).value)) if _num(ws_as.cell(r, 6).value) is not None else None
        plan_start = _num(ws_as.cell(r, 7).value)
        plan_end = _num(ws_as.cell(r, 8).value)
        env_id = _norm_str(ws_as.cell(r, 9).value)
        build = _norm_str(ws_as.cell(r, 10).value)
        hours = _num(ws_as.cell(r, 11).value) or 0.0
        dep_rc1 = _norm_str(ws_as.cell(r, 12).value)
        rc2_req = _norm_str(ws_as.cell(r, 13).value)

        # Recompute eff_start / eff_end using controlled catalog flags when available (prevents flag spoofing!)
        cat = task_catalog.get(tid)
        eff_dep_rc1 = _norm_str(cat["dep_rc1"]) if cat else dep_rc1
        eff_rc2_req = _norm_str(cat["rc2_req"]) if cat else rc2_req
        eff_start = plan_start
        if eff_start is not None and day_num is not None:
            if day_num == 2 and eff_dep_rc1.lower() == "yes":
                eff_start = max(plan_start, rc1_base_start + rc1_delay_h)
            elif eff_rc2_req.lower() == "yes" and day_num == rc2_delivery_day:
                eff_start = max(plan_start, rc2_delivery_start)
        eff_end = (eff_start + hours) if eff_start is not None else None

        active_rows.append({
            "row": r,
            "task_id": tid,
            "booking_id": bid,
            "work_item": item,
            "skill": skill,
            "staff_id": staff_id,
            "day": day_num,
            "plan_start": plan_start,
            "plan_end": plan_end,
            "env_id": env_id,
            "build": build,
            "hours": hours,
            "dep_rc1": dep_rc1,
            "rc2_req": rc2_req,
            "eff_start": eff_start,
            "eff_end": eff_end,
            "cached_feasibility": _norm_str(ws_as.cell(r, 17).value),
            "cached_feasible_h": _num(ws_as.cell(r, 18).value),
        })

    # 5. Read Deferred_Recovery
    ws_dr = wb_val["Deferred_Recovery"]
    recovery_rows: list[dict[str, Any]] = []
    for r in range(4, ws_dr.max_row + 1):
        tid = _norm_str(ws_dr.cell(r, 1).value)
        if not tid or tid.upper().startswith("TOTAL"):
            break
        recovery_rows.append({
            "row": r,
            "task_id": tid,
            "work_item": _norm_str(ws_dr.cell(r, 2).value),
            "skill": _norm_str(ws_dr.cell(r, 3).value),
            "staff_id": _norm_str(ws_dr.cell(r, 4).value),
            "day": int(_num(ws_dr.cell(r, 5).value)) if _num(ws_dr.cell(r, 5).value) is not None else None,
            "label": _norm_str(ws_dr.cell(r, 6).value),
            "start": _num(ws_dr.cell(r, 7).value),
            "end": _num(ws_dr.cell(r, 8).value),
            "hours": _num(ws_dr.cell(r, 9).value) or 0.0,
            "env_id": _norm_str(ws_dr.cell(r, 10).value),
            "owner": _norm_str(ws_dr.cell(r, 11).value),
            "reason": _norm_str(ws_dr.cell(r, 12).value),
            "cached_feasibility": _norm_str(ws_dr.cell(r, 14).value),
        })

    # 6. Validate Active_Schedule rows independently
    all_task_ids: dict[str, list[str]] = defaultdict(list)
    for row in active_rows:
        if row["task_id"]:
            all_task_ids[row["task_id"]].append(f"Active_Schedule!A{row['row']}")
    for row in recovery_rows:
        if row["task_id"]:
            all_task_ids[row["task_id"]].append(f"Deferred_Recovery!A{row['row']}")

    active_row_issues: dict[int, list[dict[str, Any]]] = defaultdict(list)
    active_load_by_staff_day: dict[tuple[str, int], float] = defaultdict(float)
    for row in active_rows:
        if row["staff_id"] and row["day"] is not None:
            active_load_by_staff_day[(row["staff_id"], row["day"])] += row["hours"]

    referenced_booking_ids: set[str] = set()
    active_by_task_id: dict[str, dict[str, Any]] = {}

    for row in active_rows:
        r = row["row"]
        tid = row["task_id"]
        if not tid:
            active_row_issues[r].append({"code": "MISSING_TASK_ID", "scope": "Active_Schedule", "row": r, "message": f"Row {r} missing Task ID."})
        elif len(all_task_ids[tid]) > 1:
            active_row_issues[r].append({"code": "DUPLICATE_TASK_ID", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"Duplicate Task ID '{tid}' found at {all_task_ids[tid]}."})
        else:
            active_by_task_id[tid] = row

        # Validate row against controlled immutable Task_Catalog definition!
        cat = task_catalog.get(tid)
        if task_catalog and cat is None:
            active_row_issues[r].append({"code": "CATALOG_MISMATCH", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: unknown task ID not in controlled Task_Catalog."})
        elif cat is not None:
            cat_errs = []
            if cat["period"] != "active":
                cat_errs.append(f"period '{cat['period']}' != 'active'")
            if row["work_item"] != cat["work_item"]:
                cat_errs.append(f"work_item '{row['work_item']}' != '{cat['work_item']}'")
            if row["skill"] != cat["skill"]:
                cat_errs.append(f"skill '{row['skill']}' != '{cat['skill']}'")
            if row["build"] != cat["expected_build"]:
                cat_errs.append(f"build '{row['build']}' != '{cat['expected_build']}'")
            if row["dep_rc1"] != cat["dep_rc1"]:
                cat_errs.append(f"dep_rc1 '{row['dep_rc1']}' != '{cat['dep_rc1']}'")
            if row["rc2_req"] != cat["rc2_req"]:
                cat_errs.append(f"rc2_req '{row['rc2_req']}' != '{cat['rc2_req']}'")
            if abs(row["hours"] - float(cat["hours"])) > 1e-6:
                cat_errs.append(f"hours {row['hours']} != {cat['hours']}")
            if cat_errs:
                active_row_issues[r].append({"code": "CATALOG_MISMATCH", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: Task_Catalog mismatch: " + "; ".join(cat_errs)})

        sid = row["staff_id"]
        staff = staff_dir.get(sid)
        if not staff:
            active_row_issues[r].append({"code": "UNKNOWN_STAFF_ID", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: unknown staff ID '{sid}'."})
        elif staff["skill"] != (cat["skill"] if cat else row["skill"]):
            active_row_issues[r].append({"code": "SKILL_MISMATCH", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: {sid} has skill '{staff['skill']}', task requires '{cat['skill'] if cat else row['skill']}'."})

        day = row["day"]
        avail = 0.0
        if day is None or day < 1 or day > eval_days:
            active_row_issues[r].append({"code": "INVALID_DAY", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: invalid day {day!r}."})
        elif staff:
            avail = staff["days"].get(day, 0.0)
            if avail <= 0:
                active_row_issues[r].append({"code": "INFEASIBLE_ABSENT", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: {sid} unavailable (0 h) on Day {day}."})

        es, ee, hrs = row["eff_start"], row["eff_end"], row["hours"]
        ps, pe = row["plan_start"], row["plan_end"]
        if hrs <= 0 or es is None or ee is None or ee <= es or ps is None or pe is None or pe <= ps or abs((pe - ps) - hrs) > 1e-6:
            active_row_issues[r].append({"code": "INVALID_TIME_INTERVAL", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: invalid interval plan=[{ps}, {pe}] eff=[{es}, {ee}] / hours={hrs}."})
        else:
            if es < workday_start or ee > workday_end or ee > 24.0:
                active_row_issues[r].append({"code": "OUTSIDE_WORKDAY", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: interval {es:g}-{ee:g} outside valid shift {workday_start:g}-{workday_end:g}."})

        eff_rc2 = (cat["rc2_req"] if cat else row["rc2_req"]).lower() == "yes"
        if eff_rc2:
            if not rc2_available:
                active_row_issues[r].append({"code": "BUILD_PREREQ_MISSING", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: requires 2.1.0-rc2 but RC2 is unavailable."})
            elif day is not None and (day < rc2_delivery_day or (day == rc2_delivery_day and es is not None and es < rc2_delivery_start)):
                active_row_issues[r].append({"code": "BUILD_PREREQ_MISSING", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: requires 2.1.0-rc2 (Day {rc2_delivery_day} {rc2_delivery_start:g}:00+), scheduled Day {day} {es:g}:00."})
            elif row["build"] != "2.1.0-rc2":
                active_row_issues[r].append({"code": "BUILD_PREREQ_MISSING", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: requires build '2.1.0-rc2', assigned '{row['build']}'."})

        if staff and day is not None and avail > 0 and active_load_by_staff_day[(sid, day)] > avail + 1e-9:
            active_row_issues[r].append({"code": "OVERALLOCATED_DAY", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: {sid} assigned {active_load_by_staff_day[(sid, day)]:g} h > {avail:g} h available on Day {day}."})

        # Bidirectional booking validation & approved environment inventory membership
        env = row["env_id"]
        bid = row["booking_id"]
        if env != "DESK":
            if not _is_valid_ready_env(env):
                active_row_issues[r].append({"code": "INVALID_ENV_ID", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: environment '{env}' is not an approved ready environment in Env_Inventory/environments.json."})
            if not bid or bid.upper() == "N/A":
                active_row_issues[r].append({"code": "MISSING_REQUIRED_BOOKING", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: environment '{env}' requires a valid Booking ID."})
            else:
                referenced_booking_ids.add(bid)
                group = bookings_by_id.get(bid, [])
                if len(group) != 1:
                    active_row_issues[r].append({"code": "BOOKING_MISMATCH", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: Booking ID '{bid}' matched {len(group)} rows in Env_Bookings (expected 1)."})
                else:
                    b = group[0]
                    mismatches = []
                    if b["task_id"] != tid:
                        mismatches.append(f"task_id '{b['task_id']}' != '{tid}'")
                    if b["env_id"] != env:
                        mismatches.append(f"env_id '{b['env_id']}' != '{env}'")
                    if b["day"] != day:
                        mismatches.append(f"day {b['day']!r} != {day!r}")
                    if b["staff_id"] != sid:
                        mismatches.append(f"staff_id '{b['staff_id']}' != '{sid}'")
                    if b["eff_start"] is None or es is None or abs(b["eff_start"] - es) > 1e-6:
                        mismatches.append(f"eff_start {b['eff_start']!r} != {es!r}")
                    if b["eff_end"] is None or ee is None or abs(b["eff_end"] - ee) > 1e-6:
                        mismatches.append(f"eff_end {b['eff_end']!r} != {ee!r}")
                    if b["status"].upper() != ACTIVE_BOOKING_STATUS:
                        mismatches.append(f"booking status '{b['status']}' != '{ACTIVE_BOOKING_STATUS}'")
                    if mismatches:
                        active_row_issues[r].append({"code": "BOOKING_MISMATCH", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid} ({bid}): " + "; ".join(mismatches)})
        elif bid and bid.upper() != "N/A":
            active_row_issues[r].append({"code": "UNEXPECTED_BOOKING_ON_DESK", "scope": "Active_Schedule", "row": r, "id": tid, "message": f"{tid}: DESK task should not reserve Booking ID '{bid}'."})

    # Pairwise overlap checks on Active_Schedule (person & env)
    for i in range(len(active_rows)):
        a = active_rows[i]
        if a["eff_start"] is None or a["eff_end"] is None or a["day"] is None:
            continue
        for j in range(i + 1, len(active_rows)):
            b = active_rows[j]
            if b["eff_start"] is None or b["eff_end"] is None or b["day"] != a["day"]:
                continue
            if not _intervals_overlap(a["eff_start"], a["eff_end"], b["eff_start"], b["eff_end"]):
                continue
            if a["env_id"] != "DESK" and a["env_id"] == b["env_id"]:
                msg = f"Env overlap on {a['env_id']} Day {a['day']}: {a['task_id']} ({a['eff_start']:g}-{a['eff_end']:g}) vs {b['task_id']} ({b['eff_start']:g}-{b['eff_end']:g})."
                active_row_issues[a["row"]].append({"code": "ENV_OVERLAP_CONFLICT", "scope": "Active_Schedule", "row": a["row"], "id": a["task_id"], "message": msg})
                active_row_issues[b["row"]].append({"code": "ENV_OVERLAP_CONFLICT", "scope": "Active_Schedule", "row": b["row"], "id": b["task_id"], "message": msg})
            if a["staff_id"] and a["staff_id"] == b["staff_id"]:
                msg = f"Person overlap for {a['staff_id']} Day {a['day']}: {a['task_id']} ({a['env_id']} {a['eff_start']:g}-{a['eff_end']:g}) vs {b['task_id']} ({b['env_id']} {b['eff_start']:g}-{b['eff_end']:g})."
                active_row_issues[a["row"]].append({"code": "PERSON_CONFLICT", "scope": "Active_Schedule", "row": a["row"], "id": a["task_id"], "message": msg})
                active_row_issues[b["row"]].append({"code": "PERSON_CONFLICT", "scope": "Active_Schedule", "row": b["row"], "id": b["task_id"], "message": msg})

    # Orphan bookings in Env_Bookings
    for b in bookings:
        if b["booking_id"] not in referenced_booking_ids:
            booking_issues.append({
                "code": "ORPHAN_BOOKING",
                "scope": "Env_Bookings",
                "id": b["booking_id"],
                "message": f"Booking '{b['booking_id']}' (task '{b['task_id']}') is not referenced by any Active_Schedule row.",
            })

    # 7. Validate Deferred_Recovery rows independently
    rec_row_issues: dict[int, list[dict[str, Any]]] = defaultdict(list)
    rec_load_by_staff_day: dict[tuple[str, int], float] = defaultdict(float)
    for row in recovery_rows:
        if row["staff_id"] and row["day"] is not None:
            rec_load_by_staff_day[(row["staff_id"], row["day"])] += row["hours"]

    for row in recovery_rows:
        r = row["row"]
        tid = row["task_id"]
        if len(all_task_ids[tid]) > 1:
            rec_row_issues[r].append({"code": "DUPLICATE_TASK_ID", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"Duplicate Task ID '{tid}' found at {all_task_ids[tid]}."})
        cat = task_catalog.get(tid)
        if task_catalog and cat is None:
            rec_row_issues[r].append({"code": "CATALOG_MISMATCH", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: unknown recovery task ID not in controlled Task_Catalog."})
        elif cat is not None:
            rc_errs = []
            if cat["period"] != "recovery":
                rc_errs.append(f"period '{cat['period']}' != 'recovery'")
            if row["work_item"] != cat["work_item"]:
                rc_errs.append(f"work_item '{row['work_item']}' != '{cat['work_item']}'")
            if row["skill"] != cat["skill"]:
                rc_errs.append(f"skill '{row['skill']}' != '{cat['skill']}'")
            if abs(row["hours"] - float(cat["hours"])) > 1e-6:
                rc_errs.append(f"hours {row['hours']} != {cat['hours']}")
            if rc_errs:
                rec_row_issues[r].append({"code": "CATALOG_MISMATCH", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: Task_Catalog mismatch: " + "; ".join(rc_errs)})
        sid = row["staff_id"]
        staff = staff_dir.get(sid)
        req_sk = cat["skill"] if cat else row["skill"]
        if not staff:
            rec_row_issues[r].append({"code": "UNKNOWN_STAFF_ID", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: unknown staff ID '{sid}'."})
        elif staff["skill"] != req_sk:
            rec_row_issues[r].append({"code": "SKILL_MISMATCH", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: {sid} has skill '{staff['skill']}', recovery task requires '{req_sk}'."})
        max_rec_day = eval_days + recovery_days
        if row["day"] is None or row["day"] <= eval_days or row["day"] > max_rec_day:
            rec_row_issues[r].append({"code": "INVALID_RECOVERY_DAY", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: recovery day {row['day']!r} outside Days {eval_days + 1}–{max_rec_day}."})
        req_env = (cat["requires_env"] == "Yes") if cat else True
        if req_env and not _is_valid_ready_env(row["env_id"]):
            rec_row_issues[r].append({"code": "INVALID_RECOVERY_ENV", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: recovery environment '{row['env_id']}' is not an approved ready environment in Env_Inventory/environments.json."})
        s, e, hrs = row["start"], row["end"], row["hours"]
        if hrs <= 0 or s is None or e is None or e <= s or abs((e - s) - hrs) > 1e-6:
            rec_row_issues[r].append({"code": "INVALID_TIME_INTERVAL", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: invalid interval [{s}, {e}] / hours={hrs}."})
        elif s < workday_start or e > workday_end or e > 24.0:
            rec_row_issues[r].append({"code": "OUTSIDE_WORKDAY", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: interval {s:g}-{e:g} outside valid shift {workday_start:g}-{workday_end:g}."})
        rec_rc2 = (cat["rc2_req"] == "Yes") if cat else (row["work_item"] == "Fix verification")
        if rec_rc2:
            if not rc2_available:
                rec_row_issues[r].append({"code": "BUILD_PREREQ_MISSING", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: Fix verification requires RC2 build availability."})
            elif row["day"] is not None and (row["day"] < rc2_delivery_day or (row["day"] == rc2_delivery_day and s is not None and s < rc2_delivery_start)):
                rec_row_issues[r].append({"code": "BUILD_PREREQ_MISSING", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: scheduled Day {row['day']} {s:g}:00 before RC2 delivery instant Day {rc2_delivery_day} {rc2_delivery_start:g}:00."})
        if sid and row["day"] is not None and rec_load_by_staff_day[(sid, row["day"])] > hrs_per_day + 1e-9:
            rec_row_issues[r].append({"code": "OVERALLOCATED_DAY", "scope": "Deferred_Recovery", "row": r, "id": tid, "message": f"{tid}: {sid} scheduled {rec_load_by_staff_day[(sid, row['day'])]:g} h > {hrs_per_day:g} h/day on Day {row['day']}."})

    for i in range(len(recovery_rows)):
        a = recovery_rows[i]
        if a["start"] is None or a["end"] is None or a["day"] is None:
            continue
        for j in range(i + 1, len(recovery_rows)):
            b = recovery_rows[j]
            if b["start"] is None or b["end"] is None or b["day"] != a["day"]:
                continue
            if not _intervals_overlap(a["start"], a["end"], b["start"], b["end"]):
                continue
            if a["env_id"] != "DESK" and a["env_id"] == b["env_id"]:
                msg = f"Recovery env overlap on {a['env_id']} Day {a['day']}: {a['task_id']} vs {b['task_id']}."
                rec_row_issues[a["row"]].append({"code": "ENV_OVERLAP_CONFLICT", "scope": "Deferred_Recovery", "row": a["row"], "id": a["task_id"], "message": msg})
                rec_row_issues[b["row"]].append({"code": "ENV_OVERLAP_CONFLICT", "scope": "Deferred_Recovery", "row": b["row"], "id": b["task_id"], "message": msg})
            if a["staff_id"] and a["staff_id"] == b["staff_id"]:
                msg = f"Recovery person overlap for {a['staff_id']} Day {a['day']}: {a['task_id']} vs {b['task_id']}."
                rec_row_issues[a["row"]].append({"code": "PERSON_CONFLICT", "scope": "Deferred_Recovery", "row": a["row"], "id": a["task_id"], "message": msg})
                rec_row_issues[b["row"]].append({"code": "PERSON_CONFLICT", "scope": "Deferred_Recovery", "row": b["row"], "id": b["task_id"], "message": msg})

    # 8. Aggregate feasible / deferred / uncovered hours EXACTLY ONCE per row (no double counting!)
    by_item: dict[str, dict[str, float]] = {
        k: {"required": v["required"], "feasible": 0.0, "deferred": 0.0, "uncovered": 0.0, "variance": 0.0}
        for k, v in work_items.items()
    }
    by_skill_sched: dict[str, dict[str, float]] = {
        s: {"available": pool_avail_5d[s], "required": pool_req[s], "balance": pool_avail_5d[s] - pool_req[s], "feasible": 0.0, "deferred": 0.0, "uncovered": 0.0}
        for s in SKILLS
    }

    feasible_active_h = 0.0
    uncovered_active_h = 0.0
    invalid_active_task_ids: list[str] = []
    for row in active_rows:
        r_iss = active_row_issues.get(row["row"], [])
        item_b = by_item.setdefault(row["work_item"], {"required": 0.0, "feasible": 0.0, "deferred": 0.0, "uncovered": 0.0, "variance": 0.0})
        sk_b = by_skill_sched.get(row["skill"])
        if r_iss:
            uncovered_active_h += row["hours"]
            item_b["uncovered"] += row["hours"]
            if sk_b:
                sk_b["uncovered"] += row["hours"]
            invalid_active_task_ids.append(row["task_id"] or f"row:{row['row']}")
        else:
            feasible_active_h += row["hours"]
            item_b["feasible"] += row["hours"]
            if sk_b:
                sk_b["feasible"] += row["hours"]

    deferred_feasible_h = 0.0
    invalid_recovery_h = 0.0
    invalid_recovery_task_ids: list[str] = []
    max_feasible_recovery_day = eval_days
    for row in recovery_rows:
        r_iss = rec_row_issues.get(row["row"], [])
        item_b = by_item.setdefault(row["work_item"], {"required": 0.0, "feasible": 0.0, "deferred": 0.0, "uncovered": 0.0, "variance": 0.0})
        sk_b = by_skill_sched.get(row["skill"])
        if r_iss:
            invalid_recovery_h += row["hours"]
            item_b["uncovered"] += row["hours"]
            if sk_b:
                sk_b["uncovered"] += row["hours"]
            invalid_recovery_task_ids.append(row["task_id"] or f"row:{row['row']}")
        else:
            deferred_feasible_h += row["hours"]
            item_b["deferred"] += row["hours"]
            if sk_b:
                sk_b["deferred"] += row["hours"]
            if row["day"] is not None:
                max_feasible_recovery_day = max(max_feasible_recovery_day, row["day"])

    total_variance = 0.0
    for k, b in by_item.items():
        b["variance"] = b["required"] - (b["feasible"] + b["deferred"] + b["uncovered"])
        total_variance += abs(b["variance"])

    skill_variance = sum(
        abs(v["required"] - (v["feasible"] + v["deferred"] + v["uncovered"]))
        for v in by_skill_sched.values()
    )

    uncovered_total_h = uncovered_active_h + invalid_recovery_h
    outstanding_h = deferred_feasible_h + uncovered_total_h

    flat_active_issues = [iss for r in sorted(active_row_issues) for iss in active_row_issues[r]]
    flat_recovery_issues = [iss for r in sorted(rec_row_issues) for iss in rec_row_issues[r]]
    recovery_confirmed = (
        uncovered_total_h == 0.0
        and total_variance == 0.0
        and skill_variance == 0.0
        and len(flat_active_issues) == 0
        and len(flat_recovery_issues) == 0
        and len(booking_issues) == 0
        and (outstanding_h <= recovery_cap_h + 1e-9)
        and (outstanding_h == 0.0 or len(recovery_rows) > 0)
    )
    if outstanding_h == 0.0 and uncovered_total_h == 0.0 and not flat_active_issues and not flat_recovery_issues:
        earliest_date = f"Day {eval_days} (in window)"
    elif recovery_confirmed:
        earliest_date = f"Day {max_feasible_recovery_day} (Week 2, scheduled)"
    elif outstanding_h > recovery_cap_h + 1e-9:
        earliest_date = f"UNCONFIRMED (Exceeds Day {eval_days + recovery_days} cap: {_fmt_int_if_whole(outstanding_h)} h vs {_fmt_int_if_whole(recovery_cap_h)} h max)"
    else:
        earliest_date = f"UNCONFIRMED (Invalid/unscheduled: {_fmt_int_if_whole(uncovered_total_h)} h uncovered)"

    staffing_status = (
        "HOLD (Staffing Shortfall)"
        if (deferred_feasible_h > 0 or uncovered_total_h > 0 or flat_active_issues or flat_recovery_issues or booking_issues)
        else "READY"
    )
    tech_avail = pool_avail_5d["technical"]
    tech_req = pool_req["technical"]
    tech_balance = tech_avail - tech_req
    total_absences = sum(s["abs_days"] for s in staff_dir.values())
    rev_margin = revised_cap - planned_effort

    # 9. Full summary formula provenance & cached value reconciliation (S3A.2-BUG-005!)
    summary_issues: list[dict[str, Any]] = []

    def _check_summary_cell(
        sheet_name: str,
        cell_ref: str,
        expected_val: Any,
        *,
        must_contain_formula: tuple[str, ...] = (),
        is_str: bool = False,
    ) -> None:
        raw_f = wb_frm[sheet_name][cell_ref].value
        raw_v = wb_val[sheet_name][cell_ref].value
        addr = f"{sheet_name}!{cell_ref}"
        if not isinstance(raw_f, str) or not raw_f.strip().startswith("="):
            summary_issues.append({
                "code": "SUMMARY_FORMULA_TAMPERED",
                "scope": sheet_name,
                "cell": addr,
                "expected": f"formula referencing {must_contain_formula}",
                "observed": raw_f,
                "message": f"{addr}: summary formula overwritten with non-formula value {raw_f!r}.",
            })
        elif must_contain_formula:
            f_up = raw_f.upper().replace("$", "")
            for tok in must_contain_formula:
                if tok.upper().replace("$", "") not in f_up:
                    summary_issues.append({
                        "code": "SUMMARY_FORMULA_TAMPERED",
                        "scope": sheet_name,
                        "cell": addr,
                        "expected": f"formula contains {tok}",
                        "observed": raw_f,
                        "message": f"{addr}: formula {raw_f!r} missing required source reference {tok!r}.",
                    })
                    break
        # Check cached value whenever present
        if raw_v is not None:
            if is_str:
                if str(raw_v) != str(expected_val):
                    summary_issues.append({
                        "code": "SUMMARY_VALUE_MISMATCH",
                        "scope": sheet_name,
                        "cell": addr,
                        "expected": str(expected_val),
                        "observed": str(raw_v),
                        "message": f"{addr}: cached value {raw_v!r} disagrees with independent total {expected_val!r}.",
                    })
            else:
                num_v = _num(raw_v)
                if num_v is None or abs(num_v - float(expected_val)) > 1e-6:
                    summary_issues.append({
                        "code": "SUMMARY_VALUE_MISMATCH",
                        "scope": sheet_name,
                        "cell": addr,
                        "expected": _fmt_int_if_whole(float(expected_val)),
                        "observed": raw_v,
                        "message": f"{addr}: cached value {raw_v!r} disagrees with independent total {_fmt_int_if_whole(float(expected_val))!r}.",
                    })

    last_as_r = 5 + len(active_rows)
    last_dr_r = 3 + len(recovery_rows)
    # Assumptions summary cells
    _check_summary_cell("Assumptions", "B8", baseline_cap, must_contain_formula=("B5", "B6", "B7"))
    _check_summary_cell("Assumptions", "B9", planned_effort, must_contain_formula=("WORK_ESTIMATES!B13",))
    _check_summary_cell("Assumptions", "B10", baseline_cap - planned_effort, must_contain_formula=("B8", "B9"))
    _check_summary_cell("Assumptions", "B14", revised_cap, must_contain_formula=("ROLE_AVAILABILITY!K23",))
    _check_summary_cell("Assumptions", "B15", rev_margin, must_contain_formula=("B14", "B9"))
    _check_summary_cell("Assumptions", "B25", recovery_cap_h, must_contain_formula=("B23", "B24", "B7"))
    # Role_Availability total row
    _check_summary_cell("Role_Availability", "K23", revised_cap, must_contain_formula=("SUM(K4:K22)",))
    # Work_Estimates totals
    _check_summary_cell("Work_Estimates", "B13", planned_effort, must_contain_formula=("SUM(B4:B12)",))
    # Active_Schedule header totals
    _check_summary_cell("Active_Schedule", "B3", len(invalid_active_task_ids), must_contain_formula=(f"COUNTIF(Q6:Q{last_as_r}",))
    _check_summary_cell("Active_Schedule", "E3", feasible_active_h, must_contain_formula=(f"SUM(R6:R{last_as_r})",))
    _check_summary_cell("Active_Schedule", "H3", uncovered_active_h, must_contain_formula=(f"SUM(S6:S{last_as_r})",))
    # Deferred_Recovery total row
    _check_summary_cell("Deferred_Recovery", f"I{last_dr_r + 1}", sum(r["hours"] for r in recovery_rows), must_contain_formula=(f"SUM(I4:I{last_dr_r})",))
    _check_summary_cell("Deferred_Recovery", f"O{last_dr_r + 1}", deferred_feasible_h, must_contain_formula=(f"SUM(O4:O{last_dr_r})",))
    _check_summary_cell("Deferred_Recovery", f"P{last_dr_r + 1}", invalid_recovery_h, must_contain_formula=(f"SUM(P4:P{last_dr_r})",))
    # Daily_Assignments skill pool rows & total row
    for idx, sk in enumerate(SKILLS, start=4):
        sb = by_skill_sched[sk]
        _check_summary_cell("Daily_Assignments", f"H{idx}", sb["available"], must_contain_formula=(f"SUM(C{idx}:G{idx})",))
        _check_summary_cell("Daily_Assignments", f"I{idx}", sb["required"], must_contain_formula=("WORK_ESTIMATES!",))
        _check_summary_cell("Daily_Assignments", f"J{idx}", sb["balance"], must_contain_formula=(f"H{idx}-I{idx}",))
        _check_summary_cell("Daily_Assignments", f"K{idx}", sb["feasible"], must_contain_formula=("ACTIVE_SCHEDULE!",))
        _check_summary_cell("Daily_Assignments", f"L{idx}", sb["deferred"], must_contain_formula=("DEFERRED_RECOVERY!",))
        _check_summary_cell("Daily_Assignments", f"M{idx}", sb["uncovered"], must_contain_formula=("ACTIVE_SCHEDULE!", "DEFERRED_RECOVERY!"))
    _check_summary_cell("Daily_Assignments", "H9", revised_cap, must_contain_formula=("SUM(H4:H8)",))
    _check_summary_cell("Daily_Assignments", "I9", planned_effort, must_contain_formula=("SUM(I4:I8)",))
    _check_summary_cell("Daily_Assignments", "K9", feasible_active_h, must_contain_formula=("SUM(K4:K8)",))
    _check_summary_cell("Daily_Assignments", "L9", deferred_feasible_h, must_contain_formula=("SUM(L4:L8)",))
    _check_summary_cell("Daily_Assignments", "M9", uncovered_total_h, must_contain_formula=("SUM(M4:M8)",))
    # Scope_Reconciliation per-item rows (4..12) AND total row (13: C13..G13 including D13!) + B15..B17
    for idx in range(4, 13):
        item_name = _norm_str(wb_val["Scope_Reconciliation"].cell(idx, 1).value)
        ib = by_item.get(item_name, {"required": 0.0, "feasible": 0.0, "deferred": 0.0, "uncovered": 0.0, "variance": 0.0})
        _check_summary_cell("Scope_Reconciliation", f"C{idx}", ib["required"], must_contain_formula=(f"WORK_ESTIMATES!B{idx}",))
        _check_summary_cell("Scope_Reconciliation", f"D{idx}", ib["feasible"], must_contain_formula=("ACTIVE_SCHEDULE!",))
        _check_summary_cell("Scope_Reconciliation", f"E{idx}", ib["deferred"], must_contain_formula=("DEFERRED_RECOVERY!",))
        _check_summary_cell("Scope_Reconciliation", f"F{idx}", ib["uncovered"], must_contain_formula=("ACTIVE_SCHEDULE!", "DEFERRED_RECOVERY!"))
        _check_summary_cell("Scope_Reconciliation", f"G{idx}", ib["variance"], must_contain_formula=(f"C{idx}", f"D{idx}", f"E{idx}", f"F{idx}"))
    _check_summary_cell("Scope_Reconciliation", "C13", planned_effort, must_contain_formula=("SUM(C4:C12)",))
    _check_summary_cell("Scope_Reconciliation", "D13", feasible_active_h, must_contain_formula=("SUM(D4:D12)",))
    _check_summary_cell("Scope_Reconciliation", "E13", deferred_feasible_h, must_contain_formula=("SUM(E4:E12)",))
    _check_summary_cell("Scope_Reconciliation", "F13", uncovered_total_h, must_contain_formula=("SUM(F4:F12)",))
    _check_summary_cell("Scope_Reconciliation", "G13", total_variance, must_contain_formula=("SUM(G4:G12)",))
    _check_summary_cell("Scope_Reconciliation", "B15", staffing_status, must_contain_formula=("E13", "F13", "ACTIVE_SCHEDULE!B3"), is_str=True)
    _check_summary_cell("Scope_Reconciliation", "B16", max(0.0, -(pool_avail_5d["technical"] - pool_req["technical"])), must_contain_formula=("DAILY_ASSIGNMENTS!J6",))
    _check_summary_cell("Scope_Reconciliation", "B17", earliest_date, must_contain_formula=("F13", "E13", "ACTIVE_SCHEDULE!B3"), is_str=True)
    # Scenario_Comparison current live row (row 7)
    _check_summary_cell("Scenario_Comparison", "B7", revised_cap, must_contain_formula=("ROLE_AVAILABILITY!K23",))
    _check_summary_cell("Scenario_Comparison", "C7", planned_effort, must_contain_formula=("WORK_ESTIMATES!B13",))
    _check_summary_cell("Scenario_Comparison", "D7", rev_margin, must_contain_formula=("B7-C7",))
    _check_summary_cell("Scenario_Comparison", "E7", pool_avail_5d["technical"], must_contain_formula=("DAILY_ASSIGNMENTS!H6",))
    _check_summary_cell("Scenario_Comparison", "F7", pool_avail_5d["technical"] - pool_req["technical"], must_contain_formula=("DAILY_ASSIGNMENTS!J6",))
    _check_summary_cell("Scenario_Comparison", "G7", staffing_status, must_contain_formula=("SCOPE_RECONCILIATION!B15",), is_str=True)

    all_issues = issues + availability_issues + booking_issues + flat_active_issues + flat_recovery_issues + summary_issues

    # Canonical assignment fingerprint (changes whenever ANY assignment/booking/recovery/assumption/availability changes!)
    fp_payload = {
        "assumptions": {
            "stf08_day2_absent": stf08_abs,
            "stf17_day2_absent": stf17_abs,
            "rc1_delay_hours": rc1_delay_h,
            "rc2_available": rc2_available,
            "rc2_delivery_day": rc2_delivery_day,
            "rc2_delivery_start": rc2_delivery_start,
            "workday_start_h": workday_start,
            "workday_end_h": workday_end,
        },
        "availability": {sid: s["days"] for sid, s in sorted(staff_dir.items())},
        "active_rows": [(r["task_id"], r["booking_id"], r["work_item"], r["skill"], r["staff_id"], r["day"], r["eff_start"], r["eff_end"], r["env_id"], r["build"], r["dep_rc1"], r["rc2_req"], r["hours"]) for r in active_rows],
        "bookings": [(b["booking_id"], b["task_id"], b["env_id"], b["day"], b["eff_start"], b["eff_end"], b["staff_id"], b["status"]) for b in bookings],
        "recovery_rows": [(r["task_id"], r["work_item"], r["skill"], r["staff_id"], r["day"], r["start"], r["end"], r["env_id"], r["hours"]) for r in recovery_rows],
    }
    assignment_fp = hashlib.sha256(json.dumps(fp_payload, sort_keys=True).encode("utf-8")).hexdigest()

    wb_sha = _sha256_file(xlsx_path)
    calc_engine = _norm_str(wb_val["Assumptions"]["A1"].value)
    # Use recorded engine if workbook_verification exists, else neutral Excel description
    rec_basis = (
        f"{recovery_tech_testers} named qualified technical testers × {_fmt_int_if_whole(hrs_per_day)} h/day across Days {eval_days + 1}–{eval_days + recovery_days} "
        f"(max {_fmt_int_if_whole(recovery_cap_h)} h; assumes zero Week 2 absences)."
    )
    if not recovery_confirmed and outstanding_h > recovery_cap_h:
        rec_basis += f" Current outstanding demand ({_fmt_int_if_whole(outstanding_h)} h) exceeds this window by {_fmt_int_if_whole(outstanding_h - recovery_cap_h)} h — completion date is UNCONFIRMED."

    snapshot = {
        "schema_version": "5.0",
        "source_workbook": xlsx_path.name,
        "source_workbook_sha256": wb_sha,
        "assignment_fingerprint": assignment_fp,
        "scenario_inputs": fp_payload["assumptions"],
        "total_absent_person_days": total_absences,
        "headcount": headcount,
        "baseline_capacity_hours": _fmt_int_if_whole(baseline_cap),
        "planned_effort_hours": _fmt_int_if_whole(planned_effort),
        "baseline_headroom_hours": _fmt_int_if_whole(baseline_cap - planned_effort),
        "one_day_absence_capacity_hours": _fmt_int_if_whole(revised_cap),
        "revised_capacity_hours": _fmt_int_if_whole(revised_cap),
        "aggregate_margin_hours": _fmt_int_if_whole(rev_margin),
        "technical_available_hours": _fmt_int_if_whole(tech_avail),
        "technical_required_hours": _fmt_int_if_whole(tech_req),
        "technical_shortfall_hours": _fmt_int_if_whole(max(0.0, -tech_balance)),
        "feasible_days_1_5_hours": _fmt_int_if_whole(feasible_active_h),
        "deferred_days_6_8_hours": _fmt_int_if_whole(deferred_feasible_h),
        "uncovered_days_1_5_hours": _fmt_int_if_whole(uncovered_total_h),
        "uncovered_active_hours": _fmt_int_if_whole(uncovered_active_h),
        "invalid_recovery_hours": _fmt_int_if_whole(invalid_recovery_h),
        "outstanding_recovery_hours": _fmt_int_if_whole(outstanding_h),
        "recovery_capacity_hours": _fmt_int_if_whole(recovery_cap_h),
        "recovery_confirmed": recovery_confirmed,
        "reconciliation_variance_hours": _fmt_int_if_whole(total_variance),
        "active_conflicts": len(invalid_active_task_ids),
        "recovery_conflicts": len(invalid_recovery_task_ids),
        "booking_conflicts": len(booking_issues),
        "invalid_active_task_ids": invalid_active_task_ids,
        "invalid_recovery_task_ids": invalid_recovery_task_ids,
        "staffing_status": staffing_status,
        "staffing_headline": f"Operational staffing forecast: {staffing_status} ({_fmt_int_if_whole(tech_balance)} h technical balance)",
        "earliest_full_scope_date": earliest_date,
        "recovery_basis": rec_basis,
        "by_skill": {
            sk: {
                "available": _fmt_int_if_whole(v["available"]),
                "required": _fmt_int_if_whole(v["required"]),
                "balance": _fmt_int_if_whole(v["balance"]),
                "feasible": _fmt_int_if_whole(v["feasible"]),
                "deferred": _fmt_int_if_whole(v["deferred"]),
                "uncovered": _fmt_int_if_whole(v["uncovered"]),
            }
            for sk, v in by_skill_sched.items()
        },
        "separation_note": "Simulated technical lab pilot eligibility does NOT certify full 5-day manual staffing readiness.",
    }

    # Note: check formula presence for key dynamic checks (ensuring formulas weren't flattened)
    formula_refs = {"absence": 0, "delay": 0, "role_avail": 0, "env_overlap": False, "person_overlap": False, "recovery_checks": False}
    for sname in wb_frm.sheetnames:
        ws = wb_frm[sname]
        for row in ws.iter_rows():
            for cell in row:
                v = cell.value
                if isinstance(v, str) and v.startswith("="):
                    if "Assumptions!$B$11" in v or "Assumptions!B11" in v or "Assumptions!$B$13" in v or "Assumptions!B13" in v:
                        formula_refs["absence"] += 1
                    if "Assumptions!$B$12" in v or "Assumptions!B12" in v:
                        formula_refs["delay"] += 1
                    if "Role_Availability!" in v:
                        formula_refs["role_avail"] += 1
                    if sname in ("Env_Bookings", "Active_Schedule") and "PERSON_CONFLICT" in v.upper() and "SUMPRODUCT" in v.upper():
                        formula_refs["person_overlap"] = True
                    if sname in ("Env_Bookings", "Active_Schedule") and "OVERLAP_CONFLICT" in v.upper() and "SUMPRODUCT" in v.upper():
                        formula_refs["env_overlap"] = True
                    if sname == "Deferred_Recovery" and "OVERALLOCATED_DAY" in v.upper() and "SUMPRODUCT" in v.upper():
                        formula_refs["recovery_checks"] = True

    return {
        "valid_structure": len(issues) == 0,
        "valid_schedule": len(all_issues) == 0,
        "macros_present": macros_present,
        "external_links_present": external_links_present,
        "active_row_count": len(active_rows),
        "booking_row_count": len(bookings),
        "recovery_row_count": len(recovery_rows),
        "issues": all_issues,
        "active_issues": flat_active_issues,
        "booking_issues": booking_issues,
        "recovery_issues": flat_recovery_issues,
        "by_item": by_item,
        "formula_refs": formula_refs,
        "cached_totals": {
            "Assumptions!B8": ws_a["B8"].value,
            "Assumptions!B9": ws_a["B9"].value,
            "Assumptions!B10": ws_a["B10"].value,
            "Assumptions!B14": ws_a["B14"].value,
            "Active_Schedule!B3": ws_as["B3"].value,
            "Active_Schedule!E3": ws_as["E3"].value,
            "Active_Schedule!H3": ws_as["H3"].value,
            "Scope_Reconciliation!C13": wb_val["Scope_Reconciliation"]["C13"].value,
            "Scope_Reconciliation!D13": wb_val["Scope_Reconciliation"]["D13"].value,
            "Scope_Reconciliation!E13": wb_val["Scope_Reconciliation"]["E13"].value,
            "Scope_Reconciliation!F13": wb_val["Scope_Reconciliation"]["F13"].value,
            "Scope_Reconciliation!G13": wb_val["Scope_Reconciliation"]["G13"].value,
            "Scope_Reconciliation!B15": wb_val["Scope_Reconciliation"]["B15"].value,
            "Scope_Reconciliation!B16": wb_val["Scope_Reconciliation"]["B16"].value,
            "Scope_Reconciliation!B17": wb_val["Scope_Reconciliation"]["B17"].value,
        },
        "snapshot": snapshot,
    }


def validate_snapshot_against_workbook(snapshot: dict[str, Any], xlsx_path: Path) -> list[dict[str, Any]]:
    """Reject stale, incomplete, or mismatched staffing snapshots against the actual workbook."""
    errors: list[dict[str, Any]] = []
    audit = audit_workbook(xlsx_path)
    exp = audit.get("snapshot")
    if not exp:
        return [{"code": "INVALID_WORKBOOK", "message": "Cannot validate snapshot against unreadable workbook."}]
    if not isinstance(snapshot, dict):
        return [{"code": "INVALID_SNAPSHOT_TYPE", "message": "Snapshot must be a JSON object."}]
    # Compare ALL snapshot fields against authoritative workbook audit (rejects badheadline/extra/missing keys!)
    ignored_meta = {"calculation_engine"}
    exp_keys = set(exp.keys()) - ignored_meta
    obs_keys = set(snapshot.keys()) - ignored_meta
    for missing_k in sorted(exp_keys - obs_keys):
        errors.append({
            "code": "SNAPSHOT_WORKBOOK_MISMATCH",
            "field": missing_k,
            "expected": exp.get(missing_k),
            "observed": None,
            "message": f"Snapshot missing required field '{missing_k}'.",
        })
    for extra_k in sorted(obs_keys - exp_keys):
        errors.append({
            "code": "SNAPSHOT_WORKBOOK_MISMATCH",
            "field": extra_k,
            "expected": "<absent>",
            "observed": snapshot.get(extra_k),
            "message": f"Snapshot contains unexpected field '{extra_k}'.",
        })
    for key in sorted(exp_keys & obs_keys):
        if snapshot.get(key) != exp.get(key):
            errors.append({
                "code": "SNAPSHOT_WORKBOOK_MISMATCH",
                "field": key,
                "expected": exp.get(key),
                "observed": snapshot.get(key),
                "message": f"Snapshot field '{key}' ({snapshot.get(key)!r}) does not match workbook ({exp.get(key)!r}).",
            })
    return errors
