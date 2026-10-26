"""Synthetic parsing fixtures only; no provider data or scientific values.

Run with standard-library unittest; no optimizer, model imports or installation.
"""
from contextlib import redirect_stderr, redirect_stdout
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import unittest
from unittest.mock import patch
import uuid
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dynamic_emission_factors import approved_target_index, audit_csv, main


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class DynamicFactorAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.start = datetime(2023, 12, 31, 23, tzinfo=timezone.utc)
        cls.timestamps = [cls.start + timedelta(hours=i) for i in range(8784)]

    def setUp(self):
        # Normal mkdir avoids Windows sandbox ACL problems with mkdtemp(mode=0700).
        self.root = Path(__file__).resolve().parent / ("synthetic_fixture_" + uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(self.cleanup_fixture)

    def cleanup_fixture(self):
        resolved = self.root.resolve()
        allowed = Path(__file__).resolve().parent
        if resolved.parent != allowed or not resolved.name.startswith("synthetic_fixture_"):
            raise AssertionError("Fixture cleanup target escaped the test directory.")
        shutil.rmtree(resolved)

    def fixture(self, *, rows=None, zone="DE_LU", unit="g_CO2e/kWh", quality=True,
                headers=None, change=None):
        if rows is None:
            rows = [[stamp.isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
        if not quality:
            rows = [row[:2] for row in rows]
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, delimiter=";", lineterminator="\n")
        writer.writerow(headers or (["time", "factor", "status"] if quality else ["time", "factor"]))
        writer.writerows(rows)
        raw = buffer.getvalue().encode("utf-8-sig")
        source = self.root / "SYNTHETIC_TEST_FIXTURE.csv"
        source.write_bytes(raw)
        metadata = {
            "schema_version": "1.0", "source_csv_sha256": digest(raw),
            "source_references": ["SYNTHETIC TEST FIXTURE ONLY; not a scientific source"],
            "source_export": {"reference": "synthetic fixture receipt", "retrieved_at": "2026-10-17T12:34:56Z",
                              "csv_sha256": digest(raw)},
            "zone": zone, "site_timezone": "Europe/Berlin" if zone == "DE_LU" else "Europe/Madrid",
            "scope": "Operational", "mix": "Consumption", "unit": unit,
            "interval_semantics": "interval_start", "interval_minutes": 60,
            "interval_semantics_evidence": "Synthetic fixture specification: interval starts, [t,t+1h).",
            "timestamp_timezone_evidence": "Synthetic fixture specification: ISO offset is explicit.",
            "csv": {"delimiter": ";", "encoding": "utf-8-sig",
                    "columns": {"timestamp": "time", "factor": "factor", "quality_status": "status" if quality else None}},
            "quality_status_mapping": {value: value for value in ("Actual", "Estimated", "NotReported", "Unrecognized")},
        }
        if change:
            change(metadata)
        meta = self.root / "SYNTHETIC_TEST_FIXTURE.metadata.json"
        meta.write_text(json.dumps(metadata), encoding="utf-8")
        return source, meta, digest(meta.read_bytes())

    def check(self, fixture):
        source, meta, expected = fixture
        return audit_csv(source, meta, expected_metadata_sha256=expected)

    def assert_failed(self, result, code):
        self.assertEqual(result.report["audit_status"], "failed")
        self.assertFalse(result.report["software_audit_passed"])
        self.assertFalse(result.report["scientific_release"])
        self.assertEqual(result.rows, [])
        self.assertEqual(result.report["issues"][0]["code"], code)

    def test_exact_local_calendar_leap_day_and_dst_for_both_zones(self):
        for zone, local_zone in (("DE_LU", "Europe/Berlin"), ("ES", "Europe/Madrid")):
            with self.subTest(zone=zone):
                target = approved_target_index(zone)
                self.assertEqual(list(target), self.timestamps)
                self.assertEqual(len(target), 8784)
                self.assertEqual(target[-1], datetime(2024, 12, 31, 22, tzinfo=timezone.utc))
                local = [stamp.astimezone(ZoneInfo(local_zone)) for stamp in target]
                self.assertEqual(local[0].isoformat(), "2024-01-01T00:00:00+01:00")
                self.assertEqual(sum((s.month, s.day) == (2, 29) for s in local), 24)
                self.assertEqual(sum((s.month, s.day) == (3, 31) for s in local), 23)
                self.assertEqual(sum((s.month, s.day) == (10, 27) for s in local), 25)
                result = self.check(self.fixture(zone=zone))
                self.assertTrue(result.report["software_audit_passed"])
                self.assertEqual(result.report["target"]["end_utc_exclusive"], "2024-12-31T23:00:00Z")

    def test_pure_utc_year_with_same_8784_rows_is_rejected(self):
        start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        rows = [[(start + timedelta(hours=i)).isoformat(), "2.5", "Actual"] for i in range(8784)]
        self.assert_failed(self.check(self.fixture(rows=rows)), "target_coverage")

    def test_offset_timestamps_preserve_distinct_dst_hours(self):
        rows = [[stamp.astimezone(ZoneInfo("Europe/Berlin")).isoformat(), "2.5", "Actual"]
                for stamp in self.timestamps]
        result = self.check(self.fixture(rows=rows))
        self.assertTrue(result.report["software_audit_passed"])
        self.assertEqual(result.rows[0]["timestamp"], "2023-12-31T23:00:00Z")
        self.assertEqual(result.rows[0]["source_timestamp"], "2024-01-01T00:00:00+01:00")

    def test_original_padding_is_counted_separately_and_not_exported(self):
        rows = [[(self.start - timedelta(hours=1)).isoformat(), "2.5", "Estimated"]]
        rows += [[stamp.isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
        rows += [[(self.timestamps[-1] + timedelta(hours=1)).isoformat(), "2.5", "future-status"]]
        result = self.check(self.fixture(rows=rows))
        self.assertTrue(result.report["software_audit_passed"])
        self.assertEqual(len(result.rows), 8784)
        self.assertEqual(result.report["selection"], {"target_rows": 8784, "excluded_before_target": 1, "excluded_after_target": 1})
        self.assertEqual(result.report["source_quality_status_counts"]["Estimated"], 1)
        self.assertEqual(result.report["source_quality_status_counts"]["Unrecognized"], 1)
        self.assertEqual(result.report["quality_status_counts"]["Actual"], 8784)
        self.assertEqual(result.report["quality_status_counts"]["Estimated"], 0)

    def test_naive_timestamp_is_not_silently_assumed_utc(self):
        rows = [[stamp.isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
        rows[0][0] = rows[0][0].replace("+00:00", "")
        self.assert_failed(self.check(self.fixture(rows=rows)), "timestamp_offset")

    def test_half_hour_grid_is_rejected(self):
        rows = [[(stamp + timedelta(minutes=30)).isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
        self.assert_failed(self.check(self.fixture(rows=rows)), "hour_alignment")

    def test_utc_conversion_overflow_is_a_failed_audit(self):
        for stamp in ("0001-01-01T00:00:00+01:00", "9999-12-31T23:00:00-01:00"):
            with self.subTest(stamp=stamp):
                rows = [[stamp, "2.5", "Actual"]]
                self.assert_failed(self.check(self.fixture(rows=rows)), "timestamp")

    def test_invalid_export_offset_minutes_and_overflow_are_rejected(self):
        for stamp in ("2026-10-17T12:00:00+00:99", "0001-01-01T00:00:00+01:00",
                      "9999-12-31T23:00:00-01:00"):
            with self.subTest(stamp=stamp):
                fixture = self.fixture(change=lambda m: m["source_export"].update(retrieved_at=stamp))
                self.assert_failed(self.check(fixture), "source_export")

    def test_unavailable_timezone_data_is_reported_without_fallback(self):
        fixture = self.fixture()
        with patch("dynamic_emission_factors.ZoneInfo", side_effect=ZoneInfoNotFoundError("fixture")):
            self.assert_failed(self.check(fixture), "timezone_data")

    def test_gap_duplicate_and_unsorted_rows_are_rejected(self):
        for defect, expected in (("gap", "timestamp_gap"), ("duplicate", "timestamp_order"), ("unsorted", "timestamp_order")):
            with self.subTest(defect=defect):
                rows = [[stamp.isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
                if defect == "gap":
                    rows.pop(100)
                elif defect == "duplicate":
                    rows.insert(100, rows[100].copy())
                else:
                    rows[0], rows[1] = rows[1], rows[0]
                self.assert_failed(self.check(self.fixture(rows=rows)), expected)

    def test_declared_interval_end_is_not_shifted(self):
        fixture = self.fixture(change=lambda m: m.update(interval_semantics="interval_end"))
        self.assert_failed(self.check(fixture), "interval_semantics")

    def test_time_evidence_is_required(self):
        for field in ("interval_semantics_evidence", "timestamp_timezone_evidence"):
            with self.subTest(field=field):
                self.assert_failed(self.check(self.fixture(change=lambda m: m.pop(field))), "time_evidence")

    def test_units_have_explicit_scales(self):
        for unit, expected in (("g_CO2e/kWh", 2.5), ("kg_CO2e/MWh", 2.5), ("kg_CO2e/kWh", 2500)):
            with self.subTest(unit=unit):
                result = self.check(self.fixture(unit=unit))
                self.assertTrue(result.report["software_audit_passed"])
                self.assertEqual(result.rows[0]["factor_kg_co2e_per_mwh"], expected)
                self.assertEqual(result.rows[0]["source_factor"], "2.5")

    def test_unknown_unit_and_other_gas_basis_are_rejected(self):
        for unit in ("g_CO2/kWh", "kg_CO2/MWh", "unknown", "kg_CH4/MWh"):
            with self.subTest(unit=unit):
                self.assert_failed(self.check(self.fixture(unit=unit)), "unit")

    def test_nonfinite_negative_and_boolean_factors_are_rejected(self):
        for value, code in (("nan", "factor_range"), ("inf", "factor_range"), ("-0.1", "factor_range"),
                            ("true", "factor_numeric"), ("False", "factor_numeric"), ("", "factor_numeric")):
            with self.subTest(value=value):
                rows = [[stamp.isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
                rows[10][1] = value
                self.assert_failed(self.check(self.fixture(rows=rows)), code)

    def test_conversion_overflow_is_rejected(self):
        rows = [[stamp.isoformat(), "1e308", "Actual"] for stamp in self.timestamps]
        self.assert_failed(self.check(self.fixture(rows=rows, unit="kg_CO2e/kWh")), "factor_range")

    def test_missing_status_is_not_actual(self):
        result = self.check(self.fixture(quality=False))
        self.assertTrue(result.report["software_audit_passed"])
        self.assertEqual(result.report["quality_status_counts"]["NotReported"], 8784)
        self.assertEqual(result.report["quality_status_counts"]["Actual"], 0)
        self.assertEqual(result.rows[0]["quality_status_raw"], "")
        self.assertIn("target_quality_NotReported", [b["code"] for b in result.report["release_blockers"]])

    def test_raw_quality_is_preserved_and_blockers_are_explicit(self):
        rows = [[stamp.isoformat(), "2.5", "Actual"] for stamp in self.timestamps]
        for index, label in enumerate(("Estimated", "", "  ", "future-status", "NotReported")):
            rows[index][2] = label
        result = self.check(self.fixture(rows=rows))
        self.assertTrue(result.report["software_audit_passed"])
        self.assertFalse(result.report["scientific_release"])
        self.assertEqual(result.rows[2]["quality_status_raw"], "  ")
        self.assertEqual(result.rows[3]["quality_status_raw"], "future-status")
        self.assertEqual(result.report["quality_status_counts"],
                         {"Actual": 8779, "Estimated": 1, "NotReported": 3, "Unrecognized": 1})
        blockers = {entry["code"] for entry in result.report["release_blockers"]}
        self.assertTrue({"target_quality_Estimated", "target_quality_NotReported", "target_quality_Unrecognized",
                         "method_and_provider_schema_unverified", "provider_original_data_unverified"} <= blockers)

    def test_raw_csv_hash_change_is_rejected(self):
        fixture = self.fixture()
        fixture[0].write_bytes(fixture[0].read_bytes() + b"\n")
        self.assert_failed(self.check(fixture), "csv_sha256")

    def test_metadata_has_independent_hash_binding(self):
        fixture = self.fixture()
        fixture[1].write_bytes(fixture[1].read_bytes() + b"\n")
        self.assert_failed(self.check(fixture), "metadata_sha256")

    def test_json_exponent_overflow_fails_before_factor_output(self):
        source, meta, _ = self.fixture()
        text = meta.read_text("utf-8")
        meta.write_text(text[:-1] + ', "extra": 1e999}', encoding="utf-8")
        fixture = source, meta, digest(meta.read_bytes())
        self.assert_failed(self.check(fixture), "metadata_json")
        output = self.root / "nonfinite-json-audit"
        self.assertEqual(self.cli(fixture, output), 1)
        self.assertEqual({p.name for p in output.iterdir()}, {"audit_report.json"})

    def test_raw_duplicate_csv_headers_are_rejected(self):
        self.assert_failed(self.check(self.fixture(headers=["time", "factor", "factor"])), "duplicate_header")

    def test_scope_zone_timezone_and_export_binding_are_checked(self):
        changes = (
            (lambda m: m.update(scope="Lifecycle"), "scope_mix"),
            (lambda m: m.update(mix="Production"), "scope_mix"),
            (lambda m: m.update(zone="DE"), "zone"),
            (lambda m: m.update(site_timezone="UTC"), "site_timezone"),
            (lambda m: m.update(source_references=[]), "source_references"),
            (lambda m: m["source_export"].update(csv_sha256="0" * 64), "source_export"),
            (lambda m: m["source_export"].update(retrieved_at="2026-10-17T12:00:00"), "source_export"),
        )
        for change, code in changes:
            with self.subTest(code=code):
                self.assert_failed(self.check(self.fixture(change=change)), code)

    def cli(self, fixture, output):
        source, meta, expected = fixture
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return main(["--csv", str(source), "--metadata", str(meta), "--metadata-sha256", expected,
                         "--output-dir", str(output)])

    def test_cli_writes_only_unreleased_factors_and_bound_report(self):
        fixture = self.fixture()
        original = [path.read_bytes() for path in fixture[:2]]
        output = self.root / "audit"
        self.assertEqual(self.cli(fixture, output), 0)
        self.assertEqual({p.name for p in output.iterdir()}, {"audit_report.json", "factors_unreleased.csv"})
        report = json.loads((output / "audit_report.json").read_text("utf-8"))
        self.assertFalse(report["scientific_release"])
        self.assertFalse(report["provider_original_schema_verified"])
        self.assertEqual(report["source"]["metadata_sha256"], fixture[2])
        script = Path(__file__).resolve().parents[1] / "dynamic_emission_factors.py"
        self.assertEqual(report["auditor"]["sha256"], digest(script.read_bytes()))
        self.assertEqual(report["output"]["sha256"], digest((output / "factors_unreleased.csv").read_bytes()))
        with (output / "factors_unreleased.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 8784)
        self.assertEqual(rows[0]["quality_status_raw"], "Actual")
        self.assertEqual([path.read_bytes() for path in fixture[:2]], original)

    def test_cli_failure_writes_only_failed_report(self):
        fixture = self.fixture()
        fixture[0].write_bytes(b"tampered fixture")
        output = self.root / "failed-audit"
        self.assertEqual(self.cli(fixture, output), 1)
        self.assertEqual({p.name for p in output.iterdir()}, {"audit_report.json"})
        report = json.loads((output / "audit_report.json").read_text("utf-8"))
        self.assertFalse(report["software_audit_passed"])
        self.assertEqual(report["audit_status"], "failed")

    def test_existing_directory_and_its_files_are_never_overwritten(self):
        fixture = self.fixture()
        output = self.root / "existing"
        output.mkdir()
        sentinel = output / "audit_report.json"
        sentinel.write_bytes(b"original report must survive")
        self.assertEqual(self.cli(fixture, output), 2)
        self.assertEqual(sentinel.read_bytes(), b"original report must survive")
        self.assertEqual({p.name for p in output.iterdir()}, {"audit_report.json"})


if __name__ == "__main__":
    unittest.main()
