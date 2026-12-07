"""Synthetic software fixtures only: no scientific data and no solver calls."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest


MODULE = Path(__file__).resolve().parents[1] / "gui" / "pipeline_provenance.py"
SPEC = importlib.util.spec_from_file_location("tested_pipeline_provenance", MODULE)
PROVENANCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROVENANCE)


@pytest.fixture
def tmp_path(tmp_path_factory):
    # Short fixture names avoid Windows' legacy path-length limit in the
    # user's long OneDrive workspace. Data remain explicitly synthetic.
    return tmp_path_factory.mktemp("s")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"path": str(path), "sha256": sha(path)}


def write_text(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")
    return {"path": str(path), "sha256": sha(path)}


@pytest.fixture
def synthetic_job(tmp_path):
    """Deliberately artificial location/profile/values, never a model fixture."""
    root = tmp_path / "synthetic_repo"
    job = root / "outputs_h2" / "gui_runs" / "SYNTHETIC"
    frozen = job / "evidence" / "profile_000"
    code = job / "evidence" / "code"
    output = job / "runs" / "000_TEST_PROFILE"
    directory = output / "runs" / "baseline" / "reference"
    original = write_text(root / "input_data" / "synthetic.csv", "timestamp,test_value\nfixture,17\n")
    frozen_input = write_text(frozen / "input.csv", Path(original["path"]).read_text())
    source_meta = write_json(frozen / "input.metadata.json", {
        "schema_version": "SYNTHETIC", "input_sha256": frozen_input["sha256"],
        "emission_factor_mode": "SYNTHETIC_ONLY", "site_id": "TEST_SITE", "profile": "TEST_PROFILE"})
    design = write_json(frozen / "design.json", {"synthetic_software_fixture": True})
    cases = write_text(frozen / "cases.csv", "case_id,parameter\nbaseline,baseline\n")
    code_files = []
    for name in ("run_h2_sensitivity.py", "opt_hydrogen_functions.py"):
        code_files.append(write_text(code / name, "# Synthetic inert provenance bytes; never execute.\n"))
    baseline = write_json(output / "case_inputs" / "baseline_configuration.json", {
        "model_parameters": {"synthetic.scalar": {"value": 17, "unit": "synthetic_units"}}})
    case_input = write_text(output / "case_inputs" / "baseline.csv", "timestamp,test_value\nfixture,17.0\n")
    actual_contract = write_json(output / "case_inputs" / "baseline.metadata.json", {
        "input_sha256": case_input["sha256"], "emission_factor_mode": "SYNTHETIC_ONLY",
        "parent_input": {"path": frozen_input["path"], "sha256": frozen_input["sha256"],
                         "metadata_path": source_meta["path"], "metadata_sha256": source_meta["sha256"]},
        "baseline_configuration": baseline,
        "case_transformation": {"parameter": "baseline", "operation": "unchanged"}})
    metadata = {"scenario": "reference", "input": {
        "source_path": case_input["path"], "sha256": case_input["sha256"],
        "emission_factor_metadata": {"source_path": actual_contract["path"], "sha256": actual_contract["sha256"]},
        "sensitivity_provenance": {"baseline_configuration": baseline}}}
    write_json(directory / "run_metadata.json", metadata)
    write_text(directory / "summary.csv", "fixture_marker\nSYNTHETIC_SOFTWARE_ONLY\n")
    write_text(directory / "validated_input.csv", "fixture_marker\nSYNTHETIC_SOFTWARE_ONLY\n")
    write_text(directory / "hourly_operation.csv", "fixture_marker\nSYNTHETIC_SOFTWARE_ONLY\n")
    selected = {"repo_root": str(code), "output_directory": str(output), "model_python": "NEVER_EXECUTED_PYTHON",
                "study_id": "TEST_STUDY", "site_id": "TEST_SITE", "profile_id": "TEST_PROFILE",
                "input": frozen_input, "source_metadata": source_meta, "design": design, "cases": cases,
                "scenarios": ["reference"], "solver": "SYNTHETIC_NO_SOLVER",
                "metadata_kind": "source_contract", "code_sha256": {Path(x["path"]).name: x["sha256"] for x in code_files}}
    receipts = [{"original": str(root / "original" / Path(x["path"]).name), "copy": x["path"], "sha256": x["sha256"]}
                for x in [*code_files, frozen_input, source_meta, design]]
    plan = {"job_id": job.name, "execution_plans": [selected], "source_receipts": receipts}
    write_json(job / "plan.json", plan)
    write_text(job / "plan.sha256", sha(job / "plan.json") + "\n")
    # Expected historical argv is written explicitly, independently of the
    # implementation helper; assertions exercise binding under mutations.
    command = {"shell": False, "argv": ["NEVER_EXECUTED_PYTHON", str(code / "run_h2_sensitivity.py"),
        "--input", frozen_input["path"], "--cases", cases["path"], "--output-dir", str(output),
        "--solver", "SYNTHETIC_NO_SOLVER", "--scenarios", "reference", "--emission-factor-metadata", source_meta["path"]]}
    write_json(frozen / "native_command.json", command)
    return {"root": root, "job": job, "directory": directory, "metadata": metadata, "plan": plan,
            "selected": selected, "frozen": frozen, "code": code, "original": original,
            "contract": Path(actual_contract["path"]), "command": command}


def result(fixture):
    return PROVENANCE.build_run_provenance(fixture["root"], fixture["directory"], fixture["metadata"])


def save_plan(fixture):
    write_json(fixture["job"] / "plan.json", fixture["plan"])
    write_text(fixture["job"] / "plan.sha256", sha(fixture["job"] / "plan.json") + "\n")


def test_synthetic_job_binds_exact_execution_and_own_baseline(synthetic_job):
    bound = result(synthetic_job)
    assert bound["code_binding"] == "frozen_job_verified"
    assert bound["execution_binding"] == "verified"
    assert bound["job_id"] == "SYNTHETIC"
    assert bound["selected_plan"]["profile_id"] == "TEST_PROFILE"
    assert bound["input_metadata"]["site_id"] == "TEST_SITE"
    assert bound["source_contract"]["case_transformation"]["operation"] == "unchanged"
    assert bound["baseline_configuration"]["model_parameters"]["synthetic.scalar"]["value"] == 17
    assert len(bound["code_files"]) == 2
    assert not bound["issues"]


def test_altered_plan_is_not_used(synthetic_job):
    synthetic_job["plan"]["execution_plans"][0]["profile_id"] = "WRONG_PROFILE"
    write_json(synthetic_job["job"] / "plan.json", synthetic_job["plan"])
    bound = result(synthetic_job)
    assert bound["code_binding"] == "mismatch"
    assert bound["selected_plan"] == {}
    assert any(x["role"] == "job_plan" and x["integrity"] == "mismatch" for x in bound["evidence"])


def test_altered_frozen_code_fails_binding(synthetic_job):
    write_text(synthetic_job["code"] / "opt_hydrogen_functions.py", "# CHANGED SYNTHETIC BYTES\n")
    bound = result(synthetic_job)
    assert bound["code_binding"] == "mismatch"
    assert any(x["integrity"] == "mismatch" for x in bound["code_files"])


def test_current_original_change_does_not_replace_frozen_input(synthetic_job):
    write_text(Path(synthetic_job["original"]["path"]), "CURRENT FILE DIFFERS; HISTORICAL COPY IS INTACT\n")
    write_text(synthetic_job["root"] / "opt_hydrogen_functions.py", "# Today's code is unrelated.\n")
    bound = result(synthetic_job)
    assert bound["code_binding"] == "frozen_job_verified"
    assert all(str(synthetic_job["code"]) in x["path"] for x in bound["code_files"])


@pytest.mark.parametrize("filename", ["input.csv", "input.metadata.json", "design.json", "cases.csv"])
def test_changed_frozen_contract_blocks_execution_binding(synthetic_job, filename):
    write_text(synthetic_job["frozen"] / filename, "CHANGED SYNTHETIC CONTRACT\n")
    bound = result(synthetic_job)
    assert bound["code_binding"] == "mismatch"
    assert bound["execution_binding"] == "mismatch"


def test_wrong_runner_command_does_not_claim_frozen_execution(synthetic_job):
    synthetic_job["command"]["argv"][1] = str(synthetic_job["root"] / "run_h2_sensitivity.py")
    write_json(synthetic_job["frozen"] / "native_command.json", synthetic_job["command"])
    bound = result(synthetic_job)
    assert bound["native_command_matches_plan"] is False
    assert bound["code_binding"] == "mismatch"


def test_shell_command_is_not_equivalent_to_native_argv(synthetic_job):
    synthetic_job["command"]["shell"] = True
    write_json(synthetic_job["frozen"] / "native_command.json", synthetic_job["command"])
    assert result(synthetic_job)["code_binding"] == "mismatch"


@pytest.mark.parametrize("flags", [["--continue-on-infeasible"],
                                 ["--continue-on-infeasible", "--solver-output"]])
def test_legacy_workflow_flags_do_not_change_model_argument_binding(synthetic_job, flags):
    command = synthetic_job["command"]
    command["argv"][12:12] = flags
    write_json(synthetic_job["frozen"] / "native_command.json", command)
    bound = result(synthetic_job)
    assert bound["execution_binding"] == "verified"
    assert bound["legacy_runner_flags"] == flags
    command["argv"][9] = "CHANGED_SOLVER"
    write_json(synthetic_job["frozen"] / "native_command.json", command)
    assert result(synthetic_job)["execution_binding"] == "mismatch"


def test_new_plan_binds_workflow_flags_exactly(synthetic_job):
    flags = ["--continue-on-infeasible", "--solver-output"]
    synthetic_job["selected"]["runner_flags"] = flags
    save_plan(synthetic_job)
    assert result(synthetic_job)["native_command_matches_plan"] is False
    synthetic_job["command"]["argv"][12:12] = flags
    write_json(synthetic_job["frozen"] / "native_command.json", synthetic_job["command"])
    bound = result(synthetic_job)
    assert bound["native_command_matches_plan"] is True
    assert bound["execution_binding"] == "verified"


def test_changed_native_sidecar_remains_visible_as_mismatch(synthetic_job):
    write_json(synthetic_job["contract"], {"input_sha256": "SYNTHETIC_WRONG_HASH"})
    bound = result(synthetic_job)
    assert bound["source_contract"] == {}
    assert bound["execution_binding"] == "mismatch"
    assert bound["code_binding"] == "mismatch"


def test_changed_actual_solver_input_is_not_hidden_by_intact_frozen_original(synthetic_job):
    write_text(Path(synthetic_job["metadata"]["input"]["source_path"]), "TAMPERED_SYNTHETIC_VARIANT_INPUT\n")
    bound = result(synthetic_job)
    assert bound["execution_binding"] == "mismatch"
    assert bound["code_binding"] == "mismatch"
    assert any(x["role"] == "model_input" and x["integrity"] == "mismatch" for x in bound["evidence"])


def test_changed_own_baseline_configuration_is_not_substituted(synthetic_job):
    snapshot = synthetic_job["metadata"]["input"]["sensitivity_provenance"]["baseline_configuration"]
    write_json(Path(snapshot["path"]), {"model_parameters": {"SYNTHETIC_WRONG_BASE": 999}})
    bound = result(synthetic_job)
    assert bound["baseline_configuration"] == {}
    assert bound["execution_binding"] == "mismatch"
    assert bound["code_binding"] == "mismatch"


def test_wrong_child_output_and_duplicate_children_are_not_silently_selected(synthetic_job):
    synthetic_job["selected"]["output_directory"] = str(synthetic_job["job"] / "runs" / "OTHER_PROFILE")
    save_plan(synthetic_job)
    assert result(synthetic_job)["selected_plan"] == {}
    synthetic_job["selected"]["output_directory"] = str(synthetic_job["directory"].parents[2])
    synthetic_job["plan"]["execution_plans"].append(dict(synthetic_job["selected"]))
    save_plan(synthetic_job)
    bound = result(synthetic_job)
    assert bound["code_binding"] == "ambiguous"
    assert bound["selected_plan"] == {}


def test_outside_root_path_is_rejected_without_reading_it(synthetic_job):
    outside = synthetic_job["root"].parent / "OUTSIDE_SENTINEL.txt"
    outside.write_text("never read this as repository evidence")
    synthetic_job["plan"]["source_receipts"].append({"original": str(outside), "copy": str(outside), "sha256": sha(outside)})
    save_plan(synthetic_job)
    bound = result(synthetic_job)
    item = next(x for x in bound["evidence"] if x["path"] == str(outside))
    assert item["integrity"] == "outside_repository" and item["sha256"] is None
    assert bound["code_binding"] == "mismatch"
    with pytest.raises(ValueError, match="außerhalb"):
        PROVENANCE.build_run_provenance(synthetic_job["root"], outside.parent, {})


def test_large_raw_sources_are_explicitly_unchecked(synthetic_job):
    large = write_text(synthetic_job["code"] / "synthetic_large_raw.csv", "SYNTHETIC_ONLY\n" * 30000)
    synthetic_job["plan"]["source_receipts"].append({"original": large["path"], "copy": large["path"], "sha256": large["sha256"]})
    save_plan(synthetic_job)
    bound = result(synthetic_job)
    item = next(x for x in bound["source_receipts"] if x["path"] == large["path"])
    assert item["integrity"] == "not_checked" and item["sha256"] is None
    assert bound["code_binding"] == "frozen_job_verified"  # Code evidence is separate from raw-source integrity.


def test_disk_metadata_prevents_stale_selection(synthetic_job):
    passed = dict(synthetic_job["metadata"], scenario="SYNTHETIC_WRONG_SCENARIO")
    bound = PROVENANCE.build_run_provenance(synthetic_job["root"], synthetic_job["directory"], passed)
    assert bound["code_binding"] == "frozen_job_verified"
    assert any("Übergebene Metadaten" in x for x in bound["issues"])


def test_legacy_sidecar_is_hash_linked_and_not_execution_logged(tmp_path):
    root = tmp_path / "SYNTHETIC_LEGACY"
    original = write_text(root / "input_data" / "synthetic.csv", "SYNTHETIC_INPUT\n")
    directory = root / "outputs_h2" / "legacy" / "reference"
    metadata = {"input": {"source_path": original["path"], "sha256": original["sha256"]}}
    write_json(directory / "run_metadata.json", metadata)
    for name in ("summary.csv", "validated_input.csv", "hourly_operation.csv"):
        write_text(directory / name, "SYNTHETIC_SOFTWARE_ONLY\n")
    sidecar = root / "input_data" / "synthetic_metadata.json"
    write_json(sidecar, {"output": {"input_sha256": original["sha256"]}, "sources": {"synthetic": True}})
    bound = PROVENANCE.build_run_provenance(root, directory, metadata)
    assert bound["code_binding"] == "missing"
    assert bound["source_contract"] == {}
    assert bound["input_metadata"]["sources"]["synthetic"] is True
    assert bound["input_metadata_binding"] == "sidecar_links_recorded_input_hash_not_execution_logged"
    assert any("nicht protokolliert" in x for x in bound["issues"])
    write_json(sidecar, {"output": {"input_sha256": "WRONG_SYNTHETIC_HASH"}})
    assert PROVENANCE.build_run_provenance(root, directory, metadata)["input_metadata"] == {}


def test_archive_requires_selected_native_manifest_entry(tmp_path):
    root = tmp_path / "SYNTHETIC_ARCHIVE_REPO"
    archive = root / "outputs_h2" / "archive"
    directory = archive / "runs" / "TEST_SITE" / "reference"
    input_file = write_text(archive / "evidence" / "synthetic.csv", "SYNTHETIC_INPUT\n")
    metadata = {"input": {"source_path": input_file["path"], "sha256": input_file["sha256"]}}
    native = write_json(directory / "run_metadata.json", metadata)
    for name in ("summary.csv", "validated_input.csv", "hourly_operation.csv"):
        write_text(directory / name, "SYNTHETIC_SOFTWARE_ONLY\n")
    code = write_text(archive / "evidence" / "code_snapshot" / "opt_hydrogen_functions.py", "# Inert archived synthetic bytes.\n")
    manifest = {str(Path(native["path"]).relative_to(archive).as_posix()): native["sha256"],
                "evidence/code_snapshot/opt_hydrogen_functions.py": code["sha256"]}
    write_json(archive / "archive_manifest.json", manifest)
    bound = PROVENANCE.build_run_provenance(root, directory, metadata)
    assert bound["code_binding"] == "archived_manifest_verified"
    assert bound["archive"]["external_manifest_anchor"] == "not_recorded"
    del manifest[str(Path(native["path"]).relative_to(archive).as_posix())]
    write_json(archive / "archive_manifest.json", manifest)
    assert PROVENANCE.build_run_provenance(root, directory, metadata)["code_binding"] == "missing"
