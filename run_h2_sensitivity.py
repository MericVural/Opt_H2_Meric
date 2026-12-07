r"""Reproduzierbare Einzelfaktor-Sensitivitätsanalyse des H2-Modells.

Die Fälle werden aus einer CSV-Tabelle gelesen. Jeder Lauf verändert gegenüber
dem Basisfall genau einen Parameter und schreibt die üblichen vier
Modellergebnisse in einen eigenen Ordner. Beispiel im Windows-Terminal::

    python run_h2_sensitivity.py --input input.csv --scenarios red_hourly --solver scipy-highs --base-uniform-real-wacc 0.11 --base-wacc-source "Regionalproxy" --output-dir outputs_h2\sensitivitaet
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass, fields
from datetime import datetime, timezone
from pathlib import Path
from typing import Final, Sequence

import numpy as np
import pandas as pd

from config_h2 import (
    CONFIG_SENSITIVITY_PARAMETERS,
    DEFAULT_CONFIG,
    ModelConfig,
    Scenario,
    with_sensitivity_parameter,
    with_uniform_real_wacc,
    iter_scalar_parameters,
)
from h2_input_data import COMPLETE_EMISSIONS_REPORTING, HourlyInputError, validate_hourly_input
from opt_hydrogen_functions import HydrogenOptimizationError, HydrogenOptimizationResult, HydrogenModelInfeasibleError
from h2_run_progress import CaseProgress
from run_single_site_h2 import H2RunError, OUTPUT_FILENAMES, RunArtifacts, run_single_site_h2, _load_emission_factor_metadata, _require_eu_input_context_matches
from eu_site_configuration import EU_SITE_IDS, load_eu_site_configuration
from h2_sensitivity_overrides import (NEW_SENSITIVITY_PARAMETERS, WACC_COMPONENTS,
    apply_sensitivity_override, scaled_demand_profile, annual_demand_selection,
    demand_selection_override, apply_hourly_demand_multiplier)


DEFAULT_CASE_TABLE: Final[Path] = (
    Path(__file__).resolve().parent / "input_data" / "h2_sensitivity_cases.csv"
)
COMPARISON_FILENAME: Final[str] = "sensitivity_comparison.csv"
METADATA_FILENAME: Final[str] = "sensitivity_metadata.json"
CASE_INPUT_DIRECTORY: Final[str] = "case_inputs"
RUN_DIRECTORY: Final[str] = "runs"
BASELINE_PARAMETER: Final[str] = "baseline"
INPUT_SENSITIVITY_PARAMETERS: Final[tuple[str, ...]] = (
    "electricity_price_eur_per_mwh",
    "electricity_price_offset_eur_per_mwh",
    "h2_demand_multiplier",
)
SUPPORTED_PARAMETERS: Final[tuple[str, ...]] = (
    BASELINE_PARAMETER,
    *INPUT_SENSITIVITY_PARAMETERS,
    *CONFIG_SENSITIVITY_PARAMETERS,
    *(name for name in NEW_SENSITIVITY_PARAMETERS if name not in INPUT_SENSITIVITY_PARAMETERS),
)
PARAMETER_UNITS: Final[dict[str, str]] = {
    BASELINE_PARAMETER: "-",
    "electricity_price_eur_per_mwh": "EUR_2023/MWh",
    "electrolyzer_capex_eur_per_kw": "EUR_2023/kW",
    "electrolyzer_specific_electricity_kwh_per_kg_h2": "kWh/kg_H2",
    "pv_capex_eur_per_kw": "EUR_2023/kW",
    "wind_capex_eur_per_kw": "EUR_2023/kW",
    "h2_storage_capex_eur_per_kg_h2": "EUR_2023/kg_H2",
    "uniform_real_wacc_fraction": "fraction",
    "electricity_price_offset_eur_per_mwh": "EUR_2023/MWh",
    "real_wacc_shift_fraction": "fraction",
    "real_wacc_multiplier": "factor",
    "electrolyzer_capex_factor": "factor",
    "electrolyzer_specific_electricity_factor": "factor",
    "h2_demand_multiplier": "factor",
}
CASE_ID_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
CORE_SENSITIVITY_SCENARIOS: Final[tuple[Scenario, ...]] = (
    Scenario.REFERENCE,
    Scenario.RED_MONTHLY,
    Scenario.RED_HOURLY,
)
DELTA_METRICS: Final[tuple[str, ...]] = (
    "lcoh_eur_per_kg_h2",
    "pv_capacity_mw",
    "wind_capacity_mw",
    "electrolyzer_capacity_mw",
    "compressor_capacity_mw",
    "h2_storage_capacity_kg",
    "annual_grid_import_mwh",
    "operational_emission_intensity_kg_co2e_per_kg_h2",
    "regulatory_emission_intensity_kg_co2e_per_kg_h2",
)


@dataclass(frozen=True, slots=True)
class SensitivityCase:
    """Eine Tabellenzeile und damit genau eine Änderung zum Basisfall."""

    case_id: str
    parameter: str
    level: str
    label: str
    value: float | None
    unit: str
    source: str
    note: str


@dataclass(frozen=True, slots=True)
class SensitivityArtifacts:
    """Ergebnisdateien eines vollständigen Sensitivitätsaufrufs."""

    output_directory: Path
    comparison_path: Path
    metadata_path: Path
    runs: dict[tuple[str, str], RunArtifacts]


def load_sensitivity_cases(path: str | Path) -> list[SensitivityCase]:
    """Lade und validiere eine Sensitivitätstabelle in stabiler Zeilenfolge."""

    source_path = Path(path).expanduser().resolve()
    if not source_path.is_file():
        raise FileNotFoundError(f"Sensitivitätstabelle nicht gefunden: {source_path}")
    try:
        table = pd.read_csv(source_path, dtype=str, keep_default_na=False)
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise ValueError(
            f"Sensitivitätstabelle konnte nicht gelesen werden: {source_path}"
        ) from exc

    required_columns = (
        "case_id",
        "parameter",
        "level",
        "label",
        "value",
        "unit",
        "source",
        "note",
    )
    missing = [column for column in required_columns if column not in table.columns]
    if missing:
        raise ValueError(
            "Sensitivitätstabelle enthält nicht alle Pflichtspalten: "
            + ", ".join(missing)
        )
    if table.empty:
        raise ValueError("Sensitivitätstabelle darf nicht leer sein.")

    cases: list[SensitivityCase] = []
    seen_ids: set[str] = set()
    for row_number, row in enumerate(table.itertuples(index=False), start=2):
        values = {column: str(getattr(row, column)).strip() for column in required_columns}
        case_id = values["case_id"]
        parameter = values["parameter"]
        if not CASE_ID_PATTERN.fullmatch(case_id):
            raise ValueError(
                f"Zeile {row_number}: case_id '{case_id}' darf nur Kleinbuchstaben, "
                "Ziffern, '-' und '_' enthalten."
            )
        if case_id in seen_ids:
            raise ValueError(f"Zeile {row_number}: case_id '{case_id}' ist doppelt.")
        seen_ids.add(case_id)
        if parameter not in SUPPORTED_PARAMETERS:
            allowed = ", ".join(SUPPORTED_PARAMETERS)
            raise ValueError(
                f"Zeile {row_number}: unbekannter Parameter '{parameter}'. "
                f"Erlaubt: {allowed}."
            )
        if not values["level"] or not values["label"] or not values["source"]:
            raise ValueError(
                f"Zeile {row_number}: level, label und source dürfen nicht leer sein."
            )
        expected_unit = PARAMETER_UNITS[parameter]
        if values["unit"] != expected_unit:
            raise ValueError(
                f"Zeile {row_number}: Einheit für '{parameter}' muss "
                f"'{expected_unit}' sein."
            )

        if parameter == BASELINE_PARAMETER:
            if values["value"]:
                raise ValueError(
                    f"Zeile {row_number}: Der Basisfall darf keinen Einzelwert ändern."
                )
            numeric_value = None
        else:
            try:
                numeric_value = float(values["value"])
            except ValueError as exc:
                raise ValueError(
                    f"Zeile {row_number}: value muss eine Zahl mit Dezimalpunkt sein."
                ) from exc
            signed = parameter in ("electricity_price_offset_eur_per_mwh", "real_wacc_shift_fraction")
            if not np.isfinite(numeric_value) or (not signed and numeric_value <= 0.0):
                raise ValueError(
                    f"Zeile {row_number}: Sensitivitätswerte müssen positiv und endlich sein."
                )
            if parameter == "uniform_real_wacc_fraction" and numeric_value >= 1.0:
                raise ValueError(
                    f"Zeile {row_number}: WACC muss als Dezimalzahl unter 1 angegeben werden."
                )

        cases.append(
            SensitivityCase(
                case_id=case_id,
                parameter=parameter,
                level=values["level"],
                label=values["label"],
                value=numeric_value,
                unit=values["unit"],
                source=values["source"],
                note=values["note"],
            )
        )

    baseline_cases = [case for case in cases if case.parameter == BASELINE_PARAMETER]
    if len(baseline_cases) != 1:
        raise ValueError("Sensitivitätstabelle benötigt genau einen Basisfall.")
    if cases[0].parameter != BASELINE_PARAMETER:
        raise ValueError("Der Basisfall muss die erste Tabellenzeile sein.")
    return cases


def run_h2_sensitivity(
    input_path: str | Path,
    cases_path: str | Path,
    output_directory: str | Path,
    *,
    scenarios: Sequence[Scenario | str] = (Scenario.RED_HOURLY,),
    config: ModelConfig = DEFAULT_CONFIG,
    overwrite: bool = False,
    solver_output: bool = False,
    solver_backend: str = "auto",
    emission_factor_metadata_path: str | Path | None = None,
    require_separate_emission_factors: bool = False,
    emissions_reporting: str = COMPLETE_EMISSIONS_REPORTING,
    eu_site: str | None = None,
    eu_design_path: str | Path | None = None,
    manual_limits_path: str | Path | None = None,
    reuse_baseline_directory: str | Path | None = None,
    annual_h2_delivery_kg: float | None = None,
    continue_on_infeasible: bool = False,
) -> SensitivityArtifacts:
    """Rechne alle Tabellenfälle mit je genau einer Parameteränderung."""

    for name, value in (("overwrite", overwrite), ("solver_output", solver_output), ("require_separate_emission_factors", require_separate_emission_factors)):
        if not isinstance(value, bool):
            raise TypeError(f"{name} muss ein boolescher Wert sein.")
    if not isinstance(continue_on_infeasible, bool):
        raise TypeError("continue_on_infeasible muss ein boolescher Wert sein.")
    selected_scenarios = _coerce_scenarios(scenarios)
    cases = load_sensitivity_cases(cases_path)
    if any(case.parameter == "h2_demand_multiplier" for case in cases) and emission_factor_metadata_path is None and annual_h2_delivery_kg is None:
        raise H2RunError("Nachfragesensitivitäten benötigen einen SHA-gebundenen Originalquellenvertrag.")
    selected_eu_site = None
    if eu_site is not None:
        selected_eu_site = load_eu_site_configuration(eu_site, base_config=config, design_path=eu_design_path, manual_limits_path=manual_limits_path)
        config = selected_eu_site.config
        if emission_factor_metadata_path is None:
            raise H2RunError("EU-Sensitivitäten benötigen den originalen SHA-gebundenen Quellenvertrag.")
    elif eu_design_path is not None or manual_limits_path is not None:
        raise H2RunError("eu_design_path benötigt eine explizite eu_site-Auswahl.")

    source_path = Path(input_path).expanduser().resolve()
    if not source_path.is_file():
        raise FileNotFoundError(f"Eingabedatei nicht gefunden: {source_path}")
    source_input_sha256 = _sha256(source_path)
    try:
        # Preserve arbitrary text metadata (including "NA" and leading zeroes).
        # The hourly validator converts only the model's required numeric fields.
        raw_input = pd.read_csv(source_path, dtype=str, keep_default_na=False)
        if "regulatory_grid_emission_factor" in raw_input.columns and emission_factor_metadata_path is None:
            raise H2RunError(
                "Getrennte und regulatory_only Faktoren benötigen --emission-factor-metadata für den Originalquellenvertrag. "
                "Jede abgeleitete Fall-CSV benötigt einen eigenen SHA256-gebundenen "
                "Quellenvertrag mit Rückverweis auf die Originaleingabe. "
            )
        if emission_factor_metadata_path is not None:
            _load_emission_factor_metadata(raw_input, Path(emission_factor_metadata_path), source_input_sha256)
        if selected_eu_site is not None:
            _require_eu_input_context_matches(raw_input, selected_eu_site.metadata)
            raw_input.attrs["eu_site_configuration"] = selected_eu_site.metadata
        original_input = validate_hourly_input(raw_input, require_separate_emission_factors=require_separate_emission_factors,
                                               emissions_reporting=emissions_reporting)
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise H2RunError(f"Eingabedatei konnte nicht gelesen werden: {source_path}") from exc

    config.validate()
    reference_config = config
    selection = None
    base_input = original_input
    if annual_h2_delivery_kg is not None:
        if original_input.attrs.get("sensitivity_provenance"):
            raise H2RunError("Die Jahresmengenauswahl benötigt das Originalprofil, keine bereits skalierte Fall-CSV.")
        if reuse_baseline_directory is not None:
            raise H2RunError("Eine explizite Jahresmengenauswahl benötigt neu optimierte Basisfälle; keine Wiederverwendung alter Lösungen.")
        selection = annual_demand_selection(original_input, config, annual_h2_delivery_kg)
        config, base_input = apply_hourly_demand_multiplier(config, original_input, demand_selection_override(selection))
    source_metadata_sha256 = (original_input.attrs.get("emission_factor_metadata") or {}).get("sha256")
    output_root = Path(output_directory).expanduser().resolve()
    _preflight_outputs(
        output_root=output_root,
        cases=cases,
        scenarios=selected_scenarios,
        overwrite=overwrite,
        has_source_contract=emission_factor_metadata_path is not None or selection is not None,
    )
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / CASE_INPUT_DIRECTORY).mkdir(parents=True, exist_ok=True)
    if selection is not None and emission_factor_metadata_path is None:
        # Retain the legacy shared factor explicitly, without inventing separate
        # emissions sources. The original CSV remains the immutable parent.
        emission_factor_metadata_path = output_root / CASE_INPUT_DIRECTORY / "original_legacy.source.json"
        _write_json_atomic({"schema_version": "1.0", "input_sha256": source_input_sha256,
            "emission_factor_mode": original_input.attrs["emission_factor_mode"],
            "emission_factor_sources": {}, "description": "Hashbindung des unveränderten Legacy-Originalinputs; keine neue Emissionsquelle."},
            emission_factor_metadata_path)
        source_metadata_sha256 = _sha256(emission_factor_metadata_path)
    reused = {}
    reuse_provenance = None
    if reuse_baseline_directory is not None:
        reused, reuse_provenance = _load_reusable_baselines(
            Path(reuse_baseline_directory), selected_scenarios, config, original_input, source_path,
            Path(emission_factor_metadata_path) if emission_factor_metadata_path is not None else None,
            selected_eu_site.metadata if selected_eu_site is not None else None, output_root / "baseline_revalidation")

    base_values = _base_parameter_values(config, base_input)
    runs: dict[tuple[str, str], RunArtifacts] = {}
    summary_rows: list[pd.DataFrame] = []
    outcomes = []
    outcome_path = output_root / "case_outcomes.json"
    progress = CaseProgress(output_root / "case_progress.json", cases, selected_scenarios, _write_json_atomic)

    def save_outcomes(complete=False):
        if continue_on_infeasible:
            _write_json_atomic({"schema_version": "case-outcomes-1", "complete": complete,
                "requested_count": len(cases) * len(selected_scenarios), "outcomes": outcomes}, outcome_path)

    case_contracts = {}
    baseline_configuration_receipt = None
    if emission_factor_metadata_path is not None:
        baseline_path = output_root / CASE_INPUT_DIRECTORY / "baseline_configuration.json"
        baseline_snapshot = {"schema_version": "1.0", "model_parameters": {
            name: {"value": parameter.value, "unit": parameter.unit, "reference_year": parameter.reference_year}
            for name, parameter in iter_scalar_parameters(reference_config)},
            "battery": reference_config.battery.metadata() if reference_config.battery else None,
            "land_use": reference_config.land_use.metadata(),
            "model_calendar": {"temporal_correlation_timezone": reference_config.study.temporal_correlation_timezone},
            "eu_design_sha256": selected_eu_site.metadata["design_sha256"] if selected_eu_site is not None else None}
        if reused:
            baseline_metadata = next(iter(reused.values())).metadata_path
            baseline_snapshot["accepted_baseline_metadata"] = {"path": str(baseline_metadata), "sha256": _sha256(baseline_metadata)}
        _write_json_atomic(baseline_snapshot, baseline_path)
        baseline_configuration_receipt = {"path": str(baseline_path), "sha256": _sha256(baseline_path)}
    # Validate every intervention before launching the first optimization.
    prepared_cases = {case.case_id: _apply_case(case, config, base_input) for case in cases}
    for case_order, case in enumerate(cases):
        if (_sha256(source_path) != source_input_sha256 or (emission_factor_metadata_path is not None
                and _sha256(Path(emission_factor_metadata_path)) != source_metadata_sha256)):
            raise H2RunError("Sensitivity original input or sidecar changed after the initial validation.")
        case_config, case_input = prepared_cases[case.case_id]
        override = None if case.parameter == BASELINE_PARAMETER else {
            "parameter": case.parameter, "value": case.value, "source": case.source, "note": case.note}
        record = ({"parameter": "baseline", "operation": "unchanged", "changed_scalar_parameters": {}}
                  if override is None else apply_sensitivity_override(config, override)[1])
        case_input_path = output_root / CASE_INPUT_DIRECTORY / f"{case.case_id}.csv"
        _write_csv_atomic(case_input, case_input_path)
        case_metadata_path = None
        if emission_factor_metadata_path is not None:
            case_metadata_path = case_input_path.with_suffix(".metadata.json")
            derived = json.loads(Path(emission_factor_metadata_path).read_text(encoding="utf-8"))
            derived.update(input_sha256=_sha256(case_input_path), parent_input={
                "path": str(source_path), "sha256": source_input_sha256,
                "metadata_path": str(Path(emission_factor_metadata_path).resolve()),
                "metadata_sha256": source_metadata_sha256},
                case_transformation={"case_id": case.case_id, **record},
                baseline_configuration=baseline_configuration_receipt)
            if selection is not None:
                derived["annual_demand_selection"] = selection
                if "demand_profile" in derived:
                    derived["demand_profile"] = scaled_demand_profile(derived["demand_profile"], selection["multiplier"])
            if case.parameter == "h2_demand_multiplier" and "demand_profile" in derived:
                derived["demand_profile"] = scaled_demand_profile(derived["demand_profile"], case.value)
            _write_json_atomic(derived, case_metadata_path)
            case_contracts[case.case_id] = {"path": str(case_input_path), "sha256": _sha256(case_input_path),
                "metadata_path": str(case_metadata_path), "metadata_sha256": _sha256(case_metadata_path),
                "case_transformation": derived["case_transformation"]}
        for scenario_order, selected_scenario in enumerate(selected_scenarios):
            reused_baseline = case.parameter == BASELINE_PARAMETER and selected_scenario.value in reused
            run_directory = output_root / RUN_DIRECTORY / case.case_id / selected_scenario.value
            receipt_path = run_directory / "infeasibility.json"
            receipt_existed = receipt_path.exists()
            outcome = {"case_id": case.case_id, "case_label": case.label,
                "scenario": selected_scenario.value,
                "result_directory": str(Path(RUN_DIRECTORY) / case.case_id / selected_scenario.value),
                "input_sha256": _sha256(case_input_path)}
            progress.start(outcome)
            try:
                try:
                    artifacts = reused[selected_scenario.value] if reused_baseline else run_single_site_h2(
                        case_input_path,
                        output_root / RUN_DIRECTORY / case.case_id / selected_scenario.value,
                        scenario=selected_scenario,
                        config=reference_config if case_metadata_path is not None or case.parameter in NEW_SENSITIVITY_PARAMETERS else case_config,
                        overwrite=overwrite,
                        solver_output=solver_output,
                        solver_backend=solver_backend,
                        emission_factor_metadata_path=case_metadata_path,
                        require_separate_emission_factors=require_separate_emission_factors,
                        emissions_reporting=emissions_reporting,
                        eu_site=eu_site, eu_design_path=eu_design_path, manual_limits_path=manual_limits_path,
                        sensitivity_override=override if case_metadata_path is not None or case.parameter in NEW_SENSITIVITY_PARAMETERS else None,
                        annual_delivery_selection=selection,
                        progress_callback=progress.update,
                    )
                except HydrogenModelInfeasibleError:
                    if not continue_on_infeasible:
                        raise
                    if receipt_existed or not receipt_path.is_file():
                        raise H2RunError("Kein neuer Infeasibilitätsnachweis für diesen Fall vorhanden.")
                    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
                    if (receipt.get("solver_status") != "infeasible"
                            or receipt.get("scenario") != selected_scenario.value
                            or receipt.get("input_sha256") != outcome["input_sha256"]):
                        raise H2RunError("Infeasibilitätsnachweis gehört nicht zum angeforderten Fall.")
                    outcome.update(solver_status="infeasible", receipt_sha256=_sha256(receipt_path),
                        validated_input_sha256=_sha256(run_directory / "validated_input.csv"))
                    outcomes.append(outcome)
                    save_outcomes()
                    progress.finish(phase="completed", solver_status="infeasible", export_status="not_applicable")
                    print(f"Fall {case.case_id} / {selected_scenario.value}: nicht lösbar; weitere Fälle werden bearbeitet.", flush=True)
                    continue
                summary = pd.read_csv(artifacts.summary_path)
                if len(summary) != 1:
                    raise H2RunError(
                        f"{artifacts.summary_path} enthält nicht genau eine Ergebniszeile."
                    )
                if reused_baseline:
                    outcome.update(result_directory=str(artifacts.output_directory),
                        input_sha256=str(summary.iloc[0]['input_sha256']), reused_baseline=True)
                summary.insert(0, "case_order", case_order)
                summary.insert(1, "case_id", case.case_id)
                summary.insert(2, "case_label", case.label)
                summary.insert(3, "sensitivity_parameter", case.parameter)
                summary.insert(4, "sensitivity_level", case.level)
                summary.insert(5, "sensitivity_value", case.value)
                summary.insert(6, "sensitivity_unit", case.unit)
                summary.insert(7, "sensitivity_source", case.source)
                summary.insert(8, "sensitivity_note", case.note)
                baseline_value = base_values.get(case.parameter)
                summary.insert(9, "baseline_parameter_value", baseline_value)
                if case.value is None or baseline_value is None or baseline_value == 0:
                    parameter_change = np.nan
                else:
                    parameter_change = 100.0 * (case.value - baseline_value) / baseline_value
                summary.insert(10, "parameter_change_percent", parameter_change)
                summary.insert(
                    11,
                    "result_directory",
                    str(artifacts.output_directory) if reused_baseline else str(
                        Path(RUN_DIRECTORY)
                        / case.case_id
                        / selected_scenario.value
                    ),
                )
                summary["annual_grid_import_mwh"] = (
                    float(artifacts.result.hourly_operation["grid_import_mwh"].sum())
                    * artifacts.result.annualization_factor
                )
                summary["scenario_order"] = scenario_order
                if emission_factor_metadata_path is not None or reuse_provenance is not None or case.parameter in NEW_SENSITIVITY_PARAMETERS:
                    summary["run_origin"] = "reused_validated_baseline" if reused_baseline else "new_optimization"
                    summary["parameter_operation"] = record["operation"]
                summary_rows.append(summary)
                runs[(case.case_id, selected_scenario.value)] = artifacts
                outcome.update(solver_status="optimal", summary_sha256=_sha256(artifacts.summary_path))
                outcomes.append(outcome)
                save_outcomes()
                progress.finish(phase="completed", solver_status="optimal", export_status="complete")
            except Exception as exc:
                progress.fail(exc)
                raise

    infeasible = [item for item in outcomes if item["solver_status"] == "infeasible"]
    if summary_rows:
        comparison = _add_baseline_deltas(pd.concat(summary_rows, ignore_index=True),
            infeasible_baseline_scenarios={item["scenario"] for item in infeasible
                if item["case_id"] == cases[0].case_id})
    else:
        comparison = pd.DataFrame(columns=["case_id", "scenario", "solver_status", "result_directory",
            "sensitivity_parameter", "lcoh_eur_per_kg_h2", "lcoh_change_percent_vs_baseline",
            "wind_capacity_mw", "h2_storage_capacity_kg"])
    save_outcomes(complete=True)
    comparison_path = output_root / COMPARISON_FILENAME
    metadata_path = output_root / METADATA_FILENAME
    _write_csv_atomic(comparison, comparison_path)
    _write_json_atomic(
        {
            "schema_version": "1.1" if case_contracts or reuse_provenance is not None or any(case.parameter in NEW_SENSITIVITY_PARAMETERS for case in cases) else "1.0",
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            "method": "Einzelfaktor-Sensitivitätsanalyse; pro Fall genau eine Änderung zum Basisfall",
            "source_input": {
                "path": str(source_path),
                "sha256": source_input_sha256,
            },
            "case_table": {
                "path": str(Path(cases_path).expanduser().resolve()),
                "sha256": _sha256(Path(cases_path).expanduser().resolve()),
            },
            "scenarios": [scenario.value for scenario in selected_scenarios],
            "requested_solver_backend": solver_backend,
            **({"annual_demand_selection": selection} if selection is not None else {}),
            "number_of_cases": len(cases),
            "number_of_optimization_runs": len(runs) - len(reused) + len(infeasible),
            **({"number_of_optimal_runs": len(runs), "number_of_infeasible_runs": len(infeasible),
                "case_outcomes": {"path": str(outcome_path), "sha256": _sha256(outcome_path)}}
                if continue_on_infeasible else {}),
            **({"number_of_reused_baseline_runs": len(reused), "baseline_reuse": reuse_provenance}
               if reuse_provenance is not None else {}),
            **({"eu_site_configuration": selected_eu_site.metadata} if selected_eu_site is not None else {}),
            **({"case_input_contracts": case_contracts, "source_metadata": {
                "path": str(Path(emission_factor_metadata_path).resolve()),
                "sha256": source_metadata_sha256}}
               if case_contracts else {}),
            **({"baseline_component_real_wacc_fraction": {name: getattr(config.technologies, name).real_wacc_fraction.value
                for name in WACC_COMPONENTS}} if selected_eu_site is not None else {}),
            "comparison_file": COMPARISON_FILENAME,
            "case_input_directory": CASE_INPUT_DIRECTORY,
            "run_directory": RUN_DIRECTORY,
            "baseline_parameter_values": base_values,
            "cases": [
                {
                    "case_id": case.case_id,
                    "parameter": case.parameter,
                    "level": case.level,
                    "label": case.label,
                    "value": case.value,
                    "unit": case.unit,
                    "source": case.source,
                    "note": case.note,
                }
                for case in cases
            ],
        },
        metadata_path,
    )
    return SensitivityArtifacts(output_root, comparison_path, metadata_path, runs)


def _coerce_scenarios(values: Sequence[Scenario | str]) -> tuple[Scenario, ...]:
    if isinstance(values, (str, bytes)):
        values = (values,)
    selected: list[Scenario] = []
    for value in values:
        try:
            scenario = value if isinstance(value, Scenario) else Scenario(value)
        except (TypeError, ValueError) as exc:
            allowed = ", ".join(scenario.value for scenario in Scenario)
            raise ValueError(f"Unbekanntes Szenario '{value}'. Erlaubt: {allowed}.") from exc
        if scenario not in selected:
            selected.append(scenario)
    if not selected:
        raise ValueError("Mindestens ein Szenario muss ausgewählt werden.")
    return tuple(selected)


def _apply_case(
    case: SensitivityCase,
    base_config: ModelConfig,
    base_input: pd.DataFrame,
) -> tuple[ModelConfig, pd.DataFrame]:
    case_input = base_input.copy(deep=True)
    if case.parameter == BASELINE_PARAMETER:
        return base_config, case_input
    assert case.value is not None
    if case.parameter == "electricity_price_eur_per_mwh":
        case_input["electricity_price"] = case.value
        return base_config, validate_hourly_input(case_input, emissions_reporting=base_input.attrs.get("emissions_reporting", COMPLETE_EMISSIONS_REPORTING))
    if case.parameter == "electricity_price_offset_eur_per_mwh":
        case_input["electricity_price"] += case.value
        return base_config, validate_hourly_input(case_input, emissions_reporting=base_input.attrs.get("emissions_reporting", COMPLETE_EMISSIONS_REPORTING))
    if case.parameter == "h2_demand_multiplier":
        return apply_hourly_demand_multiplier(base_config, base_input, {
            "parameter": case.parameter, "value": case.value, "source": case.source, "note": case.note})
    if case.parameter in NEW_SENSITIVITY_PARAMETERS:
        return apply_sensitivity_override(base_config, {
            "parameter": case.parameter, "value": case.value, "source": case.source, "note": case.note})[0], case_input
    return (
        with_sensitivity_parameter(
            base_config,
            case.parameter,
            case.value,
            source=case.source,
            note=case.note,
        ),
        case_input,
    )


def _base_parameter_values(
    config: ModelConfig,
    hourly_input: pd.DataFrame,
) -> dict[str, float]:
    technology = config.technologies
    wacc_values = np.asarray(
        [
            technology.pv.real_wacc_fraction.value,
            technology.wind_onshore.real_wacc_fraction.value,
            technology.electrolyzer.real_wacc_fraction.value,
            technology.compressor.real_wacc_fraction.value,
            technology.h2_storage.real_wacc_fraction.value,
        ],
        dtype=float,
    )
    if not np.allclose(wacc_values, wacc_values[0], rtol=0.0, atol=1e-12):
        uniform_wacc = float(np.mean(wacc_values))
    else:
        uniform_wacc = float(wacc_values[0])
    return {
        "electricity_price_eur_per_mwh": float(hourly_input["electricity_price"].mean()),
        "electrolyzer_capex_eur_per_kw": technology.electrolyzer.capex_eur_per_kw.value,
        "electrolyzer_specific_electricity_kwh_per_kg_h2": (
            technology.electrolyzer.specific_electricity_kwh_per_kg_h2.value
        ),
        "pv_capex_eur_per_kw": technology.pv.capex_eur_per_kw.value,
        "wind_capex_eur_per_kw": technology.wind_onshore.capex_eur_per_kw.value,
        "h2_storage_capex_eur_per_kg_h2": technology.h2_storage.capex_eur_per_kg_h2.value,
        "uniform_real_wacc_fraction": uniform_wacc,
        "electricity_price_offset_eur_per_mwh": 0.0,
        "real_wacc_shift_fraction": 0.0,
        "real_wacc_multiplier": 1.0,
        "electrolyzer_capex_factor": 1.0,
        "electrolyzer_specific_electricity_factor": 1.0,
        "h2_demand_multiplier": 1.0,
    }


def _add_baseline_deltas(comparison: pd.DataFrame, *, infeasible_baseline_scenarios=()) -> pd.DataFrame:
    baseline = comparison.loc[
        comparison["sensitivity_parameter"] == BASELINE_PARAMETER
    ]
    expected_scenarios = set(comparison["scenario"])
    missing = expected_scenarios - set(baseline["scenario"])
    if missing - set(infeasible_baseline_scenarios) or baseline["scenario"].duplicated().any():
        raise H2RunError("Für jedes Szenario wird genau ein Basislauf benötigt.")
    baseline_by_scenario = baseline.set_index("scenario")
    for metric in DELTA_METRICS:
        if metric not in comparison.columns:
            continue
        base_values = comparison["scenario"].map(baseline_by_scenario[metric]).astype(float)
        comparison[f"{metric}_delta_vs_baseline"] = (
            pd.to_numeric(comparison[metric]) - base_values
        )
    lcoh_base = comparison["scenario"].map(
        baseline_by_scenario["lcoh_eur_per_kg_h2"]
    ).astype(float)
    comparison["lcoh_change_percent_vs_baseline"] = (
        100.0
        * comparison["lcoh_eur_per_kg_h2_delta_vs_baseline"]
        / lcoh_base
    )
    numeric_columns = comparison.select_dtypes(include=["number"]).columns
    comparison.loc[:, numeric_columns] = comparison[numeric_columns].mask(
        comparison[numeric_columns].abs() < 1e-10,
        0.0,
    )
    return comparison.sort_values(
        ["case_order", "scenario_order"], kind="stable"
    ).reset_index(drop=True)


def _preflight_outputs(
    *,
    output_root: Path,
    cases: Sequence[SensitivityCase],
    scenarios: Sequence[Scenario],
    overwrite: bool,
    has_source_contract: bool = False,
) -> None:
    if output_root.exists() and not output_root.is_dir():
        raise H2RunError(f"Ausgabepfad ist kein Verzeichnis: {output_root}")
    expected = [output_root / COMPARISON_FILENAME, output_root / METADATA_FILENAME,
                output_root / "case_outcomes.json", output_root / "case_progress.json"]
    expected.extend(
        output_root / CASE_INPUT_DIRECTORY / f"{case.case_id}.csv" for case in cases
    )
    if has_source_contract:
        expected.extend(output_root / CASE_INPUT_DIRECTORY / f"{case.case_id}.metadata.json" for case in cases)
        expected.append(output_root / CASE_INPUT_DIRECTORY / "baseline_configuration.json")
    expected.append(output_root / "baseline_revalidation" / "validation_report.json")
    expected.extend(
        output_root / RUN_DIRECTORY / case.case_id / scenario.value / filename
        for case in cases
        for scenario in scenarios
        for filename in OUTPUT_FILENAMES
    )
    existing = [path for path in expected if path.exists()]
    if existing and not overwrite:
        preview = ", ".join(str(path.relative_to(output_root)) for path in existing[:5])
        if len(existing) > 5:
            preview += f", … und {len(existing) - 5} weitere"
        raise FileExistsError(
            f"Sensitivitätsergebnisse existieren bereits ({preview}). "
            "Nutze --overwrite zum Neuberechnen."
        )


def _load_reusable_baselines(
    baseline_root: Path, scenarios: Sequence[Scenario], config: ModelConfig,
    original_input: pd.DataFrame, source_path: Path, source_metadata_path: Path | None,
    site_metadata: dict | None, validation_directory: Path,
) -> tuple[dict[str, RunArtifacts], dict]:
    """Re-read and independently validate accepted exports without solving or modifying them."""
    from validate_h2_results import COST_COLUMNS, validate_h2_results
    baseline_root = baseline_root.expanduser().resolve()
    if validation_directory.resolve().is_relative_to(baseline_root):
        raise H2RunError("Baseline reuse must not write inside the original result archive.")
    comparison_path = baseline_root / "scenario_comparison.csv"
    receipt_path = baseline_root / "validation" / "validation_report.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if (receipt.get("all_checks_passed") is not True or receipt.get("failed_checks") != 0
            or receipt.get("source_comparison", {}).get("sha256") != _sha256(comparison_path)
            or receipt.get("expected_hours_per_scenario") != len(original_input)):
        raise H2RunError("Baseline reuse requires an accepted, unchanged independent validation receipt.")
    comparison = pd.read_csv(comparison_path)
    expected_parameters = {name: (parameter.value, parameter.unit, parameter.reference_year)
                           for name, parameter in iter_scalar_parameters(config)}
    reusable, records = {}, {}
    source_hash = _sha256(source_path)
    for scenario in scenarios:
        rows = comparison.loc[comparison["scenario"] == scenario.value]
        if len(rows) != 1:
            raise H2RunError("Baseline reuse requires exactly one existing export for each requested scenario.")
        directory = baseline_root / str(rows.iloc[0]["result_directory"])
        metadata_path = directory / "run_metadata.json"
        summary_path = directory / "summary.csv"
        hourly_path = directory / "hourly_operation.csv"
        validated_path = directory / "validated_input.csv"
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        from h2_land_use import land_use_identity
        if land_use_identity(metadata) != land_use_identity({"land_use": config.land_use.metadata()}):
            raise H2RunError("Reused baseline land budgets differ from this study.")
        parameters = metadata.get("model_parameters", {})
        actual_parameters = {name: (item.get("value"), item.get("unit"), item.get("reference_year"))
                             for name, item in parameters.items()}
        recorded_input = metadata.get("input", {})
        if (metadata.get("battery") != (config.battery.metadata() if config.battery else None)
                or actual_parameters != expected_parameters or recorded_input.get("sha256") != source_hash
                or recorded_input.get("emission_factor_sources", {}) != original_input.attrs.get("emission_factor_sources", {})
                or recorded_input.get("emission_factor_mode") != original_input.attrs["emission_factor_mode"]
                or recorded_input.get("emissions_reporting") != original_input.attrs["emissions_reporting"]
                or metadata.get("scenario") != scenario.value or metadata.get("sensitivity_override") is not None):
            raise H2RunError("Reused baseline configuration, scenario or original sources differ from this study.")
        if source_metadata_path is not None and recorded_input.get("emission_factor_metadata", {}).get("sha256") != _sha256(source_metadata_path):
            raise H2RunError("Reused baseline original sidecar hash differs from this study.")
        if site_metadata is not None:
            selected = recorded_input.get("eu_site_configuration")
            if (not isinstance(selected, dict) or any(selected.get(key) != site_metadata.get(key)
                    for key in ("site_id", "country_code", "calendar_timezone", "historical_year", "design_sha256"))
                    or metadata.get("model_calendar", {}).get("temporal_correlation_timezone") != config.study.temporal_correlation_timezone):
                raise H2RunError("Reused baseline EU site/design/calendar differs from this study.")
        summary_frame = pd.read_csv(summary_path)
        if len(summary_frame) != 1 or summary_frame.iloc[0]["solver_status"] != "optimal":
            raise H2RunError("Reused baseline must contain one optimal result.")
        summary = summary_frame.iloc[0]
        hourly = pd.read_csv(hourly_path)
        capacities = {name: float(summary[name]) for name in (
            "pv_capacity_mw", "wind_capacity_mw", "electrolyzer_capacity_mw", "compressor_capacity_mw", "h2_storage_capacity_kg")}
        costs = {name: float(summary[name]) for name in COST_COLUMNS}
        if config.battery:
            from h2_battery_validation import BATTERY_COST_COLUMNS
            capacities.update({name:float(summary[name]) for name in
                               ("battery_energy_capacity_mwh","battery_power_capacity_mw")})
            costs.update({name:float(summary[name]) for name in BATTERY_COST_COLUMNS})
        kwargs = {"capacities": capacities, "annual_costs": costs, "hourly_operation": hourly}
        for item in fields(HydrogenOptimizationResult):
            if item.name in kwargs:
                continue
            value = summary["solver_runtime_seconds" if item.name == "runtime_seconds" else item.name]
            kwargs[item.name] = None if pd.isna(value) else value.item() if isinstance(value, np.generic) else value
        result = HydrogenOptimizationResult(**kwargs)
        reusable[scenario.value] = RunArtifacts(directory, summary_path, hourly_path, validated_path, metadata_path, result)
        records[scenario.value] = {"result_directory": str(directory), "files": {
            path.name: {"path": str(path), "sha256": _sha256(path)}
            for path in (summary_path, hourly_path, validated_path, metadata_path)}}
    rechecked = validate_h2_results(baseline_root, output_directory=validation_directory, expected_hours=len(original_input))
    if not rechecked.all_checks_passed:
        raise H2RunError("Reused baseline fails the fresh independent validation; no sensitivity solve was started.")
    return reusable, {"source_directory": str(baseline_root), "original_validation": {
        "path": str(receipt_path), "sha256": _sha256(receipt_path)}, "fresh_validation": {
        "path": str(rechecked.report_path), "sha256": _sha256(rechecked.report_path)},
        "comparison_sha256": _sha256(comparison_path), "scenarios": records,
        "mode": "reference_accepted_exports_without_resolving"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for block in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_csv_atomic(data: pd.DataFrame, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        data.to_csv(temporary, index=False, encoding="utf-8")
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()


def _write_json_atomic(data: dict[str, object], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    try:
        temporary.write_text(
            json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        # Windows readers can briefly block replacement of the case status file.
        for attempt in range(10):
            try:
                os.replace(temporary, destination)
                break
            except OSError as exc:
                if getattr(exc, "winerror", None) not in (5, 32, 33) or attempt == 9:
                    raise
                time.sleep(min(.05 * 2 ** attempt, .4))
    finally:
        if temporary.exists():
            temporary.unlink()


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Rechnet eine tabellengesteuerte Einzelfaktor-Sensitivitätsanalyse "
            "für das H2-Modell."
        ),
        epilog=(
            "Beispiel: python run_h2_sensitivity.py --input input.csv "
            "--scenarios red_hourly --solver scipy-highs "
            "--base-uniform-real-wacc 0.11 --base-wacc-source Regionalproxy "
            "--output-dir outputs_h2\\sensitivitaet"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--input", required=True, type=Path, help="Validierte Stunden-CSV.")
    parser.add_argument("--annual-h2-delivery-kg", type=float,
                        help="Frei gewählte positive H2-Jahresliefermenge; Varianten relativ zu dieser neuen Basis.")
    parser.add_argument(
        "--cases",
        type=Path,
        default=DEFAULT_CASE_TABLE,
        help=f"Falltabelle; Standard: {DEFAULT_CASE_TABLE}",
    )
    parser.add_argument("--output-dir", required=True, type=Path, help="Ergebnisordner.")
    parser.add_argument("--eu-site", choices=EU_SITE_IDS, help="Expliziter EU-Standort mit historischem Ortskalender.")
    parser.add_argument("--manual-limits", type=Path, help="Gemeinsame manuelle Phase-A-Vorgaben als JSON; nur mit EU-Standort.")
    parser.add_argument("--eu-design", type=Path, help="SHA-gebundene EU-Basisdesign-Datei.")
    parser.add_argument("--emission-factor-metadata", type=Path, help="Originaler SHA256-Quellenvertrag der Eingabe.")
    parser.add_argument("--require-separate-emission-factors", action="store_true")
    parser.add_argument("--emissions-reporting", choices=("complete", "regulatory-only"), default="complete")
    parser.add_argument("--reuse-baseline-dir", type=Path, help="Akzeptierte S0/S1/S2-Exporte unabhängig prüfen und ohne neue Basis-Solves referenzieren.")
    parser.add_argument(
        "--scenarios",
        nargs="+",
        choices=("all", *(scenario.value for scenario in Scenario)),
        default=[Scenario.RED_HOURLY.value],
        help="Zu rechnende Szenarien; 'all' bedeutet S0, S1 und S2.",
    )
    parser.add_argument(
        "--solver",
        choices=("auto", "gurobi", "scipy-highs"),
        default="auto",
        help="Solver für alle Läufe; Standard: auto.",
    )
    parser.add_argument(
        "--base-uniform-real-wacc",
        type=float,
        help="Optionaler einheitlicher WACC des Basisfalls, z. B. 0.11.",
    )
    parser.add_argument(
        "--base-wacc-source",
        help="Quellenbeschreibung für --base-uniform-real-wacc.",
    )
    parser.add_argument("--continue-on-infeasible", action="store_true",
        help="Nicht lösbare Fälle gesondert dokumentieren und die übrigen Fälle weiterrechnen.")
    parser.add_argument("--overwrite", action="store_true", help="Berechnet Ergebnisse neu.")
    parser.add_argument(
        "--solver-output", action="store_true", help="Zeigt das Solverprotokoll."
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_argument_parser()
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments:
        parser.print_help()
        print("\nEs wurde noch keine Sensitivitätsanalyse gestartet.")
        return 0
    args = parser.parse_args(arguments)
    if "all" in args.scenarios:
        if len(args.scenarios) != 1:
            parser.error("'all' darf nicht mit einzelnen Szenarien kombiniert werden.")
        scenarios: Sequence[Scenario] = CORE_SENSITIVITY_SCENARIOS
    else:
        scenarios = tuple(Scenario(value) for value in args.scenarios)

    run_config = DEFAULT_CONFIG
    if args.base_uniform_real_wacc is not None:
        if args.eu_site is not None:
            parser.error("--base-uniform-real-wacc darf die expliziten EU-Komponentenraten nicht ersetzen; nutze real_wacc_shift_fraction oder real_wacc_multiplier.")
        if not args.base_wacc_source:
            parser.error(
                "--base-wacc-source ist zusammen mit --base-uniform-real-wacc erforderlich."
            )
        run_config = with_uniform_real_wacc(
            run_config,
            args.base_uniform_real_wacc,
            source=args.base_wacc_source,
            note="Standortbezogener Basis-WACC der Sensitivitätsanalyse.",
        )
    try:
        artifacts = run_h2_sensitivity(
            args.input,
            args.cases,
            args.output_dir,
            scenarios=scenarios,
            config=run_config,
            overwrite=args.overwrite,
            continue_on_infeasible=args.continue_on_infeasible,
            solver_output=args.solver_output,
            solver_backend=args.solver,
            eu_site=args.eu_site, eu_design_path=args.eu_design, manual_limits_path=args.manual_limits,
            emission_factor_metadata_path=args.emission_factor_metadata,
            require_separate_emission_factors=args.require_separate_emission_factors,
            emissions_reporting=args.emissions_reporting.replace("-", "_"),
            reuse_baseline_directory=args.reuse_baseline_dir,
            annual_h2_delivery_kg=args.annual_h2_delivery_kg,
        )
    except (
        FileNotFoundError,
        FileExistsError,
        H2RunError,
        HourlyInputError,
        HydrogenOptimizationError,
        NotImplementedError,
        OSError,
        TypeError,
        ValueError,
    ) as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 1

    comparison = pd.read_csv(artifacts.comparison_path)
    columns = [
        "case_id",
        "scenario",
        "lcoh_eur_per_kg_h2",
        "lcoh_change_percent_vs_baseline",
        "wind_capacity_mw",
        "h2_storage_capacity_kg",
    ]
    metadata = json.loads(artifacts.metadata_path.read_text(encoding="utf-8"))
    print(f"Fallbearbeitung abgeschlossen: {len(comparison)} optimal, "
          f"{metadata.get('number_of_infeasible_runs', 0)} nicht lösbar.")
    print(comparison[columns].to_string(index=False))
    print(f"Vergleichstabelle: {artifacts.comparison_path}")
    print(f"Metadaten: {artifacts.metadata_path}")
    return 0


if __name__ == "__main__":
    return_code = main()
    if return_code:
        raise SystemExit(return_code)


__all__ = [
    "COMPARISON_FILENAME",
    "DEFAULT_CASE_TABLE",
    "METADATA_FILENAME",
    "SensitivityArtifacts",
    "SensitivityCase",
    "build_argument_parser",
    "load_sensitivity_cases",
    "main",
    "run_h2_sensitivity",
]
