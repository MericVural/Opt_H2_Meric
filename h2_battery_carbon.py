"""Hourly attribution of the grid-emission contribution carried by a battery.

Post-dispatch accounting, never a second objective or an extra grid emission.
The original physical E[0] is an unknown opening inventory. Known emissions
and unknown-origin energy are therefore conserved as separate quantities.
See docs/DYNAMISCHE_EMISSIONEN.md for the declared mixing convention.
"""
from __future__ import annotations

import numpy as np

METHOD = 'hourly_grid_contribution_proportional_bus_and_stock_v1'


def carbon_account_metadata():
    return {
        'method': METHOD,
        'boundary': 'attribution_of_existing_operational_grid_emissions_only',
        'allocation': 'proportional_shared_bus_then_well_mixed_inventory',
        'factor_time': 'hour_of_grid_import_for_charging',
        'initial_inventory': 'unknown_emission_intensity_not_zero',
        'losses': 'separate_emission_allocation_to_charge_standby_discharge_losses',
        'system_emission_addition': False,
        'optimization_effect': 'reporting_only_cost_objective_unchanged',
        'source_ids': ['Q011', 'Q028', 'Q029', 'Q030', 'Q031', 'Q032'],
    }


def add_carbon_account(frame, battery, dt=1.0):
    """Evaluate the entire chronological dispatch before any GUI time slicing.

    Input/output energy is MWh per interval. PV/wind are not assigned lifecycle
    factors: this is specifically the *grid* contribution, not a product LCA.
    Loss attribution retains total emissions across stock, output and losses.
    """
    result = frame.copy()
    get = lambda name: result[name].to_numpy(dtype=float)
    e, charge, discharge = (get('battery_'+s+'_mwh') for s in ('energy', 'charge', 'discharge'))
    grid, pv, wind = (get(s+'_mwh') for s in ('grid_import', 'pv_self_consumption', 'wind_self_consumption'))
    factor = get('grid_emission_factor_kg_co2e_per_mwh')
    if not len(e) or not np.isfinite(np.r_[e, charge, discharge, grid, pv, wind, factor]).all():
        raise ValueError('Battery CO2 account requires complete hourly dispatch and grid factors.')
    if np.min(np.r_[e, charge, discharge, grid, pv, wind, factor]) < -1e-6:
        raise ValueError('Negative input in battery CO2 account.')
    if np.max(np.minimum(charge, discharge)) > 1e-6:
        raise ValueError('Battery CO2 account requires mutually exclusive charge/discharge.')
    # Only numerical solver residues are clipped, never missing source values.
    e, charge, discharge, grid, pv, wind = [np.maximum(v, 0) for v in (e, charge, discharge, grid, pv, wind)]
    spec = battery if isinstance(battery, dict) else battery.metadata()
    eta_c, eta_d = float(spec['charge_efficiency']), float(spec['discharge_efficiency'])
    survival = 1-float(spec['standby_loss_per_hour'])*dt
    if not (0 < eta_c <= 1 and 0 < eta_d <= 1 and 0 < survival <= 1):
        raise ValueError('Invalid battery parameters for CO2 account.')
    supply = grid+pv+wind
    grid_share = np.divide(grid, supply, out=np.zeros(len(e)), where=supply > 0)
    if np.any((charge > 1e-6) & (supply <= 0)):
        raise ValueError('Battery charging without a supplied electricity bus.')
    grid_charge = charge*grid_share
    gross = grid_charge*factor
    known, unknown, grid_stock = 0.0, float(e[0]), 0.0
    rows = []
    for i in range(len(e)):
        previous = e[i-1] if i else e[0]
        if previous <= 1e-12 and discharge[i] > 1e-6:
            raise ValueError('Battery discharge without opening energy inventory.')
        intensity = known/previous if previous > 1e-12 else 0.0
        unknown_share = unknown/previous if previous > 1e-12 else 0.0
        grid_fraction = grid_stock/previous if previous > 1e-12 else 0.0
        outgoing = discharge[i]*intensity
        charge_loss = (1-eta_c)*gross[i]
        standby_loss = (1-survival)*known
        discharge_loss = (1/eta_d-1)*outgoing
        loss = charge_loss+standby_loss+discharge_loss
        next_known = known+gross[i]-outgoing-loss
        next_unknown = survival*unknown-unknown_share*discharge[i]/eta_d
        next_grid = survival*grid_stock+eta_c*grid_charge[i]-grid_fraction*discharge[i]/eta_d
        if min(next_known, next_unknown, next_grid) < -1e-5 or next_unknown+next_grid > e[i]+1e-5:
            raise ValueError('Battery carbon inventory contradicts physical dispatch.')
        known, unknown, grid_stock = max(0., next_known), max(0., next_unknown), max(0., next_grid)
        complete = unknown <= 1e-9
        rows.append((known, unknown, grid_stock, outgoing, loss, charge_loss,
                     standby_loss, discharge_loss, unknown_share*discharge[i],
                     known if complete else np.nan,
                     known/e[i] if complete and e[i] > 1e-9 else np.nan, complete))
    result['battery_grid_charge_mwh'] = grid_charge
    result['battery_co2_charge_kg_co2e'] = gross
    names = ('battery_co2_known_stock_kg_co2e', 'battery_unknown_origin_energy_mwh',
             'battery_grid_origin_energy_mwh', 'battery_co2_discharge_known_kg_co2e',
             'battery_co2_loss_known_kg_co2e', 'battery_co2_charge_loss_kg_co2e',
             'battery_co2_standby_loss_known_kg_co2e', 'battery_co2_discharge_loss_known_kg_co2e',
             'battery_unknown_origin_discharge_mwh', 'battery_co2_stock_kg_co2e',
             'battery_co2_intensity_kg_co2e_per_mwh', 'battery_co2_stock_complete')
    for j, name in enumerate(names):
        result[name] = [row[j] for row in rows]
    result['battery_co2_cumulative_charge_kg_co2e'] = np.cumsum(gross)
    result['battery_co2_account_method'] = METHOD
    result.attrs['battery_carbon_account'] = carbon_account_metadata()
    return result
