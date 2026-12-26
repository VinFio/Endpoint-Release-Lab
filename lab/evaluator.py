"""Single authoritative release decision evaluator (Sprint 3A.2 / GATE-RULES-v1.5).

Sprint 3A.2 closures:
- S3A.1-BUG-001 (P0): Require complete recovery, identity, policy-drift, API/rollback parity,
  unique device_id binding across cases, and full TC-032 proof validation:
  - TC-002/003/006/007/010/011/014: mandatory device_id & policy_drift, strict checkin_eval
    status parity (rejects 'blocked' on 'passed'), cross-case device_id uniqueness
  - Positive rollback checks (TC-004/005/008/009/012/013/015): require api_reported_status == 'succeeded'
  - TC-022: require agent_state == 'healthy' (and health_state == 'healthy' if present),
    api_reported_status == 'succeeded', device_id, restored version/policy, check-in <= 120 s
  - TC-023: require initial_drift is True and resolved_drift is False
  - TC-024: cross-check oracle_details.objective_seconds & pilot_bound_seconds against active policy
  - TC-032 explicit contract:
    * Pure call (run_dir=None): requires validated ui_evidence payload AND canonical filename
      ('ui_tc032_evidence.json'). A canonical filename alone NEVER establishes a pass.
    * Loader call (run_dir provided): verifies file exists inside run_dir with safe filename,
      and if ui_evidence is also passed, requires exact equality with the loaded file.
    * Payload checks: case_id, run_id, build == target_build, fresh/stale hero_badge_text
      ('GO'/'HOLD'), stale_banner_text containing 'stale' and ISO timestamp, and non-future
      timezone-aware executed_at_utc.
- S3A.1-BUG-002 (P1): Bind evaluations strictly to authorized_ruleset_ids (GATE-RULES-v1.5,
  schema 5.0), guard all nested types before membership/hash/index/sort operations (zero uncaught
  TypeError), require strict bool matrix_validation.valid, enforce exact exception scope_match
  (no broadening to unfailed envs), pilot_plan.status == 'PROPOSED_NOT_STARTED', numeric device
  count inside fleet_fraction text, duration consistency across mitigation/next_review, and
  accepted_bound_label / stop_condition wording parity.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from lab.compat import validate_core_matrix
from lab.plan import BUSINESS_RELEASE_CLASSIFICATIONS, validate_results_against_plan


_UNSET = object()
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
ACTIVE_RULESET_ID = "GATE-RULES-v1.5"
DEFAULT_AUTHORIZED_RULESETS: frozenset[str] = frozenset({ACTIVE_RULESET_ID})
FLEET_CONTEXT_DEVICES = 10000
VALID_PILOT_STATUSES = frozenset({"PROPOSED_NOT_STARTED"})
ALLOWED_BUSINESS_OWNER_ROLES = frozenset({"ROLE-REL-OWNER"})
ALLOWED_PAUSE_OWNERS = frozenset({"ROLE-OPS-LEAD"})
ALLOWED_INVESTIGATION_OWNERS = frozenset({"ROLE-ENG-LEAD"})
ALLOWED_RESTORE_OWNERS = frozenset({"ROLE-OPS-LEAD"})
EXPECTED_TC032_FRESH_ISO = "2026-12-24T12:00:00Z"
EXPECTED_TC032_FRESH_DISPLAY = "Reviewed 2026-12-24 12:00:00 UTC"
EXPECTED_TC032_STALE_ISO = "2026-12-27T12:00:00Z"
EXPECTED_TC032_STALE_DISPLAY = "Reviewed 2026-12-27 12:00:00 UTC"
EXPECTED_TC032_STALE_BANNER = (
    'Evidence freshness alert: assessment status is "stale". '
    f"Review timestamp: {EXPECTED_TC032_STALE_ISO}."
)

VALID_SEVERITIES = frozenset({"Critical", "High", "Medium", "Low"})
OPEN_DEFECT_STATUSES = frozenset({"open", "reopened"})
CLOSED_DISPOSITIONS = frozenset({"closed", "resolved", "fixed", "verified_fixed", "wont_fix", "deferred_closed"})
DEFAULT_RULE_MAX_BOUNDS: dict[str, float] = {"inventory_lag_seconds": 1200.0}
DEFAULT_PRODUCT_OBJECTIVES: dict[str, float] = {"inventory_lag_seconds": 900.0}
ISSUE_EXPECTED_METRIC: dict[str, str] = {"BUG-004": "inventory_lag_seconds"}
CHECKIN_DEADLINE_SECONDS = 120.0
CANONICAL_UI_ARTIFACT = "ui_tc032_evidence.json"

CORE_UPGRADE_CASES = frozenset({"TC-002", "TC-003", "TC-006", "TC-007", "TC-010", "TC-011", "TC-014"})
POSITIVE_ROLLBACK_CASES = frozenset({"TC-004", "TC-005", "TC-008", "TC-009", "TC-012", "TC-013", "TC-015"})

REQUIRED_PILOT_PLAN_STR_KEYS = (
    "fleet_fraction",
    "pause_owner",
    "investigation_owner",
    "restore_owner",
    "recovery_confirmation",
    "next_review",
)


def _is_nonempty_str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def _is_strict_bool(v: Any) -> bool:
    return isinstance(v, bool)


def _is_strict_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _is_finite_nonneg_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def _is_finite_pos_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0


def _is_safe_json_filename(v: Any) -> bool:
    if not _is_nonempty_str(v):
        return False
    s = v.strip()
    if "/" in s or "\\" in s or ".." in s or ":" in s:
        return False
    return s.lower().endswith(".json") and Path(s).name == s


def _parse_iso(ts: Any) -> datetime:
    if not _is_nonempty_str(ts):
        raise ValueError("Empty or non-string timestamp")
    dt = datetime.fromisoformat(ts.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Timestamp missing timezone offset")
    return dt.astimezone(timezone.utc)


def _ratio_display(num: int, den: int) -> dict[str, Any]:
    if den == 0:
        return {"numerator": num, "denominator": 0, "pct": None, "display": "No data"}
    pct = round((num / den) * 100.0, 1)
    return {"numerator": num, "denominator": den, "pct": pct, "display": f"{num}/{den} ({pct:.1f}%)"}


def load_ui_evidence_file(run_dir: Path, artifact_name: Any) -> tuple[dict[str, Any] | None, str | None]:
    """Safely load a UI proof JSON file inside run_dir. Rejects traversal, missing, or invalid JSON."""
    if not _is_safe_json_filename(artifact_name):
        return None, f"Unsafe or invalid UI evidence artifact name: {artifact_name!r}."
    base = run_dir.resolve()
    target = (base / str(artifact_name).strip()).resolve()
    if target.parent != base:
        return None, f"UI evidence path escapes run directory: {artifact_name!r}."
    if not target.exists() or not target.is_file():
        return None, f"UI evidence artifact '{artifact_name}' does not exist in run directory."
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"UI evidence artifact '{artifact_name}' is not valid JSON: {exc}."
    if not isinstance(raw, dict):
        return None, f"UI evidence artifact '{artifact_name}' must be a JSON object."
    return raw, None


def _load_default_authorized_rulesets() -> frozenset[str]:
    rules_path = _PROJECT_ROOT / "spec" / "rules.json"
    if rules_path.exists():
        try:
            doc = json.loads(rules_path.read_text(encoding="utf-8"))
            auth = doc.get("authorized_ruleset_ids")
            if isinstance(auth, list) and auth and all(_is_nonempty_str(x) for x in auth):
                return frozenset(auth)
            rid = doc.get("ruleset_id")
            if _is_nonempty_str(rid):
                return frozenset({rid})
        except Exception:
            pass
    return DEFAULT_AUTHORIZED_RULESETS


def validate_ui_evidence_payload(
    ui_evidence: Any,
    *,
    expected_run_id: str | None = None,
    expected_build: str | None = None,
    require_run_id: bool = False,
    review_time_utc: str | None = None,
    freshness_window_hours: float = 24.0,
) -> list[dict[str, str]]:
    """Validate the structured TC-032 UI proof payload semantically."""
    issues: list[dict[str, str]] = []
    if not isinstance(ui_evidence, dict) or not ui_evidence:
        return [{
            "code": "INVALID_UI_EVIDENCE",
            "message": "TC-032 UI evidence payload is missing, empty, or not an object.",
            "evidence": "TC-032:ui_evidence",
        }]
    if ui_evidence.get("case_id") != "TC-032":
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": f"TC-032 UI evidence has wrong case_id={ui_evidence.get('case_id')!r}.",
            "evidence": "TC-032:ui_evidence.case_id",
        })
    ev_run = ui_evidence.get("run_id")
    if require_run_id and not _is_nonempty_str(ev_run):
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": "TC-032 UI evidence is missing required run_id binding.",
            "evidence": "TC-032:ui_evidence.run_id",
        })
    elif _is_nonempty_str(ev_run) and _is_nonempty_str(expected_run_id) and ev_run != expected_run_id:
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": f"TC-032 UI evidence run_id '{ev_run}' does not match manifest run_id '{expected_run_id}'.",
            "evidence": f"TC-032:ui_evidence.run_id={ev_run}",
        })
    ev_build = ui_evidence.get("build")
    if _is_nonempty_str(expected_build):
        if not _is_nonempty_str(ev_build) or ev_build != expected_build:
            issues.append({
                "code": "INVALID_UI_EVIDENCE",
                "message": f"TC-032 UI evidence build {ev_build!r} does not match target build '{expected_build}'.",
                "evidence": f"TC-032:ui_evidence.build={ev_build!r}",
            })
    if ui_evidence.get("browser_available") is not True:
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": f"TC-032 UI evidence browser_available={ui_evidence.get('browser_available')!r} (expected True).",
            "evidence": "TC-032:ui_evidence.browser_available",
        })
    if ui_evidence.get("passed") is not True:
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": f"TC-032 UI evidence passed={ui_evidence.get('passed')!r} (expected True).",
            "evidence": "TC-032:ui_evidence.passed",
        })
    if ui_evidence.get("suppressed_indicator_mutation") is True:
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": "TC-032 UI evidence records suppressed freshness indicator mutation.",
            "evidence": "TC-032:ui_evidence.suppressed_indicator_mutation",
        })
    fp = ui_evidence.get("fresh_probe")
    fp_banner_txt = fp.get("stale_banner_text") if isinstance(fp, dict) else None
    fp_date_txt = fp.get("hero_date_text") if isinstance(fp, dict) else None
    if (
        not isinstance(fp, dict)
        or fp.get("passed") is not True
        or fp.get("stale_banner_visible") is not False
        or fp.get("hero_badge_text") != "GO"
        or (fp_banner_txt is not None and str(fp_banner_txt).strip() != "")
        or (fp_date_txt is not None and str(fp_date_txt).strip() != EXPECTED_TC032_FRESH_DISPLAY)
    ):
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": f"TC-032 UI evidence fresh_probe is missing or contradictory (expected passed=True, stale_banner_visible=False, empty banner, hero_badge_text='GO', hero_date_text='{EXPECTED_TC032_FRESH_DISPLAY}'): {fp!r}.",
            "evidence": "TC-032:ui_evidence.fresh_probe",
        })
    sp = ui_evidence.get("stale_probe")
    sp_text = sp.get("stale_banner_text") if isinstance(sp, dict) else None
    sp_date_txt = sp.get("hero_date_text") if isinstance(sp, dict) else None
    sp_iso_hits = re.findall(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z?", sp_text) if _is_nonempty_str(sp_text) else []
    sp_banner_ok = (
        _is_nonempty_str(sp_text)
        and " ".join(sp_text.split()) == EXPECTED_TC032_STALE_BANNER
        and sp_iso_hits == [EXPECTED_TC032_STALE_ISO]
    )
    sp_date_ok = sp_date_txt is None or str(sp_date_txt).strip() == EXPECTED_TC032_STALE_DISPLAY
    if (
        not isinstance(sp, dict)
        or sp.get("passed") is not True
        or sp.get("stale_banner_visible") is not True
        or sp.get("hero_badge_text") != "HOLD"
        or not sp_banner_ok
        or not sp_date_ok
    ):
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": f"TC-032 UI evidence stale_probe is missing or contradictory (expected passed=True, stale_banner_visible=True, hero_badge_text='HOLD', banner='{EXPECTED_TC032_STALE_BANNER}', hero_date_text='{EXPECTED_TC032_STALE_DISPLAY}'): {sp!r}.",
            "evidence": "TC-032:ui_evidence.stale_probe",
        })
    ts = ui_evidence.get("executed_at_utc")
    if not _is_nonempty_str(ts):
        issues.append({
            "code": "INVALID_UI_EVIDENCE",
            "message": "TC-032 UI evidence is missing executed_at_utc timestamp.",
            "evidence": "TC-032:ui_evidence.executed_at_utc",
        })
    else:
        try:
            ev_dt = _parse_iso(ts)
            now_limit = datetime.now(timezone.utc) + timedelta(minutes=5)
            if ev_dt > now_limit:
                issues.append({
                    "code": "INVALID_UI_EVIDENCE",
                    "message": f"TC-032 UI evidence executed_at_utc={ts!r} is in the future relative to UTC wall clock.",
                    "evidence": "TC-032:ui_evidence.executed_at_utc",
                })
        except Exception:
            issues.append({
                "code": "INVALID_UI_EVIDENCE",
                "message": f"TC-032 UI evidence has invalid executed_at_utc={ts!r}.",
                "evidence": "TC-032:ui_evidence.executed_at_utc",
            })
    return issues


def compute_metrics(
    results: list[Any],
    planned_count: int | None = None,
    *,
    approved_plan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute canonical metrics contract safely (tolerates malformed entries)."""
    safe_results = [r for r in results if isinstance(r, dict)] if isinstance(results, list) else []
    if isinstance(approved_plan, dict) and isinstance(approved_plan.get("expected_cases"), list):
        exp_cases = [c for c in approved_plan["expected_cases"] if isinstance(c, dict) and _is_nonempty_str(c.get("case_id"))]
        biz_expected = [c for c in exp_cases if c.get("counts_in_business_metrics", True)]
        biz_expected_ids = {c["case_id"] for c in biz_expected}
        biz_p0_ids = {c["case_id"] for c in biz_expected if c.get("priority") == "P0"}

        seen_by_case: dict[str, dict[str, Any]] = {}
        for r in safe_results:
            cid = r.get("case_id")
            if _is_nonempty_str(cid) and cid not in seen_by_case:
                seen_by_case[cid] = r

        biz_rows = [seen_by_case[cid] for cid in biz_expected_ids if cid in seen_by_case]
        passed = sum(1 for r in biz_rows if r.get("status") == "passed")
        failed = sum(1 for r in biz_rows if r.get("status") == "failed")
        blocked = sum(1 for r in biz_rows if r.get("status") == "blocked")
        explicit_not_run = sum(1 for r in biz_rows if r.get("status") == "not_run")
        planned = len(biz_expected)
        missing_count = len(biz_expected_ids) - len(biz_rows)
        not_run = explicit_not_run + missing_count

        p0_executed = sum(
            1 for cid in biz_p0_ids
            if cid in seen_by_case and seen_by_case[cid].get("status") in ("passed", "failed")
        )

        by_cls: dict[str, dict[str, int]] = {}
        for exp in exp_cases:
            cls = exp.get("test_classification", "business_acceptance")
            bucket = by_cls.setdefault(cls, {"planned": 0, "passed": 0, "failed": 0, "blocked": 0, "not_run": 0})
            bucket["planned"] += 1
            obs = seen_by_case.get(exp["case_id"])
            st = obs.get("status") if obs else "not_run"
            bucket[st if st in ("passed", "failed", "blocked", "not_run") else "not_run"] += 1

        all_passed = sum(b["passed"] for b in by_cls.values())
        all_failed = sum(b["failed"] for b in by_cls.values())
        all_blocked = sum(b["blocked"] for b in by_cls.values())
        all_not_run = sum(b["not_run"] for b in by_cls.values())
        all_planned = len(exp_cases)

        return {
            "scope_label": "business_acceptance_and_ui_only",
            "planned": planned,
            "passed": passed,
            "failed": failed,
            "blocked": blocked,
            "not_run": not_run,
            "completion": _ratio_display(passed + failed, planned),
            "pass_rate": _ratio_display(passed, passed + failed),
            "p0_coverage": _ratio_display(p0_executed, len(biz_p0_ids)),
            "total_defined_cases": all_planned,
            "by_classification": by_cls,
            "all_suite": {
                "planned": all_planned,
                "passed": all_passed,
                "failed": all_failed,
                "blocked": all_blocked,
                "not_run": all_not_run,
                "completion": _ratio_display(all_passed + all_failed, all_planned),
                "pass_rate": _ratio_display(all_passed, all_passed + all_failed),
            },
        }

    passed = sum(1 for r in safe_results if r.get("status") == "passed")
    failed = sum(1 for r in safe_results if r.get("status") == "failed")
    blocked = sum(1 for r in safe_results if r.get("status") == "blocked")
    explicit_not_run = sum(1 for r in safe_results if r.get("status") == "not_run")
    planned = planned_count if _is_strict_int(planned_count) else len(safe_results)
    not_run = max(explicit_not_run, planned - (passed + failed + blocked))

    p0_rows = [r for r in safe_results if r.get("priority") == "P0"]
    p0_executed = sum(1 for r in p0_rows if r.get("status") in ("passed", "failed"))

    return {
        "scope_label": "unplanned_fallback",
        "planned": planned,
        "passed": passed,
        "failed": failed,
        "blocked": blocked,
        "not_run": not_run,
        "completion": _ratio_display(passed + failed, planned),
        "pass_rate": _ratio_display(passed, passed + failed),
        "p0_coverage": _ratio_display(p0_executed, len(p0_rows)),
        "total_defined_cases": planned,
        "by_classification": {},
        "all_suite": None,
    }


def validate_observations_consistency(
    results: list[Any],
    *,
    target_build: str | None = None,
    run_id: str | None = None,
    product_objectives: dict[str, float] | None = None,
    rule_max_bounds: dict[str, float] | None = None,
    checkin_deadline_seconds: float = CHECKIN_DEADLINE_SECONDS,
    ui_evidence: Any = _UNSET,
    run_dir: Path | None = None,
    require_ui_run_id: bool = False,
    review_time_utc: str | None = None,
) -> list[dict[str, str]]:
    """Derive case-specific consistency checks directly from raw observations (S3A.1-BUG-001)."""
    issues: list[dict[str, str]] = []
    objectives = product_objectives if product_objectives is not None else DEFAULT_PRODUCT_OBJECTIVES
    max_bounds = rule_max_bounds if rule_max_bounds is not None else DEFAULT_RULE_MAX_BOUNDS
    inv_obj = float(objectives.get("inventory_lag_seconds", 900.0))
    inv_cap = float(max_bounds.get("inventory_lag_seconds", 1200.0))
    seen_device_ids: dict[str, str] = {}
    seen_rollback_ids: dict[str, str] = {}
    seen_request_ids: dict[str, str] = {}
    seen_corr_ids: dict[str, str] = {}

    for r in results:
        if not isinstance(r, dict):
            continue
        cid = str(r.get("case_id") or "") if isinstance(r.get("case_id"), str) else ""
        st = r.get("status") if isinstance(r.get("status"), str) else None
        op = r.get("operation") if isinstance(r.get("operation"), str) else None
        raw_od = r.get("oracle_details")
        od_is_dict = isinstance(raw_od, dict)
        od: dict[str, Any] = raw_od if od_is_dict else {}

        # Require dict oracle_details on all business/UI/unit/compat cases
        if not od_is_dict:
            issues.append({
                "code": "MISSING_REQUIRED_DETAIL",
                "message": f"Case {cid} has missing or non-object oracle_details ({type(raw_od).__name__}).",
                "evidence": f"{cid}:oracle_details",
            })
            continue

        # Track cross-case uniqueness of device_id, rollback_id, request_id, correlation_id
        od_dev = od.get("device_id")
        if _is_nonempty_str(od_dev) and cid:
            if od_dev in seen_device_ids and seen_device_ids[od_dev] != cid:
                issues.append({
                    "code": "DUPLICATE_DEVICE_ID",
                    "message": f"Case {cid} reuses device_id '{od_dev}' already bound to {seen_device_ids[od_dev]}.",
                    "evidence": f"{cid}:device_id={od_dev}",
                })
            else:
                seen_device_ids[od_dev] = cid
        for id_field, bucket, code_name in (
            ("rollback_id", seen_rollback_ids, "DUPLICATE_ROLLBACK_ID"),
            ("request_id", seen_request_ids, "DUPLICATE_REQUEST_ID"),
        ):
            id_val = od.get(id_field)
            if _is_nonempty_str(id_val) and cid:
                if id_val in bucket and bucket[id_val] != cid:
                    issues.append({
                        "code": code_name,
                        "message": f"Case {cid} reuses {id_field} '{id_val}' already bound to {bucket[id_val]}.",
                        "evidence": f"{cid}:{id_field}={id_val}",
                    })
                else:
                    bucket[id_val] = cid
        row_corr = r.get("correlation_id")
        if _is_nonempty_str(row_corr) and cid:
            if row_corr in seen_corr_ids and seen_corr_ids[row_corr] != cid:
                issues.append({
                    "code": "DUPLICATE_CORRELATION_ID",
                    "message": f"Case {cid} reuses correlation_id '{row_corr}' already bound to {seen_corr_ids[row_corr]}.",
                    "evidence": f"{cid}:correlation_id={row_corr}",
                })
            else:
                seen_corr_ids[row_corr] = cid
        od_corr = od.get("correlation_id")
        if _is_nonempty_str(od_corr) and _is_nonempty_str(row_corr) and od_corr != row_corr:
            issues.append({
                "code": "OBSERVATION_FIELD_DISAGREEMENT",
                "message": f"Case {cid} oracle_details.correlation_id '{od_corr}' disagrees with row correlation_id '{row_corr}'.",
                "evidence": f"{cid}:correlation_id_mismatch",
            })

        # 0. Baseline TC-001
        if cid == "TC-001" and st == "passed":
            if od.get("db_verified") is not True or od.get("health") != "healthy":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-001 declared 'passed' without verified healthy baseline ({od!r}).",
                    "evidence": "TC-001:oracle_details",
                })
            ci = r.get("first_checkin_seconds")
            if not _is_finite_nonneg_number(ci) or float(ci) > checkin_deadline_seconds:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-001 declared 'passed' with invalid/late first_checkin_seconds={ci!r}.",
                    "evidence": f"TC-001:checkin={ci!r}",
                })

        # 1. Inventory freshness gate (TC-024 / operation == 'inventory')
        if op == "inventory" or cid == "TC-024":
            lag = r.get("inventory_lag_seconds")
            if not _is_finite_nonneg_number(lag):
                issues.append({
                    "code": "INVALID_OBSERVATION_VALUE",
                    "message": f"Case {cid} has missing or invalid inventory_lag_seconds={lag!r}.",
                    "evidence": f"{cid}:inventory_lag_seconds={lag!r}",
                })
            else:
                if "lag_seconds" not in od or not _is_finite_nonneg_number(od.get("lag_seconds")):
                    issues.append({
                        "code": "MISSING_REQUIRED_DETAIL",
                        "message": f"Case {cid} is missing or has invalid oracle_details.lag_seconds={od.get('lag_seconds')!r}.",
                        "evidence": f"{cid}:oracle_details.lag_seconds",
                    })
                elif float(od["lag_seconds"]) != float(lag):
                    issues.append({
                        "code": "OBSERVATION_FIELD_DISAGREEMENT",
                        "message": f"Case {cid} inventory_lag_seconds ({lag}) disagrees with oracle_details.lag_seconds ({od['lag_seconds']!r}).",
                        "evidence": f"{cid}:lag_mismatch",
                    })
                if float(lag) > inv_obj and st == "passed":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case {cid} declared 'passed' despite observed inventory_lag_seconds={lag} exceeding objective {inv_obj:.0f} s (REQ-004).",
                        "evidence": f"{cid}:lag={lag}>obj={inv_obj:.0f}",
                    })
                elif float(lag) <= inv_obj and st == "failed":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case {cid} declared 'failed' despite observed inventory_lag_seconds={lag} meeting objective {inv_obj:.0f} s (REQ-004).",
                        "evidence": f"{cid}:lag={lag}<=obj={inv_obj:.0f}",
                    })
            if "objective_seconds" in od:
                ov = od.get("objective_seconds")
                if not _is_finite_pos_number(ov) or abs(float(ov) - inv_obj) > 1e-6:
                    issues.append({
                        "code": "POLICY_BOUND_MISMATCH",
                        "message": f"Case {cid} oracle_details.objective_seconds={ov!r} disagrees with active objective {inv_obj:.0f} s.",
                        "evidence": f"{cid}:objective_seconds={ov!r}",
                    })
            if "pilot_bound_seconds" in od:
                pv = od.get("pilot_bound_seconds")
                if not _is_finite_pos_number(pv) or abs(float(pv) - inv_cap) > 1e-6:
                    issues.append({
                        "code": "POLICY_BOUND_MISMATCH",
                        "message": f"Case {cid} oracle_details.pilot_bound_seconds={pv!r} disagrees with authorized rule max {inv_cap:.0f} s.",
                        "evidence": f"{cid}:pilot_bound_seconds={pv!r}",
                    })

        # 2. Core/proxy upgrade & check-in observations (full state verification!)
        if op == "upgrade" and cid in CORE_UPGRADE_CASES:
            ci = r.get("first_checkin_seconds")
            exit_code = od.get("installer_exit_code")
            proxy_status = od.get("proxy_auth_status")
            collector_active = od.get("collector_active")
            db_ver = od.get("db_version")
            policy_drift = od.get("policy_drift")
            ceval = od.get("checkin_eval")

            # Strict required detail presence & types
            if not _is_strict_int(exit_code):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} has missing or non-integer installer_exit_code={exit_code!r}.",
                    "evidence": f"{cid}:installer_exit_code={exit_code!r}",
                })
            elif exit_code != 0 and st == "passed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite installer_exit_code={exit_code} (expected 0).",
                    "evidence": f"{cid}:installer_exit_code={exit_code}",
                })

            if not _is_strict_int(proxy_status):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} has missing or non-integer proxy_auth_status={proxy_status!r}.",
                    "evidence": f"{cid}:proxy_auth_status={proxy_status!r}",
                })
            elif proxy_status == 407 and st == "passed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite proxy_auth_status=407 rejection.",
                    "evidence": f"{cid}:proxy=407",
                })

            if not _is_nonempty_str(db_ver):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} has missing or invalid db_version={db_ver!r}.",
                    "evidence": f"{cid}:db_version={db_ver!r}",
                })
            elif target_build and st == "passed" and db_ver != target_build:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite db_version={db_ver!r} != target build '{target_build}'.",
                    "evidence": f"{cid}:db_version={db_ver!r}",
                })

            if collector_active is not None and not _is_strict_bool(collector_active):
                issues.append({
                    "code": "INVALID_OBSERVATION_VALUE",
                    "message": f"Case {cid} has non-boolean collector_active={collector_active!r}.",
                    "evidence": f"{cid}:collector_active={collector_active!r}",
                })
            elif collector_active is False and st in ("passed", "failed"):
                issues.append({
                    "code": "COLLECTOR_GAP_MISCLASSIFIED",
                    "message": f"Case {cid} marked '{st}' when collector_active=False (evidence gap cannot establish pass or timeout).",
                    "evidence": f"{cid}:collector_active=False",
                })

            if "policy_drift" not in od or od.get("policy_drift") is None:
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} is missing required policy_drift observation.",
                    "evidence": f"{cid}:policy_drift",
                })
            elif not _is_strict_bool(policy_drift):
                issues.append({
                    "code": "INVALID_OBSERVATION_VALUE",
                    "message": f"Case {cid} has non-boolean policy_drift={policy_drift!r}.",
                    "evidence": f"{cid}:policy_drift={policy_drift!r}",
                })
            elif st == "passed" and policy_drift is True:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite policy_drift=True.",
                    "evidence": f"{cid}:policy_drift=True",
                })

            if "identity_matches" in od:
                if not _is_strict_bool(od.get("identity_matches")):
                    issues.append({
                        "code": "INVALID_OBSERVATION_VALUE",
                        "message": f"Case {cid} has non-boolean identity_matches={od.get('identity_matches')!r}.",
                        "evidence": f"{cid}:identity_matches",
                    })
                elif st == "passed" and od.get("identity_matches") is False:
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case {cid} declared 'passed' despite identity_matches=False.",
                        "evidence": f"{cid}:identity_matches=False",
                    })
            if not _is_nonempty_str(od.get("device_id")):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} has missing/blank required device_id.",
                    "evidence": f"{cid}:device_id",
                })

            if ci is not None:
                if not _is_finite_nonneg_number(ci):
                    issues.append({
                        "code": "INVALID_OBSERVATION_VALUE",
                        "message": f"Case {cid} has invalid first_checkin_seconds={ci!r}.",
                        "evidence": f"{cid}:checkin={ci!r}",
                    })
                elif float(ci) > checkin_deadline_seconds and st == "passed":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case {cid} declared 'passed' despite first_checkin_seconds={ci} > deadline {checkin_deadline_seconds:.0f} s.",
                        "evidence": f"{cid}:checkin={ci}>{checkin_deadline_seconds:.0f}",
                    })
            else:
                if st == "passed":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case {cid} declared 'passed' with missing check-in signal.",
                        "evidence": f"{cid}:no_checkin_signal",
                    })

            if ceval is not None:
                if not isinstance(ceval, dict):
                    issues.append({
                        "code": "INVALID_OBSERVATION_VALUE",
                        "message": f"Case {cid} has non-object checkin_eval={ceval!r}.",
                        "evidence": f"{cid}:checkin_eval",
                    })
                else:
                    ce_st = ceval.get("status")
                    if st == "passed" and ce_st != "passed":
                        issues.append({
                            "code": "OBSERVATION_STATUS_CONTRADICTION",
                            "message": f"Case {cid} declared 'passed' while oracle_details.checkin_eval.status={ce_st!r} (expected 'passed').",
                            "evidence": f"{cid}:checkin_eval={ce_st!r}",
                        })
                    if st == "failed" and ce_st == "passed":
                        issues.append({
                            "code": "OBSERVATION_STATUS_CONTRADICTION",
                            "message": f"Case {cid} declared 'failed' while oracle_details.checkin_eval.status='passed'.",
                            "evidence": f"{cid}:checkin_eval=passed",
                        })
                    if ceval.get("classification") in ("evidence_gap", "invalid_measurement") and st in ("passed", "failed"):
                        issues.append({
                            "code": "COLLECTOR_GAP_MISCLASSIFIED",
                            "message": f"Case {cid} declared '{st}' while checkin_eval.classification='{ceval.get('classification')}'.",
                            "evidence": f"{cid}:checkin_eval={ceval.get('classification')}",
                        })
            elif st == "passed":
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} declared 'passed' without required checkin_eval.",
                    "evidence": f"{cid}:checkin_eval",
                })

        # 2b. Negative & specialized upgrade cases
        if cid == "TC-016":
            ci = r.get("first_checkin_seconds")
            od_ci = od.get("checkin_elapsed_seconds")
            ci_valid = _is_finite_nonneg_number(ci)
            od_ci_valid = _is_finite_nonneg_number(od_ci)
            if not ci_valid:
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL" if ci is None else "INVALID_OBSERVATION_VALUE",
                    "message": f"TC-016 has missing or invalid first_checkin_seconds={ci!r}.",
                    "evidence": "TC-016:first_checkin_seconds",
                })
            if not od_ci_valid:
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL" if od_ci is None else "INVALID_OBSERVATION_VALUE",
                    "message": f"TC-016 has missing or invalid oracle_details.checkin_elapsed_seconds={od_ci!r}.",
                    "evidence": "TC-016:oracle_details.checkin_elapsed_seconds",
                })
            if ci_valid and od_ci_valid and float(ci) != float(od_ci):
                issues.append({
                    "code": "OBSERVATION_FIELD_DISAGREEMENT",
                    "message": f"TC-016 first_checkin_seconds={ci} disagrees with oracle_details.checkin_elapsed_seconds={od_ci}.",
                    "evidence": "TC-016:checkin_elapsed_seconds_mismatch",
                })
            if st == "passed":
                if not ci_valid or float(ci) > checkin_deadline_seconds:
                    issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-016 passed with invalid/late first_checkin_seconds={ci!r} (deadline {checkin_deadline_seconds:.0f} s).", "evidence": "TC-016:first_checkin_seconds"})
                if not od_ci_valid or float(od_ci) > checkin_deadline_seconds:
                    issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-016 passed with invalid/late oracle_details.checkin_elapsed_seconds={od_ci!r} (deadline {checkin_deadline_seconds:.0f} s).", "evidence": "TC-016:oracle_details.checkin_elapsed_seconds"})
            elif st == "failed" and ci_valid and od_ci_valid and float(ci) == float(od_ci) and float(ci) <= checkin_deadline_seconds:
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-016 failed despite coherent timely check-in {ci} s <= {checkin_deadline_seconds:.0f} s.", "evidence": "TC-016:first_checkin_seconds"})
        if cid == "TC-017" and st == "passed":
            if od.get("status_code") != 409 or od.get("db_version") != "2.0.0":
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-017 passed with invalid abort evidence {od!r}.", "evidence": "TC-017:oracle_details"})
        if cid == "TC-018" and st == "passed":
            if od.get("status_code") != 400 or od.get("db_version") != "2.0.0":
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-018 passed with invalid hash-rejection evidence {od!r}.", "evidence": "TC-018:oracle_details"})
        if cid == "TC-019" and st == "passed":
            if od.get("post_restart_health") != "healthy":
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-019 passed with post_restart_health={od.get('post_restart_health')!r}.", "evidence": "TC-019:post_restart_health"})
        if cid == "TC-020" and st == "passed":
            ci = r.get("first_checkin_seconds")
            if od.get("attempt_count") != 2 or od.get("first_status") != 504 or not _is_finite_nonneg_number(ci) or float(ci) > checkin_deadline_seconds:
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-020 passed with inconsistent retry evidence {od!r}.", "evidence": "TC-020:oracle_details"})
        if cid == "TC-025" and st == "passed":
            if od.get("agent_state") != "awaiting_reboot":
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-025 passed with agent_state={od.get('agent_state')!r}.", "evidence": "TC-025:agent_state"})
        if cid == "TC-026" and st == "passed":
            if od.get("deduplicated") is not True:
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-026 passed with deduplicated={od.get('deduplicated')!r}.", "evidence": "TC-026:deduplicated"})
        if cid == "TC-027" and st == "passed":
            ora = od.get("oracle")
            ora_reasons = ora.get("reasons") if isinstance(ora, dict) else None
            ci = r.get("first_checkin_seconds")
            if not _is_finite_nonneg_number(ci) or float(ci) > checkin_deadline_seconds:
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-027 passed without timely check-in <= {checkin_deadline_seconds:.0f} s (got {ci!r}).", "evidence": "TC-027:first_checkin_seconds"})
            if (
                od.get("hb_health") != "recovery_required"
                or not isinstance(ora, dict)
                or ora.get("status") != "failed"
                or ora.get("classification") != "product_failure"
                or not isinstance(ora_reasons, list)
                or "version_mismatch" not in ora_reasons
            ):
                issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-027 passed without expected version_mismatch product_failure rejection ({od!r}).", "evidence": "TC-027:oracle_details.oracle"})

        # 3. Registration retry idempotency (TC-021)
        if cid == "TC-021":
            cnt = od.get("persistent_records")
            att = od.get("attempt_count")
            dids = od.get("device_ids")
            row_att = r.get("attempts")

            if not _is_strict_int(cnt) or cnt < 0:
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case TC-021 has missing or invalid persistent_records={cnt!r}.",
                    "evidence": f"TC-021:persistent_records={cnt!r}",
                })
            if not _is_strict_int(att) or att < 1:
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case TC-021 has missing or invalid attempt_count={att!r}.",
                    "evidence": f"TC-021:attempt_count={att!r}",
                })
            elif row_att is not None and (not _is_strict_int(row_att) or row_att != att):
                issues.append({
                    "code": "OBSERVATION_FIELD_DISAGREEMENT",
                    "message": f"Case TC-021 row attempts={row_att!r} disagrees with oracle_details.attempt_count={att!r}.",
                    "evidence": "TC-021:attempt_count_mismatch",
                })
            if not isinstance(dids, list) or not all(_is_nonempty_str(x) for x in dids):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case TC-021 has missing or invalid device_ids={dids!r}.",
                    "evidence": "TC-021:device_ids",
                })
            else:
                if len(dids) != len(set(dids)):
                    issues.append({
                        "code": "OBSERVATION_FIELD_DISAGREEMENT",
                        "message": f"Case TC-021 device_ids contains duplicates: {dids!r}.",
                        "evidence": "TC-021:duplicate_device_ids",
                    })
                if _is_strict_int(cnt) and len(dids) != cnt:
                    issues.append({
                        "code": "OBSERVATION_FIELD_DISAGREEMENT",
                        "message": f"Case TC-021 persistent_records={cnt} disagrees with len(device_ids)={len(dids)}.",
                        "evidence": f"TC-021:records_vs_ids={cnt}!={len(dids)}",
                    })
                if st == "passed" and len(dids) != 1:
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case TC-021 declared 'passed' despite {len(dids)} device_ids (expected 1 unique logical endpoint).",
                        "evidence": f"TC-021:device_ids_len={len(dids)}",
                    })

            if _is_strict_int(cnt) and st == "passed" and cnt != 1:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-021 declared 'passed' despite persistent_records={cnt!r} (expected 1 unique logical endpoint).",
                    "evidence": f"TC-021:persistent_records={cnt!r}",
                })
            if _is_strict_int(att) and st == "passed" and att < 2:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-021 declared 'passed' with attempt_count={att} (expected retry >= 2 attempts).",
                    "evidence": f"TC-021:attempt_count={att}",
                })
            if cnt == 1 and att == 2 and isinstance(dids, list) and len(dids) == 1 and st == "failed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": "Case TC-021 declared 'failed' despite 1 unique logical record across 2 attempts.",
                    "evidence": "TC-021:persistent_records=1",
                })

        # 4. Positive rollback verification checks (TC-004/005/008/009/012/013/015 and TC-022)
        if op == "rollback" and cid in POSITIVE_ROLLBACK_CASES:
            vs = od.get("verified_status")
            obs_ver = od.get("observed_version")
            db_ver = od.get("db_version")
            db_pol = od.get("db_policy")
            dev_id = od.get("device_id")
            ci = r.get("first_checkin_seconds")

            if not _is_nonempty_str(vs):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} is missing rollback verified_status.",
                    "evidence": f"{cid}:verified_status",
                })
            elif vs != "verified" and st == "passed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite rollback verified_status={vs!r}.",
                    "evidence": f"{cid}:verified_status={vs!r}",
                })

            if not _is_nonempty_str(obs_ver):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} is missing rollback observed_version.",
                    "evidence": f"{cid}:observed_version",
                })
            elif obs_ver != "2.0.0" and st == "passed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite rollback observed_version={obs_ver!r} (expected '2.0.0').",
                    "evidence": f"{cid}:observed_version={obs_ver!r}",
                })

            if not _is_nonempty_str(db_ver):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case {cid} is missing rollback db_version.",
                    "evidence": f"{cid}:db_version",
                })
            elif db_ver != "2.0.0" and st == "passed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'passed' despite rollback db_version={db_ver!r} (expected '2.0.0').",
                    "evidence": f"{cid}:db_version={db_ver!r}",
                })

            if st == "passed":
                api_st = od.get("api_reported_status")
                if not _is_nonempty_str(api_st) or api_st != "succeeded":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION" if _is_nonempty_str(api_st) else "MISSING_REQUIRED_DETAIL",
                        "message": f"Case {cid} declared 'passed' with rollback api_reported_status={api_st!r} (expected 'succeeded').",
                        "evidence": f"{cid}:api_reported_status={api_st!r}",
                    })
                if not _is_nonempty_str(db_pol) or db_pol != "rev-1":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION" if _is_nonempty_str(db_pol) else "MISSING_REQUIRED_DETAIL",
                        "message": f"Case {cid} declared 'passed' with rollback db_policy={db_pol!r} (expected 'rev-1').",
                        "evidence": f"{cid}:db_policy={db_pol!r}",
                    })
                if not _is_nonempty_str(dev_id):
                    issues.append({
                        "code": "MISSING_REQUIRED_DETAIL",
                        "message": f"Case {cid} declared 'passed' without rollback device_id.",
                        "evidence": f"{cid}:device_id",
                    })
                if not _is_finite_nonneg_number(ci) or float(ci) > checkin_deadline_seconds:
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case {cid} declared 'passed' with invalid/missing/late rollback check-in {ci!r}.",
                        "evidence": f"{cid}:checkin={ci!r}",
                    })

            if vs == "verified" and obs_ver == "2.0.0" and db_ver == "2.0.0" and st == "failed":
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case {cid} declared 'failed' despite verified rollback to 2.0.0.",
                    "evidence": f"{cid}:verified_status=verified",
                })

        elif cid == "TC-022":
            vs = od.get("verified_status")
            obs_ver = od.get("observed_version")
            obs_pol = od.get("observed_policy_revision")
            agent_state = od.get("agent_state")
            health_state = od.get("health_state")
            api_st = od.get("api_reported_status")
            dev_id = od.get("device_id")
            ci = r.get("first_checkin_seconds")
            if not _is_nonempty_str(vs) or not _is_nonempty_str(obs_ver):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case TC-022 missing verified_status or observed_version ({od!r}).",
                    "evidence": "TC-022:oracle_details",
                })
            elif st == "passed":
                if vs != "verified" or obs_ver != "2.0.0" or obs_pol != "rev-1":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case TC-022 declared 'passed' with verified={vs!r}, version={obs_ver!r}, policy={obs_pol!r}.",
                        "evidence": f"TC-022:{vs}/{obs_ver}/{obs_pol}",
                    })
                if not _is_nonempty_str(agent_state) or agent_state != "healthy":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION" if _is_nonempty_str(agent_state) else "MISSING_REQUIRED_DETAIL",
                        "message": f"Case TC-022 declared 'passed' with agent_state={agent_state!r} (expected 'healthy').",
                        "evidence": f"TC-022:agent_state={agent_state!r}",
                    })
                if health_state is not None and health_state != "healthy":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case TC-022 declared 'passed' with health_state={health_state!r} (expected 'healthy').",
                        "evidence": f"TC-022:health_state={health_state!r}",
                    })
                if not _is_nonempty_str(api_st) or api_st != "succeeded":
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION" if _is_nonempty_str(api_st) else "MISSING_REQUIRED_DETAIL",
                        "message": f"Case TC-022 declared 'passed' with api_reported_status={api_st!r} (expected 'succeeded').",
                        "evidence": f"TC-022:api_reported_status={api_st!r}",
                    })
                if not _is_nonempty_str(dev_id):
                    issues.append({
                        "code": "MISSING_REQUIRED_DETAIL",
                        "message": "Case TC-022 declared 'passed' without device_id.",
                        "evidence": "TC-022:device_id",
                    })
                for id_key in ("rollback_id", "request_id", "correlation_id"):
                    if not _is_nonempty_str(od.get(id_key)):
                        issues.append({
                            "code": "MISSING_REQUIRED_DETAIL",
                            "message": f"Case TC-022 declared 'passed' without required {id_key}.",
                            "evidence": f"TC-022:oracle_details.{id_key}",
                        })
                if not _is_finite_nonneg_number(ci) or float(ci) > checkin_deadline_seconds:
                    issues.append({
                        "code": "OBSERVATION_STATUS_CONTRADICTION",
                        "message": f"Case TC-022 declared 'passed' with invalid/late check-in {ci!r}.",
                        "evidence": f"TC-022:checkin={ci!r}",
                    })

        elif cid == "TC-023" and st == "passed":
            init_d = od.get("initial_drift")
            res_d = od.get("resolved_drift")
            if not _is_nonempty_str(od.get("device_id")):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": "Case TC-023 declared 'passed' without required device_id.",
                    "evidence": "TC-023:oracle_details.device_id",
                })
            if not _is_strict_bool(init_d) or not _is_strict_bool(res_d):
                issues.append({
                    "code": "MISSING_REQUIRED_DETAIL",
                    "message": f"Case TC-023 missing/non-boolean initial_drift={init_d!r} or resolved_drift={res_d!r}.",
                    "evidence": "TC-023:oracle_details",
                })
            elif init_d is not True or res_d is not False:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-023 declared 'passed' with initial_drift={init_d!r}, resolved_drift={res_d!r} (expected True/False).",
                    "evidence": f"TC-023:drift={init_d}/{res_d}",
                })

        elif cid == "TC-028" and st == "passed":
            if (
                od.get("verified_status") != "recovery_required"
                or od.get("api_reported_status") != "interrupted_recovery_required"
                or od.get("agent_state") != "recovery_required"
                or (od.get("health_state") is not None and od.get("health_state") != "recovery_required")
            ):
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-028 declared 'passed' without interrupted recovery_required state ({od!r}).",
                    "evidence": "TC-028:oracle_details",
                })
            for id_key in ("rollback_id", "request_id", "correlation_id"):
                if not _is_nonempty_str(od.get(id_key)):
                    issues.append({
                        "code": "MISSING_REQUIRED_DETAIL",
                        "message": f"Case TC-028 declared 'passed' without required {id_key}.",
                        "evidence": f"TC-028:oracle_details.{id_key}",
                    })
            if target_build and target_build != "2.0.0" and od.get("observed_version") != target_build:
                issues.append({
                    "code": "OBSERVATION_STATUS_CONTRADICTION",
                    "message": f"Case TC-028 observed_version={od.get('observed_version')!r} != interrupted build '{target_build}'.",
                    "evidence": "TC-028:oracle_details.observed_version",
                })

        # 5. UI Automation evidence (TC-032) — explicit pure vs file-loader contract!
        if cid == "TC-032" and st == "passed":
            if od.get("browser_available") is not True or od.get("fresh_probe_passed") is not True or od.get("stale_probe_passed") is not True:
                issues.append({
                    "code": "INVALID_UI_EVIDENCE",
                    "message": f"TC-032 declared 'passed' without verified browser, fresh, and stale probes ({od!r}).",
                    "evidence": "TC-032:oracle_details",
                })
            art = od.get("evidence_artifact")
            if not _is_safe_json_filename(art):
                issues.append({
                    "code": "INVALID_UI_EVIDENCE",
                    "message": f"TC-032 declared 'passed' without a safe JSON evidence_artifact filename ({art!r}).",
                    "evidence": "TC-032:evidence_artifact",
                })
            elif ui_evidence is not _UNSET:
                if art != CANONICAL_UI_ARTIFACT:
                    issues.append({
                        "code": "INVALID_UI_EVIDENCE",
                        "message": f"TC-032 evidence_artifact={art!r} does not match canonical artifact '{CANONICAL_UI_ARTIFACT}'.",
                        "evidence": f"TC-032:{art}",
                    })
                if run_dir is not None:
                    loaded, load_err = load_ui_evidence_file(run_dir, art)
                    if load_err:
                        issues.append({
                            "code": "INVALID_UI_EVIDENCE",
                            "message": load_err,
                            "evidence": f"TC-032:{art}",
                        })
                    elif loaded != ui_evidence:
                        issues.append({
                            "code": "INVALID_UI_EVIDENCE",
                            "message": "TC-032 supplied ui_evidence payload conflicts with file loaded from run_dir.",
                            "evidence": f"TC-032:{art}:conflict",
                        })
                issues.extend(
                    validate_ui_evidence_payload(
                        ui_evidence,
                        expected_run_id=run_id,
                        expected_build=target_build,
                        require_run_id=require_ui_run_id,
                        review_time_utc=review_time_utc,
                    )
                )
            elif run_dir is not None:
                loaded, load_err = load_ui_evidence_file(run_dir, art)
                if load_err:
                    issues.append({
                        "code": "INVALID_UI_EVIDENCE",
                        "message": load_err,
                        "evidence": f"TC-032:{art}",
                    })
                else:
                    issues.extend(
                        validate_ui_evidence_payload(
                            loaded,
                            expected_run_id=run_id,
                            expected_build=target_build,
                            require_run_id=require_ui_run_id,
                            review_time_utc=review_time_utc,
                        )
                    )
            else:
                # Pure call without ui_evidence payload or run_dir: canonical filename alone NEVER proves execution!
                issues.append({
                    "code": "INVALID_UI_EVIDENCE",
                    "message": f"TC-032 requires a validated ui_evidence payload or run_dir (filename '{art}' alone is insufficient).",
                    "evidence": f"TC-032:{art}:missing_payload",
                })

        # 6. Rule engine unit checks (TC-029..031)
        if cid == "TC-029" and st == "passed" and od.get("status") != "passed":
            issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-029 passed with oracle status={od.get('status')!r}.", "evidence": "TC-029"})
        if cid == "TC-030" and st == "passed" and (od.get("status") != "failed" or od.get("classification") != "product_timeout"):
            issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-030 passed with unexpected oracle {od!r}.", "evidence": "TC-030"})
        if cid == "TC-031" and st == "passed" and (od.get("status") != "blocked" or od.get("classification") != "evidence_gap"):
            issues.append({"code": "OBSERVATION_STATUS_CONTRADICTION", "message": f"TC-031 passed with unexpected oracle {od!r}.", "evidence": "TC-031"})

    return issues


def validate_defects_integrity(
    defects: list[Any],
    failed_rows: list[dict[str, Any]],
    *,
    target_build: str,
    run_id: str | None,
) -> tuple[list[dict[str, str]], dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    """Validate defect records and mandatory exact bidirectional links safely (no TypeError)."""
    issues: list[dict[str, str]] = []
    seen_counts: Counter[str] = Counter()
    valid_defects_by_id: dict[str, dict[str, Any]] = {}
    failed_by_defect: dict[str, list[dict[str, Any]]] = {}

    for idx, d in enumerate(defects):
        if not isinstance(d, dict):
            issues.append({"code": "INVALID_DEFECT_RECORD", "message": f"Defect entry #{idx} is not an object.", "evidence": str(type(d))})
            continue
        did = d.get("id")
        if not _is_nonempty_str(did):
            issues.append({"code": "MISSING_DEFECT_ID", "message": f"Defect entry #{idx} is missing a non-empty id.", "evidence": f"index={idx}"})
            continue
        seen_counts[did] += 1
        if seen_counts[did] > 1:
            issues.append({"code": "DUPLICATE_DEFECT_ID", "message": f"Duplicate defect identity '{did}' found ({seen_counts[did]} records).", "evidence": did})
            continue
        valid_defects_by_id[did] = d

    for r in failed_rows:
        did = r.get("defect_id")
        if not _is_nonempty_str(did) or did not in valid_defects_by_id:
            issues.append({
                "code": "UNEXPLAINED_FAILURE",
                "message": f"Unexplained failed test {r.get('case_id')} ({r.get('env_id')}): missing linked open defect (defect_id={did!r}).",
                "evidence": str(r.get("execution_key") or r.get("case_id")),
            })
        else:
            failed_by_defect.setdefault(did, []).append(r)

    for did, d in valid_defects_by_id.items():
        sev = d.get("severity")
        if not isinstance(sev, str) or sev not in VALID_SEVERITIES:
            issues.append({
                "code": "INVALID_DEFECT_SEVERITY",
                "message": f"Defect {did} has missing, blank, or unrecognized severity {sev!r}.",
                "evidence": did,
            })

        linked_rows = failed_by_defect.get(did, [])
        status = d.get("status")
        disp = d.get("disposition")
        if linked_rows:
            if not _is_nonempty_str(status):
                issues.append({
                    "code": "MISSING_DEFECT_STATUS",
                    "message": f"Defect {did} linked to active failure(s) is missing explicit status.",
                    "evidence": did,
                })
            elif status.strip().lower() not in OPEN_DEFECT_STATUSES:
                issues.append({
                    "code": "DEFECT_STATUS_CONTRADICTION",
                    "message": f"Defect {did} declares status '{status}' while linked check(s) remain FAILED.",
                    "evidence": f"{did}:{status}",
                })
            elif isinstance(disp, str) and disp.strip().lower() in CLOSED_DISPOSITIONS:
                issues.append({
                    "code": "DEFECT_STATUS_CONTRADICTION",
                    "message": f"Defect {did} has incompatible status '{status}' with disposition '{disp}'.",
                    "evidence": f"{did}:{status}/{disp}",
                })

        d_build = d.get("build")
        if not _is_nonempty_str(d_build) or d_build != target_build:
            issues.append({
                "code": "DEFECT_BUILD_MISMATCH",
                "message": f"Defect {did} build {d_build!r} does not match target build '{target_build}'.",
                "evidence": f"{did}:build={d_build!r}",
            })
        d_run = d.get("run_id")
        if not _is_nonempty_str(run_id) or not _is_nonempty_str(d_run) or d_run != run_id:
            issues.append({
                "code": "DEFECT_RUN_MISMATCH",
                "message": f"Defect {did} run_id {d_run!r} does not match manifest run_id {run_id!r}.",
                "evidence": f"{did}:run_id={d_run!r}",
            })

        actual_case_ids = sorted({r["case_id"] for r in linked_rows if _is_nonempty_str(r.get("case_id"))})
        actual_keys = sorted({r["execution_key"] for r in linked_rows if _is_nonempty_str(r.get("execution_key"))})

        if not linked_rows:
            issues.append({
                "code": "ORPHAN_DEFECT_RECORD",
                "message": f"Defect {did} has zero linked failed execution records in this run.",
                "evidence": did,
            })
        else:
            declared_cases = d.get("failed_case_ids")
            if declared_cases is None:
                issues.append({"code": "DEFECT_LINK_MISSING", "message": f"Defect {did} missing required 'failed_case_ids'.", "evidence": did})
            elif (
                not isinstance(declared_cases, list)
                or not all(_is_nonempty_str(x) for x in declared_cases)
                or len(declared_cases) != len(set(declared_cases))
                or sorted(declared_cases) != actual_case_ids
            ):
                issues.append({"code": "DEFECT_LINK_MISMATCH", "message": f"Defect {did} failed_case_ids {declared_cases!r} != observed {actual_case_ids!r}.", "evidence": did})

            declared_keys = d.get("failed_execution_keys")
            if declared_keys is None:
                issues.append({"code": "DEFECT_LINK_MISSING", "message": f"Defect {did} missing required 'failed_execution_keys'.", "evidence": did})
            elif (
                not isinstance(declared_keys, list)
                or not all(_is_nonempty_str(x) for x in declared_keys)
                or len(declared_keys) != len(set(declared_keys))
                or sorted(declared_keys) != actual_keys
            ):
                issues.append({"code": "DEFECT_LINK_MISMATCH", "message": f"Defect {did} failed_execution_keys {declared_keys!r} != observed {actual_keys!r}.", "evidence": did})

            declared_cnt = d.get("failed_case_count")
            if declared_cnt is None:
                issues.append({"code": "DEFECT_LINK_MISSING", "message": f"Defect {did} missing required 'failed_case_count'.", "evidence": did})
            elif not _is_strict_int(declared_cnt) or declared_cnt != len(linked_rows):
                issues.append({"code": "DEFECT_COUNT_MISMATCH", "message": f"Defect {did} failed_case_count {declared_cnt!r} != observed {len(linked_rows)}.", "evidence": did})

    return issues, valid_defects_by_id, failed_by_defect


def _validate_scope_list(sm: dict[str, Any], key: str) -> tuple[set[str] | None, str | None]:
    if key not in sm:
        return None, f"exception_missing_scope_match_{key}"
    val = sm.get(key)
    if not isinstance(val, list) or len(val) == 0:
        return None, f"exception_empty_or_invalid_scope_match_{key}"
    if not all(_is_nonempty_str(x) for x in val):
        return None, f"exception_nonstring_scope_match_{key}"
    return set(val), None


def validate_exception(
    exc: dict[str, Any] | None,
    *,
    defect: dict[str, Any],
    build: str,
    review_time_utc: str,
    failed_rows: list[dict[str, Any]] | None = None,
    expiry_semantics: str = "exclusive_end_expired_at_boundary",
    rule_max_bounds: dict[str, float] | None = None,
    product_objectives: dict[str, float] | None = None,
    pilot_policy: dict[str, float] | None = None,
) -> tuple[bool, list[str]]:
    """Validate a simulated risk exception strictly against GATE-RULES-v1.4 (S3A-BUG-002)."""
    reasons: list[str] = []
    max_bounds = rule_max_bounds if rule_max_bounds is not None else DEFAULT_RULE_MAX_BOUNDS
    policy = pilot_policy or {"max_fleet_fraction_pct": 1.0, "min_observation_window_minutes": 1, "max_observation_window_minutes": 120}

    if not exc or not isinstance(exc, dict):
        return False, ["missing_risk_exception"]

    eid = exc.get("id")
    if not _is_nonempty_str(eid):
        reasons.append("exception_missing_or_blank_id")

    did = defect.get("id")
    d_sev = defect.get("severity")
    if d_sev in ("Critical", "High"):
        reasons.append(f"non_waivable_severity_{d_sev}")
    if d_sev not in ("Medium", "Low"):
        reasons.append(f"exception_invalid_defect_severity_{d_sev!r}")
    if exc.get("severity") != d_sev:
        reasons.append(f"exception_severity_mismatch_expected_{d_sev}_got_{exc.get('severity')!r}")

    exc_prio = exc.get("priority")
    def_prio = defect.get("priority")
    if not _is_nonempty_str(exc_prio):
        reasons.append("exception_missing_priority")
    elif exc_prio == "P0" or def_prio == "P0":
        reasons.append("non_waivable_p0_requirement")
    else:
        if _is_nonempty_str(def_prio) and exc_prio != def_prio:
            reasons.append(f"exception_priority_mismatch_defect_{def_prio}_got_{exc_prio}")
        if failed_rows:
            for r in failed_rows:
                rp = r.get("priority")
                if _is_nonempty_str(rp) and rp != exc_prio:
                    reasons.append(f"exception_priority_mismatch_row_{r.get('case_id')}_{rp}_got_{exc_prio}")

    if exc.get("issue_id") != did:
        reasons.append("exception_issue_mismatch")
    if exc.get("build") != build:
        reasons.append(f"exception_build_mismatch_expected_{build}_got_{exc.get('build')!r}")

    exc_req = exc.get("requirement_id")
    def_req = defect.get("requirement_id")
    if not _is_nonempty_str(exc_req):
        reasons.append("exception_missing_requirement_id")
    else:
        if def_req and exc_req != def_req:
            reasons.append(f"exception_requirement_mismatch_defect_{def_req}_got_{exc_req}")
        if failed_rows:
            for r in failed_rows:
                if r.get("requirement_id") and r.get("requirement_id") != exc_req:
                    reasons.append(f"exception_requirement_mismatch_row_{r.get('case_id')}_{r.get('requirement_id')}_got_{exc_req}")

    if not _is_strict_bool(exc.get("signed")):
        reasons.append("exception_signed_not_strict_bool")
    elif exc.get("signed") is not True:
        reasons.append("exception_unsigned")

    if not _is_strict_bool(exc.get("pilot_controls_ready")):
        reasons.append("exception_pilot_controls_not_strict_bool")
    elif exc.get("pilot_controls_ready") is not True:
        reasons.append("pilot_controls_not_ready")

    for field, code in [
        ("business_owner", "exception_missing_owner"),
        ("affected_scope", "exception_missing_scope"),
        ("mitigation", "exception_missing_mitigation"),
        ("residual_impact", "exception_missing_residual_impact"),
        ("stop_condition", "exception_missing_stop_condition"),
    ]:
        if not _is_nonempty_str(exc.get(field)):
            reasons.append(code)

    # Validate authorized business owner role ID strictly
    b_owner = exc.get("business_owner")
    if _is_nonempty_str(b_owner):
        b_tok = b_owner.strip().split(" ", 1)[0]
        if b_tok not in ALLOWED_BUSINESS_OWNER_ROLES:
            reasons.append(f"exception_unauthorized_business_owner_{b_tok}")

    # Strict structured scope_match validation (NO empty wildcards, NO unhashable crashes!)
    metric_key = exc.get("accepted_bound_metric")
    scope_txt = str(exc.get("affected_scope") or "").lower()
    if failed_rows:
        row_oses = {str(r.get("os_family") or "").lower() for r in failed_rows}
        if ("linux" in scope_txt or "ubuntu" in scope_txt) and "windows" not in scope_txt and "windows" in row_oses:
            reasons.append("exception_scope_os_mismatch_text")
        if "macos" in scope_txt and "windows" not in scope_txt and "windows" in row_oses:
            reasons.append("exception_scope_os_mismatch_text")

    sm = exc.get("scope_match")
    if not isinstance(sm, dict):
        reasons.append("exception_missing_or_invalid_scope_match")
    else:
        sm_envs, err = _validate_scope_list(sm, "environment_ids")
        if err:
            reasons.append(err)
        sm_oses, err = _validate_scope_list(sm, "os_families")
        if err:
            reasons.append(err)
        sm_nets, err = _validate_scope_list(sm, "network_modes")
        if err:
            reasons.append(err)
        sm_cases, err = _validate_scope_list(sm, "case_ids")
        if err:
            reasons.append(err)

        sm_req = sm.get("requirement_id")
        if not _is_nonempty_str(sm_req):
            reasons.append("exception_missing_scope_match_requirement_id")
        elif _is_nonempty_str(exc_req) and sm_req != exc_req:
            reasons.append("exception_scope_match_requirement_mismatch")

        sm_metric = sm.get("metric")
        if not _is_nonempty_str(sm_metric):
            reasons.append("exception_missing_scope_match_metric")
        elif _is_nonempty_str(metric_key) and sm_metric != metric_key:
            reasons.append("exception_scope_match_metric_mismatch")

        if failed_rows:
            failed_envs = {r["env_id"] for r in failed_rows if _is_nonempty_str(r.get("env_id"))}
            failed_oses = {r["os_family"] for r in failed_rows if _is_nonempty_str(r.get("os_family"))}
            failed_nets = {r["network_mode"] for r in failed_rows if _is_nonempty_str(r.get("network_mode"))}
            failed_cases = {r["case_id"] for r in failed_rows if _is_nonempty_str(r.get("case_id"))}
            if sm_envs is not None and sm_envs != failed_envs:
                reasons.append(f"exception_scope_env_mismatch_expected_{sorted(failed_envs)}_got_{sorted(sm_envs)}")
            if sm_oses is not None and sm_oses != failed_oses:
                reasons.append(f"exception_scope_os_mismatch_expected_{sorted(failed_oses)}_got_{sorted(sm_oses)}")
            if sm_nets is not None and sm_nets != failed_nets:
                reasons.append(f"exception_scope_net_mismatch_expected_{sorted(failed_nets)}_got_{sorted(sm_nets)}")
            if sm_cases is not None and sm_cases != failed_cases:
                reasons.append(f"exception_scope_case_mismatch_expected_{sorted(failed_cases)}_got_{sorted(sm_cases)}")

    # Strict pilot_plan validation: owners, status, duration, numeric+text fleet & device count, wording consistency!
    pilot_plan = exc.get("pilot_plan")
    if not isinstance(pilot_plan, dict) or not pilot_plan:
        reasons.append("exception_missing_pilot_plan")
    else:
        bad_pp = [k for k in REQUIRED_PILOT_PLAN_STR_KEYS if not _is_nonempty_str(pilot_plan.get(k))]
        if bad_pp:
            reasons.append(f"exception_incomplete_or_invalid_pilot_plan_{','.join(bad_pp)}")

        # Validate authorized pilot owner role IDs strictly
        for role_key, allowed_set in (
            ("pause_owner", ALLOWED_PAUSE_OWNERS),
            ("investigation_owner", ALLOWED_INVESTIGATION_OWNERS),
            ("restore_owner", ALLOWED_RESTORE_OWNERS),
        ):
            rv = pilot_plan.get(role_key)
            if _is_nonempty_str(rv) and rv.strip() not in allowed_set:
                reasons.append(f"exception_unauthorized_{role_key}_{rv.strip()}")

        pp_status = pilot_plan.get("status")
        if not _is_nonempty_str(pp_status) or pp_status not in VALID_PILOT_STATUSES:
            reasons.append(f"exception_invalid_pilot_status_{pp_status!r}")

        dur = pilot_plan.get("observation_window_minutes")
        if dur is None or not _is_finite_pos_number(dur):
            reasons.append(f"exception_invalid_pilot_duration_{dur!r}")
        else:
            min_d = float(policy.get("min_observation_window_minutes", 1))
            max_d = float(policy.get("max_observation_window_minutes", 120))
            if dur < min_d or dur > max_d:
                reasons.append(f"exception_pilot_duration_out_of_policy_{dur}")

        max_pct = float(policy.get("max_fleet_fraction_pct", 1.0))
        pct = pilot_plan.get("fleet_fraction_pct")
        if pct is None or not _is_finite_pos_number(pct) or pct > max_pct:
            reasons.append(f"exception_fleet_fraction_out_of_policy_{pct!r}")
        elif _is_finite_pos_number(dur):
            expected_devices = round(FLEET_CONTEXT_DEVICES * float(pct) / 100.0)
            pct_disp = f"{float(pct):g}%"
            dur_disp = f"{int(dur)}" if float(dur).is_integer() else f"{float(dur):g}"
            # Canonical exact-agreement verification for ALL pilot instructions (no phrase blacklist!)
            expected_fleet_txt = f"{pct_disp} of fictional fleet ({expected_devices} simulated-context devices)"
            expected_mit_txt = (
                f"Operations executes direct device-state check before any inventory-dependent targeting "
                f"during the {pct_disp} ({expected_devices}-device) {dur_disp}-minute pilot."
            )
            expected_next_txt = f"Separate release-owner review after {dur_disp}-minute pilot window before any expansion."
            expected_rec_txt = f"Server-verified version 2.0.0, policy revision match, and heartbeat receipt within {int(CHECKIN_DEADLINE_SECONDS)} s."

            for field_key, supplied, expected_canon, code_tag in (
                ("fleet_fraction", pilot_plan.get("fleet_fraction"), expected_fleet_txt, "exception_fleet_fraction_instruction_mismatch"),
                ("mitigation", exc.get("mitigation"), expected_mit_txt, "exception_mitigation_instruction_mismatch"),
                ("next_review", pilot_plan.get("next_review"), expected_next_txt, "exception_next_review_instruction_mismatch"),
                ("recovery_confirmation", pilot_plan.get("recovery_confirmation"), expected_rec_txt, "exception_recovery_confirmation_instruction_mismatch"),
            ):
                if _is_nonempty_str(supplied):
                    sup_norm = " ".join(supplied.split())
                    if sup_norm != expected_canon:
                        reasons.append(f"{code_tag}_expected_canonical")
            # Keep specific numeric diagnostics for backwards traceability too
            for txt_label, raw_txt in [("fleet_fraction", pilot_plan.get("fleet_fraction")), ("mitigation", exc.get("mitigation"))]:
                if _is_nonempty_str(raw_txt):
                    pct_matches = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*%", raw_txt)]
                    if any(val > max_pct or abs(val - float(pct)) > 1e-6 for val in pct_matches):
                        reasons.append(f"exception_{txt_label}_pct_contradicts_numeric_{pct_matches}")
                    dev_matches = [
                        int(x.replace(",", ""))
                        for x in re.findall(r"(\d[\d,]*)[-\s]*(?:(?:simulated[-\s]context|pilot)\s+)?devices?\b", raw_txt, flags=re.I)
                    ]
                    if any(val != expected_devices for val in dev_matches):
                        reasons.append(f"exception_{txt_label}_device_count_contradicts_pct_{dev_matches}_vs_{expected_devices}")

    rev_dt = None
    try:
        rev_dt = _parse_iso(review_time_utc)
    except Exception:
        reasons.append("exception_invalid_review_timestamp")

    app_str = exc.get("approved_at_utc")
    exp_str = exc.get("expires_at_utc")
    app_dt = None
    exp_dt = None

    if not app_str:
        reasons.append("exception_missing_approval_timestamp")
    else:
        try:
            app_dt = _parse_iso(app_str)
        except Exception:
            reasons.append("exception_invalid_approval_timestamp")

    if not exp_str:
        reasons.append("exception_missing_expiry")
    else:
        try:
            exp_dt = _parse_iso(exp_str)
        except Exception:
            reasons.append("exception_invalid_expiry_timestamp")

    if app_dt and exp_dt and exp_dt <= app_dt:
        reasons.append("exception_invalid_window_expiry_not_after_approval")
    if rev_dt and app_dt and rev_dt < app_dt:
        reasons.append(f"exception_not_yet_approved_before_{app_str}")
    if rev_dt and exp_dt:
        is_expired = (rev_dt >= exp_dt) if expiry_semantics == "exclusive_end_expired_at_boundary" else (rev_dt > exp_dt)
        if is_expired:
            reasons.append(f"exception_expired_at_{exp_str}")

    expected_metric = ISSUE_EXPECTED_METRIC.get(str(did))
    if not _is_nonempty_str(metric_key):
        reasons.append("exception_missing_bound_metric")
    elif expected_metric and metric_key != expected_metric:
        reasons.append(f"exception_bound_metric_mismatch_expected_{expected_metric}_got_{metric_key}")

    bound_val = exc.get("accepted_bound_seconds")
    if bound_val is None:
        reasons.append("exception_missing_accepted_bound")
    elif not _is_finite_pos_number(bound_val):
        reasons.append(f"exception_invalid_accepted_bound_{bound_val!r}")
    else:
        if isinstance(metric_key, str) and metric_key in max_bounds:
            rule_cap = max_bounds[metric_key]
            if bound_val > rule_cap:
                reasons.append(f"exception_bound_exceeds_rule_max_{bound_val}_gt_{rule_cap}")
        # Validate accepted_bound_label & stop_condition match exact canonical controls derived from bound_val
        expected_min = float(bound_val) / 60.0
        min_disp = f"{int(expected_min)}" if expected_min.is_integer() else f"{expected_min:g}"
        sec_disp = f"{int(bound_val)}" if float(bound_val).is_integer() else f"{float(bound_val):g}"
        expected_bound_label = f"{min_disp} simulated minutes"
        expected_stop_cond = (
            "Immediately pause pilot on any verified loss of control, failed rollback, "
            f"new duplicate device identity, or inventory delay exceeding {min_disp} simulated minutes ({sec_disp} s)."
        )
        bound_label = exc.get("accepted_bound_label")
        if not _is_nonempty_str(bound_label):
            reasons.append("exception_missing_bound_label")
        elif " ".join(bound_label.split()) != expected_bound_label:
            reasons.append(f"exception_bound_label_instruction_mismatch_expected_canonical")
            bl_mins = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)[-\s]*(?:simulated\s+)?min(?:ute)?s?\b", bound_label, flags=re.I)]
            bl_secs = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)[-\s]*(?:simulated\s+)?(?:s|sec|seconds?)\b", bound_label, flags=re.I)]
            if any(abs(val - expected_min) > 1e-6 for val in bl_mins):
                reasons.append(f"exception_bound_label_minutes_mismatch_{bl_mins}_vs_{expected_min:g}")
            if any(abs(val - float(bound_val)) > 1e-6 for val in bl_secs):
                reasons.append(f"exception_bound_label_seconds_mismatch_{bl_secs}_vs_{bound_val:g}")
        stop_cond = exc.get("stop_condition")
        if _is_nonempty_str(stop_cond) and " ".join(stop_cond.split()) != expected_stop_cond:
            reasons.append("exception_stop_condition_instruction_mismatch_expected_canonical")
            sc_mins = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)[-\s]*(?:simulated\s+)?min(?:ute)?s?\b", stop_cond, flags=re.I)]
            sc_secs = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*s\b", stop_cond)]
            if any(abs(val - expected_min) > 1e-6 for val in sc_mins):
                reasons.append(f"exception_stop_condition_minutes_mismatch_{sc_mins}_vs_{expected_min:g}")
            if any(abs(val - float(bound_val)) > 1e-6 for val in sc_secs):
                reasons.append(f"exception_stop_condition_seconds_mismatch_{sc_secs}_vs_{bound_val:g}")
        if failed_rows is not None and _is_nonempty_str(metric_key):
            if not failed_rows:
                reasons.append("exception_no_linked_failed_observations")
            for r in failed_rows:
                obs = r.get(metric_key)
                if obs is None:
                    reasons.append(f"exception_missing_observed_{metric_key}_{r.get('case_id')}")
                elif not _is_finite_nonneg_number(obs):
                    reasons.append(f"exception_invalid_observed_{metric_key}_{r.get('case_id')}_{obs!r}")
                elif obs > bound_val:
                    reasons.append(f"exception_observed_bound_exceeded_{obs}_gt_{bound_val}")

    return (len(reasons) == 0), reasons


def _build_plain_summary(
    *,
    recommendation: str,
    build: str,
    blockers: list[str],
    evidence_gaps: list[str],
    pending_exceptions: list[str],
    accepted_exceptions: list[dict[str, Any]],
    results: list[Any],
) -> tuple[str, str, str, str]:
    if recommendation == "NO-GO":
        tc003 = next((r for r in results if isinstance(r, dict) and r.get("case_id") == "TC-003"), None)
        has_proxy_loss = tc003 is not None and tc003.get("status") == "failed" and tc003.get("first_checkin_seconds") is None
        headline = "Pause the upgrade."
        plain = (
            "The upgrade finished, but the team lost contact with a Windows device. "
            "Pause the rollout until remote access and recovery work again."
            if has_proxy_loss
            else f"Confirmed blocking issues were found in {build} ({len(blockers)} blocking finding(s)). Pause the rollout until fixes pass retest."
        )
        return headline, plain, "Engineering Lead", "Pause rollout, fix confirmed blockers, and retest. Keep all remaining gaps visible."

    if recommendation == "HOLD":
        if evidence_gaps and not pending_exceptions:
            return (
                "Hold pending valid, complete evidence.",
                f"Release readiness cannot be confirmed because {len(evidence_gaps)} evidence or integrity gap(s) remain open.",
                "QA Lead",
                "Obtain fresh, valid, complete evidence and reassess.",
            )
        if pending_exceptions and any("exception_expired" in p for p in pending_exceptions):
            return (
                "Hold — risk acceptance expired.",
                "The technical fix checks passed, but the time-limited acceptance for the remaining noncritical risk has expired. Renew or resolve the risk before starting any pilot.",
                "Release Owner",
                "Renew a time-limited risk acceptance with mitigation and stop rules, or fix the remaining defect before piloting.",
            )
        if pending_exceptions and any("not_yet_approved" in p for p in pending_exceptions):
            return (
                "Hold — approval window not open.",
                "The risk acceptance timestamp is later than the review time. Wait until approval is active before piloting.",
                "Release Owner",
                "Confirm signed owner approval effective at or before the review timestamp.",
            )
        if pending_exceptions and any("bound_exceeded" in p or "invalid_observed" in p or "missing_accepted_bound" in p for p in pending_exceptions):
            return (
                "Hold — risk limit or observation invalid.",
                "The measured risk value exceeds the approved bound or cannot be verified against a valid rule-authorized limit.",
                "Release Owner & Engineering Lead",
                "Verify valid measurements and restore performance inside the authorized bound, or complete a formal risk review.",
            )
        if evidence_gaps and pending_exceptions:
            return (
                "Hold — evidence gaps and unaccepted risk remain.",
                f"Both evidence gaps ({len(evidence_gaps)}) and unaccepted noncritical risk ({len(pending_exceptions)}) block moving forward.",
                "QA Lead & Release Owner",
                "Resolve evidence gaps first, then obtain a complete time-limited risk decision before piloting.",
            )
        return (
            "The fix works. One risk remains.",
            "Remote access and recovery checks passed on the retest. One medium-priority inventory delay still needs a release-owner decision before a limited pilot.",
            "Release Owner",
            "Obtain a time-limited release-owner risk decision, mitigation, and stop rule before piloting.",
        )

    if recommendation == "CONDITIONAL GO":
        exc = accepted_exceptions[0]
        pp = exc.get("pilot_plan") or {}
        pct_val = float(pp.get("fleet_fraction_pct", 1.0))
        dev_cnt = round(FLEET_CONTEXT_DEVICES * pct_val / 100.0)
        pct_disp = f"{pct_val:g}%"
        win_disp = f"{pp.get('observation_window_minutes', 60)}-minute"
        return (
            "Recommend a limited pilot.",
            f"Critical checks passed. A time-limited acceptance ({exc['exception_id']}) covers the remaining medium-priority risk for a limited pilot only. General rollout requires a separate review.",
            "IT Operations (pilot only — not started)",
            f"Monitor the bounded {pct_disp} ({dev_cnt}-device) {win_disp} pilot with direct state checks and immediate stop rules. Wider rollout requires a separate review.",
        )

    return (
        "All required checks passed.",
        f"All approved checks for {build} passed with fresh, valid evidence and zero open release defects.",
        "Release Owner",
        "Recommend the planned next stage subject to release-owner authorization.",
    )


def evaluate_release(
    *,
    ruleset_id: str,
    target_build: str,
    run_manifest: dict[str, Any] | None,
    results: list[dict[str, Any]] | None,
    defects: list[dict[str, Any]] | None,
    matrix_validation: dict[str, Any] | None,
    review_time_utc: str,
    freshness_window_hours: float = 24.0,
    exceptions: list[dict[str, Any]] | None = None,
    approved_plan: dict[str, Any] | None = None,
    planned_count: int | None = None,
    snapshot_label: str = "Official assessment",
    expiry_semantics: str = "exclusive_end_expired_at_boundary",
    temporal_mode: str = "live_wall_clock",
    real_executed_at_utc: str | None = None,
    rule_max_bounds: dict[str, float] | None = None,
    product_objectives: dict[str, float] | None = None,
    pilot_policy: dict[str, float] | None = None,
    ui_evidence: Any = _UNSET,
    run_dir: Path | None = None,
    require_ui_run_id: bool = False,
    results_approved_plan_id: str | None = None,
    authorized_ruleset_ids: set[str] | frozenset[str] | list[str] | tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Evaluate a release run deterministically against authorized policy (GATE-RULES-v1.5)."""
    all_reasons: list[dict[str, str]] = []
    blockers: list[str] = []
    evidence_gaps: list[str] = []
    pending_exceptions: list[str] = []
    accepted_exceptions: list[dict[str, Any]] = []

    def _add_reason(category: str, code: str, message: str, evidence: str = "") -> None:
        all_reasons.append({"category": category, "code": code, "message": message, "evidence": evidence})

    # Authorized policy check (S3A.1-BUG-002!)
    auth_set = (
        frozenset(str(x) for x in authorized_ruleset_ids if _is_nonempty_str(x))
        if authorized_ruleset_ids is not None
        else _load_default_authorized_rulesets()
    )
    if not _is_nonempty_str(ruleset_id) or ruleset_id not in auth_set:
        msg = f"Ruleset {ruleset_id!r} is not an authorized active policy (allowed: {sorted(auth_set)})."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "UNAUTHORIZED_RULESET", msg, f"ruleset_id={ruleset_id!r}")

    # Step 0: Payload structure check (zero uncaught TypeError/AttributeError!)
    if exceptions is None:
        exceptions_list: list[Any] = []
    elif not isinstance(exceptions, list):
        msg = "Exceptions payload must be a list."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "INVALID_EXCEPTIONS_COLLECTION", msg, str(type(exceptions)))
        exceptions_list = []
    else:
        exceptions_list = exceptions

    if (
        not run_manifest
        or not isinstance(run_manifest, dict)
        or results is None
        or not isinstance(results, list)
        or defects is None
        or not isinstance(defects, list)
    ):
        msg = "Manifest, results, or defects payload is missing, unreadable, or invalid."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "BROKEN_EVIDENCE", msg, "payload_type_check")
        headline, plain, owner, action = _build_plain_summary(
            recommendation="HOLD", build=str(target_build), blockers=[], evidence_gaps=evidence_gaps,
            pending_exceptions=[], accepted_exceptions=[], results=[],
        )
        return {
            "ruleset_id": ruleset_id,
            "snapshot_label": snapshot_label,
            "build": target_build,
            "run_id": run_manifest.get("run_id") if isinstance(run_manifest, dict) else None,
            "run_created_at_utc": None,
            "real_executed_at_utc": real_executed_at_utc,
            "review_time_utc": review_time_utc,
            "temporal_mode": temporal_mode,
            "evidence_currency": "invalid",
            "recommendation": "HOLD",
            "headline": headline,
            "plain_summary": plain,
            "next_owner": owner,
            "next_action": action,
            "metrics": compute_metrics([], approved_plan=approved_plan if isinstance(approved_plan, dict) else None, planned_count=0),
            "unique_defects_by_severity": {"Critical": 0, "High": 0, "Medium": 0, "Low": 0},
            "confirmed_failing_profiles": [],
            "blockers": [],
            "evidence_gaps": evidence_gaps,
            "pending_exceptions": [],
            "accepted_exceptions": [],
            "reason_codes": sorted({r["code"] for r in all_reasons}),
            "all_reasons": all_reasons,
            "pilot_eligible": False,
            "general_rollout_approved": False,
            "vm_validation_status": "planned_not_executed",
        }

    # Flag non-dict entries inside results safely
    for idx, r in enumerate(results):
        if not isinstance(r, dict):
            msg = f"Result row #{idx} is not an object ({type(r).__name__})."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "INVALID_RESULT_ROW", msg, f"results[{idx}]")

    # Require non-empty manifest run_id
    run_id = run_manifest.get("run_id")
    if not _is_nonempty_str(run_id):
        msg = "Manifest run_id is missing or blank."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "MISSING_RUN_ID", msg, "manifest.run_id")

    manifest_embedded_plan = run_manifest.get("approved_plan")
    if approved_plan is not None and manifest_embedded_plan is not None:
        if not isinstance(manifest_embedded_plan, dict) or manifest_embedded_plan != approved_plan:
            msg = "Manifest embedded approved_plan conflicts with supplied approved_plan."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "CONFLICTING_APPROVED_PLAN", msg, "manifest.approved_plan")

    eff_plan = approved_plan if approved_plan is not None else manifest_embedded_plan
    run_build = run_manifest.get("build")
    run_created_str = run_manifest.get("created_at_utc")
    eff_real_exec = real_executed_at_utc or run_manifest.get("real_executed_at_utc")
    evidence_currency = "fresh"

    if run_build != target_build:
        msg = f"Run build '{run_build}' does not match requested target build '{target_build}'."
        evidence_gaps.append(msg)
        evidence_currency = "wrong_build"
        _add_reason("evidence_gap", "WRONG_BUILD", msg, f"manifest.build={run_build}")

    # Ruleset binding on manifest
    m_ruleset = run_manifest.get("ruleset_id")
    if not _is_nonempty_str(m_ruleset) or m_ruleset != ruleset_id:
        msg = f"Manifest ruleset_id {m_ruleset!r} does not match evaluated ruleset '{ruleset_id}'."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "RULESET_MISMATCH", msg, f"manifest.ruleset_id={m_ruleset!r}")

    # Step 1: Strict timestamp & chronology validation
    rev_dt = None
    try:
        rev_dt = _parse_iso(review_time_utc)
    except Exception:
        msg = f"Review timestamp is missing or invalid: {review_time_utc!r}."
        evidence_gaps.append(msg)
        evidence_currency = "invalid"
        _add_reason("evidence_gap", "INVALID_REVIEW_TIMESTAMP", msg, "review_time_utc")

    created_dt = None
    if not run_created_str:
        msg = "Manifest created_at_utc timestamp is missing; freshness cannot be verified."
        evidence_gaps.append(msg)
        evidence_currency = "invalid"
        _add_reason("evidence_gap", "MISSING_TIMESTAMP", msg, "manifest.created_at_utc")
    else:
        try:
            created_dt = _parse_iso(run_created_str)
            if rev_dt is not None:
                delta_s = (rev_dt - created_dt).total_seconds()
                if delta_s < 0:
                    msg = f"Evidence is future-dated (created {run_created_str} > review {review_time_utc})."
                    evidence_gaps.append(msg)
                    evidence_currency = "future_dated"
                    _add_reason("evidence_gap", "FUTURE_DATED_EVIDENCE", msg, f"delta_s={delta_s:.1f}")
                elif (delta_s / 3600.0) > freshness_window_hours:
                    age_h = delta_s / 3600.0
                    msg = f"Evidence is stale ({age_h:.1f} h old > {freshness_window_hours:.0f} h window)."
                    evidence_gaps.append(msg)
                    evidence_currency = "stale"
                    _add_reason("evidence_gap", "STALE_EVIDENCE", msg, f"age_h={age_h:.1f}")
        except Exception:
            msg = f"Manifest created_at_utc timestamp could not be parsed: {run_created_str!r}."
            evidence_gaps.append(msg)
            evidence_currency = "invalid"
            _add_reason("evidence_gap", "INVALID_TIMESTAMP", msg, "manifest.created_at_utc")

    # Step 2: Mandatory frozen approved plan & canonical binding (S3A-BUG-002!)
    if eff_plan is None:
        msg = "Frozen approved_plan is missing (cannot substitute planned_count)."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "MISSING_APPROVED_PLAN", msg, f"planned_count={planned_count}")
    elif not isinstance(eff_plan, dict):
        msg = f"Frozen approved_plan must be a dict (got {type(eff_plan).__name__})."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "INVALID_APPROVED_PLAN", msg, str(type(eff_plan)))
    else:
        plan_id = eff_plan.get("plan_id")
        m_plan_id = run_manifest.get("approved_plan_id")
        if not _is_nonempty_str(plan_id):
            msg = "Frozen approved_plan is missing a valid plan_id."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "MISSING_PLAN_ID", msg, "approved_plan.plan_id")
        else:
            if not _is_nonempty_str(m_plan_id) or m_plan_id != plan_id:
                msg = f"Manifest approved_plan_id {m_plan_id!r} does not match frozen plan_id '{plan_id}'."
                evidence_gaps.append(msg)
                _add_reason("evidence_gap", "PLAN_ID_MISMATCH", msg, f"{m_plan_id!r}!={plan_id}")
            if _is_nonempty_str(results_approved_plan_id) and results_approved_plan_id != plan_id:
                msg = f"Results approved_plan_id {results_approved_plan_id!r} does not match frozen plan_id '{plan_id}'."
                evidence_gaps.append(msg)
                _add_reason("evidence_gap", "PLAN_ID_MISMATCH", msg, f"results:{results_approved_plan_id}")
            if plan_id.startswith("PLAN-run-") and _is_nonempty_str(run_id):
                embedded_run = plan_id[len("PLAN-"):]
                if embedded_run != run_id:
                    msg = f"Frozen plan_id '{plan_id}' is bound to run '{embedded_run}', not manifest run_id '{run_id}'."
                    evidence_gaps.append(msg)
                    _add_reason("evidence_gap", "PLAN_RUN_BINDING_MISMATCH", msg, f"{embedded_run}!={run_id}")

        p_ruleset = eff_plan.get("ruleset_id")
        if not _is_nonempty_str(p_ruleset) or p_ruleset != ruleset_id:
            msg = f"Frozen approved_plan ruleset_id {p_ruleset!r} does not match evaluated ruleset '{ruleset_id}'."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "PLAN_RULESET_MISMATCH", msg, f"{p_ruleset!r}!={ruleset_id}")

        p_frozen = eff_plan.get("frozen_at_utc")
        if p_frozen is not None:
            try:
                f_dt = _parse_iso(p_frozen)
                if created_dt is not None and f_dt > created_dt:
                    msg = f"Plan frozen_at_utc ({p_frozen}) is after manifest created_at_utc ({run_created_str})."
                    evidence_gaps.append(msg)
                    _add_reason("evidence_gap", "PLAN_CHRONOLOGY_INVALID", msg, f"{p_frozen}>{run_created_str}")
                if rev_dt is not None and f_dt > rev_dt:
                    msg = f"Plan frozen_at_utc ({p_frozen}) is after review_time_utc ({review_time_utc})."
                    evidence_gaps.append(msg)
                    _add_reason("evidence_gap", "PLAN_CHRONOLOGY_INVALID", msg, f"{p_frozen}>{review_time_utc}")
            except Exception:
                msg = f"Plan frozen_at_utc timestamp is invalid: {p_frozen!r}."
                evidence_gaps.append(msg)
                _add_reason("evidence_gap", "INVALID_PLAN_TIMESTAMP", msg, "approved_plan.frozen_at_utc")

        plan_check = validate_results_against_plan(eff_plan, results, target_build=target_build)
        if not plan_check["valid"]:
            for err in plan_check["errors"]:
                evidence_gaps.append(err["message"])
                _add_reason("evidence_gap", err["code"], err["message"], "approved_plan_check")

    # Step 3: Recompute core 3x2x2 matrix directly from results
    recomputed_matrix = validate_core_matrix(results, target_build)
    if matrix_validation is None or not isinstance(matrix_validation, dict):
        msg = "Core 3x2x2 matrix validation record is missing."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "MATRIX_MISSING", msg, "matrix_validation")
    elif (
        not recomputed_matrix["valid"]
        or not isinstance(matrix_validation.get("valid"), bool)
        or matrix_validation.get("valid") is not True
    ):
        msg = (
            f"Core 3x2x2 matrix incomplete, duplicated, or inconsistent "
            f"(recomputed_valid={recomputed_matrix['valid']}, duplicates={recomputed_matrix['duplicate_keys']}, "
            f"missing={recomputed_matrix['missing_keys']}, unexpected={recomputed_matrix['unexpected_keys']})."
        )
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "MATRIX_GAP", msg, "recomputed_core_matrix")

    # Step 4: Canonical metrics
    metrics = compute_metrics(results, planned_count=planned_count, approved_plan=eff_plan if isinstance(eff_plan, dict) else None)
    if metrics["planned"] == 0:
        msg = "Zero planned business test cases; cannot issue GO with empty scope."
        if not any("empty" in g.lower() for g in evidence_gaps):
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "EMPTY_PLAN", msg, "metrics.planned=0")

    if metrics["blocked"] > 0 or metrics["not_run"] > 0:
        msg = f"Incomplete business execution: {metrics['blocked']} blocked, {metrics['not_run']} not run."
        evidence_gaps.append(msg)
        _add_reason("evidence_gap", "INCOMPLETE_EXECUTION", msg, f"blocked={metrics['blocked']},not_run={metrics['not_run']}")

    for cls_name, bucket in metrics.get("by_classification", {}).items():
        if cls_name not in BUSINESS_RELEASE_CLASSIFICATIONS:
            if bucket["blocked"] > 0 or bucket["not_run"] > 0:
                msg = f"Incomplete {cls_name} checks: {bucket['blocked']} blocked, {bucket['not_run']} not run."
                evidence_gaps.append(msg)
                _add_reason("evidence_gap", "INCOMPLETE_SUPPORT_CHECKS", msg, cls_name)

    # Step 5: Observation-derived consistency checks (S3A-BUG-001!)
    obs_issues = validate_observations_consistency(
        results,
        target_build=target_build,
        run_id=run_id if _is_nonempty_str(run_id) else None,
        product_objectives=product_objectives,
        rule_max_bounds=rule_max_bounds,
        checkin_deadline_seconds=CHECKIN_DEADLINE_SECONDS,
        ui_evidence=ui_evidence,
        run_dir=run_dir,
        require_ui_run_id=require_ui_run_id,
        review_time_utc=review_time_utc,
    )
    for oi in obs_issues:
        evidence_gaps.append(oi["message"])
        _add_reason("evidence_gap", oi["code"], oi["message"], oi["evidence"])

    # Step 6: Complete bidirectional defect integrity validation
    failed_rows = [r for r in results if isinstance(r, dict) and r.get("status") == "failed"]
    defect_issues, defects_by_id, failed_by_defect = validate_defects_integrity(
        defects, failed_rows, target_build=target_build, run_id=run_id if _is_nonempty_str(run_id) else None
    )
    for di in defect_issues:
        evidence_gaps.append(di["message"])
        _add_reason("evidence_gap", di["code"], di["message"], di["evidence"])

    sev_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for d in defects_by_id.values():
        sev = d.get("severity")
        if isinstance(sev, str) and sev in sev_counts:
            sev_counts[sev] += 1

    # Rank 1 blockers: verified Critical/High defects, failed P0, core, or rollback
    for did, d in defects_by_id.items():
        sev = d.get("severity")
        if sev in ("Critical", "High"):
            msg = f"Open {sev} defect {did}: {d.get('title', '')}"
            blockers.append(msg)
            _add_reason("blocker", did, msg, f"severity={sev}")

    for r in failed_rows:
        is_p0 = r.get("priority") == "P0"
        is_core = bool(r.get("core_matrix"))
        is_recovery = r.get("operation") == "rollback"
        if is_p0 or is_core or is_recovery:
            tag = "P0" if is_p0 else ("core" if is_core else "recovery")
            msg = f"Failed {tag} check {r.get('case_id')} ({r.get('env_id')}): {r.get('actual', '')}"
            blockers.append(msg)
            _add_reason("blocker", f"FAIL_{r.get('case_id')}", msg, str(r.get("execution_key") or r.get("case_id")))

    # Step 7: Unambiguous exception indexing + orphan exception rejection (S3A-BUG-002!)
    exc_id_counts: Counter[str] = Counter()
    exc_by_issue_all: dict[str, list[dict[str, Any]]] = {}
    for idx, exc in enumerate(exceptions_list):
        if not isinstance(exc, dict):
            msg = f"Exception entry #{idx} is not an object."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "INVALID_EXCEPTION_RECORD", msg, f"index={idx}")
            continue
        eid = exc.get("id")
        if not _is_nonempty_str(eid):
            msg = f"Exception entry #{idx} is missing or has a blank/invalid 'id'."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "MISSING_OR_BLANK_EXCEPTION_ID", msg, f"index={idx}")
            continue
        exc_id_counts[eid] += 1
        if exc_id_counts[eid] > 1:
            msg = f"Duplicate exception ID '{eid}' detected."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "DUPLICATE_EXCEPTION_ID", msg, eid)
        issue = exc.get("issue_id")
        if not _is_nonempty_str(issue):
            msg = f"Exception '{eid}' is missing a valid 'issue_id'."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "ORPHAN_EXCEPTION_RECORD", msg, eid)
        elif issue not in defects_by_id:
            msg = f"Orphan exception '{eid}' references absent defect '{issue}'."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "ORPHAN_EXCEPTION_RECORD", msg, f"{eid}->{issue}")
        else:
            exc_by_issue_all.setdefault(issue, []).append(exc)

    for issue_id, exc_group in sorted(exc_by_issue_all.items()):
        if len(exc_group) > 1:
            ids = sorted(str(x.get("id", "")) for x in exc_group)
            msg = f"Ambiguous multiple exceptions ({len(exc_group)}) found for issue {issue_id}: {ids}."
            evidence_gaps.append(msg)
            _add_reason("evidence_gap", "AMBIGUOUS_DUPLICATE_EXCEPTION", msg, issue_id)

    for did, d in defects_by_id.items():
        if d.get("severity") in ("Medium", "Low"):
            exc_group = exc_by_issue_all.get(did, [])
            if len(exc_group) > 1:
                msg = f"Unaccepted {d['severity']} defect {did}: ambiguous_duplicate_exceptions"
                pending_exceptions.append(msg)
                _add_reason("pending_exception", f"EXC_{did}", msg, "ambiguous_duplicate_exceptions")
                continue
            exc = exc_group[0] if len(exc_group) == 1 else None
            linked_rows = failed_by_defect.get(did, [])
            ok, why_not = validate_exception(
                exc,
                defect=d,
                build=target_build,
                review_time_utc=review_time_utc,
                failed_rows=linked_rows,
                expiry_semantics=expiry_semantics,
                rule_max_bounds=rule_max_bounds,
                product_objectives=product_objectives,
                pilot_policy=pilot_policy,
            )
            if ok and exc is not None:
                accepted_exceptions.append({
                    "exception_id": exc["id"],
                    "issue_id": did,
                    "severity": d["severity"],
                    "requirement_id": exc["requirement_id"],
                    "business_owner": exc["business_owner"],
                    "affected_scope": exc["affected_scope"],
                    "scope_match": exc.get("scope_match"),
                    "residual_impact": exc["residual_impact"],
                    "approved_at_utc": exc["approved_at_utc"],
                    "expires_at_utc": exc["expires_at_utc"],
                    "expiry_semantics": expiry_semantics,
                    "accepted_bound_metric": exc["accepted_bound_metric"],
                    "accepted_bound_seconds": exc["accepted_bound_seconds"],
                    "accepted_bound_label": exc.get("accepted_bound_label"),
                    "product_objective_seconds": (product_objectives or DEFAULT_PRODUCT_OBJECTIVES).get(exc["accepted_bound_metric"]),
                    "mitigation": exc["mitigation"],
                    "stop_condition": exc["stop_condition"],
                    "pilot_plan": exc["pilot_plan"],
                })
                _add_reason(
                    "accepted_exception",
                    exc["id"],
                    f"Accepted {d['severity']} risk {did} under {exc['id']} until {exc['expires_at_utc']} (test remains FAILED; product objective missed).",
                    f"owner={exc['business_owner']}",
                )
            else:
                msg = f"Unaccepted {d['severity']} defect {did}: {', '.join(why_not)}"
                pending_exceptions.append(msg)
                _add_reason("pending_exception", f"EXC_{did}", msg, ",".join(why_not))

    if blockers:
        recommendation = "NO-GO"
        pilot_eligible = False
    elif evidence_gaps:
        recommendation = "HOLD"
        pilot_eligible = False
    elif pending_exceptions:
        recommendation = "HOLD"
        pilot_eligible = False
    elif accepted_exceptions:
        recommendation = "CONDITIONAL GO"
        pilot_eligible = True
    else:
        recommendation = "GO"
        pilot_eligible = True

    headline, plain_summary, next_owner, next_action = _build_plain_summary(
        recommendation=recommendation,
        build=target_build,
        blockers=blockers,
        evidence_gaps=evidence_gaps,
        pending_exceptions=pending_exceptions,
        accepted_exceptions=accepted_exceptions,
        results=results,
    )

    confirmed_profiles = sorted({r["env_id"] for r in failed_rows if _is_nonempty_str(r.get("env_id"))})
    reason_codes = sorted({r["code"] for r in all_reasons})

    return {
        "ruleset_id": ruleset_id,
        "snapshot_label": snapshot_label,
        "build": target_build,
        "run_id": run_id if _is_nonempty_str(run_id) else None,
        "run_created_at_utc": run_created_str,
        "real_executed_at_utc": eff_real_exec,
        "review_time_utc": review_time_utc,
        "temporal_mode": temporal_mode,
        "evidence_currency": evidence_currency,
        "recommendation": recommendation,
        "headline": headline,
        "plain_summary": plain_summary,
        "next_owner": next_owner,
        "next_action": next_action,
        "metrics": metrics,
        "unique_defects_by_severity": sev_counts,
        "confirmed_failing_profiles": confirmed_profiles,
        "blockers": blockers,
        "evidence_gaps": evidence_gaps,
        "pending_exceptions": pending_exceptions,
        "accepted_exceptions": accepted_exceptions,
        "reason_codes": reason_codes,
        "all_reasons": all_reasons,
        "pilot_eligible": pilot_eligible,
        "general_rollout_approved": False,
        "vm_validation_status": "planned_not_executed",
    }
