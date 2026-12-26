# Proposed Real VM Validation Plan (PLAN ONLY — NOT AUTHORIZED OR EXECUTED)

**Document ID:** `PLAN-VM-001` · **Execution Status:** `DEFERRED — NOT EXECUTED`

> [!IMPORTANT]
> **No Authorization Granted:** This document is a **proposed plan only**. No authorization has been granted, and no virtual machines have been created, started, connected to, provisioned, or modified. Any future execution would require explicit written approval from the responsible Release Owner and IT Infrastructure Security prior to any action.

## 1. Purpose & Separation From Simulator Evidence

Simulator results (`local_integration`, `ui_automation`, `rule_unit_check`, `fixture_replay`) prove API contracts, SQLite persistence, state-machine logic, browser rendering, matrix validation, and decision rules. Running the simulator inside a VM would prove **host compatibility only**. Validating real OS behavior, real service restarts, real authenticated proxy negotiation, and real installer rollbacks would require independent observations under a proposed future mode (`evidence_mode: "vm_execution"`).

**Strict Separation Rule:** Future VM execution results must be stored under their own `runs/<vm-run-id>/` folders and displayed separately from simulator counts. They must never overwrite or merge into simulated pass counts.

## 2. Prioritized Target Profiles

| Priority | Profile ID | Disposable VM Target | Primary Validation Goal |
| --- | --- | --- | --- |
| 1 | `ENV-02` | Windows 11 Pro/Enterprise (isolated authenticated HTTP proxy) | Upgrade `2.0.0 → 2.1.0-rc2`, proxy credential persistence, check-in ≤ 120 s, rollback to `2.0.0` |
| 2 | `ENV-05` | Ubuntu 24.04 LTS (direct isolated VLAN) | Systemd service restart, reconnect, policy sync, rollback |
| 3 | `ENV-07` | macOS (only if authorized disposable Apple host exists) | Smoke check: LaunchDaemon restart, policy sync, baseline health |

## 3. Prerequisites & Isolated Networking

- Dedicated host-only or VLAN-isolated lab subnet with **no route** to production identity providers, corporate endpoints, or the internet.
- Local synthetic proxy container/appliance presenting HTTP 407 authentication with throwaway test credentials.
- Clean gold snapshot created and checksummed for every VM before testing begins.
- Explicit written approval naming host IDs, snapshot IDs, test window, and responsible engineers.

## 4. Ownership Matrix

| Role | Responsibility |
| --- | --- |
| Release Owner (`ROLE-REL-OWNER`) | Signs written authorization and approves test window |
| Infra / Snapshot Owner (`ROLE-INFRA-OWNER`) | Creates, locks, and verifies restoration of clean VM snapshots |
| QA Lead (`ROLE-QA-LEAD`) | Confirms schema alignment (`REQ-*`, `TC-*`, `ENV-*`), reviews raw evidence |
| Engineering Lead (`ROLE-ENG-LEAD`) | Investigates any real OS discrepancy or installer regression |

## 5. Stop Conditions (Immediate Abort & Restore)

1. Any unintended outbound traffic attempt leaving the isolated lab subnet.
2. Unrecoverable OS boot or service corruption requiring snapshot revert.
3. Missing/corrupted snapshot backup or mismatched package signature hash.
4. Any exposure of non-synthetic credentials or host identifiers in collected logs.

## 6. Evidence Schema & Restore Verification

Reuse the exact Phase 0–5 IDs (`REQ-003`, `TC-003`, `ENV-02`, `BUG-001`, `RCA-001`) with extended fields:
- `evidence_mode`: `"vm_execution"`
- `simulated_inputs`: `[]` (or explicit list of any component still simulated, e.g., `["organization"]`)
- `vm_host_id`, `os_build`, `snapshot_id_pre`, `snapshot_id_post`, `proxy_appliance_version`, `run_id`, `limitations`

**Cleanup & Restore Verification:**
1. Export sanitized logs, service status dumps, packet-capture header counts (no payloads/secrets), and DB receipts.
2. Revert VM to `snapshot_id_pre`.
3. Boot restored VM, verify agent version `2.0.0` (or clean baseline), confirm checksum of baseline config, and record `restore_verified: true`.
4. Power off and release disposable lab lease.
