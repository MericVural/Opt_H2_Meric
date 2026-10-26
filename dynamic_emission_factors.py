"""Audit a declared local CSV contract, NOT the unverified GGC export schema.

No downloads, model imports, optimization, imputation or scientific release.
Metadata must declare schema_version='1.0', source_csv_sha256,
source_references (nonempty strings), zone, site_timezone, scope='Operational',
mix='Consumption', interval_semantics='interval_start', interval_minutes=60,
unit, and csv={encoding, delimiter, columns={timestamp, factor, quality_status}}.
quality_status may be null. Otherwise quality_status_mapping explicitly maps
source labels to Actual, Estimated, NotReported or Unrecognized. Empty/missing
status is always NotReported. Unknown labels remain Unrecognized.
interval_semantics_evidence and timestamp_timezone_evidence name concrete
source passages. source_export={reference, retrieved_at, csv_sha256} binds the
declared export receipt to the raw CSV. These declarations are NOT externally
verified by this audit.

The metadata SHA-256 is supplied separately, so metadata cannot attest itself.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


ZONES = {"DE_LU": "Europe/Berlin", "ES": "Europe/Madrid"}
UNIT_SCALES = {"g_CO2e/kWh": 1.0, "kg_CO2e/MWh": 1.0, "kg_CO2e/kWh": 1000.0}
QUALITY_STATUSES = ("Actual", "Estimated", "NotReported", "Unrecognized")
SHA256_PATTERN = re.compile(r"[0-9a-fA-F]{64}\Z")
TIMESTAMP_PATTERN = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})\Z"
)
OUTPUT_FIELDS = (
    "timestamp", "zone", "scope", "mix", "factor_kg_co2e_per_mwh",
    "quality_status", "quality_status_raw", "source_timestamp", "source_factor",
)


class AuditError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@dataclass
class AuditResult:
    report: dict
    rows: list[dict]


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _require(condition: bool, code: str, message: str) -> None:
    if not condition:
        raise AuditError(code, message)


def _utc_text(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def approved_target_index(zone: str) -> tuple[datetime, ...]:
    """Existing approved local calendar 2024, as hourly UTC interval starts."""
    _require(zone in ZONES, "zone", "zone must be DE_LU or ES.")
    try:
        local_zone = ZoneInfo(ZONES[zone])
    except ZoneInfoNotFoundError as exc:
        raise AuditError("timezone_data", "Required IANA timezone data is unavailable; no fallback applied.") from exc
    start = datetime(2024, 1, 1, tzinfo=local_zone).astimezone(timezone.utc)
    end = datetime(2025, 1, 1, tzinfo=local_zone).astimezone(timezone.utc)
    result = []
    current = start
    while current < end:
        result.append(current)
        current += timedelta(hours=1)
    _require(
        len(result) == 8784
        and _utc_text(start) == "2023-12-31T23:00:00Z"
        and _utc_text(end) == "2024-12-31T23:00:00Z",
        "target_calendar", "Runtime timezone data disagrees with the approved target calendar.",
    )
    return tuple(result)


def _timestamp(raw: str, row_number: int) -> datetime:
    _require(bool(TIMESTAMP_PATTERN.fullmatch(raw)), "timestamp_offset",
             f"CSV row {row_number}: timestamp needs ISO T and explicit Z or offset.")
    if not raw.endswith("Z"):
        _require(int(raw[-2:]) < 60, "timestamp_offset", f"CSV row {row_number}: invalid offset.")
    try:
        value = datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise AuditError("timestamp", f"CSV row {row_number}: invalid timestamp.") from exc
    _require(value.minute == value.second == value.microsecond == 0, "hour_alignment",
             f"CSV row {row_number}: timestamp is not an exact UTC hour start.")
    return value


def _metadata(raw: bytes) -> dict:
    def invalid_constant(value):
        raise AuditError("metadata_json", f"Nonfinite JSON constant {value} is forbidden.")

    def finite_float(value):
        parsed = float(value)
        _require(math.isfinite(parsed), "metadata_json", "Nonfinite JSON numeric value is forbidden.")
        return parsed

    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            _require(key not in result, "metadata_json", f"Duplicate metadata key: {key}.")
            result[key] = value
        return result

    meta = json.loads(raw.decode("utf-8-sig"), parse_constant=invalid_constant, parse_float=finite_float,
                      object_pairs_hook=unique_keys)
    _require(isinstance(meta, dict), "metadata_schema", "Metadata must be a JSON object.")
    _require(meta.get("schema_version") == "1.0", "metadata_schema", "Unsupported metadata schema.")
    zone = meta.get("zone")
    _require(isinstance(zone, str) and zone in ZONES, "zone", "zone must be DE_LU or ES.")
    _require(meta.get("site_timezone") == ZONES[zone], "site_timezone", "Wrong site timezone.")
    _require(meta.get("scope") == "Operational" and meta.get("mix") == "Consumption",
             "scope_mix", "This audit only prepares Operational / Consumption.")
    _require(meta.get("interval_semantics") == "interval_start"
             and type(meta.get("interval_minutes")) is int and meta["interval_minutes"] == 60,
             "interval_semantics", "Explicit hourly interval_start semantics are required; no shifting.")
    _require(isinstance(meta.get("unit"), str) and meta["unit"] in UNIT_SCALES,
             "unit", "Unsupported unit or gas basis.")
    _require(isinstance(meta.get("source_csv_sha256"), str)
             and bool(SHA256_PATTERN.fullmatch(meta["source_csv_sha256"])),
             "csv_sha256", "source_csv_sha256 must be a SHA-256 digest.")
    refs = meta.get("source_references")
    _require(isinstance(refs, list) and bool(refs)
             and all(isinstance(ref, str) and bool(ref.strip()) for ref in refs),
             "source_references", "Explicit source references are required; this audit does not verify them.")
    for field in ("interval_semantics_evidence", "timestamp_timezone_evidence"):
        _require(isinstance(meta.get(field), str) and bool(meta[field].strip()),
                 "time_evidence", f"A concrete source passage is required in {field}.")
    export = meta.get("source_export")
    _require(isinstance(export, dict) and isinstance(export.get("reference"), str)
             and bool(export["reference"].strip()), "source_export", "An explicit export/receipt reference is required.")
    _require(isinstance(export.get("csv_sha256"), str)
             and export["csv_sha256"].lower() == meta["source_csv_sha256"].lower(),
             "source_export", "Export binding must identify the same raw CSV SHA-256.")
    retrieved = export.get("retrieved_at")
    _require(isinstance(retrieved, str) and bool(TIMESTAMP_PATTERN.fullmatch(retrieved)),
             "source_export", "Export retrieved_at needs an ISO timestamp with explicit offset.")
    _require(retrieved.endswith("Z") or int(retrieved[-2:]) < 60,
             "source_export", "Export retrieved_at has invalid offset minutes.")
    try:
        datetime.fromisoformat(retrieved.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise AuditError("source_export", "Export retrieved_at is invalid.") from exc
    dialect = meta.get("csv")
    _require(isinstance(dialect, dict), "csv_contract", "csv contract is required.")
    delimiter = dialect.get("delimiter")
    _require(isinstance(delimiter, str) and len(delimiter) == 1 and delimiter not in "\r\n\0\"",
             "csv_contract", "Explicit single-character CSV delimiter is required.")
    _require(dialect.get("encoding") in ("utf-8", "utf-8-sig"),
             "csv_contract", "Declare utf-8 or utf-8-sig encoding.")
    columns = dialect.get("columns")
    _require(isinstance(columns, dict) and set(columns) == {"timestamp", "factor", "quality_status"},
             "csv_contract", "Map timestamp, factor and quality_status (or null) explicitly.")
    _require(all(isinstance(columns[key], str) and bool(columns[key].strip())
                 for key in ("timestamp", "factor")), "csv_contract", "Timestamp/factor columns must be named.")
    quality_column = columns["quality_status"]
    _require(quality_column is None or (isinstance(quality_column, str) and bool(quality_column.strip())),
             "csv_contract", "quality_status must be a column name or null.")
    named = [name for name in columns.values() if name is not None]
    _require(len(named) == len(set(named)), "csv_contract", "Mapped columns must be distinct.")
    mapping = meta.get("quality_status_mapping", {})
    _require(isinstance(mapping, dict) and all(
        isinstance(key, str) and bool(key.strip()) and isinstance(value, str) and value in QUALITY_STATUSES
        for key, value in mapping.items()), "quality_mapping", "Invalid quality status mapping.")
    _require(quality_column is None or "quality_status_mapping" in meta,
             "quality_mapping", "Declare quality_status_mapping when a status column is present.")
    return meta


def audit_csv(csv_path: str | Path, metadata_path: str | Path, *, expected_metadata_sha256: str) -> AuditResult:
    """Read and audit only. Failed audits return no partially accepted factor rows."""
    report = {
        "schema_version": "1.0", "audit_status": "failed", "software_audit_passed": False,
        "scientific_release": False, "provider_original_schema_verified": False,
        "purpose": "Audit of an explicitly declared local CSV; not a GGC original-schema adapter.",
        "source": {"csv_path": str(Path(csv_path).resolve()), "metadata_path": str(Path(metadata_path).resolve())},
        "quality_status_counts": {name: 0 for name in QUALITY_STATUSES},
        "source_quality_status_counts": {name: 0 for name in QUALITY_STATUSES},
        "quality_counts_complete": False,
        "release_blockers": [
            {"code": "provider_original_data_unverified",
             "message": "A local declared CSV is not verification of an original GGC export or its schema."},
            {"code": "method_and_provider_schema_unverified",
             "message": "Provider schema, method/version and scientific suitability require separate review."},
        ],
        "issues": [],
    }
    try:
        report["auditor"] = {"script": Path(__file__).name, "schema_version": "1.0",
                             "sha256": _sha256(Path(__file__).read_bytes())}
        csv_raw = Path(csv_path).read_bytes()
        metadata_raw = Path(metadata_path).read_bytes()
        report["source"].update(csv_sha256=_sha256(csv_raw), metadata_sha256=_sha256(metadata_raw),
                                expected_metadata_sha256=expected_metadata_sha256)
        _require(isinstance(expected_metadata_sha256, str)
                 and bool(SHA256_PATTERN.fullmatch(expected_metadata_sha256)),
                 "metadata_sha256", "An independent expected metadata SHA-256 is required.")
        _require(_sha256(metadata_raw) == expected_metadata_sha256.lower(),
                 "metadata_sha256", "Metadata SHA-256 does not match the independent receipt.")
        meta = _metadata(metadata_raw)
        _require(_sha256(csv_raw) == meta["source_csv_sha256"].lower(),
                 "csv_sha256", "Raw CSV SHA-256 does not match metadata.")
        report["declared_contract"] = meta
        report["source_reference_check"] = "declared_only_not_externally_verified"
        target = approved_target_index(meta["zone"])
        report["target"] = {"zone": meta["zone"], "site_timezone": meta["site_timezone"],
                            "start_utc_inclusive": _utc_text(target[0]),
                            "end_utc_exclusive": _utc_text(target[-1] + timedelta(hours=1)),
                            "expected_hours": len(target), "interval_semantics": "interval_start"}
        dialect = meta["csv"]
        reader = csv.reader(io.StringIO(csv_raw.decode(dialect["encoding"]), newline=""),
                            delimiter=dialect["delimiter"], strict=True)
        header = next(reader, None)
        _require(bool(header) and all(name.strip() for name in header), "csv_header", "Empty CSV header.")
        _require(len(header) == len(set(header)), "duplicate_header", "Duplicate raw CSV headers.")
        columns = dialect["columns"]
        _require(all(name in header for name in columns.values() if name is not None),
                 "csv_header", "A declared source column is absent.")
        positions = {key: header.index(name) for key, name in columns.items() if name is not None}
        parsed = []
        previous = None
        for row_number, fields in enumerate(reader, start=2):
            _require(len(fields) == len(header), "csv_row", f"CSV row {row_number}: wrong field count.")
            raw_timestamp = fields[positions["timestamp"]]
            timestamp = _timestamp(raw_timestamp, row_number)
            if previous is not None:
                _require(timestamp > previous, "timestamp_order",
                         f"CSV row {row_number}: duplicate or unsorted timestamp.")
                _require(timestamp - previous == timedelta(hours=1), "timestamp_gap",
                         f"CSV row {row_number}: missing or irregular hourly interval.")
            previous = timestamp
            raw_factor = fields[positions["factor"]]
            try:
                factor = float(raw_factor)
            except ValueError as exc:
                raise AuditError("factor_numeric", f"CSV row {row_number}: factor is not numeric.") from exc
            _require(math.isfinite(factor) and factor >= 0, "factor_range",
                     f"CSV row {row_number}: factor must be finite and nonnegative; no clipping.")
            factor *= UNIT_SCALES[meta["unit"]]
            _require(math.isfinite(factor), "factor_range", f"CSV row {row_number}: conversion overflow.")
            raw_status = fields[positions["quality_status"]] if "quality_status" in positions else ""
            status = ("NotReported" if not raw_status.strip()
                      else meta.get("quality_status_mapping", {}).get(raw_status, "Unrecognized"))
            report["source_quality_status_counts"][status] += 1
            parsed.append((timestamp, {"timestamp": _utc_text(timestamp), "zone": meta["zone"],
                "scope": meta["scope"], "mix": meta["mix"], "factor_kg_co2e_per_mwh": factor,
                "quality_status": status, "quality_status_raw": raw_status,
                "source_timestamp": raw_timestamp, "source_factor": raw_factor}))
        _require(bool(parsed), "csv_empty", "CSV has no data rows.")
        selected = [(stamp, row) for stamp, row in parsed if target[0] <= stamp <= target[-1]]
        _require(tuple(stamp for stamp, _ in selected) == target, "target_coverage",
                 "Source does not cover the exact approved local-year UTC index; no filling or remapping.")
        rows = [row for _, row in selected]
        for row in rows:
            report["quality_status_counts"][row["quality_status"]] += 1
        report["source"].update(row_count=len(parsed), start_utc_inclusive=_utc_text(parsed[0][0]),
                                end_utc_exclusive=_utc_text(parsed[-1][0] + timedelta(hours=1)))
        report["selection"] = {"target_rows": len(rows),
            "excluded_before_target": sum(stamp < target[0] for stamp, _ in parsed),
            "excluded_after_target": sum(stamp > target[-1] for stamp, _ in parsed)}
        for status in ("Estimated", "NotReported", "Unrecognized"):
            count = report["quality_status_counts"][status]
            if count:
                report["release_blockers"].append({"code": "target_quality_" + status,
                    "count": count, "message": f"{status} target hours require explicit quality review; no release implied."})
        report.update(audit_status="passed", software_audit_passed=True, quality_counts_complete=True)
        return AuditResult(report, rows)
    except (AuditError, OSError, UnicodeError, json.JSONDecodeError, csv.Error) as exc:
        report["issues"].append({"code": getattr(exc, "code", "read_or_parse_error"), "message": str(exc)})
        report["release_blockers"].append({"code": "software_audit_failed", "message": "No factor rows accepted."})
        return AuditResult(report, [])


def write_audit(result: AuditResult, output_directory: str | Path) -> None:
    """Write only into a new directory. Neither a pass nor an output is a release."""
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=False)
    if result.report["software_audit_passed"]:
        factor_path = output / "factors_unreleased.csv"
        with factor_path.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(result.rows)
        result.report["output"] = {"file": factor_path.name, "sha256": _sha256(factor_path.read_bytes()),
                                   "scientific_release": False}
    with (output / "audit_report.json").open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(result.report, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--metadata-sha256", required=True)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        print("Output directory already exists; nothing overwritten.", file=sys.stderr)
        return 2
    result = audit_csv(args.csv, args.metadata, expected_metadata_sha256=args.metadata_sha256)
    try:
        write_audit(result, args.output_dir)
    except OSError as exc:
        print(f"Cannot write new audit directory: {exc}", file=sys.stderr)
        return 2
    print(f"Software audit: {result.report['audit_status']}; scientific release: false.")
    return 0 if result.report["software_audit_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
