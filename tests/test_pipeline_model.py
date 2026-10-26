"""Read-only scientific display acceptance, never an optimization.

Real-project tests use actual registered CSVs, JSON contracts and saved exports.
Tests whose names contain ``software_fixture`` manufacture tiny files only to
exercise software guards; they are never scientific examples or model results.
"""
from __future__ import annotations

import importlib.abc
import json
import os
from pathlib import Path
import sys

import pandas as pd
import pytest

from gui.case_study_registry import load_registry
from gui import pipeline_model as model


ROOT = Path(os.environ.get('H2_PIPELINE_REAL_ROOT', r'C:\Forschungsarbeit\Opt_H2_Meric-h2'))
ZERO_JOB = ROOT/'outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


class RejectSolverImports(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        forbidden = {'opt_hydrogen_functions','run_h2_sensitivity','run_h2_scenarios',
                     'run_single_site_h2','validate_h2_results','gurobipy','scipy.optimize'}
        if fullname in forbidden:
            raise AssertionError('Display test attempted optimizer/runner import: '+fullname)
        return None


@pytest.fixture(autouse=True)
def prohibit_solver_or_worker_calls(monkeypatch):
    """A display test may parse source text, but may not execute native runners."""
    blocker = RejectSolverImports()
    sys.meta_path.insert(0, blocker)
    import subprocess
    def reject(*args, **kwargs):
        raise AssertionError('Pipeline display attempted a subprocess')
    monkeypatch.setattr(subprocess, 'Popen', reject)
    monkeypatch.setattr(subprocess, 'run', reject)
    try:
        yield
    finally:
        sys.meta_path.remove(blocker)


@pytest.fixture(scope='module')
def registry():
    if not (ROOT/'gui/case_studies.json').is_file():
        pytest.skip('Real project unavailable; no manufactured scientific substitute')
    return load_registry(ROOT, ROOT/'gui/case_studies.json')


@pytest.fixture(scope='module')
def zero_directories():
    directories = sorted(p.parent for p in ZERO_JOB.rglob('run_metadata.json')
                         if 'evidence' not in p.relative_to(ZERO_JOB).parts)
    assert len(directories) == 4, 'Real acceptance job must have its four actual native exports'
    return directories


def by_role(pipeline):
    return {row['Rolle']:row['Wert'] for row in pipeline['year_roles']}


def by_field(rows):
    return {row['field']:row for row in rows}


@pytest.mark.parametrize('site_id',['hamburg_moorburg','huelva_la_rabida'])
@pytest.mark.parametrize('profile',['D0','D1','D2'])
@pytest.mark.parametrize('battery_enabled',[False,True])
def test_real_configured_all_eu_registered_profiles_and_battery_states(registry,site_id,profile,battery_enabled):
    site = registry.get_site('eu_2024',site_id)
    ref = site.profiles[profile]
    original = pd.read_csv(ref.path)
    pipeline = model.build_configured_pipeline(ROOT,site,profile,'red_hourly',battery_enabled=battery_enabled)
    assert pipeline['mode'] == 'configured'
    assert pipeline['context']['site_id'] == site_id
    assert pipeline['context']['profile'] == profile
    assert pipeline['context']['execution_id'] is None
    assert pipeline['context']['scenario'] == 'red_hourly'
    assert pipeline['summary'] == {}
    assert all(not n['results'] for n in pipeline['nodes'])
    assert pipeline['validation']['status'] == 'not_run'
    stats = by_field(pipeline['input_statistics'])
    for column in ['pv_capacity_factor','wind_capacity_factor','electricity_price','h2_demand','grid_emission_factor']:
        assert stats[column]['rows'] == len(original)
        assert stats[column]['mean'] == pytest.approx(original[column].mean(),rel=1e-12)
    # Each profile is bound to its own actual file, including D1/D2 zero windows.
    assert Path(pipeline['input_path']) == ref.path
    assert stats['h2_demand']['missing'] == 0
    assert (stats['h2_demand']['min'] == 0) == (profile != 'D0')
    roles = by_role(pipeline)
    assert roles['Wetterbasis'] == 2024
    assert roles['Marktpreisjahr'] == 2024
    assert roles['Kosten-Geldbasis'] == 2023
    assert roles['Finanzierungsproxy'] == 2021
    battery = pipeline['metadata']['battery']
    if battery_enabled:
        design = read(ROOT/'input_data/h2_eu_case_studies_battery_dynamic.json')
        actual = next(row['battery'] for row in design['sites'] if row['site_id'] == site_id)
        assert all(battery[k] == v for k,v in actual.items())
        assert roles['Batterie-Geldbasis'] == actual['provenance']['price_year'] == 2025
        assert 'noch kein Ergebnis' in pipeline['battery_state']
        assert battery['provenance']['wacc_basis'] == 'user_approved_h2_site_rate'
    else:
        assert battery is None
        assert roles['Batterie-Geldbasis'] is None
        assert pipeline['battery_state'] == 'Batterie deaktiviert'


def test_real_namibia_uses_its_tmy_index_and_missing_price_finance_year(registry):
    site = registry.get_site('namibia','namibia')
    pipeline = model.build_configured_pipeline(ROOT,site,'D0','reference',battery_enabled=False)
    params = by_field(pipeline['parameters'])
    assert params['study.weather_start_year']['value'] == 2007
    assert params['study.weather_end_year']['value'] == 2016
    assert params['study.profile_calendar_year']['value'] == 2025
    assert params['technologies.electrolyzer.real_wacc_fraction']['value'] == 0.11
    roles = by_role(pipeline)
    assert roles['Wetterbasis'] == [2007,2016]
    assert roles['Technisches Indexjahr'] == 2025
    assert roles['Marktpreisjahr'] is None
    assert roles['Finanzierungsproxy'] is None
    assert roles['Batterie-Geldbasis'] is None
    # A TMY source is not silently relabelled as EU historical 2024 data.
    assert pipeline['context']['site_id'] == 'namibia'
    assert len(pd.read_csv(pipeline['input_path'])) == 8760


def test_real_namibia_rejects_unsupported_eu_profile_and_battery(registry):
    site = registry.get_site('namibia','namibia')
    with pytest.raises(ValueError,match='Nachfrageprofil'):
        model.build_configured_pipeline(ROOT,site,'D2','reference')
    with pytest.raises(ValueError,match='Batterieanschluss'):
        model.build_configured_pipeline(ROOT,site,'D0','reference',battery_enabled=True)


def test_real_saved_namibia_keeps_archived_wacc_and_year_roles():
    directory = ROOT/'outputs_h2/namibia_case_study/scenarios_wacc11/S0_reference'
    original = read(directory/'run_metadata.json')
    pipeline = model.build_result_pipeline(ROOT,directory)
    assert pipeline['metadata'] == original
    params = by_field(pipeline['parameters'])
    assert params['technologies.electrolyzer.real_wacc_fraction']['value'] == 0.11
    assert params['study.profile_calendar_year']['value'] == 2025
    roles = by_role(pipeline)
    assert roles['Wetterbasis'] == [2007,2016]
    assert roles['Marktpreisjahr'] is None
    assert roles['Finanzierungsproxy'] is None
    assert roles['Kosten-Geldbasis'] in (2023,[2023])
    assert roles['Batterie-Geldbasis'] is None
    assert pipeline['summary']['lcoh_eur_per_kg_h2'] == pd.read_csv(directory/'summary.csv').iloc[0]['lcoh_eur_per_kg_h2']


@pytest.mark.parametrize('scenario',['reference','red_monthly','red_hourly','off_grid'])
def test_real_zero_battery_annual_run_has_its_exact_values_and_trace(zero_directories,scenario):
    directory = next(d for d in zero_directories if read(d/'run_metadata.json')['scenario'] == scenario)
    actual_meta = read(directory/'run_metadata.json')
    actual_summary = pd.read_csv(directory/'summary.csv').iloc[0].to_dict()
    native_hourly = pd.read_csv(directory/'hourly_operation.csv')
    pipeline = model.build_result_pipeline(ROOT,directory)
    assert pipeline['context']['scenario'] == scenario
    assert pipeline['metadata'] == actual_meta
    assert pipeline['summary']['lcoh_eur_per_kg_h2'] == actual_summary['lcoh_eur_per_kg_h2']
    assert pipeline['summary']['h2_storage_capacity_kg'] == actual_summary['h2_storage_capacity_kg']
    assert pipeline['summary']['battery_energy_capacity_mwh'] == 0
    assert pipeline['summary']['battery_power_capacity_mw'] == 0
    assert pipeline['summary']['solver_name'] == 'scipy_highs_milp'
    assert pipeline['summary']['optimality_gap_fraction'] == 0
    assert pipeline['battery_state'] == 'Batterie als Option berücksichtigt, optimale Größe null'
    roles = by_role(pipeline)
    assert roles['Kosten-Geldbasis'] == 2023
    assert roles['Batterie-Geldbasis'] == 2025
    assert roles['Finanzierungsproxy'] == 2021
    data, checks = model.hourly_trace(pipeline)
    assert len(data) == len(native_hourly) == 8784
    for column in ['battery_charge_mwh','battery_discharge_mwh','battery_energy_mwh',
                   'battery_co2_charge_kg_co2e','battery_co2_known_stock_kg_co2e']:
        assert (data[column] == native_hourly[column]).all()
        assert (data[column] == 0).all()
    for row in checks:
        assert row['Gespeichert'] is not None
        assert abs(row['Differenz']) < max(1e-6,abs(row['Gespeichert'])*1e-10), row
    # Hour products use this actual selected input, never a default site factor.
    expected = data.grid_import_mwh*data.grid_emission_factor
    assert (data.pipeline_hourly_grid_emissions_kg_co2e == expected).all()


def make_software_fixture(root, name, *, cost, year, specific_energy):
    """Tiny synthetic serialization guard. It is not an optimization result."""
    directory = root/'outputs_h2'/'software_fixture'/name
    directory.mkdir(parents=True)
    meta = {
        'schema_version':'software-fixture-not-scientific',
        'created_at_utc':f'{year}-01-01T00:00:00+00:00',
        'scenario':'reference','battery':None,
        'model_parameters':{
            'technologies.electrolyzer.specific_electricity_kwh_per_kg_h2':
                {'value':specific_energy,'unit':'kWh/kg_H2','source':'Synthetic software fixture','reference_year':None},
        },
        'input':{'number_of_hours':2},
        'result':{'solver_status':'not_run_software_fixture'},
    }
    (directory/'run_metadata.json').write_text(json.dumps(meta),encoding='utf-8')
    pd.DataFrame([{'scenario':'reference','objective_eur_per_year':cost,
                   'annual_h2_delivered_kg':2,'lcoh_eur_per_kg_h2':cost/2}]).to_csv(directory/'summary.csv',index=False)
    stamps=['2099-01-01T00:00:00Z','2099-01-01T01:00:00Z']
    pd.DataFrame({'timestamp':stamps,'h2_demand':[1,1],
                  'electricity_price':[3,7],'grid_import_mwh':[0,0]}).to_csv(directory/'validated_input.csv',index=False)
    pd.DataFrame({'timestamp':stamps,'h2_demand_kg':[1,1],
                  'grid_import_mwh':[0,0]}).to_csv(directory/'hourly_operation.csv',index=False)
    return directory


def test_software_fixture_no_default_or_other_execution_contamination(tmp_path):
    first = make_software_fixture(tmp_path,'first',cost=11,year=2081,specific_energy=61)
    second = make_software_fixture(tmp_path,'second',cost=37,year=2082,specific_energy=73)
    a = model.build_result_pipeline(tmp_path,first)
    b = model.build_result_pipeline(tmp_path,second)
    again = model.build_result_pipeline(tmp_path,first)
    assert a['context_hash'] != b['context_hash']
    assert a['context_hash'] == again['context_hash']
    assert a['summary']['objective_eur_per_year'] == 11
    assert b['summary']['objective_eur_per_year'] == 37
    field='technologies.electrolyzer.specific_electricity_kwh_per_kg_h2'
    assert by_field(a['parameters'])[field]['value'] == 61
    assert by_field(b['parameters'])[field]['value'] == 73
    assert len(a['parameters']) == len(b['parameters']) == 1
    assert by_role(a)['Marktpreisjahr'] is None
    assert by_role(a)['Finanzierungsproxy'] is None
    assert by_role(a)['Kosten-Geldbasis'] is None
    assert all(not c['run_bound'] for n in a['nodes'] for c in n['code'])
    assert a['provenance']['code_binding'] == 'missing'
    assert not a['sources']['records']
    assert a['metadata']['created_at_utc'].startswith('2081')
    assert b['metadata']['created_at_utc'].startswith('2082')


def test_software_fixture_changed_hour_axis_is_rejected(tmp_path):
    directory = make_software_fixture(tmp_path,'axis_guard',cost=11,year=2081,specific_energy=61)
    pipeline = model.build_result_pipeline(tmp_path,directory)
    hourly = pd.read_csv(directory/'hourly_operation.csv')
    hourly.loc[1,'timestamp']='2099-01-01T02:00:00Z'
    hourly.to_csv(directory/'hourly_operation.csv',index=False)
    with pytest.raises(ValueError,match='Zeitachsen'):
        model.hourly_trace(pipeline)


def test_software_fixture_missing_operational_factor_is_not_zero(tmp_path):
    directory = make_software_fixture(tmp_path,'missing_factor',cost=11,year=2081,specific_energy=61)
    pipeline = model.build_result_pipeline(tmp_path,directory)
    hourly, checks = model.hourly_trace(pipeline)
    assert 'pipeline_hourly_grid_emissions_kg_co2e' not in hourly
    assert all('Netzstromemissionen' not in row['Größe'] for row in checks)


@pytest.mark.parametrize('source,native',[
    ('grid_emission_factor','grid_emission_factor_kg_co2e_per_mwh'),
    ('regulatory_grid_emission_factor','regulatory_grid_emission_factor_kg_co2e_per_mwh'),
    ('electricity_price','electricity_price_eur_per_mwh'),
    ('h2_demand','h2_demand_kg'),
])
def test_software_fixture_input_and_native_field_disagreement_is_explicit(tmp_path,source,native):
    directory = make_software_fixture(tmp_path,'field_disagreement',cost=11,year=2081,specific_energy=61)
    inputs = pd.read_csv(directory/'validated_input.csv')
    hourly = pd.read_csv(directory/'hourly_operation.csv')
    inputs[source] = [3,7]
    hourly[native] = [3,11]
    inputs.to_csv(directory/'validated_input.csv',index=False)
    hourly.to_csv(directory/'hourly_operation.csv',index=False)
    pipeline = model.build_result_pipeline(tmp_path,directory)
    with pytest.raises(ValueError,match='widerspricht'):
        model.hourly_trace(pipeline)


def test_software_fixture_zero_capacity_with_missing_flows_is_incomplete():
    state = model.battery_state({'battery':{'source':'synthetic software fixture'}},
                               {'battery_energy_capacity_mwh':0,'battery_power_capacity_mw':0,'solver_status':'optimal'})
    assert 'unvollständig' in state or 'fehl' in state, state


def test_software_fixture_regex_patterns_retrieve_physical_generation():
    assert model._match('pv_generation_mwh',[r'pv_.*mwh'])
    assert model._match('battery.energy_capex_eur_per_mwh',[r'battery.*capex'])


@pytest.mark.parametrize('field,expected',[
    ('annualization_factor','dimensionslos'),
    ('battery_energy_mwh','MWh'),
    ('battery_qualified_energy_mwh','MWh'),
    ('battery_unknown_origin_energy_mwh','MWh'),
    ('battery_grid_origin_energy_mwh','MWh'),
    ('grid_emission_factor_kg_co2e_per_mwh','kg CO₂e/MWh'),
])
def test_scientific_unit_roles_preserve_dimension_and_stock(field,expected):
    actual = model.unit_for(field)
    if field == 'annualization_factor':
        assert expected in actual or actual == '[1]' or actual.startswith('1'), actual
        assert '⁻¹' not in actual
    elif field.startswith('battery_'):
        assert actual.startswith(expected) and '/Intervall' not in actual, (field,actual)
    else:
        assert actual == expected, (field,actual)


def test_software_fixture_qualification_account_without_battery_is_not_executed():
    state = model._node_status('qualification','result',{'scenario':'red_hourly','battery':None},{},{})
    assert any(word in state.lower() for word in ['deaktiviert','nicht anwendbar','ohne batterie','kein']), state


def test_software_fixture_battery_carbon_absent_is_not_an_executed_account():
    """Status-only synthetic contracts; no physical or scientific results."""
    unknown = model._node_status('battery_carbon','result',{}, {}, {})
    disabled = model._node_status('battery_carbon','result',{'battery':None}, {}, {})
    missing_account = model._node_status('battery_carbon','result',{'battery':{'source':'synthetic software fixture'}}, {}, {})
    regulatory_only = model._node_status('battery_carbon','result',{
        'battery':{'source':'synthetic software fixture'},'input':{'emissions_reporting':'regulatory_only'}}, {}, {})
    assert 'nicht protokolliert' in unknown
    assert 'nicht anwendbar' in disabled
    assert 'nicht protokolliert' in missing_account or 'fehlt' in missing_account
    assert 'nicht ausgewertet' in regulatory_only
    assert len({unknown,disabled,missing_account,regulatory_only}) == 4


def test_software_fixture_historical_unknown_qualification_differs_from_disabled():
    unknown = model._node_status('qualification','result',{'scenario':'red_hourly'}, {}, {})
    disabled = model._node_status('qualification','result',{'scenario':'red_hourly','battery':None}, {}, {})
    assert 'historisch nicht protokolliert' in unknown
    assert 'deaktiviert' not in unknown
    assert 'deaktiviert' in disabled
    assert unknown != disabled


def test_software_fixture_carbon_configured_and_saved_account_are_distinct():
    contract = {'battery':{'source':'synthetic software fixture'}}
    planned = model._node_status('battery_carbon','configured',contract, {}, {})
    saved = model._node_status('battery_carbon','result',{
        **contract,'battery_carbon_account':{'method':'synthetic software status fixture'}}, {}, {})
    assert 'vorgesehen' in planned and 'nicht ausgeführt' in planned
    assert 'Gespeichertes' in saved and 'keine zusätzliche Anlagenemission' in saved
    assert planned != saved


def test_real_battery_parameter_units_keep_money_energy_power_and_annual_rates_distinct():
    design = read(ROOT/'input_data/h2_eu_case_studies_battery_dynamic.json')
    battery = next(row['battery'] for row in design['sites'] if row['site_id'] == 'huelva_la_rabida')
    rows = by_field(model.parameter_rows({'battery':battery}))
    assert rows['battery.energy_capex_eur_per_mwh']['unit'].startswith('EUR/MWh')
    assert rows['battery.power_capex_eur_per_mw']['unit'].startswith('EUR/MW')
    assert not rows['battery.power_capex_eur_per_mw']['unit'].startswith('EUR/MWh')
    for name in ['charge_efficiency','discharge_efficiency','soc_min','soc_max']:
        assert rows['battery.'+name]['unit'] == '1'
    for name in ['energy_opex_fraction','power_opex_fraction']:
        assert rows['battery.'+name]['unit'] == '1/a'
    assert rows['battery.standby_loss_per_hour']['unit'] == '1/h'
    for name in ['energy_lifetime_years','power_lifetime_years','project_lifetime_years']:
        assert rows['battery.'+name]['unit'] == 'a'


def test_catalog_is_presentations_only_and_references_candidate_sources():
    nodes = model._load_catalog()
    assert len(nodes) == 25
    assert len({node['id'] for node in nodes}) == 25
    for node in nodes:
        assert node['values_policy'] == 'selected_evidence_only_no_catalog_defaults'
        for ref in node['source_refs']:
            assert ref['condition'] == 'only_if_selected_evidence_identifies_this_source'
        for formula in node['formulas']:
            assert 'historical use only' in formula['binding']


def test_real_cost_trace_retains_mixed_basis_and_separate_battery_costs(zero_directories):
    pipeline=model.build_result_pipeline(ROOT,zero_directories[0])
    rows=model.cost_trace(pipeline)
    battery=[r for r in rows if r['Komponente'].startswith('Batterie ')]
    assert len(battery)==2
    assert {r['Geldbasis'] for r in battery}=={2025}
    assert {r['Geldbasis'] for r in rows if not r['Komponente'].startswith('Batterie ')}=={2023}
    assert all(r['Summe [EUR/a]']==0 for r in battery)
    total=sum(r['Summe [EUR/a]'] for r in rows)
    summary=pipeline['summary']
    assert total+summary['grid_electricity_eur_per_year']+summary['water_eur_per_year']==pytest.approx(summary['objective_eur_per_year'])


def test_software_fixture_inactive_and_unproven_paths_never_look_executed():
    assert model.path_status('battery','result',{'battery':None},{})=='inactive'
    assert model.path_status('battery','result',{}, {})=='unproven'
    assert model.path_status('battery_carbon','result',{'battery':{}}, {})=='unproven'
    assert model.path_status('frozen_job','result',{}, {})=='unproven'
    assert model.path_status('qualification','result',{'scenario':'reference'}, {})=='inactive'
    assert model.path_status('battery','configured',{'battery':{'synthetic':True}}, {})=='configured'


def test_real_zero_option_retains_model_path_and_s0_has_no_correlation_edge(zero_directories):
    directory=next(p for p in zero_directories if read(p/'run_metadata.json')['scenario']=='reference')
    pipeline=model.build_result_pipeline(ROOT,directory)
    nodes={n['id']:n for n in pipeline['nodes']}
    assert nodes['battery']['path_status']=='recorded'
    assert nodes['qualification']['path_status']=='inactive'
    assert all(e['path_status']=='inactive' for e in pipeline['edges'] if 'qualification' in (e['source'],e['target']))


def test_software_fixture_battery_qualification_path_requires_battery_and_s1_s2():
    for scenario in ['red_monthly','red_hourly']:
        assert model.path_status('qualification','result',{'scenario':scenario,'battery':None},{})=='inactive'
        assert model.path_status('qualification','result',{'scenario':scenario},{})=='unproven'
        assert model.path_status('qualification','configured',{'scenario':scenario,'battery':{'software_fixture':True}},{})=='configured'


def test_real_namibia_s1_keeps_temporal_constraint_separate_from_unproven_battery_account():
    pipeline=model.build_result_pipeline(ROOT,ROOT/'outputs_h2/namibia_case_study/scenarios_wacc11/S1_red_monthly')
    nodes={n['id']:n for n in pipeline['nodes']}
    assert nodes['qualification']['path_status']=='unproven'
    temporal=[e for e in pipeline['edges'] if e['source']=='electricity' and e['target']=='objective']
    assert len(temporal)==1 and temporal[0]['path_status']=='recorded'
