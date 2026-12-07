"""Artificial land budgets and short inputs ONLY; no empirical site results."""
from dataclasses import replace
from copy import deepcopy
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from config_h2 import DEFAULT_CONFIG, Scenario
from h2_battery import BatteryConfig
from h2_land_use import AreaBudget, LandUseConfig, land_use_results, load_land_use
from h2_land_use_validation import check_land_use_export
from opt_hydrogen_functions import optimize_hydrogen_system, HydrogenModelInfeasibleError
from run_single_site_h2 import run_single_site_h2


def artificial_budget(technology, area=2., factor=2.):
    return AreaBudget(True, area, factor, "MWp_DC" if technology == "pv" else "MW_rated",
        "total_pv_site" if technology == "pv" else "total_wind_park", {
            "status": "synthetic_test", "area_source": "Artificial software fixture, no site data",
            "specific_area_source": "Artificial software fixture, no site data",
            "area_reference_year": 2026, "specific_area_reference_year": 2026,
            "geographic_boundary": "Fictitious test areas, no geographic claim",
            "limitations": "Not an empirical or scientific site result",
            "approval_reference": "User Phase A request explicitly permits synthetic tests"})


def artificial_land(pv=None, wind=None):
    return LandUseConfig("synthetic_test", pv or AreaBudget(), wind or AreaBudget(),
                         "separate_areas", "Artificial disjoint test budgets")


def artificial_data(demand=100., variable=False):
    return pd.DataFrame({"timestamp": pd.date_range("2025-01-31 12:00", periods=24, freq="h"),
        "pv_capacity_factor": np.tile([0.,0.,1.,1.,0.,0.],4) if variable else 1.,
        "wind_capacity_factor": .2 if variable else 1.,
        "electricity_price": np.tile([250.,250.,0.,0.,250.,250.],4) if variable else 100.,
        "grid_emission_factor": 300., "h2_demand": demand})


def artificial_battery():
    return BatteryConfig(100,100,.02,.02,13,20,30,.05,.954,.954,.00054,.035,.965,3000,3000,
                         {"source":"Synthetic software test; not scientific input"})


@pytest.mark.parametrize("scenario", list(Scenario))
@pytest.mark.parametrize("battery", [False,True])
def test_disabled_matches_captured_pre_extension_model(scenario,battery):
    legacy=json.loads((Path(__file__).parent/'fixtures/land_use_legacy_synthetic.json').read_text())
    expected=legacy['cases'][scenario.value+('_battery' if battery else '')]
    # Even an inactive, populated zero-area budget must not constrain the solve.
    land=artificial_land(replace(artificial_budget('pv',area=0),enabled=False),
                         replace(artificial_budget('wind',area=0),enabled=False))
    config=replace(DEFAULT_CONFIG,scenario=scenario,land_use=land,battery=artificial_battery() if battery else None)
    result=optimize_hydrogen_system(artificial_data(variable=True),config=config,solver_backend='scipy_highs')
    assert result.objective_eur_per_year == pytest.approx(expected['objective'], rel=1e-8)
    assert result.capacities == pytest.approx(expected['capacities'],rel=1e-8,abs=1e-7)
    assert result.annual_costs == pytest.approx(expected['costs'],rel=1e-8,abs=1e-6)
    for column,values in expected['hourly'].items():
        np.testing.assert_allclose(result.hourly_operation[column],values,rtol=1e-8,atol=1e-7)


@pytest.mark.parametrize('technology',['pv','wind'])
@pytest.mark.parametrize('backend',['scipy_highs','gurobi'])
def test_each_budget_limits_only_its_own_technology(technology,backend):
    land=artificial_land(**{technology:artificial_budget(technology,area=0)})
    config=replace(DEFAULT_CONFIG,scenario=Scenario.OFF_GRID,land_use=land)
    result=optimize_hydrogen_system(artificial_data(),config=config,solver_backend=backend)
    other='wind' if technology=='pv' else 'pv'
    assert result.capacities[technology+'_capacity_mw'] == pytest.approx(0,abs=1e-6)
    assert result.capacities[other+'_capacity_mw'] > 0
    assert result.max_electricity_balance_residual_mwh < 1e-6
    assert abs(result.annual_cost_balance_residual_eur_per_year) < .01
    report=land_use_results(land,result.capacities)
    assert report[technology+'_area_binding']
    assert report[technology+'_area_utilization_percent'] is None
    assert report[other+'_used_area_ha'] is None


@pytest.mark.parametrize('scenario',list(Scenario))
@pytest.mark.parametrize('battery',[False,True])
def test_both_solvers_agree_under_active_budgets(scenario,battery):
    land=artificial_land(artificial_budget('pv',area=6),artificial_budget('wind',area=120,factor=4))
    config=replace(DEFAULT_CONFIG,scenario=scenario,land_use=land,battery=artificial_battery() if battery else None)
    results=[optimize_hydrogen_system(artificial_data(variable=True),config=config,solver_backend=solver)
             for solver in ('scipy_highs','gurobi')]
    assert results[0].objective_eur_per_year == pytest.approx(results[1].objective_eur_per_year,rel=2e-4)
    for result in results:
        assert result.capacities['pv_capacity_mw'] <= 3+1e-6
        assert result.capacities['wind_capacity_mw'] <= 30+1e-6
        assert result.max_electricity_balance_residual_mwh < 1e-6
        assert result.max_hydrogen_balance_residual_kg < 1e-5
        assert abs(sum(result.annual_costs.values())-result.objective_eur_per_year) < .1


def test_demand_sweep_binding_nonbinding_and_infeasible():
    land=artificial_land(artificial_budget('pv'),artificial_budget('wind'))
    config=replace(DEFAULT_CONFIG,scenario=Scenario.OFF_GRID,land_use=land)
    low=optimize_hydrogen_system(artificial_data(10),config=config,solver_backend='scipy_highs')
    high=optimize_hydrogen_system(artificial_data(30),config=config,solver_backend='scipy_highs')
    assert not land_use_results(land,low.capacities)['pv_area_binding']
    assert land_use_results(land,high.capacities)['pv_area_binding']
    assert high.capacities['wind_capacity_mw'] > low.capacities['wind_capacity_mw']
    assert high.lcoh_eur_per_kg_h2 > low.lcoh_eur_per_kg_h2
    for backend in ('scipy_highs','gurobi'):
        with pytest.raises(HydrogenModelInfeasibleError):
            optimize_hydrogen_system(artificial_data(100),config=config,solver_backend=backend)


def test_unlimited_grid_can_keep_lcoh_constant_with_zero_renewable_area():
    config=replace(DEFAULT_CONFIG,land_use=artificial_land(artificial_budget('pv',0),artificial_budget('wind',0)))
    a,b=[optimize_hydrogen_system(artificial_data(demand),config=config,solver_backend='scipy_highs')
         for demand in (100,200)]
    assert a.lcoh_eur_per_kg_h2 == pytest.approx(b.lcoh_eur_per_kg_h2)
    assert b.hourly_operation.grid_import_mwh.sum() == pytest.approx(2*a.hourly_operation.grid_import_mwh.sum())


@pytest.mark.parametrize('change',[{'available_area_ha':None},{'specific_area_ha_per_mw':None},
    {'available_area_ha':-1},{'available_area_ha':float('nan')},{'available_area_ha':True},
    {'specific_area_ha_per_mw':0},{'capacity_basis':'MW_AC'},{'area_basis':'foundation'},
    {'enabled':'true'},{'provenance':{'status':'candidate'}}])
def test_incomplete_unreleased_or_inconsistent_inputs_are_rejected(change):
    with pytest.raises(ValueError):
        artificial_land(replace(artificial_budget('pv'),**change)).validate()


def test_overlap_requires_evidence_and_shared_use_approval():
    land=artificial_land(artificial_budget('pv'),artificial_budget('wind'))
    for change in ({'overlap_policy':'unresolved'},{'overlap_evidence':None},
                   {'overlap_policy':'approved_co_use','overlap_approval_reference':None}):
        with pytest.raises(ValueError): replace(land,**change).validate()


@pytest.mark.parametrize('site_id',['hamburg_moorburg','huelva_la_rabida'])
@pytest.mark.parametrize('battery',[False,True])
def test_eu_loader_reads_independent_site_budget(tmp_path,site_id,battery):
    from eu_site_configuration import load_eu_site_configuration
    suffix='_battery_dynamic.json' if battery else '_dynamic.json'
    path=Path(__file__).resolve().parents[1]/'input_data'/('h2_eu_case_studies_2023_land'+suffix)
    old=load_eu_site_configuration(site_id,design_path=path)
    assert not old.config.land_use.pv.enabled and not old.config.land_use.wind.enabled
    data=json.loads(path.read_text(encoding='utf-8'))
    for row in data['sites']:
        if row['site_id']==site_id:
            row['land_use']=replace(artificial_land(artificial_budget('pv')),site_id=site_id).metadata()
    changed=tmp_path/'design.json';changed.write_text(json.dumps(data),encoding='utf-8')
    new=load_eu_site_configuration(site_id,design_path=changed)
    assert new.config.land_use.pv.enabled and not new.config.land_use.wind.enabled
    assert new.metadata['land_use']==new.config.land_use.metadata()
    assert old.config.technologies==new.config.technologies and old.config.battery==new.config.battery
    other='huelva_la_rabida' if site_id=='hamburg_moorburg' else 'hamburg_moorburg'
    assert not load_eu_site_configuration(other,design_path=changed).config.land_use.pv.enabled
    with pytest.raises(ValueError): load_land_use(new.metadata['land_use'],site_id=other)
    # Selecting a disabled design must not silently discard an active API budget.
    with pytest.raises(ValueError,match='land budgets'):
        load_eu_site_configuration(site_id,design_path=path,base_config=new.config)


def test_exports_and_independent_validator_detect_tampering(tmp_path):
    from run_h2_scenarios import run_h2_scenarios
    from validate_h2_results import validate_h2_results
    input_path=tmp_path/'input.csv';artificial_data().to_csv(input_path,index=False)
    config=replace(DEFAULT_CONFIG,land_use=artificial_land(artificial_budget('pv'),artificial_budget('wind',100)))
    runs=run_h2_scenarios(input_path,tmp_path/'runs',config=config,include_off_grid=True,solver_backend='scipy_highs')
    assert validate_h2_results(runs.output_directory,expected_hours=24).all_checks_passed
    first=next(iter(runs.scenario_runs.values()))
    summary=pd.read_csv(first.summary_path).iloc[0]
    meta=json.loads(first.metadata_path.read_text(encoding='utf-8'))
    assert summary['land_use_status']=='synthetic_test'
    for key,value in [('pv_used_area_ha',99),('pv_available_area_ha',99),('pv_area_binding',False),
                      ('pv_capacity_mw',99),('land_use_status','user_approved')]:
        changed=summary.copy();changed[key]=value
        assert not all(row[3] for row in check_land_use_export(changed,meta))
    for path,value in [(('pv','specific_area_ha_per_mw'),9),(('pv','enabled'),False),
                       (('pv','capacity_basis'),'MW_AC')]:
        changed=deepcopy(meta);changed['land_use'][path[0]][path[1]]=value
        assert not all(row[3] for row in check_land_use_export(summary,changed))
    changed=deepcopy(meta);changed.pop('land_use')
    assert not all(row[3] for row in check_land_use_export(summary,changed))


def test_infeasible_receipt_does_not_invent_results_or_overwrite(tmp_path):
    source=tmp_path/'input.csv';artificial_data().to_csv(source,index=False)
    config=replace(DEFAULT_CONFIG,land_use=artificial_land(artificial_budget('pv',0),artificial_budget('wind',0)))
    target=tmp_path/'infeasible'
    with pytest.raises(HydrogenModelInfeasibleError):
        run_single_site_h2(source,target,config=config,scenario=Scenario.OFF_GRID,solver_backend='scipy_highs')
    receipt=target/'infeasibility.json';before=receipt.read_bytes()
    assert json.loads(before)['solver_status']=='infeasible'
    assert not (target/'summary.csv').exists()
    with pytest.raises(HydrogenModelInfeasibleError):
        run_single_site_h2(source,target,config=config,scenario=Scenario.OFF_GRID,solver_backend='scipy_highs')
    assert receipt.read_bytes()==before


def test_gui_comparison_and_identity(tmp_path):
    from gui.plotting import land_use_figure
    from gui.analysis_contracts import native_contract_fields
    land=artificial_land(artificial_budget('pv'),artificial_budget('wind',area=8))
    rows=[]
    for label,capacities in [('Hamburg – künstlich',{'pv_capacity_mw':1.,'wind_capacity_mw':2.}),
                              ('Huelva – künstlich',{'pv_capacity_mw':.5,'wind_capacity_mw':3.})]:
        rows.append({'site_label':label,'scenario_id':'S3',**capacities,**land_use_results(land,capacities)})
    frame=pd.DataFrame(rows)
    figure=land_use_figure(frame)
    figure.savefig(tmp_path/'land_comparison_synthetic.png',dpi=110)
    assert len(figure.axes)==2
    assert any('KÜNSTLICHE' in text.get_text() for text in figure.texts)
    plt.close(figure)
    figure=land_use_figure(pd.DataFrame([{'site_label':'Legacy ohne Flächendaten'}]));plt.close(figure)
    meta={'model_parameters':{'x':{'value':1,'unit':'unit','reference_year':2023}},'land_use':land.metadata()}
    one=native_contract_fields(meta,{},tmp_path,tmp_path)
    two=native_contract_fields({**meta,'land_use':LandUseConfig().metadata()},{},tmp_path,tmp_path)
    assert one['__native_configuration_sha256']!=two['__native_configuration_sha256']


def test_active_land_survives_eu_demand_sensitivity_and_source_validation(tmp_path):
    from test_eu_h2_sensitivity import write_source, write_cases, kwargs, validate_case_group
    from run_h2_sensitivity import run_h2_sensitivity
    fixture=write_source(tmp_path/'source','hamburg_moorburg')
    design=json.loads(fixture['design'].read_text(encoding='utf-8'))
    land=replace(artificial_land(artificial_budget('pv',area=12),artificial_budget('wind',area=120)),
                 site_id='hamburg_moorburg')
    design['sites'][0]['land_use']=land.metadata()
    fixture['design'].write_text(json.dumps(design),encoding='utf-8')
    write_cases(fixture['cases'],variants=(('demand_high','h2_demand_multiplier',1.5,'factor'),))
    results=run_h2_sensitivity(fixture['source'],fixture['cases'],tmp_path/'cases',
        scenarios=(Scenario.REFERENCE,Scenario.RED_MONTHLY,Scenario.RED_HOURLY),**kwargs(fixture))
    for case_id in ('baseline','demand_high'):
        assert validate_case_group(results,case_id,tmp_path/'cases/runs'/case_id).all_checks_passed
    metadata_path=next(path for path in (tmp_path/'cases').rglob('run_metadata.json'))
    meta=json.loads(metadata_path.read_text(encoding='utf-8'))
    summary=pd.read_csv(metadata_path.parent/'summary.csv').iloc[0]
    assert meta['land_use']==land.metadata()
    assert all(row[3] for row in check_land_use_export(summary,meta))
    # The native receipt and the saved design must agree, independently of dispatch.
    fixture['design'].write_text('{}',encoding='utf-8')
    assert not all(row[3] for row in check_land_use_export(summary,meta))


def test_gui_job_freezes_land_design_and_modules(tmp_path,monkeypatch):
    from gui import jobs
    from gui.gui_utils import sha256
    import sys
    repo=tmp_path/'synthetic_repo';repo.mkdir()
    source_root=Path(__file__).resolve().parents[1]
    for name in ('h2_land_use.py','h2_land_use_validation.py'):
        (repo/name).write_bytes((source_root/name).read_bytes())
    design=repo/'design.json'
    design.write_text(json.dumps({'land_use':artificial_land(artificial_budget('pv')).metadata()}))
    child={'kind':'single','repo_root':str(repo),'model_python':sys.executable,'optimization_count':1,
           'solver':'scipy-highs','profile_id':'synthetic','code_sha256':{p.name:sha256(p) for p in repo.glob('*.py')},
           'design':{'path':str(design),'sha256':sha256(design)}}
    monkeypatch.setattr(jobs,'preflight_plan',lambda plan:{'ok':True})
    monkeypatch.setattr(jobs,'case_table_rows',lambda plan:[{'case_id':'baseline'}])
    job=jobs.prepare_job(child,tmp_path/'jobs')
    record=json.loads((job/'plan.json').read_text(encoding='utf-8'))
    frozen=Path(record['execution_plans'][0]['design']['path'])
    assert frozen.read_bytes()==design.read_bytes()
    assert (job/'evidence/code/h2_land_use_validation.py').is_file()
    assert not list(job.rglob('summary.csv'))


def test_battery_selection_cannot_silently_change_active_land(tmp_path):
    from types import SimpleNamespace
    from gui.model_adapter import select_battery_design
    root=Path(__file__).resolve().parents[1]
    directory=tmp_path/'input_data';directory.mkdir()
    names=('h2_eu_case_studies_2023_land_dynamic.json','h2_eu_case_studies_2023_land_battery_dynamic.json')
    for name in names: (directory/name).write_bytes((root/'input_data'/name).read_bytes())
    site=SimpleNamespace(design_path=directory/names[0],runner_kind='eu',site_id='hamburg_moorburg',
                         metadata={'design':{'time':{'historical_year':2023}}})
    assert select_battery_design(tmp_path,site,True)==directory/names[1]
    data=json.loads(site.design_path.read_text(encoding='utf-8'))
    data['sites'][0]['land_use']=replace(artificial_land(artificial_budget('pv')),site_id=site.site_id).metadata()
    site.design_path.write_text(json.dumps(data),encoding='utf-8')
    with pytest.raises(ValueError,match='Flächenbudgets'):
        select_battery_design(tmp_path,site,True)
