"""Shared Phase-A inputs; no numerical presets and no optimization calls."""
import pandas as pd
import streamlit as st

from h2_land_use import validate_manual_limits
from .gui_utils import numeric_value


def controls():
    """One session-wide contract for both EU sites and all demand levels."""
    st.subheader('Anlagen- und Flächenbegrenzungen')
    mode = st.radio('Auslegungsmodus', ['Bisherige kostenoptimale Auslegung',
        'Gemeinsame Grenzen mit fester PEM-Leistung'], key='phase_a:mode')
    if mode == 'Bisherige kostenoptimale Auslegung':
        st.caption('Die vorhandenen Standort- und Phase-A-Konfigurationen gelten unverändert.')
        return None, True, False
    st.caption('Gemeinsame Szenarioannahmen für Hamburg und Huelva. Kein Nachweis örtlich verfügbarer Flächen. '
               'PV: gesamte Anlagenfläche; Wind: gesamte Windparkfläche einschließlich Abständen, keine Fundamentfläche.')
    spec = {'schema_version':'manual-plant-limits-1', 'comparison_kind':'standardized_scenario',
            'geographic_scope':'industrial_sites_only', 'overlap_policy':'unresolved', 'overlap_evidence':None}
    valid = True
    rows = []
    for tech, label, unit in (('pv','PV','MWp DC'), ('wind','Wind','MW')):
        with st.container(border=True):
            st.markdown(f'**{label}**')
            area_on = st.checkbox(f'{label}-Flächenbegrenzung aktivieren', key=f'phase_a:{tech}:area_on')
            capacity_on = st.checkbox(f'{label}-Leistungsbegrenzung aktivieren', key=f'phase_a:{tech}:capacity_on')
            fields = [(f'max_{tech}_area_ha', f'Maximale {label}-Fläche [ha]', area_on),
                      (f'{tech}_specific_area_ha_per_mw', f'Spezifischer {label}-Flächenbedarf [ha/{unit}]', area_on),
                      (f'max_{tech}_capacity_mw', f'Maximale {label}-Leistung [{unit}]', capacity_on)]
            for name, title, enabled in fields:
                entered = st.text_input(title, key='phase_a:'+name, disabled=not enabled,
                    help=name+' · Keine Tausendertrennzeichen. Null ist eine echte Grenze; Flächenbedarf muss positiv sein.')
                spec[name] = None
                if enabled:
                    try:
                        spec[name] = numeric_value(entered)
                    except ValueError:
                        st.error(f'{title}: eine endliche Zahl eingeben.'); valid = False
            area, factor, maximum = (spec[fields[i][0]] for i in (0,1,2))
            limits = [maximum] if maximum is not None else []
            if area is not None and factor is not None and factor > 0:
                limits.append(area/factor)
            rows.append({'Komponente':label, 'Maximale Fläche [ha]':area,
                'Spezifische Fläche [ha/MW]':factor, 'Maximale Leistung [MW]':maximum,
                'Effektive Leistungsobergrenze [MW]':min(limits) if limits else None,
                'Leistungsbasis':unit})
    with st.container(border=True):
        st.markdown('**PEM-Elektrolyseur**')
        entered = st.text_input('Fest installierte PEM-Leistung [MW]', key='phase_a:fixed_pem_capacity_mw',
            help='fixed_pem_capacity_mw · Exakte installierte Leistung in jeder Nachfragestufe. Null ist zulässig und kann Unlösbarkeit verursachen.')
        spec['fixed_pem_capacity_mw'] = None
        try:
            spec['fixed_pem_capacity_mw'] = numeric_value(entered)
        except ValueError:
            st.error('Die feste PEM-Leistung muss ausdrücklich als endliche Zahl eingegeben werden.'); valid = False
        st.caption('Die gesamte installierte Leistung trägt jährliche CAPEX-Annuität und fixe OPEX. '
                   'Die stündliche Elektrolyseleistung bleibt variabel.')
    if spec['max_pv_area_ha'] is not None and spec['max_wind_area_ha'] is not None:
        overlap = st.selectbox('Annahme zu PV-/Windflächen', ['Bitte ausdrücklich wählen',
            'Getrennte, nicht überlappende Flächen', 'Ausdrücklich angenommene gemeinsame Nutzung'], key='phase_a:overlap')
        spec['overlap_policy'] = {'Bitte ausdrücklich wählen':'unresolved',
            'Getrennte, nicht überlappende Flächen':'separate_areas',
            'Ausdrücklich angenommene gemeinsame Nutzung':'approved_co_use'}[overlap]
        spec['overlap_evidence'] = st.text_input('Abgrenzung oder Begründung der Flächenannahme', key='phase_a:overlap_evidence')
    spec['assumption_reference'] = st.text_input('Bezeichnung und Begründung des Vergleichsszenarios',
        key='phase_a:assumption_reference', help='Eigene Szenarioannahme; bei Literaturbezug Quelle und Fundstelle ergänzen. Keine Behauptung lokaler Verfügbarkeit.')
    try:
        validate_manual_limits(spec)
    except ValueError as exc:
        st.error(str(exc)); valid = False
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')
    st.write('Fest installierte PEM-Leistung [MW]:', spec['fixed_pem_capacity_mw'])
    st.caption('Diese Budgets bilden keine vollständige Standortflächenbilanz für PEM, Kompressor, H₂-Speicher und Batterie. '
               'Der Netzbezug besitzt in S0–S2 weiterhin keine eigene Anschlussleistungsgrenze; S1/S2 behalten ihre Mengenkorrelation, S3 sperrt Netzimport.')
    return spec, valid, True


def result_table(frame):
    fields = ['site_label','scenario_id','annual_h2_requested_kg','land_use_status','pem_capacity_mode',
        'fixed_pem_capacity_mw','electrolyzer_capacity_mw','electrolyzer_full_load_hours',
        'electrolyzer_utilization_percent','compressor_capacity_mw','h2_storage_capacity_kg',
        'annual_h2_delivered_kg','annual_grid_import_mwh',
        'electrolyzer_annualized_capex_eur_per_year','electrolyzer_fixed_opex_eur_per_year',
        'objective_eur_per_year','lcoh_eur_per_kg_h2','solver_status']
    for tech in ('pv','wind'):
        fields.extend([f'max_{tech}_area_ha',f'{tech}_specific_area_ha_per_mw',f'max_{tech}_capacity_mw',
            f'{tech}_effective_capacity_limit_mw',f'{tech}_capacity_mw',f'{tech}_used_area_ha',
            f'{tech}_area_utilization_percent',f'{tech}_capacity_limit_utilization_percent',
            f'{tech}_effective_limit_utilization_percent'])
    return frame[[f for f in fields if f in frame]].copy()
