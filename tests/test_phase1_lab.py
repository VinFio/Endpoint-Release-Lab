"""Tests for Phase 1 local loopback laboratory API, SQLite persistence, and determinism."""
from __future__ import annotations

import socket
import tempfile
import threading
import time
import unittest
from pathlib import Path

import httpx
import uvicorn

from lab.api import create_app
from lab.runner import execute_run, normalized_outcome_signature
from lab.state_machine import evaluate_endpoint_health
from lab.models import AgentState


ROOT = Path(__file__).resolve().parent.parent


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class TestPhase1Lab(unittest.TestCase):
    def test_real_loopback_http_register_heartbeat_and_invalid_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app(db_path=Path(tmp) / "live.sqlite", runs_dir=Path(tmp) / "runs")
            port = _free_port()
            server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
            thread = threading.Thread(target=server.run, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{port}"
                for _ in range(40):
                    try:
                        if httpx.get(f"{base}/api/health", timeout=1.0).status_code == 200:
                            break
                    except Exception:
                        time.sleep(0.1)

                with httpx.Client(base_url=base, timeout=5.0) as client1, httpx.Client(base_url=base, timeout=5.0) as client2:
                    run_id = client1.post("/api/runs", json={"build": "2.0.0", "seed": 7, "fault_profile": "control"}).json()["run_id"]
                    reg = client1.post(f"/api/runs/{run_id}/register", json={
                        "stable_device_key": "stable-a11",
                        "hostname": "win11-a11.local",
                        "env_id": "ENV-01",
                        "os_family": "windows",
                        "network_mode": "direct",
                        "agent_version": "2.0.0",
                    })
                    self.assertEqual(reg.status_code, 201)
                    dev_id = reg.json()["device_id"]

                    hb = client1.post(f"/api/runs/{run_id}/heartbeat", json={
                        "device_id": dev_id,
                        "reported_version": "2.0.0",
                        "reported_policy_revision": "rev-1",
                        "installer_exit_code": 0,
                        "proxy_auth_status": 200,
                        "sim_elapsed_seconds": 30.0,
                        "elapsed_since_restart_seconds": 30.0,
                    })
                    self.assertEqual(hb.status_code, 200)
                    # Second client reads persisted change
                    readback = client2.get(f"/api/runs/{run_id}/devices/{dev_id}").json()
                    self.assertEqual(readback["device"]["health_state"], "healthy")
                    self.assertEqual(len(readback["heartbeats"]), 1)

                    # Invalid input (negative time) returns 422 with NO partial write
                    bad = client1.post(f"/api/runs/{run_id}/heartbeat", json={
                        "device_id": dev_id,
                        "reported_version": "2.0.0",
                        "reported_policy_revision": "rev-1",
                        "sim_elapsed_seconds": -5.0,
                        "elapsed_since_restart_seconds": -5.0,
                    })
                    self.assertEqual(bad.status_code, 422)
                    self.assertEqual(bad.json()["error_code"], "INVALID_PAYLOAD")
                    readback_after = client2.get(f"/api/runs/{run_id}/devices/{dev_id}").json()
                    self.assertEqual(len(readback_after["heartbeats"]), 1)
            finally:
                server.should_exit = True
                thread.join(timeout=5.0)

    def test_lost_response_retry_normal_yields_one_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            app = create_app(db_path=Path(tmp) / "retry.sqlite", runs_dir=Path(tmp) / "runs")
            from starlette.testclient import TestClient
            with TestClient(app) as client:
                run_id = client.post("/api/runs", json={"build": "2.0.0", "fault_profile": "control"}).json()["run_id"]
                r1 = client.post(f"/api/runs/{run_id}/register", json={
                    "stable_device_key": "stable-retry-1",
                    "hostname": "host-r1.local",
                    "env_id": "ENV-01",
                    "os_family": "windows",
                    "network_mode": "direct",
                    "agent_version": "2.0.0",
                    "simulate_lost_response": True,
                })
                self.assertEqual(r1.status_code, 504)
                r2 = client.post(f"/api/runs/{run_id}/register", json={
                    "stable_device_key": "stable-retry-1",
                    "hostname": "host-r1.local",
                    "env_id": "ENV-01",
                    "os_family": "windows",
                    "network_mode": "direct",
                    "agent_version": "2.0.0",
                    "simulate_lost_response": False,
                })
                self.assertEqual(r2.status_code, 200)
                devs = client.get(f"/api/runs/{run_id}/devices").json()["devices"]
                self.assertEqual(len(devs), 1)
                attempts = app.state.db.get_registration_attempts(run_id, "stable-retry-1")
                self.assertEqual(len(attempts), 2)

    def test_installer_zero_no_checkin_is_unhealthy(self) -> None:
        state, reasons = evaluate_endpoint_health(
            installer_exit_code=0,
            desired_version="2.1.0-rc1",
            reported_version="2.1.0-rc1",
            expected_identity="dev-1",
            reported_identity="dev-1",
            proxy_auth_status=407,
            checkin_elapsed_seconds=None,
            deadline_seconds=120.0,
        )
        self.assertEqual(state, AgentState.RECOVERY_REQUIRED)
        self.assertIn("no_checkin_received_within_deadline", reasons)

    def test_determinism_same_seed_twice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            runs_dir = Path(tmp) / "runs"
            r1 = execute_run(build="2.1.0-rc1", seed=42, fault_profile="rc1", runs_dir=runs_dir, spec_dir=ROOT / "spec")
            r2 = execute_run(build="2.1.0-rc1", seed=42, fault_profile="rc1", runs_dir=runs_dir, spec_dir=ROOT / "spec")
            self.assertNotEqual(r1["run_id"], r2["run_id"])
            self.assertNotEqual(r1["run_dir"], r2["run_dir"])
            self.assertEqual(normalized_outcome_signature(r1["results"]), normalized_outcome_signature(r2["results"]))


if __name__ == "__main__":
    unittest.main()
