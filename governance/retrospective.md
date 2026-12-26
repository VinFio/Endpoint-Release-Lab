# Release Readiness Retrospective

**Document ID:** `GOV-RETRO-001` · *Fictional 5-day exercise retrospective*

## What Worked Well
1. **Independent Oracles:** Evaluating health from server-received heartbeats and SQLite persistence (never installer exit codes or API success claims) caught both `BUG-001` and `BUG-003` immediately.
2. **Immutable Decision Snapshots:** Keeping `assessment_before_review.json` (**HOLD**) and `assessment_after_review.json` (**CONDITIONAL GO** in standard; **HOLD** when expired) against the exact same RC2 evidence made simulated risk governance auditable without flipping a failed test to passed.
3. **Separated Capacity Units:** Tracking technical-tester pools separately from aggregate headroom exposed the Day 2 bottleneck (`18/18 h`) despite `+112 h` total margin.

## What to Improve Next Release
1. Add automated proxy credential preservation checks earlier in CI before candidate handoff.
2. Book backup server profiles (`ENV-03`, `ENV-04`) prior to Day 1 kick-off to remove environment wait risk.
3. If real OS validation is ever authorized in the future, run the proposed VM validation plan (`verification/vm-validation-plan.md`) separately on isolated disposable hosts without merging results into simulator counts.
