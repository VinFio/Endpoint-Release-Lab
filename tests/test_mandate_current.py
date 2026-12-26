"""Sprint 3C. Offline technical acceptance only. A6.5 requires a separate human review."""
import json
import re
import unittest
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOWS = {"showcase": "CONDITIONAL GO", "showcase_expired": "HOLD"}
SIZES = ((1366, 768), (1440, 900), (768, 1024), (390, 844))
TABS = ("brief", "changes", "coverage", "leadership", "evidence")


def contrast(rgb, background):
    def luminance(values):
        def linear(channel):
            c = channel / 255
            return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
        return sum(w * linear(c) for w, c in zip((.2126, .7152, .0722), values))

    low, high = sorted(map(luminance, (rgb, background)))
    return (high + .05) / (low + .05)


# Resolve solid backgrounds through transparent ancestors for these specific UI samples.
COLORS = """(el, focus) => {
    const rgb = s => s.match(/[.\\d]+/g).map(Number);
    const style = getComputedStyle(el);
    const fg = rgb(focus ? style.outlineColor : style.color);
    let bg = [255, 255, 255];
    const layers = [];
    for (let n = focus ? el.parentElement : el; n; n = n.parentElement)
        layers.push(rgb(getComputedStyle(n).backgroundColor));
    function paint(base, [r,g,b,a=1]) {
        return [r,g,b].map((v,i) => a*v + (1-a)*base[i]);
    }
    for (const layer of layers.reverse()) bg = paint(bg, layer);
    return [paint(bg,fg), bg, style.outlineStyle, parseFloat(style.outlineWidth)];
}"""


class OfflineAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        cls.browser = engine.chromium.launch(headless=True, timeout=5000)
        cls.addClassCleanup(cls.browser.close)

    @contextmanager
    def page(self, folder, file="index.html", scripts=True):
        page = self.browser.new_page(offline=True, java_script_enabled=scripts, reduced_motion="reduce",
                                     viewport={"width": 1366, "height": 768})
        page.set_default_timeout(2000)
        issues = []
        page.on("pageerror", lambda err: issues.append(str(err)))
        page.on("request", lambda req: issues.append(req.url) if req.url.startswith(("http:", "https:")) else None)
        try:
            page.goto((ROOT / folder / file).as_uri())
            yield page
            self.assertFalse(issues, issues)
        finally:
            page.close()

    def check_ratio(self, item, focus=False):
        self.assertTrue(item.is_visible(), str(item))
        fg, bg, style, width = item.evaluate(COLORS, focus)
        if focus:
            self.assertNotEqual(style, "none")
            self.assertGreater(width, 0)
        value = contrast(fg, bg)
        self.assertGreaterEqual(value, 3 if focus else 4.5, f"{item} contrast {value:.2f}")
        return value

    def test_skip_link_is_visible_and_bypasses_navigation(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.page(folder) as page:
                page.keyboard.press("Tab")
                skip = page.locator('a[href="#main-content"]:focus')
                self.assertEqual(skip.count(), 1, "First Tab should reach Skip to main content")
                box = skip.bounding_box()
                self.assertIsNotNone(box)
                self.assertGreater(box["width"], 8, "Focused skip link is still visually clipped")
                self.assertGreater(box["height"], 8)
                self.assertTrue(skip.evaluate("""el => {
                    const r = el.getBoundingClientRect();
                    return el.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
                }"""), "Skip link is covered or outside the viewport")
                page.keyboard.press("Enter")
                if not page.locator("main:focus, main :focus").count():
                    page.keyboard.press("Tab")
                self.assertEqual(page.locator("main:focus, main :focus").count(), 1)

    def test_keyboard_tabs_and_focus_contrast(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.page(folder) as page:
                page.keyboard.press("Tab")
                page.keyboard.press("Tab")
                ratios = []
                for width, height in SIZES:
                    page.set_viewport_size({"width": width, "height": height})
                    for key in TABS:
                        tab = page.locator(f"#tab-{key}:focus")
                        self.assertEqual(tab.count(), 1, key)
                        self.assertEqual(tab.get_attribute("aria-selected"), "true")
                        self.assertTrue(tab.inner_text().strip())
                        self.assertEqual(tab.get_attribute("aria-controls"), f"view-{key}")
                        panel = page.locator(f"#view-{key}")
                        self.assertTrue(panel.is_visible())
                        self.assertEqual(panel.get_attribute("aria-labelledby"), f"tab-{key}")
                        self.assertEqual(page.locator('[role="tabpanel"]:visible').count(), 1)
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)
                        for role in ("button", "combobox", "tab"):
                            unnamed = page.get_by_role(role, name="", exact=True)
                            self.assertEqual(unnamed.count(), 0, f"{key} contains unnamed {role} controls")
                        ratios.append(self.check_ratio(tab, focus=True))
                        page.keyboard.press("ArrowRight")
                    self.assertTrue(page.locator("#tab-brief:focus").count())
                print(f"{folder} minimum tab focus contrast {min(ratios):.2f}:1")

    def test_escape_from_cross_tab_tour_restores_visible_focus(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.page(folder) as page:
                page.press('[data-tour="10"]', "Enter")
                page.press("#tour-route-10 li:first-child button", "Enter")
                self.assertTrue(page.is_visible("#risk-coverage"))
                page.keyboard.press("Escape")
                self.assertFalse(page.is_visible("#tour-crumb"))
                self.assertTrue(page.evaluate("""() => {
                    const el = document.activeElement, r = el.getBoundingClientRect();
                    return el !== document.body && el.matches(':focus-visible') && r.width > 0 &&
                        r.height > 0 && r.bottom > 0 && r.top < innerHeight;
                }"""), "Keyboard focus lost on cross-tab tour exit")

    def test_offline_decisions_four_viewports(self):
        for folder, after in SHOWS.items():
            with self.page(folder) as page:
                for width, height in SIZES:
                    page.set_viewport_size({"width": width, "height": height})
                    for stage, expected in enumerate(("NO-GO", "HOLD", after)):
                        with self.subTest(folder=folder, size=(width, height), stage=stage):
                            page.press(f'.stage-btn[data-stage="{stage}"]', "Enter")
                            for name in ("#pinned-badge", "#track-qa-badge", "#hero-badge"):
                                self.assertEqual(page.inner_text(name), expected)
                            self.assertEqual(page.inner_text("#track-pilot-badge"), "NOT STARTED")
                            self.assertEqual(page.inner_text("#track-staffing-badge"), "HOLD")
                            chart = page.get_by_role("img", name="First valid check-in after upgrade")
                            self.assertTrue(chart.is_visible())
                            self.assertIn("svg-desc", (chart.get_attribute("aria-labelledby") or "").split())
                            self.assertIn("53" if stage else "120", page.text_content("#svg-desc"))
                            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)
                            clipped = page.locator("#client-brief [data-brief], #client-brief [data-track]").evaluate_all(
                                """items => items.filter(el => {
                                    const r = el.getBoundingClientRect();
                                    return !r.width || !r.height || r.left < -1 || r.right > innerWidth+1 ||
                                        el.scrollWidth > el.clientWidth+1 || el.scrollHeight > el.clientHeight+1;
                                }).map(el => el.dataset.brief || el.dataset.track)""")
                            self.assertFalse(clipped, clipped)

    def test_critical_small_text_contrast(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.page(folder) as page:
                ratios = []
                for stage in range(3):
                    page.press(f'.stage-btn[data-stage="{stage}"]', "Enter")
                    for name in ("#pinned-badge", "#track-qa-badge", "#track-pilot-badge",
                                 "#track-staffing-badge", "#brief-impact-text", "#brief-next-text",
                                 "#hero-reason", "#hero-action", ".stage-btn[aria-pressed=true]"):
                        ratios.append(self.check_ratio(page.locator(name)))
                print(f"{folder} minimum sampled text contrast {min(ratios):.2f}:1")

    def test_without_javascript_static_summary(self):
        for folder, after in SHOWS.items():
            with self.subTest(folder=folder), self.page(folder, scripts=False) as page:
                with self.subTest(state="no script"):
                    self.assertFalse(page.is_visible("#loading-state"), "Permanent loading message with JS off")
                link = page.locator('a[href="static_summary.html"]:visible').first
                self.assertTrue(link.is_visible())
                self.assertTrue(link.inner_text().strip())
                link.press("Enter")
                self.assertEqual(page.url, (ROOT / folder / "static_summary.html").as_uri())
                self.assertIn(after, page.inner_text("#static-rc2-after-card"))
                self.assertIn("HOLD", page.inner_text("#static-staffing-card"))
                self.assertIn("53 s", page.inner_text("#static-delta"))
                for width, height in SIZES:
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)

    def test_a4_print_decision_and_action(self):
        for folder, after in SHOWS.items():
            with self.subTest(folder=folder), self.page(folder, "print_summary.html") as page:
                page.emulate_media(media="print")
                data = json.loads((ROOT / folder / "data/showcase_bundle.json").read_text(encoding="utf-8"))
                action = data["runs"]["rc2"]["assessment_after_review"]["next_action"]
                self.assertEqual(page.inner_text("#print-rc2-after-badge"), after)
                self.assertTrue(page.is_visible("#print-next"))
                self.assertIn(action, " ".join(page.inner_text("#print-next").split()))
                pdf = page.pdf(format="A4", prefer_css_page_size=True, print_background=True)
                self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", pdf)), 1)
                size = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)", pdf)
                self.assertIsNotNone(size)
                for actual, expected in zip(size.groups(), (595, 842)):
                    self.assertAlmostEqual(float(actual), expected, delta=3)


class ReviewRecords(unittest.TestCase):
    def document(self, path):
        return (ROOT / path).read_text(encoding="utf-8-sig")

    def test_technical_review_evidence(self):
        report = self.document("verification/ui_review.md")
        self.assertIn("Sprint 3C", report, "Record fresh 3C evidence separately from earlier reviews")
        section = report.split("Sprint 3C", 1)[1].lower()
        for w, h in SIZES:
            self.assertRegex(section, rf"{w}\s*[x×]\s*{h}")
        for label in ("standard", "expired", "keyboard", "contrast", "offline", "a4"):
            self.assertIn(label, section)
        self.assertRegex(section, r"\d+(?:\.\d+)?\s*:\s*1", "Record measured contrast ratios")
        register = self.document("verification/acceptance.md")
        self.assertIn("Sprint 3C", register)
        self.assertIn("ui_review.md", register)
        script = self.document("scripts/demo_scripts.md").lower()
        for term in ("expired", "static_summary.html", "print_summary.html"):
            self.assertIn(term, script)

    def test_independent_human_review_stays_pending(self):
        register = self.document("verification/acceptance.md")
        self.assertRegex(register, r"(?m)^\|\s*A6\.5\s*\|\s*PENDING REVIEW\s*\|")
        self.assertRegex(register, r"(?m)^\|\s*A8\.2\s*\|.*DEFERRED — NOT EXECUTED")
        record = self.document("verification/comprehension_review.md")
        self.assertIn("Sprint 3C", record, "Add the blank independent walkthrough worksheet")
        current = record.split("Sprint 3C", 1)[1]
        self.assertIn("PENDING REVIEW", record)
        for label in ("feedback", "change", "response"):
            self.assertIn(label, current.lower(), "Missing field in the new worksheet")
        for word in ("independent", "rc1", "rc2"):
            self.assertIn(word, record.lower())
        self.assertRegex(current.lower(), r"elapsed|duration|timing|time taken")
        self.assertGreaterEqual(record.count("?"), 4)
