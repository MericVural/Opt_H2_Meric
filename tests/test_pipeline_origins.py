"""Artificial origin contracts only; original repositories are never modified."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import csv
from pathlib import Path
from unittest.mock import patch

import pytest

MODULE = Path(__file__).resolve().parents[1] / "gui/pipeline_origins.py"
SPEC = importlib.util.spec_from_file_location("tested_pipeline_origins", MODULE)
ORIGINS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ORIGINS)


@pytest.fixture
def tmp_path(tmp_path_factory):
    return tmp_path_factory.mktemp("o")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def roots(tmp_path):
    root = tmp_path / "H2"
    original = tmp_path / "Opt_H2_Meric-main-git"
    root.mkdir(); original.mkdir()
    write(root / "docs/MODELL_UND_METHODIK.md", """SYNTHETIC DOCUMENTATION FIXTURE
§1 calculate_renewable_yield.py übernommen und angepasst
H2-Konfiguration, Optimierungskern, RED-Prüfer, Runner und unabhängiger Validator
wurden für die neue Systemgrenze aufgebaut
""")
    write(root / "docs/ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md", """SYNTHETIC DOCUMENTATION FIXTURE
h2_battery.py: Originalarithmetik von `calc_crf` und `rep_annual_int`; Selbstbezug.
h2_battery_validation.py rechnet unabhängig nach.
""")
    write(root / "docs/DYNAMISCHE_EMISSIONEN.md", "h2_battery_carbon.py: eine eigene Modellumsetzung. SYNTHETIC ONLY\n")
    return root, original


def test_whole_file_identity_requires_actual_equal_bytes_and_does_not_claim_execution(roots):
    root, original = roots
    a = write(root / "input_data/original.csv", "SYNTHETIC_ORIGINAL,17\n")
    b = write(original / "input_data/original.csv", "SYNTHETIC_ORIGINAL,17\n")
    before = sha(b)
    item = ORIGINS.classify_origin(root, {"path": str(a)})
    assert item["kind"] == "original_copy" and item["scope"] == "file"
    assert item["id"] == "ammonia_identical_file"
    assert any(e["status"] == "sha256_identical" for e in item["evidence"])
    assert any("keinen historischen Kopiervorgang" in v for v in item["limits"])
    assert sha(b) == before
    write(a, "DIFFERENT_SYNTHETIC_BYTES\n")
    assert ORIGINS.classify_origin(root, {"path": str(a)})["kind"] == "unproven"


def test_same_filename_and_namibia_label_do_not_prove_origin(roots):
    root, original = roots
    path = write(root / "namibia_model.py", "# Synthetic H2 file\n")
    write(original / path.name, "# Different original\n")
    item = ORIGINS.classify_origin(root, {"path": str(path), "site_id": "namibia", "name": "Original übernommen"})
    assert item["kind"] == "unproven"
    assert ORIGINS.classify_origin(root, {"name": "h2_battery.py"})["kind"] == "unproven"


def test_documented_adapted_profiles_compare_real_original(roots):
    root, original = roots
    path = write(root / "calculate_renewable_yield.py", "def pv_profile_generator_tmy(x):\n    return x * 2\n")
    write(original / path.name, "def pv_profile_generator_tmy(x):\n    return x\n")
    item = ORIGINS.classify_origin(root, {"path": str(path), "function": "pv_profile_generator_tmy"})
    assert item["kind"] == "adapted_from_ammonia"
    assert any(e["status"] == "different_ast" for e in item["evidence"])
    assert any(e["relation"] == "project_documentation" for e in item["evidence"])


def test_partial_function_identity_does_not_become_whole_file_identity(roots):
    root, original = roots
    path = write(root / "h2_battery.py", 'def calc_crf(r: float, lt: float) -> float:\n    """H2 explanation."""\n    return r + lt\n\ndef own_h2_export():\n    return 17\n')
    write(original / "opt_ammonia_functions.py", 'def calc_crf(r: float, lt: float) -> float:\n    """Different original documentation."""\n    return r + lt\n')
    item = ORIGINS.classify_origin(root, {"path": str(path), "function": "calc_crf"})
    assert item["kind"] == "original_copy" and item["scope"] == "function"
    assert item["id"] == "ammonia_identical_battery_cost_function"
    assert any(e["status"] == "same_ast_without_docstring" for e in item["evidence"])
    whole = ORIGINS.classify_origin(root, {"path": str(path)})
    assert whole["kind"] == "adapted_from_ammonia" and whole["scope"] == "file"
    missing = ORIGINS.classify_origin(root, {"path": str(path), "function": "not_present"})
    assert missing["kind"] == "unproven"


def test_missing_original_or_missing_documentation_stays_unproven(roots):
    root, original = roots
    path = write(root / "calculate_renewable_yield.py", "def helper():\n    return 17\n")
    assert ORIGINS.classify_origin(root, {"path": str(path)})["kind"] == "unproven"
    write(original / path.name, "def helper():\n    return 18\n")
    write(root / "docs/MODELL_UND_METHODIK.md", "No origin evidence in this synthetic document.\n")
    assert ORIGINS.classify_origin(root, {"path": str(path)})["kind"] == "unproven"


def test_h2_core_is_new_system_boundary_not_ammonia_copy(roots):
    root, original = roots
    for name in ("config_h2.py", "opt_hydrogen_functions.py", "run_single_site_h2.py"):
        path = write(root / name, "def h2_specific():\n    return 17\n")
        item = ORIGINS.classify_origin(root, {"path": str(path), "function": "h2_specific"})
        assert item["kind"] == "h2_project"
        assert any("Vorbilder" in v for v in item["limits"])


def test_h2_export_and_account_do_not_inherit_whole_battery_origin(roots):
    root, original = roots
    path = write(root / "h2_battery.py", "def add_hourly_columns():\n    return 17\n")
    write(original / "opt_ammonia_functions.py", "# Original battery source.\n")
    assert ORIGINS.classify_origin(root, {"path": str(path), "function": "add_hourly_columns"})["kind"] == "h2_project"
    carbon = write(root / "h2_battery_carbon.py", "def account():\n    return 17\n")
    assert ORIGINS.classify_origin(root, {"path": str(carbon)})["kind"] == "h2_project"


def test_generated_csv_needs_hash_bound_own_sidecar(roots):
    root, original = roots
    path = write(root / "outputs_h2/TEST/baseline.csv", "SYNTHETIC,17\n")
    assert ORIGINS.classify_origin(root, {"path": str(path)})["kind"] == "unproven"
    sidecar = path.with_suffix(".metadata.json")
    write(sidecar, json.dumps({"input_sha256": sha(path), "case_transformation": {"operation": "unchanged"}}))
    assert ORIGINS.classify_origin(root, {"path": str(path)})["id"] == "h2_generated_bound_csv"
    write(path, "SYNTHETIC,18\n")
    assert ORIGINS.classify_origin(root, {"path": str(path)})["kind"] == "unproven"


def test_prepared_csv_requires_exact_output_hash_in_neighbor_report(roots):
    root, original = roots
    path = write(root / "outputs_h2/TEST/arbitrary.csv", "SYNTHETIC_PREPARATION,17\n")
    preparation = write(path.parent / "preparation_report.json", json.dumps({"output_hashes": {path.name: sha(path)}}))
    item = ORIGINS.classify_origin(root, {"path": str(path)})
    assert item["kind"] == "h2_project" and item["id"] == "h2_generated_preparation_csv"
    evidence = next(e for e in item["evidence"] if e["relation"] == "preparation_output_hash_binding")
    assert evidence["path"] == str(preparation) and evidence["sha256"] == sha(preparation)
    assert evidence["detail"]["output_sha256"] == sha(path)
    write(path, "SYNTHETIC_PREPARATION,18\n")
    assert ORIGINS.classify_origin(root, {"path": str(path)})["kind"] == "unproven"
    write(preparation, json.dumps({"output_hashes": {"other.csv": sha(path)}}))
    assert ORIGINS.classify_origin(root, {"path": str(path)})["kind"] == "unproven"


def test_external_provider_source_and_unknown_external_path_are_distinct(roots, tmp_path):
    root, original = roots
    path = write(root / "docs/raw_source.csv", "SYNTHETIC_EXTERNAL,17\n")
    item = ORIGINS.classify_origin(root, {"path": str(path), "expected_sha256": sha(path), "source_url": "https://example.invalid/source"})
    assert item["kind"] == "external_data_or_library"
    outside = write(tmp_path / "arbitrary.py", "raise RuntimeError('must never execute')\n")
    assert ORIGINS.classify_origin(root, {"path": str(outside)})["kind"] == "unproven"


def test_frozen_script_uses_verified_plan_copy_identity(roots):
    root, original = roots
    source = write(root / "calculate_renewable_yield.py", "def helper():\n    return 17\n")
    write(original / source.name, "def helper():\n    return 18\n")
    job = root / "outputs_h2/gui_runs/TEST"
    copy = write(job / "evidence/code/calculate_renewable_yield.py", source.read_text())
    plan = write(job / "plan.json", json.dumps({"source_receipts": [{"original": str(source), "copy": str(copy), "sha256": sha(copy)}]}))
    write(job / "plan.sha256", sha(plan))
    with patch("subprocess.run", side_effect=AssertionError("NO PROCESS")), patch("subprocess.Popen", side_effect=AssertionError("NO PROCESS")):
        item = ORIGINS.classify_origin(root, {"path": str(copy)})
    assert item["kind"] == "adapted_from_ammonia"
    assert any(e["relation"] == "frozen_copy_identity" for e in item["evidence"])
    write(job / "plan.sha256", "WRONG_SYNTHETIC_PLAN_HASH")
    assert ORIGINS.classify_origin(root, {"path": str(copy)})["kind"] == "unproven"


def test_documented_support_modules_need_specific_project_documentation(roots):
    root, original = roots
    script = write(root / "prepare_eu_historical_data.py", "def prepare():\n    return 'SYNTHETIC'\n")
    assert ORIGINS.classify_origin(root, {"path": str(script)})["kind"] == "unproven"
    with (root / "docs/MODELL_UND_METHODIK.md").open("a", encoding="utf-8") as handle:
        handle.write("\nprepare_eu_historical_data.py berechnet aus diesem Zeitvertrag Profile und Preise. SYNTHETIC DOCUMENTATION\n")
    item = ORIGINS.classify_origin(root, {"path": str(script), "function": "prepare"})
    assert item["id"] == "documented_h2_support_development"
    assert any(e["relation"] == "project_documentation" for e in item["evidence"])
    missing = ORIGINS.classify_origin(root, {"path": str(script), "function": "not_in_this_version"})
    assert missing["reason_code"] == "function_missing"
    gui = write(root / "gui/result_loader.py", "def load_result_directory():\n    return 'SYNTHETIC'\n")
    write(root / "docs/gui/GUI_README.md", "SYNTHETIC DOCUMENTATION: `gui/plotting.py` und `gui/result_loader.py`: native Auswertungen\n")
    assert ORIGINS.classify_origin(root, {"path": str(gui)})["kind"] == "h2_project"


def test_static_input_and_its_sidecar_are_distinct_from_external_factors(roots):
    root, original = roots
    csv = write(root / "prepared/static.csv", "SYNTHETIC_FACTOR,17\n")
    metadata = write(csv.with_suffix(".metadata.json"), json.dumps({
        "input_sha256": sha(csv), "emission_factor_sources": {"operational": {"source_url": "https://example.invalid/data"}},
        "demand_profile": {"profile": "SYNTHETIC_D0"}}))
    assert ORIGINS.classify_origin(root, {"path": str(csv)})["id"] == "h2_generated_bound_csv"
    assert ORIGINS.classify_origin(root, {"path": str(metadata)})["id"] == "h2_input_provenance_document"
    write(csv, "CHANGED_SYNTHETIC_FACTOR,18\n")
    changed = ORIGINS.classify_origin(root, {"path": str(csv)})
    assert changed["kind"] == "unproven" and changed["reason_code"] == "output_hash_mismatch"


def test_frozen_csv_uses_exact_historical_output_hash_not_current_original(roots):
    root, original = roots
    current = write(root / "prepared/profile.csv", "CURRENT_DIFFERENT_SYNTHETIC_BYTES,99\n")
    copy = write(root / "outputs_h2/gui_runs/TEST/evidence/profile/input.csv", "SAVED_SYNTHETIC_BYTES,17\n")
    write(current.with_suffix(".metadata.json"), json.dumps({"input_sha256": sha(copy), "case_transformation": {"operation": "unchanged"}}))
    plan = write(copy.parents[2] / "plan.json", json.dumps({"source_receipts": [{"original": str(current), "copy": str(copy), "sha256": sha(copy)}]}))
    write(plan.with_name("plan.sha256"), sha(plan))
    item = ORIGINS.classify_origin(root, {"path": str(copy)})
    assert item["kind"] == "h2_project"
    assert any(e["relation"] == "frozen_copy_identity" for e in item["evidence"])
    write(current.with_suffix(".metadata.json"), json.dumps({"input_sha256": sha(current), "case_transformation": {"operation": "unchanged"}}))
    assert ORIGINS.classify_origin(root, {"path": str(copy)})["kind"] == "unproven"


def test_raw_download_receipt_binds_bytes_without_item_url(roots):
    root, original = roots
    raw = write(root / "raw/provider.json", '{"SYNTHETIC_PROVIDER":17}')
    receipt = write(raw.with_name(raw.name + ".receipt.json"), json.dumps({"source_url": "https://example.invalid/data", "sha256": sha(raw), "http_status": 200}))
    item = ORIGINS.classify_origin(root, {"path": str(raw)})
    assert item["kind"] == "external_data_or_library"
    assert item["id"] == "receipt_bound_external_source"
    assert item["evidence"][-1]["path"] == str(receipt)
    write(raw, '{"SYNTHETIC_CHANGED":18}')
    changed = ORIGINS.classify_origin(root, {"path": str(raw)})
    assert changed["kind"] == "unproven" and changed["reason_code"] == "download_hash_mismatch"


def test_recovered_original_requires_both_actual_and_original_hash(roots):
    root, original = roots
    raw = write(root / "recovered/paper.pdf", "SYNTHETIC_PDF_BYTES_ONLY\n")
    receipt = raw.with_name(raw.name + ".receipt.json")
    data = {"source_url": "https://example.invalid/paper", "actual_sha256": sha(raw),
            "original_expected_sha256": sha(raw), "classification": "historical_bytes_recovered"}
    write(receipt, json.dumps(data))
    item = ORIGINS.classify_origin(root, {"path": str(raw)})
    assert item["kind"] == "external_data_or_library"
    assert any("später erneut beschafft" in limit for limit in item["limits"])
    data["original_expected_sha256"] = "WRONG_SYNTHETIC_ORIGINAL_HASH"
    write(receipt, json.dumps(data))
    assert ORIGINS.classify_origin(root, {"path": str(raw)})["kind"] == "unproven"


def test_registered_sources_and_project_outputs_have_separate_origins(roots):
    root, original = roots
    raw = write(root / "raw/original.csv", "SYNTHETIC_PROVIDER,17\n")
    prepared = write(root / "prepared/factor.csv", "SYNTHETIC_TRANSFORMED,18\n")
    release = write(root / "release.json", json.dumps({"provider": "SYNTHETIC_PROVIDER", "release_id": "FIXTURE_ONLY",
        "source_refs": ["SYNTHETIC_Q"], "source_files": [{"file": str(raw), "sha256": sha(raw)}],
        "csv": {"file": str(prepared), "sha256": sha(prepared)}}))
    registry = write(root / "input_data/h2_dynamic_factor_releases.json", json.dumps({"releases": {"FIXTURE_ONLY": {"receipt": str(release), "sha256": sha(release)}}}))
    assert ORIGINS.classify_origin(root, {"path": str(raw)})["id"] == "registered_external_source"
    assert ORIGINS.classify_origin(root, {"path": str(prepared)})["kind"] == "h2_project"
    write(registry, json.dumps({"releases": {"FIXTURE_ONLY": {"receipt": str(release), "sha256": "WRONG_HASH"}}}))
    assert ORIGINS.classify_origin(root, {"path": str(raw)})["kind"] == "unproven"


def native_exports(root):
    folder = root / "synthetic_run"
    output = write(folder / "hourly_operation.csv", "SYNTHETIC_HOURLY,17\n")
    metadata = write(folder / "run_metadata.json", json.dumps({"schema_version": "SYNTHETIC_ONLY", "scenario": "reference",
        "input": {"source_path": "NOT_READ.csv", "sha256": "SYNTHETIC_INPUT_HASH"},
        "result": {"solver_status": "fixture_only_no_solver"}, "model_parameters": {},
        "output_files": {"metadata": "run_metadata.json", "hourly_operation": output.name}}))
    return output, metadata


def test_native_export_origin_does_not_claim_historical_output_integrity(roots):
    root, original = roots
    output, metadata = native_exports(root)
    for path in (output, metadata):
        item = ORIGINS.classify_origin(root, {"path": str(path)})
        assert item["id"] == "h2_native_recorded_export"
        assert any(e["status"] == "declared_output_without_historical_hash" for e in item["evidence"])
        assert any("Ein damaliger Outputhash" in limit for limit in item["limits"])
    unrelated = write(output.parent / "other.csv", "SYNTHETIC_UNRELATED,18\n")
    assert ORIGINS.classify_origin(root, {"path": str(unrelated), "role": "Gespeicherter stündlicher Anlagenbetrieb"})["kind"] == "unproven"
    write(metadata, json.dumps({"output_files": {"hourly_operation": unrelated.name}}))
    assert ORIGINS.classify_origin(root, {"path": str(unrelated)})["kind"] == "unproven"


def test_validation_outputs_remain_project_artifacts_even_if_checks_failed(roots):
    root, original = roots
    comparison = write(root / "runs/scenario_comparison.csv", "SYNTHETIC_COMPARISON,17\n")
    checks = write(comparison.parent / "validation/validation_checks.csv", "SYNTHETIC_CHECK,failed\n")
    report = write(checks.parent / "validation_report.json", json.dumps({"number_of_checks": 1, "all_checks_passed": False,
        "source_comparison": {"path": str(comparison), "sha256": sha(comparison)},
        "output_files": {"checks": checks.name, "report": "validation_report.json"}}))
    for path in (checks, report):
        assert ORIGINS.classify_origin(root, {"path": str(path)})["id"] == "h2_native_validation_export"
    assert ORIGINS.classify_origin(root, {"path": str(comparison)})["id"] == "h2_native_comparison_table"
    write(comparison, "CHANGED_SYNTHETIC_COMPARISON,18\n")
    assert ORIGINS.classify_origin(root, {"path": str(checks)})["kind"] == "unproven"


def test_open_origin_reasons_distinguish_no_path_missing_file_and_no_evidence(roots):
    root, original = roots
    assert ORIGINS.classify_origin(root, {})["reason_code"] == "no_file_path"
    assert ORIGINS.classify_origin(root, {"path": "missing.csv"})["reason_code"] == "file_missing"
    path = write(root / "outputs_h2/SYNTHETIC/looks_project_generated.csv", "SYNTHETIC_ONLY,17\n")
    item = ORIGINS.classify_origin(root, {"path": str(path)})
    assert item["kind"] == "unproven" and item["reason_code"] == "no_specific_origin_evidence"
    assert item["reason"] and item["label"] == "Herkunftszuordnung offen"


def test_current_observed_hash_beside_url_does_not_prove_original_provider_bytes(roots):
    root, original = roots
    path = write(root / "material/possibly_derived.txt", "SYNTHETIC_LOCAL_TEXT\n")
    item = ORIGINS.classify_origin(root, {"path": str(path), "sha256": sha(path), "source_url": "https://example.invalid/paper.pdf"})
    assert item["kind"] == "unproven"
    assert item["reason_code"] == "source_original_hash_missing"


def test_archived_text_extract_does_not_become_external_original_from_pdf_url(roots):
    root, original = roots
    path = write(root / "material/paper_extract.txt", "SYNTHETIC_EXTRACT_FROM_A_PDF\n")
    item = ORIGINS.classify_origin(root, {"path": str(path), "sha256": sha(path), "expected_sha256": sha(path),
        "source_url": "https://example.invalid/paper.pdf", "detail": {"material_kind": "archived_text_extract"}})
    assert item["kind"] == "unproven"
    assert item["reason_code"] == "derived_text_extract_unbound"
    assert "ursprüngliche PDF" in item["reason"]


def write_comparison(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    return path


def native_comparison_row(root, directory, source, *, scenario="reference", case_id=None, parameter=None):
    folder = root / directory
    write(folder / "summary.csv", "SYNTHETIC_SUMMARY,17\n")
    write(folder / "run_metadata.json", json.dumps({"schema_version": "SYNTHETIC_ONLY", "scenario": scenario,
        "input": {"source_path": str(source), "sha256": sha(source)}, "model_parameters": {},
        "result": {"solver_status": "fixture_only_no_solver"},
        "output_files": {"summary": "summary.csv", "metadata": "run_metadata.json"}}))
    row = {"scenario": scenario, "input_file": str(source), "input_sha256": sha(source), "result_directory": str(folder)}
    if case_id is not None:
        row.update(case_id=case_id, sensitivity_parameter=parameter)
    return row


def test_frozen_generated_case_table_requires_plan_and_exact_case_hash(roots):
    root, original = roots
    job = root / "outputs_h2/gui_runs/FIXTURE_ONLY"
    cases = write(job / "evidence/profile_000/cases.csv", "SYNTHETIC_CASE_TABLE,17\n")
    plan = write(job / "plan.json", json.dumps({"execution_plans": [{"cases": {"path": str(cases), "sha256": sha(cases)}}]}))
    write(job / "plan.sha256", sha(plan))
    item = ORIGINS.classify_origin(root, {"path": str(cases)})
    assert item["id"] == "h2_frozen_case_table"
    assert any(e["status"] == "plan_and_case_table_hash_match" for e in item["evidence"])
    write(cases, "CHANGED_SYNTHETIC_CASE_TABLE,18\n")
    assert ORIGINS.classify_origin(root, {"path": str(cases)})["kind"] == "unproven"


def test_old_scenario_comparison_requires_every_exact_native_row(roots):
    root, original = roots
    source = write(root / "source.csv", "SYNTHETIC_SOURCE,17\n")
    rows = [native_comparison_row(root, "batch/S0", source), native_comparison_row(root, "batch/S1", source, scenario="red_monthly")]
    table = write_comparison(root / "batch/scenario_comparison.csv", rows)
    write(table.with_name("scenario_comparison_metadata.json"), json.dumps({"schema_version": "SYNTHETIC_ONLY",
        "input": {"source_path": str(source), "sha256": sha(source)}, "comparison_file": table.name,
        "scenarios": [{"scenario": row["scenario"], "result_directory": row["result_directory"]} for row in rows]}))
    item = ORIGINS.classify_origin(root, {"path": str(table)})
    assert item["id"] == "h2_native_declared_scenario_comparison"
    assert any("historische Runner-Codefassung" in limit for limit in item["limits"])
    rows[1]["input_sha256"] = "WRONG_SYNTHETIC_INPUT_HASH"
    write_comparison(table, rows)
    assert ORIGINS.classify_origin(root, {"path": str(table)})["kind"] == "unproven"
    rows[1]["input_sha256"] = sha(source)
    rows[1]["result_directory"] = str(root.parent / "OUTSIDE_MUST_NOT_READ")
    write_comparison(table, rows)
    assert ORIGINS.classify_origin(root, {"path": str(table)})["kind"] == "unproven"


def test_old_oat_inputs_require_declared_cases_exact_hashes_and_native_runs(roots):
    root, original = roots
    source = write(root / "original.csv", "SYNTHETIC_SOURCE,17\n")
    baseline = write(root / "oat/case_inputs/baseline.csv", "SYNTHETIC_BASELINE,18\n")
    variant = write(root / "oat/case_inputs/wind_low.csv", "SYNTHETIC_VARIANT,19\n")
    rows = [native_comparison_row(root, "oat/runs/baseline/reference", baseline, case_id="baseline", parameter="baseline"),
            native_comparison_row(root, "oat/runs/wind_low/reference", variant, case_id="wind_low", parameter="wind_capex_eur_per_kw")]
    table = write_comparison(root / "oat/sensitivity_comparison.csv", rows)
    metadata = write(root / "oat/sensitivity_metadata.json", json.dumps({"schema_version": "SYNTHETIC_ONLY",
        "method": "Einzelfaktor-Sensitivitätsanalyse; SYNTHETIC ONLY NO SOLVER", "source_input": {"path": str(source), "sha256": sha(source)},
        "comparison_file": table.name, "case_input_directory": "case_inputs", "scenarios": ["reference"],
        "cases": [{"case_id": "baseline", "parameter": "baseline"}, {"case_id": "wind_low", "parameter": "wind_capex_eur_per_kw"}]}))
    for path in (baseline, variant):
        assert ORIGINS.classify_origin(root, {"path": str(path)})["id"] == "h2_native_declared_oat_input"
    assert ORIGINS.classify_origin(root, {"path": str(table)})["id"] == "h2_native_declared_oat_comparison"
    write(variant, "CHANGED_SYNTHETIC_VARIANT,20\n")
    changed = ORIGINS.classify_origin(root, {"path": str(variant)})
    assert changed["kind"] == "unproven" and changed["reason_code"] == "sensitivity_creation_binding_mismatch"
    assert ORIGINS.classify_origin(root, {"path": str(table)})["kind"] == "unproven"
    write(metadata, "{}")
    assert ORIGINS.classify_origin(root, {"path": str(baseline)})["kind"] == "unproven"


def test_runner_use_and_full_year_sidecar_do_not_prove_subset_creation(roots):
    root, original = roots
    full = write(root / "input/full_8760.csv", "SYNTHETIC_FULL_YEAR,17\n")
    write(full.with_suffix(".metadata.json"), json.dumps({"input_sha256": sha(full), "sources": {"weather": {"name": "SYNTHETIC_ONLY"}}}))
    subset = write(root / "input/subset_168.csv", "SYNTHETIC_SUBSET,18\n")
    native_comparison_row(root, "subset_run", subset)
    assert ORIGINS.classify_origin(root, {"path": str(full)})["kind"] == "h2_project"
    assert ORIGINS.classify_origin(root, {"path": str(subset), "binding": "native_recorded_input", "expected_sha256": sha(subset)})["kind"] == "unproven"
