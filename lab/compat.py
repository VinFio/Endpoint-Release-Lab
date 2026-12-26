"""Matrix uniqueness validator, boundary validator, and legacy compatibility fixtures (Phase 2)."""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from typing import Any


CORE_ENV_IDS = ("ENV-01", "ENV-02", "ENV-05", "ENV-06", "ENV-07", "ENV-08")
CORE_OPERATIONS = ("upgrade", "rollback")


def expected_core_keys(build: str) -> list[str]:
    return [f"{env_id}:{op}:{build}" for env_id in CORE_ENV_IDS for op in CORE_OPERATIONS]


def validate_core_matrix(rows: list[Any], build: str) -> dict[str, Any]:
    """Validate exactly one final observation per required 3x2x2 core cell.

    Replaces averaging or implicit pass: duplicates keep count at 12 while
    explicitly flagging every affected duplicate and missing key. Safely ignores
    non-dict rows and non-string keys without raising TypeError/AttributeError.
    """
    required = expected_core_keys(build)
    seen: list[str] = []
    invalid_rows = 0
    if isinstance(rows, list):
        for r in rows:
            if not isinstance(r, dict):
                invalid_rows += 1
                continue
            if r.get("core_matrix"):
                ek = r.get("execution_key")
                if isinstance(ek, str) and ek.strip():
                    seen.append(ek)
                else:
                    invalid_rows += 1
    else:
        invalid_rows = 1
    counts = Counter(seen)
    duplicates = sorted(k for k, c in counts.items() if c > 1 and k in required)
    unexpected = sorted(k for k in counts if k not in required)
    missing = sorted(k for k in required if counts.get(k, 0) == 0)
    valid = (
        invalid_rows == 0
        and len(duplicates) == 0
        and len(missing) == 0
        and len(unexpected) == 0
        and len(seen) == len(required)
    )
    return {
        "valid": valid,
        "required_count": len(required),
        "observed_core_rows": len(seen),
        "unique_required_present": sum(1 for k in required if counts.get(k, 0) > 0),
        "duplicate_keys": duplicates,
        "missing_keys": missing,
        "unexpected_keys": unexpected,
        "invalid_rows": invalid_rows,
        "affected_keys": sorted(set(duplicates) | set(missing) | set(unexpected)),
    }


def evaluate_checkin_measurement(
    value: Any,
    *,
    deadline_seconds: float = 120.0,
    collector_active: bool = True,
    installer_exit_code: int = 0,
    version_matches: bool = True,
    identity_matches: bool = True,
    proxy_auth_status: int = 200,
) -> dict[str, Any]:
    """Strict independent check-in oracle (A2.2 & A2.3).

    Distinguishes:
    - evidence_gap (collector stopped)
    - invalid_measurement (negative, non-numeric, NaN, inf, None)
    - product_timeout (> 120 s)
    - product_failure (bad installer exit, version mismatch, identity mismatch, HTTP 407)
    """
    if not collector_active:
        return {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": "Telemetry collector was stopped; no trustworthy check-in timestamp was recorded.",
        }

    reasons: list[str] = []
    if installer_exit_code != 0:
        reasons.append(f"installer_exit_code={installer_exit_code}")
    if not version_matches:
        reasons.append("version_mismatch")
    if not identity_matches:
        reasons.append("identity_mismatch")
    if proxy_auth_status == 407:
        reasons.append("proxy_auth_407_no_signal")

    if value is None:
        if proxy_auth_status == 407:
            return {
                "status": "failed",
                "classification": "product_failure",
                "reason": "No valid check-in received by 120 s due to HTTP 407 proxy rejection.",
                "reasons": reasons + ["no_signal_by_120s"],
            }
        return {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": "Check-in measurement is missing.",
            "reasons": reasons + ["missing_measurement"],
        }

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return {
            "status": "blocked",
            "classification": "invalid_measurement",
            "reason": f"Non-numeric check-in time rejected: {value!r}",
        }

    if math.isnan(value) or math.isinf(value) or value < 0:
        return {
            "status": "blocked",
            "classification": "invalid_measurement",
            "reason": f"Invalid negative or non-finite check-in time rejected: {value!r}",
        }

    if value > deadline_seconds:
        reasons.append(f"product_timeout_{value}s_gt_{deadline_seconds}s")
        return {
            "status": "failed",
            "classification": "product_timeout",
            "reason": f"Check-in arrived at {value} s, exceeding the {deadline_seconds} s inclusive deadline.",
            "reasons": reasons,
        }

    if reasons:
        return {
            "status": "failed",
            "classification": "product_failure",
            "reason": f"Timely check-in ({value} s) failed independent integrity checks: {', '.join(reasons)}",
            "reasons": reasons,
        }

    return {
        "status": "passed",
        "classification": "verified_pass",
        "reason": f"Verified check-in at {value} s (<= {deadline_seconds} s inclusive), exit 0, version and identity match.",
        "reasons": [],
    }


def load_compat_fixtures(spec_dir: Path) -> list[dict[str, Any]]:
    doc = json.loads((spec_dir / "compat_fixtures.json").read_text(encoding="utf-8"))
    return doc["fixtures"]
