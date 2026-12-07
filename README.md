# H₂-Forschungsmodell

**Stand 01.12.2026 · Hamburg–Moorburg.** Im standardisierten Großanlagenfall A+ konnte der Standort die vorgegebene Jahresmenge in S0 liefern. S1, S2 und S3 waren unter den gewählten Ausbaugrenzen unlösbar. Für den geplanten Block B sind das Baufeld des realen Elektrolyseprojekts und ein historisches PV-Potenzial dokumentiert. Die lokal verfügbaren PV- und Windflächen sind offen. [A+ mit Laufnachweisen](docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) · [Standortnachweise für Block B](docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

**Technischer Stand 15.11.2026 — manuelle Anlagengrenzen:** Die GUI bietet jetzt gemeinsame PV-/Windflächen, unabhängig aktivierbare Leistungsobergrenzen und eine exakt feste PEM-Leistung für Hamburg und Huelva. Keine Zahlen sind voreingestellt oder aktiviert. Gurobi/HiGHS, Nachfragevarianten, Batterie, Exporte und unabhängige Prüfung sind angebunden. Abnahme und Grenzen stehen im neuen Abschnitt am Dokumentende; ältere Testzählungen gelten für ihre damalige Fassung.

**Arbeitsstand 14.11.2026:** [Phase A ist technisch umgesetzt und geprüft](docs/README.md#aktueller-stand). Getrennte optionale PV-/Windflächenbudgets sind in beiden Solvern, Exporten, GUI und unabhängigem Validator vorhanden. Die realen Standortbudgets bleiben deaktiviert und unbelegt; Kostenparameter und vorhandene Jahresergebnisse bleiben erhalten. Der technische Abschluss umfasst 417 bestandene Tests, keine neue wissenschaftliche Jahresoptimierung. [Technische Abnahme](docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#technischer-abschluss-phase-a--14112026)

**Zwei getrennte Modellstände:** [H2-Modell starten.cmd](<H2-Modell starten.cmd>) öffnet die Entwicklung auf Port 8510. [H2-Altmodell starten.cmd](<H2-Altmodell starten.cmd>) öffnet den gesicherten Stand vor Phase A auf Port 8511; die Kopie liegt unter `C:\Forschungsarbeit\H2_Altmodell_20261112` und hat eigene Eingaben und Ergebnisordner. Ihre Dokumentation bleibt auf dem gesicherten Stand. Die kopierte GUI-Umgebung nutzt weiterhin die vorhandene gemeinsame Conda-Umgebung `h2-model`.

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](docs/DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).


Aktive EU-Konfiguration: `input_data/h2_eu_case_studies_2023_land_dynamic.json`. Optionales Batteriepaket mit den bereits genehmigten H₂-Finanzierungssätzen: `input_data/h2_eu_case_studies_2023_land_battery_dynamic.json` (vorläufig EUR2025, keine vollständige Kostenharmonisierung). Lokaler Aufbereitungsweg: `prepare_eu_local_2023.py`; sechs Eingaben unter `outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/`. Bestehende Aufbereitungsverzeichnisse werden nicht stillschweigend überschrieben.


**Aktiver EU-Stand 19.10.2026:** Auf ausdrücklichen Nutzerauftrag ersetzen stündliche Electricity-Maps-Direct-Faktoren die bisherigen statischen Betriebsreferenzen für Hamburg und Huelva. Sechs D0/D1/D2-Inputs sind aktiv; Runner und Validator prüfen den registrierten Quellenvertrag. Aktive GUI-Ansichten bewerten gespeicherte Betriebspläne mit derselben Reihe und erhalten ihre Originaldaten. Kostenoptimierung und regulatorische Faktoren bleiben unverändert. Direct-Netzstrombeitrag mit dokumentierten Grenzen, keine vollständige H₂-LCA. Einzelheiten und tatsächliche Prüfungen stehen in [DYNAMISCHE_EMISSIONEN.md](docs/DYNAMISCHE_EMISSIONEN.md#aktive-integration).

Das Modell optimiert Auslegung und Stundenbetrieb als LP ohne Batterie und als MILP mit konfigurierter Batterie.

Die zentrale Projektdokumentation liegt unter **[docs/](docs/README.md)**. Zu Beginn eines neuen Arbeitsblocks die Projektübersicht und den Forschungsplan lesen.

- [Projektübersicht](docs/README.md)
- [Forschungsarbeitsplan und nächste Schritte](docs/FORSCHUNGSARBEITSPLAN.md)
- [Modell und Methodik](docs/MODELL_UND_METHODIK.md)
- [Fallstudien](docs/fallstudien/README.md)
- [GUI-Bedienungsanleitung](docs/gui/GUI_BEDIENUNGSANLEITUNG.md)
- [Einrichtung und Weitergabe](docs/gui/GUI_UEBERGABE.md)
- [Ordnerstruktur](docs/ORDNERSTRUKTUR.md)

**Start:** `H2-Modell starten.cmd`; auf einem neuen Rechner zuerst `H2-Modell einrichten.cmd`. Die Phase-A-Flächenansicht ist ergänzt. Ein bereits laufender Entwicklungsserver lädt neue Module nach Neustart; der Altmodell-Start bleibt davon getrennt. Wissenschaftliche Inputs und Ergebnisse liegen weiterhin in ihren dokumentierten Ablagen.

**Nächster fachlicher Schritt:** Untersuchungsgrenzen und Verfügbarkeitsjahr für Hamburg und Huelva festlegen, Nettoflächen und Nutzungsrechte belegen, passende Flächenfaktoren und Überschneidungen prüfen. Reale Zahlen und Jahresläufe werden erst nach ausdrücklicher Freigabe aktiviert. [Entscheidungsvorlage Phase A](docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#entscheidung-vor-aktivierung). Der [frühere Erweiterungsplan zu Netzemissionen und Batterie](docs/ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md) bleibt als datierter Entwicklungsverlauf erhalten; seine damaligen offenen Umsetzungsschritte beschreiben nicht den heutigen technischen Stand.


## Optionale Batterieintegration, 20.10.2026

Der H₂-Kern unterstützt die unveränderten Batteriegleichungen aus dem Ammoniakmodell in Gurobi und SciPy/HiGHS als MILP, einschließlich Netzladung und separatem Herkunftskonto. Ohne Batterie bleibt der LP-Pfad bestehen. Export, unabhängige Prüfung und Diagramme sind ergänzt. Die Original-CAPEX von 560 EUR/kWh und 100 EUR/kW sind inzwischen [vorläufig festgelegt](input_data/h2_battery_cost_basis.json). Der vollständige EU-Standortvertrag einschließlich Preisbasis und Finanzierung bleibt offen; bestehende Konfigurationen bleiben ohne Batterie. Es wurden nur kurze künstliche Softwarefälle gerechnet.

[Übernahmevertrag, Quellen und Grenzen](docs/ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md).


## Neuer GUI-Batterieanschluss, 20.10.2026

Neue EU-Berechnungen bieten eine aktivierte, abwählbare Batterieoption für gemeinsame Auslegungs- und Betriebsoptimierung. Das separate Paket `input_data/h2_eu_case_studies_battery_dynamic.json` verwendet die genehmigten H₂-Finanzierungssätze und die vorläufigen Original-CAPEX; Batterie EUR 2025 und übrige Modellkosten EUR 2023 bleiben sichtbar getrennt. Bestehende Standortinputs und Ergebnisse bleiben erhalten. Unter **Betrieb → Batterie & CO₂-Konto** stehen Stundenkurven, Tabelle und CSV bereit. Fachmethodik und Aussagegrenzen des Kontos: `docs/DYNAMISCHE_EMISSIONEN.md` (im Dokumentationsordner `DYNAMISCHE_EMISSIONEN.md`). Frühere Abschnitte ohne aktivierten GUI-Anschluss sind historische Entwicklungsstände. Die technische Prüfung ist im zugehörigen Nachweis dokumentiert; kein vollständiger wissenschaftlicher Jahreslauf wird dadurch behauptet.



## Phase A: Gemeinsame Flächen vorbereitet (14.11.2026)

Für Hamburg–Moorburg und Huelva–La Rábida sind identische PV-/Windbudgets und Flächenfaktoren in `common_land_use` vorbereitet. Räumlich gelten nur die jeweiligen Industrieareale. Alle vier Zahlen bleiben `null`, der gemeinsame und die bisherigen Standort-Flächenverträge bleiben deaktiviert. 43 neue Konfigurationsprüfungen bestanden; keine Optimierung. Kosten, Modellgleichungen, Wetter/Preise, WACC und das separat aufrufbare Altmodell bleiben unverändert.

Die [Recherche und konkrete Entscheidungsvorlage](docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#phase-a-gemeinsame-industrieareal-budgets--entscheidungsvorlage-14112026) enthält Literaturwerte und eine ausdrücklich hypothetische Planungsalternative. Ein an beiden Arealen realisierbares positives PV-/Wind-Flächenpaar ist noch nicht nachgewiesen. Zahlenfreigabe und spätere Rechenfreigabe stehen aus.


## Phase A: Manuelle Anlagengrenzen und feste PEM-Leistung (15.11.2026)

Unter **Neu berechnen → Anlagen- und Flächenbegrenzungen** können beide EU-Standorte denselben manuellen Vertrag erhalten: PV-/Windfläche und direkte Leistung unabhängig begrenzen, PEM exakt fixieren, gemeinsame Jahresnachfrage festlegen. Keine Zahlen sind voreingestellt. Quellengebundene bestehende Grenzen bleiben erhalten; widersprechende Eingaben werden abgewiesen. Kosten, WACC, historische Quellen und Altmodell bleiben unverändert.

Die neuen gespeicherten Ergebnisfelder zeigen Vorgaben, effektive Grenzen und Auslastung einschließlich PEM-Volllaststunden. Ein als unlösbar bestätigter Fall erhält einen eigenen Nachweis. Die GUI bearbeitet anschließend die übrigen Fälle. Manuelle Flächen sind standardisierte Annahmen, kein lokaler Flächennachweis. Methodik, Bedienung, genaue Dateiliste und aktuelle Softwaretests stehen in den jeweiligen bestehenden Eigentümerdokumenten und im neuen Abschnitt der EU-Fallstudie. Keine wissenschaftlichen Jahresoptimierungen wurden gestartet.
