"""Interactive, exact-case pipeline within the existing Streamlit workspace."""
from __future__ import annotations

import io
import json
from pathlib import Path
import textwrap
import zipfile

import altair as alt
import pandas as pd
import streamlit as st

from gui import pipeline_model as model
from gui.pipeline_inventory import discover_inventory


@st.cache_data(show_spinner=False, max_entries=4)
def inventory(root, stamp):
    return discover_inventory(Path(root))


@st.cache_data(show_spinner=False, max_entries=12)
def result_pipeline(root, directory, stamp, identity):
    return model.build_result_pipeline(root, directory, identity=identity)


def _select(label, values, key, labels=None):
    values = list(values)
    if not values:
        return None
    if st.session_state.get(key) not in values:
        st.session_state.pop(key, None)
    return st.selectbox(label, values, key=key,
                        format_func=(lambda v: labels.get(v, str(v))) if labels else str)


def _table(rows):
    if rows:
        frame = pd.DataFrame(model.clean(rows))
        # Nested source/metadata values remain complete in JSON exports.
        for col in frame:
            if any(isinstance(v, (dict,list)) for v in frame[col]):
                frame[col] = frame[col].map(lambda v: json.dumps(v, ensure_ascii=False) if isinstance(v,(dict,list)) else v)
            kinds = {type(v) for v in frame[col] if v is not None and not (isinstance(v,float) and pd.isna(v))}
            if str in kinds and len(kinds)>1:
                frame[col] = frame[col].map(lambda v: "" if v is None or (isinstance(v,float) and pd.isna(v)) else str(v))
        st.dataframe(frame, hide_index=True, width="stretch")
    else:
        st.caption("Für diesen Fall ist hier kein Wert bzw. Beleg gespeichert.")


def _graph(pipeline, selected, epoch=0):
    short = {
        'context':'Fall & Ausführung','sources':'Originalquellen','raw_data':'Rohdaten & Beschaffung',
        'calendar':'Kalender & Jahresrollen','weather_profiles':'Wetter → PV & Wind',
        'price_conversion':'Strompreise & Geldbasis','demand':'H₂-Lieferprofil','emission_inputs':'Emissionsfaktoren',
        'model_inputs':'Stundeninputs','technology':'Technik & Parameter','financing':'Finanzierung & Jahreskosten',
        'preflight':'Vorprüfung','frozen_job':'Eingefrorener Auftrag','runners':'Runner & Sensitivität',
        'electricity':'Physische Strombilanz','hydrogen':'Produktion & H₂-Speicher','battery':'Batterie & Verluste',
        'qualification':'Batterie: EE-Konto','objective':'Zielfunktion & Restriktionen','solver':'LP/MILP & Solver',
        'export':'Natives Ergebnis','operational_emissions':'Betriebliche Emissionen',
        'regulatory_emissions':'Regulatorische Teilbilanz','battery_carbon':'Batterie-CO₂-Konto',
        'validation_kpis':'Prüfung & Kennzahlen'}
    nodes = []
    for i,node in enumerate(pipeline["nodes"]):
        row, col = divmod(i,5)
        # Alternating rows reduce long links between consecutive stages.
        x = col if row % 2 == 0 else 4-col
        nodes.append({"id":node["id"], "x":x, "y":-row,
                      "x1":x-.44,"x2":x+.44,"y1":-row-.34,"y2":-row+.34,
                      "label":"\n".join(textwrap.wrap(short.get(node['id'],node["title"]),22,break_long_words=False)),
                      "status":node.get("status",""),"selected":node["id"]==selected,
                      "fill":'#087f78' if node['id']==selected else {'inactive':'#6b7280','unproven':'#895e23','reused':'#275f80'}.get(node.get('path_status'),'#173746')})
    positions = {n["id"]:n for n in nodes}
    edges = []
    for e in pipeline["edges"]:
        if e["source"] not in positions or e["target"] not in positions:
            continue
        a,b = positions[e["source"]],positions[e["target"]]
        import math
        dx,dy=b['x']-a['x'],b['y']-a['y']
        trim=max(abs(dx)/.45,abs(dy)/.35)
        edges.append({**e,"x":a["x"]+dx/trim,"y":a["y"]+dy/trim,
                      "x2":b["x"]-dx/trim,"y2":b["y"]-dy/trim,
                      "angle":math.degrees(math.atan2(dx,dy)),
                      "focus":selected in (e["source"],e["target"]),
                      "stroke":'#aeb8c0' if e.get('path_status')=='inactive' else '#ab772c' if e.get('path_status')=='unproven' else '#cf8d38' if selected in (e['source'],e['target']) else '#536980',
                      "alpha":.3 if e.get('path_status')=='inactive' else .65 if e.get('path_status')=='unproven' else .9 if selected in (e['source'],e['target']) else .23})
    point = alt.selection_point(name="pipeline_node",fields=["id"],on="click",clear=False)
    rules = alt.Chart(pd.DataFrame(edges)).mark_rule(strokeWidth=1.4).encode(
        x=alt.X("x:Q",axis=None,scale=alt.Scale(domain=[-.6,4.6])), y=alt.Y("y:Q",axis=None),
        x2="x2:Q",y2="y2:Q", color=alt.Color('stroke:N',scale=None),opacity=alt.Opacity('alpha:Q',scale=None),
        strokeDash=alt.StrokeDash('path_status:N',scale=alt.Scale(domain=['inactive','unproven','configured','reused','recorded'],range=[[2,5],[5,4],[4,3],[1,0],[1,0]]),legend=None),
        tooltip=["relation:N","meaning:N","evidence_note:N"])
    arrows=alt.Chart(pd.DataFrame(edges)).mark_point(shape='triangle',filled=True,size=35).encode(
        x=alt.X('x2:Q',axis=None),y=alt.Y('y2:Q',axis=None),angle=alt.Angle('angle:Q',scale=None),
        color=alt.Color('stroke:N',scale=None),opacity=alt.Opacity('alpha:Q',scale=None))
    base = alt.Chart(pd.DataFrame(nodes))
    boxes = base.mark_rect(cornerRadius=10,strokeWidth=1.5).encode(
        x="x1:Q",x2="x2:Q",y="y1:Q",y2="y2:Q",
        color=alt.Color('fill:N',scale=None),
        stroke=alt.condition(alt.datum.selected,alt.value("#5eead4"),alt.value("#527181")),
        tooltip=[alt.Tooltip("label:N",title="Schritt"),alt.Tooltip("status:N",title="Fallstatus")]
    ).add_params(point)
    labels = base.mark_text(color="#f1f5f9",fontSize=12,fontWeight=600,lineBreak="\n",lineHeight=16,dy=-5).encode(x="x:Q",y="y:Q",text="label:N")
    context=pipeline['context']
    scope=' · '.join(str(v) for v in (context.get('site_id'),context.get('profile'),model.SCENARIOS.get(context.get('scenario'))) if v)
    execution=context.get('execution_id')
    title=alt.TitleParams(text='H₂-Pipeline · '+scope,
        subtitle=[('Ausgeführter Ergebnisweg · '+str(execution)) if execution else 'Konfigurierter Modellweg · keine Optimierung ausgeführt',
                  'Kontext: '+pipeline['context_hash'][:16]],anchor='start',fontSize=14,subtitleFontSize=11,
        color='#173746',subtitleColor='#536980')
    chart = (rules+arrows+boxes+labels).properties(height=490,title=title).configure_view(stroke=None).configure(background="transparent")
    event = st.altair_chart(chart, width="stretch", on_select="rerun", selection_mode="pipeline_node",
                            key="pipeline_graph:"+pipeline["context_hash"][:20]+":"+str(epoch))
    selection = event.get("selection",{}).get("pipeline_node",[]) if isinstance(event,dict) else []
    return selection[0].get("id") if selection else None


def _node_detail(pipeline, node, root):
    st.subheader(node["title"])
    st.caption(node.get("status",""))
    for label, fields in (("Was passiert hier?",("what","explanation")),("Warum ist das nötig?",("why",)),("Welche Größen beeinflusst der Schritt?",("influences",))):
        content = next((node.get(k) for k in fields if node.get(k)),None)
        if content:
            st.markdown("**"+label+"**")
            st.write(content)
    tabs = st.tabs(["Werte & Einheiten","Gleichungen & Code","Quellen & Dateien","Grenzen & Prüfstatus"])
    with tabs[0]:
        st.caption("Werte gelten ausschließlich für den oben angezeigten Kontext. Unbekannte Angaben bleiben offen.")
        if node.get("parameters"):
            st.markdown("**Technische und finanzielle Parameter**")
            _table(node["parameters"])
        if node.get("results"):
            st.markdown("**Native gespeicherte Ergebnisgrößen**")
            _table(node["results"])
        if node.get("input_statistics"):
            st.markdown("**Tatsächlicher Modellinput: Minima, Maxima und Mittelwerte**")
            _table(node["input_statistics"])
        if node.get("separate_assessment"):
            st.markdown("**Separater, ausdrücklich ausgewählter Bewertungsschritt**")
            st.json(node["separate_assessment"],expanded=False)
        if node["id"] in {"technology","financing","objective"}:
            with st.expander("Komponentenweise Kostenkette: CAPEX → Geldbasis → Finanzierung → Jahreskosten → LCOH",expanded=node["id"]=="financing"):
                st.caption("Modellwerte und ihre gespeicherten Quellen bleiben von veröffentlichten Originalwerten und eigenen Umrechnungen getrennt. Leere Ergebnisse in der Konfigurationsansicht bedeuten nicht berechnet.")
                _table(model.cost_trace(pipeline))
                st.caption("Strom- und Wasserkosten sind separate variable Positionen in der Zielfunktion. Batterie-Energie und -Leistung werden addiert; ihre Geldbasis wird nicht durch die übrige Kostenbasis ersetzt.")
        with st.expander("Vollständige passende Metadatenfelder"):
            _table(node.get("metadata_fields",[]))
        if node["id"] in {"sources","raw_data","emission_inputs","price_conversion","weather_profiles","demand"}:
            with st.expander("Verwendeter Quellenvertrag und vorgelagerte Aufbereitung"):
                st.json({"native_source_contract":pipeline["provenance"].get("source_contract"),
                         "parent_input_metadata":pipeline["provenance"].get("input_metadata"),
                         "source_chain":pipeline["provenance"].get("source_chain")},expanded=False)
    with tabs[1]:
        if node.get("formulas") and pipeline["mode"] == "result" and node.get("formula_binding") != "matches_inspected_reference":
            st.warning("Nicht alle hier erläuterten Funktionen sind an dieselbe geprüfte Referenzversion gebunden. Die Formeln erläutern den dokumentierten Modellstand; eine unveränderte historische Implementierung ist damit nicht bewiesen. Der tatsächlich verfügbare Code steht darunter.")
        st.caption("Die GUI erläutert den vorhandenen Modellkern. Die Gleichungen werden hier nicht erneut optimiert.")
        for formula in node.get("formulas",[]):
            if isinstance(formula,str):
                st.code(formula,language=None)
                continue
            st.markdown("**"+formula.get("label",formula.get("name","Gleichung"))+"**")
            expression = formula.get("expression",formula.get("equation",""))
            if expression:
                st.code(expression,language=None)
            variables = formula.get("variables")
            if isinstance(variables,dict):
                _table([{"Variable":k,"Bedeutung / Einheit":v} for k,v in variables.items()])
            elif variables:
                st.write(variables)
            if formula.get("note"):
                st.write(formula["note"])
        for code in node.get("code",[]):
            title = Path(code.get("file","")).name+" · "+str(code.get("function") or "Dateireferenz")
            with st.expander(title):
                st.caption(code.get("version",""))
                st.json({k:v for k,v in code.items() if k!="snippet"},expanded=False)
                if code.get("snippet"):
                    st.code(code["snippet"],language="python",line_numbers=True)
    with tabs[2]:
        st.caption("Quellangaben stammen aus dem ausgewählten Vertrag. Registereinträge berichten den dokumentierten Prüfstand; ein passender Hash belegt nur Dateiintegrität.")
        candidates = [r for r in node.get("source_refs",[]) if isinstance(r,dict)]
        actual_ids = {s["id"] for s in pipeline["sources"]["records"]}
        if candidates:
            st.markdown("**Fachliche Fundstellen dieses Schritts**")
            _table([{**r,"Fallbindung":"ID/URL im gewählten Fall belegt" if r.get("id") in actual_ids else "Nur Referenzkandidat; Verwendung im ausgewählten Fall nicht belegt"} for r in candidates])
        st.caption("Anschließend: Quellenregister-Nachweise des gesamten gewählten Falls.")
        for source in pipeline["sources"]["records"]:
            with st.expander(source["id"]+" · "+source["binding"]):
                st.markdown(source["text"])
                st.caption("Fundstelle im Register: docs/Quellen.md:"+str(source["line"])+" · "+source["review"])
        if not pipeline["sources"]["records"]:
            st.warning("Keine belastbar zugeordnete Register-ID für diesen Vertrag. Die originalen Quellenangaben bleiben in den Metadaten lesbar.")
        if pipeline["sources"]["unmatched_urls"]:
            with st.expander("Quell-URLs ohne exakte Registerzuordnung · BELEG / REGISTERZUORDNUNG OFFEN"):
                st.write(pipeline["sources"]["unmatched_urls"])
        _table(pipeline["evidence"])
        downloadable = {e["path"]:e for e in pipeline["evidence"] if e.get("path") and Path(e["path"]).is_file() and Path(e["path"]).resolve().is_relative_to(Path(root).resolve())}
        path = _select("Konkreten Dateibeleg herunterladen",downloadable,"pipeline:evidence:"+pipeline["context_hash"])
        if path:
            st.download_button("Ausgewählten Dateibeleg laden",Path(path).read_bytes(),Path(path).name,key="pipeline:file_download:"+pipeline["context_hash"])
    with tabs[3]:
        for limit in node.get("limitations",[]):
            st.write("• "+str(limit))
        st.json(pipeline.get("checks",{}),expanded=True)
        if node["id"] == "validation_kpis":
            st.json(pipeline.get("validation",{}),expanded=False)
        for issue in pipeline["provenance"].get("issues",[]):
            st.warning(str(issue))
    with st.expander("Bedeutung der ein- und ausgehenden Kanten"):
        _table([e for e in pipeline["edges"] if node["id"] in (e["source"],e["target"])])


def _sensitivity(pipeline, all_executions, root):
    selected = next((r for r in all_executions if r["directory"]==pipeline["context"].get("result_directory")),{})
    parameter = selected.get("sensitivity_parameter")
    if not parameter or parameter == "baseline":
        return
    with st.expander("Sensitivität: tatsächlicher Eingriff und eigener Basisfall",expanded=True):
        st.write("Veränderter Parameter: **"+str(parameter)+"** · Variantenwert: **"+str(selected.get("sensitivity_value"))+"** · Einheit: "+str(selected.get("sensitivity_unit") or "siehe nativer Eingriffsvertrag"))
        provenance = pipeline["metadata"].get("input",{}).get("sensitivity_provenance",{})
        st.json({"native_transformation":provenance.get("case_transformation") or pipeline["metadata"].get("sensitivity_override"),
                 "baseline_configuration":pipeline["provenance"].get("baseline_configuration"),
                 "saved_case":selected.get("sensitivity_case")},expanded=False)
        # A baseline must share the explicit sensitivity run root and scenario.
        # Do not infer it by identical LCOH, current defaults or another job.
        directory = Path(selected["directory"])
        family = next((p for p in directory.parents if (p/"sensitivity_comparison.csv").is_file()),None)
        candidates = [r for r in all_executions if family and Path(r["directory"]).is_relative_to(family)
                      and r.get("case_id")=="baseline" and r.get("scenario")==selected.get("scenario")
                      and r.get("site_id")==selected.get("site_id") and r.get("profile")==selected.get("profile")]
        if len(candidates)!=1:
            st.warning("Der eigene Basisfall ist nicht eindeutig als gespeicherte Ausführung zugeordnet. Ergebnisänderungen werden nicht aus einem heutigen Standard oder einem anderen Auftrag ergänzt.")
            return
        base = model.build_result_pipeline(root,candidates[0]["directory"])
        st.caption("Eigener Basisfall: "+candidates[0]["directory"])
        p0 = {r["field"]:r for r in base["parameters"]}
        changed, constant = [], []
        for row in pipeline["parameters"]:
            previous = p0.get(row["field"])
            if previous and row.get("value") != previous.get("value"):
                changed.append({"Parameter":row["field"],"Basis":previous.get("value"),"Variante":row.get("value"),"Einheit":row.get("unit")})
            elif previous:
                constant.append(row)
        _table(changed)
        with st.expander("Konstant gehaltene skalare Parameter"):
            _table(constant)
        metrics = ("lcoh_eur_per_kg_h2","objective_eur_per_year","annual_h2_delivered_kg","h2_storage_capacity_kg","pv_capacity_mw","wind_capacity_mw","annual_grid_import_mwh")
        changes=[]
        for key in metrics:
            a,b=base["summary"].get(key),pipeline["summary"].get(key)
            if isinstance(a,(int,float)) and isinstance(b,(int,float)):
                changes.append({"Größe":key,"Basis":a,"Variante":b,"Änderung":b-a,"Einheit":model.unit_for(key)})
        _table(changes)
        st.caption("Änderungen beziehen sich auf gespeicherte kostenoptimale Neuauslegungen. OAT-Stufen sind keine Konfidenzintervalle; wirtschaftliche Batterie-Ursachen werden hieraus nicht automatisch isoliert.")


def _traces(pipeline):
    with st.expander("Stunden, Kosten und Kennzahlen selbst nachvollziehen"):
        if not st.checkbox("Native Stundenreihe für diese Ausführung laden",key="pipeline:trace:"+pipeline["context_hash"]):
            return
        data,checks=model.hourly_trace(pipeline)
        st.caption("Lesende Nachrechnung aus gespeicherten Exporten. Dies ist kein neuer unabhängiger Validatorlauf und kein Solverlauf. Summen beziehen sich auf die ganze gespeicherte Reihe.")
        _table(checks)
        groups={
            "Physischer Strombus": ["pv_self_consumption_mwh","wind_self_consumption_mwh","grid_import_mwh","battery_charge_mwh","battery_discharge_mwh","rf_nbo_electricity_mwh"],
            "Erzeugung, Potenzial und Abregelung": ["pv_available_mwh","pv_generation_mwh","pv_curtailment_mwh","wind_available_mwh","wind_generation_mwh","wind_curtailment_mwh","renewable_surplus_mwh"],
            "H₂-Produktion, Lieferung und Bestand": ["h2_production_kg","h2_demand_kg","h2_storage_level_kg"],
            "Batterie und EE-Konto": [c for c in data if c.startswith("battery_") and c.endswith("mwh")],
            "Netzimport und Stundenemissionen": ["grid_import_mwh","grid_emission_factor","pipeline_hourly_grid_emissions_kg_co2e"],
        }
        group=st.selectbox("Welche Bilanz verfolgen?",groups,key="pipeline:trace_group:"+pipeline["context_hash"])
        columns=[c for c in groups[group] if c in data]
        start=st.slider("Erste angezeigte Stunde (ab 0)",0,max(0,len(data)-1),0,key="pipeline:trace_start:"+pipeline["context_hash"])
        length=st.select_slider("Ausschnitt [h]",options=[24,48,168,336,8760,8784],value=48,key="pipeline:trace_length:"+pipeline["context_hash"])
        selected=data.iloc[start:start+length][["timestamp",*columns]]
        st.caption(f"Angezeigt: {len(selected)} von {len(data)} gespeicherten Stunden. UTC-Intervallbeginn; MWh und kg sind Intervallmengen. Bestände gehören zum im Export dokumentierten Intervallende. Unterschiedliche Einheiten erhalten getrennte Diagramme.")
        for unit in dict.fromkeys(model.unit_for(c) for c in columns):
            same=[c for c in columns if model.unit_for(c)==unit]
            st.line_chart(selected,x="timestamp",y=same,y_label=unit,height=220)
        _table(selected.to_dict("records"))
        # Convert timestamps explicitly for clean, exact CSV exports.
        st.download_button("Angezeigten Stundenausschnitt (CSV)",selected.to_csv(index=False).encode("utf-8-sig"),
                           "pipeline_stunden_"+pipeline["context_hash"][:12]+".csv","text/csv",key="pipeline:trace_download:"+pipeline["context_hash"])


def render(ui,registry,site,key):
    st.subheader("H₂-Pipeline · acht Schritte vom Eingang bis zum Diagramm")
    st.write("Der vollständige Weg von den konkreten Eingabedateien über Skripte und Berechnungen bis zur Ergebnisgrafik – gebunden an genau den ausgewählten Fall.")
    stamp=st.session_state.get("_research_stamp","")
    inv=inventory(str(ui.REPO),stamp)
    requested=st.session_state.get("pipeline_requested_result")
    if requested:
        chosen=next((r for r in inv["executions"] if r["directory"]==requested and r.get("site_id")==site.site_id and r.get("selectable")),None)
        if chosen:
            st.session_state[key+":pipeline_mode"]="Tatsächlich ausgeführter Ergebnisweg"
            st.session_state[key+":pipeline_class"]=[chosen["classification"]]
            st.session_state[key+":pipeline_saved_profile"]=chosen.get("profile") or "unbekannt"
            st.session_state[key+":pipeline_saved_scenario"]=chosen.get("scenario")
            st.session_state[key+":pipeline_family"]=chosen.get("sensitivity_parameter") or "baseline"
            st.session_state[key+":pipeline_execution"]=requested
            st.session_state.pop("pipeline_requested_result",None)
    mode=st.radio("Welchen Weg nachvollziehen?",["Konfigurierter Modellweg","Tatsächlich ausgeführter Ergebnisweg"],horizontal=True,key=key+":pipeline_mode")
    pipeline=None
    if mode=="Konfigurierter Modellweg":
        st.info("Diese Ansicht erläutert eine vorhandene Konfiguration. Sie ist kein ausgeführter Rechenlauf und enthält keine erfundenen Ergebniswerte.")
        a,b,c=st.columns(3)
        with a: profile=_select("Nachfrageprofil",site.profiles,key+":pipeline_profile")
        with b: scenario=_select("Szenario",model.SCENARIOS,key+":pipeline_scenario",{k:v+" · "+model.SCENARIO_TEXT[k] for k,v in model.SCENARIOS.items()})
        with c: solver=_select("Vorgesehener Solver",["scipy-highs","gurobi","auto"],key+":pipeline_solver")
        battery=st.checkbox("Batterie als kostenoptimierte Option",value=True,key=key+":pipeline_battery") if site.runner_kind=="eu" else False
        pipeline=model.build_configured_pipeline(ui.REPO,site,profile,scenario,battery_enabled=battery,solver=solver)
        if not site.can_run:
            st.warning("Konfiguration derzeit nicht zur Neuausführung freigegeben: "+site.run_limitation)
    else:
        available=[r for r in inv["executions"] if r.get("selectable") and r.get("study_id")==site.study_id and r.get("site_id")==site.site_id]
        classes=sorted({r["classification"] for r in available})
        if key+":pipeline_class" not in st.session_state:
            st.session_state[key+":pipeline_class"]=[v for v in classes if v!="historical_unregistered"]
        selected_classes=st.multiselect("Ergebnisbestände",classes,key=key+":pipeline_class")
        available=[r for r in available if r["classification"] in selected_classes]
        a,b=st.columns(2)
        with a: profile=_select("Gespeichertes Nachfrageprofil",sorted({str(r.get("profile") or "unbekannt") for r in available}),key+":pipeline_saved_profile")
        available=[r for r in available if str(r.get("profile") or "unbekannt")==profile]
        with b: scenario=_select("Gespeichertes Szenario",sorted({str(r.get("scenario")) for r in available},key=lambda v:list(model.SCENARIOS).index(v) if v in model.SCENARIOS else 999),key+":pipeline_saved_scenario",{k:v+" · "+model.SCENARIO_TEXT[k] for k,v in model.SCENARIOS.items()})
        available=[r for r in available if r.get("scenario")==scenario]
        families=sorted({str(r.get("sensitivity_parameter") or "baseline") for r in available})
        family=_select("Basis / Sensitivitätsparameter",families,key+":pipeline_family")
        available=[r for r in available if str(r.get("sensitivity_parameter") or "baseline")==family]
        choices={r["directory"]:r for r in sorted(available,key=lambda r:str(r.get("created_at_utc") or r["directory"]),reverse=True)}
        labels={p:" · ".join(str(x) for x in (r.get("job_id") or r.get("execution_id"),r.get("sensitivity_value"),r.get("solver"),r.get("number_of_hours"),r.get("battery_state")) if x is not None) for p,r in choices.items()}
        directory=_select("Konkrete Ausführung (Ablage und Solver bleiben getrennt)",choices,key+":pipeline_execution",labels)
        if directory:
            identity={k:choices[directory].get(k) for k in ("study_id","site_id","profile","classification","case_id","sensitivity_parameter","sensitivity_value")}
            pipeline=result_pipeline(str(ui.REPO),directory,stamp,identity)
            st.caption(directory)
            from gui.result_loader import operational_policy
            if operational_policy(site) and st.checkbox("Aktuelle GUI-Direct-Neubewertung zusätzlich getrennt nachvollziehen",key=key+":pipeline_reassessment"):
                pipeline=model.attach_display_assessment(pipeline,ui.REPO,site)
                st.info("Zusätzlicher Bewertungsschritt auf demselben gespeicherten Dispatch. Native Kosten, Parameter und ursprüngliche Emissionen bleiben im Laufnachweis erhalten.")
        else:
            st.warning("Für diese Auswahl ist keine gespeicherte auswählbare Ausführung vorhanden. Die Konfiguration kann oben separat nachvollzogen werden.")
    with st.expander("Vollständiges Projektinventar und Abdeckung"):
        _table([{ "Bestand": k, "Anzahl": v} for k,v in inv["counts"].items()])
        st.caption("Inventar = deklarierte Konfigurationen und vorhandene native Ablagen. Keine Erzeugung eines kartesischen Produkts. Softwarefixtures, gelöschte Bestände, fehlende Ablagen und unbekannte Identitäten bleiben gesondert sichtbar.")
        category=st.selectbox("Inventarbestand",["configurations","configuration_packages","executions","jobs","assessments","issues"],key=key+":pipeline_inventory_category")
        _table(inv.get(category,[]))
        st.caption("Bestandsaufnahme: "+str(inv.get("snapshot",{})))
        st.download_button("Vollständiges Inventar (JSON)",model.json_bytes(inv),"h2_pipeline_inventar.json","application/json",key=key+":pipeline_inventory_export")
    if pipeline is None:
        return
    context_hash=pipeline["context_hash"]
    st.caption("Kontext-ID: "+context_hash[:16]+" · "+model.SCENARIO_TEXT.get(pipeline["context"].get("scenario"),"Szenario nicht belegt"))
    st.info(pipeline["battery_state"])
    with st.expander("Zeit-, Raum- und Geldbezug dieses Falls",expanded=False):
        _table(pipeline["year_roles"])
        st.json(pipeline["metadata"].get("calendar_scope",{}),expanded=False)
        st.caption("UTC bezeichnet reale Stunden; der gespeicherte Korrelationskalender bestimmt Ortsmonate. Sommerzeit und Schalttag folgen dem konkreten Vertrag. Namibia-TMY und sein technisches Indexjahr werden nicht als historisches EU-Jahr bezeichnet.")
        for limit in pipeline["scientific_limits"]:
            st.write("• "+limit)
    from gui import pipeline_file_view
    file_flow=pipeline_file_view.render(pipeline,ui.REPO,key)
    pipeline={**pipeline,"file_flow":file_flow}
    with st.expander("Wissenschaftliche Vertiefung · Größen, Gleichungen, Kosten und Quellen"):
        st.caption("Einzelne Modellgrößen und fachliche Nachweise ergänzen den oben sichtbaren Datei- und Skriptpfad.")
        selection_key=key+":pipeline_node:"+context_hash
        node_ids=[n["id"] for n in pipeline["nodes"]]
        selected=_select("Pipeline-Schritt",node_ids,selection_key,{n["id"]:n["title"] for n in pipeline["nodes"]})
        _node_detail(pipeline,next(n for n in pipeline["nodes"] if n["id"]==selected),ui.REPO)
    if pipeline["mode"]=="result":
        _sensitivity(pipeline,inv["executions"],ui.REPO)
        _traces(pipeline)
    with st.expander("Technische Nachweise exportieren · für Reproduzierbarkeit und Software"):
        st.caption("Die acht Hauptschritte, der vollständige Datei-/Skriptpfad, die gewählte Diagrammrezeptur und die Belege enthalten dieselbe Kontext-ID. Exportieren startet keine Optimierung.")
        st.download_button("Pipeline-Nachweis (JSON)",model.json_bytes(pipeline),"h2_pipeline_"+context_hash[:12]+".json","application/json",key=key+":pipeline_export")
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("pipeline.json",model.json_bytes(pipeline))
            archive.writestr("knoten.csv",pd.DataFrame([{k:n.get(k) for k in ("id","title","status","what","why","influences")} for n in pipeline["nodes"]]).to_csv(index=False))
            archive.writestr("kanten.csv",pd.DataFrame(pipeline["edges"]).to_csv(index=False))
            archive.writestr("parameter.csv",pd.DataFrame(pipeline["parameters"]).to_csv(index=False))
            archive.writestr("dateibelege.csv",pd.DataFrame(pipeline["evidence"]).to_csv(index=False))
            archive.writestr("rechenweg.json",model.json_bytes(file_flow))
            archive.writestr("rechenweg.csv",pd.DataFrame([{k:json.dumps(v,ensure_ascii=False,default=str) if isinstance(v,(list,dict)) else v for k,v in step.items()} for step in file_flow["steps"]]).to_csv(index=False))
        st.download_button("Pipeline-Tabellen und Nachweis (ZIP)",buf.getvalue(),"h2_pipeline_"+context_hash[:12]+".zip","application/zip",key=key+":pipeline_zip")
