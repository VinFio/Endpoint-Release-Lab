# Release Communications Pack (Fictional Local Drafts — None Sent)

**Document ID:** `GOV-COMMS-001` · *All messages and sign-offs below are hypothetical local drafts for a simulated exercise. None were sent, and none authorize a real pilot or deployment.*

## 1. Kick-off Message
- **Audience:** Squad A, Squad B, Engineering Lead, Release Owner · **Owner:** QA Lead · **Next Checkpoint:** Day 1 16:00 CET
- **Body:** Starting the 5-day evaluation of Endpoint Agent `2.1.0` against baseline `2.0.0` (planning assumption: 19 staff, 570 net h, 452 planned h). Core 3×2×2 matrix (`ENV-01`, `ENV-02`, `ENV-05`–`ENV-08` × upgrade/rollback) is our mandatory release gate. No deployment can occur from lab tools.

## 2. Daily Progress Update (Day 2)
- **Audience:** Release Owner & Delivery Leads · **Owner:** QA Lead · **Next Checkpoint:** Day 3 09:00 CET
- **Body:** RC1 arrived 4 hours late and STF-08 is absent today (planning model updated to 564 net h; Day 2 technical pool tight at 18/18 h). Core P0 upgrade/rollback paths remain protected by deferring 8 h of exploratory work to Day 4. Server profiles (`ENV-03`, `ENV-04`) shifted to Day 2 afternoon replacement slots.

## 3. Blocker Escalation (Day 3 — RC1)
- **Audience:** Release Owner, Engineering Lead, IT Ops Lead · **Owner:** QA Lead · **Next Checkpoint:** Same day 15:00 CET RCA review
- **Decision Needed:** Confirm immediate pause on `2.1.0-rc1` rollout.
- **Evidence:** RC1 run `defects.json` & `assessment.json` confirm **NO-GO**: `BUG-001` (Critical — Windows proxy drop, HTTP 407, no signal by 120 s on `ENV-02`/`ENV-03`), `BUG-002` (High — duplicate logical endpoint ID on registration retry), and `BUG-003` (Critical — false-success rollback reporting `succeeded` while version remains `2.1.0-rc1`). Unaffected checks continue running.

## 4. Scope Trade-off Memo (Day 4)
- **Audience:** Product & Release Owner · **Owner:** QA Lead · **Next Checkpoint:** Day 5 RC2 arrival
- **Decision Needed:** Choose between delaying general rollout or preparing a strictly bounded pilot (shipping RC1 is rejected due to non-waivable P0/Critical blockers).
- **Comparison:**
  - *Option A — Ship RC1:* Rejected. Risk of silent loss of remote control and broken rollback.
  - *Option B — Full Delay:* Hold until RC2 finishes full regression plus extended soak.
  - *Option C — Bounded 1% Pilot (proposed):* Contingent on RC2 verifying fixes for `BUG-001`–`BUG-003` and explicit owner acceptance of remaining Medium risk (`BUG-004`).

## 5. Risk Acceptance Request (`BUG-004` on `2.1.0-rc2`)
- **Audience:** Release Owner (VP IT Operations) · **Owner:** QA Lead · **Next Checkpoint:** Before pilot start
- **Decision Needed:** Accept or decline `EXC-BUG004-RC2` (time-limited Medium exception).
- **Evidence:** RC2 retest confirms `BUG-001`, `BUG-002`, and `BUG-003` resolved. `TC-024` remains **FAILED** with inventory lag of 1,140 simulated seconds (19 min vs 15 min objective; bounded below 20 min pilot limit). Mitigation: direct device-state verification by Operations before acting. Expires `2026-12-25T18:00:00Z`.

## 6. Executive Recommendation (Day 5)
- **Audience:** Executive Sponsor & Release Owner · **Owner:** QA Lead · **Next Checkpoint:** Post-pilot 60-minute review
- **Body:**
  - **Before risk acceptance:** `2.1.0-rc2` is **HOLD** (`assessment_before_review.json`).
  - **After simulated signed `EXC-BUG004-RC2` (standard scenario only):** `2.1.0-rc2` is **CONDITIONAL GO** (`assessment_after_review.json`) for a **proposed, not-started 1% (100-device) 60-minute monitored pilot only**. Once the exception expires, the recommendation returns to **HOLD**. Wider rollout requires a separate review. Real VM validation remains **proposed only, not authorized or executed**.

## 7. Retrospective Summary
- **Audience:** QA, Engineering, Operations · **Owner:** QA Lead · **Next Checkpoint:** Next release planning
- **Body:** See `governance/retrospective.md`. Independent API-vs-DB oracles prevented false-success installer exit codes and premature rollback claims from reaching pilot.
