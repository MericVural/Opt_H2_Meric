"""Create new EU model inputs using the registered hourly Direct grid factors.

All other CSV fields are copied as original strings. Original inputs are kept.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path

from h2_dynamic_emissions import load_registered_hourly_factors, operational_source, validate_dynamic_input, METHOD


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def release_inputs(parent_report, output, *, expected_parent_report_sha256):
    import pandas as pd
    from h2_input_data import validate_hourly_input
    parent_report, output = Path(parent_report).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError('Use a new dynamic release directory; existing inputs stay unchanged.')
    if sha(parent_report) != expected_parent_report_sha256:
        raise ValueError('Historical input release report hash differs.')
    parent = json.loads(parent_report.read_text(encoding='utf-8'))
    if parent.get('historical_year') != 2024 or parent.get('demand', {}).get('profiles') != ['D0', 'D1', 'D2']:
        raise ValueError('Expected both EU sites and all three existing 2024 demand profiles.')
    watched = {str(parent_report): expected_parent_report_sha256}
    ready = []
    for site in ('hamburg_moorburg', 'huelva_la_rabida'):
        factors, binding = load_registered_hourly_factors(site)
        watched.update(binding['bound_files'])
        for profile in ('D0', 'D1', 'D2'):
            record = parent['sites'][f'{site}_{profile}']
            input_path = parent_report.parent / record['input_file']
            meta_path = parent_report.parent / record['metadata_file']
            for path, expected in ((input_path, record['input_sha256']), (meta_path, record['metadata_sha256'])):
                if sha(path) != expected:
                    raise ValueError('Original model input/metadata changed.')
                watched[str(path)] = expected
            metadata = json.loads(meta_path.read_text(encoding='utf-8'))
            if metadata.get('input_sha256') != sha(input_path) or metadata.get('site_id') != site:
                raise ValueError('Historical model input contract differs.')
            reader = csv.DictReader(io.StringIO(input_path.read_text(encoding='utf-8-sig'), newline=''))
            names, original = reader.fieldnames, list(reader)
            if len(original) != 8784 or len(factors) != len(original) or not {'timestamp', 'grid_emission_factor'} <= set(names):
                raise ValueError('Both calendars must contain all 8784 hours.')
            rows = deepcopy(original)
            for row, factor in zip(rows, factors):
                if datetime.fromisoformat(row['timestamp']) != datetime.fromisoformat(factor['timestamp']):
                    raise ValueError('Model and registered factor UTC interval differ.')
                row['grid_emission_factor'] = factor['factor_kg_co2e_per_mwh']
            for before, after in zip(original, rows):
                if any(before[key] != after[key] for key in names if key != 'grid_emission_factor'):
                    raise ValueError('Non-emission input field changed.')
            buffer = io.StringIO(newline='')
            writer = csv.DictWriter(buffer, fieldnames=names)
            writer.writeheader()
            writer.writerows(rows)
            raw = buffer.getvalue().encode('utf-8')
            frame = pd.read_csv(io.BytesIO(raw))
            sources = deepcopy(metadata['emission_factor_sources'])
            sources['operational'] = operational_source(site, binding)
            frame.attrs.update(emission_factor_mode='explicit_separate_factors', emission_factor_sources=sources)
            validate_hourly_input(frame, expected_hours=8784, require_separate_emission_factors=True)
            validate_dynamic_input(frame, sources['operational'])
            metadata.update(input_sha256=hashlib.sha256(raw).hexdigest(), emission_factor_sources=sources,
                operational_factor_interpretation=METHOD,
                dynamic_emission_provenance={
                    'parent_input_file': str(input_path), 'parent_input_sha256': sha(input_path),
                    'parent_metadata_file': str(meta_path), 'parent_metadata_sha256': sha(meta_path),
                    'changed_columns': ['grid_emission_factor'], 'other_csv_field_strings_unchanged': True,
                    'release_id': binding['release_id'], 'prepared_factors_sha256': binding['csv_sha256'],
                    'input_preparation_code_sha256': sha(Path(__file__)),
                    'user_instruction': 'Use dynamic emissions instead of the old static emission cases and integrate them into the model.',
                })
            ready.append((site, profile, raw, metadata))
    if any(sha(path) != expected for path, expected in watched.items()):
        raise ValueError('Bound files changed during preparation.')
    output.mkdir(parents=True, exist_ok=False)
    report = {'schema_version': 'eu-hourly-dynamic-input-release-1', 'created_utc': datetime.now(timezone.utc).isoformat(),
        'method': METHOD, 'historical_year': 2024, 'price_year': 2023, 'profiles': ['D0', 'D1', 'D2'],
        'hours_per_input': 8784, 'changed_columns': ['grid_emission_factor'], 'input_count': len(ready),
        'cost_weather_demand_regulatory_field_strings_unchanged': True, 'solver_run': False,
        'parent_release_report': {'file': str(parent_report), 'sha256': expected_parent_report_sha256},
        'bound_files': watched, 'sites': {}}
    for site, profile, raw, metadata in ready:
        name = f'{site}_{profile}_dynamic_factors'
        csv_path, meta_path = output / f'{name}.csv', output / f'{name}.metadata.json'
        with csv_path.open('xb') as stream:
            stream.write(raw)
        with meta_path.open('x', encoding='utf-8') as stream:
            json.dump(metadata, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write('\n')
        report['sites'][f'{site}_{profile}'] = {'input_file': csv_path.name, 'input_sha256': sha(csv_path),
            'metadata_file': meta_path.name, 'metadata_sha256': sha(meta_path),
            'release_id': metadata['emission_factor_sources']['operational']['release_id']}
    with (output / 'dynamic_factor_release_report.json').open('x', encoding='utf-8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write('\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parent-release-report', required=True, type=Path)
    parser.add_argument('--parent-release-sha256', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    report = release_inputs(args.parent_release_report, args.output, expected_parent_report_sha256=args.parent_release_sha256)
    print(json.dumps({'input_count': report['input_count'], 'hours_per_input': 8784, 'method': METHOD}))


if __name__ == '__main__':
    main()
