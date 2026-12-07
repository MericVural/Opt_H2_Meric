"""Saved battery exports: bus flows and separate end-of-interval stocks."""
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


def battery_operation_figure(data, *, timezone="UTC", title="Betrieb mit Batterie",
                             cumulative=False, generation=False, daily=False):
    groups=list(data.groupby("selection_scenario_id",sort=False))
    if daily:
        fig, axes = plt.subplots(3 * len(groups), figsize=(9.5, 9.5 * len(groups)))
        axes = axes.reshape(len(groups), 3)
    else:
        fig, axes = plt.subplots(len(groups), 4, figsize=(19, 3.6 * len(groups) + 2.1), squeeze=False)
    for row,(sid,h) in zip(axes,groups,strict=True):
        times=pd.DatetimeIndex(pd.to_datetime(h.timestamp,utc=True)).tz_convert(timezone)
        ends=times+pd.Timedelta(hours=1)
        points=pd.DatetimeIndex([*times,ends[-1]])
        supply=(("pv_generation_mwh" if generation else "pv_self_consumption_mwh",
                 "PV erzeugt" if generation else "PV am Strombus","#b58b00"),
                ("wind_generation_mwh" if generation else "wind_self_consumption_mwh",
                 "Wind erzeugt" if generation else "Wind am Strombus","#0891b2"),
                ("grid_import_mwh","Netzimport","#ef4444"),
                ("battery_discharge_mwh","Batterieentladung","#15803d"),
                ("battery_charge_mwh","Batterieladung (Abfluss)","#7e22ce"),
                ("rf_nbo_electricity_mwh","Elektrolyse + Verdichtung","#111827"))
        ax=row[0]
        flows={}
        for col,label,color in supply:
            flow=h[col].to_numpy(dtype=float)
            if not np.isfinite(flow).all():
                raise ValueError("Unvollständiger Batteriestundenexport: "+col)
            if col=="battery_charge_mwh":
                flow=-flow
            flows[col]=flow
            if cumulative:
                ax.plot(pd.DatetimeIndex([times[0],*ends]),np.r_[0,flow.cumsum()],label=label,color=color)
            elif generation:
                ax.step(points,np.r_[flow,flow[-1]],where="post",label=label,color=color,
                        linestyle="--" if col=="rf_nbo_electricity_mwh" else "-")
        if not cumulative and not generation:
            # Native hourly bus inputs stack above zero; charging stays a separate outflow.
            ax.stackplot(points,*[np.r_[flows[col],flows[col][-1]] for col,_,_ in supply[:4]],
                         step="post",labels=[label for _,label,_ in supply[:4]],
                         colors=["#eab308","#0891b2","#f87171","#15803d"],alpha=.83)
            charge=flows["battery_charge_mwh"]
            ax.fill_between(points,0,np.r_[charge,charge[-1]],step="post",
                            color="#7e22ce",alpha=.65,label="Batterieladung (Abfluss)")
            demand=flows["rf_nbo_electricity_mwh"]
            ax.step(points,np.r_[demand,demand[-1]],where="post",color="#111827",
                    linestyle="--",linewidth=1.1,label="Elektrolyse + Verdichtung")
            ax.set_ylim(bottom=min(0,float(charge.min())*1.05))
        ax.axhline(0,color="#64748b",linewidth=.6)
        ax.set_ylabel("Kumulierte Tagesenergie [MWh]" if cumulative else "Strom je Stunde [MWh]")
        ax.set_title(sid+" · "+("Erzeugung und Flüsse" if generation else "Strombus und Prozessbedarf"))
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.31),ncols=2,fontsize=8,frameon=False)
        if daily:
            battery_flows = row[1]
            for column, label, color in supply[3:5]:
                flow = flows[column]
                if cumulative:
                    battery_flows.plot(pd.DatetimeIndex([times[0], *ends]),
                        np.r_[0, flow.cumsum()], label=label, color=color)
                else:
                    battery_flows.step(points, np.r_[flow, flow[-1]], where="post",
                        label=label, color=color)
            battery_flows.axhline(0, color="#64748b", linewidth=.6)
            battery_flows.set_ylabel("Kumulierte Tagesenergie [MWh]" if cumulative else "Energie je Stunde [MWh]")
            battery_flows.set_title("Batterie laden und entladen")
            battery_flows.legend(loc="upper center", bbox_to_anchor=(.5, -.31),
                fontsize=8, frameon=False)
        bat=row[-1]
        bat.plot(ends,h.battery_energy_mwh,color="#7e22ce",label="Gesamter Batterieinhalt")
        bat.plot(ends,h.battery_qualified_energy_mwh,color="#15803d",linestyle="--",label="Davon zeitlich zugeordnet")
        bat.set_ylabel("Batterieinhalt am Stundenende [MWh]")
        bat.set_title("Batteriebestand")
        bat.set_ylim(bottom=0)
        bat.legend(loc="upper center",bbox_to_anchor=(.5,-.31),fontsize=8,frameon=False)
        if not daily:
            hax,tank=row[1:3]
            for col,label,color in (("h2_production_kg","H₂ vor Verlust","#2563eb"),
                                    ("h2_demand_kg","Lieferung","#111827")):
                flow=h[col].to_numpy()/1000
                hax.step(points,np.r_[flow,flow[-1]],where="post",label=label,color=color)
            hax.set_ylabel("H₂ je Stunde [t]")
            hax.set_title("Produktion und Lieferung")
            hax.legend(loc="upper center",bbox_to_anchor=(.5,-.31),fontsize=8,frameon=False)
            tank.plot(ends,h.h2_storage_level_kg/1000,color="#2563eb")
            tank.set_ylabel("H₂-Bestand am Stundenende [t]")
            tank.set_title("Druckspeicher")
        for axis in row:
            axis.set_xlim(times[0],ends[-1])
            axis.xaxis.set_major_locator(mdates.AutoDateLocator(tz=ZoneInfo("UTC"),minticks=3,maxticks=5))
            axis.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m.\n%H:%M %Z",tz=ZoneInfo(timezone)))
            axis.tick_params(axis="x",labelsize=8)
    fig.suptitle(title,fontsize=14)
    fig.text(.025,.025,
        "Ladung ist ein Stromabfluss; Entladung eine Stromzufuhr. Batterie- und H₂-Bestände sind getrennte Größen.\n"
        "Der zugeordnete Bestand ist ein RED-Zeitkorrelationskonto mit Verlusten, kein Nachweis vollständiger RFNBO-Konformität.\n"
        "Gespeicherter Ausschnitt; keine Jahreshochrechnung. Bestände bleiben auch bei kumulierter Tagesenergie Stundenendwerte.",
        fontsize=9,va="bottom")
    fig.tight_layout(rect=(0,.11 if daily else .16,1,.95), h_pad=3 if daily else 6)
    return fig


def battery_carbon_figure(data, *, timezone='UTC', title='Batterie und stündliches CO₂-Konto'):
    """Display saved full-history accounting; never restart stock at view start."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), squeeze=False)
    times = pd.DatetimeIndex(pd.to_datetime(data.timestamp, utc=True)).tz_convert(timezone)
    ends = times+pd.Timedelta(hours=1)
    points = pd.DatetimeIndex([*times, ends[-1]])
    for column, label, color in (
        ('battery_charge_mwh', 'Ladung gesamt', '#7e22ce'),
        ('battery_grid_charge_mwh', 'Davon Netzstrom', '#dc2626'),
        ('battery_discharge_mwh', 'Entladung', '#15803d')):
        values = data[column].to_numpy(float)
        axes[0, 0].step(points, np.r_[values, values[-1]], where='post', label=label, color=color)
    axes[0, 0].set(ylabel='Energie je Stunde [MWh]', title='Batterieflüsse am Strombus')
    for column, label, color in (
        ('battery_co2_charge_kg_co2e', 'Zugang aus Netzladung', '#dc2626'),
        ('battery_co2_discharge_known_kg_co2e', 'Abgang mit Entladung · bekannter Anteil', '#15803d'),
        ('battery_co2_loss_known_kg_co2e', 'Verlustzuordnung · bekannter Anteil', '#b45309')):
        values = data[column].to_numpy(float)
        axes[0, 1].step(points, np.r_[values, values[-1]], where='post', label=label, color=color)
    axes[0, 1].set(ylabel='Netzstrombeitrag je Stunde [kg CO₂e]', title='Zugänge und Abgänge des Kontos')
    axes[1, 0].plot(ends, data.battery_co2_known_stock_kg_co2e, color='#7e22ce',
                    label='Nachgewiesener Netzstrombeitrag im Bestand')
    axes[1, 0].set(ylabel='Bestand am Stundenende [kg CO₂e]', title='Gespeicherte Emissionszuordnung')
    for column, label, color in (
        ('battery_energy_mwh', 'Gesamter Energieinhalt', '#7e22ce'),
        ('battery_grid_origin_energy_mwh', 'Davon belegter Netzstrom', '#dc2626'),
        ('battery_unknown_origin_energy_mwh', 'Davon unbekannter Anfangsbestand', '#64748b'),
        ('battery_qualified_energy_mwh', 'Separates EE-Zeitkorrelationskonto', '#15803d')):
        axes[1, 1].plot(ends, data[column], label=label, color=color,
                        linestyle='--' if 'qualified' in column else '-')
    axes[1, 1].set(ylabel='Bestand am Stundenende [MWh]', title='Energieherkunft und separate RED-Zuordnung')
    for ax in axes.flat:
        ax.set_xlim(times[0], ends[-1])
        ax.set_ylim(bottom=0)
        ax.xaxis.set_major_locator(mdates.AutoDateLocator(tz=ZoneInfo('UTC'), minticks=3, maxticks=5))
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d.%m.\n%H:%M %Z', tz=ZoneInfo(timezone)))
        ax.legend(loc='upper left', fontsize=8, frameon=False)
        ax.tick_params(axis='x', labelsize=8)
    fig.suptitle(title, fontsize=14)
    fig.text(.04, .025, 'Zuordnung nach Netzfaktor der Ladestunde; proportionale Mischung. Verluste werden separat ausgebucht.\n'
             'Unbekannter Anfangsbestand erhält keinen Emissionswert von null. Angezeigt wird der nachgewiesene Anteil.\n'
             'Betrieblicher Netzstrombeitrag, keine vollständige LCA. Keine Addition dieser Zuordnung zu den Anlagenemissionen.',
             fontsize=9, va='bottom')
    fig.tight_layout(rect=(0, .12, 1, .95))
    return fig
