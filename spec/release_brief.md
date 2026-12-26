# Endpoint Management Agent 2.1.0 — Release Brief

**Document ID:** `DOC-BRIEF-001` · **Version:** `1.0` · **Classification:** Fictional local QA demonstration

> **First Question:** *Can we safely start the rollout?*

## 1. Business Context & Release Window

A fictional enterprise (**Northstar Systems Group**, synthetic scenario) manages a fleet of **10,000 endpoints** across Windows workstations, Windows servers, Ubuntu Linux, and macOS. The team has **five business days** to evaluate agent release **2.1.0** against the stable baseline **2.0.0** and issue a recommendation on whether to authorize a limited pilot.

> **Scope Disclosure:** The 10,000-endpoint fleet size is **business context only**. A failure observed in one simulated environment profile provides **no statistical estimate** of affected fleet size.

## 2. Primary Business Risk

A silent management-plane disconnect during upgrade: the Windows installer reports exit code `0` (success), yet the management service loses contact with the endpoint behind an authenticated proxy, potentially stranding devices without remote control or a working rollback path.

## 3. Build Lineage

| Build | Role | Expected Narrative |
| --- | --- | --- |
| `2.0.0` | Stable baseline | Record identity, version, inventory, connectivity, and policy state prior to upgrade |
| `2.1.0-rc1` | Faulty candidate | Pause rollout (**NO-GO**): critical proxy disconnect, duplicate identity on retry, and false-success rollback |
| `2.1.0-rc2` | Corrected candidate | Verify all mandatory paths, review bounded inventory delay (**HOLD** before risk acceptance; **CONDITIONAL GO** limited pilot after valid acceptance) |

## 4. Target Audiences

1. **Executive / Non-technical decision-makers:** Decide within two minutes whether to pause, hold, or authorize a strictly bounded pilot, with plain-language impact and accountable next steps.
2. **QA Leads & Engineering:** Trace any recommendation backward to exact requirements, risks, test cases, environment profiles, raw SQLite/API observations, defect reports, root-cause analyses, and retests.

## 5. Evidence Model & Labels

Every verification record carries **two independent labels**:

- **Check catalog:** `34` defined checks — `28` business acceptance checks and `1` UI automation check (`29` scored gate checks), plus `3` rule-engine unit checks and `2` legacy compatibility fixtures reported separately outside the gate.
- **Execution mode (implemented):** `local_integration` | `ui_automation` | `rule_unit_check` | `fixture_replay`
- **Proposed future mode (not executed):** `vm_execution` (see `verification/vm-validation-plan.md` — plan only, not authorized or executed)
- **Simulated inputs:** any subset of `device`, `clock`, `network`, `organization`

A real loopback FastAPI service receiving a simulated agent heartbeat is labeled `local_integration` with simulated `device`, `clock`, and `network` inputs. A browser screenshot proves UI rendering only and **cannot** establish endpoint OS behavior.

## 6. Boundaries, Exclusions & Disclosures

- **Local simulation only:** Endpoint OS behavior, installer execution, proxy HTTP 407 responses, restarts, and virtual time are simulated inside an isolated loopback laboratory (`127.0.0.1`). No real services, registries, system proxies, package stores, or virtual machines are touched.
- **No deployment capability:** The dashboard and CLI cannot approve, trigger, or publish a real rollout.
- **Explicit exclusions (out of scope for Phases 0–7):** Real OS installer binaries, Active Directory/Kerberos proxy authentication, live WAN latency/packet loss, multi-tenant cloud backend load testing, security penetration testing, and live VM execution (proposed future plan only — not authorized or executed).
- **No external data or claims:** All roles, device IDs, and organizations are synthetic. Nothing in this kit represents client employment, production validation, or measured commercial impact.
- **AI assistance disclosure:** Specification scaffolding, simulation harness code, documentation, and the interactive dashboard design were produced with AI assistance under human-directed QA architecture and verified locally via reproducible commands.

## 7. Fictional Accountability Matrix

| Fictional Role | Owner ID | Responsibility |
| --- | --- | --- |
| Release Owner (VP IT Operations) | `ROLE-REL-OWNER` | Accepts residual business risk, authorizes any limited pilot |
| QA Lead | `ROLE-QA-LEAD` | Owns test strategy, evidence integrity, and GO/HOLD/NO-GO recommendation |
| Endpoint Engineering Lead | `ROLE-ENG-LEAD` | Owns root-cause investigation, code fixes, and candidate builds |
| IT Operations Lead | `ROLE-OPS-LEAD` | Executes monitoring, manual verification, and pilot pause/restore procedures |
