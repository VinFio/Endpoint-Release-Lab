"""Approved test plan freezing and validation (Sprint 2 / F1 & F3).

Freezes expected execution keys, priorities, and classifications from the approved
specification BEFORE execution. The evaluator never infers planned scope from
the number of returned results.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any


BUSINESS_RELEASE_CLASSIFICATIONS = frozenset({"business_acceptance", "ui_automation"})
ALL_VALID_CLASSIFICATIONS = frozenset(
    {
        "business_acceptance",
        "ui_automation",
        "rule_engine_unit",
        "compatibility_fixture",
    }
)
VALID_RESULT_STATUSES = frozenset({"passed", "failed", "blocked", "not_run"})


def build_execution_key(tc: dict[str, Any], env_id: str, build: str) -> str:
    """Compute the canonical deterministic execution key for a test definition."""
    cid = tc["id"]
    if tc.get("core_matrix"):
        return f"{env_id}:{tc['operation']}:{build}"
    if cid == "TC-001":
        return f"{env_id}:baseline:{build}"
    if cid == "TC-032":
        return f"{cid}:{env_id}:console:{build}"
    if cid in ("TC-033", "TC-034"):
        return f"{cid}:{env_id}:compat_fixture:{build}"
    return f"{cid}:{env_id}:{tc['operation']}:{build}"


def freeze_approved_plan(
    *,
    spec_dir: Path,
    build: str,
    ruleset_id: str,
    plan_id: str | None = None,
    created_at_utc: str | None = None,
) -> dict[str, Any]:
    """Freeze the approved test plan from spec/cases.json before execution."""
    cases_doc = json.loads((spec_dir / "cases.json").read_text(encoding="utf-8"))
    expected_cases: list[dict[str, Any]] = []
    for tc in cases_doc["cases"]:
        env_id = tc["environment_ids"][0]
        cls = tc.get("test_classification", "business_acceptance")
        expected_cases.append(
            {
                "case_id": tc["id"],
                "execution_key": build_execution_key(tc, env_id, build),
                "env_id": env_id,
                "operation": tc["operation"],
                "priority": tc["priority"],
                "core_matrix": bool(tc.get("core_matrix", False)),
                "requirement_id": tc["requirement_id"],
                "risk_id": tc["risk_id"],
                "test_classification": cls,
                "evidence_mode": tc["evidence_mode"],
                "counts_in_business_metrics": cls in BUSINESS_RELEASE_CLASSIFICATIONS,
            }
        )

    counts_by_cls = dict(sorted(Counter(c["test_classification"] for c in expected_cases).items()))
    business_cases = [c for c in expected_cases if c["counts_in_business_metrics"]]
    core_keys = sorted(c["execution_key"] for c in expected_cases if c["core_matrix"])

    return {
        "schema_version": "2.0",
        "plan_id": plan_id or f"PLAN-{build}-{ruleset_id}",
        "build": build,
        "ruleset_id": ruleset_id,
        "frozen_at_utc": created_at_utc,
        "total_defined_cases": len(expected_cases),
        "business_planned_count": len(business_cases),
        "business_p0_count": sum(1 for c in business_cases if c["priority"] == "P0"),
        "core_matrix_keys": core_keys,
        "counts_by_classification": counts_by_cls,
        "expected_cases": expected_cases,
    }


def _is_nonempty_str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def validate_results_against_plan(
    approved_plan: dict[str, Any] | None,
    results: list[dict[str, Any]],
    *,
    target_build: str,
) -> dict[str, Any]:
    """Validate observed execution keys and case IDs against the frozen approved plan.

    Safely validates structure before indexing, counting, or sorting so malformed
    inputs produce structured error codes instead of TypeError/AttributeError/KeyError.
    """
    errors: list[dict[str, str]] = []
    empty_ret = {
        "valid": False,
        "errors": errors,
        "missing_execution_keys": [],
        "duplicate_execution_keys": [],
        "unexpected_execution_keys": [],
        "missing_case_ids": [],
        "duplicate_case_ids": [],
        "unexpected_case_ids": [],
    }
    if not approved_plan or not isinstance(approved_plan, dict):
        errors.append({"code": "MISSING_APPROVED_PLAN", "message": "Approved execution plan is missing or not an object."})
        return empty_ret

    if not _is_nonempty_str(approved_plan.get("plan_id")):
        errors.append({"code": "MISSING_PLAN_ID", "message": "Approved execution plan is missing a non-empty 'plan_id'."})
    if not _is_nonempty_str(approved_plan.get("ruleset_id")):
        errors.append({"code": "MISSING_PLAN_RULESET", "message": "Approved execution plan is missing a non-empty 'ruleset_id'."})

    raw_expected = approved_plan.get("expected_cases")
    if not isinstance(raw_expected, list) or len(raw_expected) == 0:
        errors.append({"code": "EMPTY_APPROVED_PLAN", "message": "Approved execution plan contains zero or invalid expected test cases."})
        return empty_ret

    expected_cases: list[dict[str, Any]] = []
    for idx, entry in enumerate(raw_expected):
        if not isinstance(entry, dict):
            errors.append({"code": "INVALID_PLAN_ENTRY", "message": f"Approved plan expected_cases[{idx}] is not an object ({type(entry).__name__})."})
            continue
        req_str_fields = ("case_id", "execution_key", "env_id", "operation", "priority", "test_classification", "requirement_id", "risk_id")
        bad_fields = [f for f in req_str_fields if not _is_nonempty_str(entry.get(f))]
        if bad_fields:
            errors.append({"code": "INVALID_PLAN_ENTRY", "message": f"Approved plan expected_cases[{idx}] missing/invalid fields: {bad_fields}."})
            continue
        if not isinstance(entry.get("core_matrix"), bool) or not isinstance(entry.get("counts_in_business_metrics"), bool):
            errors.append({"code": "INVALID_PLAN_ENTRY", "message": f"Approved plan expected_cases[{idx}] has non-boolean core_matrix/counts_in_business_metrics."})
            continue
        expected_cases.append(entry)

    if not expected_cases:
        return empty_ret

    # Check plan-internal duplicate case_ids / execution_keys & summary counts
    plan_key_counts = Counter(c["execution_key"] for c in expected_cases)
    plan_case_counts = Counter(c["case_id"] for c in expected_cases)
    if any(cnt > 1 for cnt in plan_key_counts.values()) or any(cnt > 1 for cnt in plan_case_counts.values()):
        errors.append({"code": "DUPLICATE_PLAN_ENTRY", "message": "Approved plan contains duplicate execution_key or case_id entries."})

    if approved_plan.get("total_defined_cases") is not None:
        tdc = approved_plan.get("total_defined_cases")
        if isinstance(tdc, bool) or not isinstance(tdc, int) or tdc != len(raw_expected):
            errors.append({"code": "PLAN_COUNT_MISMATCH", "message": f"Approved plan total_defined_cases={tdc!r} != len(expected_cases)={len(raw_expected)}."})

    core_from_entries = sorted(c["execution_key"] for c in expected_cases if c["core_matrix"])
    declared_core = approved_plan.get("core_matrix_keys")
    if declared_core is not None:
        if (
            not isinstance(declared_core, list)
            or not all(_is_nonempty_str(k) for k in declared_core)
            or len(declared_core) != len(set(declared_core))
            or sorted(declared_core) != core_from_entries
        ):
            errors.append({"code": "PLAN_CORE_KEYS_MISMATCH", "message": "Approved plan core_matrix_keys does not match distinct core_matrix entries."})
    if len(core_from_entries) != 12:
        errors.append({"code": "PLAN_CORE_KEYS_COUNT", "message": f"Approved plan defines {len(core_from_entries)} core matrix keys (expected 12)."})

    plan_build = approved_plan.get("build")
    if not _is_nonempty_str(plan_build) or plan_build != target_build:
        errors.append(
            {
                "code": "PLAN_BUILD_MISMATCH",
                "message": f"Approved plan build {plan_build!r} does not match target build '{target_build}'.",
            }
        )

    if not isinstance(results, list):
        errors.append({"code": "INVALID_RESULTS_COLLECTION", "message": f"Results payload must be a list (got {type(results).__name__})."})
        return empty_ret

    valid_results: list[dict[str, Any]] = []
    for idx, r in enumerate(results):
        if not isinstance(r, dict):
            errors.append({"code": "INVALID_RESULT_ROW", "message": f"Result row #{idx} is not an object ({type(r).__name__})."})
            continue
        valid_results.append(r)

    exp_key_counts = Counter(c["execution_key"] for c in expected_cases)
    obs_keys: list[str] = []
    obs_case_ids: list[str] = []
    for idx, r in enumerate(valid_results):
        ek = r.get("execution_key")
        cid = r.get("case_id")
        if _is_nonempty_str(ek):
            obs_keys.append(ek)
        else:
            errors.append({"code": "INVALID_EXECUTION_KEY", "message": f"Result row #{idx} has missing/invalid execution_key={ek!r}."})
        if _is_nonempty_str(cid):
            obs_case_ids.append(cid)
        else:
            errors.append({"code": "INVALID_CASE_ID", "message": f"Result row #{idx} has missing/invalid case_id={cid!r}."})

    obs_key_counts = Counter(obs_keys)
    dup_keys = sorted(k for k, cnt in obs_key_counts.items() if cnt > 1)
    missing_keys = sorted(k for k in exp_key_counts if obs_key_counts.get(k, 0) == 0)
    unexpected_keys = sorted(k for k in obs_key_counts if k not in exp_key_counts)

    exp_case_counts = Counter(c["case_id"] for c in expected_cases)
    obs_case_counts = Counter(obs_case_ids)
    dup_cases = sorted(k for k, cnt in obs_case_counts.items() if cnt > 1)
    missing_cases = sorted(k for k in exp_case_counts if obs_case_counts.get(k, 0) == 0)
    unexpected_cases = sorted(k for k in obs_case_counts if k not in exp_case_counts)

    if missing_keys or missing_cases:
        errors.append(
            {
                "code": "MISSING_EXECUTIONS",
                "message": f"Missing expected executions (keys={missing_keys}, cases={missing_cases}).",
            }
        )
    if dup_keys or dup_cases:
        errors.append(
            {
                "code": "DUPLICATE_EXECUTIONS",
                "message": f"Duplicate execution records detected (keys={dup_keys}, cases={dup_cases}).",
            }
        )
    if unexpected_keys or unexpected_cases:
        errors.append(
            {
                "code": "UNEXPECTED_EXECUTIONS",
                "message": f"Unexpected execution records not in approved plan (keys={unexpected_keys}, cases={unexpected_cases}).",
            }
        )

    # Check status validity and strict metadata consistency against frozen plan (S2-BUG-001)
    exp_by_case = {c["case_id"]: c for c in expected_cases}
    for r in valid_results:
        cid = r.get("case_id")
        st_val = r.get("status")
        if not isinstance(st_val, str) or st_val not in VALID_RESULT_STATUSES:
            errors.append(
                {
                    "code": "INVALID_RESULT_STATUS",
                    "message": f"Case {cid} has invalid status {st_val!r}.",
                }
            )
        if not r.get("build") or r.get("build") != target_build:
            errors.append(
                {
                    "code": "RESULT_BUILD_MISMATCH",
                    "message": f"Case {cid} reports build {r.get('build')!r}, expected '{target_build}'.",
                }
            )
        exp = exp_by_case.get(cid) if _is_nonempty_str(cid) else None
        if exp:
            if not r.get("priority") or r.get("priority") != exp["priority"]:
                errors.append(
                    {
                        "code": "PRIORITY_MISMATCH",
                        "message": f"Case {cid} priority {r.get('priority')!r} differs from approved plan '{exp['priority']}'.",
                    }
                )
            if r.get("execution_key") != exp["execution_key"]:
                errors.append(
                    {
                        "code": "EXECUTION_KEY_MISMATCH",
                        "message": f"Case {cid} key {r.get('execution_key')!r} differs from approved key '{exp['execution_key']}'.",
                    }
                )
            if not r.get("env_id") or r.get("env_id") != exp["env_id"]:
                errors.append(
                    {
                        "code": "ENV_MISMATCH",
                        "message": f"Case {cid} env_id {r.get('env_id')!r} differs from approved plan '{exp['env_id']}'.",
                    }
                )
            if not r.get("operation") or r.get("operation") != exp["operation"]:
                errors.append(
                    {
                        "code": "OPERATION_MISMATCH",
                        "message": f"Case {cid} operation {r.get('operation')!r} differs from approved plan '{exp['operation']}'.",
                    }
                )
            if not r.get("test_classification") or r.get("test_classification") != exp["test_classification"]:
                errors.append(
                    {
                        "code": "CLASSIFICATION_MISMATCH",
                        "message": f"Case {cid} test_classification {r.get('test_classification')!r} differs from approved plan '{exp['test_classification']}'.",
                    }
                )
            if not isinstance(r.get("core_matrix"), bool) or r.get("core_matrix") is not exp["core_matrix"]:
                errors.append(
                    {
                        "code": "CORE_MATRIX_FLAG_MISMATCH",
                        "message": f"Case {cid} core_matrix {r.get('core_matrix')!r} differs from approved plan {exp['core_matrix']!r}.",
                    }
                )
            if exp.get("requirement_id") and (not _is_nonempty_str(r.get("requirement_id")) or r.get("requirement_id") != exp["requirement_id"]):
                errors.append(
                    {
                        "code": "REQUIREMENT_MISMATCH",
                        "message": f"Case {cid} requirement_id {r.get('requirement_id')!r} differs from approved plan '{exp['requirement_id']}'.",
                    }
                )
            if exp.get("risk_id") and (not _is_nonempty_str(r.get("risk_id")) or r.get("risk_id") != exp["risk_id"]):
                errors.append(
                    {
                        "code": "RISK_MISMATCH",
                        "message": f"Case {cid} risk_id {r.get('risk_id')!r} differs from approved plan '{exp['risk_id']}'.",
                    }
                )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "missing_execution_keys": missing_keys,
        "duplicate_execution_keys": dup_keys,
        "unexpected_execution_keys": unexpected_keys,
        "missing_case_ids": missing_cases,
        "duplicate_case_ids": dup_cases,
        "unexpected_case_ids": unexpected_cases,
    }
