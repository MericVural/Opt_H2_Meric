# Quellen – zentrales Quellenregister der H₂-Forschungsarbeit



**Stand 01.12.2026.** Die Hamburger Projekt- und Flächenbelege für Block B sind im [Nachtrag Moorburg](#block-b-hamburg-quellen) zusammengeführt. Der Erstbestand vom Oktober 2026 und die späteren datierten Prüfungen dokumentieren den jeweiligen Kenntnisstand. Die rückwirkende Bestandsaufnahme weiterer Quellen ist offen.



Dieses Register soll **sämtliche bisher und künftig wissenschaftlich verwendeten externen Quellen** einmalig erfassen. Jeder Eintrag erklärt kurz und eindeutig, **wo und wofür** die Quelle im Projekt verwendet wird. Die zugehörigen Originalwerte, Fundstellen, Rohdaten, Verarbeitungsschritte und Hashes bleiben außerdem in Fallstudien, Konfigurationen und den vorhandenen Quellenverträgen dokumentiert. Verbindlicher Arbeitsablauf: `AGENTS.md`, Abschnitte 5 und 6.



**Wichtige Grenze dieses Erstbestands:** Er wurde nur aus den hier verfügbaren Dateien `MODELL_UND_METHODIK.md`, `FORSCHUNGSARBEITSPLAN.md` und `README.md` rekonstruiert. Die darin genannten Fallstudiendokumente, Rohdaten, Quell-JSON, Metadaten, Literaturarchive und das vollständige Repository lagen bei dieser Erstellung nicht vollständig zur Prüfung vor. **Daher ist die Liste noch nicht vollständig und keine externe Originalquelle wurde für dieses Register erneut inhaltlich geprüft.** Wo bibliografische Angaben, Tabellen oder genaue Nutzungsorte fehlen, ist das offen gekennzeichnet. Es wurden keine Quellen, DOI oder Fundstellen ergänzt, die sich nicht aus dem verfügbaren Bestand belegen lassen.



## Statusangaben



- **Dokumentiert – Originalprüfung offen:** Verwendung ist in einer vorhandenen Projektdatei nachweisbar; die genannte Primärquelle/Fundstelle wurde für dieses Register noch nicht separat geprüft.

- **Angaben ergänzen:** Die Quelle bzw. Datenart ist benannt, aber die genaue Datensatzversion, URL, Tabelle, Seitenzahl oder Verwendung muss aus dem vollständigen Repository nachgetragen werden.

- **Geprüft:** Nur verwenden, nachdem Originaldokument/Datensatz und exakte Aussage/Wert/Fundstelle tatsächlich geprüft wurden; im Erstbestand Q001–Q010 war **kein** Eintrag so gekennzeichnet. Nachträgliche Prüfungen gelten nur für die ausdrücklich genannten Aussagen und Fundstellen.



## Bisher in den vorliegenden Projektunterlagen belegte Quellen



| ID | Quelle / Link | Wo und wofür im Projekt verwendet? | Prüfstand / offener Nachweis |

|---|---|---|---|

| **Q001** | [EU-Richtlinie (EU) 2023/2413 – RED III](https://eur-lex.europa.eu/eli/dir/2023/2413/oj) | Rechtlicher Hintergrund und Einordnung der untersuchten erneuerbaren Stromversorgung: `MODELL_UND_METHODIK.md`, § 7; Forschungsfrage: `FORSCHUNGSARBEITSPLAN.md`, § 1. | Dokumentiert – Originalprüfung offen; genaue Artikel, Fassung und Rechtsstand für Einzelbehauptungen nachtragen. |

| **Q002** | [Delegierte Verordnung (EU) 2023/1184](https://eur-lex.europa.eu/eli/reg_del/2023/1184/2024-06-10) | Primärquelle für RFNBO-Strombezug und zeitliche Korrelation; Umsetzung/Abgrenzung von S1 und S2: `MODELL_UND_METHODIK.md`, § 7. | Dokumentiert – Originalprüfung offen; relevante Artikel/Absätze und zum Untersuchungszeitpunkt gültige Fassung genau zuordnen. |

| **Q003** | [Delegierte Verordnung (EU) 2023/1185](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj) | Regulatorische Treibhausgasmethodik und Einordnung des modellierten THG-Teiltests: `MODELL_UND_METHODIK.md`, §§ 7–8. | Dokumentiert – Originalprüfung offen; genaue Artikel/Anlagen und verwendete Grenzwertannahmen prüfen. |

| **Q004** | [Brandt et al. (2024), Supplement zu der im Projekt verwendeten Arbeit](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41560-024-01511-z/MediaObjects/41560_2024_1511_MOESM1_ESM.pdf) | Literaturgrundlage für das Technologie-/Kostenpaket und den dokumentierten Finanzierungsaufschlag: `MODELL_UND_METHODIK.md`, § 13 „Quellen und Nachweise“; `FORSCHUNGSARBEITSPLAN.md`, Schritt 20. | Dokumentiert – Originalprüfung offen; vollständige Literaturangabe, einzelne Parameter, Gleichungsstelle und Supplementtabelle aus Original nachtragen. |

| **Q005** | Terlouw et al. (2026), *Haber–Bosch 2.0 for low-carbon ammonia production — a global techno-economic and environmental assessment* | Herkunft des ursprünglichen Modell-/Repository-Ansatzes und der angepassten erneuerbaren Ertragsprofilberechnung: `MODELL_UND_METHODIK.md`, § 1 und § 13 „Quellen und Nachweise“; `README.md`, „Herkunft und ergänzende Artefakte“. | Dokumentiert – Originalprüfung offen; DOI/URL, konkret übernommene Verfahren und genaue Abschnitte ergänzen. |

| **Q006** | IRENA (2023) – im Projekt dokumentierte Finanzierungskostendaten mit Referenzjahr 2021; genauer Publikationstitel noch offen | Reale Nachsteuer-WACC-Benchmarks als standortspezifische Annuitätszinssätze für DE/ES: `FORSCHUNGSARBEITSPLAN.md`, Schritt 20. | Angaben ergänzen; genaue IRENA-Publikation, Land/Technologie, Seite/Tabelle und Datenwert aus Fallstudie/Original prüfen. **2021 ist ein Finanzierungsproxy, nicht das Wetterjahr 2024.** |

| **Q007** | EEA – frühe Schätzung der Emissionsfaktoren für 2024; genaue Publikation/URL offen | Ausgangsdaten für die nationalen, statischen betrieblichen Stromemissionsreferenzen in DE/ES: `FORSCHUNGSARBEITSPLAN.md`, Schritt 19; `MODELL_UND_METHODIK.md`, § 8. | Angaben ergänzen; Originaldatensatz, Version, Bruttofaktor und Bilanzabgrenzung prüfen. **Die im Projekt verwendeten Nettofaktoren sind eigene Umrechnungen, keine unmittelbar von der EEA veröffentlichte Nettozahl.** |

| **Q008** | Eurostat – 2024 Brutto-/Netto-Stromerzeugung (GEP/NEP); exakte Datenreihe offen | Nenner/Verhältnis für die eigene näherungsweise Umrechnung der EEA-Brutto- auf Nettoerzeugungsreferenzen: `FORSCHUNGSARBEITSPLAN.md`, Schritt 19; `MODELL_UND_METHODIK.md`, § 8. | Angaben ergänzen; Eurostat-Datensatzcode, Filter, Geografie, Einheit, Abruf und Rechenformel prüfen. |

| **Q009** | Eurostat – harmonisierter Verbraucherpreisindex (HVPI/HICP) 2023/2024; exakte Datenreihe offen | Umrechnung historischer Strompreise 2024 auf reale EUR 2023: `FORSCHUNGSARBEITSPLAN.md`, Schritt 19. | Angaben ergänzen; Indexreihe, Aggregationsverfahren, Länderwerte und Preisumrechnung nachweisen. |

| **Q010** | REE – Daten zu spanischer Stromerzeugung; Datensatzversion offen | Laut `README.md`, „Wichtigste Modellskripte“, werden REE-Momentanleistungsdaten mit offiziellen Tagesenergien im Skript `audit_eu_generation_quality.py` verglichen. | Angaben ergänzen; exakte verwendete REE-Datensätze, Abrufe und Prüfresultate erst anhand der nicht vorliegenden Dateien klären. Nicht als Huelva-Input behaupten, solange nicht nachgewiesen. |

| **Q011** | Tranberg, B.; Corradi, O.; Lajoie, B.; Gibon, T.; Staffell, I.; Andresen, G. B. (2019), *Real-time carbon accounting method for the European electricity markets*, Energy Strategy Reviews 26, 100367. [DOI](https://doi.org/10.1016/j.esr.2019.100367), [gelesener Autoren-Preprint](https://arxiv.org/pdf/1812.06679). | Begründet in DYNAMISCHE_EMISSIONEN.md, §5 die Trennung von Produktions- und Verbrauchsbilanz sowie die Prüfung von Stromflusszuordnung; keine Übernahme von Emissionszahlen. | **Geprüft, begrenzt:** Methodenteil §2, besonders §2.3, und Schlussfolgerung im Preprint gelesen; Anwendung auf 2017, kein Nachweis fertiger DE/ES-Stundenfaktoren 2024. Verlagsvolltext beim Abruf 403. |

| **Q012** | Bundesnetzagentur/SMARD, *Brutto- und Nettowerte*, [Methodenseite](https://www.smard.de/page/home/wiki-article/520/208018/brutto-und-nettowerte), Abruf 17.10.2026. | DYNAMISCHE_EMISSIONEN.md, §5: Abdeckungsprüfung der deutschen Erzeugungsdaten; öffentliche Nettoeinspeisung und ausgeschlossene nicht eingespeiste Eigenerzeugung unterscheiden. | **Geprüft, begrenzt:** Abschnitt zur realisierten Stromerzeugung; kein neuer historischer Datensatz abgerufen und keine Vollständigkeit für 2024 behauptet. |

| **Q013** | Red Eléctrica, *Emisiones de CO₂ asociadas a la generación de electricidad en España*, März 2021, [Methodik-PDF](https://api.esios.ree.es/documents/580/download?locale=es); [aktuelle Informationsseite](https://www.ree.es/es/datos/generacion/no-renovables-detalle-emisiones-CO2). | DYNAMISCHE_EMISSIONEN.md, §5: Kandidatenmethode für Spanien auf Gasumfang, direkte Erzeugungsbilanz und internationale Stromflüsse prüfen; ergänzt die bisher unspezifische REE-Nennung Q010. | **Geprüft, begrenzt:** Methodik §§3, 6–9 und Anhang I zu direkten Emissionen, KWK und Interkonnektionen; CO₂/N₂O, keine Import-/Exportzuordnung. Stand 2021; keine Faktorenfreigabe für 2024, kein Stundenreihenabruf. |

| **Q014** | SciPy, Dokumentation `scipy.optimize.milp`, [API-Dokumentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html), abgerufene Fassung v1.18.0, 17.10.2026. | Erweiterungsplan §5: technische Möglichkeit eines offenen MILP-Pfads für den Lade-/Entladeausschluss; keine Solver-Migration umgesetzt. | **Geprüft, begrenzt:** API, Integrality, Status-/Gap-Ausgaben und HiGHS-Anbindung; installierte Projektversion und Laufleistung damit nicht geprüft. |

| **Q015** | Agora Industry (2025), *Breaking new ground: decentralised renewable nitrogen fertilisers. Exploring opportunities and barriers*, Version 1.0, Oktober 2025; Schlüssel `Agora2025`. Aufgelöst über Q005, Ref. 30; Nachprüfung unten. | Für die geplante Batterieübernahme: lokal `Opt_H2_Meric-main-git/input_data/technology_costs.xlsx`, Blatt `costs`, Batteriezeilen 9–21, als Herkunftshinweis geprüft; CAPEX seit 20.10.2026 vorläufig in `input_data/h2_battery_cost_basis.json` festgelegt, noch kein aktiver Laufinput. | **Identität und Tabelle A.3 geprüft; Übernahmerechnung und Kostenumfang teilweise offen.** Siehe CAPEX-Quellenprüfung vom 20.10.2026. Der Schlüssel allein ist kein Quellenbeleg. |

| **Q016** | Quellenschlüssel `terlouw2022a`, am 20.10.2026 über Q005, Ref. 45, als **Q046** identifiziert. Q016 bleibt als historischer Alias erhalten; keine zusätzliche Publikation. | Herkunftshinweis für technische Batterieannahmen im Erweiterungsplan §5; Blatt/Zeilen wie Q015. Leistungs-CAPEX seit 20.10.2026 vorläufig in `input_data/h2_battery_cost_basis.json` festgelegt. Keine automatische Gleichsetzung mit der 2026-Arbeit Q005. | **Q046, Tabelle 1 geprüft.** Leistungs-CAPEX weichen vom übernommenen Wert ab; Verlustzeitbasis dort `per h`. Historische Verweise bleiben nachvollziehbar. |

| **Q017** | Bednářová, S.; Gibon, T.; Benetto, E. (2025), *Time-aware life cycle inventories for electricity consumption*. SoftwareX 32, 102362. [DOI](https://doi.org/10.1016/j.softx.2025.102362), [lokale Original-PDF](literatur/1-s2.0-S2352711025003280-main.pdf). | Erste vom Nutzer eingebrachte Quelle für A0/A1: Kandidat shrecc für stündliche attributionale Verbrauchs-LCA; systematische Eignungsprüfung in [Fachprüfung](DYNAMISCHE_EMISSIONEN.md#shrecc-paper), §6. Keine Parameter übernommen. | **Originalvolltext geprüft:** alle sechs PDF-Seiten gelesen und visuell kontrolliert, insbesondere S. 2–4 Methode, S. 3 Tab. 1/Fig. 1–2, S. 4–5 Validierung/Fig. 3–4 und S. 6 Grenzen. Keine freigegebene direkte DE-/ES-Stundenfaktorreihe; Niederspannung, LCA und andere Bilanzgrenze. Software/Daten nicht reproduziert. PDF-SHA-256 und offene Nachweise im Review. |

| **Q018** | LIST/shrecc-Projekt, [SHRECC-Dokumentation, Startseite `/en/latest/`](https://shrecc.readthedocs.io/en/latest/), Abruf 17.10.2026; nicht auf Release/Commit fixiert. | Ergänzender Versions-/Schnittstellencheck für Q017, [Dokumentationsprüfung, §6](DYNAMISCHE_EMISSIONEN.md#shrecc-paper). Die Startseite beschreibt `NewDatabase` sowie historische/prospektive Wege; nicht mit Paper-v1 gleichgesetzt. | **Begrenzt geprüft:** Dokumentationsstartseite geöffnet. Keine vollständige Codeprüfung, Installation, API-Ausführung, Datenreproduktion oder Übernahme der dortigen Defaults. |

| **Q019** | Workshopmaterial im Repository Tubias-Close/brightcon-2026-material, [SHRECC-Notebook](https://github.com/Tubias-Close/brightcon-2026-material/blob/6b9c873500ae67955818286de72230e9edd3da38/conference/friday/shrecc/shrecc_brightcon.ipynb) und Requirements, Commit `6b9c873500ae67955818286de72230e9edd3da38` (24.09.2026); Abruf 17.10.2026. | Zweite Nutzerquelle in A0/A1: konkrete Stunden-LCIA-Schnittstelle, Konfiguration und Übertragungsgrenzen in der [Notebookprüfung, §7](DYNAMISCHE_EMISSIONEN.md#shrecc-software). Keine Beispielzahlen oder Defaults übernommen. | **Vollständig statisch geprüft:** 40 Notebookzellen und Requirements. Pin `shrecc==0.1.1`; Beispiel 2026/CZ/DK/FR/GR, „Full year“ nur Januar–August; EF-v3.0-/v3.1-Unterschied und fehlende Normierung des saisonalen 29,6-kWh-Plots dokumentiert. Leere Ausgaben, kein Laufnachweis. Originale und SHA-256 im Review/Abrufbeleg. |

| **Q020** | SHRECC-Projekt, Paket `shrecc==0.1.1`, [PyPI-Release](https://pypi.org/project/shrecc/0.1.1/), [Versionsmetadaten](https://pypi.org/pypi/shrecc/0.1.1/json), Wheel veröffentlicht 30.07.2026, Abruf 17.10.2026. | Versionsgebundener Codeabgleich zu Q019: [Codeprüfung, §7](DYNAMISCHE_EMISSIONEN.md#shrecc-software), zu Stundenintensität, Handelslösung, Daten-/Zeitkonventionen und Freigabeprüfungen. Keine Verwendung als Modellinput. | **Gezielte statische Quellcodeprüfung:** pipeline/lcia/energy_charts/solver und einzelne Mapping-/Datenbankstellen; exakte Zeilen und Wheel-SHA-256 im Review. Kein vollständiger Paketaudit, keine Installation oder numerische Reproduktion. Bedingte Datenrisiken nicht als beobachtete DE-/ES-Fehler gewertet. |



| **Q021** | Green Grid Compass (50Hertz/Elia/TenneT/FfE), [Portal](https://www.greengrid-compass.eu/zone/DE_LU), [Methodik](https://www.greengrid-compass.eu/methodology), [FAQ](https://www.greengrid-compass.eu/faq), [Download](https://www.greengrid-compass.eu/download), [Nutzungsbedingungen](https://www.greengrid-compass.eu/terms-of-use); Browserprüfung 17.10.2026, beweglicher Stand. | Weitere A0/A1-Quelle: [GGC-Prüfung, §5](DYNAMISCHE_EMISSIONEN.md#ggc), zu Betriebs-/LC- und Produktions-/Verbrauchsintensitäten, DE_LU/ES, Schätzstatus und Datenzugang. Keine Faktorübernahme. | **Portal und benannte Abschnitte geprüft:** Downloadformular für 2024 bedient; Portal meldete Abschluss, Datei nicht vom Werkzeug übernommen. Dateistand inzwischen geprüft: alle Zielzeitlabels, je Zone ein Consumption-Wert fehlt; keine Faktorenfreigabe. FAQ-Anker/Fundstellen und Prüfbeleg im Review; keine pauschale Daten- oder Lizenzfreigabe. |

| **Q022** | traXes/Elia Group, Green Grid Compass API 1.0.0, [technische Dokumentation](https://www.traxes.io/service/green-grid-compass/1.0.0/technical-documentation), [API-Seite](https://www.traxes.io/service/green-grid-compass/1.0.0/api-documentation), Abruf 17.10.2026. | [API-Prüfung, §5](DYNAMISCHE_EMISSIONEN.md#ggc): technischer Zugriffskandidat für spätere Stundenfaktoren; UTC-Parameter, Mix/Scope, Registrierung und Authentifizierung. | **Öffentlich sichtbare Dokumentation geprüft:** Abschnitte Get Access, Authentication und Endpoints; kein Konto, Token oder erfolgreicher API-Abruf. Daten-/Methodenjahr nicht aus API-Versionsname abgeleitet. |

| **Q023** | Reck, R.; Neitz-Regett, A.; Ferstl, J.; Bogensperger, A.; Bruckmeier, A.; Nolting, L.; Kiessling, A.; Waffenschmidt, A.; Henkel, J.: *Green Grid Compass – Methodology Report*, FfE, Impressumsdatum 17.12.2024, [Original-PDF](https://www.ffe.de/wp-content/uploads/2025/02/GGC_Methodology-report_en.pdf), 37 Seiten. | [Historische Methodenprüfung, §5](DYNAMISCHE_EMISSIONEN.md#ggc): historische Methodengrenzen, Gas-/LC-Definition, KWK und Pumpspeicher als Prüfpunkte; keine Inputwerte übernommen. | **Begrenzt geprüft:** PDF-S. 1/3/5/18/20–24/26/36 gelesen; S. 20/22/24 visuell geprüft. Älterer Bericht, keine bestätigte aktuelle Portal-Rechenversion. SHA-256/Abruf im Review; Neuere v3-Datei war bei der ersten Prüfung nicht erreichbar; inzwischen unter anderer offizieller URL als Q024 separat geprüft. |



| **Q024** | Reck, R.; Schmidt, S.; et al., *Green Grid Compass – Methodology Report*, FfE, **V3, 25.08.2025**, [offizielle PDF](https://www.greengrid-compass.eu/assets/doc/20250825_Methodology%20report_v3_en.pdf), 39 Seiten; vollständige Autorenliste und SHA-256 in DYNAMISCHE_EMISSIONEN.md, §5. | [Methodenprüfung, §5](DYNAMISCHE_EMISSIONEN.md#ggc): verbindlicher dokumentierter Methodenkandidat für die Verbrauchsbewertung; Gas-/Scope-, Statistik-, Restkategorien- und Speichergrenzen. | **Gezielt im Original geprüft:** Impressum S. 3, Änderungen S. 6–8, Methode S. 17–29, Mapping S. 35 und Regionen S. 38; relevante Formeln/Tabellen visuell geprüft. Keine vollständige Prüfung aller 39 Seiten, Servercode- oder Exportversionsprüfung. Normierungs-/Mappingfragen dokumentiert; keine Faktorwerte übernommen. |

| **Q025** | Eurostat, **NRG_BAL_C**, DE/ES, 2024, TJ, [Original-API-Abfrage](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_bal_c?lang=en&freq=A&geo=DE&geo=ES&unit=TJ&time=2024), archivierter Primärdownload vom 03.10.2026. | [Klassifikationsprüfung, §5](DYNAMISCHE_EMISSIONEN.md#ggc): exakte SIEC-Labels zur Prüfung der Braunkohle-Zuordnung im GGC-Bericht. Anderer konkreter Prüfzweck als die bisher unspezifische Brutto-/Netto-Quelle Q008; keine Energiemengen oder Faktoren übernommen. | **Begrenzt geprüft:** `dimension.siec.category.label.C0210` = Sub-bituminous coal, `.C0220` = Lignite; Originaldatei und Quellenmanifest geprüft, SHA-256 bestätigt. Genaue Archivpfade und Hash in der zentralen Fachdatei, §5. Kein neuer API-Abruf und keine wissenschaftliche Freigabe sonstiger Tabellenwerte. |



| **Q026** | Elia Open Data Portal, *Production-Based CO2 Intensity and Consumption-Based CO2 Intensity Belgium (Historical)*, Datensatz `ods192`, Herausgeber laut Metadaten Green Grid Compass; [offizielle Seite](https://opendata.elia.be/explore/dataset/ods192/), Prüfung 18.10.2026. | DYNAMISCHE_EMISSIONEN.md, §4: Feld-/JSON-Schema `datetime` definiert den Intervallanfang; gezielter Hinweis für eine Anfrage zur Zeitdefinition der DE_LU-/ES-XLSX-Exporte. Keine Faktorübernahme. | **Begrenzt geprüft:** Schema und Metadaten in der Suchindexdarstellung der offiziellen Seite gelesen. Direkter Seitenabruf zeigte Beschreibung/Schemahülle mit technischem Hinweis. Belgien, stündlich, Europe/Brussels; Übertragbarkeit auf `timestamp_utc` und DE_LU/ES nicht belegt. [Prüfprotokoll](literatur/materialien/ggc_provider_check_20261018/provider_check.json). |

| **Q027** | FfE, *Green Grid Compass – Hourly resolved data on electricity generation in European bidding zones*, [offizielle Projektseite](https://www.ffe.de/en/projects/green-grid-compass-stuendlich-aufgeloeste-daten-zur-stromerzeugung-in-europaeischen-stromgebotszonen/), Prüfung 18.10.2026. | DYNAMISCHE_EMISSIONEN.md, §4: methodische Projektrolle und öffentlich benannter Projektkontakt für die vorbereitete Frage nach Anfang/Ende der Stunde. | **Gezielt im Original geprüft:** Abschnitte zur FfE-Projektrolle und öffentliche Kontaktangaben. Kein Intervallpositionsbeleg und keine versendete Anfrage. |





| **Q028** | Electricity Maps, API v4: [Zeitauflösung](https://app.electricitymaps.com/docs/concepts/temporal-granularity), [Faktoren](https://app.electricitymaps.com/docs/concepts/emission-factors), [Flow-tracing](https://app.electricitymaps.com/docs/concepts/flow-tracing), [Schätzungen](https://app.electricitymaps.com/docs/concepts/estimations), [Carbon-intensity past-range](https://app.electricitymaps.com/docs/reference/carbon-intensity/past-range), beweglicher Stand, 18.10.2026. | DYNAMISCHE_EMISSIONEN.md, §5a: dokumentierter Stundenanfang, `direct`, `flowTraced=true`, stündliche Auflösung, Qualitäts-/Versionsfelder und spätere Importprüfung. | **Gezielt im Original geprüft:** Konzepte, Parameter und Antwortschema; kein API-Abruf, CSV-Schemanachweis oder Datenpass. |

| **Q029** | Electricity Maps Help Center: [Academic data access](https://help.electricitymaps.com/en/articles/13168512-academic-data-access-and-availability), 03.08.2026; [Datasets and CSV downloads](https://help.electricitymaps.com/en/articles/13169264-datasets-and-csv-downloads), 12.03.2026; [Token Expired](https://help.electricitymaps.com/en/articles/13460030-token-expired), 22.01.2026. | DYNAMISCHE_EMISSIONEN.md, §5a: Forschungszugang, akademische Berechtigung, Downloadweg, Laufzeit und Weitergabegrenzen. | **Relevante Abschnitte im Original gelesen:** kostenlose genehmigte Forschungsperioden, institutionelle Anmeldung, historische CSVs, Zitation und beschränkte Weitergabe; keine persönliche Freischaltung geprüft, Bedingungen nicht angenommen. |

| **Q030** | Electricity Maps, [Methodik](https://www.electricitymaps.com/data/methodology), [Coverage](https://app.electricitymaps.com/coverage), [Data availability](https://app.electricitymaps.com/docs/concepts/data-availability-coverage), 18.10.2026, beweglicher Stand. | DYNAMISCHE_EMISSIONEN.md, §5a: Verbrauchsbilanz mit Stromflüssen, DE-/ES-Zonen, mögliche Schätzungen und Abdeckungsgrenzen. | **Gezielt geprüft:** Methodik I/II/V/VI/VIII und Coverage-/Verfügbarkeitsangaben. Die Methodenprüfung allein bestätigt keine konkrete Jahresreihe; vollständiger Dateiaudit und begrenzte Neubewertung separat unter Q032 belegt. DE nicht mit DE_LU gleichgesetzt; geografische Grenzen offengelegt. |

| **Q031** | Electricity Maps, *Methodology for the Electricity Maps emission factors*, veröffentlicht 19.03.2024, Titelrevision 01.09.2026, 41 PDF-Seiten, [offizielle PDF](https://145812793.fs1.hubspotusercontent-eu1.net/hubfs/145812793/Electricity%20Maps%20Methodology%20-%20Emission%20Factors.pdf). | DYNAMISCHE_EMISSIONEN.md, §5a: Gasumfang, Verlustgrenze und KWK-Zuordnung als Unterschiede vor einer GGC-Alternative prüfen. | **Nur ausgewählte Abschnitte geprüft:** PDF-S. 8, 12, 20; keine vollständige Dokumentprüfung, Validierung oder Bindung an eine konkrete historische Datenrevision. |





| **Q032** | Electricity Maps, vier vom Nutzer bereitgestellte CSV-Originale `snapshots_2026-02-10_{DE,ES}-{2023,2024}-hourly.csv`, [Ablage](Csv_Daten_Elekricitymaps/); Snapshotdatum ausschließlich laut Dateiname, Prüfung 18.10.2026. | DYNAMISCHE_EMISSIONEN.md, §5a und `prepare_electricitymaps_emission_factors.py`: Direct-/Lifecycle-Spalten, UTC-Index, Rohflags und nachvollziehbare Auswahl des lokalen Modelljahrs 2024. | **Alle vier Originaldateien vollständig lesend geprüft:** 2023 je 8.760, 2024 je 8.784 Stunden. Je Modellreihe 1+8.783 reale Stunden lückenlos ausgewählt, alle ausgewählten Flags `false`; DE-2023 enthält 24 geschätzte, nicht ausgewählte Stunden. Hashes/Zeilen in den [Vorbereitungsberichten](../outputs_h2/eu_case_studies/historical_2024/electricitymaps_prepared_20261018/). Voriger [Zwei-Dateien-Audit](literatur/materialien/electricitymaps_csv_audit_20261018/csv_audit.json) bleibt historisch erhalten. Eigene begrenzte Direct-Quellenverträge und sechs D0-Neubewertungen einschließlich Rohwert-Nachrechnung inzwischen erstellt; [Prüfbeleg](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/validation_receipt.json). Keine Änderung der Kostenoptimierung oder volle H₂-LCA behauptet. |







## Strompreisquellen: gezielte Eignungsprüfung am 18.10.2026



| ID | Quelle und Fundstelle | Konkrete Verwendung | Prüfstatus und Grenzen |

|---|---|---|---|

| **Q033** | Bundesnetzagentur/SMARD, [Großhandelspreise](https://www.smard.de/blueprint/servlet/page/home/wiki-article/446/562), Abschnitte „Heute gekauft, pünktlich geliefert“ und DE/LU-Marktabgrenzung; [Strommarkt 2024](https://www.smard.de/page/home/topic-article/444/215556/der-strommarkt-im-jahr-2024), Abschnitt Großhandelspreise. Geprüft 18.10.2026. | Bereits verwendeter Hamburger Day-Ahead-Preis: `input_data/h2_eu_case_studies.json: electricity_cost.DE_indicator`, SMARD 4169; `acquire_eu_historical_sources.py`; `fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md`, §6. | **Offizielle Beschreibung gezielt gelesen:** Großhandels-/Day-Ahead-Preis für Deutschland/Luxemburg; keine standortspezifischen Endkundentarife. Projektquelle und ausgeschlossene Kostenbestandteile anhand bestehender Konfiguration und Fallstudie geprüft. Keine erneute vollständige Jahresreihenvalidierung oder Quellenersetzung. |

| **Q034** | Red Eléctrica, öffentliches REData, `mercados/precios-mercados-tiempo-real`, [Beispielabfrage für 2024](https://apidatos.ree.es/es/datos/mercados/precios-mercados-tiempo-real?start_date=2024-01-01T00:00&end_date=2024-01-01T23:59&time_trunc=hour), Indikator 600 `Precio mercado spot`; OMIE, [Day-ahead market hourly prices in Spain](https://www.omie.es/en/file-access-list?dir=+Day-ahead+market+hourly+prices+in+Spain&parents=%2FDay-ahead+Market%2F1.+Prices&realdir=marginalpdbc), Prüfung 18.10.2026. | Bereits verwendeter Huelva-Spotpreis: `electricity_cost.ES_indicator`; Fallstudie §6. OMIE als Möglichkeit einer Gegenprüfung, kein neuer Datensatz eingesetzt. | **Getrennte Nachweise:** Archiviertes REData-Original `outputs_h2/eu_case_studies/historical_2024/step19/raw/redata/price/spot600_202401.json` gelesen, SHA-256 `78c82fda75647ff112dd5d04737b90587cfd45fb23bbf98421b9cbb2d5ac72dd`: Indikator 600 und gesonderter PVPC 1001 vorhanden, je 744 Januarwerte; Modell wählt laut Vertrag 600. Heutiger API-Abruf über Webwerkzeug nicht zugänglich; keine neue Online-Validierung behauptet. Offizielles OMIE-Dateiverzeichnis geöffnet, kein stundenweiser REData-/OMIE-Abgleich durchgeführt. |



**Begrenzte Empfehlung:** Bestehende Quellen für den historischen Großhandelskostenvergleich 2024 beibehalten. Die aktuelle Modellkonfiguration schließt Netzentgelte, Steuern/Abgaben, Beschaffungsmarge und feste Leistungsentgelte ausdrücklich aus; dies ist kein tatsächlicher Standort-Stromtarif und keine Befreiungsbehauptung. Für eine spätere Untersuchung vollständiger Bezugskosten wären belegte standortspezifische Preisbestandteile und eine gesonderte Entscheidung erforderlich. Die heutige Quellenprüfung verändert weder Originalpreise noch Modellinputs oder Ergebnisse. Sie ersetzt keine vollständige Preisreihenvalidierung.



## Gezielte Quellenprüfung für den Erweiterungsplan am 17.10.2026



Verwendung: [Erweiterungsplan](ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md), §§4–6. Das Screening ist keine vollständige Literaturrecherche und keine Freigabe eines Emissions- oder Batterieparameterpakets. Methodenangaben aus Q011–Q014 wurden nur im angegebenen Umfang geprüft. Q015/Q016 sind nachvollziehbare offene Herkunftshinweise. Für die Fortsetzung werden die relevanten Originalquellen und 2024-Datenverträge weiter geprüft.



**Q005 – Ergänzung der lokalen Verwendungsprüfung:** Der vorhandene Ammoniakcode `C:/Forschungsarbeit/Opt_H2_Meric-main-git/opt_ammonia_functions.py`, Batterievariablen und -restriktionen ab Zeilen 122/152/280, wurde für die geplante Strukturübernahme gelesen. Binärvariablen, getrennte MW-/MWh-Dimensionierung und zeitliche Randbedingungen sind damit im lokalen Code belegt. Das ist keine erneute Originalprüfung des Papers oder seiner externen Parameterquellen.



Das zentrale Register liegt tatsächlich unter `docs/Quellen.md`; es wird kein zweites Register im Projekt-Hauptordner angelegt. Die vorhandenen Fallstudien, Konfigurationen und Archive waren für diese gezielte Prüfung zugänglich; die oben erklärte Beschränkung beschreibt den ursprünglichen Erstbestand. Eine vollständige rückwirkende Bestandsaufnahme ist weiterhin offen.



## Rückwirkend zu klärende Quellenbestände



Diese Punkte sind **keine fertig verifizierten Quellenangaben**, sondern noch aufzulösende Lücken der vorhandenen Projektdokumentation:



- **EU-Wetter- und Marktpreiszeitreihen 2024 (Hamburg/Huelva):** Die Verwendung historischer 8.784-Stunden-Reihen ist im Forschungsplan belegt. Die jeweiligen konkreten Datenanbieter, URLs, Abruf-/Versionsstände, räumlichen Zuordnungen und Rohdatenhashes müssen aus `fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md` und den Input-/Quellenverträgen übernommen werden.

- **Regulatorische Tabellenfaktoren mit Referenzjahr 2020:** Im Forschungsplan erwähnt; konkrete Tabellenquelle, Fassung und eingesetzte Werte aus `input_data/h2_eu_static_factors.json` und der EU-Fallstudie nachtragen.

- **Namibia-TMY, Strompreise, Emissions- und WACC-Referenzen:** Die Modellmethodik erwähnt mögliche PVGIS-TMY-Aufbereitung und historische Daten; welche Originaldatensätze tatsächlich verwendet wurden, muss anhand von `fallstudien/FALLSTUDIE_NAMIBIA.md` und zugehörigen Eingaben geklärt werden.

- **Sonstige technische CAPEX/OPEX-/Lebensdauer-/Wirkungsgradwerte:** Alle Parameter aus `config_h2.py`, Standortkonfiguration, Fallstudientabellen und Quellenmetadaten jeweils einer konkreten Originalquelle und Fundstelle zuordnen. Pauschale Verweise auf „Brandt“ reichen bei mehreren übernommenen Werten nicht.

- **Zusätzlich geprüfte, aber nicht als Input verwendete Literatur:** Der Forschungsplan nennt u. a. EurObserv’ER sowie neuere IRENA-Alternativen; erst anhand der entsprechenden Prüfnotizen klären, was tatsächlich verwendet, nur verglichen oder verworfen wurde. Verworfenes niemals als operative Parameterquelle darstellen.

- **Manuskript, Literaturvergleich und Bildnachweise:** Die in `FORSCHUNGSARBEITSPLAN.md` genannten Dateien unter `manuskript/` und `outputs_h2/.../literature/` sowie Abbildungsmanifeste auf weitere externe Zitate und Datensätze prüfen und diesem Register zuordnen.



## Verbindlicher Pflegeablauf



Für **jede neu recherchierte, gelesene oder fachlich verwendete Quelle** im selben Arbeitsschritt:



1. Quellen-ID vergeben oder bestehenden Eintrag wiederverwenden; bibliografische Daten/URL und Fundstelle eintragen.

2. In **einem verständlichen Satz** sagen, **wofür die Quelle dient und in welcher Datei, Modellgröße, Fallstudie, Tabelle oder Abbildung sie eingesetzt wird**.

3. Originalwert und eigene Umrechnung/Annahme auseinanderhalten. Exakte Parameter und Verarbeitungen gegebenenfalls im Quellvertrag nachweisen.

4. Prüfstatus ehrlich kennzeichnen; fehlende Angaben nicht ergänzen, indem man sie schätzt oder erfindet.

5. Bei fehlender Quelle bzw. zwingend erforderlicher **neuer Annahme ausdrücklich vorher den Nutzer fragen**; bis zur Zustimmung keine davon abhängige Rechnung oder wissenschaftliche Behauptung ausgeben.



**Aktueller Registerstand:** Erstbestand Q001–Q010 weiterhin mit den genannten offenen Originalprüfungen; Q011–Q014 im ausdrücklich begrenzten Umfang geprüft; Q015/Q016 als offene Herkunftshinweise ergänzt; Q017 im Originalvolltext und Q018 als begrenzter Dokumentationsabruf geprüft; Q019 vollständig statisch und Q020 in den genannten Codepfaden geprüft; Q021/Q022 als aktuelle Portal-/API-Dokumentation und Q023 als älterer Bericht im angegebenen Umfang geprüft; Q024 als V3 gezielt im Original und Q025 für die beiden SIEC-Klassifikationsfelder geprüft. **Historische Vollständigkeit sowie Freigabe einer dynamischen Datenreihe und neuer Modellparameter stehen weiterhin aus.**



## Dynamische Emissionen: zentrale Fachdatei und aktueller Datennachweis



Entscheidungen, genaue Fundstellen zu Q011–Q013/Q017–Q025, Versionsgrenzen, Daten-/Kontrollprüfungen und Umsetzung stehen ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md). Dieses Register bleibt die projektweite Quellenübersicht.



**Q021 – Datennutzung am 17.10.2026:** Drei originale XLSX-Dateien in `docs/csv_werte_GGC/` lesend geprüft; vollständige Dateinamen, UTC-Spannen und SHA-256 in [§4](DYNAMISCHE_EMISSIONEN.md#daten). Die DE_LU-/ES-Lieferung umfasst je vier Gruppen ×8.832 Labels; alle 8.784 Zielzeitlabels enthalten, jeweils ein fehlender Consumption/Operational-Faktor bei `2023-12-31T23Z`. Neuer DE_LU-Kontrollexport ab 30.12.2023: vier Gruppen ×8.880 Labels; gleiche leere Stunde, keine Änderung aller 8.832 überlappenden Operational/Consumption-Totals. [Zonen-Audit](literatur/materialien/emissions_complete_20261017/zone_exports_audit.json), [Kontrollvergleich](literatur/materialien/emissions_consolidate_20261017/de_export_comparison.json). UTC und Einheit belegt; Intervallposition, stündliche Qualitätsflags und konkrete Methoden-/Exportbindung offen. Keine Lückenfüllung, Faktorfreigabe oder H₂-Neuberechnung. Historische Audits bleiben erhalten; inzwischen gelöschte frühere Rohdateien werden dadurch nicht ersetzt.





**Q021 – konkrete technische Verwendung im XLSX-Adapter, 17.10.2026:** `prepare_ggc_emission_factors.py` prüft `Data`/`Metadata`/`Dictionary` der drei bereits oben gebundenen Originale; genaue Header, UTC- und Sekundenformatdefinition von `timestamp_utc`, Originaleinheit `gCO2eqPerkWh` sowie Leerwertdefinition des Totals und Berechnungszeit `last_updated`. Verwendung und Grenzen ausschließlich in [DYNAMISCHE_EMISSIONEN.md, §8](DYNAMISCHE_EMISSIONEN.md#ggc-adapter); [Ausführungsbeleg](literatur/materialien/emissions_adapter_20261017/adapter_run_receipt.json) und [unabhängiger Werte-/Zellabgleich](literatur/materialien/emissions_adapter_20261017/independent_original_comparison_v1.json). Keine neue externe Quelle oder Faktorfreigabe; Quellenlabels bleiben ohne Intervallzuordnung, fehlende Werte ohne Ersatz, Qualitätsstatus `NotReported`. Die 56 bestandenen Softwaretests sind kein Nachweis externer Methodeneignung. Erneute enge Q021-/Q022-Zugriffsprüfung ohne zusätzlichen Beleg für die offenen Spezifikationen: [Protokoll](literatur/materialien/emissions_adapter_20261017/official_semantics_probe_receipt.json). Keine allgemeine Nichtverfügbarkeit behauptet.





**Q021/Q024 – nachvollziehbare Datenverwendung und Runnervertrag, 18.10.2026:** [DYNAMISCHE_EMISSIONEN.md, Datenweg](DYNAMISCHE_EMISSIONEN.md#datenverwendung) ordnet die Originalspalten A/B–D/Y/Z/AA/AB der Diagnose-CSV und dem vorgesehenen Emissionsprodukt zu. Direkt gelesenes DE_LU-Beispiel: `2024-01-01T00Z`, `Data!Y99=145.6309 gCO2eqPerkWh`, unverändert als `145.6309 kg_CO2e/MWh` in Diagnose-CSV-Zeile 3; vorheriges `Data!Y95` bleibt leer. Keine bestätigte Intervallposition und keine neue H₂-Rechnung. [Runnervertrag und Herkunft je Stundenzeile](DYNAMISCHE_EMISSIONEN.md#bewertungsrunner) erhält diese Originalzuordnung und verlangt getrennte fachliche Freigabe, bevor Werte verwendet werden. Die sechs technischen Parent-Vorprüfungen und 96 Softwaretests sind eigene projektinterne Nachweise, keine neuen externen Quellen oder Bestätigung der GGC-Methode. Kostenmodell, regulatorische Bewertung und aktive statische Emissionsbasis bleiben erhalten.





**Q021 – direkter Zeitachsenvergleich am 18.10.2026:** Die beiden vom Nutzer neu abgelegten Hamburger Wetter-/Profil-CSV-Kopien wurden gegen den DE_LU-Kontrollexport geprüft; [vollständiger Befund](DYNAMISCHE_EMISSIONEN.md#daten) und [Hash-/Zellnachweis](literatur/materialien/timestamp_compare_20261018/comparison.json). Alle 8.784 Wetterzeiten liegen genau 30 Minuten nach den Profilzeiten; die Bedeutung als Mitte bzw. Beginn ist im vorhandenen Projektcode belegt. Der GGC-Export belegt UTC, aber keinen Anfang/Ende-Bezug. Zwei ausschließlich bedingte Auswahlen ergeben 8.783 bzw. 8.784 befüllte Totals; dies entscheidet die Intervallposition nicht. Keine neue externe Quelle, Datenänderung, Faktorenfreigabe oder Emissionsrechnung.





**Q026/Q027 – Zeitdefinition, 18.10.2026:** Neuer begrenzter Primärquellenhinweis auf Intervallanfänge im belgischen Elia-GGC-Datenprodukt und offizieller Projektkontakt dokumentiert. Keine Übertragung auf die vorhandenen DE_LU-/ES-XLSX-Dateien, keine Anfrage versendet und keine Faktoren freigegeben; genaue Frage und Nachweisgrenzen in DYNAMISCHE_EMISSIONEN.md, §4.





**Q021/Q026 – Arbeitsentscheidung vom 18.10.2026:** Für die weitere Vorbereitung wird der GGC-XLSX-Zeitstempel auf Nutzerentscheidung als Stundenanfang angenommen. Q026 bleibt ein begrenzter Hinweis für Belgien; die Position der DE_LU-/ES-XLSX-Zeitlabels ist damit nicht extern bestätigt. Die Annahme ersetzt weder den fehlenden ersten Consumption-Faktor noch weitere Qualitäts-/Methodenbelege. Geltungsbereich und unveränderte Freigabegrenzen in DYNAMISCHE_EMISSIONEN.md, §4; kein Adapter-, Daten- oder Rechnungseingriff.





**Q028–Q030/Q032 – tatsächlicher CSV-Audit, 18.10.2026:** Die bisherige Kandidatenprüfung wurde um beide Original-Jahresdateien ergänzt; keine neue Quellen-ID für die bereits geprüfte Anbieter-Methodik. Q030 wurde gezielt in den Abschnitten I/VI/X auf Verbrauchsbilanz, Direct/Lifecycle und historische Snapshots abgeglichen. Die Zuordnung der CSV-Produktfamilie erfolgt über diese Anbieterbeschreibung, nicht über eine erfundene `flowTraced`-Spalte. Exakte regionale/versionsbezogene Grenzen bleiben sichtbar. Der reale Bedarf ist je ein vorhandener Quellenwert aus der zusätzlichen 2023-Datei; keine interne 2024-Lücke, keine Imputation, kein GGC-/Electricity-Maps-Mischen und keine H₂-Neuberechnung.





**Q028–Q032 – vollständige Datenvorbereitung vom 18.10.2026:** Zwei zusätzliche Originaljahre 2023 ergänzen jeweils die echte Modell-Randstunde. Vollständige Quelldatei-/Zeilen-/Flagbindung und beide UTC-Zeitachsen sind im neuen CSV-Aufbereiter umgesetzt. [Technische Nachweise](literatur/materialien/electricitymaps_prepare_20261018/actual_preparation_receipt.json): 17.568 Originalzeilenvergleiche, 32 neue synthetische Softwaretests und sechs unveränderte Parent-Dateibindungen; keine neue externe Methodenquelle, keine Übernahme in den GGC-Freigabepfad und keine Emissionsneubewertung. Die frühere offene Randstunde ist für Electricity Maps jetzt behoben.





**Q028–Q032 – begrenzte Quellenakzeptanz und Runner-Anbindung,18.10.2026:** Die vorhandenen Provider-Direct-Daten werden für eine ausdrücklich quellenspezifische Netzstromreferenz akzeptiert, nicht als vollständige Multi-Gas-/H₂-LCA oder methodengleicher GGC-Ersatz. [Feste Quellenentscheidung](literatur/materialien/electricitymaps_assessment_20261018/source_specific_review.json) hält EU-ETS-CO₂-, Verlust-, KWK-, Zonen- und Versionsgrenzen fest. Zwei gebundene DE-/ES-Verträge erlauben diese getrennte Auswertung; vorbereitete Rohdaten und ältere Prüfberichte bleiben unverändert. Kein zusätzlicher numerischer Parameter oder geschätzter Ersatzwert wurde eingeführt.





**Q028–Q032 – tatsächliche quellenspezifische Direct-Neubewertung, 18.10.2026:** Sechs archivierte D0-Betriebspläne Hamburg/Huelva S0/S1/S2 mit den unveränderten publizierten Electricity-Maps-Direct-Werten bewertet. [Ergebnisvergleich](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/comparison.csv), [Ausführungs- und Rechenprüfung](../outputs_h2/eu_case_studies/historical_2024/emissions_reassessed_electricitymaps_20261018/validation_receipt.json): 52.704 Stundenprodukte zusätzlich aus Originalzahlenstrings nachgerechnet, 117 überwachte Dateien unverändert, kein Solverlauf. Verwendete Anbieterquellen bleiben Q028–Q032; dies sind eigene Berechnungen, keine neue externe Quelle. Die 2023-Randstunde und 8.783 Stunden aus 2024 bilden jeweils exakt das lokale Modelljahr ab. Der Quellenvertrag erhält die EU-ETS-CO₂-, Verlust-, KWK-, Zonen- und internen Versionsgrenzen; keine vollständige Multi-Gas-/H₂-LCA oder empirische Anbietervalidierung behauptet. Frühere Angaben ohne Neubewertung gelten ausschließlich für die jeweils benannten historischen Prüfschritte.





## Aktive dynamische Integration und gezielte Weitergabeprüfung, 19.10.2026



Q028–Q032 werden im aktiven Modell verwendet: `h2_dynamic_emissions.py`, `prepare_eu_dynamic_inputs.py`, neue sechs D0/D1/D2-Inputs, zentraler Runner/Validator und aktive EU-Ergebnisansichten. V2 erweitert auf ausdrücklichen Nutzerauftrag den Anwendungsumfang bei unveränderten Originalfaktoren, Grenzen und Qualitätsregeln. 52.704 Originalfaktorzeilen/316.224 unveränderte andere Feldstrings geprüft; 305 gespeicherte Ergebniszeilen bewertet. Technische Belege in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md#aktive-integration); keine neue empirische Anbieter- oder Volljahressolvervalidierung behauptet.



| ID | Quelle / genaue Fundstelle | Verwendung | Prüfstatus und Grenze |

|---|---|---|---|

| **Q035** | Electricity Maps, [Terms of Service](https://help.electricitymaps.com/en/articles/11750446-terms-of-service), Fassung24.03.2026, §§2–3, insbesondere Prohibitions und Attribution. | Weitergabeentscheidung für `Csv_Daten_Elekricitymaps`: Originaldaten und rekonstruierbare Faktoren nicht öffentlich pushen; lokale Nutzung und fachliche Quelle nicht verändert. | Relevante Originalabschnitte gelesen. Schriftliche Zustimmung für Originalweitergabe verlangt; der Nutzer bestätigt keine spezielle Freigabe. Kein allgemeines Urteil über abweichende Einzelverträge. |

| **Q036** | Open-Meteo, [Licence](https://open-meteo.com/en/licence), Abschnitte Data Sources und Licence; geprüft19.10.2026. | Quellen-/Lizenzhinweis für Wetter und abgeleitete PV-/Windprofile in `CSV_Datein_WETTER_NETZ`, `QUELLEN_UND_NUTZUNG.txt`. | API-Daten CC BY4.0: Weitergabe/Bearbeitung mit Quelle, Lizenzlink und Änderungsangabe; zugehöriger ERA5/Copernicus-Hintergrund benannt. Keine neue Wetterrechnung. |

| **Q037** | EEA, [Legal notice](https://www.eea.europa.eu/en/legal-notice), Copyright notice; Eurostat, [Copyright notice and free re-use](https://ec.europa.eu/eurostat/help/copyright-notice); geprüft19.10.2026. | Quellenkennzeichnung der historischen eigenen EEA-/Eurostat-Umrechnung und Preisdeflation im freigegebenen CSV-Paket. | Allgemeine Wiederverwendung mit Quellenangabe, vorbehaltlich gesonderter Drittinhalte; keine neue Validierung der ursprünglichen Zahlenwerte. |



**Q033 ergänzt:** [SMARD-Datennutzung](https://www.smard.de/home/datennutzung), Originalabschnitt „Marktdaten können kostenfrei verwendet werden“, gelesen19.10.2026: CC BY4.0, Pflichtangabe „Bundesnetzagentur | SMARD.de“. **Q034 ergänzt:** [REE Aviso legal](https://www.ree.es/es/aviso-legal), §5.1, gelesen19.10.2026: informative nichtkommerzielle Web-/akademische Nutzung mit Quelle und letztem Aktualisierungsdatum; keine pauschale CC-Lizenz. Monatsbezogene Original-`last-update`-Angaben sind im Nutzungshinweis erhalten. **Q021 ergänzt:** GGC-Terms und FAQ#license am19.10.2026 im Browser gelesen, Textversion „03/12/2025“; API-bezogene Nutzungsrechte und Quellenpflicht, keine ausdrückliche frei verteilbare XLSX-Lizenz gefunden. GGC-Rohdateiweitergabe bleibt offen; kein pauschales XLSX-Verbot aus reinen API-Regeln abgeleitet.



Der beauftragte GitHub-Datenpush umfasst die16 unveränderten Wetter-/Strompreis-/historischen Modell-CSVs mit Quellen-/Nutzungshinweisen und Dateizuordnung. Electricity-Maps-/GGC-Originale bleiben lokal; in deren Ordnern werden nur Zugangshinweise und Hashes versioniert. Dies ersetzt weder individuelle Lizenzrechte noch veröffentlicht es die geschützte stündliche Faktorreihe.





**Veröffentlichungsstand19.10.2026:** Der auf die Datendateien begrenzte Commit [6425df6](https://github.com/MericVural/Opt_H2_Meric/commit/6425df6c7b301023163611441066420e48c35cba) ist auf `h2-single-site` remote verifiziert. 16 CSVs sind unverändert veröffentlicht, für Electricity Maps/GGC nur Zugangs-/Hashhinweise. Die aktive lokale Konfiguration heißt `input_data/h2_eu_case_studies_dynamic.json`; die historische Konfiguration und der gehashte Einrichtungssnapshot bleiben erhalten.





**Q028–Q032, technische Auftragskopie19.10.2026:** Dieselben unveränderten Quelldateien, Freigaben und Zeit-/Qualitätsverträge werden nun vollständig in neue GUI-Aufträge eingefroren. Die Pfadzuordnung verändert keine Originalbytes oder wissenschaftliche Bewertung. Fehlerbefund, ausgeführte Vorprüfungen und Codehashes stehen in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md). Keine neue externe Quelle.









## Diagramm- und Literaturreview, 19.10.2026







Verwendung und vollständiger Prüfumfang: [Review](literatur/materialien/diagramm_review_20261019/DIAGRAMM_LITERATURREVIEW.md), insbesondere §§2–6 und §8. 25 wissenschaftliche Veröffentlichungen (24 Zeitschriftenbeiträge einschließlich Reviews/Perspectives, ein Preprint), davon 22 neue Quellen Q038–Q059 und drei vorhandene Q004/Q011/Q017. Zusätzlich Q002/Q003 und Q006. Gezieltes Screening, keine vollständig systematische Literaturübersicht. Keine neuen Modellparameter, Annahmen oder Solverläufe. Eigene vier Fallauswertungen und zwei Abbildungen sind keine externen Quellen.







### Ergänzungen vorhandener Einträge







**Q004 ergänzt:** Brandt, J.; Iversen, T.; Eckert, C.; Peterssen, F.; Bensmann, B.; Bensmann, A.; Beer, M.; Weyer, H.; Hanke-Rauschenbach, R. (2024), *Cost and competitiveness of green hydrogen and the effects of the European Union regulatory framework*, Nature Energy 9, 703–713. [DOI](https://doi.org/10.1038/s41560-024-01511-z). **Geprüft, begrenzt am 19.10.2026:** Verlagsvolltext gezielt: System set-up, Abb. 1–5, Szenarien und Methoden; kein vollständiger Supplementaudit. **Verwendung im Review:** Engste Modellreferenz; Kosten, Auslegung und Nutzung gemeinsam darstellen. Eigene konstante PEM-Kennlinie von der dortigen Teillastlinearisierung unterscheiden. Frühere Parameter-/Supplementprüfungen werden damit weder ersetzt noch pauschal bestätigt.







**Q011 ergänzt:** Tranberg, B.; Corradi, O.; Lajoie, B.; Gibon, T.; Staffell, I.; Andresen, G. B. (2019), *Real-time carbon accounting method for the European electricity markets*, Energy Strategy Reviews 26, 100367. [DOI](https://doi.org/10.1016/j.esr.2019.100367). **Geprüft, begrenzt am 19.10.2026:** Autorenabstract arXiv:1812.06679v3 und Journal-DOI erneut geprüft; früherer Projektvolltextcheck bleibt separat. **Verwendung im Review:** Verbrauchs- und Erzeugungsbilanz unterscheiden; Flow-tracing liefert keine marginale Systemwirkung einer zusätzlichen Last. Frühere Parameter-/Supplementprüfungen werden damit weder ersetzt noch pauschal bestätigt.







**Q017 ergänzt:** Bednářová, S.; Gibon, T.; Benetto, E. (2025), *Time-aware life cycle inventories for electricity consumption*, SoftwareX 32, 102362. [DOI](https://doi.org/10.1016/j.softx.2025.102362). **Geprüft, begrenzt am 19.10.2026:** Verlagsabstract und Metadaten erneut gelesen; früherer Volltextcheck im Projekt nicht als heutige Wiederholungsprüfung ausgegeben. **Verwendung im Review:** Zeitauflösung kann LCIA beeinflussen; shrecc-LCA und Electricity-Maps-Direct besitzen verschiedene Bilanzgrenzen. Frühere Parameter-/Supplementprüfungen werden damit weder ersetzt noch pauschal bestätigt.







**Q002 ergänzt:** Originaltext der [Verordnung (EU) 2023/1184](https://eur-lex.europa.eu/eli/reg_del/2023/1184/oj) zu zeitlicher Korrelation/Art. 6 gezielt abgefragt. Konsolidierter Abruf zugangsbeschränkt; keine vollständige Bestätigung des geltenden Rechtsstands. **Q003 ergänzt:** [Verordnung (EU) 2023/1185](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj), Identität/Titel bestätigt, aktuelle vollständige Anlagenprüfung weiterhin offen. Verwendung beider Quellen: Review §§2/9, klare Trennung von Modell-Teilbewertung und vollständiger Produkt-/Rechtsbewertung; kein neuer Rechtsparameter.







**Q006 ergänzt, begrenzter bibliografischer Abgleich:** IRENA (2023), *The cost of financing for renewable power*, International Renewable Energy Agency, Abu Dhabi. [Offizielle Publikationsseite](https://www.irena.org/Publications/2023/May/The-cost-of-financing-for-renewable-power), Titel/Jahr/Thema am 19.10.2026 geprüft. Identifizierte einschlägige Publikation; kein abschließender Nachweis, dass jeder bisherige Projekt-WACC exakt aus dieser Ausgabe/Tabelle stammt. Länder-, Technologie- und Zahlenwertprüfung bleibt offen. Verwendung: Review §§3/6/9, Finanzierungsgrenzen; keine neuen Werte.







### Neue Quellen Q038–Q059







**Q038 — Zeyen, E.; Riepin, I.; Brown, T. (2024).** *Temporal regulation of renewable supply for electrolytic hydrogen*. Environmental Research Letters 19, 024034. [DOI](https://doi.org/10.1088/1748-9326/ad2239). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 2: Zeitliche Korrelation und Speicherflexibilität; Kostenaufschläge nur bei gleichem Bezugsfall vergleichen. Stromsystemmodell ist keine Einzelanlagenrechnung.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Autorenabstract auf iriepin.com gelesen; bibliografische Angaben beim Verlag/Universität bestätigt; keine Volltextprüfung. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q039 — Ricks, W.; Xu, Q.; Jenkins, J. D. (2023).** *Minimizing emissions from grid-based hydrogen production in the United States*. Environmental Research Letters 18, 014025. [DOI](https://doi.org/10.1088/1748-9326/acacb5). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 3: Zusätzlichkeit, stündliche Deckung und physische Lieferbarkeit; systemweit zusätzlich verursachte Emissionen von zugeordneten Netzstromemissionen trennen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Abstract und Metadaten im Princeton-Forschungsportal gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q040 — Giovanniello, M. A.; Cybulsky, A. N.; Schittekatte, T.; Mallapragada, D. S. (2024).** *The influence of additionality and time-matching requirements on the emissions from grid-connected hydrogen production*. Nature Energy 9, 197–207. [DOI](https://doi.org/10.1038/s41560-023-01435-0). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 4: Gegenposition zu pauschalen Matching-Aussagen: Konkurrenz um neue EE verändert Ergebnisse. Annahmen beim Literaturvergleich offenlegen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract, Abbildungstitel 1–6 und Korrekturhinweis vom 05.02.2024 gelesen; Haupttext zugangsbeschränkt, Korrekturinhalt nicht geprüft. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q041 — Schumm, L.; Abdel-Khalek, H.; Brown, T.; Ueckerdt, F.; Sterner, M.; Parzen, M.; Fioriti, D. (2025).** *The impact of temporal hydrogen regulation on hydrogen exporters and their domestic energy transition*. Nature Communications 16, 7486. [DOI](https://doi.org/10.1038/s41467-025-62873-w). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 5: Marokko: Export und heimisches Energiesystem gemeinsam betrachten. Namibia-Produktionskosten sind keine Export- oder Wohlfahrtsaussage.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsmetadaten und öffentlich sichtbare Textauszüge; Abstract zusätzlich im Autorenpreprint gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q042 — Law, J. W.; Mignone, B. K.; Mallapragada, D. S. (2025).** *Role of Technology Flexibility and Grid Coupling on Hydrogen Deployment in Net-Zero Energy Systems*. Environmental Science & Technology 59(10), 4974 ff.. [DOI](https://doi.org/10.1021/acs.est.4c12166). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 6: Netzkopplung und H₂-Speicher verändern Flexibilitätsoptionen; isolierte Anlage nicht mit sektorübergreifendem Systemoptimum gleichsetzen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract und Metadaten gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q043 — Giovanniello, M. A.; Mallapragada, D. S. (2026).** *Emissions and Cost Trade-Offs of Time-Matched Clean Electricity Procurement under Interannual Weather Variability: A Case Study of Hydrogen Production*. Environmental Science & Technology 60(28); online 06.07.2026. [DOI](https://doi.org/10.1021/acs.est.6c00988). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 7: Mehrere Wetterjahre und stochastische Auslegung; Einjahresoptimum 2024 nicht als allgemeine Robustheit ausgeben. Preprint und Artikel nur einmal zählen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagstitel und Publikationsstatus bestätigt; Methodenumfang über Autorenabstract arXiv:2601.13202v2 gelesen; Verlagsvolltext nicht geprüft. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q044 — Langer, L.; Bruninx, K.; Bjørn, A.; Barner, L.; Lavalley, J.; Vatankhah Ghadim, H.; Bramstoft, R. (2025).** *Ensuring low-emission electricity purchasing requires a broader systems perspective*. iScience 28(5), 112349. [DOI](https://doi.org/10.1016/j.isci.2025.112349). Beitragstyp: Perspective.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 8: Netzbedingungen, Nachfrageflexibilität und überlagerte Politik berücksichtigen; bilanzielle Beschaffung nicht als universelle Emissionswirkung darstellen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagszusammenfassung und Results-Auszüge der Originalarbeit auf PMC gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q045 — Glenk, G.; Reichelstein, S. (2019).** *Economics of converting renewable power to hydrogen*. Nature Energy 4, 216–222. [DOI](https://doi.org/10.1038/s41560-019-0326-1). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 9: Elektrolyseauslegung und zeitvariable Preise zusammen betrachten; ältere Kostenwerte nicht als aktuelle Benchmark übernehmen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Autoreninstitution Stanford: Abstract; Verlagsmetadaten gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q046 — Terlouw, T.; Bauer, C.; McKenna, R.; Mazzotti, M. (2022).** *Large-scale hydrogen production via water electrolysis: a techno-economic and environmental assessment*. Energy & Environmental Science. [DOI](https://doi.org/10.1039/D2EE01023B). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 10: Kosten und Umweltwirkungen einschließlich Anlagen/Materialien abgrenzen; eigene Netzstromteilbilanz nicht mit vollständiger LCA vergleichen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract und Einleitung gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q047 — Glenk, G.; Holler, P.; Reichelstein, S. (2023).** *Advances in power-to-gas technologies: cost and conversion efficiency*. Energy & Environmental Science 16, 6058–6070. [DOI](https://doi.org/10.1039/D3EE01208E). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 11: Technischer Fortschritt von einfacher Mengenvergrößerung trennen; lineare Neuauslegung ist keine Lernkurve.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract, Metadaten und Modellbeschreibung im zugänglichen Auszug gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q048 — Schofield, L.; Paren, B.; Macdonald, R.; Shao-Horn, Y.; Mallapragada, D. S. (2025 (online 2024)).** *Dynamic optimization of proton exchange membrane water electrolyzers considering usage-based degradation*. AIChE Journal 71(1), e18635. [DOI](https://doi.org/10.1002/aic.18635). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 12: Lastprofil, Degradation und Ersatz zusammen auswerten; fehlenden Stackersatz als Grenze der eigenen Kostenkurven nennen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: MIT-Abstract/DOI, Verlags-Jahrgang und Autorenpreprint geprüft; kein Verlagsvolltextaudit. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q049 — Sayed-Ahmed, H.; Toldy, Á. I.; Santasalo-Aarnio, A. (2024).** *Dynamic operation of proton exchange membrane electrolyzers—Critical review*. Renewable and Sustainable Energy Reviews 189, 113883. [DOI](https://doi.org/10.1016/j.rser.2023.113883). Beitragstyp: Review.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 13: Grenzen idealisierter stündlicher Flexibilität; Wirkungsgrad, Lebensdauer und Betriebsbedingungen gemeinsam diskutieren.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsauszug und Abstract im Aalto-Forschungsportal gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q050 — Buttler, A.; Spliethoff, H. (2018).** *Current status of water electrolysis for energy storage, grid balancing and sector coupling via power-to-gas and power-to-liquids: A review*. Renewable and Sustainable Energy Reviews 82, 2440–2454. [DOI](https://doi.org/10.1016/j.rser.2017.09.003). Beitragstyp: Review.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 14: Technologie- und Betriebsparameter systematisch ordnen; kein aktuelles CAPEX-Paket aus alten Übersichtsangaben übernehmen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Indexierter Verlagstext: Abstract, Einleitung und Grundlagen; direkter Volltextabruf gescheitert. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q051 — Egli, F.; Schneider, F.; Leonard, A.; Halloran, C.; Salmon, N.; Schmidt, T.; Hirmer, S. (2025).** *Mapping the cost competitiveness of African green hydrogen imports to Europe*. Nature Energy 10, 750–761. [DOI](https://doi.org/10.1038/s41560-025-01768-y). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 17: Finanzierung und Transportkette begrenzen Standortvergleiche; Ammoniakexportkosten nicht als 300-bar-H₂-Werkskosten behandeln.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract/Autoren und Oxford-Repositorium gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q052 — Calcaterra, M. et al. (2024).** *Reducing the cost of capital to finance the energy transition in developing countries*. Nature Energy 9, 1241–1251. [DOI](https://doi.org/10.1038/s41560-024-01606-7). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 18: Regionale und technologiespezifische Finanzierung transparent halten; keine direkte Quelle für neue H₂-WACC-Werte.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract und Abschnitte Main sowie Empirical work and study design gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q053 — Neumann, F.; Zeyen, E.; Victoria, M.; Brown, T. (2023).** *The potential role of a hydrogen network in Europe*. Joule 7, 1793–1817. [DOI](https://doi.org/10.1016/j.joule.2023.06.016). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 19: Stromnetz, H₂-Netz und räumlicher Ausgleich; ein Einzelstandortdiagramm belegt keinen Netzausbaunutzen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsauszüge, Autorenpreprint-Metadaten und TU-Berlin-Repositorium identifiziert; kein vollständiger Methodencheck. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q054 — Hofmann, F.; Tries, C.; Neumann, F.; Zeyen, E.; Brown, T. (2025).** *H₂ and CO₂ network strategies for the European energy system*. Nature Energy 10, 715–724. [DOI](https://doi.org/10.1038/s41560-025-01752-6). Beitragstyp: Forschungsartikel.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 20: H₂- und CO₂-Transport als eigenständige Erweiterung abgrenzen; keine Netzstrategien aus Anlagenimportdaten ableiten.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsabstract, Main und Hinweis auf Autorenkorrektur 25.04.2025 gelesen; Korrekturinhalt nicht geprüft. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q055 — Ueckerdt, F.; Bauer, C.; Dirnaichner, A.; Everall, J.; Sacchi, R.; Luderer, G. (2021).** *Potential and risks of hydrogen-based e-fuels in climate change mitigation*. Nature Climate Change. [DOI](https://doi.org/10.1038/s41558-021-01032-7). Beitragstyp: Wissenschaftlicher Zeitschriftenbeitrag.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 21: Endverwendung und direkte Elektrifizierung als Vergleichsperspektive; LCOH allein belegt keine volkswirtschaftlich beste Nutzung.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: PIK-Autorenrepositorium und indexierte Verlagsabschnitte zu Systemperspektive und Kostenabbildungen gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q056 — Beswick, R. R.; Oliveira, A. M.; Yan, Y. (2021).** *Does the Green Hydrogen Economy Have a Water Problem?*. ACS Energy Letters 6(9), 3167–3169. [DOI](https://doi.org/10.1021/acsenergylett.1c01375). Beitragstyp: Viewpoint.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 22: Randthema Wasser und Entsalzung identifiziert; keine konkrete Wasserzahl oder Aussage zur örtlichen Wasserverfügbarkeit übernommen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Verlagsmetadaten, Beitragstyp und Themen gelesen; Haupttext nicht geprüft. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q057 — Johnsen, A. G.; Mitridati, L.; Kazempour, J.; Roald, L. (2025).** *Electrolyzers Bidding in Electricity Markets under Green Hydrogen Regulations and Uncertainty*. arXiv:2507.20702v1. [DOI](https://doi.org/10.48550/arXiv.2507.20702). Beitragstyp: Preprint; Journalstatus nicht belegt.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 23: Gebotsstrategie unter Unsicherheit als Gegenstand außerhalb perfekter Voraussicht; keine Rendite aus deterministischem Dispatch ableiten.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Autorenabstract und Versionsdatum 28.07.2025 gelesen; kein Volltextaudit. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q058 — Saltelli, A.; Aleksankina, K.; Becker, W.; Fennell, P.; Ferretti, F.; Holst, N.; Li, S.; Wu, Q. (2019).** *Why so many published sensitivity analyses are false: A systematic review of sensitivity analysis practices*. Environmental Modelling & Software 114, 29–39. [DOI](https://doi.org/10.1016/j.envsoft.2019.01.012). Beitragstyp: Methodischer Review.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 24: OAT und Unsicherheitsanalyse unterscheiden; Wechselwirkungen und nicht erkundete Parameterräume als Grenze nennen.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Abstract und bibliografische Angaben im UCL-Repositorium gelesen. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.







**Q059 — Crameri, F.; Shephard, G. E.; Heron, P. J. (2020).** *The misuse of colour in science communication*. Nature Communications 11, 5444. [DOI](https://doi.org/10.1038/s41467-020-19160-7). Beitragstyp: Perspective.







- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag 25: Barrierearme Farbwahl und wahrnehmungstreue Skalen; Szenarien zusätzlich mit Text/Markern identifizieren.



- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: Indexierter Verlagsabstract und Einleitung gelesen; direkter Abruf nicht verfügbar. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.











## Batterieintegration: gezielte Prüfung 19.–20.10.2026



**Q005 ergänzt:** Lokaler Originalcode `Opt_H2_Meric-main-git/opt_ammonia_functions.py`, Variablen Zeilen 122–126/152–153, Bus 166–174, Batterie 280–303 und Kostenfunktionen `calc_crf`/`rep_annual_int` (695–751) wurden für `h2_battery.py` geprüft. Originalrandbedingungen bleiben unverändert; kleine Testfälle führen den tatsächlichen Original-Batterieabschnitt aus und vergleichen ihn mit dem Adapter. `energy_data_processor.py:get_max_caps_regions` und `config.py:st_max` belegen die lokale Grenze 3.000 für MW und MWh. `input_data/technology_costs.xlsx`, Blatt `costs`, Zeilen 2 und 9–21, belegt die im Erweiterungsplan B5 dokumentierten Originalzellen. SHA-256-Nachweis im technischen Prüfbeleg. Paperzuordnung: [DOI 10.1039/d6ee01125j](https://doi.org/10.1039/d6ee01125j); EUR-2025-Zuordnung aus vorhandenem Paperreview und indexierter Tabellenangabe, kein erneuter vollständiger Paper-/Supplementaudit. Kein empirisches Batterieparameterpaket und keine Deflation freigegeben.



**Q014 ergänzt:** `scipy.optimize.milp` wird jetzt im optionalen Batteriepfad verwendet. API zu `Bounds`, `LinearConstraint`, Ganzzahligkeitsvektor und Gap-Ausgabe gezielt geprüft. Technische Tests liefen mit lokalem SciPy 1.17.1; das dokumentiert keine Jahreslaufleistung. Ohne Batterie bleibt `linprog` erhalten. Verwendung: `opt_hydrogen_functions.py`, Erweiterungsplan B5.



**Q015/Q016 ergänzt:** Die lokalen Batteriezeilen 9–21 wurden gezielt nachgelesen; Originalwerte stehen in Erweiterungsplan B5. Die Schlüssel `Agora2025` und `terlouw2022a` bleiben hinsichtlich ihrer externen Originalfundstellen unvollständig aufgelöst. Insbesondere wird aus einem internen Tabellenwert kein unabhängig verifizierter aktueller Marktpreis. Kein neuer wissenschaftlicher H₂-Kosteninput.



**Q060 — Europäische Kommission (2024).** Delegierte Verordnung (EU) 2024/1408 vom 14. März 2024 zur Änderung der Delegierten Verordnung (EU) 2023/1184 hinsichtlich der Angleichung eines technischen Begriffs an die Richtlinie (EU) 2018/2001; Amtsblatt 21.05.2024. [EUR-Lex, CELEX 32024R1408](https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX%3A32024R1408).



- **Verwendung:** Ergänzung zu Q002, Art. 1 Nr. 7 (ersetzter Art. 6), Speicher und zeitliche Korrelation; Abgrenzung des zusätzlichen Herkunftskontos in `h2_battery.py` und Erweiterungsplan B5.

- **Prüfstatus:** Speichersatz und Monatsbezug in der indexierten amtlichen Originaldarstellung gezielt gelesen; direkter PDF-Abruf zuletzt durch Botprüfung blockiert. Anforderungen an neuen Speicher und gemeinsamen Netzanschlusspunkt benannt. Keine vollständige Prüfung aller Zulässigkeitswege, Zertifizierung oder Bestätigung sämtlicher späterer Rechtsänderungen.



**Q061 — Lokale Original-Finanzierungsdatenbank `SteffenEtAl2025_WACC_database.csv`.** Zugehörigkeit zum Original-Ammoniakrepository; vollständige Publikationsidentität und Version noch nicht unabhängig verifiziert.



- **Fundstelle/Verwendung:** `Opt_H2_Meric-main-git/input_data/SteffenEtAl2025_WACC_database.csv`, Spalten `Variable`, `Financing year`, `Country code`, `Technology`, `Value`; Original-Auswahlcode in `energy_data_processor.py`. Das Feld `Variable` enthält ausdrücklich `WACC (nominal after-tax)`. Verwendung ausschließlich zur Feststellung der offenen real/nominal-Abstimmung in Erweiterungsplan B5.

- **Prüfstatus:** Lokale Datenstruktur und Auswahlmechanismus geprüft, Datei über SHA-256 gebunden. Keine neue WACC-Zahl übernommen und keine automatische Inflation-/Steuerumrechnung vorgenommen. Die vorhandenen realen H₂-WACC bleiben erhalten. Einzelne in der Datenbank zitierte Studien wurden dadurch nicht sämtlich gelesen oder als neue Parameterquellen verwendet.



## Nachtrag: vorläufige Batterie-CAPEX-Festlegung, 20.10.2026



**Q005/Q015/Q016 – neue Verwendung nach der technischen Integration:** Die lokalen Originalzellen wurden erneut lesend geprüft: `technology_costs.xlsx`, Blatt `costs`, `B9=560` kEUR/MWh, `I9=560` EUR/kWh; `B12=100` kEUR/MW, `I12=100` EUR/kW; `I1=2025`, Quellenschlüssel in `L9` (`Agora2025`) und `L12` (`terlouw2022a`). SHA-256: `19bdf7beb9e1722928ab029f6e8aab3a1ed5e455210e6cb1d3101356b6f06194`. Die ausdrücklich genehmigte vorläufige Übernahme ist im [Parameterbeleg](../input_data/h2_battery_cost_basis.json), Erweiterungsplan B5/C2a und Forschungsplan dokumentiert. Die früheren Aussagen über fehlende CAPEX-Freigabe beschreiben den Stand vor dieser Entscheidung.



**Verarbeitung und Grenze:** Nur Einheitenumrechnung auf 560.000 EUR/MWh und 100.000 EUR/MW, keine Deflation und keine neue WACC-Zuordnung. Die beiden Investitionsanteile sind additiv. 2025 ist im Blatt als Referenzspalte belegt; die Geldbasis EUR 2025 folgt weiterhin der vorhandenen Paperzuordnung Q005, nicht einem hier nachgeholten vollständigen Paper-/Supplementaudit. Die externe bibliografische Auflösung von Q015/Q016 bleibt offen. Die genehmigte vorläufige Annahme ist kein unabhängig verifizierter Marktpreis. Der Parameterbeleg ist noch keine vom Runner konsumierte Standortkonfiguration; eine neue Wirtschaftlichkeitsaussage oder Jahresrechnung wurde nicht erzeugt.





## CAPEX-Quellenprüfung, 20.10.2026



**Q005 – unmittelbarer Publikationsbeleg:** Tabelle 2, S. 4763 (PDF-S. 5), nennt Energie-CAPEX 560 EUR/kWh und Leistungs-CAPEX 100 EUR/kW. Tabellenkopf: EUR 2025 und 1 USD = 0,86 EUR. Verweise 30/45 führen auf Q015/Q046 (Literaturverzeichnis S. 4776–4777, PDF-S. 18–19). Diese drei vollständigen Seiten der vorhandenen Original-PDF wurden visuell geprüft. Die frühere indirekte Preisjahrzuordnung ist damit durch den Tabellenkopf ersetzt; die wirtschaftliche Herleitung bleibt gesondert zu prüfen.



**Q015 – bibliografisch aufgelöst und Originaltabelle geprüft:** Agora Industry (2025), *Breaking new ground: decentralised renewable nitrogen fertilisers. Exploring opportunities and barriers*, Version 1.0, Oktober 2025. Autoren: Fabian Barrera, Caroline Paul, Leandro Janke, Emil Seubert, Emir Colak, Davide Tonelli, Lorenzo Rosa. [Original-PDF](https://www.agora-industry.org/fileadmin/Projects/2025/2024-23_IND_Decentralized_Fertilizer/A-IN_379_decentralised-renewable-nitrogen-fertilisers.pdf). Fundstellen: Impressum S. 2; Tabellen A.2/A.3 S. 37–38; NREL-Verweis S. 44. A.3 nennt für 2025, Medium, **655 USD/kWh**. Quelle ist NREL ATB 2021 „Commercial Battery Storage“ (Q062). Eigene Nachrechnung mit dem Q005-Wechselkurs: `655 × 0,86 = 563,30 EUR/kWh`; Rundung auf 560 ist plausibel, aber nicht ausdrücklich belegt. Kein neuer Parameter eingesetzt.



**Q016 → Q046 – Alias aufgelöst:** Terlouw, T.; Bauer, C.; McKenna, R.; Mazzotti, M. (2022), *Large-scale hydrogen production via water electrolysis: a techno-economic and environmental assessment*, Energy & Environmental Science 15(9), 3583–3602, DOI [10.1039/D2EE01023B](https://doi.org/10.1039/D2EE01023B). [Verlagsfassung im PSI-Repositorium](https://www.dora.lib4ri.ch/psi/dload/psi:45102/PDF/Terlouw-2022-Large-scale_hydrogen_production_via_water_electrolysis-(published_version).pdf). Tabelle 1, S. 3588 (PDF-S. 6), vollständig visuell geprüft: Power unit 140 EUR/kW für 2020, 60 EUR/kW für sämtliche 2040-Fälle, Geldbasis 2020. **100 EUR/kW sind hier nicht direkt belegt.** Eintrag Q046 ist der kanonische Literaturdatensatz; Q016 zählt nicht als weitere Veröffentlichung. Die Selbstentladung ist dort ausdrücklich je Stunde angegeben; übrige technische Werte wurden nicht pauschal freigegeben.



**Q062 — National Renewable Energy Laboratory (2021), Annual Technology Baseline, „Commercial Battery Storage“.** [Historische ATB-Seite, heute NLR-Domain](https://atb.nlr.gov/electricity/2021/commercial_battery_storage), Abruf 20.10.2026. Geprüft: Einleitung, Tabellen 1/2 und CAPEX-/Base-Year-Abschnitt. Die Systemkostengrenze enthält Batteriepaket, Wechselrichter und weitere Anlagenbestandteile; das Basisjahr ist USD 2019. Verwendung: Herkunftsprüfung von Q015 und Abgrenzung Energie-/Leistungsanteil. Die konkrete Zeitreihe bis zum Agora-Wert wurde nicht reproduziert. **Prüffrage:** Überlappt der zusätzlich angesetzte Leistungspreis mit Bestandteilen des energiebezogenen Gesamtsystempreises? Dies ist ein möglicher Doppelzählungsmechanismus, kein nachgewiesener Fehler. Nachgelagerte Einzelquellen wurden nicht sämtlich geprüft.



**Verwendung und Ergebnis:** [Parameterbeleg](../input_data/h2_battery_cost_basis.json), Erweiterungsplan B6/C2a und Forschungsplan. Originale, Abrufstatus, Hashes und genau abgegrenzter Prüfumfang liegen im [Prüfbeleg](literatur/materialien/batterie_capex_quellen_20261020/review.json). Die genehmigten vorläufigen 560/100-Werte bleiben unverändert. Die Quellenidentitäten sind geklärt; eine lückenlos reproduzierte ursprüngliche Kostenherleitung liegt weiterhin nicht vor. Frühere offene Identitätsangaben beschreiben den Stand vor dieser Prüfung.





## Batterie-GUI und stündliches Emissionskonto, 20.10.2026



**Q011, gezielt erneut gelesen:** [Autorenfassung v3, §2.2](https://arxiv.org/html/1812.06679v3), insbesondere Absatz zur gleichmäßigen Mischung lokaler Erzeugung und importierter Flüsse. Verwendung: methodische Einordnung der proportionalen Buszuordnung in `h2_battery_carbon.py`; Speicherrekursion und unbekannter Anfangsbestand bleiben eigene Modellumsetzung. Keine Übernahme der ecoinvent-Technologiefaktoren und keine Behauptung einer unmittelbaren Vorgabe für unser Batteriekonto. Details und Bilanzgrenzen ausschließlich in `DYNAMISCHE_EMISSIONEN.md`.



**Q028, gezielt erneut gelesen:** [Electricity Maps, Flow-tracing](https://app.electricitymaps.com/docs/concepts/flow-tracing), Konzepterklärung zu Verbrauchsmix und Stromaustausch. Q028–Q032 bleiben die bestehenden Quellen der unveränderten Stundenfaktoren. Die neue Zuordnung verwendet jeweils den Faktor der Ladestunde; keine neue externe Emissionszahl.



**Q005/Q015/Q046:** Die bereits geprüften originalen Batterieparameter werden erstmals über `input_data/h2_eu_case_studies_battery_dynamic.json` für neue GUI-Aufträge bereitgestellt. Preisjahr 2025, Originalzellen und offene Übernahmerechnungen bleiben ausdrücklich sichtbar. Die Übernahme der bestehenden H₂-Finanzierungssätze für die Batterie wurde am 20.10.2026 ausdrücklich genehmigt; dies ist eine Modellannahme und keine zusätzlich geprüfte Batterie-WACC-Quelle. Die ursprünglichen Daten und der frühere CAPEX-Parameterbeleg bleiben unverändert.





**Technischer Abschluss, 21.10.2026:** Die zuletzt dokumentierte Verwendung von Q011, Q028–Q032 und Q005/Q015/Q046 im Batterie-GUI-Anschluss ist installiert und technisch geprüft. Keine zusätzliche externe Quelle oder neue Parameterzahl. Prüfumfang und Grenzen stehen ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md); Versionen und Originalausgaben im [technischen Nachweis](literatur/materialien/batterie_gui_20261021/verification.json). Softwaretests ersetzen keine Quellenvalidierung.



**Batterie-Nullauslegung, 21.10.2026:** Die Diagnose des vorhandenen Hamburg-D0-Jahreslaufs verwendet ausschließlich dessen eingefrorene Parameter und Ergebnisse; keine neue externe Quelle, keine Parameteränderung. Die bestehende CAPEX-Zuordnung Q005/Q015/Q046 und ihre Grenzen bleiben gültig. Eigene Kostenkoeffizienten-Nachrechnung, Stundenprüfung und Abgrenzung der Interpretation stehen in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md), technische Belege im [Audit](literatur/materialien/batterie_nullauslegung_20261021/audit.json).





## Verwendung vorhandener Quellen im interaktiven Rechenweg, 21.10.2026



Die GUI-Pipeline verweist fallabhängig auf die tatsächlich gespeicherten Quellenangaben und exakte Fundstellen dieses Registers. Der fachliche Erklärungskatalog enthält bedingte Fundstellen; sie gelten nur bei entsprechender Quellenbindung des gewählten Falls. Codehash, Dateiintegrität, Softwaretest und dokumentierter Originalquellenreview bleiben getrennt. Es wurden für diesen Darstellungsauftrag keine neuen externen Datenwerte, Literaturquellen oder wissenschaftlichen Annahmen eingeführt und keine zusätzliche vollständige Originalquellenprüfung behauptet.



Offene historische Registerzuordnungen (insbesondere einzelne PVGIS-/Namibia-GPP-/ECB-Verträge) bleiben sichtbar offen; ihnen wurden keine erfundenen Q-IDs zugeteilt. Verwendete Originalangaben stehen weiterhin im jeweiligen nativen Quellenvertrag bzw. eindeutig als beschreibender Inputbeleg markierten Sidecar. Aktueller Registertext ist keine behauptete eingefrorene Registerfassung eines historischen Laufs. Technische Abdeckung und Grenzen: [GUI_PIPELINE_ABNAHME.md](gui/GUI_PIPELINE_ABNAHME.md). Fachliche Emissionsfortschreibung ausschließlich in DYNAMISCHE_EMISSIONEN.md.





## Nachträglicher Wiederfund vorhandener Quellen, 22.10.2026



Reiner Dateibestands-/Herkunftsnachweis für die GUI-Pipeline: Vier im historischen Parameterreview bereits verzeichnete Original-PDFs wurden über genau dessen Herausgeberadressen erneut beschafft. Die neuen Bytes stimmen jeweils mit der unveränderten historischen Prüfsumme überein. Neue Ablage und lesbare Dateiliste: [Wiederfundordner](literatur/materialien/pipeline_quellen_wiederfund_20261022/README.md). Alte Outputs, Rohdaten und Modellparameter bleiben unverändert. Die aktuelle Wiederbeschaffung ist keine neue vollständige Originalwerteprüfung und kein Nachweis damaliger Solververwendung.



**Q004 ergänzt:** Das [Brandt-Supplement](literatur/materialien/pipeline_quellen_wiederfund_20261022/Brandt2024_supplement.pdf) liegt wieder als Original-PDF vor; SHA-256 `95f0b2220ace88fd1d840d21ad60229507a02fb22ace99186654b06d84939220`. Historischer Herkunftsbezug: `outputs_h2/eu_case_studies/historical_2024/step19/parameter_consistency_review/PARAMETERKONSISTENZ_2024_BELEGE.json`, `cost_package` und `sources`; im Projekt dort Supplementary Tables 2–4 zugeordnet. Die GUI zeigt diesen Beleg nur bei entsprechender Parameterzitation. Kein pauschaler neuer Parameter-/Supplementaudit.



**Q006 ergänzt:** Der [IRENA-Datenanhang 2023](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2023/May/IRENA_Cost_of_financing_renewable_power_Appendix_2023.pdf) ist wieder [lokal vorhanden](literatur/materialien/pipeline_quellen_wiederfund_20261022/IRENA_WACC_appendix_2023_real2021.pdf); SHA-256 `04b5c2e2960de8b0fd9d672fb5a9157df70bb9158636e5321b78c08d5811fef5`. Figure A1, PDF-Seiten 1–2, ist die im historischen Review genannte Fundstelle. Der Anhang benennt reale Nachsteuer-WACC für 2021 und verweist selbst auf IRENA (2022), *Renewable power generation costs in 2021*. Wiederbeschaffung und Dateibindung sind geprüft; daraus folgt keine nachträgliche Bestätigung sämtlicher Finanzierungsübertragungen oder eines empirischen Batterie-WACC.



**Q003 ergänzt:** Die ursprüngliche PDF-Datei `EU2023_1185_original_2023.pdf` fehlt weiterhin an den dokumentierten Archivpfaden und wurde weder im physischen Dateibestand beider benannter Repositories noch in den geprüften ZIP-Mitgliederlisten wiedergefunden. Wiederabruf der dokumentierten [Originaladresse](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:32023R1185) ergab HTTP 202 und 0 Byte. Vorhanden bleiben Receipt und relevanter projektinterner Textauszug. Kein Download- oder aktueller Rechtsprüferfolg behauptet; keine regulatorische Zahl geändert.



**Q063 — IRENA (2025), im historischen Projekt als `IRENA_RPGC_2024_published_2025.pdf` dokumentierter Bericht zu Erzeugungskosten 2024.** [Historisch registrierte Originaladresse](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2025/Jul/IRENA_TEC_RPGC_in_2024_2025.pdf), [bytegleich wiederbeschaffte PDF](literatur/materialien/pipeline_quellen_wiederfund_20261022/IRENA_RPGC_2024_published_2025.pdf), SHA-256 `ffe8ce4bde29616f3edf9ef1a86dbb6ae2d5381a0ecb9bb1f71bb20204b6bada`. Rückwirkende Registerergänzung: im bestehenden Parameterkonsistenzreview unter `sources` verzeichnet, als Alternative verglichen; `selected=false`. **Keine aktive Herkunft der ausgewählten H₂-Laufparameter**, keine neue Werteübernahme und keine vollständige Inhaltsprüfung in diesem Wiederfundauftrag.



**Q064 — EurObserv’ER, im historischen Projekt als `EurObservER_edition2024_23rd_report_published2025.pdf` dokumentierter Bericht, 23. Ausgabe mit Editionsjahr 2024.** [Historisch registrierte Originaladresse](https://www.eurobserv-er.org/pdf/23rd-state-of-renewable-energies-in-europe/?tmstv=1740741792), [bytegleich wiederbeschaffte PDF](literatur/materialien/pipeline_quellen_wiederfund_20261022/EurObservER_edition2024_23rd_report_published2025.pdf), SHA-256 `4aa717589a5aac088b8eb050a7a0daac46d2fa32adb295ec32535737cac59443`. Rückwirkende Registerergänzung: im bestehenden Parameterkonsistenzreview unter `sources` dokumentiert und als Alternative verglichen; `selected=false`. **Kein aktiver Laufinput** und keine neue Kosten-/Finanzierungsannahme. Verfügbarkeit und Dateifassung geprüft, Publikations-/Werteprüfung weiterhin auf den historischen Reviewumfang begrenzt.





## Vertiefte Batterie-Nullauslegungsdiagnose, 23.10.2026



**Q014 erweitert:** SciPy, versionsgebundene [Dokumentation `linprog(method="highs")`, Version 1.17.0](https://docs.scipy.org/doc/scipy-1.17.0/reference/optimize.linprog-highs.html), Abruf 23.10.2026. Geprüft: LP-Form, Ganzzahligkeitsargument, `lower/upper.marginals` und Vorzeichenkonvention in den Notes. Verwendung ausschließlich zur Interpretation der technischen LP-Hilfsprüfung in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md), Abschnitt „Vertiefte Diagnose der Batterie-Nullauslegung“. Installierte und für die Hilfsrechnung verwendete SciPy-Version: 1.17.1; Dokumentationsfassung 1.17.0 ist separat benannt. Die zusätzlich geöffnete unversionierte `linprog`-Seite zeigte Version 1.18.0 und wird nicht als Projektversion ausgegeben. Keine neue wissenschaftliche Eingangsgröße; API-Dokumentation ersetzt keine Validierung des H₂-Modells. [Quellenverwendungsbeleg](literatur/materialien/batterie_diagnose_20261023/source_review.json).



**Q005 ergänzt, projektintern geprüfter Codebezug:** Originaldatei `C:/Forschungsarbeit/Opt_H2_Meric-main-git/opt_ammonia_functions.py`, Strombilanz um Zeilen 166–174, HB-Betriebsoptionen um 195–266, Batterie um 280–303 und H₂-Tankflussgrenzen um 304–326. Verwendung: Vergleich des implementierten Anlagenumfangs mit dem H₂-Modell. Code-SHA-256 und ausgeführte Originalgleichungs-/Kostenvergleiche im [Gesamtnachweis](literatur/materialien/batterie_diagnose_20261023/diagnosis_receipt.json). Kein neuer Ammoniaklauf und keine Behauptung, dass jede optionale Restriktion in einem konkreten Originalexperiment aktiv war. Der Codebezug bestätigt keine offene upstream Kostenherleitung.



**Q004/Q005/Q006/Q015/Q046/Q062, bestehende Parameterbezüge:** Eigene Nachrechnung der bereits dokumentierten und verwendeten H₂-/Batterie-Kostenkoeffizienten; keine erneute vollständige Prüfung dieser Originalpublikationen und kein geänderter Parameter. Die gemischte Preisbasis sowie offene Batterie-Kostenumfangsfragen bleiben bestehen. Fachliche Ergebnisse und Aussagegrenzen ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md); technische Rechnungswerte im [Komponentenvergleich](literatur/materialien/batterie_diagnose_20261023/component_cost_comparison.json). Die Diagnose ist eine eigene Modellprüfung und wird nicht als zusätzliche externe Literatur gezählt.



## Wetter- und Strompreisherkunft: Nachprüfung am 25.10.2026



**Q033 erweitert:** [SMARD, Download market data](https://www.smard.de/en/downloadcenter/download-market-data/) und die bereits registrierte [Großhandelspreiserklärung](https://www.smard.de/blueprint/servlet/page/home/wiki-article/446/562) heute geöffnet. Verwendung: verständlicher Anbieter-/Kontrollpfad in `Pipeline/HERKUNFT_WETTER_STROMPREISE.md`. Die Erklärung benennt Day-Ahead-Preise des Marktgebiets Deutschland/Luxemburg. Zusätzlich erste tatsächlich im Modelljahr verwendete SMARD-Wochenantwort `4169_DE_hour_1704063600000.json` über ihre archivierte öffentliche URL erneut abgerufen: HTTP 200, 168 Stunden, komplette Antwort bytegleich zum lokalen Archiv. Das ist eine Quellenstichprobe, kein neuer vollständiger Preisjahresabruf.



**Q034 erweitert:** Offizielle [REData-API-Dokumentation](https://www.ree.es/es/datos/apidatos), heute geöffnet: REST-Zugriff, Datums-/Aggregationsparameter, Indikatorstruktur und JSON-Antworten. Verwendung: Herkunft und Lesbarkeit des vorhandenen spanischen Spotpreiswegs. Archivierte Januarabfrage 2024 erneut per Python-HTTPS abgerufen: HTTP 200, 744 Werte des Spotindikators 600, komplette Antwort bytegleich. Der im Webwerkzeug gescheiterte direkte API-Aufruf wird davon getrennt geführt. Kein unabhängiger OMIE-Jahresabgleich und keine Preisersetzung.



**Q036 erweitert um die technische Wetterfundstelle:** Open-Meteo, [Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), Abschnitte Data Sources, Reanalysis models, API Documentation und Hourly Parameter Definition, geöffnet am 25.10.2026. Begründet in `Pipeline/HERKUNFT_WETTER_STROMPREISE.md` die Einordnung des dokumentierten `models=era5`-Abrufs als über Open-Meteo bereitgestellte ERA5-Reanalyse, die ausdrückliche Modellauswahl, Koordinaten-/Zeitraumparameter, Einheiten und CSV-Downloadmöglichkeit. Keine Stationmessungsbehauptung. Die beiden ursprünglichen Wetterabfragen heute erneut per HTTPS abgerufen: jeweils HTTP 200 und 8.808 Zeitpunkte mit vollständig identischen stündlichen Wetterwerten; ausschließlich das nichtphysikalische Antwortfeld `generationtime_ms` unterscheidet sich. Keine neue Modellauslegung, keine Ablösung der archivierten Originalantwort und keine neue empirische Wettervalidierung.



**Q009, bestehender Eurostat-Originalbezug:** Die heutige lokale Prüfung verwendet den bereits archivierten `prc_hicp_ainr`-Snapshot und die dokumentierten Deflatoren, keinen neuen Indexabruf. 69 vorhandene Rohantworten gegen Einzel-/Sammelbelege geprüft, 105.408 Wetterfelder und die Preisübernahme einschließlich aller sechs aktiven EU-Profilinputs unabhängig zur gespeicherten CSV-Genauigkeit nachgerechnet. Keine Abweichung; Preis- und Wetterquellenprüfung ist keine zusätzliche Emissionsbewertung. [Lesbarer Bericht](Pipeline/HERKUNFT_WETTER_STROMPREISE.md), [Quelldateien mit Originaladressen](Pipeline/QUELLDATEIEN_WETTER_PREISE.csv), [technische Einzelbelege](Pipeline/07_Export_Emissionen_Pruefung/90_Technische_Nachweise/Wetter_Strompreise_20261025/online_probe.json).





## Ergänzung 25.10.2026 — lokal bereitgestellte 2023-Daten und Quellenübersicht



**Q065 — Ember, vom Nutzer bereitgestellter spanischer stündlicher Preisexport.** Dateien `2023 Wetter_Netz_Emmissionen/Strompreise/Ember_Ispanya/Spain_gesamter_Zeitraum.csv` und `Spain_Strompreise_2023_lokales_Kalenderjahr.csv`, Felder `Country`, `ISO3 Code`, `Datetime (UTC)`, `Datetime (Local)`, `Price (EUR/MWhe)`. **Lokale Originaldateien geprüft; ursprüngliche Downloadadresse, Abrufzeit und konkrete Online-Version nicht mitgeliefert/nicht verifiziert.** Keine erfundene URL, kein Download. Verwendung: `eu_local_2023.read_ember` und die drei Huelva-2023-Inputs. Alle 8.760 Auszugszeilen feldgleich im Elternexport; vollständige UTC-/Madrid-Kalenderprüfung. Keine unabhängige OMIE-Validierung und keine Endkundentarifquelle. SHA-256 Auszug `07b263584430453dbffe8516d4f8399197bf095d262def6e2938be871f25f214`, Elternexport `2c9a1384239a223617aa2c37f345894441cd0232ed8145302f82cbc0bbfcb34c`.



**Q033 erweitert — Bundesnetzagentur | SMARD.de, DE/LU-CSV 2023.** Datei `2023 Wetter_Netz_Emmissionen/Strompreise/Smard_DE_LU/Gro_handelspreise_202301010000_202401010000_Stunde (3).csv`, SHA-256 `1ce4fc7302a23cb91d03549af59dc5b7426daf22ce37ea45223788b84eb35fd0`. Verwendete Spalte Deutschland/Luxemburg [€/MWh] Berechnete Auflösungen; `eu_local_2023.read_smard`, Hamburg D0/D1/D2. 8.760 Intervalle, 301 negative Stunden unverändert; Endlabelkonvention naive lokale Startzeit +1h auch an DST vollständig geprüft. Lokale Quellenprüfung, kein erneuter Onlineabruf. Quellen-/Zielpreisjahr 2023, Faktor 1.



**Q036 erweitert — Open-Meteo/ERA5, lokale Wetter-CSV 2023.** Dateien `Wetterdaten/ERA5_Hamburg/open-meteo-53.50N10.00E10m.csv` und `Wetterdaten/ERA5_Huelva/open-meteo-37.25N7.00W17m.csv` unter dem 2023-Ordner. Je 8.784 UTC-Zeitpunkte einschließlich Randstunden, sechs Felder; vollständige benötigte Modellabdeckung geprüft. Verwendung: `eu_local_2023.read_weather`, bestehende Zeit-/Einheitenadaptierung und `calculate_renewable_yield.py`. CSV belegt UTC, Rasterkoordinaten, Einheiten; ERA5-Auswahl nach Nutzer-/Ordnerbezeichnung, nicht aus einem gespeicherten Abfrageparameter. Kein Onlineabruf und keine neue empirische Wettervalidierung. Hashes: `input_data/h2_eu_2023_sources.json`.



**Q028–Q032 erweitert — Electricity Maps, gelieferter Snapshot 2026-02-10 DE/ES 2022/2023.** Verwendung: `eu_local_2023.read_emissions` und registrierte 2023-Faktorketten. Direkte Feld-/Zeilenübernahme mit Originalqualität, gCO₂eq/kWh → kgCO₂e/MWh numerisch Faktor 1. 2022 liefert jeweils nur die lokale Jahresrandstunde. DE 24 Provider-Schätzstunden ausdrücklich am 25.10.2026 unverändert genehmigt; ES vollständig `Data estimated=false`. Alle vier Originalhashes im Manifest. Keine neue Onlineprüfung; bestehende begrenzte Direct-Anbieterabgrenzung bleibt bestehen. Details ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).



**Q004/Q005/Q006/Q015/Q046/Q062 und bestehende WACC-Datenbankbezüge — erneuter lokaler Jahresabgleich.** Die bereitgestellte `Quellenuebersicht_Technik_CAPEX_WACC_Forschungsarbeit.xlsx` wurde vollständig gelesen, insbesondere „Parameter und Belege“ Zeilen 5–31, 32–37 und 40–42. Projektinterne Übersicht, kein Ersatz für Originalpublikationen: Technik EUR2023, WACC 2021/Publikation 2023, Batterie EUR2025. Lokale Steffen-Datenbank erneut geprüft: 196 DE/ES-Zeilen, Finanzjahre 2000–2020, keine 2023-Reihe. Die vorhandenen Parameterkonsistenz-/Batterieherkunftsprüfungen belegen weiterhin Grenzen der Alternativen. Keine numerische Änderung und keine umetikettierte 2023-WACC-/Batteriequelle. Nutzerwunsch nach belegbarer Harmonisierung berücksichtigt, vollständige Harmonisierung aus vorhandenen Belegen nicht hergestellt. Quellenübersicht samt SHA-256 im 2023-Abnahmebeleg als gelesenes Vergleichsdokument erfasst.





## Verwendung in der Modellerklärung vom 26.10.2026



Die neue Lesefassung [MODELL_VERSTEHEN.md](MODELL_VERSTEHEN.md) beschreibt den tatsächlich gelesenen Programmstand und vorhandene CSVs. Der technische [Nachweis](literatur/materialien/modellerklaerung_20261026/evidence.txt) trennt eigene Rechenprüfungen, vorhandene Solverergebnisse und gespeicherte Validatorberichte. Keine neue wissenschaftliche Annahme oder Kosten-/Datenübernahme.



**Q014 erweitert:** [SciPy 1.17.0, linprog(method="highs")](https://docs.scipy.org/doc/scipy-1.17.0/reference/optimize.linprog-highs.html) und [SciPy 1.17.0, milp](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.optimize.milp.html), geöffnet am 26.10.2026. Geprüft: lineare Zielfunktion, Gleichungs-/Ungleichungsmatrizen, Variablengrenzen, Ganzzahligkeitsbedingungen, Solverstatus, HiGHS-Anbindung und Bedeutung von `mip_rel_gap`. Verwendung: Abschnitt 5 der Modellerklärung zur Übersetzung der H₂-Gleichungen in ein LP/MILP. Konkrete gespeicherte Läufe melden SciPy 1.17.1; die Dokumentationsversion 1.17.0 wird davon getrennt. Kein neuer Solverlauf; kein bestimmter intern ausgewählter LP-Algorithmus behauptet.



**Q036 erweitert:** [Open-Meteo, Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), am 26.10.2026 erneut geöffnet; Abschnitt Hourly Parameter Definition: Temperatur, Druck und Wind als Momentanwerte, Strahlungsfelder als Mittelwert der vorhergehenden Stunde, jeweilige Einheiten. Verwendung: Abschnitt 2 der Modellerklärung erklärt die vorhandene lokale Zeitadaptierung. Die Mittelung der momentanen Felder ist ein bestehender eigener Verarbeitungsschritt. Diese allgemeine Dokumentation beweist nicht nachträglich den fehlenden ursprünglichen ERA5-Abfrageparameter der gelieferten 2023-CSVs; die bereits dokumentierte Grenze bleibt bestehen.



**Q002, Zugangsgrenze:** Direkte Zugriffe auf die registrierte konsolidierte EUR-Lex-Fassung (10.06.2024) und den zugehörigen CELEX-Text am 26.10.2026 ergaben eine JavaScript-/Zugangsprüfung. Deshalb nur vorhandene implementierte S0–S3-Regeln erklärt; keine erneute Prüfung des aktuellen Rechtsstands oder vollständige RFNBO-Zertifizierung behauptet.



**Bestehende Bezüge Q004/Q005/Q006/Q015/Q046/Q062, Q033/Q065 und Q028–Q032:** Aktuelle Codeparameter, lokale Dateien und konkrete gespeicherte Laufwerte für die Erklärung gelesen. Die vorhandene externe Zuordnung und ihre Grenzen werden erhalten; keine erneute vollständige Prüfung sämtlicher Originalpublikationen behauptet. Einzelheiten zum Direct-Pfad und dessen Nachrechnung ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md). Die beiden Abbildungen sind eigene Reproduktionen vorhandener CSV-Ergebnisse mit den bestehenden GUI-Plotfunktionen, keine zusätzliche externe Quelle.





## Eingabebedienung: freie H₂-Jahresliefermenge (02.11.2026)



**Eigene Softwareerweiterung auf ausdrücklichen Nutzerauftrag, keine neue externe

Quelle oder wissenschaftliche Annahme.** Die feste Referenzmenge des jeweiligen

Originalprofils wird für neue Rechnungen durch eine positive, endliche

Nutzerangabe ersetzt. Algorithmus: geprüfte Stunden-Jahressumme, Verhältnis aus

gewünschter und ursprünglicher Menge, proportionale Skalierung mit dem bestehenden

`h2_demand_multiplier`-Pfad. Referenz- und Zielmenge sowie Quellen-/Input-Hashes

werden separat gespeichert. Die bestehenden Quellen für Technik, Kosten,

Finanzierung, Wetter, Preise und Emissionen bleiben maßgeblich; Preis-, Quellen-

und Finanzjahre werden nicht harmonisiert oder umetikettiert.



Belegart: eigene Implementierung und reproduzierbare Softwaretests, keine

empirische Nachfrageprognose. Nachweise: [Methodik](MODELL_UND_METHODIK.md),

[GUI-Abnahme](gui/GUI_JAHRESMENGE_ABNAHME.md),

`tests/test_annual_h2_delivery.py` und `tests/test_annual_h2_gui.py`.

Die beschriebenen Mengen sind Nutzervorgaben/Testwerte, keine Literaturwerte.



## GUI-Korrektur beim Laden der H₂-Jahresmenge (03.11.2026)



Eigene Softwarekorrektur und lokale Regressionstests; keine neue externe Quelle,

wissenschaftliche Annahme oder Neufestlegung numerischer Toleranzen. Die

bestehende Quellenbindung und der native H₂-Nenner der Direct-Nachrechnung

bleiben erhalten. Fehlerursache, Umfang und Nachweise ausschließlich in

[DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md#gui-h₂-nenner-csv-rundungsfehler-behoben-03112026).



## Lesbare gespeicherte Ergebnisfälle (03.11.2026)



Eigene GUI-Darstellung auf Nutzerauftrag; keine neue externe Quelle oder

wissenschaftliche Annahme. Mengenbeschriftungen verwenden die gespeicherten

Nachfrage-/Lieferungsfelder des jeweiligen Falls; historische Lieferung und

neu dokumentierter Bedarf werden ausdrücklich unterschieden. Quellen,

Modellwerte und Jahresrollen bleiben unverändert.

[Darstellung und Softwareprüfung](gui/GUI_JAHRESMENGE_ABNAHME.md#lesbare-mengenangaben-in-der-ergebnisauswahl-03112026).



## Abgleich des Projektstands am 07.11.2026



Eigene Dokumentationsprüfung anhand der lokalen [GUI-Registry](../gui/case_studies.json), ihrer sechs EU-2023-Originalprofile, der [Preis- und Finanzjahre](../input_data/h2_eu_2023_parameter_decision.json) sowie der gespeicherten D0-Aufträge für Hamburg und Huelva. Die Mengen und Szenarien sind durch Auftragspläne, Ergebnisdateien und zugehörige Prüfberichte belegt. [Fallstudie mit lokalen Originalnachweisen](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#d0-november-2026)





## Literaturanalyse zur Forschungslücke, 08.11.2026



**Q066 — Klaas, Ann-Kathrin; Diehl, Michaele; Fadl, Nada; Keutz, Julian; Leibfritz, Tobias; Schäfer, Felix; Wohlleben, David (2025).** *Green hydrogen production under RFNBO criteria – Analyzing the system and business case perspective*. Institute of Energy Economics at the University of Cologne gGmbH (EWI), Oktober 2025. Institutioneller Forschungsbericht; Peer-Review-Status im Dokument nicht ausgewiesen. [Geprüfte lokale Original-PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L001_EWI_2025/QUELLE.pdf), 56 PDF-Seiten, SHA-256 `082f28672f64717290d8b1b9e0a4cbca881a9c7b8795bab83bb37ff654a0d78f`. DOI und eigene Publikations-URL im PDF nicht angegeben. **Verwendung:** Einzelanalyse L001 in [Literaturanalyse zur Forschungslücke](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/LITERATURANALYSE_FORSCHUNGSLUECKE.md), kompakte Quellennotiz mit relevanten Ergebnissen, Abgrenzung zur eigenen Forschungsfrage und laufendem Kurzvergleich; auf Nutzerwunsch am 08.11.2026 gekürzt. Belegt die bereits untersuchten RFNBO-Matching-, Speicher-, Handels- und Lieferprofilvergleiche; dient zur Abgrenzung der geplanten P-S/P-D- und E-S/E-D-Vergleiche. **Geprüft:** Vollständiger PDF-Text einschließlich Verzeichnissen; Tabellen 1–5 und ausgewählte relevante Abbildungen visuell kontrolliert. Wichtige Fundstellen nach aufgedruckter Zählung: S. 7–17 (Systemmodell und CO₂-Obergrenze), S. 24–30 (vier System-Sensitivitäten), S. 31–34 (Projektmethodik und Versuchsplan), S. 35–45 (LCOH, Portfolio und sieben Projekt-Sensitivitätsfälle); gedruckte Seite + 2 = PDF-Seite. Keine Code-/Datenreproduktion, keine neue Parameterübernahme und keine aktuelle Rechtsprüfung. Die Kurzfassung konzentriert sich auf die für den Preis-, Emissions- und Matchingvergleich relevanten Befunde. Die Forschungslückenbewertung gilt gegenüber dieser Quelle, nicht als Neuheitsnachweis für die gesamte Literatur.





## Literaturanalyse: zweite Quelle, 08.11.2026



**Q067 — Ruhnau, Oliver; Schiele, Johanna (2023).** *Flexible green hydrogen: The effect of relaxing simultaneity requirements on project design, economics, and power sector emissions*. Energy Policy 182, Artikel 113763. [DOI](https://doi.org/10.1016/j.enpol.2023.113763), [geprüfte lokale PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L002_Ruhnau_Schiele_2023/QUELLE.pdf), 15 Seiten, SHA-256 `9e6f9ff4f7eeb0d37e4d1c09ac7d78ac14779d3abd30f1fc67c1ae84b4ddfdb6`. **Verwendung:** Eintrag L002 und fortlaufender Vergleich in [Literaturanalyse zur Forschungslücke](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/LITERATURANALYSE_FORSCHUNGSLUECKE.md). Belegt die bestehende Verbindung von H₂-Kostenoptimierung, RFNBO-Zeitkorrelation und Ex-post-Bewertung mit stündlichen marginalen Faktoren; schränkt den möglichen Neuheitsanspruch entsprechend ein. **Geprüft:** Gesamter Text S. 1–15; S. 1, 4, 7 und 10–14 zusätzlich visuell kontrolliert. Fundstellen: S. 3–4, Modell und Gl. 10 zur nachgelagerten Emissionsrechnung einschließlich Stromverkäufen; S. 4 und 7, marginale Faktoren und Einordnung des Jahresmittels; S. 9–11, Preisschock, PV, Matchingausnahmen und Förderung; S. 11–12, monatlich/stündlich rund 109/137 EUR/MWh H₂ im Mittel 2017–2020. Kein systematischer mittelwertgleicher P-S/P-D-Vergleich und keine systematische E-S/E-D-Doppelbewertung im geprüften Text ausgewiesen; der Jahresmittel-Emissionsfaktor wird auf S. 7 als Referenz erwähnt. Marginale Emissionsänderung mit vermiedenen Emissionen aus Verkauf ist nicht mit einer durchschnittsfaktorbasierten reinen Netzbezugsbilanz gleichzusetzen. Keine Modell-/Datenreproduktion, neue Parameterübernahme oder aktuelle Rechtsprüfung. Die gesamte Forschungslücken-Sammlung bleibt auf Wunsch innerhalb des Umfangs der zuvor freigegebenen Kurzfassung.





## Literaturanalyse: dritte Quelle, 08.11.2026



**Q038 erweitert — Zeyen, Elisabeth; Riepin, Iegor; Brown, Tom (2024), Temporal regulation of renewable supply for electrolytic hydrogen.** Bestehende Quellen-ID weiterverwendet, keine Dublette angelegt. [Geprüfte lokale Verlags-PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L003_Zeyen_etal_2024/QUELLE.pdf), Environmental Research Letters 19, 024034, [DOI](https://doi.org/10.1088/1748-9326/ad2239), publiziert 02.02.2024, 12 PDF-Seiten einschließlich vorgeschaltetem Verlagsdeckblatt; Artikel S. 1–11, gedruckte Seite + 1 = PDF-Seite. SHA-256 `5f7eec55aab3e59096fe48c853a8d7a464a53bf5ee40973de5593c9e89f1b354`. **Neue Verwendung:** Eintrag L003 und fortlaufender Vergleich in [Literaturanalyse zur Forschungslücke](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/LITERATURANALYSE_FORSCHUNGSLUECKE.md). **Prüfung am 08.11.2026:** Vollständiger Hauptartikel einschließlich Literaturverzeichnis textlich gelesen; Deckblatt, Titelseite, Methoden S. 3–5, Abb. 1–5 sowie Diskussion/Schlussfolgerung S. 9–10 zusätzlich visuell kontrolliert. Diese Prüfung erweitert den historisch ausdrücklich auf Abstract und Metadaten begrenzten Stand vom 19.10.2026. **Geprüfte Befunde:** Zweistufige Stromsystemoptimierung und jährliche/monatliche/stündliche Mengenkorrelation S. 3–4; endogene stündliche Marktpreise S. 4; fünf H₂-Flexibilitäts-/Speichervarianten und Definition konsequenzieller Emissionen als Systemdifferenz mit/ohne H₂ S. 5; Kosten 11,27 EUR/kg H₂ im deutschen 2025-Basisfall mit stündlicher Deckung ohne H₂-Speicher und ohne Überschussverkauf bei konstanter Nachfrage S. 6, Abb. 3; Stromsystemvergleich S. 6–7 und Abb. 4; Mehrländerergebnisse einschließlich Spanien S. 8, Abb. 5. Keine systematische mittelwertgleiche P-S/P-D- oder E-S/E-D-Doppelbewertung im geprüften Haupttext ausgewiesen. Das separat erwähnte Supplement und die dort referenzierten weiteren Sensitivitätsdetails wurden nicht geprüft; keine Vollständigkeit für sämtliche Zusatzanalysen behauptet. Keine Reproduktion des Codes oder der Ergebnisse, neue Eingangsparameter oder aktuelle Rechtsprüfung. Systemweite konsequenzielle Emissionen sind von einer faktorbezogenen Bewertung des physischen Netzbezugs getrennt zu behandeln. Der Länderwechsel allein wird nicht als neue Forschungslücke gewertet.





## Literaturanalyse: vierte Quelle, 08.11.2026



**Q068 — Casas Ferrús, M. Nieves; Ruhnau, Oliver; Madlener, Reinhard (2024).** *Portfolio effects in green hydrogen production under temporal matching requirements*. Energy Strategy Reviews 56, Artikel 101580. [DOI](https://doi.org/10.1016/j.esr.2024.101580), [geprüfte lokale PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L004_Casas_Ferrus_etal_2024/QUELLE.pdf), 10 Seiten; PDF- und gedruckte Seitenzählung stimmen überein. SHA-256 `5389a726e8343625d8a0532b7794a47d8e518fe049a27247545eab7b3cfa34b9`. Originale quantitative Modellstudie, kein Literaturreview trotz Zeitschriften-/Dateiname. **Verwendung:** Eintrag L004 und Vergleich in [Literaturanalyse zur Forschungslücke](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/LITERATURANALYSE_FORSCHUNGSLUECKE.md). Relevant für die Vergleichbarkeit einzelner Standortprofile mit räumlich aggregierten Erzeugungsprofilen unter zeitlichem RFNBO-Matching. **Geprüft:** Gesamter PDF-Text S. 1–10 einschließlich Literaturverzeichnis; S. 1, 3–6 und 8–10 zusätzlich visuell kontrolliert. S. 3–4: lineare Auslegungs-/Betriebsoptimierung, jährliche/stündliche Matchingbedingungen Gl. 10–11, historische deutsche Day-Ahead-Preise 2019 und synthetische Erzeugungsprofile desselben Wetterjahres. S. 5–8: räumliche Portfolioeffekte bei zwei Standorten im Mittel 8 % für Wind, 6 % für PV und 3,3 % für Wind/PV; Bezugsgröße ist der mittlere LCOH getrennt betriebener Einheiten, keine monatlich/stündliche Kostendifferenz. S. 8–10: nationale Profilaggregation kann Matchingkosten einzelner Standorte unterschätzen; nationaler Windfall 20,6 % als abgeschätzte Obergrenze bei vernachlässigten internen Netzgebühren, nicht als allgemeiner Standortvorteil übernommen. S. 9 stellt ausdrücklich klar, dass Emissionen nicht quantifiziert werden. Keine systematischen mittelwertgleichen P-S/P-D- oder E-S/E-D-Vergleiche im geprüften Text ausgewiesen. Separates Zusatzmaterial, Modellcode und Originaldaten wurden nicht reproduziert oder vollständig geprüft. Keine Parameter-, Systemgrenzen- oder Rechtsänderung.





## Literaturanalyse: fünfte Quelle und Übersicht mit relevanten Daten, 08.11.2026



**Q069 — Besseau, Romain; Scarlat, Nicolae; Buffi, Marco; Hurtig, Oliver; Dolci, Francesco; Arrigoni, Alessandro (2026).** *Hydrogen production from grid electricity in Europe: A temporal analysis combining economic and climate dimensions*. Energy Conversion and Management: X 31, Artikel 101922. [DOI](https://doi.org/10.1016/j.ecmx.2026.101922), [geprüfte lokale PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L005_Besseau_etal_2026/QUELLE.pdf), 20 Seiten einschließlich Anhängen A–E und Literaturverzeichnis; PDF- und gedruckte Seitenzählung stimmen überein. SHA-256 `b798a4bedfac86ac5bd607033a3527b978962469a567934be1843a8dfe851192`. **Verwendung:** Eintrag L005, Methodenübersicht und vorläufige Forschungslückenbewertung in [Literatursammlung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/LITERATURANALYSE_FORSCHUNGSLUECKE.md). Belegt die bereits vorhandene gemeinsame Analyse historischer Stundenpreise und stündlicher Verbrauchsmixemissionen einschließlich Deutschland/Spanien. **Geprüft:** Gesamter PDF-Text S. 1–20; S. 1, 4–5, 8–9, 11–13 und 15–16 zusätzlich visuell kontrolliert, insbesondere Tab. 2 und Abb. 3–4 sowie 7–9. Fundstellen: S. 2–5 feste 10-MW-PEM-Größe, Stundenrangfolge nach Preis oder THG, jährliche Produktion als Funktion des Lastfaktors, Stromkosten einschließlich Netzabgaben; S. 5 Faktoren aus EcoDynElec_xr für den Verbrauchsmix einschließlich Importen, Vorketten und Verbrennung, ohne Anlageninfrastruktur; S. 7–9 Spanien rund 6,85 EUR/kg beziehungsweise 4,45 EUR/kg ohne angesetzte Netzsteuern, Deutschland über 12 EUR/kg unter den angenommenen Abgaben; S. 8–11 wirtschaftliches gegenüber THG-Vermeidungskostenoptimum; S. 11–13 Diskontierung 0–10 % und CAPEX 1500/2000/2500/3000 EUR/kW; S. 14 Bilanzgrenzen und Gültigkeit als historische Momentaufnahme. Die Hauptkosten sind nicht levelisiert, Investitionskosten aber enthalten; keine Gleichsetzung mit Finanzierungskosten einschließenden LCOH. Rechtlicher Kontext S. 15, jedoch kein berechneter S1-/S2-EE-Mengenvergleich. Kein systematischer mittelwertgleicher P-S/P-D-Vergleich und keine systematische E-S/E-D-Neubewertung identischer Netzbezugspläne im geprüften Text ausgewiesen. Keine Reproduktion von Code oder Datensätzen, keine Übernahme als aktive Modellparameter und keine aktuelle Rechtsprüfung.



**Fortführung Q066/Q067/Q038/Q068:** Wichtige bereits geprüfte Methoden, Bezugsfälle, Zahlen und Sensitivitäten wurden wieder in eigenständigen Kurzprofilen zusammengeführt. Die zuvor verwendete starre Gesamtlängengrenze wird ab diesem Stand nicht fortgeführt; maßgeblich sind relevante Daten und eine übersichtliche, verdichtete Darstellung. Frühere Prüfstände bleiben historisch nachvollziehbar. Die Forschungslückenbewertung ist vorläufig; ein abschließender Gesamtvergleich wurde nicht als abgeschlossen erklärt.



## 09.11.2026 — Auswertung aller 15 lokalen PDFs im Quellenbewertungsordner



**Umfang und Ablage:** Alle 15 vorgefundenen PDFs wurden anhand der einschlägigen Methoden-, Ergebnis- und Einschränkungsabschnitte ausgewertet. Die [gemeinsame Literatursammlung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/LITERATURANALYSE_FORSCHUNGSLUECKE.md) bleibt als Überblick bestehen. Je Quelle enthält ein Unterordner eine bytegleiche Kopie als `QUELLE.pdf` und eine etwa einseitige `AUSWERTUNG.md`; ursprünglicher Dateiname, PDF-Umfang und SHA-256 stehen in der Einzelauswertung. Originale bleiben im Hauptordner erhalten, Kopien werden nicht als zusätzliche Quellen gezählt. Die bisherigen L001–L005 und Quellen-IDs bleiben erhalten. Aktuelle lokale PDF-Verweise dieses Registers wurden auf die neue Ablage angepasst; die früheren Prüfvermerke bleiben historische Angaben ihres jeweiligen Datums.



**Erneut berücksichtigt: Q066 / L001, Q067 / L002, Q038 / L003, Q068 / L004 und Q069 / L005.** Dateifassungen anhand der Prüfsummen abgeglichen; die fünf bisherigen Auswertungen sind in der vollständigen Sammlung enthalten und liegen zusätzlich einzeln vor. Frühere Bewertungen des Prüfstands werden nicht rückwirkend erweitert. Alle neuen Fundstellen in Sammlung/Einzelauswertungen verwenden PDF-Seiten ab Dateiseite 1. Externe Supplements, Datenablagen und Software wurden nicht reproduziert. Die Auswertungen ändern keine Modellannahmen, Eingabedaten, GUI oder Ergebnisse.



**Q039 ergänzt / L014 — Ricks, W.; Xu, Q.; Jenkins, J. D. (2023).** Der am 19.10.2026 dokumentierte Abstract-Prüfstand wird durch die lokale Haupttextprüfung erweitert. [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L014_Ricks_etal_2023/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L014_Ricks_etal_2023/AUSWERTUNG.md), 15 PDF-Seiten einschließlich Verlagsdeckblatt. **Geprüft:** Methoden und Szenarien PDF-S. 3–6, Ergebnisse/Diskussion S. 6–13, zentrale Tabellen/Abbildungen visuell. GenX für westliche USA 2030, sechs Zonen und 18 repräsentative Wochen; exogene Elektrolyseleistung 1/5 GW. Attributionale Stundenbilanz und konsequenzielle Systemdifferenz sind getrennt. Der berichtete Mehrpreis stündlichen Matchings von im Allgemeinen 0–1 USD/kg ist ein bedingter US-Modellbefund, kein EU-Kostenparameter. Zusätzlichkeit und Lieferbarkeit beeinflussen die Systemwirkung; stündliche Deckung garantiert keine zusätzliche Systememission von null. Separates Supplement nicht geprüft/reproduziert. Frühere Angaben bleiben als Historie erhalten; kein neuer doppelter Q-Eintrag.



**Q043 ergänzt / L012 — Giovanniello, M. A.; Mallapragada, D. S. (2026).** Lokaler Verlagsartikel *Emissions and Cost Trade-Offs of Time-Matched Clean Electricity Procurement under Interannual Weather Variability: A Case Study of Hydrogen Production*, Environmental Science & Technology 60, 19854–19865, [DOI](https://doi.org/10.1021/acs.est.6c00988). [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L012_Giovanniello_Mallapragada_2026/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L012_Giovanniello_Mallapragada_2026/AUSWERTUNG.md), 12 PDF-Seiten. **Geprüft:** Hauptmethodik, Wetterstichprobe und Kosten-/Emissions-/Robustheitsergebnisse PDF-S. 3–10; zentrale Ergebnisse visuell kontrolliert. DOLPHYN-LP mit neun Auslegungs- und zehn zusätzlichen Wetterfällen für Texas. Stundenmatching-Aufschlag deterministisch 0,68–1,18 USD/kg, stochastisch 1,29 USD/kg; begrenzte Aussagekraft einer Einjahresauslegung. Emissionen sind Systemdifferenzen von Verbrennungs-CO₂, keine vollständige LCA. Kein separater Monats- oder mittelwertgleicher Preisvergleich ausgewiesen. Supporting Information und Code nicht reproduziert. Erweitert den früheren Abstract-/Metadaten-Prüfstand, zählt dieselbe Publikation weiterhin nur einmal.



### Neue Quellen Q070–Q077



**Q070 / L006 — Schlund, David; Theile, Philipp (2022).** *Simultaneity of green energy and hydrogen production: Analysing the dispatch of a grid-connected electrolyser*. Energy Policy 166, 113008. [DOI](https://doi.org/10.1016/j.enpol.2022.113008), [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L006_Schlund_Theile_2022/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L006_Schlund_Theile_2022/AUSWERTUNG.md). Beitragstyp: quantitativer Zeitschriftenartikel, 15 PDF-Seiten. **Verwendung:** Literatursammlung, insbesondere Korrektur einer pauschalen Forschungslücke „statische/dynamische Emissionen nach wirtschaftlicher Optimierung“. **Geprüft:** Methoden PDF-S. 2–4, Ergebnisse/Sensitivitäten S. 4–10 und Anhang A; Tab. 3 und Emissionsdiagramme visuell. Viertelstunden-MILP für feste Elektrolyseleistung mit 1.000 synthetischen Wind-/Preisjahren; kurzfristiger Deckungsbeitrag, keine vollständige LCOH-Auslegungsoptimierung. Konstanter Jahresfaktor 408 g CO₂/kWh und zeitvariable marginale Faktoren bewerten die wirtschaftlichen Fahrpläne. Zeitauflösung und Durchschnitts-/Marginalkonzept ändern sich zugleich. Kein eigener monatlicher RFNBO-Fall oder mittelwertgleicher konstant/stündlich-Preisversuch ausgewiesen. Keine Modellreproduktion.



**Q071 / L007 — Linsel, Oliver; Bertsch, Valentin (2026).** *Effects of the delegated act on renewable fuels of non-biological origin on production costs and distribution of hydrogen production capacities across Europe*. Energy Policy 212, 115178. [DOI](https://doi.org/10.1016/j.enpol.2026.115178), [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L007_Linsel_Bertsch_2026/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L007_Linsel_Bertsch_2026/AUSWERTUNG.md). Beitragstyp: quantitativer Zeitschriftenartikel, 16 PDF-Seiten. **Verwendung:** europäische Systemperspektive, Netzkopplung/Flexibilität, RFNBO-Bezugswege und Kostenbegriffe. **Geprüft:** Hauptmethodik und Resultate PDF-S. 2–12, Abb. 8–9 gezielt visuell. StEAM für 2030 mit acht repräsentativen Wochen, kombinierter Fall sieben; die abweichende Zeitaggregation begrenzt den Vergleich. Gegenüber erneuerbarem Basisfall Gesamtsystemkosten +12,97 % Insel, +1,37 % defossilisiertes Netz, +6,64 % Zusätzlichkeit/Korrelation, +3,07 % Kombination. Keine konkreten PPAs, vereinfachte geografische Korrelation, kein Redispatch; Grenzkosten keine Projekt-LCOH. Keine historische statische/stündliche Projektbilanz und kein eigenständiger Monatsvergleich ausgewiesen. Externe Modelldaten nicht reproduziert.



**Q072 / L008 — Radek, Julian; Breder, Marco Sebastian; Weber, Christoph (2026).** *Hydrogen in the European power sector – A case study on the impacts of regulatory frameworks for green hydrogen*. Energy Policy 213, 115200. [DOI](https://doi.org/10.1016/j.enpol.2026.115200), [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L008_Radek_etal_2026/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L008_Radek_etal_2026/AUSWERTUNG.md). Beitragstyp: quantitativer Zeitschriftenartikel, 31 PDF-Seiten. **Verwendung:** DA-Systemwirkungen, Importabhängigkeit, Trennung von Projektkosten und endogenen Grenzkosten. **Geprüft:** Methoden/Szenarien PDF-S. 4–9, Resultate und Grenzen S. 8–17; zentrale Tabellen/Karten und grafische Anhänge gezielt visuell. E2M2s-Pfad 2025–2045, aggregierte Zeitsegmente und jährliche H₂-Bilanz bei nicht begrenzender Speicherung. Systemkostenaufschläge 0,22–0,68 % in den Tabellenfällen 2030/2035. Importquoten 20/50/80 % gemäß Tab. 4; abweichende High-Import-Angabe im Fließtext gekennzeichnet. Kein eigenständiger Monats-/Stunden- oder mittelwertgleicher Preisvergleich. Externe Daten nicht reproduziert.



**Q073 / L009 — Langer, Lissy; Bjørn, Anders; Hobbs, Benjamin F.; Brander, Matthew; Bramstoft, Rasmus (2026).** *Renewable hydrogen: The system-wide impact of PPAs and additionality requirements for selected European countries*. Energy Policy 215, 115295. [DOI](https://doi.org/10.1016/j.enpol.2026.115295), [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L009_Langer_etal_2026/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L009_Langer_etal_2026/AUSWERTUNG.md). Beitragstyp: quantitativer Zeitschriftenartikel, 22 PDF-Seiten. **Verwendung:** DE/ES, Zusätzlichkeitsdefinition, PPA-/Zertifikatsvergleich und sektorübergreifende Emissionsgrenzen. **Geprüft:** Methoden PDF-S. 3–7, Ergebnisse/Sensitivitäten/Diskussion S. 7–14; zentrale Emissions-/Kostenabbildungen visuell. Balmorel 2030, sieben Länder, jede dritte Stunde; konstante H₂-Lieferung, jährlich/stündlich und neue/bestehende EE. Zusätzliche Systemkosten gegenüber ohne zusätzliche H₂-Nachfrage 1,3–2 EUR/kg; keine Projekt-LCOH. Modelliert Verbrennungsänderungen in Strom, Wärme und Nachbarländern, ohne vollständige Vorketten. Kein Monatsvergleich oder mittelwertgleicher Preisversuch ausgewiesen. Externe Modellablage nicht reproduziert.



**Q074 / L010 — Wang, Zilong (2024).** *Identifying green hydrogen produced by grid electricity*. International Journal of Hydrogen Energy 81, 654–674. [DOI](https://doi.org/10.1016/j.ijhydene.2024.07.214), [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L010_Wang_2024/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L010_Wang_2024/AUSWERTUNG.md). Beitragstyp: quantitativer Zeitschriftenartikel, 21 PDF-Seiten. **Verwendung:** Datenjahr 2023, Gebotszonendefinition und Niedrigpreisausnahme. **Geprüft:** Definitionen/Klassifikation PDF-S. 3–10, Potenzialergebnisse und Grenzen S. 10–16; ausgewählte Darstellungen visuell, Datenanhänge gezielt gesichtet. 2022-Netzindikatoren und 2023-Preisstunden in 14 Gebotszonen einschließlich DE-LU, ohne Spanien. „Annual local capacity“ bedeutet verfügbare Stunden, keine Leistung/H₂-Menge. Berichteter Preis-/Stunden-Zusammenhang −0,99 ist kein isolierter Kausaleffekt. Keine Anlagenoptimierung, LCOH-Rechnung oder dynamische H₂-Produktbilanz. Rechtsauslegung nur als Artikelinhalt erfasst, kein eigener Zertifizierungsnachweis.



**Q075 / L011 — Analyseanhang (Dateizuordnung Hydrogen Europe, 2026).** *Appendix 2: Analysis of the impact of temporal correlation on RFNBO hydrogen costs and emissions*. Der ursprüngliche Dateiname ordnet das Dokument Hydrogen Europe zu und enthält 14.02.2026; eine eindeutige Autoren-/Herausgeberzeile sowie DOI fehlen im PDF. Keine persönliche Autorschaft aus Dateimetadaten abgeleitet. [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L011_Hydrogen_Europe_Appendix_2026/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L011_Hydrogen_Europe_Appendix_2026/AUSWERTUNG.md), 47 PDF-Seiten. Beitragstyp: Analyseanhang, kein ausgewiesener Peer-Review-Nachweis. **Geprüft:** Haupttext PDF-S. 2–20, Schrittmethodik S. 21–27 und Länderzusammenfassungen S. 31–41; zentrale Kosten-/Emissionsgrafiken und ausgewählte Detaildarstellungen visuell. Excel-Schrittmodell DE/PL/ES 2024 mit festen Kapazitäten, monatlich/stündlich, Handelsgutschriften. Ein THG-Grenzwert beeinflusst zusätzliche Netzstromnutzung. Marginale statt stündlicher durchschnittlicher Faktoren kehren die Emissionsrangfolge im Flexible-LOW-Fall um; pauschale Aussagen und interne Kostendifferenz-Widersprüche gekennzeichnet. Keine vollständige negative Produktbilanz aus negativen Handelsbilanzen abgeleitet. Excel-Datei nicht vorhanden/reproduziert.



**Q076 / L013 — FfE (2026).** *Additional Costs of Green Hydrogen from RFNBO Electricity Criteria. Discussion Paper from the Cooperation Forum Electrolysis*. Veröffentlicht 19.06.2026. Projektleitung David Ruprecht und Simon Pichlmaier; weiterer Beitrag Tapio Schmidt-Achert. [DOI](https://doi.org/10.34805/ffe-18-26), [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L013_FfE_2026/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L013_FfE_2026/AUSWERTUNG.md), 18 PDF-Seiten. Beitragstyp: institutionelles Diskussionspapier, kein ausgewiesener Peer-Review-Nachweis. **Verwendung:** regulierungsbedingte Kostenmechanismen und Referenzfallwahl. **Geprüft:** Impressum PDF-S. 2, Modell-/Kostenanalyse S. 7–11, Unternehmens-/Positionsabschnitte S. 12–16; Abb. 4–5 visuell. HyPTraDE optimiert NUTS-3-Projekte stündlich für 2030. Korrelation: +0,21 bis +2,11 EUR/kg beziehungsweise 5–18 % gegenüber On-grid ohne Matching. Zusätzlichkeit über Off-grid-PPA/Capture-Werte versus LCOE angenähert; Aufschläge dürfen nicht addiert werden. Unternehmensschätzungen sind getrennt von Modellresultaten zu behandeln. Keine eigene dynamische H₂-Emissionsbilanz ausgewiesen; externe Modellbasis nicht reproduziert.



**Q077 / L015 — Nicht eindeutig zugeordnete Stellungnahme (2025).** *The Case for Hourly Temporal Correlation for RFNBO Hydrogen in Europe*, Juli 2025. Keine eindeutige Autoren-/Institutionszeile, Zeitschrift oder DOI im PDF. [PDF](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L015_Stellungnahme_2025/QUELLE.pdf), [Einzelauswertung](2023%20Wetter_Netz_Emmissionen/Quellenbewertung/L015_Stellungnahme_2025/AUSWERTUNG.md), vier PDF-Seiten. Beitragstyp: quantitative Kurzstellungnahme mit politischer Empfehlung, kein ausgewiesener Peer-Review-Nachweis. **Geprüft:** Alle vier Seiten und Tabellen/Diagramme visuell. DE-LU/NL mit Datenbezug 2024; Observatory-LCOH-Rechner, Kapitalkosten 6 %, 25 Jahre, 2.310 EUR/kW. Monats-/Stundenvergleich mit durchschnittlichem oder marginalem Netzfaktor, aber ohne vollständige Dispatch-/Faktorzeitdokumentation. Kosten-/Auslastungstabellen sowie Quellenwidersprüche bei Auslastungsbehauptung und Grenzwerteinheit dokumentiert. Kein vollständiges Optimierungsmodell und kein aus den Tabellen abgeleiteter eigener Rechts-/Zertifizierungsnachweis.



**Wissenschaftliche Einordnung der Gesamtsammlung:** Die allgemeine Kombination wirtschaftlicher H₂-Optimierung, zeitlichem Matching und zeitvariabler Emissionsbewertung ist bereits mehrfach vorhanden. Q070 belegt ausdrücklich auch die nachgelagerte Bewertung mit Jahresdurchschnitt und zeitvariablen marginalen Faktoren. Nicht als eigenständiger Vergleich ausgewiesen ist in den geprüften PDFs ein konstant/stündlich-Preisversuch mit ausdrücklich gleichem Jahresmittel. Diese Feststellung ist auf die vorliegenden Dateien und den dokumentierten Prüfumfang begrenzt; sie begründet keinen weltweiten Neuheitsnachweis.

## 09.11.2026 — Quellenverwendung im Zwischenvortrag für den 10.11.2026

**Verwendung:** Präsentation „Grüne Wasserstoffproduktion - Methodik und Stand der Arbeit“, Live-Artefakt, zehn Vortragsfolien und drei Anhangfolien mit Sprechernotizen. Folie 4 erläutert die strukturierte Auswertung der 15 vorliegenden PDFs; sie behauptet keine vollständige systematische Datenbankrecherche. Folie 5 verwendet **Q038** (Zeyen et al., PDF-S. 4–9: Matching/Speicher und Stromsystemwirkung), **Q067** (Ruhnau/Schiele, PDF-S. 3–5 und 7–11: Auslegung und nachgelagerte marginale Bewertung), **Q070** (Schlund/Theile, PDF-S. 3–4 und 8–9: Jahresfaktor versus zeitvariable marginale Faktoren) und **Q069** (Besseau et al., PDF-S. 2–5 und 7–9: feste 10-MW-Anlage, zeitliche DE/ES-Kosten-/Emissionsanalyse). Vollständige bibliografische Angaben und Fundstellen stehen zusätzlich in den Notizen der jeweiligen Folie.

Folie 6 begrenzt den möglichen Beitrag ausdrücklich auf die in der Sammlung nicht als identischer Versuchsblock dokumentierte Kombination; kein weltweiter Neuheitsnachweis. Die Literaturliste auf Folien 12–13 erfasst dieselben 15 Quellen mit den bestehenden IDs Q038/Q039/Q043/Q066–Q077, ohne neue Dubletten. Die eigene Mindmap und die Projektunterlagen dienen als interne Methoden-/Statusnachweise. Geplanter Preis-/Faktorenvergleich, vorhandene Basisfälle und fremde Literaturergebnisse bleiben getrennt. Keine neuen wissenschaftlichen Eingangsannahmen, Jahresrechnungen oder aktuellen Rechtsprüfungen durch die Vortragserstellung. Die bisherigen Einzelauswertungen und Original-PDFs bleiben unverändert.


## 09.11.2026 — Methodische Überarbeitung des Zwischenvortrags, Fassung v2

**Verwendung:** PowerPoint „Grüne Wasserstoffproduktion – Methodik der Forschungsarbeit“, zwölf Hauptfolien und vier ausgeblendete Anhangfolien. Die lokale PowerPoint-Datei heißt `Gruene_Wasserstoffproduktion_Methodik_2026-11-10_v2.pptx`. Das oben genannte Live-Artefakt wurde von Zustand 3 (erste Fassung) auf Zustand 5 (methodische Fassung) überarbeitet. Die separate erste PowerPoint-Datei bleibt erhalten.

**Literatur und Fundstellen:** Folie 3 ordnet die Methodik anhand von Q067 (Ruhnau/Schiele, PDF-S. 3–5 und 7–11: gemeinsame Auslegung und Betrieb, nachgelagerte marginale Bewertung), Q038 (Zeyen et al., PDF-S. 4–9: Matching und Flexibilität im Stromsystemmodell), Q070 (Schlund/Theile, PDF-S. 3–4 und 8–9: Jahresfaktor und variable marginale Faktoren, abweichendes Faktorkonzept) und Q069 (Besseau et al., PDF-S. 2–5 und 7–9: zeitliche Kosten-/Emissionsanalyse bei fester Elektrolyseurleistung) ein. Die strukturierte Auswertung bleibt auf 15 vorliegende PDFs begrenzt. Anhangfolien 15–16 führen dieselben Quellen Q038/Q039/Q043/Q066–Q077 auf. Keine neue externe Quelle und keine Dublette.

**Daten und Modellbezug:** Folie 5 verwendet die bestehenden Einträge zu Open-Meteo, SMARD Q033, Ember Q065 und Electricity Maps gemäß `input_data/h2_eu_2023_sources.json`, `h2_eu_case_studies_2023_dynamic.json`, `h2_eu_2023_emission_review.json` und `h2_eu_2023_parameter_decision.json`. Wetterzuordnung, fehlende ursprüngliche Abfrage-/Abrufmetadaten, nationale Faktorgrenzen, negative Preise, UTC/lokale Monatszuordnung, 24 geschätzte deutsche Faktorstunden und unterschiedliche Kosten-/Finanzierungsjahre bleiben in den Notizen kenntlich. Keine erneute externe Prüfung der Datenanbieter oder aktuelle Rechtsprüfung.

Folien 4 und 6–8 erläutern Systemgrenze, gemeinsame Kapazitäts-/Betriebsoptimierung, annualisierte Kosten und LCOH, physische Bilanzen, H₂-Speicherrand sowie getrennte physische Nutzung und EE-Mengenanrechnung in S1/S2. Grundlage sind `MODELL_UND_METHODIK.md`, `opt_hydrogen_functions.py` und `h2_battery.py`. LP ohne beziehungsweise MILP mit konfigurierter Batterie werden unterschieden. Die Matchingbedingungen sind kein vollständiger Zertifizierungsnachweis. Anhang 13 präzisiert G, U, R und Abregelung; Anhang 14 gibt die eigene Mindmap unverändert wieder.

**Geplanter Vergleich und Aussagegrenzen:** Folien 9–10 beschreiben zwölf geplante Kostenoptimierungen (zwei Standorte, zwei Preisvarianten bei identischem arithmetischem Jahresmittel, drei Regeln) und 24 anschließende Emissionsbewertungen derselben Fahrpläne. Die Definition des Jahresfaktors bleibt vor Umsetzung festzulegen. Ein Vergleich unterschiedlicher Jahres-/Stundenquellen darf nicht als reiner Zeiteffekt interpretiert werden. Direct-Bewertung, marginale Systemwirkung und vollständige H₂-LCA bleiben unterschieden. Folien 11–12 trennen unabhängige Nachrechnung und Einzelparametersensitivitäten von empirischer Validität sowie vorhandene Basisrechnungen vom geplanten Versuchsblock. Keine neuen wissenschaftlichen Eingangsannahmen, Sensitivitätsbereiche oder Jahresrechnungen durch die Folienüberarbeitung.


## 09.11.2026 — Forschungsstrategie im Zwischenvortrag, Fassung v3

**Verwendung:** PowerPoint „Grüne Wasserstoffproduktion – Wissenschaftliches Vorgehen und geplanter Beitrag“, elf Hauptfolien und drei ausgeblendete Anhangfolien, mit Sprechernotizen und Rückfragen. Die lokale PowerPoint-Datei heißt `Gruene_Wasserstoffproduktion_Forschungsweg_2026-11-10_v3.pptx`. Das bestehende Live-Artefakt steht nun in Zustand 7. Die bisherigen PowerPoint-Dateien bleiben erhalten. Der Nutzer hat die im Gespräch geschärfte Forschungsstrategie ausdrücklich zur Präsentation freigegeben.

Folie 3 unterscheidet die abgeschlossene strukturierte Auswertung der 15 bereitgestellten PDFs von einer noch geplanten, dokumentierten ergänzenden Recherche. Folie 4 verwendet Q067 (Ruhnau/Schiele, PDF-S. 3–5 und 7–11), Q038 (Zeyen et al., PDF-S. 4–9), Q070 (Schlund/Theile, PDF-S. 3–4 und 8–9) und Q069 (Besseau et al., PDF-S. 2–5 und 7–9) zur methodischen Einordnung. Die wesentlichen Unterschiede bei Auslegungsoptimierung, Systemwirkung, Exportgutschriften und Faktorkonzept sind benannt. Vollständige Belege stehen in den Foliennotizen. Folie 5 begrenzt die vorläufige Abgrenzung auf den geprüften Quellenkorpus. Keine Behauptung einer weltweit neuen Kombination.

Folien 6–10 erläutern prüfbare Untersuchungsfragen, kontrollierte Vergleiche, die geplante Wechselwirkungsanalyse zwischen Preisabbildung und Korrelationsregel, erklärende Auswertung der Stundenprofile und die Prüfung der Aussagekraft. Der angestrebte Beitrag ist ausdrücklich geplant und ergebnisoffen. Preis- und Emissionseinflüsse bleiben getrennt. Die Definition des Jahresfaktors und die vergleichbare Bilanzgrenze sind vor Umsetzung festzulegen. Keine neue wissenschaftliche Eingangsannahme, kein gewählter Sensitivitätsbereich und keine neue Modellrechnung. Folie 11 trennt vorhandenen Stand und nächste Schritte. Grundlage sind die bestehende Literatursammlung, der Forschungsarbeitsplan und die dokumentierte Projektmethodik.

Anhang 12 gibt die eigene Mindmap unverändert wieder. Anhang 13–14 führt alle 15 bestehenden Quellen Q038/Q039/Q043/Q066–Q077 auf. Keine neuen externen Quellen oder Dubletten. Keine neue Rechercheausführung oder aktuelle Rechtsprüfung durch diese Präsentationsüberarbeitung.


## 10.11.2026 – Flussdiagramm zur wissenschaftlichen Methodik

Die einseitige Darstellung `Methodik_Leitfaden.pdf` und die inhaltsgleiche PNG-Grafik liegen im OneDrive-Arbeitsordner `Forschungsarbeit`. Sie greifen die eigene Mindmap vom 07.11.2026 und die gemeinsame Auswertung der 15 Quellen vom 09.11.2026 auf. Schritte 1–4 zeigen die Erfassung mit Seitenbelegen, die Vergleichsmatrix für Preise, Emissionsfaktoren und Zeitkorrelation, die vorläufige Abgrenzung im geprüften Korpus und die geplante dokumentierte Nachsuche.

In Schritt 3 belegt **Q067** (Ruhnau und Schiele 2023, PDF-S. 3–5) die Verwendung historischer Stundenpreise in der Projektoptimierung. **Q070** (Schlund und Theile 2022, PDF-S. 3–4 und 8–9) belegt den Jahresdurchschnitt und zeitvariable marginale Faktoren in der Betriebsbewertung. **Q038** (Zeyen, Riepin und Brown 2024, PDF-S. 4–9) belegt den Vergleich monatlicher und stündlicher Zuordnung im Stromsystem. Die drei Einzelbelege sind in Schritt 3 als Beispiele ausgewiesen. Die vorläufige Abgrenzung und die zwei konkreten Untersuchungsfragen stammen aus dem Vergleich aller 15 Quellen (L001–L015, Abschnitte 1 und 3 der gemeinsamen Sammlung). Die betreffenden Passagen wurden in den lokalen Original-PDFs abgeglichen. Schritte 5–7 stellen den vereinbarten Untersuchungsplan für Hamburg und Huelva 2023 mit S0–S2, mittelwertgleichem Preisvergleich, nachgelagerter Bewertung desselben Netzbezugs und Einzelparametersensitivitäten dar. Die Definition des Jahresfaktors und die Prüfung vergleichbarer Daten- und Bilanzgrenzen sind als Arbeitsschritte gekennzeichnet.


## Phase A: Flächenquellen, geprüft 12.–13.11.2026

Alle nachfolgenden Quellen dienen der Entscheidungsvorlage in `fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md`, Abschnitt „Phase A“. Keine daraus abgeleiteten Standortbudgets wurden freigegeben oder aktiviert. Geprüft sind die genannten Fundstellen; keine vollständige GIS-Potenzialanalyse.

| ID | Quelle und genaue Fundstelle | Verwendung und Prüfgrenze |
|---|---|---|
| Q078 | Tilia GmbH (2021), *Machbarkeitsstudie zur Konversion des Heizkraftwerkes Hamburg Moorburg*, Datenstand 09.07.2021, Bearbeitungsstand 17.12.2021, §2.4.3–2.4.4, Abb. 2.6, gedruckte S. 21–24; [amtliches PDF](https://daten.transparenz.hamburg.de/Dataport.HmbTG.ZS.Webservice.GetRessource100/GetRessource100.svc/609f2618-4ceb-4e4a-8972-304631277295/Upload__20220113_Machbarkeitsstudie_Moorburg.pdf). | Historisches Freiräumungspotenzial und räumliche Teilgrundstücke. Text/Tabelle geprüft; keine heutige Flächenverfügbarkeit. |
| Q079 | Hamburg, BSW, *Windenergiegebiete in Hamburg*, Verfahren F02/23, Abschnitte „Vorgesehener Planinhalt“, „Grenze des Plangebietes“, „Bisherige Verfahrensschritte“; [Verfahrensseite](https://www.hamburg.de/politik-und-verwaltung/behoerden/behoerde-fuer-stadtentwicklung-und-wohnen/themen/stadtentwicklung/bauleitplanung/flaechennutzungsplan/f02-23-windenergiegebiete-hamburg-953408). | Verfahrensbeschreibung geprüft: 19 Änderungsbereiche, ca. 764 ha hamburgweit, Beteiligung 2024. Keine Moorburger Grundstückszusage, kein abgeschlossener Genehmigungsnachweis. |
| Q080 | HGV Hamburg (01.12.2025), *Startschuss für die Wasserstoff-Zukunft: Grundsteinlegung für 100-MW-Elektrolyseur in Moorburg*, Einleitung; [Mitteilung](https://hgv.hamburg.de/aktuelles/startschuss-fuer-die-wasserstoff-zukunft-grundsteinlegung-fuer-100-mw-elektrolyseur-in-moorburg). | Geprüfter Hinweis auf konkurrierende bauliche Nutzung des Kraftwerksstandorts. Keine Vermessung der verbleibenden Fläche. |
| Q081 | BOE-A-2009-3898, Resolución de 16 de febrero de 2009, §1 „Descripción del proyecto“ und §2 „Elementos ambientales significativos del entorno“; [Primärtext](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2009-3898). | Historische Raffinerie-Gesamtfläche ca. 240 ha und benannte Schutzgebiete im Umfeld. Geprüft; keine heutige PV-/Windfreifläche und keine aktuelle pauschale Verbotskarte. |
| Q082 | CEPSA, *Declaración Medioambiental 2015 – Refinería La Rábida*, §1.2 „Emplazamiento“, gedruckte S. 6–7; [Betreiber-PDF](https://www.moeveglobal.com/stfls/CepsaCom/Coorp_Comp/Medio%20Ambiente_Seguridad_Calidad/Ficheros/DMA-Refineria-LaRabida.pdf). | Text und eingebettete Lageplanbeschreibung geprüft: Gesamtareal 270 ha. Andere Zeit-/Abgrenzungsbasis als Q081; nicht mitteln, keine freie Fläche ableiten. |
| Q083 | Junta de Andalucía, Resolución de 11 de junio de 2025, BOJA 131 vom 10.07.2025, Bekanntmachung AAI/HU/15/06/M4; [amtlicher Text](https://www.juntadeandalucia.es/boja/2025/131/72). | Bekanntmachung einer wesentlichen AAI-Änderung für eine 400-MW-H₂-Anlage im Industriegebiet Nuevo Puerto gelesen. Keine Freigabe für eigene EE-Flächen, keine Prüfung des vollständigen Genehmigungsbescheids. |
| Q084 | Bolinger, Mark; Bolinger, Greta (2022), *Land Requirements for Utility-Scale PV: An Empirical Update on Power and Energy Density*, IEEE Journal of Photovoltaics, DOI [10.1109/JPHOTOV.2021.3136805](https://doi.org/10.1109/JPHOTOV.2021.3136805), §II und §IV „Conclusion“, [Autoren-PDF bei DOE](https://www.energy.gov/sites/default/files/2022-01/lbnl_ieee-land-requirements-for-utility-scale-pv.pdf). | Geprüfte US-Benchmarks bis 2019, DC-Basis, fixed tilt vs. tracking. Direkte polygonbasierte Anlagenfläche; kein europäischer Totalflächen-Default. |
| Q085 | Denholm, Paul; Hand, Maureen; Jackson, Maddalena; Ong, Sean (2009), *Land-Use Requirements of Modern Wind Power Plants in the United States*, NREL/TP-6A2-45834, §2 und Tab. 1, gedruckte S. 10 (PDF-S. 16); [Originalbericht](https://www.nlr.gov/docs/fy09osti/45834.pdf). | Geprüfter Gesamtparkflächen-Kennwert 34,5 ha/MW, 161 Projekte; direkte dauerhafte Eingriffsfläche gesondert 0,3 ha/MW. US-Daten nach 2000, keine Standortübertragung freigegeben. |
| Q086 | MITECO, *Zonificación ambiental para energías renovables: Eólica y Fotovoltaica*, Einleitung und Downloads `Modelo_ISA_EOL_2024`/`Modelo_ISA_FTV_2024`; [Behördenseite](https://www.miteco.gob.es/es/calidad-y-evaluacion-ambiental/temas/evaluacion-ambiental/zonificacion_ambiental_energias_renovables.html). | Produktbeschreibung und Aussagegrenzen geprüft: getrennte Sensitivitätskarten, kein Ersatz für Umweltprüfung/Regionalplanung. Raster nicht heruntergeladen oder verschnitten. |
| Q087 | Junta de Andalucía / REDIAM, *Visor para la consulta de Condicionantes Ambientales de Andalucía*, Kartenkatalog und Beschreibung; [Portal](https://www.juntadeandalucia.es/medioambiente/portal/acceso-rediam/visor-condicionantes-ambientales). | Geprüfter Datenzugang für Schutzgebiete, Überschwemmungsflächen, Altlasten, Planung, Energieinfrastruktur. Einzelne Layerstände und standörtliche Schnittmengen noch ungeprüft. |


## Gemeinsame Industrieareal-Flächen: Quellenprüfung 14.11.2026

Verwendung aller folgenden Einträge: `fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md`, Abschnitt „Gemeinsame Industrieareal-Budgets“, ausschließlich Recherche/Entscheidungsvorlage. Keine Aktivierung der Parameter `common_pv_area_ha`, `common_wind_area_ha` oder der gemeinsamen ha/MW-Faktoren. Referenzjahr der Flächenverfügbarkeit noch offen; Wetter/Preise 2023 und bestehende Kosten-/Finanzierungsjahre unverändert.

| ID | Primärquelle und geprüfte Fundstelle | Verwendung / Prüfgrenze |
|---|---|---|
| Q088 | Harry Wirth, Fraunhofer ISE, *Aktuelle Fakten zur Photovoltaik in Deutschland*, Fassung 11.11.2026, §16, gedruckte S. 40–41; [PDF](https://www.ise.fraunhofer.de/content/dam/ise/de/documents/publications/studies/aktuelle-fakten-zur-photovoltaik-in-deutschland.pdf). | Geprüft: rund 1 MWp/ha, moderne Module ca. 22 %, Aufständerung meist 20–25°. Eigener Kehrwert rund 1 ha/MWp DC als Kandidat; kein Nachweis derselben Technik wie das bestehende 35°-Profil und kein verfügbarer Standorthektar. |
| Q089 | Manuela Franz; Hartmut Dumke (2025), *Evolution of patterns of specific land use by free-field photovoltaic power plants in Europe from 2006 to 2022*, Energy, Sustainability and Society 15, 12, [DOI/Volltext](https://doi.org/10.1186/s13705-024-00504-w). Abstract, „Configuration of a free-field PV power plant“, „Study setting“, „Data quality“, „Land use per installed power“, Fig. 13/Verweis Tab. 3. | Geprüft: 107 Anlagen, umzäunte Gesamtanlage mit Technik/Wegen, 2022-Median 14 m²/kW (=1,4 ha/MW). Die ausdrücklich uneinheitliche Nennleistungs-/STC-Basis verhindert eine ungeprüfte Deklaration als DC-Default. Tab. 3 selbst nicht separat extrahiert; Wert aus Abstract. Keine neue Rohdaten-Reanalyse. |
| Q090 | Tobias Kelm; Daniel Stauch, ZSW (02.06.2025), *Flächeninanspruchnahme von PV-Freiflächenanlagen, Update 2024*, S. 1 und 3, Abb. 3; [PDF](https://www.zsw-bw.de/fileadmin/user_upload/Flaecheninanspruchnahme_PV-FFA__Update_2024.pdf). | Geprüft: 2024 0,88 ha/MW, 2022 0,95 ha/MW; Registerbereinigung und Hochrechnung, Datenstand 03.03.2025. Kontext für Technologie-/Zeitabhängigkeit, kein ausgewählter Modellwert. |
| Q091 | Moeve, *Declaración Medioambiental 2025, Parque Energético La Rábida*, April 2026, §1.2 gedruckte S. 4, §5.10 S. 35 und Anlage I S. 48; [Betreiber-URL](https://www.moeveglobal.com/stfls/corporativo/FICHEROS/declaracion-ambiental-parque-energetico-moeve-la-rabida.pdf), [geprüftes Original](literatur/materialien/phase_a_20261114/common_land/sources/Q091_la_rabida_environment_2025.pdf). | Text und relevante Seiten visuell geprüft: ca. 240 ha Komplex vs. 230 ha belegte Fläche, 173,57 ha produktiv bzw. tabellarisch 173,5 ha versiegelt. Grenzen nicht harmonisiert; Differenz keine freie PV-/Windfläche. Der Web-Reader zeigte noch 2024/April 2025; maßgeblich ist das direkt gelesene 2025-PDF, SHA256 2440e7297aca6c875b2970143af97ba71d84219a8e011339c985fb312c4970bc. |
| Q092 | *Masterplan Windenergie Hamburger Hafen*, Präsentation 26.04.2024, veröffentlicht von BUKEA am 30.05.2025, Folien 2–3, 22–23; [amtlicher Datensatz](https://suche.transparenz.hamburg.de/dataset/ergebnis-masterplan-windkraft-hafen), [geprüftes Original](literatur/materialien/phase_a_20261114/common_land/sources/masterplan_wind_hafen_2025.pdf). | Text, Karten und Ergebnisfolie visuell geprüft. 43 untersuchte Hafenstandorte, sieben im Ergebnis hervorgehoben; Moorburg/Moorburg Ost nicht in dieser Ergebnisliste. Kein Nachweis von Grundstücksrechten, konkreten Industrieareal-Windflächen oder abgeschlossenen Einzelgenehmigungen. Folie 23 nennt ausgeschlossene Detailprüfungen. |
| Q093 | FHH/BSW, *F02/23 & L02/23 – Windenergiegebiete in Hamburg – Auswertung Stellungnahmen frühzeitige Beteiligung*, 11.06.2025, S. 7–8; [amtliches PDF](https://www.hamburg.de/resource/blob/1069322/f97c2b94f85b26ce6f590a50024368d7/f02-23-wind-fruehzoeb-abschluss-faq-data.pdf). | Geprüft: behördliche Erläuterung der getrennten Behandlung von Hafen-/Industrie-Einzelstandorten und Windenergiegebieten. Aus dem Fehlen Moorburgs in F02/23 wird kein generelles Windverbot abgeleitet. Kein eigenständiger Genehmigungsentscheid. |
| Q094 | Moeve, *Moeve arranca la construcción de la primera fase del mayor proyecto de hidrógeno verde de Europa*, 17.09.2026; [Betreibermitteilung](https://www.moeveglobal.com/es/prensa/moeve-inicia-mayor-proyecto-hidrogeno-verde-valle-andaluz), Einleitung/Projektbeschreibung. | Geprüfter Hinweis auf begonnenen Bau Onuba/300 MW in Palos de la Frontera. Keine verfügbare PV- oder Windfläche daraus abgeleitet; konkrete Flächenrechte/Genehmigungen nicht durch diese Pressemitteilung belegt. |

**Q078 ergänzt:** Die amtliche Tilia-PDF wurde erneut direkt gelesen, insbesondere §2.4.3–2.4.4, gedruckte S. 21–24/PDF-S. 34–37. Die 18/7/1,5 ha sind nur Potenziale nach vollständiger Freiräumung. [Originalkopie](literatur/materialien/phase_a_20261114/common_land/sources/Q078_tilia_moorburg_2021.pdf), SHA256 `7a90044d358a8cc7d770d8b6dea778837dd11834dc045159dd9a642b59510502`. Kein aktuelles Nettoflächenbudget.

**Q079 aktualisiert:** Die aktuelle amtliche Verfahrensseite nennt Behördenbeteiligung 11.06.–13.07.2026 und eine voraussichtliche nächste Öffentlichkeitsbeteiligung Ende 2026. Der ältere Registereintrag bleibt als historischer Prüfstand erkennbar. Kein abgeschlossener Moorburger Flächennachweis.

**Q081 Fundstelle korrigiert:** Die historische 240-ha-Angabe steht in §4.1 „Descripción de la refinería actual“, nicht in §1. §2 beschreibt Umweltkontext. Keine aktuelle Verfügbarkeit daraus abgeleitet.

**Q084/Q085 erneut abgeglichen:** Q084 §II.B und §IV unterscheiden direkte Array-Fläche/DC-Basis von gesamtem Grundstück; Q085 §3/Tab. 1 unterscheidet große Windparks (>20 MW, nach 2000) von direkter Eingriffsfläche. Übertragung in unsere Industrieareale ist nicht automatisch freigegeben. Q080 erneut gelesen: HGHH-Grundsteinlegung/Baukontext; Q083 erneut gelesen: H₂-AAI-Bekanntmachung, keine EE-Flächenfreigabe.

**Eigene Vorschläge, keine zusätzlichen Quellen:** 18 ha je Standort ist eine hypothetische Übertragung des Q078-Größenankers. 0 ha Wind ist ausschließlich eine mögliche Szenarioentscheidung ohne Windausbau, kein gemessener Flächenwert. Beide Vorschläge sind nicht freigegeben. Keine GIS-Flächen geschätzt, keine Verfügbarkeitsprozentsätze erfunden.


## Quellenabgrenzung: manuelle Anlagengrenzen und feste PEM-Leistung (15.11.2026)

Die neue Einschränkung `K_PEM = fixed_pem_capacity_mw` und die direkten PV-/Windleistungsobergrenzen sind ausdrücklich beauftragte methodische Vergleichsbedingungen, keine neu behaupteten Literaturparameter. Die Werte werden manuell eingegeben und als `standardized_scenario` mit eigener Begründung gespeichert. Es wurden keine neuen wissenschaftlichen Zahlen, Quellenjahre, Kosten-/Finanzierungswerte oder Literaturwerte übernommen; daher keine neue fingierte Q-Quelle. Die Kostenrechnung verwendet unverändert die bereits dokumentierten Anlagenparameter und ihre bestehenden Quellen.

Die vorhandenen Flächenkandidaten Q084/Q085/Q088–Q090 behalten ihre dokumentierten Definitionen und Übertragungsgrenzen. Die neue GUI wählt keinen dieser Werte automatisch aus. Diese Implementierungsaufgabe hat keine erneute Literatur-/Rechtsrecherche durchgeführt und keine zusätzliche lokale Fläche nachgewiesen. Die bisherigen Befunde Q078–Q094 und die offenen lokalen Nachweise bleiben in der EU-Fallstudie dokumentiert. Die manuell gewählte Annahme, eine technische Softwareprüfung und ein empirischer Standortnachweis bleiben getrennte Aussagen.

Verwendung im Code: `h2_land_use.py` (vorhandener Phase-A-Vertrag, direkte Leistungsgrenzen, manuelle Szenarioprovenienz), `opt_hydrogen_functions.py` (beide Solver), `h2_land_use_validation.py` (unabhängige Rekonstruktion), `gui/plant_limits_ui.py` (leere manuelle Eingaben und deutliche Szenariokennzeichnung). Methodische Formeln und Grenzen: neuer Phase-A-Abschnitt in `MODELL_UND_METHODIK.md`.

## Quellenabgrenzung: GUI-Fallmeldungen und Ergebnislisten (15.11.2026)

Dieser Softwareauftrag führt keine neuen externen Daten, Literaturwerte, Rechtsauslegungen oder wissenschaftlichen Annahmen ein. Die S1-/S2-Bezeichnungen beziehen sich ausschließlich auf die unverändert implementierten monatlichen/stündlichen Modellbedingungen. Ein nativer `infeasible`-Nachweis belegt die Unlösbarkeit der gemeinsamen Restriktionen; die GUI behauptet keine isolierte Ursache und keine vollständige RFNBO-Prüfung. Daher wurde keine neue Q-Quelle angelegt und keine bestehende Kosten-/Flächenquelle umgedeutet.

Eigene technische Nachweise: `run_h2_sensitivity.py` (fallweise Fortsetzung), `gui/jobs.py` (Hashbindung/Status), `gui/app.py` und `gui/research_workspace.py` (Meldungen und persistente Ansicht), `gui/result_visibility.py`/`gui/result_loader.py` (reine Auswahlpräferenz ohne Änderung nativer Daten). Reproduzierbare Tests und Dateihashes: `docs/literatur/materialien/phase_a_20261114/gui_case_outcomes/verification.json`. Die Softwaretests sind keine empirischen Standortergebnisse; keine wissenschaftliche Jahresoptimierung oder erneute Literatur-/Rechtsrecherche in diesem Schritt.

<a id="block-b-hamburg-quellen"></a>

## Block B Hamburg – Projekt-, Umwelt- und Flächenquellen (01.12.2026)

Die geprüften Fundstellen dienen der [Standortprüfung am ehemaligen Kraftwerk Moorburg](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg). Bezugsgröße, Planungsstand und eigene Umrechnungen bestimmen, wofür ein Wert verwendet werden kann.

| ID | Geprüfte Primärquelle und Fundstelle | Im Projekt verwendete Aussage und Grenze |
|---|---|---|
| Q095 | International Energy Agency, *Hydrogen Production and Infrastructure Projects Database* und öffentlicher *Hydrogen Tracker*, Ausgabe 18.06.2026. Datensatz `GHR2026`, `projectReference=900`, „Hamburg Green Hydrogen Hub (HGHH) project - old Moorburg plant“. [Datenprodukt](https://www.iea.org/data-and-statistics/data-product/hydrogen-production-and-infrastructure-projects-database) · [Tracker](https://www.iea.org/data-and-statistics/data-tools/hydrogen-tracker) · [Öffentliche Projektdaten](https://api.iea.org/hydrogen/project) | Geprüft am 01.12.2026. `status=FID/Construction`, `yearInTheMap=2027`, `technolgy=Electrolysis` und `capacity (ktH2Y)=14.99307692`. Letzteres entspricht rund 14.993 t H₂/Jahr. Im öffentlichen Eintrag fehlen Hektarwerte zu PEM, PV und Wind. |
| Q096 | Emmanouil Kakaras, Mitsubishi Power Europe GmbH, *Current picture of co-firing and future prospects for hydrogen-rich fuels*, 18.03.2021, Folie 8 „Green Hydrogen Hamburg Green Hydrogen Hub (Germany)“. [Projektpräsentation bei der IEA](https://iea.blob.core.windows.net/assets/a76b2cc9-f7e3-459e-945e-91b8ff54d0fc/210318_Mitsubishi_E_Kakaras.pdf#page=8) | Historischer Planungsstand, erste Elektrolysestufe mit 100 MW in Moorburg. Autor ist der damalige Projektpartner. Für den jüngeren Bau- und Terminstand wird Q098 verwendet. |
| Q097 | Hamburger Energiewerke, Betreibermitteilung vom 16.10.2025 zur Beauftragung von Kraftanlagen für die HGHH-Anlageninfrastruktur, Absätze zum Leistungsumfang und zu den vorbereitenden Baumaßnahmen. [Betreibermitteilung](https://www.hamburger-energiewerke.de/ueber-uns/presse/hamburg-green-hydrogen-hub-beauftragt-kraftanlagen-mit-der-errichtung-der-anlageninfrastruktur-fuer-100-mw-elektrolyseur) | Geprüft. Fläche des Hubs 16.000 m², Elektrolyseleistung 100 MW. Eigene Umrechnung 1,60 ha und 160 m²/MW PEM. Die Fläche schließt die zugehörige Anlageninfrastruktur ein. |
| Q098 | Hamburger Energiewerke, *Grüner Wasserstoff für Hamburg: 100-MW-Elektrolyseur macht sichtbare Fortschritte*, 17.09.2026, Absätze zum Betriebsstart und Abschnitt „Das HGHH-Projekt“. [Baufortschritt](https://www.hamburger-energiewerke.de/ueber-uns/presse/gru-ner-wasserstoff-fu-r-hamburg-100-mw-elektrolyseur-macht-sichtbare-fortschritte) | Geprüft. 100 MW PEM, geplante kommerzielle Inbetriebnahme Ende 2027 und erwartete Erzeugung rund 10.000 t/Jahr. Dies ist die Produktionsplanung des Betreibers. |
| Q099 | Freie und Hansestadt Hamburg, BUKEA, *Allgemeine Vorprüfung des Einzelfalls nach § 9 UVPG*, HGHH, Az. 50-2025. Vorhabenbeschreibung S. 1, Abschnitte 1.1 und 1.3, S. 3. [Amtlicher Vorprüfungsvermerk](https://www.uvp-verbund.de/documents-ige-ng/igc_hh/5fd1fb44-0405-4fb8-a119-07fd1ddf1c34/AVP-Vorpr%C3%BCfungsvermerk-50-2025%20ohne%20Daten.pdf#page=3) | Geprüft. Vorprüfung zum Antrag für maximal 105 MW auf Flurstück 2147. Das Vorhaben beansprucht 7.500 m², davon sind 7.000 m² bereits überbaut. Der geplante EE-Strombezug reicht über das Areal hinaus. Q097 und Q099 verwenden unterschiedliche Flächenabgrenzungen. |
| Q100 | International Energy Agency, *Northwest European Hydrogen Monitor 2025*, 21.05.2025. [Bericht und Volltext](https://www.iea.org/reports/northwest-european-hydrogen-monitor-2025) | Gezielte Suche nach Hamburg/Moorburg zur Einordnung des IEA-Projektdatensatzes. Keine Flächenangabe für PV oder Wind am Moorburger Kraftwerksstandort identifiziert. |

**Verwendung bestehender Quellen.** Q078, Tilia, § 2.4.4, gedruckte S. 23–24 (PDF-S. 36–37), gibt für das vollständig freigeräumte Gelände drei Flächen-Leistungs-Paare an. Eigene Summen 26,5 ha und 31,8 MWp, eigener Quotient rund 0,833 ha/MWp. Q092, Hafenmasterplan, Folien 22–23, prüft potenzielle Turbinenstandorte. Die untersuchten Punkte belegen keine verfügbare Windparkfläche im Kraftwerksareal. [Tilia im Hamburger Transparenzportal](https://suche.transparenz.hamburg.de/dataset/machbarkeitsstudie-zur-konversion-des-heizkraftwerkes-hamburg-moorburg) · [Amtlicher Hafenmasterplan](https://suche.transparenz.hamburg.de/dataset/ergebnis-masterplan-windkraft-hafen)

**Projektinterner Nachweis für A+.** Der [Hamburger Lauf vom 01.12.2026](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) belegt seine eigenen Szenariovorgaben, drei Infeasibilitätsnachweise und ein optimales Ergebnis. Die dort nachgerechnete jährliche Energieobergrenze beruht auf den 8.760 exportierten Kapazitätsfaktoren und den fallbezogenen Leistungsgrenzen. Die manuell dokumentierten 300 ha PV und 1.455 ha Wind bleiben Szenariowerte.

## Quellenabgrenzung: Dezember-Auftragsdiagnose (06.12.2026)

Verwendet wurden ausschließlich eigene gespeicherte Pläne, Eingabe- und Codehashes, native Ergebnisdateien, eingefrorene Validatoren und eine einmalige Windows-Prozess-/Ressourcen-/Ereignisaufnahme. Es wurde keine neue externe wissenschaftliche, rechtliche oder finanzielle Quelle verwendet; keine Kosten-, WACC-, Batterie-, RED- oder Flächenannahme geändert. Die Einordnung von Stundenrestriktionen und Batterievariablen beschreibt den vorhandenen Quellcode, keine neue Rechtsprüfung oder empirische Laufzeitstudie. Primärnachweise und Hypothesengrenzen: [EU-Fallstudie](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#auftragsdiagnose-20261206), [technische Abnahme](literatur/materialien/gui_status_20261206/verification.json). Deshalb wird keine künstliche neue Q-Quelle angelegt.


**Ergänzung 06.12.2026 – Huelva-Neustart und Solver-Rohsicherung:** Der native HiGHS-Log des Auftrags `20261206_125213UTC_aaa12116da96` belegt einen optimalen S1-Solve mit anschließendem Fehler der RED-Ergebnisaufbereitung; der konkrete negative Wert ist historisch nicht gesichert. Eine Rundungsursache wird deshalb nicht als nachgewiesen behauptet. Der ausdrücklich beauftragte Gurobi-Neustart `20261206_164109UTC_cb20b91d477b` verwendet identische archivierte A-Eingaben und unveränderte Modellbedingungen. Eigene Software-/Hash-/Validierungsnachweise: [technische Abnahme](literatur/materialien/huelva_restart_20261206/verification.json), [Laufbeschreibung](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#huelva-neustart-20261206). Keine neue externe Quelle oder wissenschaftliche Parameterannahme; keine weitere Quellen-ID erforderlich.


**Ergänzung 07.12.2026 – S2-Vergleich A+ mit 10 Mio. kg/Jahr:** Die Diagnose verwendet ausschließlich die gespeicherten Originalpläne, Eingabe-/Codeprüfsummen, nativen Gurobi-Logs und Ergebnisdateien der Aufträge `20261206_202547UTC_f0287f67da5c` (Hamburg) und `20261206_204819UTC_7691be722cfe` (Huelva), den bereits vorhandenen Hamburger Validatorbericht sowie eine einmalige Windows-Prozess-/Ressourcenaufnahme. Huelvas protokollierte zulässige Lösung mit rund 0,04 % MIP-Lücke ist kein fertiger oder unabhängig validierter Ergebnisexport. Ein isolierter kausaler Standort-/Wettereffekt auf die Laufzeit wird nicht behauptet. [Befund und Aussagegrenzen](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#s2-vergleich-10m-20261207), [technischer Nachweis](literatur/materialien/gui_status_20261206/comparison_10m_20261207.json). Keine neue externe Quelle, Rechtsauslegung oder wissenschaftliche Parameterannahme; keine weitere Quellen-ID erforderlich.


**Ergänzung 07.12.2026 – unterbrochene A+-Aufträge mit 15 Mio. kg/Jahr:** Der Nachtrag verwendet ausschließlich gespeicherte Pläne, Ergebnis-/Code-/Inputhashes, frühere Prozess-/Ressourcenaufnahmen, die aktuelle einmalige Prozesszuordnung und vorhandene Windows-Ereignisse für `20261205_232818UTC_360cb018f1bb` und `20261205_235456UTC_0c7cf60bba3c`. Belegt sind eine Windows-Unterbrechung am 06.12.2026 gegen 12:05 MEZ, fehlende Prozesse und fehlende S2-/S3-Exports. Ein genauer Prozessendzeitpunkt, ein S2-Solver-Endstatus oder eine MIP-Lücke sind nicht belegt. [Befund und Grenzen](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-15m-abbruch-20261207), [technischer Nachweis](literatur/materialien/gui_status_20261206/comparison_15m_20261207.json). Keine neue externe wissenschaftliche Quelle, keine neue Parameterannahme und keine weitere Quellen-ID.


## Gurobi-MIP-Lücke und Änderung während eines Solves (07.12.2026)

| ID | Quelle und geprüfte Fundstelle | Verwendung und Grenze |
|---|---|---|
| Q101 | Gurobi Optimization, Matthias Miltenberger, *What is the MIPGap?*, aktualisiert 28.08.2025, [Originalartikel](https://support.gurobi.com/hc/en-us/articles/8265539575953-What-is-the-MIPGap), geprüft 07.12.2026; Formel und Abschnitte zu Lösung, Schranke und Rechenzeit. | Technische Erläuterung der relativen Kostenlücke und des Genauigkeits-/Laufzeitkonflikts. Keine neue Modellannahme oder pauschale wissenschaftliche Freigabe einer bestimmten Toleranz. |
| Q102 | Gurobi Optimization, Matthias Miltenberger, *How do I change parameters in a callback?*, aktualisiert 13.01.2026, [Originalartikel](https://support.gurobi.com/hc/en-us/articles/360039233191-How-do-I-change-parameters-in-a-callback), geprüft 07.12.2026; Liste direkt änderbarer Parameter und MIPGap-Beispiel. | Technischer Ablauf für MIPGap: kontrollierte Unterbrechung über einen bereits eingerichteten Callback, Parameteränderung und Fortsetzung im erhaltenen Modell. Kein Nachweis einer von außen verfügbaren Steuerung des laufenden H₂-Auftrags. |

Anwendung: [GUI-Technik: Grenzen laufender Aufträge](gui/GUI_README.md#mipgap-laufender-auftrag-20261207). Abgeglichen wurde der eingefrorene Optimierer des Huelva-10-Mio.-Auftrags `20261206_204819UTC_7691be722cfe`, insbesondere `model.optimize()` und die Behandlung von `GRB.INTERRUPTED` vor der Rohsicherung. Keine Parameteränderung, kein Stoppsignal und keine neue Optimierung.
