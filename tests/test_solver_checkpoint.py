"""Short synthetic solves: retain optimal solutions before postprocessing."""
from dataclasses import replace
import hashlib
import json

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import opt_hydrogen_functions as optimizer
import run_single_site_h2 as single
import run_h2_sensitivity as runner
from config_h2 import DEFAULT_CONFIG, Scenario
from test_job_lifecycle import source_and_cases
from test_battery_integration import fixture_battery, fixture_data


@pytest.mark.parametrize('backend', ['gurobi', 'scipy-highs'])
def test_optimal_solution_survives_red_postprocessing_failure(tmp_path, monkeypatch, backend):
    source, cases = source_and_cases(tmp_path)
    fixture_data().to_csv(source, index=False)
    def reject(*args, **kwargs):
        raise ValueError('Synthetic RED diagnostic failure; do not relax any criterion')
    monkeypatch.setattr(optimizer, '_calculate_red_temporal_diagnostics', reject)
    output = tmp_path / 'result'
    with pytest.raises(ValueError, match='Synthetic RED'):
        runner.run_h2_sensitivity(source, cases, output, scenarios=[Scenario.RED_MONTHLY],
            config=replace(DEFAULT_CONFIG, battery=fixture_battery()),
            solver_backend=backend, continue_on_infeasible=True)
    directory = output / 'runs/baseline/red_monthly'
    status = json.loads((directory / 'solver_status.json').read_text(encoding='utf-8'))
    raw = json.loads((directory / 'solver_solution.json').read_text(encoding='utf-8'))
    assert status['solver_status'] == 'optimal' and status['validation_status'] == 'not_run'
    assert status['solution_sha256'] == hashlib.sha256((directory / 'solver_solution.json').read_bytes()).hexdigest()
    assert raw['raw_solution']['values'] and raw['input_sha256'] == hashlib.sha256((output/'case_inputs/baseline.csv').read_bytes()).hexdigest()
    assert status['optimality_gap_fraction'] <= .0001
    assert status['objective_eur_per_year'] > 0
    progress = json.loads((output / 'case_progress.json').read_text(encoding='utf-8'))['cases'][0]
    assert progress['solver_status'] == 'optimal'
    assert progress['phase'] == 'postprocessing_failed'
    assert progress['export_status'] == 'not_started'
    assert not (directory / 'summary.csv').exists()
    assert not (directory / 'infeasibility.json').exists()


@pytest.mark.parametrize('backend', ['gurobi', 'scipy-highs'])
def test_successful_s1_checkpoint_matches_export(tmp_path, backend):
    source, cases = source_and_cases(tmp_path)
    fixture_data().to_csv(source, index=False)
    output = tmp_path / 'result'
    runner.run_h2_sensitivity(source, cases, output, scenarios=[Scenario.RED_MONTHLY],
        config=replace(DEFAULT_CONFIG, battery=fixture_battery()),
        solver_backend=backend, continue_on_infeasible=True)
    directory = output / 'runs/baseline/red_monthly'
    receipt = json.loads((directory / 'solver_status.json').read_text(encoding='utf-8'))
    summary = pd.read_csv(directory / 'summary.csv').iloc[0]
    assert receipt['objective_eur_per_year'] == pytest.approx(summary['objective_eur_per_year'])
    assert receipt['input_sha256'] == summary['input_sha256']


def test_checkpoint_io_error_does_not_discard_successful_result(tmp_path, monkeypatch):
    source, cases = source_and_cases(tmp_path)
    write = single._write_json_atomic
    def fail_checkpoint(data, path):
        if path.name == 'solver_solution.json':
            raise PermissionError('synthetic checkpoint sharing lock')
        write(data, path)
    monkeypatch.setattr(single, '_write_json_atomic', fail_checkpoint)
    output = tmp_path / 'result'
    runner.run_h2_sensitivity(source, cases, output, scenarios=[Scenario.REFERENCE],
                              solver_backend='scipy-highs', continue_on_infeasible=True)
    assert (output / 'runs/baseline/reference/summary.csv').is_file()


def test_gui_separates_optimal_from_exported_count():
    def harness():
        from gui.app import _render_progress_state
        _render_progress_state({'state':'failed','status':'failed','total_cases':1,'completed_cases':0,
            'processed_cases':0, 'case_progress':[{'case_id':'baseline','scenario':'red_monthly',
            'phase':'postprocessing_failed','solver_status':'optimal','export_status':'not_started',
            'objective_eur_per_year':123.,'optimality_gap_fraction':0.}]})
    test = AppTest.from_function(harness, default_timeout=30).run()
    assert not test.exception
    table = test.dataframe[0].value
    assert table.iloc[0]['Solverstatus'] == 'optimal'
    assert table.iloc[0]['Zielfunktion [€/Jahr]'] == 123.
    assert 'Ergebnisaufbereitung fehlgeschlagen' in table.iloc[0]['Bearbeitung']
