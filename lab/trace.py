"""Forward and reverse traceability resolver (Phase 0 / A0.3)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def build_traceability_graph(
    *,
    spec_dir: Path,
    rc1_run_dir: Path | None = None,
    rc2_run_dir: Path | None = None,
) -> dict[str, Any]:
    """Resolve full chain REQ-003 <-> RSK-002 <-> TC-003 <-> ENV-02 <-> OBS <-> BUG-001 <-> RCA-001 <-> RC2 retest <-> Pilot."""
    req_doc = json.loads((spec_dir / "requirements.json").read_text(encoding="utf-8"))
    risk_doc = json.loads((spec_dir / "risks.json").read_text(encoding="utf-8"))
    cases_doc = json.loads((spec_dir / "cases.json").read_text(encoding="utf-8"))
    envs_doc = json.loads((spec_dir / "environments.json").read_text(encoding="utf-8"))

    req = next(r for r in req_doc["requirements"] if r["id"] == "REQ-003")
    risk = next(r for r in risk_doc["risks"] if r["id"] == "RSK-002")
    tc = next(c for c in cases_doc["cases"] if c["id"] == "TC-003")
    env = next(e for e in envs_doc["environments"] if e["id"] == "ENV-02")

    obs_rc1 = None
    bug_001 = None
    rca_001 = None
    obs_rc2 = None
    rec_rc2 = None

    if rc1_run_dir and (rc1_run_dir / "results.json").exists():
        res1 = json.loads((rc1_run_dir / "results.json").read_text(encoding="utf-8"))
        obs_rc1 = next((r for r in res1["results"] if r["case_id"] == "TC-003"), None)
        def1 = json.loads((rc1_run_dir / "defects.json").read_text(encoding="utf-8"))
        bug_001 = next((d for d in def1["defects"] if d["id"] == "BUG-001"), None)
        rca1 = json.loads((rc1_run_dir / "rcas.json").read_text(encoding="utf-8"))
        rca_001 = next((c for c in rca1["rcas"] if c["id"] == "RCA-001"), None)

    if rc2_run_dir and (rc2_run_dir / "results.json").exists():
        res2 = json.loads((rc2_run_dir / "results.json").read_text(encoding="utf-8"))
        obs_rc2 = next((r for r in res2["results"] if r["case_id"] == "TC-003"), None)
        after_path = rc2_run_dir / "assessment_after_review.json"
        if after_path.exists():
            rec_rc2 = json.loads(after_path.read_text(encoding="utf-8"))

    chain = [
        {"step": "requirement", "id": req["id"], "label": req["title"], "detail": req["statement"]},
        {"step": "risk", "id": risk["id"], "label": risk["title"], "detail": risk["impact_summary"]},
        {"step": "test_case", "id": tc["id"], "label": tc["title"], "detail": tc["expected_result"]},
        {"step": "environment", "id": env["id"], "label": env["name"], "detail": env["main_purpose"]},
        {
            "step": "observation",
            "id": obs_rc1["execution_key"] if obs_rc1 else "OBS-RC1-TC003-ENV02",
            "label": f"RC1 observation: {obs_rc1['status'].upper()}" if obs_rc1 else "RC1 observation pending",
            "detail": obs_rc1["actual"] if obs_rc1 else "Run not generated yet",
            "run_id": rc1_run_dir.name if rc1_run_dir else None,
        },
        {
            "step": "issue",
            "id": bug_001["id"] if bug_001 else "BUG-001",
            "label": bug_001["title"] if bug_001 else "Windows proxy settings lost during upgrade",
            "detail": bug_001["observed"] if bug_001 else "Defect pending run",
        },
        {
            "step": "rca",
            "id": rca_001["id"] if rca_001 else "RCA-001",
            "label": rca_001["title"] if rca_001 else "Proxy migration RCA",
            "detail": rca_001["confirmed_cause"] if rca_001 else "RCA pending run",
        },
        {
            "step": "retest",
            "id": obs_rc2["execution_key"] if obs_rc2 else "OBS-RC2-TC003-ENV02",
            "label": f"RC2 retest: {obs_rc2['status'].upper()}" if obs_rc2 else "RC2 retest pending",
            "detail": obs_rc2["actual"] if obs_rc2 else "Retest run not generated yet",
            "run_id": rc2_run_dir.name if rc2_run_dir else None,
        },
        {
            "step": "recommendation",
            "id": f"REC-{rec_rc2['run_id']}" if rec_rc2 else "REC-RC2-AFTER-REVIEW",
            "label": f"{rec_rc2['recommendation']} — limited pilot" if rec_rc2 else "CONDITIONAL GO — limited pilot",
            "detail": rec_rc2["next_action"] if rec_rc2 else "Pilot decision pending RC2 review",
        },
    ]

    forward = {chain[i]["id"]: chain[i + 1]["id"] for i in range(len(chain) - 1)}
    reverse = {chain[i + 1]["id"]: chain[i]["id"] for i in range(len(chain) - 1)}
    return {"chain": chain, "forward": forward, "reverse": reverse}


def navigate_forward(graph: dict[str, Any], start_id: str) -> list[str]:
    path = [start_id]
    curr = start_id
    while curr in graph["forward"]:
        curr = graph["forward"][curr]
        path.append(curr)
    return path


def navigate_reverse(graph: dict[str, Any], start_id: str) -> list[str]:
    path = [start_id]
    curr = start_id
    while curr in graph["reverse"]:
        curr = graph["reverse"][curr]
        path.append(curr)
    return path
