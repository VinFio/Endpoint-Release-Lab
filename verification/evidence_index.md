# Evidence Index — Endpoint Release Lab

**Document ID:** `VER-IDX-006` · **Ruleset:** `GATE-RULES-v1.5` (schema `5.0`)

All links below point directly to committed repository artifacts. All runs, devices, clocks, network responses, and approvals are synthetic.

<a id="failure-to-decision-path"></a>
## Failure-to-Decision Path (`REQ-003` → RC2)

Follow one critical failure from its requirement through raw observations, root cause, retest, both reviewed outcomes, and staffing evidence:

1. **Requirement & risk:** `REQ-003` in [`spec/requirements.json`](../spec/requirements.json) → `RSK-002` in [`spec/risks.json`](../spec/risks.json) → test case `TC-003` in [`spec/cases.json`](../spec/cases.json) on profile `ENV-02` ([`spec/environments.json`](../spec/environments.json)).
2. **RC1 failure (`NO-GO`, 17/29 passed, no check-in by 120 s):**
   - Standard RC1 run [`run-rc1-s42-77991533`](../runs/run-rc1-s42-77991533/): [summary](../runs/run-rc1-s42-77991533/summary.md) · [assessment](../runs/run-rc1-s42-77991533/assessment.json) · [results](../runs/run-rc1-s42-77991533/results.json) · [defects (`BUG-001`)](../runs/run-rc1-s42-77991533/defects.json) · [RCAs (`RCA-001`)](../runs/run-rc1-s42-77991533/rcas.json) · [checksums](../runs/run-rc1-s42-77991533/checksums.sha256).
3. **RC2 retest (`28/29` passed; proxy check-in `TC-003` / `ENV-02` recovered at 53 s, while direct-connection inventory `TC-024` / `ENV-01` remained failed at 19 min vs 15 min objective):**
   - **Standard (`HOLD` → `CONDITIONAL GO`):** [`run-rc2-s42-4fb0c4b6`](../runs/run-rc2-s42-4fb0c4b6/) — [summary](../runs/run-rc2-s42-4fb0c4b6/summary.md) · [before review (`HOLD`)](../runs/run-rc2-s42-4fb0c4b6/assessment_before_review.json) · [after review (`CONDITIONAL GO`)](../runs/run-rc2-s42-4fb0c4b6/assessment_after_review.json) · [results](../runs/run-rc2-s42-4fb0c4b6/results.json).
   - **Expired (`HOLD` → `HOLD`):** [`run-rc2-expired-s42-8967a2ae`](../runs/run-rc2-expired-s42-8967a2ae/) — [summary](../runs/run-rc2-expired-s42-8967a2ae/summary.md) · [before review (`HOLD`)](../runs/run-rc2-expired-s42-8967a2ae/assessment_before_review.json) · [after review (`HOLD`)](../runs/run-rc2-expired-s42-8967a2ae/assessment_after_review.json) · [results](../runs/run-rc2-expired-s42-8967a2ae/results.json).
4. **Exception & staffing decision:**
   - Time-limited risk exception (`EXC-BUG004-RC2`, covering `BUG-004` / `TC-024` on direct connection `ENV-01`; the 20 min pilot stop bound is separate from the 15 min objective): [`spec/exceptions.json`](../spec/exceptions.json).
   - Independent staffing `HOLD` (`114/184 h` technical QA, `−70 h` shortfall behind `+112 h` aggregate margin): [`governance/staffing_snapshot.json`](../governance/staffing_snapshot.json) · [`governance/capacity_plan.xlsx`](../governance/capacity_plan.xlsx).

## All Dashboard-Linked Runs

| Scenario | Build | Run ID | Key files |
| --- | --- | --- | --- |
| Standard (`showcase/`) | `2.0.0` (baseline) | [`run-baseline-s42-094cf51a`](../runs/run-baseline-s42-094cf51a/) | [summary](../runs/run-baseline-s42-094cf51a/summary.md) · [assessment](../runs/run-baseline-s42-094cf51a/assessment.json) |
| Standard (`showcase/`) | `2.1.0-rc1` | [`run-rc1-s42-77991533`](../runs/run-rc1-s42-77991533/) | [summary](../runs/run-rc1-s42-77991533/summary.md) · [assessment](../runs/run-rc1-s42-77991533/assessment.json) |
| Standard (`showcase/`) | `2.1.0-rc2` | [`run-rc2-s42-4fb0c4b6`](../runs/run-rc2-s42-4fb0c4b6/) | [summary](../runs/run-rc2-s42-4fb0c4b6/summary.md) · [after review](../runs/run-rc2-s42-4fb0c4b6/assessment_after_review.json) |
| Expired (`showcase_expired/`) | `2.0.0` (baseline) | [`run-baseline-expired-s42-9a73d311`](../runs/run-baseline-expired-s42-9a73d311/) | [summary](../runs/run-baseline-expired-s42-9a73d311/summary.md) · [assessment](../runs/run-baseline-expired-s42-9a73d311/assessment.json) |
| Expired (`showcase_expired/`) | `2.1.0-rc1` | [`run-rc1-expired-s42-f5626343`](../runs/run-rc1-expired-s42-f5626343/) | [summary](../runs/run-rc1-expired-s42-f5626343/summary.md) · [assessment](../runs/run-rc1-expired-s42-f5626343/assessment.json) |
| Expired (`showcase_expired/`) | `2.1.0-rc2` | [`run-rc2-expired-s42-8967a2ae`](../runs/run-rc2-expired-s42-8967a2ae/) | [summary](../runs/run-rc2-expired-s42-8967a2ae/summary.md) · [after review](../runs/run-rc2-expired-s42-8967a2ae/assessment_after_review.json) |

The [`runs/`](../runs/) directory contains **38 immutable runs** in total (two sets of 19 `seed=42` runs, including 4 isolated clean controls and 16 single-fault runs for `BUG-001`–`BUG-004`) plus `runs/lab_live.sqlite`.

## Guide to the Capacity Workbook (`governance/capacity_plan.xlsx`)

The [`capacity_plan.xlsx`](../governance/capacity_plan.xlsx) workbook contains **13 sheets** (recalculated historically with Microsoft Excel 16.0 COM automation; identifying metadata sanitized on export while preserving formulas and cached values). Historical sheet labels such as the Sprint 3A.2 assumptions title are preserved untouched so the workbook hash remains valid.

| Sheet | What to inspect |
| --- | --- |
| `Scope_Reconciliation` | Headline reconciliation (`382 h` feasible Days 1–5 + `70 h` deferred Days 6–8 + `0 h` uncovered = `452 h`) |
| `Scenario_Comparison` | `0 / 1 / 2` absent technical person-days (`570 / 564 / 558 h` capacity; `64 / 70 / 76 h` technical gap) |
| `Assumptions` | Headcount (19), net productive hours/day (6), absence and RC1 delay inputs (retains historical label) |
| `Role_Availability` | Individual tester availability (`STF-01`–`STF-19`) and primary-skill pools |
| `Work_Estimates` | Baseline 452-hour effort breakdown by work item, squad, and primary skill |
| `Active_Schedule` | 78 scheduled Days 1–5 task assignments totaling `382 h` |
| `Deferred_Recovery` | 12 deferred Days 6–8 assignments totaling `70 h` (earliest scheduled completion Day 8) |
| `Daily_Assignments` | Daily load checks and conflict detection |
| `Env_Bookings` | Environment booking intervals linked 1-to-1 to scheduled tasks |
| `Env_Inventory` | Controlled environment inventory mirroring [`spec/environments.json`](../spec/environments.json) |
| `Task_Catalog` | Controlled task catalog matching [`governance/task_definitions.json`](../governance/task_definitions.json) |
| `Decision_Log` | Fictional staffing trade-off log |
| `Baseline_Audit_Fixtures` | Reference checks used during workbook verification |

Supporting governance files: [`governance/workbook_audit.py`](../governance/workbook_audit.py) · [`governance/workbook_verification.json`](../governance/workbook_verification.json) · [`governance/capacity_baseline.json`](../governance/capacity_baseline.json) · [`governance/staffing_snapshot.json`](../governance/staffing_snapshot.json) · [`tests/fixtures/excel_scenarios/default.xlsx`](../tests/fixtures/excel_scenarios/default.xlsx) · [`tests/fixtures/excel_scenarios/twoabs.xlsx`](../tests/fixtures/excel_scenarios/twoabs.xlsx).

## Specification, Code & Presentation

- **Specification (`spec/`):** [`release_brief.md`](../spec/release_brief.md) · [`requirements.json`](../spec/requirements.json) · [`risks.json`](../spec/risks.json) · [`environments.json`](../spec/environments.json) · [`cases.json`](../spec/cases.json) (34 defined: 28 business + 1 UI = 29 gate; 3 rule unit + 2 compatibility fixtures separate) · [`rules.json`](../spec/rules.json) · [`exceptions.json`](../spec/exceptions.json) · [`compat_fixtures.json`](../spec/compat_fixtures.json) · [`traceability.json`](../spec/traceability.json) · [`validate_spec.py`](../spec/validate_spec.py) · [`spec/fixtures/`](../spec/fixtures/).
  - Archived rulesets: [`v1.1`](../spec/rules_v1.1_archive.json) · [`v1.2`](../spec/rules_v1.2_archive.json) · [`v1.3`](../spec/rules_v1.3_archive.json) · [`v1.4`](../spec/rules_v1.4_archive.json).
- **Lab engine (`lab/`):** [`runner.py`](../lab/runner.py) · [`evaluator.py`](../lab/evaluator.py) · [`bundle.py`](../lab/bundle.py) · [`verify.py`](../lab/verify.py) · [`trace.py`](../lab/trace.py) · [`ui_check.py`](../lab/ui_check.py).
- **Offline dashboards:** [`showcase/index.html`](../showcase/index.html) · [`showcase/static_summary.html`](../showcase/static_summary.html) · [`showcase/print_summary.html`](../showcase/print_summary.html) · [`showcase_expired/index.html`](../showcase_expired/index.html) · [`showcase_expired/static_summary.html`](../showcase_expired/static_summary.html) · [`showcase_expired/print_summary.html`](../showcase_expired/print_summary.html).
- **Curated screenshots (`assets/`):** [`release-decision.png`](../assets/release-decision.png) · [`briefing-a4.png`](../assets/briefing-a4.png) · [`staffing.png`](../assets/staffing.png) · [`mobile-exception.png`](../assets/mobile-exception.png) · [`mobile-fallback.png`](../assets/mobile-fallback.png).

## Verification & Governance Records

- [`acceptance.md`](acceptance.md) — 35-item acceptance register (`A0.1`–`A8.2`), including `A6.4 PASS`, `A6.5 PENDING REVIEW`, and `A8.2 DEFERRED — NOT EXECUTED`.
- [`ui_review.md`](ui_review.md) — Offline responsive, keyboard, contrast, fallback, and A4 print review.
- [`comprehension_review.md`](comprehension_review.md) — Automated walkthrough record and pending independent human comprehension protocol (`A6.5 PENDING REVIEW`).
- [`limitations.md`](limitations.md) — Simulation scope, prerequisites, and disclosures.
- [`vm-validation-plan.md`](vm-validation-plan.md) — Proposed future VM validation plan (`A8.2 DEFERRED — NOT EXECUTED`).
- [`verification_report.json`](verification_report.json) — Machine-readable report produced by `python -B -m lab verify` (checks active runs, browser views, traceability, privacy scan, and workbook binding).
- [`scripts/demo_scripts.md`](../scripts/demo_scripts.md) — Reader's guide to the 2, 10, and 20 minute routes.
- [`DECISIONS.md`](../DECISIONS.md) · [`KNOWN_LIMITS.md`](../KNOWN_LIMITS.md).
