# Evidence Index — Endpoint Release Readiness & QA Leadership Kit

**Document ID:** `VER-IDX-006` · **Ruleset:** `GATE-RULES-v1.5` (schema `5.0`)

## Specification & Validation (`spec/`)
- `spec/release_brief.md` — One-page product brief (Phase 0 / A0.1)
- `spec/requirements.json` — `CHG-001`–`006`, `REQ-001`–`007`, 1–5 anchors, P0–P3 bands
- `spec/risks.json` — Risk register (`RSK-001`–`008`)
- `spec/environments.json` — `ENV-01`–`08` (6 core + 2 extra server profiles)
- `spec/cases.json` — 34 distinct defined cases (`TC-001`–`034`; 28 business + 1 UI = 29 gate, 3 rule unit + 2 compat fixtures separate)
- `spec/rules.json` — Active ruleset (`GATE-RULES-v1.5`, schema `5.0`, `authorized_ruleset_ids`)
- `spec/rules_v1.1_archive.json`, `spec/rules_v1.2_archive.json`, `spec/rules_v1.3_archive.json`, `spec/rules_v1.4_archive.json` — Preserved historical rulesets
- `spec/exceptions.json` — Simulated risk exception (`EXC-BUG004-RC2`)
- `spec/compat_fixtures.json` — Separate legacy fixtures (`COMPAT-186S`, `COMPAT-52S`)
- `spec/traceability.json` — Canonical forward/reverse traceability spec
- `spec/validate_spec.py` + `spec/fixtures/` — Spec validator & 3 intentional failing fixtures

## Active Immutable Laboratory Runs (`runs/` — 38 runs, `GATE-RULES-v1.5`)
This export includes **38 immutable runs** (two sets of 19 `seed=42` runs from the Sprint 3A.2 and Sprint 3A.3 baselines) plus `runs/lab_live.sqlite`. Each run folder contains: `approved_plan.json`, `manifest.json`, `inputs.json`, `lab.sqlite`, `events.jsonl`, `results.json`, `junit.xml`, `ui_tc032_evidence.json` (bound to `run_id` and `build`), `defects.json`, `rcas.json`, `assessment.json`, `summary.md`, and `checksums.sha256` (plus `assessment_before_review.json` & `assessment_after_review.json` for RC2).

- **Baseline `2.0.0` (`GO`, 29/29):** 4 standard (`run-baseline-s42-*`) and 2 expired (`run-baseline-expired-s42-*`)
- **Faulty candidate `2.1.0-rc1` (`NO-GO`, 17/29, 4 unique defects, `RCA-001` & `RCA-003`):** 4 standard (`run-rc1-s42-*`) and 2 expired (`run-rc1-expired-s42-*`)
- **Corrected candidate `2.1.0-rc2` (`HOLD` → `CONDITIONAL GO` / `HOLD`, 28/29):** 4 standard (`run-rc2-s42-*`) and 2 expired (`run-rc2-expired-s42-*`)
- **Isolated control & single-fault runs (`run-iso-*/`):** 4 clean controls (`GO`) and 16 single-fault runs (`BUG-001`–`BUG-004`, 4 each)

The live dashboards link directly to these six manifest-backed runs:
- **Standard (`showcase/`):** `run-baseline-s42-094cf51a`, `run-rc1-s42-77991533`, `run-rc2-s42-4fb0c4b6`
- **Expired (`showcase_expired/`):** `run-baseline-expired-s42-9a73d311`, `run-rc1-expired-s42-f5626343`, `run-rc2-expired-s42-8967a2ae`

*Earlier sprint run archives and private audit working folders are intentionally excluded from this public export.*

## Governance & Leadership (`governance/`)
- `governance/strategy.md`, `governance/squads_and_onboarding.md`, `governance/exploratory_charters.md`
- `governance/capacity_plan.xlsx` (**13 sheets**, including `Task_Catalog` and `Env_Inventory`; identifying metadata sanitized on export with worksheet contents, formulas, and cached values preserved)
- `governance/task_definitions.json`, `governance/workbook_audit.py`, `governance/workbook_verification.json` (historical native Excel 16.0 COM record), `governance/staffing_snapshot.json` (refreshed against the sanitized workbook), `governance/capacity_baseline.json`
- `governance/communications.md`, `governance/rollout_and_pilot_plan.md`, `governance/retrospective.md`

## Sanitized Test Fixtures (`tests/fixtures/excel_scenarios/`)
- `default.xlsx` — Default 1-day absence scenario (metadata sanitized on export)
- `twoabs.xlsx` — Two-day absence scenario (`UNCONFIRMED` recovery; metadata sanitized on export)

## Client Dashboards (`showcase/` and `showcase_expired/`)
- `index.html`, `styles.css`, `app.js` (byte-identical shells across both scenarios)
- `data/showcase_bundle.json` & `data/showcase_bundle.js` (refreshed against the sanitized workbook)
- `static_summary.html` (no-JS, includes Operational Staffing Forecast card) & `print_summary.html` (1-page A4; requires JavaScript)

## Curated Visual Evidence (`assets/`)
- `assets/release-decision.png` — Desktop release decision view (captured from this export)
- `assets/briefing-a4.png` — One-page A4 print summary view (captured from this export)
- `assets/staffing.png` — Desktop staffing shortfall view (captured from this export)
- `assets/mobile-exception.png` — Reviewed Sprint 3C mobile exception view
- `assets/mobile-fallback.png` — Reviewed Sprint 3C mobile no-JavaScript fallback view

## Verification Artifacts (`verification/`)
- `verification/acceptance.md` — Reconciled A0.1–A8.2 register
- `verification/ui_review.md` — Offline responsive, keyboard, contrast, fallback, and print observations
- `verification/comprehension_review.md` — Automated walkthrough record and pending Sprint 3C independent comprehension review protocol (`A6.5 PENDING REVIEW`)
- `verification/limitations.md` — Limitations, prerequisites, and disclosures
- `verification/vm-validation-plan.md` — Plan for deferred real VM validation (`A8.2 DEFERRED — NOT EXECUTED`)
- `verification/verification_report.json` — Verifier output path generated by `python -B -m lab verify` (checks active runs, browser views, traceability, privacy boundaries, and sanitized workbook binding). Historical Sprint 3A.3/3B/3C verifier runs are separate from candidate verification.
