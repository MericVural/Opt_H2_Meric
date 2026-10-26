"""SYNTHETIC XLSX FIXTURES ONLY: software contract checks, no scientific data.

The 28-column names and Dictionary definitions follow the inspected GGC export.
All timestamps, factors, and workbook contents below are artificial test inputs.
No solver, scientific model, provider request, or installation is performed.
"""
from contextlib import redirect_stderr, redirect_stdout
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import shutil
import struct
import sys
import unittest
from unittest.mock import patch
import uuid
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prepare_ggc_emission_factors as adapter


NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("", NS)
HEADERS = (
    "timestamp_utc", "bidding_zone_code", "electricity_flow", "emission_type",
    "biomass", "brown_coal_lignite", "coal_derived_gas", "natural_gas", "hard_coal",
    "oil", "oil_shale", "peat", "geothermal", "hydro_pumped_storage",
    "hydro_run_of_river", "hydro_reservoir", "marine_energy", "nuclear",
    "other_renewables", "solar", "waste", "offshore_wind", "onshore_wind",
    "other_sources", "total_ghg_emission_intensity", "unit", "aggregation_level",
    "last_updated",
)
COMPONENT_DEFINITIONS = (
    "biomass generation", "brown coal or lignite generation", "coal-derived gas generation",
    "natural gas generation", "hard coal generation", "oil generation", "oil shale generation",
    "peat generation", "geothermal generation", "hydro pumped-storage generation",
    "hydro run-of-river generation", "hydro reservoir generation", "marine energy generation",
    "nuclear generation", "other renewable generation", "solar generation", "waste-based generation",
    "offshore wind generation", "onshore wind generation", "sources not listed separately",
)
DATE_FORMAT = 'yyyy-mm-dd"T"hh:mm:ss"Z"'
GROUPS = (("Consumption", "Lifecycle"), ("Consumption", "Operational"),
          ("Production", "Lifecycle"), ("Production", "Operational"))


def q(tag):
    return "{" + NS + "}" + tag


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def column(number):
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def cell(row, number, value, *, numeric=False):
    c = ET.SubElement(row, q("c"), {"r": column(number) + row.attrib["r"]})
    if value is None:
        return c
    if numeric:
        ET.SubElement(c, q("v")).text = str(value)
    else:
        c.set("t", "inlineStr")
        ET.SubElement(ET.SubElement(c, q("is")), q("t")).text = str(value)
    return c


def text(c):
    return "".join(c.itertext())


def serial(stamp, epoch=datetime(1899, 12, 30, tzinfo=timezone.utc)):
    delta = stamp - epoch
    seconds = Decimal(delta.days * 86400 + delta.seconds) + Decimal(delta.microseconds) / 1000000
    return format(seconds / Decimal(86400), ".20f")


def dictionary_rows():
    rows = [
        ["timestamp_utc", "Timestamp of the measurement interval in Coordinated Universal Time.", "UTC", "datetime", DATE_FORMAT],
        ["bidding_zone_code", "ENTSO-E bidding zone code.", "", "string", "text"],
        ["electricity_flow", "Power flow perspective used to compute values (Production or Consumption).", "", "string", "text"],
        ["emission_type", "Emission accounting scope used in the calculation (Operational or Lifecycle).", "", "string", "text"],
    ]
    rows += [[name, "Electricity or emissions attributed to " + definition + ".", "gCO2eqPerkWh", "number", "0,0000"]
             for name, definition in zip(HEADERS[4:24], COMPONENT_DEFINITIONS)]
    rows += [
        ["total_ghg_emission_intensity", "Sum of all source columns for the row; empty when any source value is missing or the intensity is estimated.", "gCO2eqPerkWh", "number", "0,0000"],
        ["unit", "Measurement unit used for numeric values in the row.", "", "string", "text"],
        ["aggregation_level", "Temporal aggregation level of the measurement.", "", "string", "text"],
        ["last_updated", "Timestamp when the row was last calculated by the source service.", "UTC", "datetime", DATE_FORMAT],
    ]
    return rows


class GgcPreparationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parent / ("synthetic_ggc_fixture_" + uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(self.cleanup_fixture)
        self.start = datetime(2023, 12, 31, 23, tzinfo=timezone.utc)
        self.target = tuple(self.start + timedelta(hours=i) for i in range(3))
        self.target_patch = patch("prepare_ggc_emission_factors.approved_target_index", return_value=self.target)
        self.target_patch.start()
        self.addCleanup(self.target_patch.stop)

    def cleanup_fixture(self):
        resolved = self.root.resolve()
        allowed = Path(__file__).resolve().parent.resolve()
        if resolved.parent != allowed or not resolved.name.startswith("synthetic_ggc_fixture_"):
            raise AssertionError("Fixture cleanup target escaped its explicit staging test directory.")
        shutil.rmtree(resolved)

    def fixture(self, *, labels=None, zone="DE_LU", edit=None, date1904=False, groups=GROUPS):
        labels = list(self.target if labels is None else labels)
        sheets = {}
        for name in ("Data", "Dictionary", "Metadata"):
            sheets[name] = ET.Element(q("worksheet"))
            ET.SubElement(sheets[name], q("sheetData"))
        data = sheets["Data"][0]
        header = ET.SubElement(data, q("row"), {"r": "1"})
        for n, value in enumerate(HEADERS, 1):
            cell(header, n, value)
        epoch = datetime(1904, 1, 1, tzinfo=timezone.utc) if date1904 else datetime(1899, 12, 30, tzinfo=timezone.utc)
        for stamp in labels:
            for mix, scope in groups:
                row = ET.SubElement(data, q("row"), {"r": str(len(data) + 1)})
                values = [serial(stamp, epoch), zone, mix, scope] + ["2.5000"] + ["0"] * 19
                values += ["2.5000", "gCO2eqPerkWh", "Hourly", serial(self.start, epoch)]
                for n, value in enumerate(values, 1):
                    cell(row, n, value, numeric=n == 1 or 5 <= n <= 25 or n == 28)
        dictionary = sheets["Dictionary"][0]
        for values in [["field_name", "definition", "unit", "data_type", "format"]] + dictionary_rows():
            row = ET.SubElement(dictionary, q("row"), {"r": str(len(dictionary) + 1)})
            for n, value in enumerate(values, 1):
                cell(row, n, value)
        metadata_values = [
            ("dataset", "GHG_Emission_Intensity"), ("generated_utc", "2026-10-17T20:31:54Z"),
            ("period_start_utc", min(labels).strftime("%Y-%m-%dT%H:%M:%SZ")),
            ("period_end_utc", (max(labels) + timedelta(minutes=59, seconds=59)).strftime("%Y-%m-%dT%H:%M:%SZ")),
            ("latest_data_update_utc", "2026-07-24T00:22:36Z"), ("row_count", str(len(labels) * len(groups))),
            ("bidding_zone", zone), ("electricity_flow", ", ".join(dict.fromkeys(g[0] for g in groups))),
            ("emission_type", ", ".join(dict.fromkeys(g[1] for g in groups))), ("aggregation_level", "Hourly"),
            ("unit", "gCO2eqPerkWh"), ("numeric_format", "0,0000"),
            ("rounding_rule", "4 decimals, midpoint away from zero"), ("timestamp_timezone", "UTC"),
        ]
        metadata = sheets["Metadata"][0]
        for values in [("property", "value")] + metadata_values:
            row = ET.SubElement(metadata, q("row"), {"r": str(len(metadata) + 1)})
            for n, value in enumerate(values, 1):
                cell(row, n, value)
        if edit:
            edit(sheets)
        workbook = ET.Element(q("workbook"), {"xmlns:r": REL})
        if date1904:
            ET.SubElement(workbook, q("workbookPr"), {"date1904": "1"})
        listing = ET.SubElement(workbook, q("sheets"))
        relationships = ET.Element("Relationships", {"xmlns": PKG})
        for n, name in enumerate(sheets, 1):
            ET.SubElement(listing, q("sheet"), {"name": name, "sheetId": str(n), "r:id": "rId" + str(n)})
            ET.SubElement(relationships, "Relationship", {"Id": "rId" + str(n), "Type": REL + "/worksheet", "Target": "worksheets/sheet" + str(n) + ".xml"})
        path = self.root / ("SYNTHETIC_NOT_PROVIDER_" + uuid.uuid4().hex + ".xlsx")
        with zipfile.ZipFile(path, "x") as archive:
            archive.writestr("xl/workbook.xml", ET.tostring(workbook))
            archive.writestr("xl/_rels/workbook.xml.rels", ET.tostring(relationships))
            for n, sheet in enumerate(sheets.values(), 1):
                archive.writestr("xl/worksheets/sheet" + str(n) + ".xml", ET.tostring(sheet))
        return path

    @staticmethod
    def set_metadata(sheets, key, value):
        for row in sheets["Metadata"][0][1:]:
            if text(row[0]) == key:
                row[1].find(q("is") + "/" + q("t")).text = value
                return
        raise AssertionError("Synthetic metadata key absent: " + key)

    @staticmethod
    def set_value(c, value, *, kind=None, formula=False):
        c.clear()
        # Caller restores cell reference from its known coordinate.
        if kind:
            c.set("t", kind)
        if formula:
            ET.SubElement(c, q("f")).text = "SUM(E3:X3)"
        if value is not None:
            ET.SubElement(c, q("v")).text = value

    def check(self, source, *, expected_zone="DE_LU", expected_hash=None):
        return adapter.prepare_xlsx(source, expected_source_sha256=expected_hash or digest(source), expected_zone=expected_zone)

    def assert_not_released(self, result):
        self.assertIs(result.report["scientific_release"], False)
        self.assertIs(result.report["interval_position_verified"], False)
        self.assertTrue(result.report["release_blockers"])
        for blocker in result.report["release_blockers"]:
            self.assertTrue(blocker["code"])
            self.assertTrue(blocker["message"])

    def assert_failed(self, result):
        self.assert_not_released(result)
        self.assertIs(result.report["preparation_completed"], False)
        self.assertEqual(result.rows, [])
        self.assertTrue(result.report["error"]["code"])
        self.assertTrue(result.report["error"]["message"])

    def test_complete_synthetic_labels_preserve_raw_cells_without_release(self):
        source = self.fixture()
        result = self.check(source)
        self.assert_not_released(result)
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], True)
        self.assertIs(result.report["factor_values_complete"], True)
        self.assertEqual(len(result.rows), 3)
        first = result.rows[0]
        self.assertEqual(first["source_utc_label"], "2023-12-31T23:00:00Z")
        self.assertEqual(first["zone"], "DE_LU")
        self.assertEqual((first["mix"], first["scope"]), ("Consumption", "Operational"))
        self.assertEqual(Decimal(first["factor_kg_co2e_per_mwh"]), Decimal("2.5"))
        self.assertEqual(first["source_factor_raw"], "2.5000")
        self.assertEqual(first["source_timestamp_excel_serial"], serial(self.start))
        self.assertEqual(first["source_row"], 3)
        self.assertEqual(first["source_cell"], "Data!Y3")
        self.assertTrue(all(row["quality_status"] == "NotReported" for row in result.rows))

    def test_es_rows_are_selected_with_explicit_expected_zone(self):
        result = self.check(self.fixture(zone="ES"), expected_zone="ES")
        self.assertIs(result.report["preparation_completed"], True)
        self.assertTrue(all(row["zone"] == "ES" for row in result.rows))
        self.assert_not_released(result)

    def test_wrong_source_hash_is_failed_before_any_rows(self):
        self.assert_failed(self.check(self.fixture(), expected_hash="0" * 64))

    def test_diagnostic_binds_original_adapter_calendar_and_output_bytes(self):
        source = self.fixture()
        source_before = source.read_bytes()
        result = self.check(source)
        self.assertIs(result.report["preparation_completed"], True)
        self.assertEqual(result.report["source"]["sha256"], digest(source))
        self.assertEqual(result.report["adapter_sha256"], digest(Path(adapter.__file__)))
        self.assertEqual(result.report["calendar_module_sha256"],
                         digest(Path(adapter.calendar_contract.__file__)))
        self.assertEqual(source.read_bytes(), source_before)
        self.assertIs(result.report["original_unchanged"], True)
        out = self.root / "byte_bound_output"
        adapter.write_preparation(result, out)
        report = json.loads((out / "preparation_report.json").read_text())
        self.assertEqual(report["output"]["sha256"], digest(out / "ggc_source_labels_unreleased.csv"))
        self.assertIs(report["output"]["usable_as_model_input"], False)

    def test_calendar_provenance_uses_actually_imported_module_file(self):
        source = self.fixture()
        imported_path = self.root / "SYNTHETIC_ALTERNATE_CALENDAR_BYTES.py"
        imported_path.write_bytes(b"# SYNTHETIC provenance sentinel only; never executed.\n")
        with patch.object(adapter.calendar_contract, "__file__", str(imported_path)):
            result = self.check(source)
        self.assertIs(result.report["preparation_completed"], True)
        self.assertEqual(result.report["calendar_module_path"], str(imported_path.resolve()))
        self.assertEqual(result.report["calendar_module_sha256"], digest(imported_path))
        self.assertNotEqual(result.report["calendar_module_sha256"],
                            digest(Path(adapter.__file__).with_name("dynamic_emission_factors.py")))

    def test_metadata_contract_mismatches_are_structural_failures(self):
        cases = {"dataset": "SYNTHETIC_WRONG", "bidding_zone": "ES", "unit": "kgCO2PerkWh",
                 "aggregation_level": "Daily", "row_count": "13", "timestamp_timezone": "Europe/Berlin",
                 "period_start_utc": "2023-12-31T22:00:00Z", "period_end_utc": "2024-01-01T02:59:59Z"}
        for key, value in cases.items():
            with self.subTest(key=key):
                self.assert_failed(self.check(self.fixture(edit=lambda s: self.set_metadata(s, key, value))))

    def test_duplicate_header_metadata_dictionary_and_cell_are_rejected(self):
        def duplicate_header(s):
            s["Data"][0][0][1].find(q("is") + "/" + q("t")).text = HEADERS[0]
        def duplicate_metadata(s):
            row = ET.fromstring(ET.tostring(s["Metadata"][0][1]))
            row.set("r", "17")
            s["Metadata"][0].append(row)
        def duplicate_dictionary(s):
            row = ET.fromstring(ET.tostring(s["Dictionary"][0][1]))
            row.set("r", "30")
            s["Dictionary"][0].append(row)
        def duplicate_cell(s):
            row = s["Data"][0][2]
            row.append(ET.fromstring(ET.tostring(row[24])))
        for edit in (duplicate_header, duplicate_metadata, duplicate_dictionary, duplicate_cell):
            with self.subTest(defect=edit.__name__):
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_incomplete_data_header_and_dictionary_are_rejected(self):
        for name in ("Data", "Dictionary"):
            with self.subTest(sheet=name):
                def edit(s):
                    if name == "Data":
                        s[name][0][0].remove(s[name][0][0][-1])
                    else:
                        s[name][0].remove(s[name][0][-1])
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_dictionary_unit_type_and_timestamp_format_mismatches_are_rejected(self):
        for field, n, value in (("total_ghg_emission_intensity", 2, "kgCO2PerkWh"),
                                ("biomass", 3, "string"),
                                ("timestamp_utc", 2, "Europe/Berlin"),
                                ("timestamp_utc", 4, "yyyy-mm-dd hh:mm")):
            with self.subTest(field=field, column=n):
                def edit(s):
                    for row in s["Dictionary"][0][1:]:
                        if text(row[0]) == field:
                            row[n].find(q("is") + "/" + q("t")).text = value
                            return
                    raise AssertionError("Synthetic Dictionary field not found")
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_row_zone_mix_scope_unit_hourly_mismatches_are_rejected(self):
        for number, value in ((1, "ES"), (2, "UnsupportedMix"), (3, "UnsupportedScope"),
                              (25, "kgCO2PerkWh"), (26, "Daily")):
            with self.subTest(column=HEADERS[number]):
                def edit(s):
                    c = s["Data"][0][2][number]
                    c.find(q("is") + "/" + q("t")).text = value
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_invalid_nonselected_group_is_not_hidden_by_consumption_operational_selection(self):
        for row_number in (1, 3, 4):
            with self.subTest(source_data_row_index=row_number):
                def edit(s):
                    c = s["Data"][0][row_number][24]
                    c.find(q("v")).text = "-1"
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_selected_subset_export_with_truthful_metadata_is_supported(self):
        result = self.check(self.fixture(groups=(("Consumption", "Operational"),)))
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], True)
        self.assertEqual(len(result.rows), 3)
        self.assert_not_released(result)

    def test_missing_total_is_not_zero_or_reconstructed_from_complete_components(self):
        def edit(s):
            c = s["Data"][0][2][24]
            c.remove(c.find(q("v")))
        result = self.check(self.fixture(edit=edit))
        self.assert_not_released(result)
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], True)
        self.assertIs(result.report["factor_values_complete"], False)
        self.assertIsNone(result.rows[0]["factor_kg_co2e_per_mwh"])
        out = self.root / "unreleased_missing"
        adapter.write_preparation(result, out)
        with (out / "ggc_source_labels_unreleased.csv").open(encoding="utf-8-sig", newline="") as stream:
            saved = list(csv.DictReader(stream))
        self.assertEqual(saved[0]["factor_kg_co2e_per_mwh"], "")
        self.assertEqual(saved[0]["quality_status"], "NotReported")

    def test_formula_total_is_rejected_even_when_cached(self):
        for cache in (None, "2.5000"):
            with self.subTest(cache=cache):
                def edit(s):
                    c = s["Data"][0][2][24]
                    self.set_value(c, cache, formula=True)
                    c.set("r", "Y3")
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_nonfinite_negative_boolean_and_wrong_type_totals_are_rejected(self):
        for value, kind in (("NaN", None), ("INF", None), ("-1", None),
                            ("1", "b"), ("2.5000", "str"), ("#VALUE!", "e")):
            with self.subTest(value=value, kind=kind):
                def edit(s):
                    c = s["Data"][0][2][24]
                    self.set_value(c, value, kind=kind)
                    c.set("r", "Y3")
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_encrypted_or_unsupported_compression_zip_parts_fail_without_traceback(self):
        for defect in ("encrypted", "unsupported_compression"):
            with self.subTest(defect=defect):
                source = self.fixture()
                raw = bytearray(source.read_bytes())
                end = raw.rfind(b"PK\x05\x06")
                self.assertGreaterEqual(end, 0)
                central = struct.unpack_from("<I", raw, end + 16)[0]
                self.assertEqual(raw[central:central + 4], b"PK\x01\x02")
                local = struct.unpack_from("<I", raw, central + 42)[0]
                self.assertEqual(raw[local:local + 4], b"PK\x03\x04")
                if defect == "encrypted":
                    for offset in (local + 6, central + 8):
                        flags = struct.unpack_from("<H", raw, offset)[0]
                        struct.pack_into("<H", raw, offset, flags | 1)
                else:
                    # Method 99 is not an allowed stored/deflated XLSX part.
                    for offset in (local + 8, central + 10):
                        struct.pack_into("<H", raw, offset, 99)
                source.write_bytes(raw)
                self.assert_failed(self.check(source))

    def test_numeric_lexemes_require_ascii_digits_without_python_decimal_extensions(self):
        for value in ("1_2", "１２", "١٢", "1e_2", "1,2"):
            with self.subTest(value=value):
                def edit(s):
                    s["Data"][0][2][24].find(q("v")).text = value
                self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_last_updated_outside_datetime_range_fails_cleanly(self):
        def edit(s):
            s["Data"][0][2][27].find(q("v")).text = "1e308"
        self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_last_updated_accepts_legitimate_millisecond_fractions(self):
        for milliseconds in (665, 677):
            with self.subTest(milliseconds=milliseconds):
                def edit(s):
                    stamp = self.start + timedelta(milliseconds=milliseconds)
                    for row in s["Data"][0][1:]:
                        row[27].find(q("v")).text = serial(stamp)
                result = self.check(self.fixture(edit=edit))
                self.assertIs(result.report["preparation_completed"], True)
                self.assertIs(result.report["label_coverage_complete"], True)
                self.assertIs(result.report["factor_values_complete"], True)
                self.assert_not_released(result)

    def test_1904_epoch_is_decoded_to_the_same_exact_utc_labels(self):
        result = self.check(self.fixture(date1904=True))
        self.assert_not_released(result)
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], True)
        self.assertEqual([r["source_utc_label"] for r in result.rows],
                         [s.strftime("%Y-%m-%dT%H:%M:%SZ") for s in self.target])

    def test_submicrosecond_serial_residue_is_rounded_at_dictionary_second_precision(self):
        def edit(s):
            for row in s["Data"][0][1:]:
                c = row[0].find(q("v"))
                c.text = str(Decimal(c.text) + Decimal("0.0000002") / 86400)
        result = self.check(self.fixture(edit=edit))
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], True)
        self.assertEqual(result.rows[0]["source_utc_label"], "2023-12-31T23:00:00Z")

    def test_serial_residue_above_one_microsecond_is_rejected(self):
        def edit(s):
            c = s["Data"][0][2][0].find(q("v"))
            c.text = str(Decimal(c.text) + Decimal("0.000002") / 86400)
        self.assert_failed(self.check(self.fixture(edit=edit)))

    def test_off_hour_timestamps_are_not_shifted_into_hourly_grid(self):
        labels = [s + timedelta(minutes=30) for s in self.target]
        self.assert_failed(self.check(self.fixture(labels=labels)))

    def test_missing_target_label_is_not_filled(self):
        result = self.check(self.fixture(labels=self.target[:-1]))
        self.assert_not_released(result)
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], False)
        self.assertEqual(len(result.rows), 2)
        self.assertIn("missing_target_labels", result.report)
        self.assertIn("2024-01-01T01:00:00Z", result.report["missing_target_labels"])
        self.assertEqual([r["source_utc_label"] for r in result.rows],
                         [s.strftime("%Y-%m-%dT%H:%M:%SZ") for s in self.target[:-1]])

    def test_duplicate_unsorted_and_internally_gapped_source_groups_are_failed(self):
        for labels in ([self.target[0], self.target[0], self.target[2]],
                       [self.target[1], self.target[0], self.target[2]],
                       [self.target[0], self.target[2]]):
            with self.subTest(labels=labels):
                self.assert_failed(self.check(self.fixture(labels=labels)))

    def test_source_border_labels_do_not_shift_the_selected_target(self):
        labels = [self.start - timedelta(hours=1), *self.target, self.target[-1] + timedelta(hours=1)]
        result = self.check(self.fixture(labels=labels))
        self.assertIs(result.report["preparation_completed"], True)
        self.assertIs(result.report["label_coverage_complete"], True)
        self.assertEqual([r["source_utc_label"] for r in result.rows],
                         [s.strftime("%Y-%m-%dT%H:%M:%SZ") for s in self.target])

    def test_successful_diagnosis_writes_only_report_and_unreleased_csv(self):
        result = self.check(self.fixture())
        out = self.root / "unreleased_success"
        adapter.write_preparation(result, out)
        self.assertEqual({p.name for p in out.iterdir()},
                         {"preparation_report.json", "ggc_source_labels_unreleased.csv"})
        saved = json.loads((out / "preparation_report.json").read_text(encoding="utf-8"))
        self.assertIs(saved["scientific_release"], False)
        self.assertIs(saved["interval_position_verified"], False)

    def test_failed_preparation_writes_report_but_no_csv(self):
        result = self.check(self.fixture(), expected_hash="0" * 64)
        out = self.root / "failed_only_report"
        adapter.write_preparation(result, out)
        self.assertEqual({p.name for p in out.iterdir()}, {"preparation_report.json"})
        self.assertIs(json.loads((out / "preparation_report.json").read_text())["preparation_completed"], False)

    def test_existing_output_directory_and_file_are_never_overwritten(self):
        result = self.check(self.fixture())
        for make_directory in (True, False):
            with self.subTest(directory=make_directory):
                out = self.root / ("exists_dir" if make_directory else "exists_file")
                if make_directory:
                    out.mkdir()
                    marker = out / "keep.txt"
                    marker.write_bytes(b"SYNTHETIC_SENTINEL")
                else:
                    out.write_bytes(b"SYNTHETIC_SENTINEL")
                    marker = out
                with self.assertRaises((FileExistsError, ValueError, OSError)):
                    adapter.write_preparation(result, out)
                self.assertEqual(marker.read_bytes(), b"SYNTHETIC_SENTINEL")
                if make_directory:
                    self.assertEqual([p.name for p in out.iterdir()], ["keep.txt"])

    def test_cli_exit_zero_for_complete_diagnosis_and_two_for_structural_failure(self):
        source = self.fixture()
        for expected_hash, expected_exit in ((digest(source), 0), ("0" * 64, 2)):
            with self.subTest(exit_code=expected_exit):
                out = self.root / ("cli_" + str(expected_exit))
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    exit_code = adapter.main(["--xlsx", str(source), "--sha256", expected_hash,
                                              "--zone", "DE_LU", "--output-dir", str(out)])
                self.assertEqual(exit_code, expected_exit)
                self.assertTrue((out / "preparation_report.json").is_file())
                self.assertEqual((out / "ggc_source_labels_unreleased.csv").exists(), expected_exit == 0)


if __name__ == "__main__":
    unittest.main()
