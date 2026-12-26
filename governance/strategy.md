# Release Test Strategy — Endpoint Management Agent 2.1.0

**Document ID:** `GOV-STRAT-001` · **Scenario:** Fictional 5-day release evaluation (Northstar Systems Group)

## 1. Scope & Exclusions

- **In scope:** Baseline `2.0.0`, faulty candidate `2.1.0-rc1`, corrected candidate `2.1.0-rc2`; core 3 × 2 × 2 OS/network/operation matrix (`ENV-01`, `ENV-02`, `ENV-05`–`ENV-08` × upgrade/rollback), extra server profiles (`ENV-03`, `ENV-04`), 34 defined checks (`28` business checks + `1` UI check = `29` scored gate checks; `3` rule unit checks + `2` compatibility fixtures separate), independent legacy compatibility fixtures (`186 s` / `52 s`), and read-only console freshness checks.
- **Actual execution modes:** `local_integration`, `ui_automation`, `rule_unit_check`, and `fixture_replay`.
- **Explicit exclusions:** Real OS installer execution, live Active Directory/Kerberos proxy auth, real WAN load/latency, penetration testing, and live VM validation (proposed future plan only — not authorized or executed).

## 2. Risk-Based Rationale

Testing concentrates on **P0 non-waivable paths** (`REQ-001`, `REQ-003`, `REQ-006`) because silent loss of management connectivity or false-success rollback leaves endpoints unmanageable. Priority (P0–P3) is determined pre-execution; defect severity (Critical/High/Medium/Low) reflects confirmed runtime impact.

## 3. Entry & Exit Criteria

**Entry Criteria**
- Baseline `2.0.0` evidence captured and checksummed.
- Candidate build identifier, seed, and ruleset (`GATE-RULES-v1.5`) frozen in manifest.
- Core 6 profiles available (server replacements tracked separately if delayed).

**Exit Criteria**
- All 12 core matrix keys appear **exactly once** (zero missing, zero duplicate observations).
- Zero open Critical/High defects and zero failed P0/core/recovery checks for any pilot recommendation.
- Evidence freshness within 24 h of explicit review timestamp.
- Residual Medium/Low exceptions carry signed owner acceptance, expiry, mitigation, and stop rule.

## 4. Triage Cadence & Decision Rights

| Ceremony | Cadence | Owner | Purpose |
| --- | --- | --- | --- |
| Daily Readiness Sync | 09:00 CET (15 min) | QA Lead | Blockers, capacity shifts, environment bookings |
| Defect Triage | 13:30 CET (20 min) | QA Lead + Eng Lead | Confirm severity, isolate RCA, assign fixes |
| Go/No-Go Checkpoint | Day 3 & Day 5 16:00 CET | Release Owner | Review authoritative recommendation and pilot risk |

**Decision Rights**
- **QA Lead:** Owns test strategy, evidence validity, and `GO` / `HOLD` / `NO-GO` / `CONDITIONAL GO` recommendation.
- **Engineering Lead:** Owns root-cause investigation, code fixes, and candidate delivery.
- **Release Owner (VP IT Operations):** Accepts residual business risk (Medium/Low only) and authorizes any limited pilot. Never delegates P0 waivers.

## 5. Escalation Triggers, Handover & Fallback

- **Immediate Escalation:** Any confirmed Critical/High defect, silent loss of connectivity, duplicate logical identity, or false-success rollback triggers an immediate **NO-GO** alert.
- **Handover Rule:** Daily written summary links every claim to a `run_id` and artifact path; no oral-only status overrides.
- **Fallback Plan (simulated pilot proposal only):** On any proposed pilot stop trigger, halt expansion immediately, roll back affected devices to `2.0.0`, and require server-verified version `2.0.0`, policy `rev-1`, and heartbeat receipt within 120 s. No real pilot or rollout has started.
