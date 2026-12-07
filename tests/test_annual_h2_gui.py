"""Native GUI plans and active calculation form; no annual optimization."""
from copy import deepcopy
import json
from pathlib import Path
import sys

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from gui import app, jobs, model_adapter, sensitivity_design, result_loader, analysis_contracts
from gui.case_study_registry import load_registry
from gui.pipeline_provenance import _planned_command

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("site_id", ["hamburg_moorburg", "huelva_la_rabida"])
@pytest.mark.parametrize("profile", ["D0", "D1", "D2"])
@pytest.mark.parametrize("battery", [False, True])
def test_real_current_sources_plan_and_oat_have_one_selected_basis(site_id, profile, battery):
    site = load_registry(ROOT).get_site("eu_2023", site_id)
    target = 2345678.91
    plan = sensitivity_design.build_oat_profile_plan(ROOT, site, [profile], ["reference"],
        variants=[{"parameter":"h2_demand_multiplier", "value":1.17}], battery_enabled=battery,
        annual_h2_delivery_kg=target)
    child = plan["plans"][0]
    assert child["annual_h2_delivery_kg"] == target
    assert child["input_context"]["annual_h2_requested_kg"] == target
    assert child["annual_demand_selection"]["multiplier"] == pytest.approx(target/3650000, rel=1e-12)
    assert child["variants"][0]["value"] == 1.17
    assert ("battery" in child["design"]["path"]) == battery
    assert child["expected_hours"] == 8760


def test_real_namibia_uses_original_legacy_profile_and_calendar():
    site = load_registry(ROOT).get_site("namibia", "namibia")
    target = 2718281.828
    child = app.build_analysis_plan(site, ["D0"], ["reference"], "scipy-highs", [],
                                   annual_h2_delivery_kg=target)["plans"][0]
    original = pd.read_csv(site.profiles["D0"].path)
    assert child["native_eu_site"] is None
    assert child["annual_demand_selection"]["reference_annual_kg"] == pytest.approx(original.h2_demand.sum())
    assert child["annual_demand_selection"]["annualization_factor"] == 1
    assert child["expected_hours"] == len(original) == 8760
    assert child["input_context"]["annual_h2_requested_kg"] == target


def test_freeze_reload_and_changed_quantity_identity(tmp_path):
    site = load_registry(ROOT).get_site("eu_2023", "hamburg_moorburg")
    plan = app.build_analysis_plan(site, ["D0"], ["reference"], "scipy-highs", [],
                                   annual_h2_delivery_kg=1234567.89)
    child = plan["plans"][0]
    alternative = model_adapter.build_single_plan(**app.base_kwargs(site, "D0", ["reference"], "scipy-highs"),
                                                annual_h2_delivery_kg=2345678.91)
    assert model_adapter.combine_plans([child, alternative])["optimization_count"] == 2
    job = jobs.prepare_job(plan, tmp_path / "jobs")
    saved = json.loads((job / "plan.json").read_text(encoding="utf-8"))
    frozen = saved["execution_plans"][0]
    assert frozen["annual_demand_selection"] == child["annual_demand_selection"]
    assert jobs._command(frozen) == _planned_command(frozen)
    assert jobs._command(frozen)[-2:] == ["--annual-h2-delivery-kg", "1234567.89"]
    receipt = model_adapter.preflight_plan(frozen)
    assert receipt["annual_demand_selection"] == frozen["annual_demand_selection"]
    wrong = deepcopy(frozen)
    wrong["annual_h2_delivery_kg"] = 7654321
    with pytest.raises(ValueError, match="Jahresmengenauswahl"):
        model_adapter.preflight_plan(wrong)


def test_run_name_is_frozen_with_the_job_and_excluded_from_solver_inputs(tmp_path):
    site = load_registry(ROOT).get_site("eu_2023", "hamburg_moorburg")
    plan = app.build_analysis_plan(site, ["D0"], ["reference"], "scipy-highs", [],
                                   annual_h2_delivery_kg=1234567.89)
    run_name = "A+ · Hamburg / 20 MW"
    job = jobs.prepare_job({**plan, "run_name": run_name}, tmp_path / "jobs")
    saved = json.loads((job / "plan.json").read_text(encoding="utf-8"))
    assert saved["requested_plan"] == {**plan, "run_name": run_name}
    assert jobs.list_jobs(tmp_path / "jobs")[0]["run_name"] == run_name
    assert job.name == saved["job_id"] and run_name not in str(job)
    frozen, = saved["execution_plans"]
    assert "run_name" not in frozen and run_name not in jobs._command(frozen)


def test_real_frozen_worker_cli_and_reloaded_results_short_period(tmp_path):
    source = tmp_path / "software_fixture.csv"
    pd.DataFrame({"timestamp":pd.date_range("2025-01-01", periods=24, freq="h"),
        "pv_capacity_factor":1., "wind_capacity_factor":.5, "electricity_price":100.,
        "grid_emission_factor":300., "h2_demand":100.}).to_csv(source, index=False)
    plan = model_adapter.build_sensitivity_plan(ROOT, source, ["reference", "red_monthly", "red_hourly"],
        study_id="synthetic_annual", site_id="fixture", runner_kind="legacy", profile_id="D0",
        annual_h2_delivery_kg=654321.98, variants=[{"parameter":"h2_demand_multiplier", "value":1.17}])
    job = jobs.prepare_job(plan, tmp_path / "outputs_h2/gui_runs")
    status = jobs.run_job(job)
    assert status["state"] == "completed", (job / "native.log").read_text(encoding="utf-8")
    assert status["validation_status"] == "passed" and status["completed_cases"] == 6
    reloaded = result_loader.load_job_results(job, tmp_path)
    assert len(reloaded) == 6
    assert reloaded.selected_annual_h2_delivery_kg.eq(654321.98).all()
    assert reloaded.annual_h2_delivered_kg.to_numpy() == pytest.approx(
        [654321.98 * (1 if case == "baseline" else 1.17) for case in reloaded.case_id], rel=1e-12)
    assert not reloaded.get("__oat_contract_error", pd.Series(dtype=str)).dropna().any()
    prepared = analysis_contracts.prepare_oat_frame(reloaded, parameter="h2_demand_multiplier")
    assert len(prepared) == 6


def test_active_calculation_form_free_input_site_profile_battery_and_submit(tmp_path, monkeypatch):
    submissions = []
    monkeypatch.setattr(jobs, "submit_job", lambda plan, *a, **k: submissions.append(plan) or tmp_path / "fake_job")
    monkeypatch.setattr(app, "progress_panel", lambda *a, **k: None)

    def harness():
        import streamlit as st
        from gui import app as ui
        from gui.case_study_registry import load_registry
        from gui.research_workspace import calculation
        registry = load_registry(ui.REPO)
        name = st.selectbox("Standort", ["hamburg_moorburg", "huelva_la_rabida"], key="test_site")
        site = registry.get_site("eu_2023", name)
        profile = st.selectbox("Lieferprofil", list(site.profiles), key="test_profile")
        goal = st.selectbox("Untersuchung", ["plant", "quantity"], key="test_goal")
        calculation(ui, registry, [site], "annual_test", goal, [profile], ["S0", "S1", "S2"])

    at = AppTest.from_function(harness, default_timeout=120).run()
    assert not at.exception
    name_field = "annual_test:run_name"
    assert at.text_input(key=name_field).value == ""
    field = "annual_test:annual_h2:eu_2023:hamburg_moorburg:D0"
    assert at.text_input(key=field).label == "Gewünschte H₂-Jahresliefermenge [kg/Jahr]"
    assert float(at.text_input(key=field).value) == pytest.approx(3650000)
    for invalid in ("", "0", "-7", "NaN", "inf", "Text"):
        at.text_input(key=field).set_value(invalid).run()
        assert not at.exception
        assert at.button(key="annual_test:submit").disabled
        assert not submissions
    run_name = "Block A+ · Hamburg / 20 MW"
    at.text_input(key=name_field).set_value("  " + run_name + "  ").run()
    assert not submissions
    at.text_input(key=field).set_value("1234567,89").run()
    at.checkbox(key="annual_test:battery").set_value(False).run()
    at.button(key="annual_test:submit").click().run()
    assert not at.exception and len(submissions) == 1
    assert submissions[0]["run_name"] == run_name
    child = submissions[0]["plans"][0]
    assert "run_name" not in child
    assert child["kind"] == "single" and child["annual_h2_delivery_kg"] == 1234567.89
    assert "battery" not in child["design"]["path"]
    assert child["optimization_count"] == 3
    at.selectbox(key="test_site").set_value("huelva_la_rabida").run()
    second = "annual_test:annual_h2:eu_2023:huelva_la_rabida:D0"
    assert float(at.text_input(key=second).value) == pytest.approx(3650000)
    at.selectbox(key="test_profile").set_value("D2").run()
    third = "annual_test:annual_h2:eu_2023:huelva_la_rabida:D2"
    assert float(at.text_input(key=third).value) == pytest.approx(3650000)
    at.text_input(key=third).set_value("2345678.91").run()
    at.selectbox(key="test_goal").set_value("quantity").run()
    at.text_input(key=name_field).set_value("   ").run()
    at.checkbox(key="annual_test:battery").set_value(True).run()
    at.button(key="annual_test:submit").click().run()
    assert not at.exception and len(submissions) == 2
    assert "run_name" not in submissions[1]
    assert submissions[0]["run_name"] == run_name
    child = submissions[1]["plans"][0]
    assert child["annual_h2_delivery_kg"] == 2345678.91
    assert child["kind"] == "sensitivity" and child["profile_id"] == "D2"
    assert [v["value"] for v in child["variants"]] == [.5, .75, 1.25, 1.5]
    assert "battery" in child["design"]["path"]
    at.text_input(key=name_field).set_value("Block B – Huelva").run()
    assert len(submissions) == 2
    at.button(key="annual_test:submit").click().run()
    assert not at.exception and len(submissions) == 3
    assert submissions[2]["run_name"] == "Block B – Huelva"
    assert submissions[2]["plans"] == submissions[1]["plans"]
