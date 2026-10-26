"""Software-only calendar/provenance regression tests; no scientific data release.

All generated factors and source descriptions below are explicitly synthetic.
These tests never read or alter the research repository's original data.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import prepare_electricitymaps_emission_factors as adapter


SOURCE_HEADER = (
    "Datetime (UTC)", "Country", "Zone name", "Zone id",
    "Carbon intensity gCO₂eq/kWh (direct)",
    "Carbon intensity gCO₂eq/kWh (Life cycle)",
    "Carbon-free energy percentage (CFE%)",
    "Renewable energy percentage (RE%)", "Data source", "Data estimated",
    "Data estimation method",
)
UTC = timezone.utc
SOFTWARE_SNAPSHOT = "2026-02-10"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        return next(reader), list(reader)


def write_csv(path: Path, header: list[str] | tuple[str, ...], rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


class ElectricityMapsPreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.master_tmp = tempfile.TemporaryDirectory(prefix="em_software_only_master_", dir=Path.cwd())
        cls.master = Path(cls.master_tmp.name)
        for year in (2023, 2024):
            start = datetime(year, 1, 1, tzinfo=UTC)
            count = 8784 if year == 2024 else 8760
            rows = []
            for index in range(count):
                instant = start + timedelta(hours=index)
                rows.append([
                    instant.strftime("%Y-%m-%dT%H:%M:%S.000000"),
                    "Germany", "Germany", "DE", "140.94", "186.09",
                    "82.28", "80.62", "software-test-only.invalid", "false", "",
                ])
            # Distinct boundary factors independently expose one-hour/year shifts.
            if year == 2023:
                rows[-1][4] = "314.159"
            else:
                rows[0][4] = "202.401"
                rows[-2][4] = "271.828"
                rows[-1][4] = "999.999"
            path = cls.master / f"snapshots_{SOFTWARE_SNAPSHOT}_DE-{year}-hourly.csv"
            write_csv(path, SOURCE_HEADER, rows)
        target_start = datetime(2023, 12, 31, 23, tzinfo=UTC)
        write_csv(
            cls.master / "model_input.csv", ("timestamp",),
            [[(target_start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M:%SZ")]
             for i in range(8784)],
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.master_tmp.cleanup()

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="em_software_only_case_", dir=Path.cwd())
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for original in self.master.iterdir():
            shutil.copyfile(original, self.root / original.name)
        self.sources = [self.root / f"snapshots_{SOFTWARE_SNAPSHOT}_DE-{year}-hourly.csv"
                        for year in (2023, 2024)]
        self.model = self.root / "model_input.csv"
        self.zone = "DE"

    def prepare(self, **changes):
        arguments = dict(
            source_files=self.sources,
            expected_source_sha256={str(p.resolve()): digest(p) for p in self.sources},
            expected_zone=self.zone,
            model_input_path=self.model,
            expected_model_sha256=digest(self.model),
        )
        arguments.update(changes)
        return adapter.prepare_csvs(**arguments)

    def change_source(self, source: int, change) -> None:
        path = self.sources[source]
        header, rows = read_csv(path)
        change(header, rows)
        write_csv(path, header, rows)

    def assert_failed(self, result) -> None:
        self.assertFalse(result.report["preparation_completed"])
        self.assertFalse(result.report["scientific_release"])
        self.assertEqual(result.rows, [])

    def test_export_schema_is_the_inspected_eleven_column_schema(self):
        self.assertEqual(tuple(adapter.HEADER), SOURCE_HEADER)
        self.assertIn("interval_start_utc", adapter.FIELDS)
        self.assertIn("source_csv_sha256", adapter.FIELDS)

    def test_full_local_year_selects_boundary_hour_and_excludes_next_year_hour(self):
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertTrue(result.report["label_coverage_complete"])
        self.assertTrue(result.report["factor_values_complete"])
        self.assertFalse(result.report["scientific_release"])
        self.assertEqual(result.report["target_interval_count"], 8784)
        self.assertEqual(result.report["selected_interval_count"], 8784)
        self.assertEqual(result.report["missing_target_intervals"], [])
        self.assertEqual(len(result.rows), 8784)
        first, second, last = result.rows[0], result.rows[1], result.rows[-1]
        self.assertEqual(first["interval_start_utc"], "2023-12-31T23:00:00Z")
        self.assertEqual(first["interval_end_utc"], "2024-01-01T00:00:00Z")
        self.assertEqual(last["interval_start_utc"], "2024-12-31T22:00:00Z")
        self.assertEqual(last["interval_end_utc"], "2024-12-31T23:00:00Z")
        self.assertEqual(Decimal(str(first["factor_kg_co2e_per_mwh"])), Decimal("314.159"))
        self.assertEqual(Decimal(str(second["factor_kg_co2e_per_mwh"])), Decimal("202.401"))
        self.assertEqual(Decimal(str(last["factor_kg_co2e_per_mwh"])), Decimal("271.828"))
        self.assertEqual(int(first["source_csv_row"]), 8761)
        self.assertEqual(int(second["source_csv_row"]), 2)
        self.assertEqual(int(last["source_csv_row"]), 8784)
        self.assertEqual(Path(first["source_csv_file"]), self.sources[0].resolve())
        self.assertEqual(first["source_csv_sha256"], digest(self.sources[0]))
        self.assertEqual(first["source_timestamp_raw"], "2023-12-31T23:00:00.000000")
        self.assertEqual(first["source_factor_raw"], "314.159")
        self.assertEqual(first["source_factor_column"], SOURCE_HEADER[4])
        self.assertEqual(first["source_data_source"], "software-test-only.invalid")
        self.assertEqual(result.report["quality_status_counts"], {"SourceNotEstimated": 8784, "SourceEstimated": 0})
        self.assertEqual(first["zone"], "DE")
        self.assertEqual(first["mix"], "Consumption")
        self.assertEqual(first["scope"], "Operational")

    def test_source_file_order_does_not_change_interval_order(self):
        result = self.prepare(source_files=list(reversed(self.sources)))
        self.assertTrue(result.report["preparation_completed"])
        self.assertEqual(result.rows[0]["interval_start_utc"], "2023-12-31T23:00:00Z")
        self.assertEqual(result.rows[-1]["interval_start_utc"], "2024-12-31T22:00:00Z")

    def test_spanish_zone_uses_same_utc_calendar(self):
        for i, path in enumerate(self.sources):
            header, rows = read_csv(path)
            for row in rows:
                row[1:4] = ["Spain", "Spain", "ES"]
            replacement = path.with_name(path.name.replace("_DE-", "_ES-"))
            write_csv(replacement, header, rows)
            self.sources[i] = replacement
        self.zone = "ES"
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertEqual(len(result.rows), 8784)
        self.assertTrue(all(row["zone"] == "ES" for row in result.rows))

    def test_direct_zero_is_preserved_as_real_zero(self):
        self.change_source(0, lambda _h, rows: rows[-1].__setitem__(4, "0"))
        result = self.prepare()
        self.assertTrue(result.report["factor_values_complete"])
        self.assertEqual(Decimal(str(result.rows[0]["factor_kg_co2e_per_mwh"])), Decimal(0))
        self.assertEqual(result.rows[0]["source_factor_raw"], "0")

    def test_selected_missing_direct_factor_is_not_filled_with_zero(self):
        self.change_source(0, lambda _h, rows: rows[-1].__setitem__(4, ""))
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertTrue(result.report["label_coverage_complete"])
        self.assertFalse(result.report["factor_values_complete"])
        self.assertIsNone(result.rows[0]["factor_kg_co2e_per_mwh"])
        self.assertEqual(result.rows[0]["source_factor_raw"], "")
        self.assertFalse(result.report["scientific_release"])

    def test_nonselected_missing_direct_factor_does_not_create_target_gap(self):
        self.change_source(0, lambda _h, rows: rows[0].__setitem__(4, ""))
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertTrue(result.report["factor_values_complete"])

    def test_missing_lifecycle_value_does_not_replace_operational_factor(self):
        self.change_source(0, lambda _h, rows: rows[-1].__setitem__(5, ""))
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertTrue(result.report["factor_values_complete"])
        self.assertEqual(result.rows[0]["source_factor_column"], SOURCE_HEADER[4])
        self.assertEqual(Decimal(str(result.rows[0]["factor_kg_co2e_per_mwh"])), Decimal("314.159"))

    def test_negative_nonfinite_or_nonnumeric_factors_fail_in_either_factor_column(self):
        for column, value in ((4, "-0.1"), (4, "NaN"), (4, "Infinity"),
                              (5, "-1"), (5, "-Infinity"), (5, "not-a-number")):
            with self.subTest(column=column, value=value):
                original = self.sources[0].read_bytes()
                self.change_source(0, lambda _h, rows: rows[0].__setitem__(column, value))
                self.assert_failed(self.prepare())
                self.sources[0].write_bytes(original)

    def test_hash_binding_rejects_modified_source(self):
        original_hashes = {str(p.resolve()): digest(p) for p in self.sources}
        self.change_source(0, lambda _h, rows: rows[-1].__setitem__(4, "123"))
        self.assert_failed(self.prepare(expected_source_sha256=original_hashes))

    def test_hash_binding_rejects_wrong_model_hash(self):
        self.assert_failed(self.prepare(expected_model_sha256="0" * 64))

    def test_missing_expected_source_hash_is_not_implicitly_trusted(self):
        self.assert_failed(self.prepare(expected_source_sha256={
            str(self.sources[0].resolve()): digest(self.sources[0]),
        }))

    def test_path_keys_for_hash_mapping_are_accepted(self):
        result = self.prepare(expected_source_sha256={p.resolve(): digest(p) for p in self.sources})
        self.assertTrue(result.report["preparation_completed"])

    def test_duplicate_timestamp_fails_even_with_correct_source_hash(self):
        self.change_source(1, lambda _h, rows: rows[100].__setitem__(0, rows[99][0]))
        self.assert_failed(self.prepare())

    def test_removed_hour_fails_complete_source_year_check(self):
        self.change_source(1, lambda _h, rows: rows.pop(100))
        self.assert_failed(self.prepare())

    def test_source_ordering_error_is_not_silently_sorted_away(self):
        def swap(_header, rows):
            rows[100], rows[101] = rows[101], rows[100]
        self.change_source(1, swap)
        self.assert_failed(self.prepare())

    def test_both_source_years_are_required_once_each(self):
        for paths in ([self.sources[1]], [self.sources[1], self.sources[1]]):
            with self.subTest(paths=paths):
                self.assert_failed(self.prepare(source_files=paths))

    def test_mismatching_snapshot_identifiers_fail(self):
        renamed = self.sources[0].with_name(self.sources[0].name.replace(SOFTWARE_SNAPSHOT, "2026-02-11"))
        self.sources[0].rename(renamed)
        self.sources[0] = renamed
        self.assert_failed(self.prepare())

    def test_zone_mismatch_in_source_row_fails(self):
        self.change_source(1, lambda _h, rows: rows[1].__setitem__(3, "ES"))
        self.assert_failed(self.prepare())

    def test_unrecognised_filename_and_header_fail(self):
        original = self.sources[0]
        renamed = original.with_name("copied_source_2023.csv")
        original.rename(renamed)
        self.sources[0] = renamed
        self.assert_failed(self.prepare())
        renamed.rename(original)
        self.sources[0] = original
        self.change_source(0, lambda header, _r: header.__setitem__(4, "unknown factor"))
        self.assert_failed(self.prepare())

    def test_naive_zero_microseconds_and_explicit_utc_stamps_are_equivalent(self):
        def replace(_header, rows):
            rows[0][0] = "2024-01-01T00:00:00Z"
            rows[1][0] = "2024-01-01T01:00:00+00:00"
            rows[2][0] = "2024-01-01T02:00:00"
        self.change_source(1, replace)
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertEqual(result.rows[1]["interval_start_utc"], "2024-01-01T00:00:00Z")

    def test_non_utc_offset_and_subhour_precision_are_rejected(self):
        for timestamp in ("2024-01-01T01:00:00+01:00",
                          "2024-01-01T00:30:00", "2024-01-01T00:00:01",
                          "2024-01-01T00:00:00.000001"):
            with self.subTest(timestamp=timestamp):
                original = self.sources[1].read_bytes()
                self.change_source(1, lambda _h, rows: rows[0].__setitem__(0, timestamp))
                self.assert_failed(self.prepare())
                self.sources[1].write_bytes(original)

    def test_model_requires_explicit_utc_and_exact_local_year_calendar(self):
        original = self.model.read_bytes()
        for mutation in ("naive", "missing_hour", "duplicate"):
            with self.subTest(mutation=mutation):
                header, rows = read_csv(self.model)
                if mutation == "naive":
                    rows[0][0] = "2023-12-31T23:00:00"
                elif mutation == "missing_hour":
                    rows.pop(100)
                else:
                    rows[100][0] = rows[99][0]
                write_csv(self.model, header, rows)
                self.assert_failed(self.prepare())
                self.model.write_bytes(original)

    def test_selected_estimated_factor_keeps_method_and_blocks_release(self):
        def estimate(_header, rows):
            rows[-1][9] = "true"
            rows[-1][10] = "SOFTWARE_ONLY_SYNTHETIC_ESTIMATION"
        self.change_source(0, estimate)
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertTrue(result.report["factor_values_complete"])
        self.assertFalse(result.report["scientific_release"])
        self.assertEqual(result.rows[0]["quality_status"], "SourceEstimated")
        self.assertEqual(result.rows[0]["source_quality_estimated_raw"], "true")
        self.assertEqual(result.rows[0]["source_estimation_method"], "SOFTWARE_ONLY_SYNTHETIC_ESTIMATION")
        self.assertEqual(result.report["quality_status_counts"].get("SourceEstimated"), 1)
        if "release_blockers" in result.report:
            self.assertTrue(result.report["release_blockers"])

    def test_nonselected_estimated_row_is_not_counted_as_estimated_target(self):
        self.change_source(0, lambda _h, rows: rows[0].__setitem__(9, "true"))
        result = self.prepare()
        self.assertTrue(result.report["preparation_completed"])
        self.assertEqual(result.report["quality_status_counts"], {"SourceNotEstimated": 8784, "SourceEstimated": 0})

    def test_quality_flags_require_exact_provider_boolean_tokens(self):
        for flag in ("False", "TRUE", "0", "", "unknown"):
            with self.subTest(flag=flag):
                original = self.sources[0].read_bytes()
                self.change_source(0, lambda _h, rows: rows[0].__setitem__(9, flag))
                self.assert_failed(self.prepare())
                self.sources[0].write_bytes(original)

    def test_writer_preserves_row_provenance_and_never_releases(self):
        result = self.prepare()
        destination = self.root / "new_preparation"
        adapter.write_preparation(result, destination)
        report_file = destination / "preparation_report.json"
        csv_file = destination / "electricitymaps_factors_unreleased.csv"
        self.assertTrue(report_file.is_file())
        self.assertTrue(csv_file.is_file())
        report = json.loads(report_file.read_text(encoding="utf-8"))
        self.assertFalse(report["scientific_release"])
        with csv_file.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(tuple(reader.fieldnames), tuple(adapter.FIELDS))
            rows = list(reader)
        self.assertEqual(len(rows), 8784)
        self.assertEqual(rows[0]["source_csv_sha256"], digest(self.sources[0]))
        self.assertEqual(rows[0]["source_csv_row"], "8761")

    def test_failed_writer_creates_report_only(self):
        failed = self.prepare(expected_model_sha256="0" * 64)
        self.assert_failed(failed)
        destination = self.root / "failed_preparation"
        adapter.write_preparation(failed, destination)
        self.assertTrue((destination / "preparation_report.json").is_file())
        self.assertFalse((destination / "electricitymaps_factors_unreleased.csv").exists())

    def test_writer_refuses_existing_directory_without_modifying_contents(self):
        result = self.prepare()
        destination = self.root / "existing_directory"
        destination.mkdir()
        marker = destination / "existing.txt"
        marker.write_text("preserve-original", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            adapter.write_preparation(result, destination)
        self.assertEqual(marker.read_text(encoding="utf-8"), "preserve-original")
        self.assertEqual(list(destination.iterdir()), [marker])

    def test_writer_rejects_a_manually_forged_scientific_release(self):
        result = self.prepare()
        result.report["scientific_release"] = True
        destination = self.root / "forged_release"
        with self.assertRaises(ValueError):
            adapter.write_preparation(result, destination)
        self.assertFalse(destination.exists())

    def test_writer_rejects_changed_factor_or_provenance_before_export(self):
        for field, replacement in (("factor_kg_co2e_per_mwh", "999"), ("source_csv_row", 3)):
            with self.subTest(field=field):
                result = self.prepare()
                result.rows[0][field] = replacement
                destination = self.root / ("changed_row_" + field)
                with self.assertRaises(ValueError):
                    adapter.write_preparation(result, destination)
                self.assertFalse(destination.exists())

    def test_writer_rejects_source_changes_after_preparation(self):
        result = self.prepare()
        with self.sources[0].open("ab") as stream:
            stream.write(b"\n")
        destination = self.root / "changed_original"
        with self.assertRaises(ValueError):
            adapter.write_preparation(result, destination)
        self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
