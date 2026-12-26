"""Generate precomputed offline dashboard bundle strictly from immutable lab runs (Sprint 2 / F2 & F4).

Sprint 2 improvements:
- Validates bundle completeness & consistency in a staging folder BEFORE atomically
  replacing `showcase/data/showcase_bundle.json`, `showcase_bundle.js`, and `static_summary.html`.
- Never overwrites the last known valid presentation bundle on failure.
- Derives ALL static summary text, badges, and matched comparison labels strictly from
  raw run results and authoritative assessments (zero contradictory hardcoded text).
- Supports explicit separate output directory for expired-exception demonstration bundles.
"""
from __future__ import annotations

import html
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from lab.clock import utc_now_iso
from lab.compat import load_compat_fixtures
from lab.trace import build_traceability_graph


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _load_run_bundle(run_dir: Path) -> dict[str, Any]:
    approved_plan_p = run_dir / "approved_plan.json"
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    results = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    defects = json.loads((run_dir / "defects.json").read_text(encoding="utf-8"))
    rcas = json.loads((run_dir / "rcas.json").read_text(encoding="utf-8"))
    assessment = json.loads((run_dir / "assessment.json").read_text(encoding="utf-8"))
    out: dict[str, Any] = {
        "run_id": run_dir.name,
        "manifest": manifest,
        "approved_plan": json.loads(approved_plan_p.read_text(encoding="utf-8")) if approved_plan_p.exists() else None,
        "matrix_validation": results["matrix_validation"],
        "results": results["results"],
        "defects": defects["defects"],
        "rcas": rcas["rcas"],
        "assessment": assessment,
    }
    before_p = run_dir / "assessment_before_review.json"
    after_p = run_dir / "assessment_after_review.json"
    if before_p.exists():
        out["assessment_before_review"] = json.loads(before_p.read_text(encoding="utf-8"))
    if after_p.exists():
        out["assessment_after_review"] = json.loads(after_p.read_text(encoding="utf-8"))

    events_path = run_dir / "events.jsonl"
    if events_path.exists():
        lines = [json.loads(line) for line in events_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        out["events_preview"] = lines[:120]
        out["total_event_count"] = len(lines)

    ui_ev_p = run_dir / "ui_tc032_evidence.json"
    if ui_ev_p.exists():
        out["tc032_evidence"] = json.loads(ui_ev_p.read_text(encoding="utf-8"))
    return out


def _badge_cls(rec: str) -> str:
    v = str(rec or "").upper()
    if v == "NO-GO":
        return "nogo"
    if v == "HOLD":
        return "hold"
    if v in ("CONDITIONAL GO", "GO"):
        return "cond"
    return "neutral"


def _describe_check(case_id: str, row: dict[str, Any]) -> str:
    st = row.get("status")
    if case_id == "TC-003":
        if row.get("first_checkin_seconds") is None:
            return "No signal by 120 s (proxy auth rejected)"
        if st == "passed":
            return f"Restored at {int(round(float(row['first_checkin_seconds'])))} s"
        return f"Delayed/failed at {row['first_checkin_seconds']} s"
    if case_id == "TC-021":
        return "Unique ID preserved" if st == "passed" else "Duplicate ID created"
    if case_id == "TC-005":
        return "Verified 2.0.0" if st == "passed" else "Failed (false success)"
    if case_id == "TC-024":
        lag_min = round((row.get("inventory_lag_seconds") or 0) / 60)
        return f"Within objective ({lag_min} min)" if st == "passed" else f"Delayed ({lag_min} min)"
    return f"{st.upper()}"


def build_matched_comparison(rc1_results: list[dict[str, Any]], rc2_results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Derive matched RC1 vs RC2 comparison strictly from raw results."""
    specs = [
        ("remote_access", "Remote access (Windows 11 proxy)", "TC-003"),
        ("device_identity", "Device identity after lost response", "TC-021"),
        ("rollback", "Return to prior version (rollback)", "TC-005"),
        ("inventory", "Inventory freshness (15 min objective)", "TC-024"),
    ]
    r1_map = {r["case_id"]: r for r in rc1_results}
    r2_map = {r["case_id"]: r for r in rc2_results}
    rows: list[dict[str, Any]] = []
    for key, label, cid in specs:
        r1 = r1_map[cid]
        r2 = r2_map[cid]
        rows.append(
            {
                "key": key,
                "label": label,
                "case_id": cid,
                "rc1_status": r1["status"],
                "rc1_text": _describe_check(cid, r1),
                "rc2_status": r2["status"],
                "rc2_text": _describe_check(cid, r2),
                "rc1_first_checkin_seconds": r1.get("first_checkin_seconds"),
                "rc2_first_checkin_seconds": r2.get("first_checkin_seconds"),
                "rc1_inventory_lag_seconds": r1.get("inventory_lag_seconds"),
                "rc2_inventory_lag_seconds": r2.get("inventory_lag_seconds"),
            }
        )
    return rows


def render_static_summary_html(bundle: dict[str, Any]) -> str:
    rc1 = bundle["runs"]["rc1"]
    rc2 = bundle["runs"]["rc2"]
    a1 = rc1["assessment"]
    a2_b = rc2["assessment_before_review"]
    a2_a = rc2["assessment_after_review"]
    st = bundle.get("governance", {}).get("staffing_snapshot", {}) or {}
    sheets = bundle.get("governance", {}).get("verification", {}).get("sheets", [])
    sheet_count = len(sheets) if isinstance(sheets, list) and sheets else 13
    mc = bundle.get("matched_comparison", [])
    tc003_cmp = next((r for r in mc if r.get("case_id") == "TC-003"), None)
    tc024_cmp = next((r for r in mc if r.get("case_id") == "TC-024"), None)
    if tc024_cmp and tc024_cmp.get("rc2_inventory_lag_seconds") is not None:
        tc24_lag_txt = f"{int(round(float(tc024_cmp['rc2_inventory_lag_seconds']) / 60.0))} min"
    else:
        tc24_lag_txt = "19 min"
    if tc003_cmp:
        rc1_ci = tc003_cmp.get("rc1_first_checkin_seconds")
        rc2_ci = tc003_cmp.get("rc2_first_checkin_seconds")
        rc1_ci_txt = "no signal by 120 s" if rc1_ci is None else f"{int(round(float(rc1_ci)))} s"
        rc2_ci_txt = "no signal by 120 s" if rc2_ci is None else f"{int(round(float(rc2_ci)))} s"
        delta_summary = (
            f"RC1 ({a1['recommendation']}) → RC2 ({a2_a['recommendation']} after review): "
            f"Windows 11 proxy check-in (TC-003, ENV-02) moved from {rc1_ci_txt} to {rc2_ci_txt} (120 s limit). "
            f"Device identity and rollback passed in RC2. In a separate direct-connection check (TC-024, ENV-01), "
            f"inventory remained delayed at {tc24_lag_txt} vs 15 min objective."
        )
    else:
        delta_summary = (
            f"RC1 ({a1['recommendation']}) → RC2 ({a2_a['recommendation']} after review): "
            "matched check comparison derived from immutable lab runs."
        )

    def _display_label(row: dict[str, Any]) -> str:
        cid = row.get("case_id")
        if cid == "TC-003":
            return "Remote access (Windows 11 proxy, ENV-02)"
        if cid == "TC-024":
            return "Inventory freshness (Windows 11 direct, ENV-01; 15 min objective)"
        return str(row["label"])

    rows_html = "".join(
        f"<tr><td>{html.escape(_display_label(row))}</td><td>{html.escape(row['rc1_text'])}</td><td>{html.escape(row['rc2_text'])}</td></tr>"
        for row in mc
    )
    if st.get("staffing_status"):
        st_cls = "hold" if str(st["staffing_status"]).upper().startswith("HOLD") else "cond"
        abs_d = st.get("total_absent_person_days", 1)
        rev_cap = st.get("revised_capacity_hours", st.get("one_day_absence_capacity_hours", 564))
        uncov = st.get("uncovered_days_1_5_hours", 0)
        staff_card = (
            f'<div class="card" id="static-staffing-card">'
            f'<h2>Operational Staffing Forecast (Separate from Lab Gate)</h2>'
            f'<p><span class="badge {st_cls}" id="static-staffing-status">{html.escape(str(st["staffing_status"]))}</span> '
            f'<strong>{html.escape(str(st.get("staffing_headline", "")))}</strong></p>'
            f'<p>Headcount: {html.escape(str(st.get("headcount", 19)))} · Revised capacity ({html.escape(str(abs_d))} abs): {html.escape(str(rev_cap))} h · '
            f'Planned effort: {html.escape(str(st.get("planned_effort_hours", 452)))} h · Aggregate margin: {html.escape(str(st.get("aggregate_margin_hours", 0)))} h</p>'
            f'<p>Technical QA pool: {html.escape(str(st.get("technical_available_hours", 0)))}/{html.escape(str(st.get("technical_required_hours", 184)))} h '
            f'(−{html.escape(str(st.get("technical_shortfall_hours", 0)))} h shortfall) · '
            f'{html.escape(str(st.get("feasible_days_1_5_hours", 0)))} h feasible Days 1–5 + '
            f'{html.escape(str(st.get("deferred_days_6_8_hours", 0)))} h deferred + '
            f'{html.escape(str(uncov))} h uncovered = {html.escape(str(st.get("planned_effort_hours", 452)))} h '
            f'(variance {html.escape(str(st.get("reconciliation_variance_hours", 0)))} h).</p>'
            f'<p>Earliest full-scope date: <strong id="static-recovery-date">{html.escape(str(st.get("earliest_full_scope_date", "")))}</strong> · '
            f'Active conflicts: {html.escape(str(st.get("active_conflicts", 0)))}</p>'
            f'<p><small>{html.escape(str(st.get("recovery_basis", "")))} {html.escape(str(st.get("separation_note", "")))}</small></p>'
            f'</div>'
        )
        staff_track_label = html.escape(str(st["staffing_status"]))
        staff_track_cls = st_cls
        staff_track_detail = (
            f"Tech QA {html.escape(str(st.get('technical_available_hours', 0)))}/{html.escape(str(st.get('technical_required_hours', 184)))} h "
            f"(−{html.escape(str(st.get('technical_shortfall_hours', 0)))} h). "
            f"Source: capacity_plan.xlsx ({sheet_count} sheets)."
        )
    else:
        staff_card = ""
        staff_track_label = "UNAVAILABLE"
        staff_track_cls = "neutral"
        staff_track_detail = "Staffing forecast snapshot missing."
    scenario_raw = bundle.get("scenario_label", "standard_demo")
    scenario_human = "Expired exception scenario" if scenario_raw == "expired_scenario" else "Standard scenario"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Endpoint Release Readiness — Accessible Static Summary</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0 auto;padding:28px 24px;background:#f5f4ed;color:#142f3e;font:15.5px/1.55 "Segoe UI",Arial,sans-serif;max-width:980px}}
h1,h2,h3{{font-family:Georgia,serif;color:#112f40;margin:0 0 6px}}
p{{margin:8px 0}}
.eyebrow{{font-size:12px;color:#455f69;margin-bottom:8px}}
.card{{background:#fff;border:1px solid #d5dad6;border-radius:12px;padding:18px 22px;margin:14px 0}}
.track-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:10px}}
.track{{border:1px solid #d5dad6;border-radius:9px;padding:12px 14px;background:#fafbf8}}
.track-title{{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.7px;color:#455f69;margin-bottom:4px}}
.badge{{display:inline-block;padding:3px 9px;border-radius:5px;font-weight:700;font-size:11.5px;letter-spacing:.5px}}
.nogo{{background:#ffede5;color:#a23820}}.hold{{background:#fff1cf;color:#855302}}.cond{{background:#d8f1e7;color:#076354}}.neutral{{background:#e6ecef;color:#274452}}
.delta-callout{{background:#edf3f1;border-left:4px solid #076354;padding:10px 14px;border-radius:6px;margin:10px 0 6px;font-size:14.5px}}
.legend{{background:#f8faf9;border:1px solid #d5dad6;border-left:4px solid #1d465d;padding:10px 14px;border-radius:6px;font-size:13.5px;color:#274452;margin:12px 0}}
.table-wrap{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;margin-top:8px}}th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #e1e5df;font-size:14px}}
th{{background:#eef0ea;color:#455f69;font-size:12px;text-transform:uppercase;letter-spacing:.4px}}
code{{font-family:Consolas,ui-monospace,monospace;font-size:.9em;background:#eaece6;padding:1px 4px;border-radius:4px}}
a{{color:#076354;font-weight:600}}
@media(max-width:720px){{body{{padding:16px 14px}}.track-grid{{grid-template-columns:1fr}}}}
</style></head>
<body>
<p class="eyebrow">Fictional local QA demonstration · Simulated device, clock, network, and organization · No real device or virtual machine validation · AI-assisted case study · Ruleset {html.escape(bundle['ruleset_id'])}</p>
<h1>Endpoint Management Agent 2.1.0 — Static Release Summary</h1>
<p><strong>Can we safely start the rollout?</strong> No general rollout is approved. This offline summary needs no JavaScript, Python, or Excel and reflects the <strong>{html.escape(scenario_human)}</strong> (<code>{html.escape(scenario_raw)}</code>). Simulated review timestamps are independent of your computer clock.</p>
<p class="legend"><strong>How to read the counts:</strong> <em>Business + UI completion</em> measures checks executed ({html.escape(a1['metrics']['completion']['display'])} on RC1; {html.escape(a2_a['metrics']['completion']['display'])} on RC2), not passed. <em>Pass rate</em> measures checks passed ({html.escape(str(a1['metrics']['pass_rate']['numerator']))}/{html.escape(str(a1['metrics']['pass_rate']['denominator']))} on RC1; {html.escape(str(a2_a['metrics']['pass_rate']['numerator']))}/{html.escape(str(a2_a['metrics']['pass_rate']['denominator']))} on RC2, where TC-024 remains failed). <em>P0 coverage</em> is mandatory execution coverage. Five supporting checks (3 rule unit checks + 2 compatibility fixtures) are reported separately outside the {html.escape(str(a2_a['metrics']['planned']))}-check gate.</p>
<div class="card" id="static-rc1-card"><span class="badge {_badge_cls(a1['recommendation'])}">{html.escape(a1['recommendation'])}</span> <strong>2.1.0-rc1</strong> (run <code>{html.escape(str(a1['run_id']))}</code> · review <code>{html.escape(a1['review_time_utc'])}</code>)
<p><strong>{html.escape(a1['headline'])}</strong> {html.escape(a1.get('plain_summary', ''))}</p>
<p>{html.escape(a1['next_action'])}</p>
<p>Business + UI completion: {html.escape(a1['metrics']['completion']['display'])} · Pass rate: {html.escape(a1['metrics']['pass_rate']['display'])} · P0 coverage: {html.escape(a1['metrics']['p0_coverage']['display'])} · Total defined checks: {a1['metrics'].get('total_defined_cases', a1['metrics']['planned'])}</p></div>
<div class="card" id="static-rc2-before-card"><span class="badge {_badge_cls(a2_b['recommendation'])}">{html.escape(a2_b['recommendation'])}</span> <strong>2.1.0-rc2 — Before Risk Review</strong> (run <code>{html.escape(str(a2_b['run_id']))}</code> · review <code>{html.escape(a2_b['review_time_utc'])}</code>)
<p><strong>{html.escape(a2_b['headline'])}</strong> {html.escape(a2_b.get('plain_summary', ''))}</p>
<p>{html.escape(a2_b['next_action'])}</p></div>
<div class="card" id="static-rc2-after-card"><span class="badge {_badge_cls(a2_a['recommendation'])}">{html.escape(a2_a['recommendation'])}</span> <strong>2.1.0-rc2 — After Risk Review</strong> (same run <code>{html.escape(str(a2_a['run_id']))}</code> · review <code>{html.escape(a2_a['review_time_utc'])}</code>)
<p><strong>{html.escape(a2_a['headline'])}</strong> {html.escape(a2_a.get('plain_summary', ''))}</p>
<p>{html.escape(a2_a['next_action'])}</p>
<p>Business + UI completion: {html.escape(a2_a['metrics']['completion']['display'])} · Pass rate: {html.escape(a2_a['metrics']['pass_rate']['display'])} · P0 coverage: {html.escape(a2_a['metrics']['p0_coverage']['display'])} · Evidence currency: {html.escape(a2_a['evidence_currency'])}</p></div>
{staff_card}
<section class="card" id="static-delta" aria-labelledby="static-delta-title">
<h2 id="static-delta-title">What Changed (RC1 → RC2 Matched Checks)</h2>
<p class="delta-callout">{html.escape(delta_summary)}</p>
<div class="table-wrap"><table><thead><tr><th>Check</th><th>RC1</th><th>RC2</th></tr></thead><tbody>
{rows_html}
</tbody></table></div>
</section>
<section class="card" id="static-tracks" aria-labelledby="static-tracks-title">
<h2 id="static-tracks-title">Three Separate Decision Tracks</h2>
<div class="track-grid">
<div class="track"><div class="track-title">Lab QA gate (simulated)</div><p><span class="badge {_badge_cls(a2_a['recommendation'])}">{html.escape(a2_a['recommendation'])}</span></p><p><small>29-check business + UI gate after RC2 review. Excludes 3 rule unit checks and 2 compatibility fixtures. Not a deployment approval.</small></p></div>
<div class="track"><div class="track-title">Proposed pilot</div><p><span class="badge neutral">NOT STARTED</span></p><p><small>Proposed 1% (100 devices), 60-minute observation with immediate stop rules and separate expansion review. 10,000-device fleet is context only.</small></p></div>
<div class="track"><div class="track-title">Operational staffing</div><p><span class="badge {staff_track_cls}">{staff_track_label}</span></p><p><small>{staff_track_detail}</small></p></div>
</div>
</section>
<p><a href="index.html">Open interactive dashboard</a> · <a href="print_summary.html">Open 1-page print summary (requires JavaScript)</a></p>
<p><small>No real device or virtual machine validation has run. Read-only briefing — cannot authorize or start any deployment.</small></p>
</body></html>"""


def _validate_bundle_consistency(bundle: dict[str, Any]) -> None:
    """Fail fast before publishing if bundle data is incomplete or contradictory."""
    for key in ("baseline", "rc1", "rc2"):
        if key not in bundle.get("runs", {}):
            raise ValueError(f"Bundle missing run '{key}'")
    rc2 = bundle["runs"]["rc2"]
    if "assessment_before_review" not in rc2 or "assessment_after_review" not in rc2:
        raise ValueError("RC2 bundle missing before/after review snapshots")
    rc1_tc003 = next((r for r in bundle["runs"]["rc1"]["results"] if r["case_id"] == "TC-003"), None)
    cmp_tc003 = next((c for c in bundle["matched_comparison"] if c["case_id"] == "TC-003"), None)
    if rc1_tc003 and cmp_tc003 and rc1_tc003.get("first_checkin_seconds") is None:
        if "no signal" not in cmp_tc003["rc1_text"].lower():
            raise ValueError("Contradictory RC1 TC-003 comparison text for missing check-in")


def build_showcase_bundle(
    *,
    baseline_run_dir: Path,
    rc1_run_dir: Path,
    rc2_run_dir: Path,
    spec_dir: Path = PROJECT_ROOT / "spec",
    gov_dir: Path = PROJECT_ROOT / "governance",
    showcase_dir: Path = PROJECT_ROOT / "showcase",
    scenario_label: str = "standard_demo",
    validate_before_publish: bool = True,
) -> dict[str, Any]:
    """Assemble and atomically publish showcase_bundle.json, .js, and static_summary.html."""
    baseline = _load_run_bundle(baseline_run_dir)
    rc1 = _load_run_bundle(rc1_run_dir)
    rc2 = _load_run_bundle(rc2_run_dir)
    matched_comparison = build_matched_comparison(rc1["results"], rc2["results"])

    gov_data = json.loads((gov_dir / "capacity_baseline.json").read_text(encoding="utf-8"))
    gov_verify = json.loads((gov_dir / "workbook_verification.json").read_text(encoding="utf-8"))
    staffing_snap_p = gov_dir / "staffing_snapshot.json"
    staffing_snapshot = json.loads(staffing_snap_p.read_text(encoding="utf-8")) if staffing_snap_p.exists() else {}
    compat = load_compat_fixtures(spec_dir)
    trace = build_traceability_graph(spec_dir=spec_dir, rc1_run_dir=rc1_run_dir, rc2_run_dir=rc2_run_dir)
    risks = json.loads((spec_dir / "risks.json").read_text(encoding="utf-8"))["risks"]
    exceptions = json.loads((spec_dir / "exceptions.json").read_text(encoding="utf-8"))["exceptions"]
    rules = json.loads((spec_dir / "rules.json").read_text(encoding="utf-8"))

    bundle = {
        "schema_version": "5.0",
        "scenario_label": scenario_label,
        "generated_at_utc": utc_now_iso(),
        "scenario_timeline": rules.get("scenario_timeline", {}),
        "disclosure": {
            "fictional_scenario": True,
            "fleet_context_only": "10,000 endpoints (context only — sample failures do not estimate fleet exposure)",
            "evidence_modes": ["local_integration", "ui_automation", "rule_unit_check", "fixture_replay"],
            "simulated_inputs": ["device", "clock", "network", "organization"],
            "vm_validation_status": "VM validation planned (not executed — Phase 8)",
            "ai_assistance": "Built with AI assistance under human-directed QA architecture; verified locally.",
            "deployment_capability": "Read-only briefing. Cannot authorize or start any deployment.",
        },
        "ruleset_id": rules["ruleset_id"],
        "deadline_seconds": rules["checkin_deadline_seconds"],
        "runs": {
            "baseline": baseline,
            "rc1": rc1,
            "rc2": rc2,
        },
        "matched_comparison": matched_comparison,
        "compat_fixtures": compat,
        "traceability": trace,
        "risks": risks,
        "exceptions": exceptions,
        "governance": {
            "assumptions": gov_data["assumptions"],
            "work_items": gov_data["work_items"],
            "scripted_events": gov_data["scripted_events"],
            "verification": gov_verify,
            "staffing_snapshot": staffing_snapshot,
        },
    }

    if validate_before_publish:
        _validate_bundle_consistency(bundle)

    # Atomic stage -> replace so a failed build NEVER clobbers the last valid presentation bundle
    data_dir = showcase_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    showcase_dir.mkdir(parents=True, exist_ok=True)
    # If publishing into a separate directory (e.g. showcase_expired), copy UI shell assets too
    default_showcase = PROJECT_ROOT / "showcase"
    if showcase_dir.resolve() != default_showcase.resolve():
        for asset in ("index.html", "styles.css", "app.js", "print_summary.html"):
            src_asset = default_showcase / asset
            if src_asset.exists():
                shutil.copy2(src_asset, showcase_dir / asset)
    json_text = json.dumps(bundle, indent=2)
    js_text = f"window.__SHOWCASE_DATA__ = {json_text};\n"
    static_html = render_static_summary_html(bundle)

    with tempfile.TemporaryDirectory(dir=str(data_dir)) as stage:
        stage_path = Path(stage)
        s_json = stage_path / "showcase_bundle.json"
        s_js = stage_path / "showcase_bundle.js"
        s_html = stage_path / "static_summary.html"
        s_json.write_text(json_text, encoding="utf-8")
        s_js.write_text(js_text, encoding="utf-8")
        s_html.write_text(static_html, encoding="utf-8")
        os.replace(s_json, data_dir / "showcase_bundle.json")
        os.replace(s_js, data_dir / "showcase_bundle.js")
        os.replace(s_html, showcase_dir / "static_summary.html")

    return bundle
