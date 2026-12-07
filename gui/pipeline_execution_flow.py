"""Concrete read-only file/script flow for one selected H2 pipeline context.

This is a projection of native contracts and already collected provenance. It
never imports a model, frozen code, a solver or a process-launching adapter.
Current display code and historical optimization code have different bindings.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def build_execution_flow(pipeline: dict, root: str | Path) -> list[dict]:
    """Explain selected ready inputs → historical execution → current loader.

    Each returned step provides id/title/why, inputs, scripts, calculations,
    outputs, next_step and limits. File entries have path/role/binding/status;
    script entries add name/function/purpose/version. A missing path remains
    ``None``. In-memory objects are explicitly distinguished from file outputs.
    ``status`` describes use, while ``integrity`` describes bytes separately.
    """
    root = Path(root).resolve()
    configured = pipeline.get("mode") == "configured"
    context = pipeline.get("context") or {}
    metadata = pipeline.get("metadata") or {}
    summary = pipeline.get("summary") or {}
    provenance = pipeline.get("provenance") or {}
    raw = metadata.get("input") or {}
    selected = provenance.get("selected_plan") or {}
    evidence = [e for e in [*(provenance.get("evidence") or []), *(pipeline.get("evidence") or [])] if isinstance(e, dict)]
    source_receipts = [e for e in provenance.get("source_receipts", []) if isinstance(e, dict)]
    boundary_issues: list[str] = []

    def safe(value, base=None):
        if not isinstance(value, (str, Path)) or not str(value).strip():
            return None
        try:
            path = Path(value)
            path = (path if path.is_absolute() else (base or root) / path).resolve()
            if not path.is_relative_to(root):
                boundary_issues.append("Gespeicherter Pfad außerhalb der Repositorygrenze wurde nicht geöffnet: " + str(value))
                return None
            return path
        except (OSError, ValueError, TypeError):
            return None

    directory = safe(context.get("result_directory"))
    if directory is not None and not directory.is_relative_to(root / "outputs_h2"):
        raise ValueError("Ausgeführte Pipeline muss unter outputs_h2 liegen.")
    if context.get("result_directory") and directory is None:
        raise ValueError("Ergebnisverzeichnis liegt außerhalb des Repositorys.")

    def document(value):
        path = safe(value)
        if path is None or not path.is_file():
            return {}
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def file(value, role, binding="native_metadata", status=None, expected=None):
        path = safe(value)
        default_status = "configured_not_executed" if configured else "recorded"
        if path is None:
            return {"path": None, "role": role, "binding": binding,
                    "status": "outside_repository" if value else "missing", "integrity": "not_checked"}
        matches = [e for e in evidence if safe(e.get("path")) == path]
        # Prefer explicit mismatches to a weaker observed-file fingerprint.
        item = next((e for e in matches if e.get("integrity") in {"mismatch", "outside_repository"}), None)
        item = item or next((e for e in matches if e.get("integrity") == "matches"), None) or next(iter(matches), {})
        return {"path": str(path), "role": role, "binding": binding,
                "status": (status or default_status) if path.is_file() else "missing",
                "integrity": item.get("integrity", "not_checked"),
                "sha256": item.get("sha256"), "expected_sha256": expected or item.get("expected_sha256")}

    def memory(role, status=None):
        return {"path": None, "role": role, "binding": "in_memory_not_a_file",
                "status": status or ("configured_not_executed" if configured else "in_memory"), "integrity": "not_applicable"}

    def evidence_role(role):
        return [file(e.get("path"), role, "selected_execution_evidence") for e in evidence if e.get("role") == role]

    def code(name, function, purpose, *, display=False, gui=False, use_status=None):
        candidates = [e for e in provenance.get("code_files", []) if isinstance(e, dict)
                      and (e.get("name") == name or Path(str(e.get("path", ""))).name == name)]
        if gui:
            candidates = [e for e in source_receipts if safe(e.get("path"))
                          and Path(str(e.get("path"))).name == name
                          and "gui" in Path(str(e.get("path"))).parts]
        if configured or display:
            path = root / "gui" / name if gui or display else root / name
            value = file(path, "Skript", "current_display_code" if display else "current_configured_code",
                         status="used_for_current_display" if display else "configured_not_executed")
            version = "Heutiger GUI-Lesecode; keine historische Laufversion" if display else "Aktuell konfigurierte Implementierung; kein ausgeführter Lauf"
        elif len(candidates) == 1:
            value = file(candidates[0].get("path"), "Skript", provenance.get("code_binding", "missing"), status=use_status or "bound_implementation")
            version = candidates[0].get("sha256") or candidates[0].get("expected_sha256") or "Hash nicht verzeichnet"
        else:
            value = file(None, "Historisches Skript", "historical_code_missing")
            version = "Keine eindeutig dieser Ausführung zugeordnete Codekopie"
        return {**value, "name": name, "function": function, "purpose": purpose, "version": version}

    def step(identifier, title, why, inputs=(), scripts=(), calculations=(), outputs=(), limits=(), status=None):
        return {"id": identifier, "title": title, "why": why,
                "inputs": list(inputs), "scripts": list(scripts), "calculations": list(calculations),
                "outputs": list(outputs), "next_step": None, "limits": list(limits),
                "status": status or ("configured_not_executed" if configured else "recorded")}

    actual_input = file(raw.get("source_path"), "Tatsächliche Fall-Stunden-CSV", expected=raw.get("sha256"))
    actual_sidecar_receipt = raw.get("emission_factor_metadata") or {}
    actual_sidecar = file(actual_sidecar_receipt.get("source_path"), "Nativer Quellenvertrag der Fall-CSV",
                          expected=actual_sidecar_receipt.get("sha256"))
    design_data = raw.get("eu_site_configuration") or {}
    design = file((selected.get("design") or {}).get("path") or design_data.get("design_path"),
                  "Standortdesign einschließlich Finanzierung und ggf. Batterie", expected=(selected.get("design") or {}).get("sha256") or design_data.get("design_sha256"))
    parameter_evidence = file(directory / "run_metadata.json" if directory else None,
                             "Nachträglich exportierter Beleg der technischen Parameter und Kosten",
                             "retrospective_parameter_evidence", status="retrospective_evidence")
    parameter_evidence["used_as_solver_input"] = False
    if configured:
        parameter_evidence = memory("Aktuelle native Konfigurationsparameter; keine historischen Laufparameter")
    model_config = memory("Für den Einzelrunner vorgesehenes ModelConfig; noch nicht ausgeführt" if configured
                          else "Tatsächlich an den Einzelrunner übergebenes ModelConfig; Konfigurationsobjekt im Arbeitsspeicher")
    frozen_input = selected.get("input") or {}
    frozen_metadata = selected.get("source_metadata") or {}

    def original(frozen, role):
        target = safe(frozen.get("path"))
        entry = next((r for r in source_receipts if safe(r.get("path")) == target), {}) if target else {}
        value = entry.get("original_path") or entry.get("original")
        return file(value, role, "original_path_recorded_in_frozen_job", "reused_prepared_input", frozen.get("sha256"))

    upstream = [original(frozen_input, "Ausgewählte fertige Profil-Stunden-CSV"),
                original(frozen_metadata, "Ausgewählter Profil-Quellenvertrag"),
                original(selected.get("design") or {}, "Ausgewähltes damaliges Standortdesign")]
    if not selected:
        upstream = [actual_input, actual_sidecar, design]
        for e in evidence:
            if e.get("role") in {"descriptive_input_sidecar", "parent_input_metadata", "frozen_input_metadata"}:
                upstream.append(file(e.get("path"), "Beschreibender bzw. gebundener Profilvertrag", e.get("role", ""), "reused_prepared_input"))
    upstream = [item for item in upstream if item.get("path") is not None] or [actual_input]
    if configured:
        upstream.extend(file(e.get("path"), e.get("role") or "Registrierter Eingabebeleg", "configured_selected_evidence", "configured_not_executed")
                        for e in evidence if e.get("path") and safe(e.get("path")) not in {safe(v.get("path")) for v in upstream})
    first = step("ready_inputs", "1 · Fertige Stunden-CSV und Parameter auswählen",
        "Der Lauf benötigt aufeinander abgestimmte Ertragsprofile, Preise, H₂-Liefermengen und Emissionsfaktoren sowie die zugehörigen Technik- und Finanzierungsparameter.",
        inputs=upstream, outputs=upstream,
        scripts=[code("config_h2.py", "ModelConfig / iter_scalar_parameters", "Technische Parameter und Kostencontainer des ausgewählten Modellstands beschreiben", use_status="reused_parameter_definition")],
        calculations=["Hier werden vorhandene Inputs ausgewählt und wiederverwendet. Wetterbeschaffung, Ertragsaufbereitung und Preisumrechnung werden beim normalen Berechnenknopf nicht erneut ausgeführt.",
                      "Zeit-, Raum-, Einheiten- und Geldbasis stammen aus dem ausgewählten Vertrag; es wird kein Standort- oder Profilstandard ergänzt."],
        limits=["Ein vorhandener Datei- oder Codehash belegt keine fachliche Eignung der Originalquelle.",
                "Historische Rohdatenaufbereitung gehört zu einem vorgelagerten Schritt; ihre erneute Ausführung ist hier nicht belegt."], status="configured_not_executed" if configured else "reused")
    first["parameter_evidence"] = [parameter_evidence]
    if not configured:
        first["limits"].append("run_metadata.json wird erst nach der Optimierung exportiert. Es belegt die später gespeicherten Parameter und war keine Eingabedatei dieses Solves.")

    gui_proven = bool(selected and provenance.get("job_id") and provenance.get("execution_binding") == "verified")
    preflight = step("preflight", "2 · Eingaben vor dem Auftrag prüfen",
        "Die GUI verhindert widersprüchliche Input-, Profil-, Kalender- und Standortverträge, bevor sie den nativen Runner beauftragt.",
        inputs=upstream,
        scripts=[code("model_adapter.py", "build_single_plan → preflight_plan → _native_action", "Plan aufbauen; Input und Modellkonfiguration im nativen Vertrag vorprüfen", gui=True)],
        calculations=["Dateifingerprints mit den ausgewählten Belegen abgleichen; Stunden-CSV, Faktorenvertrag und Standortkalender prüfen.",
                      "Geplante Szenarien und vorhandene Sensitivitätsoperationen prüfen; diese Vorprüfung löst kein H₂-Optimierungsmodell."],
        outputs=[memory("Geprüfter Auftragsplan und Inputkontext")],
        limits=[] if gui_proven or configured else ["Für diesen historischen Export ist kein GUI-Vorprüfungsdurchlauf nachgewiesen."],
        status="configured_not_executed" if configured else "recorded_gui_path" if gui_proven else "not_recorded")

    job_evidence = evidence_role("job_plan") + evidence_role("job_plan_digest")
    frozen_outputs = [file(v.get("path"), role, "frozen_selected_plan", expected=v.get("sha256"))
                      for v, role in ((frozen_input, "Eingefrorene Profil-CSV"), (frozen_metadata, "Eingefrorener Profilvertrag"),
                                      (selected.get("design") or {}, "Eingefrorenes Standortdesign"),
                                      (selected.get("cases") or {}, "Eingefrorene Falltabelle")) if v.get("path")]
    frozen = step("frozen_job", "3 · Auftrag mit Eingaben und Code einfrieren",
        "Der Job bewahrt die für diese konkrete Ausführung gewählten Dateibytes und trennt sie von später geänderten Projektdateien.",
        inputs=upstream,
        scripts=[code("jobs.py", "prepare_job / run_job", "Inputs, Quellen und Modellcode kopieren, Plan hashen und vor Start erneut prüfen", gui=True)],
        calculations=["Originaldatei → byteidentische Kopie; SHA-256 der Kopie gegen den im Plan gespeicherten Hash prüfen.",
                      "Dynamische Quellenbindungen werden mit eingefroren. Ihre ursprünglichen Berichte werden nicht als neu ausgeführte Aufbereitung umgeschrieben."],
        outputs=job_evidence + frozen_outputs,
        limits=[] if selected or configured else ["Kein eingefrorener GUI-Job für diese historische Ausführung dokumentiert; seine Existenz wird nicht unterstellt."],
        status="configured_not_executed" if configured else provenance.get("execution_binding", "not_recorded"))

    # A legacy batch association needs an actual comparison row pointing to
    # this exact native directory; filename proximity alone is insufficient.
    legacy = {}
    if not configured and not selected and directory:
        for parent in (directory.parent, *directory.parents):
            if not parent.is_relative_to(root / "outputs_h2"):
                break
            for meta_name, comparison_name, runner_name in (("sensitivity_metadata.json", "sensitivity_comparison.csv", "run_h2_sensitivity.py"),
                                                            ("scenario_comparison_metadata.json", "scenario_comparison.csv", "run_h2_scenarios.py")):
                contract = document(parent / meta_name)
                comparison = safe(parent / comparison_name)
                if not contract or comparison is None or not comparison.is_file() or contract.get("comparison_file") != comparison_name:
                    continue
                if runner_name == "run_h2_scenarios.py":
                    batch_input = contract.get("input") or {}
                    declared_scenarios = [s for s in contract.get("scenarios", []) if isinstance(s, dict)
                                          and s.get("scenario") == metadata.get("scenario")
                                          and safe(s.get("result_directory"), parent) == directory]
                    if (batch_input.get("sha256") != raw.get("sha256") or len(declared_scenarios) != 1):
                        continue
                elif not (contract.get("source_input", {}).get("sha256") and isinstance(contract.get("cases"), list)):
                    continue
                try:
                    with comparison.open(encoding="utf-8-sig", newline="") as handle:
                        matches = [row for row in csv.DictReader(handle)
                                   if safe(row.get("source_result_directory") or row.get("result_directory"), parent) == directory
                                   and row.get("scenario") == metadata.get("scenario")
                                   and (not row.get("input_sha256") or row["input_sha256"] == raw.get("sha256"))]
                except (OSError, ValueError, TypeError):
                    matches = []
                if len(matches) == 1:
                    if runner_name == "run_h2_sensitivity.py" and not any(isinstance(c, dict) and c.get("case_id") == matches[0].get("case_id") for c in contract["cases"]):
                        continue
                    legacy = {"runner": runner_name, "metadata": str(parent / meta_name),
                              "comparison": str(comparison), "row": matches[0], "contract": contract}
                    break
            if legacy:
                break
    runner = "run_h2_sensitivity.py" if selected or configured else legacy.get("runner")
    command = provenance.get("native_command") or {}
    argv = command.get("argv") if isinstance(command.get("argv"), list) else []
    command_records = evidence_role("native_command")
    runner_inputs = frozen_outputs or upstream
    runner_scripts = [code(runner, "run_h2_sensitivity" if runner == "run_h2_sensitivity.py" else "run_h2_scenarios",
                           "Fälle/Szenarien koordinieren und den nativen Einzelrunner aufrufen")] if runner else []
    runner_calculations = []
    quantity = metadata.get("annual_demand_selection") or selected.get("annual_demand_selection")
    if quantity:
        runner_calculations.append("Jahresmengenauswahl vor Optimierung: " + json.dumps(quantity, ensure_ascii=False))
        runner_calculations.append("Nachfragefaktor = gewählte Jahresmenge / geprüfte Original-Jahressumme. Der Faktor skaliert jede Nachfrage-Stunde genau einmal; zusätzliche OAT-Faktoren gelten relativ zu dieser Basis.")
        runner_scripts.append(code("h2_sensitivity_overrides.py", "annual_demand_selection / apply_hourly_demand_multiplier",
                                   "Originalprofil prüfen und vorhandene Nachfrageskalierung für die Basiswahl anwenden"))
    if argv:
        runner_calculations.append("Tatsächlich gespeicherter argv (kein neu ausgeführter Befehl): " + json.dumps(argv, ensure_ascii=False))
        if provenance.get("native_command_matches_plan") is False:
            runner_calculations.append("Der gespeicherte Befehl stimmt laut Provenienzprüfung nicht mit dem ausgewählten Plan überein; seine Ausführungsbindung ist widersprüchlich.")
    elif configured:
        runner_calculations.append("Der konfigurierte GUI-Auftrag würde run_h2_sensitivity.py auch ohne Sensitivitätsvarianten verwenden. Ein tatsächlicher Befehl wurde noch nicht erzeugt.")
    elif legacy:
        runner_calculations.append("Historischer Batchvertrag und konkrete Vergleichszeile ordnen dieses Ergebnis " + str(runner) + " zu. Ein ursprünglicher CLI-argv ist nicht gespeichert.")
    else:
        runner_calculations.append("Ursprünglicher CLI-/Batch-Einstieg ist für diese Ablage nicht nachgewiesen. run_h2_scenarios.py wird deshalb nicht als ausgeführt behauptet.")
    transformation = ((provenance.get("source_contract") or {}).get("case_transformation")
                      or (raw.get("sensitivity_provenance") or {}).get("case_transformation")
                      or metadata.get("sensitivity_override"))
    if transformation:
        runner_calculations.append("Tatsächlich protokollierte Falloperation: " + json.dumps(transformation, ensure_ascii=False))
    elif legacy.get("row", {}).get("sensitivity_parameter"):
        row = legacy["row"]
        runner_calculations.append("Gespeicherter Eingriff: " + json.dumps({k: row.get(k) for k in ("case_id", "sensitivity_parameter", "sensitivity_value", "sensitivity_unit", "baseline_parameter_value")}, ensure_ascii=False))
    case_outputs = [actual_input, actual_sidecar] + evidence_role("baseline_configuration")
    if legacy:
        runner_inputs += [file(legacy["metadata"], "Historischer Batchvertrag", "exact_comparison_row"), file(legacy["comparison"], "Historischer Fallvergleich", "exact_comparison_row")]
    case_runner = step("case_runner", "4 · Konkreten Basis- oder Sensitivitätsfall erzeugen",
        "Der Fallrunner hält jede Variante und jedes Szenario getrennt und übergibt genau dessen Input und Konfiguration an den Einzelrunner.",
        inputs=runner_inputs + command_records, scripts=runner_scripts, calculations=runner_calculations,
        outputs=case_outputs if not configured else [memory("Vorgesehene Fall-CSV, zugehöriger Quellenvertrag und eigene Basiskonfiguration; noch nicht geschrieben")],
        limits=["GUI-Basis und Varianten sind getrennte Dateiexporte. Eine numerisch unveränderte Basis kann wegen CSV-Neuexport einen anderen Dateihash besitzen.",
                "Ein Batchvertrag belegt die Ergebniszuordnung; ohne archivierte Codekopie ist die damalige Implementierung weiter offen."],
        status="configured_not_executed" if configured else "execution_binding_mismatch" if selected and not gui_proven else "recorded" if selected or legacy else "entrypoint_missing")

    single = step("single_runner", "5 · Fallinput lesen und konkretes Szenario setzen",
        "Der Einzelrunner übersetzt die ausgewählte Fall-CSV und die gespeicherten Parameter in den Input des vorhandenen Modellkerns.",
        inputs=[actual_input, actual_sidecar, design, model_config],
        scripts=[code("run_single_site_h2.py", "run_single_site_h2", "CSV lesen, Quellen-/Sensitivitätsvertrag prüfen, Szenario setzen und Kern aufrufen"),
                 code("h2_input_data.py", "validate_hourly_input", "Zeitreihe, Einheiten und Pflichtspalten im nativen Inputvertrag validieren")],
        calculations=["Quellen-Sidecar gegen den tatsächlichen Fallinputhash prüfen; deklarierte Sensitivität und eigene Basiskonfiguration kontrollieren.",
                      "Gewähltes Szenario: " + str(metadata.get("scenario") or "nicht protokolliert") + "; Zeit- und Annualisierungsbasis aus dieser Konfiguration übernehmen.",
                      "Die Zahlenwerte von Technik, Kosten, Finanzierung und Batterie kommen aus dem ausgewählten Laufvertrag, nicht aus heutigen Defaults."],
        outputs=[memory("Validierter Stunden-DataFrame und szenariospezifisches ModelConfig für den Kern")],
        limits=["Bei fehlender historischer Codebindung beschreibt die benannte Funktion den bekannten Schnittstellenvertrag; ihre damaligen Bytes sind nicht nachgewiesen."])
    single["parameter_evidence"] = [parameter_evidence]
    if not configured:
        single["limits"].append("Die tatsächlichen Konfigurationswerte sind nachträglich in run_metadata.json dokumentiert. Ein ursprünglich übergebener Python-Konfigurationsgegenstand ist keine von diesem Runner gelesene JSON-Datei.")
        if not any(item.get("path") for item in first["scripts"]):
            single["limits"].append("Die ursprüngliche historische Konfigurationsdatei bzw. ihre Codefassung ist nicht belegt; heutige config_h2.py-Defaults ersetzen diesen fehlenden Nachweis nicht.")
    result_data = metadata.get("result") or {}
    solver = result_data.get("solver_name") or summary.get("solver_name")
    optimization_class = result_data.get("optimization_class") or summary.get("optimization_class")
    solver_state = result_data.get("solver_status") or summary.get("solver_status")
    gap = result_data.get("optimality_gap_fraction", summary.get("optimality_gap_fraction"))
    optimization = step("optimization", "6 · Vorhandenen Modellkern und tatsächlichen Solver verwenden",
        "Der Kern bestimmt kostenoptimale Anlagenkapazitäten und Stundenbetrieb unter den konfigurierten Bilanzen, Lieferpflichten und Stromregeln.",
        inputs=[memory("Validierte Stundenreihen und tatsächliche Konfiguration")],
        scripts=[code("opt_hydrogen_functions.py", "optimize_hydrogen_system", "Zielfunktion und Restriktionen an den gewählten vorhandenen Solver übergeben")],
        calculations=(["Vorgesehener Solver: " + str(context.get("solver_requested") or "nicht ausgewählt") + "; noch kein Solve ausgeführt."] if configured else
                      ["Gespeicherter Solver: " + str(solver or "nicht protokolliert") + "; Status: " + str(solver_state or "nicht protokolliert") + "; Optimierungsklasse: " + str(optimization_class or "historisch nicht protokolliert") + ".",
                       "Gemeldete Optimalitätslücke: " + (str(gap) + " als Anteil" if gap is not None else "nicht protokolliert") + "."])
                     + ["Ziel ist Kostenminimierung bei vorgegebener H₂-Lieferung. Die GUI implementiert keine zweite Optimierung."],
        outputs=[memory("HydrogenOptimizationResult: Kapazitäten, Dispatch, Jahreskosten, LCOH und Diagnostik")],
        limits=["Gespeicherter Solverstatus ist kein Beweis empirischer Modellgültigkeit; perfekte Voraussicht und tatsächliche Modellgrenzen bleiben bestehen."])
    exports = [file(directory / name if directory else None, role, "native_export") for name, role in
               (("validated_input.csv", "Exportierter validierter Stundeninput"), ("hourly_operation.csv", "Gespeicherter stündlicher Anlagenbetrieb"),
                ("summary.csv", "Gespeicherte Kapazitäten, Jahreskosten und Kennzahlen"), ("run_metadata.json", "Laufparameter, Quellenbindungen, Software- und Solvermetadaten"))]
    export = step("export", "7 · Modelllösung als native CSV-/JSON-Dateien exportieren",
        "Diese Dateien konservieren den gelösten Fall für unabhängige Prüfung und spätere GUI-Auswertung.",
        inputs=[memory("Zurückgegebenes Optimierungsergebnis und validierter Stundeninput")],
        scripts=[code("run_single_site_h2.py", "_build_summary / _build_metadata / _write_csv_atomic / _write_json_atomic", "Ergebnis und tatsächliche Laufparameter in vier native Dateien schreiben")],
        calculations=["Jahreswerte und LCOH werden mit der im Lauf gespeicherten Annualisierung und gelieferten H₂-Menge exportiert.",
                      "Originalinput und validierter CSV-Export erhalten unterschiedliche Rollen; ein Hash der einen Datei wird nicht als Hash der anderen ausgegeben."],
        outputs=exports if not configured else [memory("Vier native Ergebnisdateien sind vorgesehen, für diese Konfiguration aber noch nicht erzeugt")],
        limits=["Eine vorhandene Datei allein beweist weder einen erfolgreichen Gesamtjob noch eine aktuelle unabhängige Prüfung."])
    validation = pipeline.get("validation") or {}
    validation_report = validation.get("report") or {}
    report_path = safe(validation.get("report_path"))
    comparison_binding = validation_report.get("source_comparison") or {}
    validation_inputs = list(exports)
    if comparison_binding.get("path"):
        validation_inputs.append(file(comparison_binding["path"], "Vom Prüfbericht gebundene Vergleichs-CSV", "validator_source_comparison", expected=comparison_binding.get("sha256")))
    validation_outputs = [file(report_path, "Gespeicherter unabhängiger Prüfbericht", "stored_report_not_reexecuted", expected=validation.get("report_sha256"))]
    if report_path:
        for field, role in (("checks", "Gespeicherte Einzelprüfungen"), ("samples", "Gespeicherte Bilanzstichproben")):
            value = (validation_report.get("output_files") or {}).get(field)
            if value:
                validation_outputs.append(file(safe(value, report_path.parent), role, "stored_report_output"))
    validation_step = step("validation", "8 · Gespeicherte unabhängige Ergebnisprüfung lesen",
        "Der unabhängige Validator rechnet die exportierten Zeitachsen, Modellbilanzen, Kosten und Szenariobedingungen nach.",
        inputs=validation_inputs,
        scripts=[code("validate_h2_results.py", "validate_h2_results", "Native Ergebnisdateien unabhängig vom Optimierer nachrechnen")],
        calculations=["Gespeicherter Prüfstatus: " + str(validation.get("status") or "nicht vorhanden") + "; Prüfung gilt nur für die im Bericht gebundenen Dateien und den damaligen Prüfstand.",
                      "Beim Öffnen dieser Pipeline wird der gespeicherte Bericht gelesen. Es wird kein neuer Validator- oder Solverprozess gestartet."],
        outputs=validation_outputs if not configured else [memory("Vorgesehener unabhängiger Prüfbericht mit Einzelprüfungen; noch nicht erzeugt")],
        limits=["Der vorhandene Loader kontrolliert die Vergleichstabellenbindung; ein alter Bericht bestätigt keine neu berechneten Stundenexporte.",
                "Technische Bilanzprüfung, Originalquellenreview und wissenschaftliche Gültigkeit sind unterschiedliche Nachweise."],
        status="configured_not_executed" if configured else "stored_report" if report_path else "report_missing")
    loader = step("result_loader", "9 · Genau diese nativen Dateien für die GUI einlesen",
        "Der Ergebnisloader ordnet Tabellen und Stundenreihen derselben Ablage und demselben Szenario zu; darauf bauen die aktuellen GUI-Diagramme auf.",
        inputs=exports + validation_outputs,
        scripts=[code("result_loader.py", "load_result_directory / validation_for_result", "Nativer GUI-Lesevertrag und aktuell verwendetes Lesen des gespeicherten Prüfberichts", display=not configured, gui=True)],
        calculations=["summary.csv liefert Kennzahlen, hourly_operation.csv den Dispatch, run_metadata.json die tatsächlichen Laufparameter und validated_input.csv den exportierten Modellinput.",
                      "Die aktuelle GUI-Lesefunktion ist vom historischen Optimierungscode getrennt. Eine ausdrücklich gewählte spätere Emissionsbewertung ist ein zusätzlicher Auswertungsschritt.",
                      "Die Pipeline selbst liest ihre native Summary direkt und nutzt validation_for_result für den gespeicherten Bericht. load_result_directory ist der vorhandene Lesevertrag für nachfolgende native Ergebnisansichten; ein aktueller Aufruf jeder Funktion wird dadurch nicht behauptet.",
                      "Ein Stundenausschnitt wird erst nach Auswahl dieser vollständigen Ausführung gewählt. Anklicken und Exportieren startet keinen Solve."],
        outputs=[memory("Fallgebundene native Pipeline-Tabellen bzw. ResultBundle bei entsprechendem Ergebnisleseweg", "configured_not_executed" if configured else "used_for_current_display")],
        limits=["Diese Stufe ist heutige Darstellung, keine historische Neuausführung. Die konkrete Diagramm-/Exportfunktion folgt als eigener GUI-Schritt."])
    steps = [first, preflight, frozen, case_runner, single, optimization, export, validation_step, loader]
    for a, b in zip(steps, steps[1:]):
        a["next_step"] = b["id"]
    if boundary_issues:
        steps[0]["limits"].extend(dict.fromkeys(boundary_issues))
    return steps


__all__ = ["build_execution_flow"]
