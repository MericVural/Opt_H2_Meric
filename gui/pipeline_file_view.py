"""A readable, sequential input → script → output path for one H2 case.

Only saved files and current rendering functions are read. This view does not
start preprocessing, independent validation, jobs or optimization.
"""
from __future__ import annotations

import hashlib
import html
import io
import json
from pathlib import Path
import re

import pandas as pd
import streamlit as st

from gui import pipeline_model as model
from gui.pipeline_file_flow import build_file_flow
from gui.pipeline_execution_flow import build_execution_flow
from gui import pipeline_diagram_flow as diagrams
from gui import pipeline_file_inspector as inspector
from gui.pipeline_display_data import categorize_items
from gui.pipeline_file_inventory import collect_file_inventory, inventory_counts
from gui.pipeline_walkthrough import build_walkthrough
from gui import pipeline_walkthrough_view as walkthrough_view


STATUS = {
    "reused": "Vorhandene Dateien wiederverwendet",
    "configured": "Konfiguriert · keine Ausführung behauptet",
    "configured_not_executed": "Konfiguriert · keine Ausführung behauptet",
    "recorded": "Im gespeicherten Lauf dokumentiert",
    "recorded_input": "An den gespeicherten Input gebunden",
    "historical_unproven": "Historischer Nachweis unvollständig",
    "not_recorded": "Ausführung nicht protokolliert",
    "not_applicable": "Für diesen Pfad nicht anwendbar",
    "current_display_code": "Aktueller lesender Auswertungsschritt",
    "not_computed": "Kein gespeichertes Ergebnis vorhanden",
}


def _name(item):
    value = item.get("path") or item.get("name")
    return Path(str(value)).name if value else "Im Arbeitsspeicher" if item.get("binding") == "in_memory_not_a_file" else "Dateibeleg fehlt"


def _files(items,pipeline,root,key,*,script=False,source_material=False):
    inspector.render_items(items,root,pipeline,key,script=script,source_material=source_material)


def _details(step, pipeline):
    with st.expander("Dateipfade, Berechnung und Nachweise · "+step["title"]):
        technical=list(step.get('evidence',[]))
        for field, label in (("inputs", "Vollständige Eingänge"), ("scripts", "Skript, Funktion und verwendete Version"), ("outputs", "Vollständige Ausgänge"), ("parameter_evidence", "Nachträglicher Parameterbeleg · keine historische Eingabedatei")):
            if step.get(field):
                groups=categorize_items(step[field])
                technical.extend([*groups["evidence"],*groups["unknown"]])
                visible=[*groups["data"],*groups["script"],*groups["parameter"],*groups["memory"]]
                if not visible:continue
                st.markdown("**"+label+"**")
                rows = []
                for item in visible:
                    is_param_json=item.get("kind")=="parameter" and str(item.get("path","")).lower().endswith(".json")
                    if is_param_json:technical.append(item)
                    row={"Datei / Objekt":item.get("human_label") if is_param_json else item.get("path") or item.get("role"),"Bedeutung":item.get("purpose") or item.get("role"),"Funktion":item.get("function"),"Verwendung":item.get("binding"),"Dateistatus":item.get("integrity") or item.get("status")}
                    rows.append(row)
                st.dataframe(pd.DataFrame(rows).astype(str), hide_index=True, width="stretch")
        if step.get("calculations"):
            st.markdown("**So wird gerechnet / übertragen**")
            for calculation in step["calculations"]:
                if isinstance(calculation, dict):
                    st.dataframe(pd.DataFrame([{"Merkmal":k,"Wert":str(v)} for k,v in model.clean(calculation).items()]),hide_index=True,width="stretch")
                else:
                    st.markdown(str(calculation))
        for limit in dict.fromkeys(str(v) for v in step.get("limits", [])):
            st.caption(limit)
        if technical:
            with st.expander("Technische Nachweise und Protokolldateien"):
                st.dataframe(pd.DataFrame([{"Datei":r.get("path"),"Bedeutung":r.get("role"),"Bindung":r.get("binding"),"SHA-256":r.get("sha256"),"Status":r.get("integrity") or r.get("status")} for r in technical]).astype(str),hide_index=True,width="stretch")
        st.caption("Fallbindung: "+pipeline["context_hash"][:16]+" · Integritätsstatus, Ausführung und wissenschaftliche Quellenprüfung sind getrennte Nachweise.")


def _preparation_steps(source_flow):
    """Expose actual file-writing preparation stages; helpers stay with caller.

    The selected contract provides each script's real inputs/outputs. The known
    helper relationships below are call relationships in existing preparation
    modules, not additional executions or independent file-writing operations.
    """
    steps=[]
    callers={"prepare_eu_historical_data.py":{"calculate_renewable_yield.py"},
             "prepare_single_site_h2_input.py":{"calculate_renewable_yield.py"},
             "prepare_eu_static_inputs.py":{"eu_demand_profiles.py"}}
    for step in source_flow["steps"]:
        scripts=step.get("scripts",[])
        if step["id"]!="preparation" or not scripts:
            steps.append(step)
            continue
        helpers=[s for s in scripts if s.get("file_effect")]
        writers=[s for s in scripts if not s.get("file_effect")]
        if not writers:
            steps.append(step)
            continue
        for writer in writers:
            name=Path(writer["path"]).name
            attached=[s for s in helpers if Path(s["path"]).name in callers.get(name,set())]
            steps.append({**step,"id":"prepare:"+name,"title":"Aufbereitung · "+name,
                "why":writer.get("purpose",step["why"]),"scripts":[writer,*attached],
                "inputs":writer.get("inputs",[]),"outputs":writer.get("outputs",[]),
                "calculations":[writer.get("purpose","")]+[s["file_effect"] for s in attached],
                "preparation_contract_id":step["id"]})
    return steps


def render(pipeline, root, key):
    """Render the full concrete chain; return it for the same-context exports."""
    options = diagrams.diagram_options(pipeline)
    chart_id = None
    start, hours, timezone = 0, 48, "UTC"
    selected_chapter = walkthrough_view.select_chapter(pipeline, key)
    st.caption("Die Dateien gehören zum gewählten Fall. Originale Anbieterformate bleiben erhalten; für das Lesen und Schreiben stehen Tabellen und CSV-Ansichten bereit. Technische Protokolle sind Nachweise im Hintergrund.")
    with st.expander("Farblegende · Herkunft aus Ammoniakmodell, H₂-Projekt oder externen Quellen"):
        inspector.render_legend()
    if options and selected_chapter == "diagrams":
        chart_id = st.selectbox("Bis zu welcher Grafik den Rechenweg verfolgen?", list(options), format_func=options.get, key=key+":flow_chart")
        if chart_id in {"hourly", "battery_carbon"}:
            total = int(pipeline.get("summary", {}).get("number_of_hours") or pipeline.get("metadata", {}).get("input", {}).get("number_of_hours") or len(pd.read_csv(pipeline["input_path"], usecols=[0])))
            a,b,c = st.columns(3)
            with a:
                start = st.number_input("Erste Stunde des Diagramms (ab 0)", min_value=0, max_value=max(0,total-1), value=0, step=1, key=key+":flow_start:"+pipeline["context_hash"])
            with b:
                hours = st.selectbox("Diagrammzeitraum [h]", sorted(set([min(24,total), min(48,total),min(168,total),total])), index=min(1,len(set([min(24,total),min(48,total),min(168,total),total]))-1), key=key+":flow_hours:"+pipeline["context_hash"])
            with c:
                timezone = st.selectbox("Zeitachse der Grafik", ["UTC"], key=key+":flow_timezone")
            st.caption("Die gespeicherte Gesamtzeitreihe bleibt unverändert. Ein Ausschnitt begrenzt nur das Diagramm; Speicher- und CO₂-Bestände werden zuvor über die gesamte Reihe geführt.")
    elif options:
        chart_id = next(iter(options))
    else:
        st.info("Dieser konfigurierte Weg endet bei den vorgesehenen Ausgaben. Eine Ergebnisgrafik entsteht erst aus einem tatsächlich gespeicherten Lauf.")
    source_flow = build_file_flow(pipeline, root)
    steps = [*_preparation_steps(source_flow), *build_execution_flow(pipeline,root)]
    steps = inspector.attach_explanation_material(steps,pipeline,root)
    diagram_flow = diagrams.build_diagram_flow(pipeline,root,chart_id,start=int(start),hours=int(hours),timezone=timezone) if chart_id else {}
    steps.extend(s for s in diagram_flow.get("steps", []) if s["id"] in {"graphic_data", "plot", "display_export"})
    file_inventory=collect_file_inventory(steps,root)
    counts=inventory_counts(file_inventory)
    with st.expander('Dateibestand und offene Herkunftsbelege für diesen Rechenweg'):
        st.write(str(counts['present'])+' Dateien vorhanden · '+str(counts['missing'])+' Dateien am gespeicherten Pfad nicht vorhanden · '+str(counts['unrecorded'])+' Übergänge ohne gespeicherten Originalpfad / historische Codefassung.')
        st.caption(str(counts['origin_open_present'])+' vorhandene Dateien haben noch keine ausreichende Herkunftszuordnung. Das bezeichnet einen offenen Herkunftsbeleg, keine fehlende Datei. Mehrfach verwendete Dateien zählen einmal; Arbeitsspeicherobjekte zählen nicht als fehlend.')
        table=pd.DataFrame(file_inventory)
        if not table.empty:st.dataframe(table,hide_index=True,width='stretch')
        st.download_button('Dateiliste mit Pfaden und offenen Belegen (CSV)',table.to_csv(index=False).encode('utf-8-sig'),'h2_dateien_'+pipeline['context_hash'][:12]+'.csv','text/csv',key=key+':file_inventory')
    for number, step in enumerate(steps, 1):
        step["title"] = re.sub(r"^\d+\s*·\s*", "", step["title"])
        step["number"] = number
        step["next_step"] = steps[number]["id"] if number < len(steps) else None
    walkthrough = build_walkthrough(pipeline, steps)
    walkthrough_view.render_chapter(walkthrough, pipeline, root, key, selected_chapter, _details)
    flow = {"schema_version":"h2-readable-file-path-1","context_hash":pipeline["context_hash"],"context":pipeline["context"],"mode":pipeline["mode"],"steps":steps,"walkthrough":walkthrough,"file_inventory":file_inventory,"file_inventory_counts":counts,"source_preparation_contract":source_flow,"diagram":diagram_flow,"step_link_meaning":"Lesereihenfolge; konkrete Datenabhängigkeiten ergeben sich aus den Eingangs-/Ausgangspfaden jeder Zeile, einschließlich parallel vorbereiteter Wetter-, Preis- und Faktordateien.","read_only":True,"solver_calls":0,"csv_context_columns":["__pipeline_context_hash","__pipeline_view_hash","__pipeline_chart_id"]}
    flow["view_hash"] = hashlib.sha256(model.json_bytes(flow)).hexdigest()
    with st.expander("Vollständiger technischer Dateiweg hinter den acht Schritten"):
        st.download_button("Detaillierter Dateiweg (HTML)", inspector.readable_document(flow,root),
                           "h2_rechenweg_"+flow["view_hash"][:12]+".html", "text/html", key=key+":flow_readable")
    if chart_id and selected_chapter == "diagrams":
        st.markdown("### Das daraus erzeugte Diagramm")
        if pipeline.get("display_assessment"):
            st.info("Diese Grafik verwendet die nativen gespeicherten Laufwerte. Eine zusätzlich gewählte aktuelle GUI-Neubewertung wird weiterhin getrennt in den wissenschaftlichen Nachweisen erklärt.")
        figure, data = diagrams.render_diagram(pipeline,root,chart_id,start=int(start),hours=int(hours),timezone=timezone)
        try:
            context = pipeline["context"]
            label = " · ".join(str(context[k]) for k in ("site_id","profile","scenario","execution_id") if context.get(k))
            figure.text(.01,-.02,"Fall: "+label+"\nKontext: "+pipeline["context_hash"][:16]+" · Ansicht: "+flow["view_hash"][:12],fontsize=8,ha="left",va="top")
            data = data.copy(deep=True)
            data["__pipeline_context_hash"] = pipeline["context_hash"]
            data["__pipeline_view_hash"] = flow["view_hash"]
            data["__pipeline_chart_id"] = chart_id
            st.pyplot(figure, width="stretch")
            st.caption("Aus vorhandenen Ergebnissen mit dem aktuellen GUI-Diagrammcode erzeugt · "+str(options[chart_id])+" · Fall-ID "+pipeline["context_hash"][:16]+" · Ansichts-ID "+flow["view_hash"][:12])
            with st.expander("Exakte Daten und Downloads dieser Grafik"):
                st.dataframe(data, hide_index=True, width="stretch")
                png, svg = io.BytesIO(), io.BytesIO()
                figure.savefig(png,format="png",dpi=160,bbox_inches="tight")
                figure.savefig(svg,format="svg",bbox_inches="tight")
                filename="h2_rechenweg_"+flow["view_hash"][:12]
                a,b,c,d=st.columns(4)
                with a: st.download_button("Grafik (PNG)",png.getvalue(),filename+".png","image/png",key=key+":flow_png")
                with b: st.download_button("Grafik (SVG)",svg.getvalue(),filename+".svg","image/svg+xml",key=key+":flow_svg")
                with c: st.download_button("Grafikdaten (CSV)",data.to_csv(index=False).encode("utf-8-sig"),filename+".csv","text/csv",key=key+":flow_csv")
                with d: st.download_button("Rechenweg (JSON)",model.json_bytes(flow),filename+".json","application/json",key=key+":flow_json")
        finally:
            import matplotlib.pyplot as plt
            plt.close(figure)
    return flow
