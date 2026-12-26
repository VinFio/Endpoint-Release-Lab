window.__SHOWCASE_DATA__ = {
  "schema_version": "5.0",
  "scenario_label": "standard_demo",
  "generated_at_utc": "2026-12-24T21:46:52Z",
  "scenario_timeline": {
    "timezone": "UTC",
    "demo_run_created_at_utc": "2026-12-24T09:30:00Z",
    "demo_review_time_utc": "2026-12-24T12:00:00Z",
    "demo_before_approval_review_time_utc": "2026-12-24T08:00:00Z",
    "demo_at_expiry_review_time_utc": "2026-12-25T18:00:00Z",
    "demo_post_expiry_run_created_at_utc": "2026-12-26T09:00:00Z",
    "demo_post_expiry_review_time_utc": "2026-12-26T10:00:00Z",
    "demo_later_calendar_date_utc": "2027-03-15T10:00:00Z"
  },
  "disclosure": {
    "fictional_scenario": true,
    "fleet_context_only": "10,000 endpoints (context only \u2014 sample failures do not estimate fleet exposure)",
    "evidence_modes": [
      "local_integration",
      "ui_automation",
      "rule_unit_check",
      "fixture_replay"
    ],
    "simulated_inputs": [
      "device",
      "clock",
      "network",
      "organization"
    ],
    "vm_validation_status": "VM validation planned (not executed \u2014 Phase 8)",
    "ai_assistance": "Built with AI assistance under human-directed QA architecture; verified locally.",
    "deployment_capability": "Read-only briefing. Cannot authorize or start any deployment."
  },
  "ruleset_id": "GATE-RULES-v1.5",
  "deadline_seconds": 120,
  "runs": {
    "baseline": {
      "run_id": "run-baseline-s42-094cf51a",
      "manifest": {
        "run_id": "run-baseline-s42-094cf51a",
        "build": "2.0.0",
        "seed": 42,
        "fault_profile": "baseline",
        "ruleset_id": "GATE-RULES-v1.5",
        "temporal_mode": "deterministic_scenario",
        "created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:25Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "expiry_semantics": "exclusive_end_expired_at_boundary",
        "real_elapsed_ms": 3337.44,
        "evidence_modes": [
          "local_integration",
          "ui_automation",
          "rule_unit_check",
          "fixture_replay"
        ],
        "simulated_inputs": [
          "device",
          "clock",
          "network",
          "organization"
        ],
        "vm_validation_status": "planned_not_executed",
        "matrix_valid": true,
        "core_matrix_required": 12,
        "core_matrix_observed": 12,
        "approved_plan_id": "PLAN-run-baseline-s42-094cf51a",
        "recommendation": "GO",
        "reason_codes": [],
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 29,
          "failed": 0,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 28,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 34,
            "failed": 0,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            }
          }
        },
        "defect_count": 0,
        "event_count": 106
      },
      "approved_plan": {
        "schema_version": "2.0",
        "plan_id": "PLAN-run-baseline-s42-094cf51a",
        "build": "2.0.0",
        "ruleset_id": "GATE-RULES-v1.5",
        "frozen_at_utc": "2026-12-24T09:30:00Z",
        "total_defined_cases": 34,
        "business_planned_count": 29,
        "business_p0_count": 23,
        "core_matrix_keys": [
          "ENV-01:rollback:2.0.0",
          "ENV-01:upgrade:2.0.0",
          "ENV-02:rollback:2.0.0",
          "ENV-02:upgrade:2.0.0",
          "ENV-05:rollback:2.0.0",
          "ENV-05:upgrade:2.0.0",
          "ENV-06:rollback:2.0.0",
          "ENV-06:upgrade:2.0.0",
          "ENV-07:rollback:2.0.0",
          "ENV-07:upgrade:2.0.0",
          "ENV-08:rollback:2.0.0",
          "ENV-08:upgrade:2.0.0"
        ],
        "counts_by_classification": {
          "business_acceptance": 28,
          "compatibility_fixture": 2,
          "rule_engine_unit": 3,
          "ui_automation": 1
        },
        "expected_cases": [
          {
            "case_id": "TC-001",
            "execution_key": "ENV-01:baseline:2.0.0",
            "env_id": "ENV-01",
            "operation": "baseline",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-002",
            "execution_key": "ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-003",
            "execution_key": "ENV-02:upgrade:2.0.0",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-004",
            "execution_key": "ENV-01:rollback:2.0.0",
            "env_id": "ENV-01",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-005",
            "execution_key": "ENV-02:rollback:2.0.0",
            "env_id": "ENV-02",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-006",
            "execution_key": "ENV-05:upgrade:2.0.0",
            "env_id": "ENV-05",
            "operation": "upgrade",
            "priority": "P1",
            "core_matrix": true,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-007",
            "execution_key": "ENV-06:upgrade:2.0.0",
            "env_id": "ENV-06",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-008",
            "execution_key": "ENV-05:rollback:2.0.0",
            "env_id": "ENV-05",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-009",
            "execution_key": "ENV-06:rollback:2.0.0",
            "env_id": "ENV-06",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-010",
            "execution_key": "ENV-07:upgrade:2.0.0",
            "env_id": "ENV-07",
            "operation": "upgrade",
            "priority": "P1",
            "core_matrix": true,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-011",
            "execution_key": "ENV-08:upgrade:2.0.0",
            "env_id": "ENV-08",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-012",
            "execution_key": "ENV-07:rollback:2.0.0",
            "env_id": "ENV-07",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-013",
            "execution_key": "ENV-08:rollback:2.0.0",
            "env_id": "ENV-08",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-014",
            "execution_key": "TC-014:ENV-03:upgrade:2.0.0",
            "env_id": "ENV-03",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-015",
            "execution_key": "TC-015:ENV-04:rollback:2.0.0",
            "env_id": "ENV-04",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-016",
            "execution_key": "TC-016:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-017",
            "execution_key": "TC-017:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-018",
            "execution_key": "TC-018:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-019",
            "execution_key": "TC-019:ENV-05:upgrade:2.0.0",
            "env_id": "ENV-05",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-020",
            "execution_key": "TC-020:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-021",
            "execution_key": "TC-021:ENV-01:register:2.0.0",
            "env_id": "ENV-01",
            "operation": "register",
            "priority": "P1",
            "core_matrix": false,
            "requirement_id": "REQ-002",
            "risk_id": "RSK-003",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-022",
            "execution_key": "TC-022:ENV-01:rollback:2.0.0",
            "env_id": "ENV-01",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-023",
            "execution_key": "TC-023:ENV-05:policy:2.0.0",
            "env_id": "ENV-05",
            "operation": "policy",
            "priority": "P1",
            "core_matrix": false,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-024",
            "execution_key": "TC-024:ENV-01:inventory:2.0.0",
            "env_id": "ENV-01",
            "operation": "inventory",
            "priority": "P2",
            "core_matrix": false,
            "requirement_id": "REQ-004",
            "risk_id": "RSK-005",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-025",
            "execution_key": "TC-025:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-026",
            "execution_key": "TC-026:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-027",
            "execution_key": "TC-027:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-028",
            "execution_key": "TC-028:ENV-02:rollback:2.0.0",
            "env_id": "ENV-02",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-029",
            "execution_key": "TC-029:ENV-02:upgrade:2.0.0",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-030",
            "execution_key": "TC-030:ENV-02:upgrade:2.0.0",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-031",
            "execution_key": "TC-031:ENV-01:upgrade:2.0.0",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-008",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-032",
            "execution_key": "TC-032:ENV-01:console:2.0.0",
            "env_id": "ENV-01",
            "operation": "console",
            "priority": "P3",
            "core_matrix": false,
            "requirement_id": "REQ-007",
            "risk_id": "RSK-007",
            "test_classification": "ui_automation",
            "evidence_mode": "ui_automation",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-033",
            "execution_key": "TC-033:ENV-02:compat_fixture:2.0.0",
            "env_id": "ENV-02",
            "operation": "compat_fixture",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "compatibility_fixture",
            "evidence_mode": "fixture_replay",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-034",
            "execution_key": "TC-034:ENV-02:compat_fixture:2.0.0",
            "env_id": "ENV-02",
            "operation": "compat_fixture",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "compatibility_fixture",
            "evidence_mode": "fixture_replay",
            "counts_in_business_metrics": false
          }
        ]
      },
      "matrix_validation": {
        "valid": true,
        "required_count": 12,
        "observed_core_rows": 12,
        "unique_required_present": 12,
        "duplicate_keys": [],
        "missing_keys": [],
        "unexpected_keys": [],
        "invalid_rows": 0,
        "affected_keys": []
      },
      "results": [
        {
          "case_id": "TC-001",
          "title": "Clean baseline installation and registration",
          "category": "install",
          "operation": "baseline",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "ENV-01:baseline:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Single logical endpoint registered with version 2.0.0, baseline policy rev-1, and healthy heartbeat",
          "actual": "device=dev-d3b6652e252f version=2.0.0 health=healthy",
          "oracle_details": {
            "db_verified": true,
            "health": "healthy"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-001-42",
          "first_checkin_seconds": 25.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-002",
          "title": "Windows 11 direct upgrade preserves identity and connectivity",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version updates once to candidate, device identity preserved, heartbeat received within 120 s",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 44.0 s; policy drift=False; inventory lag=225.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 44.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 225.0,
            "device_id": "dev-470b2c3b05de"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-002-42",
          "first_checkin_seconds": 44.0,
          "inventory_lag_seconds": 225.0,
          "attempts": 1
        },
        {
          "case_id": "TC-003",
          "title": "Windows 11 authenticated proxy upgrade preserves proxy and checks in within 120 s",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-02:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy config retained after restart, no HTTP 407 rejection, server receives valid check-in within 120 simulated seconds",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 53.0 s; policy drift=False; inventory lag=420.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 53.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 420.0,
            "device_id": "dev-f6fb19f69f3c"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-003-42",
          "first_checkin_seconds": 53.0,
          "inventory_lag_seconds": 420.0,
          "attempts": 1
        },
        {
          "case_id": "TC-004",
          "title": "Windows 11 direct rollback restores 2.0.0, policy, and check-in",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-01:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Post-restart observed version is 2.0.0, policy rev-1 restored, heartbeat received within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=41.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-70095029c6ec"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-004-42",
          "first_checkin_seconds": 41.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-005",
          "title": "Windows 11 proxy rollback restores 2.0.0, proxy settings, and check-in",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-02:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Rollback API agrees with observed 2.0.0 version, policy rev-1 restored, authenticated check-in within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=45.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-d4d447f49ee4"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-005-42",
          "first_checkin_seconds": 45.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-006",
          "title": "Ubuntu 24.04 direct upgrade and policy sync",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-05:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Candidate version verified, heartbeat within 120 s, assigned policy revision applied",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 58.0 s; policy drift=False; inventory lag=231.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 58.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 231.0,
            "device_id": "dev-d9dbc1c2c254"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-006-42",
          "first_checkin_seconds": 58.0,
          "inventory_lag_seconds": 231.0,
          "attempts": 1
        },
        {
          "case_id": "TC-007",
          "title": "Ubuntu 24.04 proxy upgrade and reconnect",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-06:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-06",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy preserved, candidate version verified, heartbeat within 120 s",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 59.0 s; policy drift=False; inventory lag=263.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 59.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 263.0,
            "device_id": "dev-63e3d11bea1b"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-007-42",
          "first_checkin_seconds": 59.0,
          "inventory_lag_seconds": 263.0,
          "attempts": 1
        },
        {
          "case_id": "TC-008",
          "title": "Ubuntu 24.04 direct rollback restores 2.0.0 and policy",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-05:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=44.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-46daf55ce75e"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-008-42",
          "first_checkin_seconds": 44.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-009",
          "title": "Ubuntu 24.04 proxy rollback restores 2.0.0 and connectivity",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-06:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-06",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, proxy heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=37.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-7d52d3f3078e"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-009-42",
          "first_checkin_seconds": 37.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-010",
          "title": "macOS direct upgrade and policy sync",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-07:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-07",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Candidate version verified, heartbeat within 120 s, policy synchronized",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 56.0 s; policy drift=False; inventory lag=531.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 56.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 531.0,
            "device_id": "dev-db83855601c6"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-010-42",
          "first_checkin_seconds": 56.0,
          "inventory_lag_seconds": 531.0,
          "attempts": 1
        },
        {
          "case_id": "TC-011",
          "title": "macOS proxy upgrade and reconnect",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-08:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-08",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy preserved, candidate version verified, heartbeat within 120 s",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 50.0 s; policy drift=False; inventory lag=274.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 50.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 274.0,
            "device_id": "dev-ecd6e6f47cbe"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-011-42",
          "first_checkin_seconds": 50.0,
          "inventory_lag_seconds": 274.0,
          "attempts": 1
        },
        {
          "case_id": "TC-012",
          "title": "macOS direct rollback restores 2.0.0 and policy",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-07:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-07",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=34.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-6e3ccf2af208"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-012-42",
          "first_checkin_seconds": 34.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-013",
          "title": "macOS proxy rollback restores 2.0.0 and connectivity",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-08:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-08",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, proxy heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=51.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-e6937319a877"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-013-42",
          "first_checkin_seconds": 51.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-014",
          "title": "Windows Server 2022 restricted proxy upgrade recovery",
          "category": "server_extra",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-014:ENV-03:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-03",
          "os_family": "windows_server",
          "os_label": "Windows Server 2022",
          "network_mode": "restricted_proxy",
          "network_label": "Restricted",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Restricted proxy preserved, server heartbeat within 120 s, version matches candidate",
          "actual": "Installer exit 0; version=2.0.0; first check-in at 50.0 s; policy drift=False; inventory lag=530.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 50.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.0.0",
            "policy_drift": false,
            "inventory_lag_seconds": 530.0,
            "device_id": "dev-20864b995080"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-014-42",
          "first_checkin_seconds": 50.0,
          "inventory_lag_seconds": 530.0,
          "attempts": 1
        },
        {
          "case_id": "TC-015",
          "title": "Windows Server 2025 direct upgrade and rollback recovery",
          "category": "server_extra",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-015:ENV-04:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-04",
          "os_family": "windows_server",
          "os_label": "Windows Server 2025",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Upgraded state verified and rollback cleanly restores 2.0.0 with policy rev-1",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=57.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-d0fbcf25d4b0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-015-42",
          "first_checkin_seconds": 57.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-016",
          "title": "Transient network interruption recovers before deadline",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-016:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Retry schedule reconnects once network returns before 120 s deadline and reports healthy",
          "actual": "Recovered after 35 s drop; first valid check-in at 79.0 s.",
          "oracle_details": {
            "checkin_elapsed_seconds": 79.0
          },
          "defect_id": null,
          "correlation_id": "corr-tc-016-42",
          "first_checkin_seconds": 79.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-017",
          "title": "Insufficient disk space aborts upgrade safely",
          "category": "failure_path",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-017:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Installer refuses upgrade cleanly, stays on 2.0.0, preserves identity and healthy check-in",
          "actual": "HTTP 409; retained version=2.0.0.",
          "oracle_details": {
            "status_code": 409,
            "db_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-017-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-018",
          "title": "Invalid synthetic package signature rejected without partial state",
          "category": "failure_path",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-018:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Package rejected before install; version stays 2.0.0; no partial DB state written",
          "actual": "HTTP 400; rejected invalid hash; retained version=2.0.0.",
          "oracle_details": {
            "status_code": 400,
            "db_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-018-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-019",
          "title": "Agent restart after upgrade preserves state and check-in",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-019:ENV-05:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Device identity, version, and policy survive restart with timely heartbeat",
          "actual": "Post-restart health=healthy, identity preserved.",
          "oracle_details": {
            "post_restart_health": "healthy"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-019-42",
          "first_checkin_seconds": 20.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-020",
          "title": "Backend timeout during heartbeat enters retry then recovers",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-020:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "First attempt recorded as failed receipt; retry succeeds within 120 s deadline",
          "actual": "Attempt 1 HTTP 504 recorded; retry accepted at 58.0 s.",
          "oracle_details": {
            "attempt_count": 2,
            "first_status": 504
          },
          "defect_id": null,
          "correlation_id": "corr-tc-020-42",
          "first_checkin_seconds": 58.0,
          "inventory_lag_seconds": null,
          "attempts": 2
        },
        {
          "case_id": "TC-021",
          "title": "Lost registration response retry keeps one logical endpoint",
          "category": "idempotency",
          "operation": "register",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-021:ENV-01:register:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-002",
          "risk_id": "RSK-003",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Exactly one logical device record persists in SQLite; both HTTP attempts remain auditable",
          "actual": "1 persistent endpoint record(s) after 2 registration attempts (attempt 1 HTTP 504, retry HTTP 200).",
          "oracle_details": {
            "persistent_records": 1,
            "attempt_count": 2,
            "device_ids": [
              "dev-3d1a60cea606"
            ]
          },
          "defect_id": null,
          "correlation_id": "corr-tc-021-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 2
        },
        {
          "case_id": "TC-022",
          "title": "Automatic rollback triggers on failed post-upgrade health check",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-022:ENV-01:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Automatic rollback restores 2.0.0, policy rev-1, and healthy heartbeat",
          "actual": "API='succeeded', verified='verified', observed_version='2.0.0'.",
          "oracle_details": {
            "request_id": "req-65ccc9098a86",
            "correlation_id": "corr-tc-022-42",
            "rollback_id": "rb-21b200b358",
            "api_reported_status": "succeeded",
            "observed_version": "2.0.0",
            "observed_policy_revision": "rev-1",
            "verified_status": "verified",
            "agent_state": "healthy",
            "device_id": "dev-b04d3a87137b"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-022-42",
          "first_checkin_seconds": 41.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-023",
          "title": "Policy drift detected and surfaced after mismatch",
          "category": "policy",
          "operation": "policy",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-023:ENV-05:policy:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Server flags policy_drift=true explicitly and subsequent sync resolves mismatch",
          "actual": "Drift detected=True; resolved drift=False.",
          "oracle_details": {
            "initial_drift": true,
            "resolved_drift": false,
            "device_id": "dev-3a52584dc0a9"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-023-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-024",
          "title": "Post-upgrade inventory revision meets 15-minute freshness objective",
          "category": "inventory",
          "operation": "inventory",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-024:ENV-01:inventory:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-004",
          "risk_id": "RSK-005",
          "priority": "P2",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Current inventory revision visible within 900 simulated seconds (15 min)",
          "actual": "Inventory revision 'inv-2.0.0' observed with 225.0 s lag (3.8 simulated min vs 15 min objective).",
          "oracle_details": {
            "lag_seconds": 225.0,
            "objective_seconds": 900,
            "pilot_bound_seconds": 1200
          },
          "defect_id": null,
          "correlation_id": "corr-tc-024-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": 225.0,
          "attempts": 1
        },
        {
          "case_id": "TC-025",
          "title": "Pending OS reboot holds upgrade state safely without false healthy",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-025:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "State reports awaiting_reboot/degraded rather than healthy until reboot clears and check-in succeeds",
          "actual": "State held as 'awaiting_reboot' (not falsely reported healthy).",
          "oracle_details": {
            "agent_state": "awaiting_reboot"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-025-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-026",
          "title": "Repeated deployment request executes upgrade only once",
          "category": "idempotency",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-026:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Endpoint upgraded once; duplicate request returns existing deployment record without reinstall",
          "actual": "Duplicate deployment deduplicated=True (reused dep-ba79fcc272).",
          "oracle_details": {
            "request_id": "req-82e97364db33",
            "deployment_id": "dep-ba79fcc272",
            "status": "installed_pending_verification",
            "deduplicated": true,
            "target_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-026-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-027",
          "title": "Inconsistent reported vs installer status fails health oracle",
          "category": "integrity",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-027:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Independent oracle marks check failed due to version mismatch",
          "actual": "Oracle rejected mismatch: computed_health=recovery_required (product_failure).",
          "oracle_details": {
            "hb_health": "recovery_required",
            "oracle": {
              "status": "failed",
              "classification": "product_failure",
              "reason": "Timely check-in (42.0 s) failed independent integrity checks: version_mismatch",
              "reasons": [
                "version_mismatch"
              ]
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-027-42",
          "first_checkin_seconds": 42.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-028",
          "title": "Interrupted rollback requires recovery instead of false success",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-028:ENV-02:rollback:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "State transitions to recovery_required; API never falsely claims rollback succeeded",
          "actual": "Interrupted rollback marked 'recovery_required' (API 'interrupted_recovery_required').",
          "oracle_details": {
            "request_id": "req-b81aee059a8a",
            "correlation_id": "corr-tc-028-42",
            "rollback_id": "rb-28208750d2",
            "api_reported_status": "interrupted_recovery_required",
            "observed_version": "2.1.0-rc1",
            "observed_policy_revision": "rev-2",
            "verified_status": "recovery_required",
            "agent_state": "recovery_required"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-028-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-029",
          "title": "Check-in deadline boundary: exactly 120 seconds passes",
          "category": "boundary",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-029:ENV-02:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Oracle passes (120 <= 120 inclusive)",
          "actual": "Verified check-in at 120 s (<= 120.0 s inclusive), exit 0, version and identity match.",
          "oracle_details": {
            "status": "passed",
            "classification": "verified_pass",
            "reason": "Verified check-in at 120 s (<= 120.0 s inclusive), exit 0, version and identity match.",
            "reasons": []
          },
          "defect_id": null,
          "correlation_id": "corr-tc-029-42",
          "first_checkin_seconds": 120.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-030",
          "title": "Check-in deadline boundary: 121 seconds fails as product timeout",
          "category": "boundary",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-030:ENV-02:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Oracle fails with product_timeout (121 > 120)",
          "actual": "Oracle detected timeout: Check-in arrived at 121 s, exceeding the 120.0 s inclusive deadline.",
          "oracle_details": {
            "status": "failed",
            "classification": "product_timeout",
            "reason": "Check-in arrived at 121 s, exceeding the 120.0 s inclusive deadline.",
            "reasons": [
              "product_timeout_121s_gt_120.0s"
            ]
          },
          "defect_id": null,
          "correlation_id": "corr-tc-030-42",
          "first_checkin_seconds": 121.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-031",
          "title": "Stopped collector creates evidence gap distinct from product timeout",
          "category": "evidence_integrity",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-031:ENV-01:upgrade:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-008",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Recorded as evidence_gap (blocked/invalid measurement), not as product timeout failure",
          "actual": "Oracle classified stopped collector as 'evidence_gap' (not product timeout).",
          "oracle_details": {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": "Telemetry collector was stopped; no trustworthy check-in timestamp was recorded."
          },
          "defect_id": null,
          "correlation_id": "corr-tc-031-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-032",
          "title": "Console surfaces verified state and flags stale data",
          "category": "console",
          "operation": "console",
          "path_type": "positive",
          "test_classification": "ui_automation",
          "core_matrix": false,
          "execution_key": "TC-032:ENV-01:console:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-007",
          "risk_id": "RSK-007",
          "priority": "P3",
          "evidence_mode": "ui_automation",
          "simulated_inputs": [
            "clock",
            "organization"
          ],
          "status": "passed",
          "expected": "Fresh bundle hides stale warning banner; stale bundle visibly displays stale warning with timestamp and HOLD; suppressed banner causes test failure",
          "actual": "Fresh bundle hid stale banner and showed GO; stale bundle displayed visible stale warning banner with review timestamp and HOLD.",
          "oracle_details": {
            "classification": "ui_verified",
            "evidence_artifact": "ui_tc032_evidence.json",
            "browser_available": true,
            "fresh_probe_passed": true,
            "stale_probe_passed": true
          },
          "defect_id": null,
          "correlation_id": "corr-tc-032-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-033",
          "title": "Legacy compatibility fixture: 186 s late check-in fails",
          "category": "compatibility",
          "operation": "compat_fixture",
          "path_type": "failure_path",
          "test_classification": "compatibility_fixture",
          "core_matrix": false,
          "execution_key": "TC-033:ENV-02:compat_fixture:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "fixture_replay",
          "simulated_inputs": [
            "device",
            "clock"
          ],
          "status": "passed",
          "expected": "Fixture COMPAT-186S returns 'failed' (186 s vs 120 s)",
          "actual": "Oracle returned 'failed' (product_timeout) for 186 s.",
          "oracle_details": {
            "fixture_id": "COMPAT-186S",
            "oracle": {
              "status": "failed",
              "classification": "product_timeout",
              "reason": "Check-in arrived at 186 s, exceeding the 120.0 s inclusive deadline.",
              "reasons": [
                "product_timeout_186s_gt_120.0s"
              ]
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-033-42",
          "first_checkin_seconds": 186.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-034",
          "title": "Legacy compatibility fixture: 52 s timely retest passes",
          "category": "compatibility",
          "operation": "compat_fixture",
          "path_type": "positive",
          "test_classification": "compatibility_fixture",
          "core_matrix": false,
          "execution_key": "TC-034:ENV-02:compat_fixture:2.0.0",
          "build": "2.0.0",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "fixture_replay",
          "simulated_inputs": [
            "device",
            "clock"
          ],
          "status": "passed",
          "expected": "Fixture COMPAT-52S returns 'passed' (52 s vs 120 s)",
          "actual": "Oracle returned 'passed' (verified_pass) for 52 s.",
          "oracle_details": {
            "fixture_id": "COMPAT-52S",
            "oracle": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 52 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-034-42",
          "first_checkin_seconds": 52.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        }
      ],
      "defects": [],
      "rcas": [],
      "assessment": {
        "ruleset_id": "GATE-RULES-v1.5",
        "snapshot_label": "Initial assessment",
        "build": "2.0.0",
        "run_id": "run-baseline-s42-094cf51a",
        "run_created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:25Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "temporal_mode": "deterministic_scenario",
        "evidence_currency": "fresh",
        "recommendation": "GO",
        "headline": "All required checks passed.",
        "plain_summary": "All approved checks for 2.0.0 passed with fresh, valid evidence and zero open release defects.",
        "next_owner": "Release Owner",
        "next_action": "Recommend the planned next stage subject to release-owner authorization.",
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 29,
          "failed": 0,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 28,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 34,
            "failed": 0,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            }
          }
        },
        "unique_defects_by_severity": {
          "Critical": 0,
          "High": 0,
          "Medium": 0,
          "Low": 0
        },
        "confirmed_failing_profiles": [],
        "blockers": [],
        "evidence_gaps": [],
        "pending_exceptions": [],
        "accepted_exceptions": [],
        "reason_codes": [],
        "all_reasons": [],
        "pilot_eligible": true,
        "general_rollout_approved": false,
        "vm_validation_status": "planned_not_executed"
      },
      "events_preview": [
        {
          "component": "lab_api",
          "correlation_id": "corr-run-baseline-s42-094cf51a",
          "details": {
            "build": "2.0.0",
            "fault_profile": "baseline",
            "seed": 42
          },
          "event_name": "run_created",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 1,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-001-42",
          "details": {
            "assigned_device_id": "dev-d3b6652e252f",
            "duplicate_created": false,
            "request_id": "req-0f5e6664a3b3",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc001"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 2,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-001-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-d3b6652e252f",
            "elapsed_since_restart_seconds": 25.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 3,
          "sim_elapsed_seconds": 25.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "assigned_device_id": "dev-470b2c3b05de",
            "duplicate_created": false,
            "request_id": "req-8767e9bc6856",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc-002"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 4,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "deployment_id": "dep-7cd6d1a217",
            "device_id": "dev-470b2c3b05de",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 5,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-470b2c3b05de",
            "elapsed_since_restart_seconds": 44.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 6,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-470b2c3b05de",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 7,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "device_id": "dev-470b2c3b05de",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 225.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 8,
          "sim_elapsed_seconds": 273.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "assigned_device_id": "dev-f6fb19f69f3c",
            "duplicate_created": false,
            "request_id": "req-f22f8b5f6582",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc-003"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 9,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "deployment_id": "dep-e7c22932ca",
            "device_id": "dev-f6fb19f69f3c",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 10,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-f6fb19f69f3c",
            "elapsed_since_restart_seconds": 53.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 11,
          "sim_elapsed_seconds": 57.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-f6fb19f69f3c",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 12,
          "sim_elapsed_seconds": 57.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "device_id": "dev-f6fb19f69f3c",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 420.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 13,
          "sim_elapsed_seconds": 477.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-004-42",
          "details": {
            "assigned_device_id": "dev-70095029c6ec",
            "duplicate_created": false,
            "request_id": "req-d03db6c37353",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc-004"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 14,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-004-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-70095029c6ec",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-f3e15e1669",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 15,
          "sim_elapsed_seconds": 49.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-005-42",
          "details": {
            "assigned_device_id": "dev-d4d447f49ee4",
            "duplicate_created": false,
            "request_id": "req-8413953af82a",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc-005"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 16,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-005-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-d4d447f49ee4",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-1109c2c98a",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 17,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "assigned_device_id": "dev-d9dbc1c2c254",
            "duplicate_created": false,
            "request_id": "req-4f522e68dc70",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc-006"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 18,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "deployment_id": "dep-495d3cea13",
            "device_id": "dev-d9dbc1c2c254",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 19,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-d9dbc1c2c254",
            "elapsed_since_restart_seconds": 58.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 20,
          "sim_elapsed_seconds": 62.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-d9dbc1c2c254",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 21,
          "sim_elapsed_seconds": 62.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "device_id": "dev-d9dbc1c2c254",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 231.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 22,
          "sim_elapsed_seconds": 293.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "assigned_device_id": "dev-63e3d11bea1b",
            "duplicate_created": false,
            "request_id": "req-6f07818af883",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-06-tc-007"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 23,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "deployment_id": "dep-37c5a23b6b",
            "device_id": "dev-63e3d11bea1b",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 24,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-63e3d11bea1b",
            "elapsed_since_restart_seconds": 59.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 25,
          "sim_elapsed_seconds": 63.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-63e3d11bea1b",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 26,
          "sim_elapsed_seconds": 63.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "device_id": "dev-63e3d11bea1b",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 263.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 27,
          "sim_elapsed_seconds": 326.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-008-42",
          "details": {
            "assigned_device_id": "dev-46daf55ce75e",
            "duplicate_created": false,
            "request_id": "req-a17af7fbd9f5",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc-008"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 28,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-008-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-46daf55ce75e",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-c869dbc044",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 29,
          "sim_elapsed_seconds": 52.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-009-42",
          "details": {
            "assigned_device_id": "dev-7d52d3f3078e",
            "duplicate_created": false,
            "request_id": "req-96f8c34e90d9",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-06-tc-009"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 30,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-009-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-7d52d3f3078e",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-803b916fdf",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 31,
          "sim_elapsed_seconds": 45.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "assigned_device_id": "dev-db83855601c6",
            "duplicate_created": false,
            "request_id": "req-ae9964238d90",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-07-tc-010"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 32,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "deployment_id": "dep-a5b77d3010",
            "device_id": "dev-db83855601c6",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 33,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-db83855601c6",
            "elapsed_since_restart_seconds": 56.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 34,
          "sim_elapsed_seconds": 60.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-db83855601c6",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 35,
          "sim_elapsed_seconds": 60.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "device_id": "dev-db83855601c6",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 531.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 36,
          "sim_elapsed_seconds": 591.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "assigned_device_id": "dev-ecd6e6f47cbe",
            "duplicate_created": false,
            "request_id": "req-63033c1ec1a1",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-08-tc-011"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 37,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "deployment_id": "dep-b66081f62e",
            "device_id": "dev-ecd6e6f47cbe",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 38,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-ecd6e6f47cbe",
            "elapsed_since_restart_seconds": 50.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 39,
          "sim_elapsed_seconds": 54.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-ecd6e6f47cbe",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 40,
          "sim_elapsed_seconds": 54.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "device_id": "dev-ecd6e6f47cbe",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 274.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 41,
          "sim_elapsed_seconds": 328.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-012-42",
          "details": {
            "assigned_device_id": "dev-6e3ccf2af208",
            "duplicate_created": false,
            "request_id": "req-bb5ba08c6c87",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-07-tc-012"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 42,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-012-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-6e3ccf2af208",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-07d498a5a2",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 43,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-013-42",
          "details": {
            "assigned_device_id": "dev-e6937319a877",
            "duplicate_created": false,
            "request_id": "req-71c73a0393e0",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-08-tc-013"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 44,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-013-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-e6937319a877",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-bce5a946f8",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 45,
          "sim_elapsed_seconds": 59.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "assigned_device_id": "dev-20864b995080",
            "duplicate_created": false,
            "request_id": "req-d1848b334104",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-03-tc-014"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 46,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "deployment_id": "dep-cb8bac1ce7",
            "device_id": "dev-20864b995080",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 47,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-20864b995080",
            "elapsed_since_restart_seconds": 50.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 48,
          "sim_elapsed_seconds": 54.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-20864b995080",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 49,
          "sim_elapsed_seconds": 54.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "device_id": "dev-20864b995080",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 530.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 50,
          "sim_elapsed_seconds": 584.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-015-42",
          "details": {
            "assigned_device_id": "dev-d0fbcf25d4b0",
            "duplicate_created": false,
            "request_id": "req-c6ac0e8ea3cb",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-04-tc-015"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 51,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-015-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-d0fbcf25d4b0",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-b076423d21",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 52,
          "sim_elapsed_seconds": 65.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "assigned_device_id": "dev-a97ca8033a6b",
            "duplicate_created": false,
            "request_id": "req-08619c5d9005",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc016"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 53,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "deployment_id": "dep-b7e4dcbf3b",
            "device_id": "dev-a97ca8033a6b",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 54,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-a97ca8033a6b",
            "elapsed_since_restart_seconds": 79.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 55,
          "sim_elapsed_seconds": 83.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-a97ca8033a6b",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 56,
          "sim_elapsed_seconds": 83.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "device_id": "dev-a97ca8033a6b",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 225.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 57,
          "sim_elapsed_seconds": 308.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-017-42",
          "details": {
            "assigned_device_id": "dev-92e32720b546",
            "duplicate_created": false,
            "request_id": "req-b9b441ba6f93",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc017"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:25Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 58,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-017-42",
          "details": {
            "device_id": "dev-92e32720b546",
            "free_disk_mb": 120
          },
          "event_name": "deployment_aborted_disk_shortage",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 59,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-018-42",
          "details": {
            "assigned_device_id": "dev-fefb5c9d804a",
            "duplicate_created": false,
            "request_id": "req-1b2781d6a7cf",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc018"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 60,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-018-42",
          "details": {
            "deployment_id": "dep-e1cbcddb91",
            "device_id": "dev-fefb5c9d804a",
            "reason": "invalid_package_signature"
          },
          "event_name": "package_rejected_invalid_signature",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 61,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "assigned_device_id": "dev-52b7f2188c9d",
            "duplicate_created": false,
            "request_id": "req-9cb9ba079ddf",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc019"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 62,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "deployment_id": "dep-9c84f7dfce",
            "device_id": "dev-52b7f2188c9d",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 63,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-52b7f2188c9d",
            "elapsed_since_restart_seconds": 58.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 64,
          "sim_elapsed_seconds": 62.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-52b7f2188c9d",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 65,
          "sim_elapsed_seconds": 62.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "device_id": "dev-52b7f2188c9d",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 231.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 66,
          "sim_elapsed_seconds": 293.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-52b7f2188c9d",
            "elapsed_since_restart_seconds": 20.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 67,
          "sim_elapsed_seconds": 82.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "assigned_device_id": "dev-4f600bdefd52",
            "duplicate_created": false,
            "request_id": "req-978a94a77d73",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc020"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 68,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "deployment_id": "dep-27590f74a9",
            "device_id": "dev-4f600bdefd52",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 69,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-4f600bdefd52",
            "elapsed_since_restart_seconds": 12.0,
            "proxy_auth_status": 504,
            "reasons": []
          },
          "event_name": "heartbeat_rejected_or_gap",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 70,
          "sim_elapsed_seconds": 16.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-4f600bdefd52",
            "elapsed_since_restart_seconds": 58.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 71,
          "sim_elapsed_seconds": 62.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-4f600bdefd52",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 72,
          "sim_elapsed_seconds": 62.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "device_id": "dev-4f600bdefd52",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 225.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 73,
          "sim_elapsed_seconds": 287.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-021-42",
          "details": {
            "assigned_device_id": "dev-3d1a60cea606",
            "duplicate_created": false,
            "request_id": "req-95c19ede8f34",
            "response_delivered": false,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc021"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 74,
          "sim_elapsed_seconds": 1.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-021-42",
          "details": {
            "assigned_device_id": "dev-3d1a60cea606",
            "duplicate_created": false,
            "request_id": "req-52a29bfe0b47",
            "response_delivered": true,
            "reused_existing": true,
            "stable_device_key": "stable-env-01-tc021"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 75,
          "sim_elapsed_seconds": 6.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-022-42",
          "details": {
            "assigned_device_id": "dev-b04d3a87137b",
            "duplicate_created": false,
            "request_id": "req-77e156320f99",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc022"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 76,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-022-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-b04d3a87137b",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-21b200b358",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 77,
          "sim_elapsed_seconds": 49.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "assigned_device_id": "dev-3a52584dc0a9",
            "duplicate_created": false,
            "request_id": "req-8a06c30edf68",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc023"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 78,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-3a52584dc0a9",
            "drift_detected": true,
            "reported_policy_revision": "rev-1"
          },
          "event_name": "policy_drift_detected",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 79,
          "sim_elapsed_seconds": 15.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-3a52584dc0a9",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 80,
          "sim_elapsed_seconds": 30.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "assigned_device_id": "dev-a0fbca9c27ad",
            "duplicate_created": false,
            "request_id": "req-d62491d5048d",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc024"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 81,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "deployment_id": "dep-c155efced5",
            "device_id": "dev-a0fbca9c27ad",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 82,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-a0fbca9c27ad",
            "elapsed_since_restart_seconds": 44.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 83,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-a0fbca9c27ad",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 84,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "device_id": "dev-a0fbca9c27ad",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 225.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 85,
          "sim_elapsed_seconds": 273.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-025-42",
          "details": {
            "assigned_device_id": "dev-981a796b423b",
            "duplicate_created": false,
            "request_id": "req-279361a55e05",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc025"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 86,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-025-42",
          "details": {
            "deployment_id": "dep-068e345cc9",
            "device_id": "dev-981a796b423b",
            "pending_reboot": true,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 87,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "assigned_device_id": "dev-cb9cea802df1",
            "duplicate_created": false,
            "request_id": "req-fd80e9e9a6d2",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc026"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 88,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "deployment_id": "dep-ba79fcc272",
            "device_id": "dev-cb9cea802df1",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 89,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-cb9cea802df1",
            "elapsed_since_restart_seconds": 44.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 90,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-cb9cea802df1",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 91,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "device_id": "dev-cb9cea802df1",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 225.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 92,
          "sim_elapsed_seconds": 273.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "deployment_id": "dep-ba79fcc272",
            "device_id": "dev-cb9cea802df1"
          },
          "event_name": "deployment_deduplicated",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 93,
          "sim_elapsed_seconds": 50.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "assigned_device_id": "dev-ea74b8d0f2e1",
            "duplicate_created": false,
            "request_id": "req-5fed70f72f59",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc027"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 94,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "deployment_id": "dep-cc7ebf2f8e",
            "device_id": "dev-ea74b8d0f2e1",
            "pending_reboot": false,
            "target_version": "2.0.0"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 95,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "collector_active": true,
            "computed_health": "recovery_required",
            "device_id": "dev-ea74b8d0f2e1",
            "elapsed_since_restart_seconds": 42.0,
            "proxy_auth_status": 200,
            "reasons": [
              "version_mismatch_expected_2.0.0_got_1.9.9-wrong"
            ]
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 96,
          "sim_elapsed_seconds": 46.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-ea74b8d0f2e1",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 97,
          "sim_elapsed_seconds": 46.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "device_id": "dev-ea74b8d0f2e1",
            "inventory_revision": "inv-2.0.0",
            "lag_seconds": 225.0,
            "within_900s_objective": true
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 98,
          "sim_elapsed_seconds": 271.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-028-42",
          "details": {
            "assigned_device_id": "dev-d4e451945206",
            "duplicate_created": false,
            "request_id": "req-93e366a125a5",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc028"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 99,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-028-42",
          "details": {
            "api_reported_status": "interrupted_recovery_required",
            "device_id": "dev-d4e451945206",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-28208750d2",
            "target_version": "2.0.0",
            "verified_status": "recovery_required"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 100,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-029-42",
          "details": {
            "case_id": "TC-029",
            "classification": "verified_pass",
            "status": "passed"
          },
          "event_name": "boundary_120s_checked",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 101,
          "sim_elapsed_seconds": 120.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-030-42",
          "details": {
            "case_id": "TC-030",
            "classification": "product_timeout",
            "status": "failed"
          },
          "event_name": "boundary_121s_checked",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 102,
          "sim_elapsed_seconds": 121.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-031-42",
          "details": {
            "case_id": "TC-031",
            "classification": "evidence_gap",
            "status": "blocked"
          },
          "event_name": "stopped_collector_checked",
          "recorded_at_utc": "2026-12-24T21:46:26Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 103,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "ui_automation",
          "correlation_id": "corr-tc-032-42",
          "details": {
            "case_id": "TC-032",
            "classification": "ui_verified",
            "evidence_artifact": "ui_tc032_evidence.json",
            "status": "passed"
          },
          "event_name": "console_freshness_checked",
          "recorded_at_utc": "2026-12-24T21:46:28Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 104,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "compatibility_fixture",
          "correlation_id": "corr-tc-033-42",
          "details": {
            "case_id": "TC-033",
            "expected_status": "failed",
            "fixture_id": "COMPAT-186S",
            "status": "failed"
          },
          "event_name": "compat_fixture_replayed",
          "recorded_at_utc": "2026-12-24T21:46:28Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 105,
          "sim_elapsed_seconds": 186.0
        },
        {
          "component": "compatibility_fixture",
          "correlation_id": "corr-tc-034-42",
          "details": {
            "case_id": "TC-034",
            "expected_status": "passed",
            "fixture_id": "COMPAT-52S",
            "status": "passed"
          },
          "event_name": "compat_fixture_replayed",
          "recorded_at_utc": "2026-12-24T21:46:28Z",
          "run_id": "run-baseline-s42-094cf51a",
          "seq": 106,
          "sim_elapsed_seconds": 52.0
        }
      ],
      "total_event_count": 106,
      "tc032_evidence": {
        "case_id": "TC-032",
        "run_id": "run-baseline-s42-094cf51a",
        "build": "2.0.0",
        "executed_at_utc": "2026-12-24T21:46:26Z",
        "browser_available": true,
        "browser_version": "149.0.7827.55",
        "suppressed_indicator_mutation": false,
        "fresh_probe": {
          "stale_banner_visible": false,
          "stale_banner_text": "",
          "hero_badge_text": "GO",
          "hero_date_text": "Reviewed 2026-12-24 12:00:00 UTC",
          "passed": true
        },
        "stale_probe": {
          "stale_banner_visible": true,
          "stale_banner_text": "Evidence freshness alert: assessment status is \"stale\". Review timestamp: 2026-12-27T12:00:00Z.",
          "hero_badge_text": "HOLD",
          "hero_date_text": "Reviewed 2026-12-27 12:00:00 UTC",
          "passed": true
        },
        "passed": true
      }
    },
    "rc1": {
      "run_id": "run-rc1-s42-77991533",
      "manifest": {
        "run_id": "run-rc1-s42-77991533",
        "build": "2.1.0-rc1",
        "seed": 42,
        "fault_profile": "rc1",
        "ruleset_id": "GATE-RULES-v1.5",
        "temporal_mode": "deterministic_scenario",
        "created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:28Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "expiry_semantics": "exclusive_end_expired_at_boundary",
        "real_elapsed_ms": 3392.93,
        "evidence_modes": [
          "local_integration",
          "ui_automation",
          "rule_unit_check",
          "fixture_replay"
        ],
        "simulated_inputs": [
          "device",
          "clock",
          "network",
          "organization"
        ],
        "vm_validation_status": "planned_not_executed",
        "matrix_valid": true,
        "core_matrix_required": 12,
        "core_matrix_observed": 12,
        "approved_plan_id": "PLAN-run-rc1-s42-77991533",
        "recommendation": "NO-GO",
        "reason_codes": [
          "BUG-001",
          "BUG-002",
          "BUG-003",
          "EXC_BUG-004",
          "FAIL_TC-003",
          "FAIL_TC-004",
          "FAIL_TC-005",
          "FAIL_TC-008",
          "FAIL_TC-009",
          "FAIL_TC-012",
          "FAIL_TC-013",
          "FAIL_TC-014",
          "FAIL_TC-015",
          "FAIL_TC-022",
          "MISSING_REQUIRED_DETAIL"
        ],
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 17,
          "failed": 12,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 17,
            "denominator": 29,
            "pct": 58.6,
            "display": "17/29 (58.6%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 16,
              "failed": 12,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 22,
            "failed": 12,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 22,
              "denominator": 34,
              "pct": 64.7,
              "display": "22/34 (64.7%)"
            }
          }
        },
        "defect_count": 4,
        "event_count": 102
      },
      "approved_plan": {
        "schema_version": "2.0",
        "plan_id": "PLAN-run-rc1-s42-77991533",
        "build": "2.1.0-rc1",
        "ruleset_id": "GATE-RULES-v1.5",
        "frozen_at_utc": "2026-12-24T09:30:00Z",
        "total_defined_cases": 34,
        "business_planned_count": 29,
        "business_p0_count": 23,
        "core_matrix_keys": [
          "ENV-01:rollback:2.1.0-rc1",
          "ENV-01:upgrade:2.1.0-rc1",
          "ENV-02:rollback:2.1.0-rc1",
          "ENV-02:upgrade:2.1.0-rc1",
          "ENV-05:rollback:2.1.0-rc1",
          "ENV-05:upgrade:2.1.0-rc1",
          "ENV-06:rollback:2.1.0-rc1",
          "ENV-06:upgrade:2.1.0-rc1",
          "ENV-07:rollback:2.1.0-rc1",
          "ENV-07:upgrade:2.1.0-rc1",
          "ENV-08:rollback:2.1.0-rc1",
          "ENV-08:upgrade:2.1.0-rc1"
        ],
        "counts_by_classification": {
          "business_acceptance": 28,
          "compatibility_fixture": 2,
          "rule_engine_unit": 3,
          "ui_automation": 1
        },
        "expected_cases": [
          {
            "case_id": "TC-001",
            "execution_key": "ENV-01:baseline:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "baseline",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-002",
            "execution_key": "ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-003",
            "execution_key": "ENV-02:upgrade:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-004",
            "execution_key": "ENV-01:rollback:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-005",
            "execution_key": "ENV-02:rollback:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-006",
            "execution_key": "ENV-05:upgrade:2.1.0-rc1",
            "env_id": "ENV-05",
            "operation": "upgrade",
            "priority": "P1",
            "core_matrix": true,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-007",
            "execution_key": "ENV-06:upgrade:2.1.0-rc1",
            "env_id": "ENV-06",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-008",
            "execution_key": "ENV-05:rollback:2.1.0-rc1",
            "env_id": "ENV-05",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-009",
            "execution_key": "ENV-06:rollback:2.1.0-rc1",
            "env_id": "ENV-06",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-010",
            "execution_key": "ENV-07:upgrade:2.1.0-rc1",
            "env_id": "ENV-07",
            "operation": "upgrade",
            "priority": "P1",
            "core_matrix": true,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-011",
            "execution_key": "ENV-08:upgrade:2.1.0-rc1",
            "env_id": "ENV-08",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-012",
            "execution_key": "ENV-07:rollback:2.1.0-rc1",
            "env_id": "ENV-07",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-013",
            "execution_key": "ENV-08:rollback:2.1.0-rc1",
            "env_id": "ENV-08",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-014",
            "execution_key": "TC-014:ENV-03:upgrade:2.1.0-rc1",
            "env_id": "ENV-03",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-015",
            "execution_key": "TC-015:ENV-04:rollback:2.1.0-rc1",
            "env_id": "ENV-04",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-016",
            "execution_key": "TC-016:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-017",
            "execution_key": "TC-017:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-018",
            "execution_key": "TC-018:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-019",
            "execution_key": "TC-019:ENV-05:upgrade:2.1.0-rc1",
            "env_id": "ENV-05",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-020",
            "execution_key": "TC-020:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-021",
            "execution_key": "TC-021:ENV-01:register:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "register",
            "priority": "P1",
            "core_matrix": false,
            "requirement_id": "REQ-002",
            "risk_id": "RSK-003",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-022",
            "execution_key": "TC-022:ENV-01:rollback:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-023",
            "execution_key": "TC-023:ENV-05:policy:2.1.0-rc1",
            "env_id": "ENV-05",
            "operation": "policy",
            "priority": "P1",
            "core_matrix": false,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-024",
            "execution_key": "TC-024:ENV-01:inventory:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "inventory",
            "priority": "P2",
            "core_matrix": false,
            "requirement_id": "REQ-004",
            "risk_id": "RSK-005",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-025",
            "execution_key": "TC-025:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-026",
            "execution_key": "TC-026:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-027",
            "execution_key": "TC-027:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-028",
            "execution_key": "TC-028:ENV-02:rollback:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-029",
            "execution_key": "TC-029:ENV-02:upgrade:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-030",
            "execution_key": "TC-030:ENV-02:upgrade:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-031",
            "execution_key": "TC-031:ENV-01:upgrade:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-008",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-032",
            "execution_key": "TC-032:ENV-01:console:2.1.0-rc1",
            "env_id": "ENV-01",
            "operation": "console",
            "priority": "P3",
            "core_matrix": false,
            "requirement_id": "REQ-007",
            "risk_id": "RSK-007",
            "test_classification": "ui_automation",
            "evidence_mode": "ui_automation",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-033",
            "execution_key": "TC-033:ENV-02:compat_fixture:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "compat_fixture",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "compatibility_fixture",
            "evidence_mode": "fixture_replay",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-034",
            "execution_key": "TC-034:ENV-02:compat_fixture:2.1.0-rc1",
            "env_id": "ENV-02",
            "operation": "compat_fixture",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "compatibility_fixture",
            "evidence_mode": "fixture_replay",
            "counts_in_business_metrics": false
          }
        ]
      },
      "matrix_validation": {
        "valid": true,
        "required_count": 12,
        "observed_core_rows": 12,
        "unique_required_present": 12,
        "duplicate_keys": [],
        "missing_keys": [],
        "unexpected_keys": [],
        "invalid_rows": 0,
        "affected_keys": []
      },
      "results": [
        {
          "case_id": "TC-001",
          "title": "Clean baseline installation and registration",
          "category": "install",
          "operation": "baseline",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "ENV-01:baseline:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Single logical endpoint registered with version 2.0.0, baseline policy rev-1, and healthy heartbeat",
          "actual": "device=dev-be993127e85c version=2.0.0 health=healthy",
          "oracle_details": {
            "db_verified": true,
            "health": "healthy"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-001-42",
          "first_checkin_seconds": 25.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-002",
          "title": "Windows 11 direct upgrade preserves identity and connectivity",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version updates once to candidate, device identity preserved, heartbeat received within 120 s",
          "actual": "Installer exit 0; version=2.1.0-rc1; first check-in at 39.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 39.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc1",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-400f68fadcce"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-002-42",
          "first_checkin_seconds": 39.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-003",
          "title": "Windows 11 authenticated proxy upgrade preserves proxy and checks in within 120 s",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-02:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Proxy config retained after restart, no HTTP 407 rejection, server receives valid check-in within 120 simulated seconds",
          "actual": "Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 407,
            "checkin_eval": {
              "status": "failed",
              "classification": "product_failure",
              "reason": "No valid check-in received by 120 s due to HTTP 407 proxy rejection.",
              "reasons": [
                "version_mismatch",
                "proxy_auth_407_no_signal",
                "no_signal_by_120s"
              ]
            },
            "db_version": "2.0.0",
            "policy_drift": null,
            "inventory_lag_seconds": null,
            "device_id": "dev-e34973304ff9"
          },
          "defect_id": "BUG-001",
          "correlation_id": "corr-tc-003-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-004",
          "title": "Windows 11 direct rollback restores 2.0.0, policy, and check-in",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-01:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Post-restart observed version is 2.0.0, policy rev-1 restored, heartbeat received within 120 s",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=41.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-255d8ad1b705"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-004-42",
          "first_checkin_seconds": 41.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-005",
          "title": "Windows 11 proxy rollback restores 2.0.0, proxy settings, and check-in",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-02:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Rollback API agrees with observed 2.0.0 version, policy rev-1 restored, authenticated check-in within 120 s",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=45.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-3bb0dfa86f64"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-005-42",
          "first_checkin_seconds": 45.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-006",
          "title": "Ubuntu 24.04 direct upgrade and policy sync",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-05:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Candidate version verified, heartbeat within 120 s, assigned policy revision applied",
          "actual": "Installer exit 0; version=2.1.0-rc1; first check-in at 49.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 49.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc1",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-a3d854e7cccc"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-006-42",
          "first_checkin_seconds": 49.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-007",
          "title": "Ubuntu 24.04 proxy upgrade and reconnect",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-06:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-06",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy preserved, candidate version verified, heartbeat within 120 s",
          "actual": "Installer exit 0; version=2.1.0-rc1; first check-in at 38.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 38.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc1",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-f5155f2d3611"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-007-42",
          "first_checkin_seconds": 38.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-008",
          "title": "Ubuntu 24.04 direct rollback restores 2.0.0 and policy",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-05:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=44.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-edf88b51c6e4"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-008-42",
          "first_checkin_seconds": 44.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-009",
          "title": "Ubuntu 24.04 proxy rollback restores 2.0.0 and connectivity",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-06:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-06",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, proxy heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=37.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-ca8d4cb98732"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-009-42",
          "first_checkin_seconds": 37.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-010",
          "title": "macOS direct upgrade and policy sync",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-07:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-07",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Candidate version verified, heartbeat within 120 s, policy synchronized",
          "actual": "Installer exit 0; version=2.1.0-rc1; first check-in at 41.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 41.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc1",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-18ae24d1da07"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-010-42",
          "first_checkin_seconds": 41.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-011",
          "title": "macOS proxy upgrade and reconnect",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-08:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-08",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy preserved, candidate version verified, heartbeat within 120 s",
          "actual": "Installer exit 0; version=2.1.0-rc1; first check-in at 67.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 67.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc1",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-0058276d189c"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-011-42",
          "first_checkin_seconds": 67.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-012",
          "title": "macOS direct rollback restores 2.0.0 and policy",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-07:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-07",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=34.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-7cfd55d586a1"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-012-42",
          "first_checkin_seconds": 34.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-013",
          "title": "macOS proxy rollback restores 2.0.0 and connectivity",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-08:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-08",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, proxy heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=51.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-40d58c1dd8d4"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-013-42",
          "first_checkin_seconds": 51.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-014",
          "title": "Windows Server 2022 restricted proxy upgrade recovery",
          "category": "server_extra",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-014:ENV-03:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-03",
          "os_family": "windows_server",
          "os_label": "Windows Server 2022",
          "network_mode": "restricted_proxy",
          "network_label": "Restricted",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Restricted proxy preserved, server heartbeat within 120 s, version matches candidate",
          "actual": "Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 407,
            "checkin_eval": {
              "status": "failed",
              "classification": "product_failure",
              "reason": "No valid check-in received by 120 s due to HTTP 407 proxy rejection.",
              "reasons": [
                "version_mismatch",
                "proxy_auth_407_no_signal",
                "no_signal_by_120s"
              ]
            },
            "db_version": "2.0.0",
            "policy_drift": null,
            "inventory_lag_seconds": null,
            "device_id": "dev-d6aadded6134"
          },
          "defect_id": "BUG-001",
          "correlation_id": "corr-tc-014-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-015",
          "title": "Windows Server 2025 direct upgrade and rollback recovery",
          "category": "server_extra",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-015:ENV-04:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-04",
          "os_family": "windows_server",
          "os_label": "Windows Server 2025",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Upgraded state verified and rollback cleanly restores 2.0.0 with policy rev-1",
          "actual": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=57.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "failed_version_mismatch",
            "observed_version": "2.1.0-rc1",
            "db_version": "2.1.0-rc1",
            "db_policy": "rev-2",
            "device_id": "dev-472f8e9c5f5a"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-015-42",
          "first_checkin_seconds": 57.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-016",
          "title": "Transient network interruption recovers before deadline",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-016:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Retry schedule reconnects once network returns before 120 s deadline and reports healthy",
          "actual": "Recovered after 35 s drop; first valid check-in at 74.0 s.",
          "oracle_details": {
            "checkin_elapsed_seconds": 74.0
          },
          "defect_id": null,
          "correlation_id": "corr-tc-016-42",
          "first_checkin_seconds": 74.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-017",
          "title": "Insufficient disk space aborts upgrade safely",
          "category": "failure_path",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-017:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Installer refuses upgrade cleanly, stays on 2.0.0, preserves identity and healthy check-in",
          "actual": "HTTP 409; retained version=2.0.0.",
          "oracle_details": {
            "status_code": 409,
            "db_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-017-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-018",
          "title": "Invalid synthetic package signature rejected without partial state",
          "category": "failure_path",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-018:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Package rejected before install; version stays 2.0.0; no partial DB state written",
          "actual": "HTTP 400; rejected invalid hash; retained version=2.0.0.",
          "oracle_details": {
            "status_code": 400,
            "db_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-018-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-019",
          "title": "Agent restart after upgrade preserves state and check-in",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-019:ENV-05:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Device identity, version, and policy survive restart with timely heartbeat",
          "actual": "Post-restart health=healthy, identity preserved.",
          "oracle_details": {
            "post_restart_health": "healthy"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-019-42",
          "first_checkin_seconds": 20.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-020",
          "title": "Backend timeout during heartbeat enters retry then recovers",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-020:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "First attempt recorded as failed receipt; retry succeeds within 120 s deadline",
          "actual": "Attempt 1 HTTP 504 recorded; retry accepted at 53.0 s.",
          "oracle_details": {
            "attempt_count": 2,
            "first_status": 504
          },
          "defect_id": null,
          "correlation_id": "corr-tc-020-42",
          "first_checkin_seconds": 53.0,
          "inventory_lag_seconds": null,
          "attempts": 2
        },
        {
          "case_id": "TC-021",
          "title": "Lost registration response retry keeps one logical endpoint",
          "category": "idempotency",
          "operation": "register",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-021:ENV-01:register:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-002",
          "risk_id": "RSK-003",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Exactly one logical device record persists in SQLite; both HTTP attempts remain auditable",
          "actual": "2 persistent endpoint record(s) after 2 registration attempts (attempt 1 HTTP 504, retry HTTP 201).",
          "oracle_details": {
            "persistent_records": 2,
            "attempt_count": 2,
            "device_ids": [
              "dev-74e610b7fbc4",
              "dev-9006871810bd"
            ]
          },
          "defect_id": "BUG-002",
          "correlation_id": "corr-tc-021-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 2
        },
        {
          "case_id": "TC-022",
          "title": "Automatic rollback triggers on failed post-upgrade health check",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-022:ENV-01:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Automatic rollback restores 2.0.0, policy rev-1, and healthy heartbeat",
          "actual": "API='succeeded', verified='failed_version_mismatch', observed_version='2.1.0-rc1'.",
          "oracle_details": {
            "request_id": "req-9d3f4cd711cf",
            "correlation_id": "corr-tc-022-42",
            "rollback_id": "rb-7efaf8ca66",
            "api_reported_status": "succeeded",
            "observed_version": "2.1.0-rc1",
            "observed_policy_revision": "rev-2",
            "verified_status": "failed_version_mismatch",
            "agent_state": "recovery_required",
            "device_id": "dev-8282b6660a27"
          },
          "defect_id": "BUG-003",
          "correlation_id": "corr-tc-022-42",
          "first_checkin_seconds": 41.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-023",
          "title": "Policy drift detected and surfaced after mismatch",
          "category": "policy",
          "operation": "policy",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-023:ENV-05:policy:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Server flags policy_drift=true explicitly and subsequent sync resolves mismatch",
          "actual": "Drift detected=True; resolved drift=False.",
          "oracle_details": {
            "initial_drift": true,
            "resolved_drift": false,
            "device_id": "dev-399bea4ecb91"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-023-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-024",
          "title": "Post-upgrade inventory revision meets 15-minute freshness objective",
          "category": "inventory",
          "operation": "inventory",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-024:ENV-01:inventory:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-004",
          "risk_id": "RSK-005",
          "priority": "P2",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Current inventory revision visible within 900 simulated seconds (15 min)",
          "actual": "Inventory revision 'inv-2.1.0-rc1' observed with 1140.0 s lag (19.0 simulated min vs 15 min objective).",
          "oracle_details": {
            "lag_seconds": 1140.0,
            "objective_seconds": 900,
            "pilot_bound_seconds": 1200
          },
          "defect_id": "BUG-004",
          "correlation_id": "corr-tc-024-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-025",
          "title": "Pending OS reboot holds upgrade state safely without false healthy",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-025:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "State reports awaiting_reboot/degraded rather than healthy until reboot clears and check-in succeeds",
          "actual": "State held as 'awaiting_reboot' (not falsely reported healthy).",
          "oracle_details": {
            "agent_state": "awaiting_reboot"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-025-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-026",
          "title": "Repeated deployment request executes upgrade only once",
          "category": "idempotency",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-026:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Endpoint upgraded once; duplicate request returns existing deployment record without reinstall",
          "actual": "Duplicate deployment deduplicated=True (reused dep-5a9289272b).",
          "oracle_details": {
            "request_id": "req-198f49fc9dbf",
            "deployment_id": "dep-5a9289272b",
            "status": "installed_pending_verification",
            "deduplicated": true,
            "target_version": "2.1.0-rc1"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-026-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-027",
          "title": "Inconsistent reported vs installer status fails health oracle",
          "category": "integrity",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-027:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Independent oracle marks check failed due to version mismatch",
          "actual": "Oracle rejected mismatch: computed_health=recovery_required (product_failure).",
          "oracle_details": {
            "hb_health": "recovery_required",
            "oracle": {
              "status": "failed",
              "classification": "product_failure",
              "reason": "Timely check-in (42.0 s) failed independent integrity checks: version_mismatch",
              "reasons": [
                "version_mismatch"
              ]
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-027-42",
          "first_checkin_seconds": 42.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-028",
          "title": "Interrupted rollback requires recovery instead of false success",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-028:ENV-02:rollback:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "State transitions to recovery_required; API never falsely claims rollback succeeded",
          "actual": "Interrupted rollback marked 'recovery_required' (API 'interrupted_recovery_required').",
          "oracle_details": {
            "request_id": "req-9f8d12125dc1",
            "correlation_id": "corr-tc-028-42",
            "rollback_id": "rb-3248e2d52f",
            "api_reported_status": "interrupted_recovery_required",
            "observed_version": "2.1.0-rc1",
            "observed_policy_revision": "rev-2",
            "verified_status": "recovery_required",
            "agent_state": "recovery_required"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-028-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-029",
          "title": "Check-in deadline boundary: exactly 120 seconds passes",
          "category": "boundary",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-029:ENV-02:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Oracle passes (120 <= 120 inclusive)",
          "actual": "Verified check-in at 120 s (<= 120.0 s inclusive), exit 0, version and identity match.",
          "oracle_details": {
            "status": "passed",
            "classification": "verified_pass",
            "reason": "Verified check-in at 120 s (<= 120.0 s inclusive), exit 0, version and identity match.",
            "reasons": []
          },
          "defect_id": null,
          "correlation_id": "corr-tc-029-42",
          "first_checkin_seconds": 120.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-030",
          "title": "Check-in deadline boundary: 121 seconds fails as product timeout",
          "category": "boundary",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-030:ENV-02:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Oracle fails with product_timeout (121 > 120)",
          "actual": "Oracle detected timeout: Check-in arrived at 121 s, exceeding the 120.0 s inclusive deadline.",
          "oracle_details": {
            "status": "failed",
            "classification": "product_timeout",
            "reason": "Check-in arrived at 121 s, exceeding the 120.0 s inclusive deadline.",
            "reasons": [
              "product_timeout_121s_gt_120.0s"
            ]
          },
          "defect_id": null,
          "correlation_id": "corr-tc-030-42",
          "first_checkin_seconds": 121.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-031",
          "title": "Stopped collector creates evidence gap distinct from product timeout",
          "category": "evidence_integrity",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-031:ENV-01:upgrade:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-008",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Recorded as evidence_gap (blocked/invalid measurement), not as product timeout failure",
          "actual": "Oracle classified stopped collector as 'evidence_gap' (not product timeout).",
          "oracle_details": {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": "Telemetry collector was stopped; no trustworthy check-in timestamp was recorded."
          },
          "defect_id": null,
          "correlation_id": "corr-tc-031-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-032",
          "title": "Console surfaces verified state and flags stale data",
          "category": "console",
          "operation": "console",
          "path_type": "positive",
          "test_classification": "ui_automation",
          "core_matrix": false,
          "execution_key": "TC-032:ENV-01:console:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-007",
          "risk_id": "RSK-007",
          "priority": "P3",
          "evidence_mode": "ui_automation",
          "simulated_inputs": [
            "clock",
            "organization"
          ],
          "status": "passed",
          "expected": "Fresh bundle hides stale warning banner; stale bundle visibly displays stale warning with timestamp and HOLD; suppressed banner causes test failure",
          "actual": "Fresh bundle hid stale banner and showed GO; stale bundle displayed visible stale warning banner with review timestamp and HOLD.",
          "oracle_details": {
            "classification": "ui_verified",
            "evidence_artifact": "ui_tc032_evidence.json",
            "browser_available": true,
            "fresh_probe_passed": true,
            "stale_probe_passed": true
          },
          "defect_id": null,
          "correlation_id": "corr-tc-032-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-033",
          "title": "Legacy compatibility fixture: 186 s late check-in fails",
          "category": "compatibility",
          "operation": "compat_fixture",
          "path_type": "failure_path",
          "test_classification": "compatibility_fixture",
          "core_matrix": false,
          "execution_key": "TC-033:ENV-02:compat_fixture:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "fixture_replay",
          "simulated_inputs": [
            "device",
            "clock"
          ],
          "status": "passed",
          "expected": "Fixture COMPAT-186S returns 'failed' (186 s vs 120 s)",
          "actual": "Oracle returned 'failed' (product_timeout) for 186 s.",
          "oracle_details": {
            "fixture_id": "COMPAT-186S",
            "oracle": {
              "status": "failed",
              "classification": "product_timeout",
              "reason": "Check-in arrived at 186 s, exceeding the 120.0 s inclusive deadline.",
              "reasons": [
                "product_timeout_186s_gt_120.0s"
              ]
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-033-42",
          "first_checkin_seconds": 186.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-034",
          "title": "Legacy compatibility fixture: 52 s timely retest passes",
          "category": "compatibility",
          "operation": "compat_fixture",
          "path_type": "positive",
          "test_classification": "compatibility_fixture",
          "core_matrix": false,
          "execution_key": "TC-034:ENV-02:compat_fixture:2.1.0-rc1",
          "build": "2.1.0-rc1",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "fixture_replay",
          "simulated_inputs": [
            "device",
            "clock"
          ],
          "status": "passed",
          "expected": "Fixture COMPAT-52S returns 'passed' (52 s vs 120 s)",
          "actual": "Oracle returned 'passed' (verified_pass) for 52 s.",
          "oracle_details": {
            "fixture_id": "COMPAT-52S",
            "oracle": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 52 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-034-42",
          "first_checkin_seconds": 52.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        }
      ],
      "defects": [
        {
          "id": "BUG-001",
          "title": "Windows proxy settings lost during upgrade",
          "severity": "Critical",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "affected_profile": "ENV-02 (Windows 11 Authenticated Proxy), ENV-03 (Windows Server 2022 Restricted)",
          "impact": "Installer reports exit code 0 while authenticated proxy configuration is dropped after restart, causing HTTP 407 rejection and loss of management check-in within 120 simulated seconds.",
          "reproduction": "Enroll Windows 11/Server endpoint behind authenticated proxy on 2.0.0 -> deploy 2.1.0-rc1 -> observe exit 0 -> wait up to 120 simulated seconds for heartbeat.",
          "expected": "Proxy settings retained across upgrade restart; authenticated server heartbeat received within 120 simulated seconds.",
          "severity_rationale": "Silent loss of remote control breaks recovery on proxy-mediated endpoints (non-waivable Critical).",
          "status": "open",
          "run_id": "run-rc1-s42-77991533",
          "build": "2.1.0-rc1",
          "disposition": "open_release_blocker",
          "observed": "Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
          "failed_case_count": 2,
          "failed_case_ids": [
            "TC-003",
            "TC-014"
          ],
          "failed_execution_keys": [
            "ENV-02:upgrade:2.1.0-rc1",
            "TC-014:ENV-03:upgrade:2.1.0-rc1"
          ],
          "correlation_ids": [
            "corr-tc-003-42",
            "corr-tc-014-42"
          ],
          "evidence_mode": "local_integration"
        },
        {
          "id": "BUG-002",
          "title": "Retry after lost registration response assigns duplicate device identity",
          "severity": "High",
          "requirement_id": "REQ-002",
          "risk_id": "RSK-003",
          "affected_profile": "ENV-01 (Windows 11 Direct \u2014 registration retry path)",
          "impact": "When HTTP response drops after server persistence, retrying registration creates a second logical endpoint record for the same stable device key.",
          "reproduction": "POST /register with simulate_lost_response=true -> observe HTTP 504 -> retry with identical stable_device_key -> query SQLite endpoints table.",
          "expected": "Exactly one logical endpoint record persists; both HTTP attempts remain auditable.",
          "severity_rationale": "Corrupts targeting, compliance, and licensing integrity (non-waivable High).",
          "status": "open",
          "run_id": "run-rc1-s42-77991533",
          "build": "2.1.0-rc1",
          "disposition": "open_release_blocker",
          "observed": "2 persistent endpoint record(s) after 2 registration attempts (attempt 1 HTTP 504, retry HTTP 201).",
          "failed_case_count": 1,
          "failed_case_ids": [
            "TC-021"
          ],
          "failed_execution_keys": [
            "TC-021:ENV-01:register:2.1.0-rc1"
          ],
          "correlation_ids": [
            "corr-tc-021-42"
          ],
          "evidence_mode": "local_integration"
        },
        {
          "id": "BUG-003",
          "title": "Rollback reports success before actual version changes",
          "severity": "Critical",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "affected_profile": "Core matrix rollback paths + ENV-04 (Windows Server 2025 Direct)",
          "impact": "Rollback API returns status 'succeeded' prematurely while observed post-restart agent version and policy remain on 2.1.0-rc1.",
          "reproduction": "Enroll endpoint on 2.1.0-rc1 -> POST /rollback targeting 2.0.0 -> compare API response with persisted SQLite observed_version.",
          "expected": "Rollback confirms completion only after observed version 2.0.0, policy rev-1, and timely heartbeat are verified.",
          "severity_rationale": "False-success recovery removes the team's safety net during incidents (non-waivable Critical).",
          "status": "open",
          "run_id": "run-rc1-s42-77991533",
          "build": "2.1.0-rc1",
          "disposition": "open_release_blocker",
          "observed": "API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=41.0 s.",
          "failed_case_count": 8,
          "failed_case_ids": [
            "TC-004",
            "TC-005",
            "TC-008",
            "TC-009",
            "TC-012",
            "TC-013",
            "TC-015",
            "TC-022"
          ],
          "failed_execution_keys": [
            "ENV-01:rollback:2.1.0-rc1",
            "ENV-02:rollback:2.1.0-rc1",
            "ENV-05:rollback:2.1.0-rc1",
            "ENV-06:rollback:2.1.0-rc1",
            "ENV-07:rollback:2.1.0-rc1",
            "ENV-08:rollback:2.1.0-rc1",
            "TC-015:ENV-04:rollback:2.1.0-rc1",
            "TC-022:ENV-01:rollback:2.1.0-rc1"
          ],
          "correlation_ids": [
            "corr-tc-004-42",
            "corr-tc-005-42",
            "corr-tc-008-42",
            "corr-tc-009-42",
            "corr-tc-012-42",
            "corr-tc-013-42",
            "corr-tc-015-42",
            "corr-tc-022-42"
          ],
          "evidence_mode": "local_integration"
        },
        {
          "id": "BUG-004",
          "title": "Post-upgrade inventory refresh misses 15-minute objective",
          "severity": "Medium",
          "requirement_id": "REQ-004",
          "risk_id": "RSK-005",
          "affected_profile": "ENV-01 (Windows 11 Direct) and upgraded endpoints",
          "impact": "Inventory revision update lags 1,140 simulated seconds (19 simulated minutes), exceeding the 900-second (15-minute) objective while remaining below the 1,200-second (20-minute) pilot bound.",
          "reproduction": "Complete upgrade -> inspect inventory_snapshots lag_seconds in SQLite -> compare to 900 s objective.",
          "expected": "Current inventory revision visible within 900 simulated seconds (15 minutes).",
          "severity_rationale": "Delayed visibility is bounded and mitigable via direct device state verification before operator actions (Medium \u2014 eligible for time-limited owner exception).",
          "status": "open",
          "run_id": "run-rc1-s42-77991533",
          "build": "2.1.0-rc1",
          "disposition": "open_accepted_exception_candidate",
          "observed": "Inventory revision 'inv-2.1.0-rc1' observed with 1140.0 s lag (19.0 simulated min vs 15 min objective).",
          "failed_case_count": 1,
          "failed_case_ids": [
            "TC-024"
          ],
          "failed_execution_keys": [
            "TC-024:ENV-01:inventory:2.1.0-rc1"
          ],
          "correlation_ids": [
            "corr-tc-024-42"
          ],
          "evidence_mode": "local_integration"
        }
      ],
      "rcas": [
        {
          "id": "RCA-001",
          "issue_id": "BUG-001",
          "run_id": "run-rc1-s42-77991533",
          "build": "2.1.0-rc1",
          "title": "Authenticated proxy settings dropped during Windows agent upgrade",
          "event_sequence": [
            {
              "seq": 9,
              "event_name": "endpoint_registration_attempt",
              "component": "registration_service",
              "sim_s": 0.0,
              "details": {
                "assigned_device_id": "dev-e34973304ff9",
                "duplicate_created": false,
                "request_id": "req-edac2851e340",
                "response_delivered": true,
                "reused_existing": false,
                "stable_device_key": "stable-env-02-tc-003"
              }
            },
            {
              "seq": 10,
              "event_name": "deployment_accepted",
              "component": "deployment_service",
              "sim_s": 4.0,
              "details": {
                "deployment_id": "dep-b19fed4b15",
                "device_id": "dev-e34973304ff9",
                "pending_reboot": false,
                "target_version": "2.1.0-rc1"
              }
            },
            {
              "seq": 11,
              "event_name": "heartbeat_rejected_or_gap",
              "component": "checkin_service",
              "sim_s": 124.0,
              "details": {
                "collector_active": true,
                "computed_health": "recovery_required",
                "device_id": "dev-e34973304ff9",
                "elapsed_since_restart_seconds": 120.0,
                "proxy_auth_status": 407,
                "reasons": [
                  "proxy_authentication_required_407"
                ]
              }
            }
          ],
          "competing_hypotheses": [
            {
              "hypothesis": "Backend heartbeat service outage or global timeout across all OS upgrades",
              "status": "REJECTED",
              "evidence": "TC-002 (ENV-01 direct) passed with check-in at 39.0 s and TC-007 (ENV-06 Ubuntu proxy) passed at 38.0 s during the same run."
            },
            {
              "hypothesis": "Windows installer binary failed to install the new agent build",
              "status": "REJECTED",
              "evidence": "Recorded deployment event shows installer_exit_code=0 and agent started reporting candidate version before proxy rejection (HTTP 407)."
            },
            {
              "hypothesis": "Windows upgrade migration dropped authenticated proxy settings causing HTTP 407 after restart",
              "status": "CONFIRMED",
              "evidence": "Isolated fault run (`only_bug_001` with same seed) reproduced HTTP 407 and missing server receipt exclusively on Windows proxy profiles (ENV-02, ENV-03)."
            }
          ],
          "discriminating_test": "Compare ENV-01 (direct) vs ENV-02 (Windows proxy) vs ENV-06 (Ubuntu proxy) in the same run, then isolate `only_bug_001` with identical seed.",
          "confirmed_cause": "Simulated 2.1.0-rc1 Windows upgrade path omits preserving authenticated proxy credentials across service replacement, triggering HTTP 407 rejections.",
          "correction": "Migrate encrypted proxy settings outside the replaced binary directory and restore before starting the post-upgrade check-in loop (verified in 2.1.0-rc2).",
          "prevention": "Keep core 3x2x2 matrix proxy upgrade checks mandatory release gates (REQ-003, P0).",
          "linked_retest_case": "TC-003 (ENV-02 in 2.1.0-rc2 run)"
        },
        {
          "id": "RCA-003",
          "issue_id": "BUG-003",
          "run_id": "run-rc1-s42-77991533",
          "build": "2.1.0-rc1",
          "title": "Rollback API reported success before observed version and policy reverted",
          "event_sequence": [
            {
              "seq": 12,
              "event_name": "endpoint_registration_attempt",
              "component": "registration_service",
              "sim_s": 0.0,
              "details": {
                "assigned_device_id": "dev-255d8ad1b705",
                "duplicate_created": false,
                "request_id": "req-4beabacd4059",
                "response_delivered": true,
                "reused_existing": false,
                "stable_device_key": "stable-env-01-tc-004"
              }
            },
            {
              "seq": 13,
              "event_name": "rollback_unverified_or_failed",
              "component": "rollback_service",
              "sim_s": 49.0,
              "details": {
                "api_reported_status": "succeeded",
                "device_id": "dev-255d8ad1b705",
                "observed_policy_revision": "rev-2",
                "observed_version": "2.1.0-rc1",
                "rollback_id": "rb-956851bdcd",
                "target_version": "2.0.0",
                "verified_status": "failed_version_mismatch"
              }
            }
          ],
          "competing_hypotheses": [
            {
              "hypothesis": "Network drop prevented rollback request from reaching the lab service",
              "status": "REJECTED",
              "evidence": "SQLite events show `rollback_unverified_or_failed` recorded for correlation_id=corr-tc-004-42 with api_reported_status='succeeded'."
            },
            {
              "hypothesis": "Rollback handler reported HTTP success before verifying post-restart agent state",
              "status": "CONFIRMED",
              "evidence": "Observed version remained on 2.1.0-rc1 while API reported 'succeeded'. Isolated `only_bug_003` run reproduces the mismatch cleanly."
            }
          ],
          "discriminating_test": "Compare rollback API `api_reported_status` against independent SQLite `endpoints.reported_version` and `reported_policy_revision` post-restart.",
          "confirmed_cause": "Simulated 2.1.0-rc1 rollback path marks completion immediately without waiting for post-restart version and policy verification.",
          "correction": "Require independent post-restart verification of version 2.0.0, policy rev-1, and check-in <= 120 s before reporting rollback verified (verified in 2.1.0-rc2).",
          "prevention": "Retain independent API-vs-DB consistency oracle on every rollback matrix cell (REQ-006, P0).",
          "linked_retest_case": "TC-004, TC-005 (2.1.0-rc2 run)"
        }
      ],
      "assessment": {
        "ruleset_id": "GATE-RULES-v1.5",
        "snapshot_label": "Initial assessment",
        "build": "2.1.0-rc1",
        "run_id": "run-rc1-s42-77991533",
        "run_created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:28Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "temporal_mode": "deterministic_scenario",
        "evidence_currency": "fresh",
        "recommendation": "NO-GO",
        "headline": "Pause the upgrade.",
        "plain_summary": "The upgrade finished, but the team lost contact with a Windows device. Pause the rollout until remote access and recovery work again.",
        "next_owner": "Engineering Lead",
        "next_action": "Pause rollout, fix confirmed blockers, and retest. Keep all remaining gaps visible.",
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 17,
          "failed": 12,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 17,
            "denominator": 29,
            "pct": 58.6,
            "display": "17/29 (58.6%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 16,
              "failed": 12,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 22,
            "failed": 12,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 22,
              "denominator": 34,
              "pct": 64.7,
              "display": "22/34 (64.7%)"
            }
          }
        },
        "unique_defects_by_severity": {
          "Critical": 2,
          "High": 1,
          "Medium": 1,
          "Low": 0
        },
        "confirmed_failing_profiles": [
          "ENV-01",
          "ENV-02",
          "ENV-03",
          "ENV-04",
          "ENV-05",
          "ENV-06",
          "ENV-07",
          "ENV-08"
        ],
        "blockers": [
          "Open Critical defect BUG-001: Windows proxy settings lost during upgrade",
          "Open High defect BUG-002: Retry after lost registration response assigns duplicate device identity",
          "Open Critical defect BUG-003: Rollback reports success before actual version changes",
          "Failed P0 check TC-003 (ENV-02): Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
          "Failed P0 check TC-004 (ENV-01): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=41.0 s.",
          "Failed P0 check TC-005 (ENV-02): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=45.0 s.",
          "Failed P0 check TC-008 (ENV-05): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=44.0 s.",
          "Failed P0 check TC-009 (ENV-06): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=37.0 s.",
          "Failed P0 check TC-012 (ENV-07): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=34.0 s.",
          "Failed P0 check TC-013 (ENV-08): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=51.0 s.",
          "Failed P0 check TC-014 (ENV-03): Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
          "Failed P0 check TC-015 (ENV-04): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=57.0 s.",
          "Failed P0 check TC-022 (ENV-01): API='succeeded', verified='failed_version_mismatch', observed_version='2.1.0-rc1'."
        ],
        "evidence_gaps": [
          "Case TC-003 is missing required policy_drift observation.",
          "Case TC-014 is missing required policy_drift observation."
        ],
        "pending_exceptions": [
          "Unaccepted Medium defect BUG-004: missing_risk_exception"
        ],
        "accepted_exceptions": [],
        "reason_codes": [
          "BUG-001",
          "BUG-002",
          "BUG-003",
          "EXC_BUG-004",
          "FAIL_TC-003",
          "FAIL_TC-004",
          "FAIL_TC-005",
          "FAIL_TC-008",
          "FAIL_TC-009",
          "FAIL_TC-012",
          "FAIL_TC-013",
          "FAIL_TC-014",
          "FAIL_TC-015",
          "FAIL_TC-022",
          "MISSING_REQUIRED_DETAIL"
        ],
        "all_reasons": [
          {
            "category": "evidence_gap",
            "code": "MISSING_REQUIRED_DETAIL",
            "message": "Case TC-003 is missing required policy_drift observation.",
            "evidence": "TC-003:policy_drift"
          },
          {
            "category": "evidence_gap",
            "code": "MISSING_REQUIRED_DETAIL",
            "message": "Case TC-014 is missing required policy_drift observation.",
            "evidence": "TC-014:policy_drift"
          },
          {
            "category": "blocker",
            "code": "BUG-001",
            "message": "Open Critical defect BUG-001: Windows proxy settings lost during upgrade",
            "evidence": "severity=Critical"
          },
          {
            "category": "blocker",
            "code": "BUG-002",
            "message": "Open High defect BUG-002: Retry after lost registration response assigns duplicate device identity",
            "evidence": "severity=High"
          },
          {
            "category": "blocker",
            "code": "BUG-003",
            "message": "Open Critical defect BUG-003: Rollback reports success before actual version changes",
            "evidence": "severity=Critical"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-003",
            "message": "Failed P0 check TC-003 (ENV-02): Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
            "evidence": "ENV-02:upgrade:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-004",
            "message": "Failed P0 check TC-004 (ENV-01): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=41.0 s.",
            "evidence": "ENV-01:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-005",
            "message": "Failed P0 check TC-005 (ENV-02): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=45.0 s.",
            "evidence": "ENV-02:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-008",
            "message": "Failed P0 check TC-008 (ENV-05): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=44.0 s.",
            "evidence": "ENV-05:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-009",
            "message": "Failed P0 check TC-009 (ENV-06): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=37.0 s.",
            "evidence": "ENV-06:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-012",
            "message": "Failed P0 check TC-012 (ENV-07): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=34.0 s.",
            "evidence": "ENV-07:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-013",
            "message": "Failed P0 check TC-013 (ENV-08): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=51.0 s.",
            "evidence": "ENV-08:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-014",
            "message": "Failed P0 check TC-014 (ENV-03): Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
            "evidence": "TC-014:ENV-03:upgrade:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-015",
            "message": "Failed P0 check TC-015 (ENV-04): API reported 'succeeded', observed version='2.1.0-rc1', policy='rev-2', check-in=57.0 s.",
            "evidence": "TC-015:ENV-04:rollback:2.1.0-rc1"
          },
          {
            "category": "blocker",
            "code": "FAIL_TC-022",
            "message": "Failed P0 check TC-022 (ENV-01): API='succeeded', verified='failed_version_mismatch', observed_version='2.1.0-rc1'.",
            "evidence": "TC-022:ENV-01:rollback:2.1.0-rc1"
          },
          {
            "category": "pending_exception",
            "code": "EXC_BUG-004",
            "message": "Unaccepted Medium defect BUG-004: missing_risk_exception",
            "evidence": "missing_risk_exception"
          }
        ],
        "pilot_eligible": false,
        "general_rollout_approved": false,
        "vm_validation_status": "planned_not_executed"
      },
      "events_preview": [
        {
          "component": "lab_api",
          "correlation_id": "corr-run-rc1-s42-77991533",
          "details": {
            "build": "2.1.0-rc1",
            "fault_profile": "rc1",
            "seed": 42
          },
          "event_name": "run_created",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 1,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-001-42",
          "details": {
            "assigned_device_id": "dev-be993127e85c",
            "duplicate_created": false,
            "request_id": "req-2f048af1b08c",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc001"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 2,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-001-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-be993127e85c",
            "elapsed_since_restart_seconds": 25.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 3,
          "sim_elapsed_seconds": 25.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "assigned_device_id": "dev-400f68fadcce",
            "duplicate_created": false,
            "request_id": "req-c81a82dd183d",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc-002"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 4,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "deployment_id": "dep-fab3594752",
            "device_id": "dev-400f68fadcce",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 5,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-400f68fadcce",
            "elapsed_since_restart_seconds": 39.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 6,
          "sim_elapsed_seconds": 43.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-400f68fadcce",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 7,
          "sim_elapsed_seconds": 43.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "device_id": "dev-400f68fadcce",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 8,
          "sim_elapsed_seconds": 1183.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "assigned_device_id": "dev-e34973304ff9",
            "duplicate_created": false,
            "request_id": "req-edac2851e340",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc-003"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 9,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "deployment_id": "dep-b19fed4b15",
            "device_id": "dev-e34973304ff9",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 10,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "collector_active": true,
            "computed_health": "recovery_required",
            "device_id": "dev-e34973304ff9",
            "elapsed_since_restart_seconds": 120.0,
            "proxy_auth_status": 407,
            "reasons": [
              "proxy_authentication_required_407"
            ]
          },
          "event_name": "heartbeat_rejected_or_gap",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 11,
          "sim_elapsed_seconds": 124.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-004-42",
          "details": {
            "assigned_device_id": "dev-255d8ad1b705",
            "duplicate_created": false,
            "request_id": "req-4beabacd4059",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc-004"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 12,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-004-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-255d8ad1b705",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-956851bdcd",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 13,
          "sim_elapsed_seconds": 49.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-005-42",
          "details": {
            "assigned_device_id": "dev-3bb0dfa86f64",
            "duplicate_created": false,
            "request_id": "req-71b1db8ee41a",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc-005"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 14,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-005-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-3bb0dfa86f64",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-536f2ce5c6",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 15,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "assigned_device_id": "dev-a3d854e7cccc",
            "duplicate_created": false,
            "request_id": "req-d1750bcb4db5",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc-006"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 16,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "deployment_id": "dep-85729b4516",
            "device_id": "dev-a3d854e7cccc",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 17,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-a3d854e7cccc",
            "elapsed_since_restart_seconds": 49.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 18,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-a3d854e7cccc",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 19,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "device_id": "dev-a3d854e7cccc",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 20,
          "sim_elapsed_seconds": 1193.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "assigned_device_id": "dev-f5155f2d3611",
            "duplicate_created": false,
            "request_id": "req-16eb7673659c",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-06-tc-007"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 21,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "deployment_id": "dep-f7e08f801c",
            "device_id": "dev-f5155f2d3611",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 22,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-f5155f2d3611",
            "elapsed_since_restart_seconds": 38.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 23,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-f5155f2d3611",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 24,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "device_id": "dev-f5155f2d3611",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 25,
          "sim_elapsed_seconds": 1182.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-008-42",
          "details": {
            "assigned_device_id": "dev-edf88b51c6e4",
            "duplicate_created": false,
            "request_id": "req-7592f7315f88",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc-008"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 26,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-008-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-edf88b51c6e4",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-ecca4a02b1",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 27,
          "sim_elapsed_seconds": 52.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-009-42",
          "details": {
            "assigned_device_id": "dev-ca8d4cb98732",
            "duplicate_created": false,
            "request_id": "req-d83353352e0c",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-06-tc-009"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 28,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-009-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-ca8d4cb98732",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-32de9e3a24",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 29,
          "sim_elapsed_seconds": 45.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "assigned_device_id": "dev-18ae24d1da07",
            "duplicate_created": false,
            "request_id": "req-b7b9fdffda65",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-07-tc-010"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 30,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "deployment_id": "dep-82c2109fb5",
            "device_id": "dev-18ae24d1da07",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 31,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-18ae24d1da07",
            "elapsed_since_restart_seconds": 41.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 32,
          "sim_elapsed_seconds": 45.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-18ae24d1da07",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 33,
          "sim_elapsed_seconds": 45.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "device_id": "dev-18ae24d1da07",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 34,
          "sim_elapsed_seconds": 1185.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "assigned_device_id": "dev-0058276d189c",
            "duplicate_created": false,
            "request_id": "req-e44ba99aa6d4",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-08-tc-011"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 35,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "deployment_id": "dep-ed9cf3c1bb",
            "device_id": "dev-0058276d189c",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 36,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-0058276d189c",
            "elapsed_since_restart_seconds": 67.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 37,
          "sim_elapsed_seconds": 71.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-0058276d189c",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 38,
          "sim_elapsed_seconds": 71.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "device_id": "dev-0058276d189c",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 39,
          "sim_elapsed_seconds": 1211.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-012-42",
          "details": {
            "assigned_device_id": "dev-7cfd55d586a1",
            "duplicate_created": false,
            "request_id": "req-cee47ae8974b",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-07-tc-012"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 40,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-012-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-7cfd55d586a1",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-c5048ca76a",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 41,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-013-42",
          "details": {
            "assigned_device_id": "dev-40d58c1dd8d4",
            "duplicate_created": false,
            "request_id": "req-6119098bc6a3",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-08-tc-013"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 42,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-013-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-40d58c1dd8d4",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-f669f59266",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 43,
          "sim_elapsed_seconds": 59.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "assigned_device_id": "dev-d6aadded6134",
            "duplicate_created": false,
            "request_id": "req-25ddcc3b1fa3",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-03-tc-014"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 44,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "deployment_id": "dep-886a565c9b",
            "device_id": "dev-d6aadded6134",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 45,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "collector_active": true,
            "computed_health": "recovery_required",
            "device_id": "dev-d6aadded6134",
            "elapsed_since_restart_seconds": 120.0,
            "proxy_auth_status": 407,
            "reasons": [
              "proxy_authentication_required_407"
            ]
          },
          "event_name": "heartbeat_rejected_or_gap",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 46,
          "sim_elapsed_seconds": 124.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-015-42",
          "details": {
            "assigned_device_id": "dev-472f8e9c5f5a",
            "duplicate_created": false,
            "request_id": "req-c97baa4dfe45",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-04-tc-015"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 47,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-015-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-472f8e9c5f5a",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-f06e4d9629",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 48,
          "sim_elapsed_seconds": 65.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "assigned_device_id": "dev-3f68616064be",
            "duplicate_created": false,
            "request_id": "req-80b545fb4dda",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc016"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 49,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "deployment_id": "dep-602f445549",
            "device_id": "dev-3f68616064be",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 50,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-3f68616064be",
            "elapsed_since_restart_seconds": 74.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 51,
          "sim_elapsed_seconds": 78.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-3f68616064be",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 52,
          "sim_elapsed_seconds": 78.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "device_id": "dev-3f68616064be",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 53,
          "sim_elapsed_seconds": 1218.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-017-42",
          "details": {
            "assigned_device_id": "dev-57a6b32a82f1",
            "duplicate_created": false,
            "request_id": "req-bef2a3924e7d",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc017"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 54,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-017-42",
          "details": {
            "device_id": "dev-57a6b32a82f1",
            "free_disk_mb": 120
          },
          "event_name": "deployment_aborted_disk_shortage",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 55,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-018-42",
          "details": {
            "assigned_device_id": "dev-5c56bee1e714",
            "duplicate_created": false,
            "request_id": "req-61be3b1a8d50",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc018"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 56,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-018-42",
          "details": {
            "deployment_id": "dep-d5678c4dda",
            "device_id": "dev-5c56bee1e714",
            "reason": "invalid_package_signature"
          },
          "event_name": "package_rejected_invalid_signature",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 57,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "assigned_device_id": "dev-c263172393e6",
            "duplicate_created": false,
            "request_id": "req-4bca1bca8fa2",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc019"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 58,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "deployment_id": "dep-2ffe60080e",
            "device_id": "dev-c263172393e6",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 59,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-c263172393e6",
            "elapsed_since_restart_seconds": 49.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 60,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-c263172393e6",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 61,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "device_id": "dev-c263172393e6",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 62,
          "sim_elapsed_seconds": 1193.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-c263172393e6",
            "elapsed_since_restart_seconds": 20.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 63,
          "sim_elapsed_seconds": 73.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "assigned_device_id": "dev-e1b820a29eff",
            "duplicate_created": false,
            "request_id": "req-fcb469030584",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc020"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 64,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "deployment_id": "dep-04a91f027c",
            "device_id": "dev-e1b820a29eff",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 65,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-e1b820a29eff",
            "elapsed_since_restart_seconds": 12.0,
            "proxy_auth_status": 504,
            "reasons": []
          },
          "event_name": "heartbeat_rejected_or_gap",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 66,
          "sim_elapsed_seconds": 16.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-e1b820a29eff",
            "elapsed_since_restart_seconds": 53.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 67,
          "sim_elapsed_seconds": 57.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-e1b820a29eff",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 68,
          "sim_elapsed_seconds": 57.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "device_id": "dev-e1b820a29eff",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 69,
          "sim_elapsed_seconds": 1197.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-021-42",
          "details": {
            "assigned_device_id": "dev-9006871810bd",
            "duplicate_created": false,
            "request_id": "req-02c06137bd2a",
            "response_delivered": false,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc021"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 70,
          "sim_elapsed_seconds": 1.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-021-42",
          "details": {
            "assigned_device_id": "dev-74e610b7fbc4",
            "duplicate_created": true,
            "request_id": "req-5c1554b8204d",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc021"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 71,
          "sim_elapsed_seconds": 6.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-022-42",
          "details": {
            "assigned_device_id": "dev-8282b6660a27",
            "duplicate_created": false,
            "request_id": "req-7a0c81afa558",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc022"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 72,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-022-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-8282b6660a27",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-7efaf8ca66",
            "target_version": "2.0.0",
            "verified_status": "failed_version_mismatch"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 73,
          "sim_elapsed_seconds": 49.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "assigned_device_id": "dev-399bea4ecb91",
            "duplicate_created": false,
            "request_id": "req-1d9c3181709b",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc023"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 74,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-399bea4ecb91",
            "drift_detected": true,
            "reported_policy_revision": "rev-1"
          },
          "event_name": "policy_drift_detected",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 75,
          "sim_elapsed_seconds": 15.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-399bea4ecb91",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 76,
          "sim_elapsed_seconds": 30.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "assigned_device_id": "dev-141d9c579fcb",
            "duplicate_created": false,
            "request_id": "req-aa875651a0fa",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc024"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 77,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "deployment_id": "dep-c89f7047e5",
            "device_id": "dev-141d9c579fcb",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 78,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-141d9c579fcb",
            "elapsed_since_restart_seconds": 39.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 79,
          "sim_elapsed_seconds": 43.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-141d9c579fcb",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 80,
          "sim_elapsed_seconds": 43.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "device_id": "dev-141d9c579fcb",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 81,
          "sim_elapsed_seconds": 1183.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-025-42",
          "details": {
            "assigned_device_id": "dev-2f130ca5d8d6",
            "duplicate_created": false,
            "request_id": "req-443eb3e1f958",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc025"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 82,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-025-42",
          "details": {
            "deployment_id": "dep-66d120dc7c",
            "device_id": "dev-2f130ca5d8d6",
            "pending_reboot": true,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 83,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "assigned_device_id": "dev-97ab88432027",
            "duplicate_created": false,
            "request_id": "req-8947b6894107",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc026"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 84,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "deployment_id": "dep-5a9289272b",
            "device_id": "dev-97ab88432027",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 85,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-97ab88432027",
            "elapsed_since_restart_seconds": 39.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 86,
          "sim_elapsed_seconds": 43.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-97ab88432027",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 87,
          "sim_elapsed_seconds": 43.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "device_id": "dev-97ab88432027",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 88,
          "sim_elapsed_seconds": 1183.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "deployment_id": "dep-5a9289272b",
            "device_id": "dev-97ab88432027"
          },
          "event_name": "deployment_deduplicated",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 89,
          "sim_elapsed_seconds": 45.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "assigned_device_id": "dev-432a74e06700",
            "duplicate_created": false,
            "request_id": "req-5db69fe0b1c1",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc027"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 90,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "deployment_id": "dep-107ac32bd9",
            "device_id": "dev-432a74e06700",
            "pending_reboot": false,
            "target_version": "2.1.0-rc1"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 91,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "collector_active": true,
            "computed_health": "recovery_required",
            "device_id": "dev-432a74e06700",
            "elapsed_since_restart_seconds": 42.0,
            "proxy_auth_status": 200,
            "reasons": [
              "version_mismatch_expected_2.1.0-rc1_got_1.9.9-wrong"
            ]
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 92,
          "sim_elapsed_seconds": 46.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-432a74e06700",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 93,
          "sim_elapsed_seconds": 46.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "device_id": "dev-432a74e06700",
            "inventory_revision": "inv-2.1.0-rc1",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 94,
          "sim_elapsed_seconds": 1186.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-028-42",
          "details": {
            "assigned_device_id": "dev-ce9ab59be051",
            "duplicate_created": false,
            "request_id": "req-a34fcc006c8e",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc028"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 95,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-028-42",
          "details": {
            "api_reported_status": "interrupted_recovery_required",
            "device_id": "dev-ce9ab59be051",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc1",
            "rollback_id": "rb-3248e2d52f",
            "target_version": "2.0.0",
            "verified_status": "recovery_required"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 96,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-029-42",
          "details": {
            "case_id": "TC-029",
            "classification": "verified_pass",
            "status": "passed"
          },
          "event_name": "boundary_120s_checked",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 97,
          "sim_elapsed_seconds": 120.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-030-42",
          "details": {
            "case_id": "TC-030",
            "classification": "product_timeout",
            "status": "failed"
          },
          "event_name": "boundary_121s_checked",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 98,
          "sim_elapsed_seconds": 121.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-031-42",
          "details": {
            "case_id": "TC-031",
            "classification": "evidence_gap",
            "status": "blocked"
          },
          "event_name": "stopped_collector_checked",
          "recorded_at_utc": "2026-12-24T21:46:29Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 99,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "ui_automation",
          "correlation_id": "corr-tc-032-42",
          "details": {
            "case_id": "TC-032",
            "classification": "ui_verified",
            "evidence_artifact": "ui_tc032_evidence.json",
            "status": "passed"
          },
          "event_name": "console_freshness_checked",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 100,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "compatibility_fixture",
          "correlation_id": "corr-tc-033-42",
          "details": {
            "case_id": "TC-033",
            "expected_status": "failed",
            "fixture_id": "COMPAT-186S",
            "status": "failed"
          },
          "event_name": "compat_fixture_replayed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 101,
          "sim_elapsed_seconds": 186.0
        },
        {
          "component": "compatibility_fixture",
          "correlation_id": "corr-tc-034-42",
          "details": {
            "case_id": "TC-034",
            "expected_status": "passed",
            "fixture_id": "COMPAT-52S",
            "status": "passed"
          },
          "event_name": "compat_fixture_replayed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc1-s42-77991533",
          "seq": 102,
          "sim_elapsed_seconds": 52.0
        }
      ],
      "total_event_count": 102,
      "tc032_evidence": {
        "case_id": "TC-032",
        "run_id": "run-rc1-s42-77991533",
        "build": "2.1.0-rc1",
        "executed_at_utc": "2026-12-24T21:46:29Z",
        "browser_available": true,
        "browser_version": "149.0.7827.55",
        "suppressed_indicator_mutation": false,
        "fresh_probe": {
          "stale_banner_visible": false,
          "stale_banner_text": "",
          "hero_badge_text": "GO",
          "hero_date_text": "Reviewed 2026-12-24 12:00:00 UTC",
          "passed": true
        },
        "stale_probe": {
          "stale_banner_visible": true,
          "stale_banner_text": "Evidence freshness alert: assessment status is \"stale\". Review timestamp: 2026-12-27T12:00:00Z.",
          "hero_badge_text": "HOLD",
          "hero_date_text": "Reviewed 2026-12-27 12:00:00 UTC",
          "passed": true
        },
        "passed": true
      }
    },
    "rc2": {
      "run_id": "run-rc2-s42-4fb0c4b6",
      "manifest": {
        "run_id": "run-rc2-s42-4fb0c4b6",
        "build": "2.1.0-rc2",
        "seed": 42,
        "fault_profile": "rc2",
        "ruleset_id": "GATE-RULES-v1.5",
        "temporal_mode": "deterministic_scenario",
        "created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:32Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "expiry_semantics": "exclusive_end_expired_at_boundary",
        "real_elapsed_ms": 3159.48,
        "evidence_modes": [
          "local_integration",
          "ui_automation",
          "rule_unit_check",
          "fixture_replay"
        ],
        "simulated_inputs": [
          "device",
          "clock",
          "network",
          "organization"
        ],
        "vm_validation_status": "planned_not_executed",
        "matrix_valid": true,
        "core_matrix_required": 12,
        "core_matrix_observed": 12,
        "approved_plan_id": "PLAN-run-rc2-s42-4fb0c4b6",
        "recommendation": "CONDITIONAL GO",
        "reason_codes": [
          "EXC-BUG004-RC2"
        ],
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 28,
          "failed": 1,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 28,
            "denominator": 29,
            "pct": 96.6,
            "display": "28/29 (96.6%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 27,
              "failed": 1,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 33,
            "failed": 1,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 33,
              "denominator": 34,
              "pct": 97.1,
              "display": "33/34 (97.1%)"
            }
          }
        },
        "defect_count": 1,
        "event_count": 106
      },
      "approved_plan": {
        "schema_version": "2.0",
        "plan_id": "PLAN-run-rc2-s42-4fb0c4b6",
        "build": "2.1.0-rc2",
        "ruleset_id": "GATE-RULES-v1.5",
        "frozen_at_utc": "2026-12-24T09:30:00Z",
        "total_defined_cases": 34,
        "business_planned_count": 29,
        "business_p0_count": 23,
        "core_matrix_keys": [
          "ENV-01:rollback:2.1.0-rc2",
          "ENV-01:upgrade:2.1.0-rc2",
          "ENV-02:rollback:2.1.0-rc2",
          "ENV-02:upgrade:2.1.0-rc2",
          "ENV-05:rollback:2.1.0-rc2",
          "ENV-05:upgrade:2.1.0-rc2",
          "ENV-06:rollback:2.1.0-rc2",
          "ENV-06:upgrade:2.1.0-rc2",
          "ENV-07:rollback:2.1.0-rc2",
          "ENV-07:upgrade:2.1.0-rc2",
          "ENV-08:rollback:2.1.0-rc2",
          "ENV-08:upgrade:2.1.0-rc2"
        ],
        "counts_by_classification": {
          "business_acceptance": 28,
          "compatibility_fixture": 2,
          "rule_engine_unit": 3,
          "ui_automation": 1
        },
        "expected_cases": [
          {
            "case_id": "TC-001",
            "execution_key": "ENV-01:baseline:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "baseline",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-002",
            "execution_key": "ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-003",
            "execution_key": "ENV-02:upgrade:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-004",
            "execution_key": "ENV-01:rollback:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-005",
            "execution_key": "ENV-02:rollback:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-006",
            "execution_key": "ENV-05:upgrade:2.1.0-rc2",
            "env_id": "ENV-05",
            "operation": "upgrade",
            "priority": "P1",
            "core_matrix": true,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-007",
            "execution_key": "ENV-06:upgrade:2.1.0-rc2",
            "env_id": "ENV-06",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-008",
            "execution_key": "ENV-05:rollback:2.1.0-rc2",
            "env_id": "ENV-05",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-009",
            "execution_key": "ENV-06:rollback:2.1.0-rc2",
            "env_id": "ENV-06",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-010",
            "execution_key": "ENV-07:upgrade:2.1.0-rc2",
            "env_id": "ENV-07",
            "operation": "upgrade",
            "priority": "P1",
            "core_matrix": true,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-011",
            "execution_key": "ENV-08:upgrade:2.1.0-rc2",
            "env_id": "ENV-08",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-012",
            "execution_key": "ENV-07:rollback:2.1.0-rc2",
            "env_id": "ENV-07",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-013",
            "execution_key": "ENV-08:rollback:2.1.0-rc2",
            "env_id": "ENV-08",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": true,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-014",
            "execution_key": "TC-014:ENV-03:upgrade:2.1.0-rc2",
            "env_id": "ENV-03",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-015",
            "execution_key": "TC-015:ENV-04:rollback:2.1.0-rc2",
            "env_id": "ENV-04",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-016",
            "execution_key": "TC-016:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-017",
            "execution_key": "TC-017:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-018",
            "execution_key": "TC-018:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-019",
            "execution_key": "TC-019:ENV-05:upgrade:2.1.0-rc2",
            "env_id": "ENV-05",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-020",
            "execution_key": "TC-020:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-021",
            "execution_key": "TC-021:ENV-01:register:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "register",
            "priority": "P1",
            "core_matrix": false,
            "requirement_id": "REQ-002",
            "risk_id": "RSK-003",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-022",
            "execution_key": "TC-022:ENV-01:rollback:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-023",
            "execution_key": "TC-023:ENV-05:policy:2.1.0-rc2",
            "env_id": "ENV-05",
            "operation": "policy",
            "priority": "P1",
            "core_matrix": false,
            "requirement_id": "REQ-005",
            "risk_id": "RSK-006",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-024",
            "execution_key": "TC-024:ENV-01:inventory:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "inventory",
            "priority": "P2",
            "core_matrix": false,
            "requirement_id": "REQ-004",
            "risk_id": "RSK-005",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-025",
            "execution_key": "TC-025:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-026",
            "execution_key": "TC-026:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-027",
            "execution_key": "TC-027:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-001",
            "risk_id": "RSK-001",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-028",
            "execution_key": "TC-028:ENV-02:rollback:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "rollback",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-006",
            "risk_id": "RSK-004",
            "test_classification": "business_acceptance",
            "evidence_mode": "local_integration",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-029",
            "execution_key": "TC-029:ENV-02:upgrade:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-030",
            "execution_key": "TC-030:ENV-02:upgrade:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-031",
            "execution_key": "TC-031:ENV-01:upgrade:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "upgrade",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-008",
            "test_classification": "rule_engine_unit",
            "evidence_mode": "rule_unit_check",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-032",
            "execution_key": "TC-032:ENV-01:console:2.1.0-rc2",
            "env_id": "ENV-01",
            "operation": "console",
            "priority": "P3",
            "core_matrix": false,
            "requirement_id": "REQ-007",
            "risk_id": "RSK-007",
            "test_classification": "ui_automation",
            "evidence_mode": "ui_automation",
            "counts_in_business_metrics": true
          },
          {
            "case_id": "TC-033",
            "execution_key": "TC-033:ENV-02:compat_fixture:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "compat_fixture",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "compatibility_fixture",
            "evidence_mode": "fixture_replay",
            "counts_in_business_metrics": false
          },
          {
            "case_id": "TC-034",
            "execution_key": "TC-034:ENV-02:compat_fixture:2.1.0-rc2",
            "env_id": "ENV-02",
            "operation": "compat_fixture",
            "priority": "P0",
            "core_matrix": false,
            "requirement_id": "REQ-003",
            "risk_id": "RSK-002",
            "test_classification": "compatibility_fixture",
            "evidence_mode": "fixture_replay",
            "counts_in_business_metrics": false
          }
        ]
      },
      "matrix_validation": {
        "valid": true,
        "required_count": 12,
        "observed_core_rows": 12,
        "unique_required_present": 12,
        "duplicate_keys": [],
        "missing_keys": [],
        "unexpected_keys": [],
        "invalid_rows": 0,
        "affected_keys": []
      },
      "results": [
        {
          "case_id": "TC-001",
          "title": "Clean baseline installation and registration",
          "category": "install",
          "operation": "baseline",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "ENV-01:baseline:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Single logical endpoint registered with version 2.0.0, baseline policy rev-1, and healthy heartbeat",
          "actual": "device=dev-242d72d8b617 version=2.0.0 health=healthy",
          "oracle_details": {
            "db_verified": true,
            "health": "healthy"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-001-42",
          "first_checkin_seconds": 25.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-002",
          "title": "Windows 11 direct upgrade preserves identity and connectivity",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version updates once to candidate, device identity preserved, heartbeat received within 120 s",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 38.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 38.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-9f3187cac0ab"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-002-42",
          "first_checkin_seconds": 38.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-003",
          "title": "Windows 11 authenticated proxy upgrade preserves proxy and checks in within 120 s",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-02:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy config retained after restart, no HTTP 407 rejection, server receives valid check-in within 120 simulated seconds",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 53.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 53.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-572c1a151494"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-003-42",
          "first_checkin_seconds": 53.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-004",
          "title": "Windows 11 direct rollback restores 2.0.0, policy, and check-in",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-01:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Post-restart observed version is 2.0.0, policy rev-1 restored, heartbeat received within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=44.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-e2887150a459"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-004-42",
          "first_checkin_seconds": 44.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-005",
          "title": "Windows 11 proxy rollback restores 2.0.0, proxy settings, and check-in",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-02:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Rollback API agrees with observed 2.0.0 version, policy rev-1 restored, authenticated check-in within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=43.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-635441f4e576"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-005-42",
          "first_checkin_seconds": 43.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-006",
          "title": "Ubuntu 24.04 direct upgrade and policy sync",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-05:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Candidate version verified, heartbeat within 120 s, assigned policy revision applied",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 49.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 49.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-c98eb17c008c"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-006-42",
          "first_checkin_seconds": 49.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-007",
          "title": "Ubuntu 24.04 proxy upgrade and reconnect",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-06:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-06",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy preserved, candidate version verified, heartbeat within 120 s",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 61.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 61.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-19d9f12f3c2b"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-007-42",
          "first_checkin_seconds": 61.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-008",
          "title": "Ubuntu 24.04 direct rollback restores 2.0.0 and policy",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-05:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=58.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-8473af33f03b"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-008-42",
          "first_checkin_seconds": 58.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-009",
          "title": "Ubuntu 24.04 proxy rollback restores 2.0.0 and connectivity",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-06:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-06",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, proxy heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=59.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-607d741f6fbf"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-009-42",
          "first_checkin_seconds": 59.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-010",
          "title": "macOS direct upgrade and policy sync",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-07:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-07",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Candidate version verified, heartbeat within 120 s, policy synchronized",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 60.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 60.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-fb3211f628c9"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-010-42",
          "first_checkin_seconds": 60.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-011",
          "title": "macOS proxy upgrade and reconnect",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-08:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-08",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Proxy preserved, candidate version verified, heartbeat within 120 s",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 63.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 63.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-e958fe2fd1ca"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-011-42",
          "first_checkin_seconds": 63.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-012",
          "title": "macOS direct rollback restores 2.0.0 and policy",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-07:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-07",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=40.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-0898a9fb95c7"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-012-42",
          "first_checkin_seconds": 40.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-013",
          "title": "macOS proxy rollback restores 2.0.0 and connectivity",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": true,
          "execution_key": "ENV-08:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-08",
          "os_family": "macos",
          "os_label": "macOS",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Version 2.0.0 verified, policy rev-1 restored, proxy heartbeat within 120 s",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=37.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-92e6b73f246b"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-013-42",
          "first_checkin_seconds": 37.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-014",
          "title": "Windows Server 2022 restricted proxy upgrade recovery",
          "category": "server_extra",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-014:ENV-03:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-03",
          "os_family": "windows_server",
          "os_label": "Windows Server 2022",
          "network_mode": "restricted_proxy",
          "network_label": "Restricted",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Restricted proxy preserved, server heartbeat within 120 s, version matches candidate",
          "actual": "Installer exit 0; version=2.1.0-rc2; first check-in at 68.0 s; policy drift=False; inventory lag=1140.0 s.",
          "oracle_details": {
            "installer_exit_code": 0,
            "proxy_auth_status": 200,
            "checkin_eval": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 68.0 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            },
            "db_version": "2.1.0-rc2",
            "policy_drift": false,
            "inventory_lag_seconds": 1140.0,
            "device_id": "dev-9dfdd7200395"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-014-42",
          "first_checkin_seconds": 68.0,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-015",
          "title": "Windows Server 2025 direct upgrade and rollback recovery",
          "category": "server_extra",
          "operation": "rollback",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-015:ENV-04:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-04",
          "os_family": "windows_server",
          "os_label": "Windows Server 2025",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Upgraded state verified and rollback cleanly restores 2.0.0 with policy rev-1",
          "actual": "API reported 'succeeded', observed version='2.0.0', policy='rev-1', check-in=39.0 s.",
          "oracle_details": {
            "api_reported_status": "succeeded",
            "verified_status": "verified",
            "observed_version": "2.0.0",
            "db_version": "2.0.0",
            "db_policy": "rev-1",
            "device_id": "dev-ef0c9ffd4fdd"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-015-42",
          "first_checkin_seconds": 39.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-016",
          "title": "Transient network interruption recovers before deadline",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-016:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Retry schedule reconnects once network returns before 120 s deadline and reports healthy",
          "actual": "Recovered after 35 s drop; first valid check-in at 73.0 s.",
          "oracle_details": {
            "checkin_elapsed_seconds": 73.0
          },
          "defect_id": null,
          "correlation_id": "corr-tc-016-42",
          "first_checkin_seconds": 73.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-017",
          "title": "Insufficient disk space aborts upgrade safely",
          "category": "failure_path",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-017:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Installer refuses upgrade cleanly, stays on 2.0.0, preserves identity and healthy check-in",
          "actual": "HTTP 409; retained version=2.0.0.",
          "oracle_details": {
            "status_code": 409,
            "db_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-017-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-018",
          "title": "Invalid synthetic package signature rejected without partial state",
          "category": "failure_path",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-018:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Package rejected before install; version stays 2.0.0; no partial DB state written",
          "actual": "HTTP 400; rejected invalid hash; retained version=2.0.0.",
          "oracle_details": {
            "status_code": 400,
            "db_version": "2.0.0"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-018-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-019",
          "title": "Agent restart after upgrade preserves state and check-in",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-019:ENV-05:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Device identity, version, and policy survive restart with timely heartbeat",
          "actual": "Post-restart health=healthy, identity preserved.",
          "oracle_details": {
            "post_restart_health": "healthy"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-019-42",
          "first_checkin_seconds": 20.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-020",
          "title": "Backend timeout during heartbeat enters retry then recovers",
          "category": "resilience",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-020:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "First attempt recorded as failed receipt; retry succeeds within 120 s deadline",
          "actual": "Attempt 1 HTTP 504 recorded; retry accepted at 52.0 s.",
          "oracle_details": {
            "attempt_count": 2,
            "first_status": 504
          },
          "defect_id": null,
          "correlation_id": "corr-tc-020-42",
          "first_checkin_seconds": 52.0,
          "inventory_lag_seconds": null,
          "attempts": 2
        },
        {
          "case_id": "TC-021",
          "title": "Lost registration response retry keeps one logical endpoint",
          "category": "idempotency",
          "operation": "register",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-021:ENV-01:register:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-002",
          "risk_id": "RSK-003",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Exactly one logical device record persists in SQLite; both HTTP attempts remain auditable",
          "actual": "1 persistent endpoint record(s) after 2 registration attempts (attempt 1 HTTP 504, retry HTTP 200).",
          "oracle_details": {
            "persistent_records": 1,
            "attempt_count": 2,
            "device_ids": [
              "dev-2adf8f999e06"
            ]
          },
          "defect_id": null,
          "correlation_id": "corr-tc-021-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 2
        },
        {
          "case_id": "TC-022",
          "title": "Automatic rollback triggers on failed post-upgrade health check",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-022:ENV-01:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Automatic rollback restores 2.0.0, policy rev-1, and healthy heartbeat",
          "actual": "API='succeeded', verified='verified', observed_version='2.0.0'.",
          "oracle_details": {
            "request_id": "req-fce4e7260f73",
            "correlation_id": "corr-tc-022-42",
            "rollback_id": "rb-b39d2adef4",
            "api_reported_status": "succeeded",
            "observed_version": "2.0.0",
            "observed_policy_revision": "rev-1",
            "verified_status": "verified",
            "agent_state": "healthy",
            "device_id": "dev-b4c7d35f0731"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-022-42",
          "first_checkin_seconds": 44.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-023",
          "title": "Policy drift detected and surfaced after mismatch",
          "category": "policy",
          "operation": "policy",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-023:ENV-05:policy:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-05",
          "os_family": "linux",
          "os_label": "Ubuntu 24.04",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-005",
          "risk_id": "RSK-006",
          "priority": "P1",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Server flags policy_drift=true explicitly and subsequent sync resolves mismatch",
          "actual": "Drift detected=True; resolved drift=False.",
          "oracle_details": {
            "initial_drift": true,
            "resolved_drift": false,
            "device_id": "dev-7dc14b110b99"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-023-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-024",
          "title": "Post-upgrade inventory revision meets 15-minute freshness objective",
          "category": "inventory",
          "operation": "inventory",
          "path_type": "positive",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-024:ENV-01:inventory:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-004",
          "risk_id": "RSK-005",
          "priority": "P2",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "failed",
          "expected": "Current inventory revision visible within 900 simulated seconds (15 min)",
          "actual": "Inventory revision 'inv-2.1.0-rc2' observed with 1140.0 s lag (19.0 simulated min vs 15 min objective).",
          "oracle_details": {
            "lag_seconds": 1140.0,
            "objective_seconds": 900,
            "pilot_bound_seconds": 1200
          },
          "defect_id": "BUG-004",
          "correlation_id": "corr-tc-024-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": 1140.0,
          "attempts": 1
        },
        {
          "case_id": "TC-025",
          "title": "Pending OS reboot holds upgrade state safely without false healthy",
          "category": "upgrade",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-025:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "State reports awaiting_reboot/degraded rather than healthy until reboot clears and check-in succeeds",
          "actual": "State held as 'awaiting_reboot' (not falsely reported healthy).",
          "oracle_details": {
            "agent_state": "awaiting_reboot"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-025-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-026",
          "title": "Repeated deployment request executes upgrade only once",
          "category": "idempotency",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-026:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Endpoint upgraded once; duplicate request returns existing deployment record without reinstall",
          "actual": "Duplicate deployment deduplicated=True (reused dep-c22e47db54).",
          "oracle_details": {
            "request_id": "req-2bcd79c0f6c2",
            "deployment_id": "dep-c22e47db54",
            "status": "installed_pending_verification",
            "deduplicated": true,
            "target_version": "2.1.0-rc2"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-026-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-027",
          "title": "Inconsistent reported vs installer status fails health oracle",
          "category": "integrity",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-027:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-001",
          "risk_id": "RSK-001",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Independent oracle marks check failed due to version mismatch",
          "actual": "Oracle rejected mismatch: computed_health=recovery_required (product_failure).",
          "oracle_details": {
            "hb_health": "recovery_required",
            "oracle": {
              "status": "failed",
              "classification": "product_failure",
              "reason": "Timely check-in (42.0 s) failed independent integrity checks: version_mismatch",
              "reasons": [
                "version_mismatch"
              ]
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-027-42",
          "first_checkin_seconds": 42.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-028",
          "title": "Interrupted rollback requires recovery instead of false success",
          "category": "rollback",
          "operation": "rollback",
          "path_type": "failure_path",
          "test_classification": "business_acceptance",
          "core_matrix": false,
          "execution_key": "TC-028:ENV-02:rollback:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-006",
          "risk_id": "RSK-004",
          "priority": "P0",
          "evidence_mode": "local_integration",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "State transitions to recovery_required; API never falsely claims rollback succeeded",
          "actual": "Interrupted rollback marked 'recovery_required' (API 'interrupted_recovery_required').",
          "oracle_details": {
            "request_id": "req-024dfa07d4f8",
            "correlation_id": "corr-tc-028-42",
            "rollback_id": "rb-e4e09ab814",
            "api_reported_status": "interrupted_recovery_required",
            "observed_version": "2.1.0-rc2",
            "observed_policy_revision": "rev-2",
            "verified_status": "recovery_required",
            "agent_state": "recovery_required"
          },
          "defect_id": null,
          "correlation_id": "corr-tc-028-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-029",
          "title": "Check-in deadline boundary: exactly 120 seconds passes",
          "category": "boundary",
          "operation": "upgrade",
          "path_type": "positive",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-029:ENV-02:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Oracle passes (120 <= 120 inclusive)",
          "actual": "Verified check-in at 120 s (<= 120.0 s inclusive), exit 0, version and identity match.",
          "oracle_details": {
            "status": "passed",
            "classification": "verified_pass",
            "reason": "Verified check-in at 120 s (<= 120.0 s inclusive), exit 0, version and identity match.",
            "reasons": []
          },
          "defect_id": null,
          "correlation_id": "corr-tc-029-42",
          "first_checkin_seconds": 120.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-030",
          "title": "Check-in deadline boundary: 121 seconds fails as product timeout",
          "category": "boundary",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-030:ENV-02:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Oracle fails with product_timeout (121 > 120)",
          "actual": "Oracle detected timeout: Check-in arrived at 121 s, exceeding the 120.0 s inclusive deadline.",
          "oracle_details": {
            "status": "failed",
            "classification": "product_timeout",
            "reason": "Check-in arrived at 121 s, exceeding the 120.0 s inclusive deadline.",
            "reasons": [
              "product_timeout_121s_gt_120.0s"
            ]
          },
          "defect_id": null,
          "correlation_id": "corr-tc-030-42",
          "first_checkin_seconds": 121.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-031",
          "title": "Stopped collector creates evidence gap distinct from product timeout",
          "category": "evidence_integrity",
          "operation": "upgrade",
          "path_type": "failure_path",
          "test_classification": "rule_engine_unit",
          "core_matrix": false,
          "execution_key": "TC-031:ENV-01:upgrade:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-008",
          "priority": "P0",
          "evidence_mode": "rule_unit_check",
          "simulated_inputs": [
            "device",
            "clock",
            "network"
          ],
          "status": "passed",
          "expected": "Recorded as evidence_gap (blocked/invalid measurement), not as product timeout failure",
          "actual": "Oracle classified stopped collector as 'evidence_gap' (not product timeout).",
          "oracle_details": {
            "status": "blocked",
            "classification": "evidence_gap",
            "reason": "Telemetry collector was stopped; no trustworthy check-in timestamp was recorded."
          },
          "defect_id": null,
          "correlation_id": "corr-tc-031-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-032",
          "title": "Console surfaces verified state and flags stale data",
          "category": "console",
          "operation": "console",
          "path_type": "positive",
          "test_classification": "ui_automation",
          "core_matrix": false,
          "execution_key": "TC-032:ENV-01:console:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-01",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "direct",
          "network_label": "Direct",
          "requirement_id": "REQ-007",
          "risk_id": "RSK-007",
          "priority": "P3",
          "evidence_mode": "ui_automation",
          "simulated_inputs": [
            "clock",
            "organization"
          ],
          "status": "passed",
          "expected": "Fresh bundle hides stale warning banner; stale bundle visibly displays stale warning with timestamp and HOLD; suppressed banner causes test failure",
          "actual": "Fresh bundle hid stale banner and showed GO; stale bundle displayed visible stale warning banner with review timestamp and HOLD.",
          "oracle_details": {
            "classification": "ui_verified",
            "evidence_artifact": "ui_tc032_evidence.json",
            "browser_available": true,
            "fresh_probe_passed": true,
            "stale_probe_passed": true
          },
          "defect_id": null,
          "correlation_id": "corr-tc-032-42",
          "first_checkin_seconds": null,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-033",
          "title": "Legacy compatibility fixture: 186 s late check-in fails",
          "category": "compatibility",
          "operation": "compat_fixture",
          "path_type": "failure_path",
          "test_classification": "compatibility_fixture",
          "core_matrix": false,
          "execution_key": "TC-033:ENV-02:compat_fixture:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "fixture_replay",
          "simulated_inputs": [
            "device",
            "clock"
          ],
          "status": "passed",
          "expected": "Fixture COMPAT-186S returns 'failed' (186 s vs 120 s)",
          "actual": "Oracle returned 'failed' (product_timeout) for 186 s.",
          "oracle_details": {
            "fixture_id": "COMPAT-186S",
            "oracle": {
              "status": "failed",
              "classification": "product_timeout",
              "reason": "Check-in arrived at 186 s, exceeding the 120.0 s inclusive deadline.",
              "reasons": [
                "product_timeout_186s_gt_120.0s"
              ]
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-033-42",
          "first_checkin_seconds": 186.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        },
        {
          "case_id": "TC-034",
          "title": "Legacy compatibility fixture: 52 s timely retest passes",
          "category": "compatibility",
          "operation": "compat_fixture",
          "path_type": "positive",
          "test_classification": "compatibility_fixture",
          "core_matrix": false,
          "execution_key": "TC-034:ENV-02:compat_fixture:2.1.0-rc2",
          "build": "2.1.0-rc2",
          "env_id": "ENV-02",
          "os_family": "windows",
          "os_label": "Windows 11",
          "network_mode": "proxy",
          "network_label": "Proxy",
          "requirement_id": "REQ-003",
          "risk_id": "RSK-002",
          "priority": "P0",
          "evidence_mode": "fixture_replay",
          "simulated_inputs": [
            "device",
            "clock"
          ],
          "status": "passed",
          "expected": "Fixture COMPAT-52S returns 'passed' (52 s vs 120 s)",
          "actual": "Oracle returned 'passed' (verified_pass) for 52 s.",
          "oracle_details": {
            "fixture_id": "COMPAT-52S",
            "oracle": {
              "status": "passed",
              "classification": "verified_pass",
              "reason": "Verified check-in at 52 s (<= 120.0 s inclusive), exit 0, version and identity match.",
              "reasons": []
            }
          },
          "defect_id": null,
          "correlation_id": "corr-tc-034-42",
          "first_checkin_seconds": 52.0,
          "inventory_lag_seconds": null,
          "attempts": 1
        }
      ],
      "defects": [
        {
          "id": "BUG-004",
          "title": "Post-upgrade inventory refresh misses 15-minute objective",
          "severity": "Medium",
          "requirement_id": "REQ-004",
          "risk_id": "RSK-005",
          "affected_profile": "ENV-01 (Windows 11 Direct) and upgraded endpoints",
          "impact": "Inventory revision update lags 1,140 simulated seconds (19 simulated minutes), exceeding the 900-second (15-minute) objective while remaining below the 1,200-second (20-minute) pilot bound.",
          "reproduction": "Complete upgrade -> inspect inventory_snapshots lag_seconds in SQLite -> compare to 900 s objective.",
          "expected": "Current inventory revision visible within 900 simulated seconds (15 minutes).",
          "severity_rationale": "Delayed visibility is bounded and mitigable via direct device state verification before operator actions (Medium \u2014 eligible for time-limited owner exception).",
          "status": "open",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "build": "2.1.0-rc2",
          "disposition": "open_accepted_exception_candidate",
          "observed": "Inventory revision 'inv-2.1.0-rc2' observed with 1140.0 s lag (19.0 simulated min vs 15 min objective).",
          "failed_case_count": 1,
          "failed_case_ids": [
            "TC-024"
          ],
          "failed_execution_keys": [
            "TC-024:ENV-01:inventory:2.1.0-rc2"
          ],
          "correlation_ids": [
            "corr-tc-024-42"
          ],
          "evidence_mode": "local_integration"
        }
      ],
      "rcas": [],
      "assessment": {
        "ruleset_id": "GATE-RULES-v1.5",
        "snapshot_label": "After risk review",
        "build": "2.1.0-rc2",
        "run_id": "run-rc2-s42-4fb0c4b6",
        "run_created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:32Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "temporal_mode": "deterministic_scenario",
        "evidence_currency": "fresh",
        "recommendation": "CONDITIONAL GO",
        "headline": "Recommend a limited pilot.",
        "plain_summary": "Critical checks passed. A time-limited acceptance (EXC-BUG004-RC2) covers the remaining medium-priority risk for a limited pilot only. General rollout requires a separate review.",
        "next_owner": "IT Operations (pilot only \u2014 not started)",
        "next_action": "Monitor the bounded 1% (100-device) 60-minute pilot with direct state checks and immediate stop rules. Wider rollout requires a separate review.",
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 28,
          "failed": 1,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 28,
            "denominator": 29,
            "pct": 96.6,
            "display": "28/29 (96.6%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 27,
              "failed": 1,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 33,
            "failed": 1,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 33,
              "denominator": 34,
              "pct": 97.1,
              "display": "33/34 (97.1%)"
            }
          }
        },
        "unique_defects_by_severity": {
          "Critical": 0,
          "High": 0,
          "Medium": 1,
          "Low": 0
        },
        "confirmed_failing_profiles": [
          "ENV-01"
        ],
        "blockers": [],
        "evidence_gaps": [],
        "pending_exceptions": [],
        "accepted_exceptions": [
          {
            "exception_id": "EXC-BUG004-RC2",
            "issue_id": "BUG-004",
            "severity": "Medium",
            "requirement_id": "REQ-004",
            "business_owner": "ROLE-REL-OWNER (Fictional VP IT Operations)",
            "affected_scope": "Windows 11 direct post-upgrade inventory revision freshness on ENV-01 (TC-024; observed delay up to 1140 simulated seconds / 19 min vs 15 min objective).",
            "scope_match": {
              "environment_ids": [
                "ENV-01"
              ],
              "os_families": [
                "windows"
              ],
              "network_modes": [
                "direct"
              ],
              "case_ids": [
                "TC-024"
              ],
              "requirement_id": "REQ-004",
              "metric": "inventory_lag_seconds"
            },
            "residual_impact": "Operators may temporarily see prior inventory revision in console views for up to 20 simulated minutes.",
            "approved_at_utc": "2026-12-24T09:00:00Z",
            "expires_at_utc": "2026-12-25T18:00:00Z",
            "expiry_semantics": "exclusive_end_expired_at_boundary",
            "accepted_bound_metric": "inventory_lag_seconds",
            "accepted_bound_seconds": 1200,
            "accepted_bound_label": "20 simulated minutes",
            "product_objective_seconds": 900.0,
            "mitigation": "Operations executes direct device-state check before any inventory-dependent targeting during the 1% (100-device) 60-minute pilot.",
            "stop_condition": "Immediately pause pilot on any verified loss of control, failed rollback, new duplicate device identity, or inventory delay exceeding 20 simulated minutes (1200 s).",
            "pilot_plan": {
              "fleet_fraction": "1% of fictional fleet (100 simulated-context devices)",
              "fleet_fraction_pct": 1.0,
              "observation_window_minutes": 60,
              "pause_owner": "ROLE-OPS-LEAD",
              "investigation_owner": "ROLE-ENG-LEAD",
              "restore_owner": "ROLE-OPS-LEAD",
              "recovery_confirmation": "Server-verified version 2.0.0, policy revision match, and heartbeat receipt within 120 s.",
              "next_review": "Separate release-owner review after 60-minute pilot window before any expansion.",
              "status": "PROPOSED_NOT_STARTED"
            }
          }
        ],
        "reason_codes": [
          "EXC-BUG004-RC2"
        ],
        "all_reasons": [
          {
            "category": "accepted_exception",
            "code": "EXC-BUG004-RC2",
            "message": "Accepted Medium risk BUG-004 under EXC-BUG004-RC2 until 2026-12-25T18:00:00Z (test remains FAILED; product objective missed).",
            "evidence": "owner=ROLE-REL-OWNER (Fictional VP IT Operations)"
          }
        ],
        "pilot_eligible": true,
        "general_rollout_approved": false,
        "vm_validation_status": "planned_not_executed"
      },
      "assessment_before_review": {
        "ruleset_id": "GATE-RULES-v1.5",
        "snapshot_label": "Before risk review",
        "build": "2.1.0-rc2",
        "run_id": "run-rc2-s42-4fb0c4b6",
        "run_created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:32Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "temporal_mode": "deterministic_scenario",
        "evidence_currency": "fresh",
        "recommendation": "HOLD",
        "headline": "The fix works. One risk remains.",
        "plain_summary": "Remote access and recovery checks passed on the retest. One medium-priority inventory delay still needs a release-owner decision before a limited pilot.",
        "next_owner": "Release Owner",
        "next_action": "Obtain a time-limited release-owner risk decision, mitigation, and stop rule before piloting.",
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 28,
          "failed": 1,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 28,
            "denominator": 29,
            "pct": 96.6,
            "display": "28/29 (96.6%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 27,
              "failed": 1,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 33,
            "failed": 1,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 33,
              "denominator": 34,
              "pct": 97.1,
              "display": "33/34 (97.1%)"
            }
          }
        },
        "unique_defects_by_severity": {
          "Critical": 0,
          "High": 0,
          "Medium": 1,
          "Low": 0
        },
        "confirmed_failing_profiles": [
          "ENV-01"
        ],
        "blockers": [],
        "evidence_gaps": [],
        "pending_exceptions": [
          "Unaccepted Medium defect BUG-004: missing_risk_exception"
        ],
        "accepted_exceptions": [],
        "reason_codes": [
          "EXC_BUG-004"
        ],
        "all_reasons": [
          {
            "category": "pending_exception",
            "code": "EXC_BUG-004",
            "message": "Unaccepted Medium defect BUG-004: missing_risk_exception",
            "evidence": "missing_risk_exception"
          }
        ],
        "pilot_eligible": false,
        "general_rollout_approved": false,
        "vm_validation_status": "planned_not_executed"
      },
      "assessment_after_review": {
        "ruleset_id": "GATE-RULES-v1.5",
        "snapshot_label": "After risk review",
        "build": "2.1.0-rc2",
        "run_id": "run-rc2-s42-4fb0c4b6",
        "run_created_at_utc": "2026-12-24T09:30:00Z",
        "real_executed_at_utc": "2026-12-24T21:46:32Z",
        "review_time_utc": "2026-12-24T12:00:00Z",
        "temporal_mode": "deterministic_scenario",
        "evidence_currency": "fresh",
        "recommendation": "CONDITIONAL GO",
        "headline": "Recommend a limited pilot.",
        "plain_summary": "Critical checks passed. A time-limited acceptance (EXC-BUG004-RC2) covers the remaining medium-priority risk for a limited pilot only. General rollout requires a separate review.",
        "next_owner": "IT Operations (pilot only \u2014 not started)",
        "next_action": "Monitor the bounded 1% (100-device) 60-minute pilot with direct state checks and immediate stop rules. Wider rollout requires a separate review.",
        "metrics": {
          "scope_label": "business_acceptance_and_ui_only",
          "planned": 29,
          "passed": 28,
          "failed": 1,
          "blocked": 0,
          "not_run": 0,
          "completion": {
            "numerator": 29,
            "denominator": 29,
            "pct": 100.0,
            "display": "29/29 (100.0%)"
          },
          "pass_rate": {
            "numerator": 28,
            "denominator": 29,
            "pct": 96.6,
            "display": "28/29 (96.6%)"
          },
          "p0_coverage": {
            "numerator": 23,
            "denominator": 23,
            "pct": 100.0,
            "display": "23/23 (100.0%)"
          },
          "total_defined_cases": 34,
          "by_classification": {
            "business_acceptance": {
              "planned": 28,
              "passed": 27,
              "failed": 1,
              "blocked": 0,
              "not_run": 0
            },
            "rule_engine_unit": {
              "planned": 3,
              "passed": 3,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "ui_automation": {
              "planned": 1,
              "passed": 1,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            },
            "compatibility_fixture": {
              "planned": 2,
              "passed": 2,
              "failed": 0,
              "blocked": 0,
              "not_run": 0
            }
          },
          "all_suite": {
            "planned": 34,
            "passed": 33,
            "failed": 1,
            "blocked": 0,
            "not_run": 0,
            "completion": {
              "numerator": 34,
              "denominator": 34,
              "pct": 100.0,
              "display": "34/34 (100.0%)"
            },
            "pass_rate": {
              "numerator": 33,
              "denominator": 34,
              "pct": 97.1,
              "display": "33/34 (97.1%)"
            }
          }
        },
        "unique_defects_by_severity": {
          "Critical": 0,
          "High": 0,
          "Medium": 1,
          "Low": 0
        },
        "confirmed_failing_profiles": [
          "ENV-01"
        ],
        "blockers": [],
        "evidence_gaps": [],
        "pending_exceptions": [],
        "accepted_exceptions": [
          {
            "exception_id": "EXC-BUG004-RC2",
            "issue_id": "BUG-004",
            "severity": "Medium",
            "requirement_id": "REQ-004",
            "business_owner": "ROLE-REL-OWNER (Fictional VP IT Operations)",
            "affected_scope": "Windows 11 direct post-upgrade inventory revision freshness on ENV-01 (TC-024; observed delay up to 1140 simulated seconds / 19 min vs 15 min objective).",
            "scope_match": {
              "environment_ids": [
                "ENV-01"
              ],
              "os_families": [
                "windows"
              ],
              "network_modes": [
                "direct"
              ],
              "case_ids": [
                "TC-024"
              ],
              "requirement_id": "REQ-004",
              "metric": "inventory_lag_seconds"
            },
            "residual_impact": "Operators may temporarily see prior inventory revision in console views for up to 20 simulated minutes.",
            "approved_at_utc": "2026-12-24T09:00:00Z",
            "expires_at_utc": "2026-12-25T18:00:00Z",
            "expiry_semantics": "exclusive_end_expired_at_boundary",
            "accepted_bound_metric": "inventory_lag_seconds",
            "accepted_bound_seconds": 1200,
            "accepted_bound_label": "20 simulated minutes",
            "product_objective_seconds": 900.0,
            "mitigation": "Operations executes direct device-state check before any inventory-dependent targeting during the 1% (100-device) 60-minute pilot.",
            "stop_condition": "Immediately pause pilot on any verified loss of control, failed rollback, new duplicate device identity, or inventory delay exceeding 20 simulated minutes (1200 s).",
            "pilot_plan": {
              "fleet_fraction": "1% of fictional fleet (100 simulated-context devices)",
              "fleet_fraction_pct": 1.0,
              "observation_window_minutes": 60,
              "pause_owner": "ROLE-OPS-LEAD",
              "investigation_owner": "ROLE-ENG-LEAD",
              "restore_owner": "ROLE-OPS-LEAD",
              "recovery_confirmation": "Server-verified version 2.0.0, policy revision match, and heartbeat receipt within 120 s.",
              "next_review": "Separate release-owner review after 60-minute pilot window before any expansion.",
              "status": "PROPOSED_NOT_STARTED"
            }
          }
        ],
        "reason_codes": [
          "EXC-BUG004-RC2"
        ],
        "all_reasons": [
          {
            "category": "accepted_exception",
            "code": "EXC-BUG004-RC2",
            "message": "Accepted Medium risk BUG-004 under EXC-BUG004-RC2 until 2026-12-25T18:00:00Z (test remains FAILED; product objective missed).",
            "evidence": "owner=ROLE-REL-OWNER (Fictional VP IT Operations)"
          }
        ],
        "pilot_eligible": true,
        "general_rollout_approved": false,
        "vm_validation_status": "planned_not_executed"
      },
      "events_preview": [
        {
          "component": "lab_api",
          "correlation_id": "corr-run-rc2-s42-4fb0c4b6",
          "details": {
            "build": "2.1.0-rc2",
            "fault_profile": "rc2",
            "seed": 42
          },
          "event_name": "run_created",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 1,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-001-42",
          "details": {
            "assigned_device_id": "dev-242d72d8b617",
            "duplicate_created": false,
            "request_id": "req-6a9f5f77b266",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc001"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 2,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-001-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-242d72d8b617",
            "elapsed_since_restart_seconds": 25.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 3,
          "sim_elapsed_seconds": 25.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "assigned_device_id": "dev-9f3187cac0ab",
            "duplicate_created": false,
            "request_id": "req-c07e746dafda",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc-002"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 4,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "deployment_id": "dep-f5e03b53ae",
            "device_id": "dev-9f3187cac0ab",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 5,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-9f3187cac0ab",
            "elapsed_since_restart_seconds": 38.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 6,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-9f3187cac0ab",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 7,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-002-42",
          "details": {
            "device_id": "dev-9f3187cac0ab",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 8,
          "sim_elapsed_seconds": 1182.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "assigned_device_id": "dev-572c1a151494",
            "duplicate_created": false,
            "request_id": "req-f8a7fc86784f",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc-003"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 9,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "deployment_id": "dep-04ea086a22",
            "device_id": "dev-572c1a151494",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 10,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-572c1a151494",
            "elapsed_since_restart_seconds": 53.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 11,
          "sim_elapsed_seconds": 57.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-572c1a151494",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 12,
          "sim_elapsed_seconds": 57.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-003-42",
          "details": {
            "device_id": "dev-572c1a151494",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 13,
          "sim_elapsed_seconds": 1197.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-004-42",
          "details": {
            "assigned_device_id": "dev-e2887150a459",
            "duplicate_created": false,
            "request_id": "req-3b1a76d52291",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc-004"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 14,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-004-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-e2887150a459",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-4039dbd014",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 15,
          "sim_elapsed_seconds": 52.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-005-42",
          "details": {
            "assigned_device_id": "dev-635441f4e576",
            "duplicate_created": false,
            "request_id": "req-d579eb74224a",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc-005"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 16,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-005-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-635441f4e576",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-8a6a3d1876",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 17,
          "sim_elapsed_seconds": 51.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "assigned_device_id": "dev-c98eb17c008c",
            "duplicate_created": false,
            "request_id": "req-3f23adbcb485",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc-006"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 18,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "deployment_id": "dep-326a929e83",
            "device_id": "dev-c98eb17c008c",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 19,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-c98eb17c008c",
            "elapsed_since_restart_seconds": 49.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 20,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-c98eb17c008c",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 21,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-006-42",
          "details": {
            "device_id": "dev-c98eb17c008c",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 22,
          "sim_elapsed_seconds": 1193.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "assigned_device_id": "dev-19d9f12f3c2b",
            "duplicate_created": false,
            "request_id": "req-134ef1e7596e",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-06-tc-007"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 23,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "deployment_id": "dep-a49f885eb5",
            "device_id": "dev-19d9f12f3c2b",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 24,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-19d9f12f3c2b",
            "elapsed_since_restart_seconds": 61.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 25,
          "sim_elapsed_seconds": 65.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-19d9f12f3c2b",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 26,
          "sim_elapsed_seconds": 65.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-007-42",
          "details": {
            "device_id": "dev-19d9f12f3c2b",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 27,
          "sim_elapsed_seconds": 1205.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-008-42",
          "details": {
            "assigned_device_id": "dev-8473af33f03b",
            "duplicate_created": false,
            "request_id": "req-94a1b970be40",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc-008"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 28,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-008-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-8473af33f03b",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-59be35f1a8",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 29,
          "sim_elapsed_seconds": 66.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-009-42",
          "details": {
            "assigned_device_id": "dev-607d741f6fbf",
            "duplicate_created": false,
            "request_id": "req-792f8d91331e",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-06-tc-009"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 30,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-009-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-607d741f6fbf",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-82247d9061",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 31,
          "sim_elapsed_seconds": 67.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "assigned_device_id": "dev-fb3211f628c9",
            "duplicate_created": false,
            "request_id": "req-ef9ccb7c8b89",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-07-tc-010"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 32,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "deployment_id": "dep-29aa0f5082",
            "device_id": "dev-fb3211f628c9",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 33,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-fb3211f628c9",
            "elapsed_since_restart_seconds": 60.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 34,
          "sim_elapsed_seconds": 64.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-fb3211f628c9",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 35,
          "sim_elapsed_seconds": 64.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-010-42",
          "details": {
            "device_id": "dev-fb3211f628c9",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 36,
          "sim_elapsed_seconds": 1204.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "assigned_device_id": "dev-e958fe2fd1ca",
            "duplicate_created": false,
            "request_id": "req-56c2a405a15f",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-08-tc-011"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 37,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "deployment_id": "dep-91356eced9",
            "device_id": "dev-e958fe2fd1ca",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 38,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-e958fe2fd1ca",
            "elapsed_since_restart_seconds": 63.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 39,
          "sim_elapsed_seconds": 67.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-e958fe2fd1ca",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 40,
          "sim_elapsed_seconds": 67.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-011-42",
          "details": {
            "device_id": "dev-e958fe2fd1ca",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 41,
          "sim_elapsed_seconds": 1207.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-012-42",
          "details": {
            "assigned_device_id": "dev-0898a9fb95c7",
            "duplicate_created": false,
            "request_id": "req-f7ff849e0567",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-07-tc-012"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 42,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-012-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-0898a9fb95c7",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-aa9608e508",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 43,
          "sim_elapsed_seconds": 48.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-013-42",
          "details": {
            "assigned_device_id": "dev-92e6b73f246b",
            "duplicate_created": false,
            "request_id": "req-fa6141d530b4",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-08-tc-013"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 44,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-013-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-92e6b73f246b",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-14672cf67a",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 45,
          "sim_elapsed_seconds": 45.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "assigned_device_id": "dev-9dfdd7200395",
            "duplicate_created": false,
            "request_id": "req-31393ed8d19e",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-03-tc-014"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 46,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "deployment_id": "dep-cead68cac6",
            "device_id": "dev-9dfdd7200395",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 47,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-9dfdd7200395",
            "elapsed_since_restart_seconds": 68.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 48,
          "sim_elapsed_seconds": 72.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-9dfdd7200395",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 49,
          "sim_elapsed_seconds": 72.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-014-42",
          "details": {
            "device_id": "dev-9dfdd7200395",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 50,
          "sim_elapsed_seconds": 1212.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-015-42",
          "details": {
            "assigned_device_id": "dev-ef0c9ffd4fdd",
            "duplicate_created": false,
            "request_id": "req-dc9a33b5e072",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-04-tc-015"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 51,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-015-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-ef0c9ffd4fdd",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-6a5db322fb",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 52,
          "sim_elapsed_seconds": 47.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "assigned_device_id": "dev-28d8ee18f08c",
            "duplicate_created": false,
            "request_id": "req-b0b7c7c7bc36",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc016"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 53,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "deployment_id": "dep-90167355cf",
            "device_id": "dev-28d8ee18f08c",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 54,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-28d8ee18f08c",
            "elapsed_since_restart_seconds": 73.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 55,
          "sim_elapsed_seconds": 77.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-28d8ee18f08c",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 56,
          "sim_elapsed_seconds": 77.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-016-42",
          "details": {
            "device_id": "dev-28d8ee18f08c",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 57,
          "sim_elapsed_seconds": 1217.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-017-42",
          "details": {
            "assigned_device_id": "dev-d2bb723d918c",
            "duplicate_created": false,
            "request_id": "req-7eec419a2a48",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc017"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 58,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-017-42",
          "details": {
            "device_id": "dev-d2bb723d918c",
            "free_disk_mb": 120
          },
          "event_name": "deployment_aborted_disk_shortage",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 59,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-018-42",
          "details": {
            "assigned_device_id": "dev-f64314192c12",
            "duplicate_created": false,
            "request_id": "req-21ea672f960d",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc018"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 60,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-018-42",
          "details": {
            "deployment_id": "dep-33c6b63fc9",
            "device_id": "dev-f64314192c12",
            "reason": "invalid_package_signature"
          },
          "event_name": "package_rejected_invalid_signature",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 61,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "assigned_device_id": "dev-bfdba894dc61",
            "duplicate_created": false,
            "request_id": "req-cd8401bb73a6",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc019"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 62,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "deployment_id": "dep-4e4495af4b",
            "device_id": "dev-bfdba894dc61",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 63,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-bfdba894dc61",
            "elapsed_since_restart_seconds": 49.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 64,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-bfdba894dc61",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 65,
          "sim_elapsed_seconds": 53.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "device_id": "dev-bfdba894dc61",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:32Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 66,
          "sim_elapsed_seconds": 1193.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-019-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-bfdba894dc61",
            "elapsed_since_restart_seconds": 20.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 67,
          "sim_elapsed_seconds": 73.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "assigned_device_id": "dev-c274cdffcd46",
            "duplicate_created": false,
            "request_id": "req-f8576309b623",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc020"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 68,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "deployment_id": "dep-996667b8e6",
            "device_id": "dev-c274cdffcd46",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 69,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-c274cdffcd46",
            "elapsed_since_restart_seconds": 12.0,
            "proxy_auth_status": 504,
            "reasons": []
          },
          "event_name": "heartbeat_rejected_or_gap",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 70,
          "sim_elapsed_seconds": 16.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-c274cdffcd46",
            "elapsed_since_restart_seconds": 52.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 71,
          "sim_elapsed_seconds": 56.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-c274cdffcd46",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 72,
          "sim_elapsed_seconds": 56.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-020-42",
          "details": {
            "device_id": "dev-c274cdffcd46",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 73,
          "sim_elapsed_seconds": 1196.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-021-42",
          "details": {
            "assigned_device_id": "dev-2adf8f999e06",
            "duplicate_created": false,
            "request_id": "req-042086c1f7f6",
            "response_delivered": false,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc021"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 74,
          "sim_elapsed_seconds": 1.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-021-42",
          "details": {
            "assigned_device_id": "dev-2adf8f999e06",
            "duplicate_created": false,
            "request_id": "req-8793f54fcbbc",
            "response_delivered": true,
            "reused_existing": true,
            "stable_device_key": "stable-env-01-tc021"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 75,
          "sim_elapsed_seconds": 6.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-022-42",
          "details": {
            "assigned_device_id": "dev-b4c7d35f0731",
            "duplicate_created": false,
            "request_id": "req-f0ea4aad5022",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc022"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 76,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-022-42",
          "details": {
            "api_reported_status": "succeeded",
            "device_id": "dev-b4c7d35f0731",
            "observed_policy_revision": "rev-1",
            "observed_version": "2.0.0",
            "rollback_id": "rb-b39d2adef4",
            "target_version": "2.0.0",
            "verified_status": "verified"
          },
          "event_name": "rollback_completed",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 77,
          "sim_elapsed_seconds": 52.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "assigned_device_id": "dev-7dc14b110b99",
            "duplicate_created": false,
            "request_id": "req-74a5c31f05fa",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-05-tc023"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 78,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-7dc14b110b99",
            "drift_detected": true,
            "reported_policy_revision": "rev-1"
          },
          "event_name": "policy_drift_detected",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 79,
          "sim_elapsed_seconds": 15.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-023-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-7dc14b110b99",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 80,
          "sim_elapsed_seconds": 30.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "assigned_device_id": "dev-d2f689a2159a",
            "duplicate_created": false,
            "request_id": "req-e947af5400a1",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc024"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 81,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "deployment_id": "dep-5b73a3052c",
            "device_id": "dev-d2f689a2159a",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 82,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-d2f689a2159a",
            "elapsed_since_restart_seconds": 38.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 83,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-d2f689a2159a",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 84,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-024-42",
          "details": {
            "device_id": "dev-d2f689a2159a",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 85,
          "sim_elapsed_seconds": 1182.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-025-42",
          "details": {
            "assigned_device_id": "dev-bcb0b26cd4e9",
            "duplicate_created": false,
            "request_id": "req-2b4cc42b0294",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc025"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 86,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-025-42",
          "details": {
            "deployment_id": "dep-e1a77056f7",
            "device_id": "dev-bcb0b26cd4e9",
            "pending_reboot": true,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 87,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "assigned_device_id": "dev-7b20f9dbb378",
            "duplicate_created": false,
            "request_id": "req-e64763de201a",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc026"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 88,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "deployment_id": "dep-c22e47db54",
            "device_id": "dev-7b20f9dbb378",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 89,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "collector_active": true,
            "computed_health": "healthy",
            "device_id": "dev-7b20f9dbb378",
            "elapsed_since_restart_seconds": 38.0,
            "proxy_auth_status": 200,
            "reasons": []
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 90,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-7b20f9dbb378",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 91,
          "sim_elapsed_seconds": 42.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "device_id": "dev-7b20f9dbb378",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 92,
          "sim_elapsed_seconds": 1182.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-026-42",
          "details": {
            "deployment_id": "dep-c22e47db54",
            "device_id": "dev-7b20f9dbb378"
          },
          "event_name": "deployment_deduplicated",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 93,
          "sim_elapsed_seconds": 44.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "assigned_device_id": "dev-c581fb02dbb6",
            "duplicate_created": false,
            "request_id": "req-db90cfc81034",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-01-tc027"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 94,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "deployment_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "deployment_id": "dep-71e22bc3a7",
            "device_id": "dev-c581fb02dbb6",
            "pending_reboot": false,
            "target_version": "2.1.0-rc2"
          },
          "event_name": "deployment_accepted",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 95,
          "sim_elapsed_seconds": 4.0
        },
        {
          "component": "checkin_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "collector_active": true,
            "computed_health": "recovery_required",
            "device_id": "dev-c581fb02dbb6",
            "elapsed_since_restart_seconds": 42.0,
            "proxy_auth_status": 200,
            "reasons": [
              "version_mismatch_expected_2.1.0-rc2_got_1.9.9-wrong"
            ]
          },
          "event_name": "heartbeat_received",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 96,
          "sim_elapsed_seconds": 46.0
        },
        {
          "component": "policy_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "desired_policy_revision": "rev-2",
            "device_id": "dev-c581fb02dbb6",
            "drift_detected": false,
            "reported_policy_revision": "rev-2"
          },
          "event_name": "policy_synced",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 97,
          "sim_elapsed_seconds": 46.0
        },
        {
          "component": "inventory_service",
          "correlation_id": "corr-tc-027-42",
          "details": {
            "device_id": "dev-c581fb02dbb6",
            "inventory_revision": "inv-2.1.0-rc2",
            "lag_seconds": 1140.0,
            "within_900s_objective": false
          },
          "event_name": "inventory_snapshot_recorded",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 98,
          "sim_elapsed_seconds": 1186.0
        },
        {
          "component": "registration_service",
          "correlation_id": "corr-tc-028-42",
          "details": {
            "assigned_device_id": "dev-3e957cb0b594",
            "duplicate_created": false,
            "request_id": "req-dde819d3e24d",
            "response_delivered": true,
            "reused_existing": false,
            "stable_device_key": "stable-env-02-tc028"
          },
          "event_name": "endpoint_registration_attempt",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 99,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "rollback_service",
          "correlation_id": "corr-tc-028-42",
          "details": {
            "api_reported_status": "interrupted_recovery_required",
            "device_id": "dev-3e957cb0b594",
            "observed_policy_revision": "rev-2",
            "observed_version": "2.1.0-rc2",
            "rollback_id": "rb-e4e09ab814",
            "target_version": "2.0.0",
            "verified_status": "recovery_required"
          },
          "event_name": "rollback_unverified_or_failed",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 100,
          "sim_elapsed_seconds": 51.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-029-42",
          "details": {
            "case_id": "TC-029",
            "classification": "verified_pass",
            "status": "passed"
          },
          "event_name": "boundary_120s_checked",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 101,
          "sim_elapsed_seconds": 120.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-030-42",
          "details": {
            "case_id": "TC-030",
            "classification": "product_timeout",
            "status": "failed"
          },
          "event_name": "boundary_121s_checked",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 102,
          "sim_elapsed_seconds": 121.0
        },
        {
          "component": "rule_engine_unit",
          "correlation_id": "corr-tc-031-42",
          "details": {
            "case_id": "TC-031",
            "classification": "evidence_gap",
            "status": "blocked"
          },
          "event_name": "stopped_collector_checked",
          "recorded_at_utc": "2026-12-24T21:46:33Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 103,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "ui_automation",
          "correlation_id": "corr-tc-032-42",
          "details": {
            "case_id": "TC-032",
            "classification": "ui_verified",
            "evidence_artifact": "ui_tc032_evidence.json",
            "status": "passed"
          },
          "event_name": "console_freshness_checked",
          "recorded_at_utc": "2026-12-24T21:46:35Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 104,
          "sim_elapsed_seconds": 0.0
        },
        {
          "component": "compatibility_fixture",
          "correlation_id": "corr-tc-033-42",
          "details": {
            "case_id": "TC-033",
            "expected_status": "failed",
            "fixture_id": "COMPAT-186S",
            "status": "failed"
          },
          "event_name": "compat_fixture_replayed",
          "recorded_at_utc": "2026-12-24T21:46:35Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 105,
          "sim_elapsed_seconds": 186.0
        },
        {
          "component": "compatibility_fixture",
          "correlation_id": "corr-tc-034-42",
          "details": {
            "case_id": "TC-034",
            "expected_status": "passed",
            "fixture_id": "COMPAT-52S",
            "status": "passed"
          },
          "event_name": "compat_fixture_replayed",
          "recorded_at_utc": "2026-12-24T21:46:35Z",
          "run_id": "run-rc2-s42-4fb0c4b6",
          "seq": 106,
          "sim_elapsed_seconds": 52.0
        }
      ],
      "total_event_count": 106,
      "tc032_evidence": {
        "case_id": "TC-032",
        "run_id": "run-rc2-s42-4fb0c4b6",
        "build": "2.1.0-rc2",
        "executed_at_utc": "2026-12-24T21:46:33Z",
        "browser_available": true,
        "browser_version": "149.0.7827.55",
        "suppressed_indicator_mutation": false,
        "fresh_probe": {
          "stale_banner_visible": false,
          "stale_banner_text": "",
          "hero_badge_text": "GO",
          "hero_date_text": "Reviewed 2026-12-24 12:00:00 UTC",
          "passed": true
        },
        "stale_probe": {
          "stale_banner_visible": true,
          "stale_banner_text": "Evidence freshness alert: assessment status is \"stale\". Review timestamp: 2026-12-27T12:00:00Z.",
          "hero_badge_text": "HOLD",
          "hero_date_text": "Reviewed 2026-12-27 12:00:00 UTC",
          "passed": true
        },
        "passed": true
      }
    }
  },
  "matched_comparison": [
    {
      "key": "remote_access",
      "label": "Remote access (Windows 11 proxy)",
      "case_id": "TC-003",
      "rc1_status": "failed",
      "rc1_text": "No signal by 120 s (proxy auth rejected)",
      "rc2_status": "passed",
      "rc2_text": "Restored at 53 s",
      "rc1_first_checkin_seconds": null,
      "rc2_first_checkin_seconds": 53.0,
      "rc1_inventory_lag_seconds": null,
      "rc2_inventory_lag_seconds": 1140.0
    },
    {
      "key": "device_identity",
      "label": "Device identity after lost response",
      "case_id": "TC-021",
      "rc1_status": "failed",
      "rc1_text": "Duplicate ID created",
      "rc2_status": "passed",
      "rc2_text": "Unique ID preserved",
      "rc1_first_checkin_seconds": null,
      "rc2_first_checkin_seconds": null,
      "rc1_inventory_lag_seconds": null,
      "rc2_inventory_lag_seconds": null
    },
    {
      "key": "rollback",
      "label": "Return to prior version (rollback)",
      "case_id": "TC-005",
      "rc1_status": "failed",
      "rc1_text": "Failed (false success)",
      "rc2_status": "passed",
      "rc2_text": "Verified 2.0.0",
      "rc1_first_checkin_seconds": 45.0,
      "rc2_first_checkin_seconds": 43.0,
      "rc1_inventory_lag_seconds": null,
      "rc2_inventory_lag_seconds": null
    },
    {
      "key": "inventory",
      "label": "Inventory freshness (15 min objective)",
      "case_id": "TC-024",
      "rc1_status": "failed",
      "rc1_text": "Delayed (19 min)",
      "rc2_status": "failed",
      "rc2_text": "Delayed (19 min)",
      "rc1_first_checkin_seconds": null,
      "rc2_first_checkin_seconds": null,
      "rc1_inventory_lag_seconds": 1140.0,
      "rc2_inventory_lag_seconds": 1140.0
    }
  ],
  "compat_fixtures": [
    {
      "id": "COMPAT-186S",
      "case_id": "TC-033",
      "label": "Legacy compatibility fixture \u2014 late check-in at 186 s",
      "installer_exit_code": 0,
      "version_matches": true,
      "identity_matches": true,
      "first_checkin_seconds": 186,
      "deadline_seconds": 120,
      "expected_status": "failed",
      "reason": "Exceeds the 120-second inclusive check-in threshold (186 s > 120 s). Distinct from BUG-001 (no signal by 120 s).",
      "evidence_mode": "fixture_replay",
      "simulated_inputs": [
        "device",
        "clock"
      ]
    },
    {
      "id": "COMPAT-52S",
      "case_id": "TC-034",
      "label": "Legacy compatibility fixture \u2014 timely retest check-in at 52 s",
      "installer_exit_code": 0,
      "version_matches": true,
      "identity_matches": true,
      "first_checkin_seconds": 52,
      "deadline_seconds": 120,
      "expected_status": "passed",
      "reason": "Meets the 120-second inclusive check-in threshold (52 s <= 120 s) with installer exit 0, valid version, and preserved identity.",
      "evidence_mode": "fixture_replay",
      "simulated_inputs": [
        "device",
        "clock"
      ]
    }
  ],
  "traceability": {
    "chain": [
      {
        "step": "requirement",
        "id": "REQ-003",
        "label": "Restore first valid check-in within 120 seconds behind proxy",
        "detail": "Restore the first authenticated server-received check-in within 120 simulated seconds after upgrade restart, including the exact 120-second boundary."
      },
      {
        "step": "risk",
        "id": "RSK-002",
        "label": "Silent proxy disconnect after upgrade",
        "detail": "Installer returns exit code 0 while authenticated proxy configuration is dropped, causing HTTP 407 and loss of management check-in within 120 seconds."
      },
      {
        "step": "test_case",
        "id": "TC-003",
        "label": "Windows 11 authenticated proxy upgrade preserves proxy and checks in within 120 s",
        "detail": "Proxy config retained after restart, no HTTP 407 rejection, server receives valid check-in within 120 simulated seconds"
      },
      {
        "step": "environment",
        "id": "ENV-02",
        "label": "Windows 11 Authenticated Proxy",
        "detail": "Identity, upgrade, rollback, and authenticated proxy persistence"
      },
      {
        "step": "observation",
        "id": "ENV-02:upgrade:2.1.0-rc1",
        "label": "RC1 observation: FAILED",
        "detail": "Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats).",
        "run_id": "run-rc1-s42-77991533"
      },
      {
        "step": "issue",
        "id": "BUG-001",
        "label": "Windows proxy settings lost during upgrade",
        "detail": "Installer exit 0; proxy HTTP 407; no signal by 120 s (server received 0 valid heartbeats)."
      },
      {
        "step": "rca",
        "id": "RCA-001",
        "label": "Authenticated proxy settings dropped during Windows agent upgrade",
        "detail": "Simulated 2.1.0-rc1 Windows upgrade path omits preserving authenticated proxy credentials across service replacement, triggering HTTP 407 rejections."
      },
      {
        "step": "retest",
        "id": "ENV-02:upgrade:2.1.0-rc2",
        "label": "RC2 retest: PASSED",
        "detail": "Installer exit 0; version=2.1.0-rc2; first check-in at 53.0 s; policy drift=False; inventory lag=1140.0 s.",
        "run_id": "run-rc2-s42-4fb0c4b6"
      },
      {
        "step": "recommendation",
        "id": "REC-run-rc2-s42-4fb0c4b6",
        "label": "CONDITIONAL GO \u2014 limited pilot",
        "detail": "Monitor the bounded 1% (100-device) 60-minute pilot with direct state checks and immediate stop rules. Wider rollout requires a separate review."
      }
    ],
    "forward": {
      "REQ-003": "RSK-002",
      "RSK-002": "TC-003",
      "TC-003": "ENV-02",
      "ENV-02": "ENV-02:upgrade:2.1.0-rc1",
      "ENV-02:upgrade:2.1.0-rc1": "BUG-001",
      "BUG-001": "RCA-001",
      "RCA-001": "ENV-02:upgrade:2.1.0-rc2",
      "ENV-02:upgrade:2.1.0-rc2": "REC-run-rc2-s42-4fb0c4b6"
    },
    "reverse": {
      "RSK-002": "REQ-003",
      "TC-003": "RSK-002",
      "ENV-02": "TC-003",
      "ENV-02:upgrade:2.1.0-rc1": "ENV-02",
      "BUG-001": "ENV-02:upgrade:2.1.0-rc1",
      "RCA-001": "BUG-001",
      "ENV-02:upgrade:2.1.0-rc2": "RCA-001",
      "REC-run-rc2-s42-4fb0c4b6": "ENV-02:upgrade:2.1.0-rc2"
    }
  },
  "exceptions": [
    {
      "id": "EXC-BUG004-RC2",
      "issue_id": "BUG-004",
      "severity": "Medium",
      "requirement_id": "REQ-004",
      "priority": "P2",
      "build": "2.1.0-rc2",
      "affected_scope": "Windows 11 direct post-upgrade inventory revision freshness on ENV-01 (TC-024; observed delay up to 1140 simulated seconds / 19 min vs 15 min objective).",
      "scope_match": {
        "environment_ids": [
          "ENV-01"
        ],
        "os_families": [
          "windows"
        ],
        "network_modes": [
          "direct"
        ],
        "case_ids": [
          "TC-024"
        ],
        "requirement_id": "REQ-004",
        "metric": "inventory_lag_seconds"
      },
      "accepted_bound_metric": "inventory_lag_seconds",
      "accepted_bound_seconds": 1200,
      "accepted_bound_label": "20 simulated minutes",
      "business_owner": "ROLE-REL-OWNER (Fictional VP IT Operations)",
      "signed": true,
      "approved_at_utc": "2026-12-24T09:00:00Z",
      "expires_at_utc": "2026-12-25T18:00:00Z",
      "mitigation": "Operations executes direct device-state check before any inventory-dependent targeting during the 1% (100-device) 60-minute pilot.",
      "residual_impact": "Operators may temporarily see prior inventory revision in console views for up to 20 simulated minutes.",
      "stop_condition": "Immediately pause pilot on any verified loss of control, failed rollback, new duplicate device identity, or inventory delay exceeding 20 simulated minutes (1200 s).",
      "pilot_controls_ready": true,
      "pilot_plan": {
        "fleet_fraction": "1% of fictional fleet (100 simulated-context devices)",
        "fleet_fraction_pct": 1.0,
        "observation_window_minutes": 60,
        "pause_owner": "ROLE-OPS-LEAD",
        "investigation_owner": "ROLE-ENG-LEAD",
        "restore_owner": "ROLE-OPS-LEAD",
        "recovery_confirmation": "Server-verified version 2.0.0, policy revision match, and heartbeat receipt within 120 s.",
        "next_review": "Separate release-owner review after 60-minute pilot window before any expansion.",
        "status": "PROPOSED_NOT_STARTED"
      },
      "fictional_disclosure": "Simulated governance acceptance for local demonstration only. Authorizes no real rollout."
    }
  ],
  "governance": {
    "assumptions": {
      "headcount": 19,
      "days": 5,
      "net_hours_per_person_day": 6,
      "baseline_capacity_hours": 570,
      "planned_effort_hours": 452,
      "baseline_headroom_hours": 118,
      "timezone_overlap": "CET / UTC+1 core overlap 09:00\u201315:00; standups & ceremonies already excluded from the 6 net productive hours/day."
    },
    "work_items": [
      {
        "item": "Planning and review",
        "hours": 24,
        "squad": "Leadership",
        "primary_skill": "lead"
      },
      {
        "item": "Environment preparation",
        "hours": 40,
        "squad": "Both",
        "primary_skill": "testops"
      },
      {
        "item": "Smoke checks",
        "hours": 20,
        "squad": "Both",
        "primary_skill": "functional"
      },
      {
        "item": "Functional regression",
        "hours": 120,
        "squad": "Both",
        "primary_skill": "functional"
      },
      {
        "item": "Upgrade and rollback",
        "hours": 96,
        "squad": "Squad A",
        "primary_skill": "technical"
      },
      {
        "item": "Integration",
        "hours": 48,
        "squad": "Squad B",
        "primary_skill": "technical"
      },
      {
        "item": "Exploratory sessions",
        "hours": 32,
        "squad": "Both",
        "primary_skill": "functional"
      },
      {
        "item": "Fix verification",
        "hours": 40,
        "squad": "Both",
        "primary_skill": "technical"
      },
      {
        "item": "Reporting and coordination",
        "hours": 32,
        "squad": "Leadership",
        "primary_skill": "lead"
      }
    ],
    "scripted_events": [
      {
        "day": 1,
        "date_label": "Day 1 (Mon)",
        "event": "Two server profiles (ENV-03, ENV-04) unavailable",
        "original_plan": "Begin server baseline & restricted transport prep alongside core 3x2x2 matrix.",
        "affected_tasks": "Environment preparation, Extra server recovery tests (TC-014, TC-015)",
        "alternatives": "A) Wait for server hosts; B) Run independent core 6-profile baseline & reserve replacement slots on Day 2.",
        "decision": "Option B \u2014 Sequence independent core workstation checks immediately and book replacement server slots for Day 2 afternoon.",
        "owner": "TestOps Lead / QA Lead",
        "revised_forecast": "Core 3x2x2 stays on schedule; server extras shift +1 day (no impact to core gate).",
        "remaining_risk": "Server-specific restricted proxy issue discovered later than workstation proxy."
      },
      {
        "day": 2,
        "date_label": "Day 2 (Tue)",
        "event": "RC1 arrives 4 hours late and one technical tester (STF-08) is absent for the day",
        "original_plan": "Start full RC1 upgrade/rollback & proxy integration at 09:00 with 4 technical testers (24 tech h/day).",
        "affected_tasks": "Upgrade/rollback (critical path), Integration, dependent smoke checks",
        "alternatives": "A) Compress checks or skip rollback matrix; B) Drop non-critical exploratory work on Day 2, shift STF-07/STF-16/STF-17 strictly to P0 proxy/rollback path.",
        "decision": "Option B \u2014 Recalculate net capacity to 564 h (-6 h absence) and dependent RC1 window -4 h elapsed; protect P0 matrix, defer 8 h exploratory to Day 4.",
        "owner": "QA Lead",
        "revised_forecast": "Total capacity 564 h (still +112 h aggregate), BUT technical-tester pool drops to 18 h on Day 2 creating a localized bottleneck.",
        "remaining_risk": "Less buffer for unexpected blocker triage before Day 3."
      },
      {
        "day": 3,
        "date_label": "Day 3 (Wed)",
        "event": "Proxy regression (BUG-001) confirmed on ENV-02 (+ BUG-002 & BUG-003 confirmed)",
        "original_plan": "Complete RC1 regression and prepare Day 4 sign-off review.",
        "affected_tasks": "RC1 Windows proxy upgrades, rollback suite, registration retry",
        "alternatives": "A) Halt all testing until RC2; B) Escalate NO-GO immediately, isolate affected scope, keep unaffected Linux/macOS & policy checks moving to surface hidden defects.",
        "decision": "Option B \u2014 Issue immediate RC1 NO-GO escalation; freeze upgrade recommendation; continue unaffected checks while Engineering fixes BUG-001/002/003.",
        "owner": "QA Lead / Engineering Lead",
        "revised_forecast": "RC1 fails Day 3 exit gate; release shifts contingent on RC2 delivery.",
        "remaining_risk": "Delay in RC2 delivery compresses retest window on Day 5."
      },
      {
        "day": 4,
        "date_label": "Day 4 (Thu)",
        "event": "Product requests keeping the original Day 5 general rollout deadline",
        "original_plan": "Evaluate RC2 before authorizing any rollout.",
        "affected_tasks": "Release decision, pilot safeguards, executive checkpoint",
        "alternatives": "A) Ship RC1 with known proxy loss (REJECTED \u2014 violates non-waivable P0); B) Delay general rollout pending RC2 full regression; C) Narrowed 1% (100-device) pilot only after RC2 passes P0 checks + owner accepts residual Medium risk.",
        "decision": "Option C (conditional on RC2) \u2014 Refuse Day 5 general rollout; prepare bounded 1% 60-min pilot proposal with explicit stop rules, keeping HOLD until RC2 verifies fixes.",
        "owner": "Release Owner (VP IT Ops) + QA Lead",
        "revised_forecast": "General rollout deferred past Day 5; earliest defensible pilot review is Day 5 afternoon if RC2 passes.",
        "remaining_risk": "Stakeholder expectation gap if RC2 introduces new regression or misses inventory bound."
      },
      {
        "day": 5,
        "date_label": "Day 5 (Fri)",
        "event": "RC2 arrives with fixes for BUG-001/002/003; BUG-004 (19 min inventory lag) remains",
        "original_plan": "Final regression + executive decision.",
        "affected_tasks": "Targeted retests (TC-003, TC-004, TC-005, TC-021, TC-022), core 3x2x2 regression, risk review",
        "alternatives": "A) Force Day 5 general GO; B) HOLD if unaccepted Medium risk or incomplete regression; C) CONDITIONAL GO limited 1% (100-device) pilot with signed EXC-BUG004-RC2.",
        "decision": "Prioritize P0 retests & full core 3x2x2 regression. Present HOLD before risk review; present CONDITIONAL GO (limited pilot only) ONLY after signed owner acceptance of BUG-004. Full general rollout remains deferred past Day 5.",
        "owner": "QA Lead (rec) / Release Owner (authorization)",
        "revised_forecast": "Simulated lab execution completes inside Day 5; staffed manual cycle for full extended matrix requires follow-on window post-pilot. Lab runtime != manual team duration.",
        "remaining_risk": "BUG-004 inventory delay up to 20 min bound; real VM validation still planned (Phase 8)."
      }
    ],
    "verification": {
      "workbook": "capacity_plan.xlsx",
      "headcount": 19,
      "baseline_capacity_hours": 570,
      "planned_effort_hours": 452,
      "unallocated_headroom_hours": 118,
      "one_day_tech_absence_capacity_hours": 564,
      "two_day_tech_absence_capacity_hours": 558,
      "active_schedule_row_count": 78,
      "booking_row_count": 27,
      "deferred_recovery_row_count": 12,
      "sheets": [
        "Assumptions",
        "Role_Availability",
        "Work_Estimates",
        "Active_Schedule",
        "Env_Bookings",
        "Deferred_Recovery",
        "Daily_Assignments",
        "Scope_Reconciliation",
        "Scenario_Comparison",
        "Baseline_Audit_Fixtures",
        "Decision_Log",
        "Task_Catalog",
        "Env_Inventory"
      ],
      "macros_present": false,
      "external_links_present": false,
      "independent_audit_valid_schedule": true,
      "independent_audit_issues": [],
      "engine": "Microsoft Excel 16.0 COM",
      "scenario_1_0_0": {
        "feasible": 382,
        "total_cap": 564,
        "dep_tasks_delayed": 0,
        "tech_avail": 114,
        "tc05_eff_end": 15,
        "status": "HOLD (Staffing Shortfall)",
        "tc05_eff_start": 9
      },
      "default_1day_abs": {
        "tc05_eff_start_delay4": 13,
        "broken_links": 0,
        "planned": 452,
        "staffing_status": "HOLD (Staffing Shortfall)",
        "baseline_cap": 570,
        "tech_unused_pool": 0,
        "env_conflicts": 0,
        "indep_tasks_delayed": 0,
        "headroom": 118,
        "revised_cap": 564,
        "active_schedule_issues": 0,
        "tech_balance": -70,
        "uncovered_total": 0,
        "recovery_issues": 0,
        "tech_avail": 114,
        "s2_bug_004_a": "PERSON_CONFLICT",
        "tc07_feas_1abs": "FEASIBLE",
        "tech_req": 184,
        "feasible_total": 382,
        "tc17_feas": "FEASIBLE",
        "earliest_full_date": "Day 8 (Week 2, scheduled)",
        "revised_margin": 112,
        "dep_tasks_delayed": 5,
        "deferred_total": 70,
        "s2_bug_004_b": "PERSON_CONFLICT",
        "tc05_eff_end_delay4": 19,
        "person_conflicts": 0,
        "reconc_variance": 0
      },
      "native_recalculation_performed": true,
      "scenario_0_0_4": {
        "tech_gap": -64,
        "recovery": "Day 8 (Week 2, scheduled)",
        "total_cap": 570,
        "tech_unused": 6,
        "feasible": 382,
        "uncovered": 0,
        "tech_avail": 120,
        "status": "HOLD (Staffing Shortfall)",
        "deferred": 70
      },
      "scenario_1_0_12": {
        "uncovered": 38,
        "tc05_end": 27,
        "tc05_start": 21,
        "tc05_feas": "OUTSIDE_WORKDAY",
        "recovery": "UNCONFIRMED (Exceeds Day 8 cap: 108 h vs 72 h max)",
        "issues": 9
      },
      "conflict_injection_probe": {
        "injected_issues": 2,
        "restored_issues": 0
      },
      "scenario_rc2_unavailable": {
        "uncovered": 82,
        "recovery": "UNCONFIRMED (Exceeds Day 8 cap: 130 h vs 72 h max)",
        "issues": 15,
        "tc17_feas": "BUILD_PREREQ_MISSING"
      },
      "scenario_1_1_4": {
        "tc07_feas": "INFEASIBLE_ABSENT",
        "recovery": "UNCONFIRMED (Exceeds Day 8 cap: 76 h vs 72 h max)",
        "total_cap": 558,
        "tech_gap": -76,
        "feasible": 376,
        "uncovered": 6,
        "tech_avail": 108,
        "status": "HOLD (Staffing Shortfall)",
        "deferred": 70
      },
      "passed": true
    },
    "staffing_snapshot": {
      "schema_version": "5.0",
      "source_workbook": "capacity_plan.xlsx",
      "source_workbook_sha256": "abedabf06efa5b89ff0895ebe750966e78b0c1d2e013baac3e1916cdfa385aa3",
      "assignment_fingerprint": "0e8a860ab88d96a62ce489242cf0233ea39a316c1e3f761018f00aac5bede378",
      "scenario_inputs": {
        "stf08_day2_absent": 1,
        "stf17_day2_absent": 0,
        "rc1_delay_hours": 4.0,
        "rc2_available": true,
        "rc2_delivery_day": 5,
        "rc2_delivery_start": 9.0,
        "workday_start_h": 9.0,
        "workday_end_h": 19.0
      },
      "total_absent_person_days": 1,
      "headcount": 19,
      "baseline_capacity_hours": 570,
      "planned_effort_hours": 452,
      "baseline_headroom_hours": 118,
      "one_day_absence_capacity_hours": 564,
      "revised_capacity_hours": 564,
      "aggregate_margin_hours": 112,
      "technical_available_hours": 114,
      "technical_required_hours": 184,
      "technical_shortfall_hours": 70,
      "feasible_days_1_5_hours": 382,
      "deferred_days_6_8_hours": 70,
      "uncovered_days_1_5_hours": 0,
      "uncovered_active_hours": 0,
      "invalid_recovery_hours": 0,
      "outstanding_recovery_hours": 70,
      "recovery_capacity_hours": 72,
      "recovery_confirmed": true,
      "reconciliation_variance_hours": 0,
      "active_conflicts": 0,
      "recovery_conflicts": 0,
      "booking_conflicts": 0,
      "invalid_active_task_ids": [],
      "invalid_recovery_task_ids": [],
      "staffing_status": "HOLD (Staffing Shortfall)",
      "staffing_headline": "Operational staffing forecast: HOLD (Staffing Shortfall) (-70 h technical balance)",
      "earliest_full_scope_date": "Day 8 (Week 2, scheduled)",
      "recovery_basis": "4 named qualified technical testers \u00d7 6 h/day across Days 6\u20138 (max 72 h; assumes zero Week 2 absences).",
      "by_skill": {
        "lead": {
          "available": 90,
          "required": 56,
          "balance": 34,
          "feasible": 56,
          "deferred": 0,
          "uncovered": 0
        },
        "functional": {
          "available": 240,
          "required": 172,
          "balance": 68,
          "feasible": 172,
          "deferred": 0,
          "uncovered": 0
        },
        "technical": {
          "available": 114,
          "required": 184,
          "balance": -70,
          "feasible": 114,
          "deferred": 70,
          "uncovered": 0
        },
        "testops": {
          "available": 60,
          "required": 40,
          "balance": 20,
          "feasible": 40,
          "deferred": 0,
          "uncovered": 0
        },
        "automation": {
          "available": 60,
          "required": 0,
          "balance": 60,
          "feasible": 0,
          "deferred": 0,
          "uncovered": 0
        }
      },
      "separation_note": "Simulated technical lab pilot eligibility does NOT certify full 5-day manual staffing readiness.",
      "calculation_engine": "Microsoft Excel 16.0 COM"
    }
  },
  "risks": [
    {
      "id": "RSK-001",
      "title": "Upgrade corruption or partial migration",
      "requirement_ids": [
        "REQ-001"
      ],
      "change_ids": [
        "CHG-001"
      ],
      "environment_ids": [
        "ENV-01",
        "ENV-02",
        "ENV-03",
        "ENV-04",
        "ENV-05",
        "ENV-06",
        "ENV-07",
        "ENV-08"
      ],
      "impact_summary": "Installer crash, disk shortage, or invalid package leaves agent broken or mismatched.",
      "mitigation": "Atomic staging, pre-flight disk/signature checks, and independent post-restart verification.",
      "owner": "ROLE-ENG-LEAD"
    },
    {
      "id": "RSK-002",
      "title": "Silent proxy disconnect after upgrade",
      "requirement_ids": [
        "REQ-003"
      ],
      "change_ids": [
        "CHG-002"
      ],
      "environment_ids": [
        "ENV-02",
        "ENV-03",
        "ENV-06",
        "ENV-08"
      ],
      "impact_summary": "Installer returns exit code 0 while authenticated proxy configuration is dropped, causing HTTP 407 and loss of management check-in within 120 seconds.",
      "mitigation": "Persist encrypted proxy settings outside replaced binary directory; verify authenticated check-in before reporting healthy.",
      "owner": "ROLE-ENG-LEAD"
    },
    {
      "id": "RSK-003",
      "title": "Duplicate logical device identity on retry",
      "requirement_ids": [
        "REQ-002"
      ],
      "change_ids": [
        "CHG-001"
      ],
      "environment_ids": [
        "ENV-01",
        "ENV-02",
        "ENV-05"
      ],
      "impact_summary": "Dropped HTTP response causes client retry to create a second endpoint ID for the same physical/stable device.",
      "mitigation": "Enforce idempotency key derived from stable hardware/agent fingerprint on registration endpoint.",
      "owner": "ROLE-ENG-LEAD"
    },
    {
      "id": "RSK-004",
      "title": "False-success or incomplete rollback",
      "requirement_ids": [
        "REQ-006"
      ],
      "change_ids": [
        "CHG-005"
      ],
      "environment_ids": [
        "ENV-01",
        "ENV-02",
        "ENV-03",
        "ENV-04",
        "ENV-05",
        "ENV-06",
        "ENV-07",
        "ENV-08"
      ],
      "impact_summary": "Rollback API reports success before agent binary, policy revision, and connectivity actually revert to 2.0.0.",
      "mitigation": "Compute rollback completion strictly from post-restart server-verified version, policy, and heartbeat.",
      "owner": "ROLE-ENG-LEAD"
    },
    {
      "id": "RSK-005",
      "title": "Stale inventory misleading operators",
      "requirement_ids": [
        "REQ-004"
      ],
      "change_ids": [
        "CHG-003"
      ],
      "environment_ids": [
        "ENV-01",
        "ENV-02",
        "ENV-05",
        "ENV-07"
      ],
      "impact_summary": "Post-upgrade inventory revision lags beyond the 15-minute objective, causing decisions based on outdated asset state.",
      "mitigation": "Bounded pilot exception with direct device verification and hard 20-minute stop threshold.",
      "owner": "ROLE-OPS-LEAD"
    },
    {
      "id": "RSK-006",
      "title": "Unreported policy drift after reconnect",
      "requirement_ids": [
        "REQ-005"
      ],
      "change_ids": [
        "CHG-004"
      ],
      "environment_ids": [
        "ENV-01",
        "ENV-02",
        "ENV-05",
        "ENV-06",
        "ENV-07",
        "ENV-08"
      ],
      "impact_summary": "Endpoint runs outdated policy revision silently without alerting management service.",
      "mitigation": "Compare desired vs reported policy revision on every check-in and emit drift telemetry.",
      "owner": "ROLE-QA-LEAD"
    },
    {
      "id": "RSK-007",
      "title": "Console masking missing or stale evidence",
      "requirement_ids": [
        "REQ-007"
      ],
      "change_ids": [
        "CHG-006"
      ],
      "environment_ids": [
        "ENV-01"
      ],
      "impact_summary": "Decision-maker views stale cached results or conflates missing measurements with passes.",
      "mitigation": "Explicit stale/unavailable states, open-ended no-signal chart rendering, and immutable run manifests.",
      "owner": "ROLE-QA-LEAD"
    },
    {
      "id": "RSK-008",
      "title": "Incomplete test matrix or evidence gap",
      "requirement_ids": [
        "REQ-001",
        "REQ-003",
        "REQ-006"
      ],
      "change_ids": [
        "CHG-001",
        "CHG-002",
        "CHG-005"
      ],
      "environment_ids": [
        "ENV-01",
        "ENV-02",
        "ENV-05",
        "ENV-06",
        "ENV-07",
        "ENV-08"
      ],
      "impact_summary": "Missing or duplicate matrix observation keys hide untested OS/network/operation combinations.",
      "mitigation": "Strict 12-key uniqueness validator and explicit separation of collector evidence gaps from product failures.",
      "owner": "ROLE-QA-LEAD"
    }
  ]
};
