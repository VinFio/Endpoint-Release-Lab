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

## Four Reviewer Questions — Independent Human Review Status

**Status:** **`PENDING REVIEW`** *(No independent human reviewer was available during this local autonomous session. Genuine feedback will be recorded only after a live walkthrough.)*

Questions prepared for prospective reviewer:
1. What failed in `2.1.0-rc1`?
2. Which profiles could be affected (without extrapolating to the full 10,000-device fleet)?
3. What changed in `2.1.0-rc2`?
4. What is still restricted after risk acceptance?

---

## Sprint 3C — Blank Independent Human Walkthrough Worksheet (A6.5)

**Status:** **`PENDING REVIEW`**  
**Boundary notice:** Technical offline acceptance (Sprint 3C, `verification/ui_review.md`) is **separate** from human comprehension acceptance (`A6.5`) and from any client presentation, pilot, or deployment authorization. **No human session has been executed yet.** Do not invent, simulate, pre-fill, or score human responses.

### Session Metadata *(leave blank until a real independent human completes the walkthrough)*

| Field | Entry |
| --- | --- |
| Independent reviewer role / identifier (no personal data) | |
| Date & bundle reviewed (`showcase/` or `showcase_expired/`) | |
| Guided route used (`2 min` / `10 min` / `20 min` / unguided) | |
| Start / end / elapsed time (duration) | |
| Overall comprehension feedback | |
| Resulting change requested (if any) | |

### Four-Question Worksheet *(to be completed by the independent human reviewer)*

| # | Question | Response | Elapsed time / Timing | Feedback | Resulting change |
| ---: | --- | --- | --- | --- | --- |
| 1 | What failed in `2.1.0-rc1`? | | | | |
| 2 | Which profiles could be affected (without extrapolating to the full 10,000-device fleet)? | | | | |
| 3 | What changed in `2.1.0-rc2`? | | | | |
| 4 | What is still restricted after risk acceptance (including pilot scope, staffing `HOLD`, and unexecuted VM validation)? | | | | |
