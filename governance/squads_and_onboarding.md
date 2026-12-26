# Squad Charters, Roles & New-Tester Onboarding

**Document ID:** `GOV-SQD-001` · **Headcount:** 19 fictional staff (1 QA Lead + 2 squads of 9)

## Organization & Non-Double-Counted Capacity

- **QA Lead (1)** — Strategy, gate recommendation, executive communications, cross-squad risk review (6 net h/day; counted once).
- **Squad A — Deployment & Recovery (9):** 1 Team Lead, 4 functional testers, 2 technical testers, 1 TestOps specialist, 1 automation engineer.
  - *Mission:* Baseline enrollment, upgrade engine, atomic rollback, disk/package failure paths, Windows Server recovery extras (`ENV-01`–`ENV-04`).
- **Squad B — Connectivity, Policy, Inventory & API (9):** 1 Team Lead, 4 functional testers, 2 technical testers, 1 TestOps specialist, 1 automation engineer.
  - *Mission:* Authenticated proxy persistence, Ubuntu/macOS matrix (`ENV-05`–`ENV-08`), policy drift detection, inventory freshness, lost-response idempotency, API integrity.

## Capacity Accounting Rules

- **Baseline:** `19 × 5 × 6 = 570` net person-hours. Ceremonies and meetings are already excluded.
- **Planned:** `452` person-hours → `118` aggregate unallocated headroom.
- **Separate units:** Person-hours ≠ environment-hours ≠ elapsed clock time. Automated lab runtime never substitutes for staffed manual cycle time.

## New-Tester Onboarding Checklist

- [ ] Read `spec/release_brief.md` and `governance/strategy.md`.
- [ ] Run `python -m lab doctor` and `python -m lab demo --seed 42` locally.
- [ ] Explain the difference between **execution mode** (`local_integration`) and **simulated inputs** (`device`, `clock`, `network`).
- [ ] Trace `REQ-003 → BUG-001 → RCA-001 → RC2 retest → CONDITIONAL GO`.
- [ ] Explain why `installer_exit_code == 0` alone never establishes endpoint health.
- [ ] Complete the 15-minute readiness exercise below before owning a matrix cell.

## Readiness Exercise (15 Minutes)

> *Scenario:* A Windows 11 proxy upgrade returns `installer_exit_code = 0`. No heartbeat appears in SQLite at 120 simulated seconds, and a collector log reports `proxy_auth_status = 407`. Meanwhile, a separate legacy fixture shows a heartbeat at `186 s`.
>
> **Task:** (1) Classify the Windows 11 proxy failure (`product_failure`, not `evidence_gap`), (2) confirm whether the `186 s` fixture should be plotted on the BUG-001 timeline (**No** — separate compatibility fixture), and (3) state the resulting release gate (`NO-GO`, non-waivable P0/Critical).
