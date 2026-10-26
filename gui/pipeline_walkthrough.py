"""Eight explanatory chapters over the existing, case-bound file contracts.

This is a projection, not a runner. Original file records and execution statuses
are retained. Chapters are a reading order; edges describe actual dependencies.
"""
from __future__ import annotations

import html
from pathlib import Path
import re

from gui.pipeline_display_data import classify_artifact


CHAPTERS = (
    ('weather', 'Wetter → PV- und Windprofile',
     'Aus Wettergrößen wird für jede Stunde das Erzeugungspotenzial je installierter Leistung bestimmt.',
     'Wetterdatei → zeitliche Aufbereitung → PV-/Windberechnung → Profil-CSV',
     ('weather_profiles',)),
    ('prices', 'Strompreise → aufbereitete Stundenpreise',
     'Der Preis jeder Modellstunde bestimmt, was tatsächlicher Netzbezug kostet. Zeitauflösung, Währung und Geldbasis müssen zusammenpassen.',
     'Originalpreise + Preisindex bzw. dokumentierter Preisproxy → Aufbereitung → Preis-Spalte',
     ('price_conversion',)),
    ('factors', 'Emissionsfaktoren → zugeordnete Bewertungsreihe',
     'Die zum Fall gehörenden Emissionsfaktoren werden mit den Modellstunden verbunden. Dynamische und historische statische Pfade bleiben verschieden.',
     'Faktorquelle → Zeit-/Zonenzuordnung → Faktorreihe; Verwendung in Schritt 7',
     ('emission_inputs',)),
    ('inputs', 'H₂-Lieferprofil, Kalender und gemeinsame Stundeninputs',
     'PV-/Windprofile, Netzpreise und die vorgegebene H₂-Lieferung werden in derselben Stunden-CSV zusammengeführt. Faktoren erhalten getrennte Spalten und Rollen.',
     'Profile + Preise + Lieferregel + Kalender → gemeinsame Modellinput-CSV',
     ('calendar', 'demand', 'model_inputs')),
    ('costs', 'Technik, CAPEX und Finanzierung',
     'Technische Kennwerte begrenzen den Betrieb. Investitionen, Betriebskosten und Finanzierung liefern die Kostenkoeffizienten für die gemeinsame Anlagenauslegung.',
     'Originalunterlagen / Kostenblatt → verwendete Parameter → annualisierte Kosten',
     ('technology', 'financing')),
    ('optimization', 'Kostenoptimierung mit Batterie und H₂-Speicher',
     'Ein gemeinsames Optimierungsproblem bestimmt Anlagengrößen und Stundenbetrieb. Es muss Strombilanzen, H₂-Lieferung, beide Speicher und die gewählten Stromregeln einhalten.',
     'Stundeninput + Parameter + Szenario → Auftrag / Modellkern / Solver → optimale Lösung',
     ('preflight', 'frozen_job', 'runners', 'electricity', 'hydrogen', 'battery', 'qualification', 'objective', 'solver')),
    ('verification', 'Ergebnisexport, Emissionsbewertung und Prüfung',
     'Die Lösung wird als Tabellen gespeichert. Der tatsächliche Netzimport wird mit dem gebundenen Faktor bewertet; die unabhängige Ergebnisprüfung kontrolliert die gespeicherten Bilanzen.',
     'Lösung + Faktorreihe → Betriebs- und Ergebnistabellen → unabhängiger Prüfbericht',
     ('export', 'operational_emissions', 'regulatory_emissions', 'battery_carbon', 'validation_kpis')),
    ('diagrams', 'Kennzahlen, Diagramme und Erklärung',
     'Die GUI liest genau eine gespeicherte Ausführung, wählt die passenden Tabellenspalten und zeichnet daraus die Grafik. Ihre exakten Daten bleiben als CSV verfügbar.',
     'Ergebnistabellen → Ergebnisloader → Grafikdaten → Zeichenfunktion → PNG / SVG / CSV',
     ('validation_kpis',)),
)

EDGES = (
    ('weather', 'inputs', 'PV-/Windprofilspalten'),
    ('prices', 'inputs', 'Preis-Spalte'),
    ('factors', 'inputs', 'Getrennte Faktor-Spalten, soweit im Input vorhanden'),
    ('inputs', 'optimization', 'Tatsächliche Stundeninput-CSV'),
    ('costs', 'optimization', 'Technische und annualisierte Kostenparameter'),
    ('optimization', 'verification', 'Optimierte Kapazitäten und Stundenbetrieb'),
    ('factors', 'verification', 'Gebundener Bewertungsfaktor; kein zusätzlicher dynamischer CO₂-Preis'),
    ('verification', 'diagrams', 'Gespeicherte Ergebnisse und getrennter Prüfstatus'),
)


def branch(item):
    """Route a recorded artifact by its explicit semantic role/provider path."""
    text = ' '.join(str(item.get(k) or '') for k in ('role', 'path', 'name')).casefold().replace('\\', '/')
    if re.search(r'emission|electricitymaps|carbon.intensity|ggc|faktor|factor', text):
        return 'factors'
    if re.search(r'wetter|weather|era5|pvgis|pvlib|windpowerlib|sam.library|power.curve|turbine.data', text):
        return 'weather'
    if re.search(r'smard|redata|/ree/|price|preis|hicp|eurostat', text):
        return 'prices'
    return 'inputs'


def _copy_part(step, chapter, *, scripts=None):
    """A branch view of one original writer, never a second execution."""
    result = dict(step)
    result['source_step_id'] = step['id']
    result['id'] = chapter + ':' + step['id']
    result['inputs'] = [i for i in step.get('inputs', []) if branch(i) == chapter]
    # A combined profile/price writer really emits both files. Retain its exact
    # output list in both branch views; never invent an intermediate file read.
    result['outputs'] = list(step.get('outputs', []))
    result['scripts'] = list(scripts if scripts is not None else step.get('scripts', []))
    result['common_call_inputs'] = list(step.get('inputs', []))
    result['common_call_outputs'] = list(step.get('outputs', []))
    result['limits'] = [*step.get('limits', []),
        'Dies ist eine fachliche Teilansicht desselben Aufbereitungsschritts. Gemeinsam geschriebene Dateien bedeuten keine mehrfach ausgeführte Aufbereitung.']
    return result


def _unique(items):
    result = {}
    for item in items:
        result.setdefault((item.get('path'), item.get('name'), item.get('role'), item.get('function')), item)
    return list(result.values())


def _node_code(pipeline, ids):
    """Use existing version-bound code records, not today's substitute code."""
    items = []
    for node in pipeline.get('nodes', []):
        if node['id'] not in ids:
            continue
        for ref in node.get('code', []):
            if not isinstance(ref, dict):
                continue
            items.append({**ref, 'path': ref.get('file'),
                          'binding': 'configured_reference' if pipeline['mode'] == 'configured' else 'bound_implementation' if ref.get('run_bound') else 'current_reference_only',
                          'role': ref.get('role') or 'Fachlicher Codebeleg',
                          'purpose': ref.get('purpose') or node['what']})
    return _unique(items)


def build_walkthrough(pipeline, steps):
    """Every original step is represented; no unsupported cases are created."""
    chapters = []
    for number, (id, title, why, chain, node_ids) in enumerate(CHAPTERS, 1):
        chapters.append({'id': id, 'number': number, 'title': title, 'why': why,
                         'chain': chain, 'science_nodes': list(node_ids), 'parts': [],
                         'inputs': [], 'scripts': [], 'outputs': [], 'source_material': [],
                         'evidence': [], 'limits': [], 'context_hash': pipeline['context_hash']})
    by_id = {c['id']: c for c in chapters}
    for original in steps:
        step = dict(original)
        step['source_step_id'] = original['id']
        step['title'] = re.sub(r'^\d+\s*·\s*', '', step['title'])
        id = step['id']
        destinations = []
        if id == 'raw_sources':
            for target in ('weather', 'prices', 'factors', 'inputs'):
                items = [i for i in step.get('inputs', []) if branch(i) == target]
                if not items:
                    continue
                part = {**step, 'id': target + ':raw_sources', 'inputs': items, 'outputs': items,
                        'source_material': [], 'evidence': [], 'title': 'Originalquelle und Rohdatei'}
                by_id[target]['parts'].append(part)
            for item in step.get('source_material', []):
                name = str(item.get('source_id') or item.get('path') or '')
                target = 'costs' if re.search('brandt|irena|cost|wacc', name, re.I) else 'factors'
                by_id[target]['source_material'].append(item)
            by_id['inputs']['evidence'].extend(step.get('evidence', []))
        elif id.startswith('prepare:') or id == 'preparation':
            names = {Path(s.get('path') or s.get('name') or '').name for s in step.get('scripts', [])}
            if names & {'prepare_eu_historical_data.py'}:
                for target in ('weather', 'prices'):
                    # The renewable helper belongs to the weather branch only.
                    scripts = [s for s in step['scripts'] if target == 'weather' or Path(s.get('path') or '').name != 'calculate_renewable_yield.py']
                    by_id[target]['parts'].append(_copy_part(step, target, scripts=scripts))
            elif names & {'prepare_single_site_h2_input.py'}:
                # Legacy preparation is a combined operation, explicitly kept so.
                for target in ('weather', 'prices', 'factors', 'inputs'):
                    part = _copy_part(step, target)
                    if target != 'inputs':
                        part['scripts'] = [s for s in part['scripts'] if Path(s.get('path') or '').name != 'eu_demand_profiles.py']
                    by_id[target]['parts'].append(part)
            elif names & {'prepare_electricitymaps_emission_factors.py', 'prepare_ggc_emission_factors.py'}:
                destinations = ['factors']
            else:
                destinations = ['inputs']
        elif id == 'model_input':
            destinations = ['inputs']
        elif id == 'ready_inputs':
            destinations = ['costs']
        elif id in {'preflight', 'frozen_job', 'case_runner', 'single_runner', 'optimization'}:
            destinations = ['optimization']
        elif id in {'export', 'validation'}:
            destinations = ['verification']
        elif id in {'result_loader', 'graphic_data', 'plot', 'display_export'}:
            destinations = ['diagrams']
        else:
            # A future/unknown contract remains visible, never silently omitted.
            destinations = ['verification']
        for target in destinations:
            by_id[target]['parts'].append(step)
    for chapter in chapters:
        for field in ('inputs', 'scripts', 'outputs', 'source_material', 'evidence', 'limits'):
            collected = [*chapter[field], *(value for part in chapter['parts'] for value in part.get(field, []))]
            chapter[field] = list(dict.fromkeys(collected)) if field == 'limits' else _unique(collected)
        chapter['code_evidence'] = _node_code(pipeline, chapter['science_nodes'])
        chapter['source_step_ids'] = list(dict.fromkeys(p['source_step_id'] for p in chapter['parts']))
    # The general raw gap belongs to the file audit. For weather, explicitly
    # retain the original contract's missing source instead of supplying a URL
    # for a newly acquired TMY that could not reproduce historical bytes.
    if not by_id['weather']['parts']:
        by_id['weather']['limits'].append('Für diesen Fall ist kein konkreter ursprünglicher Wetterdateipfad nachgewiesen. Ein fertiges Ertragsprofil ersetzt die damaligen Rohdaten nicht.')
    by_id['optimization']['battery_state'] = pipeline.get('battery_state')
    by_id['optimization']['scenario'] = pipeline.get('context', {}).get('scenario')
    return {'schema_version': 'h2-eight-chapters-1', 'context_hash': pipeline['context_hash'],
            'mode': pipeline['mode'], 'chapters': chapters,
            'edges': [{'source': a, 'target': b, 'meaning': m} for a, b, m in EDGES],
            'reading_order_not_execution_order': True, 'solver_calls': 0, 'read_only': True}


def overview_svg(selected='weather'):
    """A small file-flow overview, distinct from the physical plant diagram."""
    positions = {'weather': (14, 12, 235, 68), 'prices': (266, 12, 235, 68),
                 'factors': (518, 12, 235, 68), 'inputs': (14, 126, 340, 68),
                 'costs': (413, 126, 340, 68), 'optimization': (14, 244, 739, 88),
                 'verification': (14, 378, 340, 68), 'diagrams': (413, 378, 340, 68)}
    lines = {
        'weather': ['Wetterdaten', 'PV- und Windprofile'], 'prices': ['Strompreise', 'Aufbereitete Stundenpreise'],
        'factors': ['Emissionsfaktoren', 'Eigener Bewertungspfad'], 'inputs': ['H₂-Lieferprofil + Kalender', 'Gemeinsame Stundeninput-CSV'],
        'costs': ['Technik, CAPEX', 'und Finanzierung'], 'optimization': ['Kostenoptimierung · Szenario S0 / S1 / S2 / S3', 'Elektrolyse + Verdichtung · H₂-Speicher + optionale Batterie'],
        'verification': ['Export + Emissionsbewertung', 'Unabhängige Ergebnisprüfung'], 'diagrams': ['Kennzahlen + Diagramme', 'PNG / SVG / exakte CSV-Daten']}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Acht Schritte der H₂-Datei- und Berechnungspipeline" viewBox="0 0 768 460" style="width:100%;max-height:430px;font-family:Arial,sans-serif">',
           '<defs><marker id="h2arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8Z" fill="#516b78"/></marker></defs>']
    for d, dashed in [('M131 80 V103 H114 V126', False), ('M383 80 V103 H254 V126', False),
                      ('M636 80 H763 V356 H274 V378', True), ('M184 194 V244', False),
                      ('M583 194 V244', False), ('M184 332 V378', False), ('M354 412 H413', False)]:
        svg.append('<path d="'+d+'" fill="none" stroke="#516b78" stroke-width="2" marker-end="url(#h2arrow)"'+(' stroke-dasharray="6 4"' if dashed else '')+'/>')
    svg.extend(['<text x="245" y="235" font-size="12" fill="#516b78">Daten + Modellbedingungen</text>',
                '<text x="388" y="350" font-size="12" fill="#516b78">Faktoren bewerten den Netzimport</text>'])
    for number, (id, *_rest) in enumerate(CHAPTERS, 1):
        x, y, w, h = positions[id]
        color = '#087f8c' if id == selected else '#193b4b'
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{color}"/>')
        for index, text in enumerate(lines[id]):
            prefix = str(number)+' · ' if index == 0 else ''
            svg.append(f'<text x="{x+w/2}" y="{y+27+index*22}" text-anchor="middle" fill="white" font-size="{14 if index else 15}">{html.escape(prefix+text)}</text>')
    svg.append('</svg>')
    return ''.join(svg)


def plant_svg(battery_state):
    """Schematic of the already implemented plant, never numeric new physics."""
    battery = html.escape(str(battery_state or 'Batteriestatus nicht protokolliert'))
    return ('<div style="border:1px solid #90a4ae;border-radius:8px;padding:1rem;line-height:1.9">'
            '<b>Physischer Anlagenweg</b><br>PV + Wind + Netz → gemeinsamer Strombus ↔ <b>Batterie [MW / MWh]</b>'
            '<br>Strombus → Elektrolyse + Verdichtung → <b>H₂-Speicher [kg H₂]</b> → vorgegebene H₂-Lieferung'
            '<br><small>Batterie: '+battery+'. Stromspeicherung und Wasserstoffspeicherung sind verschiedene Bilanzen.</small></div>')


def readable_document(walkthrough, pipeline):
    """Portable eight-chapter explanation with real paths, no JSON dependency."""
    esc = lambda value: html.escape(str(value if value is not None else 'nicht protokolliert'))
    sections = []
    for chapter in walkthrough['chapters']:
        body = ['<h2 id="'+chapter['id']+'">'+str(chapter['number'])+' · '+esc(chapter['title'])+'</h2>',
                '<p>'+esc(chapter['why'])+'</p><p class="chain">'+esc(chapter['chain'])+'</p>']
        if chapter['id'] == 'optimization':
            body.append(plant_svg(pipeline.get('battery_state')))
        for part in chapter['parts']:
            body.append('<h3>'+esc(part['title'])+'</h3><p>'+esc(part.get('why'))+'</p><table><tr><th>Rolle</th><th>Datei / Skript / Funktion</th><th>Wozu?</th><th>Verwendung / Stand</th></tr>')
            for field, title in (('inputs', 'Eingang'), ('scripts', 'Skript'), ('outputs', 'Ausgang')):
                for item in part.get(field, []):
                    c = classify_artifact(item)
                    if c['kind'] in {'evidence', 'unknown'} and item.get('path'):
                        continue
                    parameter = c['kind'] == 'parameter' and str(item.get('path') or '').endswith('.json')
                    name = 'Parameterwerte (siehe Tabelle in Schritt 5)' if parameter else item.get('path') or item.get('name') or 'Übergabe im Arbeitsspeicher · keine eigene Datei'
                    body.append('<tr><td>'+title+'</td><td>'+esc(name)+'<br>'+esc(item.get('function') or '')+'</td><td>'+esc(item.get('purpose') or item.get('role'))+'</td><td>'+esc(item.get('binding'))+'<br>'+esc(item.get('version') or part.get('status'))+'</td></tr>')
            body.append('</table>')
            if part.get('common_call_inputs'):
                body.append('<details><summary>Vollständige Eingänge desselben gemeinsamen Skriptaufrufs</summary><ul>')
                for item in part['common_call_inputs']:
                    if classify_artifact(item)['kind'] in {'data', 'script', 'parameter'}:
                        body.append('<li>'+esc(item.get('path') or item.get('name'))+' · '+esc(item.get('role'))+'</li>')
                body.append('</ul></details>')
            for limit in part.get('limits', []):body.append('<p class="small">'+esc(limit)+'</p>')
        if chapter['id'] == 'costs':
            body.append('<h3>Tatsächlich verwendete Parameter</h3><table><tr><th>Parameter</th><th>Wert</th><th>Einheit</th><th>Herkunft / Bezug</th></tr>')
            for row in pipeline.get('parameters', []):
                body.append('<tr>'+''.join('<td>'+esc(row.get(k))+'</td>' for k in ('field', 'value', 'unit', 'source'))+'</tr>')
            body.append('</table>')
        if chapter.get('source_material'):
            body.append('<h3>Originalunterlagen / konkrete Fundstellen</h3><ul>')
            for item in chapter['source_material']:
                body.append('<li>'+esc(item.get('path'))+' · '+esc(item.get('role'))+' · '+esc((item.get('detail') or {}).get('locator'))+' · '+esc(item.get('binding'))+'</li>')
            body.append('</ul>')
        for node in pipeline.get('nodes', []):
            if node['id'] not in chapter['science_nodes']:continue
            body.append('<details><summary>'+esc(node['title'])+' · Gleichungen, Werte und Grenzen</summary><p>'+esc(node['what'])+'</p>')
            for formula in node.get('formulas', []):
                body.append('<pre>'+esc(formula.get('expression') if isinstance(formula, dict) else formula)+'</pre>')
                if isinstance(formula, dict):
                    for symbol, meaning in (formula.get('variables') or {}).items():body.append('<p>'+esc(symbol)+': '+esc(meaning)+'</p>')
            body.append('<p class="small">'+esc(node.get('formula_binding'))+' · '+esc(node.get('status'))+'</p></details>')
        requested = {r.get('id') if isinstance(r, dict) else r for n in pipeline.get('nodes', []) if n['id'] in chapter['science_nodes'] for r in n.get('source_refs', [])}
        sources = [r for r in pipeline.get('sources', {}).get('records', []) if r.get('id') in requested]
        if sources:
            body.append('<details><summary>Quellen-IDs und dokumentierte Fundstellen dieses Falls</summary>')
            for row in sources:body.append('<p>'+esc(row.get('id'))+' · '+esc(row.get('text'))+'</p>')
            body.append('<p class="small">Registerstand aus dem ausgewählten Quellenvertrag; keine neue externe Quellenprüfung.</p></details>')
        sections.append(''.join(body))
    context = ' · '.join(str(pipeline['context'].get(k) or 'nicht protokolliert') for k in ('site_id', 'profile', 'scenario', 'execution_id'))
    return ('<!doctype html><html lang="de"><meta charset="utf-8"><title>H₂-Pipeline in acht Schritten</title><style>'
            'body{font:16px/1.5 system-ui;max-width:1100px;margin:auto;padding:24px;color:#193b4b;background:#f7fafb}'
            'h2{margin-top:3rem;border-top:2px solid #087f8c;padding-top:1rem}table{width:100%;border-collapse:collapse;background:white;font-size:13px}'
            'th,td{border:1px solid #ccd8df;padding:8px;text-align:left;overflow-wrap:anywhere}pre{white-space:pre-wrap}.small{font-size:12px;color:#536b79}'
            '.chain{background:#e2f2f0;padding:12px}details{padding:10px;border:1px solid #ccd8df;margin:10px 0}</style>'
            '<h1>Die H₂-Pipeline in acht Schritten</h1><p>'+esc(context)+'</p><p>'+esc(pipeline['mode'])+' · Kontext '+esc(pipeline['context_hash'])+'</p>'
            '<p>Lesereihenfolge, keine neu ausgeführten Rechenschritte. Konfiguration und gespeicherte Ausführung bleiben getrennt. '
            'Anbieter-Rohdaten können ein anderes Originalformat besitzen; eine CSV-Leseansicht ist als Ableitung zu bezeichnen.</p>'
            +overview_svg()+''.join(sections)+'</html>').encode('utf-8')


__all__ = ['CHAPTERS', 'EDGES', 'branch', 'build_walkthrough', 'overview_svg', 'plant_svg', 'readable_document']
