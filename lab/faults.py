"""Fault-injection profiles for simulated product behavior (Phase 3)."""
from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class FaultProfile:
    name: str
    bug_001_drop_proxy: bool = False
    bug_002_duplicate_id_on_retry: bool = False
    bug_003_false_success_rollback: bool = False
    bug_004_inventory_delay: bool = False
    inventory_delay_seconds: int = 1140  # 19 simulated minutes (bounded <= 1200 s pilot limit)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


PROFILES: dict[str, FaultProfile] = {
    "control": FaultProfile(name="control"),
    "baseline": FaultProfile(name="baseline"),
    "rc1": FaultProfile(
        name="rc1",
        bug_001_drop_proxy=True,
        bug_002_duplicate_id_on_retry=True,
        bug_003_false_success_rollback=True,
        bug_004_inventory_delay=True,
        inventory_delay_seconds=1140,
    ),
    "rc2": FaultProfile(
        name="rc2",
        bug_001_drop_proxy=False,
        bug_002_duplicate_id_on_retry=False,
        bug_003_false_success_rollback=False,
        bug_004_inventory_delay=True,
        inventory_delay_seconds=1140,
    ),
    "only_bug_001": FaultProfile(name="only_bug_001", bug_001_drop_proxy=True),
    "only_bug_002": FaultProfile(name="only_bug_002", bug_002_duplicate_id_on_retry=True),
    "only_bug_003": FaultProfile(name="only_bug_003", bug_003_false_success_rollback=True),
    "only_bug_004": FaultProfile(name="only_bug_004", bug_004_inventory_delay=True, inventory_delay_seconds=1140),
}


BUILD_DEFAULT_PROFILE: dict[str, str] = {
    "2.0.0": "baseline",
    "2.1.0-rc1": "rc1",
    "2.1.0-rc2": "rc2",
}


def resolve_fault_profile(build: str, profile_name: str | None = None) -> FaultProfile:
    key = profile_name or BUILD_DEFAULT_PROFILE.get(build, "control")
    if key not in PROFILES:
        raise ValueError(f"Unknown fault profile '{key}'. Available: {sorted(PROFILES)}")
    return PROFILES[key]
