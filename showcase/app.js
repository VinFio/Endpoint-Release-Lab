/* Endpoint Release Readiness Briefing — Client UI (zero remote assets) */
(() => {
  "use strict";

  const state = {
    bundle: null,
    view: "brief",
    stage: 0,       // 0: RC1, 1: RC2 before risk review, 2: RC2 after risk review
    rc2Mode: "after",
    traceIndex: 0,
    filters: { build: "rc1", os: "all", net: "all", op: "all", cls: "all" },
    selectedCell: null,
    inspectedDefectId: null,
    activeTour: null, // null | "2" | "10" | "20"
    tourStep: 0,
    absenceDays: 1,
    tourClicks: 0,
  };

  const $ = (id) => document.getElementById(id);

  function el(tag, attrs = {}, text = "") {
    const node = document.createElement(tag);
    Object.entries(attrs).forEach(([k, v]) => {
      if (k === "className") node.className = v;
      else if (k === "dataset") Object.assign(node.dataset, v);
      else node.setAttribute(k, String(v));
    });
    if (text !== "") node.textContent = text;
    return node;
  }

  function clear(node) {
    while (node.firstChild) node.removeChild(node.firstChild);
  }

  function badgeClass(rec) {
    const v = String(rec || "").toUpperCase();
    if (v === "NO-GO" || v === "FAILED" || v === "FAIL") return "badge badge-nogo";
    if (v === "HOLD" || v === "BLOCKED" || v === "GAP" || v === "EXPIRED") return "badge badge-hold";
    if (v === "CONDITIONAL GO" || v === "GO" || v === "PASSED" || v === "PASS" || v === "COVERED" || v === "ACTIVE") return "badge badge-cond";
    return "badge badge-neutral";
  }

  function formatDisplayDate(iso) {
    if (!iso || typeof iso !== "string") return "Review date missing";
    return iso.replace("T", " ").replace("Z", " UTC");
  }

  function currentAssessment() {
    const b = state.bundle;
    if (state.stage === 0) return b.runs.rc1.assessment;
    if (state.stage === 1) return b.runs.rc2.assessment_before_review;
    return b.runs.rc2.assessment_after_review;
  }

  function currentRun() {
    return state.stage === 0 ? state.bundle.runs.rc1 : state.bundle.runs.rc2;
  }

  function getTc003DeltaText() {
    const mc = Array.isArray(state.bundle.matched_comparison) ? state.bundle.matched_comparison : [];
    const tc3 = mc.find((r) => r.case_id === "TC-003");
    if (tc3) {
      const r1 = tc3.rc1_first_checkin_seconds == null ? "no signal by 120 s" : `${tc3.rc1_first_checkin_seconds} s`;
      const r2 = tc3.rc2_first_checkin_seconds == null ? "no signal by 120 s" : `${tc3.rc2_first_checkin_seconds} s`;
      return `RC1 (${r1}) → RC2 (${r2}) on Windows 11 proxy check-in (TC-003, ENV-02; 120 s limit).`;
    }
    const r1Res = state.bundle.runs.rc1.results.find((r) => r.case_id === "TC-003");
    const r2Res = state.bundle.runs.rc2.results.find((r) => r.case_id === "TC-003");
    const t1 = r1Res && r1Res.first_checkin_seconds != null ? `${r1Res.first_checkin_seconds} s` : "no signal by 120 s";
    const t2 = r2Res && r2Res.first_checkin_seconds != null ? `${r2Res.first_checkin_seconds} s` : "no signal by 120 s";
    return `RC1 (${t1}) → RC2 (${t2}) on Windows 11 proxy check-in (TC-003, ENV-02; 120 s limit).`;
  }

  function scenarioDisplayLabel() {
    const lbl = state.bundle && state.bundle.scenario_label;
    return lbl === "expired_scenario" ? "Expired exception scenario" : "Standard scenario";
  }

  function renderHeader() {
    const a = currentAssessment();
    document.body.dataset.rec = String(a.recommendation || "").toUpperCase();
    $("pinned-badge").textContent = a.recommendation;
    $("pinned-build").textContent = `· ${a.build} (${a.snapshot_label}) · ${scenarioDisplayLabel()}`;
    const staleEl = $("stale-banner");
    const currency = a.evidence_currency || "invalid";
    if (currency !== "fresh") {
      staleEl.textContent =
        `Evidence freshness alert: assessment status is "${currency}". ` +
        `Review timestamp: ${a.review_time_utc || "missing"}.`;
      staleEl.classList.remove("hidden");
    } else {
      staleEl.classList.add("hidden");
    }
  }

  function renderClientBrief() {
    const a = currentAssessment();
    const b = state.bundle;
    const s = (b.governance && b.governance.staffing_snapshot) || {};
    const rec = String(a.recommendation || "UNAVAILABLE");
    const m = a.metrics || {};

    // Decision tile
    const decBox = $("brief-decision-text");
    clear(decBox);
    decBox.append(el("span", { className: badgeClass(rec), style: "margin-right:6px;" }, rec));
    decBox.append(el("strong", {}, `${a.build}`));
    decBox.append(el("div", { className: "muted", style: "margin-top:2px;" }, `${a.snapshot_label || ""} · ${scenarioDisplayLabel()}`));

    // User impact tile (plain English, derived from evaluator summary)
    const impText = state.stage === 0
      ? "Devices behind a company proxy can lose remote contact after upgrade while looking installed."
      : (a.plain_summary || "See release assessment summary below.");
    $("brief-impact-text").textContent = impText;

    // RC1 -> RC2 delta tile (always names RC1, RC2, 53 s, and separates proxy vs direct)
    const r2a = b.runs.rc2.assessment_after_review;
    const mcBrief = Array.isArray(b.matched_comparison) ? b.matched_comparison : [];
    const tc3Brief = mcBrief.find((r) => r.case_id === "TC-003");
    const tc3R1 = tc3Brief && tc3Brief.rc1_first_checkin_seconds != null ? `${tc3Brief.rc1_first_checkin_seconds} s` : "no signal by 120 s";
    const tc3R2 = tc3Brief && tc3Brief.rc2_first_checkin_seconds != null ? `${tc3Brief.rc2_first_checkin_seconds} s` : "no signal by 120 s";
    const tc24Brief = mcBrief.find((r) => r.case_id === "TC-024");
    const tc24Lag = tc24Brief && tc24Brief.rc2_inventory_lag_seconds != null ? `${Math.round(tc24Brief.rc2_inventory_lag_seconds / 60)} min` : "19 min";
    $("brief-delta-text").textContent =
      `RC1 (${tc3R1}) → RC2 (${tc3R2}) on proxy (TC-003, ENV-02). Direct inventory (TC-024, ENV-01): ${tc24Lag} vs 15 min target. Identity & rollback passed; after review: ${r2a.recommendation}.`;

    // Next action & owner tile
    const nextBox = $("brief-next-text");
    clear(nextBox);
    nextBox.append(el("strong", {}, `${a.next_owner || "Release Owner"}: `));
    nextBox.append(document.createTextNode(a.next_action || "Review assessment evidence."));

    // Three separate decision track panels (no nested data-track!)
    const qaBadge = $("track-qa-badge");
    qaBadge.textContent = rec;
    qaBadge.className = badgeClass(rec);
    const compTxt = m.completion
      ? `${m.completion.numerator != null ? m.completion.numerator : m.planned}/${m.completion.denominator != null ? m.completion.denominator : m.planned}`
      : "n/a";
    const passTxt = m.pass_rate
      ? `${m.pass_rate.numerator != null ? m.pass_rate.numerator : m.passed}/${m.pass_rate.denominator != null ? m.pass_rate.denominator : m.planned}`
      : "n/a";
    const byCls = m.by_classification || {};
    const unitCnt = byCls.rule_engine_unit ? byCls.rule_engine_unit.planned : 3;
    const fxCnt = byCls.compatibility_fixture ? byCls.compatibility_fixture.planned : 2;
    $("track-qa-text").textContent =
      `${compTxt} completed · ${passTxt} passed (${m.planned || 29}-check business + UI gate` +
      `${m.failed ? `; ${m.failed} failed` : ""}${m.blocked ? `; ${m.blocked} blocked` : ""}). ` +
      `Excludes ${unitCnt} rule unit checks & ${fxCnt} compatibility fixtures. QA verdict ≠ deployment approval.`;

    $("track-pilot-badge").textContent = "NOT STARTED";
    $("track-pilot-text").textContent =
      "Proposed 1% (100 devices), 60-minute observation with immediate stop rules and separate expansion review. " +
      "10,000-device fleet is context only — no fleet-wide inference.";

    const stStatus = s.staffing_status || "HOLD (Forecast unavailable)";
    const stBadge = $("track-staffing-badge");
    stBadge.textContent = stStatus.split(" (")[0];
    stBadge.className = badgeClass(stStatus.toUpperCase().startsWith("HOLD") ? "HOLD" : "GO");
    if (s.technical_shortfall_hours != null && s.technical_available_hours != null && s.technical_required_hours != null) {
      $("track-staffing-text").textContent =
        `${stStatus}. Tech QA ${s.technical_available_hours}/${s.technical_required_hours} h (−${s.technical_shortfall_hours} h gap). Separate from lab QA gate.`;
    } else {
      $("track-staffing-text").textContent = `${stStatus}. Staffing snapshot not loaded; separate from lab QA gate.`;
    }
  }

  function renderHero() {
    document.body.dataset.stage = String(state.stage);
    const run = currentRun();
    const a = currentAssessment();
    const tc003 = run.results.find((r) => r.case_id === "TC-003");
    const checkin = tc003 ? tc003.first_checkin_seconds : null;

    $("hero-badge").textContent = a.recommendation;
    $("hero-badge").className = badgeClass(a.recommendation);
    $("hero-build").textContent = `${a.build} · ${a.snapshot_label}`;
    $("hero-date").textContent = `Reviewed ${formatDisplayDate(a.review_time_utc)}`;
    $("hero-headline").textContent = a.headline || `Decision: ${a.recommendation}`;
    $("hero-reason").textContent = a.plain_summary || a.next_action || "";
    $("hero-owner").textContent = `Next step · ${a.next_owner || "Release Owner"}`;
    $("hero-action").textContent = a.next_action || "";

    if (checkin === null || checkin === undefined) {
      $("hero-caption").textContent =
        "No valid check-in reached the server within the 120-second limit. An installer success message alone cannot prove remote management still works.";
    } else if (Number(checkin) <= Number(state.bundle.deadline_seconds || 120)) {
      if (a.recommendation === "CONDITIONAL GO") {
        $("hero-caption").textContent =
          `Device reconnected at ${checkin} simulated seconds (within 120 s limit). Technical result is unchanged from the prior review stage; only the owner decision changed.`;
      } else if (a.recommendation === "HOLD") {
        $("hero-caption").textContent =
          `Device reconnected at ${checkin} simulated seconds (within 120 s limit). One or more governance or evidence conditions still hold the pilot.`;
      } else {
        $("hero-caption").textContent =
          `Device reconnected at ${checkin} simulated seconds (within 120 s limit).`;
      }
    } else {
      $("hero-caption").textContent =
        `Check-in arrived late at ${checkin} simulated seconds (exceeds the ${state.bundle.deadline_seconds || 120} s limit).`;
    }

    $("hero-why-summary").textContent = "Technical details & evidence";
    const why = $("hero-why-detail");
    clear(why);
    const reasonCodes = (a.reason_codes && a.reason_codes.length) ? a.reason_codes.join(", ") : "NONE";
    why.append(el("p", {}, `Run ID: ${run.run_id} · Ruleset: ${a.ruleset_id} · Evidence currency: ${a.evidence_currency} · Reason codes: ${reasonCodes}`));
    why.append(el("p", { style: "margin-top:6px;" },
      `Temporal separation — Scenario run time: ${a.run_created_at_utc || "n/a"} · Real execution time: ${a.real_executed_at_utc || "n/a"} · Governance review time: ${a.review_time_utc || "n/a"} (${a.temporal_mode || "live"}).`
    ));
    if (a.blockers && a.blockers.length) {
      const ul = el("ul", { style: "margin:8px 0 0 18px;" });
      a.blockers.slice(0, 6).forEach((blk) => ul.append(el("li", {}, blk)));
      why.append(ul);
    }
    if (a.evidence_gaps && a.evidence_gaps.length) {
      why.append(el("p", { style: "margin-top:8px;font-weight:700;" }, "Evidence / integrity gaps:"));
      const ul = el("ul", { style: "margin:4px 0 0 18px;" });
      a.evidence_gaps.forEach((g) => ul.append(el("li", {}, g)));
      why.append(ul);
    }
    if (a.pending_exceptions && a.pending_exceptions.length) {
      why.append(el("p", { style: "margin-top:8px;font-weight:700;" }, "Pending / rejected risk acceptances:"));
      const ul = el("ul", { style: "margin:4px 0 0 18px;" });
      a.pending_exceptions.forEach((pe) => ul.append(el("li", {}, pe)));
      why.append(ul);
    }
    if (a.accepted_exceptions && a.accepted_exceptions.length) {
      const exc = a.accepted_exceptions[0];
      why.append(el("p", { style: "margin-top:8px;" },
        `Active exception: ${exc.exception_id} (${exc.issue_id}, ${exc.severity}) approved ${exc.approved_at_utc}, expires ${exc.expires_at_utc}. Owner: ${exc.business_owner}. Stop rule: ${exc.stop_condition} Test TC-024 (Windows 11 direct, ENV-01) remains FAILED (19 min vs 15 min target; 20 min pilot stop bound is separate).`
      ));
    }

    if (state.stage === 0) $("btn-tour-next").textContent = "See the retest →";
    else if (state.stage === 1) $("btn-tour-next").textContent = "See risk review →";
    else $("btn-tour-next").textContent = "Return to first build";

    const missGroup = $("svg-miss");
    const okGroup = $("svg-ok");
    if (checkin === null || checkin === undefined) {
      missGroup.setAttribute("visibility", "visible");
      okGroup.setAttribute("visibility", "hidden");
      $("svg-desc").textContent = "No valid check-in received by the 120-second deadline (open-ended dashed line).";
    } else {
      const limit = Number(state.bundle.deadline_seconds || 120);
      const clamped = Math.max(0, Math.min(limit, Number(checkin)));
      const x = Math.round(15 + (clamped / limit) * (479 - 15));
      $("svg-ok-line").setAttribute("d", `M15 90H${x}`);
      $("svg-ok-dot").setAttribute("cx", String(x));
      $("svg-ok-label").setAttribute("x", String(Math.max(85, Math.min(405, x))));
      $("svg-ok-label").textContent = `Connected at ${checkin} s`;
      missGroup.setAttribute("visibility", "hidden");
      okGroup.setAttribute("visibility", "visible");
      $("svg-desc").textContent = `Verified check-in received at ${checkin} simulated seconds, deadline ${limit} seconds.`;
    }

    const m = a.metrics;
    const byCls = m.by_classification || {};
    const unitCnt = byCls.rule_engine_unit ? byCls.rule_engine_unit.planned : 0;
    const fxCnt = byCls.compatibility_fixture ? byCls.compatibility_fixture.planned : 0;
    const strip = $("hero-metrics");
    clear(strip);
    [
      ["Completed (not pass rate)", m.completion.display, `Executed business + UI checks (${m.passed} passed · ${m.failed} failed · ${m.blocked} blocked · ${m.not_run} not run)`],
      ["Passed", m.pass_rate.display, "Share of executed business + UI checks that passed (excl. 3 unit / 2 fixtures)"],
      ["P0 execution coverage", m.p0_coverage.display, "Mandatory Priority 0 checks executed (execution coverage, not pass count)"],
      ["Unique defects", String(Object.values(a.unique_defects_by_severity).reduce((s, n) => s + n, 0)),
        `Crit ${a.unique_defects_by_severity.Critical} · High ${a.unique_defects_by_severity.High} · Med ${a.unique_defects_by_severity.Medium} · Low ${a.unique_defects_by_severity.Low}` +
        ((unitCnt || fxCnt) ? ` · Excl. ${unitCnt} unit / ${fxCnt} fixtures` : "")],
    ].forEach(([lbl, val, sub]) => {
      const card = el("div", { className: "metric-item" });
      card.append(el("div", { className: "metric-label" }, lbl));
      card.append(el("div", { className: "metric-val" }, val));
      card.append(el("div", { className: "metric-sub" }, sub));
      strip.append(card);
    });

    document.querySelectorAll(".stage-btn").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(Number(btn.dataset.stage) === state.stage));
    });
    $("tour-counter").textContent =
      `Stage ${state.stage + 1} of 3 · ${a.snapshot_label} · ${scenarioDisplayLabel()} · Simulated review clock (independent of your device clock)`;
    $("hero-why").open = false;
  }

  function revealBriefDestination() {
    const brief = $("client-brief");
    if (brief) {
      brief.scrollIntoView({ behavior: "instant", block: "start" });
      if (!brief.hasAttribute("tabindex")) brief.setAttribute("tabindex", "-1");
      brief.focus({ preventScroll: true });
    } else {
      window.scrollTo({ top: 0, left: 0, behavior: "instant" });
    }
  }

  function scrollTargetBelowCrumb(target) {
    if (!target) {
      window.scrollTo({ top: 0, left: 0, behavior: "instant" });
      return;
    }
    const crumb = $("tour-crumb");
    const crumbHeight = (crumb && !crumb.classList.contains("hidden"))
      ? Math.ceil(crumb.getBoundingClientRect().height)
      : 0;
    const offset = crumbHeight > 0 ? crumbHeight + 10 : 8;
    const top = Math.max(0, Math.round(window.scrollY + target.getBoundingClientRect().top - offset));
    window.scrollTo({ top, left: 0, behavior: "instant" });
  }

  function revealDestination(scrollEl, focusEl = scrollEl, moveFocus = true) {
    scrollTargetBelowCrumb(scrollEl);
    if (moveFocus && focusEl) {
      if (!focusEl.hasAttribute("tabindex")) focusEl.setAttribute("tabindex", "-1");
      focusEl.focus({ preventScroll: true });
    }
  }

  function runTourStepAction(step, options = {}) {
    if (!step) return;
    if (step.href) {
      window.location.href = step.href;
      return;
    }
    if (step.go) step.go(options);
  }

  function getTourDefinitions() {
    const r2a = state.bundle.runs.rc2.assessment_after_review;
    const s = (state.bundle.governance && state.bundle.governance.staffing_snapshot) || {};
    const officialAbs = s.total_absent_person_days != null ? Number(s.total_absent_person_days) : null;
    const officialGap = s.technical_shortfall_hours != null
      ? Number(s.technical_shortfall_hours)
      : (s.technical_available_hours != null && s.technical_required_hours != null
        ? Math.max(0, Number(s.technical_required_hours) - Number(s.technical_available_hours))
        : null);
    const officialStatus = (s.staffing_status || "HOLD").split(" (")[0];
    const officialStaffingText = (officialAbs != null && officialGap != null)
      ? `${officialAbs}-day forecast (${officialStatus}, ${officialGap} h gap)`
      : `${officialStatus} forecast`;
    return {
      "2": {
        title: "2-minute executive route · Impact to action",
        audience: "For nontechnical decision-makers who need the headline risk, delta, and next action fast.",
        steps: [
          {
            title: "Start with RC1 user impact (NO-GO)",
            detail: "See why the first build paused: Windows devices behind a proxy could lose remote contact after looking installed.",
            actionLabel: "View RC1 (NO-GO)",
            go: () => { switchView("brief"); setStage(0); revealBriefDestination(); },
          },
          {
            title: "Compare RC1 → RC2 retest result",
            detail: `${getTc003DeltaText()} Separately, direct-connection inventory (TC-024, ENV-01) stays at 19 min vs 15 min target. After risk review RC2 stands at ${r2a.recommendation}.`,
            actionLabel: "View RC2 after review",
            go: () => { switchView("brief"); setStage(2); revealBriefDestination(); },
          },
          {
            title: "Check the three separate tracks & next step",
            detail: "Confirm that lab QA gate, the proposed 100-device / 60-minute pilot (not started), and staffing HOLD remain separate.",
            actionLabel: "Open 1-page print brief",
            href: "print_summary.html",
          },
        ],
      },
      "10": {
        title: "10-minute QA manager route · Risks, exceptions & staffing",
        audience: "For QA managers checking risk coverage, denominators, exception status, and team capacity.",
        steps: [
          {
            title: "Review risk coverage (29-check gate vs support checks)",
            detail: "Confirm RSK-001 through RSK-008 distinguish executed from passed and keep unit checks & fixtures outside the gate.",
            actionLabel: "Open risk coverage",
            go: (opts = {}) => {
              switchView("coverage");
              const target = $("risk-coverage") ? $("risk-coverage").closest(".panel") : $("view-coverage");
              revealDestination(target, target, opts.moveFocus !== false);
            },
          },
          {
            title: "Inspect the RC2 risk exception (EXC-BUG004-RC2)",
            detail: "Verify whether the direct-connection inventory exception (TC-024, ENV-01) is active/accepted or expired, plus residual risk and owner.",
            actionLabel: "Open exception detail",
            go: (opts = {}) => {
              switchView("evidence");
              const target = $("exception-detail");
              revealDestination(target, target, opts.moveFocus !== false);
            },
          },
          {
            title: "Test staffing absence scenarios (0 / 1 / 2 days)",
            detail: `Review the official ${officialStaffingText} and simulate 0/1/2 absent days without altering QA verdict.`,
            actionLabel: "Open staffing preview",
            go: (opts = {}) => {
              switchView("leadership");
              const target = $("staffing-preview-panel");
              revealDestination(target, target, opts.moveFocus !== false);
            },
          },
          {
            title: "Share the no-script static summary",
            detail: "Provide a self-contained static brief with the RC1 → RC2 delta for offline review.",
            actionLabel: "Open static summary",
            href: "static_summary.html",
          },
        ],
      },
      "20": {
        title: "20-minute engineer route · Changed checks, evidence & RCAs",
        audience: "For engineers verifying exact oracle outcomes, competing hypotheses, and raw run receipts.",
        steps: [
          {
            title: "Compare matched checks (RC1 vs RC2)",
            detail: "Inspect TC-003 (ENV-02 proxy, 53 s reconnect), TC-021 (unique ID), TC-005 (verified rollback), TC-024 (ENV-01 direct, 19 min lag), and legacy fixtures.",
            actionLabel: "Open What changed",
            go: (opts = {}) => {
              switchView("changes");
              revealDestination($("view-changes"), $("changes-delta-strip") || $("view-changes"), opts.moveFocus !== false);
            },
          },
          {
            title: "Inspect RC1 defects & root-cause analyses",
            detail: "Review all four fictional bugs, confirmed causes, rejected competing hypotheses, and linked retest checks.",
            actionLabel: "Open defects & RCAs",
            go: (opts = {}) => {
              switchView("evidence");
              const target = $("defects-detail");
              revealDestination(target, target, opts.moveFocus !== false);
            },
          },
          {
            title: "Walk the 9-step traceability chain",
            detail: "Trace REQ-003 forward and backward through risk, test, environment, defect, RCA, and retest evidence.",
            actionLabel: "Open traceability chain",
            go: (opts = {}) => {
              switchView("evidence");
              selectTraceNode(0);
              const target = $("trace-chain") ? $("trace-chain").closest(".panel") : $("trace-chain");
              revealDestination(target, target, opts.moveFocus !== false);
            },
          },
          {
            title: "Audit risk-to-case matrix & event log",
            detail: "Filter the full 34-case inventory by OS, network, operation, and classification without affecting the official gate.",
            actionLabel: "Open coverage table",
            go: (opts = {}) => {
              switchView("coverage");
              const target = $("flt-build") ? $("flt-build").closest(".panel") : $("view-coverage");
              revealDestination(target, target, opts.moveFocus !== false);
            },
          },
        ],
      },
    };
  }

  function renderTour(focusControl = null) {
    const defs = getTourDefinitions();
    let restoreTarget = null;
    ["2", "10", "20"].forEach((key) => {
      const btn = document.querySelector(`.tour-trigger[data-tour="${key}"]`);
      const panel = $(`tour-route-${key}`);
      const isOpen = state.activeTour === key;
      if (btn) btn.setAttribute("aria-expanded", String(isOpen));
      if (!panel) return;
      panel.classList.toggle("hidden", !isOpen);
      clear(panel);
      if (!isOpen) return;

      const def = defs[key];
      const clampedStep = Math.max(0, Math.min(def.steps.length - 1, state.tourStep));
      state.tourStep = clampedStep;

      const head = el("div", { className: "tour-route-head" });
      const titleWrap = el("div");
      titleWrap.append(el("h3", {}, def.title));
      titleWrap.append(el("p", { className: "muted" }, `${def.audience} · Step ${clampedStep + 1} of ${def.steps.length}`));
      head.append(titleWrap);

      const controls = el("div", { className: "btn-row" });
      const backBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, "← Back");
      backBtn.disabled = clampedStep === 0;
      backBtn.onclick = () => { state.tourStep = Math.max(0, state.tourStep - 1); renderTour("back"); };
      const nextBtn = el("button", { type: "button", className: "btn btn-primary btn-sm" },
        clampedStep < def.steps.length - 1 ? "Next step →" : "Restart route");
      nextBtn.onclick = () => {
        state.tourStep = (state.tourStep + 1) % def.steps.length;
        renderTour("next");
      };
      const exitBtn = el("button", { type: "button", className: "btn btn-link btn-sm" }, "Exit tour");
      exitBtn.onclick = () => exitTour(true);
      controls.append(backBtn, nextBtn, exitBtn);
      head.append(controls);
      panel.append(head);

      if (focusControl === "back") restoreTarget = backBtn.disabled ? nextBtn : backBtn;
      if (focusControl === "next") restoreTarget = nextBtn;

      const ol = el("ol", { className: "tour-steps" });
      def.steps.forEach((step, idx) => {
        const li = el("li", { className: `tour-step-item${idx === clampedStep ? " is-active" : ""}` });
        const row = el("div", { className: "tour-step-row" });
        const textWrap = el("div");
        textWrap.append(el("strong", {}, step.title));
        textWrap.append(el("p", {}, step.detail));
        row.append(textWrap);
        if (step.href) {
          row.append(el("a", { className: "btn btn-secondary btn-sm", href: step.href }, step.actionLabel));
        } else {
          const goBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, step.actionLabel);
          goBtn.onclick = () => {
            state.tourStep = idx;
            renderTour();
            step.go({ moveFocus: true });
          };
          row.append(goBtn);
        }
        li.append(row);
        ol.append(li);
      });
      panel.append(ol);
    });

    // Contextual cross-tab breadcrumb
    const crumb = $("tour-crumb");
    if (state.activeTour && state.view !== "brief") {
      const def = defs[state.activeTour];
      $("tour-crumb-label").textContent = `${def.title} · Step ${state.tourStep + 1} of ${def.steps.length}`;
      $("btn-crumb-back").disabled = state.tourStep === 0;
      crumb.classList.remove("hidden");
    } else {
      crumb.classList.add("hidden");
    }

    if (restoreTarget && restoreTarget.offsetParent !== null) {
      restoreTarget.scrollIntoView({ behavior: "instant", block: "nearest" });
      restoreTarget.focus({ preventScroll: true });
    }
  }

  function exitTour(returnFocus = false) {
    const prev = state.activeTour;
    state.activeTour = null;
    state.tourStep = 0;
    renderTour();
    if (returnFocus && prev) {
      const trigger = document.querySelector(`.tour-trigger[data-tour="${prev}"]`);
      const target = (state.view === "brief" && trigger && trigger.offsetParent !== null)
        ? trigger
        : ($(`tab-${state.view}`) || document.querySelector('.view-tab[aria-selected="true"]'));
      if (target) {
        target.scrollIntoView({ behavior: "instant", block: "nearest" });
        target.focus({ preventScroll: false });
      }
    }
  }

  function renderChanges() {
    const a2Before = state.bundle.runs.rc2.assessment_before_review;
    const a2After = state.bundle.runs.rc2.assessment_after_review;
    document.querySelector('[data-rc2-mode="before"]').textContent = `Before risk review (${a2Before.recommendation})`;
    document.querySelector('[data-rc2-mode="after"]').textContent = `After risk review (${a2After.recommendation})`;

    const strip = $("changes-delta-strip");
    clear(strip);
    strip.append(el("strong", {}, "RC1 → RC2 headline delta: "));
    strip.append(document.createTextNode(
      `${getTc003DeltaText()} Device identity (TC-021) and proxy rollback (TC-005) moved from FAIL to PASS. ` +
      `Separately, direct-connection inventory freshness (TC-024, ENV-01) remains FAILED at 19 min (15 min objective; 20 min pilot stop bound is separate).`
    ));

    const tbody = $("comparison-tbody");
    clear(tbody);
    const mc = Array.isArray(state.bundle.matched_comparison) ? state.bundle.matched_comparison : [];
    const comparisonLabel = (r) => {
      if (r.case_id === "TC-003") return "Remote access (Windows 11 proxy, ENV-02)";
      if (r.case_id === "TC-024") return "Inventory freshness (Windows 11 direct, ENV-01; 15 min target)";
      return r.label;
    };
    if (!mc.length) {
      const tr = el("tr");
      tr.append(el("td", { colspan: "5", className: "muted" }, "Matched comparison data unavailable in this bundle."));
      tbody.append(tr);
    } else {
      mc.forEach((row) => {
        const tr = el("tr");
        tr.append(el("td", {}, comparisonLabel(row)));
        tr.append(el("td", {}, row.case_id));
        tr.append(el("td", { className: row.rc1_status === "passed" ? "text-good" : "text-bad" }, row.rc1_text));
        const rc2Cls = row.key === "inventory" && row.rc2_status === "failed"
          ? "text-warn"
          : (row.rc2_status === "passed" ? "text-good" : "text-bad");
        tr.append(el("td", { className: rc2Cls }, row.rc2_text));
        const actTd = el("td");
        const btn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, "Inspect");
        btn.onclick = () => inspectChangedCase(row.case_id);
        actTd.append(btn);
        tr.append(actTd);
        tbody.append(tr);
      });
    }

    document.querySelectorAll("[data-rc2-mode]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.dataset.rc2Mode === state.rc2Mode));
    });
    const a2 = state.rc2Mode === "before" ? a2Before : a2After;
    const exp = $("rc2-review-explainer");
    clear(exp);
    const row = el("div", { className: "meta-row", style: "margin-bottom:8px;" });
    row.append(el("span", { className: badgeClass(a2.recommendation) }, a2.recommendation));
    row.append(el("strong", {}, `${a2.build} — ${a2.snapshot_label}`));
    const m2 = a2.metrics || {};
    const m2Comp = m2.completion ? m2.completion.display : "n/a";
    const m2Pass = m2.pass_rate ? m2.pass_rate.display : "n/a";
    const m2P0 = m2.p0_coverage ? m2.p0_coverage.display : "n/a";
    row.append(el("span", { className: "muted" },
      `Run ${a2.run_id} · ${m2Comp} completed · ${m2Pass} passed · P0 execution: ${m2P0} · Excludes 3 unit checks & 2 fixtures · Evidence: ${a2.evidence_currency}`));
    exp.append(row);
    exp.append(el("p", {}, a2.plain_summary || ""));
    exp.append(el("p", { style: "margin-top:6px;" }, a2.next_action));
    if (a2.pending_exceptions && a2.pending_exceptions.length) {
      exp.append(el("p", { className: "text-warn", style: "margin-top:8px;font-size:13.5px;" },
        `Pending / rejected acceptance: ${a2.pending_exceptions.join(" | ")}`
      ));
    }
    exp.append(el("p", { className: "muted", style: "margin-top:8px;" },
      "General rollout approved: No (QA recommendations never approve real deployments). Accepted exceptions never turn a failed test into a pass."
    ));

    const cBody = $("compat-tbody");
    clear(cBody);
    (state.bundle.compat_fixtures || []).forEach((fx) => {
      const tr = el("tr");
      tr.append(el("td", {}, fx.id));
      tr.append(el("td", {}, fx.case_id));
      tr.append(el("td", {}, `${fx.first_checkin_seconds} s`));
      tr.append(el("td", {}, `${fx.deadline_seconds} s`));
      tr.append(el("td", { className: fx.expected_status === "passed" ? "text-good" : "text-bad" }, fx.expected_status.toUpperCase()));
      tr.append(el("td", {}, fx.evidence_mode));
      cBody.append(tr);
    });
  }

  function renderRiskCoverage(run) {
    const buildLabel = { rc1: "2.1.0-rc1", rc2: "2.1.0-rc2", baseline: "2.0.0" }[state.filters.build] || state.filters.build;
    $("risk-build-label").textContent = buildLabel;

    const tbody = $("risk-coverage-tbody");
    clear(tbody);
    const results = Array.isArray(run.results) ? run.results : [];
    const byRisk = {};
    results.forEach((r) => {
      if (!r.risk_id) return;
      (byRisk[r.risk_id] = byRisk[r.risk_id] || []).push(r);
    });

    const riskList = Array.isArray(state.bundle.risks) && state.bundle.risks.length
      ? state.bundle.risks
      : Object.keys(byRisk).sort().map((id) => ({ id, title: "Risk mapping", owner: "n/a", impact_summary: "" }));

    if (!riskList.length) {
      const tr = el("tr");
      tr.append(el("td", { colspan: "5", className: "muted" }, "Risk catalog unavailable in this bundle."));
      tbody.append(tr);
      return;
    }

    riskList.forEach((risk) => {
      const rid = risk.id;
      const mapped = byRisk[rid] || [];
      const gateRows = mapped.filter((r) => {
        const c = r.test_classification || "business_acceptance";
        return c === "business_acceptance" || c === "ui_automation";
      });
      const supportRows = mapped.filter((r) => {
        const c = r.test_classification || "business_acceptance";
        return c !== "business_acceptance" && c !== "ui_automation";
      });

      const executed = gateRows.filter((r) => r.status === "passed" || r.status === "failed").length;
      const passed = gateRows.filter((r) => r.status === "passed").length;
      const failed = gateRows.filter((r) => r.status === "failed").length;
      const blocked = gateRows.filter((r) => r.status === "blocked").length;
      const notRun = gateRows.filter((r) => r.status === "not_run").length;

      let outcome = "COVERED";
      let outcomeCls = "badge badge-cond";
      if (!gateRows.length && supportRows.length) {
        outcome = "OUTSIDE GATE ONLY";
        outcomeCls = "badge badge-neutral";
      } else if (!gateRows.length) {
        outcome = "GAP";
        outcomeCls = "badge badge-hold";
      } else if (failed > 0) {
        outcome = "FAILED";
        outcomeCls = "badge badge-nogo";
      } else if (blocked > 0 || notRun > 0) {
        outcome = "GAP";
        outcomeCls = "badge badge-hold";
      } else if (passed === gateRows.length) {
        outcome = "PASSED";
        outcomeCls = "badge badge-cond";
      }

      const tr = el("tr", { "data-risk": rid });
      const riskTd = el("td");
      riskTd.append(el("strong", {}, `${rid} · ${risk.title}`));
      if (risk.impact_summary) riskTd.append(el("div", { className: "muted" }, risk.impact_summary));
      riskTd.append(el("div", { className: "muted" }, `Owner: ${risk.owner || "n/a"}`));
      tr.append(riskTd);

      const gateTd = el("td");
      if (!gateRows.length) {
        gateTd.append(el("span", { className: "muted" }, "No 29-check gate cases mapped."));
      } else {
        const chips = el("div", { className: "case-chip-list" });
        gateRows.forEach((r) => {
          const stCls = r.status === "failed" ? " is-fail" : (r.status === "passed" ? " is-pass" : (r.status === "blocked" ? " is-blocked" : ""));
          const chip = el("button", {
            type: "button",
            className: `case-chip${stCls}`,
            title: `${r.case_id}: ${r.title} (${r.status})`,
          }, r.case_id);
          chip.onclick = () => showCellDrawer(r);
          chips.append(chip);
        });
        gateTd.append(chips);
      }
      tr.append(gateTd);

      const countTd = el("td");
      if (!gateRows.length) {
        countTd.textContent = "0 gate checks";
      } else {
        countTd.append(el("div", {}, `${executed}/${gateRows.length} executed`));
        countTd.append(el("div", { className: "muted" }, `${passed} passed · ${failed} failed · ${blocked} blocked · ${notRun} not run`));
      }
      tr.append(countTd);

      const supTd = el("td");
      if (!supportRows.length) {
        supTd.append(el("span", { className: "muted" }, "None"));
      } else {
        const chips = el("div", { className: "case-chip-list" });
        supportRows.forEach((r) => {
          const chip = el("button", {
            type: "button",
            className: "case-chip",
            title: `${r.case_id} (${r.test_classification}): ${r.status} — outside 29-check gate`,
          }, `${r.case_id} (${r.status})`);
          chip.onclick = () => showCellDrawer(r);
          chips.append(chip);
        });
        supTd.append(chips);
        supTd.append(el("div", { className: "muted", style: "margin-top:2px;" }, "Outside 29-check gate"));
      }
      tr.append(supTd);

      const outTd = el("td");
      outTd.append(el("span", { className: outcomeCls }, outcome));
      tr.append(outTd);
      tbody.append(tr);
    });
  }

  function inspectChangedCase(caseId) {
    const activeBuild = state.filters.build || "rc1";
    const activeRun = state.bundle.runs[activeBuild];
    const activeCase = activeRun && Array.isArray(activeRun.results)
      ? activeRun.results.find((r) => r.case_id === caseId) || null
      : null;

    if (state.selectedCell) {
      state.selectedCell = activeCase;
    }

    const defect = (state.bundle.runs.rc1.defects || []).find(
      (d) => Array.isArray(d.failed_case_ids) && d.failed_case_ids.includes(caseId)
    );

    if (caseId === "TC-003") {
      state.inspectedDefectId = null;
      switchView("evidence");
      selectTraceNode(4);
      const td = $("trace-detail");
      if (td) {
        td.scrollIntoView({ behavior: "instant", block: "center" });
        if (!td.hasAttribute("tabindex")) td.setAttribute("tabindex", "-1");
        td.focus({ preventScroll: true });
      }
      return;
    }

    state.inspectedDefectId = defect ? defect.id : null;
    switchView("evidence");
    if (defect) {
      const card = document.querySelector(`#defects-list .evidence-entry[data-defect="${defect.id}"]`);
      if (card) {
        card.scrollIntoView({ behavior: "instant", block: "center" });
        card.focus({ preventScroll: true });
      }
    }
  }

  function closeCellDrawer() {
    state.selectedCell = null;
    const d = $("cell-drawer");
    if (d) d.classList.add("hidden");
  }

  function renderCoverage() {
    const { build, os, net, op, cls } = state.filters;
    $("flt-build").value = build;
    $("flt-os").value = os;
    $("flt-net").value = net;
    $("flt-op").value = op;
    $("flt-cls").value = cls;
    const run = state.bundle.runs[build];
    renderRiskCoverage(run);

    const drawer = $("cell-drawer");
    if (drawer && !drawer.classList.contains("hidden")) {
      const match = state.selectedCell
        ? run.results.find((r) => r.case_id === state.selectedCell.case_id)
        : null;
      if (match) showCellDrawer(match, false);
      else closeCellDrawer();
    }

    const rows = run.results.filter((r) => {
      if (os !== "all" && r.os_family !== os) return false;
      if (net !== "all" && r.network_mode !== net) return false;
      if (op !== "all" && r.operation !== op) return false;
      if (cls !== "all" && (r.test_classification || "business_acceptance") !== cls) return false;
      return true;
    });
    const passed = rows.filter((r) => r.status === "passed").length;
    const failed = rows.filter((r) => r.status === "failed").length;
    const blocked = rows.filter((r) => r.status === "blocked").length;
    const buildNames = { rc1: "2.1.0-rc1 (Faulty)", rc2: "2.1.0-rc2 (Retest)", baseline: "2.0.0 (Baseline)" };
    const selectedBuildLabel = buildNames[build] || build;
    const gateCount = rows.filter((r) => {
      const c = r.test_classification || "business_acceptance";
      return c === "business_acceptance" || c === "ui_automation";
    }).length;
    const supCount = rows.length - gateCount;
    const activeFilters = [];
    if (os !== "all") activeFilters.push(`OS: ${os}`);
    if (net !== "all") activeFilters.push(`network: ${net}`);
    if (op !== "all") activeFilters.push(`operation: ${op}`);
    if (cls !== "all") activeFilters.push(`classification: ${cls}`);
    const scopeText = activeFilters.length ? activeFilters.join(", ") : "all defined checks (gate + supporting)";
    const pinnedRec = $("pinned-badge") ? $("pinned-badge").textContent : "";
    const pinnedMeta = $("pinned-build") ? $("pinned-build").textContent.replace(/^·\s*/, "") : "";
    $("filtered-count-label").textContent =
      `Selected build: ${selectedBuildLabel} · Scope: ${scopeText} · Showing ${rows.length} of ${run.results.length} checks ` +
      `(${passed} pass, ${failed} fail, ${blocked} blocked; ${gateCount} gate + ${supCount} supporting) — ` +
      `official pinned gate remains ${pinnedRec} (${pinnedMeta}).`;

    const tbody = $("coverage-tbody");
    clear(tbody);
    if (!rows.length) {
      const tr = el("tr");
      tr.append(el("td", { colspan: "6", className: "muted" }, "No checks match the selected filters. Click Clear filters to view all checks."));
      tbody.append(tr);
      return;
    }
    rows.forEach((r) => {
      const tr = el("tr");
      const keyTd = el("td");
      const btn = el("button", { type: "button", className: "cell-btn" });
      btn.append(el("strong", {}, `${r.case_id} — ${r.title}`));
      btn.append(el("div", { className: "muted" },
        `${r.execution_key} · ${r.test_classification || "business_acceptance"}` + (r.core_matrix ? " · Core 3×2×2" : "")
      ));
      btn.onclick = () => showCellDrawer(r);
      keyTd.append(btn);
      tr.append(keyTd);
      tr.append(el("td", {}, `${r.os_label} · ${r.network_label}`));
      tr.append(el("td", {}, r.operation));
      tr.append(el("td", {}, r.priority));
      const stTd = el("td");
      stTd.append(el("span", { className: badgeClass(r.status) }, r.status.toUpperCase()));
      tr.append(stTd);
      tr.append(el("td", {}, `${r.evidence_mode} (${(r.simulated_inputs || []).join(", ")})`));
      tbody.append(tr);
    });
  }

  function showCellDrawer(r, scrollIntoView = true) {
    state.selectedCell = r;
    const d = $("cell-drawer");
    clear(d);
    const top = el("div", { className: "meta-row", style: "justify-content:space-between;" });
    top.append(el("strong", {}, `${r.case_id}: ${r.title}`));
    const closeBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, "Close");
    closeBtn.onclick = () => closeCellDrawer();
    top.append(closeBtn);
    d.append(top);

    const grid = el("div", { className: "drawer-grid" });
    const left = el("div");
    left.append(el("div", { className: "over" }, "Expected"));
    left.append(el("p", {}, r.expected));
    const right = el("div");
    right.append(el("div", { className: "over" }, "Actual observation"));
    right.append(el("p", {}, r.actual));
    grid.append(left, right);
    d.append(grid);
    d.append(el("p", { className: "muted", style: "margin-top:10px;" },
      `Key: ${r.execution_key} · Class: ${r.test_classification || "business_acceptance"} · Req: ${r.requirement_id} · Risk: ${r.risk_id} · Evidence: ${r.evidence_mode}` +
      (r.defect_id ? ` · Linked defect: ${r.defect_id}` : "")
    ));
    d.classList.remove("hidden");
    if (scrollIntoView) d.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function renderStaffingPreview() {
    const out = $("staffing-preview");
    const sel = $("absence-days");
    if (!out || !sel) return;
    const days = Math.max(0, Math.min(2, Number(sel.value)));
    state.absenceDays = days;

    const g = state.bundle.governance || {};
    const s = g.staffing_snapshot || {};
    const ver = g.verification || {};
    const headcount = Number(s.headcount || (g.assumptions && g.assumptions.headcount) || 19);
    const baseCap = Number(s.baseline_capacity_hours || (g.assumptions && g.assumptions.baseline_capacity_hours) || 570);
    const planned = Number(s.planned_effort_hours || (g.assumptions && g.assumptions.planned_effort_hours) || 452);
    const hoursPerDay = Math.round(baseCap / (headcount * 5)) || 6;
    const officialAbs = s.total_absent_person_days != null ? Number(s.total_absent_person_days) : 1;
    const techAvail0 = s.technical_available_hours != null
      ? Number(s.technical_available_hours) + officialAbs * hoursPerDay
      : 120;
    const techReq = Number(s.technical_required_hours || 184);

    const totalCap = baseCap - days * hoursPerDay;
    const aggMargin = totalCap - planned;
    const techAvail = techAvail0 - days * hoursPerDay;
    const techGap = techReq - techAvail;
    const status = techGap > 0 ? "HOLD (Staffing Shortfall)" : "READY";

    const scenarioRec = {
      0: (ver.scenario_0_0_4 && ver.scenario_0_0_4.recovery)
        || (officialAbs === 0 ? s.earliest_full_scope_date : null)
        || "Unavailable in verification data",
      1: (ver.default_1day_abs && ver.default_1day_abs.earliest_full_date)
        || (officialAbs === 1 ? s.earliest_full_scope_date : null)
        || "Unavailable in verification data",
      2: (ver.scenario_1_1_4 && ver.scenario_1_1_4.recovery)
        || (officialAbs === 2 ? s.earliest_full_scope_date : null)
        || "Unavailable in verification data",
    }[days];

    clear(out);
    const head = el("div", { className: "meta-row", style: "justify-content:space-between;margin-bottom:8px;" });
    head.append(el("strong", {}, `${days} absent technical person-day${days === 1 ? "" : "s"}`));
    head.append(el("span", { className: badgeClass(status.startsWith("HOLD") ? "HOLD" : "GO") }, status));
    out.append(head);

    const grid = el("div", { className: "preview-grid" });
    [
      ["Total capacity", `${totalCap} h`, `Margin vs ${planned} h: ${aggMargin >= 0 ? "+" : ""}${aggMargin} h`],
      ["Technical pool", `${techAvail}/${techReq} h`, "Primary-skill balance"],
      ["Technical gap", `${techGap} h`, techGap > 0 ? "Shortfall (triggers HOLD)" : "Covered"],
    ].forEach(([k, v, sub]) => {
      const box = el("div", { className: "preview-stat" });
      box.append(el("span", { className: "over" }, k));
      box.append(el("strong", {}, v));
      box.append(el("span", { className: "muted" }, sub));
      grid.append(box);
    });
    out.append(grid);
    out.append(el("p", { className: "muted" },
      `Recovery forecast: ${scenarioRec}. ` +
      `Official forecast (${officialAbs} day${officialAbs === 1 ? "" : "s"} absent), Excel workbook, and pinned QA verdict (${$("pinned-badge").textContent}) remain unchanged.`
    ));
  }

  function renderLeadership() {
    const g = state.bundle.governance || {};
    const s = g.staffing_snapshot || {};
    const ver = g.verification || {};
    const absDays = (s.total_absent_person_days !== undefined && s.total_absent_person_days !== null) ? s.total_absent_person_days : 1;
    const revCap = (s.revised_capacity_hours !== undefined && s.revised_capacity_hours !== null) ? s.revised_capacity_hours : (s.one_day_absence_capacity_hours || 564);
    const techBal = Number(s.technical_available_hours || 0) - Number(s.technical_required_hours || 0);
    const absLabel = absDays === 1 ? "After 1-day absence" : `After ${absDays}-day absence${absDays === 0 ? "s" : ""}`;
    const strip = $("gov-metrics");
    clear(strip);
    [
      ["Headcount", `${s.headcount || g.assumptions.headcount} people`, "1 QA Lead + Squad A (9) + Squad B (9)"],
      ["Baseline capacity", `${s.baseline_capacity_hours || g.assumptions.baseline_capacity_hours} h`, "19 × 5 days × 6 net hours/day (0 absences)"],
      [absLabel, `${revCap} h`, `Full scope: ${s.planned_effort_hours || 452} h · agg. margin: ${s.aggregate_margin_hours >= 0 ? "+" : ""}${s.aggregate_margin_hours} h`],
      ["Staffing forecast", s.staffing_status ? `${s.staffing_status.split(" ")[0]} (${techBal} h)` : "UNAVAILABLE", `Tech ${s.technical_available_hours}/${s.technical_required_hours} h · ${s.feasible_days_1_5_hours} h feasible · ${s.deferred_days_6_8_hours} h deferred · ${s.uncovered_days_1_5_hours || 0} h uncovered`],
    ].forEach(([lbl, val, sub]) => {
      const card = el("div", { className: "metric-item" });
      card.append(el("div", { className: "metric-label" }, lbl));
      card.append(el("div", { className: "metric-val" }, val));
      card.append(el("div", { className: "metric-sub" }, sub));
      strip.append(card);
    });

    const sHead = $("staffing-heading");
    const sSum = $("staffing-summary");
    if (sHead && sSum && s.staffing_status) {
      sHead.textContent = s.staffing_headline || `Operational staffing forecast: ${s.staffing_status}`;
      clear(sSum);
      sSum.append(el("p", { style: "margin-top:10px;" },
        `Although aggregate margin is ${s.aggregate_margin_hours >= 0 ? "+" : ""}${s.aggregate_margin_hours} h at ${absDays} absence${absDays === 1 ? "" : "s"} (${revCap} h capacity − ${s.planned_effort_hours} h planned), primary-skill balance exposes a ${techBal} h technical QA balance (${s.technical_available_hours} h available vs ${s.technical_required_hours} h required).`
      ));
      sSum.append(el("p", { style: "margin-top:10px;" },
        `Traceable reconciliation (variance ${s.reconciliation_variance_hours} h): ${s.feasible_days_1_5_hours} h feasible in Days 1–5 + ${s.deferred_days_6_8_hours} h explicitly deferred (Days 6–8) + ${s.uncovered_days_1_5_hours} h uncovered = ${s.planned_effort_hours} h. Earliest full-scope date: ${s.earliest_full_scope_date}. Active conflicts: ${s.active_conflicts}.`
      ));
      sSum.append(el("p", { className: "muted", style: "margin-top:8px;" }, s.recovery_basis || ""));
    }

    const srcCap = $("workbook-source-caption");
    if (srcCap) {
      const sheetCount = Array.isArray(ver.sheets) && ver.sheets.length ? ver.sheets.length : 13;
      const engine = s.calculation_engine || ver.engine || "Excel COM";
      clear(srcCap);
      srcCap.append(document.createTextNode("Source: "));
      srcCap.append(el("code", {}, "governance/capacity_plan.xlsx"));
      srcCap.append(document.createTextNode(` (${sheetCount} sheets, ${engine} verified, 0 macros, 0 external links).`));
    }

    const sel = $("absence-days");
    if (sel) sel.value = String(state.absenceDays);
    renderStaffingPreview();

    const wBody = $("work-items-tbody");
    clear(wBody);
    (g.work_items || []).forEach((w) => {
      const tr = el("tr");
      tr.append(el("td", {}, w.item));
      tr.append(el("td", {}, String(w.hours)));
      tr.append(el("td", {}, w.squad));
      tr.append(el("td", {}, w.primary_skill));
      wBody.append(tr);
    });

    const timelineNote = $("timeline-scenario-note");
    if (timelineNote) {
      const r2b = state.bundle.runs.rc2.assessment_before_review;
      const r2a = state.bundle.runs.rc2.assessment_after_review;
      clear(timelineNote);
      timelineNote.append(el("strong", {}, "Planning assumption vs actual reviewed outcome: "));
      timelineNote.append(document.createTextNode(
        `Day 5 below describes the original conditional proposal (before risk review: HOLD; limited pilot only if an active signed exception covers BUG-004). ` +
        `In this ${scenarioDisplayLabel().toLowerCase()}, the actual reviewed outcome is ${r2b.recommendation} before review and ${r2a.recommendation} after review ` +
        `(simulated review ${formatDisplayDate(r2a.review_time_utc)}, independent of your computer clock).`
      ));
    }

    const dList = $("day-events-list");
    clear(dList);
    (g.scripted_events || []).forEach((ev) => {
      const card = el("div", { className: "day-card" });
      const tag = el("div", { className: "day-tag" }, ev.date_label);
      tag.append(el("span", {}, ev.owner));
      const body = el("div");
      body.append(el("strong", {}, ev.event));
      body.append(el("p", { style: "margin-top:4px;font-size:13.5px;" }, `Decision: ${ev.decision}`));
      const displayRisk = String(ev.remaining_risk || "").replace(
        /real VM validation still planned\s*\(Phase\s+\d+\)/i,
        "no real VM validation executed (proposed future work only)"
      );
      body.append(el("p", { className: "muted", style: "margin-top:4px;" }, `Forecast: ${ev.revised_forecast} · Remaining risk: ${displayRisk}`));
      card.append(tag, body);
      dList.append(card);
    });
  }

  function selectTraceNode(idx) {
    const chain = (state.bundle.traceability && state.bundle.traceability.chain) || [];
    if (!chain.length) return;
    state.traceIndex = Math.max(0, Math.min(chain.length - 1, idx));
    document.querySelectorAll(".trace-node").forEach((n, i) => {
      n.setAttribute("aria-pressed", String(i === state.traceIndex));
    });
    const item = chain[state.traceIndex];
    const det = $("trace-detail");
    clear(det);
    det.append(el("div", { className: "over" }, `Step ${state.traceIndex + 1} of ${chain.length} · ${item.step}`));
    det.append(el("strong", { style: "font-size:15.5px;display:block;margin-top:3px;" }, `${item.id} — ${item.label}`));
    det.append(el("p", { style: "margin-top:6px;" }, item.detail));
    const nav = el("div", { className: "btn-row", style: "margin-top:10px;" });
    if (state.traceIndex > 0) {
      const prev = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, `← Reverse: ${chain[state.traceIndex - 1].id}`);
      prev.onclick = () => selectTraceNode(state.traceIndex - 1);
      nav.append(prev);
    }
    if (state.traceIndex < chain.length - 1) {
      const nxt = el("button", { type: "button", className: "btn btn-primary btn-sm" }, `Forward: ${chain[state.traceIndex + 1].id} →`);
      nxt.onclick = () => selectTraceNode(state.traceIndex + 1);
      nav.append(nxt);
    }
    det.append(nav);
  }

  function renderExceptionDetail() {
    const box = $("exception-detail");
    if (!box) return;
    clear(box);
    const excs = Array.isArray(state.bundle.exceptions) ? state.bundle.exceptions : [];
    const r2a = state.bundle.runs.rc2.assessment_after_review;
    const accepted = Array.isArray(r2a.accepted_exceptions) ? r2a.accepted_exceptions : [];
    const pending = Array.isArray(r2a.pending_exceptions) ? r2a.pending_exceptions : [];

    if (!excs.length && !accepted.length) {
      box.className = "panel panel-pad exception-panel";
      box.append(el("h3", {}, "Risk exception record"));
      box.append(el("p", { className: "muted", style: "margin-top:6px;" }, "No risk exceptions defined in this bundle."));
      return;
    }

    const exc = excs[0] || accepted[0];
    const excId = exc.id || exc.exception_id;
    const isActive = accepted.some((ae) => (ae.exception_id || ae.id) === excId);
    box.className = `panel panel-pad exception-panel ${isActive ? "is-active" : "is-expired"}`;

    const head = el("div", { className: "meta-row", style: "justify-content:space-between;" });
    const left = el("div", { className: "meta-row" });
    left.append(el("span", { className: badgeClass(isActive ? "ACTIVE" : "EXPIRED") }, isActive ? "ACCEPTED / ACTIVE" : "EXPIRED / NOT ACTIVE"));
    left.append(el("h3", {}, `Risk exception: ${excId} (${exc.issue_id}, ${exc.severity})`));
    head.append(left);
    head.append(el("span", { className: "muted" }, "Test TC-024 (ENV-01 direct) remains FAILED"));
    box.append(head);

    if (!isActive && pending.length) {
      box.append(el("p", { className: "text-warn", style: "margin-top:8px;font-size:13.5px;" },
        `Status reason: ${pending.join(" | ")}`
      ));
    }

    const grid = el("div", { className: "detail-grid" });
    const fields = [
      ["Affected scope", exc.affected_scope || "n/a"],
      ["Residual risk", exc.residual_impact || "Operators may see delayed inventory updates."],
      ["Business owner", exc.business_owner || "n/a"],
      ["Approval & expiry (UTC)", `Approved ${exc.approved_at_utc || "n/a"} · Expires ${exc.expires_at_utc || "n/a"} (status: ${isActive ? "active" : "expired"})`],
      ["Mitigation", exc.mitigation || "n/a"],
      ["Stop condition", exc.stop_condition || "n/a"],
    ];
    fields.forEach(([k, v]) => {
      const item = el("div", { className: "detail-item" });
      item.append(el("span", { className: "over" }, k));
      item.append(el("div", {}, v));
      grid.append(item);
    });
    box.append(grid);

    const pp = exc.pilot_plan || {};
    box.append(el("p", { className: "muted", style: "margin-top:10px;" },
      `Pilot controls (${pp.status || "PROPOSED_NOT_STARTED"}): ${pp.fleet_fraction || "1% (100 devices)"} · ` +
      `${pp.observation_window_minutes || 60}-minute window · Pause: ${pp.pause_owner || "ROLE-OPS-LEAD"} · ` +
      `Restore: ${pp.restore_owner || "ROLE-OPS-LEAD"}. ${exc.fictional_disclosure || "Authorizes no real rollout."}`
    ));
  }

  function renderEvidence() {
    const chain = (state.bundle.traceability && state.bundle.traceability.chain) || [];
    const wrap = $("trace-chain");
    clear(wrap);
    chain.forEach((step, idx) => {
      const btn = el("button", { type: "button", className: "trace-node", "aria-pressed": String(idx === state.traceIndex) });
      btn.append(el("span", { className: "over" }, step.step));
      btn.append(el("strong", {}, step.id));
      btn.append(el("small", {}, step.label));
      btn.onclick = () => {
        state.inspectedDefectId = null;
        document.querySelectorAll("#defects-list .evidence-entry[aria-current]").forEach((n) => n.removeAttribute("aria-current"));
        selectTraceNode(idx);
      };
      wrap.append(btn);
    });
    selectTraceNode(state.traceIndex);

    renderExceptionDetail();

    const defBox = $("defects-list");
    clear(defBox);
    const defects = state.bundle.runs.rc1.defects || [];
    if (!defects.length) {
      defBox.append(el("p", { className: "muted" }, "No confirmed RC1 defects in this bundle."));
    } else {
      defects.forEach((d) => {
        const item = el("div", { className: "evidence-entry", "data-defect": d.id, tabindex: "-1" });
        if (state.inspectedDefectId === d.id) item.setAttribute("aria-current", "true");
        const head = el("div", { className: "meta-row" });
        head.append(el("span", { className: badgeClass(d.severity === "Medium" ? "blocked" : "failed") }, d.severity));
        head.append(el("strong", {}, `${d.id}: ${d.title}`));
        item.append(head);
        if (d.impact) {
          const pImp = el("p", { style: "font-size:13.5px;margin-top:5px;" });
          pImp.append(el("strong", {}, "Impact: "));
          pImp.append(document.createTextNode(d.impact));
          item.append(pImp);
        }
        item.append(el("p", { style: "font-size:13px;margin-top:4px;color:#2f4b57;" }, `Observed: ${d.observed}`));
        item.append(el("p", { className: "muted", style: "margin-top:3px;" },
          `Failed checks: ${d.failed_case_count} (${(d.failed_case_ids || []).join(", ")}) · Req: ${d.requirement_id || "n/a"} · Risk: ${d.risk_id || "n/a"} · Disposition: ${d.disposition}`
        ));
        const links = el("div", { className: "trace-links" });
        const covBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, `Trace risk ${d.risk_id || "coverage"}`);
        covBtn.onclick = () => {
          state.filters.build = "rc1";
          $("flt-build").value = "rc1";
          switchView("coverage");
          const row = document.querySelector(`tr[data-risk="${d.risk_id}"]`);
          if (row) row.scrollIntoView({ behavior: "smooth", block: "center" });
        };
        links.append(covBtn);
        if (d.id === "BUG-001") {
          const tBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, "Highlight in chain");
          tBtn.onclick = () => { selectTraceNode(4); $("trace-chain").scrollIntoView({ behavior: "smooth", block: "center" }); };
          links.append(tBtn);
        }
        item.append(links);
        defBox.append(item);
      });
    }

    const rcaBox = $("rcas-list");
    clear(rcaBox);
    const rcas = state.bundle.runs.rc1.rcas || [];
    if (!rcas.length) {
      rcaBox.append(el("p", { className: "muted" }, "No root-cause analyses in this bundle."));
    } else {
      rcas.forEach((r) => {
        const item = el("div", { className: "evidence-entry" });
        item.append(el("strong", {}, `${r.id} (${r.issue_id}): ${r.title}`));
        const pCause = el("p", { style: "font-size:13.5px;margin-top:5px;" });
        pCause.append(el("strong", {}, "Confirmed cause: "));
        pCause.append(document.createTextNode(r.confirmed_cause));
        item.append(pCause);
        if (r.correction) {
          item.append(el("p", { style: "font-size:13px;margin-top:3px;color:#2f4b57;" }, `Correction: ${r.correction}`));
        }
        const ul = el("ul", { style: "margin:6px 0 0 18px;font-size:12.5px;" });
        (r.competing_hypotheses || []).forEach((h) => {
          ul.append(el("li", {}, `[${h.status}] ${h.hypothesis} — ${h.evidence}`));
        });
        item.append(ul);
        const links = el("div", { className: "trace-links" });
        if (r.linked_retest_case) {
          const rBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, `Retest: ${r.linked_retest_case}`);
          rBtn.onclick = () => {
            state.filters.build = "rc2";
            $("flt-build").value = "rc2";
            switchView("coverage");
          };
          links.append(rBtn);
        }
        if (r.id === "RCA-001") {
          const tBtn = el("button", { type: "button", className: "btn btn-secondary btn-sm" }, "Highlight in chain");
          tBtn.onclick = () => { selectTraceNode(5); $("trace-chain").scrollIntoView({ behavior: "smooth", block: "center" }); };
          links.append(tBtn);
        }
        item.append(links);
        rcaBox.append(item);
      });
    }

    const rc1 = state.bundle.runs.rc1;
    $("event-count-label").textContent = `Showing ${(rc1.events_preview || []).length} of ${rc1.total_event_count || 0} sanitized events (run ${rc1.run_id})`;
    const log = $("event-log");
    clear(log);
    (rc1.events_preview || []).forEach((ev) => {
      const row = el("div", { className: "event-row" });
      row.append(el("span", { className: "muted" }, `#${ev.seq}`));
      row.append(el("span", { className: "muted" }, `${ev.sim_elapsed_seconds}s`));
      row.append(el("span", { className: "ev-comp" }, ev.component));
      row.append(el("span", {}, `${ev.event_name} ${JSON.stringify(ev.details)}`));
      log.append(row);
    });

    const links = $("artifact-links");
    clear(links);
    const isHttp = window.location.protocol.startsWith("http");
    ["approved_plan.json", "manifest.json", "results.json", "junit.xml", "ui_tc032_evidence.json", "defects.json", "rcas.json", "summary.md", "checksums.sha256"].forEach((name) => {
      const href = isHttp
        ? `/api/showcase/runs/${encodeURIComponent(rc1.run_id)}/artifact/${encodeURIComponent(name)}`
        : `../runs/${encodeURIComponent(rc1.run_id)}/${encodeURIComponent(name)}`;
      links.append(el("a", { className: "btn btn-secondary btn-sm", href, download: `${rc1.run_id}_${name}` }, `Download ${name}`));
    });
  }

  function switchView(viewName) {
    state.view = viewName;
    ["brief", "changes", "coverage", "leadership", "evidence"].forEach((v) => {
      const tab = $(`tab-${v}`);
      const panel = $(`view-${v}`);
      const active = v === viewName;
      tab.setAttribute("aria-selected", String(active));
      tab.setAttribute("tabindex", active ? "0" : "-1");
      panel.classList.toggle("hidden", !active);
    });
    if (viewName === "coverage") renderCoverage();
    if (viewName === "changes") renderChanges();
    if (viewName === "leadership") renderLeadership();
    if (viewName === "evidence") renderEvidence();
    renderTour();
  }

  function setStage(idx) {
    state.stage = idx;
    state.tourClicks += 1;
    renderHeader();
    renderClientBrief();
    renderHero();
  }

  function bindEvents() {
    document.querySelectorAll(".view-tab").forEach((tab) => {
      tab.onclick = () => switchView(tab.dataset.view);
      tab.onkeydown = (e) => {
        const tabs = Array.from(document.querySelectorAll(".view-tab"));
        const i = tabs.indexOf(tab);
        if (e.key === "ArrowRight") { tabs[(i + 1) % tabs.length].focus(); tabs[(i + 1) % tabs.length].click(); }
        if (e.key === "ArrowLeft") { tabs[(i - 1 + tabs.length) % tabs.length].focus(); tabs[(i - 1 + tabs.length) % tabs.length].click(); }
      };
    });

    document.querySelectorAll(".stage-btn").forEach((btn) => {
      btn.onclick = () => setStage(Number(btn.dataset.stage));
    });

    document.querySelectorAll(".tour-trigger").forEach((btn) => {
      btn.onclick = () => {
        const key = btn.dataset.tour;
        if (state.activeTour === key) {
          exitTour(false);
        } else {
          state.activeTour = key;
          state.tourStep = 0;
          renderTour();
        }
      };
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && state.activeTour) {
        exitTour(true);
      }
    });

    $("btn-crumb-back").onclick = () => {
      if (!state.activeTour) return;
      const defs = getTourDefinitions();
      const def = defs[state.activeTour];
      state.tourStep = Math.max(0, state.tourStep - 1);
      const step = def.steps[state.tourStep];
      renderTour();
      runTourStepAction(step, { moveFocus: false });
      const target = $("btn-crumb-back").disabled ? $("btn-crumb-next") : $("btn-crumb-back");
      if (target) target.focus({ preventScroll: true });
    };
    $("btn-crumb-next").onclick = () => {
      if (!state.activeTour) return;
      const defs = getTourDefinitions();
      const def = defs[state.activeTour];
      state.tourStep = (state.tourStep + 1) % def.steps.length;
      const step = def.steps[state.tourStep];
      renderTour();
      runTourStepAction(step, { moveFocus: false });
      if (step && !step.href) {
        $("btn-crumb-next").focus({ preventScroll: true });
      }
    };
    $("btn-crumb-brief").onclick = () => {
      const active = state.activeTour;
      switchView("brief");
      const bar = $("tour-bar");
      if (bar) bar.scrollIntoView({ behavior: "instant", block: "start" });
      const trigger = active ? document.querySelector(`.tour-trigger[data-tour="${active}"]`) : null;
      if (trigger) trigger.focus({ preventScroll: true });
    };
    $("btn-crumb-exit").onclick = () => exitTour(true);

    $("btn-tour-back").onclick = () => setStage((state.stage + 2) % 3);
    $("btn-tour-next").onclick = () => setStage((state.stage + 1) % 3);
    $("btn-tour-reset").onclick = () => {
      state.filters = { build: "rc1", os: "all", net: "all", op: "all", cls: "all" };
      $("flt-build").value = "rc1"; $("flt-os").value = "all"; $("flt-net").value = "all"; $("flt-op").value = "all"; $("flt-cls").value = "all";
      closeCellDrawer();
      state.inspectedDefectId = null;
      state.activeTour = null;
      state.tourStep = 0;
      setStage(0);
      switchView("brief");
      window.scrollTo({ top: 0, left: 0, behavior: "instant" });
    };
    $("btn-jump-evidence").onclick = () => { switchView("evidence"); selectTraceNode(4); };
    $("btn-jump-changes").onclick = () => switchView("changes");

    document.querySelectorAll("[data-rc2-mode]").forEach((btn) => {
      btn.onclick = () => { state.rc2Mode = btn.dataset.rc2Mode; renderChanges(); };
    });

    ["flt-build", "flt-os", "flt-net", "flt-op", "flt-cls"].forEach((id) => {
      $(id).onchange = () => {
        state.filters = {
          build: $("flt-build").value,
          os: $("flt-os").value,
          net: $("flt-net").value,
          op: $("flt-op").value,
          cls: $("flt-cls").value,
        };
        renderCoverage();
      };
    });
    $("btn-clear-filters").onclick = () => {
      state.filters = { build: "rc1", os: "all", net: "all", op: "all", cls: "all" };
      $("flt-build").value = "rc1"; $("flt-os").value = "all"; $("flt-net").value = "all"; $("flt-op").value = "all"; $("flt-cls").value = "all";
      renderCoverage();
    };

    const absSel = $("absence-days");
    if (absSel) {
      absSel.onchange = () => renderStaffingPreview();
    }
  }

  async function loadBundle() {
    if (window.location.protocol.startsWith("http")) {
      const resp = await fetch("/api/showcase/bundle", { cache: "no-store" });
      if (!resp.ok) {
        let msg = `Server returned HTTP ${resp.status} while loading release assessment.`;
        try { const err = await resp.json(); if (err.message) msg = err.message; } catch (_) {}
        throw new Error(msg);
      }
      return await resp.json();
    }
    if (window.__SHOWCASE_DATA__) return window.__SHOWCASE_DATA__;
    throw new Error("Offline showcase bundle missing (data/showcase_bundle.js not loaded).");
  }

  async function init() {
    bindEvents();
    try {
      const data = await loadBundle();
      if (
        !data || !data.runs || !data.runs.rc1 || !data.runs.rc2
        || !data.runs.rc1.assessment
        || !data.runs.rc2.assessment_before_review
        || !data.runs.rc2.assessment_after_review
      ) {
        throw new Error("Assessment bundle is incomplete or missing required RC1/RC2 snapshots.");
      }
      state.bundle = data;
      const snap = (data.governance && data.governance.staffing_snapshot) || {};
      if (snap.total_absent_person_days != null && [0, 1, 2].includes(Number(snap.total_absent_person_days))) {
        state.absenceDays = Number(snap.total_absent_person_days);
      }
      $("loading-state").classList.add("hidden");
      renderHeader();
      renderClientBrief();
      renderHero();
      switchView("brief");
    } catch (err) {
      $("loading-state").classList.add("hidden");
      $("pinned-badge").textContent = "UNAVAILABLE";
      $("error-message").textContent = String(err && err.message ? err.message : err);
      $("error-state").classList.remove("hidden");
      const recNote = $("error-recovery-note");
      if (recNote && window.location.pathname.toLowerCase().includes("showcase_expired")) {
        clear(recNote);
        recNote.append(document.createTextNode("To regenerate this expired-exception bundle from the project root, run "));
        recNote.append(el("code", {}, "python -B -m lab demo --seed 42 --scenario expired"));
        recNote.append(document.createTextNode(", then reload this page. Running the demo replaces the saved expired-scenario dashboard data."));
      }
    }
  }

  init();
})();
