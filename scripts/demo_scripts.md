# Reader's Guide to the Offline Walkthroughs

**Document ID:** `SCR-DEMO-001`

This guide walks through both saved scenarios — **standard** (`showcase/`) and **expired exception** (`showcase_expired/`) — using plain offline files. Viewing saved dashboards requires a local browser only, with no Python, server, or Excel. All devices, clocks, network responses, organizations, and approvals are simulated.

## 1. Two-Minute Executive Route (Decision to Action)

Open `showcase/index.html` and select **2 min · Executive** in the **Guided routes** bar near the top of the page.

1. **First build (2.1.0-rc1 · `NO-GO`):** Select **View RC1 (NO-GO)**. A Windows 11 device behind an authenticated proxy (`TC-003`, `ENV-02`) stopped checking in after the installer reported success (`29/29` completed, `17/29` passed, 12 failed). General rollout pauses.
2. **After risk review (2.1.0-rc2 · `CONDITIONAL GO` in standard):** Select **View RC2 after review**. Proxy check-in (`TC-003`, `ENV-02`) recovered at **53 seconds** (120 s limit). In a separate direct-connection check (`TC-024`, `ENV-01`), inventory freshness remained failed at 19 min vs 15 min objective (the 20-minute pilot stop bound is separate from the 15-minute objective). RC2 completed `29/29` and passed `28/29`. An active time-limited exception covers the remaining risk for a **proposed 100-device, 60-minute pilot** that has **not started**.
3. **One-page printable briefing:** Select **Open 1-page print brief** to open `print_summary.html` for a one-page A4 handout. One-page printing requires JavaScript.

Inside the interactive dashboard, press `Escape` to exit a guided route and restore keyboard focus. On separate documents such as the print or static summaries, use the browser's Back button to return.

## 2. Ten-Minute QA Manager Route (Risk Coverage, Exceptions & Staffing)

Open `showcase/index.html` and select **10 min · QA manager**.

1. **Risk coverage (`Coverage` tab):** Review all eight risks (`RSK-001` through `RSK-008`). Executed counts are distinct from passed counts, and the 29-check business and UI gate excludes 3 rule unit checks and 2 compatibility fixtures. Switching the Build selector updates the Coverage heading, table, and scope label without changing the pinned official gate.
2. **Risk exception (`Evidence` tab):** Use **Next step →** to inspect `EXC-BUG004-RC2` (`ACCEPTED / ACTIVE` in standard; `EXPIRED / NOT ACTIVE` in expired). Note that **`TC-024` remains FAILED** regardless of exception status.
3. **Staffing capacity preview (`Quality leadership` tab):** Compare the official 1-day-absence forecast (`564 h` capacity, `+112 h` aggregate margin, `114/184 h` technical QA pool, `−70 h` shortfall, `HOLD`) with `0 / 1 / 2` absent days (`570 / 564 / 558 h` capacity, `64 / 70 / 76 h` technical shortfall). The what-if preview never alters the official forecast, workbook, or pinned QA decision.
4. **No-script static summary:** Advance to open `static_summary.html` for a self-contained offline summary that works with JavaScript disabled.

Use **← Previous step** to backtrack across tabs. Press `Escape` inside the interactive dashboard to exit the route; use the browser's Back button to return from separate documents.

## 3. Twenty-Minute Engineer Route (Changed Checks, RCAs & Traceability)

Open `showcase/index.html` and select **20 min · Engineer**.

1. **Matched comparison (`What changed` tab):** Compare RC1 vs RC2 across `TC-003` (`ENV-02` authenticated proxy, 53 s check-in), `TC-021` (unique device ID), `TC-005` (verified rollback), and `TC-024` (`ENV-01` direct connection, 19 min inventory lag). Legacy compatibility fixtures (`186 s` / `52 s`) remain separate. Select **Inspect** next to any row to jump to its defect or trace evidence without altering your active Coverage build.
2. **Defects and root-cause analyses (`Evidence` tab):** Review the four unique RC1 defects (`BUG-001`–`BUG-004`) and two root-cause analyses (`RCA-001`, `RCA-003`), including rejected hypotheses tied to observations and linked retest checks.
3. **End-to-end traceability (`Evidence` tab):** Walk the nine-step chain forward and backward from `REQ-003` through `RSK-002`, `TC-003`, `ENV-02`, `BUG-001`, `RCA-001`, RC2 retest, and the final recommendation record.
4. **Full inventory (`Coverage` tab):** Filter all 34 defined checks by OS, network, operation, and classification. The header label always names the selected build and filter scope separately from the pinned decision.

## 4. Comparing Standard vs Expired Scenarios

In **both** scenarios, RC2 completes **29/29** gate checks and passes **28/29** (proxy check-in `TC-003` / `ENV-02` passes at 53 s; direct-connection inventory `TC-024` / `ENV-01` remains failed at 19 min vs 15 min objective), and the five supporting checks stay outside the gate. Before risk review, RC2 is **`HOLD`** in both scenarios. Only the exception validity differs after review:

| Surface | Standard (`showcase/`) | Expired (`showcase_expired/`) |
| --- | --- | --- |
| Interactive dashboard (`index.html`) | RC2 after review: **`CONDITIONAL GO`** (`EXC-BUG004-RC2` active) | RC2 after review: **`HOLD`** (`EXC-BUG004-RC2` expired) |
| Static no-script summary (`static_summary.html`) | **`CONDITIONAL GO`**, 53 s delta, staffing **`HOLD`** | **`HOLD`**, 53 s delta, staffing **`HOLD`** |
| One-page A4 print brief (`print_summary.html`) | **`CONDITIONAL GO`** with next action (requires JavaScript) | **`HOLD`** with next action (requires JavaScript) |

All three guided routes (`2 / 10 / 20 min`) work identically in both directories. Note that review timestamps reflect simulated scenario time, independent of your computer clock.

## 5. Offline & JavaScript-Disabled Paths

- **Interactive offline view:** Open `showcase/index.html` or `showcase_expired/index.html` directly from disk (keep the entire extracted repository folder together so scripts, data, and `runs/` links resolve).
- **JavaScript disabled:** Both `index.html` files hide the loading notice and display manual links to `static_summary.html` and `print_summary.html`.
- **Static no-script summary:** Open `showcase/static_summary.html` or `showcase_expired/static_summary.html` directly.
- **One-page print summary:** One-page printing requires JavaScript. If it is disabled, `print_summary.html` displays an explanation and a link to `static_summary.html` that you must select manually (there is no automatic redirect).
- **Optional local HTTP server / CLI checks:** See [README.md](../README.md) and [verification/limitations.md](../verification/limitations.md) for `lab serve`, `lab verify`, and platform prerequisites.
