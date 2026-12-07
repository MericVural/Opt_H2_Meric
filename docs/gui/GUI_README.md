# Lokale H₂-Forschungswerkstatt

**4. Dezember 2026** · Unter **Neu berechnen** können Sie vor dem Start einen
eigenen Laufnamen eingeben. In der Ergebnisauswahl steht er vor der
H₂-Jahresmenge, dem Lieferprofil, den Szenarien, dem Solver und dem
Berechnungsdatum (UTC). Bei unbenannten Läufen steht die Jahresmenge zuerst.
[Bedienung](GUI_BEDIENUNGSANLEITUNG.md#lesbare-ergebnisauswahl-03112026).

**Neu, 02.11.2026:** Unter **Analyse → Neu berechnen** kann die
**Gewünschte H₂-Jahresliefermenge [kg/Jahr]** vor einer normalen Rechnung frei
eingetragen werden. Vorgabe ist die geprüfte Originalmenge des Standort-/Profilfalls.
Eine Sensitivitätsanalyse ist dafür nicht erforderlich. Die Startübersicht zeigt
Menge und Faktor; Ergebnisse zeigen Lieferauftrag, erfüllte Menge und optimierte
Anlage. [Bedienung](GUI_BEDIENUNGSANLEITUNG.md#freie-jahresmenge-vor-dem-start-02112026)
und [technische Abnahme](GUI_JAHRESMENGE_ABNAHME.md).

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](../DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).




**Ergebnisreset19.10.2026:** Alle bis zum Reset gespeicherten Hamburg-/Huelva-Analysen wurden auf Nutzerauftrag gelöscht und aus der GUI-Registry entfernt. Namibia bleibt vollständig erhalten. Neue dynamische Aufträge erzeugen wieder eigene Ergebnisse; Eingabedaten und Parameter sind unverändert. [Nachweis und Umfang](../DYNAMISCHE_EMISSIONEN.md).



**Aktiver EU-Stand 19.10.2026:** Auf ausdrücklichen Nutzerauftrag ersetzen stündliche Electricity-Maps-Direct-Faktoren die bisherigen statischen Betriebsreferenzen für Hamburg und Huelva. Sechs D0/D1/D2-Inputs sind aktiv; Runner und Validator prüfen den registrierten Quellenvertrag. Aktive GUI-Ansichten bewerten gespeicherte Betriebspläne mit derselben Reihe und erhalten ihre Originaldaten. Kostenoptimierung und regulatorische Faktoren bleiben unverändert. Direct-Netzstrombeitrag mit dokumentierten Grenzen, keine vollständige H₂-LCA. Einzelheiten und tatsächliche Prüfungen stehen in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md#aktive-integration).



Die interaktive Quellen- und Rechenpipeline ist unter **Analyse** und **Quellen** über den Schalter **Interaktive wissenschaftliche Pipeline** erreichbar. [Funktionsumfang und Prüfstand](GUI_PIPELINE_ABNAHME.md)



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



## Ergebnisansicht Flächen — Phase A, 13.11.2026

Unter **Analyse → gespeichertes Ergebnis → Flächen** und im vorhandenen **Vergleich → EU-Standorte bei gleicher Aufgabe → Flächen** stehen PV und Windpark in getrennten Diagrammen. Budget und genutzte Fläche werden in ha gezeigt, einschließlich Auslastung und Bindungskennzeichen. Die Tabelle enthält Leistung, Restfläche und Status. CSV-/Diagrammexport verwendet die ausgewählten gespeicherten Fälle. Künstliche Prüfwerte sind als solche gekennzeichnet; deaktivierte oder nicht dokumentierte Flächen werden nicht als null dargestellt.

Die Auswahl oder das Öffnen der Grafik startet keine Optimierung. Historische Läufe werden nicht mit heutigen Flächenannahmen nachträglich bewertet. Die aktive Konfiguration bleibt EU2023; ältere Beschreibungen von EU2024 sind historische Entwicklungsstände. Die beiden aktuellen Designs enthalten deaktivierte Standortbudgets und leere Werte. Eine Aktivierung erfordert eine ausdrücklich genehmigte Standortkonfiguration mit vollständigem Quellen-/Freigabevertrag; es gibt keinen voreingestellten Flächenwert. Die Erweiterung vom 14.11.2026 ergänzt ausdrücklich manuelle, als standardisierte Szenarioannahmen gekennzeichnete GUI-Eingaben; sie ersetzt keinen lokalen Verfügbarkeitsnachweis.

Aktive Budgets gehören zur Vergleichsidentität und werden mit dem Auftrag eingefroren. Meldet der Solver Unlösbarkeit, zeigt der Auftrag einen Fehler mit einem gesonderten Infeasibilitätsnachweis; dieser weist keine isolierte Ursache nach. Kostenparameter, Batterie und die bisherigen Grafik-/Exportpfade bleiben erhalten. Ein bereits laufender Server lädt wegen `fileWatcherType=none` neue Pythonmodule erst nach einem gezielten Neustart. Es wurde im Rahmen dieser Erweiterung kein laufender GUI-Server beendet oder wissenschaftlicher Auftrag gestartet.


**Quellenbindung korrigiert, 14.11.2026:** Die ursprünglichen Designs `h2_eu_case_studies_2023_dynamic.json` und `h2_eu_case_studies_2023_battery_dynamic.json` bleiben byteidentisch zum Vorzustand. Insbesondere ist das erste Design Bestandteil der SHA-gebundenen Aufbereitung der vorhandenen 2023-Inputs. Phase A verwendet deshalb neue Versionen `h2_eu_case_studies_2023_land_dynamic.json` und `h2_eu_case_studies_2023_land_battery_dynamic.json` (jeweils in `input_data/`). CLI-Standard, aktive EU2023-Registry und Batterieauswahl wählen diese Versionen; ihre Metadaten nennen Originalpfad und Originalhash. Eingabe-CSV, Aufbereitungsbericht und Quellenvalidator werden nicht geändert. Alle bisherigen Zahlen bleiben identisch; ergänzt sind ausschließlich deaktivierte Flächenverträge und Versionsherkunft.


**Abschlussprüfung 14.11.2026:** 417 Tests im installierten Modell bestanden (0 Fehler/0 übersprungen); isolierte Streamlit-Flächenansicht zusätzlich bestanden. Nur künstliche Solverfälle und reale Quellenvorprüfungen, keine wissenschaftliche Jahresoptimierung. Dateiliste und Grenzen stehen in der EU-Fallstudie, Abschnitt „Technischer Abschluss Phase A“; technische Belege unter `docs/literatur/materialien/phase_a_20261114/`.

**Altmodell weiterhin separat aufrufbar:** `C:\Forschungsarbeit\Opt_H2_Meric-h2\H2-Altmodell starten.cmd` startet die geprüfte Kopie `C:\Forschungsarbeit\H2_Altmodell_20261112` auf `http://127.0.0.1:8511/`. Der bisherige Startweg auf Port 8510 bleibt für die Entwicklung. Die Kopie enthält den gesicherten Modell-/GUI-Code vor Phase A, eigene Eingaben und eigene Ergebnisordner; zukünftige Phase-A-Änderungen werden dort nicht eingespielt. Vollständige Hash-/Herkunftsliste: `_version_control/snapshot_manifest.json` in der Kopie. Die GUI-Umgebung ist kopiert, nutzt aber weiterhin die bestehende gemeinsame Conda-Umgebung `h2-model`.


## Gemeinsame Anlagengrenzen und feste PEM-Leistung — 15.11.2026

1. Unter **Analyse** oder **Sensitivitätsanalyse → Neu berechnen** die gewünschten EU-Standorte auswählen. Für den direkten Vergleich Hamburg und Huelva gemeinsam markieren; Lieferprofile und Stromregeln gelten gemeinsam.
2. Im Bereich **Anlagen- und Flächenbegrenzungen** den Modus **Gemeinsame Grenzen mit fester PEM-Leistung** wählen. Der bisherige kostenoptimale Modus bleibt verfügbar.
3. Für PV und Wind die Flächen- und Leistungsgrenze jeweils separat einschalten und selbst Werte eingeben. Flächen erfordern einen positiven spezifischen Flächenbedarf. Alle neuen Zahlenfelder starten leer; null MW/ha sperrt den entsprechenden Ausbau tatsächlich.
4. Die **fest installierte PEM-Leistung [MW]** eingeben. Sie bleibt über alle Nachfragevarianten identisch und trägt vollständig ihre jährliche CAPEX-Annuität und fixen OPEX. Der stündliche Betrieb bleibt variabel.
5. Das Vergleichsszenario benennen/begründen. Bei zwei aktiven Flächenbudgets ausdrücklich getrennte Flächen oder eine begründete gemeinsame Nutzung wählen. Manuelle Szenarioflächen sind keine lokal nachgewiesenen Flächen.
6. Eine **gemeinsame H₂-Jahresliefermenge** eintragen. Bei der Mengenanalyse beziehen sich die ausgewählten Prozentstufen auf diese Basis. Die GUI zeigt alle Vorgaben, effektive EE-Leistungsobergrenzen und Fallzahl vor dem Start. Ungültige oder widersprüchliche Eingaben sperren den Start.
7. Erst **Untersuchung jetzt berechnen** startet einen wissenschaftlichen Auftrag. Die Softwareabnahme selbst hat keine wissenschaftlichen Jahresoptimierungen ausgeführt und keine konkreten Vorgaben aktiviert.

Der gespeicherte Hamburger A+-Auftrag illustriert den Status `completed_with_infeasible`. Alle vier Stromregeln wurden bearbeitet. Nur S0 besitzt eine Ergebnistabelle, die drei anderen Fälle jeweils einen nativen Nachweis der Unlösbarkeit. Ein manuell beschrifteter Auftrag liefert keine örtliche Flächenfreigabe für Block B. [Lauf und Prüfstatus](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) · [Hamburger Flächennachweise](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

Unter gespeicherten Ergebnissen zeigt **Anlagengrenzen** die Vorgaben, tatsächlich installierten Leistungen, Flächen-/Leistungsauslastung, PEM-Volllaststunden, H₂-Lieferung, Netzbezug, Kosten und Solverstatus. Die Nachfragesensitivität enthält ebenfalls diese Tabelle; CSV und native Metadaten sichern die fallbezogenen Werte. Vergleiche weisen unterschiedliche Grenzen aus. Alte Ergebnisse werden nicht mit heutigen Vorgaben ergänzt. Unterschiedliche EE-Auslegungen bei verschiedenen Nachfragen sind erlaubt; ihre Grenzen und die feste PEM-Leistung bleiben gleich.

Der native Auftrag sichert `manual_limits.json`, Design, Originalinputs und Modellcode mit Hashes. Ein nachweislich nicht erfüllbarer Fall erzeugt einen Infeasibilitätsnachweis ohne LCOH. Seit 15.11.2026 setzen neue GUI-Aufträge die übrigen Fälle fort; echte technische Fehler bleiben Abbrüche. Ältere bereits abgebrochene Aufträge werden nicht nachträglich vervollständigt. Bereits aktive freigegebene Designgrenzen dürfen nicht durch widersprechende GUI-Werte überschrieben werden. Quellen-/Freigabemetadaten bleiben im Originaldesign erhalten.

Netzbezug ist in S0–S2 weiterhin nicht durch eine Anschlussleistung begrenzt; die Regeln von S1/S2 bleiben aktiv, S3 sperrt Netzimport. EE-Flächenbudgets bilden keinen vollständigen Flächenplan für die übrigen Komponenten. Es wurden keine Kosten, WACC oder Datenquellen geändert. Das separat aufrufbare Altmodell bleibt erhalten.

## Fallweise Fortsetzung und gespeicherte Auswahl (15.11.2026)

Autorisierte GUI-Korrektur: Der native Sensitivitätsrunner kann mit `--continue-on-infeasible` nach `HydrogenModelInfeasibleError` fortsetzen. Neue GUI-Aufträge verwenden dieses Flag; ohne Flag bleibt das bisherige CLI-Abbruchverhalten erhalten. `case_outcomes.json` bindet jede bearbeitete Kombination aus Fall/Szenario an Eingabehash, Originalablage und Summary- bzw. Infeasibilitätsnachweis. Ungültige oder veränderte Nachweise werden nicht akzeptiert. Eine vollständig unlösbare Reihe besitzt eine leere Vergleichstabelle mit Spaltennamen, keine fingierten Ergebnisse. Wiederverwendete Basisfälle verweisen auf ihre tatsächlichen Originaldateien.

`gui/jobs.py` unterscheidet erfolgreiche und nachweislich unlösbare Fälle und setzt weitere Szenarien/Varianten/Standorte fort. Endstatus `completed_with_infeasible`, Zähler `processed_cases`, `completed_cases` und `infeasible_cases`; unabhängige Prüfung bleibt gegebenenfalls `partial_infeasible_cases` bzw. bei ausschließlich unlösbaren Fällen `not_run_no_feasible_cases`. Nur der durch fehlende/nachweislich unlösbare Szenarien erklärte Vergleichscheck `core_scenarios_present` darf teilweise bleiben; übrige Prüffehler bleiben Fehler. Der unabhängige Validator und Modellgleichungen sind unverändert.

`gui/app.py` zeigt verständliche S1-/S2-Meldungen und pollt nur laufende Aufträge. `gui/research_workspace.py` bindet geöffnete Ergebnisse dauerhaft an den ausgewählten Auftrag; ein Ansichtswechsel verliert diese Bindung nicht. Alte Auftragsdateien werden nur gelesen und nicht nachträglich erfolgreich gestempelt.

Die neue `gui/result_visibility.py` speichert ausschließlich Auswahlpräferenzen in `outputs_h2/gui_preferences/hidden_results.sqlite`. Die Ergebnisloader filtern ausgeblendete Originalablagen vor der Duplikat- und Reihenzusammenfassung. Die Auswahl umfasst die tatsächlich angezeigten identischen Kopien, nicht zukünftige neue Berechnungen. Die GUI invalidiert nur ihren Ergebnislesecache; Session-Einstellungen, Registry, Eingaben und native Dateien werden nicht zurückgesetzt oder gelöscht. Die letzte Aktion kann in derselben Sitzung rückgängig gemacht werden. Historische Auftragsprotokolle und die wissenschaftliche Pipeline bleiben als Archivnachweis zugänglich.

Gezielte Prüfungen: `tests/test_case_outcomes.py`, `tests/test_job_result_navigation.py`, `tests/test_result_visibility.py` und betroffene bestehende Status-/Lade-/Kohorten-/Runner-Tests. Tatsächliche Ergebnisse, Grenzen und Dateihashes: `docs/literatur/materialien/phase_a_20261114/gui_case_outcomes/verification.json`. Keine wissenschaftliche Jahresoptimierung; Altmodell unverändert.

<a id="fallstatus-20261206"></a>

## Fallprotokolle und lesende Prozessabstimmung (06.12.2026)

Belegte Fehler: `last_completed` folgte der Dateisystemreihenfolge und zeigte bei fünf Aufträgen S0 statt des zuletzt bestätigten S1. Historisches `running` wurde ohne Prozessidentität übernommen. Der GUI-Aufruf aktivierte kein Solverprotokoll. Die Ergebnis-Suche konnte eine Summary anbieten, bevor die übrigen Exportdateien vollständig vorlagen. Außerdem wurde ein Fehler vor der Ergebnisvalidierung pauschal als fehlgeschlagene Ergebnisvalidierung gespeichert.

`h2_run_progress.py` und die vorhandenen Runner protokollieren je Fall Start, Ende und Eingabehash sowie getrennte Phasen für Eingabeprüfung, Solve und Export. Gurobi-Zeitlimit, Unterbrechung und sonstige Solverfehler bleiben von `infeasible` getrennt; ein Exportfehler nach erfolgreichem Solve behält `solver_status=optimal`. Die vorhandenen Solvergleichungen und Parameter werden nicht geändert. Ein Schreibfehler der reinen Fortschrittsdatei wird protokolliert und darf ein berechnetes Ergebnis nicht verwerfen. Die existierende Fortsetzung nach geprüftem Infeasibilitätsnachweis bleibt erhalten. Der GUI-Worker aktiviert `--solver-output` und ungepufferte Python-Ausgabe; dadurch werden auch zukünftige MIP-Fortschrittswerte im ursprünglichen nativen Log nachvollziehbar.

`gui/job_processes.py` prüft lesend die exakten Worker-/Runner-Befehlszeilen, Auftrags- bzw. Ausgabepfade und bei neuen Aufträgen Prozessstartidentitäten. PID-Wiederverwendung allein gilt nicht als laufender Auftrag. Fehlender Prozess, nicht lesbare Identität und weiterlaufender nativer Prozess ohne Worker sind verschiedene Zustände. `psutil==7.2.2` ist in den GUI-Abhängigkeiten festgehalten; fehlt die Bibliothek, erscheint ein unbekannter Prozessstatus. Die Darstellung verändert keine gespeicherten Auftragsdateien. Native Fallnachweise werden auch nach anderen technischen Abbrüchen lesend berücksichtigt. Alte unprotokollierte Start-/Endzeiten bleiben unbekannt.

`gui/result_loader.py` übernimmt nur vollständige native Teilergebnisse, prüft vorhandene Fallnachweise und zeigt den lesend ermittelten Auftragszustand. `gui/app.py` stellt Bearbeitung, Solverstatus und Exportstatus nebeneinander dar. Die unabhängige Validierung bleibt eine eigene Aussage; noch nicht ausgeführte Validierung wird bei vorgelagerten Fehlern nicht länger als fehlgeschlagen bezeichnet.

Neue eingefrorene Pläne enthalten auch die tatsächlich ausgeführten Runneroptionen. Die Provenienzprüfung vergleicht diese vollständig mit dem nativen Befehlsnachweis. Bei alten Plänen ohne dieses Feld werden die beobachteten Schalter `--continue-on-infeasible` und `--solver-output` getrennt ausgewiesen; sie verändern keine Modellargumente. Eingaben, Solver und Szenarien bleiben strikt verglichen. Damit führen diese reinen Ablauf-/Protokolloptionen nicht länger zu einer falschen Abweichungsmeldung. Kurzzeitige Windows-Lesesperren werden auch beim letzten Einlesen der Fallnachweise nach Prozessende begrenzt wiederholt; ein gesperrter Anzeigezugriff überspringt keine Abschlussvalidierung.

**Abnahme:** siehe die tatsächlich ausgeführten Selektionen, JUnit-Berichte und Dateihashes in [verification.json](../literatur/materialien/gui_status_20261206/verification.json). Die Regressionen umfassen lebende, fehlende, fremde und nicht lesbare Prozessidentitäten, PID-Wiederverwendung, laufende und abgebrochene Aufträge mit gültigen Teilergebnissen, Hashschutz, unvollständige Exporte, Zeitlimit/technische Fehler, Exportfehler nach optimalem Solve, Fallzeitstempel, gesperrte Fortschrittsdatei, kleine Batterie-S2-Rechnung mit Gurobi-Protokoll sowie Fortsetzung nach Unlösbarkeit. Gesicherte Dezember-Daten: zehn geladene S0-/S1-Ergebnisse, vier laufende Aufträge und ein unterbrochener Auftrag in der gespeicherten Prozessaufnahme. Fünf unabhängige Originalprüfungen ergeben jeweils 212/213 Checks; allein das fehlende S2 verhindert die vollständige Vergleichsabnahme.

**Testergebnis:** 118 unterschiedliche Testidentitäten bestehen in den ausgeführten Gruppen. Die erweiterte Regression ergab zunächst 86 bestanden und einen fehlgeschlagenen Befehlsvertragsvergleich; dieser führte zur oben beschriebenen Korrektur. Die abschließende gezielte Gruppe besteht mit 53/53 Tests, einschließlich des korrigierten Falls und sämtlicher neu betroffener Status-/Provenienztests. Diese Gruppen überschneiden sich und werden nicht einfach addiert. Zuvor bestanden 28 gezielte Prüfungen. Frühere Versuche mit zu langen Sandbox-Temporärpfaden bzw. einem Interpreter ohne Streamlit sind keine bestandenen Abnahmen; sie sind im Nachweis getrennt dokumentiert. Die letzten Warnungen betreffen Bibliotheksabkündigungen und DataFrame-Fragmentierung. Der komplette Repository-Testbestand wurde nicht ausgeführt.

Keine wissenschaftliche Jahresoptimierung, kein Tuning von Threads, Zeitlimit oder MIP-Gap und kein Eingriff in produktive Prozesse. Eingefrorene Auftragskopien bleiben unverändert. Ein bereits laufender GUI-Server übernimmt die Korrektur erst bei einem später freigegebenen Neustart. [Auftragsdiagnose und Wiederanlaufvorbereitung](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#auftragsdiagnose-20261206).


<a id="solvererfolg-20261206"></a>

## Optimale Solverlösung vor der Ergebnisaufbereitung sichern (06.12.2026)

Der Huelva-HiGHS-Auftrag `20261206_125213UTC_aaa12116da96` meldete für S1 im nativen Solverlog `Optimal`, bevor die anschließende RED-Ergebnisprüfung mit `eligible_renewable_electricity_mwh darf nicht negativ sein.` abbrach. Ein S1-Export entstand nicht. Die bisherige äußere Phasenmeldung `solving_failed` war damit zu pauschal; die konkrete negative Größe wurde nicht gesichert. Eine reine Rundungsursache ist für diesen historischen Lauf nicht nachgewiesen.

Beide Solverpfade rufen nun unmittelbar nach einem bestätigten optimalen Solve eine optionale Ergebnisbenachrichtigung auf. Der native Runner sichert `solver_solution.json` mit unveränderten Rohvariablen, Zielfunktionswert, Schranke, MIP-Lücke, Eingabehash und Konfiguration sowie den SHA-gebundenen Nachweis `solver_status.json`. Erst anschließend folgen Ergebnisaufbereitung und Prüfungen. Die Fallanzeige zeigt `optimal` bereits in dieser Phase; bei einem nachgelagerten Fehler bleibt es `optimal / postprocessing_failed`. Die Rohsicherung ersetzt weder die vier vollständigen Exportdateien noch die unabhängige Validierung. Vorhandene vollständige optimale Teilergebnisse bleiben sofort ladbar. Die Anzeige trennt die Zahl optimal gelöster und vollständig gespeicherter Fälle und nennt die protokollierte Zielfunktion/MIP-Lücke.

Modellgleichungen, Solverparameter, Kosten, WACC, Batterie- und RED-Bedingungen sowie numerische Toleranzen bleiben unverändert. Ein AST-Vergleich des gesamten Optimierermoduls nach Entfernung der reinen Benachrichtigung bestätigt diese Abgrenzung. Negative Werte werden nicht pauschal auf null gesetzt. Fehler beim Schreiben der zusätzlichen Rohsicherung werden protokolliert und verwerfen keinen ansonsten erfolgreichen Export. Bestehende Dateien benötigen weiterhin eine ausdrückliche Überschreiboption.

Abnahme: **69 unterschiedliche Tests bestanden** über die ausgeführten Gruppen. Zunächst 68/69; der einzige Fehler betraf den fehlenden Hinweis auf `--overwrite` im neuen Kollisionshinweis. Nach Anpassung der Meldung bestanden die abschließenden 15/15 betroffenen Tests. Kurze synthetische Gurobi-/HiGHS-Fälle prüfen insbesondere optimalen Solve mit absichtlich fehlschlagender RED-Nachverarbeitung, unveränderte Rohsicherung, erfolgreiche S1-Exports, Schreibsperren, GUI-Anzeige sowie bestehende Modell-/Fallfortsetzungsprüfungen. Keine zusätzliche wissenschaftliche Testoptimierung. Befehle, JUnit-Berichte und Dateihashes: [verification.json](../literatur/materialien/huelva_restart_20261206/verification.json).

Der separat beauftragte reale Huelva-A-Neustart mit Gurobi ist in der [EU-Fallstudie](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#huelva-neustart-20261206) dokumentiert. Die GUI auf Port 8510 wurde zur Aktivierung der Anzeige neu geladen; der Rechenworker lief davon unabhängig weiter.


<a id="mipgap-laufender-auftrag-20261207"></a>

## MIP-Grenze eines bereits gestarteten Auftrags (07.12.2026)

Der einmalig am 07.12.2026 um 00:36:32 MEZ geprüfte Huelva-10-Mio.-Auftrag `20261206_204819UTC_7691be722cfe` war mit Worker 24412 und nativem Runner 7076 weiterhin aktiv. Sein hashgeprüfter eingefrorener Optimierer ruft `model.optimize()` ohne während des Solves aufgerufenen Callback auf. Die optionale `solver_result_callback`-Funktion läuft erst nach `GRB.OPTIMAL`; sie ist kein Steuerungs-Callback. Eine Änderung von GUI-/Konfigurationsdateien erreicht den bereits laufenden Solve nicht. Bei `GRB.INTERRUPTED` wirft dieser Stand eine Ausnahme vor der Rohsicherung; ein Abbruch ist daher kein gesicherter Export der vorhandenen Zwischenlösung.

Gurobi beschreibt für MIPGap eine kontrollierte Unterbrechung, Parameteränderung und Fortsetzung im erhaltenen Modell. Dieser Steuerungsweg ist in dem bereits gestarteten Auftrag nicht eingerichtet. Siehe Q101/Q102 im [Quellenregister](../Quellen.md#gurobi-mip-lücke-und-änderung-während-eines-solves-07122026). Die Loganzeige `0.04%` ist gerundet und belegt nicht, dass die tatsächliche Lücke bereits höchstens 0,040 % beträgt; der entsprechende Parameterwert wäre `0.0004`. Diese Prüfung hat keinen Prozess unterbrochen und keine Toleranz verändert. Keine Implementierungsänderung und kein neuer Test-/Solverlauf; reine Quellen-, Code-, Hash- und Prozessprüfung.
