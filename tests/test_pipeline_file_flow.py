"""Read-only file-flow checks using real current and historical project data."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

import pytest


ROOT = Path(os.environ.get("H2_PIPELINE_REAL_ROOT", r"C:\Forschungsarbeit\Opt_H2_Meric-h2"))


@pytest.fixture(scope="module")
def module():
    path = Path(__file__).resolve().parents[1] / "gui/pipeline_file_flow.py"
    spec = importlib.util.spec_from_file_location("file_flow_under_test", path)
    target = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target)
    return target


@pytest.fixture(scope="module")
def model():
    if not (ROOT / "gui/pipeline_model.py").is_file():
        pytest.skip("Actual project unavailable; no fabricated scientific substitute")
    sys.path.insert(0, str(ROOT))
    from gui import pipeline_model
    return pipeline_model


@pytest.fixture(scope="module")
def registry(model):
    from gui.case_study_registry import load_registry
    return load_registry(ROOT)


def _items(flow, section):
    return [i for step in flow["steps"] for i in step[section]]


def _step(flow, identity):
    return next(s for s in flow["steps"] if s["id"] == identity)


@pytest.mark.parametrize("site_id,profile", [("hamburg_moorburg", "D1"), ("huelva_la_rabida", "D2")])
def test_real_eu_profile_file_chain_is_site_and_profile_bound(module, model, registry, site_id, profile):
    site = registry.get_site("eu_2024", site_id)
    pipeline = model.build_configured_pipeline(ROOT, site, profile, "red_hourly", battery_enabled=False)
    flow = module.build_file_flow(pipeline, ROOT)
    assert flow["read_only"] and flow["solver_calls"] == 0
    assert [s["id"] for s in flow["steps"]] == ["raw_sources", "preparation", "model_input"]
    chosen = _step(flow, "model_input")["outputs"][0]
    assert chosen["path"] == str(site.profiles[profile].path)
    assert chosen["status"] == "matches"
    assert chosen["binding"] == "configured_input"
    assert f"{site_id}_{profile}" in chosen["path"]
    assert any(f"{site_id}_{profile}_static_factors.csv" in str(i["path"]) for i in _items(flow, "outputs"))
    assert any(f"{site_id}_era5" in str(i["path"]) for i in _step(flow, "raw_sources")["inputs"])
    raw = _step(flow, "raw_sources")["inputs"]
    source_zone = pipeline["metadata"]["input"]["country_code"]
    assert any(f"_{source_zone}-2024-hourly.csv" in str(i["path"]) for i in raw)
    assert not any("D0_static_factors.csv" in str(i["path"]) for i in _items(flow, "outputs"))
    assert any(profile in calc and "Lieferprofil" in calc for calc in _step(flow, "preparation")["calculations"])
    scripts = _step(flow, "preparation")["scripts"]
    assert any(Path(s["path"]).name == "prepare_eu_dynamic_inputs.py" for s in scripts)
    assert any(Path(s["path"]).name == "prepare_electricitymaps_emission_factors.py" for s in scripts)
    assert all(s["execution"] == "not_executed_by_normal_gui_calculate" for s in scripts)
    assert all(s["binding"] != "executed" for s in scripts)
    assert _step(flow, "model_input")["next_step"] == "execution"


def test_real_eu_acquisition_receipts_follow_declared_national_source(module, model, registry):
    site = registry.get_site("eu_2024", "huelva_la_rabida")
    pipeline = model.build_configured_pipeline(ROOT, site, "D2", "reference", battery_enabled=False)
    flow = module.build_file_flow(pipeline, ROOT)
    paths = [str(a["path"]).replace("\\", "/") for a in _step(flow, "raw_sources")["inputs"]]
    assert any("redata/price/spot600_2024" in p for p in paths)
    assert not any("smard/price/" in p for p in paths)
    assert not any("hamburg_moorburg_era5" in p for p in paths)


def test_real_frozen_job_keeps_actual_input_and_reused_preparation(module, model):
    directory = ROOT / "outputs_h2/gui_runs/20261019_185137UTC_20ac48b20fbd/runs/000_D1/runs/baseline/red_hourly"
    if not directory.is_dir():
        pytest.skip("Actual recorded D1 job not present")
    pipeline = model.build_result_pipeline(ROOT, directory, identity={"study_id":"eu_2024", "site_id":"hamburg_moorburg", "profile":"D1"})
    flow = module.build_file_flow(pipeline, ROOT)
    target = _step(flow, "model_input")["outputs"][0]
    selected = pipeline["provenance"]["selected_plan"]["input"]
    receipt = next(r for r in pipeline["provenance"]["source_receipts"] if r["path"] == selected["path"])
    assert target["path"] == receipt["original_path"]
    assert target["expected_sha256"] == selected["sha256"]
    assert target["binding"] == "recorded_original_profile_input"
    assert "hamburg_moorburg_D1_dynamic_factors.csv" in target["path"]
    assert target["path"] != pipeline["metadata"]["input"]["source_path"]
    assert target["status"] == "matches"
    assert any(e["path"] == selected["path"] and e["binding"] == "verified_later_frozen_copy" for e in _step(flow,"model_input")["evidence"])
    assert not any("case_inputs" in str(i.get("path")) for i in _items(flow,"outputs"))
    assert not any("baseline.csv" in str(i.get("path")) for i in _items(flow,"inputs"))
    assert not any("baseline.metadata.json" in str(i.get("path")) for i in _items(flow,"outputs"))
    assert _step(flow, "preparation")["status"] == "reused"
    scripts = _step(flow, "preparation")["scripts"]
    assert scripts and all(s["execution"] != "executed" for s in scripts)
    assert any("/evidence/code/" in s["path"].replace("\\", "/") for s in scripts)
    dynamic = next(s for s in scripts if Path(s["path"]).name == "prepare_eu_dynamic_inputs.py")
    assert dynamic["outputs"][0]["path"] == receipt["original_path"]


def test_real_legacy_cli_keeps_actual_source_without_invented_gui_upstream(module, model):
    directory = ROOT / "outputs_h2/namibia_case_study/scenarios_wacc11/S1_red_monthly"
    pipeline = model.build_result_pipeline(ROOT, directory, identity={"study_id":"namibia", "site_id":"namibia", "profile":"D0"})
    flow = module.build_file_flow(pipeline, ROOT)
    final = _step(flow,"model_input")
    assert final["outputs"][0]["path"] == pipeline["metadata"]["input"]["source_path"]
    assert final["outputs"][0]["binding"] == "native_recorded_input"
    assert final["evidence"] == []


def test_real_namibia_legacy_preserves_tmy_proxy_and_unknown_raw_weather(module, model):
    directory = ROOT / "outputs_h2/namibia_case_study/scenarios_wacc11/S1_red_monthly"
    pipeline = model.build_result_pipeline(ROOT, directory, identity={"study_id":"namibia", "site_id":"namibia", "profile":"D0"})
    flow = module.build_file_flow(pipeline, ROOT)
    raw = _step(flow, "raw_sources")["inputs"]
    assert any(Path(i["path"]).name == "gpp_2025_country_pages_numeric.json" for i in raw if i["path"])
    assert any(Path(i["path"]).name == "h2_country_factors.json" for i in raw if i["path"])
    assert any(i["path"] is None and "weather" in i["role"] for i in raw)
    explanations = " ".join(_step(flow, "preparation")["calculations"])
    assert "TMY" in explanations and "2007" in explanations and "2016" in explanations and "2025" in explanations
    assert "128.0 EUR/MWh" in explanations
    assert all("electricitymaps" not in str(i["path"]).lower() for i in raw)
    assert all(s["binding"] == "historical_unproven" for s in _step(flow, "preparation")["scripts"])
    assert any("Legacy-Sidecar" in limit for limit in flow["limits"])


def test_explicit_software_fixture_missing_sources_stay_missing(module):
    """Only a structure/error fixture; contains no fabricated scientific values."""
    pipeline = {"mode":"result", "context":{"site_id":"unknown_fixture"}, "metadata":{}, "provenance":{}}
    flow = module.build_file_flow(pipeline, ROOT)
    assert _step(flow, "model_input")["outputs"][0]["status"] == "not_recorded"
    assert _step(flow, "raw_sources")["inputs"][0]["path"] is None
    assert _step(flow, "preparation")["scripts"] == []
    assert "Standardquelle" in " ".join(flow["limits"])


def test_explicit_software_fixture_outside_root_is_never_read(module):
    pipeline = {"mode":"result", "metadata":{"input":{"source_path":r"C:\Windows\win.ini"}}, "provenance":{}}
    flow = module.build_file_flow(pipeline, ROOT)
    item = _step(flow, "model_input")["outputs"][0]
    assert item["status"] == "outside_repository"
    assert item["sha256"] is None


def test_real_model_input_source_hash_not_replaced_by_current_defaults(module, model, registry):
    site = registry.get_site("eu_2024", "huelva_la_rabida")
    pipeline = model.build_configured_pipeline(ROOT, site, "D1", "red_monthly", battery_enabled=False)
    broken = copy.deepcopy(pipeline)
    broken["metadata"]["input"]["input_sha256"] = "0" * 64
    flow = module.build_file_flow(broken, ROOT)
    assert _step(flow, "model_input")["outputs"][0]["status"] == "mismatch"


def test_discovery_preserves_real_inputs_and_sidecars(module, model, registry):
    site = registry.get_site("eu_2024", "huelva_la_rabida")
    pipeline = model.build_configured_pipeline(ROOT, site, "D2", "reference", battery_enabled=False)
    paths = [site.profiles["D2"].path, site.profiles["D2"].metadata_path]
    before = {str(p):(p.stat().st_mtime_ns,hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    module.build_file_flow(pipeline, ROOT)
    after = {str(p):(p.stat().st_mtime_ns,hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    assert before == after
