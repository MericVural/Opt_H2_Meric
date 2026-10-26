"""Separate grid-emissions reassessment; never optimize or modify a parent run.

Preparation directories are diagnostics and ALWAYS block evaluation.
A future production evaluation requires a release ID in the project's curated
registry. This tool cannot create entries, approve assumptions, release factors,
or override blockers. Registry/evidence hashes establish binding, not scientific
truth; their documented review must precede registration.

The pure arithmetic function is tested with explicitly synthetic fixtures.
MWh imports are interval ENERGY; annualization is applied exactly once.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys

import dynamic_emission_factors as calendar_contract
from dynamic_emission_factors import AuditError, ZONES, approved_target_index, _timestamp

REPO_ROOT = Path(__file__).resolve().parent
RELEASE_REGISTRY = REPO_ROOT / "input_data/h2_dynamic_factor_releases.json"
SITE_ZONES = {"hamburg_moorburg": "DE_LU", "huelva_la_rabida": "ES"}
# Existing validate_h2_results.py and archived baseline validator, not new
# scientific tolerances. See docs/DYNAMISCHE_EMISSIONEN.md.
H2_TOL = 1e-4
ANNUALIZATION_TOL = 1e-9
HOURLY_GHG_TOL = 1e-5
ANNUAL_GHG_ABS_TOL = 1e-4
ANNUAL_GHG_REL_TOL = 1e-8
FACTOR_FIELDS = ("timestamp", "factor_kg_co2e_per_mwh", "quality_status")


def require(ok, code, message):
    if not ok:
        raise AuditError(code, message)


def sha(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def number(value, *, positive=False):
    require(not isinstance(value, bool) and value is not None and str(value).strip() != "", "number", "Missing or Boolean number.")
    lexeme = str(value).strip()
    require(bool(re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", lexeme)),
            "number", "Invalid ASCII numeric representation.")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise AuditError("number", "Invalid numeric value.") from exc
    require(math.isfinite(result) and (result > 0 if positive else result >= 0), "number", "Nonfinite or negative number, or nonpositive denominator/factor.")
    try:
        require(result != 0 or Decimal(lexeme) == 0, "number", "Nonzero numeric input underflows to zero.")
    except InvalidOperation as exc:
        raise AuditError("number", "Numeric exponent exceeds the supported Decimal range.") from exc
    return result


def json_file(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "json", f"Duplicate JSON key: {key}.")
            result[key] = value
        return result
    def invalid(value):
        raise AuditError("json", f"Nonfinite JSON constant: {value}.")
    def finite(value):
        parsed = float(value)
        require(math.isfinite(parsed), "json", "Nonfinite JSON numeric value.")
        return parsed
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=pairs,
                      parse_constant=invalid, parse_float=finite)
    require(isinstance(data, dict), "json", "Expected a JSON object.")
    return data


def csv_file(path, required):
    raw = Path(path).read_text(encoding="utf-8-sig")
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    names = reader.fieldnames or []
    require(len(names) == len(set(names)) and set(required) <= set(names), "csv_header", "Missing or duplicate CSV headers.")
    result = list(reader)
    require(bool(result) and all(None not in row and all(v is not None for v in row.values()) for row in result),
            "csv_rows", "Empty or ragged CSV.")
    return result


def time_index(rows):
    def native_stamp(raw, row_number):
        # pandas' inspected native CSV export uses a space at position 10;
        # retain the original field and normalize only that separator while
        # still requiring the explicit UTC offset. No timezone is inferred.
        if isinstance(raw, str) and len(raw) > 10 and raw[10] == " ":
            raw = raw[:10] + "T" + raw[11:]
        return _timestamp(raw, row_number)
    stamps = tuple(native_stamp(row["timestamp"], i + 2) for i, row in enumerate(rows))
    require(bool(stamps) and all(b - a == timedelta(hours=1) for a, b in zip(stamps, stamps[1:])),
            "time_index", "UTC hours must be unique, consecutive and increasing; no sorting or shifting.")
    return stamps


def calculate_grid_emissions(hourly_rows, factor_rows, *, annualization_factor, annual_h2_delivered_kg):
    """Arithmetic only, NOT a source/release gate. No production CLI bypass.

    Callers must separately establish source suitability and release. Tests of
    this function use artificial data and are not historical H2 results.
    """
    require(len(hourly_rows) == len(factor_rows) and bool(hourly_rows), "rows", "Hourly and factor rows differ or are empty.")
    require(time_index(hourly_rows) == time_index(factor_rows), "time_index", "Factor intervals differ from parent intervals.")
    annualization = number(annualization_factor, positive=True)
    delivered = number(annual_h2_delivered_kg, positive=True)
    imports = [number(row["grid_import_mwh"]) for row in hourly_rows]
    demand = [number(row["h2_demand_kg"]) for row in hourly_rows]
    factors = [number(row["factor_kg_co2e_per_mwh"]) for row in factor_rows]
    try:
        annual_delivery = math.fsum(demand) * annualization
    except OverflowError as exc:
        raise AuditError("overflow", "Annual H2 delivery overflows.") from exc
    require(math.isfinite(annual_delivery), "overflow", "Annual H2 delivery is nonfinite.")
    require(abs(annual_delivery - delivered) <= H2_TOL,
            "h2_denominator", "Annual H2 denominator differs from the same annualized hourly delivery.")
    products = [energy * factor for energy, factor in zip(imports, factors)]
    require(all(math.isfinite(value) for value in products), "overflow", "Hourly emissions overflow.")
    try:
        annual = math.fsum(products) * annualization
    except OverflowError as exc:
        raise AuditError("overflow", "Annual emissions overflow.") from exc
    require(math.isfinite(annual), "overflow", "Annual emissions are nonfinite.")
    with localcontext() as ctx:
        ctx.prec = 50
        independent = [Decimal(str(energy)) * Decimal(str(factor)) for energy, factor in zip(imports, factors)]
        independent_annual = sum(independent) * Decimal(str(annualization))
        hourly_difference = max(abs(Decimal(str(value)) - other) for value, other in zip(products, independent))
        annual_difference = abs(Decimal(str(annual)) - independent_annual)
    annual_limit = max(ANNUAL_GHG_ABS_TOL, ANNUAL_GHG_REL_TOL * max(abs(annual), 1))
    require(hourly_difference <= Decimal(str(HOURLY_GHG_TOL)) and annual_difference <= Decimal(str(annual_limit)),
            "arithmetic_check", "Independent Decimal multiplication/sum disagrees with floating-point results.")
    intensity = annual / delivered
    require(math.isfinite(intensity), "overflow", "H2 intensity is nonfinite.")
    traced = []
    for i, (row, source, energy, factor, value) in enumerate(zip(hourly_rows, factor_rows, imports, factors, products), 2):
        record = {"timestamp": row["timestamp"], "parent_hourly_csv_row": i,
                  "grid_import_mwh": energy, "factor_csv_row": i,
                  "factor_kg_co2e_per_mwh": factor, "quality_status": source.get("quality_status", "NotReported"),
                  "grid_emissions_kg_co2e": value}
        record.update({key: value for key, value in source.items() if key.startswith("factor_source_")})
        traced.append(record)
    return {
        "hourly": traced,
        "summary": {"annual_grid_emissions_kg_co2e": annual,
                    "grid_emission_intensity_kg_co2e_per_kg_h2": intensity,
                    "annual_h2_delivered_kg": delivered, "annualization_factor": annualization,
                    "scope": "Physical grid-electricity contribution; not full H2 product LCA or regulatory certification"},
        "checks": {"decimal_hourly_max_difference_kg": str(hourly_difference),
                   "decimal_annual_difference_kg": str(annual_difference), "passed": True},
    }


def source_file(path, watched):
    """Resolve explicit worker snapshot aliases; keep original evidence bytes."""
    path = Path(path).resolve()
    root = REPO_ROOT.resolve()
    manifest = root / "frozen_dynamic_sources.json"
    if not manifest.is_file():
        return path
    watched[str(manifest)] = sha(manifest)
    mapping = json_file(manifest)
    require(mapping.get("schema_version") == "frozen-dynamic-sources-1"
            and isinstance(mapping.get("files"), dict), "source_snapshot", "Invalid frozen source mapping.")
    if path.is_relative_to(root):
        return path
    entries = {Path(name).resolve(): entry for name, entry in mapping["files"].items()}
    require(len(entries) == len(mapping["files"]), "source_snapshot", "Duplicate frozen source aliases.")
    entry = entries.get(path)
    require(isinstance(entry, dict), "source_snapshot", "Original source is absent from the frozen mapping.")
    name = entry.get("path")
    require(isinstance(name, str) and not Path(name).is_absolute() and ".." not in Path(name).parts,
            "source_snapshot", "Frozen source target must be a contained relative path.")
    target = relative_file(root, name)
    require(sha(target) == entry.get("sha256"), "source_snapshot", "Frozen source differs from its original binding.")
    return target


def bound_file(path, expected, watched):
    path = source_file(path, watched)
    require(isinstance(expected, str) and bool(re.fullmatch(r"[0-9a-fA-F]{64}", expected)), "sha256", "Expected SHA-256 is absent or invalid.")
    require(sha(path) == expected.lower(), "sha256", f"Changed or unbound file: {path.name}.")
    watched[str(path)] = expected.lower()
    return path


def relative_file(root, name):
    require(isinstance(name, str) and bool(name), "path", "Missing relative evidence path.")
    path = (Path(root) / name.replace("\\", "/")).resolve()
    require(path.is_relative_to(Path(root).resolve()) and path != Path(root).resolve(), "path", "Evidence path escapes its root.")
    return path


def check_parent(parent_directory, archive_manifest, expected_archive_sha256, watched):
    archive_path = bound_file(archive_manifest, expected_archive_sha256, watched)
    archive_root = archive_path.parent
    manifest = json_file(archive_path)
    require(bool(manifest), "archive", "Empty archive manifest.")
    for name, expected in manifest.items():
        bound_file(relative_file(archive_root, name), expected, watched)
    parent = Path(parent_directory).resolve()
    require(parent.is_relative_to(archive_root), "parent", "Parent must belong to the bound archive.")
    def archived(path):
        p = Path(path).resolve()
        require(p.is_relative_to(archive_root), "archive", "Parent evidence lies outside the archive.")
        key = p.relative_to(archive_root).as_posix()
        require(key in manifest, "archive", f"Parent evidence is not registered: {key}.")
        return p
    summary_rows = csv_file(archived(parent / "summary.csv"), ("scenario", "solver_status", "annualization_factor", "annual_h2_delivered_kg", "input_sha256"))
    require(len(summary_rows) == 1, "summary", "Parent summary must have exactly one row.")
    summary = summary_rows[0]
    meta = json_file(archived(parent / "run_metadata.json"))
    require(meta.get("schema_version") == "1.7", "parent_schema", "Only the inspected native parent schema 1.7 is supported.")
    source = meta["input"]
    zone = SITE_ZONES.get(source.get("site_id"))
    require(zone in ZONES and source.get("calendar_timezone") == ZONES[zone] and source.get("historical_year") == 2024,
            "site", "Parent is not an inspected 2024 EU site.")
    target = approved_target_index(zone)
    require(summary["solver_status"] == meta["result"]["solver_status"] == "optimal" and summary["scenario"] == meta["scenario"],
            "parent_identity", "Parent solver status or scenario conflicts.")
    original = archived(source["source_path"])
    require(source["sha256"] == summary["input_sha256"] == manifest[original.relative_to(archive_root).as_posix()],
            "parent_input", "Original input hash differs across parent evidence.")
    hourly = csv_file(archived(parent / "hourly_operation.csv"), ("timestamp", "grid_import_mwh", "h2_demand_kg"))
    validated = csv_file(archived(parent / "validated_input.csv"), ("timestamp", "h2_demand"))
    require(time_index(hourly) == time_index(validated) == target, "parent_calendar", "Parent is not the exact approved local-year UTC index.")
    require(int(source["number_of_hours"]) == len(target) == int(summary["number_of_hours"])
            and source["time_zone"] == "UTC" and source["frequency"] == "1h", "parent_calendar", "Parent time declarations disagree.")
    require(_timestamp(source["start_timestamp_utc"], 0) == target[0]
            and _timestamp(source["end_timestamp_utc"], 0) == target[-1], "parent_calendar", "Metadata start/last labels differ.")
    scope = meta["calendar_scope"]["annualization"]
    require(scope["basis"] == summary["annualization_basis"] == "historical_calendar_year" and scope["reference_year"] == 2024
            and scope["period_interpretation"] == "complete_historical_calendar_year", "annualization", "Wrong parent annualization basis.")
    for field in ("annual_hours", "modeled_hours"):
        require(abs(number(scope[field]) - len(target)) <= ANNUALIZATION_TOL
                and abs(number(summary[field]) - len(target)) <= ANNUALIZATION_TOL, "annualization", "Parent hours disagree.")
    require(abs(number(scope["time_step_hours"]) - 1) <= ANNUALIZATION_TOL
            and abs(number(scope["factor"]) - 1) <= ANNUALIZATION_TOL
            and abs(number(summary["annualization_factor"]) - 1) <= ANNUALIZATION_TOL,
            "annualization", "Full-year hourly parent must annualize exactly once with factor 1.")
    for row, input_row in zip(hourly, validated):
        number(row["grid_import_mwh"])
        require(abs(number(row["h2_demand_kg"]) - number(input_row["h2_demand"])) <= H2_TOL,
                "h2_delivery", "Hourly delivered H2 differs from validated demand.")
    delivered = number(summary["annual_h2_delivered_kg"], positive=True)
    require(abs(math.fsum(number(row["h2_demand_kg"]) for row in hourly) - delivered) <= H2_TOL,
            "h2_delivery", "Annual delivery differs from parent hourly delivery.")
    comparison = archived(parent.parent / "scenario_comparison.csv")
    matches = [row for row in csv_file(comparison, ("scenario",)) if row["scenario"] == summary["scenario"]]
    require(len(matches) == 1, "parent_comparison", "Comparison has no unique parent scenario.")
    comparison_row = matches[0]
    # The accepted native CSVs differ in the last printed digits for some
    # capacities/costs. Both are independently hash-bound; check only the
    # identity and quantities actually needed here, with existing tolerances.
    identity_fields = ("scenario", "solver_status", "solver_name", "input_sha256", "number_of_hours",
                       "emission_factor_mode", "emissions_reporting")
    require(all(comparison_row.get(k) == summary.get(k) for k in identity_fields),
            "parent_comparison", "Parent identity differs from its bound comparison row.")
    for field in ("start_timestamp_utc", "end_timestamp_utc"):
        require(_timestamp(comparison_row[field], 0) == _timestamp(summary[field], 0),
                "parent_comparison", "Parent time bounds differ from its comparison row.")
    for field, tolerance in (("annualization_factor", ANNUALIZATION_TOL), ("annual_h2_delivered_kg", H2_TOL)):
        require(abs(number(comparison_row[field]) - number(summary[field])) <= tolerance,
                "parent_comparison", f"Parent {field} differs from its comparison row.")
    validation = json_file(archived(parent.parent / "validation/validation_report.json"))
    require(validation.get("all_checks_passed") is True and validation.get("failed_checks") == 0
            and validation["source_comparison"]["sha256"] == sha(comparison)
            and Path(validation["source_comparison"]["path"]).resolve() == comparison,
            "parent_validation", "Historical validation does not bind this comparison.")
    contract = json_file(archived(archive_root / "run_contract.json"))
    snapshots = contract["current_code_snapshot"]
    require(isinstance(snapshots, list) and bool(snapshots), "parent_code", "Parent code snapshot is absent.")
    for snapshot in snapshots:
        path = archived(relative_file(archive_root, snapshot["copy"]))
        require(sha(path) == snapshot["sha256"], "parent_code", "Archived model code differs from run contract.")
    return {"hourly": hourly, "summary": summary, "metadata": meta,
            "report": {"zone": zone, "site_id": source["site_id"], "scenario": meta["scenario"],
                       "hours": len(target), "archive_files_verified": len(manifest),
                       "original_input_sha256": source["sha256"],
                       "historical_validation_binding_verified": True, "new_parent_validation_performed": False,
                       "archived_code_binding_verified": True, "current_model_code_equality_not_assumed": True}}


def registered_factors(release_id, zone, watched):
    require(RELEASE_REGISTRY.is_file(), "release_registry_missing", "No curated dynamic-factor release registry exists; scientific data clearance is still required.")
    registry = json_file(RELEASE_REGISTRY)
    watched[str(RELEASE_REGISTRY.resolve())] = sha(RELEASE_REGISTRY)
    require(registry.get("schema_version") == "1.0" and release_id in registry.get("releases", {}), "release_id", "Release ID is not in the curated project registry.")
    entry = registry["releases"][release_id]
    receipt_path = bound_file(relative_file(REPO_ROOT, entry["receipt"]), entry["sha256"], watched)
    receipt = json_file(receipt_path)
    if receipt.get("schema_version") == "electricitymaps-direct-consumption-release-1":
        return registered_electricitymaps_factors(receipt, receipt_path, release_id, zone, watched)
    require(receipt.get("schema_version") == "dynamic-operational-release-1" and receipt.get("release_id") == release_id,
            "release_receipt", "Unsupported or mismatched release receipt; a release flag alone is insufficient.")
    for key, value in {"zone": zone, "scope": "Operational", "mix": "Consumption", "unit": "kg_CO2e/MWh",
                       "interval_semantics": "interval_start", "interval_minutes": 60, "local_model_year": 2024}.items():
        require(type(receipt.get(key)) is type(value) and receipt[key] == value, "release_scope", f"Wrong release {key}.")
    require(receipt.get("source_refs") and "Q021" in receipt["source_refs"] and isinstance(receipt.get("method_version"), str)
            and bool(receipt["method_version"].strip()), "release_method", "Source and method/version binding is absent.")
    def evidence(binding):
        return bound_file(relative_file(REPO_ROOT, binding["file"]), binding["sha256"], watched)
    evidence(receipt["decision"])
    for key in ("interval_semantics", "method_and_scope", "quality_policy", "spatial_scope"):
        evidence(receipt["evidence"][key])
    require(isinstance(receipt["source_files"], list) and bool(receipt["source_files"]), "release_sources", "No original source bindings.")
    for binding in receipt["source_files"]:
        evidence(binding)
    evidence(receipt["processing_code"])
    accepted = receipt["accepted_quality_statuses"]
    require(isinstance(accepted, list) and bool(accepted) and len(set(accepted)) == len(accepted)
            and set(accepted) <= {"Actual", "Estimated", "NotReported"}, "quality_policy", "Explicit reviewed quality policy is required.")
    csv_path = evidence(receipt["csv"])
    factors = csv_file(csv_path, FACTOR_FIELDS)
    require(time_index(factors) == approved_target_index(zone), "factor_calendar", "Released factor calendar is incomplete, shifted or inconsistent.")
    preparation_path = evidence(receipt["preparation_report"])
    preparation = json_file(preparation_path)
    require(all(preparation.get(k) is True for k in ("preparation_completed", "label_coverage_complete", "factor_values_complete")),
            "source_preparation", "Source preparation has incomplete labels or values.")
    require(preparation.get("source_unit") == "gCO2eqPerkWh" and preparation.get("diagnostic_factor_unit") == "kg_CO2e/MWh"
            and preparation.get("unit_scale") == "1" and preparation.get("selection", {}).get("zone") == zone
            and preparation["selection"].get("mix") == "Consumption" and preparation["selection"].get("scope") == "Operational",
            "source_preparation", "Unsupported source units, selection or conversion.")
    original = preparation["source"]
    require(any(binding.get("sha256", "").lower() == original["sha256"] for binding in receipt["source_files"]),
            "source_preparation", "Original source is absent from the registered source bindings.")
    prepared_path = bound_file(relative_file(preparation_path.parent, preparation["output"]["path"]), preparation["output"]["sha256"], watched)
    source_rows = csv_file(prepared_path, ("source_utc_label", "zone", "mix", "scope", "factor_kg_co2e_per_mwh",
        "source_factor_raw", "source_timestamp_excel_serial", "source_row", "source_cell", "quality_status"))
    require(len(source_rows) == len(factors), "source_trace", "Source and normalized CSV lengths differ.")
    originals = {binding["sha256"].lower(): binding["file"] for binding in receipt["source_files"]}
    for i, (row, source_row) in enumerate(zip(factors, source_rows), 2):
        factor = number(row["factor_kg_co2e_per_mwh"])
        require(row["quality_status"] in accepted, "quality_status", "Factor quality status is not covered by the registered decision.")
        require(_timestamp(source_row["source_utc_label"], i) == _timestamp(row["timestamp"], i)
                and source_row["zone"] == zone and source_row["mix"] == "Consumption" and source_row["scope"] == "Operational",
                "source_trace", "Source label or selection differs; no implicit time shift is supported.")
        require(bool(re.fullmatch(r"[1-9]\d*", source_row["source_row"])) and source_row["source_cell"] == "Data!Y" + source_row["source_row"],
                "source_trace", "Source row/cell binding is inconsistent.")
        number(source_row["source_factor_raw"])
        number(source_row["factor_kg_co2e_per_mwh"])
        require(Decimal(row["factor_kg_co2e_per_mwh"]) == Decimal(source_row["factor_kg_co2e_per_mwh"])
                == Decimal(source_row["source_factor_raw"]), "source_trace", "Normalized factor differs from its unchanged source numeric value.")
        require(row["quality_status"] == source_row["quality_status"], "source_trace", "Quality status cannot be upgraded or changed from the prepared source row.")
        row.update({"factor_source_csv_row": i, "factor_source_utc_label": source_row["source_utc_label"],
            "factor_source_row": source_row["source_row"], "factor_source_cell": source_row["source_cell"],
            "factor_source_value_raw": source_row["source_factor_raw"], "factor_source_timestamp_excel_serial": source_row["source_timestamp_excel_serial"],
            "factor_source_quality_status": source_row["quality_status"], "factor_source_original_unit": "gCO2eqPerkWh",
            "factor_source_unit_scale": "1", "factor_source_file": originals[original["sha256"]],
            "factor_source_file_sha256": original["sha256"]})
    return factors, {"release_id": release_id, "receipt_sha256": sha(receipt_path), "csv_sha256": sha(csv_path),
                     "preparation_report_sha256": sha(preparation_path), "prepared_csv_sha256": sha(prepared_path),
                     "method_version": receipt["method_version"], "quality_counts": dict(Counter(row["quality_status"] for row in factors)),
                     "binding_only_not_automated_scientific_review": True}


def electricitymaps_preparation(preparation_path, zone, watched):
    """Verify CSV originals and every selected source line, never release them."""
    import prepare_electricitymaps_emission_factors as em

    source_zone = {"DE_LU": "DE", "ES": "ES"}.get(zone)
    require(source_zone is not None, "em_zone", "Unsupported model calendar zone.")
    preparation_path = Path(preparation_path).resolve()
    bound_file(preparation_path, sha(preparation_path), watched)
    preparation = json_file(preparation_path)
    require(preparation.get("schema_version") == "electricitymaps-csv-preparation-1.0"
            and preparation.get("provider") == "Electricity Maps"
            and preparation.get("scientific_release") is False,
            "em_preparation", "Unsupported preparation schema or an altered release flag.")
    require(all(preparation.get(key) is True for key in ("preparation_completed", "label_coverage_complete", "factor_values_complete")),
            "em_preparation", "Electricity Maps preparation is incomplete.")
    require(preparation.get("source_zone") == source_zone
            and preparation.get("selection", {}).get("zone") == source_zone
            and preparation["selection"].get("model_calendar_zone") == zone
            and preparation.get("mix") == "Consumption" and preparation.get("scope") == "Operational"
            and preparation.get("source_factor_type") == "direct"
            and preparation.get("source_unit") == "g_CO2eq/kWh"
            and preparation.get("diagnostic_factor_unit") == "kg_CO2e/MWh"
            and preparation.get("unit_scale") == "1" and preparation.get("interval_semantics") == "interval_start"
            and preparation.get("interval_minutes") == 60,
            "em_scope", "Source/model zone, method, units or intervals conflict.")
    require(preparation.get("adapter_sha256") == sha(Path(em.__file__)), "em_processing", "Prepared CSV is not bound to the current inspected adapter.")
    original_entries = preparation.get("source_files")
    require(isinstance(original_entries, list) and len(original_entries) == 2
            and {entry.get("year") for entry in original_entries} == {2023, 2024},
            "em_sources", "Two bound original annual files required.")
    originals = {}
    original_aliases = {}
    for entry in original_entries:
        source_path = bound_file(entry["path"], entry["sha256"], watched)
        original_aliases[Path(entry["path"]).resolve()] = source_path
        require(source_path not in originals, "em_sources", "Duplicate original binding.")
        with source_path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            require(tuple(reader.fieldnames or ()) == em.HEADER, "em_source_header", "Original source header changed.")
            source_rows = list(reader)
        require(len(source_rows) == entry.get("raw_row_count") == (8760 if entry["year"] == 2023 else 8784),
                "em_sources", "Original row count differs.")
        originals[source_path] = {"sha256": entry["sha256"], "rows": source_rows, "year": entry["year"]}
    model_binding = preparation["model_input"]
    bound_file(model_binding["path"], model_binding["sha256"], watched)
    prepared_path = bound_file(relative_file(preparation_path.parent, preparation["output"]["path"]), preparation["output"]["sha256"], watched)
    prepared = csv_file(prepared_path, em.FIELDS)
    target = approved_target_index(zone)
    require(len(prepared) == preparation.get("selected_interval_count") == len(target), "em_calendar", "Prepared row count differs from model year.")
    factors = []
    for i, (row, stamp) in enumerate(zip(prepared, target), 2):
        require(_timestamp(row["interval_start_utc"], i) == stamp
                and _timestamp(row["interval_end_utc"], i) == stamp + timedelta(hours=1)
                and row["zone"] == source_zone and row["model_calendar_zone"] == zone
                and row["mix"] == "Consumption" and row["scope"] == "Operational",
                "em_trace", "Prepared interval or source/model zone changed.")
        path = original_aliases.get(Path(row["source_csv_file"]).resolve())
        require(path in originals and row["source_csv_sha256"] == originals[path]["sha256"], "em_trace", "Unbound original row.")
        require(bool(re.fullmatch(r"[1-9]\d*", row["source_csv_row"])), "em_trace", "Invalid physical CSV row.")
        source_line = int(row["source_csv_row"])
        require(2 <= source_line <= len(originals[path]["rows"]) + 1, "em_trace", "Original CSV row out of range.")
        original = originals[path]["rows"][source_line - 2]
        require(original["Zone id"] == source_zone and em.source_stamp(original[em.HEADER[0]], source_line) == stamp
                and row["source_timestamp_raw"] == original[em.HEADER[0]]
                and row["source_factor_column"] == em.HEADER[4]
                and row["source_factor_raw"] == original[em.HEADER[4]],
                "em_trace", "Timestamp or factor differs from original source cell.")
        require(row["source_quality_estimated_raw"] == original["Data estimated"]
                and row["source_estimation_method"] == original["Data estimation method"]
                and row["source_data_source"] == original["Data source"], "em_quality", "Original quality metadata changed.")
        expected_quality = {"false": "SourceNotEstimated", "true": "SourceEstimated"}.get(original["Data estimated"])
        require(expected_quality is not None and row["quality_status"] == expected_quality, "em_quality", "Source quality category was changed.")
        number(row["factor_kg_co2e_per_mwh"])
        require(Decimal(row["factor_kg_co2e_per_mwh"]) == Decimal(original[em.HEADER[4]]), "em_trace", "Unit-normalized factor changed.")
        require(row["source_unit"] == "g_CO2eq/kWh" and row["unit_scale"] == "1", "em_units", "Unexpected unit conversion.")
        factors.append({"timestamp": row["interval_start_utc"], "factor_kg_co2e_per_mwh": row["factor_kg_co2e_per_mwh"],
            "quality_status": row["quality_status"], "factor_source_csv_row": i,
            "factor_source_original_csv_row": source_line, "factor_source_column": em.HEADER[4],
            "factor_source_file": str(path), "factor_source_file_sha256": row["source_csv_sha256"],
            "factor_source_timestamp_raw": row["source_timestamp_raw"], "factor_source_value_raw": row["source_factor_raw"],
            "factor_source_zone": source_zone, "factor_source_model_calendar_zone": zone,
            "factor_source_estimated_raw": row["source_quality_estimated_raw"],
            "factor_source_estimation_method": row["source_estimation_method"], "factor_source_data_source": row["source_data_source"],
            "factor_source_original_unit": "g_CO2eq/kWh", "factor_source_unit_scale": "1"})
    require(time_index(factors) == target, "em_calendar", "Normalized factor calendar changed.")
    return factors, {"preparation": preparation, "preparation_path": preparation_path, "prepared_path": prepared_path,
                     "original_paths": set(originals), "processing_sha256": sha(Path(em.__file__)), "source_zone": source_zone}


def registered_electricitymaps_factors(receipt, receipt_path, release_id, zone, watched):
    """Curated, source-specific Direct reference; not full LCA/GGC equivalence."""
    require(receipt.get("release_id") == release_id and receipt.get("provider") == "Electricity Maps", "em_release", "Mismatched Electricity Maps receipt.")
    for key, value in {"zone": zone, "scope": "Operational", "mix": "Consumption", "unit": "kg_CO2e/MWh",
                       "interval_semantics": "interval_start", "interval_minutes": 60, "local_model_year": 2024,
                       "metric_id": "electricitymaps_provider_direct_grid_contribution"}.items():
        require(type(receipt.get(key)) is type(value) and receipt[key] == value, "em_release", f"Wrong Electricity Maps release {key}.")
    require(set(receipt.get("source_refs", [])) >= {"Q028", "Q030", "Q031", "Q032"}, "em_evidence", "Source/method references absent.")
    require(receipt.get("accepted_quality_statuses") == ["SourceNotEstimated"], "em_quality", "This release permits only provider-not-estimated source flags.")
    def evidence(binding):
        return bound_file(relative_file(REPO_ROOT, binding["file"]), binding["sha256"], watched)
    decision_path = evidence(receipt["decision"])
    decision = json_file(decision_path)
    require(decision.get("schema_version") == "electricitymaps-source-specific-review-1"
            and decision.get("status") == "accepted_for_provider_reported_direct_reference"
            and decision.get("complete_ghg_or_lca_equivalence_claimed") is False
            and isinstance(decision.get("limitations"), list) and bool(decision["limitations"]),
            "em_decision", "Missing bounded method review; a release Boolean is insufficient.")
    for key in ("interval_semantics", "method_and_scope", "quality_policy", "spatial_scope"):
        evidence(receipt["evidence"][key])
    code_path = evidence(receipt["processing_code"])
    preparation_path = evidence(receipt["preparation_report"])
    csv_path = evidence(receipt["csv"])
    factors, trace = electricitymaps_preparation(preparation_path, zone, watched)
    original_paths = {evidence(binding) for binding in receipt["source_files"]}
    require(original_paths == trace["original_paths"] and len(receipt["source_files"]) == 2, "em_sources", "Registered originals differ from preparation.")
    require(csv_path == trace["prepared_path"] and sha(code_path) == trace["processing_sha256"], "em_processing", "Processing or prepared CSV binding differs.")
    require(receipt.get("source_zone") == trace["source_zone"], "em_zone", "Source zone must remain distinct from the model calendar zone.")
    require(all(row["quality_status"] == "SourceNotEstimated" for row in factors), "em_quality", "Selected estimated hours need a different explicit policy.")
    require(isinstance(receipt.get("method_version"), str) and bool(receipt["method_version"].strip()), "em_release", "Method/data snapshot description absent.")
    return factors, {"release_id": release_id, "provider": "Electricity Maps", "source_zone": trace["source_zone"],
        "model_calendar_zone": zone, "receipt_sha256": sha(receipt_path), "csv_sha256": sha(csv_path),
        "preparation_report_sha256": sha(preparation_path), "prepared_csv_sha256": sha(csv_path),
        "method_version": receipt["method_version"], "metric_id": receipt["metric_id"],
        "quality_counts": dict(Counter(row["quality_status"] for row in factors)), "limitations": decision["limitations"],
        "assessment_scope": "Electricity Maps provider-reported Direct, flow-traced grid contribution; regional EU CO2-source limits disclosed; not full H2 LCA, regulatory certification or method-identical GGC comparison.",
        "binding_only_not_automated_scientific_review": True}


@dataclass
class AssessmentResult:
    report: dict
    hourly: list[dict] = field(default_factory=list)
    summary: dict = field(default_factory=dict)
    watched: dict = field(default_factory=dict)


def assess(parent_directory, archive_manifest, *, expected_archive_sha256, preparation_directory=None, release_id=None):
    result = AssessmentResult({"schema_version": "1.0", "assessment_status": "blocked", "new_emission_result_created": False,
        "new_factor_release_created": False, "parent_results_modified": False, "solver_run": False,
        "archive_root": str(Path(archive_manifest).resolve().parent), "parent_directory": str(Path(parent_directory).resolve()),
        "scope": "Operational Consumption grid-electricity contribution; separate from regulatory and lifecycle assessment"})
    try:
        require((preparation_directory is None) != (release_id is None), "mode", "Choose a diagnostic preparation directory OR a registered release ID.")
        parent = check_parent(parent_directory, archive_manifest, expected_archive_sha256, result.watched)
        result.report["parent"] = parent["report"]
        if preparation_directory is not None:
            directory = Path(preparation_directory)
            diagnostic_path = directory / "preparation_report.json"
            bound_file(diagnostic_path, sha(diagnostic_path), result.watched)
            diagnostic = json_file(diagnostic_path)
            if diagnostic.get("schema_version") == "electricitymaps-csv-preparation-1.0":
                factors, trace = electricitymaps_preparation(diagnostic_path, parent["report"]["zone"], result.watched)
                result.report.update(diagnostic_provider="Electricity Maps", diagnostic_source_zone=trace["source_zone"],
                                     diagnostic_factor_rows=len(factors), diagnostic_complete_target_calendar=True,
                                     diagnostic_declared_blockers=diagnostic.get("release_blockers", []))
                require(False, "unreleased_preparation", "Electricity Maps preparation alone never permits multiplication; a curated source-specific release is required.")
            if isinstance(diagnostic.get("source"), dict) and isinstance(diagnostic.get("output"), dict):
                source = diagnostic["source"]
                source_path = bound_file(source["path"], source["sha256"], result.watched)
                prepared_csv = bound_file(relative_file(directory, diagnostic["output"]["path"]), diagnostic["output"]["sha256"], result.watched)
                require(diagnostic.get("selection", {}).get("zone") == parent["report"]["zone"],
                        "diagnostic_zone", "Preparation zone differs from the parent site.")
                result.report["diagnostic_source_binding"] = {"original_file": str(source_path), "original_sha256": source["sha256"],
                    "prepared_csv": str(prepared_csv), "prepared_csv_sha256": diagnostic["output"]["sha256"],
                    "preparation_report_sha256": sha(diagnostic_path)}
            result.report["diagnostic_declared_blockers"] = diagnostic.get("release_blockers", [])
            result.report["diagnostic_counts_are_not_a_release"] = {k: diagnostic.get(k) for k in
                ("selected_label_count", "finite_selected_factors", "label_coverage_complete", "factor_values_complete", "interval_position_verified")}
            result.report["missing_source_values"] = diagnostic.get("missing_factor_values", [])
            result.report["planned_calculation_not_applied"] = {
                "factor_source": "Original Data!Y, Consumption / Operational, zone DE_LU or ES",
                "factor_unit": "gCO2eqPerkWh -> kg_CO2e/MWh, scale 1; source values retained",
                "parent_energy": "hourly_operation.csv:grid_import_mwh, already MWh per interval",
                "hourly_formula": "grid_import_mwh[t] * factor_kg_co2e_per_mwh[t]",
                "annual_formula": "annualization_factor * sum(hourly_products)",
                "h2_reference": "annual_grid_emissions / annual_h2_delivered_kg",
            }
            require(False, "unreleased_preparation", "GGC preparation output is diagnostic. This route always stops before multiplication, including zero-import cases or manually changed release flags.")
        factors, binding = registered_factors(release_id, parent["report"]["zone"], result.watched)
        calculated = calculate_grid_emissions(parent["hourly"], factors,
            annualization_factor=parent["summary"]["annualization_factor"], annual_h2_delivered_kg=parent["summary"]["annual_h2_delivered_kg"])
        result.hourly, result.summary = calculated["hourly"], calculated["summary"]
        if "assessment_scope" in binding:
            result.summary["scope"] = binding["assessment_scope"]
        parent_hourly_sha256 = sha(Path(parent_directory) / "hourly_operation.csv")
        for row in result.hourly:
            row.update(parent_hourly_sha256=parent_hourly_sha256,
                       factor_csv_sha256=binding["csv_sha256"], factor_source_csv_sha256=binding["prepared_csv_sha256"])
        result.summary.update(parent_identity=parent["report"], factor_release=binding,
                              parent_cost_and_dispatch_unchanged=True, regulatory_result_unchanged=True)
        result.report.update(assessment_status="evaluated", new_emission_result_created=True,
                             registered_release=binding, arithmetic_checks=calculated["checks"])
    except (AuditError, OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
        result.report["blocker"] = {"code": getattr(exc, "code", "contract"), "message": str(exc)}
        result.hourly, result.summary = [], {}
        result.report.update(assessment_status="blocked", new_emission_result_created=False)
    result.report["checked_utc"] = datetime.now(timezone.utc).isoformat()
    result.report["runner_sha256"] = sha(Path(__file__))
    result.report["calendar_module_sha256"] = sha(Path(calendar_contract.__file__))
    return result


def write_assessment(result, output_directory):
    directory = Path(output_directory).resolve()
    require(not directory.is_relative_to(Path(result.report["archive_root"]).resolve()), "output", "New output must be outside the immutable parent archive.")
    for path, expected in result.watched.items():
        require(sha(path) == expected, "changed_during_assessment", "Evidence changed during the assessment; refusing output.")
    directory.mkdir(parents=True, exist_ok=False)
    if result.report["assessment_status"] == "evaluated":
        hourly_path = directory / "reassessed_hourly.csv"
        summary_path = directory / "reassessment_summary.json"
        with hourly_path.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=tuple(result.hourly[0]))
            writer.writeheader()
            writer.writerows(result.hourly)
        with summary_path.open("x", encoding="utf-8") as handle:
            json.dump(result.summary, handle, ensure_ascii=False, indent=2, allow_nan=False)
        result.report["output_files"] = {"hourly": {"file": hourly_path.name, "sha256": sha(hourly_path), "rows": len(result.hourly)},
                                         "summary": {"file": summary_path.name, "sha256": sha(summary_path)}}
    result.report["bound_files"] = result.watched
    with (directory / "reassessment_report.json").open("x", encoding="utf-8") as handle:
        json.dump(result.report, handle, ensure_ascii=False, indent=2, allow_nan=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-dir", type=Path, required=True)
    parser.add_argument("--archive-manifest", type=Path, required=True)
    parser.add_argument("--archive-sha256", required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preparation-dir", type=Path)
    modes.add_argument("--release-id")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        require(not args.output_dir.exists(), "output", "Output directory exists; refusing overwrite.")
        result = assess(args.parent_dir, args.archive_manifest, expected_archive_sha256=args.archive_sha256,
                        preparation_directory=args.preparation_dir, release_id=args.release_id)
        write_assessment(result, args.output_dir)
        print(json.dumps({k: result.report.get(k) for k in ("assessment_status", "new_emission_result_created", "blocker")}, ensure_ascii=False))
        return 0 if result.report["assessment_status"] == "evaluated" else 2
    except (AuditError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
