"""CLI entrypoint for Endpoint Release Readiness & QA Leadership Kit (Sprint 2).

Usage:
    python -m lab doctor
    python -m lab demo --seed 42 [--scenario standard|expired] [--review-time ISO]
    python -m lab verify
    python -m lab serve [--port 8765]
"""
from __future__ import annotations

import argparse
import importlib
import json
import socket
import sys
from pathlib import Path

from lab.bundle import build_showcase_bundle
from lab.runner import execute_run
from lab.verify import run_full_verification


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def cmd_doctor(_args: argparse.Namespace) -> int:
    print(f"Python: {sys.version.split()[0]} ({sys.executable})")
    print(f"Workspace: {PROJECT_ROOT}")
    deps = ["fastapi", "uvicorn", "httpx", "pydantic", "starlette", "openpyxl", "playwright"]
    missing = []
    for mod in deps:
        try:
            m = importlib.import_module(mod)
            ver = getattr(m, "__version__", "installed")
            print(f"  [OK] {mod}: {ver}")
        except ImportError:
            print(f"  [MISSING] {mod}")
            missing.append(mod)
    try:
        import pytest  # type: ignore
        print(f"  [OK] pytest: {pytest.__version__}")
    except ImportError:
        print("  [INFO] pytest: not installed (using Python stdlib unittest as local equivalent)")
    print("  [OK] sqlite3: stdlib")
    print("  [OK] unittest: stdlib")
    return 1 if missing else 0


def cmd_demo(args: argparse.Namespace) -> int:
    seed = int(args.seed)
    scenario = args.scenario
    runs_dir = PROJECT_ROOT / "runs"
    spec_dir = PROJECT_ROOT / "spec"
    rules_doc = json.loads((spec_dir / "rules.json").read_text(encoding="utf-8"))
    tl = rules_doc["scenario_timeline"]

    # Explicit scenario timestamps (independent of wall-clock calendar date!)
    if args.review_time:
        scenario_created = tl["demo_run_created_at_utc"]
        review_time = args.review_time
        temporal_mode = "explicit_review_time"
        expected_rc2_after = None
    elif scenario == "expired":
        # Fresh run on Dec 26 reviewed 1 hour later -> tests EXPIRED exception (not stale evidence!)
        scenario_created = tl.get("demo_post_expiry_run_created_at_utc", "2026-12-26T09:00:00Z")
        review_time = tl["demo_post_expiry_review_time_utc"]
        temporal_mode = "deterministic_expired_scenario"
        expected_rc2_after = "HOLD"
    else:
        scenario_created = tl["demo_run_created_at_utc"]
        review_time = tl["demo_review_time_utc"]
        temporal_mode = "deterministic_scenario"
        expected_rc2_after = "CONDITIONAL GO"

    print(f"Running Endpoint Release Lab demo (seed={seed}, scenario={scenario}, review_time={review_time})...")
    print(f"  Scenario run timestamp: {scenario_created} (separate from real wall-clock execution time)")

    suffix = "" if scenario == "standard" and not args.review_time else f"-{scenario}"

    base = execute_run(
        build="2.0.0", seed=seed, fault_profile="baseline", runs_dir=runs_dir,
        scenario_created_at_utc=scenario_created, review_time_utc=review_time,
        temporal_mode=temporal_mode, label=f"baseline{suffix}",
    )
    print(f"  Baseline 2.0.0:   {base['run_id']} -> {base['assessment']['recommendation']} (expected GO)")

    rc1 = execute_run(
        build="2.1.0-rc1", seed=seed, fault_profile="rc1", runs_dir=runs_dir,
        scenario_created_at_utc=scenario_created, review_time_utc=review_time,
        temporal_mode=temporal_mode, label=f"rc1{suffix}",
    )
    print(f"  Candidate RC1:    {rc1['run_id']} -> {rc1['assessment']['recommendation']} (expected NO-GO; {len(rc1['defects'])} unique defects)")

    rc2 = execute_run(
        build="2.1.0-rc2", seed=seed, fault_profile="rc2", runs_dir=runs_dir,
        scenario_created_at_utc=scenario_created, review_time_utc=review_time,
        temporal_mode=temporal_mode, label=f"rc2{suffix}",
    )
    before = json.loads((Path(rc2["run_dir"]) / "assessment_before_review.json").read_text(encoding="utf-8"))
    after = json.loads((Path(rc2["run_dir"]) / "assessment_after_review.json").read_text(encoding="utf-8"))
    print(f"  Candidate RC2:    {rc2['run_id']} -> Before: {before['recommendation']} | After: {after['recommendation']}")

    # Isolated fault runs only for standard scenario
    if scenario == "standard" and not args.review_time:
        for prof in ("control", "only_bug_001", "only_bug_002", "only_bug_003", "only_bug_004"):
            iso = execute_run(
                build="2.1.0-rc1", seed=seed, fault_profile=prof, runs_dir=runs_dir,
                scenario_created_at_utc=scenario_created, review_time_utc=review_time,
                temporal_mode=temporal_mode, label=f"iso-{prof}",
            )
            print(f"  Diagnostic {prof:<13}: {iso['run_id']} -> {iso['assessment']['recommendation']} (defects={[d['id'] for d in iso['defects']]})")

    # Verify expected outcomes BEFORE publishing presentation bundle (atomic safeguard!)
    ok = (
        base["assessment"]["recommendation"] == "GO"
        and rc1["assessment"]["recommendation"] == "NO-GO"
        and {d["id"] for d in rc1["defects"]} == {"BUG-001", "BUG-002", "BUG-003", "BUG-004"}
        and before["recommendation"] == "HOLD"
        and (expected_rc2_after is None or after["recommendation"] == expected_rc2_after)
    )
    if not ok:
        print("DEMO FAILED: Expected candidate outcomes did not match! Existing showcase bundle was NOT replaced.")
        return 1

    # Write expired scenario into a SEPARATE directory so standard valid showcase bundle stays intact
    if scenario == "expired" or args.review_time:
        target_showcase = PROJECT_ROOT / "showcase_expired"
        label = "expired_scenario" if scenario == "expired" else "explicit_review_time"
    else:
        target_showcase = PROJECT_ROOT / "showcase"
        label = "standard_demo"

    bundle = build_showcase_bundle(
        baseline_run_dir=Path(base["run_dir"]),
        rc1_run_dir=Path(rc1["run_dir"]),
        rc2_run_dir=Path(rc2["run_dir"]),
        showcase_dir=target_showcase,
        scenario_label=label,
    )
    print(f"Showcase bundle atomically published to {target_showcase.name}/data/showcase_bundle.json ({len(bundle['matched_comparison'])} matched checks)")
    print("DEMO COMPLETED: All expectations matched.")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    wb_path = Path(args.workbook) if getattr(args, "workbook", None) else None
    report = run_full_verification(
        PROJECT_ROOT,
        workbook_path=wb_path,
        scenario_mode=bool(getattr(args, "scenario_mode", False)),
    )
    print(json.dumps(report, indent=2))
    return 0 if report["overall_status"] == "PASS" else 1


def _pick_port(preferred: int) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", preferred))
            return preferred
        except OSError:
            s.bind(("127.0.0.1", 0))
            return int(s.getsockname()[1])


def cmd_refresh_staffing(args: argparse.Namespace) -> int:
    from lab.refresh_staffing import refresh_staffing_from_workbook

    targets = ("showcase", "showcase_expired") if args.target == "both" else (args.target,)
    try:
        out = refresh_staffing_from_workbook(
            Path(args.workbook),
            root=PROJECT_ROOT,
            targets=targets,
            snapshot_override_path=Path(args.snapshot) if args.snapshot else None,
            update_governance_snapshot=not args.no_governance_update,
            allow_schedule_issues=not args.strict_clean_schedule,
        )
        print(json.dumps(out, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}), file=sys.stderr)
        return 1


def cmd_serve(args: argparse.Namespace) -> int:
    import uvicorn
    from lab.api import create_app

    port = _pick_port(int(args.port))
    showcase_dir = PROJECT_ROOT / ("showcase_expired" if args.expired else "showcase")
    app = create_app(showcase_dir=showcase_dir)
    print(f"Starting Endpoint Release Readiness Dashboard (loopback only, {showcase_dir.name}) at http://127.0.0.1:{port}/")
    print("Press Ctrl+C to stop cleanly.")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m lab", description="Endpoint Release Readiness & QA Leadership Kit CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Inspect local Python environment and dependencies")
    p_doc.set_defaults(func=cmd_doctor)

    p_demo = sub.add_parser("demo", help="Generate baseline, RC1, RC2, diagnostic runs, and validated showcase bundle")
    p_demo.add_argument("--seed", type=int, default=42)
    p_demo.add_argument("--scenario", choices=["standard", "expired"], default="standard")
    p_demo.add_argument("--review-time", type=str, default=None, help="Optional explicit ISO-8601 UTC review timestamp")
    p_demo.set_defaults(func=cmd_demo)

    p_ver = sub.add_parser("verify", help="Run independent verification across spec, runs, checksums, workbook, UI bundles, and privacy")
    p_ver.add_argument("--workbook", type=str, default=None, help="Optional explicit scenario workbook path to verify against")
    p_ver.add_argument("--scenario-mode", action="store_true", help="Allow faithful HOLD workbook scenario (e.g. twoabs) while still checking snapshot/UI consistency")
    p_ver.set_defaults(func=cmd_verify)

    p_ref = sub.add_parser("refresh-staffing", help="Refresh dashboard bundles atomically from a recalculated XLSX workbook")
    p_ref.add_argument("--workbook", type=str, required=True, help="Path to recalculated capacity_plan.xlsx")
    p_ref.add_argument("--target", choices=["showcase", "showcase_expired", "both"], default="both")
    p_ref.add_argument("--snapshot", type=str, default=None, help="Optional snapshot JSON to validate against workbook (rejects stale)")
    p_ref.add_argument("--no-governance-update", action="store_true", help="Do not overwrite governance/staffing_snapshot.json")
    p_ref.add_argument("--strict-clean-schedule", action="store_true", help="Reject workbooks that contain any schedule issue")
    p_ref.set_defaults(func=cmd_refresh_staffing)

    p_srv = sub.add_parser("serve", help="Serve the read-only client dashboard and local lab API on 127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8765)
    p_srv.add_argument("--expired", action="store_true", help="Serve the deliberately expired HOLD demonstration bundle")
    p_srv.set_defaults(func=cmd_serve)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
