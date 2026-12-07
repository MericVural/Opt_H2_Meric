"""Free annual quantity: real calendars, short solves and independent tamper checks.

Full years are only validated/scaled; all optimizations use 24 synthetic hours.
These are software checks, not new empirical annual results.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest

from config_h2 import DEFAULT_CONFIG, Scenario
from eu_demand_profiles import demand_profile
from eu_site_configuration import load_eu_site_configuration
from h2_input_data import validate_hourly_input
from h2_sensitivity_overrides import (annual_demand_selection, demand_selection_override,
    apply_hourly_demand_multiplier)
import run_h2_sensitivity as batch
import run_single_site_h2 as single
from validate_h2_results import validate_h2_results

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = (Scenario.REFERENCE, Scenario.RED_MONTHLY, Scenario.RED_HOURLY, Scenario.OFF_GRID)
TARGETS = (3650000., 2123456.78, 5123456.789, 3141592.65)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, allow_nan=False), encoding="utf-8")


def eu_frame(year, site_id, profile, battery=False):
    name = ("h2_eu_case_studies_2023_battery_dynamic.json" if battery else "h2_eu_case_studies_2023_dynamic.json") if year == 2023 else (
        "h2_eu_case_studies_battery_dynamic.json" if battery else "h2_eu_case_studies_dynamic.json")
    design = ROOT / "input_data" / name
    selected = load_eu_site_configuration(site_id, design_path=design)
    axis = pd.date_range(pd.Timestamp(f"{year}-01-01", tz=selected.calendar_timezone),
        pd.Timestamp(f"{year+1}-01-01", tz=selected.calendar_timezone), freq="h", inclusive="left").tz_convert("UTC")
    demand, profile_receipt = demand_profile(axis, profile=profile, timezone=selected.calendar_timezone,
                                            historical_year=year)
    h = np.arange(len(axis))
    data = pd.DataFrame({"timestamp": axis,
        "pv_capacity_factor": np.maximum(0, np.sin((h % 24 - 6) * np.pi / 12)),
        "wind_capacity_factor": .35 + .1*np.sin(h*np.pi/17), "electricity_price": 70 + h % 24,
        "grid_emission_factor": 300 + h % 31, "regulatory_grid_emission_factor": 60.,
        "h2_demand": demand.to_numpy(), "text_evidence": np.resize(["NA", "001", "", "ä,b"], len(axis))})
    contract = {"schema_version": "1.0", "emission_factor_mode": "explicit_separate_factors",
        "site_id": site_id, "country_code": selected.site.country_code,
        "calendar_timezone": selected.calendar_timezone, "historical_year": year,
        "price_year": 2023, "annualization_basis": "historical_calendar_year",
        "annual_hours": len(axis), "demand_profile": profile_receipt,
        "emission_factor_sources": {role: {"source_description": "Synthetic software check; no empirical claim",
            "reference_year": year, "spatial_scope": "test", "unit": "kg_CO2e/MWh", "emissions_basis": role}
            for role in ("operational", "regulatory")}}
    data.attrs.update(emission_factor_mode=contract["emission_factor_mode"],
        emission_factor_sources=contract["emission_factor_sources"], eu_site_configuration=selected.metadata,
        declared_input_context={k: v for k, v in contract.items() if k not in ("schema_version", "emission_factor_mode", "emission_factor_sources")})
    return validate_hourly_input(data), selected, design, contract


@pytest.mark.parametrize("year", [2023, 2024])
@pytest.mark.parametrize("site", ["hamburg_moorburg", "huelva_la_rabida"])
@pytest.mark.parametrize("profile", ["D0", "D1", "D2"])
@pytest.mark.parametrize("target", TARGETS)
def test_actual_calendar_original_profiles_preserved(year, site, profile, target):
    original, selected, _, _ = eu_frame(year, site, profile)
    saved = original.copy(deep=True)
    receipt = annual_demand_selection(original, selected.config, target)
    config, scaled = apply_hourly_demand_multiplier(selected.config, original, demand_selection_override(receipt))
    assert receipt["annualization_factor"] == 1
    assert len(scaled) == (8784 if year == 2024 else 8760)
    assert scaled.h2_demand.sum() == pytest.approx(target, rel=1e-12, abs=1e-6)
    assert scaled.h2_demand.eq(0).equals(original.h2_demand.eq(0))
    if profile == "D0": assert scaled.h2_demand.nunique() == 1
    np.testing.assert_allclose(scaled.h2_demand, original.h2_demand*target/receipt["reference_annual_kg"], rtol=1e-12, atol=1e-12)
    if target == 3650000: np.testing.assert_allclose(scaled.h2_demand, original.h2_demand, rtol=1e-12, atol=1e-12)
    pd.testing.assert_frame_equal(scaled.drop(columns="h2_demand"), original.drop(columns="h2_demand"))
    pd.testing.assert_frame_equal(original, saved)
    assert config.technologies == selected.config.technologies
    assert config.scenario == selected.config.scenario
    assert config.battery == selected.config.battery


def cases_csv(path):
    rows = [{"case_id":"baseline", "parameter":"baseline", "level":"base", "label":"Selected annual basis",
             "value":"", "unit":"-", "source":"Test", "note":"Synthetic 24 hours"}]
    for case_id, parameter, value, unit in (("demand", "h2_demand_multiplier", 1.17, "factor"),
            ("price", "electricity_price_offset_eur_per_mwh", 13, "EUR_2023/MWh"),
            ("capex", "electrolyzer_capex_factor", 1.05, "factor")):
        rows.append({**rows[0], "case_id":case_id, "parameter":parameter, "value":value, "unit":unit})
    pd.DataFrame(rows).to_csv(path, index=False)


def check_batch(artifacts, output=None):
    comparison = pd.read_csv(artifacts.comparison_path)
    for case_id, rows in comparison.groupby("case_id"):
        directory = artifacts.output_directory / "runs" / case_id
        table = rows.copy()
        table["scenario_id"] = table.scenario.map(dict(zip([s.value for s in SCENARIOS], ["S0", "S1", "S2", "S3"])))
        table["result_directory"] = table.scenario
        table.to_csv(directory / "scenario_comparison.csv", index=False)
        report = validate_h2_results(directory, expected_hours=24, output_directory=output)
        checks = pd.read_csv(report.checks_path)
        assert report.all_checks_passed, checks.loc[~checks.passed].to_string(index=False)
    return comparison


@pytest.fixture(scope="module", params=["eu2023", "eu2024_battery", "legacy"])
def solved(request, tmp_path_factory):
    root = tmp_path_factory.mktemp("annual_"+request.param)
    source, cases = root / "original.csv", root / "cases.csv"
    options = {}
    if request.param != "legacy":
        year, site, profile, battery = ((2023, "hamburg_moorburg", "D0", False) if request.param == "eu2023"
                                       else (2024, "huelva_la_rabida", "D1", True))
        full, selected, design, contract = eu_frame(year, site, profile, battery)
        original = full.iloc[24:48].copy()
        original.to_csv(source, index=False)
        copied_design = root / "design.json"
        shutil.copyfile(design, copied_design)
        contract["input_sha256"] = digest(source)
        sidecar = root / "original.metadata.json"
        write_json(sidecar, contract)
        options = {"emission_factor_metadata_path":sidecar, "require_separate_emission_factors":True,
                   "eu_site":site, "eu_design_path":copied_design}
    else:
        original = pd.DataFrame({"timestamp":pd.date_range("2025-01-01", periods=24, freq="h"),
            "pv_capacity_factor":1., "wind_capacity_factor":.5, "electricity_price":100.,
            "grid_emission_factor":300., "h2_demand":100.})
        original.to_csv(source, index=False)
    before = digest(source)
    cases_csv(cases)
    target = 2123456.78
    artifacts = batch.run_h2_sensitivity(source, cases, root / "results", scenarios=SCENARIOS,
        solver_backend="scipy-highs", annual_h2_delivery_kg=target, **options)
    comparison = check_batch(artifacts)
    assert digest(source) == before
    return {"root":root, "artifacts":artifacts, "comparison":comparison, "source":source,
            "cases":cases, "options":options, "target":target, "kind":request.param}


def test_small_real_solves_all_balances_oat_and_no_double_scaling(solved):
    frame = solved["comparison"]
    assert len(frame) == 16 and frame.solver_status.eq("optimal").all()
    for _, row in frame.iterrows():
        factor = 1.17 if row.case_id == "demand" else 1
        assert row.selected_annual_h2_delivery_kg == solved["target"]
        assert row.annual_h2_requested_kg == pytest.approx(solved["target"]*factor, rel=1e-12)
        assert row.annual_h2_delivered_kg == pytest.approx(solved["target"]*factor, rel=1e-12)
        assert row.effective_h2_demand_multiplier == pytest.approx(row.base_h2_demand_multiplier*factor, rel=1e-12)
        assert row.electrolyzer_capacity_mw > 0
        assert row.objective_eur_per_year / row.annual_h2_delivered_kg == pytest.approx(row.lcoh_eur_per_kg_h2)
        md = json.loads((solved["artifacts"].output_directory / row.result_directory / "run_metadata.json").read_text(encoding="utf-8"))
        assert bool(md.get("battery")) == (solved["kind"] == "eu2024_battery")


@pytest.mark.parametrize("tampering", ["target", "multiplier", "reference", "missing", "hour", "profile", "scalar"])
def test_independent_validator_rejects_quantity_tampering(solved, tmp_path, tampering):
    original = solved["artifacts"].output_directory / "runs" / "baseline"
    copied = tmp_path / "group"
    shutil.copytree(original, copied)
    path = copied / "reference" / "run_metadata.json"
    md = json.loads(path.read_text(encoding="utf-8"))
    if tampering == "missing": del md["annual_demand_selection"]
    elif tampering in ("target", "multiplier", "reference"):
        field = {"target":"requested_annual_kg", "multiplier":"multiplier", "reference":"reference_annual_kg"}[tampering]
        md["annual_demand_selection"][field] *= 1.1
    elif tampering == "scalar": md["model_parameters"]["study.h2_demand_kg_per_day"]["value"] *= 1.1
    elif tampering == "profile": md["input"]["declared_input_context"]["demand_profile"] = {"profile":"invented"}
    else:
        data_path = copied / "reference" / "validated_input.csv"
        data = pd.read_csv(data_path)
        data.loc[0, "h2_demand"] += 1
        data.to_csv(data_path, index=False)
    write_json(path, md)
    checked = validate_h2_results(copied, expected_hours=24, output_directory=tmp_path / "validation")
    assert not checked.all_checks_passed
    checks = pd.read_csv(checked.checks_path)
    required = "sensitivity_one_factor_configuration" if tampering == "scalar" else "sensitivity_parent_input_contract"
    assert required in set(checks.loc[~checks.passed, "check_id"])


@pytest.mark.parametrize("tampering", ["target", "multiplier", "parent_hash"])
def test_invalid_selected_quantity_contract_stops_before_solver(solved, tmp_path, monkeypatch, tampering):
    source = solved["artifacts"].output_directory / "case_inputs/baseline.csv"
    contract = json.loads(source.with_suffix(".metadata.json").read_text(encoding="utf-8"))
    if tampering == "parent_hash": contract["parent_input"]["sha256"] = "0"*64
    else: contract["annual_demand_selection"]["requested_annual_kg" if tampering == "target" else "multiplier"] *= 1.1
    sidecar = tmp_path / "tampered.metadata.json"
    write_json(sidecar, contract)
    options = {k:v for k,v in solved["options"].items() if k != "emission_factor_metadata_path"}
    monkeypatch.setattr(single, "optimize_hydrogen_system", lambda *a, **k: pytest.fail("Tampered contract reached solver"))
    with pytest.raises((ValueError, single.H2RunError)):
        single.run_single_site_h2(source, tmp_path / "bad", emission_factor_metadata_path=sidecar,
            annual_delivery_selection=contract["annual_demand_selection"], **options)
    assert not (tmp_path / "bad").exists()


@pytest.mark.parametrize("invalid", [0, -1, float("nan"), float("inf"), -float("inf"), True, "", "nonsense"])
def test_invalid_annual_input_fails_before_solver(tmp_path, monkeypatch, invalid):
    source, cases = tmp_path / "input.csv", tmp_path / "cases.csv"
    pd.DataFrame({"timestamp":pd.date_range("2025-01-01", periods=24, freq="h"),
        "pv_capacity_factor":1., "wind_capacity_factor":.5, "electricity_price":100.,
        "grid_emission_factor":300., "h2_demand":100.}).to_csv(source, index=False)
    cases_csv(cases)
    monkeypatch.setattr(single, "optimize_hydrogen_system", lambda *a, **k: pytest.fail("Invalid input reached solver"))
    with pytest.raises((ValueError, TypeError)):
        batch.run_h2_sensitivity(source, cases, tmp_path / "bad", annual_h2_delivery_kg=invalid)
    assert not (tmp_path / "bad").exists()


def test_no_explicit_target_preserves_legacy_case(solved, tmp_path):
    # The legacy direct CLI previously had no demand-sidecar support. Retain its
    # unchanged baseline/price path when the new optional argument is omitted.
    table = pd.read_csv(solved["cases"]).iloc[[0, 2]]
    table.loc[table.parameter.ne("baseline"), "parameter"] = "electricity_price_eur_per_mwh"
    table.loc[table.parameter.ne("baseline"), "value"] = 50.
    cases = tmp_path / "cases.csv"
    table.to_csv(cases, index=False)
    old = batch.run_h2_sensitivity(solved["source"], cases, tmp_path / "old", scenarios=SCENARIOS,
                                  solver_backend="scipy-highs", **solved["options"])
    frame = check_batch(old)
    assert frame.base_h2_demand_multiplier.eq(1).all()
    original = pd.read_csv(solved["source"])
    child = pd.read_csv(old.output_directory / "case_inputs/baseline.csv")
    np.testing.assert_allclose(child.h2_demand, original.h2_demand, rtol=0, atol=1e-12)
    assert "annual_demand_selection" not in json.loads(next(iter(old.runs.values())).metadata_path.read_text(encoding="utf-8"))
