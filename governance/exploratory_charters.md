# Exploratory Test Charters

**Document ID:** `GOV-EXP-001` · Timeboxed sessions complementing scripted regression checks

## Charter EXP-01 — Proxy Credential Transition & Silent Disconnects
- **Timebox:** 90 minutes · **Owner:** Technical Tester A1 (Squad A) + Squad B proxy pairing
- **Target Profiles:** `ENV-02` (Windows 11 proxy), `ENV-03` (Windows Server 2022 restricted), `ENV-06` (Ubuntu proxy)
- **Mission:** Probe edge cases where agent configuration migrates across authenticated proxy upgrades, service restarts, and interrupted rollbacks to ensure no hidden HTTP 407 loops or silent stale heartbeats occur.
- **Open Questions:**
  1. Does a transient HTTP 504 immediately followed by HTTP 407 preserve the correct failure classification?
  2. Are proxy credentials ever leaked in sanitized `events.jsonl` details?
  3. Does a pending reboot mask a dropped proxy configuration until after reboot clears?

## Charter EXP-02 — Stale Inventory & Console Decision Clarity
- **Timebox:** 60 minutes · **Owner:** Functional Tester B2 (Squad B)
- **Target Profiles:** `ENV-01`, `showcase/index.html`
- **Mission:** Challenge the client dashboard and operator workflows with delayed inventory (`BUG-004`), before/after risk-review switches, filtered views, and missing/corrupted assessment bundles.
- **Open Questions:**
  1. Can a non-technical buyer ever mistake `CONDITIONAL GO` (limited pilot) for general rollout approval?
  2. Does filtering the coverage matrix accidentally alter the pinned official headline recommendation?
  3. When an assessment file is missing or corrupted, is all stale success state hidden immediately?
