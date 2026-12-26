# Release Assessment — 2.1.0-rc1 (Initial assessment)

> **Recommendation:** **NO-GO** — Pause the upgrade.

The upgrade finished, but the team lost contact with a Windows device. Pause the rollout until remote access and recovery work again.

- **Run ID:** `run-rc1-expired-s42-aacf1cc3`
- **Ruleset:** `GATE-RULES-v1.5`
- **Temporal Mode:** `deterministic_expired_scenario`
- **Scenario Run Timestamp (UTC):** `2026-12-26T09:00:00Z`
- **Real Execution Timestamp (UTC):** `2026-12-24T15:27:50Z`
- **Governance Review Timestamp (UTC):** `2026-12-26T10:00:00Z`
- **Evidence Currency:** `fresh`
- **Reason Codes:** `BUG-001, BUG-002, BUG-003, EXC_BUG-004, FAIL_TC-003, FAIL_TC-004, FAIL_TC-005, FAIL_TC-008, FAIL_TC-009, FAIL_TC-012, FAIL_TC-013, FAIL_TC-014, FAIL_TC-015, FAIL_TC-022, MISSING_REQUIRED_DETAIL`
- **Evidence Modes:** `local_integration`, `ui_automation` (separate support checks: `rule_unit_check`, `fixture_replay`)
- **Simulated Inputs:** `device`, `clock`, `network`, `organization` (no real OS, proxy, or VM tested)
- **VM Validation Status:** `planned_not_executed`
- **Real Elapsed Runner Time:** `2951.38 ms`

## Next Action
**Owner:** Engineering Lead  
Pause rollout, fix confirmed blockers, and retest. Keep all remaining gaps visible.

## Metrics Contract (Business Acceptance + UI Automation)

| Metric | Value |
| --- | --- |
| Planned (Business + UI) | 29 |
| Passed | 17 |
| Failed | 12 |
| Blocked | 0 |
| Not Run | 0 |
| Completion | 29/29 (100.0%) |
| Pass Rate | 17/29 (58.6%) |
| P0 Coverage | 23/23 (100.0%) |

## Check Breakdown by Classification (Total Defined: 34)

| Classification | Planned | Passed | Failed | Blocked | Not Run | Counted in Business Gate? |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `business_acceptance` | 28 | 16 | 12 | 0 | 0 | Yes |
| `ui_automation` | 1 | 1 | 0 | 0 | 0 | Yes |
| `rule_engine_unit` | 3 | 3 | 0 | 0 | 0 | No (separate) |
| `compatibility_fixture` | 2 | 2 | 0 | 0 | 0 | No (separate) |

## Unique Open Defects
- **BUG-001 (Critical)** — Windows proxy settings lost during upgrade [failed checks: 2; disposition: `open_release_blocker`]
- **BUG-002 (High)** — Retry after lost registration response assigns duplicate device identity [failed checks: 1; disposition: `open_release_blocker`]
- **BUG-003 (Critical)** — Rollback reports success before actual version changes [failed checks: 8; disposition: `open_release_blocker`]
- **BUG-004 (Medium)** — Post-upgrade inventory refresh misses 15-minute objective [failed checks: 1; disposition: `open_accepted_exception_candidate`]

## Pending / Rejected Risk Acceptances
- Unaccepted Medium defect BUG-004: missing_risk_exception

## Evidence Gaps
- Case TC-003 is missing required policy_drift observation.
- Case TC-014 is missing required policy_drift observation.

---
*Fictional local QA demonstration. This summary cannot authorize or initiate a real deployment.*
