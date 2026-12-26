# Release Assessment — 2.1.0-rc1 (Initial assessment)

> **Recommendation:** **NO-GO** — Pause the upgrade.

The upgrade finished, but the team lost contact with a Windows device. Pause the rollout until remote access and recovery work again.

- **Run ID:** `run-iso-only_bug_001-s42-60d30a8d`
- **Ruleset:** `GATE-RULES-v1.5`
- **Temporal Mode:** `deterministic_scenario`
- **Scenario Run Timestamp (UTC):** `2026-12-24T09:30:00Z`
- **Real Execution Timestamp (UTC):** `2026-12-24T21:46:11Z`
- **Governance Review Timestamp (UTC):** `2026-12-24T12:00:00Z`
- **Evidence Currency:** `fresh`
- **Reason Codes:** `BUG-001, FAIL_TC-003, FAIL_TC-014, MISSING_REQUIRED_DETAIL`
- **Evidence Modes:** `local_integration`, `ui_automation` (separate support checks: `rule_unit_check`, `fixture_replay`)
- **Simulated Inputs:** `device`, `clock`, `network`, `organization` (no real OS, proxy, or VM tested)
- **VM Validation Status:** `planned_not_executed`
- **Real Elapsed Runner Time:** `3158.45 ms`

## Next Action
**Owner:** Engineering Lead  
Pause rollout, fix confirmed blockers, and retest. Keep all remaining gaps visible.

## Metrics Contract (Business Acceptance + UI Automation)

| Metric | Value |
| --- | --- |
| Planned (Business + UI) | 29 |
| Passed | 27 |
| Failed | 2 |
| Blocked | 0 |
| Not Run | 0 |
| Completion | 29/29 (100.0%) |
| Pass Rate | 27/29 (93.1%) |
| P0 Coverage | 23/23 (100.0%) |

## Check Breakdown by Classification (Total Defined: 34)

| Classification | Planned | Passed | Failed | Blocked | Not Run | Counted in Business Gate? |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `business_acceptance` | 28 | 26 | 2 | 0 | 0 | Yes |
| `ui_automation` | 1 | 1 | 0 | 0 | 0 | Yes |
| `rule_engine_unit` | 3 | 3 | 0 | 0 | 0 | No (separate) |
| `compatibility_fixture` | 2 | 2 | 0 | 0 | 0 | No (separate) |

## Unique Open Defects
- **BUG-001 (Critical)** — Windows proxy settings lost during upgrade [failed checks: 2; disposition: `open_release_blocker`]

## Evidence Gaps
- Case TC-003 is missing required policy_drift observation.
- Case TC-014 is missing required policy_drift observation.

---
*Fictional local QA demonstration. This summary cannot authorize or initiate a real deployment.*
