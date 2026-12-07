"""Phase A extension: exclusively synthetic 24-hour solves and read-only preflights."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from config_h2 import DEFAULT_CONFIG, Scenario
from eu_site_configuration import load_eu_site_configuration
from h2_land_use import (LandUseConfig, apply_manual_limits, validate_manual_limits,
                         land_use_identity, land_use_results, plant_limit_results)
from h2_land_use_validation import check_land_use_export
from opt_hydrogen_functions import optimize_hydrogen_system, HydrogenModelInfeasibleError
from run_single_site_h2 import run_single_site_h2
from test_land_use import artificial_data, artificial_battery, artificial_land, artificial_budget

ROOT = Path(__file__).resolve().parents[1]
SITES = ('hamburg_moorburg','huelva_la_rabida')


def manual_spec(**changes):
    spec = dict(schema_version='manual-plant-limits-1', max_pv_area_ha=None, max_wind_area_ha=None,
        max_pv_capacity_mw=None, max_wind_capacity_mw=None, pv_specific_area_ha_per_mw=None,
        wind_specific_area_ha_per_mw=None, fixed_pem_capacity_mw=8., comparison_kind='standardized_scenario',
        geographic_scope='industrial_sites_only', assumption_reference='Artificial software fixture; no empirical site values',
        overlap_policy='unresolved',overlap_evidence=None)
    spec.update(changes)
    return spec


@pytest.mark.parametrize('backend',['gurobi','scipy_highs'])
@pytest.mark.parametrize('demand',[10.,40.,100.])
def test_fixed_pem_and_full_annual_costs_at_every_demand(backend,demand):
    config=replace(DEFAULT_CONFIG,land_use=LandUseConfig(max_pv_capacity_mw=0.,max_wind_capacity_mw=0.,fixed_pem_capacity_mw=8.))
    data=artificial_data(demand); data['h2_demand']=np.r_[np.zeros(12),np.full(12,2*demand)]
    result=optimize_hydrogen_system(data,config=config,solver_backend=backend)
    assert result.capacities['electrolyzer_capacity_mw']==pytest.approx(8.)
    p=config.technologies.electrolyzer
    r,n=p.real_wacc_fraction.value,p.lifetime_years.value
    expected=8*p.capex_eur_per_mw*r/(1-(1+r)**(-n))
    assert result.annual_costs['electrolyzer_annualized_capex_eur_per_year']==pytest.approx(expected)
    assert result.annual_costs['electrolyzer_fixed_opex_eur_per_year']==pytest.approx(8*p.fixed_opex_eur_per_mw_year)
    energy=result.hourly_operation.electrolyzer_electricity_mwh
    assert energy.min()>=-1e-7 and energy.max()<=8+1e-7
    assert result.annual_h2_delivered_kg==pytest.approx(demand*config.study.annual_hours.value)


@pytest.mark.parametrize('tech',['pv','wind'])
@pytest.mark.parametrize('backend',['gurobi','scipy_highs'])
@pytest.mark.parametrize('area_limit,capacity_limit,expected',[(None,2.,2.),(6.,None,3.),(6.,2.,2.),(2.,3.,1.),(None,0.,0.)])
def test_independent_limits_and_stricter_bound(tech,backend,area_limit,capacity_limit,expected):
    other='wind' if tech=='pv' else 'pv'
    land=artificial_land(**({tech:artificial_budget(tech,area_limit,2.)} if area_limit is not None else {}))
    land=replace(land,**{f'max_{tech}_capacity_mw':capacity_limit,f'max_{other}_capacity_mw':0.,'fixed_pem_capacity_mw':8.})
    result=optimize_hydrogen_system(artificial_data(),config=replace(DEFAULT_CONFIG,land_use=land),solver_backend=backend)
    assert result.capacities[f'{tech}_capacity_mw']==pytest.approx(expected,abs=1e-6)
    report=plant_limit_results(land,result.capacities,result.hourly_operation,result.annualization_factor,result.annual_hours)
    assert report[f'{tech}_effective_capacity_limit_mw']==expected
    if expected==0: assert report[f'{tech}_effective_limit_utilization_percent'] is None


@pytest.mark.parametrize('scenario',list(Scenario))
@pytest.mark.parametrize('battery',[False,True])
def test_both_solvers_all_scenarios_and_battery(scenario,battery):
    land=replace(artificial_land(artificial_budget('pv',30.,1.),artificial_budget('wind',120.,4.)),
                 max_pv_capacity_mw=20.,max_wind_capacity_mw=20.,fixed_pem_capacity_mw=8.)
    config=replace(DEFAULT_CONFIG,scenario=scenario,land_use=land,battery=artificial_battery() if battery else None)
    results=[optimize_hydrogen_system(artificial_data(50.,variable=True),config=config,solver_backend=b) for b in ('scipy_highs','gurobi')]
    assert results[0].objective_eur_per_year==pytest.approx(results[1].objective_eur_per_year,rel=2e-4)
    for result in results:
        assert result.capacities['electrolyzer_capacity_mw']==pytest.approx(8.)
        assert result.capacities['pv_capacity_mw']<=20.+1e-6
        assert result.capacities['wind_capacity_mw']<=20.+1e-6
        assert abs(sum(result.annual_costs.values())-result.objective_eur_per_year)<.1


@pytest.mark.parametrize('backend',['gurobi','scipy_highs'])
@pytest.mark.parametrize('fixed',[0.,1.])
@pytest.mark.parametrize('battery',[False,True])
def test_unserved_demand_is_infeasible_even_with_unlimited_grid(backend,fixed,battery):
    config=replace(DEFAULT_CONFIG,land_use=LandUseConfig(fixed_pem_capacity_mw=fixed),
                   battery=artificial_battery() if battery else None)
    with pytest.raises(HydrogenModelInfeasibleError):
        optimize_hydrogen_system(artificial_data(100),config=config,solver_backend=backend)


@pytest.mark.parametrize('field',['max_pv_capacity_mw','max_wind_capacity_mw','fixed_pem_capacity_mw'])
@pytest.mark.parametrize('value',[-1,float('nan'),float('inf'),True,'2'])
def test_bad_capacity_config_is_rejected(field,value):
    with pytest.raises(ValueError): replace(LandUseConfig(),**{field:value}).validate()


@pytest.mark.parametrize('change',[
    {'fixed_pem_capacity_mw':None},{'max_pv_area_ha':1.},
    {'max_wind_area_ha':0.,'wind_specific_area_ha_per_mw':0.},
    {'max_pv_area_ha':-1.},{'max_wind_area_ha':float('inf')},
    {'comparison_kind':'verified_local_availability'}, {'assumption_reference':''},
    {'max_pv_area_ha':1.,'pv_specific_area_ha_per_mw':1.,'max_wind_area_ha':1.,'wind_specific_area_ha_per_mw':1.}])
def test_invalid_manual_contract(change):
    with pytest.raises(ValueError): validate_manual_limits(manual_spec(**change))


@pytest.mark.parametrize('battery',[False,True])
def test_common_site_inputs_preserve_all_other_parameters_and_sources(battery):
    suffix='_battery_dynamic.json' if battery else '_dynamic.json'
    path=ROOT/'input_data'/('h2_eu_case_studies_2023_land'+suffix)
    before=path.read_bytes()
    spec=manual_spec(max_pv_area_ha=4.,pv_specific_area_ha_per_mw=2.,max_pv_capacity_mw=1.,
        max_wind_area_ha=40.,wind_specific_area_ha_per_mw=4.,max_wind_capacity_mw=6.,
        overlap_policy='separate_areas',overlap_evidence='Synthetic disjoint areas')
    selected=[]
    for site in SITES:
        old=load_eu_site_configuration(site,design_path=path).config
        new=load_eu_site_configuration(site,design_path=path,manual_limits=spec).config
        assert replace(new,land_use=old.land_use)==old
        assert new.land_use.fixed_pem_capacity_mw==8.
        assert new.land_use.pv.available_area_ha==4.
        assert new.land_use.wind.available_area_ha==40.
        assert new.land_use.manual_comparison==spec
        selected.append(new)
    assert selected[0].technologies.electrolyzer.real_wacc_fraction.value==.033
    assert selected[1].technologies.electrolyzer.real_wacc_fraction.value==.0535
    assert path.read_bytes()==before


def test_contradictory_other_site_is_rejected(tmp_path):
    source=ROOT/'input_data/h2_eu_case_studies_2023_land_dynamic.json'
    design=json.loads(source.read_text())
    design['sites'][1]['land_use']['fixed_pem_capacity_mw']=9.
    target=tmp_path/'design.json';target.write_text(json.dumps(design))
    with pytest.raises(ValueError,match='contradicts'):
        load_eu_site_configuration(SITES[0],design_path=target,manual_limits=manual_spec())


def test_disabled_legacy_identity_and_dispatch_zero():
    assert land_use_identity({'land_use':LandUseConfig().metadata()}) is None
    assert land_use_identity({'land_use':LandUseConfig(fixed_pem_capacity_mw=0.).metadata()}) is not None
    data=artificial_data(10.);data.loc[0,'h2_demand']=0.;data.loc[0,'electricity_price']=10000.
    # A fixed asset may stop in an expensive hour and still carries annual costs.
    result=optimize_hydrogen_system(data,config=replace(DEFAULT_CONFIG,land_use=LandUseConfig(
        fixed_pem_capacity_mw=8.,max_pv_capacity_mw=0.,max_wind_capacity_mw=0.)),solver_backend='scipy_highs')
    assert result.hourly_operation.electrolyzer_electricity_mwh.iloc[0]==pytest.approx(0.)
    assert result.annual_costs['electrolyzer_fixed_opex_eur_per_year']>0


@pytest.mark.parametrize('site_id',SITES)
@pytest.mark.parametrize('with_areas',[False,True])
def test_exports_independent_reconstruction_and_tampering(tmp_path,site_id,with_areas):
    from test_eu_h2_sensitivity import write_source, kwargs
    from run_h2_scenarios import run_h2_scenarios
    from validate_h2_results import validate_h2_results
    fixture=write_source(tmp_path/'source',site_id)
    spec=manual_spec(max_pv_capacity_mw=10.)
    if with_areas:
        spec.update(max_pv_area_ha=20.,pv_specific_area_ha_per_mw=2.,
            max_wind_area_ha=0.,wind_specific_area_ha_per_mw=4.,max_wind_capacity_mw=20.,
            overlap_policy='separate_areas',overlap_evidence='Synthetic disjoint budgets')
    manual=tmp_path/'manual.json';manual.write_text(json.dumps(spec))
    runs=run_h2_scenarios(fixture['source'],tmp_path/'runs',manual_limits_path=manual,**kwargs(fixture))
    report=validate_h2_results(runs.output_directory,expected_hours=24)
    assert report.all_checks_passed
    first=next(iter(runs.scenario_runs.values()))
    summary=pd.read_csv(first.summary_path).iloc[0]
    meta=json.loads(first.metadata_path.read_text())
    hourly=pd.read_csv(first.hourly_operation_path)
    for key,value in [('fixed_pem_capacity_mw',9.),('electrolyzer_capacity_mw',7.),
            ('pv_effective_capacity_limit_mw',100.),('electrolyzer_full_load_hours',1.),
            ('electrolyzer_annualized_capex_eur_per_year',1.),('electrolyzer_fixed_opex_eur_per_year',1.)]:
        altered=summary.copy();altered[key]=value
        assert not all(row[3] for row in check_land_use_export(altered,meta,hourly))
    altered=deepcopy(meta);altered['land_use']['fixed_pem_capacity_mw']=7.
    assert not all(row[3] for row in check_land_use_export(summary,altered,hourly))
    manual.write_text(json.dumps(manual_spec(fixed_pem_capacity_mw=9.)))
    assert not all(row[3] for row in check_land_use_export(summary,meta,hourly))


def test_demand_sensitivity_keeps_limits_costs_and_validates(tmp_path):
    from test_eu_h2_sensitivity import write_source, write_cases, kwargs
    from run_h2_sensitivity import run_h2_sensitivity
    from validate_h2_results import validate_h2_results
    fixture=write_source(tmp_path/'source',SITES[1])
    write_cases(fixture['cases'], [('low','h2_demand_multiplier',.5,'factor'),('high','h2_demand_multiplier',1.2,'factor')])
    path=tmp_path/'manual.json';path.write_text(json.dumps(manual_spec(max_pv_capacity_mw=2.,max_wind_capacity_mw=20.)))
    runs=run_h2_sensitivity(fixture['source'],fixture['cases'],tmp_path/'sensitivity',
        scenarios=[Scenario.REFERENCE,Scenario.RED_MONTHLY,Scenario.RED_HOURLY],manual_limits_path=path,**kwargs(fixture))
    frame=pd.read_csv(runs.comparison_path)
    assert len(frame)==9
    assert np.allclose(frame.electrolyzer_capacity_mw,8.)
    for key in ('electrolyzer_fixed_opex_eur_per_year','electrolyzer_annualized_capex_eur_per_year',
                'max_pv_capacity_mw','max_wind_capacity_mw'):
        assert frame[key].max()==pytest.approx(frame[key].min())
    assert frame.annual_h2_delivered_kg.nunique()==3
    # Reconstruct the existing independent three-scenario validation contract.
    for case in frame.case_id.unique():
        subset=frame[frame.case_id.eq(case)].copy()
        subset['scenario_id']=subset.scenario.map({'reference':'S0','red_monthly':'S1','red_hourly':'S2'})
        subset['result_directory']=subset.scenario
        folder=runs.output_directory/'runs'/case
        subset.to_csv(folder/'scenario_comparison.csv',index=False)
        assert validate_h2_results(folder,expected_hours=24).all_checks_passed


def test_infeasible_receipt_has_fixed_capacity_and_no_lcoh(tmp_path):
    source=tmp_path/'input.csv';artificial_data().to_csv(source,index=False)
    output=tmp_path/'fail'
    with pytest.raises(HydrogenModelInfeasibleError):
        run_single_site_h2(source,output,config=replace(DEFAULT_CONFIG,land_use=LandUseConfig(fixed_pem_capacity_mw=0.)),solver_backend='scipy_highs')
    saved=json.loads((output/'infeasibility.json').read_text())
    assert saved['solver_status']=='infeasible' and saved['land_use']['fixed_pem_capacity_mw']==0.
    assert 'lcoh_eur_per_kg_h2' not in saved and not (output/'summary.csv').exists()


def test_gui_shared_preflight_frozen_config_and_cli(tmp_path):
    from gui import app, model_adapter, jobs
    from gui.case_study_registry import load_registry
    from gui.pipeline_provenance import _planned_command
    registry=load_registry(ROOT);spec=manual_spec(max_pv_capacity_mw=0.)
    plans=[]
    for site in SITES:
        plan=app.build_analysis_plan(registry.get_site('eu_2023',site),['D0'],['reference'],'scipy-highs',[],
            battery_enabled=True,annual_h2_delivery_kg=500000.,manual_limits=spec)
        plans.extend(plan['plans'])
    combined=model_adapter.combine_plans(plans)
    job=jobs.prepare_job(combined,tmp_path/'jobs')  # Freeze only; no annual solve.
    saved=json.loads((job/'plan.json').read_text())
    for plan in saved['execution_plans']:
        receipt=plan['manual_limits_file']
        assert json.loads(Path(receipt['path']).read_text())==spec
        assert jobs._command(plan)==_planned_command(plan)
        assert model_adapter.preflight_plan(plan)['land_use']['fixed_pem_capacity_mw']==8.
    changed=deepcopy(plans);changed[1]['annual_h2_delivery_kg']=500001.
    with pytest.raises(ValueError): model_adapter.combine_plans(changed)
    changed=deepcopy(plans);changed[1]['manual_limits']['fixed_pem_capacity_mw']=9.
    with pytest.raises(ValueError): model_adapter.combine_plans(changed)
    frozen=saved['execution_plans'][0]
    Path(frozen['manual_limits_file']['path']).write_text('{}')
    with pytest.raises(ValueError): jobs._command(frozen)


def test_real_frozen_worker_manual_cli_short_synthetic_eu_period(tmp_path):
    from test_eu_h2_sensitivity import write_source
    from gui import model_adapter,jobs,result_loader
    fixture=write_source(tmp_path/'source',SITES[0])
    # These are 24 synthetic hours, not the real annual study input.
    plan=model_adapter.build_sensitivity_plan(ROOT,fixture['source'],['reference','red_monthly','red_hourly'],
        study_id='synthetic_manual',site_id=SITES[0],runner_kind='eu',profile_id='D0',
        design_json=fixture['design'],source_metadata=fixture['contract'],
        annual_h2_delivery_kg=400000.,manual_limits=manual_spec(max_pv_capacity_mw=10.),
        variants=[{'parameter':'h2_demand_multiplier','value':.5}])
    assert plan['expected_hours']==24
    job=jobs.prepare_job(plan,tmp_path/'outputs_h2/gui_runs')
    status=jobs.run_job(job)
    assert status['state']=='completed', (job/'native.log').read_text(encoding='utf-8')
    assert status['validation_status']=='passed' and status['completed_cases']==6
    reloaded=result_loader.load_job_results(job,tmp_path)
    assert len(reloaded)==6 and np.allclose(reloaded.electrolyzer_capacity_mw,8.)
    assert reloaded.pem_capacity_mode.eq('fixed').all()
    assert reloaded.annual_h2_delivered_kg.nunique()==2
    assert reloaded.electrolyzer_fixed_opex_eur_per_year.nunique()==1


def test_battery_switch_cannot_drop_other_site_capacity_limit(tmp_path):
    from types import SimpleNamespace
    from gui.model_adapter import select_battery_design
    base=json.loads((ROOT/'input_data/h2_eu_case_studies_2023_land_dynamic.json').read_text())
    battery=json.loads((ROOT/'input_data/h2_eu_case_studies_2023_land_battery_dynamic.json').read_text())
    base['sites'][1]['land_use']['fixed_pem_capacity_mw']=8.
    source=tmp_path/'base.json';source.write_text(json.dumps(base))
    folder=tmp_path/'input_data';folder.mkdir()
    (folder/'h2_eu_case_studies_2023_land_battery_dynamic.json').write_text(json.dumps(battery))
    site=SimpleNamespace(runner_kind='eu',site_id=SITES[0],metadata={'design':base},design_path=source)
    with pytest.raises(ValueError,match='Leistungsgrenzen'):select_battery_design(tmp_path,site,True)


def test_inactive_unapproved_candidates_do_not_become_manual_limits(tmp_path):
    source=ROOT/'input_data/h2_eu_case_studies_2023_land_dynamic.json'
    design=json.loads(source.read_text())
    design['sites'][1]['land_use']['pv']['available_area_ha']=7.
    target=tmp_path/'design.json';target.write_text(json.dumps(design))
    config=load_eu_site_configuration(SITES[0],design_path=target,manual_limits=manual_spec()).config
    assert not config.land_use.pv.enabled and config.land_use.fixed_pem_capacity_mw==8.
