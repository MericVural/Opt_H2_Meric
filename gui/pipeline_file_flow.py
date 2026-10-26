"""Concrete source/preparation/file path for the selected H2 pipeline.

Pure read-only projection: never imports preprocessing, optimization or frozen
Python modules. File presence, hash agreement and historical execution evidence
remain separate. This module supplies the first three ordered path steps only.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse


def build_file_flow(pipeline, root):
    """Return sources -> existing preparation -> this selected finished input.

    Every path is taken from selected metadata/evidence or an explicitly linked
    report. A current script can explain an old processing step but is not
    retrospectively reported as its executed code version.
    """
    root = Path(root).resolve()
    mode = pipeline.get("mode", "result")
    context = pipeline.get("context") or {}
    metadata = pipeline.get("metadata") or {}
    native = metadata.get("input") or {}
    provenance = pipeline.get("provenance") or {}
    contract = provenance.get("source_contract") or {}
    original = provenance.get("input_metadata") or {}
    evidence = [*pipeline.get("evidence", []), *provenance.get("evidence", []), *provenance.get("source_receipts", [])]
    copies = {str(Path(e["original_path"]).resolve()): e for e in evidence if e.get("original_path") and e.get("path")}
    limits = []
    raw, prepared, scripts, calculations = [], [], [], []

    def resolve(value, base=None, *, remap=True):
        if not value or str(value).startswith(("https://", "http://")):
            return None
        try:
            p = Path(str(value))
            p = (p if p.is_absolute() else (base or root) / p).resolve()
            if not p.is_relative_to(root):
                return None
            remapped = copies.get(str(p)) if remap else None
            if remapped:
                frozen = Path(remapped["path"]).resolve()
                if frozen.is_relative_to(root):
                    p = frozen
            return p
        except (TypeError, ValueError, OSError):
            return None

    def artifact(value, role, expected=None, *, base=None, binding="selected_contract", verify=True, url=None, detail=None, remap=True):
        p = resolve(value, base, remap=remap)
        item = {"path": str(p) if p else str(value) if value else None, "role": role, "binding": binding,
                "status": "not_recorded" if not value else "outside_repository" if p is None else "missing",
                "sha256": None, "expected_sha256": expected, "source_url": url, "detail": detail}
        if p and p.is_file():
            if verify and p.stat().st_size <= 2 * 1024 * 1024:
                actual = hashlib.sha256(p.read_bytes()).hexdigest()
                item.update(sha256=actual, status="matches" if expected == actual else "mismatch" if expected else "observed_unbound")
            else:
                item["status"] = "not_checked"
        return item

    def document(value, expected=None, *, base=None, role="Verarbeitungsbeleg", binding="selected_contract"):
        item = artifact(value, role, expected, base=base, binding=binding)
        if item["status"] not in {"matches", "observed_unbound"}:
            return {}, item
        try:
            result = json.loads(Path(item["path"]).read_text(encoding="utf-8-sig"))
            return result if isinstance(result, dict) else {}, item
        except (ValueError, OSError):
            item["status"] = "invalid_json"
            return {}, item

    def script(name, function, purpose, expected=None, *, binding=None):
        item = artifact(name, "Verarbeitungsskript", expected)
        current = resolve(name)
        has_function = False
        if current and current.is_file():
            try:
                tree = ast.parse(current.read_text(encoding="utf-8-sig"))
                has_function = any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == function for n in ast.walk(tree))
            except (SyntaxError, OSError, UnicodeError):
                pass
        # A matching frozen copy proves availability, not execution of a data
        # acquisition script by the later optimization command.
        item.update(function=function, purpose=purpose,
                    version=item["sha256"], function_present=has_function,
                    binding=binding or ("configured_reference" if mode == "configured" else "reused" if expected and item["status"] == "matches" else "historical_unproven"),
                    execution="not_executed_by_normal_gui_calculate")
        scripts.append(item)

    def unique(items):
        found = {}
        for item in items:
            identity = (item.get("path"), item.get("role"), item.get("expected_sha256"))
            found.setdefault(identity, item)
        return list(found.values())

    def named_values(value, name):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == name:
                    yield child
                yield from named_values(child, name)
        elif isinstance(value, list):
            for child in value:
                yield from named_values(child, name)

    selected_input = native.get("source_path")
    selected_hash = native.get("sha256") or native.get("input_sha256") or native.get("output", {}).get("input_sha256")
    selected_plan = provenance.get("selected_plan") or {}
    frozen_input = selected_plan.get("input") or {}
    parent_input = contract.get("parent_input") or {}
    verified_job = (mode == "result" and provenance.get("code_binding") == "frozen_job_verified"
                    and provenance.get("execution_binding") == "verified" and frozen_input.get("path")
                    and frozen_input.get("path") == parent_input.get("path")
                    and frozen_input.get("sha256") == parent_input.get("sha256"))
    frozen_item = None
    if verified_job:
        # The case runner creates case_inputs/baseline.csv only after preflight
        # and freezing. The source/preparation section must end at the released
        # original profile CSV, not at that later derived solver input.
        original_candidates = set()
        for receipt in provenance.get("source_receipts", []):
            if (receipt.get("path") == frozen_input["path"] and receipt.get("original_path")
                    and (receipt.get("expected_sha256") or receipt.get("sha256")) == frozen_input.get("sha256")):
                original_candidates.add(receipt["original_path"])
        for candidate in named_values((provenance.get("plan") or {}).get("requested_plan", {}), "input"):
            if isinstance(candidate, dict) and candidate.get("sha256") == frozen_input.get("sha256") and candidate.get("path"):
                original_candidates.add(candidate["path"])
        selected_input = next(iter(original_candidates)) if len(original_candidates) == 1 else None
        selected_hash = frozen_input.get("sha256")
        frozen_item = artifact(frozen_input["path"], "Später eingefrorene bytegleiche Kopie: Beleg des folgenden GUI-Auftragsschritts", selected_hash,
                               binding="verified_later_frozen_copy", remap=False)
        if selected_input is None:
            limits.append("Eingefrorener Auftragseingang ist gebunden, aber sein originaler freigegebener Profilpfad ist nicht eindeutig dokumentiert; keine baseline.csv als vorgelagerte Datei eingesetzt.")
    if not selected_input:
        # Configured pipelines expose the actual selected reference as evidence;
        # do not search for another profile or consult a default registry input.
        record = next((e for e in evidence if e.get("role") == "Registrierter Modellinput"), {})
        selected_input = record.get("path")
        selected_hash = record.get("expected_sha256") or selected_hash
    input_item = artifact(selected_input, "Freigegebene Profil-CSV vor dem GUI-Auftrag" if verified_job else "Gewählte fertige Modellinput-CSV", selected_hash,
                          binding="configured_input" if mode == "configured" else "recorded_original_profile_input" if verified_job else "native_recorded_input", remap=not verified_job)
    source_documents = [v for v in ((original,) if verified_job else (contract, original)) if isinstance(v, dict) and v]
    source_documents.extend(c["metadata"] for c in provenance.get("source_chain", []) if isinstance(c.get("metadata"), dict) and c.get("integrity") == "matches")
    if not source_documents:
        limits.append("Kein diesem Fall zugeordneter Quellen-/Aufbereitungsvertrag vorhanden; keine Standardquelle eingesetzt.")

    # Show the actual sidecar and its parent files; no claim that this acquisition
    # was invoked by the later optimization run.
    sidecar_roles = {"native_source_contract", "frozen_input_metadata", "parent_input_metadata", "descriptive_input_sidecar", "Registrierter Profil-Quellenvertrag"}
    sidecar_paths = [e for e in evidence if e.get("role") in sidecar_roles]
    later_sidecar_evidence = []
    if verified_job:
        frozen_sidecar = selected_plan.get("source_metadata") or {}
        sidecar_paths = []
        for receipt in provenance.get("source_receipts", []):
            if (receipt.get("path") == frozen_sidecar.get("path") and receipt.get("original_path")
                    and (receipt.get("expected_sha256") or receipt.get("sha256")) == frozen_sidecar.get("sha256")):
                sidecar_paths.append(artifact(receipt["original_path"], "Quellenvertrag zur freigegebenen Profil-CSV", frozen_sidecar["sha256"], binding="recorded_original_profile_sidecar", remap=False))
                later_sidecar_evidence.append(artifact(frozen_sidecar["path"], "Später eingefrorener Profil-Sidecar: Beleg des folgenden GUI-Auftragsschritts", frozen_sidecar["sha256"], binding="verified_later_frozen_copy", remap=False))
    prepared.extend({**e, "binding": e.get("binding", "selected_evidence"), "status": e.get("integrity", e.get("status", "not_checked"))} for e in sidecar_paths)
    for data in source_documents:
        parent = data.get("parent_input") or {}
        if parent.get("path"):
            prepared.append(artifact(parent["path"], "Eingefrorener Ausgangsinput der Falltransformation", parent.get("sha256")))
        dynamic = data.get("dynamic_emission_provenance") or {}
        if dynamic.get("parent_input_file"):
            prepared.append(artifact(dynamic["parent_input_file"], "Profilgleicher Vorgängerinput vor dynamischer Faktorzuordnung", dynamic.get("parent_input_sha256")))
            parent_doc, parent_item = document(dynamic.get("parent_metadata_file"), dynamic.get("parent_metadata_sha256"), role="Vertrag des profilgleichen Vorgängerinputs")
            prepared.append(parent_item)
            script("prepare_eu_dynamic_inputs.py", "release_inputs", "Nur grid_emission_factor durch die registrierte Stundenreihe ersetzen; übrige CSV-Feldstrings beibehalten.", dynamic.get("input_preparation_code_sha256"))
            calculations.append("Dynamischer Anschluss laut gewähltem Vertrag: geänderte Spalten = " + ", ".join(dynamic.get("changed_columns", [])) + "; übrige Feldstrings unverändert = " + str(dynamic.get("other_csv_field_strings_unchanged")))
        factors = data.get("emission_factor_sources") or {}
        for account, factor in factors.items():
            if not isinstance(factor, dict):
                continue
            files = factor.get("source_files") or []
            rows = files.values() if isinstance(files, dict) else files
            for source in rows:
                if isinstance(source, dict):
                    raw.append(artifact(source.get("file") or source.get("path"), "Originaldatei: " + account + " Emissionsfaktor", source.get("sha256"), verify=False,
                                        url=source.get("url") or factor.get("source_url"), detail={k:factor[k] for k in ("source_refs", "reference_year", "spatial_scope", "source_zone", "unit", "interval_semantics", "quality_counts") if k in factor}))
            if not files and factor.get("source_url"):
                raw.append(artifact(None, "Quellenangabe: " + account + " Emissionsfaktor; Originaldateipfad nicht protokolliert", url=factor["source_url"],
                                    detail={k:factor[k] for k in ("source_description", "reference_year", "spatial_scope", "unit") if k in factor}))
        sources = data.get("sources") or {}
        for name, source in sources.items():
            if not isinstance(source, dict):
                continue
            if source.get("source_file"):
                raw.append(artifact(source["source_file"], "Original-/Proxydatei: " + name, source.get("source_file_sha256"), url=source.get("source_url"), verify=False, binding="historical_unproven" if provenance.get("input_metadata_binding") else "selected_contract"))
            elif source.get("url") or source.get("source_url"):
                raw.append(artifact(None, "Originalquelle ohne gespeicherten Rohdateipfad: " + name, url=source.get("url") or source.get("source_url"), binding="historical_unproven"))
        if sources.get("weather"):
            script("prepare_single_site_h2_input.py", "prepare_single_site_h2_input", "Standort, TMY-/Stundenwetter, Preis-/Faktorproxy und Pflichtnachfrage in eine validierte Stunden-CSV überführen.")
            implementation = sources.get("renewable_profiles", {}).get("implementation")
            if implementation:
                script(implementation, "pv_profile_generator_tmy", "Wetter in normierte PV-Ertragsprofile umrechnen; Windpfad im gleichen dokumentierten Modul.")
            axis = data.get("time_axis") or {}
            calculations.append("Historische Wetterbasis: " + str(sources["weather"].get("name")) + "; ausgewählte Jahre " + str(sources["weather"].get("weather_selection_years")) + "; technisches Indexjahr " + str(axis.get("profile_calendar_year")) + "; Zeitzone " + str(axis.get("time_zone")))
            price = sources.get("electricity_price", {})
            if price.get("value_eur_per_kwh_in_source") is not None:
                calculations.append(str(price["value_eur_per_kwh_in_source"]) + " EUR/kWh × 1000 kWh/MWh → " + str(price.get("value_eur_per_mwh_in_model")) + " EUR/MWh; " + str(price.get("temporal_mapping")) + "; historischer Preisproxy, Preisjahr nur soweit im Vertrag belegt.")
            demand = sources.get("h2_demand", {})
            if demand.get("value_kg_h2_per_day") is not None:
                calculations.append("Dokumentierte Lieferannahme: " + str(demand["value_kg_h2_per_day"]) + " kg H₂/Tag; Quelle/Annahme: " + str(demand.get("source")))
        profile = data.get("demand_profile") or {}
        if isinstance(profile, dict) and profile:
            calculations.append("Gewähltes Lieferprofil " + str(profile.get("profile")) + ": " + str(profile.get("normalization", "Normierung nicht protokolliert")) + "; Jahresmenge " + str(profile.get("annual_kg")) + " kg H₂; aktive Lieferstunden " + str(profile.get("active_delivery_hours")) + "; " + str(profile.get("kg_per_active_hour")) + " kg H₂ je aktiver Stunde; Kalender " + str(profile.get("calendar_timezone", data.get("calendar_timezone"))))

    # An explicit selected design supplies preparation/acquisition report paths.
    # A report is displayed as declared provenance, never as this run's command.
    design_value = (native.get("eu_site_configuration") or {}).get("design_path")
    if not design_value:
        design_value = next((e.get("path") for e in evidence if e.get("role") in {"frozen_design", "Ausgewähltes aktuelles Standortdesign"}), None)
    design, design_item = document(design_value, (native.get("eu_site_configuration") or {}).get("design_sha256"), role="Ausgewähltes Standortdesign") if design_value else ({}, {})
    if design_item:
        prepared.append(design_item)
    site_id = context.get("site_id") or native.get("site_id") or (native.get("eu_site_configuration") or {}).get("site_id")
    country = native.get("country_code") or (native.get("eu_site_configuration") or {}).get("country_code")
    design_site = next((s for s in design.get("sites", []) if s.get("site_id") == site_id), {})
    country = country or design_site.get("country_code")
    reports = list(named_values(design, "preparation_report"))
    for value in reports:
        if not isinstance(value, str):
            continue
        report, item = document(value, role="Deklarierter Wetter-/Preis-Aufbereitungsbericht", binding="declared_in_selected_design")
        prepared.append(item)
        site_report = next((s for s in report.get("sites", []) if isinstance(s, dict) and s.get("site_id") == site_id), {}) if isinstance(report.get("sites"), list) else {}
        if not site_report:
            continue
        hashes = report.get("software", {}).get("file_sha256", {})
        script("prepare_eu_historical_data.py", "prepare", "Zeitlich ausgerichtete Wetter-/Preisdateien lesen, PV/Windprofile erzeugen, dokumentierte Preisdeflation anwenden und vorbereitete CSV schreiben.", hashes.get("prepare_eu_historical_data.py"))
        script("calculate_renewable_yield.py", "pv_profile_generator_tmy", "Vorbereitete Strahlungs-/Wetterdaten in das gespeicherte normierte PV-Profil umrechnen; Windprofil im gleichen Modul.", hashes.get("calculate_renewable_yield.py"))
        calculations.append("Wetterzeitbehandlung laut Aufbereitungsbericht: " + str(site_report.get("weather_timing")))
        deflator = report.get("price_deflators", {}).get(country, {})
        if deflator:
            calculations.append("Preisdeflation dieses Landes: " + json.dumps(deflator, ensure_ascii=False, sort_keys=True))
        for name, digest in report.get("output_hashes", {}).items():
            if site_id and str(name).startswith(str(site_id) + "_"):
                prepared.append(artifact(name, "Erzeugte Wetter-/Profil-/Preis-Zwischendatei", digest, base=Path(item["path"]).parent, binding="declared_preparation_output"))
        # Determine national source branch using the selected design's explicit
        # price URL, rather than site/country-specific coded assumptions.
        price_domain = urlparse(design.get("sources", {}).get(str(country) + "_price", "")).netloc
        deflator_domain = urlparse(design.get("sources", {}).get("national_price_deflator", "")).netloc
        for acquisition_value in named_values(design, "source_acquisition_report"):
            acquisition, acquisition_item = document(acquisition_value, role="Deklarierter Originaldaten-Abrufbericht", binding="declared_in_selected_design")
            prepared.append(acquisition_item)
            if not acquisition:
                continue
            for row in acquisition.get("receipts", []):
                path = str(row.get("file", ""))
                domain = urlparse(row.get("source_url", "")).netloc
                is_weather = site_id and str(site_id) in Path(path).name and "weather" in path.replace("\\", "/").split("/")
                is_price = price_domain and domain == price_domain
                is_deflator = deflator_domain and domain == deflator_domain
                if is_weather or is_price or is_deflator:
                    raw.append(artifact(path, "Rohdatei: " + ("Wetter" if is_weather else "Strompreis" if is_price else "Preisindex"), row.get("sha256"), base=Path(acquisition_item["path"]).parent,
                                        binding="acquisition_receipt_declared_in_selected_design", verify=False, url=row.get("source_url"), detail={"retrieved_utc":row.get("retrieved_utc"), "http_status":row.get("http_status")}))
    if design:
        script("prepare_eu_static_inputs.py", "prepare_static_site_input", "Profilgleiche Pflichtnachfrage und getrennte regulatorische/statische Betriebsfaktoren in freigegebene CSV schreiben; dynamische Fälle ersetzen später nur den Betriebsfaktor.")
        script("eu_demand_profiles.py", "demand_profile", "Lieferfenster aus dem ausgewählten lokalen Kalender normieren; kein Verschieben der Pflichtlieferung durch den Optimierer.")

    # Release ID binding selects exactly one factor receipt; values from another
    # country/profile or today's unrelated release cannot enter this file chain.
    active_factor = next((d.get("emission_factor_sources", {}).get("operational") for d in source_documents if d.get("emission_factor_sources", {}).get("operational", {}).get("release_id")), {}) or {}
    if active_factor:
        registry, _ = document("input_data/h2_dynamic_factor_releases.json", role="Faktorfreigabe-Registry")
        release_ref = registry.get("releases", {}).get(active_factor.get("release_id"), {})
        expected = active_factor.get("release_receipt_sha256")
        if release_ref and expected and release_ref.get("sha256") == expected:
            release, item = document(release_ref.get("receipt"), expected, role="Genau gewählte Faktorfreigabe")
            prepared.append(item)
            if release:
                for key in ("csv", "preparation_report"):
                    record = release.get(key) or {}
                    if record.get("file"):
                        prepared.append(artifact(record["file"], "Erzeugte Faktorreihe" if key == "csv" else "Bericht zur Faktoraufbereitung", record.get("sha256")))
                code = release.get("processing_code") or {}
                if code.get("file"):
                    script(code["file"], "prepare_csvs", "Originale Direct-CSV-Zeilen nach genauem UTC-Intervall und Quellenzone zuordnen; g CO₂e/kWh = kg CO₂e/MWh (Skalierung 1).", code.get("sha256"))
        else:
            limits.append("Faktorfreigabe ist nicht eindeutig durch die im gewählten Quellenvertrag gespeicherte Receipt-Prüfsumme gebunden; kein anderer Release eingesetzt.")

    # Existing literature archives can explain a selected parameter even when
    # the historical sidecar recorded only its bibliographic citation. These
    # are retrospective references, not reconstructed raw-input/execution steps.
    source_material, source_evidence = [], []
    parameter_rows = pipeline.get("parameters") or []
    if not isinstance(parameter_rows, list):
        parameter_rows = []
    review_base = "outputs_h2/eu_case_studies/historical_2024/step19/parameter_consistency_review"
    review_name = review_base + "/PARAMETERKONSISTENZ_2024_BELEGE.json"
    review, review_item = document(review_name, role="Projektinterner historischer Quellenreview; nachträglich zugeordneter Beleg", binding="retrospective_source_evidence")
    manifest_name = review_base + "/source_manifest.json"
    manifest_item = artifact(manifest_name, "Historisches Beschaffungsmanifest des Quellenreviews", binding="retrospective_source_evidence", remap=False)
    manifest_rows = []
    if manifest_item["status"] in {"matches", "observed_unbound"}:
        try:
            manifest_value = json.loads(Path(manifest_item["path"]).read_text(encoding="utf-8-sig"))
            manifest_rows = manifest_value if isinstance(manifest_value, list) else []
        except (ValueError, OSError):
            manifest_item["status"] = "invalid_json"
    recovery_name = "docs/literatur/materialien/pipeline_quellen_wiederfund_20261022/source_recovery.json"
    recovery, recovery_item = document(recovery_name, role="Nachträglicher Wiederfundbeleg; kein Bestandteil des historischen Solverlaufs", binding="retrospective_source_evidence")
    attached_recovery = False
    bibliographic_corpus = json.dumps(source_documents, ensure_ascii=False).lower()
    references = [
        {
            "id":"brandt_supplement", "file":"Brandt2024_supplement.pdf", "source_refs":["Q004"],
            "fields":[r for r in parameter_rows if isinstance(r, dict) and "brandt" in str(r.get("source", "")).lower() and "supplementary tables 2-4" in str(r.get("source", "")).lower()],
            "review_key":"cost_package", "locator":"Supplementary Tables 2–4; PDF-Seiten 15–17, gedruckte Seiten 14–16",
            "extract":review_base + "/Brandt2024_supplement_tables2_4_extracted.txt",
            "extract_role":"Vorhandener Textauszug aus Brandt-Supplement: Tabellen 2–4; kein Original-PDF",
        },
        {
            "id":"irena_finance", "file":"IRENA_WACC_appendix_2023_real2021.pdf", "source_refs":["Q006"],
            "fields":[r for r in parameter_rows if isinstance(r, dict) and "irena" in str(r.get("source", "")).lower() and "appendix" in str(r.get("source", "")).lower() and "2023" in str(r.get("source", ""))],
            "review_key":None, "locator":"Appendix 2023, Figure A1; PDF-Seiten 1–2; reale Nachsteuersätze, Referenzjahr 2021",
            "extract":"outputs_h2/eu_case_studies/historical_2024/step25/discussion_20261004/literature/IRENA_WACC_appendix_2023_real2021.selected.txt",
            "extract_role":"Vorhandener ausgewählter Textauszug aus IRENA-Anhang 2023; kein Original-PDF",
        },
        {
            "id":"regulatory_factor", "file":"EU2023_1185_original_2023.pdf", "source_refs":["Q003"], "fields":[],
            "selected": "2023/1185" in bibliographic_corpus or "2023/1185" in json.dumps(native.get("emission_factor_sources", {}), ensure_ascii=False),
            "review_key":"regulatory_defaults", "locator":"Anhang Teil C, Tabelle A; PDF-Seiten 13–14 und Absatz vor Tabelle A; dokumentierte Fassung 2023",
            "extract":review_base + "/EU2023_1185_original_2023_relevant_extracted.txt",
            "extract_role":"Vorhandener relevanter Textauszug aus Verordnung (EU) 2023/1185; kein Original-PDF",
        },
    ]
    attached_reference = False
    for reference in references:
        if not (reference.get("fields") or reference.get("selected")):
            continue
        record = next((r for r in review.get("sources", []) if isinstance(r, dict) and r.get("file") == reference["file"] and r.get("evidence_usable") is True), {})
        if not record or not record.get("sha256"):
            continue
        manifest_record = next((r for r in manifest_rows if isinstance(r, dict) and r.get("file") == reference["file"] and r.get("evidence_usable") is True), {})
        manifest_agrees = (manifest_record.get("sha256") == record["sha256"] and manifest_record.get("requested_url") == record.get("requested_url"))
        attached_reference = True
        detail = {
            "reference_id":reference["id"], "source_refs":reference["source_refs"], "locator":reference["locator"],
            "association":"Bibliografische Quellenzuordnung aus den ausgewählten Parametern bzw. dem gewählten Faktorenvertrag; keine Ersetzung ihrer Werte.",
            "historical_use":"Kein Nachweis, dass diese Literaturdatei vom historischen Solver gelesen oder diese lokale Dateifassung bei der damaligen Parameterauswahl geprüft wurde.",
            "validation_scope":"Vorhandener projektinterner Quellenreview; keine neue Prüfung sämtlicher Originalwerte, keine empirische Modellvalidierung und keine aktuelle Rechtsprüfung.",
            "selected_parameters":[{k:r.get(k) for k in ("field", "value", "unit", "reference_year", "source", "note")} for r in reference["fields"]],
            "recorded_source_sha256":record["sha256"],
        }
        review_key = reference.get("review_key")
        if review_key:
            detail["recorded_review_scope"] = {k:v for k,v in review.get(review_key, {}).items() if k not in {"values_g_co2e_per_mj_electricity", "values_kg_co2e_per_mwh_electricity"}}
        original_path = review_base + "/primary_sources/" + reference["file"]
        original_item = artifact(original_path, "Archiviertes Original laut historischem Quellenreview: " + reference["file"], record["sha256"],
                                 binding="retrospective_source_evidence", url=record.get("requested_url"), detail={**detail, "material_kind":"external_original"}, remap=False)
        original_item.update(origin_material=True, source_id=reference["id"], historical_execution_claim=False)
        source_material.append(original_item)
        if original_item["status"] == "missing":
            limits.append("Nachträglicher Quellenbeleg " + reference["file"] + ": ursprünglicher PDF-Archivpfad heute nicht vorhanden; Receipt oder Textauszug ersetzt keine Originaldatei. Ein bytegleicher späterer Wiederfund wird gegebenenfalls separat ausgewiesen.")
        receipt_path = original_path + ".receipt.json"
        receipt_file = resolve(receipt_path, remap=False)
        if receipt_file and receipt_file.is_file():
            receipt_item = artifact(receipt_path, "Historischer Abrufbeleg zur Literaturdatei; kein Originalmaterial", binding="retrospective_source_evidence", remap=False,
                                    detail={"reference_id":reference["id"], "recorded_source_sha256":record["sha256"], "limits":"Receipt belegt die protokollierte Beschaffung, nicht die heutige Verfügbarkeit oder wissenschaftliche Eignung der Originaldatei."})
            source_evidence.append(receipt_item)
        extract_path = resolve(reference["extract"], remap=False)
        if extract_path and extract_path.is_file():
            extract_item = artifact(reference["extract"], reference["extract_role"], binding="retrospective_source_evidence",
                                    detail={**detail, "material_kind":"archived_text_extract", "external_source_url":record.get("requested_url"), "limits":"Heute vorhandener Textauszug mit beobachteter Prüfsumme; keine nachgewiesene Bytegleichheit mit dem fehlenden PDF und kein selbständiger historischer Verwendungshinweis."}, remap=False)
            extract_item.update(origin_material=True, source_id=reference["id"], historical_execution_claim=False)
            source_material.append(extract_item)
        for recovered in recovery.get("sources", []):
            if not isinstance(recovered, dict) or recovered.get("file") != reference["file"]:
                continue
            # Neither a new download of a different edition nor a successful
            # HTTP response restores the historical source bytes by itself.
            if (recovered.get("classification") != "historical_bytes_recovered"
                    or recovered.get("original_expected_sha256") != record["sha256"]
                    or recovered.get("actual_sha256") != record["sha256"]
                    or not manifest_agrees
                    or recovered.get("source_url") != record.get("requested_url")
                    or recovered.get("historical_manifest_sha256") != manifest_item.get("sha256")
                    or resolve(recovered.get("historical_manifest"), remap=False) != resolve(manifest_name, remap=False)):
                continue
            recovered_path = resolve(recovered.get("recovered_path"), remap=False)
            if not recovered_path or not recovered_path.is_file() or recovered_path.stat().st_size > 64 * 1024 * 1024:
                continue
            with recovered_path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest != record["sha256"]:
                limits.append("Wiederfund-Datei " + reference["file"] + " stimmt heute nicht mit dem gespeicherten historischen Quellenhash überein; nicht als wiedergefundenes Original verwendet.")
                continue
            recovered_item = artifact(recovered_path, "Nachträglich wiedergefundene bytegleiche Originalfassung: " + reference["file"], record["sha256"],
                                      binding="retrospective_source_evidence", url=record.get("requested_url"), remap=False,
                                      detail={**detail, "material_kind":"recovered_external_original", "retrieved_at_utc":recovered.get("retrieved_at_utc"), "historical_reference_path":original_item["path"], "limits":"Späterer Wiederfund stimmt bytegleich mit dem dokumentierten historischen Quellenhash überein; beweist keine damalige Solververwendung und keine neue fachliche oder rechtliche Aktualitätsprüfung."})
            recovered_item.update(sha256=digest, status="matches", origin_material=True, source_id=reference["id"], historical_execution_claim=False, recovered_original_bytes=True)
            source_material.append(recovered_item)
            if original_item["status"] == "missing" and original_item in source_material:
                source_material.remove(original_item)
                source_evidence.append({**original_item, "role":"Historischer Original-Archivpfad heute fehlend; bytegleicher Wiederfund separat verfügbar"})
            attached_recovery = True
    if attached_reference:
        source_evidence.append(review_item)
    if attached_recovery:
        source_evidence.extend([manifest_item, recovery_item])
    # The Namibia contracts provide source URLs and local proxy catalogs, but no
    # saved PVGIS weather/ECB/GPP original bytes. Its case-study documentation is
    # useful as a project explanation, never upgraded to external raw material.
    if "electricity control board of namibia" in bibliographic_corpus or "globalpetrolprices.com/namibia/" in bibliographic_corpus:
        explanation = artifact("docs/fallstudien/FALLSTUDIE_NAMIBIA.md", "Projektinterne Namibia-Quellen- und Proxyerklärung; keine externe Originaldatei", binding="retrospective_source_evidence", remap=False,
                               detail={"locator":"Abschnitte Preisproxy, Emissionsfaktor, Finanzierung und Grenzen", "limits":"Keine nachträgliche Ergänzung fehlender Rohwetterdateien, Preisbasisjahre oder historischer Codebindung; regionale 11-%-Finanzierungsannahme wird nicht durch EU-WACC ersetzt."})
        if explanation["status"] in {"matches", "observed_unbound"}:
            source_evidence.append(explanation)

    raw, prepared, scripts = unique(raw), unique(prepared), unique(scripts)
    ordering = {"prepare_single_site_h2_input.py":0, "prepare_eu_historical_data.py":0,
                "calculate_renewable_yield.py":1, "eu_demand_profiles.py":2,
                "prepare_eu_static_inputs.py":3, "prepare_electricitymaps_emission_factors.py":4,
                "prepare_eu_dynamic_inputs.py":5}
    scripts.sort(key=lambda s:ordering.get(Path(s["path"]).name,99))
    for item in scripts:
        name = Path(item["path"]).name
        if name == "prepare_eu_historical_data.py":
            item["inputs"] = [a for a in raw if a["role"].startswith("Rohdatei:")]
            item["outputs"] = [a for a in prepared if a["role"] == "Erzeugte Wetter-/Profil-/Preis-Zwischendatei"]
        elif name == "calculate_renewable_yield.py":
            item["inputs"] = [a for a in raw if "Wetter" in a["role"] or "weather" in a["role"]]
            item["outputs"] = [a for a in prepared if a["role"] == "Erzeugte Wetter-/Profil-/Preis-Zwischendatei"] or [input_item]
            item["file_effect"] = "Hilfsfunktion erzeugt Profilspalten im aufrufenden Vorbereitungsskript; kein eigenständiger Dateischreibaufruf behauptet."
        elif name == "prepare_eu_static_inputs.py":
            item["inputs"] = [a for a in prepared if "_profiles_prices_unreleased.csv" in str(a["path"])]
            item["outputs"] = [a for a in prepared if "Profilgleicher Vorgängerinput" in a["role"] or "Vertrag des profilgleichen Vorgängerinputs" in a["role"]]
        elif name == "prepare_electricitymaps_emission_factors.py":
            item["inputs"] = [a for a in raw if a["role"] == "Originaldatei: operational Emissionsfaktor"]
            item["outputs"] = [a for a in prepared if a["role"] in {"Erzeugte Faktorreihe", "Bericht zur Faktoraufbereitung"}]
        elif name == "prepare_eu_dynamic_inputs.py":
            item["inputs"] = [a for a in prepared if a["role"] in {"Profilgleicher Vorgängerinput vor dynamischer Faktorzuordnung", "Erzeugte Faktorreihe"}]
            item["outputs"] = [input_item] if verified_job or not contract.get("parent_input") else [a for a in prepared if a["role"] == "Eingefrorener Ausgangsinput der Falltransformation"]
        elif name == "prepare_single_site_h2_input.py":
            item["inputs"], item["outputs"] = raw, [input_item]
        elif name == "eu_demand_profiles.py":
            item["inputs"] = [design_item] if design_item else []
            item["outputs"] = [a for a in prepared if "Profilgleicher Vorgängerinput" in a["role"]] or [input_item]
            item["file_effect"] = "Hilfsfunktion liefert den ausgewählten Stundenvektor; das Freigabeskript schreibt die CSV."
    if not raw:
        raw.append(artifact(None, "Original-/Rohdatei nicht protokolliert", binding="historical_unproven"))
        limits.append("Konkrete ursprüngliche Rohdateipfade fehlen; aus einem fertigen Input werden keine Rohdaten erfunden.")
    if provenance.get("input_metadata_binding"):
        limits.append("Legacy-Sidecar bindet den gespeicherten Inputhash; seine Verwendung und Dateifassung sind im historischen Einzelrunner nicht protokolliert.")
    if not scripts:
        limits.append("Kein belegter Aufbereitungsskriptpfad aus dem ausgewählten Vertrag ableitbar.")
    limits.extend(["Beschaffung und Aufbereitung werden beim normalen GUI-Berechnenknopf nicht erneut ausgeführt; hier vorhandene Dateien werden wiederverwendet.",
                   "Ein Dateihash bestätigt Integrität, keine wissenschaftliche Quellenprüfung. Nicht geprüfte große Rohdateien bleiben not_checked."])
    columns = [r.get("field") for r in pipeline.get("input_statistics", [])]
    calculations = list(dict.fromkeys(calculations))
    selected_status = "configured" if mode == "configured" else "recorded_input" if input_item["status"] == "matches" else "historical_unproven"
    steps = [
        {"id":"raw_sources", "number":1, "title":"Originalquellen und konkrete Rohdateien", "why":"Wetter, Preise, Faktoren und Lieferannahmen benötigen einen nachvollziehbaren Ursprung, bevor sie Modellwerte werden.",
         "inputs":raw, "scripts":[], "calculations":[], "outputs":raw, "source_material":unique(source_material), "evidence":unique(source_evidence), "next_step":"preparation", "status":"reused" if mode == "result" else "configured", "limits":limits},
        {"id":"preparation", "number":2, "title":"Vorhandene Aufbereitung: Skript → Zwischendatei", "why":"Zeit, Raum, Einheiten und Lieferprofil werden auf denselben stündlichen Inputvertrag gebracht.",
         "inputs":raw, "scripts":scripts, "calculations":calculations, "outputs":[*prepared,input_item], "next_step":"model_input", "status":"reused" if mode == "result" else "configured", "limits":limits},
        {"id":"model_input", "number":3, "title":"Freigegebene Profil-CSV vor dem Auftrag" if verified_job else "Fertige Input-CSV dieses Falls", "why":"Diese vorhandene CSV liefert PV-/Windprofile, Netzpreis, Pflichtnachfrage und gegebenenfalls getrennte Emissionsfaktoren an den nächsten Auftragsschritt. GUI-Aufträge frieren sie anschließend ein; der Fallrunner erzeugt daraus erst später baseline.csv bzw. die Varianten-CSV.",
         "inputs":[input_item,*sidecar_paths], "scripts":[], "calculations":["Gespeicherte Spalten: " + (", ".join(str(c) for c in columns) if columns else "Spaltenbeleg fehlt")],
         "outputs":[input_item], "evidence":([frozen_item] if frozen_item else []) + later_sidecar_evidence, "next_step":"execution", "status":selected_status, "limits":limits},
    ]
    return {"schema_version":"h2-pipeline-file-flow-1", "context_hash":pipeline.get("context_hash"), "mode":mode, "context":context, "steps":steps,
            "solver_calls":0, "read_only":True, "limits":limits}


__all__ = ["build_file_flow"]
