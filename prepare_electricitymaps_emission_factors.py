"""Prepare unreleased hourly factors from inspected Electricity Maps CSVs.

Reads hash-bound original 2023/2024 files and a hash-bound model calendar.
The explicit Datetime (UTC) header supplies the timezone of naive source text;
original text, numeric lexemes, CSV lines and quality flags remain traceable.
No downloads, model changes, solver calls, imputation or scientific release.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import re
import sys


HEADER = (
    "Datetime (UTC)", "Country", "Zone name", "Zone id",
    "Carbon intensity gCO₂eq/kWh (direct)", "Carbon intensity gCO₂eq/kWh (Life cycle)",
    "Carbon-free energy percentage (CFE%)", "Renewable energy percentage (RE%)",
    "Data source", "Data estimated", "Data estimation method",
)
FIELDS = (
    "interval_start_utc", "interval_end_utc", "zone", "model_calendar_zone", "site_id",
    "site_timezone", "mix", "scope", "factor_kg_co2e_per_mwh", "source_factor_raw",
    "source_unit", "unit_scale", "source_timestamp_raw", "source_csv_file",
    "source_csv_sha256", "source_csv_row", "source_factor_column",
    "source_quality_estimated_raw", "source_estimation_method", "source_data_source", "quality_status",
)
SITES = {
    "DE": {"country": "Germany", "site_id": "hamburg_moorburg", "model_calendar_zone": "DE_LU", "site_timezone": "Europe/Berlin"},
    "ES": {"country": "Spain", "site_id": "huelva_la_rabida", "model_calendar_zone": "ES", "site_timezone": "Europe/Madrid"},
}
NAME = re.compile(r"snapshots_(\d{4}-\d{2}-\d{2})_(DE|ES)-(2023|2024)-hourly\.csv\Z")
SOURCE_TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|\+00:00)?\Z")
SHA = re.compile(r"[a-fA-F0-9]{64}\Z")
UTC = timezone.utc


class PreparationError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


@dataclass
class PreparationResult:
    report: dict
    rows: list[dict]


def require(condition, code, message):
    if not condition:
        raise PreparationError(code, message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def utc_text(stamp):
    return stamp.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def source_stamp(raw, line):
    require(bool(SOURCE_TIME.fullmatch(raw)), "timestamp", f"Source line {line}: unsupported UTC timestamp syntax.")
    value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)  # Explicit source header, not a guessed local timezone.
    require(value.utcoffset() == timedelta(0) and value.minute == value.second == value.microsecond == 0,
            "timestamp", f"Source line {line}: timestamp must be an exact UTC hour.")
    return value


def model_stamp(raw, line):
    require(isinstance(raw, str) and bool(re.search(r"(?:Z|\+00:00)\Z", raw)),
            "model_timestamp", f"Model line {line}: explicit UTC offset required.")
    value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    require(value.utcoffset() == timedelta(0), "model_timestamp", "Model calendar must already be UTC.")
    return value


def factor(raw, line, column):
    if not raw.strip():
        return None
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise PreparationError("factor_numeric", f"Source line {line}: invalid {column}.") from exc
    require(value.is_finite() and value >= 0, "factor_numeric", f"Source line {line}: nonfinite or negative {column}.")
    return value


def csv_rows(raw):
    return csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), delimiter=",", strict=True)


def read_model(path, expected_sha256):
    require(isinstance(expected_sha256, str) and bool(SHA.fullmatch(expected_sha256)), "model_hash", "Valid model SHA-256 required.")
    raw = path.read_bytes()
    require(digest(raw) == expected_sha256.lower(), "model_hash", "Model input hash differs from the expected original.")
    reader = csv_rows(raw)
    header = next(reader, [])
    require(len(header) == len(set(header)) and "timestamp" in header, "model_header", "Model needs a unique timestamp column.")
    position = header.index("timestamp")
    observed = []
    for row in reader:
        require(len(row) == len(header) and not any("\n" in cell or "\r" in cell for cell in row),
                "model_shape", f"Model line {reader.line_num}: irregular CSV row.")
        observed.append(model_stamp(row[position], reader.line_num))
    target = tuple(datetime(2023, 12, 31, 23, tzinfo=UTC) + timedelta(hours=i) for i in range(8784))
    require(tuple(observed) == target, "model_calendar", "Model must match the approved local-2024 hourly calendar exactly.")
    return target, raw


def prepare_csvs(source_files, *, expected_source_sha256, expected_zone,
                 model_input_path, expected_model_sha256):
    report = {
        "schema_version": "electricitymaps-csv-preparation-1.0",
        "provider": "Electricity Maps", "preparation_completed": False,
        "label_coverage_complete": False, "factor_values_complete": False,
        "scientific_release": False, "model_input_written": False, "solver_run": False,
        "interval_semantics": "interval_start", "interval_minutes": 60,
        "interval_semantics_evidence": "Q028: https://app.electricitymaps.com/docs/concepts/temporal-granularity (each entry covers the following interval)",
        "timestamp_timezone_evidence": "Inspected original CSV header Datetime (UTC); unmodified source text retained.",
        "source_references": ["Q028", "Q029", "Q030", "Q031", "Q032"],
        "source_unit": "g_CO2eq/kWh", "diagnostic_factor_unit": "kg_CO2e/MWh", "unit_scale": "1",
        "mix": "Consumption", "scope": "Operational", "source_factor_type": "direct",
        "mix_evidence": "Q030 provider methodology I/VI/X: historical Carbon Intensity dataset family is consumption-based with flow tracing; no separate CSV flag claimed.",
        "quality_interpretation": "SourceNotEstimated means provider flag false, not independent proof of measured emissions or scientific validity.",
        "source_files": [],
        "release_blockers": [
            {"code": "scientific_method_acceptance_pending", "message": "Gas, system and geographical limits of Electricity Maps must be accepted for this separate assessment."},
            {"code": "snapshot_method_binding", "message": "Snapshot date is read from filenames; exact applicable historical factor revision is not independently supplied."},
            {"code": "valuation_runner_provider_extension", "message": "Current valuation runner is GGC-specific; these CSV sources must not be represented as GGC Excel cells or relabelled DE_LU."},
        ],
    }
    try:
        require(expected_zone in SITES, "zone", "Source zone must be DE or ES.")
        site = SITES[expected_zone]
        paths = [Path(path).resolve() for path in source_files]
        require(len(paths) == 2 and len(set(paths)) == 2, "source_files", "Two distinct original annual CSV files required.")
        require(isinstance(expected_source_sha256, dict), "source_hash", "Explicit path-to-hash mapping required.")
        bindings = {}
        for key, value in expected_source_sha256.items():
            path = Path(key).resolve()
            require(path not in bindings and isinstance(value, str) and bool(SHA.fullmatch(value)), "source_hash", "Ambiguous or invalid source hash binding.")
            bindings[path] = value.lower()
        require(set(paths) == set(bindings), "source_hash", "Hash bindings must match exactly the provided source paths.")
        identified = []
        for path in paths:
            match = NAME.fullmatch(path.name)
            require(match is not None, "source_name", "Expected the inspected snapshots_DATE_ZONE-YEAR-hourly.csv naming contract.")
            snapshot, zone, year = match.groups()
            date.fromisoformat(snapshot)
            require(zone == expected_zone, "zone", "Filename zone conflicts with requested source zone.")
            identified.append((int(year), snapshot, path))
        require({year for year, _, _ in identified} == {2023, 2024} and len({snapshot for _, snapshot, _ in identified}) == 1,
                "source_version", "Need 2023 and 2024 from the same named snapshot; no silent version mixing.")
        model_path = Path(model_input_path).resolve()
        target, model_raw = read_model(model_path, expected_model_sha256)
        target_set = set(target)
        report.update(source_zone=expected_zone, selection={"zone": expected_zone, **site, "mix": "Consumption", "scope": "Operational", "local_model_year": 2024},
                      model_input={"path": str(model_path), "sha256": digest(model_raw)},
                      snapshot_date_from_filename=identified[0][1], target_interval_count=len(target),
                      target_start_utc=utc_text(target[0]), target_end_utc_exclusive=utc_text(target[-1]+timedelta(hours=1)),
                      source_header=list(HEADER))
        selected = {}
        raw_bindings = {model_path: digest(model_raw)}
        for year, snapshot, path in sorted(identified):
            raw = path.read_bytes()
            source_sha = digest(raw)
            require(source_sha == bindings[path], "source_hash", f"Source file hash mismatch: {path.name}.")
            raw_bindings[path] = source_sha
            reader = csv_rows(raw)
            require(tuple(next(reader, [])) == HEADER, "source_header", "Unexpected source columns, order or encoding.")
            source_start = datetime(year, 1, 1, tzinfo=UTC)
            source_end = datetime(year+1, 1, 1, tzinfo=UTC)
            expected_rows = int((source_end-source_start).total_seconds() / 3600)
            count = used = 0
            qualities = Counter()
            methods = Counter()
            sources = Counter()
            missing_direct = missing_lifecycle = 0
            for fields in reader:
                line = reader.line_num
                require(len(fields) == len(HEADER) and not any("\r" in cell or "\n" in cell for cell in fields),
                        "source_shape", f"Source line {line}: unexpected CSV width or multiline field.")
                row = dict(zip(HEADER, fields))
                stamp = source_stamp(row[HEADER[0]], line)
                require(count < expected_rows and stamp == source_start + timedelta(hours=count),
                        "source_sequence", f"Source line {line}: duplicate, gap, wrong year or unsorted timestamp.")
                require(row["Zone id"] == expected_zone and row["Country"] == row["Zone name"] == site["country"],
                        "source_zone", f"Source line {line}: conflicting zone metadata.")
                direct = factor(row[HEADER[4]], line, "Direct factor")
                life = factor(row[HEADER[5]], line, "Lifecycle factor")
                missing_direct += direct is None
                missing_lifecycle += life is None
                flag = row["Data estimated"]
                require(flag in ("false", "true"), "quality_flag", f"Source line {line}: unrecognized Data estimated flag.")
                qualities[flag] += 1
                methods[row["Data estimation method"]] += 1
                sources[row["Data source"]] += 1
                count += 1
                if stamp not in target_set:
                    continue
                require(stamp not in selected, "duplicate_target", "More than one source row for a target hour.")
                used += 1
                selected[stamp] = {
                    "interval_start_utc": utc_text(stamp), "interval_end_utc": utc_text(stamp+timedelta(hours=1)),
                    "zone": expected_zone, "model_calendar_zone": site["model_calendar_zone"],
                    "site_id": site["site_id"], "site_timezone": site["site_timezone"],
                    "mix": "Consumption", "scope": "Operational",
                    "factor_kg_co2e_per_mwh": None if direct is None else str(direct),
                    "source_factor_raw": row[HEADER[4]], "source_unit": "g_CO2eq/kWh", "unit_scale": "1",
                    "source_timestamp_raw": row[HEADER[0]], "source_csv_file": str(path),
                    "source_csv_sha256": source_sha, "source_csv_row": line, "source_factor_column": HEADER[4],
                    "source_quality_estimated_raw": flag, "source_estimation_method": row["Data estimation method"],
                    "source_data_source": row["Data source"],
                    "quality_status": "SourceEstimated" if flag == "true" else "SourceNotEstimated",
                }
            require(count == expected_rows, "source_sequence", f"Source annual CSV is incomplete: {count}/{expected_rows} rows.")
            report["source_files"].append({
                "path": str(path), "sha256": source_sha, "year": year,
                "snapshot_date_from_filename": snapshot, "snapshot_is_filename_only": True,
                "raw_row_count": count, "selected_rows": used, "excluded_rows": count-used,
                "source_first_utc": utc_text(source_start), "source_last_utc": utc_text(source_end-timedelta(hours=1)),
                "quality_flag_counts_all_source_rows": dict(qualities), "estimation_method_counts_all_source_rows": dict(methods),
                "data_source_counts_all_source_rows": dict(sources),
                "missing_direct_values_all_source_rows": missing_direct, "missing_lifecycle_values_all_source_rows": missing_lifecycle,
            })
        rows = [selected[stamp] for stamp in target if stamp in selected]
        missing_labels = [utc_text(stamp) for stamp in target if stamp not in selected]
        missing_values = [{"interval_start_utc": row["interval_start_utc"], "source_csv_file": row["source_csv_file"], "source_csv_row": row["source_csv_row"]}
                          for row in rows if row["factor_kg_co2e_per_mwh"] is None]
        quality_counts = Counter(row["quality_status"] for row in rows)
        report.update(preparation_completed=True, label_coverage_complete=not missing_labels,
                      factor_values_complete=not missing_labels and not missing_values,
                      selected_interval_count=len(rows), missing_target_intervals=missing_labels,
                      missing_factor_values=missing_values,
                      quality_status_counts={key: quality_counts[key] for key in ("SourceNotEstimated", "SourceEstimated")})
        for code, count in (("missing_target_intervals", len(missing_labels)), ("missing_factor_values", len(missing_values)), ("target_estimated", quality_counts["SourceEstimated"])):
            if count:
                report["release_blockers"].append({"code": code, "count": count, "message": "Requires separate review; no replacement or release implied."})
        require(all(digest(path.read_bytes()) == expected for path, expected in raw_bindings.items()), "source_changed", "Source/model file changed during preparation.")
        row_digest = digest(json.dumps(rows, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8"))
        report.update(originals_unchanged=True, prepared_rows_sha256=row_digest,
                      adapter_sha256=digest(Path(__file__).read_bytes()), checked_utc=datetime.now(UTC).isoformat())
        return PreparationResult(report, rows)
    except (PreparationError, OSError, UnicodeError, csv.Error, ValueError, OverflowError, TypeError) as exc:
        report.update(preparation_completed=False, label_coverage_complete=False, factor_values_complete=False,
                      error={"code": getattr(exc, "code", "read_error"), "message": str(exc)})
        return PreparationResult(report, [])


def write_preparation(result, output_directory):
    require(result.report.get("scientific_release") is False, "release", "Diagnostic writer cannot release factors.")
    require(not result.rows or result.report.get("preparation_completed") is True, "result", "Failed results must not contain partial factor rows.")
    if result.report.get("preparation_completed") is True:
        require(len(result.rows) == result.report.get("selected_interval_count")
                and all(set(row) == set(FIELDS) for row in result.rows),
                "result", "Prepared row structure or count changed before export.")
        row_digest = digest(json.dumps(result.rows, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8"))
        require(row_digest == result.report.get("prepared_rows_sha256"), "result", "Prepared values or provenance changed before export.")
        bindings = [*result.report.get("source_files", []), result.report.get("model_input", {})]
        require(all("path" in item and "sha256" in item and digest(Path(item["path"]).read_bytes()) == item["sha256"] for item in bindings),
                "source_changed", "Original source/model bytes changed before export.")
        require(digest(Path(__file__).read_bytes()) == result.report.get("adapter_sha256"),
                "adapter_changed", "Preparation code changed before export.")
    directory = Path(output_directory)
    directory.mkdir(parents=True, exist_ok=False)
    report = dict(result.report)
    if report["preparation_completed"]:
        target = directory / "electricitymaps_factors_unreleased.csv"
        with target.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(result.rows)
        report["output"] = {"path": target.name, "sha256": digest(target.read_bytes()), "rows": len(result.rows), "usable_as_model_input": False}
    with (directory / "preparation_report.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-csv", type=Path, action="append", required=True)
    parser.add_argument("--source-sha256", action="append", required=True)
    parser.add_argument("--zone", choices=tuple(SITES), required=True)
    parser.add_argument("--model-input", type=Path, required=True)
    parser.add_argument("--model-sha256", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        require(len(args.source_csv) == len(args.source_sha256), "source_hash", "Supply one expected hash per source CSV in the same order.")
        require(not args.output_dir.exists(), "output_exists", "Refusing to overwrite an existing output directory.")
        paths = [path.resolve() for path in args.source_csv]
        require(len(set(paths)) == len(paths), "source_files", "Duplicate source path supplied.")
        result = prepare_csvs(paths, expected_source_sha256=dict(zip(paths, args.source_sha256)), expected_zone=args.zone,
                              model_input_path=args.model_input, expected_model_sha256=args.model_sha256)
        write_preparation(result, args.output_dir)
        print(json.dumps({key: result.report[key] for key in ("preparation_completed", "label_coverage_complete", "factor_values_complete", "scientific_release")}, ensure_ascii=True))
        return 0 if result.report["preparation_completed"] else 2
    except (OSError, PreparationError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
