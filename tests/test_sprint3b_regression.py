"""Sprint 3B acceptance checks. Use both committed bundles offline, without Excel or a server."""
import json
import re
import shutil
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOWS = ("showcase", "showcase_expired")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


class ClientBrief(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        cls.browser = engine.chromium.launch(headless=True, timeout=5000)
        cls.addClassCleanup(cls.browser.close)
        cls.pages = {}
        for folder in SHOWS:
            for file in ("index", "static_summary", "print_summary"):
                page = cls.browser.new_page(offline=True, java_script_enabled=file != "static_summary",
                                            viewport={"width": 1366, "height": 768})
                page.set_default_timeout(2000)
                if file == "print_summary":
                    page.emulate_media(media="print")
                page.goto((ROOT / folder / (file + ".html")).as_uri(), timeout=3000)
                cls.pages[folder, file] = page

    def visible(self, parent, selector):
        item = parent.locator(selector)
        self.assertEqual(item.count(), 1, f"Expected one {selector}")
        self.assertTrue(item.is_visible(), f"Hidden {selector}")
        self.assertTrue(item.inner_text().strip(), f"Empty {selector}")
        return item

    def test_opening_and_separate_decisions(self):
        for folder in SHOWS:
            with self.subTest(folder=folder):
                # A reload restores the scroll offset left by the preceding guided route.
                page = self.browser.new_page(offline=True, viewport={"width": 1366, "height": 768})
                self.addCleanup(page.close)
                page.set_default_timeout(2000)
                page.goto((ROOT / folder / "index.html").as_uri(), timeout=3000)
                summary = self.visible(page, "#client-brief")
                for key in ("decision", "impact", "delta", "next"):
                    field = self.visible(summary, f'[data-brief="{key}"]')
                    box = field.bounding_box()
                    self.assertGreaterEqual(box["y"], 0, key)
                    self.assertLessEqual(box["y"] + box["height"], 768, key)
                self.assertIn("NO-GO", summary.locator('[data-brief="decision"]').inner_text())
                delta = summary.locator('[data-brief="delta"]').inner_text().upper()
                for fact in ("RC1", "RC2", "53"):
                    self.assertIn(fact, delta)
                for key, pattern in (("qa", "NO-GO"), ("pilot", r"100\b"), ("staffing", "HOLD")):
                    region = self.visible(summary, f'[data-track="{key}"]')
                    self.assertRegex(region.inner_text(), pattern)
                    if key == "pilot":
                        self.assertRegex(region.inner_text(), r"\b60\b")
                    self.assertEqual(region.locator("[data-track]").count(), 0, "Use separate panels")
                for stage, expected in ((1, "HOLD"), (2, "HOLD" if folder.endswith("expired") else "CONDITIONAL GO")):
                    page.locator(f'button.stage-btn[data-stage="{stage}"]').press("Enter")
                    self.assertEqual(self.visible(page, "#hero-badge").inner_text().strip(), expected)
                    self.assertIn(expected, summary.locator('[data-track="qa"]').inner_text())
                    self.assertIn("HOLD", summary.locator('[data-track="staffing"]').inner_text())

    def test_guided_routes(self):
        for folder in SHOWS:
            page = self.pages[folder, "index"]
            targets = set()
            for minutes in (2, 10, 20):
                with self.subTest(folder=folder, minutes=minutes):
                    page.reload()
                    start = self.visible(page, f'[data-tour="{minutes}"]')
                    self.assertRegex(start.inner_text(), rf"\b{minutes}\s*min")
                    target = start.get_attribute("aria-controls")
                    self.assertTrue(target and target not in targets)
                    targets.add(target)
                    start.focus()
                    start.press("Enter")
                    route = self.visible(page, f'[id="{target}"]')
                    self.assertGreaterEqual(route.locator("li:visible").count(), 2)
                    self.assertGreaterEqual(route.locator("a[href]:visible,button:visible").count(), 1)

    def test_risk_coverage(self):
        risks = read(ROOT / "spec/risks.json")["risks"]
        cases = read(ROOT / "spec/cases.json")["cases"]
        for folder in SHOWS:
            with self.subTest(folder=folder):
                page = self.pages[folder, "index"]
                page.reload()
                self.visible(page, "#tab-coverage").press("Enter")
                table = self.visible(page, "#risk-coverage")
                for risk in risks:
                    rid = risk["id"]
                    row = self.visible(table, f'tr[data-risk="{rid}"]')
                    self.assertIn(rid, row.inner_text())
                    mapped = [c["id"] for c in cases if c["risk_id"] == rid]
                    labels = row.inner_text()
                    self.assertTrue(any(cid in labels for cid in mapped), rid)
                    self.assertRegex(row.inner_text().lower(), r"\b(pass(ed)?|fail(ed)?|covered|gap|executed)\b")

    def test_defect_rca_and_exception_details(self):
        for folder in SHOWS:
            with self.subTest(folder=folder):
                page = self.pages[folder, "index"]
                page.reload()
                self.visible(page, "#tab-evidence").press("Enter")
                runs = read(ROOT / folder / "data/showcase_bundle.json")["runs"]
                for key in ("defects", "rcas"):
                    panel = self.visible(page, f"#{key}-detail")
                    for record in runs["rc1"][key]:
                        self.assertIn(record["id"], panel.inner_text())
                exc = self.visible(page, "#exception-detail").inner_text()
                self.assertIn("EXC-BUG004-RC2", exc)
                self.assertRegex(exc.lower(), "expired" if folder.endswith("expired") else "accepted|active")

    def test_staffing_what_if_preserves_qa(self):
        for folder in SHOWS:
            with self.subTest(folder=folder):
                page = self.pages[folder, "index"]
                page.reload()
                self.visible(page, "#tab-leadership").press("Enter")
                control = self.visible(page, "select#absence-days")
                before = self.visible(page, "#pinned-badge").inner_text()
                for days, capacity, gap in ((0, 570, 64), (2, 558, 76), (1, 564, 70)):
                    control.select_option(str(days))
                    output = self.visible(page, "#staffing-preview").inner_text()
                    for value in (capacity, gap):
                        self.assertRegex(output, rf"\b{value}\b")
                    self.assertIn("HOLD", output)
                    self.assertEqual(page.locator("#pinned-badge").inner_text(), before)

    def test_static_brief_without_scripts(self):
        for folder in SHOWS:
            with self.subTest(folder=folder):
                page = self.pages[folder, "static_summary"]
                after = "HOLD" if folder.endswith("expired") else "CONDITIONAL GO"
                self.assertIn(after, self.visible(page, "#static-rc2-after-card").inner_text())
                self.assertIn("HOLD", self.visible(page, "#static-staffing-card").inner_text())
                delta = self.visible(page, "#static-delta").inner_text()
                for label in ("RC1", "RC2", "53"):
                    self.assertIn(label, delta.upper())
                self.assertLessEqual(page.locator("body").evaluate("el => el.scrollWidth"), 1366)

    def test_one_a4_page_with_next_action(self):
        for folder in SHOWS:
            with self.subTest(folder=folder):
                page = self.pages[folder, "print_summary"]
                rc2 = read(ROOT / folder / "data/showcase_bundle.json")["runs"]["rc2"]["assessment_after_review"]
                self.assertEqual(self.visible(page, "#print-rc2-after-badge").inner_text().strip(), rc2["recommendation"])
                self.assertIn("HOLD", self.visible(page, "#print-staffing").inner_text())
                pdf = page.pdf(format="A4", prefer_css_page_size=True, print_background=True)
                self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", pdf)), 1)
                size = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)", pdf)
                self.assertIsNotNone(size, "Missing PDF page dimensions")
                for actual, expected in zip(size.groups(), (595, 842)):
                    self.assertAlmostEqual(float(actual), expected, delta=3)
                action = self.visible(page, "#print-next").inner_text().lower()
                self.assertIn(rc2["next_action"].lower(), " ".join(action.split()))


class Sprint3BMicroFix(unittest.TestCase):
    """Retest only the three findings, using real local views and synthetic evidence."""

    @classmethod
    def setUpClass(cls):
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        cls.browser = engine.chromium.launch(headless=True, timeout=5000)
        cls.addClassCleanup(cls.browser.close)

    @contextmanager
    def open_brief(self, folder, root=ROOT):
        page = self.browser.new_page(offline=True, reduced_motion="reduce",
                                     viewport={"width": 1366, "height": 768})
        try:
            page.set_default_timeout(2000)
            page.goto((root / folder / "index.html").as_uri())
            self.assertEqual(page.inner_text("#pinned-badge"), "NO-GO")
            yield page
        finally:
            page.close()

    def check_coverage(self, page, runs, build):
        self.assertEqual(page.input_value("#flt-build"), build)
        self.assertEqual(page.inner_text("#risk-build-label"), f"2.1.0-{build}")
        record = next(r for r in runs[build]["results"] if r["case_id"] == "TC-003")
        chip = page.locator('#risk-coverage button[title^="TC-003:"]')
        self.assertIn(record["status"], chip.get_attribute("title"))
        row = page.locator("#coverage-tbody tr").filter(has_text="TC-003")
        self.assertIn(record["execution_key"], row.inner_text())
        self.assertIn(record["status"].upper(), row.inner_text())
        return chip, record

    def check_drawer(self, page, record):
        detail = page.inner_text("#cell-drawer")
        self.assertIn(record["execution_key"], detail)
        self.assertIn(record["actual"], detail)
        wrong = "proxy HTTP 407" if record["status"] == "passed" else "53.0 s"
        self.assertNotIn(wrong, detail)

    def test_s3b_001_open_case_follows_build(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.open_brief(folder) as page:
                runs = read(ROOT / folder / "data/showcase_bundle.json")["runs"]
                page.press("#tab-coverage", "Enter")
                for build in ("rc1", "rc2", "rc1"):
                    page.select_option("#flt-build", build)
                    chip, record = self.check_coverage(page, runs, build)
                    # Closing the drawer is as valid as updating it on a build change.
                    if page.is_visible("#cell-drawer"):
                        with self.subTest(transition_to=build):
                            self.check_drawer(page, record)
                    chip.press("Enter")
                    self.assertTrue(page.is_visible("#cell-drawer"))
                    self.check_drawer(page, record)

    def test_s3b_001_inspect_identity_then_return(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.open_brief(folder) as page:
                runs = read(ROOT / folder / "data/showcase_bundle.json")["runs"]
                page.press("#tab-coverage", "Enter")
                page.select_option("#flt-build", "rc2")
                page.press('#risk-coverage button[title^="TC-003:"]', "Enter")
                page.press("#tab-changes", "Enter")
                page.locator("#comparison-tbody tr").filter(has_text="TC-021").locator("button").press("Enter")
                with self.subTest(target="TC-021"):
                    # A focused defect card or an active case detail is sufficient.
                    targets = page.locator(
                        "#cell-drawer:visible, #trace-detail:visible, "
                        "#defects-list .evidence-entry:focus-within, [aria-current=true]:visible, "
                        "[role=tabpanel] :focus:visible"
                    ).all_inner_texts()
                    self.assertTrue(any("TC-021" in t and "TC-003" not in t for t in targets),
                                    "Inspect must point to the TC-021 identity evidence")
                page.press("#tab-coverage", "Enter")
                build = page.input_value("#flt-build")
                self.assertIn(build, ("rc1", "rc2"))
                self.check_coverage(page, runs, build)
                if page.is_visible("#cell-drawer"):
                    self.assertIn("TC-021", page.inner_text("#cell-drawer"))
                    self.assertIn(f"2.1.0-{build}", page.inner_text("#cell-drawer"))

    def test_s3b_002_refresh_preview_and_official_tour(self):
        from lab.refresh_staffing import refresh_staffing_from_workbook

        fixtures = ROOT / "tests/fixtures/excel_scenarios"
        # Only the inputs consumed by the refresh and the interactive page are staged.
        with tempfile.TemporaryDirectory(dir=ROOT, prefix=".s3b-") as tmp:
            root = Path(tmp)
            (root / "governance").mkdir()
            shutil.copyfile(ROOT / "governance/workbook_verification.json",
                            root / "governance/workbook_verification.json")
            for folder in SHOWS:
                (root / folder / "data").mkdir(parents=True)
                for asset in ("index.html", "styles.css", "app.js", "data/showcase_bundle.json"):
                    shutil.copyfile(ROOT / folder / asset, root / folder / asset)
            for fixture, days, gap in (("twoabs", 2, 76), ("default", 1, 70)):
                result = refresh_staffing_from_workbook(fixtures / f"{fixture}.xlsx", root=root)
                self.assertEqual(result["files_replaced"], 7)
                for folder in SHOWS:
                    with self.subTest(folder=folder, fixture=fixture), self.open_brief(folder, root) as page:
                        page.press("#tab-leadership", "Enter")
                        official = page.inner_text("#staffing-summary")
                        self.assertIn(f"{gap} h", official)
                        self.assertIn("UNCONFIRMED" if days == 2 else "Day 8", official)
                        self.assertEqual(page.input_value("#absence-days"), str(days))
                        for n, cap, shortfall in ((1, 564, 70), (0, 570, 64), (2, 558, 76)):
                            with self.subTest(preview=n):
                                page.select_option("#absence-days", str(n))
                                preview = page.inner_text("#staffing-preview")
                                self.assertIn(f"{cap} h", preview)
                                self.assertIn(f"{shortfall} h", preview)
                                self.assertIn("HOLD", preview)
                                self.assertEqual(page.inner_text("#staffing-summary"), official)
                                self.assertEqual(page.inner_text("#pinned-badge"), "NO-GO")
                                if n == 2:
                                    self.assertIn("UNCONFIRMED", preview)
                                else:
                                    self.assertIn("Day 8", preview)
                                    self.assertNotIn("UNCONFIRMED", preview)
                        # Leave a different preview selected before reading the official tour.
                        page.select_option("#absence-days", "1" if days == 2 else "2")
                        page.press("#tab-brief", "Enter")
                        page.press('[data-tour="10"]', "Enter")
                        step = page.inner_text("#tour-route-10 li:nth-child(3)")
                        # Exclude the generic list of choices from the official day count.
                        step = re.sub(r"0\s*/\s*1\s*/\s*2", "", step)
                        self.assertRegex(step, rf"(?i)(?<![/\d]){days}[- ](?:absent |technical |person-)*days?\b")
                        self.assertRegex(step, rf"\b{gap}\s*h\b")
                        self.assertNotIn("70 h" if days == 2 else "76 h", step)

    def test_s3b_003_qa_next_reaches_static_summary(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.open_brief(folder) as page:
                page.press('[data-tour="10"]', "Enter")
                page.press("#tour-route-10 li:first-child button", "Enter")
                self.assertTrue(page.is_visible("#risk-coverage"))
                for action, target in (("next", "#exception-detail"), ("back", "#risk-coverage"),
                                       ("next", "#exception-detail"), ("next", "#staffing-preview")):
                    page.press(f"#btn-crumb-{action}", "Enter")
                    self.assertTrue(page.is_visible(target), target)
                page.press("#btn-crumb-next", "Enter")
                target = (ROOT / folder / "static_summary.html").as_uri()
                expect(page, "Step 4 must reach this scenario's static summary").to_have_url(
                    re.compile("^" + re.escape(target) + r"(?:#.*)?$"), timeout=850
                )
                self.assertTrue(page.is_visible("#static-delta"))
                expected = "HOLD" if folder.endswith("expired") else "CONDITIONAL GO"
                self.assertIn(expected, page.inner_text("#static-rc2-after-card"))

    def test_s3b_003_executive_rc2_reveals_action_and_focus(self):
        for folder in SHOWS:
            with self.subTest(folder=folder), self.open_brief(folder) as page:
                trigger = page.locator('[data-tour="2"]')
                trigger.press("Enter")
                action = page.locator("#tour-route-2 li:nth-child(2) button")
                action.scroll_into_view_if_needed()
                action.press("Enter")
                expected = read(ROOT / folder / "data/showcase_bundle.json")["runs"]["rc2"]["assessment_after_review"]
                self.assertIn(expected["recommendation"], page.inner_text("#brief-decision-text"))
                self.assertIn(expected["next_action"], page.inner_text("#brief-next-text"))
                with self.subTest(destination="decision and action"):
                    for selector in ("#brief-decision-text", "#brief-next-text"):
                        expect(page.locator(selector)).to_be_in_viewport(ratio=0.99, timeout=1250)
                with self.subTest(destination="keyboard focus"):
                    focus = page.locator("#view-brief:focus, #view-brief :focus")
                    self.assertEqual(focus.count(), 1, "Move focus off the document body to the brief")
                    expect(focus).to_be_in_viewport(timeout=1000)
                page.keyboard.press("Escape")
                expect(trigger).to_be_focused(timeout=1000)
                expect(trigger).to_be_in_viewport(timeout=1000)
