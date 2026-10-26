"""Read-only DE_LU/ES GGC export audit. UTC-label matching is not interval assignment.

Requires openpyxl and the pinned audit_year_exports.py reader named below.
No factors release, imputation, model inputs or solver calls.
"""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import openpyxl


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reader", required=True, type=Path)
    parser.add_argument("--source-dir", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    assert not args.report.exists(), "Refuse to overwrite an existing report"
    assert sha(args.reader) == "2e90bd49e660c9ca3bbe65c196160d62f229f92bb5c1670cbe0f1ac85b4b931a"
    spec = importlib.util.spec_from_file_location("pinned_ggc_reader", args.reader)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    paths = sorted(args.source_dir.glob("*.xlsx"))
    assert len(paths) == 2, "Expected exactly the supplied DE_LU and ES emissions workbooks"
    target = {datetime(2023, 12, 31, 23) + timedelta(hours=i) for i in range(8784)}
    reports = []
    for path in paths:
        report, _ = reader.inspect(path, target)
        assert report["metadata"]["dataset"] == "GHG_Emission_Intensity"
        assert report["metadata"]["bidding_zone"] in ("DE_LU", "ES")
        book = openpyxl.load_workbook(path, read_only=True, data_only=False, keep_links=False)
        matrix = book["Data"].iter_rows(values_only=True)
        header = next(matrix)
        selected = []
        before = after = 0
        for number, raw in enumerate(matrix, 2):
            row = dict(zip(header, raw))
            if row["electricity_flow"] != "Consumption" or row["emission_type"] != "Operational":
                continue
            stamp = row["timestamp_utc"]
            if stamp < min(target):
                before += 1
            elif stamp > max(target):
                after += 1
            elif stamp in target:
                selected.append((stamp, row["total_ghg_emission_intensity"], number))
        book.close()
        selected_stamps = [s for s, _, _ in selected]
        valid = [value for _, value, _ in selected if reader.finite(value)]
        report["model_label_subset_diagnostic"] = {
            "purpose": "Diagnostic selection by existing model UTC labels; no interval-start assertion or model release",
            "target_label_count": len(target), "observed_matching_rows": len(selected),
            "unique_matching_labels": len(set(selected_stamps)), "missing_target_labels": len(target-set(selected_stamps)),
            "first_matching_label_utc": reader.utc_text(min(selected_stamps)),
            "last_matching_label_utc": reader.utc_text(max(selected_stamps)),
            "observed_source_data_rows_first_last": [selected[0][2], selected[-1][2]],
            "raw_consumption_operational_labels_before_target": before,
            "raw_consumption_operational_labels_after_target": after,
            "finite_total_values": len(valid), "missing_total_values": sum(v is None for _, v, _ in selected),
            "invalid_total_values": sum(v is not None and not reader.finite(v) for _, v, _ in selected),
            "negative_total_values": sum(v < 0 for v in valid), "zero_total_values": sum(v == 0 for v in valid),
            "minimum_observed_total": min(valid) if valid else None,
            "maximum_observed_total": max(valid) if valid else None,
            "source_unit": "gCO2eqPerkWh", "quality_status": "NotReported", "scientific_release": False,
        }
        assert sha(path) == report["sha256"]
        reports.append(report)
    assert {r["metadata"]["bidding_zone"] for r in reports} == {"DE_LU", "ES"}
    output = {
        "checked_utc": datetime.now(timezone.utc).isoformat(), "source_refs": ["Q021"],
        "audit_scope": "Two GGC emissions exports with original border hours; data audit only",
        "auditor_sha256": sha(Path(__file__)), "base_reader_sha256": sha(args.reader),
        "reader": f"openpyxl {openpyxl.__version__} read_only", "files": reports,
        "normalization_performed": False, "model_input_replaced": False,
        "scientific_release": False, "solver_run": False,
        "remaining_scientific_checks": ["Explicit interval-start/end meaning", "Per-hour quality evidence absent", "Current method/version and specification questions from step 1", "ES mainland/island boundary and DE_LU spatial scope"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as handle:
        json.dump(output, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")
    print(json.dumps({"files": [{"filename": r["filename"], "sha256": r["sha256"], "rows": r["data_rows"], "groups": len(r["groups"]), "missing_numeric_cells_by_field": r["missing_numeric_cells_by_field"], "subset": r["model_label_subset_diagnostic"]} for r in reports], "scientific_release": False}, indent=2))


if __name__ == "__main__":
    main()
