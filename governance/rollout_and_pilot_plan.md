# Limited Pilot & Rollback Plan — Endpoint Agent 2.1.0-rc2

**Document ID:** `GOV-PILOT-001` · **Status:** `PROPOSED_NOT_STARTED` *(no pilot has started; no real deployment capability exists)*

## Pilot Scope
- **Fraction:** 1% of fictional 10,000-endpoint fleet (**100 context-only devices** across verified OS/network profiles).
- **Observation Window:** 60 minutes.
- **Prerequisite:** Valid signed `EXC-BUG004-RC2` exception (unexpired) + passing RC2 P0/core regression.
- **Note:** Real fleet pilot outcomes are **not** reported as executed facts in this lab kit.

## Hard Stop Conditions (Immediate Pause)
1. Any verified loss of management contact beyond 120 seconds post-restart.
2. Any failed or unverified rollback (observed version/policy mismatch).
3. Any new duplicate logical device identity after retry.
4. Any inventory delay exceeding the accepted **20-minute (1,200 s)** bound.

## Operational Ownership
| Action | Accountable Role |
| --- | --- |
| Pause pilot expansion | IT Operations Lead (`ROLE-OPS-LEAD`) |
| Investigate root cause | Endpoint Engineering Lead (`ROLE-ENG-LEAD`) |
| Restore endpoints to `2.0.0` | IT Operations Lead (`ROLE-OPS-LEAD`) |
| Confirm recovery | QA Lead (`ROLE-QA-LEAD`) — requires server-verified version `2.0.0`, policy `rev-1`, and heartbeat receipt <= 120 s |
| Authorize expansion past 1% | Release Owner (`ROLE-REL-OWNER`) — separate post-pilot review |

## Manual Verification Procedure (Mitigating `BUG-004`)
Before executing any inventory-dependent remote action during the 60-minute window, Operations verifies the live endpoint version and policy directly from the heartbeat receipt table rather than relying on the delayed inventory snapshot.
