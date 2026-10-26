"""One of eight chapters at a time, with the existing real file inspectors."""
from pathlib import Path

import pandas as pd
import streamlit as st

from gui import pipeline_model as model
from gui import pipeline_file_inspector as inspector
from gui.pipeline_display_data import classify_artifact
from gui.pipeline_walkthrough import CHAPTERS, overview_svg, plant_svg, readable_document
from gui.pipeline_readable_links import readable_raw_view


def _files(items, root, pipeline, key, *, script=False):
    ordinary=[];derived={}
    for index,item in enumerate(items):
        view=readable_raw_view(root,item) if str(item.get('path') or '').lower().endswith('.json') and classify_artifact(item)['kind']=='data' else None
        if view:
            derived.setdefault(item.get('role') or 'Rohdaten',[]).append((index,item,view))
        else:ordinary.append(item)
    if ordinary or not derived:
        inspector.render_items(ordinary,root,pipeline,key+':original',script=script)
    def show(index,item,view):
        st.markdown('**'+str(item.get('role') or 'Rohdaten')+' · lesbare CSV**')
        st.markdown(inspector.origin_badge({'kind':'h2_project','label':'CSV-Leseansicht aus der vorhandenen Anbieterdatei'}),unsafe_allow_html=True)
        path=Path(view['path'])
        st.code(path.name,language=None,wrap_lines=True)
        st.caption('Diese Datei liegt im Projektordner. Original- und CSV-Hash sind gebunden. Die Ansicht wurde aus den Rohdaten abgeleitet; sie war kein damaliger Modellinput.')
        if st.button('Daten ansehen',key=key+':view:'+str(index)):
            inspector.file_dialog(root,classify_artifact(item),pipeline)
        st.download_button('Rohdatentabelle (CSV)',path.read_bytes(),path.name,'text/csv',key=key+':csv:'+str(index),on_click='ignore')
        with st.expander('Dateipfad der CSV und unverändertes Anbieteroriginal'):
            st.code(str(path),language=None,wrap_lines=True)
            inspector.render_items([item],root,pipeline,key+':raw:'+str(index))
    for role,entries in derived.items():
        for entry in entries[:2]:show(*entry)
        if len(entries)>2:
            with st.expander('Alle '+str(len(entries))+' Rohdatentabellen: '+str(role)):
                for entry in entries[2:]:show(*entry)


def _choose(key, value):
    st.session_state[key] = value


def select_chapter(pipeline, key):
    state = key+':chapter:'+pipeline['context_hash']
    if st.session_state.get(state) not in {c[0] for c in CHAPTERS}:
        st.session_state[state] = CHAPTERS[0][0]
    selected = st.session_state[state]
    st.markdown('### Die Pipeline in acht Schritten')
    st.write('Die Übersicht zeigt den Zusammenhang. Öffnen Sie darunter einen Schritt: Welche Datei kommt hinein, welches Skript verarbeitet sie und wo landet die Ausgabe?')
    st.markdown(overview_svg(selected), unsafe_allow_html=True)
    # Native buttons are clickable, keyboard accessible and testable. The
    # illustration explains edges; the eight buttons select the exact chapter.
    short = ['Wetter', 'Strompreise', 'Emissionsfaktoren', 'Stundeninputs', 'Technik & Kosten', 'Optimierung & Speicher', 'Export & Prüfung', 'Diagramme']
    for offset in (0, 4):
        columns = st.columns(4)
        for index in range(offset, offset+4):
            with columns[index-offset]:
                id = CHAPTERS[index][0]
                st.button(str(index+1)+' · '+short[index], key=state+':go:'+id,
                          type='primary' if selected == id else 'secondary', width='stretch',
                          on_click=_choose, args=(state, id))
    st.caption('Schritte 1–5 beschreiben vorhandene Eingangsdaten und ihre Aufbereitung. Schritt 6 zeigt den Optimierungslauf; 7 die gespeicherte Bewertung und Prüfung; 8 die heutige Darstellung. Die Pfeile bezeichnen Daten- bzw. Parameterübergaben.')
    return selected


def _science(chapter, pipeline, root, key):
    nodes = {n['id']: n for n in pipeline['nodes']}
    with st.expander('Warum und wie wird gerechnet? · Gleichungen, Werte und Quellen'):
        choices = [id for id in chapter['science_nodes'] if id in nodes]
        id = st.selectbox('Fachliche Erklärung in diesem Schritt', choices,
                          format_func=lambda id: nodes[id]['title'], key=key+':science')
        node = nodes[id]
        st.write(node['what'])
        st.caption('Beeinflusst: '+node['influences'])
        st.caption('Stand: '+str(node.get('status')))
        if node.get('formula_binding') != 'matches_inspected_reference' and pipeline['mode'] == 'result':
            st.caption('Die Gleichungen erklären die dokumentierte Implementierung. Eine unveränderte historische Codefassung ist nur durch die jeweiligen Laufbelege nachgewiesen.')
        for formula in node.get('formulas', []):
            if isinstance(formula, dict):
                st.code(formula.get('expression', ''), language=None, wrap_lines=True)
                st.dataframe(pd.DataFrame([{'Variable': k, 'Bedeutung / Einheit': v} for k, v in (formula.get('variables') or {}).items()]), hide_index=True, width='stretch')
            else:st.code(str(formula), language=None)
        for field, label in (('input_statistics', 'Eingabewerte'), ('parameters', 'Verwendete Parameter'), ('results', 'Gespeicherte Ergebnisse')):
            if node.get(field):
                st.markdown('**'+label+'**')
                st.dataframe(pd.DataFrame(node[field]).astype(str), hide_index=True, width='stretch')
        st.markdown('**Dateien und Funktionen zur fachlichen Erklärung**')
        inspector.render_items(chapter['code_evidence'], root, pipeline, key+':science_code', script=True)
        with st.expander('Quellen-ID, Fundstelle und Aussagegrenzen'):
            for row in pipeline.get('sources', {}).get('records', []):
                wanted = {r.get('id') if isinstance(r, dict) else r for r in node.get('source_refs', [])}
                if row.get('id') in wanted:st.write(str(row.get('id'))+' · '+str(row.get('text')))
            for value in node.get('limitations', []):st.write(str(value))
            st.caption('Dateiintegrität, Quellenprüfung, tatsächliche Verwendung, Solverstatus und unabhängige Ergebnisprüfung sind getrennte Nachweise.')


def render_chapter(walkthrough, pipeline, root, key, selected, detail_callback):
    chapter = next(c for c in walkthrough['chapters'] if c['id'] == selected)
    scope = key+':chapter_detail:'+pipeline['context_hash']+':'+selected
    st.markdown('### Schritt '+str(chapter['number'])+' von 8 · '+chapter['title'])
    st.write(chapter['why'])
    st.info(chapter['chain'])
    if selected == 'weather':
        st.caption('Die Wetter-Zwischen-CSV wird zusätzlich exportiert. Der vorhandene EU-Aufbereiter berechnet PV/Wind im selben Aufruf aus dem aufbereiteten Arbeitsspeicher; ein erneutes Einlesen dieser Zwischen-CSV wird nicht behauptet.')
    if selected == 'factors':
        st.caption('Diese Faktoren dienen der jeweils dokumentierten Bewertung. Die dynamische Reihe führt derzeit keinen zusätzlichen CO₂-Preis und keinen dynamischen Emissionsgrenzwert in die Kostenoptimierung ein. Fachmethodik: docs/DYNAMISCHE_EMISSIONEN.md.')
    if selected == 'optimization':
        st.markdown(plant_svg(pipeline.get('battery_state')), unsafe_allow_html=True)
        scenario = pipeline['context'].get('scenario')
        st.write('Gewählte Stromregel: '+str(model.SCENARIOS.get(scenario, scenario))+' · '+str(model.SCENARIO_TEXT.get(scenario, 'nicht belegt')))
        st.caption('Die modellierte zeitliche Mengenzuordnung ist ein Teil der Stromregeln. Zusätzlichkeit, geografische Korrelation und Vertragsnachweise werden dadurch nicht vollständig zertifiziert. Optimierung mit perfekter Voraussicht; LP ohne Batterie, MILP bei aktiviertem Batteriepfad.')
        st.info(pipeline.get('battery_state') or 'Batteriezustand nicht protokolliert')
    if selected == 'verification':
        st.caption('Die native betriebliche Bewertung entsteht bereits bei der Auswertung der Modelllösung und wird mit exportiert. Hier wird sie erklärt, nicht als neu gestartete Rechnung ausgegeben. Batterie-CO₂-Zuordnungen werden nicht nochmals zu den Anlagenemissionen addiert.')
        st.write('Gespeicherte unabhängige Prüfung: '+str(pipeline.get('validation', {}).get('status') or 'kein Bericht nachgewiesen'))
    if chapter['parts']:
        choices = {p['id']: p for p in chapter['parts']}
        default = next((p['id'] for p in chapter['parts'] if p['source_step_id'].startswith('prepare:')), next(iter(choices))) if selected in {'weather', 'prices', 'factors'} else 'optimization' if selected == 'optimization' and 'optimization' in choices else next(iter(choices))
        part_id = st.selectbox('Dateiübergang in diesem Schritt', list(choices),
                               format_func=lambda id: choices[id]['title'], index=list(choices).index(default), key=scope+':part')
        part = choices[part_id]
        st.write(part.get('why', ''))
        columns = st.columns([1, 1.15, 1])
        for column, (field, label) in zip(columns, (('inputs', 'Eingangsdatei →'), ('scripts', 'Skript / Funktion →'), ('outputs', 'Ausgabedatei'))):
            with column:
                st.markdown('**'+label+'**')
                _files(part.get(field, []), root, pipeline, scope+':'+part_id+':'+field, script=field == 'scripts')
        for value in part.get('calculations', [])[:2]:
            if isinstance(value, str) and not value.startswith('Tatsächlich gespeicherter argv'):
                st.caption(value)
        if part.get('common_call_inputs'):
            with st.expander('Derselbe Skriptaufruf verarbeitet außerdem · vollständige Eingangsdateien'):
                st.caption('Die drei Spalten oben zeigen den gewählten fachlichen Zweig. Dieser kombinierte Aufruf schreibt die gezeigten Ausgabedateien gemeinsam und liest die folgende vollständige Eingangsliste.')
                inspector.render_items(part['common_call_inputs'], root, pipeline, scope+':'+part_id+':common')
        detail_callback(part, pipeline)
    else:
        st.warning('Für diesen Fall ist der konkrete Dateiübergang nicht gespeichert. Es wird keine Ersatzdatei eingesetzt.')
    if selected == 'costs':
        table = inspector.readable_parameters(pipeline)
        with st.expander('Verwendete Parameter als lesbare Tabelle', expanded=True):
            st.dataframe(table.astype(str), hide_index=True, width='stretch')
            st.download_button('Verwendete Eingabeparameter (CSV)', table.to_csv(index=False).encode('utf-8-sig'), 'h2_parameter_'+pipeline['context_hash'][:12]+'.csv', 'text/csv', key=scope+':parameter_csv')
        with st.expander('Kostenkette je Komponente: Originalwert → Finanzierung → Jahreskosten → LCOH'):
            st.dataframe(pd.DataFrame(model.cost_trace(pipeline)).astype(str), hide_index=True, width='stretch')
    if chapter['source_material']:
        with st.expander('Originalunterlagen und konkrete Fundstellen'):
            inspector.render_items(chapter['source_material'], root, pipeline, scope+':material', source_material=True)
    _science(chapter, pipeline, root, scope)
    for limit in chapter['limits']:
        if 'nicht' in limit or 'fehlt' in limit:st.caption(str(limit))
    state = key+':chapter:'+pipeline['context_hash']
    a, b = st.columns(2)
    number = chapter['number']
    with a:
        st.button('← Vorheriger Schritt', disabled=number == 1, key=scope+':previous', on_click=_choose,
                  args=(state, CHAPTERS[max(0, number-2)][0]))
    with b:
        st.button('Weiter zu Schritt '+str(number+1)+' →' if number < 8 else 'Acht Schritte durchgesehen', disabled=number == 8,
                  key=scope+':next', on_click=_choose, args=(state, CHAPTERS[min(7, number)][0]), width='stretch')
    st.caption('Die Navigation markiert keine wissenschaftliche Freigabe und startet keine Berechnung. Kontext: '+pipeline['context_hash'][:16])
    st.download_button('Alle acht Schritte als lesbares Dokument (HTML)', readable_document(walkthrough, pipeline),
                       'h2_pipeline_acht_schritte_'+pipeline['context_hash'][:12]+'.html', 'text/html', key=scope+':document')
    return chapter
