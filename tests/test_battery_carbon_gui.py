"""Artificial short cases test bookkeeping and wiring, not empirical prices."""
from dataclasses import asdict, replace
from io import StringIO
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from h2_battery_carbon import add_carbon_account, carbon_account_metadata
from h2_battery_validation import check_battery_carbon_export
from test_battery_integration import fixture_battery, fixture_data


def known_dispatch():
    return pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=3, freq='h', tz='UTC'),
        'battery_energy_mwh': [0., 8., 4.], 'battery_charge_mwh': [0., 10., 0.],
        'battery_discharge_mwh': [0., 0., 2.], 'grid_import_mwh': [0., 5., 1.],
        'pv_self_consumption_mwh': [0., 5., 0.], 'wind_self_consumption_mwh': [0., 0., 0.],
        'grid_emission_factor_kg_co2e_per_mwh': [999., 100., 1000.],
        'battery_qualified_energy_mwh': [0., 4., 2.],
    })


def spec():
    return fixture_battery(charge_efficiency=.8, discharge_efficiency=.5, standby_loss_per_hour=0)


def metadata(b):
    return {'battery': b.metadata(), 'battery_carbon_account': carbon_account_metadata(),
            'calendar_scope': {'annualization': {'time_step_hours': 1}}}


def test_grid_charging_keeps_original_hour_and_balances_losses():
    h = add_carbon_account(known_dispatch(), spec())
    assert h.battery_grid_charge_mwh.tolist() == [0., 5., 0.]
    assert h.battery_co2_charge_kg_co2e.tolist() == [0., 500., 0.]
    assert h.battery_co2_known_stock_kg_co2e.to_numpy() == pytest.approx([0, 400, 200])
    assert h.battery_co2_discharge_known_kg_co2e.to_numpy() == pytest.approx([0, 0, 100])
    assert h.battery_co2_loss_known_kg_co2e.to_numpy() == pytest.approx([0, 100, 100])
    assert h.battery_co2_intensity_kg_co2e_per_mwh.iloc[-1] == 50
    assert h.battery_co2_charge_kg_co2e.sum() == pytest.approx(
        h.battery_co2_known_stock_kg_co2e.iloc[-1]+h.battery_co2_discharge_known_kg_co2e.sum()+h.battery_co2_loss_known_kg_co2e.sum())
    checks = check_battery_carbon_export(h, metadata(spec()))
    assert all(c[3] for c in checks), checks


def test_unknown_opening_emissions_never_become_zero_credit():
    b = replace(spec(), standby_loss_per_hour=.1)
    h = known_dispatch()
    h['battery_energy_mwh'] = [4., 3.6, 1.44]
    h['battery_charge_mwh'] = [.5, 0., 0.]
    h['battery_discharge_mwh'] = [0., 0., .9]
    h['grid_import_mwh'] = [.5, 0., 0.]
    h['pv_self_consumption_mwh'] = 0.
    h['grid_emission_factor_kg_co2e_per_mwh'] = [100., 999., 999.]
    result = add_carbon_account(h, b)
    assert result.battery_co2_known_stock_kg_co2e.to_numpy() == pytest.approx([40, 36, 14.4])
    assert result.battery_unknown_origin_energy_mwh.to_numpy() == pytest.approx([3.6, 3.24, 1.296])
    assert result.battery_co2_stock_kg_co2e.isna().all()
    assert not result.battery_co2_stock_complete.any()
    assert result.battery_co2_intensity_kg_co2e_per_mwh.isna().all()
    checks = check_battery_carbon_export(result, metadata(b))
    assert all(c[3] for c in checks), checks


def test_regulatory_export_preserves_battery_stock_at_completeness_threshold():
    from config_h2 import Scenario
    from opt_hydrogen_functions import _add_regulatory_emission_columns

    dispatch = known_dispatch()
    dispatch['battery_energy_mwh'] = 4e-9
    dispatch['battery_charge_mwh'] = 0.0
    dispatch['battery_discharge_mwh'] = 0.0
    dispatch['regulatory_grid_emission_factor_kg_co2e_per_mwh'] = 200.0
    dispatch['rf_nbo_electricity_mwh'] = dispatch.grid_import_mwh + dispatch.pv_self_consumption_mwh
    account = add_carbon_account(dispatch, spec())
    exported = _add_regulatory_emission_columns(account, Scenario.REFERENCE)
    saved = pd.read_csv(StringIO(exported.to_csv(index=False)))

    assert saved.battery_unknown_origin_energy_mwh.tolist() == [4e-9] * len(saved)
    assert not saved.battery_co2_stock_complete.any()
    assert saved.battery_co2_stock_kg_co2e.isna().all()
    assert all(c[3] for c in check_battery_carbon_export(saved, metadata(spec())))


@pytest.mark.parametrize('column', ['battery_co2_charge_kg_co2e', 'battery_co2_discharge_known_kg_co2e',
    'battery_co2_known_stock_kg_co2e', 'battery_co2_loss_known_kg_co2e', 'battery_unknown_origin_energy_mwh'])
def test_independent_validator_rejects_tampering(column):
    h = add_carbon_account(known_dispatch(), spec())
    h.loc[2, column] += 1.
    assert not all(c[3] for c in check_battery_carbon_export(h, metadata(spec())))


def test_unknown_grid_factor_is_rejected():
    h = known_dispatch(); h.loc[1, 'grid_emission_factor_kg_co2e_per_mwh'] = np.nan
    with pytest.raises(ValueError, match='complete hourly'):
        add_carbon_account(h, spec())


def test_figure_uses_carryover_stock_and_keeps_hourly_exports(tmp_path):
    from gui.battery_plotting import battery_carbon_figure
    import matplotlib.pyplot as plt
    h = add_carbon_account(known_dispatch(), spec()).iloc[1:].copy()
    fig = battery_carbon_figure(h)
    assert fig.axes[2].lines[0].get_ydata()[0] == pytest.approx(400)
    fig.savefig(tmp_path/'battery_carbon.png', dpi=110)
    plt.close(fig)


def test_battery_dispatch_affects_cost_optimization_without_recounting_emissions():
    from config_h2 import DEFAULT_CONFIG
    from opt_hydrogen_functions import optimize_hydrogen_system
    data = fixture_data()
    no_battery = optimize_hydrogen_system(data, solver_backend='scipy_highs')
    battery = optimize_hydrogen_system(data, config=replace(DEFAULT_CONFIG, battery=fixture_battery()), solver_backend='scipy_highs')
    assert battery.objective_eur_per_year < no_battery.objective_eur_per_year
    h = battery.hourly_operation
    assert h.battery_discharge_mwh.sum() > 0
    assert battery.annual_grid_emissions_kg_co2e == pytest.approx(
        (h.grid_import_mwh*h.grid_emission_factor_kg_co2e_per_mwh).sum()*battery.annualization_factor)
    assert h.attrs['battery_carbon_account']['system_emission_addition'] is False


@pytest.mark.parametrize('site,rate', [('hamburg_moorburg', .033), ('huelva_la_rabida', .0535)])
def test_approved_gui_design_preserves_costs_and_finance(site, rate):
    from eu_site_configuration import load_eu_site_configuration
    root = Path(__file__).resolve().parents[1]
    design = root/'input_data/h2_eu_case_studies_battery_dynamic.json'
    selected = load_eu_site_configuration(site, design_path=design)
    b = selected.config.battery
    assert b.real_wacc_fraction == rate
    assert b.energy_capex_eur_per_mwh == 560000
    assert b.power_capex_eur_per_mw == 100000
    assert b.provenance['price_year'] == 2025
    assert b.provenance['price_conversion_applied'] is False
    assert load_eu_site_configuration(site).config.battery is None


def test_gui_identity_separates_battery_and_reconstructs_wacc(tmp_path):
    from gui.analysis_contracts import native_contract_fields
    scalar = {'value': .05, 'unit': 'fraction', 'reference_year': 2021}
    md = {'model_parameters': {'technologies.pv.real_wacc_fraction': scalar}, 'battery': fixture_battery().metadata()}
    base = native_contract_fields(md, {'parameter': 'baseline'}, tmp_path, tmp_path)
    old = native_contract_fields({**md, 'battery': None}, {'parameter': 'baseline'}, tmp_path, tmp_path)
    assert base['__native_configuration_sha256'] != old['__native_configuration_sha256']
    changed = json.loads(json.dumps(md)); changed['battery']['real_wacc_fraction'] = .06
    changed['model_parameters']['technologies.pv.real_wacc_fraction']['value'] = .06
    changed['sensitivity_override'] = {'parameter': 'real_wacc_multiplier', 'value': 1.2,
        'changed_scalar_parameters': {'technologies.pv.real_wacc_fraction': {'base_value': .05}}}
    variant = native_contract_fields(changed, {'parameter': 'real_wacc_multiplier'}, tmp_path, tmp_path)
    assert variant['__baseline_configuration_sha256'] == base['__native_configuration_sha256']
