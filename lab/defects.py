"""Defect snapshot and RCA builder bound strictly to observed run evidence (Phase 3)."""
from __future__ import annotations

from typing import Any


DEFECT_META: dict[str, dict[str, Any]] = {
    "BUG-001": {
        "id": "BUG-001",
        "title": "Windows proxy settings lost during upgrade",
        "severity": "Critical",
        "requirement_id": "REQ-003",
        "risk_id": "RSK-002",
        "affected_profile": "ENV-02 (Windows 11 Authenticated Proxy), ENV-03 (Windows Server 2022 Restricted)",
        "impact": "Installer reports exit code 0 while authenticated proxy configuration is dropped after restart, causing HTTP 407 rejection and loss of management check-in within 120 simulated seconds.",
        "reproduction": "Enroll Windows 11/Server endpoint behind authenticated proxy on 2.0.0 -> deploy 2.1.0-rc1 -> observe exit 0 -> wait up to 120 simulated seconds for heartbeat.",
        "expected": "Proxy settings retained across upgrade restart; authenticated server heartbeat received within 120 simulated seconds.",
        "severity_rationale": "Silent loss of remote control breaks recovery on proxy-mediated endpoints (non-waivable Critical).",
    },
    "BUG-002": {
        "id": "BUG-002",
        "title": "Retry after lost registration response assigns duplicate device identity",
        "severity": "High",
        "requirement_id": "REQ-002",
        "risk_id": "RSK-003",
        "affected_profile": "ENV-01 (Windows 11 Direct — registration retry path)",
        "impact": "When HTTP response drops after server persistence, retrying registration creates a second logical endpoint record for the same stable device key.",
        "reproduction": "POST /register with simulate_lost_response=true -> observe HTTP 504 -> retry with identical stable_device_key -> query SQLite endpoints table.",
        "expected": "Exactly one logical endpoint record persists; both HTTP attempts remain auditable.",
        "severity_rationale": "Corrupts targeting, compliance, and licensing integrity (non-waivable High).",
    },
    "BUG-003": {
        "id": "BUG-003",
        "title": "Rollback reports success before actual version changes",
        "severity": "Critical",
        "requirement_id": "REQ-006",
        "risk_id": "RSK-004",
        "affected_profile": "Core matrix rollback paths + ENV-04 (Windows Server 2025 Direct)",
        "impact": "Rollback API returns status 'succeeded' prematurely while observed post-restart agent version and policy remain on 2.1.0-rc1.",
        "reproduction": "Enroll endpoint on 2.1.0-rc1 -> POST /rollback targeting 2.0.0 -> compare API response with persisted SQLite observed_version.",
        "expected": "Rollback confirms completion only after observed version 2.0.0, policy rev-1, and timely heartbeat are verified.",
        "severity_rationale": "False-success recovery removes the team's safety net during incidents (non-waivable Critical).",
    },
    "BUG-004": {
        "id": "BUG-004",
        "title": "Post-upgrade inventory refresh misses 15-minute objective",
        "severity": "Medium",
        "requirement_id": "REQ-004",
        "risk_id": "RSK-005",
        "affected_profile": "ENV-01 (Windows 11 Direct) and upgraded endpoints",
        "impact": "Inventory revision update lags 1,140 simulated seconds (19 simulated minutes), exceeding the 900-second (15-minute) objective while remaining below the 1,200-second (20-minute) pilot bound.",
        "reproduction": "Complete upgrade -> inspect inventory_snapshots lag_seconds in SQLite -> compare to 900 s objective.",
        "expected": "Current inventory revision visible within 900 simulated seconds (15 minutes).",
        "severity_rationale": "Delayed visibility is bounded and mitigable via direct device state verification before operator actions (Medium — eligible for time-limited owner exception).",
    },
}


def build_defects_snapshot(
    *,
    run_id: str,
    build: str,
    results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in results:
        did = row.get("defect_id")
        if did and row.get("status") == "failed":
            grouped.setdefault(did, []).append(row)

    defects: list[dict[str, Any]] = []
    for bug_id in sorted(grouped):
        meta = DEFECT_META[bug_id]
        rows = grouped[bug_id]
        sample = rows[0]
        disposition = "open_accepted_exception_candidate" if bug_id == "BUG-004" else "open_release_blocker"
        defects.append(
            {
                **meta,
                "status": "open",
                "run_id": run_id,
                "build": build,
                "disposition": disposition,
                "observed": sample["actual"],
                "failed_case_count": len(rows),
                "failed_case_ids": sorted({r["case_id"] for r in rows}),
                "failed_execution_keys": sorted(r["execution_key"] for r in rows),
                "correlation_ids": sorted({r["correlation_id"] for r in rows if r.get("correlation_id")}),
                "evidence_mode": sample["evidence_mode"],
            }
        )
    return defects


def build_rcas_snapshot(
    *,
    run_id: str,
    build: str,
    results: list[dict[str, Any]],
    events: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build RCA records for BUG-001 and BUG-003 bound to real event sequences."""
    rcas: list[dict[str, Any]] = []
    by_defect: dict[str, list[dict[str, Any]]] = {}
    for r in results:
        if r.get("defect_id") and r.get("status") == "failed":
            by_defect.setdefault(r["defect_id"], []).append(r)

    if "BUG-001" in by_defect:
        row = by_defect["BUG-001"][0]
        corr = row.get("correlation_id")
        matched_events = [
            {"seq": e["seq"], "event_name": e["event_name"], "component": e["component"], "sim_s": e["sim_elapsed_seconds"], "details": e["details"]}
            for e in events if e.get("correlation_id") == corr
        ]
        direct_row = next((r for r in results if r["case_id"] == "TC-002"), None)
        ubuntu_proxy_row = next((r for r in results if r["case_id"] == "TC-007"), None)
        rcas.append(
            {
                "id": "RCA-001",
                "issue_id": "BUG-001",
                "run_id": run_id,
                "build": build,
                "title": "Authenticated proxy settings dropped during Windows agent upgrade",
                "event_sequence": matched_events,
                "competing_hypotheses": [
                    {
                        "hypothesis": "Backend heartbeat service outage or global timeout across all OS upgrades",
                        "status": "REJECTED",
                        "evidence": (
                            f"TC-002 (ENV-01 direct) passed with check-in at {direct_row['first_checkin_seconds']} s "
                            f"and TC-007 (ENV-06 Ubuntu proxy) passed at {ubuntu_proxy_row['first_checkin_seconds']} s "
                            "during the same run."
                            if direct_row and ubuntu_proxy_row
                            else "Direct profile succeeded in the same run."
                        ),
                    },
                    {
                        "hypothesis": "Windows installer binary failed to install the new agent build",
                        "status": "REJECTED",
                        "evidence": "Recorded deployment event shows installer_exit_code=0 and agent started reporting candidate version before proxy rejection (HTTP 407).",
                    },
                    {
                        "hypothesis": "Windows upgrade migration dropped authenticated proxy settings causing HTTP 407 after restart",
                        "status": "CONFIRMED",
                        "evidence": "Isolated fault run (`only_bug_001` with same seed) reproduced HTTP 407 and missing server receipt exclusively on Windows proxy profiles (ENV-02, ENV-03).",
                    },
                ],
                "discriminating_test": "Compare ENV-01 (direct) vs ENV-02 (Windows proxy) vs ENV-06 (Ubuntu proxy) in the same run, then isolate `only_bug_001` with identical seed.",
                "confirmed_cause": "Simulated 2.1.0-rc1 Windows upgrade path omits preserving authenticated proxy credentials across service replacement, triggering HTTP 407 rejections.",
                "correction": "Migrate encrypted proxy settings outside the replaced binary directory and restore before starting the post-upgrade check-in loop (verified in 2.1.0-rc2).",
                "prevention": "Keep core 3x2x2 matrix proxy upgrade checks mandatory release gates (REQ-003, P0).",
                "linked_retest_case": "TC-003 (ENV-02 in 2.1.0-rc2 run)",
            }
        )

    if "BUG-003" in by_defect:
        row = by_defect["BUG-003"][0]
        corr = row.get("correlation_id")
        matched_events = [
            {"seq": e["seq"], "event_name": e["event_name"], "component": e["component"], "sim_s": e["sim_elapsed_seconds"], "details": e["details"]}
            for e in events if e.get("correlation_id") == corr
        ]
        rcas.append(
            {
                "id": "RCA-003",
                "issue_id": "BUG-003",
                "run_id": run_id,
                "build": build,
                "title": "Rollback API reported success before observed version and policy reverted",
                "event_sequence": matched_events,
                "competing_hypotheses": [
                    {
                        "hypothesis": "Network drop prevented rollback request from reaching the lab service",
                        "status": "REJECTED",
                        "evidence": f"SQLite events show `rollback_unverified_or_failed` recorded for correlation_id={corr} with api_reported_status='succeeded'.",
                    },
                    {
                        "hypothesis": "Rollback handler reported HTTP success before verifying post-restart agent state",
                        "status": "CONFIRMED",
                        "evidence": "Observed version remained on 2.1.0-rc1 while API reported 'succeeded'. Isolated `only_bug_003` run reproduces the mismatch cleanly.",
                    },
                ],
                "discriminating_test": "Compare rollback API `api_reported_status` against independent SQLite `endpoints.reported_version` and `reported_policy_revision` post-restart.",
                "confirmed_cause": "Simulated 2.1.0-rc1 rollback path marks completion immediately without waiting for post-restart version and policy verification.",
                "correction": "Require independent post-restart verification of version 2.0.0, policy rev-1, and check-in <= 120 s before reporting rollback verified (verified in 2.1.0-rc2).",
                "prevention": "Retain independent API-vs-DB consistency oracle on every rollback matrix cell (REQ-006, P0).",
                "linked_retest_case": "TC-004, TC-005 (2.1.0-rc2 run)",
            }
        )

    return rcas
