"""SYNTHETIC arithmetic fixtures only; no scientific or provider values.

Checks a separate emissions reassessment kernel without model or solver runs.
Integration tests below must keep blocked preparations from emitting products.
"""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import unittest
from unittest.mock import patch
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reassess_h2_grid_emissions as runner


class GridEmissionCalculationTests(unittest.TestCase):
    def setUp(self):
        # Artificial test arithmetic: 0*7 + 2*11 + 3*13 = 61 kg.
        self.start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        self.timestamps = [(self.start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M:%SZ")
                           for i in range(3)]
        self.hourly = [{"timestamp": stamp, "grid_import_mwh": grid, "h2_demand_kg": demand}
                       for stamp, grid, demand in zip(self.timestamps, (0, 2, 3), (1, 2, 3))]
        self.factors = [{"timestamp": stamp, "factor_kg_co2e_per_mwh": factor,
                         "quality_status": "Actual"}
                        for stamp, factor in zip(self.timestamps, (7, 11, 13))]

    def calculate(self, *, hourly=None, factors=None, annualization=2, annual_h2=12):
        return runner.calculate_grid_emissions(
            self.hourly if hourly is None else hourly,
            self.factors if factors is None else factors,
            annualization_factor=annualization, annual_h2_delivered_kg=annual_h2,
        )

    def assert_audit_error(self, function):
        with self.assertRaises(runner.AuditError):
            function()

    @staticmethod
    def decimal(value):
        return Decimal(str(value))

    def test_interval_energy_is_multiplied_by_factor_without_an_extra_dt(self):
        result = self.calculate()
        self.assertEqual(len(result["hourly"]), 3)
        for row, stamp, grid, factor, emission in zip(
                result["hourly"], self.timestamps, (0, 2, 3), (7, 11, 13), (0, 22, 39)):
            self.assertEqual(row["timestamp"], stamp)
            self.assertEqual(self.decimal(row["grid_import_mwh"]), Decimal(grid))
            self.assertEqual(self.decimal(row["factor_kg_co2e_per_mwh"]), Decimal(factor))
            self.assertEqual(self.decimal(row["grid_emissions_kg_co2e"]), Decimal(emission))
        self.assertIn("checks", result)

    def test_annualization_is_applied_exactly_once_with_annual_delivered_h2(self):
        result = self.calculate()
        summary = result["summary"]
        self.assertEqual(self.decimal(summary["annual_grid_emissions_kg_co2e"]), Decimal(122))
        self.assertEqual(self.decimal(summary["annual_h2_delivered_kg"]), Decimal(12))
        self.assertEqual(self.decimal(summary["annualization_factor"]), Decimal(2))
        self.assertAlmostEqual(float(summary["grid_emission_intensity_kg_co2e_per_kg_h2"]),
                               122 / 12, places=12)

    def test_changing_annualization_scales_total_but_preserves_intensity(self):
        unscaled = self.calculate(annualization=1, annual_h2=6)["summary"]
        scaled = self.calculate(annualization=3, annual_h2=18)["summary"]
        self.assertEqual(self.decimal(unscaled["annual_grid_emissions_kg_co2e"]), Decimal(61))
        self.assertEqual(self.decimal(scaled["annual_grid_emissions_kg_co2e"]), Decimal(183))
        self.assertAlmostEqual(float(unscaled["grid_emission_intensity_kg_co2e_per_kg_h2"]),
                               float(scaled["grid_emission_intensity_kg_co2e_per_kg_h2"]), places=12)

    def test_zero_factors_and_hourly_zero_demand_are_valid_with_a_positive_annual_denominator(self):
        hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
        hourly[0]["h2_demand_kg"] = 0
        for row in factors:
            row["factor_kg_co2e_per_mwh"] = 0
        result = self.calculate(hourly=hourly, factors=factors, annualization="0.5", annual_h2="2.5")
        self.assertEqual(self.decimal(result["summary"]["annual_grid_emissions_kg_co2e"]), Decimal(0))
        self.assertEqual(self.decimal(result["summary"]["grid_emission_intensity_kg_co2e_per_kg_h2"]), Decimal(0))

    def test_numeric_csv_strings_are_parsed_without_changing_the_inputs(self):
        hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
        for row in hourly:
            row["grid_import_mwh"] = str(row["grid_import_mwh"])
            row["h2_demand_kg"] = str(row["h2_demand_kg"])
        for row in factors:
            row["factor_kg_co2e_per_mwh"] = str(row["factor_kg_co2e_per_mwh"])
        before = deepcopy((hourly, factors))
        result = self.calculate(hourly=hourly, factors=factors, annualization="2", annual_h2="12")
        self.assertEqual(self.decimal(result["summary"]["annual_grid_emissions_kg_co2e"]), Decimal(122))
        self.assertEqual((hourly, factors), before)

    def test_equivalent_explicit_offset_timestamps_match_the_same_utc_hours(self):
        hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
        for i, row in enumerate(factors):
            row["timestamp"] = (self.start + timedelta(hours=i)).astimezone(
                timezone(timedelta(hours=1))).isoformat()
        result = self.calculate(hourly=hourly, factors=factors)
        self.assertEqual([row["timestamp"] for row in result["hourly"]], self.timestamps)

    def test_native_pandas_space_separator_is_accepted_with_an_explicit_utc_offset(self):
        hourly = deepcopy(self.hourly)
        for i, row in enumerate(hourly):
            row["timestamp"] = (self.start + timedelta(hours=i)).isoformat(sep=" ")
        result = self.calculate(hourly=hourly)
        self.assertEqual(self.decimal(result["summary"]["annual_grid_emissions_kg_co2e"]), Decimal(122))
        self.assertEqual([datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
                          for row in result["hourly"]],
                         [self.start + timedelta(hours=i) for i in range(3)])

    def test_factor_status_is_separate_from_the_pure_arithmetic_kernel(self):
        factors = deepcopy(self.factors)
        for row in factors:
            row["quality_status"] = "NotReported"
        result = self.calculate(factors=factors)
        self.assertEqual(self.decimal(result["summary"]["annual_grid_emissions_kg_co2e"]), Decimal(122))

    def test_empty_inputs_and_differing_lengths_fail(self):
        for hourly, factors in (([], []), (self.hourly[:-1], self.factors),
                                (self.hourly, self.factors[:-1])):
            with self.subTest(hourly=len(hourly), factors=len(factors)):
                self.assert_audit_error(lambda: self.calculate(hourly=hourly, factors=factors))

    def test_reordered_factor_index_is_not_silently_rejoined(self):
        factors = deepcopy(self.factors)
        factors[0], factors[1] = factors[1], factors[0]
        self.assert_audit_error(lambda: self.calculate(factors=factors))

    def test_reordered_hourly_rows_are_not_silently_sorted(self):
        hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
        hourly[0], hourly[1] = hourly[1], hourly[0]
        factors[0], factors[1] = factors[1], factors[0]
        self.assert_audit_error(lambda: self.calculate(hourly=hourly, factors=factors))

    def test_duplicate_and_gapped_indices_fail_even_when_both_inputs_match(self):
        for defect in ("duplicate", "gap"):
            with self.subTest(defect=defect):
                hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
                stamp = self.timestamps[0] if defect == "duplicate" else "2024-01-01T03:00:00Z"
                index = 1 if defect == "duplicate" else 2
                hourly[index]["timestamp"] = factors[index]["timestamp"] = stamp
                self.assert_audit_error(lambda: self.calculate(hourly=hourly, factors=factors))

    def test_non_hour_aligned_indices_are_not_rounded(self):
        hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
        for i in range(3):
            stamp = (self.start + timedelta(hours=i, minutes=30)).isoformat()
            hourly[i]["timestamp"] = factors[i]["timestamp"] = stamp
        self.assert_audit_error(lambda: self.calculate(hourly=hourly, factors=factors))

    def test_naive_invalid_and_overflowing_timestamps_fail_as_audit_errors(self):
        for stamp in ("2024-01-01T00:00:00", "2024-01-01 00:00:00", "not-a-timestamp", "2024-01-01T00:00:00+00:99",
                      "0001-01-01T00:00:00+01:00", "9999-12-31T23:00:00-01:00"):
            with self.subTest(stamp=stamp):
                hourly, factors = deepcopy(self.hourly), deepcopy(self.factors)
                hourly[0]["timestamp"] = factors[0]["timestamp"] = stamp
                self.assert_audit_error(lambda: self.calculate(hourly=hourly, factors=factors))

    def test_mismatching_valid_factor_timestamps_fail(self):
        factors = deepcopy(self.factors)
        for i, row in enumerate(factors):
            row["timestamp"] = (self.start + timedelta(hours=i + 1)).isoformat()
        self.assert_audit_error(lambda: self.calculate(factors=factors))

    def test_invalid_grid_import_and_demand_values_fail(self):
        for field in ("grid_import_mwh", "h2_demand_kg"):
            for value in (None, "", "invalid", True, False, float("nan"), float("inf"), "NaN", "-1",
                          "1_2", "١٢", "1e-9999"):
                with self.subTest(field=field, value=value):
                    hourly = deepcopy(self.hourly)
                    hourly[1][field] = value
                    self.assert_audit_error(lambda: self.calculate(hourly=hourly))

    def test_invalid_factor_values_fail(self):
        for value in (None, "", "invalid", True, False, float("nan"), float("inf"), "NaN", "-1",
                      "1_2", "١٢", "1e-9999"):
            with self.subTest(value=value):
                factors = deepcopy(self.factors)
                factors[1]["factor_kg_co2e_per_mwh"] = value
                self.assert_audit_error(lambda: self.calculate(factors=factors))

    def test_missing_factor_is_rejected_even_at_zero_grid_import(self):
        for value in (None, ""):
            with self.subTest(value=value):
                factors = deepcopy(self.factors)
                factors[0]["factor_kg_co2e_per_mwh"] = value
                self.assert_audit_error(lambda: self.calculate(factors=factors))

    def test_zero_with_out_of_range_decimal_exponent_is_an_audit_error(self):
        factors = deepcopy(self.factors)
        factors[0]["factor_kg_co2e_per_mwh"] = "0e999999999999999999999"
        self.assert_audit_error(lambda: self.calculate(factors=factors))

    def test_nonpositive_or_invalid_annualization_fails(self):
        for value in (0, -1, None, "", True, False, "invalid", float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assert_audit_error(lambda: self.calculate(annualization=value))

    def test_nonpositive_or_invalid_delivered_h2_denominator_fails(self):
        for value in (0, -1, None, "", True, False, "invalid", float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assert_audit_error(lambda: self.calculate(annual_h2=value))

    def test_hourly_h2_sum_must_match_annual_delivered_h2_after_annualization(self):
        self.assert_audit_error(lambda: self.calculate(annual_h2=6))
        self.assert_audit_error(lambda: self.calculate(annual_h2="12.000101"))
        self.assert_audit_error(lambda: self.calculate(annual_h2="11.999899"))

    def test_overflowing_hourly_h2_sum_is_an_audit_error(self):
        hourly = deepcopy(self.hourly)
        for row in hourly:
            row["h2_demand_kg"] = "1e308"
        self.assert_audit_error(lambda: self.calculate(hourly=hourly, annualization=1, annual_h2="1e308"))

    def test_h2_sum_absolute_tolerance_is_at_most_one_ten_thousandth_kg(self):
        for denominator in ("12.000099", "11.999901", "12.0001", "11.9999"):
            with self.subTest(denominator=denominator):
                result = self.calculate(annual_h2=denominator)
                self.assertAlmostEqual(float(result["summary"]["grid_emission_intensity_kg_co2e_per_kg_h2"]),
                                       122 / float(denominator), places=12)


class AssessmentGateTests(unittest.TestCase):
    """Synthetic release-shaped fixtures exercise software gates, never approval."""

    def setUp(self):
        # Keep Windows paths short while remaining under the explicit workspace.
        self.fixture_parent = Path(__file__).resolve().parents[3]
        self.root = self.fixture_parent / ("rr_" + uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(self.cleanup_fixture)
        self.archive = self.root / "archive"
        self.parent_dir = self.archive / "run/S"
        self.parent_dir.mkdir(parents=True)
        self.manifest = self.archive / "archive_manifest.json"
        self.manifest.write_text('{"fixture":"SYNTHETIC NOT A REAL ARCHIVE"}', encoding="utf-8")
        self.project = self.root / "project"
        self.project.mkdir()
        self.registry = self.project / "input_data/h2_dynamic_factor_releases.json"
        self.registry.parent.mkdir()
        self.start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        self.target = tuple(self.start + timedelta(hours=i) for i in range(3))
        self.hourly = [{"timestamp": stamp.isoformat().replace("+00:00", "Z"),
                        "grid_import_mwh": grid, "h2_demand_kg": demand}
                       for stamp, grid, demand in zip(self.target, (0, 2, 3), (1, 2, 3))]
        self.factors = [{"timestamp": row["timestamp"], "factor_kg_co2e_per_mwh": factor,
                         "quality_status": "Actual"}
                        for row, factor in zip(self.hourly, (7, 11, 13))]
        self.hourly_path = self.parent_dir / "hourly_operation.csv"
        self.write_csv(self.hourly_path, self.hourly)
        self.parent = {
            "hourly": self.hourly,
            "summary": {"annualization_factor": 2, "annual_h2_delivered_kg": 12},
            "metadata": {"fixture": "SYNTHETIC MOCKED PARENT ONLY"},
            "report": {"zone": "DE_LU", "site_id": "SYNTHETIC_SITE", "scenario": "SYNTHETIC",
                       "hours": 3, "hourly_csv_sha256": self.sha(self.hourly_path),
                       "hourly_csv_path": str(self.hourly_path.resolve())},
        }
        self.patches = [patch.object(runner, "REPO_ROOT", self.project),
                        patch.object(runner, "RELEASE_REGISTRY", self.registry),
                        patch.object(runner, "approved_target_index", return_value=self.target)]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def cleanup_fixture(self):
        resolved = self.root.resolve()
        allowed = self.fixture_parent.resolve()
        if resolved.parent != allowed or not resolved.name.startswith("rr_") or len(resolved.name) != 35:
            raise AssertionError("Fixture cleanup escaped its explicit staging test directory.")
        shutil.rmtree(resolved)

    @staticmethod
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def write_csv(path, rows):
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=tuple(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def mock_parent(self, parent_directory, archive_manifest, expected_archive_sha256, watched):
        # Test the runner gates separately from native archive validation.
        self.assertEqual(Path(parent_directory), self.parent_dir)
        self.assertEqual(Path(archive_manifest), self.manifest)
        self.assertEqual(expected_archive_sha256, self.sha(self.manifest))
        watched[str(self.manifest.resolve())] = self.sha(self.manifest)
        watched[str(self.hourly_path.resolve())] = self.sha(self.hourly_path)
        return deepcopy(self.parent)

    def assess(self, *, preparation=None, release_id=None):
        with patch.object(runner, "check_parent", side_effect=self.mock_parent):
            return runner.assess(self.parent_dir, self.manifest,
                                 expected_archive_sha256=self.sha(self.manifest),
                                 preparation_directory=preparation, release_id=release_id)

    def assert_blocked(self, result):
        self.assertEqual(result.report["assessment_status"], "blocked")
        self.assertIs(result.report["new_emission_result_created"], False)
        self.assertIs(result.report["parent_results_modified"], False)
        self.assertIs(result.report["solver_run"], False)
        self.assertTrue(result.report["blocker"]["message"])
        self.assertEqual(result.hourly, [])
        self.assertEqual(result.summary, {})

    def preparation(self, **overrides):
        directory = self.root / ("prep_" + uuid.uuid4().hex[:8])
        directory.mkdir()
        report = {"preparation_completed": True, "scientific_release": False,
                  "interval_position_verified": False, "label_coverage_complete": True,
                  "factor_values_complete": True, "selected_label_count": 3,
                  "finite_selected_factors": 3,
                  "release_blockers": [{"code": "synthetic_unresolved", "message": "SYNTHETIC pending evidence"}]}
        report.update(overrides)
        (directory / "preparation_report.json").write_text(json.dumps(report), encoding="utf-8")
        self.write_csv(directory / "ggc_source_labels_unreleased.csv", self.factors)
        return directory

    def release_fixture(self, *, factors=None, change_receipt=None, change_prepared_rows=None,
                        change_preparation=None):
        # These files are exclusively synthetic SOFTWARE-contract placeholders.
        # Their existence or hashes do not evidence any scientific decision.
        def binding(name, contents):
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("SYNTHETIC TEST FIXTURE ONLY: " + contents, encoding="utf-8")
            return {"file": name, "sha256": self.sha(path)}
        receipt = {
            "schema_version": "dynamic-operational-release-1", "release_id": "SYNTHETIC_TEST_ONLY",
            "zone": "DE_LU", "scope": "Operational", "mix": "Consumption", "unit": "kg_CO2e/MWh",
            "interval_semantics": "interval_start", "interval_minutes": 60, "local_model_year": 2024,
            "source_refs": ["Q021"], "method_version": "SYNTHETIC_SCHEMA_PLACEHOLDER_NOT_PROVIDER_EVIDENCE",
            "decision": binding("fixtures/decision.txt", "not a real scientific approval"),
            "evidence": {key: binding("fixtures/" + key + ".txt", "not a real source: " + key)
                         for key in ("interval_semantics", "method_and_scope", "quality_policy", "spatial_scope")},
            "source_files": [binding("fixtures/source.txt", "artificial original input")],
            "processing_code": binding("fixtures/processing.py.txt", "artificial processing snapshot"),
            "accepted_quality_statuses": ["Actual"],
        }
        csv_path = self.project / "fixtures/factors.csv"
        normal_rows = self.factors if factors is None else factors
        self.write_csv(csv_path, normal_rows)
        receipt["csv"] = {"file": csv_path.relative_to(self.project).as_posix(), "sha256": self.sha(csv_path)}
        original_binding = receipt["source_files"][0]
        prepared_rows = []
        for i, row in enumerate(normal_rows):
            number = 3 + 4 * i
            delta = self.target[i] - datetime(1899, 12, 30, tzinfo=timezone.utc)
            excel_serial = Decimal(delta.days) + Decimal(delta.seconds) / 86400
            prepared_rows.append({"source_utc_label": row["timestamp"], "zone": "DE_LU",
                "mix": "Consumption", "scope": "Operational",
                "factor_kg_co2e_per_mwh": str(row["factor_kg_co2e_per_mwh"]),
                "source_factor_raw": str(row["factor_kg_co2e_per_mwh"]) + ".0000",
                "source_timestamp_excel_serial": str(excel_serial),
                "source_row": str(number), "source_cell": "Data!Y" + str(number),
                "quality_status": row["quality_status"]})
        if change_prepared_rows:
            change_prepared_rows(prepared_rows)
        prepared_path = self.project / "fixtures/prepared_unreleased.csv"
        self.write_csv(prepared_path, prepared_rows)
        preparation = {"preparation_completed": True, "label_coverage_complete": True,
            "factor_values_complete": True, "scientific_release": False, "interval_position_verified": False,
            "source_unit": "gCO2eqPerkWh", "diagnostic_factor_unit": "kg_CO2e/MWh", "unit_scale": "1",
            "selection": {"zone": "DE_LU", "mix": "Consumption", "scope": "Operational"},
            "source": {"path": str((self.project / original_binding["file"]).resolve()),
                       "sha256": original_binding["sha256"]},
            "output": {"path": prepared_path.name, "sha256": self.sha(prepared_path), "rows": 3}}
        if change_preparation:
            change_preparation(preparation)
        preparation_path = self.project / "fixtures/preparation_report.json"
        preparation_path.write_text(json.dumps(preparation), encoding="utf-8")
        receipt["preparation_report"] = {"file": preparation_path.relative_to(self.project).as_posix(),
                                         "sha256": self.sha(preparation_path)}
        if change_receipt:
            change_receipt(receipt)
        receipt_path = self.project / "fixtures/SYNTHETIC_RECEIPT.json"
        receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
        self.registry.write_text(json.dumps({"schema_version": "1.0", "releases": {
            "SYNTHETIC_TEST_ONLY": {"receipt": receipt_path.relative_to(self.project).as_posix(),
                                    "sha256": self.sha(receipt_path)}}}), encoding="utf-8")
        return receipt, csv_path

    def test_preparation_route_always_blocks_even_with_manipulated_release_flags(self):
        for manipulated in (False, True):
            with self.subTest(manipulated=manipulated):
                prep = self.preparation(scientific_release=manipulated,
                                        interval_position_verified=manipulated,
                                        release_blockers=[] if manipulated else [{"code": "pending", "message": "pending"}])
                with patch.object(runner, "calculate_grid_emissions") as arithmetic:
                    result = self.assess(preparation=prep)
                self.assert_blocked(result)
                self.assertEqual(result.report["blocker"]["code"], "unreleased_preparation")
                arithmetic.assert_not_called()
                output = self.root / ("blocked_preparation_" + str(manipulated))
                runner.write_assessment(result, output)
                self.assertEqual({p.name for p in output.iterdir()}, {"reassessment_report.json"})

    def test_missing_curated_registry_blocks_before_arithmetic(self):
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assert_blocked(result)
        self.assertEqual(result.report["blocker"]["code"], "release_registry_missing")
        arithmetic.assert_not_called()

    def test_choose_exactly_one_input_route_before_parent_loading(self):
        for preparation, release in ((None, None), (self.root, "SYNTHETIC_TEST_ONLY")):
            with self.subTest(preparation=preparation, release=release):
                with patch.object(runner, "check_parent") as parent, patch.object(runner, "calculate_grid_emissions") as arithmetic:
                    result = runner.assess(self.parent_dir, self.manifest,
                        expected_archive_sha256=self.sha(self.manifest),
                        preparation_directory=preparation, release_id=release)
                self.assert_blocked(result)
                parent.assert_not_called()
                arithmetic.assert_not_called()

    def test_unrecognized_release_id_is_not_a_production_bypass(self):
        self.release_fixture()
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_UNREGISTERED")
        self.assert_blocked(result)
        arithmetic.assert_not_called()

    def test_receipt_flags_cannot_replace_evidence_bindings(self):
        def missing_evidence(receipt):
            receipt.pop("evidence")
            receipt.update(scientific_release=True, interval_position_verified=True, release_blockers=[])
        self.release_fixture(change_receipt=missing_evidence)
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assert_blocked(result)
        arithmetic.assert_not_called()

    def test_registered_factor_status_requires_the_registered_quality_policy(self):
        factors = deepcopy(self.factors)
        factors[0]["quality_status"] = "NotReported"
        self.release_fixture(factors=factors)
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assert_blocked(result)
        self.assertEqual(result.report["blocker"]["code"], "quality_status")
        arithmetic.assert_not_called()

    def test_changed_registered_factor_csv_blocks_before_arithmetic(self):
        _, factor_path = self.release_fixture()
        factor_path.write_text(factor_path.read_text() + "SYNTHETIC TAMPERING", encoding="utf-8")
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assert_blocked(result)
        arithmetic.assert_not_called()

    def test_registered_factors_must_match_exact_target_index(self):
        factors = deepcopy(self.factors)
        for i, row in enumerate(factors):
            row["timestamp"] = (self.start + timedelta(hours=i + 1)).isoformat()
        self.release_fixture(factors=factors)
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assert_blocked(result)
        self.assertEqual(result.report["blocker"]["code"], "factor_calendar")
        arithmetic.assert_not_called()

    def test_registered_source_trace_cannot_shift_values_labels_or_source_cells(self):
        for field, value in (("source_factor_raw", "999.0000"),
                             ("source_utc_label", "2024-01-01T01:00:00Z"),
                             ("source_cell", "Data!Y999")):
            with self.subTest(field=field):
                def edit(rows):
                    rows[0][field] = value
                self.release_fixture(change_prepared_rows=edit)
                with patch.object(runner, "calculate_grid_emissions") as arithmetic:
                    result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
                self.assert_blocked(result)
                self.assertEqual(result.report["blocker"]["code"], "source_trace")
                arithmetic.assert_not_called()

    def test_registered_quality_status_cannot_upgrade_the_original_status(self):
        def edit(rows):
            rows[0]["quality_status"] = "NotReported"
        self.release_fixture(change_prepared_rows=edit)
        with patch.object(runner, "calculate_grid_emissions") as arithmetic:
            result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assert_blocked(result)
        arithmetic.assert_not_called()

    def test_incomplete_source_preparation_cannot_be_released_by_a_registry_flag(self):
        for key in ("preparation_completed", "label_coverage_complete", "factor_values_complete"):
            with self.subTest(key=key):
                self.release_fixture(change_preparation=lambda p: p.update({key: False}))
                with patch.object(runner, "calculate_grid_emissions") as arithmetic:
                    result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
                self.assert_blocked(result)
                self.assertEqual(result.report["blocker"]["code"], "source_preparation")
                arithmetic.assert_not_called()

    def test_synthetic_future_contract_can_evaluate_without_mutating_parent(self):
        _, factor_path = self.release_fixture()
        before = self.hourly_path.read_bytes()
        result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assertEqual(result.report["assessment_status"], "evaluated")
        self.assertIs(result.report["new_emission_result_created"], True)
        self.assertIs(result.report["new_factor_release_created"], False)
        self.assertEqual(self.hourly_path.read_bytes(), before)
        self.assertEqual(Decimal(str(result.summary["annual_grid_emissions_kg_co2e"])), Decimal(122))
        self.assertEqual(result.report["registered_release"]["csv_sha256"], self.sha(factor_path))
        for i, row in enumerate(result.hourly, 2):
            source_number = 3 + (i - 2) * 4
            self.assertEqual(row["parent_hourly_csv_row"], i)
            self.assertEqual(row["factor_csv_row"], i)
            self.assertEqual(row["quality_status"], "Actual")
            self.assertEqual(row["factor_source_quality_status"], "Actual")
            self.assertEqual(str(row["factor_source_row"]), str(source_number))
            self.assertEqual(row["factor_source_cell"], "Data!Y" + str(source_number))
            self.assertEqual(row["factor_source_utc_label"], row["timestamp"])
            self.assertEqual(row["factor_source_value_raw"], str(self.factors[i - 2]["factor_kg_co2e_per_mwh"]) + ".0000")
            self.assertEqual(row["factor_source_original_unit"], "gCO2eqPerkWh")
            self.assertEqual(row["factor_source_unit_scale"], "1")
            self.assertEqual(row["parent_hourly_sha256"], self.sha(self.hourly_path))
            self.assertEqual(row["factor_csv_sha256"], self.sha(factor_path))
        output = self.root / "SYNTHETIC_EVALUATION_OUTPUT"
        runner.write_assessment(result, output)
        self.assertEqual({p.name for p in output.iterdir()},
                         {"reassessment_report.json", "reassessed_hourly.csv", "reassessment_summary.json"})
        with (output / "reassessed_hourly.csv").open(encoding="utf-8", newline="") as stream:
            saved = list(csv.DictReader(stream))
        for row, original in zip(saved, result.hourly):
            self.assertEqual(row["timestamp"], original["timestamp"])
            self.assertEqual(Decimal(row["grid_emissions_kg_co2e"]),
                             Decimal(row["grid_import_mwh"]) * Decimal(row["factor_kg_co2e_per_mwh"]))
        report = json.loads((output / "reassessment_report.json").read_text())
        self.assertEqual(report["output_files"]["hourly"]["sha256"], self.sha(output / "reassessed_hourly.csv"))
        self.assertEqual(report["output_files"]["summary"]["sha256"], self.sha(output / "reassessment_summary.json"))

    def test_changed_bound_evidence_stops_writer_before_output_creation(self):
        receipt, _ = self.release_fixture()
        result = self.assess(release_id="SYNTHETIC_TEST_ONLY")
        self.assertEqual(result.report["assessment_status"], "evaluated")
        decision = self.project / receipt["decision"]["file"]
        decision.write_text("SYNTHETIC CHANGED DECISION BYTES", encoding="utf-8")
        output = self.root / "should_not_exist_after_evidence_change"
        with self.assertRaises(runner.AuditError):
            runner.write_assessment(result, output)
        self.assertFalse(output.exists())

    def test_output_inside_parent_archive_is_refused_without_any_writes(self):
        result = self.assess(preparation=self.preparation())
        for output in (self.archive / "new_output", self.parent_dir / "new_output"):
            with self.subTest(output=output):
                with self.assertRaises(runner.AuditError):
                    runner.write_assessment(result, output)
                self.assertFalse(output.exists())

    def test_existing_output_is_never_overwritten(self):
        result = self.assess(preparation=self.preparation())
        output = self.root / "existing_output"
        output.mkdir()
        sentinel = output / "keep.txt"
        sentinel.write_bytes(b"SYNTHETIC_SENTINEL")
        with self.assertRaises((runner.AuditError, FileExistsError, OSError)):
            runner.write_assessment(result, output)
        self.assertEqual(sentinel.read_bytes(), b"SYNTHETIC_SENTINEL")
        self.assertEqual({p.name for p in output.iterdir()}, {"keep.txt"})

    def test_cli_exposes_no_force_or_registry_override(self):
        base = ["--parent-dir", str(self.parent_dir), "--archive-manifest", str(self.manifest),
                "--archive-sha256", self.sha(self.manifest), "--release-id", "SYNTHETIC_TEST_ONLY",
                "--output-dir", str(self.root / "cli_no_bypass")]
        for extra in (["--force"], ["--registry", str(self.registry)],
                      ["--release-registry", str(self.registry)]):
            with self.subTest(extra=extra):
                with patch.object(runner, "assess") as assess, redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
                    with self.assertRaises(SystemExit) as raised:
                        runner.main(base + extra)
                self.assertEqual(raised.exception.code, 2)
                assess.assert_not_called()


if __name__ == "__main__":
    unittest.main()
