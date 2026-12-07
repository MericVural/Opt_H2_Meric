"""Read-only GUI interaction regressions for existing results."""
import hashlib
from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
JOB=ROOT/'outputs_h2/gui_runs/20261114_234710UTC_2f41f8497515'


@pytest.mark.skipif(not JOB.is_dir(),reason='Saved local S0 regression fixture unavailable')
def test_loaded_s0_survives_operation_land_and_limits_navigation(tmp_path, monkeypatch):
    from gui import jobs, result_visibility
    # The fixture must be visible regardless of the owner's saved display preferences.
    monkeypatch.setattr(result_visibility, 'preference_path', lambda root: tmp_path/'preferences.sqlite')
    def forbidden(*args,**kwargs):
        pytest.fail('Reading saved results must never submit a calculation')
    monkeypatch.setattr(jobs,'submit_job',forbidden)
    before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in JOB.rglob('*') if p.is_file()}
    def harness():
        import streamlit as st
        from gui import app
        from gui.research_workspace import calculation_results
        registry=app.load_registry(app.REPO)
        st.session_state.setdefault('nav:job',str(app.REPO/'outputs_h2/gui_runs/20261114_234710UTC_2f41f8497515'))
        calculation_results(app,registry,'nav','plant')
    at=AppTest.from_function(harness,default_timeout=120).run()
    assert not at.exception and not at.radio
    at.button(key='nav:job_results').click().run()
    assert not at.exception
    assert at.radio(key='nav:live:view').value=='Kosten'
    assert any('S1:' in item.value for item in at.warning)
    for view in ('Betrieb','Flächen','Anlagengrenzen','Kosten','Betrieb'):
        at.radio(key='nav:live:view').set_value(view).run()
        assert not at.exception, [e.message for e in at.exception]
        assert at.radio(key='nav:live:view').value==view
        assert at.session_state['nav:loaded_job']==str(JOB)
        if view=='Betrieb':
            assert at.radio(key='nav:live:operation_view').value=='Solar, Wind & Netz am Tag'
        assert any('S1:' in item.value for item in at.warning)
    at.radio(key='nav:live:operation_view').set_value('H₂-Produktion & Speicher').run()
    assert not at.exception
    at.run()
    assert at.radio(key='nav:live:view').value=='Betrieb'
    assert at.radio(key='nav:live:operation_view').value=='H₂-Produktion & Speicher'
    assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in JOB.rglob('*') if p.is_file()}


@pytest.mark.parametrize('stored_order', [('S0', 'S2', 'S1', 'S3'), ('S3', 'S1')])
def test_loaded_rules_follow_scenario_order_in_cards_chart_and_csv(monkeypatch, stored_order):
    from gui import app, result_loader
    from matplotlib import pyplot as plt

    original = pd.DataFrame({
        'study_id': 'eu_2023', 'site_id': 'hamburg_moorburg', 'profile': 'D0',
        'scenario_id': stored_order, 'solver_name': 'scipy_highs_milp',
        'lcoh_eur_per_kg_h2': [4.1 + int(rule[1:]) for rule in stored_order],
    })
    monkeypatch.setattr(result_loader, 'load_job_results', lambda *args: original)
    monkeypatch.setattr(app, 'progress_panel', lambda *args, **kwargs: None)

    chart_order = []

    def inspect_figure(figure):
        chart_order.extend(tick.get_text().splitlines()[1].split(' · ')[0]
                           for tick in figure.axes[0].get_xticklabels())
        plt.close(figure)

    monkeypatch.setattr(app, 'show_figure', inspect_figure)

    def harness():
        import streamlit as st
        from gui import app
        from gui.research_workspace import calculation_results
        registry = app.load_registry(app.REPO)
        st.session_state.setdefault('order:job', 'saved')
        calculation_results(app, registry, 'order', 'rules')

    at = AppTest.from_function(harness, default_timeout=60).run()
    at.button(key='order:job_results').click().run()
    assert not at.exception
    expected = sorted(stored_order)
    assert [metric.label for metric in at.metric] == [rule + ' · LCOH' for rule in expected]
    assert chart_order == expected
    assert at.dataframe[0].value['Szenario'].tolist() == expected
    exported = pd.read_csv(BytesIO(at.session_state['last_chart_data']))
    assert exported.scenario_id.tolist() == expected
    assert exported.lcoh_eur_per_kg_h2.tolist() == pytest.approx([4.1 + int(rule[1:]) for rule in expected])
    assert original.scenario_id.tolist() == list(stored_order)


def test_loading_one_job_does_not_open_a_replacement_job(monkeypatch):
    from types import SimpleNamespace
    from gui import app,result_loader,research_workspace
    seen=[]
    monkeypatch.setattr(app,'progress_panel',lambda *a,**k:None)
    monkeypatch.setattr(result_loader,'load_job_results',lambda job,root:seen.append(job) or pd.DataFrame())
    def harness():
        import streamlit as st
        from gui import app
        from gui.research_workspace import calculation_results
        st.session_state.setdefault('nav:job','first')
        calculation_results(app,None,'nav','plant')
    at=AppTest.from_function(harness,default_timeout=30).run()
    assert not seen
    at.button(key='nav:job_results').click().run()
    assert seen==['first']
    at.session_state['nav:job']='second'
    at.run()
    assert not at.exception and seen==['first']
    at.button(key='nav:job_results').click().run()
    assert seen==['first','second']


def test_criteria_notices_distinguish_infeasible_from_failed_job():
    def harness():
        from gui.app import _render_progress_state
        _render_progress_state({'state':'completed_with_infeasible','total_cases':3,
            'completed_cases':1,'processed_cases':3,'infeasible_cases':2,
            'case_outcomes':[{'scenario':'red_monthly','solver_status':'infeasible'},
                             {'scenario':'red_hourly','solver_status':'infeasible'}]})
    at=AppTest.from_function(harness,default_timeout=30).run()
    assert not at.exception and not at.error
    assert any('S1:' in w.value and 'monatlichen' in w.value for w in at.warning)
    assert any('S2:' in w.value and 'stündlichen' in w.value for w in at.warning)
    assert any('Alle 3' in i.value and '1 optimal' in i.value for i in at.info)
