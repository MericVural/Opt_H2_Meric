"""Build all six 2023 EU inputs from local, hash-pinned files; never solve/download."""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import csv
from importlib.metadata import version
from pathlib import Path
import socket
from unittest.mock import patch

import pandas as pd

import eu_local_2023 as local
from eu_demand_profiles import demand_profile
from eu_historical_data import local_year_index, validate_design
from prepare_eu_historical_data import renewable_profiles


def file_record(root, path):
    return {'file':Path(path).relative_to(root).as_posix(), 'sha256':local.sha(path)}


def build(root=local.ROOT):
    manifest, paths, watched = local.original_sources(root)
    design_path = root/'input_data/h2_eu_case_studies_2023_dynamic.json'
    design = local.read_json(design_path)
    validate_design(design)
    output = root/local.OUTPUT
    local.require(not output.exists(), 'Use a new preparation directory; existing 2023 receipts are not overwritten.')
    output.mkdir(parents=True)
    inputs = output/'inputs'
    inputs.mkdir()
    review_path = root/'input_data/h2_eu_2023_emission_review.json'
    parameter_path = root/'input_data/h2_eu_2023_parameter_decision.json'
    review = local.read_json(review_path)
    parameter_decision = local.read_json(parameter_path)
    code_files = ['eu_local_2023.py','prepare_eu_local_2023.py','eu_historical_data.py',
                  'eu_demand_profiles.py','prepare_eu_historical_data.py','calculate_renewable_yield.py',
                  'prepare_electricitymaps_emission_factors.py']
    code_records = [file_record(root,root/name) for name in code_files]
    report = {'schema_version':'eu-local-2023-inputs-1', 'historical_year':2023,
        'price_year':2023, 'annual_hours':8760, 'network_requests':0, 'solver_calls':0,
        'source_manifest':file_record(root,root/local.MANIFEST),
        'parameter_decision':file_record(root,parameter_path),
        'bound_files': [file_record(root,Path(path)) for path in watched] + code_records +
                       [file_record(root,design_path),file_record(root,review_path)],
        'software':{name:version(name) for name in ('numpy','pandas','pvlib','windpowerlib')},
        'sites':{}, 'inputs':{}, 'complete_price_year_harmonization':False,
        'input_release_status':'pending_user_decisions' if parameter_decision['status'] != 'approved' else 'see_site_quality_release'}
    registry_path = root/'input_data/h2_dynamic_factor_releases.json'
    registry = local.read_json(registry_path)
    # First prepare immutable factor records for both sites; quality acceptance
    # is a separate, explicit decision, never inferred from a complete file.
    for site_id in local.SITES:
        factors = local.read_emissions(paths,site_id)
        factor_path = output/f'{site_id}_factors.csv'
        with factor_path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(factors[0]))
            writer.writeheader(); writer.writerows(factors)
        receipt = {'schema_version':'electricitymaps-local-2023-release-1',
            'site_id':site_id,'release_id':local.RELEASE_IDS[site_id],
            'manifest':file_record(root,root/local.MANIFEST), 'decision':file_record(root,review_path),
            'processing_code':code_records, 'normalized':file_record(root,factor_path),
            'quality_counts':dict(Counter(row['quality_status'] for row in factors)),
            'estimated_intervals_utc':[row['timestamp'] for row in factors if row['quality_status']=='SourceEstimated']}
        receipt_path=output/f'{site_id}_factor_receipt.json'
        local.write_json(receipt_path,receipt)
        registry['releases'][local.RELEASE_IDS[site_id]]={'receipt':receipt_path.relative_to(root).as_posix(),'sha256':local.sha(receipt_path)}
    local.write_json(registry_path,registry)
    metadata_rows={}
    for site in design['sites']:
        site_id=site['site_id']
        zone, market, tz=local.SITES[site_id]
        target=local_year_index(2023,tz)
        weather,grid=local.read_weather(paths[f'weather_{zone}'],target)
        # A missing package database must fail instead of causing an implicit
        # download. Existing pvlib/windpowerlib bundled libraries suffice.
        with patch.object(socket.socket,'connect',side_effect=RuntimeError('Network disabled for local 2023 preparation')):
            pv,wind=renewable_profiles(weather,grid['latitude'],grid['longitude'],assessment_year=2023)
        prices=local.read_smard(paths['prices_DE'],target) if zone=='DE' else local.read_ember(paths['prices_ES'],paths['prices_ES_parent'],target)
        weather.to_csv(output/f'{site_id}_weather_midpoints.csv',index_label='timestamp',float_format='%.17g')
        factors,binding=local.load_factors(site_id,root,require_release=False)
        from h2_dynamic_emissions import operational_source
        operational=operational_source(site_id,binding)
        regulatory={'source_description':'Delegated Regulation (EU) 2023/1185, Annex C Table A, electricity values for 2020; gCO2e/MJ multiplied by 3.6',
            'source_url':'https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj','reference_year':2020,
            'spatial_scope':zone,'unit':'kg_CO2e/MWh',
            'emissions_basis':'Regulatory electricity partial diagnostic; not historical operational emissions or complete RFNBO certification'}
        report['sites'][site_id]={'hours':len(target),'calendar_timezone':tz,
            'start_utc':target[0].isoformat(),'end_utc_exclusive':(target[-1]+pd.Timedelta(hours=1)).isoformat(),
            'weather_returned_grid':grid,'plant_coordinate':site['coordinate'],
            'weather_timing':'Instantaneous fields averaged at t,t+1h; radiation source(t+1h); solar geometry t+30min',
            'pv_full_load_hours':float(pv.sum()),'wind_full_load_hours':float(wind.sum()),
            'mean_price_eur2023_per_mwh':float(prices.mean()),'negative_price_hours':int((prices<0).sum()),
            'price_deflator':1.0,'quality_counts':binding['quality_counts'],
            'source_quality_release':review['sites'][site_id]['status'], 'demand_profiles':{}}
        for profile in ('D0','D1','D2'):
            demand,demand_meta=demand_profile(target,profile=profile,timezone=tz,historical_year=2023)
            frame=pd.DataFrame({'timestamp':target,'pv_capacity_factor':pv,'wind_capacity_factor':wind,
                'electricity_price':prices,'h2_demand':demand.to_numpy(),
                'grid_emission_factor':[row['factor_kg_co2e_per_mwh'] for row in factors],
                'regulatory_grid_emission_factor':site['regulatory_uncovered_electricity_factor_kg_co2e_per_mwh']})
            path=inputs/f'{site_id}_{profile}_dynamic_factors.csv'
            frame.to_csv(path,index=False,float_format='%.17g')
            key=f'{site_id}_{profile}'
            report['inputs'][key]=file_record(root,path)
            report['sites'][site_id]['demand_profiles'][profile]=demand_meta
            metadata_rows[path.with_suffix('.metadata.json')]={'schema_version':'1.0','input_sha256':local.sha(path),
                'emission_factor_mode':'explicit_separate_factors',
                'emission_factor_sources':{'regulatory':regulatory,'operational':operational},
                'historical_year':2023,'price_year':2023,'annualization_basis':'historical_calendar_year',
                'annual_hours':8760,'expected_hours':8760,'demand_profile':demand_meta,'site_id':site_id,
                'country_code':zone,'calendar_timezone':tz,
                'operational_emissions_status':'prepared_pending_execution_release',
                'operational_factor_interpretation':operational['method'],
                'sources':{'weather':{'provider':'Open-Meteo','data_year':2023,'grid':grid,
                    'underlying_dataset':'ERA5 according to user-provided folder; CSV does not encode the model query'},
                    'electricity_price':{'provider':'SMARD' if zone=='DE' else 'Ember','data_year':2023,'price_year':2023},
                    'grid_emission_factor':{'provider':'Electricity Maps','data_year':2023}}}
    report_path=output/'preparation_report.json'
    local.write_json(report_path,report)
    for path,metadata in metadata_rows.items():
        metadata['local_2023_import']={'report':file_record(root,report_path)}
        local.write_json(path,metadata)
    # Configuration-only snapshots feed the GUI parameter table. They contain
    # no optimization, solver status or invented result timestamp.
    from config_h2 import iter_scalar_parameters
    from eu_site_configuration import load_eu_site_configuration
    for site_id in local.SITES:
        selected=load_eu_site_configuration(site_id,design_path=design_path)
        local.write_json(root/f'input_data/gui_configurations/{site_id}_2023.json',{
            'schema_version':'configuration-only-1','configuration_only':True,'solver_run':False,
            'input':{'eu_site_configuration':selected.metadata},
            'model_parameters':{name:{'value':p.value,'unit':p.unit,'source':p.source,'reference_year':p.reference_year,'note':p.note}
                                for name,p in iter_scalar_parameters(selected.config)}})
    return report


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    report=build()
    print({site: {'hours':r['hours'],'negative_prices':r['negative_price_hours'],'quality':r['quality_counts']}
           for site,r in report['sites'].items()})
