# Known limits and review scope
- A6.5 | Human comprehension test — PENDING REVIEW. Four questions and timing still require an independent person.
- A8.2 | Real VM validation — DEFERRED — NOT EXECUTED. Device, network, clock and fleet remain simulated.
- Hostile internal tampering is outside acceptance scope. Existing integrity regressions remain in place.
- Signed pilot wording follows a canonical template. An equivalent paraphrase can trigger HOLD until reviewed.
- Sprint 3B corrected the 11-sheet dashboard caption to match all 13 workbook sheets.
- The workbook assumptions title still references 3A.2; this reflects private development history.
- Archived links retain their original relative paths. Heavy audit working folders and temporary logs are excluded.

## Sprint 3C targeted retest

*These observations come from private development history.*

**Technical PASS.** All three findings closed after the single corrective round. The independent retest and screenshots are recorded in the private development repository (excluded from this public export). The initial full run remains 129/130 with one error. The affected test and standard demo passed individually. The original Windows locking process remains unknown. The A4 view needs JavaScript and provides a static alternative without it.

## Historical Sprint 3C initial review (superseded by the retest)

*These observations come from private development history.*

**HOLD at initial review.** A single corrective round was authorized by the repository owner for S3C-001 through S3C-003. Both UI findings apply to standard and expired. (The private Sprint 3C review record is excluded from this public export.)

- S3C-001. With JavaScript disabled, the static link works but the official gate stays on LOADING. The offered print page also waits indefinitely for JavaScript.
- S3C-002. During guided navigation, focus falls to the document or stays on an off-screen control. At 390×844, Open What changed lands below the intended comparison. Escape and explicit exit restore visible focus correctly.
- S3C-003. TC-032 temporary file cleanup raised WinError 32 in the approval-window regression and again in the standard demo. The fresh expiry assertions and regenerated standard comparison could not be completed during that run. The expired demo completed.
- Non-blocking. The demo script's Escape instruction applies while the interactive dashboard is open. Use the browser's Back command after navigating to a separate static or print document. The existing Starlette TestClient deprecation warning remains.
- Historical reference only. The earlier internal README linked to an absent `integrity_before.json` audit artifact at delivery. No historical inventory was recreated.

## Sprint 3A.3 independent review
GO to Sprint 3B for UX work only. This grants no deployment, client presentation or publication approval.
- S3A.2-BUG-001 passed. TC-016 permits 120 s. At 120.5 s, 121 s and on the 73/181 mismatch, eligibility is denied. RC1 retains NO-GO.
- S3A.2-BUG-002 passed. Five conflicting instructions and independent duration, scope, role and status variants blocked the pilot.
- S3A.2-BUG-003 passed. The verifier rejects conflicting recommendation text and false capacity. Default capacity is 564 h against 452 h planned, leaving 112 h in aggregate. Technical staffing remains HOLD.
- S3A.2-BUG-004 passed. Unknown environment gives 382/64/6 h. Day 6 delivery at 09:00 allows DEF-TC-04. At 10:00 and 15:00 it is excluded, giving 322/64/66 h.
- S3A.2-BUG-005 passed. The D13 override to 999 fails reconciliation before refresh. All seven targets remain unchanged. Independent row totals matched the auditor in 11 workbook scenarios.

One isolated run on 24 December 2026 passed doctor, verify, 109/109 unit tests (466.103 s) and both seed-42 demos. Standard RC2 changed from HOLD to CONDITIONAL GO after review. Expired RC2 stayed on HOLD. The installed Starlette TestClient emitted an httpx deprecation warning. No dependencies were changed.

## Sprint 3B targeted retest

*These observations come from private development history.*

Accepted after one corrective round. S3B-001, S3B-002 and S3B-003 passed all five focused tests and independent offline checks in both scenarios. That accepted baseline is retained in private development history. A6.5 and A8.2 remain open as stated above.

## Historical Sprint 3B initial review (superseded by the retest)

*These observations come from private development history.*
HOLD for one focused UX correction. Reproduced offline in both standard and expired.
- S3B-001. Open Coverage → TC-003 on RC1 and change Build to RC2. The matrix passes the case but the open detail still shows RC1 HTTP 407 and no contact. Reopening shows RC2 at 53 s. Inspect TC-021 and return to Coverage to see the RC2 selector beside an RC1 matrix. Keep selector, results and trace target together. Close or refresh stale details on build changes.
- S3B-002. Refresh both views with `tests/fixtures/excel_scenarios/twoabs.xlsx`. The official gap is 76 h and recovery is unconfirmed. Select one absent day in the simulator. The 70 h gap is right, but the preview still uses 76 h vs 72 h and UNCONFIRMED instead of the one-day Day 8 result. The QA route also calls one day and 70 h official. Read the selected scenario's earliest_full_date and derive the official text from the current snapshot.
- S3B-003. Start the 10-minute route and use Next step across tabs. Step 4 stays on staffing and the next click loops to step 1 without presenting the static summary. The overview's direct link works. The 2-minute RC2 action changes stage above the viewport and leaves focus on the document body. Bring each destination into view and preserve keyboard focus and backtracking.

Doctor, verify and both seed-42 demos exited 0. Regenerated assessments, metrics, staffing and next actions matched delivery. No false GO was observed.

### Non-blocking observations
- The RC1 source and UI contain four defects and two RCA records (RCA-001 and RCA-003). The worker reported four RCAs. No source records were lost.
- The 13-sheet caption is correct. The 29 scored checks and five supporting checks remain distinct. Both no-script summaries and both single-page A4 outputs retain their respective reviewed decisions.
- The focused run passed 7/7. In one full run of 116 tests (505.136 s), test_opening_and_separate_decisions failed in two subtests, standard and expired. The shared tab retained 435 px of scroll after the guided route and reload, placing the decision at y = −270.3 px. A fresh 1366×768 tab placed it at y = 164.7 px. Isolate that test in a fresh page without weakening the viewport assertion.
