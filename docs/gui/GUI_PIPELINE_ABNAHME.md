# Interaktive wissenschaftliche Pipeline – Implementierung und Abnahme

Stand: 21.10.2026. Auftrag: vorhandene Fälle und Ergebnisse erklären. Keine neuen wissenschaftlichen Annahmen, keine Jahres- oder Sensitivitätsoptimierung, keine Änderungen am Modellkern, den Originalinputs, Rohdaten oder historischen Exporten. Das ursprüngliche Ammoniakrepository wurde nicht verändert.

## Bedienung und Umfang

In **Analyse** und **Quellen** öffnet der Schalter **Interaktive wissenschaftliche Pipeline** die neue Ansicht. Die fünf bisherigen Arbeitsbereiche bleiben erhalten. Unter „Daten, Quellen & Modellprüfung“ kann der Rechenweg einer konkreten Ergebnisablage direkt geöffnet werden.

**Konfigurierter Modellweg** liest die ausgewählte registrierte Standort-/Profilkonfiguration und die nativen Konfigurationsdataclasses. Batterie an/aus und vorgesehener Solver werden ausdrücklich als Konfiguration gezeigt. Keine Ergebniswerte und kein Solverstart. **Tatsächlich ausgeführter Ergebnisweg** liest genau eine physische Ergebnisablage. Profil, Szenario, Sensitivitätsparameter, Variante und konkrete Ausführung werden separat gewählt; identische Standortnamen bzw. Kosten führen nicht zur Vermischung mehrerer Läufe.

25 anklickbare Schritte decken Quellen, Rohdaten, Kalender, Wetterprofile, Preise, Nachfrage, getrennte Emissionsfaktoren, Modellinput, Technik, Finanzierung, Vorprüfung, eingefrorenen Auftrag, Runner, Strom- und H₂-Bilanz, Batterie, Herkunftskonto, Zielfunktion, Solver, Export, beide Emissionsbewertungen, Batterie-CO₂-Konto und unabhängige Prüfung/Kennzahlen ab. Die Übersicht verwendet kurze Beschriftungen; die vollständigen fachlichen Titel stehen in den Details. Auch der integrierte PNG-Export trägt Standort, Profil, Szenario, Ausführung und Kontextkennung als Grafiktitel. Kanten unterscheiden Datenübernahme, Umrechnung, Bilanzbeziehung, Restriktion und Ergebnisableitung. Die Tastaturauswahl öffnet dieselben Details wie ein Grafikklick. Inaktive Zweige erscheinen grau, unbelegte historische Zweige ocker und wiederverwendete Eingaben blau; konfigurierte, inaktive und unbelegte Kanten sind gestrichelt. Eine berücksichtigte optimale Nullbatterie bleibt ein aktiver Modellzweig. Das optionale Batterie-EE-Konto wird bei deaktivierter Batterie als inaktiv und bei fehlendem historischem Batterievertrag als unbelegt gezeigt. Die allgemeine S1/S2-Mengenrestriktion bleibt davon unabhängig als eigene Verbindung von der Strombilanz zur Zielfunktion erhalten.

Die Details erklären zunächst Was/Warum/Einfluss und enthalten danach Werte mit Einheiten, Metadaten, Formeln mit Variablen, tatsächliche oder ausdrücklich nur heutige Codebelege, Quellenregister-Fundstellen, Dateihashes, Prüfstatus und Grenzen. Die Komponenten-Kostenkette erhält Energie-/Leistungskosten der Batterie getrennt. Originalquelle, gespeicherter Modellwert, eigene Umrechnung und genehmigte Annahme werden nicht gleichgesetzt. Unbelegte vorgelagerte Originalwerte werden nicht ergänzt.

Optional lassen sich die gespeicherten Stundenreihen, getrennte Bilanzdiagramme und ein konkreter Stundenausschnitt öffnen. Kostenpositionssumme, LCOH-Nenner und betriebliches Stundenprodukt werden aus den Exporten nachgerechnet. Dies ist eine lesende Erläuterungsrechnung, kein neuer unabhängiger Validatorlauf. JSON und ZIP der Pipeline sowie CSV des sichtbaren Stundenausschnitts tragen denselben Kontext. Der ZIP enthält Knoten, Kanten, Parameter und Dateibelege; die konkreten Originalbelege sind zusätzlich einzeln herunterladbar.

## Vollständiges Inventar zum Abnahmezeitpunkt

Das Inventar wird lesend aus Registry, Konfigurationspaketen, physischen Laufmetadaten, GUI-Plänen und Bewertungsberichten aufgebaut. Es erzeugt kein kartesisches Produkt und extrahiert keine gelöschten Archive.

| Bestand | Tatsächlich gefunden |
|---|---:|
| Registrierte Standort-/Profilbindungen | 7: Hamburg D0/D1/D2, Huelva D0/D1/D2, Namibia D0 |
| Produktive GUI-Aufträge | 5 |
| Native GUI-Ergebnisfälle | 20: Hamburg D0/D1 und Huelva D0, jeweils vorhandene S0–S3 |
| Registrierte Namibia-Basis-/OAT-Exporte | 51 |
| Zusätzliche historische Entwicklungsablagen | 16 |
| Software-Prüfablagen, nicht wissenschaftlich auswählbar | 26 |
| Physische Laufmetadateien insgesamt | 113 |
| Wissenschaftlich zugeordnete auswählbare physische Ablagen | 87 |
| Vom alten Übergabemanifest deklarierte, heute fehlende/retirierte native Metadateien | 228 |

Der Bestand umfasst SciPy/HiGHS-LP, SciPy/HiGHS-MILP und einen tatsächlich gespeicherten historischen Gurobi-168h-Fall. „auto“ bleibt eine konfigurierte Ausführungsoption; es wird nicht als tatsächlich verwendeter Solver ausgegeben, wenn die Metadaten einen konkreten Backendnamen nennen. Kurze historische Entwicklungsfälle behalten ihre Periodenannualisierung; sie werden nicht als historische Jahresläufe bezeichnet.

Die EU-Registry hat nach dem dokumentierten Reset leere historische Ergebnis-/Sensitivitätsreferenzen. Alte Manifestzeilen und Dokumenttabellen sind keine noch vorhandenen aktiven Ergebnisse. D2 ist aktuell konfiguriert, besitzt nach dem Reset aber keinen produktiven GUI-Jahreslauf im vorgefundenen Bestand. Fehlende EU-Sensitivitäten werden nicht aus alten Dokumenttabellen rekonstruiert. Historische unregistrierte Ablagen sind nur über den ausdrücklich gewählten zusätzlichen Bestand anwählbar. Die 26 Software-Prüfablagen bleiben im Inventar sichtbar und nicht als wissenschaftliche Ausführung auswählbar.

Alle vier realen Szenarien des Auftrags `20261021_150949UTC_d7d524aa896a` behalten aktivierte Batterie, Nullkapazität/-leistung, Nullflüsse, optimalen Status und gemeldete Lücke 0. Angezeigt wird **„Batterie als Option berücksichtigt, optimale Größe null“**. Fehlende Batterie-Felder eines alten Schemas werden als historisch nicht protokolliert ausgewiesen; daraus wird keine heutige Standardkonfiguration abgeleitet. Ein empirischer Batterie-Grenzpreis wurde nicht bestimmt.

## Tatsächliche Schnittstellen und Bindungsregeln

`gui/pipeline_inventory.py` inventarisiert, `gui/pipeline_provenance.py` bindet den konkreten Lauf, `gui/pipeline_model.py` bildet die lesende Darstellung, `gui/pipeline_catalog.json` enthält den fachlichen Erklärungskatalog, `gui/pipeline_view.py` die Oberfläche. `gui/research_workspace.py` integriert sie in die vorhandenen Bereiche. Es gibt keine zweite Optimierungsimplementierung und keine importierten eingefrorenen Pythonmodule.

Der normale GUI-Weg verwendet `model_adapter → Vorprüfung → jobs → run_h2_sensitivity.py → run_single_site_h2.py → opt_hydrogen_functions.py → Exporte → unabhängigen Validator → result_loader → GUI`. Der Sensitivitätsrunner ruft den Einzelrunner direkt auf; `run_h2_scenarios.py` ist ein eigener nativer Szenarienpfad und wird nicht zusätzlich in jeden GUI-Auftrag hineingezeichnet. Wetterbeschaffung und vorgelagerte Inputaufbereitung werden für den GUI-Lauf wiederverwendet.

Für GUI-Fälle müssen Planhash, genau eine passende Teilausführung, eingefrorene Code-/Input-/Sidecar-/Design-/Falltabellenbelege und gespeicherter CLI-Aufruf zusammenpassen. Veränderte Originalpfade ersetzen keine intakte eingefrorene Kopie. Bei fehlender oder widersprüchlicher Bindung bleibt der Befund offen bzw. fehlerhaft. Einzelne `run_metadata.json` enthalten häufig Paketversionen, aber keinen Modellcodehash. Ein Hash der Paketversionsliste wird nicht als Modellcodeversion ausgegeben.

Historische Namibia-Läufe werden aus ihren eigenen Parametern und Inputs erklärt. Ein benachbarter beschreibender Sidecar darf nur mit ausdrücklich passendem Inputhash verknüpft werden und erhält dann den Hinweis, dass seine frühere Verwendung/Fassung nicht im Einzelrunner protokolliert ist. Heutige D0-Metadaten, aktuelle Standortjahre und heutige Finanzierung werden nicht als historische Laufgrundlage eingesetzt. Erläuterungsformeln werden auf Knotenebene nur dann an die geprüfte Referenzversion gebunden, wenn die zugehörigen verfügbaren Codebelege passen; andernfalls bleiben sie ausdrücklich Referenzerklärungen neben dem tatsächlichen historischen Code.

Eine wählbare zusätzliche aktuelle GUI-Direct-Neubewertung bleibt ein eigener Schritt auf demselben gespeicherten Dispatch. Native Summary, Kosten, Parameter und ursprüngliche Bewertung werden nicht überschrieben. Fachliche Grundlagen und Entscheidungen zu Emissionen bleiben ausschließlich in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md).

Dateiintegrität, Originalquellenprüfung, technische Implementierung, tatsächliche Verwendung, gespeicherter Ausführungsstatus, Solverstatus, gespeicherte unabhängige Prüfung und wissenschaftliche Grenzen sind separate Statusdimensionen. Ein alter `running`-Status beweist keine aktive Prozessausführung. Der neue Bereich ist kein zweiter Prozessmonitor. Der vorhandene Validatorbericht bleibt ein gespeicherter Bericht mit seiner ursprünglichen Bindung; das Anzeigen führt ihn nicht erneut aus.

## Tatsächlich ausgeführte Prüfungen

Die Originalnachweise liegen unter `docs/literatur/materialien/pipeline_gui_20261021/`.

Der abschließende Testaufruf verwendet den installierten Code mit `PYTHONPATH=C:\Forschungsarbeit\Opt_H2_Meric-h2` und die GUI-Pythonumgebung:

```powershell
& 'C:\Forschungsarbeit\Opt_H2_Meric-h2\.venv-gui\Scripts\python.exe' -B -m pytest 'C:\Forschungsarbeit\Opt_H2_Meric-h2\tests\test_pipeline_inventory.py' 'C:\Forschungsarbeit\Opt_H2_Meric-h2\tests\test_pipeline_provenance.py' 'C:\Forschungsarbeit\Opt_H2_Meric-h2\tests\test_pipeline_model.py' -q -p no:cacheprovider --basetemp='pipeline_work/pt_final5' --junitxml='pipeline_work/qa/installed_pipeline_tests.xml'
```

Arbeitsverzeichnis war der Chat-Arbeitsordner; die relativen QA-Ausgaben lagen dort. Der installierte abschließende Lauf bestand 75 Tests ohne Fehler oder Auslassung (48,91 s); das JUnit-Ergebnis dokumentiert die einzelnen Prüfungen. Die Tests kombinieren reale Projektdaten mit ausdrücklich als Softwarefixtures bezeichneten kleinen Fehler-/Vertragsfällen; diese Fixtures sind keine wissenschaftlichen Ergebnisse. Modell-/Runner-/Solverimporte und Subprozessstarts sind in den Modell-Darstellungstests gesperrt.

Reale inhaltliche Abnahme: zwölf vorhandene EU-Konfigurationen (beide Standorte, D0/D1/D2, Batterie an/aus), Namibia konfiguriert und gespeichert, vier reale 8.784-h-Nullbatteriefälle mit Stundenprodukt/Kostensumme/LCOH, 20 GUI-Provenienzbindungen und vier zusätzliche Namibia-/Gurobi-/HiGHS-/Sensitivitätsablagen. Zusätzlich wurde der bestehende explizite Neubewertungsweg an Hamburg und Huelva lesend ausgeführt und die unveränderten nativen Dateihashes geprüft.

Streamlit-AppTest prüfte Huelva D2→gespeicherten D0, Namibia-Wind-CAPEX-OAT mit eigener Basis und LCOH-Delta, Gurobi-168h, einen 24-h-Ausschnitt ab Stunde 24 und die tatsächlichen In-Memory-CSV-/JSON-/ZIP-Downloadpayloads. Ein weiterer Voll-App-Test prüfte Konfiguration, Ergebnisweg, Batterieknoten und direkten Einstieg aus den Ergebnisdetails. Der erste eingeschränkte AppTest konnte unter Windows seinen lokalen internen Socket nicht anlegen; die Prüfung mit erlaubten internen Sockets lief erfolgreich. Dieser Umgebungsfehler ist keine bestandene GUI-Prüfung.

Die Browserabnahme an `http://127.0.0.1:8510/` prüfte die tatsächlich installierte Übersicht, Knotenklick und Detailöffnung sowie die Lesbarkeit. Die Browseraufnahmen entstanden vor der letzten Ergänzung der Statusfarben und gestrichelten Kanten. Danach wurde Browser Use in den Work-Einstellungen deaktiviert; diese letzte Darstellungsfassung wurde deshalb mit dem erfolgreichen Streamlit-AppTest und den 75 Softwaretests, ohne erneute Live-Browseraufnahme, geprüft. Die Screenshots sind technische Bediennachweise; sie ersetzen weder Datenprüfung noch Modellvalidierung. Der lokale Streamlit-Prozess wurde gezielt neu gestartet, da der bestehende Starter `fileWatcherType=none` verwendet.

Ein explizites Installationsmanifest erlaubt ausschließlich GUI-/Test-/Dokumentänderungen. 500 Dateien des Modellkerns, der Inputpakete und nativen Ergebnisablagen wurden vor/nach Installation per SHA-256 verglichen. Die Originalausgabe im Installationsbeleg dokumentiert Anzahl und Abweichungen. Keine neuen Solverläufe.

## Verbleibende Nachweis- und Funktionsgrenzen

- Fehlende historische Modellcodekopien, fehlende Original-Sidecarprotokolle und fehlende Quellenregister-IDs werden angezeigt. Die Pipeline kann diese Nachweise nicht nachträglich erzeugen. PVGIS-/Namibia-GPP-/ECB-Angaben besitzen teilweise noch keine vollständig zugeordnete Register-ID; Originalangaben bleiben lesbar.
- Große Rohquellen werden nicht bei jedem Klick vollständig gehasht. `not_checked` bleibt ein eigener Integritätsstatus. Eine vollständige aktuelle Originalquellenprüfung wird durch diese Darstellungsarbeit nicht behauptet.
- Quellenregister-Fundstellen berichten den heutigen dokumentierten Prüfstand, keine behauptete eingefrorene historische Registerfassung. Dokumentierte frühere Planungsstände „Batterie/dynamische Faktoren noch offen“ bleiben historisch erhalten; neuere aktive Laufverträge und die Fortschreibungen werden separat gezeigt.
- Batterie EUR 2025 und übrige Kosten EUR 2023 bleiben unharmonisiert. Genehmigter H₂-WACC ist eine Modellannahme; vorgelagerte CAPEX-Umrechnung und mögliche Überlappung der Energie-/Leistungsanteile bleiben offen. Keine neue Wirtschaftlichkeitsuntersuchung oder Grenzpreisaussage.
- Positive wissenschaftliche Batterieauslegung, Namibia-Batterieanschluss, weitere EU-D2-Jahresläufe und nicht vorhandene Sensitivitäten wurden nicht erzeugt. Zustands-/Fehlerlogik kann mit klar markierten Softwarefixtures geprüft sein, ohne einen entsprechenden wissenschaftlichen Jahresfall zu belegen.
- Gelöschte/retirierte Ergebnisse werden nicht restauriert. Separate ältere Bewertungsberichte ohne erhaltenen Elternlauf sind Inventareinträge, keine neu auswählbaren Optimierungsergebnisse.
- Kein neuer unabhängiger Vollvalidatorlauf beim Anzeigen; keine neue Prozessüberwachung, keine vollständige Produkt-LCA, keine empirische Modellvalidierung, keine vollständige RFNBO-Zertifizierung.

Die Pipeline unterstützt damit alle im vorgefundenen Bestand identifizierten Daten-/Ausführungspfade. Die wissenschaftliche Nachweiskette bleibt dort sichtbar unvollständig, wo das Projekt selbst keinen entsprechenden Beleg gespeichert hat.


## Nummerierter Datei-/Skriptpfad: Überarbeitung vom 22.10.2026

Der bisherige Graph wird in der Übersicht durch einen durchgehend nummerierten
Lesepfad ersetzt. Für jeden vorhandenen Fall erscheinen konkrete Eingänge,
Skript/Funktion samt Zweck und Ausgänge. Dateischreibende Vorbereitungsskripte
stehen einzeln mit ihren eigenen Dateien; Hilfsfunktionen verbleiben beim
aufrufenden Skript. Parallel vorbereitete Wetter-/Preis-/Faktordateien münden über
ihre ausdrücklich angezeigten Eingänge in den gemeinsamen Modellinput.
Die Pfeile zwischen Zeilen bezeichnen die Lesereihenfolge; die konkreten
Dateiabhängigkeiten stehen in den Eingangs-/Ausgangsspalten.

Die vorgelagerte Profilaufbereitung endet bei GUI-Läufen am tatsächlich gewählten
freigegebenen Originalprofil. Erst danach folgen Vorprüfung, eingefrorene Kopien
und die vom Fallrunner erzeugte `case_inputs/baseline.csv` bzw. Variante. Ein
historischer `run_metadata.json`-Export ist vor dem Solve ausschließlich
nachträglicher Parameterbeleg; tatsächliche Konfigurationsübergabe und
fehlende ursprüngliche Konfigurationsdatei werden gesondert ausgewiesen.

Am Ende steht die mit bestehenden GUI-Plotfunktionen neu gezeichnete Grafik aus
dem ausgewählten gespeicherten Lauf. Die native Zusammenfassung und gegebenenfalls
Stundenreihe werden nochmals exakt an Ablage, Szenario, Metadaten und vorhandene
Hashes gebunden. Angebotene Grafiktypen hängen von den tatsächlich vorhandenen
Spalten ab. PNG/SVG enthalten Fall-/Ansichtskennung, CSV dieselben Grafikdaten
samt Kontextspalten; JSON/ZIP enthalten zusätzlich den vollständigen Rechenpfad.
Dies ist keine Behauptung eines damals gespeicherten PNG. Eine optionale spätere
Emissionsbewertung bleibt ausdrücklich vom nativen Grafikpfad getrennt.

### Tatsächlich ausgeführte technische Prüfungen

- Gesamtsatz aus Inventar-, Provenienz-, Modellanzeige-, Quellenpfad-,
  Ausführungspfad- und Diagrammtests: **119 bestanden**,
  0 Fehler/Fehlschläge/übersprungen; 80.833 s.
- Danach Parameterbeleg von historischen Eingabedateien getrennt; abschließender
  betroffener Ausführungspfadtestsatz: **10 bestanden**,
  0 Fehler/Fehlschläge. Nicht als zweiter vollständiger Gesamtlauf ausgegeben.
- Streamlit-AppTest mit echten Projektdaten: **10 Abnahmefälle**
  bestanden, 0 GUI-Ausnahmen und 0 versuchte Prozess-/Solverstarts. Huelva D2
  konfiguriert → gespeicherter D0-Lauf; Huelva-Stundenschnitt mit exaktem CSV;
  Namibia-Wind-CAPEX-Sensitivität samt eigener Basis; historischer Gurobi-168-h-Fall;
  Hamburger Batterie-Nullauslegung bis zu Kosten-, Kapazitäts-, Emissions- und
  Batterie-CO₂-Grafik. Reale JSON-/ZIP-/PNG-/SVG-/CSV-Downloadinhalte geprüft.
- Abschließende Prüfung im vollständigen bestehenden Arbeitsbereich: konfiguriert
  und gespeichert, Batterie-Detail, Rückkehr zur normalen Auswertung und direkter
  Aufruf des konkreten Ergebniswegs bestanden; nachträglicher Parameterbeleg sichtbar.
- Ein erster sandboxierter Gesamttestversuch scheiterte bei 36 temporären
  Fixture-Verzeichnissen, ohne Modell-/Testassertionsfehler; nach Ausführung mit
  regulärem Windows-Temp wurde der oben genannte vollständige Satz bestanden.

Die Tests verwenden sowohl klar gekennzeichnete künstliche Softwarefixtures für
Schutzprüfungen als auch reale registrierte Daten und native Resultate für die
inhaltliche Abnahme. Fixtures werden nicht als wissenschaftliche Läufe angeboten.
Softwareprüfungen ersetzen keine empirische Modellvalidierung oder Quellenreview.
Die Browser-Bildprüfung der neuen Ansicht ist nicht enthalten; geprüft wurde die
tatsächliche Streamlit-Renderlogik samt Widgets, Grafikerzeugung und Downloadbytes.

Maschinenlesbare Belege mit tatsächlich ausgeführten Befehlen:
[Gesamttestbericht](../../gui/checks/pipeline_file_path_20261022/pipeline_tests_report.json),
[JUnit](../../gui/checks/pipeline_file_path_20261022/pipeline_tests.xml),
[betroffene Abschlussprüfung](../../gui/checks/pipeline_file_path_20261022/execution_parameter_evidence_tests.xml),
[reale GUI-Fälle](../../gui/checks/pipeline_file_path_20261022/ui_file_path.json),
[vollständiger Arbeitsbereich](../../gui/checks/pipeline_file_path_20261022/ui_smoke.json).

### Umfang und verbleibende Grenzen

Die vorherige Inventar-/Fallauswahl bleibt erhalten: registrierte EU-Standorte
mit D0/D1/D2, vorhandene reale GUI-Läufe und ihre Wiederholungen, Namibia-Basis/
OAT sowie ausdrücklich zusätzlich wählbare historische Ablagen und Solver.
Nicht berechnete Profile oder Kombinationen bekommen weiterhin keine Ergebnisse.
Fehlende Legacy-Codekopien, Rohdateinachweise und unabhängig gebundene alte
Prüfberichte werden nicht ersetzt. Große Rohdateien bleiben bei fehlender
gesonderter Prüfung `not_checked`. Alle Parameter, Originalinputs, Rohdaten,
historischen Ergebnisse und das ursprüngliche Ammoniakmodell bleiben außerhalb
des Änderungssatzes. Keine neue wissenschaftliche Annahme oder externe Quelle.
Kein neuer Jahres-/Sensitivitätslauf, kein erneuter Validatorprozess.
Die 25 fachlichen Themen und Gleichungen sind weiterhin unter wissenschaftlicher
Vertiefung zugänglich. Für die Fachmethodik gelten die bereits verknüpften
Projektunterlagen unverändert.


## Ergänzung: Lesbare Dateien und belegte Herkunft, 22.10.2026

Reine Darstellungserweiterung: Nutzdaten, Parameter, technische Belege, Skripte
und Speicherübergaben werden unterschieden. Die Hauptansicht priorisiert echte
Roh-/Zwischen-/Ergebnisdateien. Anbieter-Roh-JSON wird lesend in eine Tabelle und
CSV überführt, bleibt aber das unveränderte Original. Technische JSON-Protokolle
werden nicht als Rohdaten dargestellt. Parameterdateiinhalt und allgemeine
Laufparameterübersicht sind ausdrücklich getrennt. Eine abweichende Dateifassung
erhält eine sichtbare Warnung vor ihrer Vorschau.

Herkunftsklassifikation arbeitet mit konkreten Originaldateivergleichen,
dokumentierten Übernahmen, Ausgabehashes aus Aufbereitungsberichten,
Sidecarbindungen sowie geprüften Paketdateilisten. Unbekannte Herkunft bleibt
offen. Die Originalkosten-Arbeitsmappe ist byteidentisch; `calc_crf` und
`rep_annual_int` werden nur auf Funktionsebene als originalgetreu gekennzeichnet
(Signatur/ausführbare AST-Struktur, ohne Docstrings). Ihre Anwendung steht beim
Modellaufbau. Angepasste Ertragsfunktionen und H₂-Batterieanbindung werden davon
getrennt. Das Original-Ammoniakrepository wird ausschließlich gelesen.

Tatsächlich ausgeführte betroffene Prüfung: **71 bestanden**,
0 Fehler/Fehlschläge/übersprungen. Sie umfasst Daten-/Belegklassifikation,
Herkunftsschutz, Rohdateidecodierung, Excel-Vorschau, echte eingefrorene
Batteriefunktionen und dateigebundene Parametertabellen. Künstliche Schutzfixtures
sind ausdrücklich als solche benannt; die inhaltlichen Fälle verwenden reale Daten.

Aktuelle Streamlit-AppTest-Abnahme: **10 reale Fall-/Grafikprüfungen**
mit Huelva, Namibia/OAT, historischem Gurobi und Hamburger Batterie-Nullauslegung;
zusätzlich **8 Datei-/Schutzdialogprüfungen**, darunter
Open-Meteo-/SMARD-/REE-Rohdaten, Originalarbeitsmappe, Originalkostenfunktion,
Parameterdateiinhalt, getrennte Laufwerte und ein künstlicher Fingerprintkonflikt
bei unveränderter echter Wetterdatei. Tatsächliche CSV-/Grafik-Downloadbytes
wurden geprüft. 0 versuchte Prozess-/Solverstarts. Geöffnete Originaldateien sind
vor/nach der Dialogprüfung hashidentisch. Dies ist eine Software-/Darstellungsprüfung,
keine neue Quellenprüfung oder empirische Validierung.

Ein erster sandboxierter Testversuch konnte21 temporäre Fixtures nicht erzeugen;
die Prüfung wurde mit regulärem Windows-Temp vollständig bestanden. Ein parallel
ausgeführter abschließender AppTest-Prozess brach in nativen Pandas/Arrow-Komponenten
ab; die oben genannte abschließende Fallprüfung wurde anschließend als einzelner
Prozess mit derselben Darstellung ausgeführt. Keine wissenschaftliche Rechnung
wurde dafür gestartet. Eine neue Browser-Bildabnahme ist nicht enthalten.

Nachweise: [Tests](../../gui/checks/pipeline_readable_20261022/pipeline_tests.xml),
[Befehle und Codehashes](../../gui/checks/pipeline_readable_20261022/pipeline_tests_report.json),
[Fall-/Grafikprüfung](../../gui/checks/pipeline_readable_20261022/ui_cases.json),
[Dateidialoge und Downloadhashes](../../gui/checks/pipeline_readable_20261022/ui_inspector.json),
[Herkunftscache-Schutzprüfung](../../gui/checks/pipeline_readable_20261022/pipeline_origin_performance_tests.xml).

Keine Änderungen am Optimierungskern, an Parametern, Originalinputs, Rohdaten
oder gespeicherten wissenschaftlichen Resultaten; keine neue externe Quelle oder
wissenschaftliche Annahme. Fehlende Legacy-Codekopien und unprotokollierte
Rohdateipfade bleiben sichtbar offen. Originalmodelldaten wurden nicht kopiert
oder umgeschrieben; ihre vorhandenen lokalen Fassungen sind lesend erreichbar.


## Herkunftszuordnung und Quellenwiederfund, 23.10.2026

Die Meldung „Herkunft nicht belegt“ bedeutete häufig, dass der Anzeige die Zuordnungsregel fehlte. Eine vorhandene Datei ist damit nicht verschwunden. Der vollständige erfasste Bestand umfasst 7 Konfigurationen und 87 gespeicherte wissenschaftliche Ergebniswege; Softwarefixtures wurden getrennt behandelt. Von 384 vorher offenen produktiven Datei-/Funktionsbezügen konnten 371 anhand vorhandener Belege zugeordnet werden. Die 13 verbleibenden Bezüge betreffen zwei nicht aufgezeichnete ursprüngliche Rohpfade, zehn fehlende historische Codebezüge und einen vorhandenen 168h-Namibia-Input ohne eigenen Erzeugungsbeleg. Diese Zählung bezieht sich auf den ursprünglichen erfassten Bestand; die später wiedergefundenen Literaturdateien sind zusätzliche Nachweise.

Zusätzlich vier historische Primär-PDFs bytegleich wiederbeschafft; neue Dokumentationsablage, alte wissenschaftliche Dateien unverändert. Zwei davon sind fallabhängig aktive Literaturbelege, zwei lediglich historische Vergleichsalternativen. Original-PDFs, neue Wiederfunde und abgeleitete Textauszüge werden nicht vermischt. Der fehlende 1185-PDF-Pfad und vorhandene Auszüge bleiben getrennt; kein neuer Rechtsprüferfolg. Neue beziehungsweise rückwirkend präzisierte bibliografische Verwendungen stehen im zentralen Quellenregister; keine neue wissenschaftliche Annahme.

Final ausgeführt: **114 Softwaretests, 10 reale GUI-Fall-/Grafikprüfungen, 12 Datei-/Schutzdialogprüfungen bestanden**, keine übersprungenen Prüfungen, keine Modell-/Solver-/Jobstartversuche. Zusätzlich fünf tatsächliche Quellpfadprüfungen nach Installation. Prüfungen verwenden reale gespeicherte Huelva-, Hamburg-, Namibia-/OAT- und Gurobi-Daten. Künstliche Vertrags-/Manipulationsfixtures sind ausdrücklich getrennt. Keine neue Browser-Bildabnahme.

**803 geschützte aktive Projektdateien und vier konkrete Original-Ammoniakdateien hashidentisch** vor/nach Installation und Prüfung. Keine Modellgleichung, Kostenannahme, Originalzeitreihe oder historische Ergebnisdatei geändert. Der Aktualisierungsvorgang startet ausschließlich den vorhandenen GUI-Server neu.

Nachweise: [Bestandsbericht](../../gui/checks/pipeline_origin_coverage_20261023/DATEIBESTAND_UND_OFFENE_LUECKEN.md), [Tests](../../gui/checks/pipeline_origin_coverage_20261023/pipeline_tests.xml), [Codehashes](../../gui/checks/pipeline_origin_coverage_20261023/pipeline_tests_report.json), [GUI-Fälle und Downloads](../../gui/checks/pipeline_origin_coverage_20261023/ui_cases.json), [Dateidialoge](../../gui/checks/pipeline_origin_coverage_20261023/ui_inspector.json), [Installation/Schutzprüfung](../../gui/checks/pipeline_origin_coverage_20261023/installed_verification.json).

## Acht Hauptschritte – technische Prüfung, 24.10.2026

Darstellungsumfang: acht einzeln anwählbare Kapitel über dem vorhandenen vollständigen Dateivertrag. Physischer Anlagenweg mit optionaler Batterie und eigenem H₂-Speicher, Modell-/Solver-/Kontenpfade und originale Ausführungsbindung bleiben erhalten. Eingefrorener Code wird nur gelesen. Neuer Code: pipeline_walkthrough.py, pipeline_walkthrough_view.py, pipeline_readable_links.py; angepasste Ansicht, Cache-Abhängigkeiten und lesbare Dokumentation.

Ausgeführt: `revision_20261024_eight_steps/check_contracts.py` prüfte **100 reale Projektionen (87 gespeicherte Ausführungen, 13 konfigurierte Wege)** auf vollständige Zuordnung sämtlicher bisherigen Übergänge, unveränderte Ursprungsverträge, Fallbindung, Szenario-/Batteriezustand und vorhandene Metadatenhashes. `revision_20261024_eight_steps/check_ui.py` bestand **36 serielle Streamlit-AppTest-Interaktionen** an Huelva einschließlich D2-Konfiguration und exaktem 24-h-Grafikexport, Namibia-OAT mit eigener Basis, Namibia-Gurobi 168 h und den vier tatsächlichen Hamburger Batterie-Nullauslegungen sowie Batterie-CO₂-Diagramm. Keine Solver-, Job- oder Prozessstartversuche.

`check_readable_and_links.py` bestätigte **68 physische CSV-Leseansichten**, 205 positive bzw. gezielt negative Bindungsprüfungen und **16381 vorhandene lokale HTML-Linkziele**. Die negativen Prüfungen verwenden ausschließlich künstlich falsche Erwartungshashes/Status an unveränderten realen Dateien; keine künstlichen wissenschaftlichen Ergebnisfälle. Die achtteilige Dateinavigation verweist auf vorhandene Dateikopien. SVG-Übersicht als PNG gerendert und visuell kontrolliert; keine Browser-Bildabnahme behauptet.

Die vollständigen technischen Belege einschließlich Schutzprüfung und zusätzlichem installiertem GUI-Smoke-Test stehen unter [pipeline_eight_steps_20261024](../../gui/checks/pipeline_eight_steps_20261024/). Fachliche Emissionsmethodik wird hier nicht neu bewertet; dafür gilt DYNAMISCHE_EMISSIONEN.md. Offen bleiben historische Namibia-Wetteroriginale, archivierte Codefassungen älterer Läufe, der lokale Original-PDF zu EU 2023/1185 und der dokumentierte 168-h-Erzeugungsbeleg. Ein solcher Fehlbeleg ist keine fehlgeschlagene aktuelle Neuberechnung.

