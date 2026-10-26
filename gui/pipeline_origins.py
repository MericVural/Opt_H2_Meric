"""Evidence-based origin labels for displayed H2 files and functions.

Classification reads bounded local evidence and optional original ammonia
sources. It never imports either model, runs code from them, changes a file,
queries Git, or contacts a network service. Origin is separate from run use.
"""
from __future__ import annotations

import ast
import copy
import csv
from functools import lru_cache
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import sys
from urllib.parse import urlparse


KINDS = {
    "original_copy": "Original übernommen",
    "adapted_from_ammonia": "Angepasst übernommen",
    "h2_project": "Im H₂-Projekt erzeugt oder entwickelt",
    "external_data_or_library": "Externe Daten / Bibliothek",
    "unproven": "Herkunftszuordnung offen",
}

_DISTRIBUTION_NAMES = ("pvlib", "windpowerlib", "numpy", "pandas", "scipy", "matplotlib", "streamlit", "altair", "pyarrow", "gurobipy")
# At most one metadata snapshot for each of the ten explicitly supported
# distributions. No selected-file origin decisions are cached here.
_DISTRIBUTION_METADATA = {}


def _stat_signature(path):
    try:
        stat = path.stat()
        return stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino
    except OSError:
        return None


def _distribution_search_signature():
    # Directory changes also invalidate negative lookups and catch a newly
    # installed version in an earlier search location.
    return tuple((str(path), _stat_signature(Path(path or "."))) for path in sys.path)


def _installed_distribution_metadata(name, search_signature):
    if name not in _DISTRIBUTION_NAMES:
        return None
    cached = _DISTRIBUTION_METADATA.get(name)
    if cached is not None:
        previous_search, watched, snapshot = cached
        if previous_search == search_signature and all(_stat_signature(path) == signature for path, signature in watched):
            return snapshot
    try:
        distribution = importlib.metadata.distribution(name)
        package_root = Path(distribution.locate_file("")).resolve()
        files = distribution.files or ()
        owned = frozenset(str(file).replace("\\", "/") for file in files)
        snapshot = distribution.version, package_root, owned
        watched_paths = {package_root}
        for file in files:
            normalized = str(file).replace("\\", "/")
            if ".dist-info/" in normalized or ".egg-info/" in normalized:
                if Path(normalized).name in {"RECORD", "METADATA", "PKG-INFO", "SOURCES.txt", "installed-files.txt"}:
                    metadata_file = Path(distribution.locate_file(file)).resolve()
                    watched_paths.update((metadata_file, metadata_file.parent))
        # Without a concrete inventory/metadata file, retain the old uncached
        # lookup behavior rather than risk stale package membership.
        if len(watched_paths) > 1:
            watched = tuple((path, _stat_signature(path)) for path in sorted(watched_paths))
            _DISTRIBUTION_METADATA[name] = search_signature, watched, snapshot
        else:
            _DISTRIBUTION_METADATA.pop(name, None)
        return snapshot
    except importlib.metadata.PackageNotFoundError:
        _DISTRIBUTION_METADATA[name] = search_signature, (), None
        return None


@lru_cache(maxsize=192)
def _cached_bytes(name, size, mtime_ns):
    return Path(name).read_bytes()


def _bytes(path):
    stat = path.stat()
    # Source code, documentation and contracts are small; do not cache raw
    # hourly data or accidentally read an arbitrary large document as JSON.
    if stat.st_size > 4 * 1024 * 1024:
        raise ValueError("Evidence document exceeds bounded read size.")
    return _cached_bytes(str(path), stat.st_size, stat.st_mtime_ns)


@lru_cache(maxsize=192)
def _cached_digest(name, size, mtime_ns):
    digest = hashlib.sha256()
    with Path(name).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _digest(path):
    stat = path.stat()
    return _cached_digest(str(path), stat.st_size, stat.st_mtime_ns)


def _inside(root, value):
    if not isinstance(value, (str, Path)) or not str(value).strip():
        return None
    try:
        path = Path(value)
        path = (path if path.is_absolute() else root / path).resolve()
        return path if path.is_relative_to(root) else None
    except (OSError, ValueError, TypeError):
        return None


def _json(path):
    try:
        value = json.loads(_bytes(path).decode("utf-8-sig"))
        return value if isinstance(value, dict) else {}
    except (OSError, UnicodeError, ValueError, TypeError):
        return {}


@lru_cache(maxsize=64)
def _cached_definitions(name, size, mtime_ns):
    tree = ast.parse(_cached_bytes(name, size, mtime_ns).decode("utf-8-sig"))
    definitions = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            definitions.setdefault(node.name, node)
    return definitions


def _definition(path, name):
    try:
        stat = path.stat()
        if stat.st_size > 4 * 1024 * 1024:
            return None
        return _cached_definitions(str(path), stat.st_size, stat.st_mtime_ns).get(name)
    except (OSError, ValueError, SyntaxError, UnicodeError):
        return None


def _function_structure(node):
    node = copy.deepcopy(node)
    # Comments are absent in AST. Ignore documentation text only; variable
    # names, signatures, constants and every executable statement must match.
    if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
        node.body.pop(0)
    return ast.dump(node, include_attributes=False)


def _records(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _records(child)
    elif isinstance(value, list):
        for child in value:
            yield from _records(child)


def _paired_csv(path):
    for ending in (".metadata.json", "_metadata.json"):
        if path.name.endswith(ending):
            return path.with_name(path.name[:-len(ending)] + ".csv")
    return None


def _transformation_metadata(data):
    return bool(data.get("case_transformation") or data.get("dynamic_emission_provenance")
                or data.get("sources") or (data.get("emission_factor_sources") and data.get("demand_profile")))


def _input_hash(data):
    output = data.get("output")
    return data.get("input_sha256") or (output.get("input_sha256") if isinstance(output, dict) else None)


@lru_cache(maxsize=32)
def _cached_csv_records(name, size, mtime_ns):
    rows = []
    for row in csv.DictReader(io.StringIO(_cached_bytes(name, size, mtime_ns).decode("utf-8-sig"))):
        if len(rows) >= 4096:
            raise ValueError("Comparison evidence exceeds bounded row count.")
        rows.append(row)
    return tuple(rows)


def _csv_records(path):
    try:
        stat = path.stat()
        if stat.st_size > 4 * 1024 * 1024:
            return ()
        return _cached_csv_records(str(path), stat.st_size, stat.st_mtime_ns)
    except (OSError, UnicodeError, ValueError, csv.Error):
        return ()


def _native_comparison_row(root, directory, row):
    """Bind a recorded comparison row to its native metadata, never code."""
    value = row.get("result_directory")
    if not isinstance(value, str) or not value:
        return None
    result_directory = _inside(root, directory / value)
    if not result_directory:
        return None
    metadata_path = result_directory / "run_metadata.json"
    metadata = _json(metadata_path)
    native_input = metadata.get("input") or {}
    outputs = metadata.get("output_files") or {}
    result = metadata.get("result") or {}
    if not all(isinstance(value, dict) for value in (native_input, outputs, result)):
        return None
    summary = outputs.get("summary")
    if (metadata.get("scenario") != row.get("scenario") or not isinstance(metadata.get("model_parameters"), dict)
            or result.get("solver_status") is None or not isinstance(summary, str)
            or not _inside(root, result_directory / summary)
            or not (result_directory / summary).is_file()
            or not isinstance(outputs.get("metadata"), str)
            or _inside(root, result_directory / outputs["metadata"]) != metadata_path
            or not native_input.get("sha256") or native_input["sha256"] != row.get("input_sha256")
            or _inside(root, native_input.get("source_path")) != _inside(root, row.get("input_file"))
            or _inside(root, native_input.get("source_path")) is None):
        return None
    return metadata_path


def classify_origin(root: str | Path, item: dict) -> dict:
    """Return id/label/kind/evidence/limits, with optional file/function scope.

    Recognized filenames alone never prove origin: there must also be a real
    repository file, verified snapshot binding, explicit documentation or an
    actual comparison. Whole-file identity and function-level identity are
    deliberately different results. Unknown files stay unproven.
    """
    root = Path(root).resolve()
    original_root = root.parent / "Opt_H2_Meric-main-git"
    declared = item.get("path") or item.get("file")
    function = item.get("function") or item.get("code_symbol")
    material_detail = item.get("detail") or {}
    is_text_extract = isinstance(material_detail, dict) and material_detail.get("material_kind") == "archived_text_extract"
    function = function.strip() if isinstance(function, str) else None
    # Combined UI descriptions are not an exact Python function locator.
    function = function if function and function.isidentifier() else None
    evidence = []
    limits = ["Herkunft ist kein Nachweis der Verwendung im ausgewählten Lauf und keine wissenschaftliche Quellenfreigabe."]
    result = {"id": "unproven", "label": KINDS["unproven"], "kind": "unproven",
              "scope": "function" if function else "file", "evidence": evidence, "limits": limits,
              "reason_code": "no_specific_origin_evidence", "reason": "Datei vorhanden. Ein konkreter Herkunfts- oder Erzeugungsbeleg ist dieser Dateifassung noch nicht zugeordnet."}

    def answer(identifier, kind, label=None):
        result.update(id=identifier, kind=kind, label=label or KINDS[kind], reason_code=None, reason=None)
        return result

    def unresolved(code, reason):
        result.update(reason_code=code, reason=reason)
        return result

    def record(path, relation, status="documented", *, locator=None, detail=None, digest=False):
        entry = {"path": str(path) if path else None, "relation": relation, "status": status,
                 "locator": locator, "detail": detail}
        if digest and path and Path(path).is_file():
            entry["sha256"] = _digest(Path(path))
        evidence.append(entry)
        return entry

    def documentation(relative, fragments, locator):
        path = root / relative
        try:
            text = _bytes(path).decode("utf-8-sig")
        except (OSError, ValueError, UnicodeError):
            return False
        if not all(fragment in text for fragment in fragments):
            return False
        lines = text.splitlines()
        first = next((i + 1 for i, line in enumerate(lines) if fragments[0] in line), None)
        record(path, "project_documentation", locator=locator, detail={"first_matching_line": first, "matched_fragments": fragments}, digest=True)
        return True

    if not declared:
        limits.append("Kein konkreter Dateipfad vorhanden; die Herkunft eines Speicherobjekts wird nicht aus seinem Namen abgeleitet.")
        return unresolved("no_file_path", "Hier wird ein Speicherobjekt oder eine Quellenangabe ohne konkreten Dateipfad gezeigt; eine Dateihistorie lässt sich deshalb nicht zuordnen.")
    local = _inside(root, declared)

    # External package membership is checked against installed distribution
    # records. The mere occurrence of 'site-packages' in a path is insufficient.
    if local is None:
        try:
            path = Path(declared).resolve()
        except (OSError, ValueError, TypeError):
            return unresolved("invalid_path", "Der angegebene Dateipfad lässt sich nicht eindeutig auflösen.")
        if not path.is_file():
            limits.append("Der externe Dateipfad ist nicht verfügbar.")
            return unresolved("external_file_missing", "Die Datei liegt außerhalb des Projektordners und ist dort nicht verfügbar.")
        search_signature = _distribution_search_signature()
        for name in _DISTRIBUTION_NAMES:
            try:
                snapshot = _installed_distribution_metadata(name, search_signature)
                if snapshot is None:
                    continue
                version, package_root, files = snapshot
                relative = path.relative_to(package_root)
                owned = relative.as_posix() if relative.as_posix() in files else None
            except (ValueError, OSError, importlib.metadata.PackageNotFoundError):
                continue
            if owned is not None:
                record(path, "installed_distribution_file", "package_record", detail={"distribution": name, "version": version, "record_path": str(owned)})
                return answer("external_package_file", "external_data_or_library")
        limits.append("Pfad liegt außerhalb des H₂-Repositorys und ist keiner geprüften lokalen Paketdateiliste zugeordnet; kein freier Zugriff auf andere Ordner.")
        return unresolved("external_membership_unproven", "Datei vorhanden, aber außerhalb des Projektordners. Sie ist keiner der geprüften installierten Bibliotheken zugeordnet.")
    if not local.is_file():
        record(local, "selected_file", "missing")
        limits.append("Die konkrete Dateifassung fehlt; ein Dateiname ersetzt keinen Herkunftsnachweis.")
        return unresolved("file_missing", "Die angegebene Datei fehlt. Ihre konkrete Fassung und Herkunft können hier nicht geprüft werden.")
    if function and local.suffix == ".py" and _definition(local, function) is None:
        record(local, "selected_function", "missing", locator=function)
        limits.append("Die konkret benannte Funktion ist in dieser Datei nicht vorhanden; die Dateihistorie ersetzt keinen Funktionsbeleg.")
        return unresolved("function_missing", "Datei vorhanden. Die konkret angegebene Funktion ist in dieser Fassung nicht enthalten.")
    relative = local.relative_to(root).as_posix()
    logical = relative
    record(local, "selected_file", "present")

    # Frozen copies acquire their logical project identity only from the exact
    # persisted plan + copy receipt, not from the basename of a snapshot.
    jobs_root = root / "outputs_h2/gui_runs"
    job = None
    plan, plan_ok = {}, False
    if local.is_relative_to(jobs_root):
        job = next((p for p in local.parents if p.parent == jobs_root), None)
        if job:
            plan_path = job / "plan.json"
            expected_path = job / "plan.sha256"
            try:
                expected = _bytes(expected_path).decode("ascii").strip()
                plan_ok = _digest(plan_path) == expected
            except (OSError, ValueError, UnicodeError):
                plan_ok = False
            plan = _json(plan_path) if plan_ok else {}
            receipts = [r for r in plan.get("source_receipts", []) if isinstance(r, dict) and _inside(root, r.get("copy")) == local]
            matches = [r for r in receipts if r.get("sha256") == _digest(local) and _inside(root, r.get("original"))]
            if len(matches) == 1:
                logical = _inside(root, matches[0]["original"]).relative_to(root).as_posix()
                record(plan_path, "frozen_copy_identity", "plan_and_copy_hash_match", detail={"original": matches[0]["original"], "copy_sha256": matches[0]["sha256"]}, digest=True)
            elif local.suffix == ".py":
                limits.append("Snapshotdatei ist nicht eindeutig durch einen gültigen Plan und Kopierhash an eine ursprüngliche Projektdatei gebunden.")
                return unresolved("snapshot_identity_unproven", "Snapshot vorhanden. Plan-Prüfsumme und Kopierbeleg ordnen diese Fassung keiner ursprünglichen Projektdatei eindeutig zu.")

    origin_file = _inside(root, logical) or local
    if job and plan_ok and local in {job / "plan.json", job / "plan.sha256"}:
        record(job / "plan.json", "job_plan_creation", "plan_hash_matches", digest=True)
        limits.append("Projektinterner Auftragsbeleg. Ein gültiger Planhash belegt weder einen erfolgreichen Solverlauf noch die wissenschaftliche Eignung seiner Eingaben.")
        return answer("h2_frozen_job_plan", "h2_project", "Im H₂-Projekt erzeugter Auftragsbeleg")
    if job and plan_ok:
        execution_plans = plan.get("execution_plans") or []
        if isinstance(execution_plans, list):
            for execution in execution_plans:
                case_table = execution.get("cases") if isinstance(execution, dict) else None
                if (isinstance(case_table, dict) and _inside(root, case_table.get("path")) == local
                        and case_table.get("sha256") == _digest(local)):
                    record(job / "plan.json", "frozen_case_table_creation", "plan_and_case_table_hash_match", locator="execution_plans.cases", detail={"case_table_sha256": case_table["sha256"]}, digest=True)
                    limits.append("Die eingefrorene Falltabelle ist als projektintern erzeugter Auftragsbestandteil hashgebunden. Das belegt weder ihre Ausführung noch eine bestimmte Solverlösung.")
                    return answer("h2_frozen_case_table", "h2_project", "Im H₂-Auftrag erzeugte und eingefrorene Falltabelle")

    # A same-relative-path file in the original is a candidate only. Actual
    # byte equality, never the filename, establishes original-file identity.
    original = _inside(original_root, logical)
    if original and original.is_file() and _digest(local) == _digest(original):
        record(local, "whole_file_comparison", "sha256_identical", digest=True)
        record(original, "ammonia_original_whole_file", "sha256_identical", digest=True)
        limits.append("Bytegleichheit belegt eine originalidentische Dateifassung, keinen historischen Kopiervorgang, keinen Funktionsaufruf und keine vollständige Modellübernahme.")
        return answer("ammonia_identical_file", "original_copy", "Originalidentische Datei aus dem Ammoniakbestand")

    methodology = "docs/MODELL_UND_METHODIK.md"
    extension = "docs/ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md"
    if logical == "calculate_renewable_yield.py":
        supported = documentation(methodology, ["calculate_renewable_yield.py", "übernommen und angepasst"], "§1 Forschungsansatz und Herkunft")
        source = original_root / "calculate_renewable_yield.py"
        if supported and source.is_file():
            if function:
                actual_node, original_node = _definition(local, function), _definition(source, function)
                if actual_node is None or original_node is None:
                    limits.append("Die konkrete Funktion ist in einer der beiden Dateien nicht nachgewiesen; die dokumentierte Dateihistorie ersetzt keinen Funktionsbeleg.")
                    return unresolved("original_function_missing", "Die Funktion ist nicht in beiden Vergleichsdateien vorhanden; eine genaue Übernahme lässt sich daher nicht zuordnen.")
                identical = _function_structure(actual_node) == _function_structure(original_node)
                record(source, "ammonia_function_comparison", "same_ast_without_docstring" if identical else "different_ast", locator=function, detail={"original_line": original_node.lineno, "selected_line": actual_node.lineno}, digest=True)
                if identical:
                    limits.append("Identisch ist nur die verglichene Funktion ohne Kommentare/Docstring, nicht automatisch die gesamte Datei oder ihre Bibliotheksabhängigkeiten.")
                    return answer("ammonia_identical_function", "original_copy", "Originalrechnung übernommen · Funktion")
            else:
                record(source, "ammonia_profile_source", "file_differs", digest=True)
            limits.append("Die Profilberechnung wurde angepasst; dieses Etikett behauptet keine unveränderte Übernahme jeder Parameterwahl oder Hilfsfunktion.")
            return answer("ammonia_adapted_profiles", "adapted_from_ammonia", "Profilberechnung aus dem Ammoniakmodell angepasst")
        limits.append("Dokumentierter Übernahmebeleg oder konkrete Originaldatei fehlt.")
        return unresolved("profile_adoption_evidence_missing", "Die Profilberechnung ist vorhanden. Für diese Zuordnung fehlt die dokumentierte Übernahme oder die konkrete Originaldatei.")

    if logical == "h2_battery.py":
        supported = documentation(extension, ["h2_battery.py", "Originalarithmetik von `calc_crf` und `rep_annual_int`", "Selbstbezug"], "B1/B5 · Batterieübernahme, Originalgleichungen und Kostenfunktionen")
        source = original_root / "opt_ammonia_functions.py"
        if supported and source.is_file():
            if function == "add_hourly_columns":
                limits.append("Der Stundenexport und seine zusätzlichen H₂-Konten sind ergänzte H₂-Implementierung. Die Herkunft der physikalischen Batteriegleichungen wird damit nicht auf diese Exportfunktion übertragen.")
                return answer("h2_battery_hourly_export", "h2_project")
            if function in {"calc_crf", "rep_annual_int"}:
                actual_node, original_node = _definition(local, function), _definition(source, function)
                if actual_node and original_node:
                    identical = _function_structure(actual_node) == _function_structure(original_node)
                    record(source, "ammonia_cost_function_comparison", "same_ast_without_docstring" if identical else "different_ast", locator=function, detail={"original_line": original_node.lineno, "selected_line": actual_node.lineno}, digest=True)
                    if identical:
                        limits.append("Nur Signatur und ausführbare AST-Struktur dieser Funktion stimmen überein; Kommentare und Docstrings sind ausgenommen. Das Modul enthält zusätzliche H₂-Bausteine.")
                        return answer("ammonia_identical_battery_cost_function", "original_copy", "Original-Kostenrechnung übernommen · Funktion")
                limits.append("Der dokumentierte Originalkostenpfad stimmt in dieser Dateifassung nicht vollständig mit der verglichenen AST-Struktur überein.")
                return answer("ammonia_adapted_battery_cost", "adapted_from_ammonia")
            if function and function not in {"add_battery_block", "cost_coefficients", "annual_costs", "add_hourly_columns"}:
                limits.append("Für diese konkrete Funktion ist keine gesonderte Originalübernahme dokumentiert.")
                return unresolved("battery_function_origin_undocumented", "Die Batterie-Funktion ist vorhanden. Für genau diese Funktion ist noch keine gesonderte Übernahme oder Eigenentwicklung dokumentiert.")
            record(source, "ammonia_battery_equation_source", "documented_equation_adoption", locator="Abschnitt 3.3 Battery model; calc_crf; rep_annual_int", digest=True)
            limits.append("Die physikalischen Batteriegleichungen und Kostenarithmetik stammen aus dem Original; die backendneutrale H₂-Anbindung und EE-Zuordnung sind ergänzte Implementierung. Keine gesamte Originaldatei übernommen.")
            return answer("ammonia_adapted_battery_block", "adapted_from_ammonia", "Original-Batteriegleichungen · H₂-Anbindung angepasst")
        limits.append("Original-Batteriequellcode oder dokumentierter Übernahmevertrag fehlt.")
        return unresolved("battery_adoption_evidence_missing", "Die Batterie-Datei ist vorhanden. Der dokumentierte Übernahmevertrag oder die Originaldatei fehlt für diesen Vergleich.")

    new_h2 = {"config_h2.py", "opt_hydrogen_functions.py", "red_iii_data.py", "run_single_site_h2.py", "run_h2_scenarios.py", "run_h2_sensitivity.py", "validate_h2_results.py"}
    if logical in new_h2 and documentation(methodology,
            ["H2-Konfiguration, Optimierungskern, RED-Prüfer, Runner und unabhängiger Validator", "wurden für die neue Systemgrenze aufgebaut"],
            "§1 · H₂-Neuaufbau; Ammoniakmodell als Vorbild"):
        if function and _definition(local, function) is None:
            limits.append("Die benannte Funktion ist in der gewählten Datei nicht vorhanden.")
            return unresolved("function_missing", "Die angegebene Funktion ist in dieser Dateifassung nicht enthalten.")
        limits.append("Lineare Bilanzen, Annuitäten und Gurobi-Struktur des Ammoniakmodells waren Vorbilder; dies ist kein Beleg unverändert kopierter H₂-Gleichungen oder Parameter.")
        return answer("documented_h2_model_development", "h2_project")
    if logical in {"h2_battery_validation.py", "h2_battery_carbon.py"}:
        if logical == "h2_battery_validation.py":
            supported = documentation(extension, ["h2_battery_validation.py", "unabhängig nach"], "B5 · unabhängige H₂-Ergebnisprüfung")
        else:
            supported = documentation("docs/DYNAMISCHE_EMISSIONEN.md", ["h2_battery_carbon.py", "eine eigene Modellumsetzung"], "Stündliches Batterie-CO₂-Konto und GUI-Anschluss")
        if supported:
            limits.append("Zusätzliche H₂-Prüfung bzw. Kontofortschreibung; nicht als unverändert übernommene Original-Batteriefunktion klassifiziert.")
            return answer("documented_h2_battery_account_or_validation", "h2_project")

    # These are specific documented project developments, not an inference
    # from a .py suffix or a GUI/output folder. Documentation describes origin;
    # it never substitutes today's implementation for a historical snapshot.
    documented = {
        "h2_input_data.py": (methodology, ["h2_input_data.py", "stellt `validate_hourly_input()` bereit"], "§4 · H₂-Datenschnittstelle"),
        "prepare_single_site_h2_input.py": (methodology, ["prepare_single_site_h2_input.py", "Der bestehende [Aufbereiter]"], "Datenerzeugung für das H₂-Modell"),
        "eu_historical_data.py": (methodology, ["eu_historical_data.py", "expliziten", "UTC-Index"], "Historischer EU-Zeitvertrag"),
        "prepare_eu_historical_data.py": (methodology, ["prepare_eu_historical_data.py", "berechnet aus diesem", "Profile und Preise"], "Historische EU-Aufbereitung"),
        "prepare_eu_static_inputs.py": (methodology, ["prepare_eu_static_inputs.py", "D0/D1/D2-Faktoreingabe"], "Getrennte EU-Faktorfreigabe"),
        "prepare_eu_regulatory_inputs.py": (methodology, ["prepare_eu_regulatory_inputs.py", "Regulatorik-Freigabe"], "Historische regulatorische EU-Freigabe"),
        "eu_site_configuration.py": (methodology, ["eu_site_configuration.py", "lädt die gewählte EU-Standortkonfiguration"], "EU-Konfigurationsadapter"),
        "eu_demand_profiles.py": (methodology, ["eu_demand_profiles.py", "D0/D1/D2-Fenster"], "Vorgegebene Lieferprofile"),
        "acquire_eu_historical_sources.py": ("docs/DYNAMISCHE_EMISSIONEN.md", ["acquire_eu_historical_sources.py", "sind vorhandene Arbeit"], "Dokumentierte EU-Quellenadapter"),
        "prepare_electricitymaps_emission_factors.py": ("docs/DYNAMISCHE_EMISSIONEN.md", ["**Implementiert:** [prepare_electricitymaps_emission_factors.py]", "liest die vier Original-CSV-Verträge"], "Implementierte Direct-Faktoraufbereitung"),
        "prepare_eu_dynamic_inputs.py": ("docs/DYNAMISCHE_EMISSIONEN.md", ["prepare_eu_dynamic_inputs.py", "ersetzt ausschließlich `grid_emission_factor`"], "Implementierte dynamische Inputfreigabe"),
    }
    gui_documented = {
        "gui/app.py": ["`gui/app.py`: produktiver Einstieg"],
        "gui/research_workspace.py": ["`gui/research_workspace.py`: Fragen"],
        "gui/research_logic.py": ["`gui/research_logic.py`: Analyseziele"],
        "gui/analysis_contracts.py": ["`gui/analysis_contracts.py`: U1-Vertrag"],
        "gui/plotting.py": ["`gui/plotting.py` und `gui/result_loader.py`: native Auswertungen"],
        "gui/result_loader.py": ["`gui/plotting.py` und `gui/result_loader.py`: native Auswertungen"],
        "gui/model_adapter.py": ["`gui/sensitivity_design.py`, `model_adapter.py`, `jobs.py`: bestehende native"],
        "gui/jobs.py": ["`gui/sensitivity_design.py`, `model_adapter.py`, `jobs.py`: bestehende native"],
        "gui/sensitivity_design.py": ["`gui/sensitivity_design.py`, `model_adapter.py`, `jobs.py`: bestehende native"],
    }
    if logical in gui_documented:
        documented[logical] = ("docs/gui/GUI_README.md", gui_documented[logical], "Dokumentierte Module der H₂-Forschungswerkstatt")
    if logical == "gui/battery_plotting.py":
        documented[logical] = ("docs/DYNAMISCHE_EMISSIONEN.md", ["**Implementierung:**", "GUI-Konto in `gui/battery_plotting.py`"], "H₂-Batterie-Konto in der GUI")
    for name in ("pipeline_inventory.py", "pipeline_provenance.py", "pipeline_model.py", "pipeline_view.py", "pipeline_file_flow.py", "pipeline_execution_flow.py", "pipeline_diagram_flow.py", "pipeline_file_view.py", "pipeline_display_data.py", "pipeline_readable_files.py", "pipeline_origins.py", "pipeline_file_inspector.py"):
        if logical == "gui/" + name:
            documented[logical] = ("docs/gui/GUI_README.md", [name, "Neue lesende Module"], "Dokumentierte lesende H₂-Pipeline-Module")
    if logical in documented and documentation(*documented[logical]):
        limits.append("Die Dokumentation ordnet dieses Modul der H₂-Projektentwicklung zu. Sie belegt keine Ausführung der heutigen Dateifassung in einem älteren Lauf und keine eigenständige Originalität jeder verwendeten Standardmethode.")
        return answer("documented_h2_support_development", "h2_project", "Dokumentierte H₂-Projektentwicklung")

    # A verified copy can consult an original sidecar only when that sidecar
    # binds the bytes of the selected copy. Never replace them by today's CSV.
    locations = list(dict.fromkeys((local, origin_file)))
    for location in locations:
        receipt = location.with_name(location.name + ".receipt.json")
        download = _json(receipt) if receipt.is_file() else {}
        url = download.get("source_url") or download.get("url")
        download_hash = download.get("sha256") or download.get("actual_sha256")
        recovered = download.get("classification") == "historical_bytes_recovered"
        recovery_matches = not recovered or download_hash == download.get("original_expected_sha256")
        if recovered and not recovery_matches:
            result.update(reason_code="recovery_hash_mismatch", reason="Ein Wiederbeschaffungsbeleg ist vorhanden, aber der neue Hash stimmt nicht mit dem belegten historischen Originalhash überein.")
        if not is_text_extract and download_hash and recovery_matches and isinstance(url, str) and urlparse(url).scheme in {"http", "https"}:
            if _digest(local) == download_hash:
                record(receipt, "raw_download_hash_binding", "download_hash_matches", detail={"source_url": url, "retrieved_utc": download.get("retrieved_utc"), "http_status": download.get("http_status")}, digest=True)
                limits.append("Der lokale Abrufbeleg ordnet genau diese Bytes einer externen URL zu; wissenschaftliche Freigabe, Vollständigkeit und heutige Erreichbarkeit der Quelle werden damit nicht behauptet.")
                if recovered:
                    limits.append("Die historischen Bytes wurden später erneut beschafft; daraus wird kein ursprünglich protokollierter Rohdateipfad und keine damalige Laufverwendung abgeleitet.")
                return answer("receipt_bound_external_source", "external_data_or_library", "Externe Quelldatei · historische Bytes wiedergefunden" if recovered else "Externe Quelldatei · Abrufbeleg vorhanden")
            result.update(reason_code="download_hash_mismatch", reason="Ein Abrufbeleg ist vorhanden, seine Dateiprüfsumme passt aber nicht zu dieser Fassung.")

    # The release registry binds both original provider files and project-made
    # normalized files. Their roles in that contract stay distinct.
    registry_path = root / "input_data/h2_dynamic_factor_releases.json"
    registry = _json(registry_path)
    registered = registry.get("releases") or {}
    if isinstance(registered, dict):
        for entry in list(registered.values())[:32]:
            if not isinstance(entry, dict):
                continue
            release_path = _inside(root, entry.get("receipt"))
            if not release_path or not release_path.is_file() or _digest(release_path) != entry.get("sha256"):
                continue
            release = _json(release_path)
            matches = []
            if origin_file == release_path and _digest(local) == entry["sha256"]:
                matches.append(("release", entry))
            sources = release.get("source_files") or []
            if isinstance(sources, list):
                matches.extend(("external_source", source) for source in sources if isinstance(source, dict))
            matches.extend((key, release[key]) for key in ("csv", "preparation_report") if isinstance(release.get(key), dict))
            for role, linked in matches:
                if role == "external_source" and is_text_extract:
                    continue
                target = release_path if role == "release" else _inside(root, linked.get("file") or linked.get("path"))
                if target != origin_file or _digest(local) != linked.get("sha256"):
                    continue
                record(registry_path, "registered_source_release", "release_hash_matches", detail={"release_id": release.get("release_id")}, digest=True)
                record(release_path, "registered_file_origin", "file_hash_matches", locator=role, detail={"provider": release.get("provider"), "source_refs": release.get("source_refs"), "file_sha256": linked["sha256"]}, digest=True)
                limits.append("Der registrierte Quellenvertrag bindet diese Dateifassung. Die Zuordnung belegt keine Verwendung in einem bestimmten Optimierungslauf und ersetzt keine vollständige Quellenprüfung.")
                if role == "external_source":
                    return answer("registered_external_source", "external_data_or_library", "Registrierte externe Quelldatei")
                return answer("registered_h2_preparation_artifact", "h2_project", "Projektinterne Faktoraufbereitung / Quellenfreigabe")

    data = _json(local) if local.suffix.lower() == ".json" else {}
    for location in locations:
        paired = _paired_csv(location)
        if data and paired and paired.is_relative_to(root) and paired.is_file() and _transformation_metadata(data):
            expected = _input_hash(data)
            if expected and _digest(paired) == expected:
                record(local, "project_sidecar_output_binding", "paired_csv_hash_matches", detail={"csv": str(paired), "csv_sha256": expected}, digest=True)
                limits.append("Projektinterner Quellen-/Transformationsvertrag, getrennt von der Herkunft seiner externen Daten. Die eigene Erstellung des Vertrags belegt keine historische Verwendung seines heutigen Stands.")
                return answer("h2_input_provenance_document", "h2_project", "Im H₂-Projekt erstellter Quellen-/Aufbereitungsvertrag")

    # Native exports carry their own output-name declaration. This proves a
    # recorded producer relationship, not a historical output checksum.
    native_path = local if local.name == "run_metadata.json" else local.parent / "run_metadata.json"
    native = data if native_path == local else _json(native_path)
    outputs = native.get("output_files") or {}
    native_input = native.get("input") or {}
    native_result = native.get("result") or {}
    native_contract = (isinstance(outputs, dict) and isinstance(native_input, dict) and native_input.get("sha256")
                       and isinstance(native_result, dict) and native_result.get("solver_status") is not None
                       and isinstance(native.get("model_parameters"), dict) and native.get("scenario")
                       and isinstance(outputs.get("metadata"), str)
                       and _inside(root, native_path.parent / outputs["metadata"]) == native_path)
    if native_contract and any(_inside(root, native_path.parent / value) == local for value in outputs.values() if isinstance(value, str)):
        record(native_path, "native_export_declaration", "declared_output_without_historical_hash", locator="output_files", detail={"scenario": native["scenario"], "output_roles": [key for key, value in outputs.items() if isinstance(value, str) and _inside(root, native_path.parent / value) == local]}, digest=True)
        limits.append("Die gespeicherten Laufmetadaten deklarieren diese Datei als nativen H₂-Export. Ein damaliger Outputhash ist darin nicht enthalten; Unverändertheit und erfolgreicher unabhängiger Test sind gesondert zu prüfen.")
        return answer("h2_native_recorded_export", "h2_project", "Als nativer H₂-Export dokumentiert")

    if local.suffix.lower() == ".csv":
        # Historical scenario batches name the generated comparison table and
        # every native result directory. Bind each recorded CSV row to that
        # exact saved result; today's runner implementation is not consulted.
        comparison_metadata = local.with_name(local.stem + "_metadata.json")
        batch = _json(comparison_metadata)
        specs, batch_input = batch.get("scenarios"), batch.get("input")
        if (isinstance(specs, list) and specs and all(isinstance(spec, dict) for spec in specs)
                and isinstance(batch_input, dict) and batch_input.get("sha256")
                and isinstance(batch.get("comparison_file"), str)
                and _inside(root, comparison_metadata.parent / batch["comparison_file"]) == local):
            rows = _csv_records(local)
            native_paths = []
            expected_pairs = {(spec.get("scenario"), _inside(root, local.parent / str(spec.get("result_directory", "")))) for spec in specs}
            actual_pairs = {(row.get("scenario"), _inside(root, local.parent / str(row.get("result_directory", "")))) for row in rows}
            valid = bool(rows) and len(rows) == len(specs) == len(expected_pairs) and expected_pairs == actual_pairs
            for row in rows if valid else ():
                native_path = _native_comparison_row(root, local.parent, row)
                if (native_path is None or row.get("input_sha256") != batch_input["sha256"]
                        or _inside(root, row.get("input_file")) != _inside(root, batch_input.get("source_path"))):
                    valid = False
                    break
                native_paths.append(native_path)
            if valid:
                record(comparison_metadata, "native_scenario_comparison_creation", "declared_table_and_native_rows_match", locator="comparison_file; scenarios", detail={"native_result_metadata": [str(path) for path in native_paths]}, digest=True)
                for path in native_paths:
                    record(path, "native_comparison_row_binding", "scenario_and_input_hash_match", digest=True)
                limits.append("Die gespeicherte Batchdeklaration und jede Tabellenzeile passen zu den konkreten nativen Laufmetadaten. Ein damaliger Hash der Vergleichstabelle und die historische Runner-Codefassung fehlen in diesem Vertrag; dies ist kein neuer Solverlauf oder unabhängiger Ergebnistest.")
                return answer("h2_native_declared_scenario_comparison", "h2_project", "Als H₂-Szenarienvergleich dokumentiert")

        # The old OAT contract explicitly declares generated case inputs.
        # Their exact path and bytes must also occur in comparison rows whose
        # native run metadata agree. A generic input-use receipt is insufficient.
        sensitivity_metadata_paths = (local.parent / "sensitivity_metadata.json", local.parent.parent / "sensitivity_metadata.json")
        for sensitivity_path in dict.fromkeys(sensitivity_metadata_paths):
            sensitivity = _json(sensitivity_path)
            cases, scenarios = sensitivity.get("cases"), sensitivity.get("scenarios")
            source_input = sensitivity.get("source_input") or {}
            if (not isinstance(cases, list) or not cases or not all(isinstance(case, dict) for case in cases)
                    or not isinstance(scenarios, list) or not scenarios or not all(isinstance(s, str) for s in scenarios)
                    or not isinstance(source_input, dict) or not source_input.get("sha256")
                    or not _inside(root, source_input.get("path"))
                    or not isinstance(sensitivity.get("comparison_file"), str)
                    or not isinstance(sensitivity.get("case_input_directory"), str)
                    or not str(sensitivity.get("method", "")).startswith("Einzelfaktor-Sensitivitätsanalyse")):
                continue
            comparison_path = _inside(root, sensitivity_path.parent / sensitivity["comparison_file"])
            case_directory = _inside(root, sensitivity_path.parent / sensitivity["case_input_directory"])
            if (not comparison_path or comparison_path.parent != sensitivity_path.parent
                    or not case_directory or case_directory.parent != sensitivity_path.parent
                    or not (local == comparison_path or local.parent == case_directory)):
                continue
            case_by_id = {case.get("case_id"): case for case in cases if isinstance(case.get("case_id"), str)}
            if len(case_by_id) != len(cases):
                continue
            all_rows = _csv_records(comparison_path)
            rows = all_rows if local == comparison_path else tuple(row for row in all_rows if _inside(root, row.get("input_file")) == local)
            expected_pairs = ({(case_id, scenario) for case_id in case_by_id for scenario in scenarios} if local == comparison_path
                              else {(rows[0].get("case_id"), scenario) for scenario in scenarios} if rows else set())
            actual_pairs = {(row.get("case_id"), row.get("scenario")) for row in rows}
            if not rows or len(rows) != len(expected_pairs) or actual_pairs != expected_pairs:
                continue
            valid, native_paths = True, []
            for row in rows:
                case = case_by_id.get(row.get("case_id"))
                case_input = _inside(root, row.get("input_file"))
                native_path = _native_comparison_row(root, sensitivity_path.parent, row)
                if (case is None or row.get("sensitivity_parameter") != case.get("parameter")
                        or not case_input or case_input.parent != case_directory or not case_input.is_file()
                        or _digest(case_input) != row.get("input_sha256") or native_path is None):
                    valid = False
                    break
                native_paths.append(native_path)
            if not valid:
                result.update(reason_code="sensitivity_creation_binding_mismatch", reason="Ein OAT-Erzeugungsvertrag ist vorhanden. Fallliste, CSV-Prüfsumme oder gespeicherte Laufmetadaten passen aber nicht vollständig zu dieser Datei.")
                continue
            record(sensitivity_path, "native_oat_generation_contract", "case_declaration_and_native_rows_match", locator="case_input_directory; cases; comparison_file", detail={"source_input": source_input, "case_ids": sorted({row["case_id"] for row in rows})}, digest=True)
            record(comparison_path, "native_oat_input_hashes", "recorded_input_hashes_match", detail={"matched_rows": len(rows)}, digest=True)
            for path in dict.fromkeys(native_paths):
                record(path, "native_oat_row_binding", "scenario_and_input_hash_match", digest=True)
            limits.append("Die OAT-Metadaten deklarieren die fallweise erzeugten Inputs; deren gespeicherte Hashes passen zu den konkreten nativen Läufen. Die damalige Runner-Codefassung und die empirische Herkunft des Ausgangsinputs sind zusätzliche Nachweise. Für die Vergleichstabelle selbst fehlt ein damaliger Outputhash; hier wurde weder neu optimiert noch der Eingriff wissenschaftlich nachgerechnet.")
            if local == comparison_path:
                return answer("h2_native_declared_oat_comparison", "h2_project", "Als H₂-OAT-Vergleich dokumentiert")
            return answer("h2_native_declared_oat_input", "h2_project", "Hashgebundener, fallweise erzeugter H₂-OAT-Input")

    # Validator-created reports/check tables declare their own outputs. The
    # source comparison must still match its stored hash to bind this report.
    validation_path = local if local.name == "validation_report.json" else local.parent / "validation_report.json"
    validation = data if validation_path == local else _json(validation_path)
    comparison = validation.get("source_comparison") or {}
    comparison_path = _inside(root, comparison.get("path")) if isinstance(comparison, dict) else None
    validation_outputs = validation.get("output_files") or {}
    validation_bound = (comparison_path and comparison_path.is_file() and _digest(comparison_path) == comparison.get("sha256")
                        and isinstance(validation.get("number_of_checks"), int) and isinstance(validation_outputs, dict))
    if validation_bound and any(_inside(root, validation_path.parent / value) == local for value in validation_outputs.values() if isinstance(value, str)):
        record(validation_path, "native_validation_export", "source_comparison_hash_matches", locator="output_files", detail={"source_comparison": str(comparison_path), "all_checks_passed": validation.get("all_checks_passed")}, digest=True)
        limits.append("Gespeichertes Erzeugnis der unabhängigen technischen Prüfung; keine aktuelle Neuberechnung. Die Prüftabellen selbst besitzen hier keinen historischen Outputhash, und Herkunft ist kein Bestehens- oder empirischer Validitätsnachweis.")
        return answer("h2_native_validation_export", "h2_project", "Dokumentierter H₂-Prüfexport")
    if validation and comparison and not validation_bound:
        result.update(reason_code="validation_source_binding_missing", reason="Ein Prüfbericht ist vorhanden. Seine Vergleichsdatei fehlt oder stimmt nicht mit der gespeicherten Prüfsumme überein.")

    if local.suffix.lower() == ".csv":
        report_path = local.parent / "validation/validation_report.json"
        report = _json(report_path)
        source = report.get("source_comparison") or {}
        if isinstance(source, dict) and _inside(root, source.get("path")) == local and source.get("sha256") == _digest(local) and isinstance(report.get("number_of_checks"), int):
            record(report_path, "native_comparison_table", "comparison_hash_matches", locator="source_comparison", digest=True)
            limits.append("Die Vergleichstabelle ist durch den gespeicherten H₂-Prüfbericht gebunden. Daraus folgt keine aktuelle Ausführung des heutigen Runners oder Vollständigkeit aller Szenarien.")
            return answer("h2_native_comparison_table", "h2_project", "Gespeicherte H₂-Ergebnisvergleichstabelle")

    if data and data.get("sites") and data.get("purpose") and data.get("consumed_by_current_model") is True:
        case_registry = root / "gui/case_studies.json"
        declared_design = any(row.get("design") == logical for row in _records(_json(case_registry)))
        battery_documented = (logical in ("input_data/h2_eu_case_studies_battery_dynamic.json", "input_data/h2_eu_case_studies_2023_battery_dynamic.json") and documentation("README.md", [logical, "genehmigten H₂-Finanzierungssätze"], "Dokumentierter GUI-Batterieanschluss"))
        if declared_design or battery_documented:
            if declared_design:
                record(case_registry, "project_design_registration", "registered_configuration", detail={"design": logical}, digest=True)
            limits.append("Projektinterne Modellkonfiguration. Herkunft der einzelnen externen Parameter und genehmigte Annahmen bleiben gesondert ausgewiesen; Registrierung belegt keine historische Verwendung.")
            return answer("h2_registered_site_configuration", "h2_project", "Dokumentierte H₂-Standortkonfiguration")

    if data:
        outputs = data.get("output_hashes") or {}
        preparation_output = data.get("output") or {}
        recorded_outputs = [(local.parent / name, digest) for name, digest in outputs.items() if isinstance(name, str) and isinstance(digest, str)] if isinstance(outputs, dict) else []
        if isinstance(preparation_output, dict) and preparation_output.get("path") and preparation_output.get("sha256"):
            recorded_outputs.append((local.parent / str(preparation_output["path"]), preparation_output["sha256"]))
        matched_outputs = [str(path) for path, digest in recorded_outputs if _inside(root, path) and path.is_file() and _digest(path) == digest]
        if matched_outputs and (data.get("software") or data.get("adapter_sha256")):
            record(local, "preparation_report_creation", "declared_output_hash_matches", detail={"matched_outputs": matched_outputs}, digest=True)
            limits.append("Projektinterner Aufbereitungsbericht mit passender Ausgabedatei; ein Codehash allein beweist keine Ausführung oder wissenschaftliche Freigabe.")
            return answer("h2_preparation_report", "h2_project", "Projektinterner Aufbereitungsbericht")
        receipts = data.get("receipts") or []
        if isinstance(receipts, list) and data.get("created_utc") and data.get("design_sha256") and data.get("requests") is not None:
            matched_downloads = []
            for receipt in receipts[:1024]:
                if not isinstance(receipt, dict):
                    continue
                target = _inside(root, local.parent / str(receipt.get("file", "")))
                if target and target.is_file() and receipt.get("source_url") and receipt.get("sha256") == _digest(target):
                    matched_downloads.append(str(target))
            if matched_downloads:
                record(local, "acquisition_report_creation", "declared_download_hash_matches", detail={"matched_download_count": len(matched_downloads)}, digest=True)
                limits.append("Projektinternes Abrufprotokoll; die enthaltenen Quelldateien behalten ihre externe Herkunft und ihren eigenen Freigabestatus.")
                return answer("h2_acquisition_report", "h2_project", "Projektinternes Quellenabrufprotokoll")
        for metadata_path in (local.parent / "baseline.metadata.json",):
            metadata = _json(metadata_path)
            binding = metadata.get("baseline_configuration") or {}
            if (isinstance(binding, dict) and _inside(root, binding.get("path")) == local and binding.get("sha256") == _digest(local)
                    and metadata.get("case_transformation") and metadata.get("input_sha256")):
                record(metadata_path, "native_baseline_configuration", "configuration_hash_matches", locator="baseline_configuration", digest=True)
                limits.append("Gespeicherter Parameterstand der eigenen Basis. Heutige Standardwerte werden daraus nicht abgeleitet.")
                return answer("h2_saved_baseline_configuration", "h2_project", "Gespeicherte H₂-Basiskonfiguration")

    # Files created by the project need an exact output-hash link from their
    # own persisted preparation/case sidecar, not an 'outputs' folder name.
    if local.suffix.lower() == ".csv":
        sidecars = [sidecar for location in locations for sidecar in (location.with_suffix(".metadata.json"), location.with_name(location.stem + "_metadata.json"))]
        for sidecar in dict.fromkeys(sidecars):
            if not sidecar.is_file():
                continue
            data = _json(sidecar)
            expected = _input_hash(data)
            transformed = _transformation_metadata(data)
            if expected and transformed and _digest(local) == expected:
                record(sidecar, "project_output_hash_binding", "output_hash_matches", detail={"output_sha256": expected}, digest=True)
                limits.append("Die Dateierzeugung ist projektintern hashgebunden; enthaltene externe Rohdaten und eigene Umrechnungen behalten ihre getrennte Herkunft.")
                return answer("h2_generated_bound_csv", "h2_project", "Im H₂-Projekt erzeugte Eingabedatei")
            if expected and transformed:
                result.update(reason_code="output_hash_mismatch", reason="Ein Aufbereitungsbeleg ist vorhanden, seine Ausgabeprüfsumme passt aber nicht zu dieser CSV-Fassung.")
        for location in locations:
            preparation = location.parent / "preparation_report.json"
            report = _json(preparation) if preparation.is_file() else {}
            output_hashes = report.get("output_hashes") or {}
            expected_output = output_hashes.get(location.name) if isinstance(output_hashes, dict) else None
            prepared_output = report.get("output") or {}
            if not expected_output and isinstance(prepared_output, dict) and _inside(root, preparation.parent / str(prepared_output.get("path", ""))) == location:
                expected_output = prepared_output.get("sha256")
            if isinstance(expected_output, str) and _digest(local) == expected_output:
                record(preparation, "preparation_output_hash_binding", "output_hash_matches",
                       locator="output_hashes[" + location.name + "]" if output_hashes else "output",
                       detail={"output_file": location.name, "output_sha256": expected_output}, digest=True)
                limits.append("Der zugeordnete Aufbereitungsbericht bindet genau diese Ausgabedatei per SHA-256. Enthaltene externe Rohdaten und eigene Umrechnungen behalten ihre getrennte Herkunft.")
                return answer("h2_generated_preparation_csv", "h2_project", "Im H₂-Projekt erzeugte Aufbereitungsdatei")
            if expected_output:
                result.update(reason_code="output_hash_mismatch", reason="Ein Aufbereitungsbericht ist vorhanden, seine Ausgabeprüfsumme passt aber nicht zu dieser CSV-Fassung.")
    if is_text_extract:
        limits.append("Ein projektinterner Textauszug besitzt andere Bytes als das ursprüngliche PDF. Die Publikations-URL ist kein Abrufbeleg dieses Auszugs.")
        return unresolved("derived_text_extract_unbound", "Projektinterner Textauszug; das ursprüngliche PDF und ein Erzeugungsbeleg des Auszugs sind separat nachzuweisen.")
    source_url = item.get("source_url") or item.get("url")
    # An observed current hash cannot establish original provider bytes merely
    # because a publication URL is shown beside a derived local artifact.
    expected = item.get("expected_sha256")
    if isinstance(source_url, str) and urlparse(source_url).scheme in {"http", "https"} and expected and _digest(local) == expected:
        record(local, "declared_external_source_hash", "matches", detail={"source_url": source_url}, digest=True)
        limits.append("Quellenangabe und Dateibindung sind belegt; Anbieterinhalt, Originalität und wissenschaftliche Eignung wurden hier nicht neu geprüft.")
        return answer("hash_bound_external_source", "external_data_or_library")
    if isinstance(source_url, str) and urlparse(source_url).scheme in {"http", "https"} and not expected and result["reason_code"] == "no_specific_origin_evidence":
        result.update(reason_code="source_original_hash_missing", reason="Eine Quellen-URL ist angegeben. Ein belegter Originaldateihash oder passender Abrufbeleg fehlt; der heute beobachtete Dateihash genügt dafür nicht.")
    limits.append("Kein ausreichender spezifischer Übernahme-, Erzeugungs- oder Paketbeleg für diese Datei gefunden; keine Herkunft aus Dateiname, Standort oder Namibia-Bezeichnung abgeleitet.")
    return result


__all__ = ["classify_origin", "KINDS"]
