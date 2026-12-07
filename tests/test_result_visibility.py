"""Deleting dropdown entries never deletes native evidence or changes settings."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from gui import result_loader, result_visibility
from gui.checks.demand_quantity_regression import write_saved_gui_job


def registry(root):
    site = SimpleNamespace(study_id='eu_2024', site_id='hamburg_moorburg', label='Hamburg',
        profiles={'D0': None}, historical=False, result_sources=[], sensitivity_sources=[], metadata={})
    return SimpleNamespace(repo_root=root, get_site=lambda study, site_id: site)


def hashes(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file() and 'gui_preferences' not in p.parts}


@pytest.fixture(autouse=True)
def no_optimization(monkeypatch):
    from gui import jobs
    def forbidden(*args, **kwargs):
        pytest.fail('Removing saved selections must not start a calculation')
    monkeypatch.setattr(jobs, 'submit_job', forbidden)


def test_hidden_case_stays_out_of_all_loaders_without_changing_originals(tmp_path):
    write_saved_gui_job(tmp_path, 'chosen', ['D0'])
    job = tmp_path/'outputs_h2/gui_runs/chosen'
    frame = result_loader.load_job_results(job, tmp_path)
    selected = frame[frame.case_id.eq('baseline') & frame.scenario_id.eq('S0')]
    before = hashes(tmp_path)
    keys = result_visibility.hide_results(tmp_path, selected)
    assert len(keys) == 1
    assert result_visibility.hide_results(tmp_path, selected) == []
    assert len(result_loader.load_job_results(job, tmp_path)) == len(frame)-1
    base = result_loader.load_registered_results(registry(tmp_path), 'eu_2024', 'hamburg_moorburg')
    assert set(base.scenario_id) == {'S1', 'S2'}
    sens = result_loader.load_sensitivity_comparisons(registry(tmp_path), 'eu_2024', 'hamburg_moorburg')
    assert not any(path in set(selected['__result_directory']) for path in sens['__result_directory'])
    assert before == hashes(tmp_path)
    # Restore only this removal, not other independently hidden cases.
    other = frame[frame.case_id.eq('baseline') & frame.scenario_id.eq('S1')]
    result_visibility.hide_results(tmp_path, other)
    result_visibility.restore_results(tmp_path, keys)
    base = result_loader.load_registered_results(registry(tmp_path), 'eu_2024', 'hamburg_moorburg')
    assert set(base.scenario_id) == {'S0', 'S2'}
    assert before == hashes(tmp_path)


def test_all_represented_copies_disappear_but_new_execution_is_visible(tmp_path):
    paths = [tmp_path/'outputs_h2'/name for name in ('first', 'copy', 'future')]
    for path in paths:
        path.mkdir(parents=True)
        (path/'summary.csv').write_text('solver_status\noptimal\n')
    selected = pd.DataFrame([{'__result_directory':str(paths[0]), '__result_copies':json.dumps([
        {'__result_directory':str(paths[0])}, {'__result_directory':str(paths[1])}])}])
    keys = result_visibility.hide_results(tmp_path, selected)
    assert len(keys) == 2
    frame = pd.DataFrame({'__result_directory':list(map(str, paths))})
    assert result_visibility.visible_results(frame, tmp_path)['__result_directory'].tolist() == [str(paths[2])]
    result_visibility.restore_results(tmp_path, keys)
    assert result_visibility.visible_results(frame, tmp_path).equals(frame)


def test_foreign_directory_is_rejected_before_any_preference_is_saved(tmp_path):
    frame = pd.DataFrame({'__result_directory':[str(tmp_path.parent/'foreign')]})
    with pytest.raises((ValueError, FileNotFoundError)):
        result_visibility.hide_results(tmp_path, frame)
    assert not result_visibility.preference_path(tmp_path).exists()


@pytest.mark.parametrize('selector', ['case', 'cohort', 'family'])
def test_dropdown_delete_undo_and_fresh_session_keep_settings(tmp_path, monkeypatch, selector):
    from gui import app, research_workspace
    write_saved_gui_job(tmp_path, 'chosen', ['D0'])
    monkeypatch.setattr(app, 'REPO', tmp_path)
    monkeypatch.setattr(app, 'load_registry', lambda root: registry(root))
    research_workspace.read_cases.clear()
    before = hashes(tmp_path)

    def harness(selector):
        import streamlit as st
        from gui import app, research_workspace as workspace
        st.session_state.setdefault('manual_limits', {'max_pv_area_ha':18., 'max_wind_capacity_mw':50.})
        st.number_input('Feste PEM-Leistung', value=100., key='fixed_pem_capacity_mw')
        st.selectbox('Solver', ['gurobi', 'scipy-highs'], key='solver')
        app.saved_result_removal_notice()
        kind = 'sensitivity' if selector == 'family' else 'base'
        frame = workspace.read_cases(str(app.REPO), 'eu_2024', 'hamburg_moorburg', kind,
            workspace.data_stamp(app.REPO), app.load_registry(app.REPO))
        st.session_state['visible_paths'] = list(frame.get('__result_directory', []))
        if selector == 'case':
            app.pick_result(frame, 'selection')
        elif selector == 'cohort':
            workspace.cohort(app, frame, ['S0','S1','S2'], 'selection')
        else:
            workspace.select_family(app, frame, 'selection')

    at = AppTest.from_function(harness, args=(selector,), default_timeout=45).run()
    assert not at.exception
    initial = set(at.session_state['visible_paths'])
    assert initial
    at.number_input(key='fixed_pem_capacity_mw').set_value(88.).run()
    at.selectbox(key='solver').set_value('scipy-highs').run()
    settings = dict(at.session_state['manual_limits'])
    stamp = research_workspace.data_stamp(tmp_path)
    at.button(key='selection:remove').click().run()
    assert not at.exception, [e.message for e in at.exception]
    remaining = set(at.session_state['visible_paths'])
    assert remaining < initial
    assert research_workspace.data_stamp(tmp_path) != stamp
    if selector == 'case':
        assert len(remaining) == len(initial)-1
        assert len(at.selectbox(key='selection:result_v2').options) == len(remaining)
    else:
        assert not remaining
    at.run()
    assert set(at.session_state['visible_paths']) == remaining
    assert at.number_input(key='fixed_pem_capacity_mw').value == 88.
    assert at.selectbox(key='solver').value == 'scipy-highs'
    assert at.session_state['manual_limits'] == settings
    fresh = AppTest.from_function(harness, args=(selector,), default_timeout=45).run()
    assert not fresh.exception and set(fresh.session_state['visible_paths']) == remaining
    at.button(key='undo_result_removal').click().run()
    assert not at.exception and set(at.session_state['visible_paths']) == initial
    assert at.number_input(key='fixed_pem_capacity_mw').value == 88.
    assert at.selectbox(key='solver').value == 'scipy-highs'
    assert at.session_state['manual_limits'] == settings
    assert before == hashes(tmp_path)
