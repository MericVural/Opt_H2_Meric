"""Read-only acceptance against the actual saved project, never a solver run.

The final guard test copies one actual metadata record into a temporary software
fixture solely to exercise retirement blocking. It is not a scientific result.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path

import pytest


ROOT = Path(os.environ.get("H2_PIPELINE_REAL_ROOT", r"C:\Forschungsarbeit\Opt_H2_Meric-h2"))


def _load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


@pytest.fixture(scope="module")
def inventory_module():
    local = Path(__file__).resolve().parents[1] / "gui/pipeline_inventory.py"
    spec = importlib.util.spec_from_file_location("pipeline_inventory_under_test", local)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def inventory(inventory_module):
    if not (ROOT / "gui/case_studies.json").is_file():
        pytest.skip("Actual project repository is unavailable; no substitute scientific fixture.")
    return inventory_module.discover_inventory(ROOT)


def test_registered_configurations_are_exact_declared_profiles(inventory):
    registry = _load(ROOT / "gui/case_studies.json")
    expected = set()
    for study in registry["studies"]:
        sites = _load(ROOT / study["design"])["sites"] if study.get("sites_from_design") else study.get("sites", [])
        for site in sites:
            expected.update((study["study_id"], site["site_id"], profile)
                            for profile in site.get("profiles", study.get("profiles", [])))
    actual = {(c["study_id"], c["site_id"], c["profile"]) for c in inventory["configurations"]}
    assert actual == expected
    assert len(actual) == len(inventory["configurations"])


def test_gui_executions_keep_exact_frozen_context_and_solver(inventory):
    actual = [e for e in inventory["executions"] if e["classification"] == "gui_job"]
    assert actual
    job_ids = {j["job_id"] for j in inventory["jobs"]}
    for execution in actual:
        assert execution["job_id"] in job_ids
        plan = _load(ROOT / "outputs_h2/gui_runs" / execution["job_id"] / "plan.json")
        native = _load(Path(execution["metadata_path"]))
        child = next(p for p in plan["execution_plans"]
                     if Path(execution["directory"]).is_relative_to(Path(p["output_directory"])))
        assert (execution["study_id"], execution["site_id"], execution["profile"]) == (
            child["study_id"], child["site_id"], child["profile_id"])
        assert execution["scenario"] == native["scenario"]
        assert execution["solver"] == native["result"]["solver_name"]
        assert execution["input_sha256"] == native["input"]["sha256"]
        assert execution["frozen_plan_integrity"] == "matches"
        assert not execution["identity_conflict"]


def test_each_physical_native_run_is_independent_not_collapsed(inventory):
    physical = {str(p.parent.resolve()) for p in (ROOT / "outputs_h2").rglob("run_metadata.json")
                if "/evidence/code/" not in "/" + p.relative_to(ROOT).as_posix()}
    actual = [e["directory"] for e in inventory["executions"]]
    assert len(actual) == len(set(actual))
    assert set(actual) == physical
    pairs = {}
    for e in inventory["executions"]:
        if e["classification"] == "gui_job":
            pairs.setdefault((e["site_id"], e["profile"], e["scenario"]), set()).add(e["job_id"])
    assert any(len(ids) > 1 for ids in pairs.values()), "Real repeated executions must remain separately bound."


def test_software_fixtures_and_retired_results_never_selectable(inventory):
    fixtures = [e for e in inventory["executions"] if e["classification"] == "software_fixture"]
    assert fixtures
    assert all(not e["selectable"] for e in fixtures)
    retired = set(_load(ROOT / "gui/data_snapshot/retired_results.json")["files"])
    for e in inventory["executions"]:
        name = Path(e["metadata_path"]).relative_to(ROOT).as_posix()
        if name in retired:
            assert e["classification"] == "retired"
            assert not e["selectable"]
    assert inventory["snapshot"]["retired_metadata_count"] > 0
    assert inventory["snapshot"]["declared_missing_metadata_count"] > 0


def test_representative_real_paths_are_distinct(inventory):
    executions = inventory["executions"]
    assert any(e["site_id"] == "huelva_la_rabida" and e["selectable"] for e in executions)
    assert any(e["site_id"] == "namibia" and e["classification"] == "registered" for e in executions)
    assert any(e["solver"] == "gurobi" and e["number_of_hours"] == 168 and e["classification"] == "historical_unregistered" for e in executions)
    assert any(e["profile"] == "D1" and e["classification"] == "gui_job" for e in executions)
    assert any(c["profile"] == "D2" and c["metadata_exists"] for c in inventory["configurations"])
    # No current D2 saved annual run is manufactured from a valid configuration.
    assert not any(e["profile"] == "D2" and e["classification"] == "gui_job" for e in executions)


def test_battery_enabled_zero_is_not_disabled_or_missing(inventory):
    zero = [e for e in inventory["executions"] if e["job_id"] == "20261021_150949UTC_d7d524aa896a"]
    assert len(zero) == 4
    assert {e["scenario"] for e in zero} == {"reference", "red_monthly", "red_hourly", "off_grid"}
    for e in zero:
        assert e["battery_enabled"] is True
        assert e["battery_state"] == "enabled_optimal_zero"
        assert e["battery_energy_capacity_mwh"] == e["battery_power_capacity_mw"] == 0
        assert e["status"] == "optimal"
        assert e["optimality_gap_fraction"] == 0
        assert e["optimization_class"] == "MILP"
        assert e["battery_configuration"]["charge_efficiency"] == 0.954
    assert any(e["classification"] == "gui_job" and not e["battery_enabled"] for e in inventory["executions"])


def test_real_archived_battery_status_is_unknown_when_not_explicitly_recorded(inventory):
    archived=[e for e in inventory['executions'] if e.get('battery_status_basis')=='battery_not_in_archived_metadata_schema']
    assert archived
    assert all(e['battery_enabled'] is None and e['battery_state']=='not_recorded_in_historical_schema' for e in archived)


def test_namibia_oat_uses_its_actual_baseline_and_intervention(inventory):
    rows = [e for e in inventory["executions"] if e["classification"] == "registered"
            and e["sensitivity_parameter"] == "uniform_real_wacc_fraction"]
    assert len(rows) == 6
    assert {e["sensitivity_value"] for e in rows} == {0.07, 0.15}
    assert {e["profile"] for e in rows} == {"D0"}
    for e in rows:
        metadata = _load(Path(e["sensitivity_metadata_path"]))
        assert metadata["baseline_parameter_values"]["uniform_real_wacc_fraction"] == 0.11
        assert e["sensitivity_unit"] == "fraction"
        assert e["sensitivity_case"]["value"] in (0.07, 0.15)
        assert Path(e["sensitivity_metadata_path"]).parent.joinpath("runs/baseline", e["scenario"], "run_metadata.json").is_file()


def test_preflight_is_not_relabelled_executed_reassessment(inventory):
    preflight = [a for a in inventory["assessments"] if a["classification"] == "preflight_only"]
    assert len(preflight) == 6
    assert all(a["new_emission_result_created"] is False and a["solver_run"] is False for a in preflight)
    assert {Path(a["path"]).parts[-5] for a in preflight} == {"emissions_preflight_20261018"}
    policies = [a for a in inventory["assessments"] if a["classification"] == "active_display_revaluation_policy"]
    assert len(policies) == 1
    assert policies[0]["study_id"] == "eu_2024"


def test_discovery_changes_no_project_metadata(inventory_module):
    if not ROOT.is_dir():
        pytest.skip("Actual repository unavailable")
    paths = [ROOT / "gui/case_studies.json", ROOT / "gui/data_snapshot/retired_results.json"]
    paths.extend((ROOT / "outputs_h2").rglob("run_metadata.json"))
    before = {str(p): (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    result = inventory_module.discover_inventory(ROOT)
    after = {str(p): (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    assert result["solver_calls"] == 0
    assert before == after


def test_retirement_guard_with_explicit_software_fixture(tmp_path, inventory_module, inventory):
    """Software fixture: copied real bytes, manufactured retirement instruction."""
    source = next(e for e in inventory["executions"] if e["classification"] == "gui_job")
    relative = Path("outputs_h2/hamburg_moorburg/D0/reference/run_metadata.json")
    copied = tmp_path / relative
    copied.parent.mkdir(parents=True)
    copied.write_bytes(Path(source["metadata_path"]).read_bytes())
    (copied.parent / "summary.csv").write_bytes(Path(source["summary_path"]).read_bytes())
    retired = tmp_path / "gui/data_snapshot/retired_results.json"
    retired.parent.mkdir(parents=True)
    retired.write_text(json.dumps({"files": {relative.as_posix(): hashlib.sha256(copied.read_bytes()).hexdigest()}}), encoding="utf-8")
    result = inventory_module.discover_inventory(tmp_path)
    assert len(result["executions"]) == 1
    assert result["executions"][0]["classification"] == "retired"
    assert result["executions"][0]["selectable"] is False
