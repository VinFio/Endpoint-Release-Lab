# Rehearsal & Presentation Scripts

**Document ID:** `SCR-DEMO-001` · **Updated:** Sprint 3C (aligned with `showcase/` and `showcase_expired/` guided routes)

> **Scope disclosure:** Fictional local QA demonstration with simulated device, clock, network, and organization inputs. `A6.5` human comprehension test is `PENDING REVIEW`; `A8.2` real VM validation is `DEFERRED — NOT EXECUTED`. This dashboard cannot authorize or trigger any deployment.

## 1. Two-Minute Executive Route (Decision-Makers)
1. **Launch:** Open `showcase/index.html` directly offline in Chromium/Edge/Firefox (or run `python -m lab serve` → `http://127.0.0.1:8765/`).
2. **Select `2 min · Executive`** in the Guided exploration bar (`[data-tour="2"]`).
3. **Step 1 — RC1 user impact (`NO-GO`):** Activate **View RC1 (NO-GO)**. Point to `#client-brief` (Decision, User impact, RC1 → RC2 delta, Next action & owner) and the three separate tracks (Lab QA gate `NO-GO`, Proposed pilot `NOT STARTED`, Operational staffing `HOLD`). Takeaway: *Installer exit code 0 alone cannot prove remote control survived.*
4. **Step 2 — RC1 → RC2 retest result (`53 s`):** Activate **View RC2 after review**. The view scrolls `#client-brief` into view and moves focus to the brief card so decision (`CONDITIONAL GO` in standard) and next action appear together alongside the verified `53 s` check-in (well inside the `120 s` deadline).
5. **Step 3 — 1-page print brief:** Follow **Open 1-page print brief** (`showcase/print_summary.html`) for the single-page A4 handout with the reviewed RC2 next action (requires JavaScript).
6. **Close:** Press `Escape` from any step while the interactive dashboard is open to exit the tour and restore visible keyboard focus. Use the browser's Back command to return from a separate static or print page. Emphasize that no real deployment is authorized or started.

## 2. Ten-Minute QA Manager Route (Risks, Exceptions & Staffing)
1. Start from `showcase/index.html` and select **`10 min · QA manager`** (`[data-tour="10"]`).
2. **Step 1 — Risk coverage (`Coverage` tab):** Review `RSK-001`–`RSK-008`, noting executed vs passed counts and confirming the 29-check business + UI gate excludes 3 unit checks and 2 compatibility fixtures. Switching Build (`RC1` / `RC2`) keeps the risk heading, matrix, case table, and any open drawer synchronized.
3. **Step 2 — Risk exception (`Evidence` tab):** Use **Next step →** to inspect `EXC-BUG004-RC2` (`ACCEPTED / ACTIVE` in standard, `TC-024 remains FAILED` at 19 min lag vs 15 min objective).
4. **Step 3 — Staffing what-if (`Quality leadership` tab):** Use **Next step →** to confirm the official snapshot (derived dynamically, e.g., `1-day forecast (HOLD, 70 h gap)` by default or `2-day` / `76 h` after a two-day refresh) and simulate `0 / 1 / 2` absent days (`570 / 564 / 558 h` capacity, `64 / 70 / 76 h` gaps, all `HOLD`) without altering the official forecast, workbook, or pinned QA verdict.
5. **Step 4 — No-script static summary:** Use **Next step →** (or the overview link) to open `showcase/static_summary.html` for offline, script-free review. Use the browser's Back command to return to the dashboard.
6. **Backtracking & exit:** **← Previous step** returns across tabs. Pressing `Escape` on a secondary tab while the interactive dashboard is open exits the tour and returns visible focus to that tab button. Use the browser's Back command to return from a separate static or print page.

## 3. Twenty-Minute Technical Engineer Route (Changed Checks, Evidence & RCAs)
1. Start from `showcase/index.html` and select **`20 min · Engineer`** (`[data-tour="20"]`).
2. **Step 1 — Matched checks (`What changed` tab):** Compare RC1 vs RC2 (`TC-003` `53 s`, `TC-021` unique ID, `TC-005` rollback, `TC-024` 19 min lag) and separate `186 s / 52 s` compatibility fixtures. Use **Inspect** on `TC-021` to jump directly to `BUG-002` identity evidence without altering the active Coverage build.
3. **Step 2 — Defects & RCAs (`Evidence` tab):** Inspect the 4 unique RC1 defects (`BUG-001`–`BUG-004`) and 2 RCAs (`RCA-001`, `RCA-003`) including rejected competing hypotheses and linked retest cases.
4. **Step 3 — 9-step traceability chain (`Evidence` tab):** Walk `REQ-003 ↔ RSK-002 ↔ TC-003 ↔ ENV-02 ↔ BUG-001 ↔ RCA-001 ↔ RC2 retest ↔ REC-*` forward and backward.
5. **Step 4 — Full coverage inventory (`Coverage` tab):** Filter all 34 defined checks by OS, network, operation, and classification while the official gate remains pinned.
6. **Optional CLI checks (outside presentation loop):** `python -B -m lab doctor`, `python -B -m lab verify`, and `verification/vm-validation-plan.md` for the Phase 8 boundary.

## 4. Expired Risk-Acceptance Scenario (`showcase_expired/`)
Use the pre-built expired bundle to show how exception validity changes the decision when the technical result is the same. In both `standard` and `expired`, RC2 completes all **29 scored checks** and passes **28**; **`TC-024` still fails** at `19 min` against the `15 min` objective. The **five supporting checks** (`3` unit checks and `2` compatibility fixtures) remain separate from the gate. Before risk review, RC2 is `HOLD` in both scenarios. After risk review, the active exception permits `CONDITIONAL GO` in `standard`, while the expired exception leaves `HOLD` in `expired`:
- Interactive view: `showcase_expired/index.html` — RC1 `NO-GO` (`17/29`) → RC2 before review `HOLD` (`28/29`) → RC2 after review **`HOLD`** (`28/29`, expired exception `EXC-BUG004-RC2`, `EXPIRED / NOT ACTIVE`). All `2 / 10 / 20 min` routes work identically.
- No-JavaScript summary: `showcase_expired/static_summary.html` (`HOLD`, `53 s` delta, staffing `HOLD`).
- One-page A4 print brief: `showcase_expired/print_summary.html` (`HOLD` with reviewed RC2 next action; requires JavaScript).

## 5. Offline & Server-Unavailable Fallback (Existing Files Only)
No server, network, or external assets are required:
1. **Interactive offline dashboard:** Open `showcase/index.html` (or `showcase_expired/index.html`) directly via `file://` (loads embedded `data/showcase_bundle.js`).
2. **JavaScript disabled:** Both `index.html` files hide the loading banner via `<noscript>` and surface direct links to `static_summary.html` and `print_summary.html`.
3. **Zero-JavaScript summary:** Open `showcase/static_summary.html` (or `showcase_expired/static_summary.html`).
4. **One-page printable briefing:** Open `showcase/print_summary.html` (or `showcase_expired/print_summary.html`) and print to A4 PDF (requires JavaScript; redirects to `static_summary.html` when JavaScript is disabled).
