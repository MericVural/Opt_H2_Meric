"""Synthetic lifecycle regressions. No scientific annual optimization."""
from dataclasses import replace
from datetime import datetime
import json
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from config_h2 import DEFAULT_CONFIG, Scenario
from gui import jobs, job_processes, result_loader
from h2_run_progress import CaseProgress
from opt_hydrogen_functions import HydrogenOptimizationError
import run_h2_sensitivity as runner
import run_single_site_h2 as single
from test_case_outcomes import source_and_cases
from test_battery_integration import fixture_battery, fixture_data


def snapshot(*processes, inaccessible=()):
    return {'available': True, 'processes': list(processes), 'inaccessible_pids': list(inaccessible)}


def native(job, pid=42, created=100.):
    return {'pid': pid, 'create_time': created, 'cmdline': [
        'python.exe', str(job/'evidence/code/run_h2_sensitivity.py'),
        '--output-dir', str(job/'runs/000_D0')]}


def worker(job, pid=41, created=99.):
    return {'pid': pid, 'create_time': created, 'cmdline': [
        'python.exe', str(job/'evidence/gui/jobs.py'), '--worker', str(job)]}


@pytest.mark.parametrize('kind,expected', [
    ('worker','alive'), ('native','alive'), ('both','alive'), ('missing','missing'),
    ('pid_reused','missing'), ('wrong_job','missing'), ('inaccessible','unknown'),
    ('unavailable','unknown'), ('creation_reused','missing')])
def test_process_identity_is_not_just_a_pid(tmp_path, kind, expected):
    record = {'execution_plans': [{'repo_root':str(tmp_path/'evidence/code'),
                                  'output_directory':str(tmp_path/'runs/000_D0')}]}
    status = {'worker_identity': {'pid':41, 'create_time':99.}}
    choices = {'worker':snapshot(worker(tmp_path)), 'native':snapshot(native(tmp_path)),
        'both':snapshot(worker(tmp_path),native(tmp_path)), 'missing':snapshot(),
        'pid_reused':snapshot({'pid':41, 'create_time':101., 'cmdline':['python','unrelated.py']}),
        'wrong_job':snapshot(worker(tmp_path/'another')), 'inaccessible':snapshot(inaccessible=[41]),
        'unavailable':{'available':False}, 'creation_reused':snapshot(worker(tmp_path,created=200.))}
    observed = job_processes.observe_job(tmp_path, record, status, choices[kind])
    assert observed['state'] == expected
    if kind == 'native':
        assert observed['worker_missing'] and observed['native_pids'] == [42]


@pytest.fixture
def partial_job(tmp_path, monkeypatch):
    job = tmp_path/'outputs_h2/gui_runs/synthetic'
    job.mkdir(parents=True)
    source, cases = source_and_cases(job)
    original = runner.run_single_site_h2
    def kill_after_two(*args, **kwargs):
        if kwargs['scenario'] == Scenario.RED_HOURLY:
            kwargs['progress_callback'](phase='solving', solver_status='running')
            raise SystemExit('Simulated abrupt process loss')
        return original(*args, **kwargs)
    monkeypatch.setattr(runner, 'run_single_site_h2', kill_after_two)
    output = job/'runs/000_D0'
    with pytest.raises(SystemExit):
        runner.run_h2_sensitivity(source,cases,output,scenarios=list(Scenario),
                                  solver_backend='scipy-highs',continue_on_infeasible=True)
    plan = {'study_id':'fixture', 'site_id':'fixture', 'profile_id':'D0', 'solver':'scipy-highs',
        'repo_root':str(job/'evidence/code'), 'output_directory':str(output),
        'cases':{'path':str(cases),'sha256':jobs.sha256(cases)}, 'scenarios':[s.value for s in Scenario]}
    jobs.atomic_json(job/'plan.json', {'execution_plans':[plan]})
    (job/'plan.sha256').write_text(jobs.sha256(job/'plan.json'))
    jobs.atomic_json(job/'status.json', {'state':'running','total_cases':4,'completed_cases':0,
        'processed_cases':0,'validation_status':'not_run','worker_pid':41})
    return job, plan


@pytest.mark.parametrize('alive', [True, False])
def test_running_and_stale_running_keep_verified_partial_results(partial_job, monkeypatch, alive):
    job, plan = partial_job
    monkeypatch.setattr(jobs,'process_snapshot',lambda: snapshot(native(job)) if alive else snapshot())
    original = (job/'status.json').read_bytes()
    status = jobs.read_status(job)
    assert status['state'] == ('running' if alive else 'interrupted')
    assert status['persisted_state'] == 'running' and status['completed_cases'] == 2
    assert status['last_confirmed_case']['scenario'] == 'red_monthly'
    assert status['current_case']['scenario'] == 'red_hourly'
    assert status['current_case']['phase'] == ('solving' if alive else 'interrupted')
    assert status['case_progress'][-1]['phase'] == 'pending'
    assert status['validation_status'] == 'not_run'
    assert (job/'status.json').read_bytes() == original
    frame = result_loader.load_job_results(job, job.parents[2])
    assert set(frame.scenario_id) == {'S0','S1'}
    assert frame.gui_job_state.eq(status['state']).all()
    assert (job/'status.json').read_bytes() == original


def test_partial_manifest_tamper_is_not_loaded(partial_job):
    job, plan = partial_job
    path = Path(plan['output_directory'])/'runs/baseline/red_monthly/summary.csv'
    path.write_bytes(path.read_bytes()+b' ')
    with pytest.raises(ValueError,match='Optimaler Fallstatus'):
        result_loader.load_job_results(job,job.parents[2])


def test_incomplete_legacy_export_is_not_offered(tmp_path):
    output = tmp_path/'runs/baseline/reference'
    output.mkdir(parents=True)
    pd.DataFrame([{'solver_status':'optimal','scenario':'reference'}]).to_csv(output/'summary.csv',index=False)
    plan={'output_directory':str(tmp_path),'scenarios':['reference']}
    assert jobs.verified_partial_summaries(plan) == []


@pytest.mark.parametrize('failure', ['time_limit','solver_error','export'])
def test_solver_failure_is_separate_from_export_failure(tmp_path, monkeypatch, failure):
    source,cases=source_and_cases(tmp_path)
    if failure == 'export':
        original=single._write_csv_atomic
        def fail_export(data, destination):
            if destination.name == 'hourly_operation.csv':
                raise OSError('Synthetic export failure')
            original(data,destination)
        monkeypatch.setattr(single,'_write_csv_atomic',fail_export)
    else:
        def fail_solver(*args,**kwargs):
            raise HydrogenOptimizationError('Synthetic solver termination',solver_status=failure)
        monkeypatch.setattr(single,'optimize_hydrogen_system',fail_solver)
    with pytest.raises((OSError,HydrogenOptimizationError)):
        runner.run_h2_sensitivity(source,cases,tmp_path/'results',scenarios=list(Scenario),
                                  solver_backend='scipy-highs',continue_on_infeasible=True)
    rows=json.loads((tmp_path/'results/case_progress.json').read_text(encoding='utf-8'))['cases']
    first=rows[0]
    assert datetime.fromisoformat(first['finished_at_utc']) >= datetime.fromisoformat(first['started_at_utc'])
    assert first['solver_status'] == ('optimal' if failure == 'export' else failure)
    assert first['export_status'] == ('failed' if failure == 'export' else 'not_started')
    assert all(row['started_at_utc'] is None for row in rows[1:])
    assert not (tmp_path/'results/runs/baseline/reference/infeasibility.json').exists()


def test_s2_battery_lifecycle_and_solver_log(tmp_path, capfd):
    source,cases=source_and_cases(tmp_path)
    fixture_data().to_csv(source,index=False)
    run=runner.run_h2_sensitivity(source,cases,tmp_path/'results',scenarios=[Scenario.RED_HOURLY],
        config=replace(DEFAULT_CONFIG,battery=fixture_battery()),solver_backend='gurobi',
        solver_output=True,continue_on_infeasible=True)
    progress=json.loads((run.output_directory/'case_progress.json').read_text(encoding='utf-8'))['cases'][0]
    assert progress['solver_status']=='optimal' and progress['export_status']=='complete'
    assert progress['started_at_utc'] and progress['finished_at_utc']
    assert progress['optimality_gap_fraction'] <= .0001
    captured=capfd.readouterr().out
    assert 'H2_CASE_START' in captured and 'H2_CASE_END' in captured
    assert 'Optimal solution found' in captured and 'Best objective' in captured


def test_progress_write_error_does_not_discard_solver_result(tmp_path,capsys):
    from types import SimpleNamespace
    def locked(*args):
        raise PermissionError('synthetic status sharing lock')
    journal=CaseProgress(tmp_path/'progress.json',[SimpleNamespace(case_id='baseline',label='Test')],
                         [Scenario.REFERENCE],locked)
    journal.start({'case_id':'baseline','scenario':'reference'})
    journal.finish(phase='completed',solver_status='optimal',export_status='complete')
    assert journal.current['solver_status']=='optimal'
    assert 'H2_PROGRESS_WRITE_ERROR' in capsys.readouterr().out


def test_gui_displays_interruption_and_case_times():
    def harness():
        from gui.app import _render_progress_state
        _render_progress_state({'state':'interrupted','total_cases':4,'completed_cases':2,'processed_cases':2,
            'error':'Kein zugehöriger Prozess vorhanden.', 'elapsed_seconds':100.,
            'case_progress':[{'case_id':'baseline','scenario':'red_hourly','phase':'interrupted',
                'solver_status':'running','export_status':'not_started',
                'started_at_utc':'2026-01-01T10:00:00+00:00','finished_at_utc':None}]})
    app=AppTest.from_function(harness,default_timeout=30).run()
    assert not app.exception
    assert any('Kein zugehöriger Prozess' in item.value for item in app.error)
    assert app.dataframe[0].value['Szenario'].tolist()==['S2']
    assert app.dataframe[0].value['Start (UTC)'].iloc[0]=='2026-01-01T10:00:00+00:00'


def test_worker_validation_failure_keeps_optimal_cases(tmp_path, monkeypatch):
    from gui import model_adapter
    source, _ = source_and_cases(tmp_path)
    root = Path(__file__).resolve().parents[1]
    plan = model_adapter.build_single_plan(root, source, ['reference'], 'scipy-highs',
        study_id='synthetic_validation', site_id='fixture', runner_kind='legacy', profile_id='D0')
    job = jobs.prepare_job(plan, tmp_path/'outputs_h2/gui_runs')
    def failed_validation(plan, log):
        raise ValueError('Synthetic independent validation failure')
    monkeypatch.setattr(jobs, '_validate_outputs', failed_validation)
    status = jobs.run_job(job)
    assert status['state'] == 'failed' and status['failure_stage'] == 'validation'
    assert status['validation_status'] == 'failed' and status['completed_cases'] == 1
    assert status['case_outcomes'][0]['solver_status'] == 'optimal'
    assert status['case_progress'][0]['export_status'] == 'complete'
