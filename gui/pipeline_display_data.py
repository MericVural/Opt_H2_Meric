"""Pure presentation classification for existing pipeline artifact records.

This module opens no files and imports no model, GUI runtime, or solver. A
classification describes an artifact's display role, never its integrity,
scientific suitability, original format, or actual historical use.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
import re
from typing import Any


KINDS = ('data','parameter','evidence','memory','script','unknown')

_EVIDENCE_NAMES = re.compile(
    r'(?:^|[_\-.])(?:metadata|receipt|receipts|report|manifest|audit|review|verification|'
    r'validation|provenance|contract|registry|digest|hashes|sha256|log)(?:[_\-.]|$)', re.I)
_EVIDENCE_ROLES = re.compile(
    r'quellenvertrag|quellen[- ]?sidecar|profilvertrag|vorgängerinputs.*vertrag|vertrag des|'
    r'batchvertrag|abrufbericht|aufbereitungsbericht|faktoraufbereitung.*bericht|bericht zur|'
    r'prüfbericht|prüfbeleg|einzelprüfungen|bilanzstichproben|nachträglich.*beleg|'
    r'laufparameter.*metadaten|quellenbindungen|freigabe-registry|faktorfreigabe|'
    r'quellenangabe.*nicht protokolliert|originalquelle ohne gespeicherten|'
    r'metadaten|source.contract|source.metadata|source.receipt|source_manifest|'
    r'job_plan|native_command|baseline.*receipt|prüfsumme|hashbeleg', re.I)
_EVIDENCE_BINDINGS = {
    'retrospective_parameter_evidence','stored_report_not_reexecuted','stored_report_output',
    'native_source_contract','frozen_input_metadata','parent_input_metadata',
    'descriptive_input_sidecar','validator_source_comparison',
    'recorded_original_profile_sidecar','native_command','job_plan_digest',
}
_PARAMETER_NAMES = {
    'h2_eu_case_studies.json','h2_eu_case_studies_dynamic.json',
    'h2_eu_case_studies_2023_dynamic.json','h2_eu_case_studies_2023_battery_dynamic.json',
    'h2_eu_case_studies_2023_land_dynamic.json','h2_eu_case_studies_2023_land_battery_dynamic.json',
    'h2_eu_case_studies_battery_dynamic.json','h2_battery_cost_basis.json',
    'h2_country_factors.json','h2_eu_static_factors.json',
    'gpp_2025_country_pages_numeric.json','technology_costs.xlsx',
    'steffenetal2025_wacc_database.csv','h2_sensitivity_cases.csv',
}
_PARAMETER_NAMES_PATTERN = re.compile(
    r'baseline[_-](?:config|configuration)|(?:^|[_-])(?:site[_-])?design(?:[_\-.]|$)|'
    r'(?:^|[_-])(?:battery[_-])?cost[_-](?:basis|parameters)|'
    r'(?:^|[_-])parameter[_-](?:record|snapshot|configuration)', re.I)
_PARAMETER_ROLES = re.compile(
    r'standortdesign|basiskonfiguration|basis-konfiguration|baseline.configuration|'
    r'kostenparameter|parameterdatei|parameterfestlegung|batterie.*kostenbasis|'
    r'investitions.*parameter|finanzierungs.*parameter|finanzierungssätze|'
    r'literatur.*parameter|technologie.*kostenblatt|falltabelle', re.I)
_DATA_ROLES = re.compile(
    r'rohdatei(?:\b|:)|originaldatei(?:\b|:)|original-/rohdatei|'
    r'(?:^|\s)raw(?:\s|$)|provider.*(?:payload|response)|'
    r'stunden-csv|profil-csv|modellinput-csv|fall-stunden-csv|'
    r'profilgleicher vorgängerinput|ausgangsinput der falltransformation|'
    r'erzeugte faktorreihe|wetter-/profil-/preis-zwischendatei|'
    r'stündlicher anlagenbetrieb|kapazitäten, jahreskosten und kennzahlen|'
    r'exportierter validierter stundeninput', re.I)
_RAW_PROVIDER_PATH = re.compile(
    r'/raw/(?:weather|smard|redata|ree|price_basis)/|'
    r'/weather/[^/]*era5[^/]*\.(?:json|jsonl)$|'
    r'/smard/(?:price|[^/]+)/[^/]+\.json$|'
    r'/redata/price/spot\d+_\d+\.json$|'
    r'/ree/generation/[^/]+\.jsonp$|'
    r'/price_basis/eurostat_prc_hicp_[^/]+\.json$', re.I)


def _path_parts(item: Mapping[str,Any]) -> tuple[str,str]:
    # String-only normalization works for Windows paths on every test host.
    path = str(item.get('path') or item.get('file') or item.get('name') or '').replace('\\','/')
    path = path.split('?',1)[0]
    return path,path.rsplit('/',1)[-1].casefold()


def classify_artifact(item: Mapping[str,Any]) -> dict[str,Any]:
    """Return a new enriched record; keep source fields and usage status intact.

    Provider JSON is data only when its declared role or a known native raw
    provider path identifies data. Unknown JSON never becomes data by suffix.
    Source contracts/reports override generic data-file suffixes. An explicit
    parameter design/catalogue is a parameter record, not a raw time series.
    """
    if not isinstance(item,Mapping):
        raise TypeError('Pipeline artifact must be a mapping.')
    result = dict(item)
    path,name = _path_parts(item)
    role = str(item.get('role') or '')
    binding = str(item.get('binding') or '')
    purpose = str(item.get('purpose') or '')
    extension = '.'+name.rsplit('.',1)[-1] if '.' in name else ''

    def finish(kind,label,human_role,reason):
        result.update(kind=kind,human_label=label,human_role=human_role,
                      classification_reason=reason)
        return result

    if binding == 'in_memory_not_a_file' or (not path and item.get('kind') in {
            'in_memory_plot_dataframe','matplotlib_figure','ResultBundle','exact_plot_dataframe',
            'bound_native_table','gui_on_demand_chart','on_demand_download'}):
        return finish('memory','Tabelle oder Ergebnis im Arbeitsspeicher',
                      role or purpose or 'Kein gespeichertes Dateiartefakt',
                      'explicit_in_memory_binding')

    if extension in {'.py','.pyw'} or re.search(r'(?:skript|pythonfunktion|python-funktion)',role,re.I):
        return finish('script','Verarbeitungsskript',purpose or role or 'Vorhandene Codefunktion',
                      'python_path_or_explicit_script_role')

    if name in {'scenario_comparison.csv','sensitivity_comparison.csv'}:
        return finish('data','Gespeicherte Ergebnis-Vergleichstabelle',
                      role or 'Numerische Ergebnisse der tatsächlich gespeicherten Fälle',
                      'native_numeric_comparison_not_the_validator_report')

    # Receipts and descriptive sidecars cannot be promoted to data by a broad
    # "Originaldatei" role or the presence of source-file hashes.
    if (_EVIDENCE_NAMES.search(name) or _EVIDENCE_ROLES.search(role)
            or binding in _EVIDENCE_BINDINGS
            or name == 'h2_dynamic_factor_releases.json'
            or name in {'plan.json','status.json','command.json','job.json','cases.metadata.json'}):
        return finish('evidence','Quellen- oder technischer Nachweis',
                      role or 'Belegt Herkunft, Prüfung oder Ausführung; keine Zeitreihendatei',
                      'explicit_sidecar_report_receipt_or_evidence_role')

    if (name in _PARAMETER_NAMES or _PARAMETER_NAMES_PATTERN.search(name)
            or _PARAMETER_ROLES.search(role)
            or binding in {'baseline_configuration','frozen_design','selected_design'}):
        return finish('parameter','Parameter und Quellenangaben',
                      role or 'Festgelegte Werte, Einheiten und Quellen; ursprüngliches Dateiformat beibehalten',
                      'known_parameter_catalogue_design_or_configuration')

    if not path:
        # A missing data path remains a visible gap, not a fake memory object.
        return finish('unknown','Dateipfad oder Zuordnung fehlt',
                      role or 'Keine konkrete Datei protokolliert',
                      'missing_path_not_a_data_or_memory_claim')

    if _DATA_ROLES.search(role):
        return finish('data','Rohdaten oder aufbereitete Daten',
                      role or 'Werte für den gewählten Datenpfad',
                      'explicit_data_role_preserves_original_format')

    if _RAW_PROVIDER_PATH.search('/'+path.lstrip('/')) and extension in {'.json','.jsonl','.jsonp'}:
        return finish('data','Originale Anbieter-Rohdaten',
                      role or 'Gespeicherte numerische Anbieterantwort; Lesetabelle ist nur eine abgeleitete Ansicht',
                      'known_project_raw_provider_data_path')

    if extension in {'.csv','.tsv','.parquet','.feather'}:
        return finish('data','Gespeicherte Datentabelle',
                      role or 'Tabellenwerte; Einheiten und Herkunft aus dem zugehörigen Vertrag lesen',
                      'tabular_data_format_no_evidence_or_parameter_marker')

    if extension in {'.pdf','.md','.txt','.html','.htm','.bib'}:
        return finish('evidence','Dokument oder Quellenfundstelle',
                      role or 'Dokumentarischer Nachweis; keine Modell-Stundenreihe',
                      'documentary_source_format')

    return finish('unknown','Datei fachlich noch nicht zugeordnet',
                  role or 'Dateiformat und Rolle allein belegen keinen Daten- oder Parameterinhalt',
                  'conservative_unknown_no_json_data_inference')


def categorize_items(items: Iterable[Mapping[str,Any]] | None) -> dict[str,list[dict[str,Any]]]:
    """Stable display groups, without mutating or deduplicating original records."""
    groups = {kind:[] for kind in KINDS}
    for item in items or ():
        classified = classify_artifact(item)
        groups[classified['kind']].append(classified)
    return groups


__all__ = ['KINDS','classify_artifact','categorize_items']
