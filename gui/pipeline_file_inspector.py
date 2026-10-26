"""Human-readable data/code inspection and evidenced origin labels for the GUI."""
from __future__ import annotations

import hashlib
import html
import io
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from gui.pipeline_display_data import categorize_items, classify_artifact
from gui.pipeline_origins import classify_origin
from gui.pipeline_readable_files import inspect_file
from gui.pipeline_file_inventory import file_status, origin_explanation


ORIGIN_STYLE = {
    "original_copy": ("#6d28d9", "#ddd0ff", "#f3eaff", "#302044"),
    "adapted_from_ammonia": ("#8d5300", "#ffcf80", "#fff1db", "#3b2c19"),
    "h2_project": ("#006b5f", "#9ae0ce", "#e3f6ef", "#16372f"),
    "external_data_or_library": ("#2456a5", "#b9d3ff", "#eaf1ff", "#20324a"),
    "unproven": ("#59616c", "#d6d9df", "#eef0f3", "#30353d"),
}


def origin_badge(origin):
    dark, light, bg, darkbg = ORIGIN_STYLE.get(origin.get("kind"), ORIGIN_STYLE["unproven"])
    label = str(origin.get("label") or "Herkunft nicht belegt")
    return ('<span style="display:inline-block;padding:.12rem .4rem;border-radius:.25rem;'
            'background:light-dark('+bg+','+darkbg+');color:light-dark('+dark+','+light+');'
            'border-left:4px solid light-dark('+dark+','+light+');font-size:.85em">'+html.escape(label)+'</span>')


def render_legend():
    st.markdown("**Herkunft der Dateien und Rechenfunktionen**")
    for kind,label in (("original_copy","Aus dem Ammoniakmodell unverändert übernommen"),
                       ("adapted_from_ammonia","Aus dem Ammoniakmodell übernommen und für H₂ angepasst"),
                       ("h2_project","Im H₂-Projekt entwickelt oder erzeugt"),
                       ("external_data_or_library","Externe Originaldaten oder Bibliotheksdaten"),
                       ("unproven","Herkunftszuordnung noch offen · Dateistatus separat")):
        st.markdown(origin_badge({"kind":kind,"label":label}),unsafe_allow_html=True)
    st.caption("Farbe und Text bezeichnen die Herkunft. Ausführung, Dateiverfügbarkeit und Prüfung werden gesondert angegeben. Bei Teilübernahmen nennt der Beleg die konkrete Funktion.")


def approved_root(root, item):
    """Allow project files and explicit user-named original/library material."""
    root=Path(root).resolve()
    value=item.get("path")
    if not value:
        return root
    path=Path(value)
    path=(path if path.is_absolute() else root/path).resolve()
    if path.is_relative_to(root):
        return root
    original=Path(r"C:\Forschungsarbeit\Opt_H2_Meric-main-git").resolve()
    if item.get("binding")=="origin_reference" and path.is_relative_to(original):
        return original
    origin=classify_origin(root,item)
    if origin.get('id')=='external_package_file' and origin.get('kind')=='external_data_or_library':
        return path.parent  # Only this exact package-owned selected file is inspected.
    return root  # The strict reader returns outside_repository without reading.


@st.cache_data(show_spinner=False,max_entries=16)
def _read_cached(root,path,mtime,size,role,binding,expected):
    return inspect_file(root,{"path":path,"role":role,"binding":binding,"expected_sha256":expected})


def readable_parameters(pipeline):
    records=[]
    labels={"field":"Parameter","value":"Verwendeter Wert","unit":"Einheit","reference_year":"Bezugsjahr",
            "source":"Herkunft / Fundstelle","value_type":"Einordnung"}
    for item in pipeline.get("parameters",[]):
        records.append({label:item.get(field) for field,label in labels.items() if field in item})
    return pd.DataFrame(records)


def parameter_file_values(root,item,site_id=None):
    """Readable fields of this exact parameter file, separate from run values."""
    root=Path(root).resolve()
    path=Path(item['path'])
    path=(path if path.is_absolute() else root/path).resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.stat().st_size>4*1024*1024:
        return pd.DataFrame(),['Parameterdatei nicht verfügbar oder zu groß für die begrenzte Feldvorschau.']
    try:
        document=json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError,UnicodeError,ValueError):
        return pd.DataFrame(),['Die konkrete Parameterdatei ist nicht als gültiger gespeicherter Datensatz lesbar; keine Ersatzwerte eingesetzt.']
    notes=['Gespeicherte Felder dieser konkreten Datei. Sie werden nicht durch Werte des ausgewählten Rechenlaufs ersetzt.']
    if isinstance(document,dict) and isinstance(document.get('sites'),list) and site_id:
        matches=[s for s in document['sites'] if isinstance(s,dict) and s.get('site_id')==site_id]
        if len(matches)==1:
            document={**document,'sites':matches}
            notes.append('Standortliste für die Ansicht auf '+str(site_id)+' begrenzt; globale Dateifelder bleiben enthalten.')
    rows=[]
    def visit(value,field='',unit=''):
        if len(rows)>=1500:return
        if isinstance(value,dict):
            local_unit=value.get('unit') if isinstance(value.get('unit'),str) else unit
            for k,v in value.items():visit(v,field+'.'+str(k) if field else str(k),local_unit)
        elif isinstance(value,list):
            for i,v in enumerate(value):visit(v,field+'['+str(i)+']',unit)
        else:
            rows.append({'Feld in der Datei':field,'Gespeicherter Wert':'nicht angegeben' if value is None else str(value),'Einheit, falls angegeben':unit})
    visit(document)
    if len(rows)>=1500:notes.append('Begrenzte Vorschau mit höchstens 1.500 Feldern; die Originaldatei bleibt im technischen Nachweis verfügbar.')
    return pd.DataFrame(rows),notes


@st.dialog("Datei und verwendete Werte",width="large")
def file_dialog(root,item,pipeline):
    path_value=item.get("path")
    st.markdown("**"+str(item.get("human_role") or item.get("purpose") or item.get("role") or "Datei")+"**")
    origin=classify_origin(root,item)
    st.markdown(origin_badge(origin),unsafe_allow_html=True)
    availability=file_status(root,item)
    st.caption(availability['label'])
    if origin.get('kind')=='unproven':st.caption(origin_explanation(origin,availability))
    parameter_json=classify_artifact(item)["kind"]=="parameter" and str(path_value or "").lower().endswith(".json")
    if not path_value:
        st.warning("Ein konkreter Originaldateipfad wurde für diesen Fall nicht gespeichert.")
        return
    if not parameter_json:
        st.code(str(path_value),language=None)
    path=Path(path_value)
    path=(path if path.is_absolute() else Path(root)/path).resolve()
    read_root=approved_root(root,item)
    if origin.get('id')=='external_package_file':
        st.caption('Aktuell installierte Bibliotheksdatei außerhalb des Projektordners. Paketzugehörigkeit ist geprüft; eine historische Bibliotheksfassung wird dadurch nicht nachgewiesen.')
    try:
        stat=path.stat() if path.is_relative_to(read_root) else None
    except OSError:
        stat=None
    result=_read_cached(str(read_root),str(path),stat.st_mtime_ns if stat else None,stat.st_size if stat else None,
                        item.get("role"),item.get("binding"),item.get("expected_sha256") or item.get("sha256"))
    mismatch=result.get('source_binding',{}).get('integrity')=='mismatch'
    if mismatch:
        st.warning('Diese Dateifassung weicht vom ausgewählten Laufbeleg ab. Die Vorschau zeigt den aktuellen Dateiinhalt; sie ist keine bestätigte historische Eingabe dieses Laufs.')
    if result.get('kind') in {'missing','outside_repository'}:
        st.warning(result['label'])
    if parameter_json:
        st.markdown('**Inhalt dieser Parameterdatei**')
        file_values,file_notes=parameter_file_values(read_root,item,pipeline.get('context',{}).get('site_id'))
        st.dataframe(file_values,hide_index=True,width='stretch')
        for note in file_notes:st.caption(note)
        st.download_button('Dateiwerte als lesbare Tabelle (CSV)',file_values.to_csv(index=False).encode('utf-8-sig'),path.stem+'_lesbare_werte.csv','text/csv',on_click='ignore')
        with st.expander('Verwendete Laufparameter · eigene Übersicht, nicht Inhalt der angeklickten Datei'):
            parameters=readable_parameters(pipeline)
            st.dataframe(parameters.astype(str),hide_index=True,width="stretch")
            st.download_button("Verwendete Parameter (CSV)",parameters.to_csv(index=False).encode("utf-8-sig"),"h2_parameter_"+pipeline['context_hash'][:12]+".csv","text/csv",on_click="ignore")
    preview=result.get("preview")
    if isinstance(preview,pd.DataFrame):
        st.markdown("**"+str(result["label"])+"**")
        display=preview
        if result.get("file_format")=="xlsx":
            display=preview.astype(object).where(preview.notna(),"").astype(str)
            display.columns=[str(c) for c in display.columns]
        st.dataframe(display,hide_index=True,width="stretch")
        if result.get("preview_truncated"):
            st.caption("Begrenzte Vorschau. Der angebotene CSV-Download enthält die im Downloadhinweis beschriebene Datei bzw. Lesetabelle.")
        if result.get("units"):
            st.dataframe(pd.DataFrame([{"Originalfeld":k,"Einheit / Zeitdefinition":v} for k,v in result["units"].items()]),hide_index=True,width="stretch")
    elif result.get("text_preview") and result.get("kind")=="script":
        st.code(result["text_preview"],language="python")
    elif result.get('text_preview') and result.get('kind')=='text':
        st.text(result['text_preview'])
    for note in result.get("notes",[]):
        st.caption(note)
    if result.get("csv_bytes") is not None:
        label="Lesbare Rohdatentabelle (CSV)" if result.get("kind")=="jsonraw" else "Arbeitsblatt als CSV" if result.get("file_format")=="xlsx" else "Datendatei (CSV)"
        csv_name=result.get("csv_name") or path.stem+".csv"
        st.download_button(label,result["csv_bytes"],('abweichender_stand_'+csv_name) if mismatch else csv_name,"text/csv",on_click="ignore")
    if stat and stat.st_size<=64*1024*1024 and path.is_relative_to(read_root) and not parameter_json:
        if result.get("kind")!="jsonraw" or st.checkbox("Originalformat zusätzlich bereitstellen"):
            st.download_button("Originaldatei herunterladen",path.read_bytes(),path.name,"application/octet-stream",on_click="ignore")
    with st.expander("Herkunft und technische Bindung"):
        if parameter_json:
            st.code(str(path),language=None)
            if stat and stat.st_size<=64*1024*1024:
                st.download_button("Konfigurationsdatei (technischer Nachweis)",path.read_bytes(),path.name,"application/json",on_click="ignore")
        st.dataframe(pd.DataFrame([{"Merkmal":k,"Wert":str(v)} for k,v in result.get("source_binding",{}).items()]),hide_index=True,width="stretch")
        offered=set()
        for evidence in origin.get("evidence",[]):
            st.write(evidence)
            reference=evidence.get("path") if isinstance(evidence,dict) else None
            if reference and Path(reference).is_relative_to(Path(r"C:\Forschungsarbeit\Opt_H2_Meric-main-git")):
                ref=Path(reference)
                if ref.is_file() and ref.stat().st_size<8*1024*1024 and str(ref) not in offered:
                    offered.add(str(ref))
                    st.download_button("Originalvorlage: "+ref.name,ref.read_bytes(),ref.name,"application/octet-stream",key="origin_ref:"+hashlib.sha256(str(ref).encode()).hexdigest(),on_click="ignore")
        for limit in origin.get("limits",[]):st.caption(str(limit))


def _item(item,root,pipeline,key):
    name=Path(str(item.get("path") or item.get("name") or "")).name
    function=str(item.get("function") or "")
    if item.get("kind")=="memory":
        st.write(item.get("role") or "Datenübergabe im Arbeitsspeicher")
        st.caption("Übergabe im Programm; keine eigenständige Datei.")
        return
    role=item.get("human_role") or item.get("purpose") or item.get("role")
    st.markdown("**"+str(role or "Datei")+"**")
    origin=classify_origin(root,item)
    availability=file_status(root,item)
    st.markdown(origin_badge(origin),unsafe_allow_html=True)
    st.caption(availability['label'])
    if origin.get('kind')=='unproven':st.caption(origin_explanation(origin,availability))
    if item.get('integrity')=='mismatch' or item.get('status')=='mismatch':
        st.warning('Dateifassung weicht vom gespeicherten Beleg ab; keine bestätigte historische Eingabe.')
    parameter_json=item.get("kind")=="parameter" and name.lower().endswith(".json")
    if parameter_json:
        st.caption("Verwendete Werte als Parametertabelle; Konfigurationsdatei im technischen Nachweis.")
    elif name:
        st.code(name+(" · "+function if function else ""),language=None,wrap_lines=True)
    else:
        st.caption("Ursprüngliche Datei nicht protokolliert.")
    if item.get("purpose") and item.get("purpose")!=role:
        st.caption(str(item["purpose"]))
    detail=item.get('detail')
    if isinstance(detail,dict) and detail.get('locator'):st.caption('Fundstelle: '+str(detail['locator']))
    label="Skript ansehen" if item.get("kind")=="script" else "Parameter ansehen" if item.get("kind")=="parameter" else "Quelle ansehen" if item.get('kind')=='evidence' else "Daten ansehen"
    if st.button(label,key=key,disabled=not bool(item.get("path"))):
        file_dialog(root,item,pipeline)


def render_items(items,root,pipeline,key,*,script=False,source_material=False):
    groups=categorize_items(items)
    shown=[*groups["script"],*groups["data"],*groups["parameter"],*groups["memory"]]
    if source_material:shown.extend(groups['evidence'])
    shown.extend(item for item in groups["unknown"] if not item.get("path"))
    shown.extend(item for item in groups["evidence"] if not item.get("path") and ("Original" in str(item.get("role")) or "Rohdatei" in str(item.get("role"))))
    unique={}
    for item in shown:
        unique.setdefault((item.get("path"),item.get("role"),item.get("function")),item)
    by_role={}
    for item in unique.values():
        by_role.setdefault(item.get("human_role") or item.get("role") or "Dateien",[]).append(item)
    if not by_role:
        st.caption("Technischer Nachweis vorhanden" if groups["evidence"] or groups["unknown"] else "Keine eigene Datei in diesem Übergabeschritt")
    index=0
    for role,entries in by_role.items():
        for item in entries[:2]:
            _item(item,root,pipeline,key+":"+str(index));index+=1
        if len(entries)>2:
            with st.expander(f"Alle {len(entries)} Dateien: {role}"):
                for item in entries[2:]:
                    _item(item,root,pipeline,key+":"+str(index));index+=1


def readable_document(flow,root):
    """Self-contained human-readable path, with actual data/script paths."""
    rows=[]
    for step in flow.get("steps",[]):
        parts=[]
        for field,title in (("inputs","Eingang"),("scripts","Skript und Verarbeitung"),("outputs","Ausgang"),("source_material","Originalmaterial zur Herkunft")):
            if field=="source_material" and not step.get(field):continue
            grouped=categorize_items(step.get(field,[]))
            entries=[*grouped["data"],*grouped["script"],*grouped["parameter"],*grouped["memory"]]
            if field=='source_material':entries.extend(grouped['evidence'])
            cells=[]
            for item in entries:
                availability=file_status(root,item)
                origin=classify_origin(root,item)
                badge='' if availability['id']=='memory' else origin_badge(origin)
                explanation=origin_explanation(origin,availability) if origin.get('kind')=='unproven' and availability['id']!='memory' else ''
                cells.append('<li>'+html.escape(str(item.get("human_role") or item.get("role") or ""))+'<br><code>'+html.escape(str(item.get("path") or item.get("name") or "Übergabe im Arbeitsspeicher"))+'</code><br>'+badge+'<br>'+html.escape(availability['label'])+'<br>'+html.escape(explanation)+'<br>'+html.escape(str(item.get("purpose") or ""))+'</li>')
            parts.append('<td><strong>'+title+'</strong><ul>'+''.join(cells)+'</ul></td>')
        rows.append('<section><h2>'+html.escape(str(step.get("number"))+" · "+step["title"])+'</h2><p>'+html.escape(step.get("why",""))+'</p><table><tr>'+''.join(parts)+'</tr></table></section>')
    return ('<!doctype html><html lang="de"><meta charset="utf-8"><title>H₂-Rechenweg</title><style>body{font-family:system-ui;margin:2rem;max-width:1100px}table{width:100%;table-layout:fixed}td{vertical-align:top;padding:1rem}code{overflow-wrap:anywhere}section{margin:2rem 0}li{margin:.8rem 0}h2{font-size:1.2rem}</style><h1>H₂-Rechenweg · Dateien und Skripte</h1><p>Fallbindung: '+html.escape(str(flow.get("context_hash")))+'</p>'+''.join(rows)+'</html>').encode('utf-8')


def attach_explanation_material(steps,pipeline,root):
    """Add documented battery source material/code; never invent a historic file."""
    battery=pipeline.get("metadata",{}).get("battery")
    if not isinstance(battery,dict) or not battery:
        return steps
    root=Path(root)
    def module(name,function,purpose):
        candidates=[r for r in pipeline.get("provenance",{}).get("code_files",[]) if Path(str(r.get("path") or r.get("name") or "")).name==name]
        record=dict(candidates[0]) if len(candidates)==1 else {}
        if pipeline.get("mode")=="configured":
            record={"path":str(root/name),"binding":"current_configuration_only"}
        elif not record:
            record={"path":None,"binding":"historical_code_missing"}
        return {**record,"name":name,"function":function,"role":"Verwendete Batterie-Rechenfunktion","purpose":purpose}
    result=[]
    for original in steps:
        step=dict(original)
        if step["id"]=="ready_inputs":
            source=battery.get("provenance") or {}
            if "Q005" in source.get("source_ids",[]) and source.get("original_workbook_sha256"):
                step["source_material"]=[{"path":str(root/'input_data/technology_costs.xlsx'),
                    "role":"Originalarbeitsblatt der übernommenen Batteriekosten · Herkunftsbeleg, kein direkter H₂-Solverinput",
                    "binding":"retrospective_source_material","expected_sha256":source["original_workbook_sha256"]}]
        if step["id"]=="optimization":
            step["scripts"]=[*step.get("scripts",[]),module("h2_battery.py","add_battery_block","Übernommene physikalische Batteriegleichungen mit angepasster H₂-Anbindung und getrenntem EE-Konto."),
                module("h2_battery.py","calc_crf","Originale Annuitätenrechnung für die Batterie-Kostenkoeffizienten beim Aufbau der Zielfunktion."),
                module("h2_battery.py","rep_annual_int","Originalrechnung für Ersatzinvestitionen und Restwert im Batteriekostenpfad beim Modellaufbau.")]
        result.append(step)
    return result
