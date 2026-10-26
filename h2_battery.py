"""Unchanged ammonia battery physics, with separate H2 eligibility accounting.

The source's self-referencing first hour and E_last >= E_0 are intentional.
They are not replaced by the cyclic boundary used for the H2 tank.
No prices or scientific default parameters are invented by this module.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from math import isfinite
from typing import Callable


@dataclass(frozen=True)
class BatteryConfig:
    energy_capex_eur_per_mwh: float
    power_capex_eur_per_mw: float
    energy_opex_fraction: float
    power_opex_fraction: float
    energy_lifetime_years: float
    power_lifetime_years: float
    project_lifetime_years: float
    real_wacc_fraction: float
    charge_efficiency: float
    discharge_efficiency: float
    standby_loss_per_hour: float
    soc_min: float
    soc_max: float
    max_energy_mwh: float
    max_power_mw: float
    provenance: dict

    def validate(self):
        for name, value in asdict(self).items():
            if name == 'provenance':
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < 0:
                raise ValueError('Invalid battery parameter: ' + name)
        for value in (self.charge_efficiency, self.discharge_efficiency):
            if not 0 < value <= 1:
                raise ValueError('Battery efficiencies must be in (0,1].')
        if not 0 <= self.soc_min <= self.soc_max <= 1 or self.standby_loss_per_hour >= 1:
            raise ValueError('Invalid battery SOC or standby loss.')
        if not 0 < self.real_wacc_fraction < 1:
            raise ValueError('Original battery cost formula requires 0 < WACC < 1.')
        if min(self.energy_lifetime_years, self.power_lifetime_years, self.project_lifetime_years) <= 0:
            raise ValueError('Battery lifetimes must be positive.')
        if not isinstance(self.provenance, dict) or not self.provenance.get('source'):
            raise ValueError('Battery source contract is required.')

    def metadata(self):
        return {'schema_version': 'ammonia-battery-h2-1', **asdict(self),
                'physics': 'original_first_self_reference_end_ge_initial',
                'charging': 'shared_renewable_and_grid_bus',
                'qualified_initial_inventory_mwh': 0.0,
                'qualification_first_hour': 'no_credit_for_unknown_original_initial_stock',
                'cost_method': 'original_crf_replacements_75_percent_residual_value'}


def calc_crf(r: float, lt: float) -> float:
    """Original ammonia formula, without a replacement by H2 annuitization."""
    return (r * (1 + r) ** lt) / ((1 + r) ** lt - 1)


def rep_annual_int(unit_inv_cost: float, lt: int, r: float, ry: float, rep_factor=0.75) -> float:
    """Literal arithmetic of the source function, including its residual rule."""
    c_rep_total = 0
    unit_inv_cost = rep_factor * unit_inv_cost
    if ry > lt:
        rest = 1 - (lt/ry)
        crf = calc_crf(r, lt)
        c_rep_a = crf*((unit_inv_cost * rest) / ((1+r)**lt))
        c_rep_total -= c_rep_a
    elif ry < lt:
        replacement_times = (lt/ry)
        counter_ry = ry
        crf = calc_crf(r, lt)
        for _ in range(int(replacement_times)):
            c_rep_a = crf*(unit_inv_cost / ((1+r)**ry))
            c_rep_total += c_rep_a
            ry += counter_ry
        rest = 1 - (replacement_times % 1)
        c_rep_a = crf*((unit_inv_cost * rest) / ((1+r)**lt))
        c_rep_total -= c_rep_a
    else:
        c_rep_total = 0
    return c_rep_total


def cost_coefficients(config: BatteryConfig) -> dict[str, tuple[str, float]]:
    config.validate()
    result = {}
    for component, cost, life, om in (
        ('energy', config.energy_capex_eur_per_mwh, config.energy_lifetime_years, config.energy_opex_fraction),
        ('power', config.power_capex_eur_per_mw, config.power_lifetime_years, config.power_opex_fraction),
    ):
        cap = 'battery_energy_capacity_mwh' if component == 'energy' else 'battery_power_capacity_mw'
        result[f'battery_{component}_capital_eur_per_year'] = (cap, cost * calc_crf(config.real_wacc_fraction, config.project_lifetime_years))
        result[f'battery_{component}_replacement_eur_per_year'] = (cap, rep_annual_int(cost, config.project_lifetime_years, config.real_wacc_fraction, life))
        result[f'battery_{component}_fixed_opex_eur_per_year'] = (cap, cost * om)
    return result


def annual_costs(config, capacities):
    return {name: coefficient * capacities[capacity] for name, (capacity, coefficient) in cost_coefficients(config).items()}


def add_battery_block(config: BatteryConfig, count: int, dt: float, *, add_var: Callable,
                      equal: Callable, upper: Callable, track_qualified: bool):
    """Backend-neutral linear rows; bounded binary disjunction equals indicator.

    add_var(name, upper_bound, binary) returns a backend variable or column index.
    equal/upper take a list of (variable, coefficient), rhs and a unique name.
    Extra qualified inventory is accounting outside unchanged physical equations.
    """
    config.validate()
    if count < 1 or dt <= 0 or config.standby_loss_per_hour * dt >= 1:
        raise ValueError('Invalid battery time grid.')
    b = {}
    b['energy_capacity'] = add_var('battery_energy_capacity_mwh', config.max_energy_mwh, False)
    b['power_capacity'] = add_var('battery_power_capacity_mw', config.max_power_mw, False)
    for key, bound, binary in (
        ('charge', config.max_power_mw, False), ('discharge', config.max_power_mw, False),
        ('energy', config.max_energy_mwh, False), ('mode', 1, True),
    ):
        b[key] = [add_var(f'battery_{key}_{t}', bound, binary) for t in range(count)]
    eta_c, eta_d, survival = config.charge_efficiency, config.discharge_efficiency, 1-config.standby_loss_per_hour*dt
    for t in range(count):
        prev = t-1 if t else 0
        equal([(b['energy'][t], 1), (b['energy'][prev], -survival),
               (b['charge'][t], -eta_c*dt), (b['discharge'][t], dt/eta_d)], 0, f'battery_original_balance_{t}')
        upper([(b['charge'][t], 1), (b['mode'][t], -config.max_power_mw)], 0, f'battery_charge_mode_{t}')
        upper([(b['discharge'][t], 1), (b['mode'][t], config.max_power_mw)], config.max_power_mw, f'battery_discharge_mode_{t}')
        for key in ('charge', 'discharge'):
            upper([(b[key][t], 1), (b['power_capacity'], -1)], 0, f'battery_{key}_capacity_{t}')
        upper([(b['energy_capacity'], config.soc_min), (b['energy'][t], -1)], 0, f'battery_soc_min_{t}')
        upper([(b['energy'][t], 1), (b['energy_capacity'], -config.soc_max)], 0, f'battery_soc_max_{t}')
    upper([(b['energy'][0], 1), (b['energy'][-1], -1)], 0, 'battery_original_end_ge_initial')
    if track_qualified:
        for key, bound in (('qualified_charge', config.max_power_mw), ('qualified_discharge', config.max_power_mw), ('qualified_energy', config.max_energy_mwh)):
            b[key] = [add_var(f'battery_{key}_{t}', bound, False) for t in range(count)]
        # No claim about the provenance of the source model's endogenous E_0.
        # Its first-hour charging only replenishes its own standby loss.
        for key in ('qualified_charge', 'qualified_discharge', 'qualified_energy'):
            equal([(b[key][0], 1)], 0, f'battery_no_initial_credit_{key}')
        for t in range(count):
            for key in ('charge', 'discharge', 'energy'):
                upper([(b['qualified_'+key][t], 1), (b[key][t], -1)], 0, f'battery_qualified_within_{key}_{t}')
            if t:
                equal([(b['qualified_energy'][t], 1), (b['qualified_energy'][t-1], -survival),
                       (b['qualified_charge'][t], -eta_c*dt), (b['qualified_discharge'][t], dt/eta_d)], 0, f'battery_qualified_balance_{t}')
    return b


def add_hourly_columns(frame, config, block_values, dt):
    import numpy as np
    result = frame.copy()
    mapping = {'charge': 'battery_charge_mwh', 'discharge': 'battery_discharge_mwh',
               'energy': 'battery_energy_mwh', 'mode': 'battery_charge_mode',
               'qualified_charge': 'battery_qualified_charge_mwh',
               'qualified_discharge': 'battery_qualified_discharge_mwh',
               'qualified_energy': 'battery_qualified_energy_mwh'}
    for key, column in mapping.items():
        factor = dt if 'charge' in key and key != 'mode' else 1
        result[column] = np.asarray(block_values.get(key, np.zeros(len(result))), dtype=float) * factor
    e = result['battery_energy_mwh'].to_numpy()
    prev = np.r_[e[0], e[:-1]]
    result['battery_loss_mwh'] = (config.standby_loss_per_hour*dt*prev
        + (1-config.charge_efficiency)*result['battery_charge_mwh']
        + (1/config.discharge_efficiency-1)*result['battery_discharge_mwh'])
    result['battery_original_balance_residual_mwh'] = (e-prev-result['battery_charge_mwh']
        + result['battery_discharge_mwh']+result['battery_loss_mwh'])
    result['red_required_electricity_mwh'] = result['rf_nbo_electricity_mwh'] + result['battery_qualified_charge_mwh']
    result['red_eligible_electricity_mwh'] = result['eligible_renewable_electricity_mwh'] + result['battery_qualified_discharge_mwh']
    result.attrs['battery'] = config.metadata()
    if 'grid_emission_factor_kg_co2e_per_mwh' in result:
        from h2_battery_carbon import add_carbon_account
        result = add_carbon_account(result, config, dt)
    return result
