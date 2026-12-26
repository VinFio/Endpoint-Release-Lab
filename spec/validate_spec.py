"""Specification validator for Endpoint Release Lab (Phase 0 / A0.2 & A0.3).

Detects:
- duplicate IDs within and across requirements, changes, risks, environments, and test cases
- broken foreign-key references (change_id, requirement_id, risk_id, environment_ids)
- uncovered P0 requirements (requires at least one positive AND one failure-path test case)
- mismatched priority band scores
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _priority_for_score(score: int, bands: dict[str, dict[str, Any]]) -> str:
    for band, bounds in bands.items():
        if bounds["min"] <= score <= bounds["max"]:
            return band
    raise ValueError(f"Score {score} outside defined priority bands")


def validate_spec_data(
    req_doc: dict[str, Any],
    risk_doc: dict[str, Any],
    env_doc: dict[str, Any],
    cases_doc: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    all_ids: dict[str, str] = {}

    def register_id(entity_id: str, kind: str) -> None:
        if not entity_id or not isinstance(entity_id, str):
            errors.append(f"MISSING_ID: Empty or non-string ID in {kind}")
            return
        if entity_id in all_ids:
            errors.append(f"DUPLICATE_ID: '{entity_id}' appears in both {all_ids[entity_id]} and {kind}")
        else:
            all_ids[entity_id] = kind

    changes = req_doc.get("changes", [])
    requirements = req_doc.get("requirements", [])
    risks = risk_doc.get("risks", [])
    environments = env_doc.get("environments", [])
    cases = cases_doc.get("cases", [])
    bands = req_doc.get("scoring_model", {}).get("priority_bands", {})

    change_ids = set()
    for chg in changes:
        register_id(chg["id"], "changes")
        change_ids.add(chg["id"])

    req_ids = set()
    p0_reqs: set[str] = set()
    for req in requirements:
        register_id(req["id"], "requirements")
        req_ids.add(req["id"])
        if req.get("change_id") not in change_ids:
            errors.append(f"BROKEN_REF: requirement {req['id']} references unknown change_id '{req.get('change_id')}'")
        expected_score = req["likelihood"] * req["impact"]
        if req["score"] != expected_score:
            errors.append(f"SCORE_MISMATCH: {req['id']} score={req['score']} expected={expected_score}")
        if bands:
            expected_priority = _priority_for_score(expected_score, bands)
            if req["priority"] != expected_priority:
                errors.append(f"PRIORITY_MISMATCH: {req['id']} priority={req['priority']} expected={expected_priority}")
        if req.get("priority") == "P0":
            p0_reqs.add(req["id"])

    for chg in changes:
        for rid in chg.get("requirement_ids", []):
            if rid not in req_ids:
                errors.append(f"BROKEN_REF: change {chg['id']} references unknown requirement_id '{rid}'")

    env_ids = set()
    for env in environments:
        register_id(env["id"], "environments")
        env_ids.add(env["id"])

    risk_ids = set()
    for rsk in risks:
        register_id(rsk["id"], "risks")
        risk_ids.add(rsk["id"])
        for rid in rsk.get("requirement_ids", []):
            if rid not in req_ids:
                errors.append(f"BROKEN_REF: risk {rsk['id']} references unknown requirement_id '{rid}'")
        for cid in rsk.get("change_ids", []):
            if cid not in change_ids:
                errors.append(f"BROKEN_REF: risk {rsk['id']} references unknown change_id '{cid}'")
        for eid in rsk.get("environment_ids", []):
            if eid not in env_ids:
                errors.append(f"BROKEN_REF: risk {rsk['id']} references unknown environment_id '{eid}'")

    pos_coverage: dict[str, list[str]] = {r: [] for r in p0_reqs}
    fail_coverage: dict[str, list[str]] = {r: [] for r in p0_reqs}

    for tc in cases:
        register_id(tc["id"], "cases")
        rid = tc.get("requirement_id")
        if rid not in req_ids:
            errors.append(f"BROKEN_REF: case {tc['id']} references unknown requirement_id '{rid}'")
        rsk_id = tc.get("risk_id")
        if rsk_id not in risk_ids:
            errors.append(f"BROKEN_REF: case {tc['id']} references unknown risk_id '{rsk_id}'")
        for eid in tc.get("environment_ids", []):
            if eid not in env_ids:
                errors.append(f"BROKEN_REF: case {tc['id']} references unknown environment_id '{eid}'")
        if rid in p0_reqs:
            # Only real business_acceptance cases count toward mandatory P0 coverage
            cls = tc.get("test_classification", "business_acceptance")
            if cls == "business_acceptance":
                if tc.get("path_type") == "positive":
                    pos_coverage[rid].append(tc["id"])
                elif tc.get("path_type") == "failure_path":
                    fail_coverage[rid].append(tc["id"])

    for rid in sorted(p0_reqs):
        if not pos_coverage[rid] and not fail_coverage[rid]:
            errors.append(f"UNCOVERED_P0: P0 requirement {rid} has zero covering test cases")
        else:
            if not pos_coverage[rid]:
                errors.append(f"UNCOVERED_P0_POSITIVE: P0 requirement {rid} lacks a positive-path check")
            if not fail_coverage[rid]:
                errors.append(f"UNCOVERED_P0_FAILURE: P0 requirement {rid} lacks a failure-path check")

    return errors


def load_and_validate_spec_dir(spec_dir: Path) -> list[str]:
    req_doc = json.loads((spec_dir / "requirements.json").read_text(encoding="utf-8"))
    risk_doc = json.loads((spec_dir / "risks.json").read_text(encoding="utf-8"))
    env_doc = json.loads((spec_dir / "environments.json").read_text(encoding="utf-8"))
    cases_doc = json.loads((spec_dir / "cases.json").read_text(encoding="utf-8"))
    return validate_spec_data(req_doc, risk_doc, env_doc, cases_doc)


def validate_fixture_file(fixture_path: Path) -> list[str]:
    doc = json.loads(fixture_path.read_text(encoding="utf-8"))
    return validate_spec_data(
        doc["requirements_doc"],
        doc["risks_doc"],
        doc["environments_doc"],
        doc["cases_doc"],
    )


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    errs = load_and_validate_spec_dir(here)
    if errs:
        print("SPEC VALIDATION FAILED:")
        for e in errs:
            print(f"  - {e}")
        raise SystemExit(1)
    print("SPEC VALIDATION PASSED: 0 errors")
