# UI Visual & Responsive Review (A6.4)

**Document ID:** `VER-UI-001` · **Tool:** Playwright `1.61.0` + locally cached Chromium (`tests/test_phase6_ui.py`)

## Captured Viewports & Artifacts (Historical Sprint 3A/3B Review)

*Historical screenshot folders from early internal sprints are excluded from this public export. Current curated screenshots are stored in `assets/`.*

| Viewport / State | Historical State | Review Result |
| --- | --- | --- |
| `1366 × 768` RC1 (`NO-GO`) | RC1 landing view | **PASS** — Full recommendation, `"Pause the upgrade."`, open-ended `"No signal by 120 s"` SVG, metrics with denominators, tour controls, and simulation pill fit above the fold without scrolling |
| `1366 × 768` RC2 Before Review (`HOLD`) | RC2 pre-review view | **PASS** — Amber badge, `"The fix works. One risk remains."`, actual simulator-measured `53 s` check-in |
| `1366 × 768` RC2 After Review (`CONDITIONAL GO`) | RC2 post-review view | **PASS** — Teal badge, `"Recommend a limited pilot."`, unchanged `53 s` check-in, clear `(PILOT ONLY — NOT STARTED)` label |
| `1366 × 768` Evidence view | Evidence traceability view | **PASS** — 9-step forward/reverse traceability chain readable and interactive |
| `1440 × 900` RC1 | Wide desktop RC1 view | **PASS** — Balanced framing, zero horizontal overflow |
| `768 × 1024` RC1 | Tablet RC1 view | **PASS** — Hero stacks cleanly, zero horizontal overflow |
| `390 × 844` RC1 | Mobile RC1 view | **PASS** — Single-column mobile layout, readable buttons/metrics, zero horizontal overflow |
| Print preview (`print_summary.html`) | One-page A4 briefing | **PASS** — Fits cleanly on one printable executive briefing page after margin polish |
| Unavailable / error state | Error fallback view | **PASS** — All stale success UI hidden, clear rust error banner + recovery command shown |

## Annotated Findings & Applied Fixes

1. **Leading middle-dot wrap on `#hero-date` (fixed):** On `CONDITIONAL GO` at `1366 × 768`, the UTC timestamp wrapped onto a second line with a leading `·`. Removed the leading dot in `showcase/app.js` and relied on clean flex `gap`.
2. **Tight top print margin in `print_summary.html` (fixed):** Updated `@media print { body { padding: 14px 18px; } }` so the printed headline has balanced whitespace.
3. **Scroll position after mobile Reset (fixed):** Added `window.scrollTo(0, 0)` to `#btn-tour-reset` in `showcase/app.js`. Note: CSS `scroll-behavior: smooth` means instant headless screenshots immediately post-click may capture mid-scroll; layout width and controls verified zero overflow programmatically.
4. **Error-state header nav & XSS hardening (fixed):** Escaped dynamic fields inside `print_summary.html` via `esc()` helper (matching `app.js` `textContent` construction).

---

## Sprint 3C — Offline Technical Acceptance & Presentation Readiness

**Date:** 2026-12-25 · **Review stage:** Sprint 3C offline technical review (following the accepted Sprint 3B baseline; recorded in private development history)  
**Tool & method:** Locally installed Playwright + headless Chromium (`offline=True`, `reduced_motion="reduce"`, zero HTTP/HTTPS requests, zero page errors), executed via `tests/test_mandate_current.py` and a read-only offline measurement script against `file://` URLs for both committed bundles.  
**Scope boundary:** Automated offline technical checks only. **Automated checks alone cannot certify full accessibility.** Human comprehension (`A6.5`) remains `PENDING REVIEW`; real VM validation (`A8.2`) remains `DEFERRED — NOT EXECUTED`.

### 1. Scenarios & Four-Viewport Responsive Matrix

| Scenario | Bundle | Viewports Verified | Stage Decisions | Check-in Chart (`svg-desc`) | Clipping / Horizontal Overflow | Console / Remote Requests |
| --- | --- | --- | --- | --- | --- | --- |
| **Standard** | `showcase/` | `1366×768`, `1440×900`, `768×1024`, `390×844` | RC1 `NO-GO` → RC2 before `HOLD` → RC2 after `CONDITIONAL GO` | RC1 references `120` s deadline; RC2 references `53` s | `0 px` overflow across all 5 tabs & 4 viewports; 0 clipped `#client-brief` tiles/tracks | `0` page errors, `0` HTTP(S) requests |
| **Expired** | `showcase_expired/` | `1366×768`, `1440×900`, `768×1024`, `390×844` | RC1 `NO-GO` → RC2 before `HOLD` → RC2 after `HOLD` | RC1 references `120` s deadline; RC2 references `53` s | `0 px` overflow across all 5 tabs & 4 viewports; 0 clipped `#client-brief` tiles/tracks | `0` page errors, `0` HTTP(S) requests |

Across all stages and viewports in both scenarios, the three decision tracks remained visibly separate: Lab QA gate (stage decision), Proposed pilot (`NOT STARTED`, 100 devices / 60 min, no fleet extrapolation), and Operational staffing (`HOLD`).

### 2. Keyboard Order, Skip Link, Named Controls & Guided Routes

- **First `Tab` skip link:** Reveals visible `Skip to main content` link (`left: 12px; top: 5px`) with high-contrast text (`13.96:1`) and mint focus outline (`#77d8bc` vs `#112f40` header = `8.20:1`). Pressing `Enter` moves focus directly to `<main id="main-content" tabindex="-1">`, bypassing header and tab navigation.
- **Tablist keyboard order:** Second `Tab` lands on `#tab-brief`; `ArrowRight` cycles `brief` → `changes` → `coverage` → `leadership` → `evidence` → `brief`. Each tab exposes `aria-selected="true"`, non-empty label, and `aria-controls="view-<name>"`; each panel is uniquely visible with matching `aria-labelledby="tab-<name>"`.
- **Unnamed controls audit:** `0` unnamed `button`, `combobox`, or `tab` controls across all 5 tabs × 4 viewports in both scenarios.
- **Chart text alternative:** `#checkin-svg` exposes `role="img"`, `aria-labelledby` referencing `svg-title` (`First valid check-in after upgrade`) and `svg-desc` (includes `120` s for RC1 and `53` s for RC2).
- **Guided routes (`2 min` / `10 min` / `20 min`):**
  - `2 min` (3 steps): opens `view-brief`; `Escape` restores `:focus-visible` to trigger `[data-tour="2"]`.
  - `10 min` (4 steps): opens `view-coverage`, `Next step` → `view-evidence`, `Previous step` → `view-coverage`, step 4 navigates to `static_summary.html`; `Escape` on secondary tab restores `:focus-visible` to active visible tab `#tab-coverage`.
  - `20 min` (4 steps): opens `view-changes`; `Escape` on secondary tab restores `:focus-visible` to active visible tab `#tab-changes`.
  - Cross-tab `Escape` behavior is identical across both `standard` and `expired` bundles.

### 3. Measured Contrast Ratios (WCAG Luminance Formula)

| Sampled Surface / Element | Standard (`showcase`) | Expired (`showcase_expired`) | Threshold | Result |
| --- | --- | --- | --- | --- |
| Minimum across sampled critical small text | **`6.04:1`** | **`6.20:1`** | `≥ 4.5:1` | **PASS** |
| `#pinned-badge` / `#track-qa-badge` (RC1 / before / after) | `6.20 / 6.39 / 6.04:1` | `6.20 / 6.39 / 6.39:1` | `≥ 4.5:1` | **PASS** |
| `#track-pilot-badge` | `11.69:1` | `11.69:1` | `≥ 4.5:1` | **PASS** |
| `#track-staffing-badge` | `6.39:1` | `6.39:1` | `≥ 4.5:1` | **PASS** |
| `#brief-impact-text` / `#brief-next-text` | `13.44:1` | `13.44:1` | `≥ 4.5:1` | **PASS** |
| `#hero-reason` / `#hero-action` / `.stage-btn[aria-pressed=true]` | `8.42 / 13.96 / 13.96:1` | `8.42 / 13.96 / 13.96:1` | `≥ 4.5:1` | **PASS** |
| `.brand-sub` / `.disclosure-pill` / muted label / overline / tour trigger | `9.87 / 8.38 / 6.79 / 6.79 / 12.45:1` | `9.87 / 8.38 / 6.79 / 6.79 / 12.45:1` | `≥ 4.5:1` | **PASS** |
| Skip link text (`#112f40` on `#ffffff`) | `13.96:1` | `13.96:1` | `≥ 4.5:1` | **PASS** |
| Skip link focus outline (`#77d8bc` vs `#112f40` header) | `8.20:1` | `8.20:1` | `≥ 3.0:1` | **PASS** |
| Tab focus indicator (all 5 tabs × 4 viewports) | `4.50:1` | `4.50:1` | `≥ 3.0:1` | **PASS** |

*Note on sampling:* Contrast checks resolve solid ancestor backgrounds in Chromium for the sampled interactive controls and small-text elements listed above. This does not replace screen-reader testing, zoom/reflow testing at 400%, forced-colors mode, or human usability evaluation.

### 4. Offline No-JavaScript Fallback & A4 Print Output

- **JavaScript disabled (`java_script_enabled=False`):**
  - Both `showcase/index.html` and `showcase_expired/index.html` hide `#loading-state` (via `<noscript><style>`) and display a readable `<noscript>` card with direct links to `static_summary.html` and `print_summary.html`.
  - Pressing `Enter` on `Open static accessible summary (no JavaScript)` opens the matching `static_summary.html` (`CONDITIONAL GO` for standard, `HOLD` for expired, staffing `HOLD`, `#static-delta` containing `53 s`) with `0 px` horizontal overflow at `1366×768`, `1440×900`, `768×1024`, and `390×844`.
- **A4 print output (`print_summary.html`, `media="print"`):**
  - **Standard:** badge `CONDITIONAL GO`, `1` PDF page, `MediaBox` `594.96 × 841.92 pt` (A4), reviewed RC2 `next_action` present verbatim in `#print-next`.
  - **Expired:** badge `HOLD`, `1` PDF page, `MediaBox` `594.96 × 841.92 pt` (A4), reviewed RC2 `next_action` present verbatim in `#print-next`.

### 5. Sprint 3C Fixes Applied (Identical in Both Bundles)

1. **Skip link visibility & target (`index.html`, `styles.css`):** Replaced permanently clipped `.sr-only` with `.skip-link` revealed on `:focus`/`:focus-visible` inside the dark header (`13.96:1` text, `8.20:1` outline vs header) and added `tabindex="-1"` on `<main id="main-content">` so `Enter` bypasses navigation.
2. **Cross-tab tour `Escape` focus recovery (`app.js`):** Updated `exitTour(true)` so exiting a tour from a secondary tab focuses the visible active tab button (`#tab-<view>`) instead of attempting to focus the hidden `.tour-trigger` inside `#view-brief`. Preserved Sprint 3B behavior of focusing the route trigger when on the `brief` tab.
3. **No-JavaScript fallback (`index.html`):** Added `<noscript><style>#loading-state { display: none !important; }</style></noscript>` in `<head>` plus a `<noscript>` panel in `<main>` linking directly to `static_summary.html` and `print_summary.html`.

### 6. Residual Limits

- Automated offline Chromium checks do **not** certify full WCAG conformance, screen-reader announcements, OS high-contrast/forced-colors modes, or human comprehension.
- `A6.5` (independent human 4-question walkthrough + timing) remains `PENDING REVIEW` — see `verification/comprehension_review.md`.
- `A8.2` (real VM validation) remains `DEFERRED — NOT EXECUTED`.
- Pre-existing simulated disclosures apply: fictional organization, synthetic network/clock/device evidence, and `10,000`-device fleet cited as context only.

---

## Portfolio Presentation Update (2026-12-26)

**Scope:** Presentation update across `showcase/`, `showcase_expired/`, `print_summary.html`, `static_summary.html` (generated via `lab/bundle.py`), and curated `assets/` PNGs. All historical Sprint 3A/3B/3C observations above remain dated and separate.

### Measured Results (Offline Chromium, Zero Remote Requests, Zero Page Errors)

| Check | Standard (`showcase/`) | Expired (`showcase_expired/`) |
| --- | --- | --- |
| Opening `2 min · Executive` button position (`1366×768`) | `y = 156.7 px` (bottom `186.9 px`) | `y = 156.7 px` (bottom `186.9 px`) |
| Opening `2 min · Executive` button position (`390×844`) | `y = 351.9 px` (bottom `382.1 px`) | `y = 351.9 px` (bottom `382.1 px`) |
| Horizontal overflow across 5 tabs × 4 viewports (`1366×768`, `1440×900`, `768×1024`, `390×844`) | `0 px` | `0 px` |
| Minimum sampled text contrast (`test_mandate_current.py`) | `6.04:1` (`≥ 4.5:1`) | `6.20:1` (`≥ 4.5:1`) |
| Minimum tab focus contrast (`test_mandate_current.py`) | `4.50:1` (`≥ 3.0:1`) | `4.50:1` (`≥ 3.0:1`) |
| First QA card (`#track-qa-text`) completed vs passed | `29/29 completed · 17/29 passed` (RC1) / `28/29 passed` (RC2) | `29/29 completed · 17/29 passed` (RC1) / `28/29 passed` (RC2) |
| Coverage scope label (RC1 selected, RC2 pinned) | Explicitly names `2.1.0-rc1`, `22 pass` (incl. 5 supporting), and pinned RC2 `CONDITIONAL GO` | Explicitly names `2.1.0-rc1`, `22 pass` (incl. 5 supporting), and pinned RC2 `HOLD` |
| Planning timeline Day 5 note | Distinguishes conditional proposal from actual `HOLD → CONDITIONAL GO` outcome | Distinguishes conditional proposal from actual `HOLD → HOLD` outcome |
| One-page A4 PDF (`print_summary.html`, JS enabled) | `1` page (`CONDITIONAL GO`), legend clarifies completed vs passed | `1` page (`HOLD`), legend clarifies completed vs passed |
| `print_summary.html` with JS disabled | Manual link to `static_summary.html`, no automatic redirect | Manual link to `static_summary.html`, no automatic redirect |
| Error/unavailable recovery text | Scenario-aware guidance (lists both commands; highlights expired on `showcase_expired`) | Explicitly directs `--scenario expired` |
| Reader-facing internal review codes (DOM, expanded details, footer, static, print, Day 5 timeline) | `0` found | `0` found |

### Re-captured Curated Screenshots (`assets/`, `IDAT`/`IEND`/`IHDR` chunks only)

- `assets/release-decision.png` (`1366×898`) — Opening reviewed RC2 view through the full four-card metric strip, showing compact guided routes, `29/29 completed · 28/29 passed`, `53 s` check-in, `NOT STARTED` pilot, and `HOLD` staffing.
- `assets/briefing-a4.png` (`1230×1278`) — Trimmed one-page A4 executive briefing with completion-vs-pass legend, active exception, staffing `HOLD`, and plain-language footer.
- `assets/staffing.png` (`1366×1026`) — Quality leadership metrics (expanded labels), 452-hour plan, `HOLD (-70 h)` summary, and interactive what-if absence preview.
- `assets/mobile-exception.png` (`390×951`) — Sticky route breadcrumb with focus on **Next step →** and complete unclipped `EXC-BUG004-RC2` card including pilot controls.
- `assets/mobile-fallback.png` (`390×620`) — Mobile JavaScript-disabled fallback trimmed to header, manual links card, and plain-language footer.

### Residual Boundaries

- Automated offline Chromium checks do **not** certify full WCAG conformance, screen readers, 400% zoom/reflow, or OS forced-colors modes.
- `A6.5` (independent human comprehension review) remains `PENDING REVIEW`; `A8.2` (real VM validation) remains `DEFERRED — NOT EXECUTED`.

---

## Final Portfolio Polish Update (2026-12-26)

**Scope:** Editorial clarification across `README.md`, `KNOWN_LIMITS.md`, `scripts/demo_scripts.md`, `verification/evidence_index.md`, `showcase/`, `showcase_expired/`, `lab/bundle.py` (`render_static_summary_html`), and three refreshed screenshots in `assets/`. Earlier Sprint 3A/3B/3C and portfolio captures above remain dated separately.

### Current Curated Screenshots (`assets/`, `IDAT`/`IEND`/`IHDR` chunks only)

- **Refreshed in this update:**
  - `assets/release-decision.png` (`1366×895`) — Reviewed RC2 decision with the updated `RC1 → RC2 DELTA` tile separating proxy check-in (`TC-003`, `ENV-02`, `53 s`) from direct-connection inventory freshness (`TC-024`, `ENV-01`, `19 min vs 15 min target`), through the full four-card metric strip.
  - `assets/briefing-a4.png` (`1230×1260`, 1 A4 PDF page) — One-page briefing distinguishing `ENV-02` proxy and `ENV-01` direct profiles in the comparison header and row labels, with simulation, real-device, deployment, and AI disclosures in the footer.
  - `assets/mobile-fallback.png` (`390×597`) — Mobile JavaScript-disabled fallback with concise simulation, real-device, deployment, and AI disclosures in the footer.
- **Unchanged from the previous portfolio update:**
  - `assets/staffing.png` (`1366×1026`)
  - `assets/mobile-exception.png` (`390×951`)

### Residual Boundaries

- Automated offline Chromium checks do **not** certify full WCAG conformance, screen readers, 400% zoom/reflow, or OS forced-colors modes.
- Formal acceptance statuses remain unchanged in `verification/acceptance.md`: `A6.5` (`PENDING REVIEW`) and `A8.2` (`DEFERRED — NOT EXECUTED`).
