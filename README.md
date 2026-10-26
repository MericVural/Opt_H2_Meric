# H₂-Forschungsmodell

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](docs/DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).


Aktive EU-Konfiguration: `input_data/h2_eu_case_studies_2023_dynamic.json`. Optionales Batteriepaket mit den bereits genehmigten H₂-Finanzierungssätzen: `input_data/h2_eu_case_studies_2023_battery_dynamic.json` (vorläufig EUR2025, keine vollständige Kostenharmonisierung). Lokaler Aufbereitungsweg: `prepare_eu_local_2023.py`; sechs Eingaben unter `outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/`. Bestehende Aufbereitungsverzeichnisse werden nicht stillschweigend überschrieben.


**Aktiver EU-Stand 19.10.2026:** Auf ausdrücklichen Nutzerauftrag ersetzen stündliche Electricity-Maps-Direct-Faktoren die bisherigen statischen Betriebsreferenzen für Hamburg und Huelva. Sechs D0/D1/D2-Inputs sind aktiv; Runner und Validator prüfen den registrierten Quellenvertrag. Aktive GUI-Ansichten bewerten gespeicherte Betriebspläne mit derselben Reihe und erhalten ihre Originaldaten. Kostenoptimierung und regulatorische Faktoren bleiben unverändert. Direct-Netzstrombeitrag mit dokumentierten Grenzen, keine vollständige H₂-LCA. Einzelheiten und tatsächliche Prüfungen stehen in [DYNAMISCHE_EMISSIONEN.md](docs/DYNAMISCHE_EMISSIONEN.md#aktive-integration).

Lineares Optimierungsmodell für kostenminimale Wasserstoffproduktion unter modellierten RED-III-Stromversorgungskriterien.

Die zentrale Projektdokumentation liegt unter **[docs/](docs/README.md)**. Zu Beginn eines neuen Arbeitsblocks die Projektübersicht und den Forschungsplan lesen.

- [Projektübersicht](docs/README.md)
- [Forschungsarbeitsplan und nächste Schritte](docs/FORSCHUNGSARBEITSPLAN.md)
- [Modell und Methodik](docs/MODELL_UND_METHODIK.md)
- [Fallstudien](docs/fallstudien/README.md)
- [GUI-Bedienungsanleitung](docs/gui/GUI_BEDIENUNGSANLEITUNG.md)
- [Einrichtung und Weitergabe](docs/gui/GUI_UEBERGABE.md)
- [Ordnerstruktur](docs/ORDNERSTRUKTUR.md)

**Start:** `H2-Modell starten.cmd`; auf einem neuen Rechner zuerst `H2-Modell einrichten.cmd`. Aktueller GUI-Stand: U2 mit den Korrekturen vom 13.10.2026; U3/U4 bleiben offen. Wissenschaftliche Inputs und Ergebnisse liegen weiterhin in ihren dokumentierten Ablagen.

**Aktueller Planungsauftrag:** [Dynamische Netzemissionen, Batterie und GUI-Rechenweg](docs/ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md); Methoden-/Quellenprüfung ist der nächste Schritt, Umsetzung und Datenfreigaben stehen aus.


## Optionale Batterieintegration, 20.10.2026

Der H₂-Kern unterstützt die unveränderten Batteriegleichungen aus dem Ammoniakmodell in Gurobi und SciPy/HiGHS als MILP, einschließlich Netzladung und separatem Herkunftskonto. Ohne Batterie bleibt der LP-Pfad bestehen. Export, unabhängige Prüfung und Diagramme sind ergänzt. Die Original-CAPEX von 560 EUR/kWh und 100 EUR/kW sind inzwischen [vorläufig festgelegt](input_data/h2_battery_cost_basis.json). Der vollständige EU-Standortvertrag einschließlich Preisbasis und Finanzierung bleibt offen; bestehende Konfigurationen bleiben ohne Batterie. Es wurden nur kurze künstliche Softwarefälle gerechnet.

[Übernahmevertrag, Quellen und Grenzen](docs/ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md).


## Neuer GUI-Batterieanschluss, 20.10.2026

Neue EU-Berechnungen bieten eine aktivierte, abwählbare Batterieoption für gemeinsame Auslegungs- und Betriebsoptimierung. Das separate Paket `input_data/h2_eu_case_studies_battery_dynamic.json` verwendet die genehmigten H₂-Finanzierungssätze und die vorläufigen Original-CAPEX; Batterie EUR 2025 und übrige Modellkosten EUR 2023 bleiben sichtbar getrennt. Bestehende Standortinputs und Ergebnisse bleiben erhalten. Unter **Betrieb → Batterie & CO₂-Konto** stehen Stundenkurven, Tabelle und CSV bereit. Fachmethodik und Aussagegrenzen des Kontos: `docs/DYNAMISCHE_EMISSIONEN.md` (im Dokumentationsordner `DYNAMISCHE_EMISSIONEN.md`). Frühere Abschnitte ohne aktivierten GUI-Anschluss sind historische Entwicklungsstände. Die technische Prüfung ist im zugehörigen Nachweis dokumentiert; kein vollständiger wissenschaftlicher Jahreslauf wird dadurch behauptet.

