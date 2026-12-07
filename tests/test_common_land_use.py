"""Configuration-only tests: no solver or optimization is invoked."""
from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import config_h2
from eu_site_configuration import load_eu_site_configuration
from h2_land_use import load_eu_land_use, land_use_identity, land_use_results
from h2_land_use_validation import check_land_use_export

ROOT = Path(__file__).resolve().parents[1]
SITES = ['hamburg_moorburg', 'huelva_la_rabida']


def design_fixture(battery=False, active=True):
    suffix = '_battery_dynamic.json' if battery else '_dynamic.json'
    design = json.loads((ROOT/'input_data'/('h2_eu_case_studies_2023_land'+suffix)).read_text(encoding='utf-8'))
    if not active:
        return design
    design['common_land_use'].update(
        enabled=True, common_pv_area_ha=2., common_wind_area_ha=40.,
        common_pv_specific_area_ha_per_mwp_dc=1., common_wind_specific_area_ha_per_mw=20.,
        comparison_kind='standardized_scenario', geographic_rule='Fictitious disjoint test areas only',
        availability_reference_year=2026, approval_reference='Software contract test only')
    for row in design['sites']:
        row['land_use'].update(overlap_policy='separate_areas', overlap_evidence='Artificial disjoint budgets')
        for tech in ['pv', 'wind']:
            row['land_use'][tech]['provenance'] = {
                'status':'synthetic_test', 'area_source':'Artificial software fixture',
                'specific_area_source':'Artificial software fixture: '+tech,
                'area_reference_year':2026, 'specific_area_reference_year':2026,
                'geographic_boundary':row['site_id']+' fictitious area, no geographic assertion',
                'limitations':'Not empirical, no optimization or scientific result',
                'approval_reference':'Configuration-only software test'}
    return design


def write_design(tmp_path, design):
    path = tmp_path/'design.json'
    path.write_text(json.dumps(design), encoding='utf-8')
    return path


@pytest.mark.parametrize('battery', [False, True])
def test_shared_values_are_identical_and_do_not_change_other_parameters(tmp_path, battery):
    inactive = design_fixture(battery, active=False)
    active = design_fixture(battery)
    path = write_design(tmp_path, inactive)
    before = {s:load_eu_site_configuration(s, design_path=path) for s in SITES}
    write_design(tmp_path, active)
    after = {s:load_eu_site_configuration(s, design_path=path) for s in SITES}
    for site in SITES:
        cfg = after[site].config
        assert cfg.land_use.pv.available_area_ha == 2.
        assert cfg.land_use.wind.available_area_ha == 40.
        assert cfg.land_use.pv.available_area_ha/cfg.land_use.pv.specific_area_ha_per_mw == 2.
        assert cfg.land_use.wind.available_area_ha/cfg.land_use.wind.specific_area_ha_per_mw == 2.
        left, right = asdict(before[site].config), asdict(cfg)
        left.pop('land_use'); right.pop('land_use')
        assert left == right
        assert before[site].site == after[site].site
    assert after[SITES[0]].metadata['wacc'] != after[SITES[1]].metadata['wacc']
    assert active == design_fixture(battery)  # Loading did not mutate source data.


@pytest.mark.parametrize('battery', [False, True])
def test_inactive_common_contract_preserves_legacy_identity(battery):
    design = design_fixture(battery, active=False)
    for site in SITES:
        cfg = load_eu_land_use(design, site_id=site)
        assert not cfg.pv.enabled and not cfg.wind.enabled
        assert land_use_identity({'land_use':cfg.metadata()}) is None
        without = deepcopy(design); without.pop('common_land_use')
        assert cfg == load_eu_land_use(without, site_id=site)


@pytest.mark.parametrize('field,value', [
    ('common_pv_area_ha',None), ('common_wind_area_ha',None),
    ('common_pv_specific_area_ha_per_mwp_dc',None), ('common_wind_specific_area_ha_per_mw',None),
    ('common_pv_area_ha',-1), ('common_wind_area_ha',True),
    ('common_pv_specific_area_ha_per_mwp_dc',0), ('common_wind_specific_area_ha_per_mw',float('inf')),
    ('comparison_kind',None), ('geographic_scope','regional'),
    ('geographic_rule',''), ('approval_reference',None), ('availability_reference_year',True),
    ('enabled','true'), ('unknown',1),
])
def test_incomplete_or_invalid_common_inputs_fail(field, value):
    design = design_fixture(); design['common_land_use'][field]=value
    with pytest.raises(ValueError): load_eu_land_use(design, site_id=SITES[0])


@pytest.mark.parametrize('failure', ['area', 'factor', 'basis', 'unreleased', 'source', 'year', 'overlap', 'duplicate', 'missing', 'battery_limit'])
def test_other_site_cannot_silently_deviate(failure):
    design=design_fixture(battery=True)
    other=design['sites'][1]
    if failure=='area': other['land_use']['pv']['available_area_ha']=3.
    if failure=='factor': other['land_use']['wind']['specific_area_ha_per_mw']=19.
    if failure=='basis': other['land_use']['pv']['capacity_basis']='MW_AC'
    if failure=='unreleased': other['land_use']['pv']['provenance']['status']='candidate'
    if failure=='source': other['land_use']['pv']['provenance']['specific_area_source']='Different source'
    if failure=='year': other['land_use']['pv']['provenance']['area_reference_year']=2025
    if failure=='overlap': other['land_use']['overlap_policy']='unresolved'
    if failure=='duplicate': design['sites'].append(deepcopy(other))
    if failure=='missing': design['sites'].pop()
    if failure=='battery_limit': other['battery']['max_power_mw']+=1
    with pytest.raises(ValueError): load_eu_land_use(design, site_id=SITES[0])


@pytest.mark.parametrize('field', ['locally_available_area_ha','local_availability_evidence','planning_evidence','rights_evidence'])
def test_local_availability_requires_separate_evidence(field):
    design=design_fixture(); design['common_land_use']['comparison_kind']='verified_local_availability'
    for row in design['sites']:
        for tech in ['pv','wind']:
            row['land_use'][tech]['provenance'].update(
                locally_available_area_ha=design['common_land_use'][f'common_{tech}_area_ha'],
                local_availability_evidence='Artificial evidence only', planning_evidence='Artificial only',
                rights_evidence='Artificial only')
    assert load_eu_land_use(design, site_id=SITES[0]).pv.enabled
    design['sites'][1]['land_use']['pv']['provenance'].pop(field)
    with pytest.raises(ValueError): load_eu_land_use(design, site_id=SITES[0])


def test_zero_is_an_explicit_limit_not_missing_data():
    design=design_fixture(); design['common_land_use']['common_wind_area_ha']=0.
    cfg=load_eu_land_use(design,site_id=SITES[0])
    assert cfg.wind.enabled and cfg.wind.available_area_ha==0


@pytest.mark.parametrize('tamper', [None,'other_site','metadata_kind','capacity','common_value'])
def test_independent_export_validation(tmp_path,tamper):
    design=design_fixture(); path=write_design(tmp_path,design)
    site=load_eu_site_configuration(SITES[0],design_path=path)
    capacities={'pv_capacity_mw':1.,'wind_capacity_mw':1.}
    report=land_use_results(site.config.land_use,capacities)
    summary={**capacities,**report}
    metadata={'input':{'eu_site_configuration':deepcopy(site.metadata)},
              'land_use':site.config.land_use.metadata(),'land_use_results':deepcopy(report)}
    if tamper=='other_site':
        design['sites'][1]['land_use']['wind']['available_area_ha']=41.
        write_design(tmp_path,design)
        metadata['input']['eu_site_configuration']['design_sha256']=sha256(path.read_bytes()).hexdigest()
    if tamper=='metadata_kind': metadata['input']['eu_site_configuration']['common_land_use']['comparison_kind']='verified_local_availability'
    if tamper=='capacity': summary['wind_capacity_mw']=3.
    if tamper=='common_value':
        design['common_land_use']['common_wind_area_ha']=60.
        write_design(tmp_path,design)
        metadata['input']['eu_site_configuration']['design_sha256']=sha256(path.read_bytes()).hexdigest()
    checks=check_land_use_export(summary,metadata)
    assert bool(checks)
    assert all(check[3] for check in checks) == (tamper is None)


def test_battery_switch_requires_matching_common_contract(tmp_path):
    # Load the adapter by its actual file, also allowing isolated staging checks.
    spec=importlib.util.spec_from_file_location('gui.common_adapter_test',ROOT/'gui/model_adapter.py')
    adapter=importlib.util.module_from_spec(spec); spec.loader.exec_module(adapter)
    base,battery=design_fixture(),design_fixture(battery=True)
    input_dir=tmp_path/'input_data'; input_dir.mkdir()
    base_path=write_design(tmp_path,base)
    target=input_dir/'h2_eu_case_studies_2023_land_battery_dynamic.json'
    target.write_text(json.dumps(battery),encoding='utf-8')
    site=SimpleNamespace(runner_kind='eu',metadata={'design':base},site_id=SITES[0],design_path=base_path)
    assert adapter.select_battery_design(tmp_path,site,True)==target
    battery['common_land_use']['common_pv_area_ha']=3.
    target.write_text(json.dumps(battery),encoding='utf-8')
    with pytest.raises(ValueError,match='gemeinsamen'):
        adapter.select_battery_design(tmp_path,site,True)


def test_original_designs_still_load_without_common_fields():
    original_root=Path(config_h2.__file__).resolve().parent
    for name in ['h2_eu_case_studies_2023_dynamic.json','h2_eu_case_studies_2023_battery_dynamic.json']:
        for site in SITES:
            cfg=load_eu_site_configuration(site,design_path=original_root/'input_data'/name)
            assert not cfg.config.land_use.pv.enabled and not cfg.config.land_use.wind.enabled


@pytest.mark.parametrize('keep_common', [False, True])
def test_independent_site_mode_still_validates_exports(tmp_path,keep_common):
    design=design_fixture()
    resolved=load_eu_land_use(design,site_id=SITES[0]).metadata()
    for tech in ['pv','wind']:
        resolved[tech]['provenance'].pop('common_land_use')
    design['sites'][0]['land_use']=resolved
    design['sites'][1]['land_use']=design_fixture(active=False)['sites'][1]['land_use']
    design['common_land_use']=design_fixture(active=False)['common_land_use']
    if not keep_common: design.pop('common_land_use')
    path=write_design(tmp_path,design)
    site=load_eu_site_configuration(SITES[0],design_path=path)
    capacities={'pv_capacity_mw':1.,'wind_capacity_mw':1.}
    report=land_use_results(site.config.land_use,capacities)
    metadata={'input':{'eu_site_configuration':site.metadata},'land_use':site.config.land_use.metadata(),
              'land_use_results':report}
    checks=check_land_use_export({**capacities,**report},metadata)
    assert checks and all(check[3] for check in checks)
