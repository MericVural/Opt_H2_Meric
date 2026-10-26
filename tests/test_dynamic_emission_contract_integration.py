"""Synthetic file-chain contract tests; provider helper is explicitly mocked.

These tests establish integration and rejection behavior, not validity of any
empirical Electricity Maps factor or historical source contract.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import ModuleType

import numpy as np
import pandas as pd
import pytest


STAGE = Path(__file__).resolve().parents[1]


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, STAGE / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


runner = load_module('_dynamic_contract_runner_test', 'run_single_site_h2.py')
validator = load_module('_dynamic_contract_validator_test', 'validate_h2_results.py')
METHOD = 'electricitymaps_provider_direct_grid_contribution'


@pytest.fixture
def case(tmp_path, monkeypatch):
    frame = pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=24, freq='h', tz='UTC'),
        'pv_capacity_factor': np.ones(24), 'wind_capacity_factor': np.zeros(24),
        'electricity_price': np.full(24, 50.), 'h2_demand': np.full(24, 100.),
        'grid_emission_factor': np.arange(24, dtype=float) + 100.,
        'regulatory_grid_emission_factor': np.full(24, 60.),
    })
    sources = {role: {'source_description': 'Synthetic integration fixture, no empirical data',
        'reference_year': 2024, 'spatial_scope': 'synthetic', 'unit': 'kg_CO2e/MWh',
        'emissions_basis': 'Synthetic factor only'} for role in ('operational', 'regulatory')}
    sources['operational'].update(method=METHOD, provider='Electricity Maps',
        release_id='synthetic-release', source_zone='DE')
    binding = {'release_id': 'synthetic-release', 'source_zone': 'DE',
        'model_calendar_zone': 'DE_LU', 'metric_id': METHOD,
        'limitations': ['Synthetic limitation, not a provider scientific statement'],
        'assessment_scope': 'Synthetic Direct grid contribution, not full H2 LCA'}
    module = ModuleType('h2_dynamic_emissions')
    calls = []
    def validate(data, source):
        calls.append((data.copy(deep=True), deepcopy(source)))
        if source.get('method') != METHOD:
            raise ValueError('Synthetic method mismatch')
        if source.get('release_id') != 'synthetic-release':
            raise ValueError('Synthetic release mismatch')
        if source.get('source_zone') != 'DE':
            raise ValueError('Synthetic source zone mismatch')
        if pd.to_numeric(data['grid_emission_factor']).tolist() != frame['grid_emission_factor'].tolist():
            raise ValueError('Synthetic factor series mismatch')
        if not pd.to_datetime(data['timestamp'], utc=True).equals(frame['timestamp']):
            raise ValueError('Synthetic UTC series mismatch')
        return deepcopy(binding)
    module.validate_dynamic_input = validate
    monkeypatch.setitem(sys.modules, 'h2_dynamic_emissions', module)
    csv_path = tmp_path / 'synthetic_input.csv'
    frame.to_csv(csv_path, index=False)
    contract = {'schema_version': '1.0',
        'input_sha256': hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        'emission_factor_mode': 'explicit_separate_factors',
        'emission_factor_sources': sources}
    receipt = tmp_path / 'synthetic_input.metadata.json'
    receipt.write_text(json.dumps(contract), encoding='utf-8')
    return {'frame': frame, 'sources': sources, 'binding': binding, 'calls': calls,
        'csv': csv_path, 'receipt': receipt, 'contract': contract, 'tmp': tmp_path,
        'module': module}


def load_case(case):
    raw = pd.read_csv(case['csv'], dtype=str, keep_default_na=False)
    runner._load_emission_factor_metadata(raw, case['receipt'],
        hashlib.sha256(case['csv'].read_bytes()).hexdigest())
    return raw


def validation_arguments(case):
    raw = load_case(case)
    input_metadata = {'source_path': str(case['csv']),
        'emission_factor_metadata': raw.attrs['emission_factor_metadata'],
        'emission_factor_sources': deepcopy(case['sources']),
        'dynamic_emission_binding': deepcopy(case['binding'])}
    emissions = {'operational_metric_id': case['binding']['metric_id'],
        'operational_assessment_scope': case['binding']['assessment_scope'],
        'operational_source_limitations': deepcopy(case['binding']['limitations'])}
    return raw, input_metadata, emissions


def test_loader_checks_dynamic_chain_and_preserves_binding(case):
    raw = load_case(case)
    assert raw.attrs['dynamic_emission_binding'] == case['binding']
    assert len(case['calls']) == 1
    assert 'sensitivity_provenance' not in raw.attrs


@pytest.mark.parametrize('change', ['factor', 'release', 'zone', 'method', 'utc'])
def test_dynamic_contract_blocks_before_solver(case, monkeypatch, change):
    frame = case['frame'].copy()
    contract = deepcopy(case['contract'])
    if change == 'factor':
        frame.loc[0, 'grid_emission_factor'] += 1
    elif change == 'release':
        contract['emission_factor_sources']['operational']['release_id'] = 'wrong-release'
    elif change == 'zone':
        contract['emission_factor_sources']['operational']['source_zone'] = 'ES'
    elif change == 'method':
        contract['emission_factor_sources']['operational']['method'] = 'forged-method'
    else:
        frame['timestamp'] += pd.Timedelta(hours=1)
    frame.to_csv(case['csv'], index=False)
    contract['input_sha256'] = hashlib.sha256(case['csv'].read_bytes()).hexdigest()
    case['receipt'].write_text(json.dumps(contract), encoding='utf-8')
    def forbidden(*args, **kwargs):
        pytest.fail('Invalid dynamic source must be rejected before optimization')
    monkeypatch.setattr(runner, 'optimize_hydrogen_system', forbidden)
    with pytest.raises(runner.H2RunError, match='registrierten Quellenkette'):
        runner.run_single_site_h2(case['csv'], case['tmp'] / 'invalid-output',
            emission_factor_metadata_path=case['receipt'], solver_backend='scipy-highs')
    assert not (case['tmp'] / 'invalid-output').exists()


def test_short_solve_exports_bounded_dynamic_contract(case):
    artifacts = runner.run_single_site_h2(case['csv'], case['tmp'] / 'solved',
        emission_factor_metadata_path=case['receipt'], solver_backend='scipy-highs',
        require_separate_emission_factors=True)
    metadata = json.loads(artifacts.metadata_path.read_text(encoding='utf-8'))
    assert metadata['input']['dynamic_emission_binding'] == case['binding']
    emissions = metadata['result']['emissions']
    assert emissions['operational_metric_id'] == METHOD
    assert emissions['operational_assessment_scope'] == case['binding']['assessment_scope']
    assert emissions['operational_source_limitations'] == case['binding']['limitations']


def test_batch_and_full_validator_use_dynamic_chain(case, monkeypatch):
    import run_h2_scenarios as batch
    monkeypatch.setattr(batch, '_load_emission_factor_metadata', runner._load_emission_factor_metadata)
    monkeypatch.setattr(batch, 'run_single_site_h2', runner.run_single_site_h2)
    output = case['tmp'] / 'batch'
    batch.run_h2_scenarios(case['csv'], output,
        emission_factor_metadata_path=case['receipt'], solver_backend='scipy-highs',
        require_separate_emission_factors=True)
    result = validator.validate_h2_results(output, expected_hours=24)
    assert result.all_checks_passed
    checks = pd.read_csv(result.checks_path)
    dynamic = checks.loc[checks['check_id'] == 'dynamic_emission_source_chain']
    assert len(dynamic) == 3 and dynamic['passed'].all()

    metadata_path = output / 'S0_reference' / 'run_metadata.json'
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    metadata['input']['dynamic_emission_binding']['release_id'] = 'forged'
    metadata_path.write_text(json.dumps(metadata), encoding='utf-8')
    rejected = validator.validate_h2_results(output, expected_hours=24,
        output_directory=case['tmp'] / 'tampered-validation')
    assert not rejected.all_checks_passed
    failed = pd.read_csv(rejected.checks_path)
    dynamic_failures = failed.loc[(failed['check_id'] == 'dynamic_emission_source_chain') & ~failed['passed']]
    assert len(dynamic_failures) == 1


def test_nondynamic_loader_keeps_existing_contract(case):
    contract = deepcopy(case['contract'])
    contract['emission_factor_sources']['operational'].pop('method')
    contract['emission_factor_sources']['operational'].pop('provider')
    contract['emission_factor_sources']['operational'].pop('release_id')
    case['receipt'].write_text(json.dumps(contract), encoding='utf-8')
    raw = load_case(case)
    assert 'dynamic_emission_binding' not in raw.attrs
    assert not case['calls']


def test_sensitivity_contract_still_checks_identical_dynamic_factors(case):
    contract = deepcopy(case['contract'])
    contract.update(parent_input={'path': 'synthetic-parent'},
        case_transformation={'parameter': 'synthetic-override'},
        baseline_configuration={'path': 'synthetic-baseline'})
    case['receipt'].write_text(json.dumps(contract), encoding='utf-8')
    raw = load_case(case)
    assert raw.attrs['dynamic_emission_binding'] == case['binding']
    assert raw.attrs['sensitivity_provenance']['parent_input'] == contract['parent_input']


def test_validator_records_successful_chain_with_own_check(case):
    raw, input_metadata, emissions = validation_arguments(case)
    checks = []
    validator._check_dynamic_emission_source_chain(checks, 'reference', raw, input_metadata, emissions)
    assert len(checks) == 1 and checks[0]['passed']
    assert checks[0]['check_id'] == 'dynamic_emission_source_chain'


@pytest.mark.parametrize('change', ['factor', 'release', 'method', 'binding', 'scope', 'missing_contract', 'missing_binding'])
def test_validator_records_failure_instead_of_crashing(case, change):
    raw, input_metadata, emissions = validation_arguments(case)
    if change == 'factor':
        raw.loc[0, 'grid_emission_factor'] = '999'
    elif change == 'release':
        altered = deepcopy(case['contract'])
        altered['emission_factor_sources']['operational']['release_id'] = 'wrong-release'
        input_metadata['emission_factor_sources'] = deepcopy(altered['emission_factor_sources'])
        case['receipt'].write_text(json.dumps(altered), encoding='utf-8')
    elif change == 'method':
        altered = deepcopy(case['contract'])
        altered['emission_factor_sources']['operational']['method'] = 'forged-method'
        input_metadata['emission_factor_sources'] = deepcopy(altered['emission_factor_sources'])
        input_metadata.pop('dynamic_emission_binding')
        case['receipt'].write_text(json.dumps(altered), encoding='utf-8')
    elif change == 'binding':
        input_metadata['dynamic_emission_binding']['release_id'] = 'forged'
    elif change == 'scope':
        emissions['operational_assessment_scope'] = 'forged full H2 LCA'
    elif change == 'missing_contract':
        case['receipt'].unlink()
    else:
        input_metadata.pop('dynamic_emission_binding')
    checks = []
    validator._check_dynamic_emission_source_chain(checks, 'reference', raw, input_metadata, emissions)
    assert len(checks) == 1 and checks[0]['passed'] is False
    assert checks[0]['check_id'] == 'dynamic_emission_source_chain'


def test_validator_reads_dynamic_declaration_from_contract_when_export_removed(case):
    raw, input_metadata, emissions = validation_arguments(case)
    input_metadata['emission_factor_sources']['operational'].pop('method')
    input_metadata.pop('dynamic_emission_binding')
    checks = []
    validator._check_dynamic_emission_source_chain(checks, 'reference', raw, input_metadata, emissions)
    assert len(checks) == 1 and not checks[0]['passed']


def test_validator_does_not_add_dynamic_check_for_static_legacy_contract(case):
    raw, input_metadata, emissions = validation_arguments(case)
    contract = deepcopy(case['contract'])
    contract['emission_factor_sources']['operational'].pop('method')
    contract['emission_factor_sources']['operational'].pop('provider')
    contract['emission_factor_sources']['operational'].pop('release_id')
    case['receipt'].write_text(json.dumps(contract), encoding='utf-8')
    input_metadata['emission_factor_sources'] = contract['emission_factor_sources']
    input_metadata.pop('dynamic_emission_binding')
    checks = []
    validator._check_dynamic_emission_source_chain(checks, 'reference', raw, input_metadata, {})
    assert checks == []


@pytest.mark.parametrize('change', ['valid', 'factor', 'release', 'zone', 'method', 'utc'])
def test_real_dynamic_helper_checks_series_with_only_registered_loader_mocked(case, monkeypatch, change):
    """Exercise the actual helper; substitute only explicitly synthetic registry data."""
    helper_path = STAGE.parent / 'h2_dynamic_emissions.py'
    if not helper_path.is_file():
        # After installation this test lives in repo/tests and the module is at
        # repo root rather than in the parallel staging source directory.
        helper_path = STAGE / 'h2_dynamic_emissions.py'
    spec = importlib.util.spec_from_file_location('h2_dynamic_emissions', helper_path)
    real_helper = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, 'h2_dynamic_emissions', real_helper)
    spec.loader.exec_module(real_helper)
    binding = deepcopy(case['binding'])
    binding.update(release_id=real_helper.RELEASE_IDS['hamburg_moorburg'],
        source_files=[{'file': 'synthetic-fixture.csv', 'sha256': '0' * 64}],
        quality_counts={'SourceNotEstimated': 24}, receipt_sha256='1' * 64,
        normalized_sha256='2' * 64, method_version='Synthetic registry fixture only')
    factors = [{'timestamp': stamp.isoformat(), 'factor_kg_co2e_per_mwh': str(value)}
        for stamp, value in zip(case['frame']['timestamp'], case['frame']['grid_emission_factor'])]
    monkeypatch.setattr(real_helper, 'load_registered_hourly_factors',
        lambda site_id: (deepcopy(factors), deepcopy(binding)))
    contract = deepcopy(case['contract'])
    contract['emission_factor_sources']['operational'] = real_helper.operational_source('hamburg_moorburg', binding)
    contract['emission_factor_sources']['operational']['source_description'] = 'Synthetic registry integration fixture only'
    frame = case['frame'].copy()
    if change == 'factor':
        frame.loc[0, 'grid_emission_factor'] += 1
    elif change == 'release':
        contract['emission_factor_sources']['operational']['release_id'] = 'unregistered'
    elif change == 'zone':
        contract['emission_factor_sources']['operational']['source_zone'] = 'ES'
    elif change == 'method':
        contract['emission_factor_sources']['operational']['method'] = 'forged-method'
    elif change == 'utc':
        frame['timestamp'] += pd.Timedelta(hours=1)
    frame.to_csv(case['csv'], index=False)
    contract['input_sha256'] = hashlib.sha256(case['csv'].read_bytes()).hexdigest()
    case['receipt'].write_text(json.dumps(contract), encoding='utf-8')
    if change == 'valid':
        assert load_case(case).attrs['dynamic_emission_binding'] == binding
    else:
        with pytest.raises(runner.H2RunError, match='registrierten Quellenkette'):
            load_case(case)
