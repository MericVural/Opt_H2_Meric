# Dynamische Netzemissionen

<a id="modelljahr-2023"></a>
## 2023-Umstellung vom 25.10.2026: bereitgestellte lokale Quellen integriert

**Nutzerauftrag und Freigabe:** Das Modell künftig auf 2023 aufbauen, ausschließlich bereitgestellte Dateien aus `docs/2023 Wetter_Netz_Emmissionen` integrieren, nichts herunterladen. Die 24 geschätzten deutschen Emissionsstunden wurden mit „Ja, Originalwerte mit Schätzstatus verwenden“ ausdrücklich akzeptiert. Zur Kosten-/WACC-Ausrichtung lautet die Antwort „Wenn du die quellen auch belegen kannst dann auf 2023 abstimmen“, anschließend ausdrücklich mit der 2023-Integration weitermachen. Quellenbelegte vorhandene Werte werden weiterverwendet; keine unbestätigten Ersatzwerte oder umetikettierten Jahresangaben.

### Aktive Einbindung und Kalender

`input_data/h2_eu_case_studies_2023_dynamic.json` ist der native EU-Standard, `eu_2023` die aktuelle GUI-Studie. Beide Standorte und D0/D1/D2 sind ausführbar. Das optionale Batteriepaket liegt in `h2_eu_case_studies_2023_battery_dynamic.json`. 2024 bleibt mit ursprünglichen Eingaben/Ergebnissen als historischer Fall sichtbar; Namibia und seine registrierten Ergebnis-/Sensitivitätspfade bleiben erhalten. Alte Abnahmen weiter unten gelten für ihren damaligen Stand.

Beide lokalen Kalender umfassen **2022-12-31 23:00 UTC inklusive bis 2023-12-31 23:00 UTC exklusiv**, also 8.760 Stunden. Speicherung als Intervallbeginn `[t,t+1h)`, Berlin/Madrid für Nachfrage und Monatszuordnung; keine Umbenennung oder zeilenweise Verschiebung anderer Jahre. Bei unverändert 3.650.000 kg H₂/Jahr ergeben sich D0 8.760, D1 4.380 und D2 3.120 aktive Lieferstunden. Die bisherigen Modellgleichungen und regulatorischen Konstanten bleiben erhalten.

### Dateien, Verarbeitung und nachgewiesene Grenzen

- **Wetter:** beide gelieferten Open-Meteo-CSV-Dateien mit je 8.784 UTC-Zeitpunkten einschließlich Jahresrand. Alle benötigten 8.760 Intervalle samt Endgrenze vorhanden, sechs Wetterfelder/Einheiten vollständig geprüft. ERA5-Modellauswahl nach Nutzer-/Ordnerbezeichnung; der CSV-Header selbst speichert keinen `models=era5`-Abfrageparameter. Bestehende Adaptierung: Temperatur/Wind/Druck als Mittel aus Anfang/Ende, Strahlung aus dem folgenden Stempel, Sonnenposition zur Intervallmitte; Druck hPa → Pa. PV und Wind mit den bisherigen Anlagenmodellen und den tatsächlichen Wettergitterkoordinaten berechnet. Netzverbindungen während der Profilberechnung technisch blockiert.
- **SMARD Deutschland/Luxemburg:** 8.760 Preiswerte, **301 negative Stunden**, Minimum −500 EUR/MWh; unverändert übernommen. Alle lokalen Startlabels passen zum geordneten vollständigen Berliner Kalender. Die Endlabels des gelieferten Exports sind naive lokale Startzeit +1 h, auch bei Sommer-/Winterzeit; sie werden nicht als zweite UTC-Achse interpretiert.
- **Ember Spanien:** 8.760 Zielstunden, sämtliche Auszugszeilen feldgleich im vollständigen mitgelieferten Elternexport gefunden. UTC und lokale Madrid-Zeit geprüft; echte Nullpreise erhalten, keine negativen Stunden. Ursprüngliche Abrufadresse/-zeit nicht mitgeliefert; kein unabhängiger OMIE-Abgleich und kein Download.
- **Preisbasis:** Quellenjahr und Zielpreisjahr sind 2023; Faktor **1**, kein 2024-HICP-Deflator. Die Reihe bleibt ein Großhandelspreis ohne unbereitgestellte Endkundenaufschläge.
- **Electricity Maps:** je eine Randstunde aus 2022 plus 8.759 Stunden aus 2023. Ausschließlich Originalfeld `Carbon intensity gCO₂eq/kWh (direct)`, numerischer Einheitenfaktor zu kgCO₂e/MWh =1. Originalwerte, Quellenhashes, CSV-Zeilennummern, Zeittexte und Qualitätskennzeichen bleiben erhalten. DE: **8.736 SourceNotEstimated + 24 SourceEstimated**; ES: **8.760 SourceNotEstimated**. Die DE-Schätzstunden liegen am 15.04.2023 00–20 UTC und 04.07.2023 21–23 UTC, Methode `ESTIMATED_FORECASTS_HIERARCHY`. Die Freigabe gilt genau diesen gelieferten Werten, ohne Interpolation oder Aufwertung zu Messwerten. In der GUI sichtbar, in Quellenvertrag und Stundenexport erhalten.

### Technologie und Finanzierung: Quellenjahr ausdrücklich erhalten

Die beigefügte `Quellenuebersicht_Technik_CAPEX_WACC_Forschungsarbeit.xlsx`, Blatt „Parameter und Belege“, bestätigt das vorhandene Brandt-Technikpaket EUR2023 (u. a. Zeilen 5–31). Zeilen 32–37 bezeichnen WACC ausdrücklich als Finanzjahr 2021 bzw. Ableitung daraus; 2023 ist das Veröffentlichungsjahr des IRENA-Anhangs. Die lokal erneut geprüfte Steffen-Datenbank enthält 196 DE/ES-Einträge aus Finanzjahren 2000–2020, keine aus 2023. Andere bereits archivierte Alternativen haben ungelöste Real-/Nominalvergleichbarkeit. Deshalb keine unbelegte neue WACC-Reihe.

Zeilen 40–42 der Quellenübersicht führen die optionale Batterie mit 560 EUR2025/kWh, 100 EUR2025/kW und den genehmigten H₂-Standortzinssätzen. Die vorhandene Quellenprüfung nennt offene Herleitung und Komponentenabgrenzung. Deshalb keine erfundene Deflation, kein unbelegter Ersatz-CAPEX und **keine Behauptung vollständiger Kostenharmonisierung**. Das Zeitreihenjahr 2023 ist vereinheitlicht; WACC-/Batteriebasis bleibt eine ausdrücklich dokumentierte Einschränkung. Die regulatorischen Faktoren behalten sachgerecht Bezugsjahr 2020 und werden nicht als operative 2023-Faktoren ausgegeben.

### Reproduzierbarkeit und Abnahme

Adapter: `eu_local_2023.py`; Offline-Aufbereitung: `prepare_eu_local_2023.py`. Alle neun verwendeten Original-CSV-Dateien sind in `input_data/h2_eu_2023_sources.json` per SHA-256 gebunden. Nutzerentscheidung und Jahresgrenzen stehen in `h2_eu_2023_emission_review.json` und `h2_eu_2023_parameter_decision.json`. Die Auswahl und Prüfung der Emissionsreihen erfolgt jahrspezifisch; der bisherige 2024-Adapter wurde nicht geändert.

Die sechs Inputs und ihre Metadaten liegen unter `outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/`. [Aufbereitungsbericht](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/preparation_report.json), [Abnahmebeleg](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/integration_acceptance.json), [Testbericht](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/integration_tests.xml), [GUI-Prüfung](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/gui_check.json).

**243 gezielte Tests bestanden**: Kalender/Lieferprofile, Werte-/Flag-Erhalt, falsches Jahr/verschobene Zeitreihe, Quellenmanipulation, native Runner, unabhängiger Validator und aktuelle Laufkopien für beide Standorte. Die anfänglichen Testprobleme durch zu lange bzw. nicht beschreibbare Sandbox-Temppfade wurden durch einen kurzen expliziten Testpfad behoben; keine wissenschaftlichen Daten dazu geändert. Streamlit-AppTest bestätigt 2023 als Vorauswahl und den sichtbaren Schätzstatus ohne Optimierungsstart. Kleine synthetische Runner-Regressionsfälle prüfen Softwareintegration; keine neuen 2023-Jahresoptimierungen und keine 2023-LCOH-Ergebnisbehauptung. Softwareprüfung ist keine empirische Anbietervalidierung. Der Direct-Netzstrombeitrag bleibt eine begrenzte Anbieterreferenz, keine vollständige H₂-LCA oder Zertifizierung.


**Ergebnisstand nach Nutzerreset19.10.2026:** Bisherige Hamburg-/Huelva-Analysen sind gelöscht; ihre GUI-Ansichten zeigen ausschließlich danach neu berechnete Fälle. Namibia ist unverändert erhalten. Eingabedaten und dynamische Quellenverträge bleiben aktiv. Einzelheiten und Prüfgrenzen im letzten Abschnitt dieser Datei.

**Stand: 19. Oktober 2026.** Einzige Fachdatei für Entscheidungen, Quellenprüfung, Datenaudit und Implementierungsplan dieses Themas. Das zentrale projektweite [Quellenregister](Quellen.md) bleibt verbindlich; technische Originale und Prüfberichte liegen weiterhin in ihren vorhandenen Ablagen.

[Aktive EU-Basis 2023](#modelljahr-2023) · [Prüfstand 2024](#status) · [Bilanz](#bilanz) · [Kalender](#kalender) · [Dateien und Lücke](#daten) · [GGC](#ggc) · [Electricity Maps](#electricitymaps) · [SHRECC-Paper](#shrecc-paper) · [SHRECC-Software](#shrecc-software) · [Implementierung](#implementierung) · [Freigabe](#freigabe) · [Nachweise](#nachweise)

<a id="status"></a>
<a id="1-aktueller-stand"></a>
## 1. Historischer Prüfstand für das EU-Modelljahr 2024

Die folgenden Zahlen gehören zur 2024-Bewertung. Die aktive EU-Faktorkette und ihre Quellenflags stehen im Abschnitt [Modelljahr 2023](#modelljahr-2023).

| Teil | Belegter Stand |
|---|---|
| Bilanzentscheidung | Netzbezug einschließlich Stromaustausch bewerten. Electricity Maps Direct wird als eigene, begrenzte Verbrauchsreferenz verwendet; der GGC-Pfad bleibt separat. |
| Optimierung | Bestehende Kostenoptimierung, Auslegung und gespeicherter Betrieb unverändert; kein neuer Solverlauf. |
| Zielkalender | Lokales Jahr 2024 beider Standorte; UTC `[2023-12-31T23Z,2024-12-31T23Z)`, je 8.784 Intervalle. |
| Electricity-Maps-Daten | Vier Original-CSVs aus dem benannten Snapshot 2026-02-10; je Standort eine Stunde aus 2023 plus 8.783 aus 2024. Alle ausgewählten Quellenflags `false`. |
| Software | Aktive Integration mit 130 Modell-/Vertragstests, 19 GUI-Adaptertests und zwei echten GUI-Prüfungen bestanden; zusätzliche 53 Konfigurations-/Runnerprüfungen nach der Pfadtrennung bestanden. Historische Adapterprüfungen bleiben separat erhalten. |
| Tatsächliche Neubewertung | Sechs archivierte D0-Fälle S0/S1/S2 für Hamburg und Huelva bewertet; alle 52.704 Stundenprodukte zusätzlich aus Originalzahlen nachgerechnet. [Ergebnisse und Rechenweg](#em-ergebnisse). |
| Datenintegrität | 117 überwachte Quellen-, Archiv-, Input-, Code- und Vertragsdateien unverändert; keine Imputation. |
| Aktive Modellinputs / GUI | Sechs dynamische D0/D1/D2-Inputs aktiv. Neue EU-Läufe prüfen die vollständige Quellenkette vor dem Solver. Die aktive GUI bewertet 305 gespeicherte Ergebniszeilen mit demselben Direct-Vertrag einschließlich Stunden-/Exportansicht. |
| GGC | Je Zone weiterhin eine leere Consumption/Operational-Stunde und offene Quellen-/Qualitätsfragen. Die Electricity-Maps-Auswertung füllt keine GGC-Lücke. |

Die dynamische **Bewertung ist im aktiven EU-Modellpfad integriert** und auf gespeicherte Betriebspläne angewendet. Die Kennzahl ist der vom Anbieter berichtete Direct-Netzstrombeitrag, keine vollständige H₂-LCA und kein Zertifizierungsnachweis. Der dynamische Datenpfad für neue EU-Läufe und Ergebnisansichten ist inzwischen aktiviert. Die umfassende interaktive GUI-Pipeline vom Rohdatenimport bis zum letzten Rechenschritt bleibt ein eigener Arbeitsschritt.

<a id="datenverwendung"></a>
### Aktueller Rechenweg mit Electricity Maps

```mermaid
flowchart TD
    A["1. Original-CSVs DE/ES für 2023 und 2024"] --> B["2. Direct-Spalte auswählen; UTC und Quellenflags prüfen"]
    B --> C["3. Lokales Modelljahr abbilden: 1 + 8783 Stunden"]
    C --> D["4. Quellenvertrag, Dateihashes und jede Originalzeile prüfen"]
    D --> E["5. Vorhandenen Netzbezug derselben UTC-Stunde zuordnen"]
    E --> F["6. MWh × kg CO₂eq/MWh je Stunde"]
    F --> G["7. Summe; einmal annualisieren; durch gelieferte kg H₂ teilen"]
    G --> H["8. Neue Ergebnisse und Prüfung speichern; Kostenplan unverändert"]
```

Jede Ergebniszeile enthält sowohl die Zeile des vorhandenen Betriebsplans als auch Dateiname, Hash, physische Zeile, Zeitstring, Direct-Rohwert und Qualitätsangabe der Original-CSV. Die Zuordnung erfolgt über dieselbe UTC-Stunde. [Konkretes Stundenbeispiel, sechs Ergebnisse und Reproduktion](#em-ergebnisse).

### Erhaltener GGC-Importweg: weiterhin nur Diagnose

Die zuvor heruntergeladenen GGC-Originaltabellen sind XLSX-Dateien. Daraus erzeugt der Import eine nachvollziehbare **Diagnose-CSV**. Diese enthält die Originalwerte und ihre Herkunft; sie ist derzeit noch kein Modellinput. Der Ablauf unterscheidet den bereits ausgeführten Import von der späteren Emissionsrechnung:

```mermaid
flowchart TD
    A["1. Unveränderte GGC-Originaldatei"] --> B["2. Richtige Zone, Consumption und Operational auswählen"]
    B --> C["3. Stundenlabels prüfen; Faktor mit Originalzelle in CSV erhalten"]
    C --> D{"4. Daten und Methode vollständig freigegeben?"}
    D -->|"derzeit offen"| E["Prüfbericht mit konkreten Lücken; keine Emissionsrechnung"]
    D -->|"erst nach Freigabe"| F["5. Netzbezug je Stunde mal Emissionsfaktor"]
    F --> G["6. Stundenemissionen summieren und annualisieren"]
    G --> H["7. Durch tatsächlich gelieferten Jahres-H2 teilen"]
```

| Datenfeld | Was wird damit gemacht? | Was bleibt dabei nachvollziehbar? |
|---|---|---|
| GGC `Data!A`: `timestamp_utc` | UTC-Zeitlabel lesen und mit den 8.784 Modelllabels vergleichen. Die Intervallposition bleibt bis zum Anbieterbeleg offen. | Original-Excel-Zeitwert, `source_utc_label`, Reihenfolge und Kalender. Keine Verschiebung, keine Zuordnung nur nach Zeilennummer. |
| `Data!B–D`: Zone, Mix, Scope | Für Hamburg `DE_LU`, für Huelva `ES`; jeweils ausschließlich `Consumption / Operational`. | Jede CSV-Zeile nennt `zone`, `mix`, `scope`. Production oder Lifecycle werden nicht als Ersatz eingefügt. |
| `Data!Y`: `total_ghg_emission_intensity` | Den bereits vom Anbieter berechneten Intensitätswert verwenden. Der Zahlenwert bleibt bei `g CO₂e/kWh → kg CO₂e/MWh` gleich. | `source_factor_raw`, `factor_kg_co2e_per_mwh`, Originalzeile und Originalzelle. Keine zusätzliche Addition der Komponenten E:X. |
| `Data!Z`: `unit`, `Data!AA`: Auflösung | Einheit und `Hourly` prüfen; unpassende Daten ablehnen. | Originaleinheit und Umrechnungsfaktor 1 im Bericht. |
| `Data!AB`: `last_updated` | Als Berechnungszeit prüfen. Das Feld gibt keine Auskunft über Actual/Estimated. | Originaldefinition im Bericht; fehlende Qualitätsangaben bleiben `NotReported`. |
| H₂-Ergebnis `hourly_operation.csv:grid_import_mwh` | Später genau die Netzenergie derselben Modellstunde mit dem freigegebenen Faktor multiplizieren. | Parent-Datei und Hash sowie die konkrete CSV-Zeile. MWh sind bereits Intervallenergie; keine zweite Multiplikation mit einer Stunde. |
| H₂-Ergebnis `h2_demand_kg`, `summary.csv` | Tatsächlich gelieferte Stundenmengen und Jahresnenner abgleichen; Annualisierung kontrollieren. | Die Kennzahl bleibt Netzstrombeitrag je geliefertem kg H₂ am 300-bar-Speicherausgang. |

**Konkretes Beispiel der Datenübernahme, noch keine Emissionsrechnung:** In der [DE_LU-Originaldatei](<csv_werte_GGC/DE_LU_GhgEmissionIntensity_Hour_10_17_2026 8_31_54 PM.xlsx>) steht zum Label `2024-01-01T00:00:00Z` in **`Data!Y99`** der Wert **145,6309 g CO₂e/kWh**. In der [Diagnose-CSV](../outputs_h2/eu_case_studies/historical_2024/emissions_diagnostics_20261017/DE_LU/ggc_source_labels_unreleased.csv), Zeile 3 einschließlich Kopfzeile, bleiben `source_factor_raw=145.6309`, `factor_kg_co2e_per_mwh=145.6309` und `source_cell=Data!Y99` erhalten. Die Einheit entspricht **145,6309 kg CO₂e/MWh**. Der Qualitätsstatus lautet `NotReported`; dieses Beispiel bestätigt keine Intervallposition oder wissenschaftliche Freigabe.

Beim davorliegenden Label `2023-12-31T23Z` ist **`Data!Y95` leer**. Die CSV enthält dort ebenfalls ein leeres Feld, keine Null. Die Stunde wird nicht gelöscht. Auch wenn der Netzbezug in einem Fall null ist, entsteht daraus keine Sonderfreigabe eines fehlenden Faktors.

Nach fachlicher Freigabe gilt pro Stunde `Netzenergie [MWh] × Faktor [kg CO₂e/MWh] = Emissionen [kg CO₂e]`. Anschließend wird die Summe genau einmal annualisiert und durch die dazugehörige Jahreslieferung H₂ geteilt. Der Runner erhält dafür in jeder Ergebniszeile Faktor-Rohwert, ursprüngliche Tabellenzelle, Quellenzeitlabel, Status und Datei-Hashes. Der Jahreswert lässt sich somit auf die einzelnen Stunden und Originalzellen zurückführen. Details und Prüfbelege stehen in [§8](#bewertungsrunner).

<a id="bilanz"></a>
## 2. Forschungsfrage und beschlossene Bilanz

Am 17.10.2026 wurde ausdrücklich entschieden, den bezogenen Netzstrom **einschließlich des Stromaustauschs mit anderen Ländern** zu bewerten. Die konkrete Erläuterung unterschied regionale Stromerzeugung von regionalem Stromverbrauch einschließlich grenzüberschreitender Zuordnung. Die bestätigte Antwort lautete: „Ja, Netzstrom einschließlich Stromaustausch bewerten“.

Damit ist für die erste dynamische **Betriebsbewertung** die Verbrauchsperspektive festgelegt. GGC `Operational / Consumption` war der zuerst vorbereitete Quellenpfad (Q021/Q022/Q024). Inzwischen wird die vom Nutzer angefragte Electricity-Maps-Alternative als eigene Direct-Verbrauchsreferenz verwendet (§5a); die GGC-Befunde bleiben erhalten. Die Entscheidung genehmigt weder ungeprüfte Datenwerte noch eigenständig gewählte Ersatz-, Speicher- oder Verlustregeln. Die Eignung des konkreten Datenstands wird getrennt geprüft.

Die bereits bestehende Entscheidung bleibt wirksam: Kostenoptimierung ohne neuen CO₂-Preis, Emissionsgrenze oder Emissionsziel. SHRECC-Strom-LCA ist eine spätere eigene Bewertung; regulatorische Emissionszuordnung bleibt separat.

**Frage:** Wie ändert sich die dem physischen Netzbezug zugeordnete Emissionsmenge vorhandener kostenoptimaler H₂-Betriebspläne, wenn statt der bisherigen statischen Erzeugungsreferenz eine geprüfte stündliche Verbrauchsbewertung verwendet wird?

Dies ist eine nachgelagerte Emissionsneubewertung. Bei gleichem Parent-Fall bleiben Kosten, Auslegung, Betrieb, H₂-Lieferung, regulatorische Bewertung und alle übrigen Eingaben erhalten. Der Vergleich mit der alten EEA-/Eurostat-Referenz verändert potenziell Zeitauflösung, Regionen, Gas-/Inventarkonvention und Handelszuordnung gemeinsam. Er ist deshalb zunächst **ein Methodenvergleich**, kein isolierter Zeiteffekt und keine Aussage über die marginale Wirkung zusätzlicher Nachfrage.

Ergebnisgrößen: Netzstromemissionen in kg CO₂e/a und deren Anteil je geliefertem kg H₂. Funktionelle Referenz bleibt die Lieferung am Ausgang des 300-bar-Speichers. Eine strombezogene LCA kennzeichnet später lediglich einen Netzstrombeitrag; eine vollständige H₂-Produkt-LCA ist nicht freigegeben. Die quellenspezifische Auswertung ist auf die sechs archivierten D0-Fälle S0/S1/S2 für Hamburg und Huelva aus dem Basisarchiv vom 04.10.2026 begrenzt. Der Quellenvertrag wurde vor der Rechnung gebunden; Einzelheiten und tatsächliche Prüfung stehen in §5a. Keine neue Optimierung.

**LCA** bedeutet *Life Cycle Assessment* (Lebenszyklusanalyse). Eine Strom-LCA bezieht je Methode auch Vorketten, Infrastruktur und Verluste ein. Sie ist von der betrieblichen und der regulatorischen Bewertung zu unterscheiden. Eine vollständige H₂-Produkt-LCA erfordert darüber hinaus eine eigene vollständige Systemgrenze und Inventarprüfung.

GGC und SHRECC sind als **getrennte Bewertungen desselben physischen Netzbezugs** kombinierbar: zunächst GGC Operational, später gegebenenfalls GGC Lifecycle und eine eigene SHRECC-Strom-LCA. Jede Reihe erhält eine eigene Quellen-/Methodenkennung. Vollständige Faktoren werden weder addiert noch gemittelt; insbesondere kann Operational plus vollständige LCA direkte Beiträge doppelt zählen. Consumption enthält die zugeordneten Importemissionen bereits. Ein zusätzlicher Handelsaufschlag ist nicht vorgesehen. Auch ein GGC-Mixadapter für SHRECC wäre ein eigener, bislang ungeprüfter Auftrag.

**Isolierter Zeiteffekt:** Zusätzlich wäre eine ausdrücklich definierte konstante Referenz derselben Methode erforderlich. Mittelungsverfahren und Bezugsmenge sind vor Verwendung zu entscheiden. Ein mit dem Anlagen-Netzbezug gewichteter Jahresfaktor wäre für den Test einer Jahresemissionsdifferenz zirkulär. Übereinstimmung zwischen zwei Methoden wäre ein Plausibilitätshinweis; gemeinsame Eingangsdaten und unterschiedliche Grenzen erlauben keine automatische unabhängige Validierungsbehauptung.

<a id="kalender"></a>
## 3. Modellkalender, Raum und Einheiten

Projektinterne Originalbelege: `input_data/h2_eu_case_studies.json`, Standortfelder und Abschnitt `time`; `eu_site_configuration.py:89–92,115–129`; aktive Eingangsdateien und deren Metadaten unter `outputs_h2/eu_case_studies/historical_2024/step19/static_factors_20261003/released_inputs/`.

| Merkmal | Hamburg–Moorburg | Huelva–La Rábida |
|---|---|---|
| Standort-ID | `hamburg_moorburg` | `huelva_la_rabida` |
| Ortszeitzone | `Europe/Berlin` | `Europe/Madrid` |
| Bestehende Marktzone / GGC-Zielzone | `DE_LU` | `ES` |
| Lokaler Zeitraum | 01.01.2024, 00:00 bis 01.01.2025, 00:00 exklusiv | identisch |
| UTC-Beginn inklusiv | `2023-12-31T23:00:00Z` | identisch |
| UTC-Ende exklusiv | `2024-12-31T23:00:00Z` | identisch |
| Letzter Intervallbeginn | `2024-12-31T22:00:00Z` | identisch |
| Intervalle | 8.784, jeweils `[t,t+1h)` | identisch |
| Bisherige Emissionsregion | Nationale deutsche Nettoerzeugungsreferenz | Nationale spanische Referenz einschließlich Inseln, auf Huelva übertragen |

Die sechs aktiven D0/D1/D2-Dateien wurden bei der ursprünglichen Kalenderprüfung an den Endpunkten gegen den Vertrag abgeglichen. Die Stundenanzahl ist im vorhandenen Design und in Sidecars dokumentiert; dies ist keine neue Vollprüfung aller Stunden dieser Dateien.

DE_LU ist zur Hamburger Marktzone passend, aber nicht identisch mit der alten nationalen DE-Emissionsreferenz. ES als gleichlautender Code beweist keine Gleichheit der Insel-/Festlandabgrenzung. Ein nationaler oder zonaler Faktor ist keine Messung am Anlagenanschluss. Diese Unterschiede sind bei Datenübernahme und Ergebnisinterpretation auszuweisen.

Das Modellfeld `grid_emission_factor` erwartet `kg_CO2e/MWh`. Die gelesene GGC-Einheit `gCO2eqPerkWh` entspricht numerisch `kg_CO2e/MWh`. Bei bestätigten SHRECC-Werten in `kg CO₂e/kWh` wäre mit 1.000 zu multiplizieren. Eine Einheitenumrechnung bestätigt weder Gasumfang noch Bilanzgrenze.

<a id="daten"></a>
## 4. Tatsächliche Originaldateien und Dateibefunde

Die Dateien sind XLSX-Arbeitsmappen; eine vorherige CSV-Umwandlung durch Excel ist für den Dateiaudit nicht erforderlich. Aktueller Ablageort: `docs/csv_werte_GGC/`. Alle drei Originale wurden ausschließlich lesend geprüft.

| Datei / Prüfrolle | SHA-256 |
|---|---|
| [DE_LU, Zonen-Audit](<csv_werte_GGC/DE_LU_GhgEmissionIntensity_Hour_10_17_2026 8_31_54 PM.xlsx>) | `859d6b03d8f5b2570b621954d2356ed7ec584072667d0479ee738129722a92b5` |
| [ES, Zonen-Audit](<csv_werte_GGC/ES_GhgEmissionIntensity_Hour_10_17_2026 8_31_07 PM.xlsx>) | `db22915fa72aa720a273f6dc457e112de9a6965001ee80f2d5937a0bc3a2a01a` |
| [DE_LU, zusätzlicher Kontrolltest](<csv_werte_GGC/DE_LU_GhgEmissionIntensity_Hour_10_17_2026 8_46_19 PM.xlsx>) | `4e260ca6c8ed512d1001975cf53e8f10f3c0c491e59d0d75aa4657a75ad1e533` |

### Vollständiger Audit der DE_LU-/ES-Dateien

Die neuen Dateien decken je Zone Zeitlabels von **31.12.2023, 00:00 UTC, bis 01.01.2025, 23:00 UTC** ab. Damit ist das vereinbarte Zielzeitlabelset für beide Standorte vollständig enthalten. Eine weitere Ausweitung des Zeitraums ist für diese Labelabdeckung nicht erforderlich.

| Original | Rohumfang | Operational/Consumption im Ziel-Labelset |
|---|---|---|
| [DE_LU](<csv_werte_GGC/DE_LU_GhgEmissionIntensity_Hour_10_17_2026 8_31_54 PM.xlsx>) | `Data!A1:AB35329`, vier Reihen mit je 8.832 Stundenlabels | 8.784 Labels; **8.783 befüllte Faktoren**, ein fehlender Wert |
| [ES](<csv_werte_GGC/ES_GhgEmissionIntensity_Hour_10_17_2026 8_31_07 PM.xlsx>) | `Data!A1:AB35329`, vier Reihen mit je 8.832 Stundenlabels | 8.784 Labels; **8.783 befüllte Faktoren**, ein fehlender Wert |

Je Reihe liegen 23 Randlabels vor und 25 nach dem Zielset. Keine internen Zeitlücken, Duplikate oder unsortierten Folgen. UTC, Hourly, Zone und Einheit `gCO2eqPerkWh` sind an Metadaten und Zeilen geprüft. Alle **vorhandenen** numerischen Werte sind endlich und nichtnegativ; Nullwerte einzelner Energieträger bleiben erhalten. Die vorhandenen Operational/Consumption-Totals liegen bei DE_LU zwischen 79,3082 und 540,9481, bei ES zwischen 31,4005 und 234,7481 g CO₂e/kWh. Dies sind gelesene Einzelstundenwerte, keine Jahres- oder H₂-Kennzahlen.

### Exakte Lücke und Konsequenz

In **beiden Dateien** ist beim Zeitlabel **`2023-12-31T23:00:00Z`** die Zeile **95** (`Consumption / Operational`) in **E95:Y95** leer: alle 20 Energieträgerkomponenten sowie `total_ghg_emission_intensity`. Bei `Consumption / Lifecycle` gilt dasselbe in Zeile **94**, **E94:Y94**. Die Zeitstempel selbst sind vorhanden. Dies ist eine echte **Wertlücke im Originalexport**, kein weiteres Datumswahl- oder Excel-Anzeigeproblem. Die übrigen Zeilen sind befüllt; auch im Rohbereich wurde keine weitere Wertlücke festgestellt.

Die Production-Reihen enthalten für dieses Zeitlabel Werte, haben jedoch eine andere Bilanzperspektive und werden **nicht** als Ersatz für die genehmigte Consumption-Bewertung verwendet. Ebenso kein Nullsetzen, Übertragen des Nachbarwerts, Interpolieren, Weglassen der Stunde oder Verschieben des Kalenderjahrs. Die genaue Ursache der leeren Consumption-Zeilen ist nicht belegt. Die Dictionary-Definition nennt fehlende Quellenwerte oder geschätzte Intensität als mögliche Gründe eines leeren Totals; sie unterscheidet diese Gründe nicht pro Stunde. Erneute gezielte öffentliche FAQ-/Dokumentationszugriffe lieferten keinen zusätzlichen überprüfbaren Beleg zur konkreten Lücke oder Intervallposition. Daraus folgt keine allgemeine Nichtverfügbarkeit des Anbieters.

**Zeit- und Qualitätsgrenzen bleiben getrennt:** Der Abgleich betrifft weiterhin UTC-Zeitlabels, nicht bereits bestätigte Anfangsintervalle. Explizite stündliche Qualitätsflags fehlen, `last_updated` ist kein Qualitätsstatus; Status im Audit bleibt `NotReported`. Methoden-/Versionierungs- und räumliche Grenzen aus Abschnitten 3 und 5 bleiben offen. Die Datenwahl einschließlich Randstunden ist jetzt richtig ausgeführt; die weitere Arbeit betrifft die konkrete Quellen-/Methodenklärung.

### Begrenzte Relevanzprüfung an vorhandenen Basisexporten

Nur zur Einordnung des fehlenden Zeitlabels wurden die ersten Stundenzeilen der **sechs vorhandenen D0-Basisexporte vom 04.10.2026** gelesen und gegen ihre Metadaten geprüft. Keine Emission neu berechnet, kein Parent-Versuchsplan freigegeben, kein Solver gestartet. Beim Modellzeitlabel `2023-12-31T23Z` enthalten sie folgenden Netzbezug:

| Standort | S0 | S1 | S2 |
|---|---:|---:|---:|
| Hamburg | 44,599368561881356 MWh | 0 MWh | 0 MWh |
| Huelva | 22,671345685623017 MWh | 0 MWh | 0 MWh |

Das sind direkte Werte aus `grid_import_mwh`, bereits Intervallenergie ohne erneute Multiplikation mit der Zeitdauer. Die Lücke darf daher nicht pauschal für alle Basisfälle als wirkungslos behandelt werden. Eine endgültige Verbindung zu GGC setzt die bestätigte Intervallposition voraus; die Nullen der vier S1-/S2-Zeilen sind keine Freigabe eines erfundenen Faktors. [Pfade, Datei-Hashes und reine Erstzeilenprüfung](literatur/materialien/emissions_complete_20261017/missing_hour_imports.json).

### Zusätzlicher DE_LU-Kontrolltest mit früherem Beginn

Der neue Export umfasst laut `Metadata` UTC **30.12.2023, 00:00 bis 02.01.2025, 23:59:59**; enthaltene Zeitlabels reichen bis 02.01.2025, 23:00. `Data!A1:AB35521` enthält 35.520 Datenzeilen, also vier Gruppen mit je 8.880 Stundenlabels. Gegenüber der vorherigen DE_LU-Datei kommen ausschließlich 48 Randlabels hinzu.

Die leere Stunde bleibt **`2023-12-31T23:00:00Z`**: Consumption/Lifecycle in Zeile 190 und Consumption/Operational in Zeile 191, jeweils **E:Y einschließlich aller 20 Komponenten und Total leer**. Production ist befüllt. Weitere Lücken dieser numerischen Felder wurden in den Gruppen nicht festgestellt. Der größere Zeitraum behebt und verschiebt die Lücke somit nicht.

Ein unabhängiger XML-/Dezimalvergleich bestätigt für alle **8.832 überlappenden Consumption/Operational-Totals** exakte Gleichheit: 8.831 identische Zahlen und einmal beidseits fehlend; **0 geänderte Werte**. `latest_data_update_utc` ist in beiden Dateien `2026-07-24T00:22:36Z`. Die relevanten Excel-Zellen wurden zusätzlich mit openpyxl lesend geprüft. Daraus folgt keine bewiesene Ursache des Anbieterverhaltens und keine belegte Intervallposition.

[Vergleichsbericht mit Originalhashes](literatur/materialien/emissions_consolidate_20261017/de_export_comparison.json) und [unverändertes ausgeführtes Leseskript als Snapshot](literatur/materialien/emissions_consolidate_20261017/compare_de_exports.py.txt). Der Snapshot bewahrt die Ausführungsversion; er wird nicht über historischen Berichtspfaden erneut ausgeführt.

### Direkter Vergleich der drei Hamburger Zeitachsen am 18.10.2026

Geprüft wurden die beiden vom Nutzer unter `docs/CSV_Datein_WETTER_NETZ/csv_netzbezug_wetter_2024_20261018/Hamburg_Moorburg/` abgelegten CSV-Kopien sowie der oben gebundene DE_LU-Kontrollexport. Die CSV-Hashes stimmen mit den ursprünglichen aufbereiteten Dateien überein. [Lesender Vergleich mit vollständigen Pfaden, Hashes und beiden bedingten Zuordnungen](literatur/materialien/timestamp_compare_20261018/comparison.json).

| Datenreihe | Erste / letzte UTC-Zeit | Belegte Bedeutung |
|---|---|---|
| `02_Profile_Strompreise/hamburg_moorburg_profiles_prices_unreleased.csv` | 31.12.2023 23:00 / 31.12.2024 22:00 | 8.784 Stundenanfänge |
| `01_Wetter/hamburg_moorburg_weather_midpoints.csv` | 31.12.2023 23:30 / 31.12.2024 22:30 | 8.784 Stundenmitten |
| GGC Consumption/Operational im Kontrollexport | 30.12.2023 00:00 / 02.01.2025 23:00 | 8.880 UTC-Quellenlabels; Position innerhalb des Intervalls ungeklärt |

Für alle 8.784 Zeilen gilt exakt `Wetterzeit = Profilzeit + 30 Minuten`. Das ist die vorhandene Verarbeitung in `eu_historical_data.py:138–198` und `prepare_eu_historical_data.py:171–205`: Wetter auf Stundenmitte, PV-/Windberechnung damit, Profile anschließend auf Stundenbeginn. Ein gemeinsamer zusätzlicher Schlüssel kann daher `interval_start_utc = Profilzeit` bzw. `Wetterzeit − 30 Minuten` sein. Originalzeitstempel und Datenwerte bleiben erhalten; keine Neuberechnung oder Interpolation erforderlich.

Für GGC wurden **nur diagnostisch, ohne Übernahme einer Annahme**, zwei mögliche Positionen geprüft. Wären die Labels Stundenanfänge, wären alle 8.784 Ziel-Labels vorhanden, aber nur 8.783 Totals befüllt: `Data!Y191` beim Label 31.12.2023 23:00 bleibt leer. Wären die Labels Stundenenden, würde für Modellbeginn `t` das GGC-Label `t+1h` gelten; diese Auswahl enthält 8.784 numerische Totals ohne Lücke, beginnend bei `Data!Y195` zum 01.01.2024 00:00. Die Vollständigkeit der zweiten Auswahl beweist deren fachliche Richtigkeit nicht. `Metadata!B15` belegt UTC, `Dictionary!A2:E2` spezifiziert keine Intervallposition.

Nächster notwendiger Beleg ist die GGC-Definition des Intervallanfangs/-endes. Erst danach kann direkt zugeordnet bzw. bei belegten Endlabels eine nachvollziehbare Adaptererweiterung erstellt werden. Ein fehlender benötigter Faktor wäre beim Anbieter zu klären. Die Originale wurden nicht geändert; keine Stundenverschiebung als gültig übernommen, keine Faktoren freigegeben und keine Emissionen berechnet. Sonstige Qualitäts-/Methodenfragen bleiben gesondert offen.

### Gezielter Anbieterbeleg zur Intervallposition, 18.10.2026

Ein neuer offizieller Hinweis wurde in **Q026, Elia Open Data, Datensatz `ods192`** gefunden: Das Feld `datetime` wird im Feld- und JSON-Schema als **„Time at which the interval starts.“** definiert. Der Datensatz betrifft historische belgische Produktions-/Verbrauchsintensitäten, nennt Green Grid Compass als Herausgeber und hat stündliche Auflösung. Die Schemaaussage wurde in der Suchindexdarstellung der offiziellen Seite gelesen; der unmittelbare Seitenabruf zeigte die Beschreibung/Schemahülle mit einem technischen Hinweis. [Offizielle Datensatzseite](https://opendata.elia.be/explore/dataset/ods192/).

**Geltungsgrenze:** Das ist ein Hinweis auf Intervallanfänge in diesem belgischen Datenprodukt, kein Beleg für das anders benannte Feld `timestamp_utc` unserer DE_LU-/ES-XLSX-Exporte. Region, Auslieferung und Zeitdarstellung sind nicht identisch; eine Übertragung wird nicht vorgenommen. Die erneute gezielte GGC-/traXes-Prüfung einschließlich URL-Varianten ohne Bindestrich lieferte keinen direkten Exportbeleg. Werkzeugzugriffsfehler belegen keine allgemeine Nichtverfügbarkeit.

**Konkrete vorbereitete Anbieterfrage:** Bezeichnet timestamp_utc im historischen stündlichen GGC-XLSX-Export (DE_LU und ES, Datenjahr 2024, Consumption/Operational) den Beginn oder das Ende der Stunde? Bezieht sich 2024-01-01T00:00:00Z auf [00:00,01:00) UTC oder auf [2023-12-31 23:00,2024-01-01 00:00) UTC? Gilt die im Elia-Datensatz ods192 dokumentierte Intervallanfang-Konvention auch für diese XLSX-Exporte? Bitte bestätigen Sie dies mit einem Dokumentationsverweis oder einer schriftlichen Erläuterung.

Q027, die [offizielle FfE-Projektseite](https://www.ffe.de/en/projects/green-grid-compass-stuendlich-aufgeloeste-daten-zur-stromerzeugung-in-europaeischen-stromgebotszonen/), benennt die methodische Projektrolle und öffentliche Projektkontakte. Der Kontakt dient der gezielten Klärung; es wurde keine Nachricht versendet. Eine schriftliche Antwort bzw. eine eindeutige Exportdokumentation ist mit Datum und Geltungsbereich zu archivieren, bevor die Zuordnung umgesetzt wird. [Prüfprotokoll und vorbereitete Frage](literatur/materialien/ggc_provider_check_20261018/provider_check.json). Keine Quelldatenänderung, Zeitverschiebung oder Faktorenfreigabe.

### Festgelegte Arbeitsannahme: GGC-Zeitlabel als Stundenanfang, 18.10.2026

Für die weitere Vorbereitung wurde auf Nutzerentscheidung folgende **methodische Arbeitsannahme** festgelegt: `timestamp_utc = t` der stündlichen GGC-XLSX-Reihe bezeichnet das Intervall `[t,t+1h)`; es erfolgt keine Stundenverschiebung. Begründung ist die erwartete einheitliche Zeitkonvention der GGC-Datenprodukte und der begrenzte offizielle Hinweis aus Q026. **Die Nutzerentscheidung ist keine externe Evidenz:** Q026 spezifiziert unmittelbar nur `datetime` des belgischen Elia-Datensatzes; eine ausdrückliche Anbieterbestätigung für die DE_LU-/ES-XLSX-Auslieferung bleibt offen. Der Status lautet `angenommener Intervallbeginn`, nicht `vom Anbieter verifiziert`.

Die Entscheidung umfasst ausschließlich die vorläufige Intervallposition. Sie genehmigt keine Lückenfüllung, Datenersetzung, Methoden-/Qualitätsfreigabe oder vollständige H₂-Emissionsrechnung. Bei dieser Zuordnung bleibt das erste Zielintervall `[2023-12-31T23Z,2024-01-01T00Z)` ohne Consumption/Operational-Total: im DE_LU-Kontrollexport `Data!Y191` leer, im vorherigen DE_LU-/ES-Zonenexport jeweils `Data!Y95`. Daher 8.783 vorhandene von 8.784 benötigten Faktoren je geprüfter Zone. Für Wetter/Profil bleibt die belegte Zuordnung über Stundenmitte/Stundenbeginn erhalten.

Der vorhandene Adapter-/Bewertungsrunner erhält keine erfundene Verifikationsangabe. `interval_position_verified` und `scientific_release` bleiben unverändert; die Anbieterbestätigung, die konkrete Wertlücke sowie die übrigen Qualitäts-/Methodenfragen werden getrennt weiterverfolgt. Diese Festlegung ist eine dokumentierte Arbeitsannahme, keine neue Anbieter-Spezifikation und keine Freigabe der bisherigen offenen Prüfungen.

### Exportvertrag: belegte Angaben und verbleibende Lücken

- `Dictionary!A2:E2` beschreibt den Zeitstempel eines Messintervalls in UTC; `Metadata.timestamp_timezone=UTC` bestätigt die Zeitzone. **Intervallanfang oder Intervallende sind nicht ausdrücklich spezifiziert.** `period_end_utc=23:59:59` beweist keine Intervallposition. Keine Zeitverschiebung oder erfundene Intervallbeginn-Metadaten verwendet.
- `total_ghg_emission_intensity` liegt in Spalte Y; Mix/Scope stehen in C/D. Das Dictionary beschreibt die Summe der Quellenbeiträge, nennt aber bei fehlenden Quellenwerten **oder geschätzter Intensität** ein leeres Total. Der konkrete Grund lässt sich pro Stunde nicht unterscheiden. Weder Komponenten aufsummieren noch Production einsetzen, um eine fehlende Consumption-Intensität zu erzeugen.
- Es fehlen explizite stündliche Actual-/Estimated-Flags. `last_updated` bezeichnet Berechnungszeit, keinen Qualitätsstatus. Vorhandene Totals sind deshalb nicht automatisch `Actual`; Auditstatus bleibt `NotReported`.
- Exportdatum und Datenupdate belegen nicht die verwendete Statistik-, Faktoren-, Mapping- oder Server-Codeversion. Technischer Dateiaudit und wissenschaftliche Eignung bleiben getrennte Nachweise.

<a id="ggc"></a>
## 5. GGC: Quellen, Methode und Aussagegrenzen

### Portal und API, Q021/Q022

- **Q021:** Green Grid Compass (50Hertz, Elia, TenneT und FfE): [DE/LU-Ansicht](https://www.greengrid-compass.eu/zone/DE_LU), [Methodenseite](https://www.greengrid-compass.eu/methodology), [FAQ](https://www.greengrid-compass.eu/faq), [Download](https://www.greengrid-compass.eu/download) und [Nutzungsbedingungen](https://www.greengrid-compass.eu/terms-of-use). Dynamische Seiten im Browser gelesen; Abrufstand 17.10.2026, kein eingefrorener Softwarestand.
- **Q022:** traXes/Elia Group, Green Grid Compass API 1.0.0: [Übersicht](https://www.traxes.io/service/green-grid-compass/1.0.0/overview), [technische Dokumentation](https://www.traxes.io/service/green-grid-compass/1.0.0/technical-documentation) und [API-Seite](https://www.traxes.io/service/green-grid-compass/1.0.0/api-documentation). Öffentlich sichtbare Zugangsschritte und Parameter geprüft; keine Anmeldung oder API-Ausführung.
- **Q023:** Reck, R.; Neitz-Regett, A.; Ferstl, J.; Bogensperger, A.; Bruckmeier, A.; Nolting, L.; Kiessling, A.; Waffenschmidt, A.; Henkel, J.: *Green Grid Compass – Methodology Report*. FfE, Impressumsdatum 17.12.2024, [Original-PDF](https://www.ffe.de/wp-content/uploads/2025/02/GGC_Methodology-report_en.pdf), 37 PDF-Seiten. Gezielt gelesen: PDF-Seiten 1, 3, 5, 18, 20–24, 26, 36; Seiten 20, 22, 24 zusätzlich gerendert und visuell geprüft. Keine vollständige Prüfung aller 37 Seiten. SHA-256: `7c25ed3d66fea704c4fe316155e6c523a7a803b50317d6b1d17f29aa4420a12b`.

| Befund aus Q021 | Exakte Fundstelle | Eignung / Grenze |
|---|---|---|
| Erzeugungs- und Verbrauchssicht; betriebliche und Lebenszykluswerte getrennt | Methodenseite, „Electricity generation and consumption“ / „CO₂ emissions: Operation and life cycle“; Download: `Mix Type`, `Scope` | Vier Kombinationen gezielt wählbar. Für unsere Betriebsbilanz ist inzwischen `Operational / Consumption` zur Vorbereitung beschlossen; die Datenfreigabe bleibt offen. |
| Stundenintensität in `g CO₂eq/kWh`; weitere Treibhausgase enthalten | Methodenseite, Datenliste und Emissionserklärung; FAQ `#operational-lifecycle-emissions` | Keine reine CO₂-Messreihe. Die konkrete Gas-/GWP-Version ist zusätzlich an die verwendete Datenversion zu binden. |
| Verbrauchsmix berücksichtigt Handelsflüsse durch lineares Gleichungssystem | FAQ `#imports-exports` | Durchschnittliche Herkunftszuordnung; kein Nachweis marginaler Emissionen oder physischer Messung am H₂-Anschluss. |
| Beide Zielregionen im Katalog | Downloadauswahl: `Germany/Luxembourg` und `Spain` tatsächlich angezeigt/ausgewählt; Q023 AnhangD nennt DE_LU/ES | DE_LU ist räumlich nicht identisch mit der bisherigen nationalen DE-Referenz. Spanische Gebotszone und bisherige nationale Abgrenzung gesondert abgleichen. |
| Historische Daten werden angeboten | FAQ `#data-channels`: seit 2019; Methodenseite: fünf Jahre; Download lässt 01.01.–31.12.2024 einstellen | 2024 liegt innerhalb beider beworbenen Bereiche. Das beweist keine lückenlose Reihe mit 8.784 Stunden. Unterschiedliche Historienbeschreibungen nicht als festen Archivvertrag behandeln. |
| Verarbeitung unterscheidet sich zwischen Regionen | Methodenseite, Coverage-Tabelle: Statistikskalierung nur DE_LU; ML-Lückenfüllung DE_LU/BE, nicht übrige Zonen | Vergleich DE_LU/ES muss diese Asymmetrie benennen. Daraus folgt keine Aussage, dass alle spanischen Werte vollständig oder ausschließlich beobachtungsbasiert sind. |
| Schätzstatus und Revisionen | FAQ `#actual-or-estimate`, `#estimated-values-replacement`, `#estimates-in-aggregations` | API nennt `valueStatus` Actual/Estimated; Quellsystem `estimated_fields`. Sieben-Tage-Nachprüfung und spätere Backfills beschrieben; Aggregate können Schätzwerte enthalten und verlieren die Detailmarkierung. Originalstunden und Abrufstand sichern. |
| Methodenumstellungen | FAQ `#methodology-change`, `#previous-data` | Frühere GGC-/eCO2grid-Dateien sind laut Portal Monats-/Jahresdaten für DE_LU/BE. Sie ersetzen keine aktuelle Stundenreihe und isolieren keinen reinen Zeiteffekt. |

Q022 dokumentiert:

```text
GET https://explore.traxes.io/explore/greengrid-compass/v1/co2-intensity
start / end: UTC date-time
zone: ENTSO-E bidding zone
time-resolution: Hourly / Daily / Monthly / Yearly
calculation-type: Consumption / Production
emission-type: Lifecycle / Operational
```

Die technische Dokumentation verlangt Registrierung, eine Anwendung, Servicefreischaltung, Zustimmung zu Bedingungen und einen Bearer-Token. Kostenloser Zugang bedeutet keinen anonymen API-Zugang. Keine Zugangsdaten erzeugt oder verwendet und keine Bedingungen bestätigt. Endpunkt/Parameter sind dokumentiert, ein erfolgreicher JSON-Abruf ist noch nicht geprüft. Inklusivität der Grenzen, Intervallanfang/-ende, Datenrevision und Antwortschema bleiben für den späteren Adapter zu prüfen. Die dortige Jahresaufzählung beim separaten `emission-factors`-Endpunkt endet bei 2023; daraus wird weder Nichtverfügbarkeit noch Freigabe von 2024-Faktoren abgeleitet.

Q021 nennt in den Nutzungsbedingungen, §§1–3, einen geregelten API-Zugang und Quellenkennzeichnung. Eine pauschale Freigabe zur Weiterveröffentlichung kompletter Rohdaten ist damit nicht nachgewiesen. Dieser Review enthält Quellenverweise und eigene Prüfbefunde; keine veröffentlichte Faktor-CSV. Keine rechtliche Konformitätsbewertung.

**Historischer Zugangsversuch am 17.10.2026:** Das öffentliche Formular meldete bei mehreren Auswahlen `Download complete`, das Browserwerkzeug übernahm jedoch keine Dateibytes. Eine einzelne nicht bestätigte öffentliche Route lieferte HTML statt Faktoren. Dies belegt eine Werkzeug-/Zugangsgrenze; manuell bereitgestellte Originaldateien wurden anschließend tatsächlich geprüft (Abschnitt 4). Kein Konto, keine Registrierung, Vertragsannahme oder authentifizierter API-Abruf. [Zugangsbeleg](literatur/materialien/emissions_step2_20261017/access_receipt.json).

### Aktueller gelesener Methodenbericht V3, Q024

**Q024:** Reck, R.; Schmidt, S.; Neitz-Regett, A.; Ferstl, J.; Bogensperger, A.; Bruckmeier, A.; Nolting, L.; Kießling, A.; Waffenschmidt, A.; Henkel, J.: *Green Grid Compass – Methodology Report*, FfE, **Version V3, 25.08.2025**, 39 PDF-Seiten. [Offizielle Originaldatei](https://www.greengrid-compass.eu/assets/doc/20250825_Methodology%20report_v3_en.pdf).

Die beim ersten Abruf nicht verfügbare Fassung wurde anschließend öffentlich als PDF abgerufen, im Text gezielt geprüft und an den relevanten Formeln/Tabellen visuell kontrolliert. SHA-256: `535e6508134d121efc21e47ae4b6a2301fadac97e1787b7da3f249b51c85f4c0`. [Abrufbeleg](literatur/materialien/emissions_step1_20261017/method_fetch_receipt.json). Das ältere Dokument Q023 vom 17.12.2024 bleibt ein eigener historischer Nachweis.

| Gegenstand | Fundstelle Q024 | Befund und Konsequenz |
|---|---|---|
| Betriebs-/Lebenszyklusgrenze | S. 19, §2.1; S. 24 | Operational und zusätzliche Vorketten-/Verlustbeiträge getrennt; LC als Summe. Den konkreten Exportindikator eindeutig zuordnen. |
| Gase / Wirkung | S. 19/21 | CO₂e mit weiteren Gasen und AR6-GWP100. Quellenkonvention dokumentieren; nicht als reine CO₂-Reihe beschriften. |
| Quellenjahre | S. 18, Tabelle 2 | JRC 2024, Energiebilanzen 2023, monatliche Erzeugung 2024, Eigenbedarf 2023, Verluste 2022. Das Datenjahr allein beweist keine gleichjährige Parametrisierung eines Exports. |
| Handel / Speicher | S. 26, §2.4; S. 29 | Physische Austauschflüsse, stündliche Herkunftszuordnung; Pumpspeicher-Ladeemissionen werden nicht zur Entladestunde verschoben. Keine vollständige zeitliche Speicherherkunft unterstellen. |
| Restkategorien / KWK | S. 22–24/28 | Überarbeitete Restmixschätzungen und jährliche KWK-Allokation. Keine ungeprüfte Übernahme der alten Maximumregel aus Q023. |
| Ausfälle / Ersatz | S. 26–27 | Gekennzeichnete Prognoseersatzwerte für DE_LU/BE möglich; bei bestimmten Datenlücken keine Verbrauchsintensität. Vollständigkeit und Status bleiben am Originaldatensatz zu prüfen. |

Der Bericht ist keine Bestätigung der aktuellen Server-Codeversion oder der zur Berechnung eines bestimmten Downloads verwendeten Eingangsdaten. Die zeitliche Export-/API-Semantik ist damit ebenfalls noch nicht vollständig belegt. Die aktuelle FAQ Q021 ergänzt Informationen zu Qualitätsstatus und Revisionen; Dokumentstände werden nicht still gleichgesetzt.

Ergänzende geprüfte V3-Details: Textprüfung ausgewählter Impressums-, Änderungs-, Methoden- und Anhangsseiten (S. 3/6–8/17–29/35/38), relevante Formeln und Tabellen zusätzlich visuell kontrolliert. Kein vollständiger Audit aller Serverfunktionen.

| Prüfpunkt | Fundstelle Q024 | Konkrete Grenze |
|---|---|---|
| Lebenszyklus und Hintergrund | S. 19/21–24 | Operational: verbrennungsbezogene Emissionen; zusätzliche Vorketten/Verluste und Anlagenbau in LC. AR6-GWP100; ecoinvent 3.9.1 Cutoff. Scope 3 allein ist nicht die gesamte LC-Intensität. |
| Region / Eigenbedarf | S. 19–22; Anhang C, S. 38 | DE_LU-Erzeugungsskalierung ohne industrielle Eigenerzeugung; deutsche AGEB-Technologieeigenbedarfe auf andere Länder übertragen. Kein gemessener Eigenbedarf spanischer Kraftwerke. ES-Code belegt den Festlands-/Inselumfang noch nicht ausreichend. |
| Autoproduzenten | S. 20/22; Änderungsregister S. 6–8 | Bei DE_LU-Skalierung ausgeschlossen, in Technologiefaktoren einschließlich APCHP-Strom/-Brennstoff/-Wärme berücksichtigt. Gegenüber Q023 geänderte Abgrenzung. |
| KWK / Restkategorien | S. 22–24/27–28 | Jährliche Effizienzallokation mit Referenzwirkungsgraden; keine temperaturabhängige Stundenallokation. „Other“ als statistischer Restmix; „Other renewable“ mit Biomassefaktor. Ältere Maximumregel ersetzt; Restkategorien nicht abschließend validierbar. |
| Biogene Beiträge | S. 25/28–29 | Biogenes Verbrennungs-CO₂ ausgenommen, andere Gase enthalten. Keine vollständige getrennte biogene Bilanz; direkte/indirekte Landnutzungsänderungen fehlen. |
| Handel / Speicher | S. 26/29 | Stündliches Flow Tracing `A·x=b`, keine marginale Modellierung. Nur Pumpspeicher explizit: Ladeemissionen verbleiben in der Ladestunde; keine Übertragung zur Entladestunde. Entladung mit spezifischem Faktor einschließlich Kraftwerksvorkette. |
| Ersatz / Ausfälle | S. 26–27 | Gekennzeichnete Vortagesprognosen für DE_LU/BE möglich. Fehlende Last oder mehr als ein fehlender Grenzfluss einer Hauptzone verhindern Consumption; fehlende Erzeugung zusätzlich Production. Kein Nachweis, dass dies die konkrete Stunde in Abschnitt 4 erklärt. |

### Offene Spezifikationsfragen, Q024/Q025

1. **Normierung der gedruckten Faktorenformel, Q024 S. 22.** Der Druck enthält einen zusätzlichen Faktor `1/(E_NCHP+E_CHP)`, während die dort definierten `a` bereits dimensionslose Erzeugungsanteile sind. Unter diesen gedruckten Definitionen bleibt die Dimension der Formel unklar. Die Stelle wurde visuell kontrolliert. Die tatsächliche Berechnungsimplementierung beziehungsweise eine berichtigte Spezifikation muss vor einer eigenen Rekonstruktion oder vollständigen Methodenfreigabe nachgewiesen werden. Daraus wird **kein bewiesener Fehler der Portalwerte** abgeleitet und keine eigene Formelkorrektur als Anbieterformel eingesetzt.
2. **Braunkohle-Mapping, Q024 Anhang A, S. 35.** Das Dokument nennt `C0210`. Der unveränderte archivierte Eurostat-Originaldownload Q025 bezeichnet `C0210` als `Sub-bituminous coal` und `C0220` als `Lignite`. Das ist ein belegter Dokumentationswiderspruch. Ob der Anbieter intern ein anderes oder korrigiertes Mapping nutzt, ist nicht geprüft. Kein Quellmapping still ändern oder als bestätigten Serverfehler darstellen.

Q025 ist der präzise archivierte Datensatz `NRG_BAL_C`, DE/ES, 2024, TJ: [Original-API-Abfrage](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_bal_c?lang=en&freq=A&geo=DE&geo=ES&unit=TJ&time=2024). Gelesen wurden ausschließlich die Klassifikationsfelder `dimension.siec.category.label.C0210` und `.C0220`, dazu Provenienz/Hash; keine neuen Faktorwerte abgeleitet. Archivdatei: `outputs_h2/eu_case_studies/historical_2025/step19/raw/factor_basis/eurostat_nrg_bal_c_DE_ES_2024_TJ.json`; SHA-256 `34c8fb77f357be3a49e927037ae5862248be3b3632234d58e232cb2df6dbb1fc`. Das Verzeichnisjahr 2025 ändert nicht den belegten Statistikbezug 2024.

### Älterer Methodenbericht Q023 als eigener historischer Nachweis

Diese Befunde gelten ausschließlich für das gelesene Dokument vom 17.12.2024; der aktuelle gelesene Dokumentstand ist davon getrennt in Q024 geprüft; die konkrete Server-/Exportbindung bleibt offen:

| Fundstelle | Geprüfter Inhalt / noch nötiger Abgleich |
|---|---|
| §2.1, S. 18; §2.3, S. 20–22 | CO₂e mit 100-Jahres-Horizont; AR6 und ecoinvent 3.9.1 cut-off genannt. Betriebs- und zusätzliche Vorketten-/Verlustbeiträge getrennt; LC als Summe. Das aktuelle Exportfeld `Lifecycle` vor Nutzung gegen diese Definition prüfen. |
| §2.3, S. 20–22 | Länderspezifische Faktoren aus EU-Kommissionsdaten und Eurostat; KWK-Zuordnung per Effizienzmethode. Keine Übernahme einzelner Werte oder Proxyregeln. |
| §2.4, S. 24 | Pumpspeicher: Betriebsemissionen bleiben beim Einspeichern; keine Verschiebung zur Entladestunde. Das begrenzt die Aussage über zeitliche Stromherkunft. Aktuelle Umsetzung offen. |
| §2.3, S. 21/23; §2.7, S. 26 | Restkategorien, biogene Emissionen und jahresbasierte KWK-Zuordnung enthalten Vereinfachungen. Ein fertiger Dienst ist kein annahmenfreier Messdatensatz. |

Die zitierten Hintergrundarbeiten gelten durch diese Prüfung nicht als selbst gelesen. Eine Aussage auf der Webseite zur externen Methodenprüfung ersetzt weder einen selbst geprüften Zertifikatsumfang noch unsere Validierung der gewählten 2024-Reihe.

### Vorangegangenes Primärquellenscreening und frühere Rekonstruktion

Q011 (Tranberg et al. 2019, Methodenteil §2/§2.3 und Schlussfolgerung des Autoren-Preprints) begründet die Trennung von durchschnittlicher Produktions- und Verbrauchszuordnung; die Anwendung auf 2017 liefert keine fertigen DE-/ES-Faktoren 2024. Q012 (SMARD, „Brutto- und Nettowerte“, realisierte Erzeugung) nennt öffentliche Nettoeinspeisung mit Abdeckungsgrenzen. Q013 (REE, Methodik März 2021, §§3/6–9 und Anhang I) behandelt direkte CO₂-/N₂O-Erzeugungsemissionen ohne internationale Handelszuordnung. Keine Faktorenfreigabe oder neuen Stundenabrufe aus diesem Screening; genaue Originalverweise stehen im [Quellenregister](Quellen.md).

Die früheren Adapter `acquire_eu_historical_sources.py`, `prepare_eu_historical_data.py`, `eu_historical_data.py`, `ree_historical_data.py`, `eu_emission_factor_audit.py`, `eu_factor_boundary_resolution.py`, `audit_eu_factor_coverage.py` und `spain_hourly_quality.py` sind vorhandene Arbeit, keine GGC-Freigabe. Die frühere Rekonstruktion mit 2025-Erzeugung/2024-Proxies bleibt als Historie in der [EU-Fallstudie §7a](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#7a-frühere-dynamische-rekonstruktion--optionale-offene-untersuchung).

Für eine eigene **Erzeugungsbilanz** wäre `EF_t = sum_k(G_k,t * f_k,t) / sum_k(G_k,t)` ein möglicher, hier nicht ausgewählter Ansatz. `G` muss kompatible elektrische Energie sein; Brennstofffaktoren brauchen belegte Wirkungsgrad-/KWK-Umrechnung. Verbrauchsbilanz verlangt zusätzlich Stromflusszuordnung. Biomasse, fossile/biogene Abfälle, KWK, Misch-/Restbrennstoffe und positive Erzeugung ohne Faktor dürfen keine unbelegten Nullen oder Mittelwerte erhalten. Szenariobänder sind keine statistischen Unsicherheitsintervalle.

<a id="electricitymaps"></a>
## 5a. Electricity Maps: Quellenprüfung, Vorbereitung und tatsächliche Auswertung, 18.10.2026

Auf Nutzerwunsch wurde Electricity Maps anhand offizieller Unterlagen geprüft. **Aktueller Status: eigene, begrenzte Direct-Netzstromreferenz für die sechs unten dokumentierten D0-Neubewertungen verwendet.** Die folgenden Abschnitte erhalten den Prüfablauf vom ersten Kandidatenscreening bis zur tatsächlichen Rechnung. Kostenoptimierung und historische Ergebnisse bleiben unverändert. [Prüfumfang, URLs und offene Punkte](literatur/materialien/electricitymaps_check_20261018/candidate_check.json).

**Technischer Vorteil, Q028:** Die [API-Zeitdefinition](https://app.electricitymaps.com/docs/concepts/temporal-granularity) benennt ausdrücklich den Beginn des folgenden Intervalls: stündlich 10:00 bezeichnet 10:00–11:00. Für die betriebliche Verbrauchsbilanz sind `emissionFactorType=direct`, `flowTraced=true` und `temporalGranularity=hourly` die passenden dokumentierten Auswahlparameter. Der Standardfaktor ist `lifecycle`; er darf nicht ungeprüft übernommen werden. Die API nennt `isEstimated`, `estimationMethod`, `createdAt` und `updatedAt`. Der tatsächliche CSV-Export und seine Felder bleiben zu prüfen; Schätzungen werden nicht allein aufgrund vollständiger Zahlen als Messungen behandelt.

**Zugang, Q029:** Die aktuelle akademische Hilfe (03.08.2026) sieht historische Carbon-Intensity-CSV-Dateien und API-Zugang für zugelassene nichtkommerzielle Forschungsnutzung mit institutioneller E-Mail vor. Der Artikel zur Tokenlaufzeit (22.01.2026) nennt kostenlosen Forschungszugang in Sechsmonatsperioden. Die allgemeine CSV-Produktoberfläche wurde laut Hilfe eingestellt; ältere frei zugängliche Downloadseiten sind kein Beleg heutiger individueller Zugriffsrechte. Es wurde kein Konto angelegt, kein kostenpflichtiger Tarif gewählt und keine Datenreihe abgerufen. Zitation und Weitergabebedingungen beachten; keine öffentliche Weitergabe heruntergeladener Rohdateien aus einem akademischen Zugang allein aufgrund einer freien Anmeldung unterstellen.

**Download-Ziel für die erste Dateiprüfung:**

| Einstellung | Ziel |
|---|---|
| Signal | Carbon intensity |
| Zeitauflösung | Hourly |
| Faktor | Direct / Operational |
| Strommix | Consumption / Flow-traced einschließlich Austausch |
| Zonen zur Prüfung | `DE` für Hamburg, `ES` für Huelva; genaue Gebietsbilanz aus Export/Methodik prüfen |
| Zeitachse | `[2023-12-31T23:00:00Z,2024-12-31T23:00:00Z)`, genau 8.784 Intervalle |
| Randstunde | Bei reinen UTC-Jahresdateien zusätzlich Jahr 2023 bzw. gezielter Export für 31.12.2023 23:00 UTC |

**Geografie und Abdeckung, Q030:** Die aktuelle Coverage führt DE und ES auf; DE wird nicht in DE_LU umbenannt. Spanische Insel-/Festland- und Länderaggregationen sind am konkreten Datenprodukt zu kontrollieren. Allgemeine historische Verfügbarkeit und Tier-A-Zuordnung beweisen weder die lückenlose konkrete 2024-Reihe noch ausschließlich gemessene Stunden.

**Methodengrenzen, Q031:** Der offizielle Emissionsfaktorenbericht (veröffentlicht 19.03.2024, Titelrevision 01.09.2026, 41 PDF-Seiten) wurde gezielt gelesen: PDF-S. 8 zu ausgeschlossenen Übertragungs-/Verteilverlusten auch im Lebenszykluspfad, S. 12 zur CO₂-Beschränkung der regionalen EU-ETS-Grundlage und S. 20 zu eingeschränkten KWK-Wärmedaten. Das ist keine Vollprüfung des Berichts. Insbesondere `direct` ist kein Beweis einer mit GGC identischen Gas-/Systemgrenze oder identischen historischen Faktorversion.

**Prüfauftrag vor Eingang der CSVs (historischer Stand):** Zunächst Originaldateien mit Metadaten, Version, Schätzstatus und Hash prüfen. Bei Eignung eine vollständige Electricity-Maps-Reihe separat bewerten; nicht einen einzelnen fehlenden GGC-Wert durch eine andere Methode ersetzen. Keine automatische Freigabe geschätzter Werte, keine Änderung der GGC-Arbeitsannahme und keine neue Modellrechnung. Adapterdetails werden erst am tatsächlich vorliegenden Dateischema festgelegt. Die dokumentierte Zeitdefinition der API ist der primäre Prüfbeleg für einen späteren Import; CSV-Konformität wird gesondert kontrolliert.

### Zunächst vorliegende zwei CSV-Dateien: vollständiger Dateiaudit am 18.10.2026

**Q032:** Zwei vom Nutzer bereitgestellte Originaldateien in `docs/Csv_Daten_Elekricitymaps/` wurden vollständig und ausschließlich lesend geprüft. Der Dateiname nennt Snapshot `2026-02-10`; ein separates internes Revisionsfeld oder ein vom Werkzeug beobachteter Downloadbeleg liegt nicht vor. [Auditbericht mit exakten Pfaden, Hashes, Statistik und Kalenderdifferenz](literatur/materialien/electricitymaps_csv_audit_20261018/csv_audit.json), [ausgeführtes Leseskript als unveränderter Snapshot](literatur/materialien/electricitymaps_csv_audit_20261018/audit_csvs.py.txt). Den Skriptsnapshot bei einer Reproduktion in ein neues Arbeits-/Ausgabeverzeichnis kopieren; historische Berichte nicht überschreiben.

| Original | Zone | Datenzeilen | SHA-256 |
|---|---|---:|---|
| [snapshots_2026-02-10_DE-2024-hourly.csv](Csv_Daten_Elekricitymaps/snapshots_2026-02-10_DE-2024-hourly.csv) | DE | 8.784 | `300a82a9433299c993053c15b8890f7dc0cc76c0281a153dd869a16ba1c9c493` |
| [snapshots_2026-02-10_ES-2024-hourly.csv](Csv_Daten_Elekricitymaps/snapshots_2026-02-10_ES-2024-hourly.csv) | ES | 8.784 | `d380368021fbbb73e8758a85302abd14d36e39b275c5bbcdc61ad122f718b68c` |

Beide Dateien haben elf Spalten und enthalten exakt das **UTC-Kalenderjahr 2024**, von `2024-01-01T00:00:00` bis `2024-12-31T23:00:00`, durchgehend stündlich, ohne Duplikate oder interne Zeitlücken. Der Header `Datetime (UTC)` deklariert die Zeitzone ausdrücklich; die einzelnen Zeitstrings selbst haben keinen `Z`-/Offset-Suffix. Für den Audit wurde diese deklarierte UTC-Zeitzone angehängt, ohne Originalstrings oder Dateien zu ändern.

| Spalte | Bedeutung / Verwendung |
|---|---|
| A: `Datetime (UTC)` | Quellenzeit, nach Q028 für die folgende Stunde; ursprünglicher Text bleibt erhalten |
| B–D: `Country`, `Zone name`, `Zone id` | DE/Germany bzw. ES/Spain; keine Umbenennung in DE_LU |
| E: `Carbon intensity gCO₂eq/kWh (direct)` | Gewählte betriebliche Faktorvariante; Zahlenwert entspricht `kg_CO2eq/MWh` ohne Faktor 1.000 |
| F: `Carbon intensity gCO₂eq/kWh (Life cycle)` | Separate Lebenszyklusvariante; wird nicht zum Direct-Faktor addiert |
| G–H: CFE% / RE% | Stromanteile, keine Datenqualitätsprozente |
| I: `Data source` | In allen 8.784 Zeilen je Datei `entsoe.eu`; Herkunftshinweis, keine Behauptung eines direkt gemessenen Emissionsfaktors |
| J–K: `Data estimated`, `Data estimation method` | Je Datei 8.784-mal `false`, Methode leer; Anbieterkennzeichnung erhalten |

Beide Faktorvarianten sind in allen Zeilen numerisch, endlich und nichtnegativ. Direct liegt in DE zwischen 72,08 und 566,69, in ES zwischen 30,80 und 260,91 g_CO2eq/kWh. Die Dateiwerte sind nicht verändert oder bewertet worden; keine Jahres-/H₂-Emission berechnet. `Data estimated=false` wird als Anbieterangabe gelesen und ist keine unabhängige empirische Modellvalidierung. Eine zweite separate Prüfung der beiden Originale und archivierten D0-Inputs bestätigte die Hashes, Stundenmengen und Randdifferenzen.

**Verbrauchsbilanz als Datenprodukt-Zuordnung:** Q030, aktuelle offizielle Methodik I/VI/X, beschreibt historische Carbon-Intensity-Daten einschließlich Direct/Lifecycle als verbrauchsbasiert auf einem Flow-tracing-Mix und versionierte historische Datasets. Q029 nennt denselben CSV-Signalsatz. Die gelieferten Dateien werden dieser Produktfamilie zugeordnet; die CSV selbst enthält kein zusätzliches `flowTraced`- oder Consumption/Production-Flag. Eine individuelle API-Parameterwahl oder die exakte interne Berechnungsversion des genannten Snapshots wird nicht behauptet. Die fehlende Flagspalte allein ist kein Ausschlusskriterium; Snapshotbindung und geografische/methodische Grenzen bleiben gesondert zu kontrollieren.

**Exakter Kalenderabgleich mit den tatsächlich archivierten D0-Inputs:** Beide Modelle benötigen `[2023-12-31T23Z,2024-12-31T23Z)`. Je Datei passen 8.783 Zeitlabels. Es fehlt genau der reale Quellenwert für **31.12.2023, 23:00 UTC**, außerhalb der bereitgestellten UTC-2024-Datei. Stattdessen ist `2024-12-31T23Z` zusätzlich enthalten und liegt außerhalb des lokalen Modelljahres. Es handelt sich nicht um eine interne Wertlücke der Electricity-Maps-Dateien. Keine Zeitverschiebung und kein Übertragen des ersten 2024-Faktors auf die fehlende Stunde.

**Damals fehlender Datenbedarf, inzwischen erfüllt:** Original-Jahresdateien 2023 für DE und ES, möglichst aus demselben Snapshotstand `2026-02-10`; daraus wird jeweils ausschließlich die tatsächlich benötigte Randstunde verwendet. Bei anderem Snapshotstand zunächst Versionen gegeneinander prüfen. Bis dahin keine vollständige Faktorenfreigabe oder Emissionsneubewertung. Aktive statische Inputs, vorhandene Betriebspläne und Solver bleiben unverändert.

### Vollständige UTC-Vorbereitung aus 2023 und 2024, 18.10.2026

Die vier inzwischen vorliegenden Originaldateien aus dem gleich benannten Snapshot `2026-02-10` wurden vollständig geprüft. **Die Kalenderlücke ist geschlossen:** Je Standort werden **eine reale Stunde aus 2023 und 8.783 Stunden aus 2024** ausgewählt. Das ergibt exakt die 8.784 unveränderten Modellintervalle `[2023-12-31T23Z,2024-12-31T23Z)`, einschließlich Schalttag und der durch UTC eindeutig gehaltenen Sommerzeitstunden. Kein Faktor wurde interpoliert, verschoben oder aus GGC übernommen.

| Ergebnis | Hamburg–Moorburg | Huelva–La Rábida |
|---|---|---|
| Aufbereitete Reihe | [CSV, DE](../outputs_h2/eu_case_studies/historical_2024/electricitymaps_prepared_20261018/hamburg_moorburg/electricitymaps_factors_unreleased.csv) | [CSV, ES](../outputs_h2/eu_case_studies/historical_2024/electricitymaps_prepared_20261018/huelva_la_rabida/electricitymaps_factors_unreleased.csv) |
| Prüfbericht | [Hamburg](../outputs_h2/eu_case_studies/historical_2024/electricitymaps_prepared_20261018/hamburg_moorburg/preparation_report.json) | [Huelva](../outputs_h2/eu_case_studies/historical_2024/electricitymaps_prepared_20261018/huelva_la_rabida/preparation_report.json) |
| Intervalle / vorhandene Direct-Faktoren | 8.784 / 8.784 | 8.784 / 8.784 |
| Erste Quellenzeile | DE-2023, CSV-Zeile 8761, Direct 140,84 | ES-2023, CSV-Zeile 8761, Direct 93,06 |
| Erste Stunde | 31.12.2023 23:00 bis 01.01.2024 00:00 UTC | identisch |
| Ausgewählte Quellenflags | 8.784-mal `false` | 8.784-mal `false` |

Die Zahlenwerte in g_CO2eq/kWh entsprechen kg_CO2eq/MWh bei Faktor 1. Die ausgewählten Angaben sind vollständig und vom Anbieter als nicht geschätzt gekennzeichnet. **Nicht pauschal auf ganze Rohdateien übertragen:** DE-2023 enthält 24 geschätzte Stunden außerhalb unserer Auswahl; der vollständige Rohumfang und die ausgewählten Qualitätszahlen stehen getrennt im Bericht. Die Quelldateinamen/SHA-256 und die physische CSV-Zeilennummer werden an jeder abgeleiteten Stundenzeile erhalten, ebenso Originalzeitstring, Originalfaktor, Quellenflag, Schätzmethode und `Data source`.

**Implementiert:** [prepare_electricitymaps_emission_factors.py](../prepare_electricitymaps_emission_factors.py) liest die vier Original-CSV-Verträge mit erwarteten Dateihashes. Für jede Zone bindet er den tatsächlichen archivierten D0-Input als Kalenderreferenz. Der Header `Datetime (UTC)` begründet die UTC-Normalisierung; die Ausgabe ergänzt explizite Anfangs-/Endzeiten mit `Z`. Die Quellzone bleibt `DE` bzw. `ES`; `model_calendar_zone`, Standort-ID und Ortszeitzone sind gesonderte Felder. Die Wetterzeiten bleiben Stundenmitten und werden nicht umgerechnet oder neu berechnet.

**Erhaltungs-/Fehlerverhalten:** Keine Änderung an Rohdaten, aktiven Inputs oder Kostenmodell. Falsche Hashes, Zeitlücken, Duplikate, nichtstündliche Zeiten, unerwartete Spalten/Zonen, nichtnumerische/negative/nichtendliche Faktoren und gemischte benannte Snapshotstände werden zurückgewiesen. Fehlende Direct-Werte bleiben leer und werden nicht zu Null. Ausgaben entstehen ausschließlich in neuen Verzeichnissen; ein Fehlerbericht enthält keine teilweise akzeptierte Faktorenreihe. Vor dem Schreiben werden Originaldateien, Code und vorbereitete Zeilen erneut gegen ihre Bindung geprüft.

**Tatsächliche Softwareprüfung:** 32/32 [neue Tests](../tests/test_prepare_electricitymaps_emission_factors.py) mit ausdrücklich synthetischen Volljahresdaten bestanden, Exit 0; [Befehl, Pythonstand und Codehashes](literatur/materialien/electricitymaps_prepare_20261018/software_test_receipt.json). Geprüft wurden insbesondere Jahresgrenze, echte Nullen gegen fehlende Werte, Hash-/Zeit-/Schemafehler, Quellenflags und Schreibschutz. Dies ist keine erneute Ausführung der älteren 96 Tests. Die zwei echten Dateienpaare wurden mit dem getesteten Adapter vorbereitet; ein separater Leser verglich anschließend **alle 17.568 ausgegebenen Zeilen** mit Originalzellen, Originalhashes, Quellenflags und dem jeweiligen Modellkalender. [Ausführungs-/Vergleichsbeleg](literatur/materialien/electricitymaps_prepare_20261018/actual_preparation_receipt.json).

**Anschluss an vorhandene Betriebspläne:** Die sechs D0-S0/S1/S2-Parentdateien wurden über die vorhandene unabhängige Archivbindung geprüft; alle sechs Zeitachsen passen exakt zur jeweiligen Faktorenreihe. [Vorprüfung](literatur/materialien/electricitymaps_prepare_20261018/parent_coverage_preflight.json), sechs bestandene Dateibindungen, **null Emissionsberechnungsaufrufe**. Das ist keine neue Solveroptimierung oder vollständige Modellvalidierung.

**Stand nach reiner Aufbereitung, vor der unten dokumentierten Erweiterung:** Der damalige `reassess_h2_grid_emissions.py` erwartete im Freigabepfad GGC-spezifische Excel-Quellen, `Data!Y`-Zellbelege und Q021. Für Electricity Maps sind mehrere CSV-Originale und die getrennte Quell-/Modellzone zu unterstützen; keine künstlichen Excel-Zellen oder Umbenennung DE in DE_LU verwenden. Der neue Aufbereiter erzeugt daher ausdrücklich `scientific_release=false` und `usable_as_model_input=false`. Methodische und räumliche Grenzen aus Q028–Q031 bleiben sichtbar. **Die Datenaufbereitung ist abgeschlossen; eine wissenschaftliche Faktorenfreigabe, Runner-Erweiterung und reale Emissionsneubewertung sind damit noch nicht durchgeführt.**

### Electricity-Maps-Anbindung und begrenzte Quellenakzeptanz für die Auswertung

Auf Basis des Nutzerauftrags zur Electricity-Maps-Alternative und der vollständig vorliegenden Originale wird die Quelle für eine **eigene, ausdrücklich benannte Provider-Direct-Netzstromreferenz** akzeptiert. Das ist keine pauschale wissenschaftliche Validierung, keine Aussage über vollständige Treibhausgasabdeckung und keine Gleichsetzung mit GGC oder der bisherigen statischen EEA-Referenz. Es werden ausschließlich die publizierten Direct-Zahlen und Einheiten verwendet; keine fehlenden Gase, Verluste oder unbekannten Parameter ergänzt. [Quellenbezogene Eignungsprüfung und genaue Grenzen](literatur/materialien/electricitymaps_assessment_20261018/source_specific_review.json).

Die Freigabe gilt nur für diese begrenzte Kennzahl: Electricity Maps Direct, verbrauchsbasiert mit Stromflusszuordnung, Quelle DE/ES, lokales Modelljahr 2024 und ausschließlich als nicht geschätzt gekennzeichnete Zielstunden. Insbesondere die EU-ETS-CO₂-Grundlage, Verlust-/KWK-Grenzen, Zonenunterschiede und fehlende interne Snapshot-Revisionsangabe bleiben Bestandteil des jeweiligen Ergebnisvertrags und der Jahresberichte. Ein numerischer Unterschied zur EEA-Referenz darf nicht ausschließlich der Dynamisierung zugeschrieben werden.

Der Bewertungsrunner unterstützt jetzt einen eigenen Electricity-Maps-Quellenvertrag mit mehreren CSV-Originalen und zeilenweiser Originalprüfung. Das bestehende GGC-Verhalten bleibt erhalten. [53 bestandene Tests](literatur/materialien/electricitymaps_assessment_20261018/software_test_receipt.json): 40 bisherige plus 13 neue mit ausdrücklich synthetischen Fixtures. Die reine Aufbereitungsroute bleibt vor jeder Multiplikation gesperrt. Erst die separat gebundene, quellenspezifische Projektregistrierung erlaubt die benannte Referenzbewertung. [DE-Vertrag](literatur/materialien/electricitymaps_assessment_20261018/release_DE.json), [ES-Vertrag](literatur/materialien/electricitymaps_assessment_20261018/release_ES.json), [Register](../input_data/h2_dynamic_factor_releases.json).

Die Aufbereitungsberichte und Dateinamen mit `unreleased` bleiben als historische, rein technische Vorbereitung erhalten. Die separate Quellenentscheidung ersetzt weder diese Originale noch deren Hashes. Die anschließende Neubewertung schreibt neue Ergebnisse außerhalb des unveränderlichen Basisarchivs. Sie erfordert keine Kostenoptimierung und ändert keine regulatorische Teilbewertung oder gespeicherten Betriebspläne.

<a id="em-ergebnisse"></a>
### Tatsächlich berechnet: sechs unveränderte D0-Betriebspläne

**Umfang und Ziel:** Gespeicherte kostenoptimale D0-Betriebspläne aus `verification_runs/basis_20261004_121938UTC`, Standorte Hamburg–Moorburg und Huelva–La Rábida, je S0 Referenz, S1 monatliche und S2 stündliche Mengenkorrelation. Nur die nachgelagerte Netzstrombewertung wird mit der separat benannten Electricity-Maps-Direct-Referenz neu berechnet. Basisarchiv, Kosten, Kapazitäten, H₂-Lieferungen, Dispatch und regulatorische Kennzahlen bleiben erhalten.

**Ergebnisse:** Anbieterbezeichnung CO₂eq und publizierte Einheit beibehalten; die eingeschränkte europäische Gasabdeckung aus Q031 gilt weiterhin. Die Zahlen sind eigene Berechnungen, keine vom Anbieter publizierten H₂-Kennzahlen. Alle sechs Fälle liefern unverändert 3.650.000 kg H₂ im Jahr; Annualisierungsfaktor 1.

| Standort | Szenario / Detailbericht | Direct-Netzstrombeitrag [kg CO₂eq/a] | Direct-Netzstrombeitrag [kg CO₂eq/kg H₂] |
|---|---|---:|---:|
| Hamburg–Moorburg | [S0](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/hamburg_moorburg/D0/S0_reference/reassessment_summary.json) | 46.368.155,803 | 12,703604 |
| Hamburg–Moorburg | [S1](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/hamburg_moorburg/D0/S1_red_monthly/reassessment_summary.json) | 10.068.137,771 | 2,758394 |
| Hamburg–Moorburg | [S2](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/hamburg_moorburg/D0/S2_red_hourly/reassessment_summary.json) | 2.722.940,299 | 0,746011 |
| Huelva–La Rábida | [S0](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/huelva_la_rabida/D0/S0_reference/reassessment_summary.json) | 11.610.363,510 | 3,180922 |
| Huelva–La Rábida | [S1](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/huelva_la_rabida/D0/S1_red_monthly/reassessment_summary.json) | 4.776.716,756 | 1,308690 |
| Huelva–La Rábida | [S2](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/huelva_la_rabida/D0/S2_red_hourly/reassessment_summary.json) | 1.877.953,907 | 0,514508 |

[Vergleichs-CSV mit ungerundeten Kennzahlen und Methodenhinweisen](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/comparison.csv), [vollständiger Prüfbeleg](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/validation_receipt.json). Neben jedem verlinkten Detailbericht liegen `reassessed_hourly.csv` mit 8.784 nachvollziehbaren Stundenprodukten und `reassessment_report.json` mit Quellen-, Code-, Archiv- und Ausgabehashes. Die Tabelle rundet ausschließlich zur Darstellung.

**Konkretes Beispiel Hamburg S0, erste lokale Modellstunde 01.01.2024 00:00–01:00:** Das UTC-Intervall ist `[2023-12-31T23Z,2024-01-01T00Z)`. `hourly_operation.csv`, physische Zeile 2, enthält 44,599368561881356 MWh Netzbezug. `snapshots_2026-02-10_DE-2023-hourly.csv`, physische Zeile 8761, liefert aus `Carbon intensity gCO₂eq/kWh (direct)` den Wert 140,84. Der Zahlenwert entspricht 140,84 kg CO₂eq/MWh. Produkt: **6.281,37506825537 kg CO₂eq**. Es wird keine zusätzliche Stunde und kein zusätzlicher Importaufschlag multipliziert. Die erste Zeile der [neuen Stundenrechnung](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/hamburg_moorburg/D0/S0_reference/reassessed_hourly.csv) hält beide Originalzeilen, Rohwerte und Hashes fest. Die restlichen 8.783 Faktoren kommen aus der 2024-Datei.

**Prüfung:** Der Runner prüft Originalbindungen und berechnet die Produkte. Ein separater Nachrechenweg verwendet anschließend die ursprünglichen Zahlenstrings aus Betriebsplan und Anbieter-CSV mit Decimal-Präzision 50, prüft alle 52.704 Produkte, Zeitstempel, Originalzeilen, Quellenflags, Jahressummen und H₂-Nenner. Alle sechs Fälle bestanden. Die größte Differenz der Float-Jahressumme zur Rohwert-Decimal-Rechnung liegt unter 0,000000003 kg und damit innerhalb der übernommenen numerischen Prüfgrenze; dies ist keine empirische Unsicherheitsaussage. Alle 117 überwachten Dateien blieben unverändert. Die historische Parent-Modellvalidierung wird lediglich gebunden und nicht als neu ausgeführt bezeichnet. Keine unabhängige empirische Validierung der Anbietermethode behauptet.

**Reproduktion:** [Ausgeführtes Skript](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/run_six.py.txt) sowie unveränderte Snapshots von Bewertungsrunner, CSV-Aufbereiter und Kalendervertrag liegen im Ergebnisordner. Skriptsnapshot als `run_six.py` in ein Arbeitsverzeichnis kopieren, mit Python 3.12 und `--repo` auf die Projektwurzel sowie `--output-dir` auf einen **neuen** Ordner unter `outputs_h2/eu_case_studies/historical_2024` ausführen. Vorhandene Ergebnisordner werden abgelehnt. Der einzelne Fall ist auch über `reassess_h2_grid_emissions.py --help` mit dem im Detailbericht genannten Archivhash und Quellenfreigabe-ID reproduzierbar. Der Testbeleg bindet den tatsächlich installierten Runner; die Rechenbelege binden zusätzlich seine Ausführung.

**Damals nach der separaten Neubewertung noch offen, inzwischen umgesetzt:** Direkter Anschluss an neue EU-Modellläufe, Sidecars/Validatoren und aktive Ergebnisansichten. Die umfassende interaktive GUI-Pipeline bleibt gesondert geplant. Die statischen aktiven Inputs werden durch diese separate Neubewertung nicht überschrieben. SHRECC und eine vollständige H₂-LCA sind gesonderte Erweiterungen. Unterschiede zur bisherigen EEA-Referenz dürfen nicht allein als Effekt stündlicher Auflösung interpretiert werden.

<a id="aktive-integration"></a>
### Aktive Modellintegration und Ergebnisansicht, 19.10.2026

**Nutzerauftrag:** „Anstelle von altem statische emmisionsfälle bitte unsere dynamische Emmissionen benutzen und in unserem Modell integrieren“. Die bisherigen statischen Faktoren werden damit im aktiven EU-2024-Pfad durch die geprüfte Electricity-Maps-Direct-Reihe ersetzt. Das erweitert den Anwendungsumfang ausdrücklich auf die bestehenden D0/D1/D2-Inputs und registrierten Sensitivitäts-Betriebspläne im identischen Kalender. Keine neue wissenschaftliche Zahl, Lückenfüllung, Optimierungsrestriktion oder regulatorische Faktorwahl.

**Getrennte Quellenversion:** Die ursprünglichen v1-Verträge bleiben für die damaligen sechs D0-Neubewertungen erhalten. Die neuen [DE-v2](literatur/materialien/dynamic_model_integration_20261018/release_DE_v2.json)- und [ES-v2-Verträge](literatur/materialien/dynamic_model_integration_20261018/release_ES_v2.json) binden denselben Datenstand und dieselben Grenzen für die erweiterte Anwendung; [Entscheidung](literatur/materialien/dynamic_model_integration_20261018/source_specific_review.json). Unveränderte Daten sind keine neue Methoden-/Gasvollständigkeitsbehauptung.

**Neue aktive Eingaben:** [Freigabebericht](../outputs_h2/eu_case_studies/historical_2024/dynamic_factors_20261018/released_inputs/dynamic_factor_release_report.json), sechs CSVs mit je 8.784 Stunden und eigenen Metadaten. `prepare_eu_dynamic_inputs.py` ersetzt ausschließlich `grid_emission_factor`; alle anderen Feldstrings bleiben erhalten. Ein zweiter Standardbibliotheksleser prüfte **52.704 Faktoren gegen Original-Direct-Zeilen** sowie **316.224 übrige unveränderte Feldstrings**, darunter Wetterprofile, Preise, Nachfrage und regulatorische Faktoren. [Unabhängiger Transformationsnachweis](literatur/materialien/dynamic_model_integration_20261018/independent_input_review.json).

`h2_dynamic_emissions.py` prüft Registry, Quellenentscheidung, Verarbeitungsadapter, beide Jahresoriginale, vorbereitete CSV und exakte UTC-/Faktorserie. Wiederverwendung im Cache prüft erneut alle gebundenen Dateihashes. Originalübernahme erfolgt exakt; beim Vergleich bereits geparster Doublewerte werden ausschließlich Parser-Rundungsreste bis acht darstellbare Gleitkommaschritte akzeptiert, keine wissenschaftlichen Korrekturen oder neuen Faktorwerte. Falsche Quelle, Zeit oder Faktor blockiert vor dem Solver. Manipulierte Methodenkennungen umgehen die Prüfung auch bei verbleibender Provider-/Releasekennung nicht.

**Modell und Validator:** Der bestehende Kern kann stündliche Faktoren bereits verarbeiten. Zielfunktion und LP-Gleichungen wurden nicht verändert. Der zentrale Runner bindet die Direct-Methode, Quellenkette und Grenzen in `run_metadata.json`; der unabhängige Validator kontrolliert zusätzlich `dynamic_emission_source_chain`. Die eigenständige Nachrechnung von Stundenprodukten, Jahressumme und geliefertem H₂ bleibt bestehen. [Sechs echte Preflights](literatur/materialien/dynamic_model_integration_20261018/actual_input_preflight.json) bestanden; kein neuer Volljahressolverlauf.

**GUI:** Die aktive EU-Registry zeigt für neue Läufe auf dynamische Inputs. Gespeicherte native Kosten-/Dispatch-/Regulierungsdaten werden nach ihrer ursprünglichen Fallzuordnung getrennt dynamisch bewertet; Original-Summary, Metadaten und Dateien bleiben erhalten. Tabelle, ausgewählte Stundenansicht, CSV und Bewertungs-JSON benutzen denselben Release und H₂-Nenner. Fehler erzeugen eine sichtbare gesperrte Bewertung mit leerer betrieblicher Kennzahl, keinen stillen statischen Rückfall. Rohes direktes Archivlesen ohne aktiven Bewertungskontext sowie Namibia bleiben historische Ansichten. Der Quellenbereich nennt den tatsächlich aktiven Verarbeitungspfad. Der GUI-Cache wird durch Daten-/Quellenänderungen invalidiert; er berechnet identische Ergebnisse nicht im Minutentakt neu.

**Tatsächliche Abnahme:** 130 gezielte Modell-/Vertragstests und 19 GUI-Adaptertests bestanden. [Modelltests](literatur/materialien/dynamic_model_integration_20261018/model_software_tests.json), [GUI nach Cachepräzisierung](literatur/materialien/dynamic_model_integration_20261018/gui_software_tests_cache_refinement.json). Der reale Lese-/Rechencheck bewertete **305 aktive Ergebniszeilen**: Hamburg 28 Basis/141 Sensitivität, Huelva 16 Basis/120 Sensitivität. Alle wurden ohne Solver bewertet; sechs D0-Summen stimmen mit der zuvor separat geprüften Rechnung innerhalb der übernommenen numerischen Prüfgrenzen überein. Alle übrigen vorhandenen Ergebniszellen bleiben identisch zur ursprünglichen akzeptierten Tabelle. [Ausführung](literatur/materialien/dynamic_model_integration_20261018/active_gui_real_results_check.json). Die Quell-/Rechenprüfung ist keine neu ausgeführte empirische Anbietervalidierung oder historische Solveroptimierung.

**Datenweitergabe:** Für die akademischen Electricity-Maps-Originale liegt laut Nutzer keine spezielle Weitergabefreigabe vor. Sie und rekonstruierbare dynamische Faktorinputs bleiben lokal; ein öffentlicher Forschungszweck allein ersetzt die Zustimmung nach den Anbieterbedingungen nicht (Q035). GGC-XLSX-Weitergabe ist nicht als frei belegt. Wetter-/Strompreis-CSVs werden als ausdrücklich historischer Exportstand mit Quellenhinweisen veröffentlicht; keine Modellhistorie wird dafür umgeschrieben. Quellen-/Lizenzhinweise und Zugangsanleitungen liegen in den drei benannten Datenordnern. Die aktive lokale Integration bleibt nutzbar.

<a id="shrecc-paper"></a>
## 6. SHRECC: Paper und Dokumentationsstand, Q017/Q018

Die nachfolgende Prüfung erhält ihre ursprünglichen Fundstellen und ihren begrenzten Ausführungsumfang. Die inzwischen beschlossene GGC-Betriebsbewertung ist in Abschnitt 2 festgehalten; SHRECC bleibt eine spätere gesonderte Strom-LCA-Option.

### Quelle, Prüfobjekt und Umfang

**Bednářová, Sabina; Gibon, Thomas; Benetto, Enrico (2025):** *Time-aware life cycle inventories for electricity consumption*. SoftwareX 32, 102362. DOI: [10.1016/j.softx.2025.102362](https://doi.org/10.1016/j.softx.2025.102362).

- Gelesenes Original: [lokale Verlags-PDF](literatur/1-s2.0-S2352711025003280-main.pdf), vollständig sechs PDF-Seiten, entsprechend den gedruckten Seiten 1–6. Text und alle sechs gerenderten Seiten wurden geprüft; Tabelle 1 und Abbildungen 1–4 visuell eingesehen.
- PDF-SHA-256: `14efb71192e45b6b0468311eade74c816c872eecb21effdc625b380e63a70520`.
- Bibliografie, DOI und Autoren anhand Seite 1 geprüft. Die PDF nennt Onlineverfügbarkeit am 20. September 2025; ihr späteres Erstellungsdatum ist kein abweichendes Publikationsjahr.
- Ergänzend geöffnet: [aktuelle SHRECC-Dokumentation](https://shrecc.readthedocs.io/en/latest/) als eigene Quelle Q018. Sie wird vom im Paper beschriebenen Softwarestand getrennt behandelt. Der DOI-Abruf über das Webwerkzeug war nicht erfolgreich; die lokal vorliegende Verlags-PDF war vollständig lesbar.
- Nicht ausgeführt: Installation, Softwarelauf, Abruf historischer Stromzeitreihen, ecoinvent-/Brightway-Berechnung, eigene Emissionsrechnung oder Solverlauf. Der vollständige Quellcode wurde nicht geprüft. Die im Paper zitierten weiteren Arbeiten gelten nicht automatisch als gelesen.

Prüffrage: Welchen Beitrag liefert diese Quelle zur geplanten dynamischen Bewertung des tatsächlichen Netzbezugs unserer H₂-Fälle Hamburg/Huelva 2024, und welche Änderungen der bisherigen Bilanz wären dafür erforderlich?

### Zusammenfassende Bewertung

Die Publikation ist eine geeignete **Methoden- und Softwarequelle für stündliche attributionale Stromverbrauchs-LCA**. Sie beschreibt die Verarbeitung von Erzeugung und internationalem Austausch zu Stromverbrauchsmixen und deren Einbindung in Lebenszyklusinventare. Sie liefert allein keine freigegebene Reihe direkter betrieblicher Netz-Emissionsfaktoren für unsere beiden Standorte.

Die spätere Verwendung hat daher zunächst Kandidatenstatus. Eine Wahl dieses Ansatzes könnte über eine Änderung der Zeitauflösung hinaus auch Verbrauchszuordnung, Spannungsebene, Netzverluste und Lebenszyklusgrenze verändern. Die beschlossene betriebliche Verbrauchsbewertung genehmigt diese zusätzlichen LCA-Bilanzentscheidungen nicht automatisch.

### Aussage-Beleg- und Eignungsmatrix

Die folgenden Fachbefunde beziehen sich auf **Q017**. Die Konsequenzen für unser Modell sind eigene, ausdrücklich als solche ausgewiesene Kompatibilitätsbewertungen.

| Aussage / Prüfpunkt | Genaue Fundstelle im Original | Befund | Verwendung und Eignung im Projekt |
|---|---|---|---|
| Zeitliche Daten und Softwarezweck | S. 1 Abstract; S. 2 „Software description“ und „Software architecture“ | shrecc verbindet zeitaufgelöste Strommixdaten mit Brightway/ecoinvent. | Methodenvergleich in A1; kein fertiger operativer Faktorkatalog. |
| Verbrauchs- statt reinem Erzeugungsmix | S. 3 Tabelle 1 samt Fußnote; S. 4 „Data treatment“ | Verbrauchsmixe berücksichtigen Erzeugung und Austausch; eine Handelsmatrix wird je Stunde invertiert. | Kandidat für die Importzuordnung. Die genaue Matrixformulierung, Bilanzabgleichsregeln und externe Handelspartner sind am gewählten Code-/Datenstand noch zu prüfen. |
| Attributionale statt marginale Aussage | S. 6 „Conclusions“ | Die Autoren grenzen ihre zeitaufgelösten Mixe ausdrücklich von marginalen Mixen ab. | Geeignet für historische Zuordnung; daraus keine marginale Wirkung zusätzlicher H₂-Nachfrage ableiten. |
| Lebenszyklusbilanz | S. 1 Abstract/Metadaten; S. 2 Softwarebeschreibung; S. 4 Datenbankerzeugung | Strommixe werden mit LCI-Prozessen verknüpft; Wirkungsbewertung erfolgt im LCA-Rahmen. | Die bisherige direkte betriebliche Bilanz wird dadurch nicht allein zeitlich verfeinert. LCA und direkte Emissionen dürfen nicht gleich beschriftet werden. |
| Spannung und Lieferpunkt | S. 2 Softwarebeschreibung; S. 4 „Data treatment“ | Die Ausgabe wird auf Niederspannung abgebildet. | Eine passende Netz-/Anschlussebene der industriellen H₂-Anlage ist damit nicht belegt. |
| Netzverluste und Infrastruktur | S. 4 „Database creation“ und Erklärung des Funktionsoutputs | Netzanforderungen sowie Übertragungs-/Verteilverluste werden berücksichtigt; Verteilnetzinfrastruktur wird über verfügbare Länder gemittelt. | Diese Beiträge sind keine nachgewiesenen standortspezifischen Verluste oder Infrastrukturwerte für Hamburg/Huelva. |
| Kategorien und automatische Verarbeitung | S. 2–3 „Data download“; S. 4 letzter Absatz | Energy-Charts liefert Daten; Bereinigung/Ergänzung und Kategorienmapping sind Bestandteile des Wegs. Als Fehlerbeispiel wird niederländische Solarerzeugung in „Others“ genannt. | Auch DE/ES benötigen eine konkrete Abdeckungs- und Zuordnungsprüfung. Eine automatische Verarbeitung ersetzt keine fachliche Freigabe. |
| Abschneidegrenze und Restmix | S. 4 `filt_cutoff()` und Norwegenbeispiel | Kleine Beiträge können weggelassen oder zu einem Rest zusammengefasst werden; die Autoren benennen dadurch mögliche Verzerrungen. | Keine Übernahme eines Cutoff-Defaults oder europäischen Ersatzmixes ohne Begründung und Entscheidung. |
| Zeit- und Länderabdeckung | S. 2 Architektur; S. 4 Codebeispiel; S. 5 Fallstudie | Vorkalkulierte Daten seit 2022 werden beschrieben; das Codebeispiel nutzt 2023, die EV-Fallstudie 2024. | Das belegt keine für unsere Fälle bereits kontrollierte DE-/ES-Reihe mit 8.784 passenden Jahresstunden. |
| Jahresvergleich | S. 4–5, Abbildung 3 und Begleittext | shrecc und ecoinvent werden für dieselbe Datenjahresbasis 2021 als Jahresmittel verglichen. Autoren empfehlen Kontrollen beim Bearbeiten neuer Jahre. | Plausibilitätsvergleich, keine unabhängige Validierung aller Stunden oder unseres Modellinputs. |
| Beispiel für zeitabhängige Wirkungen | S. 5, Abbildung 4 und Begleittext; S. 6 Ergebnistext | EV-Beispiel mit shrecc 2024 gegenüber ecoinvent 3.11 auf Basis 2021. | Dieser Vergleich isoliert keinen reinen Zeiteffekt: Jahr, Mixmodell und Zeitauflösung wechseln gemeinsam. Die Beispielergebnisse werden nicht als H₂-Ergebnisse übertragen. |
| Gasumfang und Wirkungscharakterisierung | S. 5 Abbildungen 3–4; S. 6 Ergebnistext | Klimawirkungen werden ausgewertet; die Abbildungen weisen Wirkungsmethoden aus. | Für unsere konkrete Reihe sind Version, Kategorie, GWP-Horizont und zugehörige Elementarflüsse am tatsächlichen Bewertungsverfahren festzuhalten; keine Ableitung allein aus der Kurzbezeichnung GWP. |
| Speicherbehandlung | Methodenteil S. 2–4 | Keine für unsere Prüfung hinreichende Erklärung von Pump-/Batteriespeichern und zeitlicher Emissionsherkunft. | Offen, nicht als fehlende Codefunktion behauptet. Vor Nutzung sind gespeicherte Energie, Entladung, Verluste und Doppelzählung zu prüfen. |
| Reproduzierbarkeit und Zugang | S. 1 Metadaten C1–C8; S. 4 Datenbankerzeugung | Im Paper Codeversion v1; MIT-Code und ecoinvent-Abhängigkeit; die Autoren begründen das Fehlen einer Reproduktionskapsel mit der Datenbanklizenz. | Ein tatsächlicher Zugang zu passender Datenbank/Version wird nicht vorausgesetzt. Code-, Daten- und Wirkungsversionsbindung bleiben erforderlich. |

### Abgleich mit unserem tatsächlich verwendeten Input

Projektinterne Nachweise: [Methodik §8](MODELL_UND_METHODIK.md#8-betriebliche-und-regulatorische-emissionen), [EU-Fallstudie §7](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#7-statischer-betrieblicher-länderfaktor--aktive-basis), `input_data/h2_eu_static_factors.json`, `h2_input_data.py` und beide Bewertungsstellen in `opt_hydrogen_functions.py`.

| Auditfeld | Nachgewiesener aktueller Zustand | Konsequenz für einen shrecc-Kandidaten |
|---|---|---|
| Parameter / Reihe | `grid_emission_factor`, betriebliche Pflichtspalte, Einheit `kg_CO2e/MWh` | Ein LCI mit Technologiekoeffizienten ist noch keine Emissionsfaktorreihe. Eine Wirkungsrechnung wäre ein eigener belegter Verarbeitungsschritt. |
| Effektiver EU-Input | Statischer nationaler Netto-Erzeugungsproxy EEA/Eurostat für 2024, CSV und SHA-gebundene Sidecars | Andere Quellen-/Bilanzmethode als der beschriebene Niederspannungs-Verbrauchs-LCA-Weg. |
| Bezugsrollen | EU-Kalender 2024, 8.784 Stunden; Kosten EUR 2023; WACC-Proxy 2021; regulatorische Quelle gesondert | Ein historischer Jahresname im Softwarepaket genügt nicht als Nachweis synchroner Quellen- und Zeitdefinition. |
| Abgrenzung | Import-/Exportzuordnung, Netzverluste, Brennstoffvorketten und Anlagenherstellung fehlen in der bisherigen betrieblichen Referenz | Ihre Aufnahme wäre eine inhaltliche Erweiterung; deren Wirkung muss vom reinen Zeiteffekt getrennt werden. |
| Wirkung im Modell | Gurobi-Bewertung ab `opt_hydrogen_functions.py:396`, HiGHS ab `:870`: Stundenimport × Betriebsfaktor nach Kostenoptimierung | Die bestehende Kostenzielfunktion bleibt gemäß Nutzerentscheidung erhalten. |
| Regulatorischer Weg | Eigene Spalte `regulatory_grid_emission_factor` und eigener Quellenvertrag | shrecc-LCA-Faktoren ersetzen keine regulatorische Stromzuordnung. |
| Freigabestatus | Dynamische EU-Faktoren nicht freigegeben; kein shrecc-Input installiert | Keine Zahlen aus dem Paper oder Softwaredefaults als wirksame Modellparameter verwenden. |

Eine reine Einheitenumrechnung beseitigt die Bilanzunterschiede nicht. Erst wenn eine Klimawirkungsintensität in `kg CO₂e/kWh` tatsächlich berechnet und geprüft wäre, ergäbe Multiplikation mit 1.000 die Einheit `kg CO₂e/MWh`. Damit wäre weder die Systemgrenze noch die Eignung für den bisherigen operativen Eingang automatisch bestätigt.

### Zusätzlicher Versionsbefund aus Q018

Die am 17.10.2026 geöffnete Dokumentationsstartseite `/en/latest/` beschreibt `NewDatabase`, historische und prospektive Eingänge sowie stündliche LCIA. Das ist eine ergänzende externe Softwarebeschreibung; Paper-v1 und diese nicht auf einen Commit fixierte Dokumentation sind getrennte Prüfobjekte. Die aktuelle Webbeschreibung ist kein Nachweis einer lokal installierten oder reproduzierten Version. Für eine Nutzung wären ein konkreter Softwarestand und passende Datencaches festzuhalten. Der hier erfolgte Abruf ist keine Codeprüfung.

<a id="shrecc-software"></a>
## 7. SHRECC: Notebook und Paket 0.1.1, Q019/Q020

### Originalquellen und gesicherter Stand

Untersucht wurde der [SHRECC-Ordner im Repository Tubias-Close/brightcon-2026-material](https://github.com/Tubias-Close/brightcon-2026-material/tree/main/conference/friday/shrecc). Der zum Abruf ermittelte Repository-Commit ist `6b9c873500ae67955818286de72230e9edd3da38` vom 24.09.2026, 11:31:13 UTC.

**Q019:** Workshopnotebook [shrecc_brightcon.ipynb am festen Commit](https://github.com/Tubias-Close/brightcon-2026-material/blob/6b9c873500ae67955818286de72230e9edd3da38/conference/friday/shrecc/shrecc_brightcon.ipynb) und [requirements-shrecc.txt](https://github.com/Tubias-Close/brightcon-2026-material/blob/6b9c873500ae67955818286de72230e9edd3da38/conference/friday/shrecc/requirements-shrecc.txt). Beide Dateien wurden vollständig gelesen. Das Notebook hat 40 Zellen, davon 31 Codezellen; sämtliche Ausführungszähler sind `null` und sämtliche Codeausgaben leer. Zellnummern unten sind 1-basiert; Zell-IDs erlauben die eindeutige Zuordnung.

**Q020:** Das Workshopmaterial pinnt `shrecc==0.1.1`. Deshalb wurde zusätzlich genau das [PyPI-Release 0.1.1](https://pypi.org/project/shrecc/0.1.1/) anhand der [Versionsmetadaten](https://pypi.org/pypi/shrecc/0.1.1/json) und seines Wheels untersucht. Das Wheel wurde am 30.07.2026 veröffentlicht. Gezielte Quellcodeprüfung: `pipeline.py`, `lcia.py`, `energy_charts.py`, `solver.py` und einzelne zugehörige Mapping-/Datenbankstellen. Das ist **kein vollständiger Paketaudit**. Die im Paper Q017 genannte Version v1, die bewegliche Dokumentation Q018 und dieses Paket sind getrennte Prüfobjekte.

Unveränderte Originaldateien liegen unter [Materialien](literatur/materialien/shrecc_brightcon_2026). Die Abrufbelege enthalten URLs, Zeitpunkte, Bytes und Hashes: [Repository-Beleg](literatur/materialien/shrecc_brightcon_2026/source_receipt.json), [Paketbeleg](literatur/materialien/shrecc_brightcon_2026/package_receipt.json). GitHub-Dateien wurden zusätzlich gegen die API-Blob-Hashes geprüft; der Wheel-Hash stimmt mit PyPI überein.

| Originaldatei | SHA-256 |
|---|---|
| `shrecc_brightcon.ipynb` | `24614cc744460f0869829f86f7e4229e6daa13183e5f5d2b2c275d381ef6390c` |
| `requirements-shrecc.txt` | `f90f02d0b145849e3e7ec256d17f56f51529e057441a93810d88632195c8f1b9` |
| `shrecc-0.1.1-py3-none-any.whl` | `6722c01964b32a72e74b1b9d661f40125ef73bc4ca52db4dfd643418e2e993d6` |

Abruf und Dateiprüfung erfolgten am 17.10.2026. Das Notebook und der Paketcode wurden ausschließlich als JSON/Text gelesen. Keine Installation, kein Import des Pakets, keine Notebookausführung, kein historischer Stromdatenabruf, keine Brightway-/ecoinvent-Rechnung und kein H₂-Solverlauf.

### Was das Notebook konkret belegt

| Aussage / Auffälligkeit | Exakte Fundstelle in Q019 | Konsequenz für unsere Verwendung |
|---|---|---|
| Softwareversion | Requirements: `shrecc==0.1.1`; weitere Abhängigkeiten ohne vollständige Versionsbindung | Konkreter Ausgangsstand vorhanden; noch kein vollständig reproduzierbares Environment. |
| Hintergrunddaten | Z1 `53f84b8e`; Z5 `d98147aa`; Z26 `ed0f98af-668b-4fe7-9b5d-80fa45d23e19`: Projekt `SHRECCei311`, Hintergrund `ecoinvent-3.11-cutoff` | Ein bestehendes passendes Brightway-Projekt wird vorausgesetzt. Namen belegen weder tatsächlichen Datenbankinhalt noch vorhandenen Zugang. |
| Jahr und Länder | Z5/Z13/Z26: 2026, CZ/DK/FR/GR | Beispiel ist keine DE-/ES-2024-Faktorenreihe. Auswahlländer sind nicht automatisch sämtliche Herkunfts-/Handelsländer. |
| Unvollständiges „Full year“ | Überschrift Z25; Z26: 01.01.–31.08.2026, 23:00 | Das konfigurierte Beispiel ist kein vollständiges Kalenderjahr. |
| Saison-/Stundenfenster | Z5/Z13: Jan.–März bzw. Juni–August, `[9,17]` oder `[0,8]` | Paket dokumentiert inklusive Stundenenden (`pipeline.py:102–103,962–970`), also jeweils neun Stundenpositionen. Das ist von dem gesondert angenommenen achtstündigen Ladebedarf zu unterscheiden. |
| Zwei Wirkungsmethoden | Z16 `0b88e61e-9606-4fe0-ae20-a5521404e238`: EF v3.0; Z31 `978b9081-a50b-445b-a68a-86c8254ffccf`: EF v3.1, climate change, GWP100 | Den gesamten Notebookablauf nicht als eine identische Charakterisierungsmethode behandeln. |
| Einheitenfalle im saisonalen Plot | Z15/Z17/Z20: Nachfrage 29,6 kWh; Z22/Z23: rohe `MultiLCA.scores`; Z24 `cdb6ce71-35d9-4c57-b666-707b0dc132cb`: Beschriftung pro kWh | Im gezeigten Code fehlt die Division durch 29,6. Absolute Scores werden mit einer Intensitätsbeschriftung geplottet. Statischer Codebefund, kein von uns beobachtetes numerisches Laufergebnis. |
| Stundenintensitäten zugänglich | Z32 `9042e7ec-7959-4323-9e96-cdf4470f6983`: `.lcia(methods=...)`; Z33 `6215a52e-9c6b-4241-8abc-94ccda2b544f`: `.lcia_results.hourly().to_dataframe()`; Z34: `intensity` nach `consumer_country` | Konkrete Schnittstelle für eine spätere Faktoraufbereitung. Ein persistierter CSV-Export samt Quellenvertrag ist im Notebook noch nicht enthalten. |
| Mix und Mapping einsehbar | Z35–37: `consumption_mix_volume`; Z38 `3141aa62-40ae-4ca1-a6fe-898db9f88cd0`: `mapping_gap_reports`; Z39: `ecoinvent_mapping` | Nützliche Diagnosezugänge; bloße Anzeige ist keine bestandene Abdeckungsprüfung. |
| Schreibzugriff | Z8 `bd2dd0db`, Z9/Z13/Z28: `.write()` ersetzt bestehende Ausgabedatenbanken gleichen Namens | Für Stunden-LCIA ist dieser Schritt laut Q020 nicht zwingend. Unser Review hat nichts ausgeführt oder überschrieben. |

Die vollständige Methode des stündlichen Beispiels lautet:

```text
('ecoinvent-3.11', 'EF v3.1', 'climate change',
 'global warming potential (GWP100)')
```

Das exakte Tupel einschließlich des vierten Elements ist in späteren Metadaten zu erhalten. Der erste Auswertungsteil speichert in seiner Ergebnistabelle nur die ersten drei Methodenbestandteile (Z23); daraus wird hier kein ungeprüfter Pivot- oder Laufzeitfehler abgeleitet.

### Gezielte Prüfung der Schnittstelle in Q020

Die Zeilennummern beziehen sich auf die `.py`-Mitglieder des unveränderten Wheels, nicht auf eine bewegliche Onlineversion.

| Befund | Paketfundstelle | Bedeutung / Grenze |
|---|---|---|
| Stunden-LCIA ohne neue Brightway-Ausgabedatenbank | `pipeline.py:318–430`, besonders `lcia()` ab349; `.write()` separat ab432 | Nach Vorbereitung durch `.create()` kann `.lcia()` die retained Stundenmixe bewerten. Das Hintergrundprojekt muss vorhanden sein. Dies ist ein gelesener Codepfad, kein getesteter Lauf. |
| Funktionelle Einheit | `lcia.py:280–303,407–416`: Attribut `intensity_functional_unit = "1 kWh"`, Intensität als LCIA score per kWh | Die Einheit der konkreten Wirkungskategorie zusätzlich in Brightway prüfen. Bei bestätigtem `kg CO₂e/kWh` erfolgt die Umrechnung nach `kg CO₂e/MWh` mit Faktor 1.000. |
| Rohintensität und Gewichtung getrennt | `lcia.py:48–72,231–303`: `intensity`, `consumption_weight`, `weighted_contribution` | Für das H₂-Modell die Stundenintensität mit dem tatsächlichen Stunden-Netzbezug verknüpfen. `weighted_contribution` ist bereits ein Beitrag zu einem gewichteten Mittel und kein austauschbarer Stundenfaktor. |
| Bewertung und Kontrollpfad | `pipeline.py:349–430`; `lcia.py:200–228`: lineare Bewertung oder `multilca` | Die lineare Variante multipliziert Koeffizienten mit Hintergrundscores. Der alternative Engine-Pfad bietet eine spätere Vergleichsmöglichkeit; eine Übereinstimmung wurde hier nicht numerisch geprüft. |
| Hintergrundmapping und Netzbeiträge | `lcia.py:132–197`; `database.py:199–304,307–425` | Aufgelöste Hintergrundaktivitäten plus optionale feste Netzbeiträge; `strict=False`, `network=True` sind Konstruktor-Defaults (`pipeline.py:190–193`). Nicht als wissenschaftlich freigegebene Projektentscheidungen übernehmen. |
| Stundenpfad versus aggregierte Datenbank | `pipeline.py:752–772,796–804` | Stunden-LCIA mappt retained Stundenmixe erneut; die gespeicherte aggregierte Datenbanktabelle durchläuft separat `apply_cutoff`. Aus einem Konstruktor-Cutoff allein folgt nicht dessen Anwendung auf Stundenintensitäten. |

Die Paperbeschreibung der Niederspannungs-LCA ist damit nicht vollständig auf alle Optionen des neuen Pakets übertragen. Welche Spannungsebene, Netzverluste und Infrastruktur der konkrete Hintergrundpfad tatsächlich repräsentiert, bleibt für unsere gewählte Konfiguration nachzuweisen. `network=False` wäre insbesondere kein bereits belegter Weg zu reinen direkten Betriebsemissionen.

### Daten- und Handelskonventionen, die vor 2024-Freigabe zu prüfen sind

Die folgenden Befunde beschreiben **gelesenen Code**. Es liegen keine neu abgerufenen DE-/ES-Daten vor; bedingte Risiken sind keine bereits beobachteten Fehler dieser Länderreihen.

| Prüfpunkt | Fundstelle in Q020 | Festgestelltes Verhalten und notwendige Kontrolle |
|---|---|---|
| Herkunftsmix | `solver.py:74–80,119–174` | Pro Stunde wird `(I−T)X=D` gelöst. Importanteile und heimische Technologien sind durch Angebot aus Produktion plus Importen normiert. Durchschnittliche proportionale Herkunftszuordnung, keine marginale Bewertung. |
| Erzeugung/Handel/Last | `energy_charts.py:238–269`; `solver.py:79–108,192–203` | Energy Charts übergibt Last separat. Dieser Pfad prüft nicht deren Gleichheit mit Produktion+Import−Export. Eine normierte Mixsumme ersetzt den unabhängigen Energiebilanzabgleich nicht. |
| Handelsvorzeichen | `energy_charts.py:151–173,200–207` | Positive Importmeldungen bleiben, negative Handelswerte werden geclippt. Widersprüchliche oder fehlende Gegenmeldungen und die erfassten Grenzen prüfen. |
| Importpseudoreihe | `energy_charts.py:161–165`; `data/techs_agg.json:3–5` | Mapping kennt `Import balance (physical)`; entfernt wird nur `Import balance (market)`. Falls die API positive physische Importbilanz als Produktionsreihe liefert, droht zusätzliche Erfassung neben bilateralem Handel. Tatsächliches Auftreten und Behandlung prüfen. |
| Fehlende Kombinationen / Herkunft | `energy_charts.py:179–208,263–269`; `solver.py:97–117,166–171,354–376` | Fehlende Länder-/Technologie-/Handels-/Lastkombinationen werden mit null ergänzt. Bei fehlendem Angebot existiert ein `Import balance`-Ersatz. Weder null noch Ersatz sind ein Nachweis realer Emissionsfreiheit. |
| Nullangebot | `energy_charts.py:250–269`; `solver.py:45–50,134–145,182–203,380–438` | Historischer Wrapper nutzt standardmäßig `keep_zero`; der Kern kann auch ablehnen oder optional imputieren. Häufigkeit, Mengenwirkung und Methodenwahl im konkreten Datenstand prüfen. TYNDP-Defaults nicht auf historische Daten übertragen. |
| Aggregation / native Lücken | `energy_charts.py:306–307,745–774` | Gruppensummen und Stundenmittel sichern keine native Intervallabdeckung. Produktion/Last werden mit 1, Handel mit 1.000 skaliert. Externe API-Einheiten und Leistungs-/Energiesemantik sind dadurch noch nicht geprüft. |
| Pumpspeicher | `data/techs_agg.json`; `energy_charts.py:161–173`; `solver.py:119–174` | Positive Pumpspeicherproduktion bleibt Technologie, negative Produktion wird geclippt. In diesen Modulen kein SOC-/Ladeherkunftsmodell. Wirkung im nachgelagerten Mapping offen; keine automatische Nullbewertung behauptet. |
| Zeitdefinition | `energy_charts.py:367–369,417–419,673–691` | Download eines UTC-Kalenderjahrs; Unix-Zeiten werden ohne UTC-Zeitzonenkennung zu naiven Datumswerten. Unser lokales Modelljahr 2024 beginnt bereits am 31.12.2023 um 23 UTC. Gleiche 8.784 Zeilen genügen deshalb nicht. |
| Vollständigkeit | `energy_charts.py:476–478,551–578,752–760`; `solver.py:345–358` | Vorhandene Länderschlüssel und gleiche Zeitachsen belegen keine vollständige, eindeutige Stundenreihe. Jahrgrenzen, Schalttag, Duplikate, Intervalle und Quellenabdeckung gesondert prüfen. |

### Einordnung für unser Modell

Projektinterne Grundlage: [Methodik §8](MODELL_UND_METHODIK.md#8-betriebliche-und-regulatorische-emissionen), [EU-Fallstudie](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md), [Erweiterungsplan](ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md). Die vorhandene betriebliche Schnittstelle `grid_emission_factor` erwartet `kg_CO2e/MWh`; der Faktor wird nach der Kostenoptimierung mit dem physischen Netzbezug multipliziert. Die regulatorische Spalte ist ein eigener Bewertungsweg.

Das Material liefert einen konkreten Softwareweg zu stündlichen **attributionalen Verbrauchs-LCA-Intensitäten**. Es ist eine getrennte LCA-Option gegenüber der inzwischen zur Vorbereitung beschlossenen GGC-Betriebsbewertung. Die Aufnahme von Vorketten, Infrastruktur, Verlusten und Handelszuordnung verändert möglicherweise zusätzlich zur Zeitauflösung die Methodik. Ein Vergleich mit der alten EEA-Statik muss diese Unterschiede ausweisen.

Eine spätere freigegebene Stundenintensität würde mit denselben gespeicherten H₂-Netzimporten bewertet. Die Kostenoptimierung bleibt gemäß Nutzerentscheidung unverändert. Die Eignungsprüfung und mathematische Einheitenumrechnung sind noch keine Freigabe einer neuen Bilanzgrenze oder eines Dateninputs.

Vor einer eigenen SHRECC-Anwendung bleiben passender Brightway-/ecoinvent-Zugang, genaue Hintergrund-/Wirkungsversionen, vollständige Abhängigkeitsbindung, Rohdaten für DE/ES im lokalen 2024, Energiebilanz, Handelsgrenzen, Nullangebot, Pumpen, Mapping, Spannung und Cutoff nachzuweisen. MIT-Code-Lizenz ersetzt keine Hintergrunddatenlizenz. Keine Installation, Rechnung oder Default-Freigabe aus der statischen Codeprüfung ableiten.

<a id="implementierung"></a>
## 8. Implementierung: vorhandener Prüfer und weitere Integration

### Bereits implementiert: eigener CSV-Prüfvertrag

Modul: [dynamic_emission_factors.py](../dynamic_emission_factors.py). Gezielte Softwareprüfungen: [test_dynamic_emission_factors.py](../tests/test_dynamic_emission_factors.py). Standardbibliothek, kein Solver-, GUI- oder Modellimport. IANA-Zeitzonendaten für Berlin/Madrid müssen in der Laufzeit verfügbar sein; es gibt keinen stillen Kalenderersatz. Die Metadaten beschreiben die konkrete Spaltenzuordnung, das Trennzeichen, Einheit, Region, Indikator, Zeitbedeutung, Qualitätsmapping und Quellenbelege ausdrücklich; das Format ist ein **eigener Arbeitsvertrag**, keine Behauptung über GGC-Spaltennamen.

Der Prüfer kontrolliert insbesondere:

- Rohdatei- und Metadaten-SHA-256 gegen vorgegebene Anker; doppelte CSV-Kopfzeilen werden vor einer Tabellenverarbeitung erkannt.
- Zeitstempel mit explizitem `Z` oder UTC-Offset und ausdrücklich deklarierter Bedeutung als Intervallbeginn sowie benannter Belegstelle. Keine stillschweigende UTC-Deutung zonenloser Zeiten und keine Verschiebung von End- auf Anfangszeiten.
- Exakte Zielstunden einschließlich Schalttag und Sommerzeitgrenzen. Ein vollständiges UTC-Kalenderjahr mit ebenfalls 8.784 Zeilen wird wegen seiner falschen Randstunden abgelehnt. Reihenfolge, Duplikate, Lücken und verschobene Minuten werden geprüft.
- Endliche, nichtnegative numerische Faktoren. Keine Interpolation, Nullfüllung, Kappung oder Mischung verschiedener Quellen. Zulässige Rohintervalle außerhalb des Zieljahrs werden gezählt und für die Zielausgabe ausgeschlossen.
- Explizite CO₂e-Einheiten: `g_CO2e/kWh` und `kg_CO2e/MWh` ergeben denselben Zahlenwert; bei `kg_CO2e/kWh` wird mit 1.000 multipliziert. Eine andere Gas-/Wirkungsbasis ist dadurch nicht freigegeben.
- Rohstatus pro Zielstunde und getrennte Statuszählungen für Roh- und Zielbereich. Fehlend bleibt `NotReported`, unbekannt bleibt `Unrecognized`; beides wird nicht als `Actual` gewertet. Erkannte Schätzwerte bleiben `Estimated` und erhalten keine automatische wissenschaftliche Genehmigung.

Der Metadatenhash schützt die gewählte Deklaration gegen Änderungen; er beweist nicht, dass diese Deklaration mit einer Originalquelle übereinstimmt. Insbesondere ist eine angegebene Quellenstelle zunächst zu lesen und tatsächlich abzugleichen.

### Ausgabe und historischer Softwaretest

Der CLI-Aufruf wird über `python dynamic_emission_factors.py --help` erläutert. Die Argumente heißen `--csv`, `--metadata`, `--metadata-sha256` und `--output-dir`. Eingaben sind eine lokale CSV und deren eigene Metadaten mit extern vorgegebenem Metadatenhash. Das Ausgabeziel muss neu sein. Ausgaben sind `audit_report.json` und bei technisch erfolgreicher Prüfung `factors_unreleased.csv`; beide sind **keine freigegebenen Modellinputs**. Der Bericht trägt stets `scientific_release: false`. Bei einem Fehler darf keine erfolgreiche Faktorenreihe entstehen.

Wesentliche Metadatenfelder stehen auch im Moduldocstring: `schema_version`, `source_csv_sha256`, `source_references`, `source_export` mit Abruf-/Exportbindung, `zone`, `site_timezone`, `scope`, `mix`, `interval_semantics`, `interval_minutes`, `interval_semantics_evidence`, `timestamp_timezone_evidence`, `unit`, `csv` mit Encoding/Trennzeichen/Spaltenzuordnung und `quality_status_mapping`. Zugangsdaten gehören nicht in diese Dateien. Zeit-/Methodenaussagen werden dadurch deklariert, nicht wissenschaftlich nachgewiesen.

Es gibt noch keinen belegten vollständigen GGC-Faktorenvertrag für die Anwendung: Header und UTC-Deklaration sind inzwischen an Tages-, UTC-Jahres- und aktuellen Zonen-Dateien gelesen, Intervallposition und stündlicher Qualitätsstatus bleiben offen. Der generische CSV-Prüfer wird nicht mit einer erfundenen Intervallbeginn-Deklaration bedient. Testdaten sind ausschließlich ausdrücklich gekennzeichnete Softwarefixtures und keine externen Forschungsdaten. Der damalige Softwaretest und die tatsächlichen Dateiaudits sind getrennte Nachweise.

**Ausgeführte Softwareprüfung:** 26/26 gezielte `unittest`-Tests bestanden, Exit 0, Python 3.12.14. Geprüft wurden die oben benannten Parsing-/Kalender-/Qualitäts-/Integritätsfälle einschließlich der CLI-Ausgaben und des Überschreibschutzes. Drei im unabhängigen Review gefundene Robustheitsfehler wurden korrigiert: ungültige UTC-Offsetminuten im Abrufbeleg, UTC-Konversionsüberlauf und nichtendliche JSON-Zahlen aus Exponentenüberlauf. [Testbeleg mit Datei-Hashes und Reproduktionsbefehl](literatur/materialien/emissions_step2_20261017/software_test_receipt.json). Der Testlauf erfolgte im Staging; bei der damaligen Übernahme wurden identische Code-/Testbytes per SHA-256 kontrolliert. Dies ist kein Datenpass für GGC und keine neue vollständige Modelltestsuite.

### Faktorenvertrag und GGC-Adapter

GGC und SHRECC werden als vorgelagerte Quellenadapter behandelt. Die Optimierung erhält später ausschließlich lokal gespeicherte, freigegebene Faktoren. Ein Solverstart löst keinen Datenabruf aus.

| Gemeinsamer Inhalt | Vorgeschlagener Vertrag und Abnahme |
|---|---|
| Stundenfaktoren | UTC-Zeitstempel, Faktor in `kg_CO2e/MWh`, Originaleinheit und Qualitätsstatus; genau eine Reihe je Methode, Region und Datenversion. Das XLSX-Originalschema ist inzwischen lesend geprüft; kein CSV-Schema wird daraus ohne Prüfung unterstellt. |
| Herkunft | Quelle/Q-ID, Abruf, Abfrage oder Exportauswahl, Rohdatei-SHA-256, Adapterversion und Hash der abgeleiteten Datei. Zugangsdaten gehören nicht in Metadaten oder Repository. |
| Methodik | Operational/Lifecycle, Production/Consumption, Gas-/GWP-Fassung, Region, Lieferpunkt/Spannung, Verlust- und Speicherbehandlung, Bezugs- und Hintergrundjahre, Methodenversion. Fehlende Angaben bleiben offen. |
| Zeitvertrag | Intervallbedeutung und Grenzen explizit; Abgleich mit den tatsächlichen UTC-Zeitstempeln des zu bewertenden lokalen Modelljahrs 2024, einschließlich Schalttag und Sommerzeit. 8.784 Zeilen allein genügen nicht. |
| Qualität | Keine NaN, Duplikate oder fehlenden Zielintervalle; bekannte Schätzwerte und Revisionen dokumentieren. Keine automatische Interpolation, Nullfüllung oder Quellenmischung. Eine Freigaberegel für Schätzwerte ist vorher zu entscheiden. |
| Einheiten | Bei bestätigtem GGC `g CO₂e/kWh` bleibt der Zahlenwert in `kg CO₂e/MWh` gleich; bei SHRECC `kg CO₂e/kWh` Multiplikation mit 1.000. Konkrete Wirkungseinheit vorher prüfen. |

`dynamic_emission_factors.py` bleibt der allgemeine CSV-Prüfer. Der GGC-XLSX-Adapter ist jetzt als Diagnosewerkzeug implementiert (folgender Abschnitt); der SHRECC-Adapter bleibt geplant; der betriebliche Bewertungsrunner ist im untenstehenden Abschnitt implementiert. CSV-/API-Schema sowie Zeit-/Qualitätssemantik sind dadurch nicht belegt. Die XLSX-Diagnose wird ohne erfundene Intervallbeginn-Metadaten ausgeführt.

<a id="ggc-adapter"></a>
### Implementiert: Original-XLSX-Adapter, 17. Oktober 2026

[prepare_ggc_emission_factors.py](../prepare_ggc_emission_factors.py) liest das konkret geprüfte GGC-XLSX-Schema ausschließlich lokal. Standardbibliothek plus vorhandener Kalendervertrag; keine Installation oder Solver-/GUI-Importe. Erwarteter Original-SHA-256 und Zone werden ausdrücklich übergeben. Blattbeziehungen, Header, Metadata, Dictionary und alle deklarierten Mix-/Scope-Gruppen werden geprüft, bevor eine Diagnose-CSV entsteht. Ein ausschließlich für Operational/Consumption erzeugter Originalexport wird ebenfalls unterstützt.

**Ausgabevertrag:** `source_utc_label` bezeichnet ein Quellenlabel, keinen bestätigten Intervallbeginn. `source_factor_raw` und Excel-Zeitserienwert erhalten die XML-Zahlenlexeme; `source_row`/`source_cell` binden jede Zeile an das Original. Zahlen werden mit `Decimal` gelesen. Bei bestätigter GGC-Einheit ist der Zahlenwert in `factor_kg_co2e_per_mwh` unverändert. Fehlende Totals bleiben `None` bzw. leere CSV-Felder, auch bei befüllten Komponenten. Qualitätsstatus ist `NotReported`.

Die Dictionary-Sekundenpräzision wird beim Dekodieren der Excel-Zeitserienwerte berücksichtigt. Nur Darstellungsreste bis 0,000001 Sekunden werden auf die nächste ganze Sekunde abgebildet; verschobene Sekunden/Minuten werden abgelehnt. In allen drei Originalen beträgt der größte beobachtete Darstellungsrest `2.30400E-7` Sekunden. Rohserienwerte bleiben erhalten. Diese numerische Dekodierung bestätigt keine Intervallposition. Die 1900-/1904-Datumsbasis wird ausdrücklich gelesen; Berechnungszeiten dürfen gültige Subsekunden enthalten.

Der Bericht trennt `preparation_completed`, `label_coverage_complete` und `factor_values_complete`; `scientific_release=false` und `interval_position_verified=false` sind stets gesetzt. Formelzellen einschließlich cacheloser Formeln, ungültige Zahlen, widersprüchliche Angaben, Duplikate, unsortierte oder intern lückenhafte Rohgruppen erzeugen einen fehlgeschlagenen Bericht **ohne CSV-Teilreihe**. Ein reguläres UTC-Jahr mit fehlenden Modell-Randlabels darf als Diagnose verarbeitet werden: fehlende Ziel-Labels werden aufgelistet, keine Zeilen erfunden. Keine Interpolation, Totalrekonstruktion, Kappung oder Production-Ersetzung.

Aufruf aus der Projektwurzel, vorhandenen Originalhash und ein jeweils **neues** Ausgabeziel verwenden:

```text
python prepare_ggc_emission_factors.py --xlsx "PFAD_ZUM_ORIGINAL.xlsx" --sha256 ORIGINAL_SHA256 --zone DE_LU --output-dir NEUER_DIAGNOSEORDNER
```

Ausgaben sind `preparation_report.json` und bei strukturell abgeschlossener Prüfung `ggc_source_labels_unreleased.csv`. Exit 0 bedeutet abgeschlossene Diagnose; wissenschaftliche Blocker bleiben im Bericht. Exit 2 bedeutet Struktur-/Eingabefehler. Die Diagnose-CSV hat absichtlich keine Modellspalte `timestamp` und ist **kein freigegebener Modellinput**. Es gibt keinen Release- oder Zeitverschiebungsschalter.

**Tatsächlich ausgeführt:** finale Adapterversion gegen alle drei Originale; jeweils 8.784 ausgewählte Labels, 8.783 befüllte Faktoren und ein leeres Total. Ein unabhängiger Standalone-Leser mit openpyxl 3.1.5 hat pro Datei alle 8.784 Zeilen-/Zellbezüge, Qualitätskennungen und Werte abgeglichen: 8.783 exakte Vergleiche `float(Decimal(CSV-Wert)) == Originalfloat`, einmal Original-`None` als Blank. Das ist eine technische Übernahmeprüfung, keine Bestätigung der Anbietermethode. Die unabhängig geprüften früheren CSV-Bytes sind mit den finalen Adapterausgaben identisch; frühere und finale Berichte bleiben getrennt erhalten.

**Softwareprüfung:** 30 neue synthetische [XLSX-Adaptertests](../tests/test_prepare_ggc_emission_factors.py) plus 26 bestehende CSV-Prüfertests, zusammen **56/56 bestanden**, Exit 0, Python 3.12.14. Enthalten sind fehlende Faktoren, Nullwerte, falsche Einheiten/Zonen, Datumsepochen, Jahresrand, Formeln/Fehlertypen, ZIP-/Header-/Zelldubletten, ungültige Zahllexeme, Datumsüberlauf, tatsächliche Modul-Hashbindung und Überschreibschutz. Die Fixtures sind ausdrücklich künstliche Softwaredaten. Reviewbefunde wurden korrigiert und mit Regressionen geprüft. [Befehl, Testausgabe und Codehashes](literatur/materialien/emissions_adapter_20261017/software_tests_v2.json).

| Finale Diagnoseausgabe | Inhalt |
|---|---|
| [DE_LU](../outputs_h2/eu_case_studies/historical_2024/emissions_diagnostics_20261017/DE_LU/preparation_report.json) | Vollständige Ziel-Labelmenge; Total `Data!Y95` bei `2023-12-31T23Z` fehlt. |
| [ES](../outputs_h2/eu_case_studies/historical_2024/emissions_diagnostics_20261017/ES/preparation_report.json) | Gleicher Label-/Wertbefund und dieselbe fehlende Stunde. |
| [DE_LU-Kontrolle](../outputs_h2/eu_case_studies/historical_2024/emissions_diagnostics_20261017/DE_LU_control/preparation_report.json) | Größerer Rohzeitraum; fehlendes Total `Data!Y191` bleibt erhalten. |

[Hashbindung der Ausgaben](literatur/materialien/emissions_adapter_20261017/adapter_run_receipt.json), [unabhängiger Vergleich](literatur/materialien/emissions_adapter_20261017/independent_original_comparison_v1.json) und [unveränderter ausgeführter Leser-Snapshot](literatur/materialien/emissions_adapter_20261017/independent_original_comparison_v1.py.txt). Die tatsächlichen Läufe erfolgten im Staging; bei Übernahme werden dieselben Code-/Ausgabebytes kontrolliert. Keine bestehenden Eingänge, Modellgleichungen oder Resultate wurden verändert.

Die erneute gezielte Prüfung offizieller Q021-/Q022-Seiten hat keinen zusätzlichen überprüfbaren Beleg für Intervallposition, stündlichen Qualitätsstatus oder die konkrete Lückenursache geliefert; [Zugriffsprotokoll](literatur/materialien/emissions_adapter_20261017/official_semantics_probe_receipt.json). Das ist keine allgemeine Aussage zur Erreichbarkeit des Dienstes. Die offenen wissenschaftlichen Voraussetzungen aus §9 bleiben bestehen.

<a id="bewertungsrunner"></a>
### Implementiert: separater Bewertungsrunner, 18. Oktober 2026

[reassess_h2_grid_emissions.py](../reassess_h2_grid_emissions.py) trennt historische Ergebnisprüfung, Quellenfreigabe und neue Arithmetik. Der Runner startet keinen Solver und verändert keine Originaldaten oder Kosten-/Dispatch-/Regulierungsergebnisse. Gegenwärtig unterstützt der produktive Parentvertrag ausschließlich die geprüften nativen EU-Volljahresarchive 2024 mit Metadatenschema 1.7. Ein isolierter arithmetischer Kern ist mit künstlichen Zeitreihen getestet; seine breitere Rechenfähigkeit ist keine Freigabe weiterer historischer Fälle.

**Bindung des bestehenden Ergebnisses:** Ein extern übergebener SHA-256 bindet `archive_manifest.json`. Das Manifest bindet die vier Parentdateien, ursprünglichen Input, Szenarienvergleich, historischen Validierungsbericht und archivierte Codekopien. Originalinput und `validated_input.csv` besitzen unterschiedliche eigene Hashes. Summary, Metadaten und Vergleich müssen denselben Fall, Zeitindex, Annualisierungsfaktor und H₂-Nenner beschreiben. Numerische Vergleichsfelder werden mit den vorhandenen feldbezogenen Toleranzen geprüft; Unterschiede der letzten Druckziffern unbenutzter Kosten-/Kapazitätsfelder werden nicht als Identitätsfehler behandelt. Beide Originaldateien bleiben über ihre vollständigen Hashes gebunden.

Der Runner prüft 8.784 eindeutige, sortierte UTC-Stunden, dieselben H₂-Lieferungen und eine einmalige Annualisierung. Native Pandas-CSV-Zeiten mit Leerzeichen statt `T` werden nur hinsichtlich dieses Zeichens normalisiert; ein expliziter UTC-Offset bleibt erforderlich. Zonenlose Zeiten, Lücken oder zeitlich verschobene Reihen werden abgelehnt. Die Metadatenangabe `end_timestamp_utc` bezeichnet das letzte Zeitlabel, nicht das exklusive Jahresende. Historische Modellvalidierung und heutige reine Dateibindungsprüfung werden getrennt ausgewiesen; aktuelle Runner-/Validator-Dateien werden nicht mit dem historischen Codestand gleichgesetzt.

**Freigabesperre:** `--preparation-dir` liest die Diagnose, bindet bei vollständigem Originalvertrag auch Original-/CSV-Hashes und nennt die vorgesehenen Rechenschritte. Diese Route hält **immer vor der Multiplikation an**, auch bei manuell gesetzten Freigabeflags oder null Netzimport. Sie erzeugt ausschließlich `reassessment_report.json`, keine Stundenemissionen oder neue Jahreskennzahl.

Eine echte Bewertung benötigt `--release-id` aus der fachlich gepflegten Projektregistrierung `input_data/h2_dynamic_factor_releases.json`. **Aktuell existieren zwei begrenzte Electricity-Maps-Direct-Verträge für DE und ES** (§5a), keine GGC-Freigabe. Die Registrierung bindet Quellenentscheidung, Methoden-/Raum-/Zeit-/Qualitätsnachweise, Originale, Verarbeitungscode, Aufbereitungsbericht und Faktoren-CSV. Ein Flag oder Hash allein ist keine wissenschaftliche Eignungsprüfung. Der Runner besitzt weder Freigabe- noch Override-Funktion.

Im GGC-Pfad wird die Kette Original-XLSX → Aufbereitungsbericht → unveränderte Aufbereitungs-CSV → normierte Faktoren-CSV geprüft. Im Electricity-Maps-Pfad werden beide Jahres-CSVs → Aufbereitungsbericht → vorbereitete CSV einschließlich jeder Originalzeile geprüft. Keine künstlichen Excel-Zellbezüge; die Quellzone DE bleibt von der Modell-Marktzone DE_LU getrennt. Fehlende Faktoren, abweichende Zeitlabels, veränderte Zahlenwerte und hochgestufte Qualitätskennungen werden abgelehnt. Electricity Maps `false` bleibt `SourceNotEstimated`; GGC `NotReported` wird nicht zu `Actual`. Die konkrete Entscheidung muss alle erlaubten Statuswerte ausdrücklich decken.

Die Rechenregel lautet:

```text
Stundenemission[t] = grid_import_mwh[t] * factor_kg_co2e_per_mwh[t]
Jahresemission     = annualization_factor * sum(Stundenemission[t])
Netzstrombeitrag   = Jahresemission / annual_h2_delivered_kg
```

In der Ergebnis-CSV werden `parent_hourly_csv_row`, `factor_csv_row`, Quellenrohwert, Originalzeile/-zelle, Quellenzeitlabel, unveränderter Quellenstatus, Originaleinheit, Skala 1 sowie Original-, Faktoren- und Parent-Hashes erhalten. Der Bericht bindet auch die erzeugten Stunden-/Summary-Dateien per Hash und die Stunden-CSV per Zeilenzahl. Preise, Kapazitäten und ursprüngliche regulatorische Bewertung werden nicht neu gerechnet.

**Arithmetische Prüfung und Grenzen:** Stundenprodukte und Summen werden zusätzlich mit Decimal aus den bereits geparsten Floatwerten nachgerechnet. Das ist eine Kontrolle der Arithmetik, keine unabhängige Prüfung der Originalzahlenlexeme oder Anbietermethode. Die Originalübernahme wird durch die getrennten Dateiaudits und die erhaltene Quellenkette belegt. Für die sechs tatsächlichen Electricity-Maps-Auswertungen prüft zusätzlich der in §5a dokumentierte Nachrechenweg alle Produkte unmittelbar mit den ursprünglichen Zahlenstrings. Übernommene Toleranzen aus dem aktuellen und archivierten `validate_h2_results.py`: H₂ `1e-4 kg`, Annualisierung `1e-9`, Stundenemission `1e-5 kg CO₂e`, Jahressumme `max(1e-4, 1e-8 × max(abs(Jahreswert), 1)) kg CO₂e`. Diese Werte sind numerische Prüfgrenzen, keine empirischen Unsicherheitsintervalle.

**Historischer Teststand vor der Electricity-Maps-Erweiterung:** 40 neue [Runner-Tests](../tests/test_reassess_h2_grid_emissions.py) plus die bisherigen 30 XLSX- und 26 CSV-Prüfertests, insgesamt **96/96 bestanden**, Exit 0, Python 3.12.14. Alle numerischen Testfälle und positiven Freigabe-Fixtures sind ausdrücklich künstliche Softwaredaten. Die Tests prüfen MWh ohne zweite Zeitmultiplikation, Annualisierung/Nenner, Quellen- und Ausgabehashes, Zeilenherkunft, explizite UTC-Offsets, Parser-/Überlaufgrenzen, Sperren, Veränderungen und Überschreibschutz. [Ausgeführter Befehl, Ausgabe und unveränderte Vor-/Nach-Codehashes](literatur/materialien/emissions_runner_20261018/software_test_receipt_v4.json).

Im damaligen GGC-Arbeitsschritt wurden die sechs bestehenden Hamburg-/Huelva-D0-Fälle S0/S1/S2 ausschließlich technisch vorgeprüft: Archiv-/Fallbindung für alle sechs erfolgreich; **0 Aufrufe der Emissionsrechnung**. Alle sechs hielten mit `unreleased_preparation` an. Das ist kein neuer wissenschaftlicher Parent-Versuchsplan und keine Emissionsneubewertung. [Sechs-Fälle-Nachweis](literatur/materialien/emissions_runner_20261018/actual_parent_preflight_v4.json) und [unveränderter ausgeführter Prüfer-Snapshot](literatur/materialien/emissions_runner_20261018/check_actual_parents_v4.py.txt). Einzelberichte liegen unter `outputs_h2/eu_case_studies/historical_2024/emissions_preflight_20261018/`.

Dieser frühere GGC-Test-/Vorprüfstand bleibt als Nachweis erhalten. Inzwischen wurde der Runner um Electricity Maps erweitert und mit 53 Tests geprüft; die sechs tatsächlichen, separat begrenzten Direct-Neubewertungen stehen in §5a. Die GGC-Sperren und die Trennung von Softwareprüfung und fachlicher Eignung bleiben erhalten.

### Spätere Integration in neue Läufe und getrennte LCA

GGC Operational/Consumption ist der zur Vorbereitung beschlossene betriebliche Quellenpfad. Vor der ersten Anwendung sind DE_LU/ES-Abgrenzung, aktuelle Methodenversion, Kalender, Datenvollständigkeit und zulässige Schätzbehandlung ausdrücklich festzuhalten. Eine negative Faktorbeobachtung darf nicht still gekappt werden: Der heutige Betriebsinput verlangt nichtnegative Faktoren; ein Konflikt ist methodisch und technisch zu klären.

Für eine spätere SHRECC-Strom-LCA ist eine Erweiterung des derzeit auf betriebliche GGC-/Electricity-Maps-Verträge begrenzten Runners mit eigener Methodenkennung und separaten Ausgaben geplant. Sie erhält ihre eigene Hintergrund-/Charakterisierungs-, Netz- und Mappingbindung. Der SHRECC-Adapter exportiert die ungewichtete Stundenvariable `intensity`, keine bereits gewichteten Jahresbeiträge. GGC-Lifecycle wäre eine weitere separat geprüfte Methode. Keine Addition vollständiger Operational- und Lifecycle-Faktoren; Consumption enthält zugeordnete Importemissionen bereits und bekommt keinen zusätzlichen Handelsaufschlag.

Danach kann die freigegebene betriebliche Reihe für **neue** Läufe an die vorhandene Eingabespalte `grid_emission_factor` angeschlossen werden. Dafür ist ein dynamischer Freigabepfad parallel zu `prepare_eu_static_inputs.py` nötig; dessen statischer Quellenvertrag wird nicht umetikettiert. Runner, Sidecars und Validator müssen den neuen Methoden-/Datenvertrag ausdrücklich erkennen. Die LCA-Reihe bleibt getrennt vom betrieblichen und regulatorischen Feld. Zielfunktion und Modellrestriktionen werden durch diese Bewertungsintegration nicht geändert.

### Vorgesehene Prüfung und GUI-Anbindung

Die synthetischen Parser-, Einheiten-, Kalender- und Arithmetiktests sind ausgeführt. Die tatsächliche Electricity-Maps-Neubewertung mit vollständiger Rohwert-Nachrechnung ist in §5a abgenommen. Gesonderte Prüfungen für neue Modellläufe, SHRECC-Erweiterung und GUI-Anbindung stehen aus. Abnahmefälle umfassen: konstante Reihe gegen bisherige Stundenmultiplikation, zeitvariable Reihe mit direkt nachgerechneten Produkten, Schalttag/Sommerzeit, Lücke/Duplikat, falsche Region oder Einheit, fehlender Schätzstatus und veränderter Parent-/Faktorhash. Toleranzen müssen aus dem begründeten bestehenden Prüfvertrag übernommen bzw. vor Verwendung festgelegt werden.

Softwaretests, historische Parent-Validierung, neue Bewertungsprüfung und wissenschaftliche Faktorenfreigabe bleiben getrennte Nachweise. Ein alter Prüfbericht erhält durch den neuen Runner keine zusätzliche Gültigkeit.

Nach erfolgreicher Abnahme zeigt die GUI je Bewertung Quelle, Operational/Lifecycle, Production/Consumption, Daten-/Methodenjahr, Schätzanteil und Prüfstatus. Stundenkurve und Jahreskennzahl sind an denselben Faktorvertrag gebunden. Kosten-/Auslegungswerte werden weiterhin als Parent-Ergebnisse angezeigt. Der spätere interaktive Rechenweg erklärt die tatsächliche Kette Quelle → Faktoren → Stunden-Netzbezug → Stundenprodukt → Jahressumme → H₂-bezogene Kennzahl; Anklicken startet keinen Solver.

<a id="freigabe"></a>
## 9. Abnahme und nächster Arbeitsschritt

| Voraussetzung | Electricity Maps Direct, aktueller Stand | GGC, weiterhin eigener Diagnosepfad |
|---|---|---|
| Originale / Integrität | Vier CSVs vollständig gelesen und gehasht. | Drei XLSX-Originale mit erhaltenen Audits. |
| Vollständige Faktoren | Je Standort 8.784 echte Direct-Werte aus 2023/2024. | Je Zone ein fehlendes Consumption/Operational-Total; keine Ersatzregel. |
| Zeitvertrag | UTC im CSV-Header, Stundenanfang Q028; exakte Modellstunden geprüft. | UTC belegt; Anfangsannahme dokumentiert, explizite Exportbestätigung offen. |
| Qualität | Alle ausgewählten Flags `false`, unverändert als `SourceNotEstimated`; keine empirische Validierungsbehauptung. | Explizite Stundenflags fehlen; `NotReported` bleibt unverändert. |
| Methode / Geografie | Eigene Provider-Direct-Referenz; EU-ETS-/Verlust-/KWK-/Versionsgrenzen offengelegt, DE bleibt DE. | Quellen-/Qualitäts-/Versionsfragen und Lücke weiterhin offen. |
| Software | 32 Aufbereiter- und 53 Runner-Tests bestanden, getrennte Versionsbelege. | Historische Adapter-/Prüfertests und Diagnosen bleiben erhalten. |
| Tatsächliche Rechnung | Sechs D0-Fälle; 52.704 Rohwertprodukte nachgerechnet, 117 Dateien unverändert. | Keine GGC-Emissionsrechnung oder Faktorenfreigabe. |
| Weiterer Anschluss | Neue Modellläufe, Sidecars/Validatoren und aktive GUI-Anzeige angeschlossen; umfassende interaktive Pipeline bleibt gesondert. | Bei späterer Nutzung offene Belege zuerst klären. |

Eine möglicherweise erforderliche neue wissenschaftliche Annahme wird vor Verwendung ausdrücklich zur Entscheidung gestellt. Für die abgeschlossene Direct-Referenz wurden publizierte Originalwerte verwendet, keine Lücken gefüllt und keine zusätzlichen Verlust-/Gasfaktoren erfunden. Quellenbezogene Eignung, Softwareprüfung, tatsächliche Rechenprüfung und vollständige wissenschaftliche Modellvalidierung bleiben getrennt.

<a id="nachweise"></a>
## 10. Prüfhistorie und technische Nachweise

Die Fachdokumentation ist auf ausdrücklichen Nutzerwunsch in dieser Datei zusammengeführt. Allgemeine Projekt-, Methoden-, Fallstudien-, Batterie- und GUI-Dokumente bleiben erhalten. Technische JSON-Belege, Originalquellen und ausführungsgebundene Skripte sind keine weiteren Markdown-Themendateien.

| Prüfschritt am 17.10.2026 | Erhaltener Befund und heutige Einordnung |
|---|---|
| Paper, Notebook, Paket | Q017/Q019 vollständig gelesen; Q018 nur Startseite; Q020 gezielte statische Pfade. Keine numerische SHRECC-Reproduktion. |
| Frühe GGC-Zugangsprüfung | Portal/API gelesen, Formularabschluss ohne Werkzeug-Dateiübernahme. V3 zuerst unter anderem Pfad nicht erreichbar, später als Q024 tatsächlich geprüft. Kein genereller Dienstausfall behauptet. |
| Bilanzwahl | Zunächst Entscheidungsvorlage, anschließend ausdrückliche Consumption-Zustimmung. Frühere offene Wahl ist durch Abschnitt 2 ersetzt. |
| Tagesexporte DE_LU | Nur 31.12.2024, vier GHG-Gruppen ×24 und zwei Leistungsgruppen ×24. Alle numerischen Felder befüllt; interne Totals passen bis Rundungsreste. Kein Jahres-/ES-Nachweis. |
| UTC-Jahresdateien DE_LU | Vier GHG- und zwei Leistungsgruppen mit je8.784 vollständigen UTC-Labels 2024. Falsche Randlabels für das lokale Modelljahr; noch kein Modellinput. |
| Beide Zonen mit Randtagen | Vollständige Zielzeitlabels; eine echte Verbrauchswertlücke je Zone. Abschnitt 4 und Zonen-Audit sind der aktuelle Stand. |
| Zusätzlicher DE_LU-Kontrolltest | 48 weitere Randlabels; gleiche leere Stunde und sämtliche überlappenden Operational/Consumption-Totals unverändert. |

Frühere Tages-/UTC-Jahresrohdateien wurden vom Nutzer aus dem Datenordner entfernt und werden nicht wiederhergestellt. Historische Audits bewahren ihre damaligen Werte, Bereiche, Hashes und Prüfung; sie ersetzen keine gelöschten Originale. Frühere Hinweise „noch keine Datei“, „ES fehlt“ oder „Bilanzwahl offen“ sind historische Zustände und gelten nicht als aktueller Arbeitsauftrag.

### Erhaltene Nachweisdateien

Die folgende Liste bündelt sämtliche lokalen technischen Nachweisverweise der zusammengeführten Dokumente, zusätzlich zum neuen Kontrolltest. Code, Quellen und Resultate behalten ihre Ablagen und Versionsbindung.

- [lokale Verlags-PDF](literatur/1-s2.0-S2352711025003280-main.pdf)
- [ausgeführtes Erstzeilen-Leseskript](literatur/materialien/emissions_complete_20261017/audit_missing_hour_imports.py)
- [Ausgeführter Zonen-Auditor](literatur/materialien/emissions_complete_20261017/audit_zone_exports.py)
- [Unabhängiger ES-XML-/Dezimal-Audit](literatur/materialien/emissions_complete_20261017/independent_es_xml_audit.json)
- [unveränderter Reader-Snapshot](literatur/materialien/emissions_complete_20261017/independent_es_xml_audit.py.txt)
- [Pfade, Datei-Hashes und reine Erstzeilenprüfung](literatur/materialien/emissions_complete_20261017/missing_hour_imports.json)
- [Zonen-Datenaudit und konkrete Freigabehindernisse](literatur/materialien/emissions_complete_20261017/zone_exports_audit.json)
- [Abrufbeleg](literatur/materialien/emissions_step1_20261017/method_fetch_receipt.json)
- [Eigener technischer Zugangsbeleg](literatur/materialien/emissions_step2_20261017/access_receipt.json)
- [GHG-Tagesaudit, historischer Nachweis](literatur/materialien/emissions_step2_20261017/provided_exports_audit.json)
- [Testbeleg mit Datei-Hashes und Reproduktionsbefehl](literatur/materialien/emissions_step2_20261017/software_test_receipt.json)
- [GHG-UTC-Jahresaudit, historischer Nachweis](literatur/materialien/emissions_year_20261017/annual_exports_audit.json)
- [ausgeführte Jahres-Auditor](literatur/materialien/emissions_year_20261017/audit_year_exports.py)
- [unabhängiger Emissions-XML-Audit](literatur/materialien/emissions_year_20261017/independent_emissions_xml_audit.json)
- [unveränderter Code-Snapshot](literatur/materialien/emissions_year_20261017/independent_emissions_xml_audit.py.txt)
- [Portal-/Exportprüfung](literatur/materialien/green_grid_compass_20261017/inspection_receipt.json)
- [PDF-Dateibeleg](literatur/materialien/green_grid_compass_20261017/report_receipt.json)
- [Materialien](literatur/materialien/shrecc_brightcon_2026)
- [Paketbeleg](literatur/materialien/shrecc_brightcon_2026/package_receipt.json)
- [Repository-Beleg](literatur/materialien/shrecc_brightcon_2026/source_receipt.json)
- [Zusätzlicher DE_LU-Vergleich](literatur/materialien/emissions_consolidate_20261017/de_export_comparison.json)
- [Unveränderter Vergleichsskript-Snapshot](literatur/materialien/emissions_consolidate_20261017/compare_de_exports.py.txt)

- [XLSX-Adapter: Ausführungs- und Hashbeleg](literatur/materialien/emissions_adapter_20261017/adapter_run_receipt.json)
- [Adapter- und CSV-Softwaretests](literatur/materialien/emissions_adapter_20261017/software_tests_v2.json)
- [Unabhängige Original-/CSV-Übernahmeprüfung](literatur/materialien/emissions_adapter_20261017/independent_original_comparison_v1.json)


### Abschließende Start- und Veröffentlichungsprüfung, 19.10.2026

CLI und GUI wählen ausdrücklich die [aktive dynamische Konfiguration](../input_data/h2_eu_case_studies_dynamic.json). `input_data/h2_eu_case_studies.json` bleibt als byteidentische historische Snapshot-Konfiguration erhalten. Dadurch verursacht die neue aktive Auswahl keine Prüfsummenabweichung im bisherigen Einrichtungs-/Wiederherstellungsweg. [53 Konfigurations-/Runnerprüfungen](literatur/materialien/dynamic_model_integration_20261018/versioned_design_tests.json) und [Snapshotprüfung](literatur/materialien/dynamic_model_integration_20261018/startup_snapshot_check.json): 1.468 Dateien geprüft, keine Wiederherstellung, kein Optimiereraufruf. [Aktive CLI-/GUI-Auswahl](literatur/materialien/dynamic_model_integration_20261018/active_design_selection.json).

Die echte Streamlit-Oberfläche bestand zusätzlich zwei [Prüfungen für Standardvergleich und dynamische Emissionsansicht](literatur/materialien/dynamic_model_integration_20261018/gui_ui_smoke_tests.json); die Testfixture verbietet neue Optimierungsaufträge. Vorherige numerische Abnahmen behalten ihren jeweiligen historischen Code-/Quellenstand.

Der reine Datencommit [6425df6](https://github.com/MericVural/Opt_H2_Meric/commit/6425df6c7b301023163611441066420e48c35cba) wurde auf `h2-single-site` gepusht und am Remote verifiziert: 16 unveränderte Wetter-/Strompreis-/historische Modell-CSVs, Dateizuordnung sowie Quellen-/Zugangshinweise. [Pushnachweis](literatur/materialien/dynamic_model_integration_20261018/data_push_receipt.json). Electricity-Maps-/GGC-Originaldateien und rekonstruierbare dynamische Faktoren sind nicht enthalten. Die aktiven Modell-/GUI-Codeänderungen sind lokal; sie waren nicht Gegenstand dieses ausdrücklich auf die Datenordner begrenzten Commits.


### Korrektur des neuen GUI-Auftragswegs, 19.10.2026

Der neue Auftrag `20261019_012309UTC_441a4f2a8e3e` brach vor dem Solverstart mit vier angeforderten und null abgeschlossenen Fällen ab. Ursache war die technische Auftragskopie: `gui/jobs.py` kopierte den Python-Code nach `evidence/code`, aber nicht die relativ dazu registrierten dynamischen Freigabe- und Quelldateien. Die Meldung über eine fehlende Registrierung betraf diesen Auftragsordner; die vorhandenen V2-Verträge und Quellenentscheidungen im Repository fehlten nicht. Frühere reine Anzeigeprüfungen deckten diesen Startweg nicht ab.

Die Vorprüfung gibt jetzt die vollständig geprüfte `bound_files`-Quellenkette zurück. Der Auftrag friert diese Dateien byteidentisch mit ein, einschließlich Registry, Freigabe, Review, Original-CSVs, Vorbereitung, Faktoren-CSV und ursprünglichem Modellkalender. `frozen_dynamic_sources.json` ordnet ursprüngliche absolute Provenienzpfade den lokalen Kopien zu. Originalberichte und CSV-Zeilen werden nicht umgeschrieben. Der Leser prüft Pfadbegrenzung und Hashes; der Worker prüft die eingefrorenen Dateien und die Zuordnung vor dem Start. Die Zuordnungsdatei ist außerdem Teil der überwachten Quellenkette für die Cacheprüfung. Es gibt keinen statischen Ersatzpfad und keine Abschaltung der Quellensperren.

Die echten D0-Daten beider Standorte mit je 8.784 Stunden und allen vier Szenarien bestehen die Vorprüfung aus dem eingefrorenen Auftragsordner, ohne Optimierung. Ein danach absichtlich verändertes Mapping wird vor dem nativen Prozessstart abgewiesen. Hinzu kommen Tests mit künstlichen Dateien für fehlende Originale, veränderte Kopien, unbekannte Zuordnungen, unzulässige Pfade und den unveränderten direkten Dateizugriff. Bestehende Quellen-/Runner-, GUI-Adapter- und Statusprüfungen wurden erneut ausgeführt; exakte Befehle, Testzählungen, Ausgaben und Vor-/Nach-Codehashes im [Prüfnachweis](literatur/materialien/dynamic_gui_worker_fix_20261019/software_test_receipt.json).

Es wurden keine neuen Volljahresoptimierungen durchgeführt. Bestehende numerische Regressionen verwenden kurze künstliche Testfälle. Zielfunktion, Modellgleichungen, externe Werte, Qualitätsregeln und regulatorische Bewertung bleiben unverändert. Der fehlgeschlagene Originalauftrag bleibt als Nachweis erhalten; neue Aufträge verwenden die korrigierte Paketierung. Externe Quellen bleiben Q028–Q032; diese Fehlerkorrektur führt keine neue wissenschaftliche Annahme oder Quelle ein.

### Statische GUI-Aufträge gelöscht, 19.10.2026

Auf ausdrücklichen Nutzerauftrag wurden die 16 früheren GUI-Aufträge vom 04.–13.10.2026 mit dem Quellenvertrag `static_annual_national_net_generation_proxy` gelöscht: 96 native Ergebnisfälle, insgesamt 1.290 Dateien und 427.791.388 Bytes unter `outputs_h2/gui_runs`. Neun Aufträge waren abgeschlossen, sieben hatten veraltete Laufstatusmeldungen ohne zugehörige aktive Prozesse. Ein Versuch enthielt noch keine Ergebnisfälle. Die Zuordnung wurde anhand der eingefrorenen Quellenverträge und Inputs geprüft, die Zielpfade und Dateien vor dem Löschen per Hash erfasst. [Löschbeleg](literatur/materialien/static_gui_cleanup_20261019/deletion_receipt.json).

Erhalten sind der erfolgreiche dynamische Hamburg-D0-Auftrag `20261019_013654UTC_d943ad439a28` mit vier Szenarien und der frühere fehlgeschlagene dynamische Versuch ohne Ergebnisse. Die dynamischen Ergebnisdateien blieben unverändert. Die GUI-Auftragsuche findet nur noch den erfolgreichen dynamischen Auftrag mit vier Ergebniszeilen; keine gelöschten statischen GUI-Aufträge. [Ausgeführte Nachprüfung](literatur/materialien/static_gui_cleanup_20261019/verification.json).

Die registrierten wissenschaftlichen Referenzarchive außerhalb von `gui_runs` bleiben erhalten: Ihre gespeicherten Betriebspläne werden weiterhin für die ausdrücklich dynamische GUI-Neubewertung benötigt. Sie sind nicht mit den gelöschten zusätzlichen GUI-Aufträgen gleichzusetzen. Der Referenzsnapshot besteht unverändert für 1.468 Dateien und 279 native Ergebnisordner; keine Wiederherstellung, kein Solverlauf, keine Code-/Parameter-/Faktoränderung. Beide dynamischen Quellenketten bestehen mit je 8.784 Stunden. Quellenregister und externe Methodik bleiben unverändert; diese Bereinigung führt keine neue Quelle oder wissenschaftliche Annahme ein.


### Vollständiger EU-Ergebnisreset; Namibia erhalten, 19.10.2026

Der Nutzer hat die Bereinigung auf sämtliche bisherigen Hamburg-/Huelva-Analysen erweitert und Namibia ausdrücklich ausgenommen. Daraufhin wurden 232 native EU-Ergebnisfälle, zugehörige Tabellen/Grafiken und die beiden bis dahin vorhandenen GUI-Aufträge entfernt: insgesamt 1.627 Dateien. Auch die zuletzt erzeugten vier dynamischen Hamburg-Fälle gehören zu diesem abgeschlossenen Reset. Die EU-Registry enthält keine registrierten alten Basis-/Sensitivitätsreihen mehr; ohne einen neuen Auftrag sind ihre Ergebnisansichten leer. [Exakte Löschliste und Hashes](literatur/materialien/eu_analysis_reset_20261019/deletion_receipt.json).

Namibia bleibt vollständig erhalten: 328 Dateien und sämtliche Registry-Verweise wurden byte- beziehungsweise strukturidentisch geprüft. Gemeinsame Tabellen, die Namibia benötigt, bleiben erhalten; sie werden nicht mehr als EU-Ergebnisquelle registriert. Die 27 aktiven Quellen-/Inputdateien einschließlich der beiden historischen, im Emissionsvertrag gebundenen Kalendereingänge bleiben ebenfalls byteidentisch. Die vorhandenen EU-Parameter werden separat als Konfigurationsreferenz ohne Ergebnisfelder erhalten; neue dynamische Berechnungen bleiben möglich. Keine neue wissenschaftliche Annahme, Änderung von Parametern oder Datenwerten.

Die ursprünglichen Snapshot-ZIP-Dateien und ihr Manifest bleiben unverändert. `gui/data_snapshot/retired_results.json` bindet 1.131 absichtlich gelöschte Ergebnisdateien an ihre Originalhashes. Die Einrichtung überspringt sie, sodass alte EU-Ergebnisse nicht automatisch wiederhergestellt werden. Die Quellen-/Inputprüfung und Namibia-Wiederherstellung bleiben aktiv. Sieben ausgeführte Softwaretests prüfen die Pfad-/Hashbindung und die Ablehnung einer Unterdrückung von Eingabedateien. Die GUI wurde tatsächlich neu gestartet, damit vorherige Diagramme nicht im Sitzungsspeicher bleiben. Namibia wurde durch Dateihashes und unveränderte Registry-Verweise geprüft. Weitergehende automatische Streamlit-/historische Neuauswertungsprüfungen wurden während paralleler neuer Jahresläufe abgebrochen und werden nicht als bestanden ausgegeben; eine vollständige erneute Auswertung aller historischen Namibia-Diagramme ist nicht Bestandteil dieser Abnahme.

Während der Nachprüfung wurden unabhängig davon zwei neue Hamburg-Aufträge gestartet (`20261019_020603UTC_afc269fd5fec`, `20261019_020707UTC_00d51df7a7c4`). Diese nach dem Reset gestarteten Aufträge bleiben erhalten und dürfen neue Werte erzeugen. Exakte ausgeführte Tests, Grenzen und Codehashes: [Softwareprüfung](literatur/materialien/eu_analysis_reset_20261019/verification_tests.json); [Datei-/Registry-/Snapshotprüfung](literatur/materialien/eu_analysis_reset_20261019/verification.json). Diese Bereinigung selbst startet keinen Optimierer. Frühere Zahlen, Auswertungen und Abnahmen in der Dokumentation sind historische Nachweise und keine aktuell gespeicherten EU-Analysen.


### Stündliches Batterie-CO₂-Konto und GUI-Anschluss, 20.10.2026

Der Nutzerauftrag konkretisiert ein Stundenkonto für die mit Netzladung verbundenen Emissionen. Vorab wurde proportionale Mischung am gemeinsamen Strombus und im Batterieinhalt mit separater Verlustzuordnung vorgeschlagen. Der Anschluss verwendet diese offen ausgewiesene Zuordnungskonvention; die Mengen sind eine eigene Modellrechnung, keine gemessene Herkunft einzelner Elektronen. Q011, §2.2, begründet gleichmäßige Mischung als Flow-tracing-Konvention; die folgenden Speicherrekursionen und die offene Anfangsbehandlung sind eine eigene Modellumsetzung. Keine Übernahme der Technologie-LCA-Faktoren aus Q011. Die realen stündlichen Eingangs-Netzfaktoren bleiben Q028–Q032.

**Abgrenzung:** Das Optimierungsziel bleibt die Kostenminimierung unter den gewählten Stromkorrelationsbedingungen. Batteriegröße, Leistung, Ladung und Entladung wirken im Optimierer. Das CO₂-Konto bewertet den resultierenden Dispatch und führt keinen CO₂-Preis oder Emissionsgrenzwert ein. Es ist vom bereits genehmigten EE-Zeitkorrelationskonto getrennt. Die Anlagenemissionen bleiben `Summe(Netzimport_t × Netzfaktor_t)`; die unten verteilten Beträge werden nicht erneut addiert. Das Konto erfasst ausschließlich den betrieblichen Netzstrombeitrag, weder vollständige Produkt-LCA noch Batterieherstellung.

Für Stundenenergie C (Ladung), D (Entladung), G (Netzimport), R (PV-/Wind-Selbstverbrauch am Bus), physische Energie E, Lade-/Entladeeffizienz eta_c/eta_d und Standbyverlust s gilt:

- Netzanteil der Ladung: `G_bat,t = C_t × G_t / (G_t + R_t)`; bei leerem Bus und ohne Ladung null. Das ist eine proportionale Aufteilung. Netzimport für den direkten Prozess verbleibt außerhalb dieses Batteriezugangs.
- Emissionszugang vor Ladeverlust: `A_t = G_bat,t × f_grid,t`, mit dem tatsächlichen Faktor der Ladestunde.
- Bekannter Emissionsbestand K: Anfang vor der ersten Stunde null bekannte Emissionen, bei unbekannter Emissionsintensität des gesamten ursprünglichen Anfangsenergieinhalts. Das ist keine Null-Emissionsgutschrift.
- Bekannte Intensität des vorherigen Energieinhalts: `k_t = K_vor / E_vor`. Bei leerem Speicher ist keine Entnahme erlaubt.
- Entladungszuordnung am Bus: `O_t = D_t × k_t`; Ladeverlust `(1−eta_c)×A_t`, Standbyverlust `s×K_vor`, Entladeverlust `(1/eta_d−1)×O_t`.
- Bekannter Endbestand: `K_t = K_vor + A_t − O_t − Ladeverlust − Standbyverlust − Entladeverlust`.
- Unbekannte Anfangsenergie U wird proportional mitgeführt: `U_t = (1−s−D_t/(eta_d×E_vor))×U_vor`. Sie erhält keinen erfundenen Emissionsfaktor. Ein zusätzliches Konto für belegte Netzenergie verwendet dieselbe Rekursion plus `eta_c×G_bat,t`.

Am ersten Originalschritt ist `E_vor = E_0` (Original-Selbstbezug), `U_vor = E_0` und nur `K_vor = 0` als *bekannter* Anteil. Der erste Ladevorgang wird mit seinen tatsächlichen Netzstromemissionen erfasst. Physikalischer Selbstbezug, Schlussbedingung `E_letzte >= E_0` und das separate EE-Konto werden nicht verändert. Lade- und Entlademodus bleiben gegenseitig ausgeschlossen; daher benötigt die Mischung keinen gleichzeitigen internen Rückfluss.

**Anzeigevertrag:** `battery_co2_known_stock_kg_co2e` zeigt nur den nachgewiesenen Anteil. Der vollständige Bestand und seine Intensität bleiben leer, solange unbekannte Anfangsenergie vorhanden ist (numerische Nullgrenze 1e-9 MWh). Unbekannte Energie und Entladung werden separat exportiert. Emissionszuordnungen zu Verlusten verschwinden nicht aus der Bilanz. Das Konto wird über die gesamte gespeicherte Reihe gerechnet, bevor ein Tages-/Stundenausschnitt ausgewählt wird. Ein Ansichtswechsel setzt den Bestand nicht zurück. Bei dynamischer GUI-Neubewertung werden native CO₂-Spalten zusätzlich erhalten; gespeicherte Originaldateien bleiben unverändert.

**Implementierung:** `h2_battery_carbon.py`, Anschluss in `h2_battery.py`, Laufmetadaten in `run_single_site_h2.py`, unabhängige Exportprüfung in `h2_battery_validation.py`, GUI-Konto in `gui/battery_plotting.py` und `gui/research_workspace.py`. Die Gleichungen des originalen Ammoniakmodells bleiben unverändert. Die noch geplante vollständige Pipeline soll jede dieser Zuordnungen, die genaue Quelle, Einheit, Ladestunde, Anfangsunsicherheit und Bilanzgrenze sichtbar machen. Technische Prüfung und endgültiger Ausführungsstand werden im zugehörigen JSON-Nachweis festgehalten; kein empirischer Validitätsnachweis durch Softwaretests.


**Korrektur der Exportgenauigkeit.** Die Rundung in der regulatorischen Nachberechnung erfasst nur die dort berechneten Strom- und Emissionsgrößen. Dadurch behalten Batterieinhalt und unbekannter Anfangsbestand die Werte, auf deren Grundlage das CO₂-Konto seine Vollständigkeit ausweist. Bei Huelva D0 mit 1.300.000 kg/Jahr hatte der frühere Export solche Restwerte in 2 Stunden von S2 und 24 Stunden von S3 auf Null gesetzt. Der gespeicherte Prüfnachweis dokumentiert die Abweichungen. [Prüfprotokoll des ursprünglichen Auftrags](../outputs_h2/gui_runs/20261205_074049UTC_a8d4eaf44707/runs/000_D0/runs/baseline/validation/validation_checks.csv)

### Technischer Abschluss des Batterie-GUI-Anschlusses, 21.10.2026

Der Anschluss ist installiert. Die laufende Oberfläche zeigt unter **Analyse → Neu berechnen** die aktivierte, abwählbare Batterieoption einschließlich vorläufiger Geldbasis und Finanzierung. Neue EU-Analyse- und Sensitivitätsaufträge übernehmen die Batterie in die native Auslegungs- und Betriebsoptimierung. Die Stundenansicht **Betrieb → Batterie & CO₂-Konto** stellt die zugehörigen Kurven, Tabelle und CSV bereit; alte Fälle ohne Batterie enthalten dadurch keine nachträglich erfundenen Batterieergebnisse.

Die abgeschlossenen Prüfläufe umfassen **127 Modell-/Kontoprüfungen**, **46 Adapter-/Quellen-/Kontoprüfungen** sowie **drei gezielte GUI-Abnahmen**. Die beiden großen Gruppen überschneiden sich bei 13 Kontoprüfungen und dürfen nicht als disjunkte Tests summiert werden. Die GUI-Abnahmen prüfen den tatsächlichen Schalter und die Weitergabe an Sensitivitätsaufträge, sechs eingefrorene Auftragspläne für beide EU-Standorte und alle drei Lieferprofile mit vier Szenarien sowie die Stundenanzeige mit exakter CSV und fortgeführtem Bestand bei geändertem Ausschnitt. Je Plan wurde der vollständige Kalender mit 8.784 Stunden vorgeprüft; das ist **keine Volljahresoptimierung**. Numerische Optimierungstests verwenden kurze synthetische Softwarefälle.

Frühere Fehlversuche wegen eines falschen Testdateinamens, eines fehlenden Testordners und der Windows-Pfadlängengrenze bleiben mit den erfolgreichen Korrekturläufen erhalten. Matplotlib/PyParsing-Abkündigungswarnungen sind in den Originalausgaben dokumentiert. Die abschließende Hashprüfung bestätigt 24 unveränderte geschützte Dateien, darunter fünf Original-Ammoniakdateien und die zuvor vorhandenen Eingangs-/Parameterdateien. Installierte Codeversionen, Einzelteststatus, Originalausgaben, Reproduktionsangaben und die Browserprüfung sind im [technischen Prüfnachweis](literatur/materialien/batterie_gui_20261021/verification.json) gebunden. Dieser Nachweis belegt Softwareverhalten, keine vollständige wissenschaftliche oder regulatorische Validierung.

Es wurde keine neue wissenschaftliche Jahresrechnung mit Batterie gestartet. Die vorläufig gemischte Kostenbasis, unbekannte Anfangsemissionen und die Grenzen der externen CAPEX-Herleitung bleiben ausdrücklich bestehen. Quellen, Zuordnungsformeln, Zeitbezug und Finanzierungsentscheidung sind für die spätere vollständige Pipeline dokumentiert; diese Visualisierung ist noch nicht umgesetzt.

### Diagnose der Batterie-Nullauslegung im tatsächlichen Jahreslauf, 21.10.2026

**Fragestellung und Umfang:** Warum zeigt das stündliche Batteriekonto im neuen GUI-Auftrag `20261021_150949UTC_d7d524aa896a` nur Nullen? Lesende Prüfung der bereits berechneten Hamburg-D0-Fälle S0/S1/S2/S3 mit jeweils 8.784 Stunden, einschließlich eingefrorener Batteriekonfiguration, Zielfunktionsanschluss, Ergebnisdateien und Kostenkoeffizienten. Keine neue Optimierung, kein Parameterwechsel und keine neue wissenschaftliche Annahme.

**Unmittelbarer Befund:** Alle vier Fälle enthalten die aktivierte Batterie, zugelassene Obergrenzen von 3.000 MWh und 3.000 MW und den Solver `scipy_highs_milp`. In jedem Fall werden **0 MWh und 0 MW** gewählt; sämtliche stündlichen physischen Lade-, Entlade- und Bestandswerte sind über das ganze Jahr exakt null. Solverstatus jeweils `optimal`, gemeldete Optimalitätslücke 0. Das CO₂-Konto bildet diese fehlenden Batterieflüsse korrekt ab; es handelt sich weder um einen alten Lauf ohne Batterie noch um die isolierte Auswahl einer betriebslosen Woche.

| Fall | Batterie [MWh / MW] | H₂-Speicher [t] | LCOH [EUR/kg H₂] |
|---|---:|---:|---:|
| S0 | 0 / 0 | 11,063 | 4,220263 |
| S1 | 0 / 0 | 15,641 | 5,564070 |
| S2 | 0 / 0 | 126,537 | 7,185871 |
| S3 | 0 / 0 | 126,264 | 7,257374 |

**Einordnung im implementierten Modell:** Batterieanschluss erlaubt eine Investition, erzwingt sie aber nicht. Aus den tatsächlich eingefrorenen Hamburger Parametern folgen jährlich 59.242,97 EUR je MWh nominaler Batteriekapazität plus 8.628,27 EUR je MW Leistung, jeweils einschließlich Kapitalrückgewinnung, Original-Ersatzkosten und fixer OPEX. Lade- und Entladewirkungsgrad ergeben gemeinsam 0,910116, vor Standbyverlusten. Diese Beträge sind eigene Nachrechnungen der genehmigten Parameter, keine neuen Literaturpreise. Einheit und Kapazitätsbezug sind im Zielfunktionsanschluss konsistent. Flexible Elektrolyse und H₂-Speicherung bieten im Modell bereits zeitliche Verschiebung; die gespeicherten Lösungen nutzen beide. Die Nullauslegung ist unter den implementierten Randbedingungen kostenoptimal. Der isolierte kausale Anteil einzelner Kosten, Wirkungsgrade oder der H₂-Flexibilität wurde nicht durch zusätzliche Sensitivitätsläufe bestimmt. Allein vorhandener Stromüberschuss begründet deshalb noch keine kostenoptimale Batterieinvestition. Das dynamische CO₂-Konto bleibt eine Bewertung ohne zusätzlichen CO₂-Preis oder dynamischen Emissionsgrenzwert.

**Prüfung und Grenzen:** 192 Batterie-/Kontoprüfungen wurden erneut direkt auf den vier Jahresexporten ausgeführt, alle bestanden. Der gespeicherte vollständige Laufbericht meldet zusätzlich 344/344 bestandene Prüfungen; dies ist dessen historischer Status, kein hier wiederholter Gesamtlauf. Vier relevante eingefrorene Code-Dateien stimmen mit dem aktuellen Code überein. Die 13 untersuchten Ergebnis-/Berichtsdateien blieben hashidentisch. [Maschinenlesbarer Audit](literatur/materialien/batterie_nullauslegung_20261021/audit.json), [ausgeführter Skript-Snapshot](literatur/materialien/batterie_nullauslegung_20261021/audit.py.txt). Ausgeführt mit `.venv-gui/Scripts/python.exe` und dem Skript `output/battery_zero_20261021/audit.py` im Arbeitsverzeichnis der Sitzung. Keine Aussage über Huelva oder andere Nachfrageprofile; keine allgemeine empirische Behauptung über Batterie-Wirtschaftlichkeit. Die vorläufig gemischte Preisbasis und die offenen CAPEX-Herleitungsfragen bleiben bestehen.


### Technischer Pipelineanschluss der bestehenden Bewertungen, 21.10.2026

Die interaktive GUI-Pipeline bindet die bereits implementierten betrieblichen, regulatorischen und Batterie-CO₂-Pfade lesend an die konkret gewählte Ausführung. Native Optimierungsmetadaten und Emissionskennzahlen bleiben erhalten. Eine ausdrücklich ausgewählte zusätzliche aktuelle Direct-Bewertung wird mit dem bestehenden `result_loader` als eigener Schritt auf demselben gespeicherten Dispatch gezeigt; sie wird nicht als erneute Optimierung oder historische Erstbewertung ausgegeben. An Hamburg und Huelva wurde dieser vorhandene Weg lesend geprüft; native Datei- und Summarywerte blieben unverändert. Keine neue Faktorzahl, kein CO₂-Preis, keine zusätzliche Emissionsrestriktion, keine neue Kontokonvention und keine Erweiterung der LCA-Grenze.

Das stündliche Batterie-CO₂-Konto bleibt von EE-Zeitkorrelation und Anlagenemissionssumme getrennt. Die Pipeline zeigt gespeicherte Kontofelder bzw. einen fehlenden Kontonachweis; ein Ausschnitt erzeugt keinen Anfangsbestand und keinen Tagesreset. Aktivierte optimale Nullauslegung, deaktivierte Batterie und im historischen Schema nicht protokollierter Zustand werden unterschieden. Die gemischte Geldbasis und die offenen vorgelagerten Batterie-CAPEX-Fragen bleiben unverändert.

Technische UI-/Hashnachweise liegen unter `docs/literatur/materialien/pipeline_gui_20261021/`; insbesondere `assessment_smoke.json` für die getrennte zusätzliche Bewertung. Die allgemeinen Bedien-/Inventarinformationen stehen in `docs/gui/GUI_PIPELINE_ABNAHME.md`. Diese Fortschreibung ist ein technischer Darstellungsanschluss, keine zusätzliche wissenschaftliche Emissionsvalidierung oder Batterie-Wirtschaftlichkeitsuntersuchung.


### Vertiefte Diagnose der Batterie-Nullauslegung, 23.10.2026

**Auftrag und Aussagegrenze:** Prüfung, ob eine technische Sperre den Batteriebetrieb verhindert oder ob die Nullauslegung aus dem implementierten Kostenmodell folgt. Die bestehenden Jahresergebnisse, Eingangswerte, Modellgleichungen und das ursprüngliche Ammoniakmodell bleiben unverändert. Neu ausgeführt wurden mathematische Hilfsprüfungen an den exakt eingefrorenen Jahresmatrizen und vorhandene Softwaretests. Die Hilfsprüfungen sind keine neuen wissenschaftlichen Szenarien und werden nicht in die GUI-Ergebnisregistrierung aufgenommen.

**Tatsächlicher Fallbestand:** Das aktuelle Pipelineinventar findet 113 Ausführungsverzeichnisse: 87 auswählbare wissenschaftliche Ergebnispfade und 26 Software-Testfälle. Die 87 Pfade umfassen 20 GUI-Fälle und 67 historische Namibia-Pfade; sie sind keine 87 unabhängigen Batterieexperimente. Nur die vier Hamburg-D0-Fälle S0/S1/S2/S3 des Auftrags `20261021_150949UTC_d7d524aa896a` enthalten wissenschaftliche Ergebnisse mit aktivierter Batterie. Die übrigen 16 GUI-Fälle stammen aus früheren Aufträgen ohne Batterieanschluss: zweimal Hamburg D0, einmal Hamburg D1 und einmal Huelva D0, jeweils vier Szenarien. Alte Namibia-Schemata protokollieren den Batteriezustand nicht; fehlende Metadaten sind kein Beleg einer optimierten Nullauslegung. Die Konfiguration unterstützt Hamburg und Huelva mit D0/D1/D2, aber für Huelva sowie D1/D2 liegen noch keine entsprechenden wissenschaftlichen Batterieberechnungen vor. Konfiguration und ausgeführtes Ergebnis sind zu unterscheiden.

**Nachgewiesene technische Funktion:** In den vier tatsächlichen Batteriefällen sind Energie- und Leistungsgrenzen von jeweils 0 bis 3.000 MWh bzw. MW vorhanden. Batterieinvestition, Ladeverbrauch und Entladeversorgung sind an Zielfunktion und Strombilanz angeschlossen. Für jede der vier exakten jährlichen MILP-Matrizen wurde ein eigener zulässiger Vektor mit positiver Ladung und Entladung konstruiert. Geprüft wurden sämtliche ursprünglichen Matrixzeilen, Variablengrenzen und ganzzahligen Lade-/Entlademodi. Die größte Verletzung liegt bei 2,55e-9 in den jeweiligen Zeileneinheiten, der Ganzzahligkeitsfehler bei null. Damit erzwingen die implementierten Restriktionen keine generell leere Batterie.

Die Normierung auf 1 MWh dient nur dem mathematischen Gegenbeispiel. In S0/S1/S2 wird Netzladung eingefügt und der Netzbezug beim Entladen entsprechend vermindert; in S3 bleibt der Netzbezug null und die Windkapazität wird als bestehende Entscheidungsvariable erhöht. Dieser S3-Zeuge ist absichtlich nicht optimiert und erhöht Wind wegen des gewählten Standbyverlaufs um rund 976 MW. Er ist weder eine sinnvolle Auslegung noch eine Wirtschaftlichkeitsaussage. Die Kosten dieser konstruierten Zeugen dürfen nicht als optimale Kosten positiver Batterien gelesen werden. Exakte Konstruktionen und Prüfwerte: [Netzfälle](literatur/materialien/batterie_diagnose_20261023/feasible_cycles.json), [Inselfall](literatur/materialien/batterie_diagnose_20261023/offgrid_feasible_cycle.json), zugehörige Skripte im selben Ordner.

**Zusätzliche Optimalitätsprüfung:** Die eingefrorenen Originalmatrizen wurden nach dem nativen Quellen-/Inputcheck abgefangen und allein für eine Hilfsrechnung um die Ganzzahligkeitsforderung erleichtert. Alle kontinuierlichen Nebenbedingungen, Kosten und Grenzen bleiben darin identisch. Für S0 und S3 stimmt das Hilfs-LP-Optimum mit dem gespeicherten MILP-Optimum bis auf weniger als 0,000003 EUR/Jahr überein; beide LP-Lösungen wählen ebenfalls null Batterie. Dies schließt für diese Fälle aus, dass allein die binäre Lade-/Entladeentscheidung eine günstigere Batterievariante verdeckt. Primale Residuen, Stationarität und dualer Zielfunktionswert sind protokolliert.

Für S0 beträgt der duale Koeffizient der Energie-Untergrenze 31.720,45 EUR/(MWh·Jahr). Unter den unveränderten Annahmen liefert die duale Lösung damit numerisch die Schranke `J >= 15.403.958,49 + 31.720,45 × K_Bat,E` mit nominalem `K_Bat,E` in MWh, bis auf dokumentierte numerische Toleranzen. Eine vorgeschriebene Kapazität von mindestens 1 MWh würde somit mindestens rund 31.720 EUR/Jahr mehr kosten. Das ist eine Kostenuntergrenze, keine genau optimierte 1-MWh-Variante und kein ermittelter CAPEX-Break-even. Für S3 sind die entsprechenden Kapazitätsmarginalen null; daraus folgt keine positive Mehrkostenuntergrenze und kein Eindeutigkeitsnachweis.

Die Hilfs-LPs für S1/S2 erreichten sowohl mit `highs` als auch mit `highs-ipm` das Zeitlimit von jeweils 240 Sekunden. Auch ein ergänzender S3-LP-Versuch mit einer Mindestkapazität von 1 MWh erreichte sein Zeitlimit. Diese fünf Versuche liefern keinen zusätzlichen Optimalitätsnachweis. Für S1/S2 bleiben die gespeicherten MILP-Statusmeldungen `optimal` mit Gap 0 sowie die neu geprüfte positive Zulässigkeit die verfügbare Evidenz. API-Bezug der Marginalen: Q014; [S0-Prüfung](literatur/materialien/batterie_diagnose_20261023/reference_relaxation.json), [S3-Prüfung](literatur/materialien/batterie_diagnose_20261023/off_grid_relaxation.json), alle Zeitlimit-Belege im [Gesamtnachweis](literatur/materialien/batterie_diagnose_20261023/diagnosis_receipt.json).

**Modellstruktur und wirtschaftliche Einordnung:** Die Anlage liefert H₂. Die Optimierung kann günstigen Strom sofort in Wasserstoff umwandeln und diesen speichern, statt den Strom zuerst in der Batterie zwischenzulagern. Im H₂-Modell fehlen PEM-Mindestlast, Anfahrkosten, Rampen und ein Teillastwirkungsgrad; der Tank besitzt keine zeitabhängige Selbstentladung oder separate Entnahmeleistungsgrenze. Es gibt keine zusätzliche kontinuierlich zu versorgende Haber-Bosch-/ASU-Stromlast. Diese in `MODELL_UND_METHODIK.md`, §5 dokumentierte Flexibilität ist ein relevanter struktureller Unterschied zum ursprünglichen Ammoniakcode mit zusätzlichen Stromverbrauchern, optionalen HB-Betriebsbedingungen und Tankflussgrenzen. Es wurde kein neuer Ammoniaklauf gerechnet und keine Aktivierung sämtlicher Originaloptionen in einer bestimmten Studie behauptet.

Eigene Nachrechnung der bestehenden Kostenansätze, keine neuen externen Parameter:

| Kostenanteil pro Jahr | Hamburg | Huelva, nur Konfiguration |
|---|---:|---:|
| Nominale Batterie-Energiekapazität, EUR/(MWh·Jahr) | 59.242,97 | 66.739,82 |
| Batterie-Leistung, EUR/(MW·Jahr) | 8.628,27 | 10.025,23 |
| H₂-Tankkapazität, EUR/(kg·Jahr) | 58,21 | 68,55 |
| Tankkapazität für H₂ aus 1 MWh Prozessstrom, EUR/Jahr | 1.066,96 | 1.256,48 |

Die letzte Zeile verwendet den tatsächlichen PEM-/Verdichtungsbedarf von 0,0542875 MWh/kg erzeugtem H₂ und den vorhandenen Verdichtungsverlust: `(1−0,005)/0,0542875 = 18,32834 kg` speicherbarer bzw. lieferbarer Wasserstoff je MWh Prozessstrom, multipliziert mit den jährlichen Tankkosten. Dies vergleicht nur Kapazitätskosten unterschiedlicher Energieträger. Zusätzliche Elektrolyse-/Verdichtungsleistung, SOC-Bereich und Betriebs-/Umwandlungsverluste müssen für einen vollständigen Systemvergleich mitoptimiert werden. Die Batterie verwendet weiterhin vorläufig EUR 2025, die übrige H₂-Kostenbasis EUR 2023; keine Deflation oder externe CAPEX-Korrektur wurde vorgenommen. Offene vorgelagerte Kostenumfangs-/Quellenfragen aus Q005/Q015/Q046/Q062 bleiben bestehen.

Die Strompreise sind stündlich variabel und enthalten 457 negative Stunden; ein fehlendes Preissignal erklärt die Nullauslegung nicht. Abregelung ist zulässig und eine Speicherung jedes Überschusses wird nicht verlangt. Das CO₂-Konto bewertet den tatsächlichen Batteriedispatch, fügt aber weder CO₂-Preis noch dynamische Emissionsobergrenze zur Kostenoptimierung hinzu. Die gemeinsame Systementscheidung ist belegt; der isolierte kausale Beitrag einzelner Annahmen, der Effizienz oder der H₂-Speicherung wurde nicht mit kontrollierten Sensitivitäten bestimmt. Eine reale Anlage muss daher nicht dieselbe Speicherwahl treffen.

**Softwareprüfung und unveränderte Daten:** Zehn vorhandene Tests für Physik/Emissionsanschluss aller vier Szenarien sowie Gleichungs- und Kostenäquivalenz mit ausgeführtem Original-Ammoniakcode bestanden. Sie verwenden teilweise kurze synthetische Testfälle, keine neuen wissenschaftlichen Jahresresultate. Ein vorheriger Sammelfehler wegen fehlendem `PYTHONPATH` bleibt als fehlgeschlagener Versuch erhalten. Der historische Gesamtvalidierungsbericht des bestehenden Jahreslaufs meldet 344/344; er wurde in dieser Vertiefung nicht vollständig neu ausgeführt. 31 überwachte Code-, Original-Ammoniak-, Input- und Ergebnisdateien wurden abschließend hashidentisch geprüft. Diagnose-Skripte, Rohbelege, Inventar, Quellenverwendung, Versionsangaben und Grenzen: [Gesamtnachweis](literatur/materialien/batterie_diagnose_20261023/diagnosis_receipt.json), [Installations-/Hashprüfung](literatur/materialien/batterie_diagnose_20261023/installation_verification.json).

**Ergebnis:** Keine technische Zwangsnull gefunden; die vier vorhandenen Batterielösungen wählen unter den bestehenden Modellannahmen keine Batterieinvestition. Eine Änderung der realen Anlagenrandbedingungen, eine andere wissenschaftlich begründete Kostenbasis oder eine bereits installierte Batterie wären jeweils gesondert zu definierende Untersuchungen. Keine Mindestkapazität, billigere Batterie, neue Prozessrestriktion oder andere wissenschaftliche Annahme wurde hier in das Modell übernommen.


### Lesende Nachrechnung für die allgemeine Modellerklärung, 26.10.2026

Für [MODELL_VERSTEHEN.md](MODELL_VERSTEHEN.md) wurden die vorhandenen 2023-Direct-Werte aus den vier Original-CSVs (DE/ES, 2022/2023) zeitgenau mit den sechs aktiven D0/D1/D2-Stundeninputs abgeglichen. Alle ausgewählten Werte stimmen überein; DE behält 24 geschätzte und 8.736 nicht als geschätzt gekennzeichnete Anbieterwerte, ES 8.760 nicht als geschätzt gekennzeichnete Werte. Keine neue Faktorenfreigabe, Qualitätsaufwertung oder Methode.

Der bereits unabhängig von diesem Erklärungsauftrag laufende GUI-Auftrag `20261026_111414UTC_77f1bd7725d0` (Hamburg 2023, D0, S0–S3, Batterieoption) wurde während der Durchsicht fertig. Sein Status meldet Abschluss am 26.10.2026 11:38:56 UTC und bestandene native Validierung; die vorhandene `validation_checks.csv` enthält 344 bestandene Prüfungen. Die Modellerklärung startete und veränderte diesen Lauf nicht. Das tatsächliche S0-Stundenbeispiel 01.01.2023 14:00 UTC verwendet 14,5565120452 MWh Netzbezug und 157,9 kg CO₂e/MWh; Produkt 2.298,47325194 kg CO₂e. Jahressumme 27.416.239,7725 kg CO₂e, Nenner 3.650.000 kg gelieferter H₂, Quotient 7,51129856782 kg CO₂e/kg H₂. Diese gespeicherten Größen wurden arithmetisch nachgerechnet, nicht neu optimiert.

Die umfassendere lesende Erklärungskontrolle enthält 15 gespeicherte Einzelfälle aus aktuellen/historischen EU- und Namibia-Pfaden; dabei wurden deren jeweilige gespeicherte Faktoren und Jahresbasen beibehalten. 346 Datei-/Rechenprüfungen insgesamt bestanden; diese Zahl umfasst auch Wetter-, Preis-, Kosten- und Bilanzprüfungen und ist keine Zahl ausschließlich emissionsbezogener Tests. Technische [Nachrechnung](literatur/materialien/modellerklaerung_20261026/audit.py) und [Einzelbelege](literatur/materialien/modellerklaerung_20261026/evidence.txt). Keine neue vollständige empirische Quellen- oder Modellvalidierung. Betriebliches Direct-Stundenprodukt, regulatorische Teilbewertung und Batterie-CO₂-Zuordnung bleiben getrennt; keine Addition des Batteriekontos und keine neue CO₂-Optimierungsrestriktion.


### Öffentlicher GitHub-Snapshot, 26.10.2026

Der beauftragte Stand umfasst Modellcode, Dokumentation und den bereitgestellten
Ordner `2023 Wetter_Netz_Emmissionen`. Die bestehende Weitergabeentscheidung Q035
bleibt dabei erhalten: vier Electricity-Maps-Original-CSVs und rekonstruierbare
Faktorreihen aus lokalen Pipeline-Archiven werden nicht öffentlich übertragen.
Ein Zugangsbeleg mit Originalpfaden und SHA-256 liegt im 2023-Datenordner; lokale
Rohdaten, vorbereitete Inputs und historische Ergebnisse bleiben unverändert.
Der frühere lokale Checkpoint bleibt unter `codex/local-checkpoint-20261026-before-publish`
erhalten. Der öffentliche Snapshot wird auf den vorhandenen Remote-Stand aufgebaut,
damit ausgeschlossene Daten auch nicht über die bisher ungepushte Commit-Historie
übertragen werden. Keine Änderung der Bewertungsmethode oder Modellannahmen.

### GUI-H₂-Nenner: CSV-Rundungsfehler behoben, 03.11.2026

**Eigene Softwarekorrektur, keine neue wissenschaftliche Annahme oder
Jahresoptimierung.** Die aktive Direct-Bewertung verweigerte im gespeicherten
Hamburger Auftrag `20261102_212331UTC_0488076aa1e0` die Detailansicht
„H₂-Produktion & Speicher“. Betroffen waren S0, S1 und S2 (D0, Modelljahr 2023).
Die native `summary.csv` enthält jeweils `100000000.00000003` kg/Jahr;
Pandas liest daraus `100000000.00000004`. Der bisherige exakte Vergleich der
Gleitkommazahlen behandelte diese Differenz von rund `1,49e-8` kg fälschlich
als abweichenden H₂-Nenner.

`gui/result_loader.py` verwendet für diesen Vergleich jetzt die bereits in
`reassess_h2_grid_emissions.py` festgelegte absolute `H2_TOL = 1e-4` kg.
Die Toleranz wurde nicht verändert; es wird keine mengenabhängige relative
Toleranz eingeführt. Positive/negative Unendlichkeit und Abweichungen über dieser
bestehenden Grenze bleiben gesperrt. Für die eigentliche Direct-Nachrechnung
wird weiterhin der Originalwert aus der nativen CSV verwendet. Quellen-,
Zeitachsen-, Szenario- und Inputhashprüfungen bleiben erhalten.

Ein ergänzender Regressionstest deckte auf, dass Pandas ganzzahlig gespeicherte
Emissionskennzahlen als `int64` einlesen kann. Vor dem Eintragen neu bewerteter,
gegebenenfalls gebrochener Kennzahlen werden ausschließlich die beiden
operativen Ausgabespalten in der GUI-Kopie auf Gleitkommazahlen gebracht.
Die native Summary-Kopie und die Originaldateien bleiben erhalten.

**Ausgeführte Prüfung:** 25 Tests in `tests/test_gui_dynamic_emissions.py`
bestanden, darunter CSV-Rundung bei 100 Millionen kg, unveränderter
Originalnenner, ganzzahlige native Emissionsspalten, gesperrte Abweichungen
von ±0,001 kg und +1 kg sowie nicht endliche Auswahlwerte. Die übrigen
Tests prüfen weiterhin Quellen-/Zeitbindung, Szenario-/Inputidentität und
unveränderte Archivansichten. Dies sind Softwaretests, keine empirische
Validierung der Modellannahmen.

Zusätzlich wurden die gespeicherten S0–S2-Fälle des genannten Auftrags mit
je 8.760 Stunden lesend geladen, die vorhandenen Direct-Arithmetikprüfungen
ausgeführt und die Stunden- sowie Jahreskennzahlengrafiken erstellt. Der
vollständige installierte Streamlit-Einstieg wurde per AppTest auf denselben
Auftrag und S0 geschaltet: „Betrieb → H₂-Produktion & Speicher“, 168 Stunden
ab 10.02.2023, einschließlich PNG-, SVG- und CSV-Export, ohne die gemeldete
Sperre oder GUI-Ausnahme. Auftragsabgabe wurde im Test ausdrücklich gesperrt.
Alle 24 überwachten Dateien unter dem gespeicherten
Auftrag blieben laut SHA-256 unverändert. Keine neue Optimierung und keine
nachträgliche Änderung nativer Kosten, Auslegung, Lieferung oder regulatorischer
Ergebnisse.

Nachweise: [Testbericht](../outputs_h2/gui_validation/h2_denominator_20261103/regression.xml),
[Fall-, GUI- und Hashprüfung](../outputs_h2/gui_validation/h2_denominator_20261103/saved_results_verification.json),
[geprüfter GUI-Grafikexport](../outputs_h2/gui_validation/h2_denominator_20261103/actual_gui_h2.png),
[ausgeführtes Lesetestskript](../outputs_h2/gui_validation/h2_denominator_20261103/verify_saved_results.py).
Der ursprüngliche Validatorbericht des gespeicherten Auftrags wurde nicht
umgeschrieben. Die neuen Nachweise betreffen das Laden und Darstellen.

Ausgeführte Befehle aus dem OneDrive-Arbeitsverzeichnis (Testausgaben in
`denominator_fix_work`, Python-Importpfad auf das tatsächliche Repository):

```powershell
$env:PYTHONPATH='C:\Forschungsarbeit\Opt_H2_Meric-h2'
$env:TEMP=Join-Path (Get-Location) 'annual_demand_work\runtime_tmp'
$env:TMP=$env:TEMP
& 'C:\Forschungsarbeit\Opt_H2_Meric-h2\.venv-gui\Scripts\python.exe' -B -m pytest 'C:\Forschungsarbeit\Opt_H2_Meric-h2\tests\test_gui_dynamic_emissions.py' -q -x -p no:cacheprovider --basetemp denominator_fix_work\test_tmp_02 --junitxml denominator_fix_work\regression.xml
& 'C:\Forschungsarbeit\Opt_H2_Meric-h2\.venv-gui\Scripts\python.exe' -B 'denominator_fix_work\verify_saved_results.py'
```
