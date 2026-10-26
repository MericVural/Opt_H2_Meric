"""Existing source-material bindings; no scientific data or solver is generated."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys

import pytest


ROOT = Path(os.environ.get("H2_PIPELINE_REAL_ROOT", r"C:\Forschungsarbeit\Opt_H2_Meric-h2"))
STAGED = Path(__file__).resolve().parents[1]
REVIEW = Path("outputs_h2/eu_case_studies/historical_2024/step19/parameter_consistency_review/PARAMETERKONSISTENZ_2024_BELEGE.json")
MANIFEST = REVIEW.with_name("source_manifest.json")
RECOVERY = Path("docs/literatur/materialien/pipeline_quellen_wiederfund_20261022/source_recovery.json")


@pytest.fixture(scope="module")
def module():
    spec = importlib.util.spec_from_file_location("source_recovery_flow_under_test", STAGED / "gui/pipeline_file_flow.py")
    target = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(target)
    return target


@pytest.fixture
def tmp_path(tmp_path_factory):
    # Keep the real nested archive layout below Windows' path length limit.
    return tmp_path_factory.mktemp("s")


@pytest.fixture(scope="module")
def pipelines():
    if not (ROOT / "gui/pipeline_model.py").is_file():
        pytest.skip("Real project unavailable; no fabricated scientific substitute")
    sys.path.insert(0, str(ROOT))
    from gui.pipeline_model import build_result_pipeline
    directories = {
        "HH":"outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a/runs/000_D0/runs/baseline/reference",
        "HU":"outputs_h2/gui_runs/20261019_200910UTC_4d3a15324dc4/runs/000_D0/runs/baseline/reference",
        "NA":"outputs_h2/namibia_case_study/scenarios_wacc11/S0_reference",
    }
    return {name:build_result_pipeline(ROOT, ROOT / path) for name,path in directories.items()}


def materials(flow):
    return flow["steps"][0]["source_material"]


@pytest.mark.parametrize("name,expected_wacc", [("HH",0.013),("HU",0.036)])
def test_real_eu_retrospective_sources_keep_actual_selected_parameters(module, pipelines, name, expected_wacc):
    pipeline = pipelines[name]
    before = copy.deepcopy(pipeline["parameters"])
    flow = module.build_file_flow(pipeline, ROOT)
    refs = materials(flow)
    assert {a["source_id"] for a in refs} == {"brandt_supplement","irena_finance","regulatory_factor"}
    assert all(a["binding"] == "retrospective_source_evidence" for a in refs)
    assert all(a["historical_execution_claim"] is False for a in refs)
    finance = next(a for a in refs if a["source_id"] == "irena_finance")
    pv = next(r for r in finance["detail"]["selected_parameters"] if r["field"] == "technologies.pv.real_wacc_fraction")
    assert pv["value"] == expected_wacc
    assert pv["reference_year"] == 2021
    assert pipeline["parameters"] == before
    assert not any("RPGC_2024" in str(a["path"]) or "EurObservER" in str(a["path"]) for a in refs)


def test_real_materials_are_not_claimed_as_raw_or_script_inputs(module, pipelines):
    flow = module.build_file_flow(pipelines["HH"], ROOT)
    reference_paths = {a["path"] for a in materials(flow)}
    for step in flow["steps"]:
        assert not any(a.get("path") in reference_paths for a in step["inputs"] + step["outputs"])
        for script in step["scripts"]:
            assert not any(a.get("path") in reference_paths for a in script.get("inputs", []))
    assert flow["read_only"] and flow["solver_calls"] == 0


def test_real_missing_pdf_is_not_replaced_by_receipt_or_extract_claim(module, pipelines):
    flow = module.build_file_flow(pipelines["HU"], ROOT)
    regulatory = [a for a in materials(flow) if a["source_id"] == "regulatory_factor"]
    pdf = next(a for a in regulatory if a["detail"]["material_kind"] == "external_original")
    if not Path(pdf["path"]).exists():
        assert pdf["status"] == "missing" and pdf["sha256"] is None
    extract = next(a for a in regulatory if a["detail"]["material_kind"] == "archived_text_extract")
    assert Path(extract["path"]).is_file()
    assert extract["expected_sha256"] is None
    assert extract["status"] == "observed_unbound"
    assert extract["source_url"] is None
    assert extract["detail"]["external_source_url"].startswith("https://")
    assert "kein Original-PDF" in extract["role"]
    receipts = flow["steps"][0]["evidence"]
    assert any(str(a["path"]).endswith("EU2023_1185_original_2023.pdf.receipt.json") for a in receipts)
    assert any(Path(a["path"]).name == REVIEW.name for a in receipts)


def test_real_namibia_retains_own_proxy_and_financing_limits(module, pipelines):
    flow = module.build_file_flow(pipelines["NA"], ROOT)
    assert {a["source_id"] for a in materials(flow)} == {"brandt_supplement"}
    assert not any("IRENA" in str(a["path"]) for a in materials(flow))
    explanation = next(a for a in flow["steps"][0]["evidence"] if "FALLSTUDIE_NAMIBIA.md" in str(a["path"]))
    assert explanation["binding"] == "retrospective_source_evidence"
    assert "11-%" in explanation["detail"]["limits"]
    assert any(a["path"] is None and "weather" in a["role"] for a in flow["steps"][0]["inputs"])
    assert all("WACC_appendix" not in str(a["path"]) for a in flow["steps"][0]["inputs"])


def test_explicit_software_guard_unknown_fixture_gets_no_default_source(module):
    flow = module.build_file_flow({"mode":"result","metadata":{},"provenance":{},"parameters":[]}, ROOT)
    assert materials(flow) == []
    assert flow["steps"][0]["evidence"] == []


def _recovery_fixture(tmp_path):
    """Structure guard with real archived review and recovered original bytes."""
    review_bytes = (ROOT / REVIEW).read_bytes()
    review_target = tmp_path / REVIEW
    review_target.parent.mkdir(parents=True)
    review_target.write_bytes(review_bytes)
    manifest_bytes = (ROOT / MANIFEST).read_bytes()
    manifest_target = tmp_path / MANIFEST
    manifest_target.write_bytes(manifest_bytes)
    recovery_source = STAGED / RECOVERY
    if not recovery_source.is_file():
        pytest.skip("Real source recovery not available; no fabricated original")
    recovered = json.loads(recovery_source.read_text(encoding="utf-8-sig"))
    row = next(r for r in recovered["sources"] if r.get("file") == "IRENA_WACC_appendix_2023_real2021.pdf" and r.get("classification") == "historical_bytes_recovered")
    row = copy.deepcopy(row)
    source_file = STAGED / row["recovered_path"]
    if not source_file.is_file():
        pytest.skip("Real recovered original bytes unavailable")
    target = tmp_path / row["recovered_path"]
    target.parent.mkdir(parents=True)
    shutil.copyfile(source_file, target)
    row["historical_manifest"] = str(manifest_target)
    row["historical_manifest_sha256"] = hashlib.sha256(manifest_bytes).hexdigest()
    recovery_target = tmp_path / RECOVERY
    recovery_target.parent.mkdir(parents=True, exist_ok=True)
    recovery_target.write_text(json.dumps({"sources":[row]}), encoding="utf-8")
    pipeline = {"mode":"result","metadata":{},"provenance":{},"parameters":[{"field":"guard.source_reference", "source":"IRENA Appendix 2023"}]}
    return pipeline, recovery_target, row


@pytest.mark.parametrize("filename", ["IRENA_WACC_appendix_2023_real2021.pdf", "Brandt2024_supplement.pdf"])
def test_actual_staged_recovery_is_bound_to_actual_historical_source_manifest(filename):
    """Real recovered bytes and unchanged real review/manifest; no install required."""
    recovery = json.loads((STAGED / RECOVERY).read_text(encoding="utf-8-sig"))
    manifest_bytes = (ROOT / MANIFEST).read_bytes()
    manifest = json.loads(manifest_bytes)
    review = json.loads((ROOT / REVIEW).read_text(encoding="utf-8-sig"))
    recovered = next(r for r in recovery["sources"] if r["file"] == filename)
    original = next(r for r in manifest if r["file"] == filename)
    reviewed = next(r for r in review["sources"] if r["file"] == filename)
    assert Path(recovered["historical_manifest"]).resolve() == (ROOT / MANIFEST).resolve()
    assert recovered["historical_manifest_sha256"] == hashlib.sha256(manifest_bytes).hexdigest()
    assert original["sha256"] == reviewed["sha256"] == recovered["original_expected_sha256"] == recovered["actual_sha256"]
    assert original["requested_url"] == reviewed["requested_url"] == recovered["source_url"]
    assert recovered["classification"] == "historical_bytes_recovered"
    assert hashlib.sha256((STAGED / recovered["recovered_path"]).read_bytes()).hexdigest() == original["sha256"]


def test_explicit_software_guard_recovered_original_requires_actual_same_bytes(module, tmp_path):
    pipeline, _, row = _recovery_fixture(tmp_path)
    flow = module.build_file_flow(pipeline, tmp_path)
    recovered = next(a for a in materials(flow) if a.get("recovered_original_bytes"))
    assert recovered["sha256"] == row["original_expected_sha256"]
    assert recovered["status"] == "matches"
    assert recovered["binding"] == "retrospective_source_evidence"
    assert recovered["historical_execution_claim"] is False
    assert not any(a["detail"]["material_kind"] == "external_original" for a in materials(flow))
    assert next(a for a in flow["steps"][0]["evidence"] if a.get("detail", {}).get("material_kind") == "external_original")["status"] == "missing"
    # A modified payload with a stale successful recovery report cannot pass.
    Path(recovered["path"]).write_bytes(b"EXPLICIT SOFTWARE GUARD: changed archive bytes")
    assert not any(a.get("recovered_original_bytes") for a in materials(module.build_file_flow(pipeline, tmp_path)))


@pytest.mark.parametrize("changed_field,new_value", [("classification","response_does_not_match_historical_bytes"),("historical_manifest_sha256","0" * 64),("original_expected_sha256","0" * 64)])
def test_explicit_software_guard_recovery_needs_historical_review_binding(module, tmp_path, changed_field, new_value):
    pipeline, recovery_target, row = _recovery_fixture(tmp_path)
    row[changed_field] = new_value
    recovery_target.write_text(json.dumps({"sources":[row]}), encoding="utf-8")
    assert not any(a.get("recovered_original_bytes") for a in materials(module.build_file_flow(pipeline, tmp_path)))
