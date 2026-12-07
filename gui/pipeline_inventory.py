"""Read-only inventory of declared configurations and physical H2 run artefacts.

No model, solver, input preparation, snapshot extraction or result-loader is called.
An inventory item is not an assertion of scientific validity. Retired results and
software evidence remain visible in the inventory but are never selectable runs.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path, PureWindowsPath
from typing import Any


def _read(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("JSON object required")
    return value


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _number(value: Any) -> float | None:
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def discover_inventory(root: str | Path, registry: Any = None) -> dict[str, Any]:
    """Enumerate only declared inputs and saved physical metadata, without collapse.

    ``registry`` may be an existing ``Registry`` instance. It supplies runtime
    compatibility flags, while the on-disk registry remains the declaration
    evidence. Unknown identities stay unknown; no site or profile default is used.
    This operation reads small metadata/summary/registered comparison files only.
    """
    root = Path(root).resolve()
    issues: list[dict] = []
    registry_path = root / "gui/case_studies.json"

    def read(path: Path) -> dict:
        try:
            return _read(path) if path.is_file() else {}
        except (OSError, ValueError, TypeError) as exc:
            issues.append({"kind": "unreadable_json", "path": str(path), "detail": str(exc)})
            return {}

    raw = read(registry_path)
    manifest_path = root / "gui/data_snapshot/manifest.json"
    manifest = read(manifest_path)
    retired_path = root / "gui/data_snapshot/retired_results.json"
    retired = read(retired_path)
    retired_files = set(retired.get("files", {}))
    declared_snapshot_files = manifest.get("files", {})
    original_root = str(manifest.get("source_repository_root", "")).replace("\\", "/").rstrip("/")

    def resolve(value: Any, base: Path | None = None) -> Path | None:
        if not value:
            return None
        text = str(value).replace("\\", "/")
        if text.startswith("//?/"):
            text = text[4:]
        path = Path(text)
        if PureWindowsPath(text).is_absolute() and not path.is_absolute():
            # This branch permits read-only inspection on a non-Windows host.
            if original_root and text.casefold().startswith(original_root.casefold() + "/"):
                relative = text[len(original_root) + 1:]
                if relative in declared_snapshot_files:
                    path = root / relative
                else:
                    return None
            else:
                return None
        elif path.is_absolute():
            try:
                path.resolve().relative_to(root)
            except ValueError:
                if original_root and text.casefold().startswith(original_root.casefold() + "/"):
                    relative = text[len(original_root) + 1:]
                    if relative in declared_snapshot_files:
                        path = root / relative
                    else:
                        return None
                else:
                    return None
        else:
            path = (base or root) / path
        try:
            path = path.resolve()
            path.relative_to(root)
            return path
        except (ValueError, OSError):
            return None

    configurations: list[dict] = []
    registration: dict[str, list[dict]] = {}
    known_sites: dict[str, str] = {}
    input_hash_identities: dict[str, list[dict]] = {}
    registered_references: list[dict] = []
    for study in raw.get("studies", []):
        if not isinstance(study, dict):
            continue
        study_id = study.get("study_id")
        design_path = resolve(study.get("design"))
        design = read(design_path) if design_path else {}
        sites = design.get("sites", []) if study.get("sites_from_design") else study.get("sites", [])
        for site in sites:
            site_id = site.get("site_id")
            known_sites[str(site_id)] = str(study_id)
            for profile in site.get("profiles", study.get("profiles", [])):
                values = {"site_id": site_id, "profile": profile}
                input_value = site.get("input") or str(study.get("input_template", "")).format(**values)
                meta_value = site.get("input_metadata") or str(study.get("input_metadata_template", "")).format(**values)
                input_path, meta_path = resolve(input_value), resolve(meta_value)
                meta = read(meta_path) if meta_path else {}
                record = {"study_id": study_id, "site_id": site_id, "profile": profile,
                          "label": site.get("label", site_id), "runner_kind": study.get("runner_kind"),
                          "role": study.get("role"), "declared_can_run": bool(study.get("can_run")),
                          "input_path": str(input_path) if input_path else input_value,
                          "input_exists": bool(input_path and input_path.is_file()),
                          "metadata_path": str(meta_path) if meta_path else meta_value,
                          "metadata_exists": bool(meta_path and meta_path.is_file()),
                          "metadata_sha256": _sha(meta_path) if meta_path and meta_path.is_file() else None,
                          "design_path": str(design_path) if design_path else None,
                          "documentation": study.get("documentation"),
                          "configured_only": True, "executed": False,
                          "input_context": {key: meta.get(key) for key in ("site_id", "country_code", "historical_year", "price_year", "calendar_timezone", "demand_profile", "time_axis", "annualization") if key in meta},
                          "operational_emissions_policy": study.get("operational_emissions", {})}
                if registry is not None:
                    try:
                        current = registry.get_site(str(study_id), str(site_id))
                        record["can_run"] = current.can_run
                        record["compatibility"] = current.metadata.get("compatibility")
                        record["run_limitation"] = current.run_limitation
                    except (KeyError, ValueError, AttributeError):
                        record["can_run"] = None
                configurations.append(record)
                # Exact declared sidecar binding is evidence; no new input hash scan.
                source_hash = meta.get("output", {}).get("input_sha256") or meta.get("input_sha256")
                if source_hash:
                    input_hash_identities.setdefault(source_hash, []).append({"study_id": study_id, "site_id": site_id, "profile": profile})
            for kind in ("results", "sensitivities"):
                for reference in study.get(kind, []):
                    ref_path = resolve(str(reference.get("path", "")).format(site_id=site_id))
                    ref = {**reference, "study_id": study_id, "site_id": site_id,
                           "path": str(ref_path) if ref_path else reference.get("path"),
                           "exists": bool(ref_path and ref_path.is_file()), "registry_kind": kind}
                    registered_references.append(ref)
                    if not ref["exists"]:
                        issues.append({"kind": "missing_registered_reference", "path": ref["path"], "study_id": study_id, "site_id": site_id, "optional": bool(reference.get("optional"))})
                        continue
                    try:
                        rows = _rows(ref_path)
                    except (OSError, csv.Error, UnicodeError) as exc:
                        issues.append({"kind": "unreadable_reference", "path": str(ref_path), "detail": str(exc)})
                        continue
                    collection_meta = read(ref_path.parent / "sensitivity_metadata.json")
                    source_identity = input_hash_identities.get(collection_meta.get("source_input", {}).get("sha256"), [])
                    source_profiles = {i["profile"] for i in source_identity if i.get("site_id") == site_id and i.get("profile")}
                    bound_source_profile = next(iter(source_profiles)) if len(source_profiles) == 1 else None
                    for row in rows:
                        # Shared tables can have one registry reference per site.
                        if row.get("site_id") and row["site_id"] != site_id:
                            continue
                        directory = resolve(row.get("result_directory"), ref_path.parent)
                        if directory:
                            registration.setdefault(str(directory), []).append({"study_id": study_id, "site_id": site_id,
                                "profile": row.get("demand_profile") or row.get("profile") or reference.get("profile") or bound_source_profile,
                                "profile_binding": "explicit_reference_or_row" if row.get("demand_profile") or row.get("profile") or reference.get("profile") else "collection_source_input_hash" if bound_source_profile else "unknown",
                                "case_id": row.get("case_id"), "sensitivity_parameter": row.get("sensitivity_parameter") or row.get("parameter"),
                                "sensitivity_value": row.get("sensitivity_value") or row.get("value"),
                                "source_csv": str(ref_path), "label": reference.get("label")})

    # Available configuration packages are catalogued independently of active binding.
    packages = []
    for path in sorted((root / "input_data").glob("*.json")):
        data = read(path)
        if isinstance(data.get("sites"), list):
            packages.append({"path": str(path), "sha256": _sha(path), "schema_version": data.get("schema_version"),
                "sites": [s.get("site_id") for s in data["sites"] if isinstance(s, dict)],
                "profiles": list(data.get("hydrogen_demand", {}).get("profiles", {})),
                "time": data.get("time", {}), "financing": data.get("financing", {}),
                "battery": data.get("battery"), "site_batteries": {s.get("site_id"): s.get("battery") for s in data["sites"] if isinstance(s, dict) and s.get("battery")},
                "status": data.get("status"), "active_registry_design": any(c["design_path"] == str(path) for c in configurations)})

    jobs, job_context = [], []
    for plan_path in sorted((root / "outputs_h2/gui_runs").glob("*/plan.json")):
        plan, status = read(plan_path), read(plan_path.parent / "status.json")
        plan_hash = _sha(plan_path)
        hash_path = plan_path.parent / "plan.sha256"
        try:
            expected_hash = hash_path.read_text(encoding="ascii").strip() if hash_path.is_file() else None
        except OSError:
            expected_hash = None
        job = {"job_id": plan.get("job_id", plan_path.parent.name), "directory": str(plan_path.parent),
            "plan_path": str(plan_path), "plan_sha256": plan_hash,
            "plan_integrity": "matches" if expected_hash == plan_hash else "mismatch" if expected_hash else "missing_expected_hash",
            "state": status.get("state", "unknown"), "validation_status": status.get("validation_status", "unknown"),
            "created_at_utc": plan.get("created_at_utc"), "completed_cases": status.get("completed_cases"),
            "total_cases": status.get("total_cases"), "source_receipt_count": len(plan.get("source_receipts", [])),
            "execution_plans": []}
        for execution in plan.get("execution_plans", []):
            context = {key: execution.get(key) for key in ("study_id", "site_id", "profile_id", "solver", "runner_kind", "scenarios", "output_directory", "expected_hours", "optimization_count")}
            context["job_id"], context["plan_integrity"] = job["job_id"], job["plan_integrity"]
            context["job_state"], context["job_validation_status"] = job["state"], job["validation_status"]
            context["code_sha256"] = execution.get("code_sha256", {})
            context["input"] = execution.get("input", {})
            context["source_metadata"] = execution.get("source_metadata", {})
            context["design"] = execution.get("design", {})
            directory = resolve(execution.get("output_directory"))
            if directory:
                job_context.append((directory, context))
            job["execution_plans"].append(context)
        jobs.append(job)

    executions = []
    output_root = root / "outputs_h2"
    for path in sorted(output_root.rglob("run_metadata.json")):
        relative = _relative(path, root)
        # Frozen source/dependency copies do not create additional executions.
        if "/evidence/code/" in "/" + relative or "/data_snapshot/" in "/" + relative:
            continue
        data = read(path)
        if not data:
            continue
        directory = path.parent
        inp, result = data.get("input") or {}, data.get("result") or {}
        declared = inp.get("declared_input_context") or {}
        eu = inp.get("eu_site_configuration") or {}
        ref_rows = registration.get(str(directory), [])
        context = next((context for output, context in job_context if directory.is_relative_to(output)), {})
        identities = []
        for candidate, origin in ((context, "frozen_job_plan"), (inp, "native_input"), (declared, "declared_input_context"), (eu, "native_eu_configuration")):
            if candidate.get("site_id"):
                identities.append({"site_id": candidate["site_id"], "study_id": candidate.get("study_id"),
                    "profile": candidate.get("profile_id") or candidate.get("demand_profile", {}).get("profile"), "basis": origin})
        identities.extend({**r, "basis": "registered_result_reference"} for r in ref_rows)
        identities.extend({**r, "basis": "exact_declared_input_hash"} for r in input_hash_identities.get(inp.get("sha256"), []))
        if not identities:
            for site_id, study_id in known_sites.items():
                if site_id in relative or (site_id == "namibia" and "namibia" in relative.lower()):
                    identities.append({"site_id": site_id, "study_id": study_id, "profile": None, "basis": "documented_site_id_in_path"})
                    break
        site_id = next((i.get("site_id") for i in identities if i.get("site_id")), None)
        study_id = next((i.get("study_id") for i in identities if i.get("study_id")), known_sites.get(str(site_id)))
        profile = next((i.get("profile") for i in identities if i.get("profile")), None)
        if not profile:
            match = re.search(r"(?:/|_)(D\d+)(?:/|_|\.)", relative)
            if match:
                profile = match.group(1)
                identities.append({"profile": profile, "basis": "explicit_profile_id_in_path"})
        identity_conflict = len({i["site_id"] for i in identities if i.get("site_id")}) > 1 or len({i["profile"] for i in identities if i.get("profile")}) > 1
        fixture = any(part.lower() in {"gui_validation", "checks", "tests", "probes", "probe", "fixtures", "tmp"} or part.lower().startswith(("test_", "synthetic_", "probe_")) or part.lower().endswith(("_testlauf", "_probe", "_fixture")) for part in path.relative_to(root).parts)
        fixture = fixture or "synthetic" in str(study_id).lower()
        classification = "retired" if relative in retired_files else "software_fixture" if fixture else "gui_job" if context else "registered" if ref_rows else "historical_unregistered"
        summary_path = directory / "summary.csv"
        try:
            summary = next(iter(_rows(summary_path)), {})
        except (OSError, csv.Error, UnicodeError) as exc:
            issues.append({"kind": "unreadable_summary", "path": str(summary_path), "detail": str(exc)})
            summary = {}
        status = result.get("solver_status") or summary.get("solver_status") or "unknown"
        battery = data.get("battery")
        battery_enabled = bool(battery) if "battery" in data else None
        energy = _number(summary.get("battery_energy_capacity_mwh"))
        power = _number(summary.get("battery_power_capacity_mw"))
        flows=[_number(summary.get('annual_battery_'+kind+'_mwh')) for kind in ('charge','discharge','loss')]
        battery_state = ("not_recorded_in_historical_schema" if battery_enabled is None else "disabled" if not battery_enabled
                         else "enabled_unknown_capacity_or_flows" if energy is None or power is None or any(v is None for v in flows)
                         else "enabled_optimal_zero" if status == "optimal" and energy == 0 and power == 0 and all(v==0 for v in flows)
                         else "enabled_positive_capacity" if energy > 0 or power > 0 else "enabled_nonoptimal_or_inconsistent_zero")
        sensitivity = inp.get("sensitivity_provenance") or {}
        transformation = sensitivity.get("case_transformation") or {}
        case_id = transformation.get("case_id") or next((r.get("case_id") for r in ref_rows if r.get("case_id")), None)
        sensitivity_metadata_path, sensitivity_case = None, {}
        for ancestor in (directory, *directory.parents):
            if not ancestor.is_relative_to(output_root):
                break
            candidate = ancestor / "sensitivity_metadata.json"
            if candidate.is_file():
                sensitivity_metadata_path = candidate
                collection = read(candidate)
                for case in collection.get("cases", []):
                    if isinstance(case, dict) and (case.get("case_id") in directory.relative_to(ancestor).parts or case.get("case_id") == case_id):
                        sensitivity_case = case
                        case_id = case.get("case_id")
                        break
                break
        parameter = transformation.get("parameter") or sensitivity_case.get("parameter") or next((r.get("sensitivity_parameter") for r in ref_rows if r.get("sensitivity_parameter")), None)
        variant = sensitivity_case.get("value")
        if variant is None:
            variant = next((r.get("sensitivity_value") for r in ref_rows if r.get("sensitivity_value") not in (None, "")), None)
        validation_reports = []
        for ancestor in (directory, directory.parent, directory.parent.parent):
            report = ancestor / "validation/validation_report.json"
            if report.is_file():
                saved = read(report)
                validation_reports.append({"path": str(report), "all_checks_passed": saved.get("all_checks_passed"), "saved_only": True,
                    "binding_not_checked_by_inventory": True})
        selectable = classification not in {"retired", "software_fixture"} and bool(site_id and study_id) and not identity_conflict and summary_path.is_file()
        if identity_conflict:
            issues.append({"kind": "identity_conflict", "path": str(path), "identity_evidence": identities})
        if not site_id:
            issues.append({"kind": "unknown_execution_identity", "path": str(path)})
        record = {"execution_id": relative.removesuffix("/run_metadata.json"), "directory": str(directory),
            "metadata_path": str(path), "metadata_sha256": _sha(path), "schema_version": data.get("schema_version"),
            "study_id": study_id, "site_id": site_id, "profile": profile, "scenario": data.get("scenario") or summary.get("scenario"),
            "classification": classification, "selectable": selectable, "identity_evidence": identities, "identity_conflict": identity_conflict,
            "solver": result.get("solver_name") or summary.get("solver_name"), "status": status,
            "optimization_class": result.get("optimization_class"), "optimality_gap_fraction": result.get("optimality_gap_fraction"),
            "battery_enabled": battery_enabled, "battery_state": battery_state, "battery_energy_capacity_mwh": energy,
            "battery_status_basis": "explicit_native_battery_contract" if battery else "explicit_native_null_contract" if "battery" in data else "battery_not_in_archived_metadata_schema",
            "battery_power_capacity_mw": power, "battery_configuration": battery,
            "number_of_hours": inp.get("number_of_hours") or _number(summary.get("number_of_hours")),
            "created_at_utc": data.get("created_at_utc"), "input_path": inp.get("source_path"), "input_sha256": inp.get("sha256"),
            "input_context": declared or {key: inp.get(key) for key in ("site_id", "country_code", "historical_year", "price_year", "calendar_timezone", "demand_profile") if key in inp},
            "emission_factor_mode": inp.get("emission_factor_mode"), "emission_factor_sources": inp.get("emission_factor_sources", {}),
            "calendar_scope": data.get("calendar_scope", {}), "software": data.get("software", {}),
            "job_id": context.get("job_id"), "frozen_plan_integrity": context.get("plan_integrity"),
            "frozen_code_sha256": context.get("code_sha256", {}), "frozen_code_evidence_present": bool(context.get("code_sha256")),
            "case_id": case_id, "sensitivity_parameter": parameter, "sensitivity_value": variant,
            "sensitivity_unit": sensitivity_case.get("unit"), "sensitivity_case": sensitivity_case,
            "sensitivity_provenance": sensitivity, "sensitivity_metadata_path": str(sensitivity_metadata_path) if sensitivity_metadata_path else None,
            "annual_demand_selection": data.get("annual_demand_selection"),
            "registered_references": ref_rows, "validation_reports": validation_reports,
            "summary_path": str(summary_path), "summary_exists": summary_path.is_file(),
            "hourly_path": str(directory / "hourly_operation.csv"), "hourly_exists": (directory / "hourly_operation.csv").is_file(),
            "validated_input_exists": (directory / "validated_input.csv").is_file(),
            "summary": summary,
            "limitations": (["Historical code snapshot not bound by native metadata or GUI plan."] if not context.get("code_sha256") else []) +
                (["Software test evidence; not a scientific execution available for selection."] if fixture else []) +
                (["Retired by explicit saved-analysis reset; never restore implicitly."] if classification == "retired" else [])}
        executions.append(record)

    assessments = []
    for path in sorted(output_root.rglob("reassessment_report.json")):
        if "/evidence/code/" in "/" + _relative(path, root):
            continue
        data = read(path)
        assessments.append({"path": str(path), "sha256": _sha(path), "schema_version": data.get("schema_version"),
            "assessment_status": data.get("assessment_status"), "parent_directory": data.get("parent_directory"),
            "solver_run": data.get("solver_run"), "new_emission_result_created": data.get("new_emission_result_created"),
            "parent_results_modified": data.get("parent_results_modified"), "scope": data.get("scope"),
            "blocker": data.get("blocker"), "bound_files": data.get("bound_files", {}),
            "classification": "preflight_only" if data.get("new_emission_result_created") is False else "saved_assessment"})
    for study in raw.get("studies", []):
        if study.get("operational_emissions"):
            assessments.append({"path": str(registry_path), "study_id": study.get("study_id"), "classification": "active_display_revaluation_policy",
                "policy": study["operational_emissions"], "solver_run": False,
                "note": "Policy is a configured postprocessing path, not proof that each native run was newly optimized or previously assessed."})

    snapshot = {"manifest_path": str(manifest_path), "manifest_exists": manifest_path.is_file(),
        "scope": manifest.get("scope"), "declared_file_count": len(declared_snapshot_files),
        "declared_result_directory_count": manifest.get("result_directories") if isinstance(manifest.get("result_directories"), int) else len(manifest.get("result_directories", [])),
        "collection_counts": manifest.get("collection_counts", {}),
        "parts": manifest.get("parts", {}), "retired_manifest_path": str(retired_path),
        "retired_file_count": len(retired_files), "retired_scope": retired.get("scope"),
        "retired_metadata_count": sum(name.endswith("/run_metadata.json") for name in retired_files),
        "declared_missing_metadata_count": sum(name.endswith("/run_metadata.json") and not (root / name).is_file() for name in declared_snapshot_files),
        "note": "Manifest pointers only; archives were not extracted and missing result exports are not invented or selectable."}
    return {"schema_version": "h2-pipeline-inventory-1", "root": str(root), "read_only": True, "solver_calls": 0,
        "registry_path": str(registry_path), "registry_sha256": _sha(registry_path) if registry_path.is_file() else None,
        "configurations": configurations, "configuration_packages": packages, "executions": executions,
        "jobs": jobs, "assessments": assessments, "registered_references": registered_references, "snapshot": snapshot,
        "issues": issues, "counts": {"configurations": len(configurations), "executions": len(executions),
            "selectable_executions": sum(e["selectable"] for e in executions), "jobs": len(jobs), "assessments": len(assessments),
            "by_classification": dict(Counter(e["classification"] for e in executions)),
            "by_solver": dict(Counter(str(e["solver"]) for e in executions)),
            "by_battery_state": dict(Counter(e["battery_state"] for e in executions)),
            "by_profile": dict(Counter(str(e["profile"]) for e in executions)), "issues": len(issues)}}


__all__ = ["discover_inventory"]
