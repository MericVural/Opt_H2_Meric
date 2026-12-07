"""Synthetic software fixtures, not empirical battery results."""
from dataclasses import replace
import ast
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from config_h2 import DEFAULT_CONFIG, Scenario
from h2_battery import BatteryConfig, rep_annual_int
from opt_hydrogen_functions import optimize_hydrogen_system


def fixture_battery(**updates):
    config = BatteryConfig(100, 100, .02, .02, 13, 20, 30, .05, .954, .954,
                           .00054, .035, .965, 3000, 3000,
                           {'source': 'Synthetic software test; not scientific input'})
    return replace(config, **updates)


def fixture_data():
    return pd.DataFrame({'timestamp': pd.date_range('2025-01-31 12:00', periods=24, freq='h'),
        'pv_capacity_factor': np.tile([0, 0, 1, 1, 0, 0],4),
        'wind_capacity_factor': 0., 'electricity_price': np.tile([250., 250., 0., 0., 250., 250.],4),
        'grid_emission_factor': np.tile([400., 400., 100., 100., 400., 400.],4),
        'h2_demand': 100.})


def independent_residuals(result, b):
    h=result.hourly_operation
    e=h.battery_energy_mwh.to_numpy()
    prev=np.r_[e[0],e[:-1]]
    assert np.max(abs(e-prev*(1-b.standby_loss_per_hour)-b.charge_efficiency*h.battery_charge_mwh+h.battery_discharge_mwh/b.discharge_efficiency)) < 1e-6
    assert e[-1]>=e[0]-1e-6
    assert np.max(np.minimum(h.battery_charge_mwh,h.battery_discharge_mwh)) < 1e-6
    assert np.max(abs(h.pv_self_consumption_mwh+h.wind_self_consumption_mwh+h.grid_import_mwh+h.battery_discharge_mwh-h.battery_charge_mwh-h.rf_nbo_electricity_mwh)) < 1e-6
    expected=(h.grid_import_mwh*h.grid_emission_factor_kg_co2e_per_mwh).sum()*result.annualization_factor
    assert result.annual_grid_emissions_kg_co2e == pytest.approx(expected)


@pytest.mark.parametrize('scenario',list(Scenario))
def test_battery_physics_and_emissions_each_scenario(scenario):
    b=fixture_battery()
    result=optimize_hydrogen_system(fixture_data(),config=replace(DEFAULT_CONFIG,scenario=scenario,battery=b),solver_backend='scipy_highs')
    independent_residuals(result,b)
    if scenario != Scenario.OFF_GRID:
        assert result.capacities['battery_energy_capacity_mwh'] > 0
        assert result.hourly_operation.battery_discharge_mwh.sum() > 0
    if scenario in (Scenario.RED_HOURLY,Scenario.RED_MONTHLY):
        h=result.hourly_operation
        q=h.battery_qualified_energy_mwh
        assert q.iloc[0] == pytest.approx(0,abs=1e-6)
        assert (q<=h.battery_energy_mwh+1e-6).all()
        assert (q.iloc[1:].to_numpy()-(1-b.standby_loss_per_hour)*q.iloc[:-1].to_numpy()-b.charge_efficiency*h.battery_qualified_charge_mwh.iloc[1:].to_numpy()+h.battery_qualified_discharge_mwh.iloc[1:].to_numpy()/b.discharge_efficiency == pytest.approx(np.zeros(len(h)-1),abs=1e-6))
        assert result.red_iii_temporal_compliant


def test_zero_capacity_reproduces_legacy():
    d=fixture_data()
    old=optimize_hydrogen_system(d,solver_backend='scipy_highs')
    new=optimize_hydrogen_system(d,config=replace(DEFAULT_CONFIG,battery=fixture_battery(max_power_mw=0,max_energy_mwh=0)),solver_backend='scipy_highs')
    assert new.objective_eur_per_year == pytest.approx(old.objective_eur_per_year,rel=1e-7)
    assert new.hourly_operation.battery_charge_mwh.sum()==0


def test_negative_price_does_not_create_simultaneous_charge_discharge():
    d=fixture_data(); d['electricity_price']=-10
    b=fixture_battery(max_power_mw=20,max_energy_mwh=40)
    result=optimize_hydrogen_system(d,config=replace(DEFAULT_CONFIG,battery=b),solver_backend='scipy_highs')
    independent_residuals(result,b)


def test_both_backends_match_cost_and_physics():
    b=fixture_battery(); config=replace(DEFAULT_CONFIG,battery=b,scenario=Scenario.RED_HOURLY)
    high=optimize_hydrogen_system(fixture_data(),config=config,solver_backend='scipy_highs')
    gurobi=optimize_hydrogen_system(fixture_data(),config=config,solver_backend='gurobi')
    independent_residuals(gurobi,b)
    assert high.objective_eur_per_year == pytest.approx(gurobi.objective_eur_per_year,rel=2e-4)


@pytest.mark.parametrize('life',[13,20,30,40])
def test_cost_formula_matches_original_source_function(life):
    source=Path(r'C:/Forschungsarbeit/Opt_H2_Meric-main-git/opt_ammonia_functions.py').read_text(encoding='utf-8')
    tree=ast.parse(source)
    functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('calc_crf','rep_annual_int')]
    scope={}
    exec(compile(ast.Module(body=functions,type_ignores=[]),'<original cost functions>','exec'),scope)
    assert rep_annual_int(560000,30,.05,life)==scope['rep_annual_int'](560000,30,.05,life)


def test_complete_export_and_independent_validation(tmp_path):
    from run_h2_scenarios import run_h2_scenarios
    from validate_h2_results import validate_h2_results
    from h2_battery_validation import check_battery_export
    source=tmp_path/'synthetic_input.csv'
    fixture_data().to_csv(source,index=False)
    runs=run_h2_scenarios(source,tmp_path/'synthetic_battery',
        config=replace(DEFAULT_CONFIG,battery=fixture_battery()),
        solver_backend='scipy-highs',include_off_grid=True)
    validation=validate_h2_results(runs.output_directory,expected_hours=24)
    checks=pd.read_csv(validation.checks_path)
    assert validation.all_checks_passed, checks.loc[~checks.passed].to_dict('records')
    for run in runs.scenario_runs.values():
        h=pd.read_csv(run.hourly_operation_path)
        summary=pd.read_csv(run.summary_path).iloc[0]
        meta=json.loads(run.metadata_path.read_text(encoding='utf-8'))
        assert all(c[3] for c in check_battery_export(h,summary,meta))
        for column in ('battery_energy_mwh','battery_qualified_energy_mwh',
                       'red_required_electricity_mwh'):
            bad=h.copy(); bad.loc[0,column]+=1
            assert not all(c[3] for c in check_battery_export(bad,summary,meta))
        bad_summary=summary.copy()
        bad_summary['battery_energy_capital_eur_per_year']+=100
        assert not all(c[3] for c in check_battery_export(h,bad_summary,meta))
    from plot_h2_results import plot_h2_results, cost_components_for
    figures=plot_h2_results(runs.output_directory,dpi=80,hours=24)
    assert all(p.is_file() for p in figures.figure_paths)
    comparison=pd.read_csv(runs.comparison_path)
    columns=[col for _,_,fields,_ in cost_components_for(comparison) for col in fields]
    np.testing.assert_allclose(comparison[columns].sum(axis=1),comparison.objective_eur_per_year)


def test_saved_battery_gui_flows_and_ratios(tmp_path):
    from gui.result_loader import ResultBundle,derived_operational_metrics
    from gui.plotting import daily_electricity_frame,daily_electricity_figure,hourly_figure
    import matplotlib.pyplot as plt
    data=fixture_data()
    data['timestamp']=pd.date_range('2025-01-01',periods=24,freq='h')
    result=optimize_hydrogen_system(data,config=replace(DEFAULT_CONFIG,battery=fixture_battery()),solver_backend='scipy_highs')
    # GUI tests use saved columns, never a second dispatch calculation.
    h=result.hourly_operation
    summary=pd.DataFrame([dict(result.capacities,scenario_id='S0',annualization_factor=result.annualization_factor)])
    bundle=ResultBundle(summary=summary,metadata={},hourly={'S0':h})
    metrics=derived_operational_metrics(bundle).iloc[0]
    assert np.isnan(metrics.physical_direct_renewable_share)
    assert 0<=metrics.physical_bus_renewable_share<=1
    selected=daily_electricity_frame(bundle,day='2025-01-01',scenario_id='S0')
    np.testing.assert_allclose(selected.cumulative_total_mwh,h.rf_nbo_electricity_mwh.cumsum(),atol=1e-6)
    for mode in ('Stündlicher Tagesverlauf','Kumulative Tagesenergie'):
        fig=daily_electricity_figure(selected,mode=mode)
        assert any('Batterieinhalt' in ax.get_ylabel() for ax in fig.axes)
        flows = next(ax for ax in fig.axes if ax.get_title() == 'Batterie laden und entladen')
        lines = {line.get_label(): line.get_ydata() for line in flows.lines}
        for label, hourly in (
            ('Batterieladung (Abfluss)', -selected.battery_charge_mwh.to_numpy()),
            ('Batterieentladung', selected.battery_discharge_mwh.to_numpy()),
        ):
            assert np.any(hourly != 0)
            expected = np.r_[0., hourly.cumsum()] if mode.startswith('Kumulative') else np.r_[hourly, hourly[-1]]
            np.testing.assert_allclose(lines[label], expected)
        fig.savefig(tmp_path/('cumulative.png' if mode.startswith('Kumulative') else 'daily.png'),dpi=100)
        plt.close(fig)
    fig=hourly_figure(bundle,hours=24)
    fig.savefig(tmp_path/'hourly.png',dpi=100);plt.close(fig)


def test_battery_sensitivity_pipeline_and_source_binding(tmp_path):
    from test_separate_emission_factors import _sources,_write_contract
    from test_eu_h2_sensitivity import validate_case_group
    from run_h2_sensitivity import run_h2_sensitivity
    data=fixture_data()
    data['regulatory_grid_emission_factor']=200.
    data.attrs['emission_factor_sources']=_sources()
    source,contract=_write_contract(tmp_path/'source',data)
    cases=tmp_path/'cases.csv'
    rows=[dict(case_id='baseline',parameter='baseline',level='base',label='Synthetic baseline',
               value='',unit='-',source='Synthetic software test',note='Not empirical')]
    for name,value,unit in (('real_wacc_multiplier',1.2,'factor'),
                            ('real_wacc_shift_fraction',.01,'fraction'),
                            ('uniform_real_wacc_fraction',.06,'fraction')):
        rows.append(dict(case_id=name,parameter=name,level='test',label='Synthetic financing',
                         value=value,unit=unit,source='Synthetic software test',note='Not empirical'))
    pd.DataFrame(rows).to_csv(cases,index=False)
    result=run_h2_sensitivity(source,cases,tmp_path/'sensitivity',
        config=replace(DEFAULT_CONFIG,battery=fixture_battery()),
        scenarios=(Scenario.REFERENCE,Scenario.RED_MONTHLY,Scenario.RED_HOURLY),solver_backend='scipy-highs',
        emission_factor_metadata_path=contract,require_separate_emission_factors=True)
    table=pd.read_csv(result.comparison_path)
    for row in rows:
        group=table.loc[table.case_id==row['case_id']].iloc[0]
        directory=(result.output_directory/group.result_directory).parent
        receipt=validate_case_group(result,row['case_id'],directory)
        checks=pd.read_csv(receipt.checks_path)
        assert receipt.all_checks_passed,checks.loc[~checks.passed].to_dict('records')
    baseline=json.loads((result.output_directory/'case_inputs'/'baseline_configuration.json').read_text(encoding='utf-8'))
    assert baseline['battery']['provenance']['source'].startswith('Synthetic')


def test_active_eu_design_does_not_enable_unreleased_battery():
    from eu_site_configuration import load_eu_site_configuration,EU_SITE_IDS
    for site in EU_SITE_IDS:
        assert load_eu_site_configuration(site).config.battery is None
        with pytest.raises(ValueError,match='freigegebenen EU-Standortvertrag'):
            load_eu_site_configuration(site,base_config=replace(DEFAULT_CONFIG,battery=fixture_battery()))


@pytest.mark.parametrize('price_sign',[1,-1])
def test_physics_matches_executed_original_source(price_sign):
    """Run the actual original constraint AST, not a hand-copied reference."""
    import gurobipy as gp
    from h2_battery import add_battery_block
    source=Path(r'C:/Forschungsarbeit/Opt_H2_Meric-main-git/opt_ammonia_functions.py')
    if not source.exists():
        pytest.skip('Original ammonia checkout is required for source equivalence.')
    tree=ast.parse(source.read_text(encoding='utf-8'))
    nodes=[node for node in ast.walk(tree)
           if isinstance(node,(ast.For,ast.Expr)) and 282<=node.lineno<=295]
    # Only top-level statements in the battery section; nested AST nodes are
    # already contained in the selected loops.
    nodes=[n for n in nodes if not any(n is not p and n in list(ast.walk(p)) for p in nodes)]
    assert len(nodes)==4
    b=fixture_battery(max_power_mw=20,max_energy_mwh=20)
    objectives=[]
    for original in (True,False):
        m=gp.Model(); m.Params.OutputFlag=0; m.Params.MIPGap=1e-8
        if original:
            variables={k:m.addVars(24,lb=0,ub=20,name=k) for k in ('p_battch','p_battdis','E_batt')}
            variables['bin_bat']=m.addVars(24,vtype=gp.GRB.BINARY)
            variables['cap_bat_en']=m.addVar(lb=0,ub=20)
            variables['cap_bat_p']=m.addVar(lb=0,ub=20)
            scope=dict(m=m,gp=gp,T=24,delta_t=1,
                parm={'bat_dis_loss':b.standby_loss_per_hour,'bat_eff_ch':b.charge_efficiency,
                      'bat_eff_dis':b.discharge_efficiency,'bat_soc_min':b.soc_min,'bat_soc_max':b.soc_max},
                dict_limits={'max_bat':20},**variables)
            exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),scope)
            ch,dis,e=variables['p_battch'],variables['p_battdis'],variables['E_batt']
            ce,cp=variables['cap_bat_en'],variables['cap_bat_p']
        else:
            def add_var(name,bound,binary):
                return m.addVar(lb=0,ub=bound,vtype=gp.GRB.BINARY if binary else gp.GRB.CONTINUOUS,name=name)
            def equal(terms,rhs,name):
                m.addConstr(gp.quicksum(v*c for v,c in terms)==rhs,name=name)
            def upper(terms,rhs,name):
                m.addConstr(gp.quicksum(v*c for v,c in terms)<=rhs,name=name)
            block=add_battery_block(b,24,1,add_var=add_var,equal=equal,upper=upper,track_qualified=False)
            ch,dis,e=block['charge'],block['discharge'],block['energy']
            ce,cp=block['energy_capacity'],block['power_capacity']
        grid=m.addVars(24,lb=0)
        for t in range(24):
            m.addConstr(grid[t]+dis[t]-ch[t]==5)
        m.setObjective(ce+cp+gp.quicksum(grid[t]*(1+price_sign*3*(t%6<3)) for t in range(24)))
        m.optimize()
        assert m.Status==gp.GRB.OPTIMAL
        objectives.append(m.ObjVal)
        m.dispose()
    assert objectives[0]==pytest.approx(objectives[1],abs=1e-6)
