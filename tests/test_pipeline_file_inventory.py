"""Explicit software fixtures: availability is not origin or historical use."""
from pathlib import Path
from unittest.mock import patch

from gui.pipeline_file_inventory import collect_file_inventory, file_status, inventory_counts


def test_present_unknown_is_not_missing_and_memory_does_not_inflate_counts(tmp_path):
    path=tmp_path/'untraced.csv'
    path.write_text('SYNTHETIC,1\n')
    item={'path':str(path),'role':'Künstliche Datei'}
    steps=[{'id':'one','inputs':[item,{'binding':'in_memory_not_a_file','path':None}],
            'outputs':[item,{'path':None,'role':'Nicht protokollierte Rohdatei'}]}]
    with patch('subprocess.run',side_effect=AssertionError('No process allowed')):
        rows=collect_file_inventory(steps,tmp_path)
    assert len(rows)==2
    assert inventory_counts(rows)=={'files':1,'present':1,'missing':0,'unrecorded':1,'origin_open_present':1}
    assert next(r for r in rows if r['Statuscode']=='present')['Herkunftsstatus']=='unproven'


def test_missing_path_and_unarchived_code_have_distinct_status(tmp_path):
    assert file_status(tmp_path,{'path':str(tmp_path/'absent.csv')})['id']=='missing'
    assert file_status(tmp_path,{'path':None})['id']=='path_not_recorded'
    assert file_status(tmp_path,{'path':None,'binding':'historical_code_missing'})['id']=='historical_version_unavailable'
    assert file_status(tmp_path,{'path':str(tmp_path)})['id']=='directory'


def test_original_function_does_not_color_whole_file_as_copied(tmp_path):
    path=tmp_path/'mixed.py'
    path.write_text('def inherited():\n    return 1\ndef own():\n    return 2\n')
    item={'path':str(path),'function':'inherited','role':'Künstliche gemischte Datei'}
    def classify(root, value):
        return {'kind':'original_copy' if value.get('function') else 'unproven',
                'label':'Originalfunktion' if value.get('function') else 'Zuordnung offen','limits':[]}
    with patch('gui.pipeline_file_inventory.classify_origin',side_effect=classify) as called:
        rows=collect_file_inventory([{'id':'one','scripts':[item]}],tmp_path)
    assert rows[0]['Herkunftsstatus']=='unproven'
    assert rows[0]['Funktionen']=='inherited'
    assert 'function' not in called.call_args.args[1]


def test_real_selected_run_has_no_missing_native_exports():
    from gui import pipeline_model as model
    from gui.pipeline_file_flow import build_file_flow
    from gui.pipeline_execution_flow import build_execution_flow
    root=Path(r'C:\Forschungsarbeit\Opt_H2_Meric-h2')
    path=root/'outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a/runs/000_D0/runs/baseline/reference'
    pipeline=model.build_result_pipeline(root,path)
    rows=collect_file_inventory(build_file_flow(pipeline,root)['steps']+build_execution_flow(pipeline,root),root)
    exports=[r for r in rows if Path(r['Datei']).parent==path and Path(r['Datei']).name in {'summary.csv','hourly_operation.csv','validated_input.csv','run_metadata.json'}]
    assert len(exports)==4 and all(r['Statuscode']=='present' for r in exports)
    # Literature references discovered during the audit are separate physical
    # gaps; their absence must not be concealed by the available native data.
    missing=[r for r in rows if r['Statuscode']=='missing']
    assert all('/parameter_consistency_review/primary_sources/' in r['Datei'].replace('\\','/')
               and r['Datei'].endswith('.pdf') for r in missing)
