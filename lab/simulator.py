"""Deterministic endpoint agent simulator communicating with the lab API over HTTPX."""
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass
from typing import Any

import httpx

from lab.clock import VirtualClock
from lab.faults import FaultProfile


def deterministic_delay(seed: int, key: str, low: int, high: int) -> int:
    digest = hashlib.sha256(f"{seed}:{key}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))
    return rng.randint(low, high)


@dataclass
class SimulatedAgent:
    stable_device_key: str
    hostname: str
    env_id: str
    os_family: str
    network_mode: str
    proxy_configured: bool
    installed_version: str = "2.0.0"
    policy_revision: str = "rev-1"
    inventory_revision: str = "inv-1"
    device_id: str | None = None


def run_agent_upgrade_flow(
    client: httpx.Client,
    *,
    run_id: str,
    seed: int,
    agent: SimulatedAgent,
    target_version: str,
    profile: FaultProfile,
    clock: VirtualClock,
    correlation_id: str,
    desired_policy_revision: str = "rev-2",
    package_hash: str = "sha256:synthetic-valid",
    free_disk_mb: int = 2048,
    pending_reboot: bool = False,
    network_drop_seconds: int = 0,
    backend_timeout_first_attempt: bool = False,
    collector_active: bool = True,
    override_checkin_seconds: int | None = None,
    override_reported_version: str | None = None,
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    """Execute register -> deploy -> simulated restart -> heartbeat -> policy -> inventory."""
    reg_resp = client.post(
        f"/api/runs/{run_id}/register",
        json={
            "stable_device_key": agent.stable_device_key,
            "hostname": agent.hostname,
            "env_id": agent.env_id,
            "os_family": agent.os_family,
            "network_mode": agent.network_mode,
            "agent_version": agent.installed_version,
            "proxy_configured": agent.proxy_configured,
            "policy_revision": agent.policy_revision,
            "inventory_revision": agent.inventory_revision,
            "sim_elapsed_seconds": clock.sim_seconds,
            "correlation_id": correlation_id,
        },
    )
    reg_resp.raise_for_status()
    agent.device_id = reg_resp.json()["device_id"]

    clock.advance(4.0)
    dep_resp = client.post(
        f"/api/runs/{run_id}/deploy",
        json={
            "device_id": agent.device_id,
            "target_version": target_version,
            "desired_policy_revision": desired_policy_revision,
            "idempotency_key": idempotency_key or f"dep-{correlation_id}",
            "package_hash": package_hash,
            "free_disk_mb": free_disk_mb,
            "sim_elapsed_seconds": clock.sim_seconds,
            "correlation_id": correlation_id,
            "pending_reboot": pending_reboot,
        },
    )

    if dep_resp.status_code in (400, 409):
        return {
            "device_id": agent.device_id,
            "deploy_status_code": dep_resp.status_code,
            "deploy_body": dep_resp.json(),
            "installer_exit_code": 1603 if dep_resp.status_code == 400 else 112,
            "proxy_auth_status": 200,
            "checkin_elapsed_seconds": None,
            "reported_version": agent.installed_version,
            "aborted_safely": True,
        }

    dep_resp.raise_for_status()
    dep_body = dep_resp.json()

    if pending_reboot:
        return {
            "device_id": agent.device_id,
            "deploy_status_code": dep_resp.status_code,
            "deploy_body": dep_body,
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_elapsed_seconds": None,
            "reported_version": agent.installed_version,
            "pending_reboot": True,
        }

    # Simulated installer succeeds (exit code 0) and replaces binary
    agent.installed_version = override_reported_version or target_version
    agent.policy_revision = desired_policy_revision

    # Fault BUG-001: Windows authenticated proxy settings are lost during upgrade!
    proxy_lost = (
        profile.bug_001_drop_proxy
        and agent.os_family in ("windows", "windows_server")
        and agent.network_mode in ("proxy", "restricted_proxy")
    )

    if override_checkin_seconds is not None:
        restart_to_checkin = int(override_checkin_seconds)
    else:
        base_delay = deterministic_delay(seed, f"{agent.env_id}:upgrade:{target_version}", 38, 68)
        restart_to_checkin = base_delay + network_drop_seconds + (14 if backend_timeout_first_attempt else 0)

    if backend_timeout_first_attempt:
        clock.advance(12.0)
        # First retry attempt simulated timeout recorded as failed receipt
        client.post(
            f"/api/runs/{run_id}/heartbeat",
            json={
                "device_id": agent.device_id,
                "reported_version": agent.installed_version,
                "reported_policy_revision": agent.policy_revision,
                "installer_exit_code": 0,
                "proxy_auth_status": 504,
                "sim_elapsed_seconds": clock.sim_seconds,
                "elapsed_since_restart_seconds": 12.0,
                "collector_active": True,
                "correlation_id": correlation_id,
            },
        )
        clock.advance(max(1.0, restart_to_checkin - 12.0))
    else:
        clock.advance(120.0 if proxy_lost else float(restart_to_checkin))

    proxy_status = 407 if proxy_lost else 200
    hb_elapsed = 120.0 if proxy_lost else float(restart_to_checkin)
    hb_resp = client.post(
        f"/api/runs/{run_id}/heartbeat",
        json={
            "device_id": agent.device_id,
            "reported_version": agent.installed_version,
            "reported_policy_revision": agent.policy_revision,
            "installer_exit_code": 0,
            "proxy_auth_status": proxy_status,
            "sim_elapsed_seconds": clock.sim_seconds,
            "elapsed_since_restart_seconds": hb_elapsed,
            "collector_active": collector_active,
            "correlation_id": correlation_id,
            "identity_echo": agent.stable_device_key,
        },
    )

    pol_resp = None
    inv_resp = None
    if proxy_status == 200 and collector_active:
        pol_resp = client.post(
            f"/api/runs/{run_id}/policy",
            json={
                "device_id": agent.device_id,
                "reported_policy_revision": agent.policy_revision,
                "desired_policy_revision": desired_policy_revision,
                "sim_elapsed_seconds": clock.sim_seconds,
                "correlation_id": correlation_id,
            },
        ).json()
        inv_lag = (
            float(profile.inventory_delay_seconds)
            if profile.bug_004_inventory_delay
            else float(deterministic_delay(seed, f"{agent.env_id}:inv", 180, 540))
        )
        inv_resp = client.post(
            f"/api/runs/{run_id}/inventory",
            json={
                "device_id": agent.device_id,
                "inventory_revision": f"inv-{target_version}",
                "reported_version": agent.installed_version,
                "sim_elapsed_seconds": clock.sim_seconds + inv_lag,
                "lag_seconds": inv_lag,
                "correlation_id": correlation_id,
            },
        ).json()

    # For BUG-001 (HTTP 407), server never received a valid check-in within 120 s -> checkin_elapsed_seconds is None!
    return {
        "device_id": agent.device_id,
        "deploy_status_code": dep_resp.status_code,
        "deploy_body": dep_body,
        "installer_exit_code": 0,
        "proxy_auth_status": proxy_status,
        "checkin_elapsed_seconds": None if (proxy_lost or not collector_active) else float(restart_to_checkin),
        "reported_version": agent.installed_version,
        "heartbeat_status_code": hb_resp.status_code,
        "heartbeat_body": hb_resp.json(),
        "policy_body": pol_resp,
        "inventory_body": inv_resp,
        "collector_active": collector_active,
    }


def run_agent_rollback_flow(
    client: httpx.Client,
    *,
    run_id: str,
    seed: int,
    agent: SimulatedAgent,
    from_version: str,
    profile: FaultProfile,
    clock: VirtualClock,
    correlation_id: str,
    interrupted: bool = False,
) -> dict[str, Any]:
    """Enroll on candidate build, then execute rollback targeting 2.0.0."""
    agent.installed_version = from_version
    agent.policy_revision = "rev-2"
    reg_resp = client.post(
        f"/api/runs/{run_id}/register",
        json={
            "stable_device_key": agent.stable_device_key,
            "hostname": agent.hostname,
            "env_id": agent.env_id,
            "os_family": agent.os_family,
            "network_mode": agent.network_mode,
            "agent_version": from_version,
            "proxy_configured": agent.proxy_configured,
            "policy_revision": "rev-2",
            "inventory_revision": f"inv-{from_version}",
            "sim_elapsed_seconds": clock.sim_seconds,
            "correlation_id": correlation_id,
        },
    )
    reg_resp.raise_for_status()
    agent.device_id = reg_resp.json()["device_id"]

    clock.advance(8.0)
    checkin_s = float(deterministic_delay(seed, f"{agent.env_id}:rollback:{from_version}", 34, 62))
    if not interrupted and not profile.bug_003_false_success_rollback:
        agent.installed_version = "2.0.0"
        agent.policy_revision = "rev-1"

    rb_resp = client.post(
        f"/api/runs/{run_id}/rollback",
        json={
            "device_id": agent.device_id,
            "target_version": "2.0.0",
            "target_policy_revision": "rev-1",
            "idempotency_key": f"rb-{correlation_id}",
            "observed_version_after_restart": agent.installed_version,
            "observed_policy_after_restart": agent.policy_revision,
            "checkin_elapsed_seconds": None if interrupted else checkin_s,
            "interrupted": interrupted,
            "sim_elapsed_seconds": clock.sim_seconds + checkin_s,
            "correlation_id": correlation_id,
        },
    )
    rb_resp.raise_for_status()
    rb_body = rb_resp.json()
    return {
        "device_id": agent.device_id,
        "rollback_body": rb_body,
        "checkin_elapsed_seconds": None if interrupted else checkin_s,
    }
