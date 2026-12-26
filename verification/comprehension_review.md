# Comprehension Review & Scripted Walkthrough Log (A6.5)

**Document ID:** `VER-COMP-001`

## Scripted Offline Walkthrough (Actual Execution)
Executed via Playwright Chromium against the local loopback server (`tests/test_phase6_ui.py`) and verified in `showcase/index.html`:

| Step | Action | Clicks | Observed Screen / Outcome |
| --- | --- | ---: | --- |
| 1 | Open landing page (`1366 × 768`) | 0 | Immediately displays **NO-GO**, **"Pause the upgrade."**, `"No signal by 120 s"` SVG, `2.1.0-rc1`, next step, and simulation pill |
| 2 | Click `2. Retest (RC2)` | 1 | Updates to **HOLD**, **"The fix works. One risk remains."**, verified measured check-in time on SVG |
| 3 | Click `3. Risk review (RC2)` | 2 | Updates to **CONDITIONAL GO**, **"Recommend a limited pilot."** (same run ID & check-in time; signed exception explained) |
| 4 | Click `Evidence` tab | 3 | Opens full 9-step traceability chain (`REQ-003 ↔ pilot`), defects, RCAs with rejected hypotheses, sanitized logs & artifact links |
| 5 | Click `Reset` | 4 | Restores `2.1.0-rc1` (`NO-GO`) and clears Coverage filters |

## Sprint 3C — Independent comprehension review (A6.5)

**Status:** **`PENDING REVIEW`** — No independent human session has taken place yet.

This protocol keeps human comprehension acceptance (`A6.5`) separate from technical offline acceptance (`verification/ui_review.md`), client presentation, pilot start, and deployment. Once an independent reviewer completes a walkthrough against `showcase/` or `showcase_expired/`, the following four questions should be asked in order:

1. What failed in RC1?
2. Which profiles could be affected, and what cannot be inferred about the fleet?
3. What changed in RC2?
4. What restrictions remain after risk acceptance, including pilot scope, staffing and VM validation?

To keep participant records out of the public repository, the reviewer’s response, elapsed time, feedback, and any resulting change will be recorded privately after the session.
