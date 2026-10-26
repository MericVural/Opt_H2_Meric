"""Read-only scientific pipeline projections. No optimizer, worker or frozen imports.

All values in result mode come from the selected native export. The current
configuration is deliberately a separate constructor. Missing evidence stays missing.
"""
from __future__ import annotations

import ast
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import re
from urllib.parse import unquote

import pandas as pd

from gui.case_study_registry import contained_path, file_sha256, read_json
from gui.pipeline_provenance import build_run_provenance

SCENARIOS = {"reference": "S0", "red_monthly": "S1", "red_hourly": "S2", "off_grid": "S3"}
SCENARIO_TEXT = {
    "reference": "Wirtschaftliche Referenz ohne modellierte zeitliche RED-Korrelation",
    "red_monthly": "Monatliche Mengenkorrelation im gespeicherten Korrelationskalender",
    "red_hourly": "Stündliche Mengenkorrelation je physischer UTC-Stunde",
    "off_grid": "Ohne Netzimport",
}
EDGE_ROWS = [
    ("context", "sources", "Datenübernahme", "Untersuchungsrahmen bestimmt benötigte Quellen"),
    ("sources", "raw_data", "Datenübernahme", "Originaldaten und Quellenvertrag"),
    ("raw_data", "calendar", "Umrechnung", "Zeit-, Raum- und Einheitenzuordnung"),
    ("calendar", "weather_profiles", "Umrechnung", "Wetter wird in normierte Ertragsprofile überführt"),
    ("calendar", "price_conversion", "Umrechnung", "Zeitzuordnung und dokumentierte Geldbasis"),
    ("calendar", "demand", "Umrechnung", "Lieferfenster und Normierung"),
    ("calendar", "emission_inputs", "Datenübernahme", "Faktoren auf dieselben Intervalle binden"),
    ("weather_profiles", "model_inputs", "Datenübernahme", "PV- und Wind-Kapazitätsfaktoren"),
    ("price_conversion", "model_inputs", "Datenübernahme", "Strompreis je Intervall"),
    ("demand", "model_inputs", "Datenübernahme", "Pflichtlieferung je Intervall"),
    ("emission_inputs", "model_inputs", "Datenübernahme", "Getrennte betriebliche und regulatorische Faktoren"),
    ("technology", "financing", "Umrechnung", "CAPEX, Lebensdauer und Finanzierung je Komponente"),
    ("model_inputs", "preflight", "Datenübernahme", "Vorhandene Inputs prüfen; keine neue Wetterbeschaffung"),
    ("financing", "preflight", "Datenübernahme", "Freigegebene Parameter und Quellenbindung"),
    ("preflight", "frozen_job", "Datenübernahme", "Nur GUI-Aufträge: Inputs, Quellen und Code einfrieren"),
    ("frozen_job", "runners", "Datenübernahme", "Gespeicherter CLI-Aufruf bzw. fehlender historischer Nachweis"),
    ("runners", "electricity", "Bilanzbeziehung", "Erzeugung, Direktnutzung, Netz und Prozess"),
    ("runners", "hydrogen", "Bilanzbeziehung", "Elektrolyse, Verdichtung, Speicherung und Lieferung"),
    ("electricity", "battery", "Bilanzbeziehung", "Physisches Laden und Entladen am gemeinsamen Strombus"),
    ("battery", "qualification", "Restriktion", "Separates EE-Herkunftskonto mit Verlusten"),
    ("electricity", "qualification", "Restriktion", "Mengenzuordnung; physischer Import bleibt separat"),
    ("electricity", "objective", "Restriktion", "S1/S2: monatliche bzw. stündliche Mengenbedingung; separates Batteriekonto nur bei aktivierter Batterie"),
    ("hydrogen", "objective", "Restriktion", "Vorgegebene Lieferung und Kapazitätsgrenzen"),
    ("qualification", "objective", "Restriktion", "Szenariospezifische Bedingungen"),
    ("financing", "objective", "Umrechnung", "Annualisierte Kostenkoeffizienten"),
    ("objective", "solver", "Datenübernahme", "Kostenminimum als LP bzw. Batterie-MILP"),
    ("solver", "export", "Datenübernahme", "Native Lösung und Status exportieren"),
    ("export", "operational_emissions", "Ergebnisableitung", "Tatsächlicher Netzbezug × Faktor der Stunde"),
    ("export", "regulatory_emissions", "Ergebnisableitung", "Nicht zugeordnete Mengen × regulatorischer Faktor"),
    ("export", "battery_carbon", "Ergebnisableitung", "Gesamte gespeicherte Zeitreihe vor Ausschnitt fortschreiben"),
    ("export", "validation_kpis", "Ergebnisableitung", "Unabhängiger Bericht und nachvollziehbare Kennzahlen"),
    ("operational_emissions", "validation_kpis", "Ergebnisableitung", "Jahressumme und kg CO₂e je geliefertem kg H₂"),
    ("regulatory_emissions", "validation_kpis", "Ergebnisableitung", "Elektrische Teilbewertung; keine Zertifizierung"),
    ("battery_carbon", "validation_kpis", "Ergebnisableitung", "Zuordnung, keine erneute Addition zu Anlagenemissionen"),
]


def clean(value):
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [clean(v) for v in value]
    if isinstance(value, Path):
        return str(value)
    if hasattr(value, "item"):
        return clean(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def json_bytes(value):
    return json.dumps(clean(value), ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(json_bytes(value)).hexdigest()


def flatten(value, prefix=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from flatten(item, f"{prefix}.{key}" if prefix else str(key))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from flatten(item, f"{prefix}[{i}]")
    else:
        yield prefix, value


def unit_for(key):
    """Only units explicit in field names; unknown fields are never guessed."""
    explicit = {"charge_efficiency":"1", "discharge_efficiency":"1", "standby_loss_per_hour":"1/h",
                "soc_min":"1", "soc_max":"1", "energy_opex_fraction":"1/a", "power_opex_fraction":"1/a",
                "energy_lifetime_years":"a", "power_lifetime_years":"a", "project_lifetime_years":"a",
                "real_wacc_fraction":"Anteil pro Jahr (realer Annuitätszinssatz)",
                "max_energy_mwh":"MWh (Kapazitätsobergrenze)","qualified_initial_inventory_mwh":"MWh (Bestand)",
                "annualization_factor":"1 (Jahresreferenzstunden / modellierte Stunden)"}
    if key in explicit:
        return explicit[key]
    for suffix, unit in (
        ("_eur_per_kg_h2", "EUR/kg H₂ geliefert (Geldbasis siehe Jahresrollen)"),
        ("_kg_co2e_per_mwh", "kg CO₂e/MWh"),
        ("_kg_co2e_per_kg_h2", "kg CO₂e/kg H₂ geliefert"),
        ("_g_co2e_per_mj_h2", "g CO₂e/MJ H₂ (Heizwertbasis aus Vertrag)"),
        ("_g_co2e_per_mj", "g CO₂e/MJ (Basis aus Vertrag)"),
        ("_eur_per_year", "EUR/a (Geldbasis siehe Jahresrollen)"),
        ("_eur_per_mwh", "EUR/MWh (Geldbasis aus Vertrag)"),
        ("_eur_per_mw", "EUR/MW (Geldbasis aus Vertrag)"),
        ("_kg_co2e", "kg CO₂e/a" if key.startswith("annual_") else "kg CO₂e"),
        ("_mwh", "MWh/a" if key.startswith("annual_") else "MWh/Intervall"),
        ("_mw", "MW"), ("_kg", "kg H₂/a" if key.startswith("annual_h2_") else "kg H₂"),
        ("_seconds", "s"), ("_hours", "h"), ("_fraction", "Anteil (0–1)"),
    ):
        if key.endswith(suffix):
            if key == "battery_energy_capacity_mwh":
                return "MWh (nominale Kapazität)"
            if key in {"battery_energy_mwh","battery_qualified_energy_mwh","battery_unknown_origin_energy_mwh","battery_grid_origin_energy_mwh"}:
                return "MWh (Bestand)"
            return unit
    return {"pv_capacity_factor": "MW/MW", "wind_capacity_factor": "MW/MW",
            "electricity_price": "EUR/MWh (Geldbasis aus Vertrag)",
            "grid_emission_factor": "kg CO₂e/MWh",
            "regulatory_grid_emission_factor": "kg CO₂e/MWh",
            "h2_demand": "kg H₂/Intervall", "h2_demand_kg": "kg H₂/Intervall",
            "annualization_factor": "1 (Jahresreferenzstunden / modellierte Stunden)",
            "charge_efficiency":"1", "discharge_efficiency":"1", "standby_loss_per_hour":"1/h",
            "soc_min":"1", "soc_max":"1", "energy_opex_fraction":"1/a", "power_opex_fraction":"1/a",
            "energy_lifetime_years":"a", "power_lifetime_years":"a", "project_lifetime_years":"a",
            "timestamp": "UTC, Intervallbeginn"}.get(key, "nicht im Feldnamen belegt; Metadaten prüfen")


def parameter_rows(metadata):
    rows = []
    for key, value in metadata.get("model_parameters", {}).items():
        if isinstance(value, dict):
            rows.append({"field": key, **value, "origin": "Gespeicherter Laufparameter"})
    battery = metadata.get("battery")
    if isinstance(battery, dict):
        # Battery metadata has an explicit units dictionary in current schema.
        units = battery.get("units", {})
        for key, value in battery.items():
            if isinstance(value, (int, float, str, bool)):
                rows.append({"field": "battery."+key, "value": value,
                             "unit": units.get(key, unit_for(key)),
                             "source": battery.get("provenance", {}),
                             "reference_year": battery.get("provenance", {}).get("price_year") if "capex" in key else None,
                             "origin": "Gespeicherter Batterievertrag"})
    return clean(rows)


def run_year_roles(metadata, summary):
    """Never call site.year_roles here: it may contain today's defaults."""
    raw = metadata.get("input", {})
    eu = raw.get("eu_site_configuration") or {}
    params = metadata.get("model_parameters", {})
    def p(name):
        v = params.get(name, {})
        return v.get("value") if isinstance(v, dict) else None
    roles = {
        "Wetterbasis": eu.get("source_weather_year") or [p("study.weather_start_year"), p("study.weather_end_year")],
        "Technisches Indexjahr": p("study.profile_calendar_year"),
        "Marktpreisjahr": eu.get("source_market_year"),
        "Kosten-Geldbasis": eu.get("wacc", {}).get("cost_price_year") or metadata.get("cost_price_year"),
        "Finanzierungsproxy": eu.get("wacc", {}).get("reference_year"),
        "Batterie-Geldbasis": (metadata.get("battery") or {}).get("provenance", {}).get("price_year"),
        "Betriebsfaktor": raw.get("emission_factor_sources", {}).get("operational", {}).get("reference_year"),
        "Regulatorischer Faktor": raw.get("emission_factor_sources", {}).get("regulatory", {}).get("reference_year"),
        "Ergebnis erstellt (UTC)": metadata.get("created_at_utc"),
    }
    # Explicit monetary parameter notes/year tags remain available per component.
    if roles["Kosten-Geldbasis"] is None:
        years = {v.get("reference_year") for k,v in params.items() if isinstance(v,dict) and "capex" in k and v.get("reference_year")}
        roles["Kosten-Geldbasis"] = sorted(years) or None
    return [{"Rolle": k, "Wert": v, "Beleg": "Ausgewählte native Metadaten; fehlend bleibt unbekannt"} for k,v in roles.items()]


def battery_state(metadata, summary, *, configured=False):
    if "battery" not in metadata:
        return "Batteriestatus historisch nicht ausdrücklich protokolliert"
    if metadata.get("battery") is None:
        return "Batterie deaktiviert"
    if configured:
        return "Batterie als Option konfiguriert; noch kein Ergebnis"
    e, p = summary.get("battery_energy_capacity_mwh"), summary.get("battery_power_capacity_mw")
    if e is None or p is None:
        return "Batterie aktiviert; Größen-/Flussnachweis unvollständig"
    flows = [summary.get("annual_battery_"+k+"_mwh") for k in ("charge", "discharge", "loss")]
    if any(v is None for v in flows):
        return "Batterie aktiviert; Größen-/Flussnachweis unvollständig"
    if float(e) == 0 and float(p) == 0 and all(v is not None and float(v) == 0 for v in flows):
        if str(summary.get("solver_status", "")).lower() == "optimal":
            return "Batterie als Option berücksichtigt, optimale Größe null"
        return "Batterie berücksichtigt, exportierte Größe null; Optimalität nicht belegt"
    return "Batterie aktiviert und dimensioniert"


def artifact(root, path, role, expected=None):
    try:
        selected = contained_path(root, path)
        actual = file_sha256(selected) if selected.is_file() else None
        return {"path": str(selected), "role": role, "sha256": actual, "expected_sha256": expected,
                "integrity": "missing" if actual is None else "matches" if expected and expected==actual else "mismatch" if expected else "fingerprinted_only"}
    except (OSError, ValueError) as exc:
        return {"path": str(path), "role": role, "expected_sha256": expected, "integrity": "unavailable", "reason": str(exc)}


def source_records(root, values):
    """Expose explicit IDs/URLs and exact register excerpts, never certify a source."""
    register = Path(root)/"docs/Quellen.md"
    lines = register.read_text(encoding="utf-8-sig").splitlines() if register.is_file() else []
    entries = []
    for i,line in enumerate(lines,1):
        match = re.match(r"(?:\|\s*\*\*|\*\*)(Q\d{3})\b",line)
        if match:
            entries.append({"id": match[1], "line": i, "text": line,
                            "urls": re.findall(r"https?://[^\s)<>|]+",line)})
    text = json.dumps(clean(values),ensure_ascii=False)
    explicit = set(re.findall(r"\bQ\d{3}\b",text))
    urls = set(re.findall(r"https?://[^\s\"<>]+",text))
    found = []
    for entry in entries:
        matched = [u for u in entry["urls"] if any(u.rstrip("/") == raw.rstrip("/") for raw in urls)]
        dois = set(re.findall(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+",unquote(entry["text"]),re.I))
        selected_dois = set(re.findall(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+",unquote(text),re.I))
        doi_match = {d.rstrip(').,;').casefold() for d in dois} & {d.rstrip(').,;').casefold() for d in selected_dois}
        if entry["id"] in explicit or matched or doi_match:
            found.append({**entry, "binding": "Explizite ID im gewählten Vertrag" if entry["id"] in explicit else "Exakte URL im Quellenregister" if matched else "Identische DOI im Quellenregister",
                          "review": "Dokumentierter Registertext, kein erneuter Originalquellenreview",
                          "register_path": str(register)})
    missing = sorted(explicit - {r["id"] for r in found})
    return {"records": found, "unregistered_ids": missing,
            "unmatched_urls": sorted(u for u in urls if not any(u.rstrip("/") == x.rstrip("/") for e in entries for x in e["urls"])),
            "scope": "Aktuelles Quellenregister als Lesebeleg; keine eingefrorene historische Registerfassung behauptet"}


def _load_catalog():
    path = Path(__file__).with_name("pipeline_catalog.json")
    raw = json.loads(path.read_text(encoding="utf-8"))
    return raw["nodes"] if isinstance(raw,dict) else raw


def catalog_edges():
    path = Path(__file__).with_name("pipeline_catalog.json")
    raw = json.loads(path.read_text(encoding="utf-8"))
    return raw.get("edges",[]) if isinstance(raw,dict) else []


def _match(key, patterns):
    return any(re.search(str(p),key,re.IGNORECASE) for p in patterns)


def code_reference(root, ref, provenance, mode):
    """Resolve display code only. No execution of historical modules."""
    name = ref.get("file", ref.get("path", "")) if isinstance(ref,dict) else str(ref).split(":")[0]
    function = ref.get("function", ref.get("symbol", "")) if isinstance(ref,dict) else ""
    record = next((r for r in provenance.get("code_files",[]) if Path(r.get("path","")).name==Path(name).name), None)
    if mode == "result" and record:
        path = Path(record["path"])
        version = "Eingefrorener Code; Integrität siehe Beleg"
        bound = record.get("integrity") == "matches"
    else:
        try:
            path = contained_path(root, name)
        except ValueError:
            return {"file": name, "function": function, "status": "unavailable"}
        version = "Heutige Implementierungsreferenz; historische Verwendung nicht belegt" if mode=="result" else "Aktueller konfigurierter Modellcode"
        bound = mode=="configured"
    result = {"file": str(path), "function": function, "version": version, "run_bound": bound,
              "sha256": file_sha256(path) if path.is_file() else None,
              "catalog_reference_sha256":ref.get("sha256") if isinstance(ref,dict) else None}
    result["matches_catalog_version"] = bool(result["sha256"] and result["sha256"]==result["catalog_reference_sha256"])
    if path.is_file() and path.suffix == ".py":
        try:
            source = path.read_text(encoding="utf-8-sig")
            tree = ast.parse(source)
            candidates = [n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.name == function]
            if candidates:
                node = candidates[0]
                result.update(line=node.lineno, end_line=node.end_lineno,
                              snippet="\n".join(source.splitlines()[node.lineno-1:node.end_lineno]))
            else:
                result["status"] = "symbol_not_found" if function else "file_reference"
        except (OSError,SyntaxError,UnicodeError) as exc:
            result["status"] = str(exc)
    return result


def _node_status(node_id, mode, metadata, provenance, summary):
    if node_id == "battery_carbon":
        if "battery" not in metadata:
            return "Batterie und CO₂-Konto historisch nicht protokolliert"
        if metadata["battery"] is None:
            return "CO₂-Batteriekonto nicht anwendbar: Batterie deaktiviert"
        if mode == "configured":
            return "CO₂-Konto als nachgelagerte Bewertung vorgesehen; nicht ausgeführt"
        if metadata.get("input",{}).get("emissions_reporting") == "regulatory_only":
            return "Betriebliches CO₂-Konto nicht ausgewertet: nur regulatorische Teilbewertung"
        if not metadata.get("battery_carbon_account"):
            return "Batterie aktiviert; CO₂-Konto nicht protokolliert / Nachweis fehlt"
        return "Gespeichertes separates Batterie-CO₂-Konto; keine zusätzliche Anlagenemission"
    if node_id == "battery":
        return battery_state(metadata, summary, configured=mode=="configured")
    if node_id == "qualification" and metadata.get("scenario") not in {"red_monthly","red_hourly"}:
        return "Keine zeitliche EE-Mengenkorrelation in diesem Szenario"
    if node_id == "qualification" and "battery" not in metadata:
        return "Batterie-Herkunftskonto historisch nicht protokolliert; allgemeine Zeitkorrelation des Szenarios separat"
    if node_id == "qualification" and metadata["battery"] is None:
        return "Batterie-Herkunftskonto deaktiviert; allgemeine Zeitkorrelation des Szenarios bleibt bestehen"
    if mode == "configured":
        return "Vorhandene Eingabe wiederverwenden" if node_id in {"sources","raw_data","calendar","weather_profiles","price_conversion","demand","emission_inputs","model_inputs"} else "Konfigurierter Schritt; nicht ausgeführt"
    if node_id in {"sources","raw_data","weather_profiles","price_conversion","demand","emission_inputs"}:
        return "Für diesen Lauf wiederverwendet; kein erneuter Abruf belegt"
    if node_id in {"preflight","frozen_job"}:
        return "Gespeicherter GUI-Auftrag" if provenance.get("job_id") else "Kein GUI-Auftrag für diesen historischen Pfad belegt"
    if node_id == "solver":
        return str(summary.get("solver_name","unbekannt"))+" · "+str(summary.get("solver_status","unbekannt"))
    if node_id == "validation_kpis":
        return "Gespeicherter Prüfbericht separat; Kennzahlen aus nativen Exporten"
    return "Im gespeicherten Ergebnisweg; Detailbeleg prüfen"


def path_status(node_id, mode, metadata, provenance):
    """Graph evidence state, separate from selection color and solver success."""
    if node_id=='qualification' and metadata.get('scenario') not in {'red_monthly','red_hourly'}:
        return 'inactive'
    if node_id in {'battery','battery_carbon','qualification'}:
        if 'battery' not in metadata:
            return 'unproven'
        if metadata['battery'] is None:
            return 'inactive'
        if node_id=='battery_carbon' and mode=='result':
            if metadata.get('input',{}).get('emissions_reporting')=='regulatory_only':
                return 'inactive'
            if not metadata.get('battery_carbon_account'):
                return 'unproven'
    if node_id=='operational_emissions' and metadata.get('input',{}).get('emissions_reporting')=='regulatory_only':
        return 'inactive'
    if mode=='configured':
        return 'configured'
    if node_id in {'preflight','frozen_job'} and (not provenance.get('job_id') or provenance.get('code_binding')!='frozen_job_verified'):
        return 'unproven'
    if node_id=='runners' and provenance.get('execution_binding') not in {'verified','frozen_job_verified'} and not provenance.get('native_command'):
        return 'unproven'
    if node_id in {'sources','raw_data','weather_profiles','price_conversion','demand','emission_inputs','model_inputs'}:
        return 'reused'
    return 'recorded'


def _build(root, mode, context, metadata, summary, provenance, input_path, evidence):
    evidence = list(evidence)
    evidence.append(artifact(root,Path(root)/'docs/Quellen.md','Aktuelles Quellenregister; keine eingefrorene historische Laufquelle'))
    catalog_path=Path(__file__).with_name('pipeline_catalog.json')
    projection={"catalog_path":str(catalog_path),"catalog_sha256":file_sha256(catalog_path),
                "projection_code_sha256":file_sha256(Path(__file__)),
                "role":"Aktueller lesender Erklärungscode; getrennt von der historischen Modellcodeversion"}
    params = parameter_rows(metadata)
    if mode == "configured":
        for row in params:
            row["origin"] = "Aktuelle Konfiguration; kein ausgeführtes Ergebnis"
    summary_rows = [{"field": k, "value": v, "unit": unit_for(k), "origin": "Natives gespeichertes Ergebnis"} for k,v in summary.items()]
    source_payload = {"input": metadata.get("input",{}), "parameters": params,
                      "source_contract": provenance.get("source_contract"),
                      "input_metadata": provenance.get("input_metadata"), "battery": metadata.get("battery")}
    sources = source_records(root,source_payload)
    inputs = []
    if input_path and Path(input_path).is_file():
        frame = pd.read_csv(input_path)
        for name in frame.columns:
            numeric = pd.to_numeric(frame[name], errors="coerce")
            row = {"field": name, "unit": unit_for(name), "rows": len(frame), "missing": int(frame[name].isna().sum()),
                   "origin": "Ausgewählte gespeicherte Eingabe"}
            if numeric.notna().any() and name != "timestamp":
                row.update(min=float(numeric.min()),max=float(numeric.max()),mean=float(numeric.mean()))
            else:
                row.update(first=str(frame[name].iloc[0]) if len(frame) else None,last=str(frame[name].iloc[-1]) if len(frame) else None)
            inputs.append(row)
    nodes = []
    for template in _load_catalog():
        node = dict(template)
        node_id = node["id"]
        patterns = node.get("key_patterns",node.get("input_fields",[])+node.get("output_fields",[]))
        if isinstance(patterns,dict):
            patterns = [p for values in patterns.values() for p in values]
        selected_params = [r for r in params if _match(r["field"],patterns)]
        selected_results = [r for r in summary_rows if _match(r["field"],patterns)]
        selected_inputs = [r for r in inputs if _match(r["field"],patterns)]
        node.update(status=_node_status(node_id,mode,metadata,provenance,summary), parameters=selected_params,
                    results=selected_results, input_statistics=selected_inputs,
                    metadata_fields=[{"field":k,"value":v} for k,v in flatten(metadata) if _match(k,patterns)],
                    code=[code_reference(root,ref,provenance,mode) for ref in node.get("code_refs",[])])
        node["formula_binding"] = "matches_inspected_reference" if node["code"] and all(c.get("matches_catalog_version") and c.get("run_bound") for c in node["code"]) else "reference_explanation_only_compare_actual_code"
        node['path_status']=path_status(node_id,mode,metadata,provenance)
        nodes.append(node)
    states={n['id']:n['path_status'] for n in nodes}
    edges=[]
    for row in EDGE_ROWS:
        edge=dict(zip(('source','target','relation','meaning'),row))
        pair={states.get(edge['source']),states.get(edge['target'])}
        edge['path_status']=next((s for s in ('inactive','unproven','configured','reused','recorded') if s in pair),'unproven')
        if edge['source']=='electricity' and edge['target']=='objective' and metadata.get('scenario') not in {'red_monthly','red_hourly'}:
            edge['path_status']='inactive'
        edge['evidence_note']={'inactive':'In diesem Fall nicht aktiv; nur strukturelle Referenz',
                               'unproven':'Verwendung bzw. historischer Nachweis offen',
                               'configured':'Konfigurierter Zusammenhang; nicht ausgeführt',
                               'reused':'Vorhandene Eingaben für diesen Lauf wiederverwendet',
                               'recorded':'Im ausgewählten Ergebnis-/Auftragsweg dokumentiert'}[edge['path_status']]
        edges.append(edge)
    result = {"schema_version":"h2-pipeline-1", "mode":mode, "context":context,
              "projection":projection,
              "year_roles":run_year_roles(metadata,summary), "metadata":metadata, "summary":summary,
              "parameters":params, "input_statistics":inputs, "sources":sources,
              "provenance":provenance, "evidence":evidence, "nodes":nodes,
              "edges":edges,
              "input_path":str(input_path) if input_path else None,
              "battery_state":battery_state(metadata,summary,configured=mode=="configured"),
              "scientific_limits":[
                  "Kostenminimum bei vorgegebener H₂-Lieferung, stündliches deterministisches Modell mit perfekter Voraussicht.",
                  "Funktionelle Einheit: 1 kg gasförmiger H₂ am Ausgang des 300-bar-Speichers.",
                  "Modellierte Stromversorgungsteilbedingungen sind kein vollständiger RED-III-/RFNBO-Zertifizierungsnachweis.",
                  "Netzstrombeitrag und Batteriezuordnung sind keine vollständige H₂-LCA; kein zusätzlicher dynamischer CO₂-Preis oder Emissionsgrenzwert.",
                  "Dateihashes, Quellenreview, Implementierung, tatsächliche Verwendung, Solver und unabhängige Prüfung sind getrennte Nachweise.",
                  "Historische Dokumentabschnitte können spätere Batterie-/Emissionsanschlüsse noch als offen bezeichnen. Maßgeblich für Laufwerte sind die ausgewählten gespeicherten Verträge; Widersprüche bleiben sichtbar.",
              ]}
    result["context_hash"] = digest({"mode":mode,"context":context,"metadata":metadata,"evidence":evidence,"projection":projection,"sources":sources})
    return clean(result)


def build_result_pipeline(root, directory, *, identity=None):
    root = Path(root).resolve()
    directory = contained_path(root,directory,must_exist=True)
    metadata = read_json(directory/"run_metadata.json")
    summary_path = directory/"summary.csv"
    frame = pd.read_csv(summary_path) if summary_path.is_file() else pd.DataFrame()
    if len(frame)>1:
        raise ValueError("Einzelner Pipelinefall erwartet genau einen nativen Ergebnisdatensatz.")
    summary = clean(frame.iloc[0].to_dict()) if len(frame) else {}
    if summary.get("scenario") and summary["scenario"] != metadata.get("scenario"):
        raise ValueError("Szenario in Summary und Laufmetadaten widerspricht sich.")
    provenance = build_run_provenance(root,directory,metadata)
    context = {**(identity or {}), "result_directory":str(directory), "execution_id":provenance.get("job_id") or str(directory.relative_to(root)),
               "scenario":metadata.get("scenario"), "metadata_sha256":file_sha256(directory/"run_metadata.json"),
               "schema_version":metadata.get("schema_version"), "selection":"Konkrete native Ablage; keine Vermischung identischer Ausführungen"}
    evidence = list(provenance.get("evidence",[]))
    evidence.extend(artifact(root,directory/name,"Natives Ergebnis: "+name) for name in ("run_metadata.json","summary.csv","hourly_operation.csv","validated_input.csv"))
    pipeline = _build(root,"result",context,metadata,summary,provenance,
                      directory/"validated_input.csv",evidence)
    # Existing validator report is read only; it does not validate today's exports.
    from gui.result_loader import validation_for_result
    pipeline["validation"] = validation_for_result(directory,root)
    pipeline["checks"] = {"artifact_integrity":"Separate Dateibelege, siehe Integritätsspalte",
                          "source_review":"Registertext und Quellvertrag; keine neue Primärquellenprüfung",
                          "implementation":provenance.get("code_binding","missing"),
                          "actual_use":"Native Metadaten und exakt gewählte Ablage",
                          "execution":"Gespeicherte Statusmeldung; keine Prozessaktivität abgeleitet",
                          "solver":{k:summary.get(k) for k in ("solver_name","solver_status","solver_runtime_seconds","optimality_gap_fraction")},
                          "independent_validation":pipeline["validation"].get("status"),
                          "scientific_scope":"Keine empirische Validierung oder Zertifizierungsfreigabe durch Softwaretests"}
    return clean(pipeline)


def build_configured_pipeline(root, site, profile, scenario, *, battery_enabled=False, solver="scipy-highs"):
    """Read the same current config dataclasses as the native runner, without solving."""
    if profile not in site.profiles:
        raise ValueError("Nachfrageprofil ist für diesen Standort nicht registriert.")
    if scenario not in SCENARIOS:
        raise ValueError("Szenario ist nicht im nativen Modell registriert.")
    root = Path(root).resolve()
    from config_h2 import default_model_config, iter_scalar_parameters, with_uniform_real_wacc
    config = default_model_config()
    ref = site.profiles[profile]
    input_metadata = read_json(ref.metadata_path) if ref.metadata_path.is_file() else {}
    eu = None
    design_path = site.design_path
    if site.runner_kind == "eu":
        from gui.model_adapter import select_battery_design
        from eu_site_configuration import load_eu_site_configuration
        design_path = select_battery_design(root,site,battery_enabled)
        selected = load_eu_site_configuration(site.site_id,base_config=config,design_path=design_path)
        config, eu = selected.config, selected.metadata
    elif battery_enabled:
        raise ValueError("Kein freigegebener Batterieanschluss für diese registrierte Legacy-Konfiguration.")
    elif site.uniform_wacc:
        config = with_uniform_real_wacc(config,site.uniform_wacc["value"],source=site.uniform_wacc["source"])
    params = {k:asdict(v) for k,v in iter_scalar_parameters(config)}
    metadata = {"scenario":scenario,"model_parameters":params,"battery":config.battery.metadata() if config.battery else None,
                "input":{**input_metadata,"source_path":str(ref.path),"eu_site_configuration":eu},
                "calendar_scope":{"monthly_correlation_calendar":config.study.temporal_correlation_timezone},
                "software":{"scope":"Aktueller Konfigurationsweg; kein gespeicherter Solverlauf"}}
    evidence = [artifact(root,ref.path,"Registrierter Modellinput"),artifact(root,ref.metadata_path,"Registrierter Profil-Quellenvertrag")]
    if design_path:
        evidence.append(artifact(root,design_path,"Ausgewähltes aktuelles Standortdesign"))
    context = {"study_id":site.study_id,"site_id":site.site_id,"profile":profile,"scenario":scenario,"solver_requested":solver,
               "can_run":site.can_run,"run_limitation":site.run_limitation,"execution_id":None,
               "configuration_status":"Vorhandene Konfiguration; keine Berechnung ausgeführt"}
    provenance = {"source_contract":input_metadata,"input_metadata":input_metadata,"code_binding":"current_configuration_only","code_files":[],"issues":[]}
    pipeline = _build(root,"configured",context,metadata,{},provenance,ref.path,evidence)
    pipeline["validation"] = {"status":"not_run","interpretation":"Konfiguration ist kein optimierter oder unabhängig geprüfter Ergebnisfall."}
    pipeline["checks"] = {"execution":"Nicht ausgeführt","solver":"Nur angefragte Option: "+solver,"independent_validation":"Nicht ausgeführt",
                          "source_review":"Quellenvertrag und aktuelles Register getrennt lesen","artifact_integrity":"Fingerprints aktueller Dateien, keine historische Verwendung"}
    return pipeline


def attach_display_assessment(pipeline, root, site):
    """Explicit existing GUI revaluation, kept separate from native optimization."""
    from gui import result_loader
    policy = result_loader.operational_policy(site)
    if pipeline["mode"]!="result" or not policy:
        raise ValueError("Für diesen Fall ist kein entsprechender GUI-Neubewertungspfad freigegeben.")
    context = {"method":result_loader.DIRECT_METHOD,"study_id":site.study_id,"site_id":site.site_id,
               "release_id":policy.get("release_ids",{}).get(site.site_id)}
    bundle = result_loader.load_result_directory(pipeline["context"]["result_directory"],root,include_hourly=False,emission_context=context)
    row = clean(bundle.summary.iloc[0].to_dict())
    receipt = clean(bundle.provenance.get("operational_assessment",[]))
    assessment = {"kind":"explicit_current_gui_revaluation_of_saved_dispatch","solver_run":False,
                  "native_result_modified":False,"context":context,"receipt":receipt,
                  "values":{k:row.get(k) for k in ("annual_grid_emissions_kg_co2e","operational_emission_intensity_kg_co2e_per_kg_h2")},
                  "status":"Beim Anzeigen mit bestehendem Loader separat bewertet; kein neu optimierter Lauf",
                  "validation_scope":"Der historische Validatorbericht gilt für das ursprüngliche native Ergebnis; diese Bewertung besitzt eigene Quellen-/Rechenbelege."}
    pipeline = json.loads(json_bytes(pipeline))
    pipeline["display_assessment"] = assessment
    pipeline["context_hash"] = digest({"native_context_hash":pipeline["context_hash"],"assessment":assessment})
    for node in pipeline["nodes"]:
        if node["id"]=="operational_emissions":
            node["separate_assessment"] = assessment
            node["status"] = "Native Optimierung und ausdrücklich gewählte spätere GUI-Bewertung getrennt"
    return pipeline


def cost_trace(pipeline):
    """Transparent arithmetic from recorded scalars to native annual costs.

    The upstream original value is deliberately not invented when the scalar
    only records a model value and a literature pointer. No optimization occurs.
    """
    params={r["field"]:r for r in pipeline["parameters"]}
    summary=pipeline["summary"]
    delivered=summary.get("annual_h2_delivered_kg")
    result=[]
    components=[('PV','pv','pv','pv_capacity_mw','capex_eur_per_kw',1000),
                ('Onshore-Wind','wind_onshore','wind','wind_capacity_mw','capex_eur_per_kw',1000),
                ('Elektrolyseur','electrolyzer','electrolyzer','electrolyzer_capacity_mw','capex_eur_per_kw',1000),
                ('Kompressor','compressor','compressor','compressor_capacity_mw','capex_eur_per_kw',1000),
                ('H₂-Speicher','h2_storage','h2_storage','h2_storage_capacity_kg','capex_eur_per_kg_h2',1)]
    for label,tech,cost_prefix,capacity_key,capex_key,scale in components:
        prefix='technologies.'+tech+'.'
        cap=params.get(prefix+capex_key,{})
        rate=params.get(prefix+'real_wacc_fraction',{})
        life=params.get(prefix+'lifetime_years',{})
        capacity=summary.get(capacity_key)
        annual={k:v for k,v in summary.items() if k.startswith(cost_prefix+'_') and k.endswith('_eur_per_year')}
        annual_total=sum(v for v in annual.values() if isinstance(v,(int,float))) if annual else None
        result.append({'Komponente':label,'Modell-CAPEX':cap.get('value'),'Einheit':cap.get('unit'),
                       'Originalwert / Herkunft':cap.get('source') or 'Beleg fehlt',
                       'Originalwertstatus':'Gespeicherter Modellwert; publizierten Originalwert an der Fundstelle gesondert prüfen',
                       'Umrechnung zur Kapazität':'× 1000 kW/MW' if scale==1000 else '× kg H₂',
                       'Geldbasis':cap.get('reference_year'),'Realer Jahreszinssatz':rate.get('value'),
                       'Finanzierungsbezug':rate.get('reference_year'),'Finanzierungsquelle / Annahme':rate.get('source'),
                       'Lebensdauer [a]':life.get('value'),'Installierte Kapazität':capacity,'Kapazitätseinheit':unit_for(capacity_key),
                       'Investition [EUR] (eigene Nachrechnung)':float(cap['value'])*scale*capacity if cap.get('value') is not None and capacity is not None else None,
                       'Native jährliche Kostenpositionen':annual,'Summe [EUR/a]':annual_total,
                       'Beitrag LCOH [EUR/kg geliefert]':annual_total/delivered if annual_total is not None and delivered else None})
    battery=pipeline['metadata'].get('battery')
    if battery:
        for part,capkey,unit in [('energy','battery_energy_capacity_mwh','EUR/MWh'),('power','battery_power_capacity_mw','EUR/MW')]:
            capex=battery.get(part+'_capex_eur_per_mwh' if part=='energy' else part+'_capex_eur_per_mw')
            capacity=summary.get(capkey)
            annual={k:v for k,v in summary.items() if k.startswith('battery_'+part+'_') and k.endswith('_eur_per_year')}
            annual_total=sum(v for v in annual.values() if isinstance(v,(int,float))) if annual else None
            provenance=battery.get('provenance',{})
            result.append({'Komponente':'Batterie '+('Energie' if part=='energy' else 'Leistung'),
                           'Modell-CAPEX':capex,'Einheit':unit,'Originalwert / Herkunft':provenance.get('source'),
                           'Originalwertstatus':'Vorläufig genehmigter Vertrag; vollständige vorgelagerte Kostenherleitung offen',
                           'Umrechnung zur Kapazität':'EUR/MWh × MWh' if part=='energy' else 'EUR/MW × MW',
                           'Geldbasis':provenance.get('price_year'),'Realer Jahreszinssatz':battery.get('real_wacc_fraction'),
                           'Finanzierungsbezug':provenance.get('financing_reference_year'),
                           'Finanzierungsquelle / Annahme':provenance.get('wacc_basis'),
                           'Lebensdauer [a]':battery.get(part+'_lifetime_years'),
                           'Projektlebensdauer [a]':battery.get('project_lifetime_years'),
                           'Annualisierung':'Original calc_crf / rep_annual_int; getrennte Kapital-, Ersatz-/Restwert- und fixe OPEX-Positionen',
                           'Installierte Kapazität':capacity,'Kapazitätseinheit':unit_for(capkey),
                           'Investition [EUR] (eigene Nachrechnung)':capex*capacity if capex is not None and capacity is not None else None,
                           'Native jährliche Kostenpositionen':annual,'Summe [EUR/a]':annual_total,
                           'Beitrag LCOH [EUR/kg geliefert]':annual_total/delivered if annual_total is not None and delivered else None})
    return clean(result)


def hourly_trace(pipeline):
    """Arithmetic trace of saved dispatch; not a new optimization or validator run."""
    directory = pipeline["context"].get("result_directory")
    if not directory:
        return pd.DataFrame(), []
    data = pd.read_csv(Path(directory)/"hourly_operation.csv")
    inputs = pd.read_csv(Path(directory)/"validated_input.csv")
    if "timestamp" not in data or "timestamp" not in inputs:
        raise ValueError("Zeitbindung der nativen Stundenexports fehlt.")
    left = pd.to_datetime(data.timestamp,utc=True,errors="raise")
    right = pd.to_datetime(inputs.timestamp,utc=True,errors="raise")
    if len(left)!=len(right) or left.duplicated().any() or not left.equals(right) or not left.is_monotonic_increasing:
        raise ValueError("Stundenexport und ausgewählter Modellinput haben unterschiedliche Zeitachsen.")
    data["timestamp"] = left
    for column in inputs:
        if column not in data:
            data[column] = inputs[column].to_numpy()
    for source,native in (("grid_emission_factor","grid_emission_factor_kg_co2e_per_mwh"),
                          ("regulatory_grid_emission_factor","regulatory_grid_emission_factor_kg_co2e_per_mwh"),
                          ("electricity_price","electricity_price_eur_per_mwh"),
                          ("h2_demand","h2_demand_kg")):
        if source in data and native in data:
            if not ((pd.to_numeric(data[source],errors="raise")-pd.to_numeric(data[native],errors="raise")).abs() <= 1e-8).all():
                raise ValueError("Natives Stundenfeld widerspricht dem ausgewählten Modellinput: "+native)
    checks = []
    summary = pipeline["summary"]
    factor = summary.get("annualization_factor")
    if "grid_import_mwh" in data and "grid_emission_factor" in data:
        data["pipeline_hourly_grid_emissions_kg_co2e"] = data.grid_import_mwh*data.grid_emission_factor
        if factor is not None:
            annual = float(data.pipeline_hourly_grid_emissions_kg_co2e.sum())*factor
            stored = summary.get("annual_grid_emissions_kg_co2e")
            checks.append({"Größe":"Betriebliche Netzstromemissionen","Nachrechnung":annual,"Gespeichert":stored,
                           "Differenz":annual-stored if stored is not None else None,"Einheit":"kg CO₂e/a"})
    annual_costs = [float(v) for k,v in summary.items() if k.endswith("_eur_per_year") and k not in {"objective_eur_per_year","annual_cost_balance_residual_eur_per_year"} and isinstance(v,(int,float))]
    if annual_costs and summary.get("objective_eur_per_year") is not None:
        calculated = sum(annual_costs)
        checks.append({"Größe":"Summe exportierter Kostenpositionen","Nachrechnung":calculated,"Gespeichert":summary["objective_eur_per_year"],
                       "Differenz":calculated-summary["objective_eur_per_year"],"Einheit":"EUR/a (gespeicherte gemischte Geldbasis ggf. beachten)"})
    delivered = summary.get("annual_h2_delivered_kg")
    if delivered and summary.get("objective_eur_per_year") is not None:
        lcoh = summary["objective_eur_per_year"]/delivered
        checks.append({"Größe":"LCOH = Jahreskosten / gelieferte H₂-Jahresmenge","Nachrechnung":lcoh,"Gespeichert":summary.get("lcoh_eur_per_kg_h2"),
                       "Differenz":lcoh-summary["lcoh_eur_per_kg_h2"] if summary.get("lcoh_eur_per_kg_h2") is not None else None,"Einheit":"EUR/kg H₂ geliefert"})
    return data, clean(checks)
