"""Pydantic models for the loopback laboratory API."""
from __future__ import annotations

from enum import Enum
from typing import Any
from pydantic import BaseModel, Field, field_validator


class AgentState(str, Enum):
    REGISTERED = "registered"
    UPDATING = "updating"
    RESTARTING = "restarting"
    AWAITING_CHECK_IN = "awaiting_check_in"
    AWAITING_REBOOT = "awaiting_reboot"
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    RECOVERY_REQUIRED = "recovery_required"


class CreateRunRequest(BaseModel):
    run_id: str | None = None
    build: str = Field(..., min_length=1)
    seed: int = 42
    fault_profile: str = "control"
    notes: str = ""


class RegisterRequest(BaseModel):
    stable_device_key: str = Field(..., min_length=3, max_length=128)
    hostname: str = Field(..., min_length=2, max_length=128)
    env_id: str = Field(..., min_length=3, max_length=32)
    os_family: str = Field(..., min_length=2, max_length=32)
    network_mode: str = Field(..., min_length=2, max_length=32)
    agent_version: str = Field(..., min_length=1, max_length=32)
    proxy_configured: bool = False
    policy_revision: str = "rev-1"
    inventory_revision: str = "inv-1"
    idempotency_key: str | None = None
    sim_elapsed_seconds: float = Field(0.0, ge=0.0)
    correlation_id: str | None = None
    simulate_lost_response: bool = False


class DeployRequest(BaseModel):
    device_id: str = Field(..., min_length=3)
    target_version: str = Field(..., min_length=1)
    desired_policy_revision: str = "rev-2"
    idempotency_key: str = Field(..., min_length=3)
    package_hash: str = "sha256:synthetic-valid"
    free_disk_mb: int = Field(2048, ge=0)
    sim_elapsed_seconds: float = Field(0.0, ge=0.0)
    correlation_id: str | None = None
    pending_reboot: bool = False


class HeartbeatRequest(BaseModel):
    device_id: str = Field(..., min_length=3)
    reported_version: str = Field(..., min_length=1)
    reported_policy_revision: str = Field(..., min_length=1)
    installer_exit_code: int = 0
    proxy_auth_status: int = 200
    sim_elapsed_seconds: float = Field(..., ge=0.0)
    elapsed_since_restart_seconds: float = Field(..., ge=0.0)
    collector_active: bool = True
    correlation_id: str | None = None
    identity_echo: str | None = None

    @field_validator("elapsed_since_restart_seconds")
    @classmethod
    def check_finite_non_negative(cls, v: float) -> float:
        if v < 0 or v != v:  # reject negative & NaN
            raise ValueError("elapsed_since_restart_seconds must be a finite non-negative number")
        return v


class InventoryRequest(BaseModel):
    device_id: str = Field(..., min_length=3)
    inventory_revision: str = Field(..., min_length=1)
    reported_version: str = Field(..., min_length=1)
    sim_elapsed_seconds: float = Field(..., ge=0.0)
    lag_seconds: float = Field(..., ge=0.0)
    correlation_id: str | None = None


class PolicySyncRequest(BaseModel):
    device_id: str = Field(..., min_length=3)
    reported_policy_revision: str = Field(..., min_length=1)
    desired_policy_revision: str = Field(..., min_length=1)
    sim_elapsed_seconds: float = Field(..., ge=0.0)
    correlation_id: str | None = None


class RollbackRequest(BaseModel):
    device_id: str = Field(..., min_length=3)
    target_version: str = Field("2.0.0", min_length=1)
    target_policy_revision: str = "rev-1"
    idempotency_key: str = Field(..., min_length=3)
    observed_version_after_restart: str | None = None
    observed_policy_after_restart: str | None = None
    checkin_elapsed_seconds: float | None = Field(None, ge=0.0)
    interrupted: bool = False
    sim_elapsed_seconds: float = Field(0.0, ge=0.0)
    correlation_id: str | None = None


class ApiError(BaseModel):
    error_code: str
    message: str
    request_id: str
    details: dict[str, Any] = Field(default_factory=dict)
