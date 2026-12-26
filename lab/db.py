"""Run-scoped SQLite repository for the local endpoint laboratory.

Stores server receipts separately from simulated agent state.
Every query is scoped explicitly to run_id.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import sqlite3
from pathlib import Path
from typing import Any, Iterator

from lab.clock import utc_now_iso


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    build TEXT NOT NULL,
    seed INTEGER NOT NULL,
    fault_profile TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT '',
    created_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS endpoints (
    device_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    stable_device_key TEXT NOT NULL,
    hostname TEXT NOT NULL,
    env_id TEXT NOT NULL,
    os_family TEXT NOT NULL,
    network_mode TEXT NOT NULL,
    desired_version TEXT NOT NULL,
    reported_version TEXT NOT NULL,
    desired_policy_revision TEXT NOT NULL,
    reported_policy_revision TEXT NOT NULL,
    inventory_revision TEXT NOT NULL,
    inventory_updated_sim_s REAL NOT NULL DEFAULT 0.0,
    proxy_configured INTEGER NOT NULL DEFAULT 0,
    agent_state TEXT NOT NULL,
    health_state TEXT NOT NULL,
    last_heartbeat_sim_s REAL,
    last_checkin_elapsed_s REAL,
    created_at_utc TEXT NOT NULL,
    updated_at_utc TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id)
);

CREATE TABLE IF NOT EXISTS registration_attempts (
    attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    stable_device_key TEXT NOT NULL,
    assigned_device_id TEXT NOT NULL,
    idempotency_key TEXT,
    response_delivered INTEGER NOT NULL,
    duplicate_created INTEGER NOT NULL,
    request_id TEXT NOT NULL,
    correlation_id TEXT NOT NULL,
    sim_elapsed_seconds REAL NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id)
);

CREATE TABLE IF NOT EXISTS deployments (
    deployment_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    device_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    target_version TEXT NOT NULL,
    package_hash TEXT NOT NULL,
    free_disk_mb INTEGER NOT NULL,
    installer_exit_code INTEGER,
    status TEXT NOT NULL,
    reason TEXT NOT NULL DEFAULT '',
    sim_elapsed_seconds REAL NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    UNIQUE(run_id, idempotency_key),
    FOREIGN KEY(run_id) REFERENCES runs(run_id),
    FOREIGN KEY(device_id) REFERENCES endpoints(device_id)
);

CREATE TABLE IF NOT EXISTS heartbeats (
    heartbeat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    device_id TEXT NOT NULL,
    reported_version TEXT NOT NULL,
    reported_policy_revision TEXT NOT NULL,
    installer_exit_code INTEGER NOT NULL,
    proxy_auth_status INTEGER NOT NULL,
    collector_active INTEGER NOT NULL,
    elapsed_since_restart_seconds REAL NOT NULL,
    sim_elapsed_seconds REAL NOT NULL,
    accepted INTEGER NOT NULL,
    computed_health TEXT NOT NULL,
    reasons_json TEXT NOT NULL,
    request_id TEXT NOT NULL,
    correlation_id TEXT NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id),
    FOREIGN KEY(device_id) REFERENCES endpoints(device_id)
);

CREATE TABLE IF NOT EXISTS inventory_snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    device_id TEXT NOT NULL,
    inventory_revision TEXT NOT NULL,
    reported_version TEXT NOT NULL,
    lag_seconds REAL NOT NULL,
    within_objective INTEGER NOT NULL,
    sim_elapsed_seconds REAL NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id),
    FOREIGN KEY(device_id) REFERENCES endpoints(device_id)
);

CREATE TABLE IF NOT EXISTS policy_snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    device_id TEXT NOT NULL,
    desired_policy_revision TEXT NOT NULL,
    reported_policy_revision TEXT NOT NULL,
    drift_detected INTEGER NOT NULL,
    sim_elapsed_seconds REAL NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id),
    FOREIGN KEY(device_id) REFERENCES endpoints(device_id)
);

CREATE TABLE IF NOT EXISTS rollbacks (
    rollback_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    device_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    target_version TEXT NOT NULL,
    target_policy_revision TEXT NOT NULL,
    api_reported_status TEXT NOT NULL,
    observed_version TEXT,
    observed_policy_revision TEXT,
    verified_status TEXT NOT NULL,
    checkin_elapsed_seconds REAL,
    sim_elapsed_seconds REAL NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id),
    FOREIGN KEY(device_id) REFERENCES endpoints(device_id)
);

CREATE TABLE IF NOT EXISTS events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    correlation_id TEXT NOT NULL,
    component TEXT NOT NULL,
    event_name TEXT NOT NULL,
    recorded_at_utc TEXT NOT NULL,
    sim_elapsed_seconds REAL NOT NULL,
    details_json TEXT NOT NULL,
    FOREIGN KEY(run_id) REFERENCES runs(run_id)
);
"""


def sanitize_details(details: dict[str, Any]) -> dict[str, Any]:
    redacted_keys = {"password", "secret", "token", "proxy_password", "authorization", "credential"}
    cleaned: dict[str, Any] = {}
    for k, v in details.items():
        if k.lower() in redacted_keys:
            cleaned[k] = "[REDACTED]"
        else:
            cleaned[k] = v
    return cleaned


class LabDB:
    """Thread-safe SQLite wrapper using fresh connections per operation."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)

    def log_event(
        self,
        conn: sqlite3.Connection,
        *,
        run_id: str,
        correlation_id: str,
        component: str,
        event_name: str,
        sim_elapsed_seconds: float,
        details: dict[str, Any],
    ) -> int:
        cur = conn.execute(
            """
            INSERT INTO events (run_id, correlation_id, component, event_name, recorded_at_utc, sim_elapsed_seconds, details_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                correlation_id,
                component,
                event_name,
                utc_now_iso(),
                round(float(sim_elapsed_seconds), 3),
                json.dumps(sanitize_details(details), sort_keys=True),
            ),
        )
        return int(cur.lastrowid)

    def create_run(self, run_id: str, build: str, seed: int, fault_profile: str, notes: str = "") -> dict[str, Any]:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO runs (run_id, build, seed, fault_profile, notes, created_at_utc) VALUES (?, ?, ?, ?, ?, ?)",
                (run_id, build, seed, fault_profile, notes, now),
            )
            self.log_event(
                conn,
                run_id=run_id,
                correlation_id=f"corr-{run_id}",
                component="lab_api",
                event_name="run_created",
                sim_elapsed_seconds=0.0,
                details={"build": build, "seed": seed, "fault_profile": fault_profile},
            )
        return {"run_id": run_id, "build": build, "seed": seed, "fault_profile": fault_profile, "created_at_utc": now}

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
            return dict(row) if row else None

    def list_runs(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM runs ORDER BY created_at_utc ASC").fetchall()
            return [dict(r) for r in rows]

    def list_endpoints(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM endpoints WHERE run_id = ? ORDER BY created_at_utc ASC, device_id ASC",
                (run_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_endpoints_by_stable_key(self, run_id: str, stable_device_key: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM endpoints WHERE run_id = ? AND stable_device_key = ? ORDER BY device_id ASC",
                (run_id, stable_device_key),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_endpoint(self, run_id: str, device_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM endpoints WHERE run_id = ? AND device_id = ?",
                (run_id, device_id),
            ).fetchone()
            return dict(row) if row else None

    def get_events(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM events WHERE run_id = ? ORDER BY seq ASC", (run_id,)).fetchall()
            out = []
            for r in rows:
                item = dict(r)
                item["details"] = json.loads(item.pop("details_json"))
                out.append(item)
            return out

    def get_heartbeats(self, run_id: str, device_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if device_id:
                rows = conn.execute(
                    "SELECT * FROM heartbeats WHERE run_id = ? AND device_id = ? ORDER BY heartbeat_id ASC",
                    (run_id, device_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM heartbeats WHERE run_id = ? ORDER BY heartbeat_id ASC",
                    (run_id,),
                ).fetchall()
            out = []
            for r in rows:
                item = dict(r)
                item["reasons"] = json.loads(item.pop("reasons_json"))
                out.append(item)
            return out

    def get_rollbacks(self, run_id: str, device_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if device_id:
                rows = conn.execute(
                    "SELECT * FROM rollbacks WHERE run_id = ? AND device_id = ? ORDER BY recorded_at_utc ASC",
                    (run_id, device_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM rollbacks WHERE run_id = ? ORDER BY recorded_at_utc ASC",
                    (run_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def get_registration_attempts(self, run_id: str, stable_device_key: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if stable_device_key:
                rows = conn.execute(
                    "SELECT * FROM registration_attempts WHERE run_id = ? AND stable_device_key = ? ORDER BY attempt_id ASC",
                    (run_id, stable_device_key),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM registration_attempts WHERE run_id = ? ORDER BY attempt_id ASC",
                    (run_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def get_inventory_snapshots(self, run_id: str, device_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if device_id:
                rows = conn.execute(
                    "SELECT * FROM inventory_snapshots WHERE run_id = ? AND device_id = ? ORDER BY snapshot_id ASC",
                    (run_id, device_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM inventory_snapshots WHERE run_id = ? ORDER BY snapshot_id ASC",
                    (run_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def get_policy_snapshots(self, run_id: str, device_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if device_id:
                rows = conn.execute(
                    "SELECT * FROM policy_snapshots WHERE run_id = ? AND device_id = ? ORDER BY snapshot_id ASC",
                    (run_id, device_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM policy_snapshots WHERE run_id = ? ORDER BY snapshot_id ASC",
                    (run_id,),
                ).fetchall()
            return [dict(r) for r in rows]
