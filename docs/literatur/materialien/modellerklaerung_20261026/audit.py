"""Read-only arithmetic trace for the explanatory guide. Never imports a runner.

Writes only beside this script. Original CSVs, model and saved results are read.
The checks reproduce transfers and exported arithmetic, not an optimization.
"""
from pathlib import Path
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

ROOT = Path(r'C:\Forschungsarbeit\Opt_H2_Meric-h2')
OUT = Path(__file__).resolve().parent
watched = {}
lines = []
checks = []


def note(value=''):
    lines.append(str(value))


def read(path):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    data = path.read_bytes()
    watched[str(path)] = hashlib.sha256(data).hexdigest()
    return data


def obj(path):
    return json.loads(read(path).decode('utf-8-sig'))


def frame(path, **kw):
    return pd.read_csv(io.BytesIO(read(path)), **kw)


def check(label, value, tolerance=1e-7):
    maximum = float(np.max(np.abs(np.asarray(value, dtype=float))))
    passed = bool(np.isfinite(maximum) and maximum <= tolerance)
    checks.append((label, passed, maximum, tolerance))
    if not passed:
        note(f'FAILED {label}: {maximum} > {tolerance}')


def crf(rate, years):
    return rate * (1 + rate)**years / ((1 + rate)**years - 1) if rate else 1/years


note('MODEL EXPLANATION: READ-ONLY NUMERICAL TRACE')
note('Observed UTC: '+datetime.now(timezone.utc).isoformat())
manifest = obj('input_data/h2_eu_2023_sources.json')
source_paths = {}
for name, record in manifest['files'].items():
    source_paths[name] = ROOT / record['file']
    read(source_paths[name])
    check('original hash '+name, int(watched[str(source_paths[name])] != record['sha256']), 0)

prepared = ROOT / 'outputs_h2/eu_case_studies/historical_2023/local_sources_20261025'
for site, zone, tz in [('hamburg_moorburg','DE','Europe/Berlin'), ('huelva_la_rabida','ES','Europe/Madrid')]:
    target = pd.date_range(pd.Timestamp('2023-01-01', tz=tz).tz_convert('UTC'),
                           pd.Timestamp('2024-01-01', tz=tz).tz_convert('UTC'), freq='h', inclusive='left')
    raw = frame(source_paths['weather_'+zone], skiprows=3)
    raw.index = pd.to_datetime(raw['time'], utc=True)
    w = frame(prepared / f'{site}_weather_midpoints.csv')
    w.index = pd.to_datetime(w['timestamp'], utc=True)
    check(site+' midpoint timestamps', (w.index.asi8-(target+pd.Timedelta(minutes=30)).asi8), 0)
    mapping = [('temperature_2m (°C)','temp_air',1), ('surface_pressure (hPa)','pressure',100),
               ('wind_speed_10m (m/s)','wind_speed',1)]
    for src, dest, scale in mapping:
        expected = (raw.loc[target,src].to_numpy()+raw.loc[target+pd.Timedelta(hours=1),src].to_numpy())*.5*scale
        check(site+' weather '+dest, w[dest].to_numpy()-expected, 1e-8)
    for src, dest in [('shortwave_radiation (W/m²)','ghi'),('direct_normal_irradiance (W/m²)','dni'),('diffuse_radiation (W/m²)','dhi')]:
        check(site+' weather '+dest, w[dest].to_numpy()-raw.loc[target+pd.Timedelta(hours=1),src].to_numpy(),1e-9)
    if zone=='DE':
        p=frame(source_paths['prices_DE'],sep=';',dtype=str)
        col=next(c for c in p if c.startswith('Deutschland/Luxemburg'))
        prices=p[col].str.replace('.','',regex=False).str.replace(',','.',regex=False).astype(float).to_numpy()
        check(site+' ordered local price starts', np.asarray(p['Datum von']) != np.asarray(target.tz_convert(tz).strftime('%d.%m.%Y %H:%M')),0)
    else:
        p=frame(source_paths['prices_ES'])
        prices=p['Price (EUR/MWhe)'].to_numpy()
        check(site+' UTC price starts',pd.DatetimeIndex(pd.to_datetime(p['Datetime (UTC)'],utc=True)).asi8-target.asi8,0)
        parent=frame(source_paths['prices_ES_parent'],dtype=str)
        child=frame(source_paths['prices_ES'],dtype=str)
        parent=parent.set_index('Datetime (UTC)')
        check(site+' subset in supplied parent',np.any(parent.loc[child['Datetime (UTC)']].reset_index()[child.columns].to_numpy()!=child.to_numpy()),0)
    emissions=pd.concat([frame(source_paths[f'emissions_{zone}_{y}']) for y in (2022,2023)],ignore_index=True)
    emissions.index=pd.to_datetime(emissions['Datetime (UTC)'],utc=True)
    factors=emissions.loc[target,'Carbon intensity gCO₂eq/kWh (direct)'].to_numpy()
    flags=emissions.loc[target,'Data estimated'].astype(str).str.lower().value_counts().to_dict()
    reference=None
    for profile in ('D0','D1','D2'):
        a=frame(prepared / 'inputs'/f'{site}_{profile}_dynamic_factors.csv')
        check(site+profile+' input timestamps',pd.DatetimeIndex(pd.to_datetime(a.timestamp,utc=True)).asi8-target.asi8,0)
        check(site+profile+' price transfer',a.electricity_price.to_numpy()-prices,1e-9)
        check(site+profile+' factor transfer',a.grid_emission_factor.to_numpy()-factors,1e-9)
        local=target.tz_convert(tz)
        active=np.ones(len(target),bool) if profile=='D0' else (local.hour>=8)&(local.hour<20)
        if profile=='D2': active &= local.dayofweek<5
        check(site+profile+' demand',a.h2_demand.to_numpy()-3650000*active/active.sum(),1e-8)
        check(site+profile+' annual delivery',a.h2_demand.sum()-3650000,1e-6)
        if reference is not None:
            check(site+profile+' same renewable profiles',a[['pv_capacity_factor','wind_capacity_factor']].to_numpy()-reference,1e-12)
        reference=a[['pv_capacity_factor','wind_capacity_factor']].to_numpy()
        note(f'{site} {profile}: {len(a)} h; delivery {a.h2_demand.sum():.6f} kg; {active.sum()} active; {3650000/active.sum():.9f} kg/active hour')
    note(f'{site}: raw weather {len(raw)} rows; PV FLH {reference[:,0].sum():.9f}; wind FLH {reference[:,1].sum():.9f}; price mean {prices.mean():.9f} EUR2023/MWh; negative hours {(prices<0).sum()}; factor flags {flags}')
    sample=pd.Timestamp('2023-01-01T14:00:00Z')
    k=target.get_loc(sample)
    note('INPUT HOUR '+str(sample))
    note('Raw weather start: '+str(raw.loc[sample].to_dict()))
    note('Raw weather end: '+str(raw.loc[sample+pd.Timedelta(hours=1)].to_dict()))
    note('Prepared midpoint: '+str(w.iloc[k].to_dict()))
    note('Prepared D2 input: '+str(a.iloc[k].to_dict()))
    note('Physical weather start/end CSV rows '+str(raw.index.get_loc(sample)+5)+'/'+str(raw.index.get_loc(sample)+6)+'; prepared input row '+str(k+2))

newjob='outputs_h2/gui_runs/20261026_111414UTC_77f1bd7725d0'
note('CURRENT JOB STATUS AT READ: '+json.dumps(json.loads((ROOT/newjob/'status.json').read_text()),ensure_ascii=False))
runs=[]
for folder in [newjob+'/runs/000_D0/runs/baseline',
               'outputs_h2/gui_runs/20261021_150949UTC_d7d524aa896a/runs/000_D0/runs/baseline',
               'outputs_h2/gui_runs/20261019_200910UTC_4d3a15324dc4/runs/000_D0/runs/baseline',
               'outputs_h2/namibia_case_study/scenarios_wacc11']:
    runs += sorted(p.parent for p in (ROOT/folder).glob('*/summary.csv') if (p.parent/'run_metadata.json').is_file())
for directory in runs:
    summary=frame(directory/'summary.csv').iloc[0]
    h=frame(directory/'hourly_operation.csv')
    a=frame(directory/'validated_input.csv')
    m=obj(directory/'run_metadata.json')
    pars={n:p['value'] for n,p in m['model_parameters'].items()}
    p=lambda name: pars['technologies.'+name]
    factor=float(summary.annualization_factor)
    label=str(directory.relative_to(ROOT))
    battery=m.get('battery')
    battery=battery if isinstance(battery,dict) and 'charge_efficiency' in battery else None
    charge=h.battery_charge_mwh.to_numpy() if 'battery_charge_mwh' in h else 0
    discharge=h.battery_discharge_mwh.to_numpy() if 'battery_discharge_mwh' in h else 0
    check(label+' electricity balance',h.pv_self_consumption_mwh+h.wind_self_consumption_mwh+h.grid_import_mwh+discharge-charge-h.electrolyzer_electricity_mwh-h.compressor_electricity_mwh,1e-6)
    check(label+' H2 storage balance',h.h2_storage_level_kg-np.roll(h.h2_storage_level_kg.to_numpy(),1)-h.h2_production_kg*(1-p('compressor.h2_loss_fraction'))+h.h2_demand_kg,1e-6)
    check(label+' electrolysis',h.electrolyzer_electricity_mwh-h.h2_production_kg*p('electrolyzer.specific_electricity_kwh_per_kg_h2')/1000,1e-6)
    comp=p('compressor.isentropic_energy_kwh_per_kg_h2')/p('compressor.isentropic_efficiency_fraction')/p('compressor.mechanical_efficiency_fraction')/1000
    check(label+' compression',h.compressor_electricity_mwh-h.h2_production_kg*comp,1e-6)
    for source in ('pv','wind'):
        check(label+' available '+source,h[source+'_available_mwh']-summary[source+'_capacity_mw']*a[source+'_capacity_factor'],1e-6)
        check(label+' curtailment '+source,h[source+'_curtailment_mwh']-(h[source+'_available_mwh']-h[source+'_generation_mwh']),1e-6)
    check(label+' grid cost',summary.grid_electricity_eur_per_year-np.dot(h.grid_import_mwh,h.electricity_price_eur_per_mwh)*factor,1e-5)
    check(label+' annual delivery',summary.annual_h2_delivered_kg-h.h2_demand_kg.sum()*factor,1e-5)
    check(label+' annual emission',summary.annual_grid_emissions_kg_co2e-np.dot(h.grid_import_mwh,h.grid_emission_factor_kg_co2e_per_mwh)*factor,1e-4)
    check(label+' LCOH',summary.lcoh_eur_per_kg_h2-summary.objective_eur_per_year/summary.annual_h2_delivered_kg,1e-10)
    cost_columns=[c for c in summary.index if c.endswith('_eur_per_year') and c not in ('objective_eur_per_year','annual_cost_balance_residual_eur_per_year')]
    check(label+' sum exported cost contributions',summary[cost_columns].astype(float).sum()-summary.objective_eur_per_year,1e-5)
    for comp_name,cap_name in [('pv','pv'),('wind_onshore','wind'),('electrolyzer','electrolyzer'),('compressor','compressor'),('h2_storage','h2_storage')]:
        cap=summary[cap_name+'_capacity_kg' if cap_name=='h2_storage' else cap_name+'_capacity_mw']
        inv=p(comp_name+'.capex_eur_per_kg_h2') if cap_name=='h2_storage' else 1000*p(comp_name+'.capex_eur_per_kw')
        check(label+' annuity '+cap_name,cap*inv*crf(p(comp_name+'.real_wacc_fraction'),p(comp_name+'.lifetime_years'))-summary[cap_name+'_annualized_capex_eur_per_year'],1e-5)
    if battery:
        e=h.battery_energy_mwh.to_numpy(); prev=np.r_[e[0],e[:-1]]
        check(label+' battery balance',e-(1-battery['standby_loss_per_hour'])*prev-battery['charge_efficiency']*charge+discharge/battery['discharge_efficiency'],1e-6)
    if summary.scenario in ('red_monthly','red_hourly'):
        required=h.get('red_required_electricity_mwh',h.rf_nbo_electricity_mwh)
        eligible=h.get('red_eligible_electricity_mwh',h.eligible_renewable_electricity_mwh)
        deficit=required-eligible
        if summary.scenario=='red_monthly':
            tz=m.get('model_calendar',{}).get('temporal_correlation_timezone','UTC')
            periods=pd.to_datetime(h.timestamp,utc=True).dt.tz_convert(tz).dt.strftime('%Y-%m')
            deficit=deficit.groupby(periods).sum()
        check(label+' correlation deficiency',np.maximum(deficit,0),1e-6)
    note('\nRUN '+label)
    note('Year '+str(m['input'].get('historical_year','legacy'))+'; solver '+str(summary.solver_name)+'; status '+str(summary.solver_status)+'; gap '+str(summary.optimality_gap_fraction)+'; software '+str(m['software']))
    fields=['number_of_hours','objective_eur_per_year','lcoh_eur_per_kg_h2','annual_h2_delivered_kg','annual_h2_produced_kg','pv_capacity_mw','wind_capacity_mw','electrolyzer_capacity_mw','compressor_capacity_mw','h2_storage_capacity_kg','battery_energy_capacity_mwh','battery_power_capacity_mw','operational_emission_intensity_kg_co2e_per_kg_h2','regulatory_emission_intensity_kg_co2e_per_kg_h2']
    note({k:summary[k] for k in fields if k in summary})
    if '20261026_111414' in label and directory.name=='reference':
        sample=h.index[pd.to_datetime(h.timestamp,utc=True)==pd.Timestamp('2023-01-01T14:00:00Z')]
        k=int(sample[0])
        note('RESULT SAMPLE CSV ROW '+str(k+2))
        note(h.iloc[k].to_dict())
        note('PREVIOUS H2 STOCK '+str(h.iloc[k-1].h2_storage_level_kg))
        note('COST CONTRIBUTIONS '+str(summary[cost_columns].to_dict()))
        frozen=ROOT/newjob/'evidence/code'
        for filename in ('opt_hydrogen_functions.py','h2_battery.py','h2_battery_carbon.py','config_h2.py','eu_site_configuration.py','run_single_site_h2.py'):
            frozen_bytes=read(frozen/filename); current=read(filename)
            note('CURRENT/FROZEN CODE '+filename+' equal='+str(frozen_bytes==current)+' SHA256='+hashlib.sha256(frozen_bytes).hexdigest())
    validation=directory.parent/'validation/validation_checks.csv'
    if validation.is_file():
        v=frame(validation)
        note('SAVED VALIDATOR '+str(validation.relative_to(ROOT))+' rows='+str(len(v))+' failed='+str((v.passed.astype(str).str.lower()=='false').sum()))
    else:
        note('SAVED BATCH VALIDATOR not present at read')

note('\nCHECKS')
for label,passed,error,tolerance in checks:
    note(f'{"PASS" if passed else "FAIL"} | {label} | max_abs={error:.12g} | tolerance={tolerance}')
changed=[name for name,digest in watched.items() if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=digest]
note('Read files: '+str(len(watched))+'; changed during read: '+str(changed))
note('Numeric/hash checks: '+str(len(checks))+'; failures: '+str(sum(not x[1] for x in checks)))
note('No solver, native validator, weather-yield model or source downloader was run.')
note('\nFILE BINDINGS (SHA256)')
for name,digest in watched.items(): note(digest+' '+name)
(OUT/'evidence.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('\n'.join(lines[:25]))
print('RUNS',len(runs),'CHECKS',len(checks),'FAILURES',sum(not x[1] for x in checks),'CHANGED',changed)
if changed or any(not x[1] for x in checks): sys.exit(1)
