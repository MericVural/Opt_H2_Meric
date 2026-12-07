"""Independent land checks from saved exports; imports no optimizer/config helpers."""
from __future__ import annotations
import hashlib
import json
import math
from pathlib import Path

def active_land_identity(metadata):
    value = metadata.get('land_use')
    if not isinstance(value, dict) or not (any((isinstance(value.get(k), dict) and value[k].get('enabled') for k in ('pv', 'wind'))) or any(value.get(k) is not None for k in ('max_pv_capacity_mw','max_wind_capacity_mw','fixed_pem_capacity_mw'))):
        return None
    return value

def _require(condition):
    if not condition:
        raise ValueError("Saved land contract is inconsistent")


def _number(value):
    if isinstance(value, bool):
        raise ValueError('Boolean is not an area or capacity')
    result = float(value)
    if not math.isfinite(result):
        raise ValueError('Non-finite land result')
    return result

def _empty(value):
    return value is None or str(value).lower() in ('nan', '', 'none')

def _same_export_value(left, right):
    if _empty(left) or _empty(right):
        return _empty(left) and _empty(right)
    if str(left).lower() == str(right).lower():
        return True
    try:
        return math.isclose(_number(left), _number(right), rel_tol=1e-9, abs_tol=1e-8)
    except (ValueError, TypeError):
        return False


def _design_land_spec(design, site_id, site_metadata):
    """Independently bind shared inputs to both source-site records."""
    records = design["sites"]
    selected = [row for row in records if row.get("site_id") == site_id]
    _require(len(selected) == 1)
    common = design.get("common_land_use")
    if not common or not common.get("enabled"):
        return selected[0].get("land_use")
    _require(site_metadata.get("common_land_use") == common)
    _require(set(common) == {
        "schema_version", "enabled", "common_pv_area_ha", "common_wind_area_ha",
        "common_pv_specific_area_ha_per_mwp_dc", "common_wind_specific_area_ha_per_mw",
        "comparison_kind", "geographic_scope", "geographic_rule",
        "availability_reference_year", "approval_reference"})
    _require(common["schema_version"] == "common-land-use-1" and common["enabled"] is True)
    _require(common["geographic_scope"] == "industrial_sites_only")
    _require(common["comparison_kind"] in ("standardized_scenario", "verified_local_availability"))
    _require(type(common["availability_reference_year"]) is int
             and 1900 <= common["availability_reference_year"] <= 2200)
    for name in ("geographic_rule", "approval_reference"):
        _require(isinstance(common[name], str) and bool(common[name].strip()))
    _require(len(records) == 2 and {r["site_id"] for r in records}
             == {"hamburg_moorburg", "huelva_la_rabida"})
    resolved = {}
    for row in records:
        spec = json.loads(json.dumps(row["land_use"]))
        _require(spec["schema_version"] == "land-use-1" and spec["site_id"] == row["site_id"])
        _require(spec["overlap_policy"] in ("separate_areas", "approved_co_use"))
        _require(isinstance(spec["overlap_evidence"], str) and bool(spec["overlap_evidence"].strip()))
        if spec["overlap_policy"] == "approved_co_use":
            _require(isinstance(spec["overlap_approval_reference"], str)
                     and bool(spec["overlap_approval_reference"].strip()))
        for tech, factor_key, capacity_basis, area_basis in (
            ("pv", "common_pv_specific_area_ha_per_mwp_dc", "MWp_DC", "total_pv_site"),
            ("wind", "common_wind_specific_area_ha_per_mw", "MW_rated", "total_wind_park")):
            area, factor = common[f"common_{tech}_area_ha"], common[factor_key]
            _require(type(area) in (float, int) and type(factor) in (float, int))
            _require(_number(area) >= 0 and _number(factor) > 0)
            budget = spec[tech]
            _require(type(budget["enabled"]) is bool)
            for key, value in (("available_area_ha", area), ("specific_area_ha_per_mw", factor),
                               ("capacity_basis", capacity_basis), ("area_basis", area_basis)):
                _require(budget[key] is None or (type(budget[key]) is not bool and budget[key] == value))
                budget[key] = value
            budget["enabled"] = True
            evidence = budget["provenance"]
            _require(evidence["status"] in ("user_approved", "synthetic_test"))
            for name in ("area_source", "specific_area_source", "geographic_boundary", "limitations", "approval_reference"):
                _require(isinstance(evidence[name], str) and bool(evidence[name].strip()))
            _require(type(evidence["area_reference_year"]) is int
                     and evidence["area_reference_year"] == common["availability_reference_year"])
            _require(type(evidence["specific_area_reference_year"]) is int
                     and 1900 <= evidence["specific_area_reference_year"] <= 2200)
            if common["comparison_kind"] == "verified_local_availability":
                _require(type(evidence["locally_available_area_ha"]) in (int, float)
                         and _number(evidence["locally_available_area_ha"]) >= area)
                for name in ("local_availability_evidence", "planning_evidence", "rights_evidence"):
                    _require(isinstance(evidence[name], str) and bool(evidence[name].strip()))
            _require("common_land_use" not in evidence or evidence["common_land_use"] == common)
            evidence["common_land_use"] = common
        resolved[row["site_id"]] = spec
    first, second = resolved.values()
    _require(first["overlap_policy"] == second["overlap_policy"])
    for tech in ("pv", "wind"):
        for key in ("specific_area_source", "specific_area_reference_year", "status"):
            _require(first[tech]["provenance"][key] == second[tech]["provenance"][key])
    batteries = [{k: v for k, v in (row.get("battery") or {}).items()
                  if k not in ("real_wacc_fraction", "provenance")} for row in records]
    _require(batteries[0] == batteries[1])
    return resolved[site_id]


def check_land_use_export(summary, metadata, hourly=None, validated_input=None):
    checks = []

    def add(name, passed):
        checks.append((name, float(bool(passed)), '= 1', bool(passed)))
    spec = metadata.get('land_use')
    if spec is None and 'land_use_status' not in summary:
        return checks
    try:
        _require(isinstance(spec, dict) and spec.get('schema_version') == 'land-use-1')
        site = metadata.get('input', {}).get('eu_site_configuration')
        if site:
            _require(site.get('land_use') == spec and site.get('site_id') == spec.get('site_id'))
            if active_land_identity(metadata):
                raw = Path(site['design_path']).read_bytes()
                _require(hashlib.sha256(raw).hexdigest() == site['design_sha256'])
                bound = _design_land_spec(json.loads(raw), spec["site_id"], site)
                if site.get('manual_limits') is not None:
                    bound = _manual_expected(json.loads(raw), spec['site_id'], site, spec)
                _require(bound == spec)
        if spec['pv']['enabled'] and spec['wind']['enabled']:
            _require(spec.get('overlap_policy') in ('separate_areas', 'approved_co_use'))
            _require(isinstance(spec.get('overlap_evidence'), str) and spec['overlap_evidence'].strip())
            if spec['overlap_policy'] == 'approved_co_use':
                _require(spec.get('overlap_approval_reference'))
        add('land_configuration_binding', True)
    except (AssertionError, KeyError, TypeError, ValueError, OSError, StopIteration):
        add('land_configuration_binding', False)
        return checks
    statuses = []
    for technology, basis, area_basis in (('pv', 'MWp_DC', 'total_pv_site'), ('wind', 'MW_rated', 'total_wind_park')):
        try:
            budget = spec[technology]
            _require(type(budget['enabled']) is bool)
            enabled = budget['enabled']
            _require(str(summary[f'{technology}_land_enabled']).lower() == str(enabled).lower())
            fields = ('available_area_ha', 'used_area_ha', 'remaining_area_ha', 'area_utilization_percent', 'area_binding')
            if not enabled:
                _require(all(f'{technology}_{key}' in summary for key in fields))
                _require(all((_empty(summary.get(f'{technology}_{key}')) for key in fields)))
                add(f'{technology}_land_inactive', True)
                continue
            _require(spec.get('site_id'))
            area = _number(budget['available_area_ha'])
            factor = _number(budget['specific_area_ha_per_mw'])
            _require(area >= 0 and factor > 0)
            _require(budget['capacity_basis'] == basis and budget['area_basis'] == area_basis)
            source = budget['provenance']
            _require(source['status'] in ('user_approved', 'synthetic_test', 'user_scenario'))
            _require(source['status'] != 'user_scenario' or spec.get('manual_comparison') is not None)
            statuses.append(source['status'])
            for key in ('area_source', 'specific_area_source', 'geographic_boundary', 'limitations', 'approval_reference'):
                _require(isinstance(source[key], str) and source[key].strip())
            if source['status'] != 'user_scenario':
                for key in ('area_reference_year', 'specific_area_reference_year'):
                    _require(type(source[key]) is int and 1900 <= source[key] <= 2200)
            capacity = _number(summary[f'{technology}_capacity_mw'])
            _require(capacity >= -1e-07)
            used = capacity * factor
            tolerance = 1e-06 * max(1.0, area)
            add(f'{technology}_land_limit', used <= area + tolerance)
            expected = dict(available_area_ha=area, used_area_ha=used, remaining_area_ha=area - used)
            for name, value in expected.items():
                _require(abs(_number(summary[f'{technology}_{name}']) - value) <= tolerance)
            utilization = summary.get(f'{technology}_area_utilization_percent')
            _require(_empty(utilization) if area == 0 else math.isclose(_number(utilization), 100 * used / area, rel_tol=1e-07, abs_tol=1e-05))
            binding = abs(area - used) <= tolerance
            _require(str(summary[f'{technology}_area_binding']).lower() == str(binding).lower())
            add(f'{technology}_land_reporting', True)
            if hourly is not None and validated_input is not None:
                step = _number(metadata['model_parameters']['study.time_step_hours']['value'])
                expected_energy = validated_input[f'{technology}_capacity_factor'].astype(float) * capacity * step
                available_energy = hourly[f'{technology}_available_mwh'].astype(float)
                residual = max(abs(available_energy.to_numpy() - expected_energy.to_numpy()))
                generation_excess = max(hourly[f'{technology}_generation_mwh'].to_numpy() - expected_energy.to_numpy())
                add(f'{technology}_land_capacity_dispatch', residual <= 1e-06 and generation_excess <= 1e-06)
        except (AssertionError, KeyError, TypeError, ValueError, OverflowError):
            add(f'{technology}_land_reporting', False)
    expected_status = 'standardized_scenario' if spec.get('manual_comparison') is not None else 'synthetic_test' if 'synthetic_test' in statuses else 'user_approved' if statuses else 'disabled'
    add('land_status_label', summary.get('land_use_status') == expected_status)
    recorded = metadata.get('land_use_results', {})
    expected_keys = {'land_use_status'} | {f'{tech}_{key}' for tech in ('pv', 'wind')
        for key in ('land_enabled', 'available_area_ha', 'used_area_ha', 'remaining_area_ha',
                    'area_utilization_percent', 'area_binding')}
    add('land_result_metadata', isinstance(recorded, dict) and set(recorded) == expected_keys
        and all(_same_export_value(value, summary.get(key)) for key, value in recorded.items()))
    if hourly is not None:
        try:
            factor = _number(summary['annualization_factor'])
            for key, column, scale in (('annual_grid_import_mwh', 'grid_import_mwh', 1), ('annual_h2_produced_t', 'h2_production_kg', 0.001), ('annual_h2_delivered_t', 'h2_demand_kg', 0.001)):
                expected = float(hourly[column].sum()) * factor * scale
                add(key + '_reconstructed', math.isclose(_number(summary[key]), expected, rel_tol=1e-08, abs_tol=1e-06))
        except (KeyError, TypeError, ValueError):
            add('land_related_annual_outputs', False)
    checks.extend(check_plant_limits_export(summary, metadata, hourly))
    return checks


def _manual_expected(design, site_id, site, declared):
    """Reconstruct the manual override independently of model/config code."""
    import copy
    capacity_keys = ('max_pv_capacity_mw', 'max_wind_capacity_mw', 'fixed_pem_capacity_mw')
    manual = site['manual_limits']
    _require(manual == declared['manual_comparison'])
    _validate_manual_record(manual)
    if design.get('common_plant_limits') is not None:
        _require(design['common_plant_limits'] == manual)
    else:
        receipt = site['manual_limits_source']
        raw = Path(receipt['path']).read_bytes()
        _require(hashlib.sha256(raw).hexdigest() == receipt['sha256'])
        _require(json.loads(raw) == manual)
    records = design['sites']
    _require(len(records) == 2 and {r['site_id'] for r in records} == {'hamburg_moorburg', 'huelva_la_rabida'})
    resolved = {}
    for row in records:
        # Reconstruct both sites, including the existing common-land contract.
        original = _design_land_spec(design, row['site_id'], site)
        if original is None:
            original = dict(schema_version='land-use-1', site_id=row['site_id'],
                pv=dict(enabled=False,available_area_ha=None,specific_area_ha_per_mw=None,
                        capacity_basis=None,area_basis=None,provenance={}),
                wind=dict(enabled=False,available_area_ha=None,specific_area_ha_per_mw=None,
                          capacity_basis=None,area_basis=None,provenance={}),
                overlap_policy='unresolved',overlap_evidence=None,overlap_approval_reference=None)
        expected = copy.deepcopy(original)
        for name in capacity_keys:
            _require(original.get(name) is None or original[name] == manual[name])
            if manual[name] is not None:
                expected[name] = manual[name]
            else:
                expected.pop(name, None)
        for tech in ('pv','wind'):
            area, factor = manual[f'max_{tech}_area_ha'], manual[f'{tech}_specific_area_ha_per_mw']
            budget = original[tech]
            if budget['enabled']:
                _require(budget['available_area_ha'] == area and budget['specific_area_ha_per_mw'] == factor)
            elif area is not None:
                expected[tech] = dict(enabled=True,available_area_ha=area,specific_area_ha_per_mw=factor,
                    capacity_basis='MWp_DC' if tech == 'pv' else 'MW_rated',
                    area_basis='total_pv_site' if tech == 'pv' else 'total_wind_park',
                    provenance=dict(status='user_scenario',area_source='Explicit manual standardized scenario',
                        specific_area_source=manual['assumption_reference'],
                        geographic_boundary='industrial_sites_only; no verified local availability',
                        limitations='No local area proof; excludes total PEM/compressor/storage/battery land demand',
                        approval_reference=manual['assumption_reference']))
        if manual['max_pv_area_ha'] is not None and manual['max_wind_area_ha'] is not None:
            if original['pv']['enabled'] and original['wind']['enabled']:
                _require(original['overlap_policy'] == manual['overlap_policy'])
            expected.update(overlap_policy=manual['overlap_policy'],overlap_evidence=manual['overlap_evidence'],
                overlap_approval_reference=manual['assumption_reference'] if manual['overlap_policy']=='approved_co_use' else None)
        expected['manual_comparison'] = manual
        resolved[row['site_id']] = expected
    first, second = resolved.values()
    for tech in ('pv','wind'):
        _require(first[tech]['enabled'] == second[tech]['enabled'])
        if first[tech]['enabled']:
            for key in ('available_area_ha','specific_area_ha_per_mw','capacity_basis','area_basis'):
                _require(first[tech][key] == second[tech][key])
    batteries = [{k:v for k,v in (row.get('battery') or {}).items() if k not in ('real_wacc_fraction','provenance')} for row in records]
    _require(batteries[0] == batteries[1])
    return resolved[site_id]


def _validate_manual_record(manual):
    _require(isinstance(manual,dict) and set(manual) == {'schema_version','max_pv_area_ha','max_wind_area_ha',
        'max_pv_capacity_mw','max_wind_capacity_mw','pv_specific_area_ha_per_mw',
        'wind_specific_area_ha_per_mw','fixed_pem_capacity_mw','comparison_kind',
        'geographic_scope','assumption_reference','overlap_policy','overlap_evidence'})
    _require(manual['schema_version']=='manual-plant-limits-1' and manual['comparison_kind']=='standardized_scenario'
             and manual['geographic_scope']=='industrial_sites_only')
    _require(isinstance(manual['assumption_reference'],str) and bool(manual['assumption_reference'].strip()))
    for name in ('max_pv_area_ha','max_wind_area_ha','max_pv_capacity_mw','max_wind_capacity_mw',
                 'pv_specific_area_ha_per_mw','wind_specific_area_ha_per_mw','fixed_pem_capacity_mw'):
        value = manual[name]
        _require(value is None or (type(value) in (int,float) and math.isfinite(value) and value >= 0))
    _require(manual['fixed_pem_capacity_mw'] is not None)
    for tech in ('pv','wind'):
        factor = manual[f'{tech}_specific_area_ha_per_mw']
        _require(factor is None or factor > 0)
        if manual[f'max_{tech}_area_ha'] is not None:
            _require(factor is not None and factor > 0)
    _require(manual['overlap_policy'] in ('unresolved','separate_areas','approved_co_use'))
    if manual['max_pv_area_ha'] is not None and manual['max_wind_area_ha'] is not None:
        _require(manual['overlap_policy'] != 'unresolved' and isinstance(manual['overlap_evidence'],str)
                 and bool(manual['overlap_evidence'].strip()))


def check_plant_limits_export(summary, metadata, hourly=None):
    """Equality, independent upper bounds, dispatch, utilization and full PEM costs."""
    spec = metadata.get('land_use', {})
    keys = ('max_pv_capacity_mw','max_wind_capacity_mw','fixed_pem_capacity_mw')
    if ('plant_limit_results' not in metadata and 'pem_capacity_mode' not in summary
            and not any(spec.get(k) is not None for k in keys)):
        return []
    checks = []
    def add(name, passed):
        checks.append((name,float(bool(passed)),'= 1',bool(passed)))
    try:
        for key in keys:
            value = spec.get(key)
            _require(value is None or (type(value) in (int,float) and math.isfinite(value) and value >= 0))
        if spec.get('manual_comparison') is not None:
            manual = spec['manual_comparison']
            _validate_manual_record(manual)
            _require(all(spec.get(k) == manual[k] for k in keys))
            for tech in ('pv','wind'):
                if manual[f'max_{tech}_area_ha'] is not None:
                    _require(spec[tech]['enabled'] and spec[tech]['available_area_ha'] == manual[f'max_{tech}_area_ha']
                             and spec[tech]['specific_area_ha_per_mw'] == manual[f'{tech}_specific_area_ha_per_mw'])
        fixed = spec.get('fixed_pem_capacity_mw')
        capacity = _number(summary['electrolyzer_capacity_mw'])
        expected = {'fixed_pem_capacity_mw':fixed, 'pem_capacity_mode':'fixed' if fixed is not None else 'optimized'}
        add('fixed_pem_capacity_equality', fixed is None or abs(capacity-fixed) <= 1e-6*max(1,fixed))
        for tech in ('pv','wind'):
            budget = spec[tech]
            maximum = spec.get(f'max_{tech}_capacity_mw')
            area = budget['available_area_ha'] if budget['enabled'] else None
            factor = budget['specific_area_ha_per_mw'] if budget['enabled'] else None
            derived = area / factor if budget['enabled'] else None
            limits = [v for v in (maximum,derived) if v is not None]
            effective = min(limits) if limits else None
            actual = _number(summary[f'{tech}_capacity_mw'])
            add(f'{tech}_direct_capacity_limit', maximum is None or actual <= maximum+1e-6*max(1,maximum))
            expected.update({f'max_{tech}_area_ha':area,f'{tech}_specific_area_ha_per_mw':factor,
                f'max_{tech}_capacity_mw':maximum,f'{tech}_effective_capacity_limit_mw':effective,
                f'{tech}_capacity_limit_utilization_percent':100*actual/maximum if maximum is not None and maximum > 0 else None,
                f'{tech}_effective_limit_utilization_percent':100*actual/effective if effective is not None and effective > 0 else None,
                f'{tech}_capacity_limit_binding':abs(actual-maximum) <= 1e-6*max(1,maximum) if maximum is not None else None})
        if hourly is not None:
            energy = hourly['electrolyzer_electricity_mwh'].astype(float)
            step = _number(metadata['model_parameters']['study.time_step_hours']['value'])
            add('pem_hourly_capacity_limit', bool((energy >= -1e-6).all() and (energy <= capacity*step+1e-6).all()))
            full_load = float(energy.sum())*_number(summary['annualization_factor'])/capacity if capacity > 0 else None
            expected.update(electrolyzer_full_load_hours=full_load,
                            electrolyzer_utilization_percent=100*full_load/_number(summary['annual_hours']) if full_load is not None else None)
        else:
            for key in ('electrolyzer_full_load_hours','electrolyzer_utilization_percent'):
                expected[key] = summary.get(key)
        _require(all(key in summary and _same_export_value(summary[key],value) for key,value in expected.items()))
        recorded = metadata['plant_limit_results']
        _require(set(recorded)==set(expected) and all(_same_export_value(recorded[k],v) for k,v in expected.items()))
        add('plant_limit_reporting',True)
        parameters = metadata['model_parameters']
        def parameter(name):
            return _number(parameters['technologies.electrolyzer.'+name]['value'])
        lifetime, rate = parameter('lifetime_years'), parameter('real_wacc_fraction')
        recovery = 1/lifetime if rate == 0 else rate/(1-(1+rate)**(-lifetime))
        capex = capacity*1000*parameter('capex_eur_per_kw')*recovery
        opex = capacity*1000*parameter('fixed_opex_eur_per_kw_year')
        add('pem_full_annual_capex', math.isclose(_number(summary['electrolyzer_annualized_capex_eur_per_year']),capex,rel_tol=1e-9,abs_tol=.01))
        add('pem_full_annual_fixed_opex', math.isclose(_number(summary['electrolyzer_fixed_opex_eur_per_year']),opex,rel_tol=1e-9,abs_tol=.01))
    except (KeyError,TypeError,ValueError,OverflowError,ZeroDivisionError):
        add('plant_limit_reporting',False)
    return checks
