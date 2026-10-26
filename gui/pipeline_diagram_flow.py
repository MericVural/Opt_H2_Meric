"""Exact saved-case -> current native GUI plot recipes; read-only and solver-free.

Charts are generated on demand by existing GUI plotting functions. They are not
claimed to be historical PNG artifacts. An explicitly attached later emissions
assessment remains a separate step; these charts deliberately show native exports.
"""
from __future__ import annotations

import ast
import inspect
import math
from pathlib import Path

import numpy as np
import pandas as pd

from .case_study_registry import contained_path, file_sha256, read_json
from . import plotting, result_loader
from .battery_plotting import battery_carbon_figure
from . import pipeline_model


TITLES = {
    'lcoh':'LCOH: Jahreskosten je geliefertem kg H₂',
    'costs':'Kostenpositionen: Beiträge zum LCOH',
    'capacities':'Optimale Leistungen und getrennte Speicherkapazitäten',
    'emissions':'Native Emissionen: betriebliche und regulatorische Teilbilanz',
    'hourly':'Stundenbetrieb: Strombus, H₂ und gespeicherte Bestände',
    'battery_carbon':'Gespeichertes Batterie-CO₂-Konto und getrenntes EE-Konto',
}
FUNCTIONS = {'lcoh':plotting.lcoh_figure,'costs':plotting.cost_components_figure,
             'capacities':plotting.capacity_figure,'emissions':plotting.emissions_figure,
             'hourly':plotting.hourly_figure,'battery_carbon':battery_carbon_figure}
CAPACITY_FIELDS = ('pv_capacity_mw','wind_capacity_mw','electrolyzer_capacity_mw',
                   'compressor_capacity_mw','h2_storage_capacity_kg')
EMISSION_FIELDS = ('operational_emission_intensity_kg_co2e_per_kg_h2',
                   'regulatory_emission_intensity_kg_co2e_per_kg_h2')
CARBON_FIELDS = ('battery_charge_mwh','battery_grid_charge_mwh','battery_discharge_mwh',
                 'battery_co2_charge_kg_co2e','battery_co2_discharge_known_kg_co2e',
                 'battery_co2_loss_known_kg_co2e','battery_co2_known_stock_kg_co2e',
                 'battery_energy_mwh','battery_grid_origin_energy_mwh',
                 'battery_unknown_origin_energy_mwh','battery_qualified_energy_mwh')


def _finite(value):
    return not isinstance(value,bool) and isinstance(value,(int,float,np.number)) and math.isfinite(float(value))


def diagram_options(pipeline):
    """Offer only diagrams supported by this saved *single* native execution."""
    if pipeline.get('mode') != 'result':
        return {}
    summary = pipeline.get('summary') or {}
    options = {}
    if _finite(summary.get('lcoh_eur_per_kg_h2')):
        options['lcoh'] = TITLES['lcoh']
    try:
        frame = pd.DataFrame([summary])
        groups = plotting.cost_components_for(frame)
        required = [c for _,_,cols,_ in groups for c in cols]
        if (all(_finite(summary.get(c)) for c in required)
                and _finite(summary.get('annual_h2_delivered_kg'))
                and summary['annual_h2_delivered_kg'] > 0
                and 'lcoh' in options):
            options['costs'] = TITLES['costs']
    except (KeyError,ValueError,TypeError):
        pass
    capacity_fields = list(CAPACITY_FIELDS)
    if 'battery_energy_capacity_mwh' in summary:
        capacity_fields += ['battery_energy_capacity_mwh','battery_power_capacity_mw']
    if all(_finite(summary.get(c)) for c in capacity_fields):
        options['capacities'] = TITLES['capacities']
    if any(_finite(summary.get(c)) for c in EMISSION_FIELDS):
        options['emissions'] = TITLES['emissions']
    directory = pipeline.get('context',{}).get('result_directory')
    if directory:
        path = Path(directory)/'hourly_operation.csv'
        if path.is_file():
            try:
                fields = set(pd.read_csv(path,nrows=0).columns)
                if set(plotting.HOURLY_FIELDS) <= fields:
                    # Existing native function delegates to the battery plot
                    # whenever a charge column exists; require its whole input.
                    battery_required = {'battery_charge_mwh','battery_discharge_mwh',
                                        'battery_energy_mwh','battery_qualified_energy_mwh'}
                    if 'battery_charge_mwh' not in fields or battery_required <= fields:
                        options['hourly'] = TITLES['hourly']
                if set(CARBON_FIELDS)|{'timestamp'} <= fields:
                    options['battery_carbon'] = TITLES['battery_carbon']
            except (OSError,ValueError,pd.errors.ParserError):
                pass
    return options


def _code(function):
    path = Path(inspect.getsourcefile(function)).resolve()
    lines, start = inspect.getsourcelines(function)
    return {'path':str(path),'function':function.__name__,'line':start,
            'end_line':start+len(lines)-1,'sha256':file_sha256(path),
            'role':'current_gui_display_code',
            'historical_chart_execution_proved':False,
            'meaning':'Diese heutige Funktion wird für die gewählte Anzeige verwendet; kein Beleg einer damals erzeugten Grafik.'}


def _symbol(root,relative,symbol):
    path = Path(root)/relative
    # During staging the current GUI module lives outside the scientific repo.
    # Resolve the actual sibling GUI source without importing it/cycling imports.
    sibling = Path(__file__).resolve().parent/Path(relative).name
    if Path(relative).parts[0] == 'gui' and sibling.is_file():
        path = sibling
    record = {'path':str(path),'function':symbol,'role':'current_gui_call_site_reference',
              'historical_chart_execution_proved':False}
    if not path.is_file():
        record['status'] = 'missing'
        return record
    record['sha256'] = file_sha256(path)
    try:
        tree = ast.parse(path.read_text(encoding='utf-8-sig'))
        node = next((n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name == symbol),None)
        if node:
            record.update(line=node.lineno,end_line=node.end_lineno)
        else:
            record['status'] = 'symbol_missing'
    except (SyntaxError,UnicodeError,OSError) as exc:
        record['status'] = str(exc)
    return record


def _artifact(path,role,expected=None):
    path = Path(path)
    actual = file_sha256(path) if path.is_file() else None
    return {'path':str(path),'role':role,'sha256':actual,'expected_sha256':expected,
            'status':'missing' if actual is None else 'matches' if expected == actual else 'mismatch' if expected else 'fingerprinted_only'}


def _directory(pipeline,root):
    if pipeline.get('mode') != 'result':
        raise ValueError('Konfigurierter Modellweg: noch kein gespeichertes Diagrammergebnis berechnet.')
    directory = contained_path(root,pipeline['context']['result_directory'],must_exist=True)
    if not directory.is_relative_to(Path(root).resolve()/'outputs_h2'):
        raise ValueError('Diagramme benötigen einen nativen Ergebnisordner in outputs_h2.')
    for name in ('summary.csv','run_metadata.json'):
        if not (directory/name).is_file():
            raise ValueError('Nativer Diagrammbeleg fehlt: '+str(directory/name))
    # A changed artifact must never be silently combined with an old selection.
    expected_meta = pipeline['context'].get('metadata_sha256')
    if expected_meta and file_sha256(directory/'run_metadata.json') != expected_meta:
        raise ValueError('Laufmetadaten haben sich seit der Pipeline-Auswahl geändert; Auswahl neu laden.')
    for evidence in pipeline.get('evidence',[]):
        if evidence.get('path') and evidence.get('sha256'):
            candidate = Path(evidence['path'])
            if candidate.parent.resolve() == directory and candidate.name in {'summary.csv','run_metadata.json','hourly_operation.csv','validated_input.csv'}:
                if not candidate.is_file() or file_sha256(candidate) != evidence['sha256']:
                    raise ValueError('Nativer Dateibeleg hat sich seit der Auswahl geändert: '+str(candidate))
    return directory


def _same(value,other):
    if value is None or (isinstance(value,float) and math.isnan(value)):
        return other is None or (isinstance(other,float) and math.isnan(other))
    if _finite(value) and _finite(other):
        return math.isclose(float(value),float(other),rel_tol=1e-12,abs_tol=1e-10)
    return value == other


def _load(pipeline,root,chart_id):
    directory = _directory(pipeline,root)
    if chart_id not in diagram_options(pipeline):
        raise ValueError('Dieses Diagramm wird durch die ausgewählte native Ausführung nicht unterstützt: '+str(chart_id))
    wants_hourly = chart_id in {'hourly','battery_carbon'}
    bundle = result_loader.load_result_directory(directory,root,include_hourly=wants_hourly,emission_context=None)
    if len(bundle.summary) != 1 or set(bundle.hourly) and len(bundle.hourly) != 1:
        raise ValueError('Diagrammweg erwartet genau einen gespeicherten Lauf; kein Szenarien-/Ausführungsgemisch.')
    row = bundle.summary.iloc[0]
    if Path(str(row['__result_directory'])).resolve() != directory:
        raise ValueError('Der native Loader verweist auf einen anderen Ergebnisordner.')
    for field,value in pipeline.get('summary',{}).items():
        if field not in row or not _same(value,row[field]):
            raise ValueError('Diagramm und Pipeline verwenden unterschiedliche native Werte: '+field)
    current = read_json(directory/'run_metadata.json')
    if current != pipeline.get('metadata'):
        raise ValueError('Diagramm und Pipeline verwenden unterschiedliche Laufmetadaten.')
    scenario = str(current.get('scenario'))
    if str(row.get('scenario')) != scenario:
        raise ValueError('Szenario im Diagramm widerspricht den ausgewählten Metadaten.')
    frame = bundle.summary.copy(deep=True)
    # Labels come from this selected case, never from a registry/D0 default.
    context = pipeline['context']
    native_site = current.get('input',{}).get('eu_site_configuration') or {}
    for field,value in {'site_id':context.get('site_id') or native_site.get('site_id'),
                        'profile':context.get('profile') or current.get('input',{}).get('demand_profile'),
                        'study_id':context.get('study_id')}.items():
        if value is not None and field not in frame:
            frame[field] = value
    battery = current.get('battery') or {}
    basis = battery.get('provenance',{}).get('status')
    if basis:
        frame['battery_cost_basis_status'] = basis
    bundle.summary = frame
    return directory,bundle


def _time_window(bundle,*,start,hours,timezone):
    if isinstance(hours,bool) or not isinstance(hours,int) or not 1 <= hours <= 8784:
        raise ValueError('Stundenausschnitt muss 1 bis 8784 gespeicherte Stunden umfassen.')
    if isinstance(start,bool) or not isinstance(start,int) or start < 0:
        raise ValueError('start ist der nichtnegative Index der ersten gespeicherten Stunde.')
    h = next(iter(bundle.hourly.values()))
    if start >= len(h):
        raise ValueError('Beginn liegt außerhalb der gespeicherten Stundenreihe.')
    stamp = pd.to_datetime(h.timestamp.iloc[start],utc=True,errors='raise')
    return plotting.hourly_frame(bundle,start=stamp,hours=hours,timezone=timezone)


def _prepare(pipeline,root,chart_id,*,start,hours,timezone):
    directory,bundle = _load(pipeline,root,chart_id)
    frame = (_time_window(bundle,start=start,hours=hours,timezone=timezone)
             if chart_id in {'hourly','battery_carbon'} else bundle.summary.copy(deep=True))
    frame['__pipeline_context_hash'] = pipeline['context_hash']
    frame['__pipeline_source_result_directory'] = str(directory)
    frame['__pipeline_summary_sha256'] = file_sha256(directory/'summary.csv')
    frame['__pipeline_chart_id'] = chart_id
    frame['__pipeline_result_basis'] = 'native_saved_export_no_current_emission_revaluation'
    calculations = []
    def calculation(id,title,value,unit,how,fields,**extra):
        calculations.append({'id':id,'title':title,'value':pipeline_model.clean(value),'unit':unit,
                             'how':how,'fields':list(fields),'origin':'display_arithmetic_from_this_native_export',**extra})
    row = bundle.summary.iloc[0]
    q = row.get('annual_h2_delivered_kg')
    if chart_id in {'lcoh','costs'}:
        calculation('delivered','Gelieferte H₂-Jahresmenge',q,'kg H₂/a',
                    'Gespeicherten Liefernenner übernehmen; nicht Produktion vor Verdichtungsverlust verwenden.',['annual_h2_delivered_kg'])
        calculation('annual_cost','Annualisierte Gesamtkosten',row.get('objective_eur_per_year'),'EUR/a (Geldbasis laut Lauf)',
                    'Native Zielfunktionskosten aus summary.csv; kein neuer Solverlauf.',['objective_eur_per_year'])
        calculation('lcoh','Im Balken angezeigter nativer LCOH',row['lcoh_eur_per_kg_h2'],'EUR/kg gelieferter H₂',
                    'Plot übernimmt lcoh_eur_per_kg_h2. Bei vorhandenem positiven Q: Jahreskosten / jährlich gelieferter H₂.',
                    ['objective_eur_per_year','annual_h2_delivered_kg','lcoh_eur_per_kg_h2'],
                    recalculated=(float(row.objective_eur_per_year)/float(q) if _finite(q) and q > 0 and _finite(row.get('objective_eur_per_year')) else None))
    if chart_id == 'costs':
        for group,label,columns,_ in plotting.cost_components_for(frame):
            annual = float(frame[list(columns)].sum(axis=1).iloc[0])
            value = annual/float(q)
            frame['__plot_cost_'+group+'_eur_per_kg_h2'] = value
            calculation('cost_'+group,label,value,'EUR/kg gelieferter H₂',
                        'Summe der genannten gespeicherten Jahreskostenpositionen / annual_h2_delivered_kg. Positive und negative Beiträge separat ab null stapeln.',columns,
                        annual_cost_eur_per_year=annual,denominator_kg_h2_per_year=float(q))
    elif chart_id == 'capacities':
        for field in CAPACITY_FIELDS:
            if field == 'h2_storage_capacity_kg':
                frame['__plot_h2_storage_capacity_t'] = frame[field]/1000
                calculation(field,'Nutzbarer H₂-Speicher',float(row[field])/1000,'t H₂',
                            'Gespeicherte nutzbare kg-Kapazität / 1000 kg/t; eigener Speicher-Teilplot.',[field],original_value=float(row[field]),original_unit='kg H₂')
            else:
                calculation(field,plotting.METRICS.get(field,field),row[field],'MW','Native optimale Leistung unverändert im Leistungs-Teilplot.',[field])
        for field,unit in [('battery_power_capacity_mw','MW'),('battery_energy_capacity_mwh','MWh nominale Kapazität')]:
            if field in row:
                calculation(field,plotting.METRICS.get(field,field),row[field],unit,
                            'Native Batterieoption/-auslegung; 0 bleibt optimale Nullgröße, wenn dieser Status im Lauf belegt ist.',[field])
    elif chart_id == 'emissions':
        for field,label,annual in [(EMISSION_FIELDS[0],'Betrieblicher Netzstrombeitrag','annual_grid_emissions_kg_co2e'),
                                    (EMISSION_FIELDS[1],'Regulatorischer elektrischer Teilbeitrag','annual_regulatory_emissions_kg_co2e')]:
            value = row.get(field)
            calculation(field,label,value,'kg CO₂e/kg gelieferter H₂',
                        'Native Kennzahl unverändert; eigener Teilplot. Fehlend bleibt nicht bewertet, niemals null.',[field,annual,'annual_h2_delivered_kg'],
                        annual_emissions_kg_co2e=pipeline_model.clean(row.get(annual)),
                        recalculated=float(row[annual])/float(q) if _finite(row.get(annual)) and _finite(q) and q > 0 else None)
        reference = 'red_iii_maximum_product_intensity_kg_co2e_per_kg_h2'
        if reference in row:
            calculation(reference,'Native THG-Referenz für das Gesamtprodukt',row[reference],'kg CO₂e/kg H₂',
                        'Nur native kg/kg-Referenz auf regulatorischer Achse; keine aus g/MJ erfundene Umrechnung und kein vollständiger Konformitätsnachweis.',[reference])
    elif chart_id in {'hourly','battery_carbon'}:
        calculation('selected_rows','Angezeigte gespeicherte Intervalle',len(frame),'h',
                    'Eine zusammenhängende Auswahl ab gespeichertem UTC-Stundenindex; Auswahlmetadaten stehen in jeder CSV-Zeile.',
                    ['timestamp','selection_actual_start_utc','selection_actual_end_utc','selection_hours'],
                    start_index=start,requested_hours=hours,actual_start_utc=frame.selection_actual_start_utc.iloc[0],
                    actual_end_utc=frame.selection_actual_end_utc.iloc[0],timezone=timezone)
        columns = list(CARBON_FIELDS) if chart_id == 'battery_carbon' else list(plotting.HOURLY_FIELDS[1:])
        if chart_id == 'hourly':
            for field in ('h2_production_kg','h2_demand_kg','h2_storage_level_kg'):
                frame['__plot_'+field.removesuffix('_kg')+'_t'] = frame[field]/1000
            columns += [c for c in ('battery_charge_mwh','battery_discharge_mwh','battery_energy_mwh','battery_qualified_energy_mwh') if c in frame]
        for field in columns:
            values = pd.to_numeric(frame[field],errors='raise')
            if not np.isfinite(values.to_numpy(float)).all():
                raise ValueError('Die native Diagrammreihe ist nicht vollständig: '+field)
            is_stock = field in {'h2_storage_level_kg','battery_energy_mwh','battery_qualified_energy_mwh',
                                 'battery_grid_origin_energy_mwh','battery_unknown_origin_energy_mwh','battery_co2_known_stock_kg_co2e'}
            divisor = 1000 if chart_id == 'hourly' and field.startswith('h2_') else 1
            unit = 't H₂ (Bestand am Stundenende)' if divisor == 1000 and is_stock else 't H₂/Intervall' if divisor == 1000 else pipeline_model.unit_for(field)
            calculation(field,field,{'first':float(values.iloc[0])/divisor,'last':float(values.iloc[-1])/divisor,
                                    'min':float(values.min())/divisor,'max':float(values.max())/divisor},unit,
                        ('Bestände am Stundenende t+1h; gespeicherte Werte übernehmen, kein Konto am Ansichtsanfang zurücksetzen.' if is_stock else
                         'Gespeicherte Intervallmenge als Treppenfunktion vom Intervallanfang t bis t+1h.')+
                        (' Plot teilt kg durch 1000 kg/t.' if divisor == 1000 else ''),[field],
                        interval_sum=None if is_stock else float(values.sum())/divisor,
                        full_history_account_preserved=chart_id == 'battery_carbon')
    frame.attrs.update(operation='native_saved_case_to_existing_gui_plot',
                       note='Unveränderter nativer Ergebnisweg; kein Solver und keine aktuelle Emissionsneubewertung.',
                       pipeline_context_hash=pipeline['context_hash'])
    return directory,bundle,frame,calculations


def _scripts(root,chart_id,*,battery_hourly=False):
    functions = [result_loader.load_result_directory,result_loader._scenario_ids,result_loader._result_paths,_prepare]
    if chart_id in {'hourly','battery_carbon'}:
        functions += [_time_window,plotting.hourly_frame]
    if chart_id == 'costs':
        functions += [plotting.cost_components_for]
    functions += [FUNCTIONS[chart_id]]
    if chart_id == 'hourly' and battery_hourly:
        from .battery_plotting import battery_operation_figure
        functions += [battery_operation_figure]
    return [_code(f) for f in functions]


def build_diagram_flow(pipeline,root,chart_id,*,start=0,hours=48,timezone='UTC'):
    """Describe exact files and transformations without rendering/solving/writing."""
    if pipeline.get('mode') != 'result':
        return {'schema_version':'h2-diagram-flow-1','status':'not_computed','chart_id':chart_id,
                'context_hash':pipeline.get('context_hash'),'steps':[],'calculations':[],
                'reason':'Konfigurierter Modellweg: kein gespeichertes Ergebnis und daher kein Ergebnisdiagramm.',
                'output_artifact':{'kind':'not_computed','existing_native_png_claimed':False}}
    directory,bundle,data,calculations = _prepare(pipeline,root,chart_id,start=start,hours=hours,timezone=timezone)
    scripts = _scripts(root,chart_id,battery_hourly='battery_charge_mwh' in data)
    names = ['summary.csv','run_metadata.json']+(['hourly_operation.csv'] if chart_id in {'hourly','battery_carbon'} else [])
    if (directory/'validated_input.csv').is_file():
        names.append('validated_input.csv')
    artifacts = [_artifact(directory/name,'Nativer ausgewählter Diagrammbeleg') for name in names]
    upstream = [e for e in pipeline.get('evidence',[]) if e.get('path') and e['path'] not in {a['path'] for a in artifacts}]
    runner_refs = [c for node in pipeline.get('nodes',[]) if node.get('id') in {'runners','solver','export'} for c in node.get('code',[])]
    steps = [
        {'id':'selected_execution','title':'1 · Genau diesen gespeicherten Lauf auswählen',
         'why':'Fall, Profil, Szenario, Variante und Wiederholung dürfen in der Grafik nicht vermischt werden.',
         'inputs':upstream,'scripts':runner_refs,
         'outputs':[{'kind':'selected_native_result_directory','path':str(directory),
                     'execution_id':pipeline['context'].get('execution_id'),'context_hash':pipeline['context_hash']}],
         'meaning':'Vorgelagerte Runner-/Solververweise stammen aus der ausgewählten Pipeline. Heutiger Referenzcode wird dabei nicht als historischer Laufcode behauptet.'},
        {'id':'native_export','title':'2 · Native Ergebnisdateien lesen',
         'why':'summary.csv enthält Jahreskosten, Mengen, Kapazitäten und Kennzahlen; hourly_operation.csv den gespeicherten Betrieb. run_metadata.json erklärt den Lauf.',
         'inputs':artifacts,'scripts':[scripts[0]],
         'outputs':[{'kind':'ResultBundle','binding':'in_memory_not_a_file','role':'Vom vorhandenen Loader gelesener nativer Ergebnisfall','rows':len(bundle.summary),'scenario_id':str(bundle.summary.scenario_id.iloc[0]),
                     'emission_context':None}],
         'meaning':'gui/result_loader.py:load_result_directory(..., emission_context=None) liest nur den einzelnen nativen Ordner; keine Registry-Neubewertung.'},
        {'id':'bind_rows','title':'3 · Fallidentität und ausgewählte Dateifassung prüfen',
         'why':'Szenarioetiketten werden zugeordnet; die Tabelle muss genau einen zum Ordner und zur Pipeline passenden Lauf enthalten.',
         'inputs':artifacts,'scripts':scripts[1:3],
         'outputs':[{'kind':'bound_native_table','binding':'in_memory_not_a_file','role':'Eindeutig an die Pipeline-Auswahl gebundene native Ergebnistabelle','rows':len(bundle.summary),'result_directory':str(directory),
                     'case_context_hash':pipeline['context_hash']}],
         'meaning':'Metadatenhash, vorhandene Pipeline-Dateihashes und jedes native Summary-Feld werden abgeglichen. Änderungen verlangen eine neue Auswahl.'},
        {'id':'graphic_data','title':'Genau die Grafikdaten auswählen und Einheiten umrechnen',
         'why':'Der Balken oder Zeitverlauf muss durch gespeicherte Werte, richtige Nenner und eine explizite Auswahl nachvollziehbar sein.',
         'inputs':artifacts,'scripts':[s for s in scripts if s['function'] in {'_prepare','_time_window','hourly_frame','cost_components_for'}],
         'calculations':calculations,
         'outputs':[{'kind':'in_memory_plot_dataframe','binding':'in_memory_not_a_file','role':'Ausgewählte Grafikdatentabelle im Arbeitsspeicher','rows':len(data),'columns':list(data.columns),
                     'time_window':{'start_index':start,'hours_requested':hours,'timezone':timezone} if chart_id in {'hourly','battery_carbon'} else None}],
         'meaning':'Nur dargestellte Einheitenumrechnung/Selektion; keine zweite Optimierung. Fehlende Zahlen werden nicht durch Null oder Standards ersetzt.'},
        {'id':'plot','title':'Vorhandene GUI-Zeichenfunktion ausführen',
         'why':'Dieselbe vorhandene Matplotlib-Funktion zeichnet die aus genau diesem Lauf vorbereiteten Daten.',
         'inputs':[{'kind':'in_memory_plot_dataframe','binding':'in_memory_not_a_file','role':'Genau an die vorhandene Zeichenfunktion übergebene Grafikdatentabelle','rows':len(data)}],
         'scripts':[s for s in scripts if s['function'] in {FUNCTIONS[chart_id].__name__,'battery_operation_figure'}],
         'outputs':[{'kind':'matplotlib_figure','binding':'in_memory_not_a_file','role':'Aktuell erzeugte Matplotlib-Grafik im Arbeitsspeicher','title':TITLES[chart_id],
                     'created':'on_demand_in_current_gui','historical_png_proved':False}],
         'meaning':'Aktuelle GUI-Zeichenfunktion und Hash sind Anzeigeprovenienz; sie beweisen keine historisch vorhandene Grafikdatei.'},
        {'id':'display_export','title':'Grafik anzeigen und dieselben Daten exportieren',
         'why':'GUI, CSV und PNG/SVG sollen dieselbe Auswahl und Kontext-ID tragen.',
         'inputs':[{'kind':'matplotlib_figure','binding':'in_memory_not_a_file','role':'Die aktuell erzeugte Figure'},
                   {'kind':'exact_plot_dataframe','binding':'in_memory_not_a_file','role':'Exakte Grafikdatentabelle für den CSV-Download','rows':len(data)}],
         'scripts':[_symbol(root,'gui/pipeline_file_view.py','render'),_code(render_diagram)],
         'outputs':[{'kind':'gui_on_demand_chart','binding':'in_memory_not_a_file','role':'Im Pipeline-Endschritt angezeigte Grafik','existing_native_png_claimed':False},
                    {'kind':'on_demand_download','binding':'in_memory_not_a_file','role':'Beim Download serialisierte PNG-/SVG-/CSV-Daten','formats':['PNG','SVG','CSV'],
                     'path':None,'context_hash':pipeline['context_hash']}],
         'meaning':'pipeline_file_view.render zeigt die Figure und bietet st.download_button mit figure.savefig-Serialisierung für PNG/SVG und derselben Grafikdatentabelle für CSV an. Kein Aufruf von app.remember_figure und keine alte PNG-Datei unterstellt.'},
    ]
    assessment = pipeline.get('display_assessment')
    notice = ('Diese Grafik zeigt ausschließlich die unveränderten nativen Ergebniswerte. '
              'Eine zusätzlich gewählte heutige Emissionsneubewertung ist ein eigener Schritt und fließt hier nicht ein.'
              if assessment else 'Diese Grafik zeigt die unveränderten nativen Ergebniswerte der ausgewählten Ausführung.')
    return pipeline_model.clean({'schema_version':'h2-diagram-flow-1','status':'ready','chart_id':chart_id,
        'title':TITLES[chart_id],'context_hash':pipeline['context_hash'],'context':pipeline['context'],
        'diagram_context_hash':pipeline_model.digest({'case':pipeline['context_hash'],'chart':chart_id,
            'start':start if chart_id in {'hourly','battery_carbon'} else None,
            'hours':hours if chart_id in {'hourly','battery_carbon'} else None,'timezone':timezone,
            'files':artifacts,'scripts':scripts}),
        'result_basis':'native_saved_export','display_assessment_used':False,
        'display_assessment_notice':notice,'year_roles':pipeline.get('year_roles',[]),
        'steps':steps,'calculations':calculations,'artifacts':artifacts,'scripts':scripts,
        'graphics_data_schema':{'rows':len(data),'columns':list(data.columns)},
        'output_artifact':{'kind':'gui_on_demand_chart','binding':'in_memory_not_a_file','role':'Aktuell aus dem nativen Ergebnis gezeichnete GUI-Grafik','existing_native_png_claimed':False,
                           'stored_path':None,'download_formats':['PNG','SVG','CSV']},
        'limits':['Die native historische Optimierung bleibt unverändert. Zeichnen und Exportieren starten keinen Solver.',
                  'Betrieblicher Netzstrombeitrag und regulatorische elektrische Teilbilanz sind keine vollständige H₂-LCA oder RFNBO-Zertifizierung.',
                  'Kosten-Geldbasis und vorläufig gemischte Batteriepreisstände bleiben aus dem ausgewählten Vertrag erkennbar.',
                  'Stundenmengen gelten vom Intervallanfang; Bestände am Stundenende. Ein Ausschnitt besitzt keine Jahresrepräsentativität.']})


def render_diagram(pipeline,root,chart_id,*,start=0,hours=48,timezone='UTC'):
    """Return current native Matplotlib figure and its exact graphics DataFrame."""
    _,_,data,_ = _prepare(pipeline,root,chart_id,start=start,hours=hours,timezone=timezone)
    function = FUNCTIONS[chart_id]
    title = TITLES[chart_id]+' · '+str(pipeline['context'].get('scenario') or '')
    figure = function(data,timezone=timezone,title=title) if chart_id in {'hourly','battery_carbon'} else function(data,title=title)
    # Some current plotting functions attach an exact transformed plot table.
    # Prefer it over any independently reconstructed representation.
    attached = getattr(figure,'_h2_plot_data',None)
    graphics_data = attached.copy(deep=True) if isinstance(attached,pd.DataFrame) else data.copy(deep=True)
    graphics_data.attrs.update(data.attrs)
    graphics_data.attrs['exact_data_origin'] = ('figure._h2_plot_data' if isinstance(attached,pd.DataFrame)
                                                else 'exact_frame_passed_to_existing_native_plot_function')
    return figure,graphics_data


__all__ = ['diagram_options','build_diagram_flow','render_diagram']
