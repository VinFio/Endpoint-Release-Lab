# Endpoint Release Lab

**The installer returned success. The endpoint stopped checking in. Should the rollout continue?**

This fictional QA case study follows an endpoint management agent through two release candidates. A Windows 11 device behind an authenticated proxy lost contact after an upgrade. The team had five days to investigate, retest the fix and decide whether to recommend a limited pilot.

| Build and review stage | Gate checks passed | Decision | Evidence |
| --- | ---: | --- | --- |
| Stable 2.0.0 | 29/29 | GO | Reference behavior |
| 2.1.0-rc1 | 17/29 | **NO-GO** | No check-in by 120 seconds, four unique defects |
| 2.1.0-rc2 before review | 28/29 | **HOLD** | Check-in at 53 seconds. Inventory still arrived late |
| RC2 after review, standard | 28/29 | **CONDITIONAL GO** | A time-limited exception covers the remaining failure |
| RC2 after review, expired | 28/29 | **HOLD** | The same failure has no active exception |

The proposed pilot covers **100 devices for 60 minutes** in a fictional fleet of 10,000. It is **NOT STARTED**. Staffing remains independently **HOLD**. This simulation cannot authorize a deployment or estimate fleet-wide failure rates.

![Desktop Executive Brief showing RC2 after risk review with CONDITIONAL GO gate, 53 s proxy check-in, NOT STARTED pilot, and HOLD operational staffing](assets/release-decision.png)

*Desktop release decision view captured offline from the standard dashboard (`1366×768`). RC2 completed all 29 gate checks and passed 28. TC-024 still failed. A time-limited exception makes RC2 eligible for a simulated pilot in the standard scenario. The pilot has not started. The five supporting checks remain outside the gate. Note: the abbreviated header pill corresponds to **A8.2 DEFERRED — NOT EXECUTED** (real VM validation has not been executed). **A6.5** human comprehension testing remains **PENDING REVIEW**.*

## Explore the evidence offline

Keep the project folders together and open either file in a local browser. Viewing the existing dashboards requires no installation, server or internet connection.

- Open `showcase/index.html` for the standard decision. Select **Retest**, then **Risk review** to see why the recommendation changes.
- Open `showcase_expired/index.html` for the expired exception. Compare the recommendation with the same 28 passing checks.
- Without JavaScript, open `static_summary.html` in either directory. The one-page A4 view in `print_summary.html` requires JavaScript and links back to the static summary.

The [guided routes](scripts/demo_scripts.md) take about 2 minutes for the release decision, 10 for risk and staffing, or 20 for engineering evidence. The Evidence view links directly to the RC1 artifacts under `runs/` when opened from disk.

### Additional views

- [One-page A4 executive briefing](assets/briefing-a4.png) — *Rendered offline from `showcase/print_summary.html` (`1191×1685`, verified 1-page A4 print layout). Displays the full **A8.2 VM validation: DEFERRED — NOT EXECUTED** disclosure, **A6.5 PENDING REVIEW**, matched RC1 vs RC2 comparison, active exception `EXC-BUG004-RC2`, and staffing `HOLD`.*
- [Desktop staffing shortfall view](assets/staffing.png) — *Quality Leadership tab (`1366×845`) showing the 452-hour baseline plan, the −70 h technical QA shortfall (`114/184 h`) hidden behind the +112 h aggregate margin, Day 8 scheduled recovery, and the interactive absence preview.*
- [Mobile guided-route exception card](assets/mobile-exception.png) — *Previously reviewed Sprint 3C mobile capture (`390×844`) showing keyboard focus on **Next step →** and active risk exception `EXC-BUG004-RC2` (`TC-024` remains `FAILED`).*
- [Mobile no-JavaScript fallback](assets/mobile-fallback.png) — *Previously reviewed Sprint 3C mobile capture (`390×844`) with scripts disabled, linking cleanly to `static_summary.html` and stating **A6.5 PENDING REVIEW** and **A8.2 DEFERRED — NOT EXECUTED**.*

## How the decision is made

1. **Define coverage.** [The brief](spec/release_brief.md) and [case catalog](spec/cases.json) connect seven requirements, eight risks and eight environments. The gate scores 28 business checks and one browser check (TC-032). Three rule checks and two compatibility fixtures supply supporting evidence. The denominator is **29 scored checks**, with **five supporting checks** reported separately.
2. **Collect observations.** A Python simulator uses a virtual clock, FastAPI on loopback and SQLite. [The runner](lab/runner.py) records plans, events, results, JUnit XML and checksums. Playwright Chromium exercises the fresh and stale evidence paths.
3. **Investigate defects.** Follow REQ-003, RSK-002 and TC-003 on ENV-02 to BUG-001 and RCA-001. RC1 failed 12 scored checks across four defects. RCA-001 and RCA-003 record rejected hypotheses. RC2 restored proxy check-in, preserved device identity on retry (TC-021) and verified rollback (TC-005).
4. **Review residual risk.** TC-024 remains **FAILED** at 19 minutes against a 15-minute objective. In the standard scenario, the fictional release owner accepts up to 20 minutes under EXC-BUG004-RC2 with mitigation and stop conditions. The exception starts at 09:00 UTC on 24 December 2026 and expires at 18:00 UTC on 25 December 2026. At the exact expiry instant the decision is HOLD. Scenario time is independent of the computer clock.
5. **Reconcile the views.** [The evaluator](lab/evaluator.py) computes the recommendation. [The bundle builder](lab/bundle.py) supplies the dashboards. [The verifier](lab/verify.py) checks run artifacts, workbook consistency and presentation evidence. See [architecture decisions](DECISIONS.md) and [acceptance criteria](verification/acceptance.md).

## Why staffing stays on hold

The [13-sheet capacity workbook](governance/capacity_plan.xlsx) models one QA lead and two squads of nine people (STF-01 through STF-19). At six productive hours per person per day, one absence leaves 564 hours against a 452-hour plan. The aggregate surplus of 112 hours hides a technical QA shortfall.

| Five-day forecast | Hours |
| --- | ---: |
| Technical QA available / required | 114 / 184 |
| Work feasible in days 1–5 | 382 |
| Work deferred to days 6–8 | 70 |
| Uncovered after scheduled recovery | 0 |

Day 8 is the earliest scheduled completion assuming no further absences. Recovery capacity is 72 hours. [The independent workbook audit](governance/workbook_audit.py) reconciles assignments, dependencies and recovery. Explore the [test strategy](governance/strategy.md), [team structure](governance/squads_and_onboarding.md), [exploratory charters](governance/exploratory_charters.md), [pilot controls](governance/rollout_and_pilot_plan.md), [communications](governance/communications.md) and [retrospective](governance/retrospective.md).

## Run the lab locally

The original environment used Windows 11, 64-bit Python 3.13.5, Windows PowerShell 5.1 and desktop Excel 16.0. A fresh installation and Linux or macOS execution remain unverified.

| Task | Prerequisites |
| --- | --- |
| Open saved views | Browser only |
| Serve the dashboard through the local API | Python and the packages in `requirements.txt` |
| Generate scenarios or verify browser evidence | Python packages and Playwright Chromium |
| Run the full regression suite or rebuild the workbook | Windows PowerShell and desktop Excel with COM automation in addition to the lab tools |

Use a Python environment outside the project tree. From the project root, install the dependencies and browser if needed. Initial setup may require internet access. The seven direct package versions are pinned. Transitive versions are documented for reference.

```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python -B -m lab doctor
```

For HTTP access, start one of the following commands and open the loopback address printed by the server. Stop it with Ctrl+C before switching scenarios. A generic static HTTP server lacks the API routes used for data and downloads.

```powershell
python -B -m lab serve
python -B -m lab serve --expired
```

### Verify and reproduce

Start with the supplied evidence. The verifier writes a report and the demos create new runs and replace the corresponding dashboard data. Keep the original artifacts intact if you need to compare results. Run IDs and execution timestamps vary.

```powershell
python -B -m lab verify
python -B -m lab demo --seed 42
python -B -m lab demo --seed 42 --scenario expired
```

Run the full suite only with Excel COM and PowerShell available. Three regression modules automate Excel to change inputs and recalculate workbooks.

```powershell
python -B -m unittest discover -s tests -p "test_*.py" -v
```

For a recalculated alternative workbook, replace the example path below. The refresh updates the staffing snapshot, both JSON and JavaScript bundles and both static summaries.

```powershell
python -B -m lab refresh-staffing --workbook path/to/recalculated.xlsx --target both
python -B -m lab verify --workbook path/to/recalculated.xlsx --scenario-mode
```

## Evidence and limits

- **Sprint 3C history.** The original full suite recorded 129/130 passes and one Windows file-lock error during TC-032 cleanup. After a focused fix, the affected test, the standard demo and eight offline browser scenario and viewport combinations passed the targeted retest. The source of the original lock remains unknown.
- **Pre-publication validation.** In an earlier validation run on the pre-publication candidate using the installed Windows dependencies, doctor, verify, both seed-42 demos and the full suite passed **130/130 tests with zero skips** across 16 modules. Clean installation, Linux and macOS were not covered and remain unverified.
- **A6.5 PENDING REVIEW.** The [independent comprehension review protocol](verification/comprehension_review.md) awaits an independent human reviewer; no independent session has taken place yet. The [automated UI review](verification/ui_review.md) cannot certify full accessibility.
- **A8.2 DEFERRED — NOT EXECUTED.** The [VM plan](verification/vm-validation-plan.md) describes future work. Device behavior, installers, network failures, clocks and the organization are simulated. See [known limits](KNOWN_LIMITS.md).
- **Provenance.** All operational data is synthetic. The specification, implementation, workbook tooling, interface and documentation were developed with AI assistance under human-directed QA design and review.

## License

[MIT License](LICENSE)
