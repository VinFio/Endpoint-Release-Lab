# Endpoint Release Lab

**The installer returned success. The endpoint stopped checking in. Should the rollout continue?**

**No — withhold general rollout.** RC1 lost contact after an apparently successful upgrade. With RC2, the Windows 11 device behind an authenticated proxy (`TC-003`, `ENV-02`) checked back in after **53 seconds**. In a separate test on a direct connection (`TC-024`, `ENV-01`), inventory took **19 minutes** to update against a **15-minute** target. Only a bounded, monitored pilot (`100` devices, `60` min — **NOT STARTED**) could be considered under an active exception; once expired, the decision returns to **HOLD**. Separately, a **112-hour aggregate surplus** hides a **70-hour technical QA shortfall** (`114/184 h`), keeping staffing independently on **HOLD**.

Vincenzo Fiorenza designed and reviewed this simulated QA case study, built with AI assistance.

| Stage | Completed | Passed | Decision | Key finding |
| --- | ---: | ---: | --- | --- |
| 2.0.0 | 29/29 | 29/29 | GO | Baseline reference |
| 2.1.0-rc1 | 29/29 | 17/29 | **NO-GO** | Proxy: no check-in by 120 s; 4 defects |
| 2.1.0-rc2 (before review) | 29/29 | 28/29 | **HOLD** | Proxy check-in 53 s; direct inventory 19 min |
| RC2 (standard) | 29/29 | 28/29 | **CONDITIONAL GO** | Active exception (`EXC-BUG004-RC2`, direct inventory) |
| RC2 (expired) | 29/29 | 28/29 | **HOLD** | Direct-inventory exception expired |

*Five supporting checks (3 rule unit, 2 compatibility fixtures) are reported separately outside the 29-check gate.*

## Start here

- **View on GitHub:** Open the [decision image](assets/release-decision.png) or [one-page A4 briefing](assets/briefing-a4.png).
- **Trace one failure to risk:** Follow [`REQ-003` → `TC-003` → `BUG-001` → `RCA-001` → RC2](verification/evidence_index.md#failure-to-decision-path).
- **Explore offline:** Click **Code → Download ZIP**, extract the entire folder, then open `showcase/index.html` (standard) or `showcase_expired/index.html` (expired). GitHub shows HTML source only; viewing saved files needs **no Python or Excel**.

![Desktop release decision showing RC2 CONDITIONAL GO, 29/29 completed and 28/29 passed, proxy check-in 53 s, separate direct inventory lag, NOT STARTED pilot, and HOLD staffing](assets/release-decision.png)

*RC2 completed 29/29 gate checks and passed 28/29 (proxy check-in `TC-003` / `ENV-02` passed at 53 s; direct-connection inventory `TC-024` / `ENV-01` failed at 19 min). No pilot has started.*

**Demonstrated skills:** QA strategy, risk-based design, API/SQLite/browser automation, root-cause analysis, release governance, and capacity planning. The 19-person team, devices, organization, and approvals are synthetic — not prior employment, client work, production impact, or real team management.

<details>
<summary>More screenshots and documentation</summary>

### Additional screenshots

- [One-page A4 executive briefing](assets/briefing-a4.png) — Matched RC1 vs RC2 results, completion vs pass legend, active exception, staffing `HOLD`, and reviewed next action.
- [Desktop staffing shortfall view](assets/staffing.png) — 452-hour plan, `114/184 h` technical QA pool (`−70 h` shortfall behind `+112 h` aggregate margin), Day 8 recovery forecast, and interactive absence preview.
- [Mobile risk exception card](assets/mobile-exception.png) — Complete `EXC-BUG004-RC2` record on a phone viewport including residual risk, stop condition, and pilot controls (`NOT STARTED`).
- [Mobile no-JavaScript fallback](assets/mobile-fallback.png) — Accessible fallback with scripts disabled linking manually to the static summary and script-dependent print briefing.

### Key documentation

- [Reader's guide to the offline walkthroughs](scripts/demo_scripts.md) — 2, 10, and 20 minute routes across both scenarios.
- [Evidence index & failure-to-decision path](verification/evidence_index.md) — Linked runs, assessments, specifications, and guide to the 13-sheet [capacity workbook](governance/capacity_plan.xlsx).
- [Architecture decisions](DECISIONS.md) · [Known limits](KNOWN_LIMITS.md) · [Limitations & prerequisites](verification/limitations.md) · [Acceptance register](verification/acceptance.md).
- [Test strategy](governance/strategy.md) · [Team & onboarding model](governance/squads_and_onboarding.md) · [Exploratory charters](governance/exploratory_charters.md) · [Pilot controls](governance/rollout_and_pilot_plan.md) · [Communications drafts](governance/communications.md) · [Retrospective](governance/retrospective.md).

</details>

<details>
<summary>Run the lab locally, verify evidence, and inspect prerequisites</summary>

The original environment used Windows 11, 64-bit Python 3.13.5, Windows PowerShell 5.1, and desktop Microsoft Excel 16.0. Clean-environment installation, Linux, and macOS remain unverified.

| Task | Prerequisites |
| --- | --- |
| Open saved dashboards (`file://`) | Local browser only (`static_summary.html` requires no JavaScript; `print_summary.html` requires JavaScript) |
| Serve dashboards via local HTTP API | Python and the 7 packages in [`requirements.txt`](requirements.txt) |
| Generate scenarios or verify browser evidence | Python packages and Playwright Chromium |
| Run the full regression suite or rebuild the workbook | Windows PowerShell and desktop Excel COM automation in addition to the lab tools |

Install dependencies in a Python environment outside the project tree if needed (internet access may be required during setup):

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python -B -m lab doctor
```

To inspect either dashboard over loopback HTTP (generic static HTTP servers lack the lab API routes):

```powershell
python -B -m lab serve
python -B -m lab serve --expired
```

Verify the supplied evidence or regenerate scenarios (demos create new runs and replace the matching saved dashboard data; keep the original artifacts if comparing outputs):

```powershell
python -B -m lab verify
python -B -m lab demo --seed 42
python -B -m lab demo --seed 42 --scenario expired
```

Run the full regression suite only where Windows PowerShell and desktop Excel COM automation are available:

```powershell
python -B -m unittest discover -s tests -p "test_*.py" -v
```

Refresh both dashboards and verify against a recalculated alternative workbook:

```powershell
python -B -m lab refresh-staffing --workbook path/to/recalculated.xlsx --target both
python -B -m lab verify --workbook path/to/recalculated.xlsx --scenario-mode
```

</details>

<details>
<summary>Validation record and material limitations</summary>

- **Pre-publication validation (installed Windows environment):** On the earlier pre-publication candidate with installed Windows dependencies, `lab doctor`, `lab verify`, both `seed=42` demos, and the full suite passed **130/130 tests with zero skips** across 16 modules. Clean installation, Linux, and macOS were not covered.
- **Earlier baseline history:** An earlier full suite run recorded 129/130 passes and one transient Windows file-lock cleanup error (`WinError 32`), followed by a targeted retest that passed the affected test, standard demo, and offline browser checks. The source of that lock remains unknown. Full details are recorded in [`KNOWN_LIMITS.md`](KNOWN_LIMITS.md) and [`verification/acceptance.md`](verification/acceptance.md).
- **Automated UI checks:** Offline Chromium checks verify layout, keyboard order, focus, sampled contrast, no-script fallback, and one-page A4 print layout, but cannot certify full accessibility. See [`verification/ui_review.md`](verification/ui_review.md).
- **Unverified real-world areas:** Device behavior, installers, proxy negotiation, clocks, fleet context, and organization are simulated. No real device or virtual machine validation has run (planned only in [`verification/vm-validation-plan.md`](verification/vm-validation-plan.md)). See [`verification/limitations.md`](verification/limitations.md) for the full scope and prerequisites.
- **Scope and provenance:** Synthetic data only. This read-only lab cannot authorize or start any deployment, nor estimate fleet-wide exposure. Built with AI assistance under human-directed QA design and review.

</details>

## License

[MIT License](LICENSE)
