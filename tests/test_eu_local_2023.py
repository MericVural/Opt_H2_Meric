"""Local source/calendar contracts; mock approvals below are software tests only."""
from collections import Counter
from copy import deepcopy
import csv
from pathlib import Path
import shutil

import pandas as pd
import pytest

import eu_local_2023 as local
import h2_dynamic_emissions as dynamic
from eu_demand_profiles import demand_profile
from eu_historical_data import local_year_index
from eu_site_configuration import load_eu_site_configuration
from gui.case_study_registry import load_registry
from gui.model_adapter import select_battery_design
from run_single_site_h2 import _load_emission_factor_metadata, _require_eu_input_context_matches, H2RunError


@pytest.fixture(scope='module')
def sources():
    return local.original_sources()[1]


@pytest.mark.parametrize('site_id',local.SITES)
def test_complete_2023_input_calendar_demand_and_factor_values(site_id,sources):
    zone,market,tz=local.SITES[site_id]
    expected=local_year_index(2023,tz)
    selected=load_eu_site_configuration(site_id)
    assert selected.metadata['historical_year']==2023
    assert selected.config.study.number_of_time_steps.value==8760
    factors=local.read_emissions(sources,site_id)
    assert len(factors)==8760
    assert factors[0]['factor_source_file'].endswith(f'{zone}-2022-hourly.csv')
    assert factors[-1]['timestamp']=='2023-12-31T22:00:00Z'
    for profile,hours in [('D0',8760),('D1',4380),('D2',3120)]:
        path=local.ROOT/local.OUTPUT/'inputs'/f'{site_id}_{profile}_dynamic_factors.csv'
        frame=pd.read_csv(path)
        assert pd.DatetimeIndex(pd.to_datetime(frame.timestamp,utc=True)).equals(expected)
        assert (frame.h2_demand>0).sum()==hours
        assert frame.h2_demand.sum()==pytest.approx(3650000)
        assert frame.grid_emission_factor.tolist()==[float(row['factor_kg_co2e_per_mwh']) for row in factors]
        assert frame.regulatory_grid_emission_factor.nunique()==1
        assert frame.regulatory_grid_emission_factor.iloc[0]=={'DE':357.48,'ES':194.76}[zone]


def test_prices_preserve_negative_hours_and_verified_ember_parent(sources):
    target=local_year_index(2023,'Europe/Berlin')
    de=local.read_smard(sources['prices_DE'],target)
    es=local.read_ember(sources['prices_ES'],sources['prices_ES_parent'],target)
    assert (de<0).sum()==301 and de.min()==-500
    assert es.min()==0 and (es<0).sum()==0
    assert de.mean()==pytest.approx(95.17545205479452)
    assert es.mean()==pytest.approx(87.09842351598172)


def test_smard_rejects_shifted_order_and_lost_dst_hour(sources,tmp_path):
    rows=list(csv.reader(sources['prices_DE'].open(encoding='utf-8-sig'),delimiter=';'))
    rows[101],rows[102]=rows[102],rows[101]
    path=tmp_path/'wrong.csv'
    with path.open('w',encoding='utf-8',newline='') as stream:
        csv.writer(stream,delimiter=';').writerows(rows)
    with pytest.raises(ValueError,match='start labels'):
        local.read_smard(path,local_year_index(2023,'Europe/Berlin'))


def test_original_estimation_flags_are_preserved_and_pending_policy_blocks(sources):
    factors=local.read_emissions(sources,'hamburg_moorburg')
    assert Counter(r['quality_status'] for r in factors)=={'SourceNotEstimated':8736,'SourceEstimated':24}
    assert all(r['factor_source_estimation_method']=='ESTIMATED_FORECASTS_HIERARCHY'
               for r in factors if r['quality_status']=='SourceEstimated')
    review=local.read_json(local.ROOT/'input_data/h2_eu_2023_emission_review.json')
    if review['sites']['hamburg_moorburg']['status']!='released':
        with pytest.raises(ValueError,match='explicit approval'):
            dynamic.load_registered_hourly_factors('hamburg_moorburg',2023)


def test_weather_midpoint_and_hour_ending_radiation_are_independently_checked(sources):
    target=local_year_index(2023,'Europe/Berlin')
    raw=pd.read_csv(sources['weather_DE'],skiprows=3)
    raw.index=pd.to_datetime(raw.pop('time'),utc=True)
    weather,grid=local.read_weather(sources['weather_DE'],target)
    assert grid=={'latitude':53.5,'longitude':10.0,'elevation':10.0}
    assert weather.index.equals(target+pd.Timedelta(minutes=30))
    for stamp in [target[0],target[2100],target[-1]]:
        assert weather.loc[stamp+pd.Timedelta(minutes=30),'ghi']==raw.loc[stamp+pd.Timedelta(hours=1),'shortwave_radiation (W/m²)']
        expected=(raw.loc[stamp,'surface_pressure (hPa)']+raw.loc[stamp+pd.Timedelta(hours=1),'surface_pressure (hPa)'])/2*100
        assert weather.loc[stamp+pd.Timedelta(minutes=30),'pressure']==pytest.approx(expected)


def test_full_source_contract_and_year_mix_rejection():
    factors,binding=dynamic.load_registered_hourly_factors('huelva_la_rabida',2023)
    source=dynamic.operational_source('huelva_la_rabida',binding)
    frame=pd.DataFrame({'timestamp':[r['timestamp'] for r in factors],
                        'grid_emission_factor':[r['factor_kg_co2e_per_mwh'] for r in factors]})
    assert dynamic.validate_dynamic_input(frame,source)['model_year']==2023
    bad=deepcopy(source);bad['application_year']=2024
    with pytest.raises(ValueError,match='not registered'):
        dynamic.validate_dynamic_input(frame,bad)
    frame.loc[0,'timestamp']='2023-12-31T23:00:00Z'
    with pytest.raises(ValueError,match='UTC intervals'):
        dynamic.validate_dynamic_input(frame,source)


def test_native_runner_blocks_pending_parameter_transfer(monkeypatch):
    original=local.read_json
    def pending_fixture(path):
        value=original(path)
        if Path(path).name=='h2_eu_2023_parameter_decision.json':value['status']='pending'
        return value
    monkeypatch.setattr(local,'read_json',pending_fixture)
    path=local.ROOT/local.OUTPUT/'inputs/huelva_la_rabida_D0_dynamic_factors.csv'
    with pytest.raises(H2RunError,match='parameter decision'):
        _load_emission_factor_metadata(pd.read_csv(path),path.with_suffix('.metadata.json'),local.sha(path))


@pytest.mark.parametrize('site_id',local.SITES)
@pytest.mark.parametrize('profile',['D0','D1','D2'])
def test_all_six_native_preflights_under_mock_policy_only(site_id,profile,monkeypatch):
    # Exercise plumbing with in-memory software fixtures. This does not change
    # files, grant a scientific release or invoke any optimizer.
    original=local.read_json
    factors=local.read_emissions(local.original_sources()[1],site_id)
    def fixture_policy(path):
        value=original(path)
        if Path(path).name=='h2_eu_2023_parameter_decision.json':
            value['status']='approved'
        if Path(path).name=='h2_eu_2023_emission_review.json':
            for key,policy in value['sites'].items():
                policy['status']='released'
                policy['accepted_quality_statuses']=['SourceNotEstimated','SourceEstimated']
                if key==site_id:
                    policy['estimated_intervals_utc']=[r['timestamp'] for r in factors if r['quality_status']=='SourceEstimated']
        return value
    monkeypatch.setattr(local,'read_json',fixture_policy)
    path=local.ROOT/local.OUTPUT/'inputs'/f'{site_id}_{profile}_dynamic_factors.csv'
    frame=pd.read_csv(path)
    _load_emission_factor_metadata(frame,path.with_suffix('.metadata.json'),local.sha(path))
    _require_eu_input_context_matches(frame,load_eu_site_configuration(site_id).metadata)
    assert frame.attrs['local_input_binding']
    assert frame.attrs['dynamic_emission_binding']['model_year']==2023


def test_source_closure_can_be_frozen_without_the_original_checkout(tmp_path):
    factors,binding=local.load_factors('huelva_la_rabida')
    for source in binding['bound_files']:
        relative=Path(source).relative_to(local.ROOT)
        destination=tmp_path/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,destination)
    frozen,receipt=local.load_factors('huelva_la_rabida',tmp_path)
    assert frozen==factors and receipt['normalized_sha256']==binding['normalized_sha256']
    assert all(Path(path).is_relative_to(tmp_path) for path in receipt['bound_files'])
    first=next(p for p in receipt['bound_files'] if p.endswith('ES-2023-hourly.csv'))
    with Path(first).open('ab') as stream:stream.write(b'\n')
    with pytest.raises(ValueError,match='hash changed'):
        local.load_factors('huelva_la_rabida',tmp_path)


def test_gui_current_year_battery_design_and_archives_are_separate():
    registry=load_registry(local.ROOT)
    assert next(iter(registry.studies))=='eu_2023'
    assert registry.studies['eu_2023'].role=='current'
    assert registry.studies['eu_2024'].role=='historical'
    assert 'namibia' in registry.studies
    site=registry.get_site('eu_2023','hamburg_moorburg')
    assert site.year_roles['study_operation_year']==2023
    assert site.year_roles['market_price_year']==2023
    assert select_battery_design(local.ROOT,site,True).name=='h2_eu_case_studies_2023_land_battery_dynamic.json'
    old=registry.get_site('eu_2024','hamburg_moorburg')
    assert old.year_roles['study_operation_year']==2024
    assert old.profiles['D0'].path!=site.profiles['D0'].path
