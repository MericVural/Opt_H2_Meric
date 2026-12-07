"""Interactive manual-entry tests. Submit is captured; no worker or solver starts."""
from copy import deepcopy
from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest


def test_manual_controls_no_defaults_zero_and_overlap():
    def harness():
        import streamlit as st
        from gui.plant_limits_ui import controls
        spec,valid,active=controls()
        st.session_state['observed']=(spec,valid,active)
    at=AppTest.from_function(harness,default_timeout=60).run()
    assert not at.exception and at.session_state['observed']==(None,True,False)
    at.radio(key='phase_a:mode').set_value('Gemeinsame Grenzen mit fester PEM-Leistung').run()
    assert not at.exception and not at.session_state['observed'][1]
    assert at.text_input(key='phase_a:fixed_pem_capacity_mw').value==''
    at.text_input(key='phase_a:fixed_pem_capacity_mw').set_value('8')
    at.text_input(key='phase_a:assumption_reference').set_value('Synthetic GUI test, not empirical data').run()
    assert at.session_state['observed'][1]
    at.checkbox(key='phase_a:pv:capacity_on').check().run()
    at.text_input(key='phase_a:max_pv_capacity_mw').set_value('0').run()
    assert at.session_state['observed'][0]['max_pv_capacity_mw']==0.
    assert at.session_state['observed'][1]
    for invalid in ('-1','nan','inf',''):
        at.text_input(key='phase_a:fixed_pem_capacity_mw').set_value(invalid).run()
        assert not at.session_state['observed'][1]
    at.text_input(key='phase_a:fixed_pem_capacity_mw').set_value('8')
    at.checkbox(key='phase_a:pv:area_on').check().run()
    at.text_input(key='phase_a:max_pv_area_ha').set_value('4')
    at.text_input(key='phase_a:pv_specific_area_ha_per_mw').set_value('0').run()
    assert not at.session_state['observed'][1]
    at.text_input(key='phase_a:pv_specific_area_ha_per_mw').set_value('2').run()
    assert at.session_state['observed'][1]
    at.checkbox(key='phase_a:wind:area_on').check().run()
    at.text_input(key='phase_a:max_wind_area_ha').set_value('0')
    at.text_input(key='phase_a:wind_specific_area_ha_per_mw').set_value('4').run()
    assert not at.session_state['observed'][1]
    at.selectbox(key='phase_a:overlap').set_value('Getrennte, nicht überlappende Flächen')
    at.text_input(key='phase_a:overlap_evidence').set_value('Synthetic disjoint budgets').run()
    assert not at.exception and at.session_state['observed'][1]
    at.checkbox(key='phase_a:pv:capacity_on').uncheck().run()
    assert at.session_state['observed'][0]['max_pv_capacity_mw'] is None
    at.radio(key='phase_a:mode').set_value('Bisherige kostenoptimale Auslegung').run()
    assert at.session_state['observed']==(None,True,False)


def test_calculation_uses_same_manual_inputs_and_demand_for_both_sites(tmp_path,monkeypatch):
    from gui import app,jobs,research_workspace
    submissions=[];calls=[]
    monkeypatch.setattr(jobs,'submit_job',lambda plan,*a,**k:submissions.append(deepcopy(plan)) or tmp_path/'captured')
    monkeypatch.setattr(app,'progress_panel',lambda *a,**k:None)
    monkeypatch.setattr(app,'native_parameter_table',lambda *a,**k:pd.DataFrame())
    monkeypatch.setattr(app,'year_table',lambda *a,**k:pd.DataFrame())
    monkeypatch.setattr(research_workspace,'demand_reference',lambda *a,**k:{'reference_annual_h2_kg':3650000.})
    def captured(site,profiles,scenarios,solver,variants,**kwargs):
        calls.append((site.site_id,deepcopy(kwargs)))
        children=[dict(study_id=site.study_id,site_id=site.site_id,profile_id=profile,solver=solver,
            kind='single',scenarios=scenarios,annual_h2_delivery_kg=kwargs['annual_h2_delivery_kg'],
            manual_limits=deepcopy(kwargs['manual_limits']),variants=[],repo_root=str(app.REPO),
            model_python=app.sys.executable,optimization_count=len(scenarios)) for profile in profiles]
        return {'kind':'combined','plans':children}
    monkeypatch.setattr(app,'build_analysis_plan',captured)
    def harness():
        from gui import app
        from gui.case_study_registry import load_registry
        from gui.research_workspace import calculation
        registry=load_registry(app.REPO)
        sites=[registry.get_site('eu_2023',name) for name in ('hamburg_moorburg','huelva_la_rabida')]
        calculation(app,registry,sites,'manual_test','plant',['D0'],['S0'])
    at=AppTest.from_function(harness,default_timeout=60).run()
    at.radio(key='phase_a:mode').set_value('Gemeinsame Grenzen mit fester PEM-Leistung').run()
    assert at.button(key='manual_test:submit').disabled and not submissions
    at.text_input(key='phase_a:fixed_pem_capacity_mw').set_value('8')
    at.text_input(key='phase_a:assumption_reference').set_value('Synthetic GUI submit capture')
    at.text_input(key='phase_a:annual_h2_delivery_kg').set_value('500000').run()
    assert not at.exception and not at.button(key='manual_test:submit').disabled
    at.button(key='manual_test:submit').click().run()
    assert not at.exception and len(submissions)==1 and len(calls)==2
    assert calls[0][1]['manual_limits']==calls[1][1]['manual_limits']
    assert all(call[1]['annual_h2_delivery_kg']==500000. for call in calls)
    assert all(call[1]['manual_limits']['fixed_pem_capacity_mw']==8. for call in calls)
    assert submissions[0]['optimization_count']==2
