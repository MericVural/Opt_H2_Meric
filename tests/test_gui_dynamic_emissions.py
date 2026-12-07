"""Explicit active Direct views over immutable native exports; no solver."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from gui import result_loader as loader


@pytest.fixture
def case(tmp_path, monkeypatch):
    directory = tmp_path / "outputs_h2/case"
    directory.mkdir(parents=True)
    stamps = pd.date_range("2023-12-31T23:00:00Z", periods=8784, freq="h")
    factors = [{"timestamp": value.isoformat(), "factor_kg_co2e_per_mwh": "2",
                "quality_status": "SourceNotEstimated", "factor_source_row": i + 2}
               for i, value in enumerate(stamps)]
    hourly = pd.DataFrame({"timestamp": stamps, "grid_import_mwh": np.ones(8784),
        "h2_demand_kg": np.ones(8784), "h2_storage_level_kg": np.zeros(8784),
        "grid_emission_factor_kg_co2e_per_mwh": np.full(8784, 9),
        "operational_grid_emissions_kg_co2e": np.full(8784, 9),
        "regulatory_grid_emission_factor_kg_co2e_per_mwh": np.full(8784, 11),
        "regulatory_emissions_kg_co2e": np.full(8784, 11)})
    hourly.to_csv(directory / "hourly_operation.csv", index=False)
    native = {"scenario": "reference", "input_sha256": "a" * 64, "solver_status": "optimal",
        "annualization_factor": 1, "annual_h2_delivered_kg": 8784,
        "annual_grid_emissions_kg_co2e": 8784 * 9,
        "operational_emission_intensity_kg_co2e_per_kg_h2": 9,
        "annual_regulatory_emissions_kg_co2e": 8784 * 11,
        "regulatory_emission_intensity_kg_co2e_per_kg_h2": 11,
        "lcoh_eur_per_kg_h2": 5.75, "objective_eur_per_year": 50508,
        "electrolyzer_capacity_mw": 3}
    pd.DataFrame([native]).to_csv(directory / "summary.csv", index=False)
    metadata = {"scenario": "reference", "input": {"sha256": "a" * 64,
        "eu_site_configuration": {"site_id": "hamburg_moorburg"}}, "result": native}
    (directory / "run_metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
    binding = {"provider": "Electricity Maps", "release_id": "synthetic-direct-release",
        "source_zone": "DE", "model_calendar_zone": "DE_LU", "model_year": 2024,
        "interval_start_utc": "2023-12-31T23:00:00Z",
        "interval_end_utc_exclusive": "2024-12-31T23:00:00Z",
        "assessment_scope": "Synthetic provider Direct grid-only test", "limitations": ["Synthetic fixture, no research data"]}
    monkeypatch.setattr(loader, "_registered_direct_factors", lambda site: (deepcopy(factors), deepcopy(binding)))
    site = SimpleNamespace(study_id="eu_2024", site_id="hamburg_moorburg", historical=False,
        metadata={"operational_emissions": {"method": loader.DIRECT_METHOD}})
    row = {**native, "scenario_id": "S0", "study_id": "eu_2024", "site_id": "hamburg_moorburg",
        "__result_directory": str(directory)}
    original = {p.name: p.read_bytes() for p in directory.iterdir()}
    return SimpleNamespace(root=tmp_path, directory=directory, factors=factors, binding=binding,
        site=site, row=row, native=native, metadata=metadata, original=original, hourly=hourly)


def assess(case):
    return loader._active_operational_assessment(pd.DataFrame([case.row]), case.root, case.site).iloc[0]


def test_active_direct_replaces_only_operational_values_and_preserves_original(case):
    row = assess(case)
    assert row.annual_grid_emissions_kg_co2e == 17568
    assert row.operational_emission_intensity_kg_co2e_per_kg_h2 == 2
    assert row.operational_emissions_method == loader.DIRECT_METHOD
    assert row.operational_emissions_release_id == case.binding["release_id"]
    assert row.operational_emissions_assessment_status == "evaluated_from_saved_dispatch"
    for key in ("lcoh_eur_per_kg_h2", "objective_eur_per_year", "electrolyzer_capacity_mw",
                "annual_h2_delivered_kg", "annual_regulatory_emissions_kg_co2e",
                "regulatory_emission_intensity_kg_co2e_per_kg_h2"):
        assert row[key] == case.native[key]
    original = json.loads(row.__operational_native_summary_json)[0]
    assert float(original["operational_emission_intensity_kg_co2e_per_kg_h2"]) == 9
    assert row.__native_operational_emission_intensity_kg_co2e_per_kg_h2 == 9
    receipt = json.loads(row.__operational_assessment_receipt_json)
    assert receipt["arithmetic_checks"]["passed"] is True
    assert len(receipt["native_files_sha256"]) == 3
    assert {p.name: p.read_bytes() for p in case.directory.iterdir()} == case.original


@pytest.mark.parametrize("change", ["historical", "namibia", "missing_policy", "unknown_method"])
def test_no_silent_reassessment_without_current_explicit_eu_policy(case, monkeypatch, change):
    if change == "historical": case.site.historical = True
    elif change == "namibia": case.site.study_id = "namibia"
    elif change == "missing_policy": case.site.metadata = {}
    else: case.site.metadata["operational_emissions"]["method"] = "unsupported"
    monkeypatch.setattr(loader, "_registered_direct_factors", lambda *args: pytest.fail("No factor load in a native view"))
    table = pd.DataFrame([case.row])
    pd.testing.assert_frame_equal(loader._active_operational_assessment(table, case.root, case.site), table)


@pytest.mark.parametrize("change", ["missing_hour", "wrong_factor_hour", "wrong_source_zone", "wrong_native_site",
    "wrong_scenario", "wrong_input", "wrong_denominator", "wrong_annualization"])
def test_invalid_binding_blocks_operational_values_without_static_fallback(case, monkeypatch, change):
    factors, binding = deepcopy(case.factors), deepcopy(case.binding)
    if change == "missing_hour": factors.pop()
    elif change == "wrong_factor_hour": factors[1]["timestamp"] = factors[0]["timestamp"]
    elif change == "wrong_source_zone": binding["source_zone"] = "ES"
    elif change == "wrong_native_site": case.metadata["input"]["eu_site_configuration"]["site_id"] = "huelva_la_rabida"
    elif change == "wrong_scenario": case.row["scenario_id"] = "S2"
    elif change == "wrong_input": case.row["input_sha256"] = "b" * 64
    elif change == "wrong_denominator": case.row["annual_h2_delivered_kg"] = 8783
    else:
        case.native["annualization_factor"] = 2
        pd.DataFrame([case.native]).to_csv(case.directory / "summary.csv", index=False)
    (case.directory / "run_metadata.json").write_text(json.dumps(case.metadata), encoding="utf-8")
    monkeypatch.setattr(loader, "_registered_direct_factors", lambda site: (factors, binding))
    row = assess(case)
    assert row.operational_emissions_assessment_status == "blocked"
    assert pd.isna(row.annual_grid_emissions_kg_co2e)
    assert pd.isna(row.operational_emission_intensity_kg_co2e_per_kg_h2)
    assert row.__native_operational_emission_intensity_kg_co2e_per_kg_h2 == 9
    assert row.lcoh_eur_per_kg_h2 == 5.75
    assert row.regulatory_emission_intensity_kg_co2e_per_kg_h2 == 11
    assert row.operational_emissions_assessment_reason


def test_changed_factor_source_after_assessment_invalidates_visible_results(case, monkeypatch):
    calls = []
    def source(site):
        calls.append(site)
        if len(calls) == 2: raise ValueError("Source changed during reading")
        return case.factors, case.binding
    monkeypatch.setattr(loader, "_registered_direct_factors", source)
    row = assess(case)
    assert len(calls) == 2
    assert row.operational_emissions_assessment_status == "blocked"
    assert pd.isna(row.annual_grid_emissions_kg_co2e)


def test_direct_raw_archive_view_remains_native_without_explicit_context(case):
    bundle = loader.load_result_directory(case.directory, case.root, include_hourly=True)
    assert bundle.summary.iloc[0].operational_emission_intensity_kg_co2e_per_kg_h2 == 9
    assert bundle.hourly["S0"].grid_emission_factor_kg_co2e_per_mwh.eq(9).all()
    assert "operational_assessment" not in bundle.provenance


def test_explicit_detail_view_matches_table_and_preserves_hourly_dispatch_metadata(case, monkeypatch):
    registry = SimpleNamespace(get_site=lambda study, site: case.site)
    monkeypatch.setattr(loader, "load_registry", lambda *args, **kwargs: registry)
    visible = assess(case)
    bundle = loader.load_result_directory(case.directory, case.root, include_hourly=True,
        emission_context=loader.emission_context(visible))
    assert bundle.summary.iloc[0].operational_emission_intensity_kg_co2e_per_kg_h2 == visible.operational_emission_intensity_kg_co2e_per_kg_h2
    assert bundle.native_summary.iloc[0].operational_emission_intensity_kg_co2e_per_kg_h2 == 9
    assert bundle.metadata == case.metadata
    hourly = bundle.hourly["S0"]
    for name in ("grid_import_mwh", "h2_demand_kg", "h2_storage_level_kg", "regulatory_emissions_kg_co2e"):
        np.testing.assert_array_equal(hourly[name], case.hourly[name])
    assert hourly.grid_emission_factor_kg_co2e_per_mwh.eq(2).all()
    assert hourly.native_grid_emission_factor_kg_co2e_per_mwh.astype(float).eq(9).all()
    assert hourly.operational_grid_emissions_kg_co2e.sum() == 17568
    assert bundle.provenance["native_summary_preserved"] is True
    assert {p.name: p.read_bytes() for p in case.directory.iterdir()} == case.original


def test_detail_view_cannot_mix_release_or_bypass_active_policy(case, monkeypatch):
    registry = SimpleNamespace(get_site=lambda study, site: case.site)
    monkeypatch.setattr(loader, "load_registry", lambda *args, **kwargs: registry)
    context = {"method": loader.DIRECT_METHOD, "study_id": "eu_2024", "site_id": case.site.site_id,
        "release_id": "another-release"}
    with pytest.raises(ValueError, match="unterschiedliche Direct-Releases"):
        loader.load_result_directory(case.directory, case.root, emission_context=context)
    case.site.metadata = {}
    with pytest.raises(ValueError, match="keine aktive Direct"):
        loader.load_result_directory(case.directory, case.root, emission_context=context)


@pytest.mark.parametrize("kind", ["basis", "sensitivity"])
def test_public_registered_views_apply_same_explicit_policy_without_process(case, monkeypatch, kind):
    import subprocess
    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: pytest.fail("Viewing must not launch a process"))
    monkeypatch.setattr(subprocess, "Popen", lambda *args, **kwargs: pytest.fail("Viewing must not launch a process"))
    case.site.result_sources = (object(),)
    case.site.sensitivity_sources = (object(),)
    case.site.profiles = {"D0": object()}
    registry = SimpleNamespace(repo_root=case.root, get_site=lambda study, site: case.site)
    table = pd.DataFrame([{**case.row, "demand_profile": "D0"}])
    monkeypatch.setattr(loader, "_read_registered_reference", lambda *args: table.copy())
    monkeypatch.setattr(loader, "_gui_job_tables", lambda *args, **kwargs: [])
    def collapse(frame, *args, **kwargs):
        assert frame.iloc[0].operational_emission_intensity_kg_co2e_per_kg_h2 == 9
        return frame
    monkeypatch.setattr(loader, "collapse_duplicate_results", collapse)
    monkeypatch.setattr(loader, "collapse_duplicate_sensitivity_collections", collapse)
    function = loader.load_registered_results if kind == "basis" else loader.load_sensitivity_comparisons
    visible = function(registry, "eu_2024", "hamburg_moorburg")
    assert visible.iloc[0].operational_emission_intensity_kg_co2e_per_kg_h2 == 2


def large_quantity_case(case):
    """Reproduce the saved 100-million-kg CSV's adjacent float encodings."""
    quantity = 100000000.00000003
    case.native["annual_h2_delivered_kg"] = quantity
    pd.DataFrame([case.native]).to_csv(case.directory / "summary.csv", index=False)
    case.metadata["result"]["annual_h2_delivered_kg"] = quantity
    (case.directory / "run_metadata.json").write_text(json.dumps(case.metadata), encoding="utf-8")
    case.hourly["h2_demand_kg"] = quantity / len(case.hourly)
    case.hourly.to_csv(case.directory / "hourly_operation.csv", index=False)
    # Use the actual GUI/batch parser rather than fabricating the roundoff.
    selected = pd.read_csv(case.directory / "summary.csv").iloc[0].annual_h2_delivered_kg
    assert selected != quantity
    case.row["annual_h2_delivered_kg"] = selected
    case.original = {p.name:p.read_bytes() for p in case.directory.iterdir()}
    return quantity


def test_csv_quantity_roundoff_keeps_table_detail_and_original_denominator(case, monkeypatch):
    quantity = large_quantity_case(case)
    registry = SimpleNamespace(get_site=lambda study, site: case.site)
    monkeypatch.setattr(loader, "load_registry", lambda *a, **k: registry)
    visible = assess(case)
    assert visible.operational_emissions_assessment_status == "evaluated_from_saved_dispatch"
    bundle = loader.load_result_directory(case.directory, case.root, include_hourly=True,
                                         emission_context=loader.emission_context(visible))
    receipt = bundle.provenance["operational_assessment"][0]
    assert receipt["arithmetic_checks"]["passed"]
    assert float(receipt["native_summary"][0]["annual_h2_delivered_kg"]) == quantity
    assert bundle.summary.iloc[0].operational_emission_intensity_kg_co2e_per_kg_h2 == pytest.approx(17568/quantity)
    np.testing.assert_array_equal(bundle.hourly["S0"].h2_demand_kg, pd.read_csv(case.directory / "hourly_operation.csv").h2_demand_kg)
    assert {p.name:p.read_bytes() for p in case.directory.iterdir()} == case.original


@pytest.mark.parametrize("difference", [0.001, -0.001, 1., float("inf"), -float("inf")])
def test_large_quantity_does_not_get_a_relative_denominator_allowance(case, difference):
    quantity = large_quantity_case(case)
    case.row["annual_h2_delivered_kg"] = quantity + difference
    visible = assess(case)
    assert visible.operational_emissions_assessment_status == "blocked"
    assert "H₂-Nenner" in visible.operational_emissions_assessment_reason
    assert pd.isna(visible.operational_emission_intensity_kg_co2e_per_kg_h2)
    assert {p.name:p.read_bytes() for p in case.directory.iterdir()} == case.original
