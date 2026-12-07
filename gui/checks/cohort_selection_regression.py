"""Scenario coverage without mixing native input contexts or discarding user choices."""
import os
from pathlib import Path
import sys
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
sys.path.append(os.environ.get('H2_REPO_ROOT',str(ROOT)))


SCRIPT = '''
from types import SimpleNamespace
import pandas as pd
import streamlit as st
from gui.research_workspace import cohort
scenarios = st.multiselect('Scenarios', ['S0','S1','S2','S3'], default=['S0','S1','S2','S3'], key='scenarios')
frame = pd.DataFrame(st.session_state['rows'])
ui = SimpleNamespace(saved_case_id=lambda row: row['id'])
chosen = cohort(ui, frame, scenarios, 'test')
st.session_state['chosen'] = chosen.to_dict('records')
'''


def rows(source, scenarios):
    return [dict(id=source+s, __analysis_id=source+s, scenario_id=s, profile='D0', source_label=source,
                 __native_input_sha256=source, __native_configuration_sha256='config',
                 __native_calendar_sha256='calendar', __native_software_sha256='software',
                 solver_name='scipy_highs') for s in scenarios]


def app(records):
    at=AppTest.from_string(SCRIPT)
    at.session_state['rows']=records
    at.run()
    assert not at.exception
    return at


def test_named_submissions_remain_separate_and_selectable():
    records = []
    for job, scenarios, name in [('first', ['S0'], 'Block A'), ('repeat', ['S0'], 'Block A'),
                                 ('hourly', ['S2'], 'Stündlich'), ('old', ['S3'], None)]:
        for row in rows(job, scenarios):
            row.update(__native_input_sha256='same', gui_job_id=job, source_label='GUI '+job)
            if name:
                row['gui_run_name'] = name
            records.append(row)
    at = app(records)
    selector = at.selectbox(key='test:cohort')
    assert len(selector.options) == len(set(selector.options)) == 4
    assert sum(label.startswith('Block A · H₂-') for label in selector.options) == 2
    assert any(label.startswith('Stündlich · H₂-') for label in selector.options)
    assert any(label.startswith('H₂-') for label in selector.options)
    assert any(label.endswith('Ausführung 2/2') for label in selector.options)
    selected_jobs = set()
    for label in list(selector.options):
        at.selectbox(key='test:cohort').select(label).run()
        assert not at.exception
        selected, = at.session_state['chosen']
        selected_jobs.add(selected['gui_job_id'])
    assert selected_jobs == {'first', 'repeat', 'hourly', 'old'}


def test_foreign_s3_is_not_appended_to_a_three_scenario_context():
    at=app(rows('trio',['S0','S1','S2'])+rows('foreign',['S3']))
    assert {r['scenario_id'] for r in at.session_state['chosen']}=={'S0','S1','S2'}
    assert {r['__native_input_sha256'] for r in at.session_state['chosen']}=={'trio'}
    assert any('3 von 4' in w.value and 'S3' in w.value for w in at.warning)


def test_explicit_partial_result_selection_survives_an_unchanged_scope():
    at=app(rows('trio',['S0','S1','S2'])+rows('complete',['S0','S1','S2','S3']))
    assert len(at.session_state['chosen'])==4
    selector=at.selectbox(key='test:cohort')
    selector.select(next(label for label in selector.options if '3/4 Szenarien' in label))
    at.run(); at.run()
    assert not at.exception
    assert len(at.session_state['chosen'])==3
    assert any('3 von 4' in w.value for w in at.warning)
