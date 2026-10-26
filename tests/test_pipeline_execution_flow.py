"""Synthetic software contracts for file-flow projection; never run a solver."""
from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path
from unittest.mock import patch

import pytest

MODULE = Path(__file__).resolve().parents[1] / "gui/pipeline_execution_flow.py"
SPEC = importlib.util.spec_from_file_location("tested_execution_flow", MODULE)
FLOW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FLOW)


@pytest.fixture
def tmp_path(tmp_path_factory):
    return tmp_path_factory.mktemp("f")


def text(path, content="# SYNTHETIC INERT SOFTWARE FIXTURE\n"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return str(path)


def document(path, value):
    return text(path, json.dumps(value))


def csv_file(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def synthetic(tmp_path):
    root = tmp_path / "r"
    job = root / "outputs_h2/gui_runs/SYNTHETIC"
    output = job / "runs/p"
    directory = output / "runs/baseline/reference"
    original = text(root / "input_data/TEST.csv")
    frozen_input = text(job / "evidence/profile_000/input.csv")
    frozen_md = document(job / "evidence/profile_000/input.metadata.json", {"synthetic": True})
    design = document(job / "evidence/profile_000/design.json", {"synthetic": True})
    cases = text(job / "evidence/profile_000/cases.csv")
    actual = text(output / "case_inputs/baseline.csv")
    sidecar = document(output / "case_inputs/baseline.metadata.json", {"input_sha256": "SYNTHETIC_INPUT_HASH"})
    evidence = []
    for name in ("summary.csv", "run_metadata.json", "hourly_operation.csv", "validated_input.csv"):
        evidence.append({"path": text(directory / name), "role": "native_export", "integrity": "observed_unbound"})
    for name, role in (("plan.json", "job_plan"), ("plan.sha256", "job_plan_digest")):
        evidence.append({"path": text(job / name), "role": role, "integrity": "matches"})
    evidence.append({"path": document(job / "evidence/profile_000/native_command.json", {"argv": ["SYNTHETIC_NEVER_EXECUTE"]}), "role": "native_command", "integrity": "observed_unbound"})
    baseline = document(output / "case_inputs/baseline_configuration.json", {"synthetic": True})
    evidence.append({"path": baseline, "role": "baseline_configuration", "integrity": "matches"})
    code_files = [{"name": name, "path": text(job / "evidence/code" / name), "sha256": "SYNTHETIC_CODE_DIGEST", "integrity": "matches"}
                  for name in ("config_h2.py", "run_h2_sensitivity.py", "run_single_site_h2.py", "h2_input_data.py", "opt_hydrogen_functions.py", "validate_h2_results.py")]
    evidence.extend(code_files)
    source_receipts = [{"path": frozen_input, "original_path": original, "integrity": "matches"},
                       {"path": frozen_md, "original_path": str(root / "input_data/TEST.metadata.json"), "integrity": "matches"},
                       {"path": design, "original_path": str(root / "input_data/TEST_design.json"), "integrity": "matches"}]
    source_receipts += [{"path": text(job / "evidence/gui" / name), "original_path": str(root / "gui" / name), "integrity": "matches"} for name in ("jobs.py", "model_adapter.py")]
    for name in ("jobs.py", "model_adapter.py", "result_loader.py"):
        text(root / "gui" / name)
    selected = {"input": {"path": frozen_input}, "source_metadata": {"path": frozen_md},
                "design": {"path": design}, "cases": {"path": cases}, "repo_root": str(job / "evidence/code"), "output_directory": str(output)}
    metadata = {"scenario": "reference", "input": {"source_path": actual, "sha256": "SYNTHETIC_INPUT_HASH",
                 "emission_factor_metadata": {"source_path": sidecar, "sha256": "SYNTHETIC_SIDECAR_HASH"}},
                "result": {"solver_name": "SYNTHETIC_SOLVER", "solver_status": "optimal", "optimization_class": "SYNTHETIC_CLASS", "optimality_gap_fraction": 0.0}}
    pipeline = {"mode": "result", "context": {"result_directory": str(directory), "profile": "TEST_PROFILE"},
                "metadata": metadata, "summary": {"solver_name": "WRONG_DISPLAY_SOLVER"}, "evidence": evidence,
                "provenance": {"job_id": "SYNTHETIC", "selected_plan": selected, "source_receipts": source_receipts,
                               "code_files": code_files, "code_binding": "frozen_job_verified", "execution_binding": "verified",
                               "evidence": evidence, "native_command": {"argv": ["SYNTHETIC_NEVER_EXECUTE"], "shell": False},
                               "source_contract": {"case_transformation": {"parameter": "baseline", "operation": "unchanged"}}},
                "validation": {"status": "not_found"}}
    return root, pipeline, directory


def by_id(steps, name):
    return next(s for s in steps if s["id"] == name)


def test_exact_files_frozen_code_and_solver_contract_are_preserved(synthetic):
    root, pipeline, directory = synthetic
    with patch("subprocess.run", side_effect=AssertionError("NO PROCESS")), patch("subprocess.Popen", side_effect=AssertionError("NO PROCESS")):
        steps = FLOW.build_execution_flow(pipeline, root)
    assert len(steps) == 9
    assert all({"id", "title", "why", "inputs", "scripts", "calculations", "outputs", "next_step", "limits"}.issubset(s) for s in steps)
    assert [s["next_step"] for s in steps[:-1]] == [s["id"] for s in steps[1:]]
    assert steps[-1]["next_step"] is None
    case = by_id(steps, "case_runner")
    assert "SYNTHETIC_NEVER_EXECUTE" in " ".join(case["calculations"])
    assert all("evidence\\code" in s["path"] for s in case["scripts"])
    assert any(p["path"].endswith("baseline_configuration.json") for p in case["outputs"])
    assert any(p["path"].endswith("baseline.metadata.json") for p in case["outputs"] if p["path"])
    solved = " ".join(by_id(steps, "optimization")["calculations"])
    assert "SYNTHETIC_SOLVER" in solved and "WRONG_DISPLAY_SOLVER" not in solved
    assert "SYNTHETIC_CLASS" in solved
    assert {Path(p["path"]).name for p in by_id(steps, "export")["outputs"]} == {"summary.csv", "hourly_operation.csv", "run_metadata.json", "validated_input.csv"}


def test_no_current_optimization_code_substitutes_missing_historical_snapshots(synthetic):
    root, pipeline, _ = synthetic
    pipeline["provenance"]["code_files"] = []
    pipeline["provenance"]["source_receipts"] = []
    pipeline["provenance"]["code_binding"] = "missing"
    text(root / "opt_hydrogen_functions.py", "# TODAY IS NOT HISTORICAL\n")
    steps = FLOW.build_execution_flow(pipeline, root)
    assert by_id(steps, "optimization")["scripts"][0]["path"] is None
    assert by_id(steps, "optimization")["scripts"][0]["binding"] == "historical_code_missing"
    loader = by_id(steps, "result_loader")["scripts"][0]
    assert loader["path"] == str(root / "gui/result_loader.py")
    assert loader["binding"] == "current_display_code" and loader["status"] == "used_for_current_display"


def test_configured_flow_has_no_invented_result_files_or_execution(synthetic):
    root, pipeline, _ = synthetic
    pipeline.update(mode="configured", context={"solver_requested": "TEST_REQUESTED"}, summary={})
    pipeline["provenance"] = {"source_contract": {}, "code_files": []}
    for name in ("run_h2_sensitivity.py", "run_single_site_h2.py", "h2_input_data.py", "opt_hydrogen_functions.py", "config_h2.py", "validate_h2_results.py"):
        text(root / name)
    steps = FLOW.build_execution_flow(pipeline, root)
    assert all(s["status"] == "configured_not_executed" for s in steps)
    assert by_id(steps, "optimization")["scripts"][0]["binding"] == "current_configured_code"
    assert "TEST_REQUESTED" in " ".join(by_id(steps, "optimization")["calculations"])
    assert all(p["path"] is None for p in by_id(steps, "export")["outputs"])


def test_unsafe_paths_never_become_clickable_artifacts_or_are_opened(synthetic, tmp_path):
    root, pipeline, _ = synthetic
    outside = tmp_path / "outside.csv"
    text(outside, "PRIVATE_SENTINEL\n")
    pipeline["metadata"]["input"]["source_path"] = str(outside)
    steps = FLOW.build_execution_flow(pipeline, root)
    native = by_id(steps, "single_runner")["inputs"][0]
    assert native["path"] is None and native["status"] == "outside_repository"
    pipeline["context"]["result_directory"] = str(outside.parent)
    with pytest.raises(ValueError, match="außerhalb"):
        FLOW.build_execution_flow(pipeline, root)


def test_legacy_does_not_invent_gui_job_or_batch_entrypoint(synthetic):
    root, pipeline, _ = synthetic
    pipeline["provenance"] = {"code_binding": "missing", "code_files": []}
    steps = FLOW.build_execution_flow(pipeline, root)
    assert by_id(steps, "preflight")["status"] == "not_recorded"
    assert by_id(steps, "frozen_job")["status"] == "not_recorded"
    assert by_id(steps, "case_runner")["status"] == "entrypoint_missing"
    assert by_id(steps, "case_runner")["scripts"] == []
    assert all(script["name"] != "run_h2_scenarios.py" for s in steps for script in s["scripts"])


def test_legacy_scenarios_require_exact_metadata_input_and_comparison_row(synthetic):
    root, pipeline, directory = synthetic
    pipeline["provenance"] = {"code_binding": "missing", "code_files": []}
    parent = directory.parent
    contract = {"comparison_file": "scenario_comparison.csv", "input": {"sha256": "SYNTHETIC_INPUT_HASH"},
                "scenarios": [{"scenario": "reference", "result_directory": directory.name}]}
    document(parent / "scenario_comparison_metadata.json", contract)
    csv_file(parent / "scenario_comparison.csv", [{"scenario": "reference", "result_directory": directory.name, "input_sha256": "SYNTHETIC_INPUT_HASH"}])
    steps = FLOW.build_execution_flow(pipeline, root)
    runner = by_id(steps, "case_runner")
    assert runner["scripts"][0]["name"] == "run_h2_scenarios.py"
    assert runner["scripts"][0]["path"] is None  # Batch identity cannot prove code version.
    contract["input"]["sha256"] = "WRONG_INPUT"
    document(parent / "scenario_comparison_metadata.json", contract)
    assert by_id(FLOW.build_execution_flow(pipeline, root), "case_runner")["status"] == "entrypoint_missing"


def test_legacy_sensitivity_keeps_own_case_and_baseline_value(synthetic):
    root, pipeline, directory = synthetic
    pipeline["provenance"] = {"code_binding": "missing", "code_files": []}
    family = directory.parents[2]
    row = {"scenario": "reference", "result_directory": directory.relative_to(family).as_posix(),
           "input_sha256": "SYNTHETIC_INPUT_HASH", "case_id": "wind_test", "sensitivity_parameter": "wind_capex_eur_per_kw",
           "sensitivity_value": "123", "sensitivity_unit": "SYNTHETIC_EUR/kW", "baseline_parameter_value": "456"}
    document(family / "sensitivity_metadata.json", {"comparison_file": "sensitivity_comparison.csv",
        "source_input": {"sha256": "SYNTHETIC_PARENT_HASH"}, "cases": [{"case_id": "wind_test", "parameter": "wind_capex_eur_per_kw"}]})
    csv_file(family / "sensitivity_comparison.csv", [row])
    runner = by_id(FLOW.build_execution_flow(pipeline, root), "case_runner")
    assert runner["scripts"][0]["name"] == "run_h2_sensitivity.py"
    assert "456" in " ".join(runner["calculations"])
    assert "123" in " ".join(runner["calculations"])


def test_validation_is_stored_report_and_comparison_not_new_test(synthetic):
    root, pipeline, directory = synthetic
    report_dir = directory.parent / "validation"
    report = {"source_comparison": {"path": text(directory.parent / "scenario_comparison.csv"), "sha256": "SYNTHETIC_COMPARISON"},
              "output_files": {"checks": "validation_checks.csv", "samples": "validation_samples.csv"}}
    report_path = document(report_dir / "validation_report.json", report)
    text(report_dir / "validation_checks.csv")
    text(report_dir / "validation_samples.csv")
    pipeline["validation"] = {"status": "passed", "report_path": report_path, "report": report}
    stage = by_id(FLOW.build_execution_flow(pipeline, root), "validation")
    assert stage["status"] == "stored_report"
    assert {Path(p["path"]).name for p in stage["outputs"]} == {"validation_report.json", "validation_checks.csv", "validation_samples.csv"}
    assert any(p["path"].endswith("scenario_comparison.csv") for p in stage["inputs"] if p["path"])
    assert any("kein neuer Validator" in c for c in stage["calculations"])


def test_upstream_preparation_is_reused_and_not_added_as_executed(synthetic):
    root, pipeline, _ = synthetic
    steps = FLOW.build_execution_flow(pipeline, root)
    assert steps[0]["status"] == "reused"
    assert any("nicht erneut ausgeführt" in c for c in steps[0]["calculations"])
    assert not any("prepare" in script["name"] or "acquire" in script["name"] for s in steps for script in s["scripts"])
    assert all(p["status"] in {"reused_prepared_input", "missing"} for p in steps[0]["inputs"])


def test_exported_metadata_is_parameter_evidence_not_historical_solver_input(synthetic):
    root, pipeline, directory = synthetic
    # Check both frozen EU jobs and a historical path without a frozen config.
    for legacy in (False, True):
        if legacy:
            pipeline["provenance"] = {"code_binding": "missing", "code_files": []}
        steps = FLOW.build_execution_flow(pipeline, root)
        early = steps[:next(i for i, step in enumerate(steps) if step["id"] == "export")]
        assert all(Path(item["path"]).name != "run_metadata.json"
                   for step in early for item in step["inputs"] if item.get("path"))
        for name in ("ready_inputs", "single_runner"):
            item = by_id(steps, name)["parameter_evidence"][0]
            assert item["path"] == str(directory / "run_metadata.json")
            assert item["binding"] == "retrospective_parameter_evidence"
            assert item["status"] == "retrospective_evidence"
            assert item["used_as_solver_input"] is False
        single = by_id(steps, "single_runner")
        assert any(item["binding"] == "in_memory_not_a_file" and "ModelConfig" in item["role"] for item in single["inputs"])
        if not legacy:
            assert any(item.get("path", "").endswith("design.json") for item in single["inputs"] if item.get("path"))
        else:
            assert any("ursprüngliche historische Konfigurationsdatei" in limit for limit in single["limits"])
        assert any(Path(item["path"]).name == "run_metadata.json" for item in by_id(steps, "export")["outputs"])
