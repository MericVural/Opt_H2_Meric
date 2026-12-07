"""Short synthetic solver cases; no scientific annual optimizations."""
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path

import pandas as pd
import pytest

from config_h2 import DEFAULT_CONFIG, Scenario
from h2_land_use import LandUseConfig
from opt_hydrogen_functions import HydrogenModelInfeasibleError, HydrogenOptimizationError
import run_h2_sensitivity as runner
from gui import jobs, model_adapter, result_loader
from test_land_use import artificial_data
from test_eu_h2_sensitivity import write_cases, write_source, kwargs
from test_manual_plant_limits import manual_spec

ROOT = Path(__file__).resolve().parents[1]


def source_and_cases(tmp_path):
    source, cases = tmp_path/'input.csv', tmp_path/'cases.csv'
    artificial_data(100.).to_csv(source, index=False)
    write_cases(cases, ())
    return source, cases


@pytest.mark.parametrize('backend', ['scipy-highs', 'gurobi'])
def test_infeasible_scenarios_continue_to_later_feasible_case(tmp_path, backend):
    source, cases = source_and_cases(tmp_path)
    config = replace(DEFAULT_CONFIG, land_use=LandUseConfig(
        fixed_pem_capacity_mw=8., max_pv_capacity_mw=0., max_wind_capacity_mw=0.))
    run = runner.run_h2_sensitivity(source, cases, tmp_path/'results', config=config,
        scenarios=[Scenario.RED_MONTHLY, Scenario.REFERENCE, Scenario.RED_HOURLY, Scenario.OFF_GRID],
        solver_backend=backend, continue_on_infeasible=True)
    outcome = json.loads((run.output_directory/'case_outcomes.json').read_text())
    assert outcome['complete'] and outcome['requested_count'] == 4
    assert [item['solver_status'] for item in outcome['outcomes']] == ['infeasible','optimal','infeasible','infeasible']
    frame = pd.read_csv(run.comparison_path)
    assert list(frame.scenario) == ['reference'] and frame.electrolyzer_capacity_mw.iloc[0] == 8.
    assert set(run.runs) == {('baseline','reference')}
    metadata = json.loads(run.metadata_path.read_text())
    assert metadata['number_of_optimization_runs'] == 4 and metadata['number_of_infeasible_runs'] == 3
    for item in outcome['outcomes']:
        directory = run.output_directory/item['result_directory']
        if item['solver_status'] == 'infeasible':
            assert (directory/'infeasibility.json').is_file()
            assert not (directory/'summary.csv').exists()
            assert not (directory/'hourly_operation.csv').exists()
            assert 'lcoh_eur_per_kg_h2' not in item
    plan = {'output_directory':str(run.output_directory), 'cases':{'path':str(cases)},
        'scenarios':[s.value for s in (Scenario.RED_MONTHLY,Scenario.REFERENCE,Scenario.RED_HOURLY,Scenario.OFF_GRID)]}
    assert len(jobs._case_outcomes(plan, require_complete=True)) == 4
    receipt = run.output_directory/'runs/baseline/red_monthly/infeasibility.json'
    receipt.write_bytes(receipt.read_bytes()+b' ')
    with pytest.raises(ValueError, match='Infeasibilit'):
        jobs._case_outcomes(plan, require_complete=True)


def test_all_infeasible_produces_no_fake_results(tmp_path):
    source, cases = source_and_cases(tmp_path)
    run = runner.run_h2_sensitivity(source, cases, tmp_path/'results',
        config=replace(DEFAULT_CONFIG,land_use=LandUseConfig(fixed_pem_capacity_mw=0.)),
        scenarios=list(Scenario), solver_backend='scipy-highs', continue_on_infeasible=True)
    assert not run.runs and pd.read_csv(run.comparison_path).empty
    outcome = json.loads((run.output_directory/'case_outcomes.json').read_text())
    assert outcome['complete'] and len(outcome['outcomes']) == 4
    assert all(x['solver_status']=='infeasible' for x in outcome['outcomes'])
    assert not list(run.output_directory.rglob('summary.csv'))


def test_infeasible_baseline_does_not_discard_feasible_lower_demand(tmp_path):
    fixture = write_source(tmp_path/'source', 'hamburg_moorburg')
    write_cases(fixture['cases'], [('lower','h2_demand_multiplier',.1,'factor')])
    manual = tmp_path/'manual.json'
    manual.write_text(json.dumps(manual_spec(fixed_pem_capacity_mw=1., max_pv_capacity_mw=0.,max_wind_capacity_mw=0.)))
    run = runner.run_h2_sensitivity(fixture['source'], fixture['cases'], tmp_path/'results',
        scenarios=[Scenario.REFERENCE], manual_limits_path=manual, continue_on_infeasible=True, **kwargs(fixture))
    frame = pd.read_csv(run.comparison_path)
    assert list(frame.case_id)==['lower']
    assert frame.lcoh_eur_per_kg_h2.notna().all()
    assert frame.lcoh_change_percent_vs_baseline.isna().all()
    assert frame.lcoh_eur_per_kg_h2_delta_vs_baseline.isna().all()
    assert frame.electrolyzer_capacity_mw.iloc[0]==pytest.approx(1.)


def test_cli_default_still_raises_and_generic_errors_are_not_swallowed(tmp_path, monkeypatch):
    source, cases = source_and_cases(tmp_path)
    config = replace(DEFAULT_CONFIG, land_use=LandUseConfig(max_pv_capacity_mw=0.,max_wind_capacity_mw=0.))
    with pytest.raises(HydrogenModelInfeasibleError):
        runner.run_h2_sensitivity(source,cases,tmp_path/'default',config=config,
            scenarios=[Scenario.RED_MONTHLY,Scenario.REFERENCE],solver_backend='scipy-highs')
    assert not (tmp_path/'default/runs/baseline/reference').exists()
    original = runner.run_single_site_h2
    def fail_reference(*args, **kw):
        if kw['scenario'] is Scenario.REFERENCE:
            raise HydrogenOptimizationError('Synthetic technical solver failure')
        return original(*args, **kw)
    monkeypatch.setattr(runner,'run_single_site_h2',fail_reference)
    with pytest.raises(HydrogenOptimizationError,match='technical solver failure'):
        runner.run_h2_sensitivity(source,cases,tmp_path/'technical',config=config,
            scenarios=[Scenario.RED_MONTHLY,Scenario.REFERENCE,Scenario.RED_HOURLY],
            solver_backend='scipy-highs',continue_on_infeasible=True)
    outcomes=json.loads((tmp_path/'technical/case_outcomes.json').read_text())
    assert not outcomes['complete'] and len(outcomes['outcomes'])==1


def test_frozen_worker_continues_next_site_after_all_first_site_cases_infeasible(tmp_path):
    plans=[]
    for name in ('hamburg_moorburg','huelva_la_rabida'):
        fixture=write_source(tmp_path/name,name)
        if name=='hamburg_moorburg':
            data=pd.read_csv(fixture['source'])
            data[['pv_capacity_factor','wind_capacity_factor']]=0.
            data.to_csv(fixture['source'],index=False)
            contract=json.loads(fixture['contract'].read_text())
            contract['input_sha256']=hashlib.sha256(fixture['source'].read_bytes()).hexdigest()
            fixture['contract'].write_text(json.dumps(contract))
        plans.append(model_adapter.build_single_plan(ROOT,fixture['source'],
            ['red_monthly','red_hourly','off_grid'],study_id='synthetic_outcomes',
            site_id=name,runner_kind='eu',profile_id='D0',design_json=fixture['design'],
            source_metadata=fixture['contract'],annual_h2_delivery_kg=400000.,
            manual_limits=manual_spec(fixed_pem_capacity_mw=8.,max_pv_capacity_mw=10.,max_wind_capacity_mw=0.)))
    job=jobs.prepare_job(model_adapter.combine_plans(plans),tmp_path/'outputs_h2/gui_runs')
    status=jobs.run_job(job)
    assert status['state']=='completed_with_infeasible', (job/'native.log').read_text(encoding='utf-8')
    assert status['processed_cases']==status['total_cases']==6
    assert status['completed_cases']==3 and status['infeasible_cases']==3
    assert status['validation_status']=='partial_infeasible_cases'
    assert len(status['case_outcomes'])==6
    assert sum(x['solver_status']=='optimal' for x in status['case_outcomes'])==3
    frame=result_loader.load_job_results(job,tmp_path)
    assert len(frame)==3 and frame.site_id.eq('huelva_la_rabida').all()
    assert set(frame.scenario_id)=={'S1','S2','S3'} and frame.gui_job_state.eq('completed_with_infeasible').all()
    assert frame.electrolyzer_capacity_mw.iloc[0]==8.
    assert status['validation'] and not status['validation'][0]['all_checks_passed']
    assert not list((job/'runs/000_D0').rglob('summary.csv'))


def test_manifest_publication_retries_windows_sharing_violation(tmp_path, monkeypatch):
    manifest = tmp_path / 'case_outcomes.json'
    manifest.write_text('{"complete": false}', encoding='utf-8')
    old = manifest.read_bytes()
    replace_file = os.replace
    calls = []

    def replace_locked(source, destination):
        calls.append(destination)
        if len(calls) < 3:
            assert manifest.read_bytes() == old
            error = PermissionError('synthetic Windows sharing violation')
            error.winerror = 32
            raise error
        replace_file(source, destination)

    monkeypatch.setattr(runner.os, 'replace', replace_locked)
    monkeypatch.setattr(runner.time, 'sleep', lambda seconds: None)
    runner._write_json_atomic({'complete': True}, manifest)
    assert calls == [manifest] * 3
    assert json.loads(manifest.read_text(encoding='utf-8')) == {'complete': True}
    assert not list(tmp_path.glob('*.tmp'))


def test_failed_job_reports_verified_later_outcomes_without_modifying_status(tmp_path):
    source, cases = source_and_cases(tmp_path)
    output = tmp_path / 'runs/000_D0'
    bounds = LandUseConfig(fixed_pem_capacity_mw=8., max_pv_capacity_mw=0., max_wind_capacity_mw=0.)
    runner.run_h2_sensitivity(source, cases, output, config=replace(DEFAULT_CONFIG, land_use=bounds),
                             scenarios=list(Scenario), solver_backend='scipy-highs', continue_on_infeasible=True)
    plan = {'study_id':'fixture', 'site_id':'hamburg_moorburg', 'profile_id':'D0',
            'solver':'scipy-highs', 'output_directory':str(output),
            'cases':{'path':str(cases), 'sha256':jobs.sha256(cases)},
            'scenarios':[scenario.value for scenario in Scenario]}
    next_plan = {**plan, 'solver':'gurobi', 'output_directory':str(tmp_path / 'runs/001_D0')}
    path = tmp_path / 'plan.json'
    path.write_text(json.dumps({'execution_plans': [plan, next_plan]}), encoding='utf-8')
    (tmp_path / 'plan.sha256').write_text(jobs.sha256(path), encoding='ascii')
    status_file = tmp_path / 'status.json'
    status_file.write_text(json.dumps({'state':'failed', 'error_type':'PermissionError',
        'total_cases':8, 'processed_cases':1, 'completed_cases':1, 'validation_status':'failed'}), encoding='utf-8')
    original = status_file.read_bytes()

    restored = jobs.read_status(tmp_path)
    assert restored['state'] == 'failed' and restored['validation_status'] == 'failed'
    assert restored['case_outcomes_recovered'] and restored['processed_cases'] == 4
    assert restored['completed_runs'] == 1 and restored['infeasible_cases'] == 3
    assert {item['solver'] for item in restored['case_outcomes']} == {'scipy-highs'}
    assert status_file.read_bytes() == original
    assert not Path(next_plan['output_directory']).exists()

    receipt = output / 'runs/baseline/red_monthly/infeasibility.json'
    receipt.write_bytes(receipt.read_bytes() + b' ')
    restored = jobs.read_status(tmp_path)
    assert restored['processed_cases'] == 1 and 'case_outcomes_recovered' not in restored


def test_opt_in_outcomes_bind_reused_baseline_to_original_files(tmp_path, monkeypatch):
    from run_h2_scenarios import run_h2_scenarios
    from validate_h2_results import validate_h2_results
    fixture = write_source(tmp_path/'source', 'hamburg_moorburg')
    write_cases(fixture['cases'], ())
    scenarios = [Scenario.REFERENCE, Scenario.RED_MONTHLY, Scenario.RED_HOURLY]
    baseline = run_h2_scenarios(fixture['source'], tmp_path/'accepted', **kwargs(fixture))
    assert validate_h2_results(baseline.output_directory, expected_hours=24).all_checks_passed
    before = {str(p):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in baseline.output_directory.rglob('*') if p.is_file()}
    def forbidden(*args, **kwargs):
        pytest.fail('A reused accepted baseline must not be optimized again')
    monkeypatch.setattr(runner, 'run_single_site_h2', forbidden)
    run = runner.run_h2_sensitivity(fixture['source'], fixture['cases'], tmp_path/'reused',
        scenarios=scenarios, reuse_baseline_directory=baseline.output_directory,
        continue_on_infeasible=True, **kwargs(fixture))
    outcomes = json.loads((run.output_directory/'case_outcomes.json').read_text())['outcomes']
    assert len(outcomes) == 3
    for outcome in outcomes:
        directory = Path(outcome['result_directory'])
        assert outcome['reused_baseline'] and directory.is_relative_to(baseline.output_directory)
        assert outcome['summary_sha256'] == hashlib.sha256((directory/'summary.csv').read_bytes()).hexdigest()
        assert outcome['input_sha256'] == pd.read_csv(directory/'summary.csv').iloc[0]['input_sha256']
    assert before == {str(p):hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in baseline.output_directory.rglob('*') if p.is_file()}
