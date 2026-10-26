"""Bound Electricity Maps Direct factors for active EU inputs and assessments.

This module changes no objective, dispatch, regulatory factor or source value.
The curated provider metric retains its documented gas/geographic limits.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

METHOD = 'electricitymaps_provider_direct_grid_contribution'
REPO_ROOT = Path(__file__).resolve().parent
RELEASE_IDS = {
    'hamburg_moorburg': 'electricitymaps-direct-consumption-2024-de-snapshot-20260210-v2',
    'huelva_la_rabida': 'electricitymaps-direct-consumption-2024-es-snapshot-20260210-v2',
}
SITE_ZONES = {'hamburg_moorburg': ('DE', 'DE_LU'), 'huelva_la_rabida': ('ES', 'ES')}
_CACHE = {}


def _sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _stamp(raw):
    if hasattr(raw, 'to_pydatetime'):
        raw = raw.to_pydatetime()
    value = raw if isinstance(raw, datetime) else datetime.fromisoformat(str(raw))
    if value.tzinfo is None:
        raise ValueError('Dynamic factor matching requires explicitly zoned UTC model timestamps.')
    return value.astimezone(timezone.utc)


def load_registered_hourly_factors(site_id, model_year=2024):
    """Return verified factors and source binding; recheck every cached file hash."""
    if model_year == 2023:
        from eu_local_2023 import load_factors
        return load_factors(site_id, REPO_ROOT)
    if model_year != 2024:
        raise ValueError('No registered factors for the requested model year.')
    if site_id not in RELEASE_IDS:
        raise ValueError('No approved Electricity Maps release for this site.')
    release_id = RELEASE_IDS[site_id]
    source_zone, calendar_zone = SITE_ZONES[site_id]
    if release_id in _CACHE:
        factors, binding = _CACHE[release_id]
        if any(_sha(path) != expected for path, expected in binding['bound_files'].items()):
            _CACHE.pop(release_id, None)
            raise ValueError('Dynamic emission source changed after its verified load.')
        return deepcopy(factors), deepcopy(binding)
    import reassess_h2_grid_emissions as source_reader
    watched = {}
    factors, binding = source_reader.registered_factors(release_id, calendar_zone, watched)
    if (len(factors) != 8784 or binding.get('provider') != 'Electricity Maps'
            or binding.get('source_zone') != source_zone or binding.get('metric_id') != METHOD):
        raise ValueError('Registered Electricity Maps metric/site/calendar differs.')
    registry = json.loads(source_reader.RELEASE_REGISTRY.read_text(encoding='utf-8'))
    registration = registry['releases'][release_id]
    receipt_path = source_reader.REPO_ROOT / registration['receipt']
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    if _sha(receipt_path) != registration['sha256']:
        raise ValueError('Registered receipt changed during source loading.')
    binding.update(site_id=site_id, method=METHOD, model_year=2024,
        interval_start_utc='2023-12-31T23:00:00Z',
        interval_end_utc_exclusive='2024-12-31T23:00:00Z', interval_minutes=60,
        source_files=deepcopy(receipt['source_files']), normalized_sha256=binding['csv_sha256'],
        bound_files=watched)
    if any(_sha(path) != expected for path, expected in watched.items()):
        raise ValueError('Dynamic source files changed during source verification.')
    _CACHE[release_id] = (deepcopy(factors), deepcopy(binding))
    return factors, binding


def operational_source(site_id, binding):
    """Source contract, preserving provider scope and the separate market zone."""
    return {
        'source_description': 'Electricity Maps historical provider-reported Direct carbon intensity, flow-traced consumption mix',
        'source_url': 'https://www.electricitymaps.com/data/methodology',
        'provider': 'Electricity Maps', 'method': METHOD, 'metric_id': METHOD,
        'release_id': binding.get('release_id', RELEASE_IDS[site_id]),
        'reference_year': binding.get('model_year', 2024), 'application_year': binding.get('model_year', 2024),
        'spatial_scope': binding['source_zone'], 'source_zone': binding['source_zone'],
        'model_calendar_zone': binding['model_calendar_zone'], 'site_id': site_id,
        'unit': 'kg_CO2e/MWh', 'temporal_resolution': 'hourly', 'interval_semantics': 'interval_start',
        'emissions_basis': binding['assessment_scope'], 'source_refs': ['Q028', 'Q029', 'Q030', 'Q031', 'Q032'],
        'source_files': deepcopy(binding['source_files']), 'quality_counts': deepcopy(binding['quality_counts']),
        'release_receipt_sha256': binding['receipt_sha256'], 'normalized_sha256': binding['normalized_sha256'],
        'method_version': binding['method_version'], 'limitations': deepcopy(binding['limitations']),
        'complete_h2_lca': False, 'independent_empirical_provider_validation': False,
    }


def validate_dynamic_input(data, source):
    """Validate selected dynamic factors against their full registered originals.

Non-dynamic contracts retain their existing validation. For DataFrame floats,
eight representable steps accommodate CSV-to-double parser rounding only;
this is not a factor adjustment, scientific uncertainty or missing-value rule.
Original CSV strings in preparation/release remain compared exactly.
"""
    if not isinstance(source, dict):
        return {}
    if source.get('method') != METHOD:
        if (source.get('provider') == 'Electricity Maps'
                or str(source.get('release_id', '')).startswith('electricitymaps-')):
            raise ValueError('Electricity Maps source must retain its explicit approved Direct method.')
        return {}
    site_id = source.get('site_id')
    year = source.get('application_year')
    allowed = RELEASE_IDS
    if year == 2023:
        from eu_local_2023 import RELEASE_IDS as allowed
    if year not in (2023, 2024) or site_id not in allowed or source.get('release_id') != allowed[site_id]:
        raise ValueError('Dynamic source site/release is not registered for this model.')
    factors, binding = (load_registered_hourly_factors(site_id, 2023) if year == 2023
                        else load_registered_hourly_factors(site_id))
    expected = operational_source(site_id, binding)
    for key in ('provider', 'method', 'metric_id', 'release_id', 'reference_year', 'application_year',
                'spatial_scope', 'source_zone', 'model_calendar_zone', 'unit', 'temporal_resolution',
                'interval_semantics', 'release_receipt_sha256', 'normalized_sha256', 'source_files',
                'quality_counts', 'method_version', 'emissions_basis', 'source_refs',
                'limitations', 'complete_h2_lca', 'independent_empirical_provider_validation'):
        if source.get(key) != expected[key]:
            raise ValueError(f'Dynamic operational source contract differs at {key}.')
    if len(data) != len(factors) or not {'timestamp', 'grid_emission_factor'} <= set(data.columns):
        raise ValueError('Dynamic operational input needs all registered model hours.')
    for stamp, value, row in zip(data['timestamp'], data['grid_emission_factor'], factors):
        if _stamp(stamp) != _stamp(row['timestamp']):
            raise ValueError('Dynamic factor/model UTC intervals differ; no positional shifting is allowed.')
        if isinstance(value, bool):
            raise ValueError('Boolean dynamic emission factor.')
        actual, wanted = float(value), float(row['factor_kg_co2e_per_mwh'])
        if not math.isfinite(actual) or abs(actual - wanted) > 8 * math.ulp(wanted):
            raise ValueError('Dynamic factor differs from the registered original value.')
    return binding
