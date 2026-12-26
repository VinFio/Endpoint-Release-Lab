"""Real automated UI freshness & stale-data check for TC-032 (Sprint 2 / F3).

Launches an ephemeral loopback FastAPI server against a temporary showcase copy
with:
  1. A FRESH assessment bundle (expects #stale-banner hidden, badge rendered)
  2. A STALE assessment bundle (expects #stale-banner visible with stale text)
  3. A SUPPRESSED-INDICATOR tamper probe (verifies the test catches a missing
     stale indicator when freshness UI code is disabled)

Writes an attributable execution artifact (`ui_tc032_evidence.json`) into the
run directory. If Playwright/Chromium is unavailable, reports `blocked` with
`evidence_gap` — NEVER an unconditional PASS.
"""
from __future__ import annotations

from contextlib import ExitStack
import json
import shutil
import socket
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

import httpx
import uvicorn

from lab.clock import utc_now_iso

_SHARING_VIOLATION_DELAYS = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5)


def _retry_sharing_violation(func: Any, path: str, exc: BaseException) -> None:
    """Retry only transient Windows sharing violations (WinError 32) on cleanup."""
    if not (isinstance(exc, PermissionError) and getattr(exc, "winerror", None) == 32):
        raise exc
    last_exc: PermissionError = exc
    for delay in _SHARING_VIOLATION_DELAYS:
        time.sleep(delay)
        try:
            func(path)
            return
        except FileNotFoundError:
            return
        except PermissionError as retry_exc:
            if getattr(retry_exc, "winerror", None) != 32:
                raise
            last_exc = retry_exc
    raise last_exc


def _cleanup_temp_dir(path: Path) -> None:
    if not path.exists():
        return
    try:
        shutil.rmtree(path, onexc=_retry_sharing_violation)
    except FileNotFoundError:
        return


def _stop_server(server: uvicorn.Server | None, thread: threading.Thread | None) -> None:
    if server is None or thread is None:
        return
    if thread.is_alive():
        server.should_exit = True
        thread.join(timeout=5.0)
    if thread.is_alive():
        server.force_exit = True
        thread.join(timeout=5.0)
    if thread.is_alive():
        raise RuntimeError("TC-032 loopback uvicorn server thread did not terminate before cleanup.")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _minimal_bundle(*, build: str, currency: str, review_time: str, recommendation: str) -> dict[str, Any]:
    run_id = f"run-tc032-probe-{currency}"
    metrics = {
        "scope_label": "business_acceptance_and_ui_only",
        "planned": 1, "passed": 1, "failed": 0, "blocked": 0, "not_run": 0,
        "completion": {"numerator": 1, "denominator": 1, "pct": 100.0, "display": "1/1 (100.0%)"},
        "pass_rate": {"numerator": 1, "denominator": 1, "pct": 100.0, "display": "1/1 (100.0%)"},
        "p0_coverage": {"numerator": 1, "denominator": 1, "pct": 100.0, "display": "1/1 (100.0%)"},
        "total_defined_cases": 1,
        "by_classification": {},
        "all_suite": None,
    }
    base_assessment = {
        "ruleset_id": "GATE-RULES-v1.5",
        "snapshot_label": "TC-032 probe",
        "build": build,
        "run_id": run_id,
        "run_created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": utc_now_iso(),
        "review_time_utc": review_time,
        "temporal_mode": "deterministic_scenario",
        "evidence_currency": currency,
        "recommendation": recommendation,
        "headline": "Probe headline",
        "plain_summary": f"Synthetic TC-032 probe bundle ({currency}).",
        "next_owner": "QA Lead",
        "next_action": "Verify freshness banner behavior.",
        "metrics": metrics,
        "unique_defects_by_severity": {"Critical": 0, "High": 0, "Medium": 0, "Low": 0},
        "confirmed_failing_profiles": [],
        "blockers": [],
        "evidence_gaps": ["Evidence is stale"] if currency == "stale" else [],
        "pending_exceptions": [],
        "accepted_exceptions": [],
        "reason_codes": ["STALE_EVIDENCE"] if currency == "stale" else [],
        "all_reasons": [],
        "pilot_eligible": currency == "fresh",
        "general_rollout_approved": False,
        "vm_validation_status": "planned_not_executed",
    }
    run_obj = {
        "run_id": run_id,
        "manifest": {"run_id": run_id, "build": build, "created_at_utc": "2026-12-24T09:30:00Z"},
        "matrix_validation": {"valid": True},
        "results": [{"case_id": "TC-003", "env_id": "ENV-02", "status": "passed", "first_checkin_seconds": 53.0, "core_matrix": True, "execution_key": f"ENV-02:upgrade:{build}", "os_family": "windows", "os_label": "Windows 11", "network_mode": "proxy", "network_label": "Proxy", "operation": "upgrade", "priority": "P0", "requirement_id": "REQ-003", "risk_id": "RSK-002", "evidence_mode": "local_integration", "simulated_inputs": ["device", "clock"], "expected": "ok", "actual": "ok", "title": "probe"}],
        "defects": [],
        "rcas": [],
        "assessment": base_assessment,
        "assessment_before_review": base_assessment,
        "assessment_after_review": base_assessment,
        "events_preview": [],
        "total_event_count": 0,
    }
    return {
        "schema_version": "5.0",
        "generated_at_utc": utc_now_iso(),
        "ruleset_id": "GATE-RULES-v1.5",
        "deadline_seconds": 120,
        "disclosure": {"fictional_scenario": True},
        "runs": {"baseline": run_obj, "rc1": run_obj, "rc2": run_obj},
        "matched_comparison": [],
        "compat_fixtures": [],
        "traceability": {"chain": [{"step": "requirement", "id": "REQ-003", "label": "probe", "detail": "probe"}], "forward": {}, "reverse": {}},
        "exceptions": [],
        "governance": {"assumptions": {"headcount": 19, "baseline_capacity_hours": 570, "planned_effort_hours": 452, "baseline_headroom_hours": 118}, "work_items": [], "scripted_events": [], "verification": {"one_day_tech_absence_capacity_hours": 564}},
    }


def _evaluate_freshness_in_page(page: Any, url: str, bundle_payload: dict[str, Any]) -> dict[str, Any]:
    page.unroute("**/api/showcase/bundle")
    page.route(
        "**/api/showcase/bundle",
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(bundle_payload),
        ),
    )
    page.goto(url, wait_until="networkidle")
    stale_banner = page.locator("#stale-banner")
    banner_hidden = stale_banner.is_hidden()
    banner_text = stale_banner.inner_text() if not banner_hidden else ""
    badge_text = page.locator("#hero-badge").inner_text()
    review_date_text = page.locator("#hero-date").inner_text()
    return {
        "stale_banner_visible": not banner_hidden,
        "stale_banner_text": banner_text.strip(),
        "hero_badge_text": badge_text.strip(),
        "hero_date_text": review_date_text.strip(),
    }


def execute_tc032_console_freshness_check(
    *,
    showcase_dir: Path,
    run_dir: Path | None,
    build: str,
    simulate_unavailable_browser: bool = False,
    suppress_freshness_indicator: bool = False,
) -> dict[str, Any]:
    """Execute genuine Playwright console freshness verification for TC-032."""
    executed_at = utc_now_iso()
    if simulate_unavailable_browser:
        evidence = {
            "case_id": "TC-032",
            "executed_at_utc": executed_at,
            "browser_available": False,
            "reason": "Playwright/Chromium dependency unavailable (simulated).",
            "assertions": {},
        }
        if run_dir:
            (run_dir / "ui_tc032_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        return {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": "Browser UI check unavailable; TC-032 cannot be marked passed without real console observation.",
            "evidence_artifact": "ui_tc032_evidence.json" if run_dir else None,
            "evidence": evidence,
        }

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        evidence = {
            "case_id": "TC-032",
            "executed_at_utc": executed_at,
            "browser_available": False,
            "error": str(exc),
        }
        if run_dir:
            (run_dir / "ui_tc032_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        return {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": f"Playwright unavailable ({exc}); TC-032 blocked.",
            "evidence_artifact": "ui_tc032_evidence.json" if run_dir else None,
            "evidence": evidence,
        }

    from lab.api import create_app

    tmp_root = Path(tempfile.mkdtemp(prefix="tc032_"))
    server: uvicorn.Server | None = None
    thread: threading.Thread | None = None
    try:
        tmp_showcase = tmp_root / "showcase"
        shutil.copytree(showcase_dir, tmp_showcase, ignore=shutil.ignore_patterns("__pycache__"))

        if suppress_freshness_indicator:
            app_js_path = tmp_showcase / "app.js"
            js = app_js_path.read_text(encoding="utf-8")
            # Deliberately suppress the freshness indicator to verify TC-032 catches it!
            js = js.replace('staleEl.classList.remove("hidden");', '/* SUPPRESSED_FOR_NEGATIVE_TEST */ staleEl.classList.add("hidden");')
            app_js_path.write_text(js, encoding="utf-8")

        app = create_app(db_path=tmp_root / "tc032.sqlite", runs_dir=tmp_root / "runs", showcase_dir=tmp_showcase)
        port = _free_port()
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()

        try:
            url = f"http://127.0.0.1:{port}/"
            with httpx.Client(timeout=1.0) as client:
                for _ in range(40):
                    try:
                        if client.get(f"{url}api/health").status_code == 200:
                            break
                    except Exception:
                        time.sleep(0.05)

            fresh_bundle = _minimal_bundle(
                build=build, currency="fresh", review_time="2026-12-24T12:00:00Z", recommendation="GO"
            )
            stale_bundle = _minimal_bundle(
                build=build, currency="stale", review_time="2026-12-27T12:00:00Z", recommendation="HOLD"
            )

            with sync_playwright() as p, ExitStack() as stack:
                browser = p.chromium.launch()
                stack.callback(browser.close)
                browser_ver = browser.version
                context = browser.new_context(viewport={"width": 1366, "height": 768})
                stack.callback(context.close)
                page = context.new_page()
                stack.callback(page.close)
                fresh_obs = _evaluate_freshness_in_page(page, url, fresh_bundle)
                stale_obs = _evaluate_freshness_in_page(page, url, stale_bundle)
        except Exception as exc:
            evidence = {
                "case_id": "TC-032",
                "executed_at_utc": executed_at,
                "browser_available": False,
                "error": str(exc),
            }
            if run_dir:
                (run_dir / "ui_tc032_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
            return {
                "status": "blocked",
                "classification": "evidence_gap",
                "reason": f"Chromium execution failed ({exc}); TC-032 blocked.",
                "evidence_artifact": "ui_tc032_evidence.json" if run_dir else None,
                "evidence": evidence,
            }
    finally:
        _stop_server(server, thread)
        _cleanup_temp_dir(tmp_root)

    fresh_ok = (not fresh_obs["stale_banner_visible"]) and fresh_obs["hero_badge_text"] == "GO"
    stale_ok = (
        stale_obs["stale_banner_visible"]
        and "stale" in stale_obs["stale_banner_text"].lower()
        and stale_obs["hero_badge_text"] == "HOLD"
        and "2026-12-27T12:00:00Z" in stale_obs["stale_banner_text"]
    )
    all_ok = fresh_ok and stale_ok
    evidence = {
        "case_id": "TC-032",
        "run_id": run_dir.name if run_dir else None,
        "build": build,
        "executed_at_utc": executed_at,
        "browser_available": True,
        "browser_version": browser_ver,
        "suppressed_indicator_mutation": suppress_freshness_indicator,
        "fresh_probe": {**fresh_obs, "passed": fresh_ok},
        "stale_probe": {**stale_obs, "passed": stale_ok},
        "passed": all_ok,
    }
    if run_dir:
        (run_dir / "ui_tc032_evidence.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")

    return {
        "status": "passed" if all_ok else "failed",
        "classification": "ui_verified" if all_ok else "ui_freshness_defect",
        "reason": (
            "Fresh bundle hid stale banner and showed GO; stale bundle displayed visible stale warning banner with review timestamp and HOLD."
            if all_ok
            else f"Console freshness check failed (fresh_ok={fresh_ok}, stale_ok={stale_ok}, stale_banner_visible={stale_obs['stale_banner_visible']})."
        ),
        "evidence_artifact": "ui_tc032_evidence.json" if run_dir else None,
        "evidence": evidence,
    }
