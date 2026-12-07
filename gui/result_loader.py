"""Read native H2 exports, provenance and validator reports without any solver import."""
from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

from .case_study_registry import Registry, SiteConfiguration, ResultReference, contained_path, file_sha256, read_json, extract_year_roles, load_registry
from .result_duplicates import collapse_duplicate_results, collapse_duplicate_sensitivity_collections
from .analysis_contracts import native_contract_fields
from .result_visibility import visible_results
from . import jobs

NATIVE_TO_ID = {"reference": "S0", "red_monthly": "S1", "red_hourly": "S2", "off_grid": "S3"}
DIRECT_METHOD = "electricitymaps_provider_direct_grid_contribution"
_OPERATIONAL_FIELDS = ("annual_grid_emissions_kg_co2e", "operational_emission_intensity_kg_co2e_per_kg_h2")


@dataclass
class ResultBundle:
    summary: pd.DataFrame
    metadata: dict[str, Any]
    hourly: dict[str, pd.DataFrame] = field(default_factory=dict)
    validation: dict[str, Any] = field(default_factory=dict)
    provenance: dict[str, Any] = field(default_factory=dict)
    native_summary: pd.DataFrame | None = None

    def derived_operational_metrics(self) -> pd.DataFrame:
        return derived_operational_metrics(self)


def _output_path(root, path, *, must_exist=False):
    p = contained_path(root, path, must_exist=must_exist)
    output_root = contained_path(root, "outputs_h2")
    if not p.is_relative_to(output_root):
        raise ValueError("Ergebnisse dürfen nur aus outputs_h2 geladen werden.")
    return p


def _scenario_ids(frame):
    frame = frame.copy()
    if "scenario_id" not in frame:
        if "scenario" in frame:
            frame["scenario_id"] = frame["scenario"].map(NATIVE_TO_ID).fillna(frame["scenario"])
        else:
            frame["scenario_id"] = [f"Fall {i+1}" for i in range(len(frame))]
    return frame


def operational_policy(site: SiteConfiguration) -> dict[str, Any]:
    """Only the explicit current EU registry policy enables revaluation.

    A historical directory read on its own remains a native archive view.
    No inference from a site's name, CSV suffix or a factor's variation occurs.
    """
    policy = site.metadata.get("operational_emissions", {})
    if (site.study_id in ("eu_2023", "eu_2024") and not site.historical and
            isinstance(policy, dict) and policy.get("method") == DIRECT_METHOD):
        return dict(policy)
    return {}


def emission_context(row) -> dict[str, Any] | None:
    """Explicit context for the same selected case's hourly/detail view."""
    if row.get("operational_emissions_method") != DIRECT_METHOD or row.get("study_id") not in ("eu_2023", "eu_2024"):
        return None
    return {"method": DIRECT_METHOD, "study_id": row.get("study_id"), "site_id": str(row.get("site_id")),
            "release_id": row.get("operational_emissions_release_id")}


def _registered_direct_factors(site_id, model_year=2024):
    # This module owns the registered source gate, file hashes and source-zone
    # semantics. Importing it is deliberately lazy and never imports a solver.
    from h2_dynamic_emissions import load_registered_hourly_factors
    return (load_registered_hourly_factors(site_id, 2023) if model_year == 2023
            else load_registered_hourly_factors(site_id))


def _site_direct_factors(site):
    year = site.metadata.get("design", {}).get("time", {}).get("historical_year", 2024)
    factors, binding = (_registered_direct_factors(site.site_id, 2023) if year == 2023
                        else _registered_direct_factors(site.site_id))
    expected = operational_policy(site).get("release_ids", {}).get(site.site_id)
    if expected and binding.get("release_id") != expected:
        raise ValueError("Registry and selected year use different emission releases.")
    return factors, binding


def _native_direct_assessment(root, row, site_id, factors, binding, *, include_hourly=False):
    """A separately identified reading of immutable native dispatch exports.

    The historical validator remains evidence for its original result; these
    new products get their own source/calendar/denominator/Decimal checks.
    """
    from reassess_h2_grid_emissions import calculate_grid_emissions, csv_file, time_index, H2_TOL
    if binding.get("model_year") not in (2023, 2024) or not binding.get("release_id") or not binding.get("assessment_scope"):
        raise ValueError("Der registrierte Direct-Vertrag benennt Jahr, Release oder Bilanzgrenze nicht vollständig.")
    if binding.get("source_zone") != {"hamburg_moorburg": "DE", "huelva_la_rabida": "ES"}.get(site_id):
        raise ValueError("Die registrierte Direct-Quellzone passt nicht zum ausgewählten Standort.")
    directory = _output_path(root, str(row["__result_directory"]), must_exist=True)
    paths = {name: _output_path(root, directory / name, must_exist=True)
             for name in ("summary.csv", "run_metadata.json", "hourly_operation.csv")}
    before = {name: file_sha256(path) for name, path in paths.items()}
    original_summary = csv_file(paths["summary.csv"], ("scenario", "input_sha256", "solver_status",
        "annualization_factor", "annual_h2_delivered_kg"))
    if len(original_summary) != 1:
        raise ValueError("Die dynamische Bewertung benötigt genau eine unveränderte native Summary je Fall.")
    native = original_summary[0]
    if float(native["annualization_factor"]) != 1.0:
        raise ValueError("Die aktive vollständige EU-Jahresbewertung benötigt den unveränderten Jahresfaktor 1.")
    metadata = read_json(paths["run_metadata.json"])
    native_input = metadata.get("input", {})
    actual_site = native_input.get("eu_site_configuration", {}).get("site_id")
    if actual_site != site_id:
        raise ValueError("Die gespeicherten Standortmetadaten passen nicht zur aktiven Direct-Zone.")
    if (native["solver_status"] != "optimal" or metadata.get("scenario") != native["scenario"] or
            native_input.get("sha256") != native["input_sha256"] or
            str(row.get("scenario_id")) != NATIVE_TO_ID.get(native["scenario"], native["scenario"])):
        raise ValueError("Native Summary, Metadaten und ausgewähltes Szenario sind nicht konsistent.")
    for name in ("annualization_factor", "annual_h2_delivered_kg"):
        if name in metadata.get("result", {}) and float(metadata["result"][name]) != float(native[name]):
            raise ValueError("Die native Summary und die Ergebnis-Metadaten widersprechen sich: " + name)
    if pd.notna(row.get("input_sha256")) and row["input_sha256"] != native["input_sha256"]:
        raise ValueError("Die ausgewählte Ergebnistabelle gehört zu einem anderen nativen Input.")
    if pd.notna(row.get("annual_h2_delivered_kg")):
        selected_delivery = float(row["annual_h2_delivered_kg"])
        # Pandas CSV round-trips can differ by one binary float step. Reuse the
        # existing absolute H2 check; never add a quantity-dependent relative
        # allowance. The calculation below still uses the original CSV value.
        if not np.isfinite(selected_delivery) or abs(selected_delivery - float(native["annual_h2_delivered_kg"])) > H2_TOL:
            raise ValueError("Die ausgewählte Ergebnistabelle besitzt einen abweichenden H₂-Nenner.")
    hourly = csv_file(paths["hourly_operation.csv"], ("timestamp", "grid_import_mwh", "h2_demand_kg"))
    stamps = time_index(hourly)
    start = pd.Timestamp(binding["interval_start_utc"])
    end = pd.Timestamp(binding["interval_end_utc_exclusive"])
    if (start.tz is None or end.tz is None or len(stamps) != len(factors) or
            pd.Timestamp(stamps[0]) != start or pd.Timestamp(stamps[-1]) + pd.Timedelta(hours=1) != end):
        raise ValueError("Der gespeicherte UTC-Jahreskalender passt nicht zum registrierten Direct-Vertrag.")
    calculated = calculate_grid_emissions(hourly, factors,
        annualization_factor=native["annualization_factor"],
        annual_h2_delivered_kg=native["annual_h2_delivered_kg"])
    if any(file_sha256(path) != before[name] for name, path in paths.items()):
        raise ValueError("Native Ergebnisdateien wurden während der dynamischen Bewertung geändert.")
    receipt = {"schema_version": "gui-operational-assessment-1", "method": DIRECT_METHOD,
        "release_id": binding["release_id"], "provider": binding.get("provider"),
        "source_zone": binding.get("source_zone"), "model_calendar_zone": binding.get("model_calendar_zone"),
        "assessment_scope": binding["assessment_scope"], "limitations": binding.get("limitations", []),
        "factor_binding": binding, "source_result_directory": str(directory),
        "native_files_sha256": {str(paths[name]): digest for name, digest in before.items()},
        "native_summary": original_summary, "hours": len(hourly),
        "arithmetic_checks": calculated["checks"],
        "native_dispatch_costs_and_regulatory_results_unchanged": True,
        "validation_scope": "Separate registered-source, exact UTC calendar, same H2 denominator and Decimal arithmetic checks; historical solver/validator evidence still refers to the original native export."}
    fields = {
        "annual_grid_emissions_kg_co2e": calculated["summary"]["annual_grid_emissions_kg_co2e"],
        "operational_emission_intensity_kg_co2e_per_kg_h2": calculated["summary"]["grid_emission_intensity_kg_co2e_per_kg_h2"],
        "operational_emissions_method": DIRECT_METHOD,
        "operational_emissions_assessment_status": "evaluated_from_saved_dispatch",
        "operational_emissions_release_id": binding["release_id"],
        "operational_emissions_provider": binding.get("provider", "Electricity Maps"),
        "operational_emissions_source_zone": binding.get("source_zone"),
        "operational_emissions_assessment_scope": binding["assessment_scope"],
        "operational_emissions_limitations_json": json.dumps(binding.get("limitations", []), ensure_ascii=False),
        "__operational_native_summary_json": json.dumps(original_summary, ensure_ascii=False),
        "__operational_assessment_receipt_json": json.dumps(receipt, ensure_ascii=False),
    }
    updated_hourly = None
    if include_hourly:
        # Use exactly the existing native reader for dispatch/regulatory
        # columns. Only the two operational columns below are replaced.
        updated_hourly = pd.read_csv(paths["hourly_operation.csv"])
        for name in ("grid_emission_factor_kg_co2e_per_mwh", "operational_grid_emissions_kg_co2e"):
            if name in updated_hourly:
                updated_hourly["native_" + name] = updated_hourly[name]
        updated_hourly["grid_emission_factor_kg_co2e_per_mwh"] = [r["factor_kg_co2e_per_mwh"] for r in calculated["hourly"]]
        updated_hourly["operational_grid_emissions_kg_co2e"] = [r["grid_emissions_kg_co2e"] for r in calculated["hourly"]]
        for name in calculated["hourly"][0]:
            if name.startswith("factor_source_") or name == "quality_status":
                updated_hourly[name] = [r[name] for r in calculated["hourly"]]
        updated_hourly["operational_emissions_method"] = DIRECT_METHOD
        updated_hourly["operational_emissions_release_id"] = binding["release_id"]
        if metadata.get('battery_carbon_account'):
            from h2_battery_carbon import add_carbon_account
            for name in list(updated_hourly):
                if name.startswith('battery_co2_'):
                    updated_hourly['native_'+name] = updated_hourly[name]
            dt = metadata['calendar_scope']['annualization']['time_step_hours']
            updated_hourly = add_carbon_account(updated_hourly, metadata['battery'], dt)
        updated_hourly["timestamp"] = pd.to_datetime(updated_hourly.timestamp, utc=True, errors="raise")
        if any(file_sha256(path) != before[name] for name, path in paths.items()):
            raise ValueError("Native Ergebnisdateien wurden während des Ladens der Direct-Stundenansicht geändert.")
    return fields, receipt, updated_hourly


def _active_operational_assessment(frame, root, site):
    if frame.empty or not operational_policy(site):
        return frame
    assessed = frame.reset_index(drop=True).copy()
    for name in _OPERATIONAL_FIELDS:
        assessed["__native_" + name] = assessed[name] if name in assessed else np.nan
        assessed[name] = np.nan
    assessed["operational_emissions_method"] = DIRECT_METHOD
    assessed["operational_emissions_assessment_status"] = "blocked"
    assessments = {}
    try:
        factors, binding = _site_direct_factors(site)
        for index, row in assessed.iterrows():
            try:
                key = tuple(str(row.get(name)) for name in ("__result_directory", "scenario_id", "input_sha256", "annual_h2_delivered_kg"))
                if key not in assessments:
                    assessments[key] = _native_direct_assessment(root, row, site.site_id, factors, binding)[0]
                for name, value in assessments[key].items():
                    if name not in assessed:
                        assessed[name] = None
                    assessed.at[index, name] = value
            except (OSError, ValueError, KeyError, TypeError) as exc:
                assessed.at[index, "operational_emissions_assessment_reason"] = str(exc)
        # Re-check the cached source gate after all native dispatch files were
        # read. A changed original factor file cannot retain active results.
        _site_direct_factors(site)
    except (ImportError, OSError, ValueError, KeyError, TypeError) as exc:
        for name in _OPERATIONAL_FIELDS:
            assessed[name] = np.nan
        assessed["operational_emissions_assessment_status"] = "blocked"
        assessed["operational_emissions_assessment_reason"] = str(exc)
    return assessed


def _result_paths(frame, csv_path, root):
    paths = []
    for _, row in frame.iterrows():
        if pd.notna(row.get("source_result_directory")):
            path = contained_path(root, str(row["source_result_directory"]))
        elif pd.notna(row.get("result_directory")):
            supplied = Path(str(row["result_directory"]))
            path = contained_path(root, supplied if supplied.is_absolute() else csv_path.parent / supplied)
        else:
            path = csv_path.parent
        paths.append(str(_output_path(root, path)))
    frame = frame.copy()
    frame["__result_directory"] = paths
    return frame


def _fill_missing_native_summaries(frame: pd.DataFrame, root: Path) -> pd.DataFrame:
    """Fill absent cells from the exact saved case; preserve existing values.

    Condensed analysis tables can omit solver diagnostics and temporal flags.
    Only a unique scenario/input-matched native summary and its scalar result
    metadata are used. Empty native values remain empty; no values are derived.
    """
    frame = frame.reset_index(drop=True).copy()
    if frame.empty or "__result_directory" not in frame:
        return frame
    cached = {}
    for index, row in frame.iterrows():
        try:
            directory = _output_path(root, str(row["__result_directory"]), must_exist=True)
            if directory not in cached:
                summary_path = directory / "summary.csv"
                summary = _scenario_ids(pd.read_csv(summary_path)) if summary_path.is_file() else pd.DataFrame()
                metadata_path = directory / "run_metadata.json"
                metadata = read_json(metadata_path) if metadata_path.is_file() else {}
                cached[directory] = (summary_path, summary, metadata_path, metadata)
            summary_path, native, metadata_path, metadata = cached[directory]
            if len(native) != 1:
                continue
            native_row = native.iloc[0]
            if pd.notna(row.get("scenario_id")) and str(row.scenario_id) != str(native_row.scenario_id):
                continue
            if pd.notna(row.get("input_sha256")) and pd.notna(native_row.get("input_sha256")) and row.input_sha256 != native_row.input_sha256:
                continue
            candidates = dict(native_row)
            # JSON result fields are a fallback for old condensed CSV exports.
            # Nested structures/model parameters are deliberately not flattened.
            for field_name, value in metadata.get("result", {}).items():
                if isinstance(value, (str, int, float, bool)) and (field_name not in candidates or pd.isna(candidates[field_name])):
                    candidates[field_name] = value
            filled = []
            for field_name, value in candidates.items():
                if field_name.startswith("__") or pd.isna(value):
                    continue
                if field_name in frame and pd.notna(frame.at[index, field_name]):
                    continue
                if field_name not in frame:
                    frame[field_name] = np.nan if isinstance(value, (int, float, np.number)) and not isinstance(value, (bool, np.bool_)) else None
                elif isinstance(value, (str, bool)) and frame[field_name].dtype.kind not in "OUSb":
                    frame[field_name] = frame[field_name].astype(object)
                frame.at[index, field_name] = value
                filled.append(field_name)
            frame.at[index, "__native_summary_path"] = str(summary_path)
            frame.at[index, "__native_summary_sha256"] = file_sha256(summary_path)
            if metadata_path.is_file():
                frame.at[index, "__native_metadata_path"] = str(metadata_path)
                frame.at[index, "__native_metadata_sha256"] = file_sha256(metadata_path)
                # Preserve native rows; add compact display contracts only.
                # Actual hourly input comparisons remain lazy in OAT views.
                for contract_field, contract_value in native_contract_fields(metadata, row, directory, root).items():
                    if contract_field not in frame:
                        frame[contract_field] = None
                    frame.at[index, contract_field] = contract_value
            frame.at[index, "__native_filled_fields"] = ", ".join(filled)
        except (ValueError, KeyError, FileNotFoundError):
            # Missing/in-progress/unsafe or mismatched sources remain unavailable.
            continue
    return frame.infer_objects()


def _read_registered_reference(registry, ref: ResultReference, site: SiteConfiguration):
    if not ref.path.is_file():
        if ref.optional:
            return pd.DataFrame()
        raise FileNotFoundError(f"Registrierte Ergebnisdatei fehlt: {ref.path}")
    csv = _output_path(registry.repo_root, ref.path, must_exist=True)
    frame = _scenario_ids(pd.read_csv(csv))
    if "site_id" in frame:
        frame = frame.loc[frame.site_id == site.site_id].copy()
    else:
        frame["site_id"] = site.site_id
    if "demand_profile" not in frame:
        frame["demand_profile"] = ref.profile or next(iter(site.profiles), None)
    if ref.exclude_profiles:
        frame = frame.loc[~frame.demand_profile.isin(ref.exclude_profiles)].copy()
    frame["study_id"] = site.study_id
    frame["site_label"] = site.label
    frame["historical_case_study"] = site.historical
    frame["__collection"] = ref.label
    frame["__source_csv"] = str(csv)
    frame["__source_csv_sha256"] = file_sha256(csv)
    frame["source_label"] = ref.label
    frame["profile"] = frame["demand_profile"]
    if "sensitivity_parameter" not in frame and "parameter" in frame:
        frame["sensitivity_parameter"] = frame["parameter"]
    if "parameter" not in frame and "sensitivity_parameter" in frame:
        frame["parameter"] = frame["sensitivity_parameter"]
    frame = _result_paths(frame, csv, registry.repo_root)
    return _fill_missing_native_summaries(frame, registry.repo_root)


def _gui_job_tables(registry: Registry, site: SiteConfiguration, *, sensitivity: bool) -> list[pd.DataFrame]:
    """Discover only persisted GUI jobs for this exact study/site selection."""
    root = registry.repo_root
    jobs_root = _output_path(root, "outputs_h2/gui_runs")
    if not jobs_root.is_dir():
        return []
    frames = []
    for job in sorted(jobs_root.iterdir(), reverse=True):
        if not job.is_dir() or not (job / "plan.json").is_file():
            continue
        try:
            plan_path = _output_path(root, job / "plan.json", must_exist=True)
            expected_path = job / "plan.sha256"
            if not expected_path.is_file() or file_sha256(plan_path) != expected_path.read_text(encoding="ascii").strip():
                continue
            record = read_json(plan_path)
            status = jobs.read_status(job) if (job / "status.json").is_file() else {}
            state = status.get("state", "unknown")
            for execution in record.get("execution_plans", []):
                if execution.get("study_id") != site.study_id or execution.get("site_id") != site.site_id:
                    continue
                profile = execution.get("profile_id")
                if profile not in site.profiles:
                    continue
                requested_design = record.get("requested_plan", {}).get("gui_oat_design")
                execution_design = execution.get("gui_oat_design")
                # Explicit new OAT experiments retain their own baselines for
                # both numeric curves and categorical profile comparisons.
                # Older cost-only discovery semantics remain unchanged.
                new_oat = isinstance(requested_design, dict) or isinstance(execution_design, dict)
                out = _output_path(root, execution["output_directory"])
                csv = out / "sensitivity_comparison.csv"
                tables = []
                if csv.is_file():
                    table = _result_paths(_scenario_ids(pd.read_csv(csv)), csv, root)
                    if "case_id" in table:
                        if sensitivity:
                            parameter_field="sensitivity_parameter" if "sensitivity_parameter" in table else "parameter" if "parameter" in table else None
                            # Demand curves include the native 100 % case. It
                            # must come from this same GUI execution/profile,
                            # rather than a separately registered baseline.
                            has_quantity=parameter_field is not None and table[parameter_field].eq("h2_demand_multiplier").any()
                            if not has_quantity and not new_oat:table=table.loc[table.case_id != "baseline"].copy()
                        else:
                            table=table.loc[table.case_id == "baseline"].copy()
                    elif sensitivity:
                        continue
                    tables.append((table,csv))
                elif (not sensitivity or new_oat) and out.is_dir():
                    # Failed/in-progress jobs can still have saved optimal
                    # native cases. These remain visibly partial/unaccepted.
                    for summary in jobs.verified_partial_summaries(execution):
                        if summary.parent.parent.name != "baseline":
                            continue
                        table = _result_paths(_scenario_ids(pd.read_csv(summary)),summary,root)
                        table["case_id"] = "baseline"
                        tables.append((table,summary))
                for table, source_csv in tables:
                    if table.empty:
                        continue
                    table = _fill_missing_native_summaries(table, root)
                    if "solver_status" in table:
                        table = table.loc[table.solver_status == "optimal"].copy()
                    if table.empty:
                        continue
                    label = f"GUI {job.name} · {state}"
                    if state != "completed" or status.get("validation_status") != "passed":
                        label += " · teilweise / nicht vollständig validiert"
                    table["study_id"], table["site_id"], table["site_label"] = site.study_id,site.site_id,site.label
                    table["demand_profile"], table["profile"] = profile,profile
                    table["historical_case_study"] = site.historical
                    table["__collection"], table["source_label"] = label,label
                    table["__source_csv"], table["__source_csv_sha256"] = str(source_csv),file_sha256(source_csv)
                    table["gui_job_state"], table["gui_validation_status"] = state,status.get("validation_status","not_run")
                    table["gui_job_id"] = job.name
                    if run_name := record.get("requested_plan", {}).get("run_name"):
                        table["gui_run_name"] = run_name
                    table["gui_job_plan_sha256"] = file_sha256(plan_path)
                    if sensitivity and new_oat:
                        # One explicitly composed GUI experiment is one saved
                        # family across its child profile CSVs. Native source
                        # bindings remain separate on every original row.
                        table["__gui_oat_family_id"] = job.name + ":" + file_sha256(plan_path)
                    if "sensitivity_parameter" not in table and "parameter" in table:
                        table["sensitivity_parameter"] = table["parameter"]
                    if sensitivity and new_oat and "sensitivity_parameter" not in table:
                        table["sensitivity_parameter"] = "baseline"
                        table["parameter"] = "baseline"
                    frames.append(table.reset_index(drop=True))
        except (ValueError,KeyError,FileNotFoundError,pd.errors.EmptyDataError,pd.errors.ParserError):
            # In-progress partial writes, missing files or an unsafe registry
            # reference cannot be represented as a successful result.
            continue
    return frames


def load_registered_results(registry: Registry, study_id: str, site_id: str, profile: str | None = None) -> pd.DataFrame:
    site = registry.get_site(study_id, site_id)
    frames = [_read_registered_reference(registry, ref, site) for ref in site.result_sources]
    frames.extend(_gui_job_tables(registry,site,sensitivity=False))
    frames = [f for f in frames if not f.empty]
    if not frames:
        return pd.DataFrame()
    results = pd.concat(frames, ignore_index=True)
    if profile is not None:
        if profile not in site.profiles:
            raise ValueError(f"Unbekanntes Nachfrageprofil: {profile}")
        results = results.loc[results.demand_profile == profile].copy()
    results = visible_results(results, registry.repo_root)
    native = collapse_duplicate_results(results, registry.repo_root,
        validation_lookup=lambda path: validation_for_result(path, registry.repo_root))
    return _active_operational_assessment(native, registry.repo_root, site)


def load_sensitivity_comparisons(registry: Registry, study_id: str, site_id: str) -> pd.DataFrame:
    site = registry.get_site(study_id, site_id)
    frames = [_read_registered_reference(registry, ref, site) for ref in site.sensitivity_sources]
    frames.extend(_gui_job_tables(registry,site,sensitivity=True))
    frames = [f for f in frames if not f.empty]
    if not frames:
        return pd.DataFrame()
    results = visible_results(pd.concat(frames, ignore_index=True), registry.repo_root)
    native = collapse_duplicate_sensitivity_collections(results, registry.repo_root,
        validation_lookup=lambda path: validation_for_result(path, registry.repo_root))
    return _active_operational_assessment(native, registry.repo_root, site)


def load_job_results(job_dir: str | Path, repo_root: str | Path) -> pd.DataFrame:
    """Read only the selected persisted job, including its numeric OAT variants.

    The plan hash and each native comparison source are bound to the returned
    rows. Partial jobs remain partial; their global status never replaces the
    independent report for a particular native result. Reading starts no process.
    """
    root = Path(repo_root).resolve()
    job = _output_path(root, job_dir, must_exist=True)
    jobs_root = _output_path(root, "outputs_h2/gui_runs")
    if not job.is_relative_to(jobs_root) or job == jobs_root:
        raise ValueError("Der gewählte Auftrag muss unter outputs_h2/gui_runs liegen.")
    plan_path = _output_path(root, job / "plan.json", must_exist=True)
    expected_path = job / "plan.sha256"
    if not expected_path.is_file() or file_sha256(plan_path) != expected_path.read_text(encoding="ascii").strip():
        raise ValueError("Der gespeicherte GUI-Auftrag ist nicht an seinen Plan-Hash gebunden.")
    record = read_json(plan_path)
    status = jobs.read_status(job) if (job / "status.json").is_file() else {}
    state = status.get("state", "unknown")
    label = f"GUI {job.name} · {state}"
    if state != "completed" or status.get("validation_status") != "passed":
        label += " · teilweise / nicht vollständig validiert"
    frames = []
    for execution in record.get("execution_plans", []):
        out = _output_path(root, execution["output_directory"])
        if not out.is_relative_to(job):
            raise ValueError("Die Ergebnisablage gehört nicht zum ausgewählten GUI-Auftrag.")
        tables = []
        for filename in ("sensitivity_comparison.csv", "scenario_comparison.csv"):
            csv = out / filename
            if csv.is_file():
                tables = [(_result_paths(_scenario_ids(pd.read_csv(csv)), csv, root), csv)]
                break
        if not tables and out.is_dir():
            # A failed worker can already have native optimal exports without
            # its aggregate comparison. Expose those exact files honestly.
            for summary_path in jobs.verified_partial_summaries(execution):
                table = _result_paths(_scenario_ids(pd.read_csv(summary_path)), summary_path, root)
                table["case_id"] = summary_path.parent.parent.name
                tables.append((table, summary_path))
        for table, source_csv in tables:
            if any(not Path(str(path)).is_relative_to(out) for path in table["__result_directory"]):
                raise ValueError("Ein nativer Ergebnisverweis gehört nicht zur gewählten Auftragsausführung.")
            table = _fill_missing_native_summaries(table, root)
            if "solver_status" in table:
                table = table.loc[table.solver_status == "optimal"].copy()
            if table.empty:
                continue
            context = execution.get("gui_context", {})
            profile = execution.get("profile_id")
            table["study_id"] = execution.get("study_id")
            table["site_id"] = execution.get("site_id")
            table["site_label"] = context.get("site_label", execution.get("site_id"))
            table["profile"], table["demand_profile"] = profile, profile
            table["historical_case_study"] = context.get("historical", execution.get("runner_kind") == "legacy")
            table["__collection"], table["source_label"] = label, label
            table["__source_csv"], table["__source_csv_sha256"] = str(source_csv), file_sha256(source_csv)
            table["gui_job_id"], table["gui_job_state"] = job.name, state
            if run_name := record.get("requested_plan", {}).get("run_name"):
                table["gui_run_name"] = run_name
            table["gui_validation_status"] = status.get("validation_status", "not_run")
            table["gui_job_plan_sha256"] = file_sha256(plan_path)
            if "sensitivity_parameter" not in table and "parameter" in table:
                table["sensitivity_parameter"] = table["parameter"]
            if "sensitivity_value" not in table and "value" in table:
                table["sensitivity_value"] = table["value"]
            frames.append(table.reset_index(drop=True))
    if not frames:
        return pd.DataFrame()
    results = visible_results(pd.concat(frames, ignore_index=True), root)
    if results.empty:
        return results
    native = collapse_duplicate_results(results, root,
        validation_lookup=lambda path: validation_for_result(path, root))
    # A selected active GUI job is also a registry-scoped view. Standalone
    # native directory reads below still require explicit assessment context.
    registry_path = root / "gui/case_studies.json"
    if not registry_path.is_file():
        return native
    registry = load_registry(root, registry_path)
    parts = []
    for (study_id, site_id), group in native.groupby(["study_id", "site_id"], sort=False, dropna=False):
        site = registry.get_site(str(study_id), str(site_id))
        parts.append(_active_operational_assessment(group, root, site))
    return pd.concat(parts, ignore_index=True) if parts else native


def validation_for_result(path: str | Path, repo_root: str | Path) -> dict[str, Any]:
    selected = _output_path(repo_root, path, must_exist=True)
    if selected.is_file():
        selected = selected.parent
    output_root = contained_path(repo_root, "outputs_h2")
    candidates = []
    for parent in (selected, *selected.parents):
        if not parent.is_relative_to(output_root):
            break
        candidates.extend([parent / "validation/validation_report.json", parent / "validation_report.json"])
    for report_path in candidates:
        if not report_path.is_file():
            continue
        report = read_json(report_path)
        binding = report.get("source_comparison", {})
        try:
            csv_path = _output_path(repo_root, binding["path"], must_exist=True)
            hash_matches = file_sha256(csv_path) == binding.get("sha256")
            comp = _scenario_ids(pd.read_csv(csv_path))
            comp = _result_paths(comp, csv_path, repo_root)
            covered = selected == csv_path.parent or str(selected) in set(comp["__result_directory"])
        except (KeyError, ValueError, FileNotFoundError):
            covered, hash_matches = False, False
        if not covered:
            continue
        return {"status": "passed" if report.get("all_checks_passed") is True and hash_matches else "failed_or_changed",
            "report_path": str(report_path), "report_sha256": file_sha256(report_path),
            "source_comparison_hash_matches": hash_matches, "covers_selected_result": True,
            "report": report,
            "interpretation": "Gespeicherter unabhängiger Prüferbericht mit Vergleichstabellen-Hash; keine neue Prüfung der Stundenexports beim Anzeigen."}
    return {"status": "not_found", "covers_selected_result": False,
        "interpretation": "Kein eindeutig an diesen Ergebnisfall gebundener Prüferbericht gefunden; optimaler Solverstatus ersetzt keinen Validierungsnachweis."}


def _input_hash_check(root, metadata):
    raw = metadata.get("input", {})
    expected = raw.get("sha256")
    declared_path = raw.get("source_path")
    if not declared_path:
        return {"status": "not_recorded", "expected_sha256": expected}
    try:
        path = contained_path(root, declared_path, must_exist=True)
        actual = file_sha256(path)
        return {"path": str(path), "expected_sha256": expected, "actual_sha256": actual,
            "status": "matches" if actual == expected else "mismatch"}
    except (ValueError, FileNotFoundError) as exc:
        return {"path": declared_path, "expected_sha256": expected, "status": "unavailable", "reason": str(exc)}


def load_result_directory(path: str | Path, repo_root: str | Path, include_hourly: bool = False,
                          *, emission_context: dict[str, Any] | None = None) -> ResultBundle:
    directory = _output_path(repo_root, path, must_exist=True)
    if directory.is_file():
        directory = directory.parent
    comparison = directory / "scenario_comparison.csv"
    single = directory / "summary.csv"
    if comparison.is_file():
        csv_path = comparison
        metadata_path = directory / "scenario_comparison_metadata.json"
    elif single.is_file():
        csv_path = single
        metadata_path = directory / "run_metadata.json"
    else:
        raise FileNotFoundError(f"Keine native Vergleichs-/Ergebnisdatei in {directory}")
    summary = _result_paths(_scenario_ids(pd.read_csv(csv_path)), csv_path, repo_root).reset_index(drop=True)
    metadata = read_json(metadata_path) if metadata_path.is_file() else {}
    hourly, run_metadata, hashes = {}, {}, []
    files = {str(csv_path): file_sha256(csv_path)}
    if metadata_path.is_file():
        files[str(metadata_path)] = file_sha256(metadata_path)
    for _, row in summary.iterrows():
        scenario = str(row["scenario_id"])
        result_dir = _output_path(repo_root, row["__result_directory"], must_exist=True)
        run_path = result_dir / "run_metadata.json"
        run = read_json(run_path) if run_path.is_file() else {}
        run_metadata[scenario] = run
        hashes.append({"scenario_id": scenario, **_input_hash_check(repo_root, run)})
        if run_path.is_file():
            files[str(run_path)] = file_sha256(run_path)
        if include_hourly:
            hourly_path = result_dir / "hourly_operation.csv"
            if not hourly_path.is_file():
                raise FileNotFoundError(f"Stundenexport fehlt: {hourly_path}")
            h = pd.read_csv(hourly_path)
            if "timestamp" not in h:
                raise ValueError(f"Stundenexport enthält keine timestamp-Spalte: {hourly_path}")
            h["timestamp"] = pd.to_datetime(h.timestamp, utc=True, errors="raise")
            if h.timestamp.duplicated().any() or not h.timestamp.is_monotonic_increasing:
                raise ValueError(f"Stundenexport hat keine eindeutige aufsteigende Zeitachse: {hourly_path}")
            hourly[scenario] = h
            files[str(hourly_path)] = file_sha256(hourly_path)
    if comparison.is_file():
        metadata = {"scenario_comparison": metadata, "runs": run_metadata}
    validation = validation_for_result(directory, repo_root)
    provenance = {"source_directory": str(directory), "files_sha256": files,
        "input_hash_checks": hashes, "hashes_checked_without_solver": True}
    bundle = ResultBundle(summary, metadata, hourly, validation, provenance)
    if emission_context is not None:
        _assess_result_bundle(bundle, repo_root, emission_context, include_hourly=include_hourly)
    return bundle


def _assess_result_bundle(bundle, root, context, *, include_hourly):
    """An explicit detail view of an already policy-selected active case."""
    if context.get("method") != DIRECT_METHOD or context.get("study_id") not in ("eu_2023", "eu_2024"):
        raise ValueError("Die explizite dynamische Ergebnisansicht benötigt die aktive EU-Direct-Methode.")
    registry_path = Path(root) / "gui/case_studies.json"
    registry = load_registry(root, registry_path)
    site = registry.get_site(context["study_id"], context["site_id"])
    if not operational_policy(site):
        raise ValueError("Diese Registry gibt keine aktive Direct-Bewertung für die Ergebnisansicht vor.")
    factors, binding = _site_direct_factors(site)
    if context.get("release_id") and context["release_id"] != binding["release_id"]:
        raise ValueError("Tabellenansicht und Detailansicht verwenden unterschiedliche Direct-Releases; Auswahl neu laden.")
    bundle.native_summary = bundle.summary.copy(deep=True)
    summaries = bundle.summary.copy(deep=True)
    # CSV inference can make native integer-valued metrics int64. The direct
    # assessment can produce fractional values; keep the native copy intact.
    for name in _OPERATIONAL_FIELDS:
        if name in summaries:
            summaries[name] = summaries[name].astype(float)
    receipts = []
    for index, row in summaries.iterrows():
        fields, receipt, assessed_hourly = _native_direct_assessment(root, row, site.site_id, factors, binding,
            include_hourly=include_hourly)
        for name in _OPERATIONAL_FIELDS:
            summaries.at[index, "__native_" + name] = row.get(name)
        for name, value in fields.items():
            if name not in summaries:
                summaries[name] = None
            summaries.at[index, name] = value
        summaries.at[index, "study_id"] = site.study_id
        summaries.at[index, "site_id"] = site.site_id
        if include_hourly:
            bundle.hourly[str(row["scenario_id"])] = assessed_hourly
        receipts.append(receipt)
    _site_direct_factors(site)
    bundle.summary = summaries
    bundle.provenance["operational_assessment"] = receipts
    bundle.provenance["native_summary_preserved"] = True
    bundle.provenance["native_metadata_unchanged"] = True


def derived_operational_metrics(bundle: ResultBundle) -> pd.DataFrame:
    """Display sums/ratios from saved exports; not a second model calculation."""
    records = []
    for _, row in bundle.summary.iterrows():
        scenario = str(row["scenario_id"])
        h = bundle.hourly.get(scenario)
        values = {"scenario_id": scenario}
        if h is None:
            records.append(values)
            continue
        factor = float(row.get("annualization_factor", 1))
        annual_sums = {
            "annual_grid_import_mwh": ("grid_import_mwh",),
            "annual_direct_renewable_use_mwh": ("pv_self_consumption_mwh", "wind_self_consumption_mwh"),
            "annual_curtailment_mwh": ("pv_curtailment_mwh", "wind_curtailment_mwh"),
            "annual_renewable_surplus_mwh": ("renewable_surplus_mwh",),
            "annual_electrolyzer_electricity_mwh": ("electrolyzer_electricity_mwh",),
            "annual_total_process_electricity_mwh": ("rf_nbo_electricity_mwh",),
        }
        for field, columns in annual_sums.items():
            if all(col in h for col in columns):
                values[field] = float(h[list(columns)].sum().sum())*factor
        capacity = row.get("electrolyzer_capacity_mw")
        if pd.notna(capacity) and float(capacity) > 0 and "annual_electrolyzer_electricity_mwh" in values:
            values["electrolyzer_full_load_hours"] = values["annual_electrolyzer_electricity_mwh"] / float(capacity)
        total = values.get("annual_total_process_electricity_mwh", 0)
        if total > 0 and "annual_direct_renewable_use_mwh" in values:
            values["physical_direct_renewable_share"] = values["annual_direct_renewable_use_mwh"]/total
        if "battery_charge_mwh" in h:
            for flow in ("charge","discharge","loss"):
                values["annual_battery_"+flow+"_mwh"]=float(h["battery_"+flow+"_mwh"].sum())*factor
            bus_demand=total+values["annual_battery_charge_mwh"]
            values["annual_local_renewable_bus_supply_mwh"]=values.pop("annual_direct_renewable_use_mwh",float("nan"))
            values["physical_direct_renewable_share"]=float("nan")
            values["physical_bus_renewable_share"]=(values["annual_local_renewable_bus_supply_mwh"]/bus_demand
                                                    if bus_demand>0 else float("nan"))
        if "h2_storage_level_kg" in h:
            values["maximum_storage_inventory_kg"] = float(h.h2_storage_level_kg.max())
        if {"h2_after_compression_kg", "h2_demand_kg"}.issubset(h):
            net_flow = h.h2_after_compression_kg-h.h2_demand_kg
            values["storage_net_inflow_positive_kg_per_year"] = float(net_flow.clip(lower=0).sum())*factor
            values["storage_net_outflow_kg_per_year"] = float((-net_flow.clip(upper=0)).sum())*factor
            values["storage_absolute_net_flow_kg_per_year"] = float(net_flow.abs().sum())*factor
        records.append(values)
    return pd.DataFrame(records)


def describe_case_sources(registry: Registry, study_id: str, site_id: str, profile: str = "D0") -> dict[str, Any]:
    site = registry.get_site(study_id, site_id)
    if profile not in site.profiles:
        raise ValueError(f"Unbekanntes Nachfrageprofil {profile}")
    ref = site.profiles[profile]
    design = site.metadata.get("design", {})
    meta = ref.metadata
    sources = meta.get("sources", {})
    factors = meta.get("emission_factor_sources", {})
    baseline = site.metadata.get("baseline_metadata", {})
    params = baseline.get("model_parameters", {})
    technical = {key: value for key, value in params.items() if "capex" in key or "opex" in key}
    wacc = {key: value for key, value in params.items() if "wacc" in key}
    country = site.metadata.get("site_record", {}).get("country_code", meta.get("site", {}).get("country_code"))
    weather = sources.get("weather") or {**design.get("weather", {}), "sources": {k:v for k,v in design.get("sources", {}).items() if k.startswith("weather_")}}
    price = sources.get("electricity_price") or {**design.get("electricity_cost", {}), "source_url": design.get("sources", {}).get(f"{country}_price"), "market_year": site.year_roles["market_price_year"]}
    return {"study_id": study_id, "site_id": site_id, "label": site.label,
        "year_roles": extract_year_roles({**site.metadata, "input_metadata": meta}),
        "weather": weather, "site_record": site.metadata.get("site_record", {}),
        "electricity_price": price,
        "emission_factors": factors or {"legacy_shared_factor": sources.get("grid_emission_factor", {})},
        "active_operational_assessment": operational_policy(site),
        "technical_costs": technical, "wacc": wacc or design.get("financing", {}),
        "demand": meta.get("demand_profile") or sources.get("h2_demand") or design.get("hydrogen_demand", {}),
        "input": {"path": str(ref.path), "sha256": file_sha256(ref.path) if ref.path.is_file() else None,
            "metadata_path": str(ref.metadata_path), "metadata_sha256": file_sha256(ref.metadata_path) if ref.metadata_path.is_file() else None},
        "compatibility": site.metadata.get("compatibility", {}),
        "dataflow": {"weather_preparation": ("eu_local_2023.py → prepare_eu_local_2023.py → lokale Quellenverträge (kein Download)" if site.study_id == "eu_2023" else ("acquire_eu_historical_sources.py → prepare_eu_historical_data.py → prepare_eu_static_inputs.py (wiederverwendete Wetter-/Preisvorstufe) → prepare_eu_dynamic_inputs.py; getrennte Faktoren: prepare_electricitymaps_emission_factors.py → kuratierte Release-Registry → h2_dynamic_emissions.py"
            if operational_policy(site) else "acquire_eu_historical_sources.py → prepare_eu_historical_data.py → prepare_eu_static_inputs.py") if site.runner_kind == "eu" else "prepare_single_site_h2_input.py → calculate_renewable_yield.py"),
            "native_runner": "run_single_site_h2.py / run_h2_scenarios.py / run_h2_sensitivity.py",
            "independent_validator": "validate_h2_results.py", "plotters": "plot_h2_results.py / plot_h2_sensitivity.py"}}


def comparison_context(registry: Registry, cases: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    records = []
    for _, row in cases.iterrows():
        site = registry.get_site(str(row.study_id), str(row.site_id))
        case_metadata = site.metadata.get("baseline_metadata", {})
        metadata_path = None
        result_directory = row.get("__result_directory", row.get("result_directory"))
        if pd.notna(result_directory):
            try:
                metadata_path = _output_path(registry.repo_root, Path(str(result_directory)) / "run_metadata.json", must_exist=True)
                case_metadata = read_json(metadata_path)
            except (ValueError, FileNotFoundError):
                metadata_path = None
        params = case_metadata.get("model_parameters", {})
        unit = params.get("study.functional_unit_kg_h2", {}).get("value")
        pressure = params.get("study.delivery_pressure_bar", {}).get("value")
        records.append({"study_id": row.study_id, "site_id": row.site_id, "scenario_id": row.get("scenario_id"),
            "demand_profile": row.get("demand_profile"), "annual_h2_delivered_kg": row.get("annual_h2_delivered_kg"),
            "functional_unit_kg_h2": unit, "delivery_pressure_bar": pressure,
            "solver_name": row.get("solver_name", case_metadata.get("result", {}).get("solver_name")),
            "operational_emissions_method": row.get("operational_emissions_method", case_metadata.get("input", {}).get("emission_factor_sources", {}).get("operational", {}).get("method")),
            "operational_emissions_release_id": row.get("operational_emissions_release_id"),
            "operational_emissions_assessment_scope": row.get("operational_emissions_assessment_scope"),
            "source_collection": row.get("source_label", row.get("__collection")),
            "result_directory": result_directory,
            "case_metadata_path": str(metadata_path) if metadata_path else None,
            "historical_case": site.historical,
            "model_status": "historical_archived" if site.historical else "current_case_study",
            "metadata_schema_version": case_metadata.get("schema_version"),
            "software_versions": case_metadata.get("software", {}),
            **extract_year_roles({**site.metadata, "baseline_metadata": case_metadata})})
    context = pd.DataFrame(records)
    warnings = []
    if len(context) > 1:
        if context.solver_name.dropna().nunique() > 1:
            warnings.append("Verschiedene Solver sind getrennte Ergebnisfälle. Gleiche Zielfunktionswerte können bei mehreren Optima unterschiedliche Kapazitäten und Stundenlösungen besitzen.")
        limit_keys = ("fixed_pem_capacity_mw", "max_pv_area_ha", "max_wind_area_ha",
                      "max_pv_capacity_mw", "max_wind_capacity_mw",
                      "pv_specific_area_ha_per_mw", "wind_specific_area_ha_per_mw")
        if any(key in cases and cases[key].fillna("unspecified").astype(str).nunique() > 1 for key in limit_keys):
            warnings.append("Diese Fälle haben unterschiedliche Anlagen-/Flächenvorgaben oder feste PEM-Leistungen; kein Standortvergleich mit identischen Grenzen.")
        keys = ("study_operation_year", "weather_year", "market_price_year", "cost_price_year", "wacc_source_year", "annual_h2_delivered_kg", "delivery_pressure_bar")
        if any(context[key].astype(str).nunique(dropna=False) > 1 for key in keys):
            warnings.append("Diese Fälle besitzen unterschiedliche Untersuchungsjahre oder wirtschaftliche Bezugsbasen. Der Vergleich ist daher nur eingeschränkt interpretierbar.")
        if context.historical_case.any():
            warnings.append("Namibia ist ein historischer TMY-/Preisproxyfall; kein methodisch identischer EU-2024-Fall und kein isolierter kausaler Ländereffekt. Das Preisjahr des 128-EUR/MWh-Proxys ist ungeklärt.")
    return context, warnings


__all__ = ["ResultBundle", "load_result_directory", "load_registered_results", "load_sensitivity_comparisons", "derived_operational_metrics", "describe_case_sources", "validation_for_result", "comparison_context", "operational_policy", "emission_context"]
