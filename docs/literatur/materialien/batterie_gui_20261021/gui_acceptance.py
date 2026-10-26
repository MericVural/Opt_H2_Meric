from pathlib import Path
import json,os,sys
import pytest
ROOT=Path(r'C:/Forschungsarbeit/Opt_H2_Meric-h2')
sys.path.insert(0,str(ROOT))
from gui import jobs,model_adapter
from gui.case_study_registry import load_registry
from eu_site_configuration import load_eu_site_configuration


def test_real_gui_battery_toggle_and_sensitivity_forwarding(monkeypatch,tmp_path):
 from streamlit.testing.v1 import AppTest
 captured=[]
 def submit(plan,*a,**k):
  captured.append(plan);return tmp_path/'not_started'
 monkeypatch.setattr(jobs,'submit_job',submit)
 monkeypatch.setattr(jobs,'read_status',lambda p:{'status':'queued','total_runs':3,'completed_runs':0})
 monkeypatch.setenv('H2_REPO_ROOT',str(ROOT))
 app=AppTest.from_file(str(ROOT/'gui/app.py'),default_timeout=90).run()
 assert not app.exception,[e.message for e in app.exception]
 a='research:eu_2024:hamburg_moorburg:Analyse'
 app.radio(key=a+':mode').set_value('Neu berechnen').run()
 assert not app.exception,[e.message for e in app.exception]
 toggle=a+':new:rules:battery'
 assert app.checkbox(key=toggle).value is True
 assert not captured
 app.button(key=a+':new:rules:submit').click().run(timeout=90)
 assert not app.exception,[e.message for e in app.exception]
 assert len(captured)==1
 assert all(Path(p['design']['path']).name=='h2_eu_case_studies_battery_dynamic.json' for p in captured[-1]['plans'])
 app.checkbox(key=toggle).set_value(False).run()
 app.button(key=a+':new:rules:submit').click().run(timeout=90)
 assert not app.exception,[e.message for e in app.exception]
 assert len(captured)==2
 assert all(Path(p['design']['path']).name=='h2_eu_case_studies_dynamic.json' for p in captured[-1]['plans'])
 app.radio(key='navigation').set_value('Sensitivitätsanalyse').run()
 s='research:eu_2024:hamburg_moorburg:Sensitivitätsanalyse'
 app.radio(key=s+':mode').set_value('Neu berechnen').run()
 assert not app.exception,[e.message for e in app.exception]
 assert app.checkbox(key=s+':new:quantity:battery').value
 app.button(key=s+':new:quantity:submit').click().run(timeout=90)
 assert not app.exception,[e.message for e in app.exception]
 assert len(captured)==3
 assert captured[-1]['optimization_count']==15
 assert all(Path(p['design']['path']).name=='h2_eu_case_studies_battery_dynamic.json' for p in captured[-1]['plans'])


def test_real_both_sites_all_profiles_frozen_battery_contract(tmp_path):
 from gui.app import build_analysis_plan
 reg=load_registry(ROOT);children=[]
 for sid in ('hamburg_moorburg','huelva_la_rabida'):
  site=reg.get_site('eu_2024',sid)
  result=build_analysis_plan(site,['D0','D1','D2'],['reference','red_monthly','red_hourly','off_grid'],'scipy-highs',[],battery_enabled=True)
  children.extend(result['plans'])
 job=jobs.prepare_job(model_adapter.combine_plans(children),Path(os.environ.get('H2_BATTERY_TEST_JOB_ROOT',str(tmp_path/'jobs'))))
 record=json.loads((job/'plan.json').read_text(encoding='utf-8'))
 assert len(record['execution_plans'])==6
 for plan in record['execution_plans']:
  checked=model_adapter.preflight_plan(plan)
  assert checked['expected_hours']==8784 and checked['dynamic_source_files']
  assert all(Path(n).is_relative_to(job/'evidence/code') for n in checked['dynamic_source_files'])
  selected=load_eu_site_configuration(plan['native_eu_site'],design_path=plan['design']['path'])
  assert selected.config.battery is not None
  assert selected.config.battery.provenance['price_year']==2025
 assert (job/'evidence/code/h2_battery_carbon.py').is_file()
 assert not list(job.rglob('summary.csv'))
 assert json.loads((job/'status.json').read_text())['completed_cases']==0


def test_hourly_account_view_has_exact_table_and_csv(tmp_path):
 from streamlit.testing.v1 import AppTest
 script = '''
import sys
from pathlib import Path
from types import SimpleNamespace
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
root=Path(r'C:/Forschungsarbeit/Opt_H2_Meric-h2')
sys.path.insert(0,str(root));sys.path.insert(0,str(root/'tests'))
from gui import research_workspace as rw, result_loader as rl, plotting
from test_battery_carbon_gui import known_dispatch,spec
from h2_battery_carbon import add_carbon_account
h=known_dispatch()
h['timestamp']=pd.date_range('2024-02-10',periods=3,freq='h',tz='UTC')
for c in plotting.HOURLY_FIELDS:
 if c not in h: h[c]=0.
h=add_carbon_account(h,spec())
row=pd.Series({'site_id':'synthetic','study_id':'synthetic','scenario_id':'S0','number_of_hours':3})
bundle=rl.ResultBundle(pd.DataFrame([row]),{}, {'S0':h})
rl.load_result_directory=lambda *a,**k: bundle
rl.emission_context=lambda row:None
site=SimpleNamespace(site_id='synthetic',study_id='synthetic',metadata={},year_roles={'study_operation_year':2024})
def remember(fig,data,label):
 st.session_state['exact_hourly_csv']=data.to_csv(index=False)
 st.pyplot(fig);plt.close(fig)
ui=SimpleNamespace(pick_result=lambda *a:row, result_path=lambda r:root, REPO=root,
 saved_case_label=lambda r:'Synthetischer Softwaretest',remember_figure=remember)
st.session_state.setdefault('fixture:operation_view','Batterie & CO₂-Konto')
rw.case_operation(ui,pd.DataFrame([row]),site,'fixture')
'''
 app=AppTest.from_string(script,default_timeout=30).run()
 assert not app.exception,[e.message for e in app.exception]
 assert len(app.dataframe)==1
 assert 'CO₂-Bestand, bekannt [kg CO₂e]' in app.dataframe[0].value
 assert app.dataframe[0].value['CO₂-Bestand, bekannt [kg CO₂e]'].tolist()==[0.,400.,200.]
 assert 'battery_co2_known_stock_kg_co2e' in app.session_state['exact_hourly_csv']
 assert app.get('download_button')
 app.text_input(key='fixture:start').set_value('2024-02-10 01:00').run()
 assert not app.exception,[e.message for e in app.exception]
 assert app.dataframe[0].value['CO₂-Bestand, bekannt [kg CO₂e]'].iloc[0]==400.
