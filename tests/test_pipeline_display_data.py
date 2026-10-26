"""Display-role classification: real source/execution records and named guards.

Artificial metadata records below are software fixtures only. They do not
represent model inputs, real observations, or new scientific results.
"""
from __future__ import annotations

import copy
import importlib.abc
import os
from pathlib import Path
import sys

import pytest

from gui.pipeline_display_data import KINDS,classify_artifact,categorize_items


ROOT = Path(os.environ.get('H2_PIPELINE_REAL_ROOT',r'C:\Forschungsarbeit\Opt_H2_Meric-h2'))


class RejectSolverImports(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname in {'opt_hydrogen_functions','run_h2_sensitivity','run_h2_scenarios',
                        'run_single_site_h2','validate_h2_results','gurobipy','scipy.optimize'}:
            raise AssertionError('Classification must not import model/runner/solver: '+fullname)
        return None


@pytest.fixture(autouse=True)
def prohibit_solver_and_subprocess(monkeypatch):
    import subprocess
    blocker=RejectSolverImports()
    sys.meta_path.insert(0,blocker)
    def reject(*args,**kwargs):
        raise AssertionError('Classification must not start a process')
    monkeypatch.setattr(subprocess,'run',reject)
    monkeypatch.setattr(subprocess,'Popen',reject)
    yield
    sys.meta_path.remove(blocker)


@pytest.mark.parametrize('item,expected',[
    ({'path':r'C:\project\raw\weather\huelva_la_rabida_era5_2024_padded.json','role':'Rohdatei: Wetter'},'data'),
    ({'path':'outputs_h2/archive/raw/redata/price/spot600_202401.json'},'data'),
    ({'path':'outputs_h2/archive/raw/smard/price/4169_DE_hour_1.json'},'data'),
    ({'path':'outputs_h2/archive/raw/price_basis/eurostat_prc_hicp_ainr_DE_ES_2023_2024.json'},'data'),
    ({'path':'docs/csv_werte_GGC/DE_LU.xlsx','role':'Originaldatei: operational Emissionsfaktor'},'data'),
    ({'path':'docs/Csv_Daten_Elekricitymaps/snapshots_2026-02-10_ES-2024-hourly.csv','role':'Originaldatei: operational Emissionsfaktor'},'data'),
    ({'path':'outputs_h2/prepared/huelva_weather_midpoints.csv','role':'Erzeugte Wetter-/Profil-/Preis-Zwischendatei'},'data'),
    ({'path':'outputs_h2/job/evidence/inputs/D2.csv','role':'Später eingefrorene bytegleiche Kopie: Beleg des folgenden GUI-Auftragsschritts'},'data'),
    ({'path':'outputs_h2/native/scenario_comparison.csv','role':'Vom Prüfbericht gebundene Vergleichs-CSV','binding':'validator_source_comparison'},'data'),
    ({'path':'outputs_h2/native/sensitivity_comparison.csv','role':'Historischer Fallvergleich'},'data'),
    ({'path':'outputs_h2/native/run_metadata.json','role':'Nachträglich exportierter Beleg der technischen Parameter und Kosten'},'evidence'),
    ({'path':'outputs_h2/native/source.metadata.json','role':'Originaldatei'},'evidence'),
    ({'path':'outputs_h2/raw/weather/values.json.receipt.json','role':'Rohdatei: Wetter'},'evidence'),
    ({'path':'outputs_h2/prepared/preparation_report.json','role':'Deklarierter Wetter-/Preis-Aufbereitungsbericht'},'evidence'),
    ({'path':'outputs_h2/native/validation_checks.csv','role':'Gespeicherte Einzelprüfungen'},'evidence'),
    ({'path':'input_data/h2_dynamic_factor_releases.json','role':'Faktorfreigabe-Registry'},'evidence'),
    ({'path':'outputs_h2/job/plan.json','role':'Eingefrorener Auftragsplan'},'evidence'),
    ({'path':'input_data/h2_eu_case_studies_battery_dynamic.json','role':'Ausgewähltes Standortdesign'},'parameter'),
    ({'path':'outputs_h2/job/evidence/design.json','role':'Eingefrorenes Standortdesign'},'parameter'),
    ({'path':'input_data/h2_battery_cost_basis.json','role':'Batterie-Kostenbasis mit Quellenbeleg'},'parameter'),
    ({'path':'outputs_h2/sens/baseline_configuration.json','role':'Eigene Basiskonfiguration'},'parameter'),
    ({'path':'input_data/h2_country_factors.json','role':'Original-/Proxydatei: grid_emission_factor'},'parameter'),
    ({'path':'input_data/gpp_2025_country_pages_numeric.json','role':'Original-/Proxydatei: electricity_price'},'parameter'),
    ({'path':'input_data/technology_costs.xlsx'},'parameter'),
    ({'path':'outputs_h2/job/evidence/cases.csv','role':'Eingefrorene Falltabelle'},'parameter'),
    ({'path':'evidence/code/h2_battery.py','role':'Skript'},'script'),
    ({'path':None,'role':'Historisches Skript','binding':'historical_code_missing'},'script'),
    ({'path':None,'role':'Tatsächlich übergebenes ModelConfig','binding':'in_memory_not_a_file'},'memory'),
    ({'kind':'matplotlib_figure','role':'Aktuelle Grafik'},'memory'),
    ({'path':'input_data/unexplained.json'},'unknown'),
    ({'path':None,'role':'Original-/Rohdatei nicht protokolliert'},'unknown'),
])
def test_software_fixture_declared_role_and_file_type_are_distinguished(item,expected):
    classified=classify_artifact(item)
    assert classified['kind'] == expected
    assert classified['human_label']
    assert classified['human_role']
    assert classified['classification_reason']


def test_software_fixture_classifier_never_opens_or_stats_files(monkeypatch):
    def reject(*args,**kwargs):
        raise AssertionError('Pure artifact classification must not inspect filesystem')
    for name in ['open','read_bytes','read_text','is_file','stat','resolve']:
        monkeypatch.setattr(Path,name,reject)
    raw=classify_artifact({'path':'raw/redata/price/spot600_202401.json','role':'Rohdatei: Strompreis'})
    other=classify_artifact({'path':'unidentified.json'})
    assert raw['kind'] == 'data'
    assert other['kind'] == 'unknown'


def test_software_fixture_grouping_preserves_input_records_status_and_order():
    items=[{'path':'first.csv','role':'Native Datentabelle','status':'missing','sha256':None},
           {'path':'source.metadata.json','role':'Quellenvertrag','status':'mismatch','expected_sha256':'a'},
           {'path':'second.csv','role':'Weitere Daten','status':'matches','detail':{'source_id':'synthetic'}}]
    before=copy.deepcopy(items)
    groups=categorize_items(items)
    assert tuple(groups) == KINDS
    assert [item['path'] for item in groups['data']] == ['first.csv','second.csv']
    assert groups['data'][0]['status'] == 'missing'
    assert groups['evidence'][0]['status'] == 'mismatch'
    assert groups['evidence'][0]['expected_sha256'] == 'a'
    assert items == before
    assert sum(map(len,groups.values())) == len(items)
    assert categorize_items(None) == {kind:[] for kind in KINDS}


@pytest.fixture(scope='module')
def real_records():
    from gui.pipeline_model import build_result_pipeline
    from gui.pipeline_file_flow import build_file_flow
    from gui.pipeline_execution_flow import build_execution_flow
    paths={
        'hamburg':ROOT/'outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a/runs/000_D0/runs/baseline/reference',
        'huelva':ROOT/'outputs_h2/gui_runs/20261019_200910UTC_4d3a15324dc4/runs/000_D0/runs/baseline/reference',
        'namibia':ROOT/'outputs_h2/namibia_case_study/scenarios_wacc11/S0_reference',
    }
    records={}
    for site,directory in paths.items():
        if not (directory/'run_metadata.json').is_file():
            pytest.skip('Actual selected project export unavailable; no fabricated scientific replacement')
        pipeline=build_result_pipeline(ROOT,directory)
        source=build_file_flow(pipeline,ROOT)
        steps=[*source['steps'],*build_execution_flow(pipeline,ROOT)]
        records[site]=[item for step in steps for key in ('inputs','outputs','scripts','parameter_evidence') for item in step.get(key,[])]
    return records


@pytest.mark.parametrize('site',['hamburg','huelva','namibia'])
def test_real_source_and_execution_records_separate_data_parameters_and_technical_evidence(real_records,site):
    items=real_records[site]
    groups=categorize_items(items)
    assert groups['data']
    assert groups['script']
    assert groups['memory']
    assert groups['evidence']
    assert sum(map(len,groups.values())) == len(items)
    # The retrospective run metadata is kept as evidence, not as raw data.
    run_metadata=[row for row in groups['evidence'] if str(row.get('path','')).endswith('run_metadata.json')]
    assert run_metadata
    assert not any(str(row.get('path','')).endswith('run_metadata.json') for row in groups['data'])
    # Ready inputs and native dispatch/summaries remain actual data artifacts.
    assert any(str(row.get('path','')).endswith('hourly_operation.csv') for row in groups['data'])
    assert any(str(row.get('path','')).endswith('summary.csv') for row in groups['data'])
    for row in groups['data']:
        name=str(row.get('path','')).replace('\\','/').rsplit('/',1)[-1]
        assert '.metadata.json' not in name
        assert 'preparation_report' not in name
        assert '.receipt.json' not in name
    if site != 'namibia':
        assert groups['parameter']
        assert any('Standortdesign' in str(row.get('role','')) for row in groups['parameter'])
        raw_json=[row for row in groups['data'] if str(row.get('path','')).endswith('.json') and 'Rohdatei:' in str(row.get('role',''))]
        assert raw_json, 'Actual EU weather/price provider JSON should stay visible as data'
    else:
        parameter_names={str(row.get('path','')).replace('\\','/').rsplit('/',1)[-1] for row in groups['parameter']}
        assert {'gpp_2025_country_pages_numeric.json','h2_country_factors.json'} <= parameter_names


def test_real_huelva_price_raw_json_is_not_a_technical_receipt(real_records):
    groups=categorize_items(real_records['huelva'])
    price=[row for row in groups['data'] if 'spot600_' in str(row.get('path','')) and str(row.get('path','')).endswith('.json')]
    assert price
    assert all(row['human_label'] != 'Quellen- oder technischer Nachweis' for row in price)


def test_real_saved_battery_design_remains_parameter_not_raw_source_or_receipt(real_records):
    groups=categorize_items(real_records['hamburg'])
    designs=[row for row in groups['parameter'] if 'design' in str(row.get('path','')).lower() or 'Standortdesign' in str(row.get('role',''))]
    assert designs
    assert any('Batterie' in str(row.get('role','')) for row in designs)
