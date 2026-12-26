"""Deterministic agent state machine and independent health computation."""
from __future__ import annotations

from lab.models import AgentState


ALLOWED_TRANSITIONS: dict[AgentState, set[AgentState]] = {
    AgentState.REGISTERED: {
        AgentState.UPDATING,
        AgentState.HEALTHY,
        AgentState.DEGRADED,
        AgentState.RECOVERY_REQUIRED,
    },
    AgentState.UPDATING: {
        AgentState.RESTARTING,
        AgentState.AWAITING_REBOOT,
        AgentState.HEALTHY,
        AgentState.DEGRADED,
        AgentState.RECOVERY_REQUIRED,
    },
    AgentState.RESTARTING: {
        AgentState.AWAITING_CHECK_IN,
        AgentState.AWAITING_REBOOT,
        AgentState.RECOVERY_REQUIRED,
    },
    AgentState.AWAITING_CHECK_IN: {
        AgentState.HEALTHY,
        AgentState.DEGRADED,
        AgentState.RECOVERY_REQUIRED,
        AgentState.UPDATING,
    },
    AgentState.AWAITING_REBOOT: {
        AgentState.RESTARTING,
        AgentState.AWAITING_CHECK_IN,
        AgentState.DEGRADED,
        AgentState.RECOVERY_REQUIRED,
    },
    AgentState.HEALTHY: {
        AgentState.UPDATING,
        AgentState.RESTARTING,
        AgentState.DEGRADED,
        AgentState.RECOVERY_REQUIRED,
        AgentState.HEALTHY,
    },
    AgentState.DEGRADED: {
        AgentState.UPDATING,
        AgentState.RESTARTING,
        AgentState.AWAITING_CHECK_IN,
        AgentState.HEALTHY,
        AgentState.RECOVERY_REQUIRED,
        AgentState.DEGRADED,
    },
    AgentState.RECOVERY_REQUIRED: {
        AgentState.RESTARTING,
        AgentState.AWAITING_CHECK_IN,
        AgentState.HEALTHY,
        AgentState.RECOVERY_REQUIRED,
    },
}


def can_transition(current: AgentState, nxt: AgentState) -> bool:
    return nxt in ALLOWED_TRANSITIONS.get(current, set())


def evaluate_endpoint_health(
    *,
    installer_exit_code: int,
    desired_version: str,
    reported_version: str | None,
    expected_identity: str,
    reported_identity: str | None,
    proxy_auth_status: int | None,
    checkin_elapsed_seconds: float | None,
    deadline_seconds: float = 120.0,
    pending_reboot: bool = False,
    collector_active: bool = True,
) -> tuple[AgentState, list[str]]:
    """Compute endpoint health independently from observed state.

    An installer exit code of 0 only confirms the install step, never health.
    """
    reasons: list[str] = []

    if pending_reboot:
        reasons.append("pending_reboot_not_cleared")
        return AgentState.AWAITING_REBOOT, reasons

    if not collector_active:
        reasons.append("evidence_gap_collector_stopped")
        return AgentState.DEGRADED, reasons

    if installer_exit_code != 0:
        reasons.append(f"installer_failed_exit_{installer_exit_code}")

    if proxy_auth_status == 407:
        reasons.append("proxy_authentication_required_407")

    if reported_version is None or reported_version != desired_version:
        reasons.append(f"version_mismatch_expected_{desired_version}_got_{reported_version}")

    if reported_identity is None or reported_identity != expected_identity:
        reasons.append(f"identity_mismatch_expected_{expected_identity}_got_{reported_identity}")

    if checkin_elapsed_seconds is None:
        reasons.append("no_checkin_received_within_deadline")
    elif checkin_elapsed_seconds > deadline_seconds:
        reasons.append(f"checkin_timeout_{checkin_elapsed_seconds}s_gt_{deadline_seconds}s")

    if not reasons:
        return AgentState.HEALTHY, []

    if any(
        r.startswith(("installer_failed", "proxy_authentication_required", "no_checkin_received", "version_mismatch", "identity_mismatch"))
        for r in reasons
    ):
        return AgentState.RECOVERY_REQUIRED, reasons

    return AgentState.DEGRADED, reasons
