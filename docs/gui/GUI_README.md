# Lokale H₂-Forschungswerkstatt

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](../DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).




**Ergebnisreset19.10.2026:** Alle bis zum Reset gespeicherten Hamburg-/Huelva-Analysen wurden auf Nutzerauftrag gelöscht und aus der GUI-Registry entfernt. Namibia bleibt vollständig erhalten. Neue dynamische Aufträge erzeugen wieder eigene Ergebnisse; Eingabedaten und Parameter sind unverändert. [Nachweis und Umfang](../DYNAMISCHE_EMISSIONEN.md).



**Aktiver EU-Stand 19.10.2026:** Auf ausdrücklichen Nutzerauftrag ersetzen stündliche Electricity-Maps-Direct-Faktoren die bisherigen statischen Betriebsreferenzen für Hamburg und Huelva. Sechs D0/D1/D2-Inputs sind aktiv; Runner und Validator prüfen den registrierten Quellenvertrag. Aktive GUI-Ansichten bewerten gespeicherte Betriebspläne mit derselben Reihe und erhalten ihre Originaldaten. Kostenoptimierung und regulatorische Faktoren bleiben unverändert. Direct-Netzstrombeitrag mit dokumentierten Grenzen, keine vollständige H₂-LCA. Einzelheiten und tatsächliche Prüfungen stehen in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md#aktive-integration).



Die umfassende interaktive Quellen-/Rechenpipeline ist dadurch noch nicht umgesetzt. Der bisherige U2-Bedienablauf bleibt der Einstieg.



**Stand: 12. Oktober 2026 · aktive Oberfläche U2.** Der sichtbare Einstieg erfolgt

über Forschungsfragen. Der Standard zeigt bestehende Ergebnisse; eine neue

Berechnung startet erst durch den ausdrücklichen Startknopf. Der vollständige

freigegebene wissenschaftliche Funktionsumfang bleibt erhalten.



[Bedienungsanleitung](GUI_BEDIENUNGSANLEITUNG.md) ·

[U2-Prüfstand](GUI_U2_ABNAHME.md) · [Bestand](GUI_BESTANDSLISTE.md) ·

[Weitergabe auf einen anderen Rechner](GUI_UEBERGABE.md).



Analyse: Stromregeln, Anlage, Tagesbetrieb, Solver. Sensitivitätsanalyse:

H₂-Menge, Lieferzeiten, Preis/Finanzierung/Technik. Vergleich: Standorte oder

eigene Fälle. Quellen und Export bleiben eigene Bereiche. Die aktuelle Anleitung

beschreibt die genauen Wege; die frühere PDF ist als historisch gekennzeichnet.



## Start und Installation



**Alltag:** Im Windows-Explorer `C:\Forschungsarbeit\Opt_H2_Meric-h2` öffnen

und **H2-Modell starten.cmd** doppelt anklicken. Die Oberfläche öffnet im

normalen Browser <http://127.0.0.1:8510/>. Der Starter verwendet ausschließlich

`.venv-gui/Scripts/python.exe` im Modellrepository. Es gibt keinen Rückfall auf

den OneDrive-Chat-Arbeitsordner. Codex muss nicht geöffnet sein.



[Vollständige Bedienanleitung](GUI_BEDIENUNGSANLEITUNG.md),

[historische PDF-Fassung vom 5. Oktober](../../GUI_BEDIENUNGSANLEITUNG.pdf),

[aktuelle Startanleitung](GUI_BEDIENUNGSANLEITUNG.md#1-%C3%B6ffnen-und-orientieren), [Ordnerzuständigkeiten](../ORDNERSTRUKTUR.md).

Die PDF und die bearbeitbare Anleitung sind auch in der GUI-Seitenleiste

über **Frühere Anleitung** und **Bedienungsanleitung** abrufbar.



Die GUI verwendet **Streamlit 1.65.0** in einer frisch angelegten eigenen

Umgebung mit `--system-site-packages`. Alle 25 zusätzlich lokalen Paketversionen

wurden aus den zuvor verwendeten, vorhandenen Wheels übernommen. Die wissenschaftliche

Anaconda-Umgebung `C:\Users\meric\anaconda3\envs\h2-model` bleibt unverändert:

Sie stellt Python 3.11.15 und die wissenschaftlichen Pakete sowie den nativen

Modellprozess bereit. Die GUI-Pakete und der GUI-Worker liegen lokal im Repository.



Ein sichtbarer Terminalstart verwendet denselben lokalen Interpreter:



```powershell

Set-Location 'C:\Forschungsarbeit\Opt_H2_Meric-h2'

& .\.venv-gui\Scripts\python.exe gui/start_local_gui.py --no-browser

```



Die vollständig gepinnten zusätzlichen GUI-Pakete stehen in

`gui/requirements-local.lock.txt`. Nur bei einer fehlenden Installation wird

eine neue Umgebung angelegt; eine vorhandene Umgebung nicht ungeprüft überschreiben:



```powershell

Set-Location 'C:\Forschungsarbeit\Opt_H2_Meric-h2'

& 'C:\Users\meric\anaconda3\envs\h2-model\python.exe' -m venv --system-site-packages .venv-gui

& .\.venv-gui\Scripts\python.exe -m pip install -r gui/requirements-local.lock.txt

& .\.venv-gui\Scripts\python.exe gui/start_local_gui.py

```



Der minimale deklarierte GUI-Einstieg bleibt `gui/requirements.txt`; die

Lockdatei bildet den konkret übernommenen Stand ab. Die tatsächliche Migration

verwendete ausschließlich lokale gecachte Wheels und das vorhandene Python-Bundle;

es gab keine neuen Downloads und keine wissenschaftlichen Paketupdates.

Alte Python-Umgebungen werden nicht durch bloßes Verschieben eines Venv-Ordners ersetzt.



Der direkte Start bleibt möglich:



```powershell

& .\.venv-gui\Scripts\python.exe -m streamlit run gui/app.py --server.address 127.0.0.1 --server.port 8510 --server.headless true --browser.gatherUsageStats false --server.fileWatcherType none

```



Die GUI ist ausschließlich lokal erreichbar. Der normale Start berechnet keine

Modellfälle. Hintergrundaufträge besitzen eigene persistente Jobordner und werden

durch das Schließen der Browserseite nicht beendet. Ein PC-Neustart beendet die

Prozesse; er startet unvollständige Aufträge nicht automatisch erneut.



Startprotokoll: `outputs_h2/gui_runtime/server.log`.

Letzter Serverstart: `outputs_h2/gui_runtime/server.json` mit PID, Interpreter,

App-Pfad und URL. Ein vorhandener Server wird vom Starter verwendet; ein

Interpreterwechsel ist erst nach einem belegten Neustart nachgewiesen.



**Startkorrektur vom 12.10.2026:** Unter Windows fordert der Starter einen

unsichtbaren Server mit eigener Prozesslebensdauer an (`CREATE_BREAKAWAY_FROM_JOB`).

Damit kann der Server nach Ende des startenden Terminals weiterlaufen.

Verweigert Windows diesen Start aus einer verwalteten Prozessumgebung, meldet

der Starter den Fehler und verweist auf den Start im Windows-Explorer.

Ein bereits erreichbarer Server wird weiterverwendet; ein PC-Neustart erfordert

erneutes Öffnen von **H2-Modell starten.cmd**. Der angeforderte Startmodus steht

als `creation_flags` im Startnachweis.



## Architektur und wissenschaftliche Bindung



- `gui/app.py`: produktiver Einstieg und erhaltene Hilfsansichten/Exporte.

- `gui/research_workspace.py`: Fragen, fachliche Formulare, Ergebnisansichten,

  bedarfsweise Detaildaten und dateigebundener Ergebniscache.

- `gui/research_logic.py`: Analyseziele, Mengenstufen und vorsichtige Beschreibung

  tatsächlich gespeicherter Ergebnisunterschiede; keine Optimierungsgleichungen.

- `gui/analysis_contracts.py`: U1-Vertrag für tatsächliche Eingriffe, eigene

  Basen und kontrollierte Vergleichsidentität.

- `gui/plotting.py` und `gui/result_loader.py`: native Auswertungen, Bilanzen,

  eindeutige Zeitfenster und bestehende wissenschaftliche Diagramme.

- `gui/sensitivity_design.py`, `model_adapter.py`, `jobs.py`: bestehende native

  Runner. Mehrere Standorte werden vor der Übergabe in flache Einzelpläne zerlegt.

- `.streamlit/config.toml`: helle Projektgestaltung mit hoher Textlesbarkeit.



EU: historischer Betrieb/Wetter/Markt 2024, reale Kostenbasis EUR 2023,

statische betriebliche Länderfaktoren und WACC-Proxy 2021. Namibia bleibt ein

historischer TMY-Referenzfall. Die Darstellung behauptet keine vollständige

RFNBO-Zertifizierung, keine vollständige LCA und keine Investitionsrentabilität.



## Entwicklung und Nachweise



Der Änderungsumfang umfasst Oberfläche, Tests, Gestaltung und Dokumentation.

Native Gleichungen, Inputs und Jahreslösungen werden nicht geändert.

U3-Auftragsverwaltung und umfassende U4-Nutzer-/Geräteabnahme bleiben offen.

Die alten explizit aufgerufenen UI-Regressionsdateien beschreiben den früheren

Formularablauf; die aktive U2-Bedienung wird in

`gui/checks/research_workspace_regression.py` geprüft. U1-Referenz-, Diagramm-,

Tages- und Versuchsplanverträge werden separat weitergeprüft.



Die Nachweise und die verwendeten Testbefehle stehen in

[GUI_U2_ABNAHME.md](GUI_U2_ABNAHME.md). Neue Jahresläufe sind keine Voraussetzung

für einen Darstellungstest. Der letzte externe GitHub-Übergabestand ist gesondert

dokumentiert; eine lokale U2-Installation behauptet keinen erneuten Push.





## Aktive Konfiguration und Einrichtung,19.10.2026



CLI-Standard und aktive EU-Registry wählen `input_data/h2_eu_case_studies_dynamic.json`. Die frühere `h2_eu_case_studies.json` bleibt historisch und byteidentisch zum Einrichtungs-Snapshot. Die vorhandene Snapshotprüfung besteht für1.468 Dateien; es wurde dabei nichts überschrieben. Zwei echte Streamlit-Prüfungen bestätigen Standardvergleich und dynamische Emissionsansicht. Einzelheiten und Prüfnachweise in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md#aktive-integration).





**GUI-Auftragskorrektur19.10.2026:** Neue dynamische Aufträge frieren jetzt die vollständige registrierte Quellenkette samt Pfadzuordnung ein. Die zuvor fehlende Registry im Auftragsordner ist damit behoben. Reale Vorprüfungen aus dem eingefrorenen Auftrag für beide Standorte und Schutzprüfungen sind in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md) dokumentiert; kein neuer Volljahreslauf.



**Auftragsbereinigung19.10.2026:** 16 frühere statische GUI-Aufträge samt 96 Ergebnisfällen wurden auf Nutzerauftrag gelöscht. Der erfolgreiche dynamische Auftrag und die für dynamische Neubewertungen benötigten Referenzarchive bleiben erhalten. Lösch- und Prüfbeleg in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md). Die Auftragsliste aktualisiert sich über „Ergebnisstand aktualisieren“.



## Optionale Batterie, 20.10.2026

Die Anzeige kann Batterieexporte mit Leistung, nominaler Energiemenge, Ladung, Entladung, Verlusten, separatem Speicherinhalt und Kosten lesen. Bei Batterie wird der Strombus einschließlich Ladung und Entladung dargestellt. Die aktiven EU-Konfigurationen bleiben bis zur ausdrücklichen Kostenklärung ohne Batterie; es wurde kein Batterie-Schalter mit ungeprüften Kosten vorbelegt. Technische kurze Testfälle sind von wissenschaftlichen Ergebnissen getrennt. Der vollständige interaktive Rechenweg ist weiterhin offen.

[Übernahmevertrag, Quellen und Grenzen](../ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md).


## Neuer GUI-Batterieanschluss, 20.10.2026

Neue EU-Berechnungen bieten eine aktivierte, abwählbare Batterieoption für gemeinsame Auslegungs- und Betriebsoptimierung. Das separate Paket `input_data/h2_eu_case_studies_battery_dynamic.json` verwendet die genehmigten H₂-Finanzierungssätze und die vorläufigen Original-CAPEX; Batterie EUR 2025 und übrige Modellkosten EUR 2023 bleiben sichtbar getrennt. Bestehende Standortinputs und Ergebnisse bleiben erhalten. Unter **Betrieb → Batterie & CO₂-Konto** stehen Stundenkurven, Tabelle und CSV bereit. Fachmethodik und Aussagegrenzen des Kontos: `docs/DYNAMISCHE_EMISSIONEN.md` (im Dokumentationsordner `DYNAMISCHE_EMISSIONEN.md`). Frühere Abschnitte ohne aktivierten GUI-Anschluss sind historische Entwicklungsstände. Die technische Prüfung ist im zugehörigen Nachweis dokumentiert; kein vollständiger wissenschaftlicher Jahreslauf wird dadurch behauptet.


**Abschluss 21.10.2026:** Batterieoption in der laufenden Oberfläche sichtbar und aktiv; technische Abnahmen abgeschlossen. [Prüfnachweis](../literatur/materialien/batterie_gui_20261021/verification.json) und [Methodik/Abgrenzung](../DYNAMISCHE_EMISSIONEN.md). Keine neue Volljahresoptimierung mit Batterie durchgeführt.


## Interaktive Pipeline, 21.10.2026

Der bestehende Arbeitsbereich enthält jetzt in Analyse und Quellen eine interaktive Pipeline mit getrenntem konfiguriertem und tatsächlichem Ergebnisweg. Lesende Module: `gui/pipeline_inventory.py`, `gui/pipeline_provenance.py`, `gui/pipeline_model.py`, `gui/pipeline_view.py`; fachlicher Katalog `gui/pipeline_catalog.json`. Registry, native Konfiguration, eingefrorene GUI-Aufträge, Legacy-Metadaten und vorhandener Ergebnisloader werden wiederverwendet. Keine zweite Optimierung, keine neuen wissenschaftlichen Jahresläufe.

Die ältere fünfteilige Oberfläche bleibt erhalten. Neu installierter Pythoncode wird wegen `fileWatcherType=none` erst nach gezieltem GUI-Neustart geladen. [Bedienung](GUI_BEDIENUNGSANLEITUNG.md) und [Abnahme/Inventar/Grenzen](GUI_PIPELINE_ABNAHME.md).


## Nummerierter Datei- und Skriptpfad, 22.10.2026

Die Pipelineübersicht folgt jetzt einem durchgehenden Pfad von oben nach unten.
Jeder Schritt zeigt Eingang → Skript/Funktion → Ausgang und seinen Zweck.
Der frühere 25-Knoten-Graph wird nicht mehr als Übersicht angezeigt. Die
wissenschaftlichen Knoten bleiben unter **Wissenschaftliche Vertiefung** verfügbar.

Neue lesende Module: `gui/pipeline_file_flow.py` (Quellen und Aufbereitung),
`gui/pipeline_execution_flow.py` (Konfiguration und gespeicherte Ausführung),
`gui/pipeline_diagram_flow.py` (native Ergebnisdateien bis zur bestehenden
Zeichenfunktion), `gui/pipeline_file_view.py` (nummerierte Darstellung).
Die Zeichnung verwendet vorhandene GUI-Plotfunktionen und gespeicherte Ergebnisse.
Sie ist eine aktuelle Darstellung, kein behaupteter historischer PNG-Export.
Keine wissenschaftlichen Parameter, Kernfunktionen, Inputs oder Ergebnisse geändert.

Bedienung und technische Abnahme: [Anleitung](GUI_BEDIENUNGSANLEITUNG.md) und
[Abnahme](GUI_PIPELINE_ABNAHME.md), jeweils Ergänzung vom 22.10.2026.


## Lesbare Rohdaten und Herkunftsfarben, 22.10.2026

Der nummerierte Fachpfad zeigt echte Roh-/Zwischen-/Ergebnisdateien, Skripte und
lesbare Parametertabellen. Quellenverträge, Auftragspläne, Hashbelege und technische
Protokolle stehen gesondert unter Nachweise. Anbieter-Rohdaten im JSON-Format
bleiben unverändert; die GUI bietet eine genau daraus abgeleitete Tabelle und CSV.
Originaldaten werden dadurch nicht als ursprünglich gelieferte CSV ausgegeben.

Herkunftsfarben kennzeichnen originalidentische Ammoniakdateien/Funktionen,
angepasste Übernahmen, belegte H₂-Erzeugung/-Entwicklung, externe Quellen und
offene Herkunft. Farbe steht immer zusätzlich als Text. Vergleichsbelege
unterscheiden Datei-Bytegleichheit und Funktionsstruktur. Die normale Berechnung
benötigt den ursprünglichen Ammoniakordner weiterhin nicht; er dient hier zum
lesenden Herkunftsvergleich. Neu: `pipeline_display_data.py`,
`pipeline_readable_files.py`, `pipeline_origins.py`, `pipeline_file_inspector.py`.

[Bedienung](GUI_BEDIENUNGSANLEITUNG.md) und [aktuelle technische Abnahme](GUI_PIPELINE_ABNAHME.md).


## Dateibestand und Herkunftskorrektur, 23.10.2026

Die Meldung „Herkunft nicht belegt“ bedeutete häufig, dass der Anzeige die Zuordnungsregel fehlte. Eine vorhandene Datei ist damit nicht verschwunden. Der vollständige erfasste Bestand umfasst 7 Konfigurationen und 87 gespeicherte wissenschaftliche Ergebniswege; Softwarefixtures wurden getrennt behandelt. Von 384 vorher offenen produktiven Datei-/Funktionsbezügen konnten 371 anhand vorhandener Belege zugeordnet werden. Die 13 verbleibenden Bezüge betreffen zwei nicht aufgezeichnete ursprüngliche Rohpfade, zehn fehlende historische Codebezüge und einen vorhandenen 168h-Namibia-Input ohne eigenen Erzeugungsbeleg. Diese Zählung bezieht sich auf den ursprünglichen erfassten Bestand; die später wiedergefundenen Literaturdateien sind zusätzliche Nachweise.

Die Dateikarten zeigen den physischen Status getrennt vom Herkunftsbeleg und nennen bei offenen Zuordnungen den konkreten Grund. Quellenmaterial, bytegleicher späterer Wiederfund und Textauszug sind getrennt von den damaligen Modellinputs. Geprüfte installierte Bibliotheksdatendateien sind lesend zugänglich; unbekannte externe Pfade erhalten dadurch keinen freien Dateizugriff.

[Lesbarer Bestandsbericht](../../gui/checks/pipeline_origin_coverage_20261023/DATEIBESTAND_UND_OFFENE_LUECKEN.md) · [Wiedergefundene Originale](../literatur/materialien/pipeline_quellen_wiederfund_20261022/README.md).

## Acht Hauptschritte mit konkreten Dateien, 24.10.2026

Die Übersicht führt jetzt durch acht einzeln anwählbare Kapitel: (1) Wetter und PV-/Windprofile, (2) Stundenpreise, (3) Emissionsfaktoren, (4) Lieferprofil/Kalender/gemeinsame Stundeninputs, (5) Technik/Kosten/Finanzierung, (6) Optimierung mit optionaler Batterie und getrenntem H₂-Speicher, (7) Export/Bewertung/unabhängige Prüfung, (8) Kennzahlen und Diagramme. Die Hauptübersicht zeigt Datenabhängigkeiten. Die Nummern sind eine Leserführung, keine Behauptung acht neu ausgeführter Programme.

Jedes Kapitel öffnet jeweils einen konkreten Dateiübergang: Eingangsdatei → Skript/Funktion → Ausgangsdatei. „Weiter zu Schritt …“ führt zum nächsten Kapitel. Quellen, Gleichungen, tatsächliche Werte und Einheiten sind im jeweiligen Kapitel aufklappbar. Alle bisherigen Einzelverträge bleiben im technischen vollständigen Dateiweg erhalten. Konfigurierter Weg und konkrete Ausführung werden unverändert getrennt ausgewählt.

Bei gemeinsamem EU-Wetter-/Preisaufbereiter bleibt ein einzelner Aufruf erkennbar. Die Wetter-Zwischen-CSV wird geschrieben, aber nicht als erneut eingelesener Eingang desselben Profilberechnungsschritts ausgegeben. Bei historischen Fällen werden heutige Referenzfunktionen weiterhin nicht als damalige Codefassung bezeichnet. Die Speicherübersicht kennzeichnet den tatsächlichen Batteriezustand einschließlich optimaler Größe null; der H₂-Speicher hat seine eigene kg-Bilanz.

Lesbare physische CSV-Ansichten vorhandener Anbieter-Rohdaten können nun direkt angeboten werden. Der Index bindet Originaldatei und CSV jeweils mit ihrem Hash; bei Abweichung wird keine bestätigte CSV-Ansicht angeboten. Eine Leseansicht bleibt eine zusätzliche Darstellung, keine ursprünglich vom Anbieter gelieferte CSV und kein damaliger Solverinput. Technische Parameterdateien stehen fachlich als Wertetabellen bereit; technische Protokolle bleiben im Hintergrund. Der HTML-Export enthält alle acht Kapitel, konkrete Pfade, Funktionen, Parameter, Gleichungen und Quellenverweise. Diagramm und PNG/SVG/Grafikdaten entstehen erst beim Öffnen von Schritt 8 aus der ausgewählten gespeicherten Ausführung.

Die vorhandene physische Dateisammlung hat zusätzlich eine achtteilige Navigation: [Dateien öffnen](../../Pipeline_Dateien/START_HIER.html), [fehlende Originale](../../Pipeline_Dateien/Acht_Schritte/FEHLENDE_ORIGINALE.md). Die bisherigen zwölf Dateiablagen sind erhalten; keine Originaldatei wurde verschoben. Fachliche Aussagen und Entscheidungen zu Emissionen bleiben ausschließlich in DYNAMISCHE_EMISSIONEN.md; dieser Abschnitt beschreibt nur die Leserführung. Keine neuen externen Quellen, wissenschaftlichen Annahmen, Parameter oder Modellrechnungen.

