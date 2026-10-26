"""Strict, offline adapters for the user-supplied 2023 EU source files.

The input manifest pins the originals. No download, filling, year relabelling,
price clipping or quality-flag upgrade is allowed. Weather timing, renewable
models and demand definitions reuse the established EU implementation.
"""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd

from eu_historical_data import adapt_open_meteo_weather, local_year_index
from prepare_electricitymaps_emission_factors import HEADER, source_stamp, factor

ROOT = Path(__file__).resolve().parent
MANIFEST = 'input_data/h2_eu_2023_sources.json'
OUTPUT = 'outputs_h2/eu_case_studies/historical_2023/local_sources_20261025'
SITES = {'hamburg_moorburg': ('DE', 'DE_LU', 'Europe/Berlin'),
         'huelva_la_rabida': ('ES', 'ES', 'Europe/Madrid')}
RELEASE_IDS = {site: f'electricitymaps-direct-consumption-2023-{zone.lower()}-snapshot-20260210-v1'
               for site, (zone, _, _) in SITES.items()}


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def bound(root, record, watched):
    path = (root / record['file']).resolve()
    require(path.is_relative_to(root.resolve()), 'Source binding escapes the model repository.')
    require(sha(path) == record['sha256'], f'Source hash changed: {record["file"]}')
    watched[str(path)] = record['sha256']
    return path


def original_sources(root=ROOT):
    path = root / MANIFEST
    manifest = read_json(path)
    require(manifest['schema_version'] == 'eu-local-2023-sources-1', 'Unsupported 2023 source manifest.')
    watched = {str(path.resolve()): sha(path)}
    paths = {key: bound(root, record, watched) for key, record in manifest['files'].items()}
    return manifest, paths, watched


def read_weather(path, target):
    rows = list(csv.reader(io.StringIO(Path(path).read_text(encoding='utf-8-sig'), newline='')))
    require(rows[0] == ['latitude','longitude','elevation','utc_offset_seconds','timezone','timezone_abbreviation'],
            'Unexpected Open-Meteo CSV metadata header.')
    meta = dict(zip(rows[0], rows[1], strict=True))
    require(meta['timezone'] in ('GMT','UTC') and meta['utc_offset_seconds'] == '0', 'Weather must explicitly use UTC.')
    require(rows[2] == [], 'Unexpected Open-Meteo CSV preamble.')
    fields = [('temperature_2m','°C'), ('surface_pressure','hPa'), ('wind_speed_10m','m/s'),
              ('shortwave_radiation','W/m²'), ('direct_normal_irradiance','W/m²'), ('diffuse_radiation','W/m²')]
    require(rows[3] == ['time']+[f'{name} ({unit})' for name,unit in fields], 'Unexpected weather columns or units.')
    require(all(len(row) == 7 for row in rows[4:]), 'Malformed weather row.')
    payload = {'timezone': meta['timezone'], 'utc_offset_seconds': 0,
               'hourly_units': {'time':'iso8601', **dict(fields)},
               'hourly': {'time':[row[0] for row in rows[4:]]}}
    for position, (name, _) in enumerate(fields, 1):
        payload['hourly'][name] = [float(row[position]) for row in rows[4:]]
    grid = {key: float(meta[key]) for key in ('latitude','longitude','elevation')}
    return adapt_open_meteo_weather(payload, target), grid


def read_smard(path, target):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter=';')
        columns = reader.fieldnames
        require(columns[:2] == ['Datum von','Datum bis'], 'SMARD interval columns differ.')
        price_columns = [name for name in columns if name.startswith('Deutschland/Luxemburg [€/MWh]')]
        require(len(price_columns) == 1, 'SMARD needs exactly one DE/LU EUR/MWh price column.')
        rows = list(reader)
    require(len(rows) == len(target), 'SMARD must cover the complete 2023 local year.')
    starts = target.tz_convert('Europe/Berlin').strftime('%d.%m.%Y %H:%M')
    # In this supplied export, Datum bis is the naive local start label +1h,
    # including both DST transitions. The complete ordered start labels carry
    # the actual UTC interval identity; the end label is not localized again.
    ends = (target.tz_convert('Europe/Berlin').tz_localize(None)+pd.Timedelta(hours=1)).strftime('%d.%m.%Y %H:%M')
    # Both labels are checked for every interval, including the repeated DST
    # hour. A mere positional mapping to another year cannot pass this gate.
    require([r['Datum von'] for r in rows] == list(starts), 'SMARD start labels/order/DST differ.')
    require([r['Datum bis'] for r in rows] == list(ends), 'SMARD end labels/order/DST differ.')
    values = np.array([float(r[price_columns[0]].replace('.','').replace(',','.')) for r in rows])
    require(np.isfinite(values).all(), 'Missing/nonfinite SMARD prices.')
    return values


def read_ember(path, parent_path, target):
    def read(source):
        with Path(source).open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            require(reader.fieldnames == ['Country','ISO3 Code','Datetime (UTC)','Datetime (Local)','Price (EUR/MWhe)'],
                    'Unexpected Ember CSV fields or price unit.')
            rows = list(reader)
        require(all(r['Country'] == 'Spain' and r['ISO3 Code'] == 'ESP' for r in rows), 'Ember country differs.')
        stamps = pd.DatetimeIndex(pd.to_datetime([r['Datetime (UTC)'] for r in rows], utc=True))
        require(not stamps.has_duplicates and stamps.is_monotonic_increasing, 'Ember timestamps duplicate/unordered.')
        return rows, stamps
    rows, stamps = read(path)
    parent, parent_stamps = read(parent_path)
    require(stamps.equals(target), 'Ember subset is not the complete local 2023 calendar.')
    parent_map = dict(zip(parent_stamps, parent))
    require(all(parent_map.get(t) == r for t,r in zip(target,rows)), 'Ember subset differs from original parent export.')
    local = pd.DatetimeIndex(pd.to_datetime([r['Datetime (Local)'] for r in rows]))
    require(local.equals(target.tz_convert('Europe/Madrid').tz_localize(None)), 'Ember UTC/local timestamp mismatch.')
    values = np.array([float(r['Price (EUR/MWhe)']) for r in rows])
    require(np.isfinite(values).all(), 'Missing/nonfinite Ember prices.')
    return values


def read_emissions(paths, site_id, root=ROOT):
    zone, market, tz = SITES[site_id]
    target = local_year_index(2023, tz)
    wanted, selected = set(target.to_pydatetime()), {}
    for year in (2022,2023):
        path = paths[f'emissions_{zone}_{year}']
        digest = sha(path)
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            require(tuple(reader.fieldnames) == HEADER, 'Electricity Maps original header changed.')
            rows = list(reader)
        start = datetime(year,1,1,tzinfo=timezone.utc)
        require(len(rows) == 8760, 'Incomplete Electricity Maps UTC source year.')
        for offset, row in enumerate(rows):
            stamp = source_stamp(row['Datetime (UTC)'], offset+2)
            require(stamp == start+timedelta(hours=offset) and row['Zone id'] == zone,
                    'Electricity Maps calendar/order/zone changed.')
            value = factor(row[HEADER[4]], offset+2, HEADER[4])
            require(value is not None, 'Missing provider Direct factor.')
            estimated = row['Data estimated'].lower()
            require(estimated in ('true','false'), 'Unknown provider estimation flag.')
            if stamp not in wanted:
                continue
            require(stamp not in selected, 'Duplicate target emission interval.')
            selected[stamp] = {'timestamp': stamp.isoformat().replace('+00:00','Z'),
                'factor_kg_co2e_per_mwh': row[HEADER[4]],
                'quality_status': 'SourceEstimated' if estimated == 'true' else 'SourceNotEstimated',
                'factor_source_file': str(path.relative_to(root)).replace('\\','/'),
                'factor_source_sha256': digest, 'factor_source_csv_row': str(offset+2),
                'factor_source_timestamp_raw': row['Datetime (UTC)'], 'factor_source_value_raw': row[HEADER[4]],
                'factor_source_column': HEADER[4], 'factor_source_estimated_raw': row['Data estimated'],
                'factor_source_estimation_method': row['Data estimation method'],
                'factor_source_data_source': row['Data source']}
    require(set(selected) == wanted, 'Electricity Maps target coverage incomplete.')
    return [selected[t] for t in target.to_pydatetime()]


def load_factors(site_id, root=ROOT, *, require_release=True):
    """Independently match every prepared factor to its original CSV record."""
    registry_path = root/'input_data/h2_dynamic_factor_releases.json'
    registration = read_json(registry_path)['releases'][RELEASE_IDS[site_id]]
    watched = {str(registry_path.resolve()):sha(registry_path)}
    receipt_path = bound(root, {'file':registration['receipt'], 'sha256':registration['sha256']}, watched)
    receipt = read_json(receipt_path)
    require(receipt['schema_version'] == 'electricitymaps-local-2023-release-1', 'Unsupported local factor receipt.')
    require(receipt['site_id'] == site_id and receipt['release_id'] == RELEASE_IDS[site_id], 'Wrong factor receipt site/year.')
    bound(root, receipt['manifest'], watched)
    for record in receipt['processing_code']:
        bound(root, record, watched)
    review = read_json(bound(root, receipt['decision'], watched))
    manifest, paths, original_watch = original_sources(root)
    watched.update(original_watch)
    factors = read_emissions(paths, site_id, root)
    normalized_path = bound(root, receipt['normalized'], watched)
    with normalized_path.open(encoding='utf-8', newline='') as stream:
        prepared = list(csv.DictReader(stream))
    require(prepared == factors, 'Prepared factors differ from the supplied originals.')
    quality_counts = dict(Counter(r['quality_status'] for r in factors))
    require(quality_counts == receipt['quality_counts'], 'Factor quality counts changed.')
    estimated = [r['timestamp'] for r in factors if r['quality_status'] == 'SourceEstimated']
    require(estimated == receipt['estimated_intervals_utc'], 'Estimated factor intervals changed.')
    policy = review['sites'][site_id]
    if require_release:
        require(policy['status'] == 'released', '2023 factor release pending: provider-estimated DE hours need explicit approval.')
        require(set(quality_counts) <= set(policy['accepted_quality_statuses']), 'Unapproved provider quality flag.')
        require(not estimated or policy.get('estimated_intervals_utc') == estimated, 'Estimated interval approval does not match originals.')
    zone, market, _ = SITES[site_id]
    return factors, {'release_id': RELEASE_IDS[site_id], 'provider':'Electricity Maps', 'site_id':site_id,
        'method':'electricitymaps_provider_direct_grid_contribution', 'metric_id':'electricitymaps_provider_direct_grid_contribution',
        'model_year':2023, 'source_zone':zone, 'model_calendar_zone':market,
        'interval_start_utc':factors[0]['timestamp'], 'interval_end_utc_exclusive':'2023-12-31T23:00:00Z',
        'interval_minutes':60, 'quality_counts':quality_counts, 'normalized_sha256':sha(normalized_path),
        'csv_sha256':sha(normalized_path), 'receipt_sha256':sha(receipt_path),
        'source_files':[manifest['files'][f'emissions_{zone}_{year}'] for year in (2022,2023)],
        'assessment_scope':review['assessment_scope'], 'method_version':review['method_version'],
        'limitations':review['limitations'], 'bound_files':watched}


def verify_input_provenance(metadata, input_sha256, root=ROOT):
    """Bind weather, prices, preparation code and calendar as well as emissions."""
    contract = metadata.get('local_2023_import')
    if not contract:
        return {}
    watched = {}
    report = read_json(bound(root, contract['report'], watched))
    require(report['schema_version'] == 'eu-local-2023-inputs-1', 'Unsupported local import receipt.')
    for record in report['bound_files']:
        bound(root, record, watched)
    base_hashes = {item['sha256'] for item in report['inputs'].values()}
    if 'case_transformation' in metadata:
        parent = metadata.get('parent_input', {})
        require(parent.get('sha256') in base_hashes, 'Derived 2023 input lacks a registered base input.')
    else:
        require(input_sha256 in base_hashes, 'Input is not one of the prepared 2023 cases.')
    decision = read_json(bound(root, report['parameter_decision'], watched))
    require(decision['status'] == 'approved', '2023 execution awaits the technology/finance parameter decision.')
    return watched
