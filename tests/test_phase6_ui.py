"""Playwright UI verification & full RC1/RC2/Expired responsive screenshot suite (Sprint 2 / F6)."""
from __future__ import annotations

import socket
import threading
import time
import unittest
from pathlib import Path

import httpx
import uvicorn
from playwright.sync_api import sync_playwright

from lab.api import create_app


ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "verification" / "screenshots"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait_ready(url: str) -> None:
    for _ in range(40):
        try:
            if httpx.get(f"{url}api/health", timeout=1.0).status_code == 200:
                return
        except Exception:
            time.sleep(0.1)


class TestPhase6UI(unittest.TestCase):
    def test_dashboard_interactions_responsive_screenshots_and_error_state(self) -> None:
        SHOTS.mkdir(parents=True, exist_ok=True)
        app = create_app(showcase_dir=ROOT / "showcase")
        port = _free_port()
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        try:
            url = f"http://127.0.0.1:{port}/"
            _wait_ready(url)

            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1366, "height": 768})
                page.goto(url, wait_until="networkidle")

                # F6: Plain English first-screen copy, NO technical jargon above the fold
                self.assertIn("NO-GO", page.locator("#hero-badge").inner_text())
                self.assertIn("Pause the upgrade.", page.locator("#hero-headline").inner_text())
                self.assertIn("lost contact with a Windows device", page.locator("#hero-reason").inner_text())
                self.assertNotIn("HTTP 407", page.locator("#hero-reason").inner_text())
                self.assertNotIn("exit code 0", page.locator("#hero-reason").inner_text())
                self.assertEqual(page.locator("#svg-miss").get_attribute("visibility"), "visible")

                # Capture ALL 4 viewports for RC1, RC2 HOLD (stage 1), and RC2 CONDITIONAL GO (stage 2) from scrollY === 0
                for w, h in [(1366, 768), (1440, 900), (768, 1024), (390, 844)]:
                    page.set_viewport_size({"width": w, "height": h})
                    for stage, slug, expected_badge in [
                        (0, "rc1", "NO-GO"),
                        (1, "rc2_hold", "HOLD"),
                        (2, "rc2_condgo", "CONDITIONAL GO"),
                    ]:
                        page.locator(f'button.stage-btn[data-stage="{stage}"]').click()
                        page.evaluate("window.scrollTo({top: 0, left: 0, behavior: 'instant'})")
                        self.assertEqual(page.evaluate("window.scrollY"), 0)
                        self.assertIn(expected_badge, page.locator("#hero-badge").inner_text())
                        overflow = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
                        self.assertFalse(overflow, f"Horizontal overflow at {w}x{h} stage={stage}")
                        page.screenshot(path=str(SHOTS / f"{slug}_{w}x{h}.png"), full_page=False)

                # Back to desktop for interactive checks
                page.set_viewport_size({"width": 1366, "height": 768})
                page.locator('button.stage-btn[data-stage="2"]').click()
                page.locator("#tab-coverage").click()
                page.locator("#flt-os").select_option("linux")
                self.assertIn("CONDITIONAL GO", page.locator("#pinned-badge").inner_text())
                page.locator("#flt-os").select_option("all")
                page.locator("#flt-cls").select_option("rule_engine_unit")
                self.assertIn("Showing 3 of 34", page.locator("#filtered-count-label").inner_text())

                # Quality leadership staffing forecast capture (separate from technical lab gate)
                page.locator("#tab-leadership").click()
                page.evaluate("window.scrollTo({top: 0, left: 0, behavior: 'instant'})")
                self.assertIn("HOLD", page.locator("#staffing-heading").inner_text())
                page.screenshot(path=str(SHOTS / "staffing_1366x768.png"), full_page=False)

                # Evidence view
                page.locator("#tab-evidence").click()
                self.assertIn("REQ-003", page.locator("#trace-chain").inner_text())
                page.screenshot(path=str(SHOTS / "evidence_1366x768.png"), full_page=False)

                # Reset & keyboard navigation
                page.locator("#tab-brief").click()
                page.locator("#btn-tour-reset").click()
                self.assertIn("NO-GO", page.locator("#hero-badge").inner_text())
                page.locator("#tab-brief").focus()
                page.keyboard.press("ArrowRight")
                self.assertEqual(page.locator("#tab-changes").get_attribute("aria-selected"), "true")

                # Print summary capture
                page.set_viewport_size({"width": 1200, "height": 900})
                page.goto(f"{url}print_summary.html", wait_until="networkidle")
                page.emulate_media(media="print")
                page.screenshot(path=str(SHOTS / "print_summary.png"), full_page=True)

                # Error / unavailable state hides stale success
                page.set_viewport_size({"width": 1366, "height": 768})
                page.route("**/api/showcase/bundle", lambda route: route.fulfill(status=503, content_type="application/json", body='{"message":"Bundle missing for test"}'))
                page.goto(url, wait_until="networkidle")
                self.assertFalse(page.locator("#error-state").is_hidden())
                self.assertTrue(page.locator("#view-brief").is_hidden())
                self.assertEqual(page.locator("#pinned-badge").inner_text(), "UNAVAILABLE")
                page.screenshot(path=str(SHOTS / "error_state_1366x768.png"), full_page=False)

                browser.close()
        finally:
            server.should_exit = True
            t.join(timeout=5.0)

    def test_expired_scenario_bundle_shows_consistent_hold(self) -> None:
        exp_dir = ROOT / "showcase_expired"
        if not exp_dir.exists():
            self.skipTest("showcase_expired not generated yet")
        SHOTS.mkdir(parents=True, exist_ok=True)
        app = create_app(showcase_dir=exp_dir)
        port = _free_port()
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        try:
            url = f"http://127.0.0.1:{port}/"
            _wait_ready(url)
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1366, "height": 768})
                page.goto(url, wait_until="networkidle")
                page.locator('button.stage-btn[data-stage="2"]').click()
                self.assertIn("HOLD", page.locator("#hero-badge").inner_text())
                self.assertNotIn("owner accepted", page.locator("#hero-reason").inner_text().lower())
                page.screenshot(path=str(SHOTS / "expired_hold_1366x768.png"), full_page=False)
                # Static summary matches HOLD without contradictory text
                page.goto(f"{url}static_summary.html", wait_until="networkidle")
                body_text = page.locator("body").inner_text()
                self.assertNotIn("CONDITIONAL GO", body_text)
                self.assertNotIn("owner accepted", body_text.lower())
                browser.close()
        finally:
            server.should_exit = True
            t.join(timeout=5.0)


if __name__ == "__main__":
    unittest.main()
