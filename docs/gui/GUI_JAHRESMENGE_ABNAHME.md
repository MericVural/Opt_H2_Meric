# Freie H₂-Jahresliefermenge – technische Abnahme vom 02.11.2026

Die beauftragte Erweiterung ist im Modellrepository implementiert. Eine normale
Optimierung benötigt keine separate Nachfragesensitivität mehr, um eine frei
gewählte H₂-Jahresliefermenge zu verwenden. Dies ist eine Eingabe-/Parameterwahl,
keine neue wissenschaftliche Annahme. Originalinputs und gespeicherte
wissenschaftliche Ergebnisse wurden nicht verändert oder neu optimiert.

## Bedienung und Wirkung

**Analyse → Anlage auslegen oder Stromregeln vergleichen → Neu berechnen**:
sichtbares Feld **Gewünschte H₂-Jahresliefermenge [kg/Jahr]**, je Standort.
Vorbelegung aus der nativ geprüften Stundenreihe des ausgewählten Profilfalls;
freie positive endliche Zahlen mit Dezimalpunkt oder -komma. Leere, ungültige,
nicht endliche, negative und Nullwerte sperren den Start. Die Startübersicht
zeigt Originalsumme, Zielmenge und Basisfaktor für jedes gewählte Profil.
Standort-, Profil-, Szenario-, Solver- und Batterieauswahl bleiben erhalten.

Die Sensitivitätsansicht nutzt dieselbe Basiswahl. Ein zusätzlich gewählter
Nachfragefaktor wird genau einmal relativ zur gewählten Basis angewandt.
Das Ergebnis zeigt unter **H₂-Lieferauftrag und optimierte Anlage** die
Basismenge, Fallpflichtmenge, erfüllte Jahreslieferung, Profil, Basis-/OAT-/
Gesamtfaktor, PEM-/übrige Kapazitäten, LCOH und Jahreskosten. Die vorhandenen
Stundenplots lesen die tatsächlich neu optimierten Exporte. Tabellen und native
CSV-/JSON-Exporte sowie der konkrete Rechenweg tragen die Mengenauswahl mit.

## Durchgängiger Rechenweg

`research_workspace.calculation` → `build_analysis_plan` bzw.
`build_oat_profile_plan` → `model_adapter` mit nativer Vorprüfung →
`jobs.prepare_job` (Quellen-/Code-Snapshot und unveränderlicher Plan) →
`--annual-h2-delivery-kg` → `run_h2_sensitivity` → `run_single_site_h2` →
bestehender Optimierer → bestehende Ergebnisdateien und unabhängiger Validator.

`annual_demand_selection` ermittelt Referenzsumme und Faktor aus validierten
Stunden. Die aus `_apply_case` herausgezogene gemeinsame Funktion
`apply_hourly_demand_multiplier` nutzt die vorhandenen Funktionen
`apply_sensitivity_override` und `scaled_demand_profile`. Es gibt keinen zweiten
Nachfrageskalierungsalgorithmus. Der Validator rekonstruiert die Transformation
unabhängig vom Runner. Zusätzliche Quellen-/Dateihashes binden die neue Eingabe
an Originalprofil, Jahreskalender und ursprüngliche Basiskonfiguration.

Die aktive Studie bleibt EU 2023 mit 8.760 Stunden. Die Promptvorlage nannte
2024; dessen 8.784-Stunden-Kalender wird gesondert geprüft, ohne die historische
Studie wieder für GUI-Neustarts freizugeben. Namibia behält seinen Legacy-/TMY-
Vertrag. Volljahre haben Annualisierungsfaktor 1; kurze synthetische Testperioden
verwenden unverändert die vorhandene native Annualisierung. Mengentoleranz:
`rtol=1e-12`, `atol=1e-6 kg`. Die PEM-Kapazität bleibt optimiert; der spezifische
Strombedarf und alle anderen Modellgleichungen/Parameter bleiben erhalten.

## Tatsächlich ausgeführte Prüfungen

**357 Prüfungen bestanden, keine Fehler und keine übersprungenen Tests in den
drei abschließenden Berichten.** Davon sind 108 neue Mengen-/GUI-Prüfungen.
Sechs ältere `actual`-GUI-Prüfungen wurden bei der ergänzenden U1/OAT-Suite
bewusst nicht ausgewählt; aktuelle reale Vorprüfungen und der kurze Workerpfad
sind durch die neue 16er-Suite abgedeckt.

| Prüfgruppe | Ergebnis | JUnit-Beleg |
|---|---:|---|
| Neue Mengenprüfung plus bestehende Nachfrage-/EU-/Runner-/Validator-/Batterietests | 292 bestanden | [native.xml](../../outputs_h2/gui_validation/annual_delivery_20261102/native.xml) |
| Aktive GUI, reale Standort-/Profil-/Batterievorprüfung, gefrorener Worker, Wiederlesen | 16 bestanden | [gui.xml](../../outputs_h2/gui_validation/annual_delivery_20261102/gui.xml) |
| Bestehende U1-/OAT-Verträge, Auswahl `not actual` | 49 bestanden, 6 nicht ausgewählt | [gui_contracts.xml](../../outputs_h2/gui_validation/annual_delivery_20261102/gui_contracts.xml) |

Die Solverfälle umfassen 24 synthetische Stunden; vollständige 2023-/2024-Reihen
wurden nur als Eingangsdaten geprüft und skaliert. Strom-, H₂-, Speicher-,
Batterie- und Kostenbilanzen wurden durch die bestehenden unabhängigen Prüfungen
kontrolliert. Warnungen betreffen Bibliotheksabkündigungen. Der abschließende
GUI-Workercheck verwendet bereits den kollisionsfreien Legacy-Quellenbelegnamen
`original_legacy.source.json`. [Testumfang, Befehle und Codehashes](../../outputs_h2/gui_validation/annual_delivery_20261102/verification.json).

- `tests/test_annual_h2_delivery.py`: Vollkalender 2023/2024, beide EU-Standorte,
  D0/D1/D2, Referenzmenge und drei freie Mengen; Nullfenster, konstantes D0,
  unveränderte übrige Inputspalten, negative/ungültige Eingaben. Echte kurze
  HiGHS-Rechnungen für S0–S3 mit/ohne Batterie und Legacy, zusätzliche Nachfrage-,
  Preis- und Technikvarianten. Vorher-/Nachher-Manipulationen an Ziel, Faktor,
  Elternhash, Stundenlieferung, Profil und Skalar werden erkannt.
- `tests/test_annual_h2_gui.py`: native Vorprüfung der zwölf Standort-/Profil-/
  Batterie-Kombinationen 2023 und Namibia; Einfrieren/Wiederlesen inklusive
  Mengenvertrag und Kommandozeile; echter sechsfacher 24h-Workerauftrag mit
  unabhängiger Validierung und erneutem Laden; Streamlit-Bedienprüfung mit
  freier Dezimalkommaeingabe, ungültigen Werten, normalem Start, Standort-/
  Profilwechsel, Batterieauswahl und zusätzlicher Sensitivität.
- Bestehende Suiten: Nachfrage-/EU-/Runner-Sensitivität, unabhängige
  Ergebnisvalidierung, Batterieintegration, U1-Referenzverträge und synthetische
  OAT-/Profilplanung. Zwei ältere native Tests sind ausdrücklich an ihr
  historisches 2024-Design gebunden, statt versehentlich den heutigen
  2023-Standard zu laden. Ihre fachlichen Erwartungen wurden nicht abgeschwächt.

Reproduktion mit `.venv-gui/Scripts/python.exe -B -m pytest`, `-p no:cacheprovider`
und `--junitxml`. Für Windows-Snapshotprüfungen einen neuen kurzen `--basetemp`
unter einem vorhandenen beschreibbaren Elternverzeichnis verwenden; der lange
OneDrive-Arbeitsordner überschritt beim vollständigen Quellensnapshot die
Windows-Pfadgrenze. Im Sandboxlauf wurde außerdem ein beschreibbarer Prozess-
Tempordner verwendet. Diese anfänglichen Testumgebungsfehler sind keine
bestandenen Prüfungen. Gurobi wird nur dort berichtet, wo ein vorhandener kurzer
Solvertest ihn tatsächlich prüft; keine neue Jahres-Lizenzabnahme.

Die drei tatsächlich ausgeführten Testauswahlen lauten, relativ zum Modellordner:

```powershell
& .\.venv-gui\Scripts\python.exe -B -m pytest tests/test_annual_h2_delivery.py tests/test_h2_demand_sensitivity.py tests/test_run_h2_sensitivity.py tests/test_eu_h2_sensitivity.py tests/test_validate_h2_results.py tests/test_battery_integration.py -q -x -p no:cacheprovider
& .\.venv-gui\Scripts\python.exe -B -m pytest tests/test_annual_h2_gui.py -q -x -p no:cacheprovider
& .\.venv-gui\Scripts\python.exe -B -m pytest gui/checks/u1_contracts_regression.py gui/checks/sensitivity_design_regression.py -k 'not actual' -q -x -p no:cacheprovider
```

Die tatsächlich verwendeten Aufrufe ergänzten eigene neue `--basetemp`-Ordner
und `--junitxml`-Dateien. Der GUI-Worker lief synchron im Integrationstest;
die Streamlit-Startprüfung fängt die Übergabe nach nativer Vorprüfung ab und
startet keine Jahresrechnung. Die lokale Oberfläche wurde anschließend mit
dem bestehenden Starter bereitgestellt.

**Abschluss am 03.11.2026:** Zusätzlich wurde die vollständig installierte
`gui/app.py` mit Streamlit AppTest geöffnet und auf **Analyse → Neu berechnen**
umgestellt. Aktiver Fall EU 2023/Hamburg, korrektes Mengenfeld, Vorgabe
3.650.000 kg/Jahr, freigegebener Startknopf, keine Ausnahme, keine Auftragsabgabe.
[Zusätzlicher Lesetest](../../outputs_h2/gui_validation/annual_delivery_20261102/actual_app_preview.json).
Dieser ergänzende Einstiegstest gehört nicht zur obigen pytest-Zählung.
Die Schlussablage wurde nach einer vorübergehend nicht verfügbaren automatischen
Freigabeprüfung vervollständigt; die 357 fachlichen Softwaretests liefen am
02.11.2026. Ein zunächst in der eingeschränkten Prozessumgebung hängen gebliebener
zusätzlicher Lese-Test wurde beendet und mit Zeitbegrenzung im Prozesskontext
der erfolgreichen GUI-Abnahme wiederholt.

## Geänderte Dateien

| Aufgabe | Dateien |
|---|---|
| Gemeinsame Nachfrageskalierung und Quellenprüfung | `h2_sensitivity_overrides.py` |
| CLI, Basiswahl, Fallverträge und Solverweitergabe | `run_h2_sensitivity.py`, `run_single_site_h2.py` |
| Unabhängige Mengen-, Konfigurations- und Exportprüfung | `validate_h2_results.py` |
| Sichtbare Eingabe, Vorschau und Ergebnistabelle | `gui/research_workspace.py`, `gui/app.py` |
| Vorprüfung, Planidentität, Auftragskommando, Sensitivitätsbasis | `gui/model_adapter.py`, `gui/jobs.py`, `gui/sensitivity_design.py`, `gui/analysis_contracts.py` |
| Tatsächlicher Quellen-/Rechenweg | `gui/pipeline_inventory.py`, `gui/pipeline_provenance.py`, `gui/pipeline_execution_flow.py` |
| Neue Tests | `tests/test_annual_h2_delivery.py`, `tests/test_annual_h2_gui.py` |
| Historische Testkalender ausdrücklich gebunden | `tests/test_h2_demand_sensitivity.py`, `tests/test_eu_h2_sensitivity.py` |
| Wissenschaftliche Dokumentation | `docs/MODELL_UND_METHODIK.md`, `docs/FORSCHUNGSARBEITSPLAN.md`, `docs/Quellen.md` |
| Bedienung und Abnahme | `docs/gui/GUI_README.md`, `docs/gui/GUI_BEDIENUNGSANLEITUNG.md`, `docs/gui/GUI_U2_ABNAHME.md`, dieses Dokument |

## Rückwärtskompatibilität und Grenzen

Ohne die neue optionale Eingabe bleiben Nachfrage und bisheriger Runnerpfad
unverändert; zusätzliche Summaryfelder beschreiben nur den tatsächlichen Fall.
Historische Ergebnisse benötigen diese neuen Felder nicht. Alte Inputs,
Kalender, Kosten-/Finanz-/Quellenjahre, Emissionsmethoden und Batterieparameter
werden nicht verändert. Explizite neue Mengen werden immer neu optimiert;
`--reuse-baseline-dir` ist damit nicht kombinierbar. Der Start überschreibt
keine bestehende wissenschaftliche Rechnung.

Gespeicherte Auftragspläne und eingefrorener Worker erhalten die Menge über
Prozess-/GUI-Neustarts hinweg. Die bestehende allgemeine U3-Lücke bleibt:
abgebrochene Modellprozesse werden nicht automatisch fortgesetzt. Keine
Volljahresoptimierung, keine empirische Ergebnisfreigabe, kein Manuskript,
kein Commit oder Push. Die Eingabefreiheit belegt keine industriellen
Größeneffekte oder neue reale Nachfrageannahme.

## Ergänzung zum Laden gespeicherter großer Liefermengen (03.11.2026)

Der nachträglich gemeldete CSV-Rundungsfehler beim H₂-Nenner im Auftrag
`20261102_212331UTC_0488076aa1e0` wurde behoben und mit eigenen Regressionstests
sowie der gespeicherten S0–S2-Reihe geprüft. Fehlerursache, Korrektur und
Prüfnachweise stehen in
[DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md#gui-h₂-nenner-csv-rundungsfehler-behoben-03112026).
Dies ergänzt die obige Eingabeabnahme; ihre historische Testzählung bleibt erhalten.

## Lesbare Mengenangaben in der Ergebnisauswahl (03.11.2026)

Reine Darstellungserweiterung auf Nutzerauftrag: `gui/result_labels.py`
formatiert gespeicherte Mengen, Profile, Szenarien, Solvernamen und UTC-Daten.
`gui/research_workspace.py` verwendet dies im Vergleichsstand; `gui/app.py`
in den gemeinsamen Einzelfall- und Sensitivitätsauswahlen. Die vorhandenen
IDs, Gruppierungen, Quellen-/Hashfelder und Originaldateien werden nicht geändert.
Neue Ergebnisfelder, Annahmen oder Optimierungen sind dafür nicht erforderlich.
Die genaue Nachfrage-/Lieferungsabgrenzung steht in der
[Bedienungsanleitung](GUI_BEDIENUNGSANLEITUNG.md#lesbare-ergebnisauswahl-03112026).

**Prüfung:** Die beiden vorhandenen Auswahlregressionen bestanden: kein Anhängen
eines fremden S3-Kontexts und Erhalt einer bewusst gewählten Teilreihe. Der
Auswahltest verwendet nun den sichtbaren Szenarienumfang statt des alten
technischen Präfixes. Ein zunächst in der eingeschränkten Prozessumgebung
blockierter Test wurde gezielt beendet und mit 90-Sekunden-Limit im lokalen
GUI-Prozesskontext erfolgreich wiederholt.

Die vollständige installierte App wurde zusätzlich per AppTest lesend geprüft:
vier tatsächlich angebotene Vergleichsstände mit Mengenangabe; Auswahl von
100.000.000 und 3.650.000 kg/Jahr mit jeweils exakt den zugehörigen S0/S1/S2-
Exportzeilen; stabiler Auswahlschlüssel beim Wechsel zu Betrieb; Mengenangaben
auch im Einzelfallmenü; technische Auftragskennungen weiterhin in den Details.
Die gespeicherte 15-Fälle-Sensitivitätsreihe zeigt 1.825.000–5.475.000 kg/Jahr
und die jeweiligen Variantenmengen. Fehlende Mengen bleiben ausdrücklich
unbelegt. Alle 288 überwachten CSV-, JSON- und Hashdateien
der vier betrachteten Aufträge blieben unverändert. Keine neue Optimierung.
Dies ist eine Software-/Darstellungsprüfung, keine neue empirische Modellvalidierung.

Nachweise: [Auswahltests](../../outputs_h2/gui_validation/result_labels_20261103/cohort.xml),
[GUI-, Mengen- und Hashprüfung](../../outputs_h2/gui_validation/result_labels_20261103/label_verification.json),
[ausgeführtes Lesetestskript](../../outputs_h2/gui_validation/result_labels_20261103/verify_labels.py).
Aufruf aus dem OneDrive-Arbeitsverzeichnis, mit `PYTHONPATH` auf das Repository:

```powershell
& 'C:\Forschungsarbeit\Opt_H2_Meric-h2\.venv-gui\Scripts\python.exe' -B -c "import faulthandler, pytest; faulthandler.dump_traceback_later(90, exit=True); raise SystemExit(pytest.main(['C:/Forschungsarbeit/Opt_H2_Meric-h2/gui/checks/cohort_selection_regression.py', '-q', '-x', '-p', 'no:cacheprovider', '--basetemp', 'result_labels_work/test_tmp_02', '--junitxml', 'result_labels_work/cohort.xml']))"
& 'C:\Forschungsarbeit\Opt_H2_Meric-h2\.venv-gui\Scripts\python.exe' -B 'result_labels_work\verify_labels.py'
```
