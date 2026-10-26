"""Prepare an unreleased diagnostic series from the inspected GGC XLSX schema.

Reads original bytes once, preserving XML numeric lexemes with Decimal. UTC
source labels are compared with the existing local-2024 model labels; they are
NOT assigned to intervals. Missing totals remain missing. No downloads, model
imports, solver calls, interpolation, reconstruction or scientific release.

CLI: --xlsx FILE --sha256 EXPECTED_HASH --zone DE_LU|ES --output-dir NEW_DIR
Exit 0 means diagnostic preparation completed, including any data gaps and
scientific blockers. Exit 2 means structural failure; only a failed report is
written. This command has no release switch or interval-shifting option.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
import csv
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile, BadZipFile

import dynamic_emission_factors as calendar_contract
from dynamic_emission_factors import AuditError, ZONES, approved_target_index


NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
COMPONENTS = (
    "biomass", "brown_coal_lignite", "coal_derived_gas", "natural_gas",
    "hard_coal", "oil", "oil_shale", "peat", "geothermal", "hydro_pumped_storage",
    "hydro_run_of_river", "hydro_reservoir", "marine_energy", "nuclear",
    "other_renewables", "solar", "waste", "offshore_wind", "onshore_wind", "other_sources",
)
TOTAL = "total_ghg_emission_intensity"
HEADER = ("timestamp_utc", "bidding_zone_code", "electricity_flow", "emission_type",
          *COMPONENTS, TOTAL, "unit", "aggregation_level", "last_updated")
FIELDS = ("source_utc_label", "zone", "mix", "scope", "factor_kg_co2e_per_mwh",
          "source_factor_raw", "source_timestamp_excel_serial", "source_row", "source_cell", "quality_status")
TIME_FORMAT = 'yyyy-mm-dd"T"hh:mm:ss"Z"'
UTC = timezone.utc


@dataclass
class PreparationResult:
    report: dict
    rows: list[dict]


def require(condition, code, message):
    if not condition:
        raise AuditError(code, message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def utc_text(stamp):
    return stamp.isoformat(timespec="seconds").replace("+00:00", "Z")


def text_cell(cell):
    require(cell is not None and not cell[2] and cell[1] in ("s", "inlineStr", "str"),
            "text_cell", "Expected a literal string cell, without a formula.")
    return cell[0] or ""


def numeric(cell, *, nullable=True):
    if cell is None:
        require(nullable, "missing_numeric", "Required numeric cell is absent.")
        return None
    raw, kind, formula = cell
    require(not formula, "formula", "Formula cells are forbidden, including formulas without cached values.")
    require(kind == "n", "numeric_type", "Expected an Excel numeric cell, not text, Boolean or error.")
    if raw in (None, ""):
        require(nullable, "missing_numeric", "Required numeric cell is empty.")
        return None
    require(len(raw) <= 128 and bool(re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?", raw)),
            "numeric", "Unsupported ASCII numeric lexeme.")
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise AuditError("numeric", "Invalid numeric lexeme.") from exc
    require(value.is_finite(), "numeric", "Nonfinite numeric value.")
    require(value >= 0 and value <= Decimal(str(sys.float_info.max)),
            "numeric", "Negative or unrepresentable numeric value.")
    return value


def rows(book, member, strings):
    previous = 0
    with book.open(member) as handle:
        for _, row in ET.iterparse(handle, events=("end",)):
            if row.tag != "{" + NS["m"] + "}row":
                continue
            number_text = row.get("r", "")
            require(bool(re.fullmatch(r"[1-9]\d*", number_text)), "row_number", "Missing/invalid XML row number.")
            number = int(number_text)
            require(number == previous + 1, "row_order", "Worksheet rows must be consecutive and increasing.")
            previous = number
            cells = {}
            for cell in row.findall("m:c", NS):
                address = cell.get("r", "")
                match = re.fullmatch(r"([A-Z]+)([1-9]\d*)", address)
                require(match is not None and int(match[2]) == number, "cell_address", "Invalid cell address.")
                column = match[1]
                require(column not in cells, "duplicate_cell", f"Duplicate cell address: {address}.")
                kind, raw = cell.get("t", "n"), cell.findtext("m:v", None, NS)
                if kind == "inlineStr":
                    raw = "".join(t.text or "" for t in cell.findall("m:is//m:t", NS))
                elif kind == "s":
                    require(raw is not None and raw.isdigit() and int(raw) < len(strings),
                            "shared_string", "Invalid shared-string index.")
                    raw = strings[int(raw)]
                cells[column] = (raw, kind, cell.find("m:f", NS) is not None)
            yield number, cells
            row.clear()


def column_name(number):
    text = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        text = chr(65 + remainder) + text
    return text


def read_table(book, member, strings, header):
    iterator = rows(book, member, strings)
    try:
        number, first = next(iterator)
    except StopIteration as exc:
        raise AuditError("header", "Empty worksheet.") from exc
    columns = tuple(column_name(i) for i in range(1, len(header) + 1))
    require(number == 1 and set(first) == set(columns), "header", "Unexpected header cell range.")
    values = tuple(text_cell(first[c]) for c in columns)
    require(len(values) == len(set(values)), "duplicate_header", "Duplicate header field.")
    require(values == tuple(header), "header", "Unsupported worksheet header or field order.")
    for number, cells in iterator:
        require(set(cells) <= set(columns), "extra_cells", "Cells outside the declared schema.")
        yield number, {field: cells.get(c) for c, field in zip(columns, header)}


def dictionary_table(book, member, strings, header):
    table = {}
    for number, cells in read_table(book, member, strings, header):
        key = text_cell(cells[header[0]])
        require(bool(key) and key not in table, "duplicate_key", f"Empty/duplicate key at row {number}.")
        table[key] = {field: text_cell(cell) if cell is not None else "" for field, cell in cells.items() if field != header[0]}
    return table


def workbook_layout(book):
    names = book.namelist()
    require(len(names) == len(set(names)), "zip_duplicate", "Duplicate XLSX archive parts.")
    require(sum(i.file_size for i in book.infolist()) <= 256 * 1024 * 1024,
            "xlsx_size", "XLSX uncompressed content exceeds the supported limit.")
    require(all(not (i.flag_bits & 1) and i.compress_type in (0, 8) for i in book.infolist()),
            "zip_encoding", "Encrypted or unsupported-compression XLSX parts are forbidden.")
    root = ET.fromstring(book.read("xl/workbook.xml"))
    props = root.find("m:workbookPr", NS)
    setting = None if props is None else props.get("date1904")
    require(setting in (None, "0", "1", "false", "true"), "epoch", "Unsupported Excel date basis.")
    epoch = datetime(1904, 1, 1, tzinfo=UTC) if setting in ("1", "true") else datetime(1899, 12, 30, tzinfo=UTC)
    relations = {}
    for rel in ET.fromstring(book.read("xl/_rels/workbook.xml.rels")):
        key = rel.get("Id")
        require(key and key not in relations, "relationships", "Duplicate/missing relationship ID.")
        relations[key] = rel
    sheets = {}
    for sheet in root.findall("m:sheets/m:sheet", NS):
        name, rid = sheet.get("name"), sheet.get(REL_ID)
        require(name and name not in sheets and rid in relations, "sheets", "Invalid/duplicate worksheet mapping.")
        rel = relations[rid]
        require(rel.get("TargetMode") != "External", "relationships", "External worksheet relationship is forbidden.")
        target = rel.get("Target", "")
        member = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl", target))
        require(member.startswith("xl/") and member in names, "relationships", "Missing/invalid worksheet part.")
        sheets[name] = member
    require({"Metadata", "Dictionary", "Data"} <= set(sheets), "sheets", "Required GGC worksheets are absent.")
    require(len(set(sheets.values())) == len(sheets), "sheets", "Multiple names refer to the same sheet.")
    strings = []
    if "xl/sharedStrings.xml" in names:
        shared = ET.fromstring(book.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in entry.findall(".//m:t", NS)) for entry in shared]
    return epoch, sheets, strings


def metadata_time(raw):
    require(isinstance(raw, str) and bool(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", raw)),
            "metadata_time", "Expected an explicit UTC metadata timestamp.")
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


def source_label(cell, epoch):
    serial = numeric(cell, nullable=False)
    require(epoch.year == 1904 or serial >= 61, "epoch", "Excel's ambiguous pre-March-1900 dates are unsupported.")
    with localcontext() as ctx:
        ctx.prec = 64
        seconds = serial * Decimal(86400)
        nearest = seconds.to_integral_value(rounding=ROUND_HALF_EVEN)
        residual = abs(seconds - nearest)
    # Dictionary declares whole seconds. Only sub-microsecond serial encoding
    # noise is tolerated; a shifted second/minute is never repaired.
    require(residual <= Decimal("0.000001"), "timestamp_precision", "Timestamp exceeds declared second precision.")
    stamp = epoch + timedelta(seconds=int(nearest))
    require(stamp.minute == stamp.second == stamp.microsecond == 0,
            "hour_alignment", "Source label is not an exact UTC hour.")
    return stamp, residual


def calculated_datetime(cell, epoch):
    """Validate the last-calculated field, retaining legitimate subseconds."""
    serial = numeric(cell, nullable=False)
    require(epoch.year == 1904 or serial >= 61, "epoch", "Ambiguous pre-March-1900 datetime.")
    with localcontext() as ctx:
        ctx.prec = 64
        microseconds = (serial * Decimal(86400000000)).to_integral_value(rounding=ROUND_HALF_EVEN)
    try:
        return epoch + timedelta(microseconds=int(microseconds))
    except OverflowError as exc:
        raise AuditError("timestamp_range", "last_updated is outside the Excel/Python datetime range.") from exc


def prepare_xlsx(source_path, *, expected_source_sha256, expected_zone):
    path = Path(source_path)
    report = {
        "schema_version": "ggc-xlsx-diagnostic-1", "preparation_completed": False,
        "label_coverage_complete": False, "factor_values_complete": False,
        "scientific_release": False, "interval_position_verified": False,
        "source": {"path": str(path.resolve()), "expected_sha256": expected_source_sha256},
        "source_refs": ["Q021"], "model_input_written": False, "solver_run": False,
        "release_blockers": [
            {"code": "interval_position_unverified", "message": "UTC labels do not prove interval start/end."},
            {"code": "quality_status_unreported", "message": "No per-hour quality flags in this inspected XLSX schema."},
            {"code": "method_and_spatial_evidence_unresolved", "message": "Concrete method/version/spatial evidence remains open; see docs/DYNAMISCHE_EMISSIONEN.md."},
        ],
    }
    try:
        require(expected_zone in ZONES, "zone", "Expected zone must be DE_LU or ES.")
        require(isinstance(expected_source_sha256, str) and bool(re.fullmatch(r"[0-9a-fA-F]{64}", expected_source_sha256)),
                "sha256", "An external expected source SHA-256 is required.")
        raw = path.read_bytes()
        require(len(raw) <= 128 * 1024 * 1024, "xlsx_size", "XLSX exceeds the supported size.")
        source_sha = digest(raw)
        report["source"].update(sha256=source_sha, bytes=len(raw))
        require(source_sha == expected_source_sha256.lower(), "sha256", "Original file SHA-256 differs from the supplied anchor.")
        target = approved_target_index(expected_zone)
        target_set = set(target)
        require(bool(target) and len(target_set) == len(target), "target", "Invalid target label index.")
        with ZipFile(io.BytesIO(raw)) as book:
            epoch, sheets, strings = workbook_layout(book)
            md_table = dictionary_table(book, sheets["Metadata"], strings, ("property", "value"))
            meta = {key: row["value"] for key, row in md_table.items()}
            dictionary = dictionary_table(book, sheets["Dictionary"], strings,
                                          ("field_name", "definition", "unit", "data_type", "format"))
            for field, value in {"dataset": "GHG_Emission_Intensity", "bidding_zone": expected_zone,
                    "timestamp_timezone": "UTC", "unit": "gCO2eqPerkWh", "aggregation_level": "Hourly"}.items():
                require(meta.get(field) == value, "metadata", f"Wrong/missing metadata {field}.")
            require(set(dictionary) == set(HEADER), "dictionary", "Dictionary fields differ from the inspected Data schema.")
            for field in ("timestamp_utc", "last_updated"):
                require(all(dictionary[field].get(k) == v for k, v in
                    {"unit": "UTC", "data_type": "datetime", "format": TIME_FORMAT}.items()), "dictionary", "Unsupported timestamp dictionary.")
            for field in (*COMPONENTS, TOTAL):
                require(dictionary[field].get("unit") == "gCO2eqPerkWh" and dictionary[field].get("data_type") == "number",
                        "dictionary", f"Wrong numeric dictionary for {field}.")
            flows = meta.get("electricity_flow", "").split(", ")
            scopes = meta.get("emission_type", "").split(", ")
            require(len(set(flows)) == len(flows) and set(flows) <= {"Consumption", "Production"} and "Consumption" in flows,
                    "metadata", "Invalid declared mixes or missing Consumption.")
            require(len(set(scopes)) == len(scopes) and set(scopes) <= {"Operational", "Lifecycle"} and "Operational" in scopes,
                    "metadata", "Invalid declared scopes or missing Operational.")
            require(bool(re.fullmatch(r"[1-9]\d*", meta.get("row_count", ""))), "metadata", "Invalid declared row count.")
            begin, end = metadata_time(meta["period_start_utc"]), metadata_time(meta["period_end_utc"])
            require(begin <= end and begin.minute == begin.second == 0, "metadata_time", "Invalid metadata label bounds.")
            for field in ("generated_utc", "latest_data_update_utc"):
                metadata_time(meta[field])
            groups, previous, selected, missing_numeric = Counter(), {}, [], Counter()
            missing_totals = []
            max_residual = Decimal(0)
            for number, cells in read_table(book, sheets["Data"], strings, HEADER):
                stamp, residual = source_label(cells["timestamp_utc"], epoch)
                max_residual = max(max_residual, residual)
                zone, flow, scope = [text_cell(cells[f]) for f in ("bidding_zone_code", "electricity_flow", "emission_type")]
                require(zone == expected_zone and flow in flows and scope in scopes, "row_metadata", f"Row {number}: zone/mix/scope conflicts with metadata.")
                require(text_cell(cells["unit"]) == "gCO2eqPerkWh" and text_cell(cells["aggregation_level"]) == "Hourly",
                        "row_metadata", f"Row {number}: wrong unit or resolution.")
                require(begin <= stamp <= end, "period_bounds", f"Row {number}: source label outside metadata bounds.")
                key = (flow, scope)
                if key in previous:
                    require(stamp - previous[key] == timedelta(hours=1), "source_sequence", f"Row {number}: duplicate, unsorted or internally missing source label.")
                else:
                    require(stamp == begin, "period_bounds", "Source group does not start at the declared label bound.")
                previous[key] = stamp
                groups[key] += 1
                values = {f: numeric(cells[f]) for f in (*COMPONENTS, TOTAL)}
                calculated_datetime(cells["last_updated"], epoch)
                missing_numeric.update(f for f, value in values.items() if value is None)
                if flow == "Consumption" and scope == "Operational" and stamp in target_set:
                    factor = values[TOTAL]
                    record = dict(zip(FIELDS, (utc_text(stamp), zone, flow, scope,
                        None if factor is None else str(factor), cells[TOTAL][0] if cells[TOTAL] else None,
                        cells["timestamp_utc"][0], number, f"Data!Y{number}", "NotReported")))
                    selected.append(record)
                    if factor is None:
                        missing_totals.append({"source_utc_label": utc_text(stamp), "source_cell": f"Data!Y{number}"})
            require(sum(groups.values()) == int(meta["row_count"]), "row_count", "Actual data row count differs from metadata.")
            require(set(groups) == {(flow, scope) for flow in flows for scope in scopes}, "groups", "Declared and observed groups differ.")
            last_declared = end.replace(minute=0, second=0, microsecond=0)
            require(all(stamp == last_declared for stamp in previous.values()), "period_bounds", "Source groups do not reach the declared label bound.")
            observed = {datetime.fromisoformat(row["source_utc_label"].replace("Z", "+00:00")) for row in selected}
            missing_labels = sorted(target_set - observed)
            report.update(
                preparation_completed=True, label_coverage_complete=not missing_labels,
                factor_values_complete=not missing_labels and not missing_totals,
                metadata=meta, source_header=list(HEADER), excel_epoch=utc_text(epoch),
                dictionary_relevant={f: dictionary[f] for f in ("timestamp_utc", TOTAL, "last_updated")},
                selection={"zone": expected_zone, "mix": "Consumption", "scope": "Operational", "local_model_year": 2024, "site_timezone": ZONES[expected_zone]},
                target_label_count=len(target), selected_label_count=len(selected),
                missing_target_labels=[utc_text(s) for s in missing_labels], missing_factor_values=missing_totals,
                finite_selected_factors=len(selected) - len(missing_totals),
                quality_status_counts={"NotReported": len(selected)},
                group_counts=[{"mix": key[0], "scope": key[1], "rows": count} for key, count in sorted(groups.items())],
                missing_numeric_cells_by_field=dict(missing_numeric),
                source_unit="gCO2eqPerkWh", diagnostic_factor_unit="kg_CO2e/MWh", unit_scale="1",
                calendar_comparison_is_label_only=True, max_excel_serial_rounding_seconds=str(max_residual),
            )
            if missing_labels:
                report["release_blockers"].append({"code": "missing_target_labels", "message": f"{len(missing_labels)} model UTC labels absent; no rows synthesized."})
            if missing_totals:
                report["release_blockers"].append({"code": "missing_factor_values", "message": f"{len(missing_totals)} selected totals missing; no replacement applied."})
        require(digest(path.read_bytes()) == source_sha, "source_changed", "Original file changed during preparation.")
        report["original_unchanged"] = True
        report["adapter_sha256"] = digest(Path(__file__).read_bytes())
        report["calendar_module_path"] = str(Path(calendar_contract.__file__).resolve())
        report["calendar_module_sha256"] = digest(Path(calendar_contract.__file__).read_bytes())
        report["checked_utc"] = datetime.now(UTC).isoformat()
        return PreparationResult(report, selected)
    except (AuditError, OSError, BadZipFile, ET.ParseError, KeyError, ValueError, OverflowError,
            RuntimeError, NotImplementedError) as exc:
        report.update(preparation_completed=False, label_coverage_complete=False, factor_values_complete=False,
                      error={"code": getattr(exc, "code", "xlsx_read"), "message": str(exc)})
        return PreparationResult(report, [])


def write_preparation(result, output_directory):
    require(result.report.get("scientific_release") is False and result.report.get("interval_position_verified") is False,
            "release", "This diagnostic writer cannot release or assign factors to intervals.")
    directory = Path(output_directory)
    directory.mkdir(parents=True, exist_ok=False)
    report = dict(result.report)
    if report["preparation_completed"]:
        target = directory / "ggc_source_labels_unreleased.csv"
        with target.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(result.rows)
        report["output"] = {"path": target.name, "sha256": digest(target.read_bytes()), "rows": len(result.rows), "usable_as_model_input": False}
    with (directory / "preparation_report.json").open("x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xlsx", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--zone", required=True, choices=tuple(ZONES))
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        require(not args.output_dir.exists(), "output_exists", "Output directory exists; refusing to overwrite.")
        result = prepare_xlsx(args.xlsx, expected_source_sha256=args.sha256, expected_zone=args.zone)
        write_preparation(result, args.output_dir)
        print(json.dumps({k: result.report[k] for k in ("preparation_completed", "label_coverage_complete", "factor_values_complete", "scientific_release")}, ensure_ascii=False))
        return 0 if result.report["preparation_completed"] else 2
    except (OSError, AuditError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
