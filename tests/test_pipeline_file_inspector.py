"""Real-file presentation acceptance; no optimizer, writer or network call."""
from pathlib import Path
from unittest.mock import patch

from gui import pipeline_model as model
from gui import pipeline_file_inspector as inspector
from gui.pipeline_execution_flow import build_execution_flow
from gui.pipeline_file_flow import build_file_flow
from gui.pipeline_origins import classify_origin

ROOT=Path(r'C:\Forschungsarbeit\Opt_H2_Meric-h2')
BATTERY=ROOT/'outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a/runs/000_D0/runs/baseline/reference'
HUELVA=ROOT/'outputs_h2/gui_runs/20261019_200910UTC_4d3a15324dc4/runs/000_D0/runs/baseline/reference'


def test_real_zero_battery_adds_exact_frozen_functions_and_original_cost_source():
    with patch('subprocess.run',side_effect=AssertionError('No process allowed')),patch('subprocess.Popen',side_effect=AssertionError('No process allowed')):
        pipeline=model.build_result_pipeline(ROOT,BATTERY)
        steps=inspector.attach_explanation_material(build_execution_flow(pipeline,ROOT),pipeline,ROOT)
    ready=next(s for s in steps if s['id']=='ready_inputs')
    optimization=next(s for s in steps if s['id']=='optimization')
    crf=next(s for s in optimization['scripts'] if s.get('function')=='calc_crf')
    assert not any(s.get('function')=='calc_crf' for s in ready['scripts'])
    assert '/evidence/code/' in crf['path'].replace('\\','/')
    assert classify_origin(ROOT,crf)['kind']=='original_copy'
    assert classify_origin(ROOT,crf)['scope']=='function'
    material=ready['source_material'][0]
    assert material['binding']=='retrospective_source_material'
    assert classify_origin(ROOT,material)['kind']=='original_copy'
    assert material not in ready['inputs']


def test_real_historical_nonbattery_gets_no_unproven_battery_material():
    pipeline=model.build_result_pipeline(ROOT,HUELVA)
    original=build_execution_flow(pipeline,ROOT)
    projected=inspector.attach_explanation_material(original,pipeline,ROOT)
    assert original==projected
    assert not any(s.get('source_material') for s in projected)


def test_readable_document_keeps_actual_raw_files_but_not_technical_receipts():
    pipeline=model.build_result_pipeline(ROOT,HUELVA)
    steps=build_file_flow(pipeline,ROOT)['steps']+build_execution_flow(pipeline,ROOT)
    for number,step in enumerate(steps,1):step['number']=number
    document=inspector.readable_document({'context_hash':pipeline['context_hash'],'steps':steps},ROOT).decode('utf-8')
    assert 'huelva_la_rabida_era5_2024_padded.json' in document
    assert 'run_metadata.json' not in document
    assert 'plan.json' not in document
    assert 'prepare_eu_historical_data.py' in document
    assert 'summary.csv' in document
    assert pipeline['context_hash'] in document


def test_actual_parameters_are_readable_without_json_text():
    pipeline=model.build_result_pipeline(ROOT,BATTERY)
    table=inspector.readable_parameters(pipeline)
    assert {'Parameter','Verwendeter Wert','Einheit'}<=set(table)
    row=table.loc[table.Parameter.eq('battery.real_wacc_fraction')]
    assert len(row)==1 and float(row['Verwendeter Wert'].iloc[0])==0.033


def test_parameter_file_values_do_not_become_different_run_values():
    item={'path':str(ROOT/'input_data/h2_battery_cost_basis.json'),'role':'Batteriekostenbasis'}
    table,notes=inspector.parameter_file_values(ROOT,item,'hamburg_moorburg')
    row=table.loc[table['Feld in der Datei'].eq('finance.battery_wacc_fraction')]
    assert len(row)==1
    assert row['Gespeicherter Wert'].iloc[0]=='nicht angegeben'
    assert any('nicht durch Werte' in note for note in notes)


def test_real_installed_library_data_can_be_inspected_without_copying_or_execution():
    from gui.pipeline_readable_files import inspect_file
    path=Path(r'C:\Users\meric\anaconda3\envs\h2-model\Lib\site-packages\windpowerlib\oedb\power_curves.csv')
    assert path.is_file()
    item={'path':str(path),'role':'Aktuell installierte Leistungskurvenbibliothek','binding':'current_library_reference'}
    origin=classify_origin(ROOT,item)
    assert origin['id']=='external_package_file'
    allowed=inspector.approved_root(ROOT,item)
    assert allowed==path.parent
    with patch('subprocess.run',side_effect=AssertionError('No process allowed')):
        result=inspect_file(allowed,item)
    assert result['preview'] is not None
    assert result['csv_bytes']==path.read_bytes()


def test_arbitrary_external_file_does_not_gain_library_access(tmp_path):
    path=tmp_path/'not_a_package.csv'
    path.write_text('SYNTHETIC,1\n')
    assert inspector.approved_root(ROOT,{'path':str(path)})==ROOT.resolve()
