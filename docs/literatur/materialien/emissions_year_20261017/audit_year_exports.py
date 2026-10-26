"""Read-only audit of supplied GGC XLSX files. No normalization or release.

Usage: python audit_year_exports.py --source-dir PATH --report NEW_JSON_PATH
UTC labels are compared with the agreed model calendar without asserting that
the provider labels interval starts. The workbook's date epoch is respected.
"""
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import hashlib
import json
import math
import openpyxl


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pairs(sheet):
    matrix = list(sheet.iter_rows(values_only=True))
    assert matrix[0][:2] == ("property", "value")
    result = {}
    for row in matrix[1:]:
        assert row[0] not in result
        result[row[0]] = row[1]
    return result


def utc_text(stamp):
    return stamp.isoformat(timespec="seconds") + "Z"


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def inspect(path, target):
    before = sha(path)
    book = openpyxl.load_workbook(path, read_only=True, data_only=False, keep_links=False)
    metadata = pairs(book["Metadata"])
    assert metadata["timestamp_timezone"] == "UTC"
    dictionary = {}
    for row in list(book["Dictionary"].iter_rows(values_only=True))[1:]:
        assert row[0] not in dictionary
        dictionary[row[0]] = list(row[1:])
    assert dictionary["timestamp_utc"][1] == "UTC"
    matrix = book["Data"].iter_rows(values_only=True)
    header = next(matrix)
    assert len(set(header)) == len(header)
    emission = metadata["dataset"] == "GHG_Emission_Intensity"
    assert emission or metadata["dataset"] == "Electricity_Mix"
    total = "total_ghg_emission_intensity" if emission else "total_electricity"
    unit = "gCO2eqPerkWh" if emission else "MW"
    assert metadata["unit"] == unit and dictionary[total][1] == unit
    numeric_fields = list(header[4:25] if emission else header[3:24])
    assert len(numeric_fields) == 21 and numeric_fields[-1] == total
    groups = defaultdict(list)
    finite_totals = defaultdict(list)
    missing_totals = Counter()
    invalid_totals = Counter()
    complete_sources_missing_total = Counter()
    missing = Counter()
    invalid = Counter()
    negative = Counter()
    samples = []
    groups_rows = defaultdict(list)
    sum_deltas = []
    schema_violations = Counter()
    count = 0
    row_keys = []
    reduced_keys = set()
    for row_number, raw in enumerate(matrix, 2):
        count += 1
        row = dict(zip(header, raw))
        stamp = row["timestamp_utc"]
        assert isinstance(stamp, datetime) and stamp.tzinfo is None
        group = (row["bidding_zone_code"], row["electricity_flow"], row.get("emission_type", ""))
        groups[group].append(stamp)
        groups_rows[group].append(row_number)
        row_keys.append((stamp, *group))
        reduced_keys.add((stamp, row["bidding_zone_code"], row["electricity_flow"]))
        for field, expected in (("bidding_zone_code", metadata["bidding_zone"]), ("unit", unit), ("aggregation_level", "Hourly")):
            if row[field] != expected:
                schema_violations[field] += 1
        if row["electricity_flow"] not in ("Production", "Consumption"):
            schema_violations["electricity_flow"] += 1
        if emission and row["emission_type"] not in ("Operational", "Lifecycle"):
            schema_violations["emission_type"] += 1
        for field in numeric_fields:
            value = row.get(field)
            if value is None:
                missing[field] += 1
            elif not finite(value):
                invalid[field] += 1
            elif value < 0:
                negative[field] += 1
            if (value is None or not finite(value) or (finite(value) and value < 0)) and len(samples) < 16:
                samples.append({"row": row_number, "field": field, "utc_label": utc_text(stamp), "value": str(value)})
        value = row[total]
        if finite(value):
            finite_totals[group].append(value)
        elif value is None:
            missing_totals[group] += 1
        else:
            invalid_totals[group] += 1
        complete_components = all(finite(row[field]) for field in numeric_fields[:-1])
        if complete_components and finite(value):
            sum_deltas.append(abs(value - math.fsum(row[field] for field in numeric_fields[:-1])))
        elif complete_components and value is None:
            complete_sources_missing_total[group] += 1
    assert str(count) == metadata["row_count"]
    group_reports = []
    for group, stamps in sorted(groups.items()):
        labels = set(stamps)
        values = finite_totals[group]
        missing_target = sorted(target - labels)
        extra = sorted(labels - target)
        group_reports.append({
            "zone": group[0], "electricity_flow": group[1], "emission_type": group[2],
            "rows": len(stamps), "unique_utc_labels": len(labels), "duplicate_labels": len(stamps)-len(labels),
            "first_utc_label": utc_text(min(labels)), "last_utc_label": utc_text(max(labels)),
            "non_increasing_adjacent_pairs": sum(b <= a for a, b in zip(stamps, stamps[1:])),
            "adjacent_pairs_not_one_hour": sum(b-a != timedelta(hours=1) for a, b in zip(stamps, stamps[1:])),
            "hour_alignment_violations": sum(s.minute != 0 or s.second != 0 or s.microsecond != 0 for s in stamps),
            "target_label_count": len(target), "matching_target_labels": len(labels & target),
            "missing_target_label_count": len(missing_target), "missing_target_labels": [utc_text(s) for s in missing_target[:32]],
            "outside_target_label_count": len(extra), "outside_target_labels": [utc_text(s) for s in extra[:32]],
            "finite_total_values": len(values), "missing_total_values": missing_totals[group],
            "invalid_total_values": invalid_totals[group], "negative_total_values": sum(v < 0 for v in values),
            "zero_total_values": sum(v == 0 for v in values), "total_min": min(values) if values else None,
            "total_max": max(values) if values else None,
            "missing_total_with_complete_components": complete_sources_missing_total[group],
            "quality_status": "NotReported", "data_row_first": min(groups_rows[group]), "data_row_last": max(groups_rows[group]),
        })
    report = {
        "filename": path.name, "bytes": path.stat().st_size, "sha256": before,
        "format": "XLSX", "excel_epoch": book.epoch.isoformat(), "metadata": metadata,
        "header": list(header), "dictionary_relevant": {key: dictionary[key] for key in ("timestamp_utc", total, "last_updated")},
        "schema_range": f"Data!A1:{'AB' if emission else 'AA'}{count+1}",
        "data_rows": count, "unique_composite_row_keys": len(set(row_keys)),
        "schema_violations": dict(schema_violations), "groups": group_reports,
        "numeric_cells_examined": count * len(numeric_fields), "missing_numeric_cells_by_field": dict(missing),
        "nonfinite_or_nonnumeric_cells_by_field": dict(invalid), "negative_numeric_cells_by_field": dict(negative),
        "problem_cell_samples": samples, "sum_diagnostics_rows": len(sum_deltas),
        "sum_components_max_absolute_difference": max(sum_deltas) if sum_deltas else None,
        "sum_diagnostic_unit": unit, "sum_diagnostic_is_not_method_validation": True,
        "quality_fields": [name for name in header if any(term in name.lower() for term in ("status", "quality", "estimat"))],
        "interval_start_or_end_verified": False, "calendar_comparison_is_label_only": True,
        "scientific_release": False,
    }
    book.close()
    assert sha(path) == before
    report["original_unchanged"] = True
    return report, reduced_keys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    assert not args.report.exists(), "Report path exists; refusing overwrite"
    paths = sorted(args.source_dir.glob("*.xlsx"))
    assert len(paths) == 2, "Audit explicitly expects the supplied emissions and power workbooks"
    target = {datetime(2023, 12, 31, 23) + timedelta(hours=i) for i in range(8784)}
    results = [inspect(path, target) for path in paths]
    report = {
        "checked_utc": datetime.now(timezone.utc).isoformat(), "source_refs": ["Q021"],
        "audit_scope": "Read-only annual XLSX data audit; no input replacement or factors release",
        "reader": f"openpyxl {openpyxl.__version__} read_only; formula preservation enabled for detection",
        "auditor_sha256": sha(Path(__file__)), "files": [r[0] for r in results],
        "cross_file_timestamp_zone_flow_labels_match": results[0][1] == results[1][1],
        "normalization_performed": False, "scientific_release": False, "solver_run": False,
        "release_blockers": ["UTC labels do not exactly cover the existing local-year target calendar", "ES export absent", "Explicit per-hour quality flags absent", "Interval-start/end meaning not proved", "Method specification/version questions from step 1 remain open"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")
    print(json.dumps({"files": [{"filename": r[0]["filename"], "data_rows": r[0]["data_rows"], "groups": r[0]["groups"], "missing_numeric_cells_by_field": r[0]["missing_numeric_cells_by_field"], "negative_numeric_cells_by_field": r[0]["negative_numeric_cells_by_field"]} for r in results], "cross_file_labels_match": report["cross_file_timestamp_zone_flow_labels_match"], "scientific_release": False}, indent=2))


if __name__ == "__main__":
    main()
