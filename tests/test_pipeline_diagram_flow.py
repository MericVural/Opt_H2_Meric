"""Saved-file-to-plot acceptance: real project cases, no optimization.

Every test named software_fixture is a deliberately artificial software guard.
It does not create or claim any new scientific model result.
"""
from __future__ import annotations

import hashlib
import importlib.abc
import io
import json
import os
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from gui import pipeline_diagram_flow as flow
from gui import pipeline_model as model


ROOT = Path(os.environ.get('H2_PIPELINE_REAL_ROOT',r'C:\Forschungsarbeit\Opt_H2_Meric-h2'))


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


class RejectSolverImports(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname in {'opt_hydrogen_functions','run_h2_sensitivity','run_h2_scenarios',
                        'run_single_site_h2','validate_h2_results','gurobipy','scipy.optimize'}:
            raise AssertionError('Plotting must not import a solver or runner: '+fullname)
        return None


@pytest.fixture(autouse=True)
def prohibit_solver_and_subprocess(monkeypatch):
    import subprocess
    blocker = RejectSolverImports()
    sys.meta_path.insert(0,blocker)
    def reject(*args,**kwargs):
        raise AssertionError('Plot rendering must not start subprocesses')
    monkeypatch.setattr(subprocess,'run',reject)
    monkeypatch.setattr(subprocess,'Popen',reject)
    yield
    sys.meta_path.remove(blocker)
    plt.close('all')


@pytest.fixture(scope='module')
def pipelines():
    paths = {
        'hamburg':ROOT/'outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a/runs/000_D0/runs/baseline/reference',
        'huelva':ROOT/'outputs_h2/gui_runs/20261019_200910UTC_4d3a15324dc4/runs/000_D0/runs/baseline/reference',
        'namibia':ROOT/'outputs_h2/namibia_case_study/scenarios_wacc11/S0_reference',
    }
    for directory in paths.values():
        if not (directory/'summary.csv').is_file():
            pytest.skip('Required actual project export unavailable; no fabricated scientific replacement')
    return {name:model.build_result_pipeline(ROOT,directory) for name,directory in paths.items()}


def test_real_diagram_support_follows_actual_native_fields(pipelines):
    assert set(flow.diagram_options(pipelines['hamburg'])) == {'lcoh','costs','capacities','emissions','hourly','battery_carbon'}
    for site in ('huelva','namibia'):
        assert set(flow.diagram_options(pipelines[site])) == {'lcoh','costs','capacities','emissions','hourly'}


@pytest.mark.parametrize('chart',['lcoh','costs','capacities','emissions','hourly','battery_carbon'])
def test_real_hamburg_each_supported_diagram_has_concrete_native_path(pipelines,chart):
    pipeline = pipelines['hamburg']
    recipe = flow.build_diagram_flow(pipeline,ROOT,chart,start=24,hours=48,timezone='Europe/Berlin')
    assert recipe['status'] == 'ready'
    assert recipe['context_hash'] == pipeline['context_hash']
    assert recipe['result_basis'] == 'native_saved_export'
    assert recipe['display_assessment_used'] is False
    assert len(recipe['steps']) == 6
    assert [step['id'] for step in recipe['steps']] == ['selected_execution','native_export','bind_rows','graphic_data','plot','display_export']
    paths = {Path(a['path']).name:Path(a['path']) for a in recipe['artifacts']}
    assert {'summary.csv','run_metadata.json','validated_input.csv'} <= set(paths)
    assert paths['summary.csv'].parent == Path(pipeline['context']['result_directory'])
    assert recipe['output_artifact']['existing_native_png_claimed'] is False
    assert recipe['output_artifact']['stored_path'] is None
    assert recipe['calculations']
    assert '_prepare' in {ref['function'] for ref in recipe['steps'][3]['scripts']}
    for ref in recipe['scripts']:
        assert Path(ref['path']).is_file()
        assert ref['sha256'] == hashlib.sha256(Path(ref['path']).read_bytes()).hexdigest()
        assert ref['line'] > 0
        assert ref['historical_chart_execution_proved'] is False
    for step in recipe['steps'][-3:]:
        assert not step['title'][0].isdigit()
        for artifact in [*step['inputs'],*step['outputs']]:
            if not artifact.get('path'):
                assert artifact['binding'] == 'in_memory_not_a_file'
                assert artifact['role']
    export_step = recipe['steps'][-1]
    assert not any(ref.get('function') == 'remember_figure' for ref in export_step['scripts'])
    assert any(ref.get('function') == 'render' and Path(ref['path']).name == 'pipeline_file_view.py' for ref in export_step['scripts'])
    figure,data = flow.render_diagram(pipeline,ROOT,chart,start=24,hours=48,timezone='Europe/Berlin')
    assert figure.axes
    assert len(data) == (48 if chart in {'hourly','battery_carbon'} else 1)
    assert data.__pipeline_context_hash.eq(pipeline['context_hash']).all()
    assert data.__pipeline_source_result_directory.eq(pipeline['context']['result_directory']).all()
    assert data.attrs['exact_data_origin'] in {'figure._h2_plot_data','exact_frame_passed_to_existing_native_plot_function'}
    # Actual formats are serializable from this on-demand figure, not an old PNG.
    png = io.BytesIO()
    figure.savefig(png,format='png',dpi=60)
    assert png.getvalue().startswith(b'\x89PNG')
    assert data.to_csv(index=False)


@pytest.mark.parametrize('site,chart',[('huelva','costs'),('huelva','emissions'),('namibia','lcoh'),('namibia','capacities'),('namibia','hourly')])
def test_real_additional_sites_keep_their_own_native_values(pipelines,site,chart):
    pipeline = pipelines[site]
    figure,data = flow.render_diagram(pipeline,ROOT,chart,start=10,hours=24)
    assert figure.axes
    if chart == 'hourly':
        native = pd.read_csv(Path(pipeline['context']['result_directory'])/'hourly_operation.csv')
        assert data.timestamp.iloc[0] == pd.to_datetime(native.timestamp.iloc[10],utc=True)
        np.testing.assert_allclose(data.h2_demand_kg,native.h2_demand_kg.iloc[10:34])
    else:
        assert data.lcoh_eur_per_kg_h2.iloc[0] == pipeline['summary']['lcoh_eur_per_kg_h2']
        assert data.objective_eur_per_year.iloc[0] == pipeline['summary']['objective_eur_per_year']
    assert data.__pipeline_source_result_directory.eq(pipeline['context']['result_directory']).all()


def test_real_cost_bars_use_delivered_hydrogen_and_native_cost_positions(pipelines):
    pipeline = pipelines['hamburg']
    recipe = flow.build_diagram_flow(pipeline,ROOT,'costs')
    costs = [c for c in recipe['calculations'] if c['id'].startswith('cost_')]
    assert costs
    for calculation in costs:
        annual = sum(float(pipeline['summary'][field]) for field in calculation['fields'])
        assert calculation['annual_cost_eur_per_year'] == pytest.approx(annual)
        assert calculation['denominator_kg_h2_per_year'] == pipeline['summary']['annual_h2_delivered_kg']
        assert calculation['value'] == pytest.approx(annual/pipeline['summary']['annual_h2_delivered_kg'])
    assert sum(c['value'] for c in costs) == pytest.approx(pipeline['summary']['lcoh_eur_per_kg_h2'],abs=1e-8)


def test_real_hourly_stock_and_carbon_account_do_not_restart_at_selection(pipelines):
    pipeline = pipelines['hamburg']
    _,data = flow.render_diagram(pipeline,ROOT,'battery_carbon',start=300,hours=24)
    native = pd.read_csv(Path(pipeline['context']['result_directory'])/'hourly_operation.csv')
    for field in flow.CARBON_FIELDS:
        np.testing.assert_allclose(data[field],native[field].iloc[300:324])
    assert str(data.selection_actual_start_utc.iloc[0]) == pd.to_datetime(native.timestamp.iloc[300],utc=True).isoformat()
    assert data.selection_hours.eq(24).all()


def test_real_hourly_legacy_does_not_claim_battery_plot_function(pipelines):
    recipe = flow.build_diagram_flow(pipelines['namibia'],ROOT,'hourly',hours=24)
    assert 'battery_operation_figure' not in {ref['function'] for ref in recipe['scripts']}
    assert 'hourly_figure' in {ref['function'] for ref in recipe['scripts']}


def test_real_attached_later_assessment_does_not_replace_native_emissions(pipelines):
    # Explicit synthetic attachment tests policy only; no reassessment is executed.
    pipeline = dict(pipelines['hamburg'])
    pipeline['display_assessment'] = {'kind':'synthetic software policy guard','values':{
        'operational_emission_intensity_kg_co2e_per_kg_h2':999999}}
    recipe = flow.build_diagram_flow(pipeline,ROOT,'emissions')
    _,data = flow.render_diagram(pipeline,ROOT,'emissions')
    field = 'operational_emission_intensity_kg_co2e_per_kg_h2'
    assert data[field].iloc[0] == pipeline['summary'][field]
    assert data[field].iloc[0] != 999999
    assert recipe['display_assessment_used'] is False
    assert 'eigener Schritt' in recipe['display_assessment_notice']


def test_software_fixture_configured_mode_has_no_result_or_png():
    pipeline = {'mode':'configured','context_hash':'synthetic-software-fixture'}
    assert flow.diagram_options(pipeline) == {}
    recipe = flow.build_diagram_flow(pipeline,ROOT,'lcoh')
    assert recipe['status'] == 'not_computed'
    assert recipe['steps'] == recipe['calculations'] == []
    assert recipe['output_artifact']['existing_native_png_claimed'] is False
    with pytest.raises(ValueError,match='kein gespeichertes'):
        flow.render_diagram(pipeline,ROOT,'lcoh')


def test_software_fixture_selection_mismatch_is_not_silently_plotted(pipelines):
    pipeline = dict(pipelines['namibia'])
    pipeline['summary'] = dict(pipeline['summary'],lcoh_eur_per_kg_h2=123456)
    with pytest.raises(ValueError,match='unterschiedliche native Werte'):
        flow.render_diagram(pipeline,ROOT,'lcoh')


def test_software_fixture_stale_metadata_hash_is_rejected(pipelines):
    pipeline = dict(pipelines['namibia'])
    pipeline['context'] = dict(pipeline['context'],metadata_sha256='0'*64)
    with pytest.raises(ValueError,match='geändert'):
        flow.build_diagram_flow(pipeline,ROOT,'lcoh')


def test_software_fixture_unsupported_battery_chart_is_not_invented(pipelines):
    with pytest.raises(ValueError,match='nicht unterstützt'):
        flow.render_diagram(pipelines['namibia'],ROOT,'battery_carbon')


def test_software_fixture_figure_exact_plot_data_is_preferred(pipelines,monkeypatch):
    exact = pd.DataFrame({'synthetic_software_graphics_value':[31,47]})
    def synthetic_plot(data,**kwargs):
        figure,_ = plt.subplots()
        figure._h2_plot_data = exact
        return figure
    monkeypatch.setitem(flow.FUNCTIONS,'lcoh',synthetic_plot)
    _,data = flow.render_diagram(pipelines['namibia'],ROOT,'lcoh')
    pd.testing.assert_frame_equal(data,exact)
    assert data.attrs['exact_data_origin'] == 'figure._h2_plot_data'


@pytest.mark.parametrize('start,hours',[(-1,24),(0,0),(0,9000),(99999,24)])
def test_software_fixture_bad_window_is_rejected(pipelines,start,hours):
    with pytest.raises(ValueError):
        flow.render_diagram(pipelines['namibia'],ROOT,'hourly',start=start,hours=hours)
