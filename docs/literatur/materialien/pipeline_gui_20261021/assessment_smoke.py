from pathlib import Path
import json,sys,hashlib
root=Path(r'C:\Forschungsarbeit\Opt_H2_Meric-h2')
sys.path.insert(0,str(root))
from gui.case_study_registry import load_registry
from gui.pipeline_inventory import discover_inventory
from gui.pipeline_model import build_result_pipeline,attach_display_assessment
registry=load_registry(root)
inventory=discover_inventory(root)
cases=[]
for site_id in ['hamburg_moorburg','huelva_la_rabida']:
    chosen=next(r for r in inventory['executions'] if r.get('site_id')==site_id and r.get('classification')=='gui_job' and r.get('scenario')=='reference')
    directory=Path(chosen['directory'])
    before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir() if p.is_file()}
    native=build_result_pipeline(root,directory)
    assessed=attach_display_assessment(native,root,registry.get_site('eu_2024',site_id))
    after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir() if p.is_file()}
    assert before==after
    assert native['summary']==assessed['summary']
    assert native['context_hash']!=assessed['context_hash']
    assert assessed['display_assessment']['solver_run'] is False
    cases.append({'site':site_id,'directory':str(directory),'native_preserved':True,'assessment':assessed['display_assessment']})
output=Path(__file__).with_suffix('.json')
output.write_text(json.dumps({'cases':cases,'solver_calls':0,'all_passed':True},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'all_passed':True,'cases':len(cases),'output':str(output)}))
