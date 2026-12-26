"""Documented local scenario refresh pipeline (S3A.1-BUG-005).

Accepts a selected recalculated Excel workbook, independently audits every row,
optionally validates an explicitly supplied staffing snapshot (rejecting stale,
incomplete, extra-key, or mismatched snapshots including staffing_headline),
stages all target files into temp directories, creates full backups of every
existing file, replaces all 7 targets transactionally, and rolls back EVERY
replaced file byte-for-byte on ANY interrupted write or error.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

from governance.workbook_audit import audit_workbook, validate_snapshot_against_workbook
from lab.bundle import _validate_bundle_consistency, render_static_summary_html


PROJECT_ROOT = Path(__file__).resolve().parent.parent
# Captured at import so transactional rollback always restores cleanly even if
# tests patch lab.refresh_staffing.os.replace to simulate write failures.
_REAL_OS_REPLACE = os.replace


def refresh_staffing_from_workbook(
    workbook_path: Path,
    *,
    root: Path = PROJECT_ROOT,
    targets: tuple[str, ...] = ("showcase", "showcase_expired"),
    snapshot_override_path: Path | None = None,
    update_governance_snapshot: bool = True,
    allow_schedule_issues: bool = True,
) -> dict[str, Any]:
    """Refresh presentation bundles transactionally from a selected XLSX workbook."""
    xlsx = Path(workbook_path).resolve()
    if not xlsx.exists():
        raise FileNotFoundError(f"Workbook not found: {xlsx}")

    audit = audit_workbook(xlsx)
    if not audit.get("valid_structure"):
        raise ValueError(f"Workbook structure invalid: {audit.get('issues')}")
    if audit.get("macros_present") or audit.get("external_links_present"):
        raise ValueError("Workbook contains forbidden macros or external links.")

    # Never publish from a workbook whose summary cells, formulas, catalog, or environment inventory are tampered!
    hard_integrity_codes = {
        "SUMMARY_FORMULA_TAMPERED",
        "SUMMARY_VALUE_MISMATCH",
        "CATALOG_TAMPERED",
        "ENV_INVENTORY_TAMPERED",
    }
    integrity_errors = [iss for iss in audit.get("issues", []) if iss.get("code") in hard_integrity_codes]
    if integrity_errors:
        raise ValueError(f"Workbook integrity error prevents refresh: {integrity_errors}")

    snapshot = audit["snapshot"]
    if not allow_schedule_issues and not audit["valid_schedule"]:
        raise ValueError(f"Workbook contains schedule issues: {audit['issues']}")

    if snapshot_override_path is not None:
        sp = Path(snapshot_override_path).resolve()
        if not sp.exists():
            raise FileNotFoundError(f"Snapshot override not found: {sp}")
        supplied = json.loads(sp.read_text(encoding="utf-8"))
        mismatches = validate_snapshot_against_workbook(supplied, xlsx)
        if mismatches:
            raise ValueError(f"Stale or mismatched snapshot rejected: {mismatches}")
        snapshot = supplied

    # Attach calculation engine label from workbook verification if present
    wv_p = root / "governance" / "workbook_verification.json"
    if wv_p.exists():
        try:
            wv = json.loads(wv_p.read_text(encoding="utf-8"))
            if isinstance(wv.get("engine"), str):
                snapshot.setdefault("calculation_engine", wv["engine"])
        except Exception:
            pass
    snapshot.setdefault("calculation_engine", "Independent workbook audit")

    # Build full replacement plan (target_path, new_text) BEFORE touching any file
    replacements: list[tuple[Path, str]] = []
    if update_governance_snapshot:
        replacements.append((root / "governance" / "staffing_snapshot.json", json.dumps(snapshot, indent=2)))

    for tname in targets:
        sdir = root / tname
        bjson_p = sdir / "data" / "showcase_bundle.json"
        if not bjson_p.exists():
            raise FileNotFoundError(f"Existing presentation bundle missing: {bjson_p}")
        bundle = json.loads(bjson_p.read_text(encoding="utf-8"))
        bundle.setdefault("governance", {})
        bundle["governance"]["staffing_snapshot"] = snapshot
        _validate_bundle_consistency(bundle)
        json_text = json.dumps(bundle, indent=2)
        js_text = f"window.__SHOWCASE_DATA__ = {json_text};\n"
        static_html = render_static_summary_html(bundle)
        replacements.append((sdir / "data" / "showcase_bundle.json", json_text))
        replacements.append((sdir / "data" / "showcase_bundle.js", js_text))
        replacements.append((sdir / "static_summary.html", static_html))

    # Stage all replacement files AND backups in same-directory temp folders
    temp_dirs: list[Path] = []
    staged_ops: list[tuple[Path, Path, Path | None]] = []  # (staged_new, target, backup_old)
    replaced_ops: list[tuple[Path, Path | None]] = []
    try:
        for idx, (target, new_text) in enumerate(replacements):
            td = Path(tempfile.mkdtemp(prefix=f".refresh_stage_{idx}_", dir=str(target.parent)))
            temp_dirs.append(td)
            staged_new = td / target.name
            staged_new.write_text(new_text, encoding="utf-8")
            backup_old: Path | None = None
            if target.exists():
                backup_old = td / f"{target.name}.bak"
                shutil.copy2(target, backup_old)
            staged_ops.append((staged_new, target, backup_old))

        # Transaction: replace each file; on ANY exception restore all previously replaced files!
        for staged_new, target, backup_old in staged_ops:
            os.replace(staged_new, target)
            replaced_ops.append((target, backup_old))
    except Exception:
        for target, backup_old in reversed(replaced_ops):
            if backup_old is not None and backup_old.exists():
                _REAL_OS_REPLACE(backup_old, target)
        raise
    finally:
        for td in temp_dirs:
            shutil.rmtree(td, ignore_errors=True)

    return {
        "workbook": str(xlsx),
        "workbook_sha256": snapshot["source_workbook_sha256"],
        "assignment_fingerprint": snapshot["assignment_fingerprint"],
        "targets_updated": list(targets),
        "files_replaced": len(replacements),
        "staffing_status": snapshot["staffing_status"],
        "feasible_days_1_5_hours": snapshot["feasible_days_1_5_hours"],
        "deferred_days_6_8_hours": snapshot["deferred_days_6_8_hours"],
        "uncovered_days_1_5_hours": snapshot["uncovered_days_1_5_hours"],
        "earliest_full_scope_date": snapshot["earliest_full_scope_date"],
        "recovery_confirmed": snapshot["recovery_confirmed"],
        "schedule_issue_count": len(audit["issues"]),
    }
