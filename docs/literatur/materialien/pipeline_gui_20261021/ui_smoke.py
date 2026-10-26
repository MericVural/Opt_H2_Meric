import os,sys,json
from pathlib import Path
base=Path(__file__).parents[1]
sys.path.insert(0,str(base/'staged'))
os.environ['H2_REPO_ROOT']=r'C:\Forschungsarbeit\Opt_H2_Meric-h2'
os.environ['PYTHONIOENCODING']='utf-8'
from streamlit.testing.v1 import AppTest
at=AppTest.from_file(str(base/'staged/gui/app.py'),default_timeout=60)
at.session_state['research_pipeline_open']=True
at.run()
print('errors',[e.message for e in at.exception])
print('warnings',[e.value for e in at.warning])
print('selectboxes',[(e.label,e.value) for e in at.selectbox])
print('radios',[(e.label,e.value) for e in at.radio])
print('headers',[e.value for e in at.subheader])
assert not at.exception
assert any(e.value=='Wissenschaftliche Pipeline' for e in at.subheader)
assert not any('unvollständig:' in e.value for e in at.warning)
at.radio(key='research:eu_2024:hamburg_moorburg:Analyse:pipeline_mode').set_value('Tatsächlich ausgeführter Ergebnisweg').run()
print('run_errors',[e.message for e in at.exception])
print('run_warnings',[e.value for e in at.warning])
print('run_selectboxes',[(e.label,e.value) for e in at.selectbox])
assert not at.exception
assert not any('unvollständig:' in e.value for e in at.warning)
at.selectbox(key=next(e.key for e in at.selectbox if e.label=='Pipeline-Schritt')).set_value('battery').run()
print('battery_errors',[e.message for e in at.exception])
assert not at.exception
at.toggle(key='research_pipeline_open').set_value(False).run()
evidence=next(e for e in at.checkbox if e.label=='Prüfnachweis und native Dateien eines Falls laden')
evidence.set_value(True).run()
button=next(e for e in at.button if e.label=='Rechenweg dieser Ausführung öffnen')
button.click().run()
print('direct_open_errors',[e.message for e in at.exception])
assert not at.exception
assert at.toggle(key='research_pipeline_open').value is True
assert at.radio(key='research:eu_2024:hamburg_moorburg:Analyse:pipeline_mode').value=='Tatsächlich ausgeführter Ergebnisweg'
(base/'qa/ui_smoke.json').write_text(json.dumps({'configured_and_saved_views':True,'exceptions':[],'saved_selection':[(e.label,str(e.value)) for e in at.selectbox]},ensure_ascii=False,indent=2),encoding='utf-8')
