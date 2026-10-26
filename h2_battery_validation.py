"""Independent checks of exported battery arrays; no optimizer imports."""
import numpy as np


BATTERY_COST_COLUMNS = tuple(f'battery_{part}_{kind}_eur_per_year'
    for part in ('energy','power') for kind in ('capital','replacement','fixed_opex'))


def check_battery_export(hourly, summary, metadata, *, tolerance=1e-6):
    checks=[]
    def check(name, residual, limit=tolerance):
        a=np.asarray(residual,dtype=float)
        value=float(np.max(np.abs(a))) if a.size else 0.0
        checks.append((name,value,limit,bool(np.isfinite(a).all() and value<=limit)))
    def upper(name, residual):
        a=np.asarray(residual,dtype=float)
        check(name,np.maximum(a,0))
    b=metadata.get('battery')
    columns=[c for c in hourly.columns if c.startswith('battery_')]
    if b is None:
        check('battery_absent_without_contract',float(bool(columns)),0)
        return checks
    try:
        dt=float(metadata['calendar_scope']['annualization']['time_step_hours'])
        e=hourly.battery_energy_mwh.to_numpy(float)
        ch=hourly.battery_charge_mwh.to_numpy(float)
        dis=hourly.battery_discharge_mwh.to_numpy(float)
        mode=hourly.battery_charge_mode.to_numpy(float)
        ce=float(summary['battery_energy_capacity_mwh'])
        cp=float(summary['battery_power_capacity_mw'])
        eta_c,eta_d=float(b['charge_efficiency']),float(b['discharge_efficiency'])
        sigma=float(b['standby_loss_per_hour'])
        prev=np.r_[e[0],e[:-1]]
        check('battery_original_state_balance',e-(1-sigma*dt)*prev-eta_c*ch+dis/eta_d)
        upper('battery_original_end_condition',e[0]-e[-1])
        upper('battery_nonnegative',-np.r_[e,ch,dis,ce,cp])
        upper('battery_capacity_upper_bounds',[ce-b['max_energy_mwh'],cp-b['max_power_mw']])
        upper('battery_charge_power_bound',ch-cp*dt)
        upper('battery_discharge_power_bound',dis-cp*dt)
        upper('battery_soc_bounds',np.r_[b['soc_min']*ce-e,e-b['soc_max']*ce])
        check('battery_binary_modes',np.minimum(abs(mode),abs(mode-1)))
        upper('battery_charge_mode',ch-b['max_power_mw']*dt*mode)
        upper('battery_discharge_mode',dis-b['max_power_mw']*dt*(1-mode))
        check('battery_no_simultaneous_flows',np.minimum(ch,dis))
        losses=sigma*dt*prev+(1-eta_c)*ch+(1/eta_d-1)*dis
        check('battery_loss_export',hourly.battery_loss_mwh.to_numpy()-losses)
        check('battery_residual_export',hourly.battery_original_balance_residual_mwh.to_numpy()-(e-prev-ch+dis+losses))
        q=hourly.battery_qualified_energy_mwh.to_numpy(float)
        qc=hourly.battery_qualified_charge_mwh.to_numpy(float)
        qd=hourly.battery_qualified_discharge_mwh.to_numpy(float)
        check('battery_no_initial_renewable_credit',[q[0],qc[0],qd[0]])
        upper('battery_qualified_nonnegative',-np.r_[q,qc,qd])
        upper('battery_qualified_within_physical',np.r_[q-e,qc-ch,qd-dis])
        if str(metadata.get('scenario')) in ('red_monthly','red_hourly'):
            check('battery_qualified_state_balance',q[1:]-(1-sigma*dt)*q[:-1]-eta_c*qc[1:]+qd[1:]/eta_d)
        else:
            check('battery_no_claim_outside_matching',np.r_[q,qc,qd])
        process=hourly.electrolyzer_electricity_mwh+hourly.compressor_electricity_mwh
        check('battery_process_demand_unchanged',hourly.rf_nbo_electricity_mwh-process)
        check('battery_matching_requirement',hourly.red_required_electricity_mwh-process-qc)
        check('battery_matching_available',hourly.red_eligible_electricity_mwh-hourly.pv_generation_mwh-hourly.wind_generation_mwh-qd)
        rate=float(b['real_wacc_fraction']); project=float(b['project_lifetime_years'])
        crf=rate/(1-(1+rate)**(-project))
        for part,capacity in (('energy',ce),('power',cp)):
            cost=float(b[f'{part}_capex_eur_per_'+('mwh' if part=='energy' else 'mw')])
            lifetime=float(b[f'{part}_lifetime_years'])
            replacement_pv=0.0
            if lifetime<project:
                replacement_pv=sum(.75*cost/(1+rate)**(k*lifetime) for k in range(1,int(project/lifetime)+1))
                replacement_pv-=.75*cost*(1-(project/lifetime)%1)/(1+rate)**project
            elif lifetime>project:
                replacement_pv=-.75*cost*(1-project/lifetime)/(1+rate)**project
            amounts={'capital':capacity*cost*crf,'replacement':capacity*replacement_pv*crf,
                     'fixed_opex':capacity*cost*b[f'{part}_opex_fraction']}
            for kind,expected in amounts.items():
                check(f'battery_{part}_{kind}_cost',float(summary[f'battery_{part}_{kind}_eur_per_year'])-expected,max(.05,abs(expected)*1e-8))
        check('battery_contract_version',float(b.get('schema_version')!='ammonia-battery-h2-1'),0)
    except (KeyError,TypeError,ValueError,AttributeError,ZeroDivisionError,IndexError):
        checks.append(('battery_export_complete',float('inf'),0,False))
    if metadata.get('battery_carbon_account'):
        checks.extend(check_battery_carbon_export(hourly, metadata, tolerance=tolerance))
    return checks


def check_battery_carbon_export(h, metadata, *, tolerance=1e-6):
    """Independent vector balance checks, without calling the account builder."""
    checks = []
    def check(name, residual):
        values = np.asarray(residual, dtype=float)
        maximum = float(np.max(np.abs(values))) if values.size else 0.
        checks.append((name, maximum, tolerance, bool(np.isfinite(values).all() and maximum <= tolerance)))
    try:
        spec = metadata['battery']
        dt = metadata['calendar_scope']['annualization']['time_step_hours']
        c, d, e = [h['battery_'+key+'_mwh'].to_numpy(float) for key in ('charge', 'discharge', 'energy')]
        grid = h.grid_import_mwh.to_numpy(float)
        supply = grid+h.pv_self_consumption_mwh.to_numpy(float)+h.wind_self_consumption_mwh.to_numpy(float)
        expected_grid_charge = np.divide(c*grid, supply, out=np.zeros(len(e)), where=supply > 0)
        factor = h.grid_emission_factor_kg_co2e_per_mwh.to_numpy(float)
        incoming = h.battery_co2_charge_kg_co2e.to_numpy(float)
        stock = h.battery_co2_known_stock_kg_co2e.to_numpy(float)
        previous = np.r_[0., stock[:-1]]
        previous_energy = np.r_[e[0], e[:-1]]
        intensity = np.divide(previous, previous_energy, out=np.zeros(len(e)), where=previous_energy > 1e-12)
        eta_c, eta_d = spec['charge_efficiency'], spec['discharge_efficiency']
        s = spec['standby_loss_per_hour']*dt
        outgoing = h.battery_co2_discharge_known_kg_co2e.to_numpy(float)
        loss = h.battery_co2_loss_known_kg_co2e.to_numpy(float)
        check('battery_carbon_grid_charge', h.battery_grid_charge_mwh-expected_grid_charge)
        check('battery_carbon_charge_hour_factor', incoming-expected_grid_charge*factor)
        check('battery_carbon_discharge_carried_factor', outgoing-d*intensity)
        check('battery_carbon_charge_losses', h.battery_co2_charge_loss_kg_co2e-(1-eta_c)*incoming)
        check('battery_carbon_standby_losses', h.battery_co2_standby_loss_known_kg_co2e-s*previous)
        check('battery_carbon_discharge_losses', h.battery_co2_discharge_loss_known_kg_co2e-(1/eta_d-1)*outgoing)
        check('battery_carbon_loss_sum', loss-(1-eta_c)*incoming-s*previous-(1/eta_d-1)*outgoing)
        check('battery_carbon_stock_balance', stock-previous-incoming+outgoing+loss)
        check('battery_carbon_cumulative_charge', h.battery_co2_cumulative_charge_kg_co2e-np.cumsum(incoming))
        unknown = h.battery_unknown_origin_energy_mwh.to_numpy(float)
        u_prev = np.r_[e[0], unknown[:-1]]
        withdraw = np.divide(d/eta_d, previous_energy, out=np.zeros(len(e)), where=previous_energy > 1e-12)
        check('battery_unknown_opening_stock', unknown-(1-s-withdraw)*u_prev)
        check('battery_unknown_discharge', h.battery_unknown_origin_discharge_mwh-u_prev*withdraw*eta_d)
        grid_stock = h.battery_grid_origin_energy_mwh.to_numpy(float)
        check('battery_grid_origin_stock', grid_stock-(1-s-withdraw)*np.r_[0., grid_stock[:-1]]-eta_c*expected_grid_charge)
        check('battery_carbon_nonnegative', np.minimum(np.r_[incoming, stock, outgoing, loss, unknown, grid_stock], 0))
        check('battery_carbon_origins_within_energy', np.maximum(unknown+grid_stock-e, 0))
        complete = unknown <= 1e-9
        actual_complete = h.battery_co2_stock_complete.astype(str).str.lower().eq('true').to_numpy()
        check('battery_carbon_unknown_not_zero', actual_complete.astype(int)-complete.astype(int))
        total = h.battery_co2_stock_kg_co2e.to_numpy(float)
        check('battery_carbon_total_available_only_when_complete', (~np.isnan(total)).astype(int)-complete.astype(int))
        check('battery_carbon_complete_stock', total[complete]-stock[complete])
        total_intensity = h.battery_co2_intensity_kg_co2e_per_mwh.to_numpy(float)
        defined = complete & (e > 1e-9)
        check('battery_carbon_intensity_availability', (~np.isnan(total_intensity)).astype(int)-defined.astype(int))
        check('battery_carbon_complete_intensity', total_intensity[defined]-stock[defined]/e[defined])
        check('battery_carbon_method', float(metadata['battery_carbon_account']['method'] != 'hourly_grid_contribution_proportional_bus_and_stock_v1'))
        check('battery_carbon_hourly_method', (~h.battery_co2_account_method.eq(metadata['battery_carbon_account']['method'])).astype(int))
    except (KeyError, TypeError, ValueError, AttributeError, ZeroDivisionError, IndexError):
        checks.append(('battery_carbon_export_complete', float('inf'), 0, False))
    return checks
