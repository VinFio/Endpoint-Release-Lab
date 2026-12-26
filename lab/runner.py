"""Immutable laboratory run executor and artifact pipeline (Sprint 2 / F1, F2, F3).

Every run creates a fresh directory `runs/<run-id>/` with:
- `approved_plan.json` (frozen BEFORE execution)
- `lab.sqlite` (isolated per-run DB)
- `inputs.json`, `events.jsonl`, `results.json`, `junit.xml`
- `ui_tc032_evidence.json` (attributable Playwright freshness evidence for TC-032)
- `defects.json`, `rcas.json`, `assessment.json` (plus before/after snapshots for RC2)
- `summary.md`, `manifest.json`, `checksums.sha256`

Explicit temporal separation:
- `real_executed_at_utc`: actual wall-clock execution time
- `created_at_utc`: scenario run creation timestamp (or wall clock in live mode)
- `review_time_utc`: simulated governance review timestamp
"""
from __future__ import annotations

import hashlib
import json
import time
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from starlette.testclient import TestClient

from lab.api import create_app
from lab.cases import execute_business_suite
from lab.clock import utc_now_iso
from lab.compat import validate_core_matrix
from lab.defects import build_defects_snapshot, build_rcas_snapshot
from lab.evaluator import evaluate_release
from lab.faults import resolve_fault_profile
from lab.plan import freeze_approved_plan


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SPEC_DIR = PROJECT_ROOT / "spec"
DEFAULT_RUNS_DIR = PROJECT_ROOT / "runs"
DEFAULT_SHOWCASE_DIR = PROJECT_ROOT / "showcase"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_junit_xml(results: list[dict[str, Any]], out_path: Path, suite_name: str) -> None:
    failures = sum(1 for r in results if r["status"] == "failed")
    skipped = sum(1 for r in results if r["status"] in ("blocked", "not_run"))
    suite = ET.Element(
        "testsuite",
        attrib={
            "name": suite_name,
            "tests": str(len(results)),
            "failures": str(failures),
            "skipped": str(skipped),
            "errors": "0",
        },
    )
    for r in results:
        cls = r.get("test_classification", "business_acceptance")
        tc = ET.SubElement(
            suite,
            "testcase",
            attrib={
                "classname": f"{r['build']}.{cls}.{r['os_family']}.{r['network_mode']}",
                "name": f"{r['case_id']} {r['title']}",
            },
        )
        if r["status"] == "failed":
            fail = ET.SubElement(
                tc,
                "failure",
                attrib={"type": r.get("defect_id") or "assertion_failure", "message": r["actual"]},
            )
            fail.text = f"Expected: {r['expected']}\nActual: {r['actual']}"
        elif r["status"] in ("blocked", "not_run"):
            ET.SubElement(tc, "skipped", attrib={"message": r["actual"]})

    tree = ET.ElementTree(suite)
    ET.indent(tree, space="  ")
    tree.write(out_path, encoding="utf-8", xml_declaration=True)


def render_summary_markdown(assessment: dict[str, Any], defects: list[dict[str, Any]], manifest: dict[str, Any]) -> str:
    m = assessment["metrics"]
    by_cls = m.get("by_classification", {})
    lines = [
        f"# Release Assessment — {assessment['build']} ({assessment['snapshot_label']})",
        "",
        f"> **Recommendation:** **{assessment['recommendation']}** — {assessment['headline']}",
        "",
        f"{assessment.get('plain_summary', '')}",
        "",
        f"- **Run ID:** `{assessment['run_id']}`",
        f"- **Ruleset:** `{assessment['ruleset_id']}`",
        f"- **Temporal Mode:** `{assessment.get('temporal_mode', 'live_wall_clock')}`",
        f"- **Scenario Run Timestamp (UTC):** `{assessment.get('run_created_at_utc')}`",
        f"- **Real Execution Timestamp (UTC):** `{assessment.get('real_executed_at_utc')}`",
        f"- **Governance Review Timestamp (UTC):** `{assessment['review_time_utc']}`",
        f"- **Evidence Currency:** `{assessment['evidence_currency']}`",
        f"- **Reason Codes:** `{', '.join(assessment.get('reason_codes', [])) or 'NONE'}`",
        f"- **Evidence Modes:** `local_integration`, `ui_automation` (separate support checks: `rule_unit_check`, `fixture_replay`)",
        f"- **Simulated Inputs:** `device`, `clock`, `network`, `organization` (no real OS, proxy, or VM tested)",
        f"- **VM Validation Status:** `planned_not_executed`",
        f"- **Real Elapsed Runner Time:** `{manifest.get('real_elapsed_ms')} ms`",
        "",
        "## Next Action",
        f"**Owner:** {assessment.get('next_owner', 'Release Owner')}  ",
        assessment["next_action"],
        "",
        "## Metrics Contract (Business Acceptance + UI Automation)",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Planned (Business + UI) | {m['planned']} |",
        f"| Passed | {m['passed']} |",
        f"| Failed | {m['failed']} |",
        f"| Blocked | {m['blocked']} |",
        f"| Not Run | {m['not_run']} |",
        f"| Completion | {m['completion']['display']} |",
        f"| Pass Rate | {m['pass_rate']['display']} |",
        f"| P0 Coverage | {m['p0_coverage']['display']} |",
        "",
        "## Check Breakdown by Classification (Total Defined: " + str(m.get("total_defined_cases", m["planned"])) + ")",
        "",
        "| Classification | Planned | Passed | Failed | Blocked | Not Run | Counted in Business Gate? |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for cls_name in ("business_acceptance", "ui_automation", "rule_engine_unit", "compatibility_fixture"):
        b = by_cls.get(cls_name)
        if b:
            counted = "Yes" if cls_name in ("business_acceptance", "ui_automation") else "No (separate)"
            lines.append(f"| `{cls_name}` | {b['planned']} | {b['passed']} | {b['failed']} | {b['blocked']} | {b['not_run']} | {counted} |")

    lines.extend(["", "## Unique Open Defects"])
    if not defects:
        lines.append("- None.")
    else:
        for d in defects:
            lines.append(
                f"- **{d['id']} ({d['severity']})** — {d['title']} "
                f"[failed checks: {d['failed_case_count']}; disposition: `{d['disposition']}`]"
            )
    if assessment["accepted_exceptions"]:
        lines.append("\n## Accepted Time-Limited Exceptions")
        for exc in assessment["accepted_exceptions"]:
            lines.append(
                f"- **{exc['exception_id']}** ({exc['issue_id']}, {exc['severity']}): "
                f"approved `{exc['approved_at_utc']}`, expires `{exc['expires_at_utc']}` by {exc['business_owner']}. "
                f"Test result remains **FAILED**."
            )
    if assessment["pending_exceptions"]:
        lines.append("\n## Pending / Rejected Risk Acceptances")
        for pe in assessment["pending_exceptions"]:
            lines.append(f"- {pe}")
    if assessment["evidence_gaps"]:
        lines.append("\n## Evidence Gaps")
        for eg in assessment["evidence_gaps"]:
            lines.append(f"- {eg}")
    lines.extend(
        [
            "",
            "---",
            "*Fictional local QA demonstration. This summary cannot authorize or initiate a real deployment.*",
        ]
    )
    return "\n".join(lines) + "\n"


def _write_checksums(run_dir: Path) -> dict[str, str]:
    checksums: dict[str, str] = {}
    for p in sorted(run_dir.iterdir()):
        if p.is_file() and p.name != "checksums.sha256":
            checksums[p.name] = sha256_file(p)
    lines = [f"{digest}  {name}" for name, digest in sorted(checksums.items())]
    (run_dir / "checksums.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return checksums


def execute_run(
    *,
    build: str,
    seed: int = 42,
    fault_profile: str | None = None,
    runs_dir: Path = DEFAULT_RUNS_DIR,
    spec_dir: Path = DEFAULT_SPEC_DIR,
    showcase_dir: Path = DEFAULT_SHOWCASE_DIR,
    review_time_utc: str | None = None,
    scenario_created_at_utc: str | None = None,
    temporal_mode: str = "live_wall_clock",
    exceptions: list[dict[str, Any]] | None = None,
    label: str | None = None,
    simulate_unavailable_browser: bool = False,
) -> dict[str, Any]:
    """Execute one complete immutable lab run and persist all artifacts."""
    t0 = time.perf_counter()
    real_executed_utc = utc_now_iso()
    profile = resolve_fault_profile(build, fault_profile)
    slug = (label or f"{build}-{profile.name}").replace(".", "").replace(" ", "-").lower()
    run_id = f"run-{slug}-s{seed}-{uuid.uuid4().hex[:8]}"
    run_dir = Path(runs_dir) / run_id
    run_dir.mkdir(parents=True, exist_ok=False)

    rules_doc = json.loads((spec_dir / "rules.json").read_text(encoding="utf-8"))
    exc_doc = json.loads((spec_dir / "exceptions.json").read_text(encoding="utf-8"))
    all_exceptions = exceptions if exceptions is not None else exc_doc["exceptions"]
    expiry_semantics = rules_doc.get("exception_expiry_semantics", "exclusive_end_expired_at_boundary")
    rule_max_bounds = {k: float(v) for k, v in rules_doc.get("rule_max_bounds", {"inventory_lag_seconds": 1200}).items()}
    product_objectives = {k: float(v) for k, v in rules_doc.get("product_objectives", {"inventory_lag_seconds": 900}).items()}
    pilot_policy = {k: float(v) for k, v in rules_doc.get("pilot_policy", {"max_fleet_fraction_pct": 1.0, "min_observation_window_minutes": 1, "max_observation_window_minutes": 120}).items()}

    created_utc = scenario_created_at_utc or real_executed_utc
    eff_review_time = review_time_utc or created_utc

    # Freeze approved test plan BEFORE execution (F1)
    approved_plan = freeze_approved_plan(
        spec_dir=spec_dir,
        build=build,
        ruleset_id=rules_doc["ruleset_id"],
        plan_id=f"PLAN-{run_id}",
        created_at_utc=created_utc,
    )
    (run_dir / "approved_plan.json").write_text(json.dumps(approved_plan, indent=2), encoding="utf-8")

    db_path = run_dir / "lab.sqlite"
    app = create_app(db_path=db_path, runs_dir=runs_dir, showcase_dir=showcase_dir)

    with TestClient(app) as client:
        create_resp = client.post(
            "/api/runs",
            json={
                "run_id": run_id,
                "build": build,
                "seed": seed,
                "fault_profile": profile.name,
                "notes": f"Automated lab run for {build} ({profile.name}) seed={seed} mode={temporal_mode}",
            },
        )
        create_resp.raise_for_status()
        results = execute_business_suite(
            client,
            app.state.db,
            run_id=run_id,
            build=build,
            seed=seed,
            profile=profile,
            spec_dir=spec_dir,
            run_dir=run_dir,
            showcase_dir=showcase_dir,
            simulate_unavailable_browser=simulate_unavailable_browser,
        )

    events = app.state.db.get_events(run_id)
    matrix_validation = validate_core_matrix(results, build)
    defects = build_defects_snapshot(run_id=run_id, build=build, results=results)
    rcas = build_rcas_snapshot(run_id=run_id, build=build, results=results, events=events)
    real_elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    inputs = {
        "run_id": run_id,
        "build": build,
        "seed": seed,
        "fault_profile": profile.to_dict(),
        "ruleset_id": rules_doc["ruleset_id"],
        "temporal_mode": temporal_mode,
        "planned_cases_total": approved_plan["total_defined_cases"],
        "planned_business_cases": approved_plan["business_planned_count"],
        "created_at_utc": created_utc,
        "real_executed_at_utc": real_executed_utc,
        "review_time_utc": eff_review_time,
        "expiry_semantics": expiry_semantics,
        "approved_plan_id": approved_plan["plan_id"],
    }
    (run_dir / "inputs.json").write_text(json.dumps(inputs, indent=2), encoding="utf-8")

    with (run_dir / "events.jsonl").open("w", encoding="utf-8") as f:
        for ev in events:
            f.write(json.dumps(ev, sort_keys=True) + "\n")

    results_payload = {
        "run_id": run_id,
        "build": build,
        "seed": seed,
        "fault_profile": profile.name,
        "approved_plan_id": approved_plan["plan_id"],
        "matrix_validation": matrix_validation,
        "results": results,
    }
    (run_dir / "results.json").write_text(json.dumps(results_payload, indent=2), encoding="utf-8")
    write_junit_xml(results, run_dir / "junit.xml", f"EndpointReleaseLab.{build}.{profile.name}")
    (run_dir / "defects.json").write_text(json.dumps({"run_id": run_id, "build": build, "defects": defects}, indent=2), encoding="utf-8")
    (run_dir / "rcas.json").write_text(json.dumps({"run_id": run_id, "build": build, "rcas": rcas}, indent=2), encoding="utf-8")

    manifest_base = {
        "run_id": run_id,
        "build": build,
        "seed": seed,
        "fault_profile": profile.name,
        "ruleset_id": rules_doc["ruleset_id"],
        "temporal_mode": temporal_mode,
        "created_at_utc": created_utc,
        "real_executed_at_utc": real_executed_utc,
        "review_time_utc": eff_review_time,
        "expiry_semantics": expiry_semantics,
        "real_elapsed_ms": real_elapsed_ms,
        "evidence_modes": ["local_integration", "ui_automation", "rule_unit_check", "fixture_replay"],
        "simulated_inputs": ["device", "clock", "network", "organization"],
        "vm_validation_status": "planned_not_executed",
        "matrix_valid": matrix_validation["valid"],
        "core_matrix_required": matrix_validation["required_count"],
        "core_matrix_observed": matrix_validation["observed_core_rows"],
        "approved_plan_id": approved_plan["plan_id"],
    }

    # For RC2, preserve BOTH identical-evidence decision snapshots: before & after risk review
    if build == "2.1.0-rc2":
        assessment_before = evaluate_release(
            ruleset_id=rules_doc["ruleset_id"],
            target_build=build,
            run_manifest=manifest_base,
            results=results,
            defects=defects,
            matrix_validation=matrix_validation,
            review_time_utc=eff_review_time,
            freshness_window_hours=float(rules_doc["freshness_window_hours"]),
            exceptions=[],
            approved_plan=approved_plan,
            snapshot_label="Before risk review",
            expiry_semantics=expiry_semantics,
            temporal_mode=temporal_mode,
            real_executed_at_utc=real_executed_utc,
            rule_max_bounds=rule_max_bounds,
            product_objectives=product_objectives,
            pilot_policy=pilot_policy,
            run_dir=run_dir,
            require_ui_run_id=True,
            results_approved_plan_id=results_payload["approved_plan_id"],
        )
        assessment_after = evaluate_release(
            ruleset_id=rules_doc["ruleset_id"],
            target_build=build,
            run_manifest=manifest_base,
            results=results,
            defects=defects,
            matrix_validation=matrix_validation,
            review_time_utc=eff_review_time,
            freshness_window_hours=float(rules_doc["freshness_window_hours"]),
            exceptions=all_exceptions,
            approved_plan=approved_plan,
            snapshot_label="After risk review",
            expiry_semantics=expiry_semantics,
            temporal_mode=temporal_mode,
            real_executed_at_utc=real_executed_utc,
            rule_max_bounds=rule_max_bounds,
            product_objectives=product_objectives,
            pilot_policy=pilot_policy,
            run_dir=run_dir,
            require_ui_run_id=True,
            results_approved_plan_id=results_payload["approved_plan_id"],
        )
        (run_dir / "assessment_before_review.json").write_text(json.dumps(assessment_before, indent=2), encoding="utf-8")
        (run_dir / "assessment_after_review.json").write_text(json.dumps(assessment_after, indent=2), encoding="utf-8")
        primary_assessment = assessment_after
    else:
        primary_assessment = evaluate_release(
            ruleset_id=rules_doc["ruleset_id"],
            target_build=build,
            run_manifest=manifest_base,
            results=results,
            defects=defects,
            matrix_validation=matrix_validation,
            review_time_utc=eff_review_time,
            freshness_window_hours=float(rules_doc["freshness_window_hours"]),
            exceptions=[],
            approved_plan=approved_plan,
            snapshot_label="Initial assessment",
            expiry_semantics=expiry_semantics,
            temporal_mode=temporal_mode,
            real_executed_at_utc=real_executed_utc,
            rule_max_bounds=rule_max_bounds,
            product_objectives=product_objectives,
            pilot_policy=pilot_policy,
            run_dir=run_dir,
            require_ui_run_id=True,
            results_approved_plan_id=results_payload["approved_plan_id"],
        )

    (run_dir / "assessment.json").write_text(json.dumps(primary_assessment, indent=2), encoding="utf-8")
    (run_dir / "summary.md").write_text(render_summary_markdown(primary_assessment, defects, manifest_base), encoding="utf-8")
    manifest = {
        **manifest_base,
        "recommendation": primary_assessment["recommendation"],
        "reason_codes": primary_assessment["reason_codes"],
        "metrics": primary_assessment["metrics"],
        "defect_count": len(defects),
        "event_count": len(events),
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    checksums = _write_checksums(run_dir)
    manifest["checksum_count"] = len(checksums)

    return {
        "run_id": run_id,
        "run_dir": str(run_dir),
        "manifest": manifest,
        "assessment": primary_assessment,
        "defects": defects,
        "rcas": rcas,
        "results": results,
    }


def normalized_outcome_signature(results: list[dict[str, Any]]) -> list[tuple[Any, ...]]:
    """Return run-ID-independent normalized signature for determinism verification (A1.4)."""
    return [
        (
            r["case_id"],
            r["env_id"],
            r["operation"],
            r["status"],
            r.get("defect_id"),
            r.get("first_checkin_seconds"),
            r.get("inventory_lag_seconds"),
        )
        for r in results
    ]
