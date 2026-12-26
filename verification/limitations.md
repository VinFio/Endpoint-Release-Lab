# Known Limitations, Disclosures & Prerequisites

**Document ID:** `VER-LIM-002`

## 1. Simulation Scope Limitations
- **No real OS installers or services:** Upgrade, restart, pending reboot, disk shortage, package signature checks, and rollback run against a deterministic Python state machine and loopback FastAPI service.
- **No real authenticated proxy appliance:** HTTP 407 proxy rejection is simulated in the endpoint agent/API path.
- **No real VM execution (`A8.2`):** Real VM validation is **`DEFERRED — NOT EXECUTED`**. `verification/vm-validation-plan.md` describes future work only.
- **Context-only fleet size:** The 10,000-endpoint fleet represents fictional enterprise context. A simulated failure on `ENV-02` cannot statistically estimate real fleet failure rate.
- **Automated accessibility boundary:** Offline Chromium checks verify layout, keyboard order, sampled contrast, no-JavaScript fallback, and A4 print output, but cannot certify full accessibility (such as screen readers, zoom/reflow, or forced colors).

## 2. Prerequisites by Task
The original development environment used Windows 11, 64-bit Python `3.13.5`, Windows PowerShell `5.1`, desktop Microsoft Excel `16.0` (COM automation), and Playwright Chromium `149.0.7827.55`. **A clean-environment installation, Linux, and macOS remain unverified.**

| Task | Required prerequisites |
| --- | --- |
| View saved dashboards (`file://`) | Modern local browser only (no Python, server, or Excel; `static_summary.html` requires no JavaScript) |
| Serve dashboards over HTTP (`python -B -m lab serve [--expired]`) | Python and the packages in `requirements.txt` (generic static HTTP servers lack the API routes used for bundles and downloads) |
| Generate scenarios, run `lab verify`, or run browser checks | Python packages and Playwright Chromium (`python -m playwright install chromium`) |
| Run the full regression suite (`unittest`) | Windows PowerShell and desktop Excel COM automation in addition to Python and Playwright Chromium (`test_sprint3a_1_remediation.py`, `test_sprint3a_2_remediation.py`, and `test_sprint3a_3_remediation.py` invoke PowerShell/Excel COM) |
| Rebuild or natively recalculate `capacity_plan.xlsx` | Windows PowerShell and desktop Excel COM automation |

## 3. Local Tool Notes
- **`pytest` is optional / not required:** The regression suite uses Python stdlib `unittest`, and `lab/runner.py` emits standard `junit.xml` directly.
- **Excel recalculation:** LibreOffice is not used. The original workbook values were recalculated and cached using desktop Microsoft Excel `16.0` COM on Windows (`governance/workbook_verification.json`). Identifying metadata was sanitized on export without altering worksheet XML, formulas, or cached values.
- **Starlette deprecation warning:** `TestClient` emits a benign `StarletteDeprecationWarning` noting `httpx2` as a future replacement for `httpx`. Zero functional impact.
- **Intermittent Windows file lock (Sprint 3C history):** The original Sprint 3C full suite recorded 129/130 passes with one `WinError 32` cleanup error. Resource teardown and bounded sharing-violation retries were added to `lab/ui_check.py`, and the targeted retest passed. The external process responsible for the original lock remains unknown.

## 4. Governance & Evaluation Limitations
- **Independent comprehension testing (`A6.5`):** **`PENDING REVIEW`**. No independent human session has taken place yet. `verification/comprehension_review.md` defines the pending four-question review protocol; any response, elapsed time, feedback, and resulting change will be recorded privately.
- **No real approvals or deployments:** All roles, risk acceptances (`EXC-BUG004-RC2`), and pilot proposals are fictional local artifacts.
- **Print and offline navigation:** `print_summary.html` requires JavaScript and offers a manual link to `static_summary.html` (no automatic redirect) when scripts are disabled. `Escape` exits guided routes inside the interactive dashboard; use the browser's Back button to return from separate static or print pages.
- **Public presentation vs formal records:** Reader-facing views (`README.md`, dashboards, static and print summaries, and screenshots) state limitations in plain language without internal acceptance IDs. Formal acceptance statuses (`A6.5 PENDING REVIEW`, `A8.2 DEFERRED — NOT EXECUTED`) remain tracked in [`acceptance.md`](acceptance.md), [`comprehension_review.md`](comprehension_review.md), and [`vm-validation-plan.md`](vm-validation-plan.md).
- **Candidate verifier report path:** `python -B -m lab verify` checks active runs, both browser views, traceability, privacy boundaries, and workbook binding, writing its output to `verification/verification_report.json`. Historical sprint matrices and candidate verification outputs are tracked separately.

## 5. AI Assistance Disclosure
This project was implemented with AI assistance under human-directed QA architecture, requirements, and verification boundaries. Every reported test outcome, screenshot, run manifest, and checksum reflects actual local executions inside the lab.
