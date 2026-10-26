"""Synthetic interfaces; no fixture is an empirical historical emission value."""
from copy import deepcopy
from datetime import datetime, timezone
import math
from unittest.mock import patch

import pandas as pd
import pytest

import h2_dynamic_emissions as dynamic


@pytest.fixture
def sample():
    factors = [{'timestamp': '2023-12-31T23:00:00Z', 'factor_kg_co2e_per_mwh': '140.84'},
               {'timestamp': '2024-01-01T00:00:00Z', 'factor_kg_co2e_per_mwh': '12.3'}]
    binding = {'release_id': dynamic.RELEASE_IDS['hamburg_moorburg'], 'provider': 'Electricity Maps',
        'source_zone': 'DE', 'model_calendar_zone': 'DE_LU', 'assessment_scope': 'Synthetic provider reference scope',
        'source_files': [{'file': 'synthetic.csv', 'sha256': 'a' * 64}], 'quality_counts': {'SourceNotEstimated': 2},
        'receipt_sha256': 'b' * 64, 'normalized_sha256': 'c' * 64, 'method_version': 'synthetic fixture',
        'limitations': ['Synthetic software fixture, not a research-data claim.'], 'bound_files': {}}
    source = dynamic.operational_source('hamburg_moorburg', binding)
    frame = pd.DataFrame({'timestamp': [r['timestamp'] for r in factors],
                          'grid_emission_factor': [float(r['factor_kg_co2e_per_mwh']) for r in factors]})
    return factors, binding, source, frame


def test_valid_hourly_series_preserves_source_and_input(sample):
    factors, binding, source, frame = sample
    before, original = deepcopy(source), frame.copy(deep=True)
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        assert dynamic.validate_dynamic_input(frame, source) == binding
    assert source == before
    pd.testing.assert_frame_equal(frame, original)


@pytest.mark.parametrize('key,value', [('provider', 'unapproved'), ('source_zone', 'DE_LU'),
    ('release_id', 'wrong'), ('site_id', 'unknown'), ('normalized_sha256', 'd' * 64),
    ('release_receipt_sha256', 'e' * 64), ('reference_year', 2023), ('unit', 'kg/kWh'),
    ('temporal_resolution', 'annual_constant'), ('complete_h2_lca', True),
    ('limitations', []), ('method', 'hidden_static_fallback')])
def test_source_contract_change_is_rejected(sample, key, value):
    factors, binding, source, frame = sample
    source[key] = value
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        with pytest.raises(ValueError):
            dynamic.validate_dynamic_input(frame, source)


@pytest.mark.parametrize('value', [0, 140.85, float('nan'), float('inf'), True])
def test_changed_missing_or_invalid_factor_rejected(sample, value):
    factors, binding, source, frame = sample
    frame['grid_emission_factor'] = frame['grid_emission_factor'].astype(object)
    frame.loc[0, 'grid_emission_factor'] = value
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        with pytest.raises(ValueError):
            dynamic.validate_dynamic_input(frame, source)


@pytest.mark.parametrize('stamp', ['2024-01-01T00:00:00Z', '2023-12-31T23:00:00'])
def test_shifted_or_naive_stamp_rejected(sample, stamp):
    factors, binding, source, frame = sample
    frame.loc[0, 'timestamp'] = stamp
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        with pytest.raises(ValueError):
            dynamic.validate_dynamic_input(frame, source)


def test_legacy_factor_contract_remains_explicitly_supported():
    assert dynamic.validate_dynamic_input(pd.DataFrame(), {'method': 'static_annual_national_net_generation_proxy'}) == {}


def test_double_parser_rounding_is_not_an_emission_adjustment(sample):
    factors, binding, source, frame = sample
    frame.loc[0, 'grid_emission_factor'] = math.nextafter(float('140.84'), math.inf)
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        dynamic.validate_dynamic_input(frame, source)
    frame.loc[0, 'grid_emission_factor'] = 140.84000001
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        with pytest.raises(ValueError):
            dynamic.validate_dynamic_input(frame, source)


def test_missing_calendar_row_rejected(sample):
    factors, binding, source, frame = sample
    with patch.object(dynamic, 'load_registered_hourly_factors', return_value=(factors, binding)):
        with pytest.raises(ValueError):
            dynamic.validate_dynamic_input(frame.iloc[:1], source)
