# Known Limits and Review Scope

## Current Limitations

- **Simulation only:** Endpoint behavior, installers, authenticated proxy HTTP 407 responses, clocks, organizations, and the 10,000-device fleet are synthetic. No fleet-wide failure rate can be inferred. The two headline Windows 11 checks run on separate simulated profiles (`ENV-02` authenticated proxy for `TC-003` check-in; `ENV-01` direct connection for `TC-024` inventory freshness).
- **No real device or VM validation:** Devices, clocks, and networks are simulated and no real device or virtual machine validation has run. Future VM work is outlined in [`verification/vm-validation-plan.md`](verification/vm-validation-plan.md). See [`verification/limitations.md`](verification/limitations.md) and [`verification/acceptance.md`](verification/acceptance.md) for general scope boundaries and technical verification records.
- **Environment coverage:** Clean-environment installation, Linux, and macOS remain unverified. The full regression suite requires Windows PowerShell and desktop Microsoft Excel 16.0 COM automation.
- **Offline navigation & print:** `print_summary.html` requires JavaScript and offers a manual link to `static_summary.html` (no automatic redirect) when scripts are disabled. `Escape` exits guided routes inside the interactive dashboard; use the browser's Back button to return from separate documents.
- **Automated accessibility boundary:** Offline Chromium checks cannot certify full WCAG conformance, screen-reader behavior, 400% zoom/reflow, or OS forced-colors modes.
- **Minor technical notes:** Signed pilot wording follows a canonical template (equivalent paraphrases may hold until reviewed). Starlette `TestClient` emits a benign `httpx` deprecation warning. The workbook `Assumptions` title retains its historical Sprint 3A.2 label so the verified workbook hash remains unchanged. The external Windows process responsible for the historical Sprint 3C `WinError 32` cleanup lock remains unknown. Hostile internal tampering is outside acceptance scope, though existing integrity regressions remain active.
- **Excluded private records:** Detailed sprint audit folders, earlier archived runs, and temporary logs are excluded from this public repository.

<details>
<summary>Resolved findings and historical review summary (from private development history)</summary>

*The summaries below come from the private development history; raw sprint audit folders and logs are not included in this public repository.*

### Sprint 3C targeted retest

**Technical PASS.** S3C-001, S3C-002 and S3C-003 closed after a single corrective round. The initial full suite recorded **129/130** passes with one `WinError 32` cleanup error. In the targeted retest, the affected approval-window test and the standard demo passed individually. The expired demo completed in the initial run.

### Historical Sprint 3C initial review (superseded by the retest)

**HOLD at initial review.** Both UI findings applied to `standard` and `expired`:

- S3C-001. With JavaScript disabled, the static link worked but the official gate stayed on `LOADING`, and the print page waited indefinitely for JavaScript.
- S3C-002. During guided navigation, focus fell to the document or stayed on an off-screen control. At `390×844`, **Open What changed** landed below the intended comparison. `Escape` and explicit exit restored visible focus correctly.
- S3C-003. TC-032 temporary file cleanup raised `WinError 32` in the approval-window regression and again in the standard demo, preventing completion of the fresh expiry assertions and regenerated standard comparison during that run.

### Sprint 3B targeted retest

Accepted after a single corrective round. S3B-001, S3B-002 and S3B-003 passed all five focused tests and independent offline checks in both scenarios. Sprint 3B also corrected the 11-sheet dashboard caption to match all 13 workbook sheets.

### Historical Sprint 3B initial review (superseded by the retest)

**HOLD** for one focused UX correction, reproduced offline in both `standard` and `expired`:

- S3B-001. Opening Coverage → `TC-003` on RC1 and switching Build to RC2 passed the matrix case while leaving the open detail on RC1 HTTP 407 and no contact. Returning to Coverage after inspecting `TC-021` showed the RC2 selector beside an RC1 matrix.
- S3B-002. Refreshing both views with `tests/fixtures/excel_scenarios/twoabs.xlsx` produced an official gap of `76 h` with unconfirmed recovery, while selecting one absent day in the simulator showed `70 h` alongside `76 h` vs `72 h` and `UNCONFIRMED`, and the QA route labeled one day / `70 h` as official.
- S3B-003. Stepping through the 10-minute route looped from step 4 back to step 1 without presenting the static summary, and the 2-minute RC2 action changed stage above the viewport with focus left on the document body.

Doctor, verify and both seed-42 demos exited 0. Regenerated assessments, metrics, staffing and next actions matched the delivered baseline, and no false `GO` was observed.

#### Non-blocking Sprint 3B observations

- The RC1 source and UI contain **four defects** and **two RCA records** (`RCA-001` and `RCA-003`); no source records were lost (an earlier summary misstated four RCAs).
- The 29 scored checks and five supporting checks remain distinct. Both no-script summaries and both single-page A4 outputs retain their respective reviewed decisions.
- The focused run passed 7/7. In one full run of **116 tests (`505.136 s`)**, `test_opening_and_separate_decisions` failed in two subtests (`standard` and `expired`) because a shared tab retained `435 px` of scroll after the guided route and reload, placing the decision at `y = −270.3 px`; a fresh `1366×768` tab placed it at `y = 164.7 px`.

### Sprint 3A.3 independent review

- S3A.2-BUG-001 passed. `TC-016` permits `120 s`. At `120.5 s`, `121 s` and on the `73/181` mismatch, eligibility is denied. RC1 retains `NO-GO`.
- S3A.2-BUG-002 passed. Five conflicting instructions and independent duration, scope, role and status variants blocked the pilot.
- S3A.2-BUG-003 passed. The verifier rejects conflicting recommendation text and false capacity. Default capacity is `564 h` against `452 h` planned, leaving `112 h` in aggregate. Technical staffing remains `HOLD`.
- S3A.2-BUG-004 passed. Unknown environment gives `382/64/6 h`. Day 6 delivery at `09:00` allows `DEF-TC-04`. At `10:00` and `15:00` it is excluded, giving `322/64/66 h`.
- S3A.2-BUG-005 passed. The `D13` override to `999` fails reconciliation before refresh. All seven targets remain unchanged. Independent row totals matched the auditor in 11 workbook scenarios.

One isolated run on 24 December 2026 passed doctor, verify, **109/109 unit tests (`466.103 s`)** and both seed-42 demos. Standard RC2 changed from `HOLD` to `CONDITIONAL GO` after review; expired RC2 stayed on `HOLD`. The installed Starlette `TestClient` emitted the same `httpx` deprecation warning, and no dependencies were changed.

</details>
