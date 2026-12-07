# Kostenoptimierte Wasserstoffproduktion unter RED-III-Stromversorgungskriterien

**Technischer Stand 15.11.2026 — manuelle Anlagengrenzen:** Die GUI bietet jetzt gemeinsame PV-/Windflächen, unabhängig aktivierbare Leistungsobergrenzen und eine exakt feste PEM-Leistung für Hamburg und Huelva. Keine Zahlen sind voreingestellt oder aktiviert. Gurobi/HiGHS, Nachfragevarianten, Batterie, Exporte und unabhängige Prüfung sind angebunden. Abnahme und Grenzen stehen im neuen Abschnitt am Dokumentende; ältere Testzählungen gelten für ihre damalige Fassung.

## Aktueller Stand

**Hamburg–Moorburg am 01.12.2026.** Im A+-Fall mit 100 MW fester PEM-Leistung und 10 Mio. kg H₂/Jahr war S0 optimal. Die EE-Mengenkorrelationen in S1/S2 und der Betrieb ohne Netzimport in S3 waren mit den gewählten Anlagen- und Flächengrenzen unlösbar. Für Block B dient die reale 100-MW-Anlage als Standortreferenz. Die beiden lokalen PV-/Windbudgets für den 20-MW-Vergleich sind weiterhin offen. [A+-Ergebnis und Jahresenergiebilanz](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) · [Block B und Primärquellen](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

**Arbeitsstand 14.11.2026:** Phase A ist technisch abgeschlossen: optionale getrennte PV-/Windbudgets in beiden Solvern, Ergebnisexporten, GUI und unabhängigem Validator; 417 Tests bestanden. Die realen Budgets bleiben deaktiviert, die Standort-Nettoflächen und ihre Freigabe offen. Es wurden keine neuen wissenschaftlichen Jahresoptimierungen gerechnet. [Entscheidungsvorlage](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#entscheidung-vor-aktivierung) · [Technischer Abschluss](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#technischer-abschluss-phase-a--14112026)

**Altmodell erhalten:** [H2-Altmodell starten.cmd](<../H2-Altmodell starten.cmd>) startet die gesicherte Kopie auf Port 8511 mit eigenen Eingaben und Ausgaben. [H2-Modell starten.cmd](<../H2-Modell starten.cmd>) bleibt der Startweg der Entwicklung auf Port 8510. Die Dokumente der Altmodell-Kopie bleiben unverändert; gemeinsame Conda-Abhängigkeit und Prüfgrenzen stehen unten im Abschnitt „Altmodell weiterhin separat aufrufbar“.

**Daten- und Ergebnisabgleich vom 07.11.2026.** Hamburg–Moorburg und Huelva–La Rábida verwenden in der aktiven Studie `eu_2023` das lokale Wetter- und Marktjahr 2023 mit je 8.760 Stunden. Die Registry führt EU 2024 als historische Studie. Namibia besitzt einen eigenen TMY-Kalender. [Fallstudien-Registry](../gui/case_studies.json)

Die EU-Originalprofile D0, D1 und D2 enthalten jeweils 3.650.000 kg H₂/Jahr. Für eine neue Optimierung lässt sich die Jahresmenge bei gleichem Lieferfenster frei vorgeben. Die Ergebnisauswahl zeigt die fallbezogene Nachfrage oder, bei älteren Exporten, die gespeicherte Lieferung. [Methodik](MODELL_UND_METHODIK.md) · [Bedienungsanleitung](gui/GUI_BEDIENUNGSANLEITUNG.md#lesbare-ergebnisauswahl-03112026)

Die im Abgleich vom 07.11.2026 dokumentierten D0-Aufträge mit je 100.000.000 kg/Jahr umfassen S0–S2 in Hamburg und S0–S3 in Huelva. Beide besitzen einen bestandenen, zur jeweiligen Ergebnistabelle passenden Prüfbericht. [D0-Ergebnisse und Berichte](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#d0-november-2026)

Die Technikansätze verwenden EUR 2023, die Finanzierung den WACC-Proxy 2021 und die optionale Batterie vorläufig EUR 2025. [Parameterentscheidung](../input_data/h2_eu_2023_parameter_decision.json)

### Datenumstellungen im Oktober 2026

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).


**Aktiver EU-Stand 19.10.2026:** Auf ausdrücklichen Nutzerauftrag ersetzen stündliche Electricity-Maps-Direct-Faktoren die bisherigen statischen Betriebsreferenzen für Hamburg und Huelva. Sechs D0/D1/D2-Inputs sind aktiv; Runner und Validator prüfen den registrierten Quellenvertrag. Aktive GUI-Ansichten bewerten gespeicherte Betriebspläne mit derselben Reihe und erhalten ihre Originaldaten. Kostenoptimierung und regulatorische Faktoren bleiben unverändert. Direct-Netzstrombeitrag mit dokumentierten Grenzen, keine vollständige H₂-LCA. Einzelheiten und tatsächliche Prüfungen stehen in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md#aktive-integration).

Das Forschungsprojekt verwendet ein lineares Optimierungsmodell für Auslegung und Stundenbetrieb. Die optionale Batterie ergänzt den binären Lade-/Entladeausschluss und ergibt ein MILP.
Das Modell wählt PV-, Onshore-Wind-, Elektrolyseur-, Kompressor- und
H2-Speicherkapazität so, dass eine vorgegebene Wasserstoffnachfrage zu minimalen
annualisierten Kosten erfüllt wird.

Die Forschungsfrage lautet:

> Wie beeinflussen die modellierten RED-III-Stromversorgungskriterien die
> kostenminimale Auslegung und die Wasserstoffgestehungskosten an unterschiedlichen
> Standorten, und wie verändern Strompreise, Finanzierung und zeitliche
> Wasserstoffabnahme diese Ergebnisse?

Pro Lauf wird ein Standort betrachtet. Weitere Standorte benötigen passende
Eingaben und können mit demselben Modellkern untersucht werden.

## GUI auf dem eigenen Rechner

Die lokale GUI verwendet den Modellkern, die für den jeweiligen Standort registrierten Eingabedateien und die gespeicherten Ergebnisverzeichnisse. Einrichtung nach dem Klonen:
**H2-Modell einrichten.cmd**, danach **H2-Modell starten.cmd**.
Die GUI öffnet unter <http://127.0.0.1:8510/>; Codex wird nicht benötigt.

[Einrichtung und Datenübergabe](gui/GUI_UEBERGABE.md) ·
[Bedienungsanleitung](gui/GUI_BEDIENUNGSANLEITUNG.md) ·
[Technik und Funktionsumfang](gui/GUI_README.md).

**Neue Forschungsoberfläche U2 (12.10.2026):** Acht Untersuchungsziele führen
zu passenden Ergebnissen und verständlichen Vergleichen. Die App beginnt mit
gespeicherten Resultaten. Regelvergleich, Nachfrage, Preis/WACC/Technik,
Lieferfenster, Standorte und Tagesbetrieb sind direkt erreichbar.
[Aktuelle Bedienung](gui/GUI_BEDIENUNGSANLEITUNG.md) ·
[Prüfstand und Grenzen](gui/GUI_U2_ABNAHME.md) ·
[Neuaufbauplan](gui/GUI_NEUAUFBAU_PLAN.md).

Tageskurven: **Analyse → Tagesbetrieb verstehen**. Parameterwirkungen:
**Sensitivitätsanalyse → Untersuchungsziel**. Alle bisherigen freigegebenen
Parameter, Szenarien und Solver bleiben erhalten.

## Historischer Entwicklungs- und Ergebnisstand des EU-Modelljahrs 2024

- Der H2-Kern einschließlich S0/S1/S2, zwei Solverpfaden, Szenarienlauf,
  Sensitivitäten, Ergebnisprüfung und Grafiken wurde mit Namibia entwickelt.
- Hamburg–Moorburg und Huelva–La Rábida sind die aktuelle vergleichende
  Untersuchung. Schritt 18 ist methodisch abgeschlossen.
- **Aktive EU-Basis auf 2024 umgestellt:** je Standort alle 8.784 Stunden des
  historischen lokalen Schaltjahrs, tatsächliche Wetter- und Strompreisquellen
  2024; betriebliche Emissionen aktuell stündlich mit Electricity Maps Direct. Preise sind in reale EUR 2023 umgerechnet.
- Historische statische Bewertung vor der dynamischen Umstellung: DE **304,7**, ES **128,8 kg CO2e/MWh**. Gemeinsame
  EEA-Quelle und eigene näherungsweise Eurostat-Brutto/Netto-Umrechnung;
  nationale Erzeugungsreferenz mit dokumentierten Raum-/Nennergrenzen.
- Betriebliche und regulatorische Faktoren haben getrennte gehashte Quellenverträge.
  Die 2025-Archive und die frühere `regulatory_only`-Freigabe bleiben als Historie erhalten.
- **Schritte 19–22 umgesetzt und Schritt 23 abgenommen:** sechs vollständige Inputs für D0/D1/D2,
  beide EU-Runner und kalendarische Annualisierung. Volles 2024 hat Faktor 1;
  die feste Jahreslieferung bleibt 3.650.000 kg H2 je Standort und Profil.
- Zeitliche Konsistenz von Wetter, Markt und Betriebsreferenz ist hergestellt.
  WACC 2021 bleibt ein ausdrücklicher Finanzierungsproxy für 2024;
  normative Rechtswerte 2020 und die Geldbasis EUR 2023 sind getrennte Jahresrollen.
- Monatliche Stromkorrelation verwendet jetzt Europe/Berlin bzw. Europe/Madrid
  in beiden Solvern, RED-Prüfer und unabhängigem Validator.
- **Schritt 23 abgeschlossen:** alle sechs D0-Jahresfälle optimal gelöst;
  224/224 unabhängige Exportprüfungen bestanden. Ergebnisse stehen in der EU-Fallstudie.
- **Schritt 24 abgeschlossen:** 60 neue optimale Jahresfälle (12 Nachfrage- und 48 ökonomische Varianten), 2240/2240 unabhängige Exportprüfungen; sechs unveränderte D0-Ergebnisse aus Schritt 23 wiederverwendet.
- **GUI und H₂-Nachfragemengenstudie:** fünf Hauptbereiche, gespeicherte Tagesauswertung sowie 90 validierte Jahresfälle mit 50/75/100/125/150 % der Basisnachfrage.
- **Erneuter Modelllauf am 04.10.2026:** sechs frische D0-Jahreslösungen mit aktuellem Code optimal gerechnet und mit 224/224 Exportprüfungen bestätigt; [Ergebnistabelle](../outputs_h2/eu_case_studies/historical_2024/verification_runs/basis_20261004_121938UTC/fresh_D0_results.csv). Die 66 wissenschaftlichen Ergebnisfälle werden dadurch nicht um neue Szenariokombinationen erweitert.


Die [Grafikübersicht der frischen EU-Basisfälle](../outputs_h2/eu_case_studies/historical_2024/verification_runs/basis_20261004_121938UTC/figures_20261004/GRAFIKEN_UEBERSICHT.md) enthält
Kosten, Auslegung, Kostenanteile, Betriebskennzahlen, Stundenverläufe und die
getrennte Emissionsdarstellung für Hamburg und Huelva.

Die Ergebnisflags des RED-Moduls belegen modellinterne Teilprüfungen. Sie sind
kein vollständiger RFNBO-Zertifizierungsnachweis.

## Geplante Erweiterungen vom 17. Oktober 2026

Der [Erweiterungsplan](ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md) ordnet dynamische Netzemissionen, Batterie und GUI-Rechenweg. Alle Fachdetails zu dynamischen Emissionen stehen in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md): Verbrauchsbilanz einschließlich Stromaustausch beschlossen, Kostenoptimierung bleibt bestehen. Die DE_LU-/ES-Dateien enthalten alle Zielzeitlabels; je Verbrauchsreihe fehlt ein Faktor. Der zusätzliche DE_LU-Kontrolltest bestätigt die Lücke. Inzwischen ist die gesonderte Electricity-Maps-Direct-Reihe im aktiven EU-Pfad eingesetzt; GGC bleibt diagnostisch.

## Dokumentation lesen und fortführen

Zu Beginn eines neuen Chats zuerst diese Übersicht und den [Forschungsarbeitsplan](FORSCHUNGSARBEITSPLAN.md) lesen, dann Code, Git-Status und vorhandene Outputs prüfen. Methodik, Fallstudien und GUI-Dokumente nur für den aktuellen Schritt ergänzen. Implementierung und Ergebnisse sind am tatsächlichen Repository zu prüfen; geplante Schritte bleiben davon getrennt.

Die zentrale Dokumentation liegt seit 17. Oktober 2026 unter `docs/`. Befehle und unqualifizierte Code-/Datenpfade beziehen sich weiterhin auf die Projektwurzel. Historische Quellen, Ergebnisberichte und gehashte Prüfarchive behalten ihre bisherigen Ablagen. Der Manuskriptentwurf bleibt unter `manuskript/`, wie im wissenschaftlichen Datenvertrag referenziert.

## Wo steht welche Information?

| Dokument | Zweck |
|---|---|
| [FORSCHUNGSARBEITSPLAN.md](FORSCHUNGSARBEITSPLAN.md) | Forschungsrahmen, Fortschritt, Reihenfolge und nächste Aufgaben |
| [GUI_OBERFLAECHENENTWURF.md](gui/GUI_OBERFLAECHENENTWURF.md) | Konkreter Entwurf D1; zukünftige Bedienabläufe, Ergebnisansichten und Umsetzungsschnittstellen |
| [MODELL_UND_METHODIK.md](MODELL_UND_METHODIK.md) | Allgemeiner Modellkern, Gleichungen, Datenfluss, RED-Abbildung und Grenzen |
| [Fallstudienübersicht](fallstudien/README.md) | Index aller bestehenden und späteren Fallstudien |
| [Namibia](fallstudien/FALLSTUDIE_NAMIBIA.md) | Historische Daten, Entwicklung, Abnahme, Ergebnisse und Reproduktion |
| [Hamburg und Andalusien](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md) | EU-Datenvertrag 2024, Quellen, Jahresbasis- und Sensitivitätsergebnisse mit Aussagegrenzen |

## Wichtigste Modellskripte

| Datei | Aufgabe |
|---|---|
| [config_h2.py](../config_h2.py) | Validierte technische und wirtschaftliche Konfiguration |
| [prepare_single_site_h2_input.py](../prepare_single_site_h2_input.py) | Bisherige Standortdatenaufbereitung mit TMY-/Länderproxies |
| [calculate_renewable_yield.py](../calculate_renewable_yield.py) | Wetter in PV- und Windprofile umrechnen |
| [acquire_eu_historical_sources.py](../acquire_eu_historical_sources.py) | Historische EU-Rohquellen mit Abrufnachweisen archivieren |
| [prepare_eu_historical_data.py](../prepare_eu_historical_data.py) | EU-Wetter/Preise und Erzeugungsdiagnostik; noch kein freigegebener Solverinput |
| [eu_emission_factor_audit.py](../eu_emission_factor_audit.py) | 2024-Bilanzen und direkte Brennstofffaktoren prüfen; bedingte KWK-Szenarien berechnen |
| [audit_eu_generation_quality.py](../audit_eu_generation_quality.py) | REE-Momentanleistung mit offiziellen Tagesenergien vergleichen |
| [prepare_eu_regulatory_inputs.py](../prepare_eu_regulatory_inputs.py) | Frühere Kosten-/Regulatorik-Freigabe ohne betriebliche Bewertung |
| [prepare_eu_static_inputs.py](../prepare_eu_static_inputs.py) | Aktive EU-Inputs mit belegten statischen Länderreferenzen und getrennten regulatorischen Faktoren |
| [eu_demand_profiles.py](../eu_demand_profiles.py) | Synthetische D0/D1/D2-Abnahme im tatsächlichen Ortskalender mit gleicher Jahresmenge |
| [eu_site_configuration.py](../eu_site_configuration.py) | Explizite EU-Standortwahl und belegte WACC-Komponenten |
| [h2_input_data.py](../h2_input_data.py) | Stündliche Eingaben und getrennte Faktorquellen prüfen |
| [opt_hydrogen_functions.py](../opt_hydrogen_functions.py) | Kapazitäten und Betrieb optimieren; Kosten und Kennzahlen berechnen |
| [red_iii_data.py](../red_iii_data.py) | Regulatorische Parameter und unabhängige Teilprüfung |
| [run_single_site_h2.py](../run_single_site_h2.py) | Einen Standort und ein Szenario rechnen |
| [run_h2_scenarios.py](../run_h2_scenarios.py) | S0/S1/S2 mit gemeinsamer Eingabe rechnen |
| [validate_h2_results.py](../validate_h2_results.py) | Gespeicherte Ergebnisse unabhängig nachrechnen |
| [plot_h2_results.py](../plot_h2_results.py) | Szenariengrafiken aus vorhandenen Ergebnissen erzeugen |
| [run_h2_sensitivity.py](../run_h2_sensitivity.py) | Einzelfaktorvarianten mit gebundenen Quellen rechnen; akzeptierte Basisläufe wiederverwenden |
| [plot_h2_sensitivity.py](../plot_h2_sensitivity.py) | Sensitivitäten darstellen |

Konfigurations-, Prüf- und Funktionsmodule werden von den Startskripten importiert.
Man muss sie nicht einzeln starten.

## Grundlegender Ablauf

1. Standortdaten beschaffen, zeitlich abstimmen und eine Stunden-CSV erzeugen.
2. S0/S1/S2 mit `run_h2_scenarios.py` rechnen.
3. Die gespeicherten Ergebnisse mit `validate_h2_results.py` prüfen.
4. Mit `plot_h2_results.py` darstellen und danach Sensitivitäten auswerten.

Eine Validierung oder Grafik kann auch alte Ergebnisse lesen, wenn ein neuer
Modelllauf fehlgeschlagen ist. Ein erfolgreicher Plot belegt daher keinen neuen Lauf.
Exakte Namibia- und EU-Befehle stehen in den jeweiligen Fallstudien.

## Entwicklungsumgebung

Die lokale Umgebung heißt `h2-model` und nutzt Python 3.11. Die Abhängigkeiten
stehen in [environment_h2.yml](../environment_h2.yml).

```cmd
cd /d C:\Forschungsarbeit\Opt_H2_Meric-h2
conda env create -f environment_h2.yml
conda activate h2-model
```

Bei bereits vorhandener Umgebung genügt die Aktivierung. In Spyder muss dieselbe
Umgebung als Interpreter eingestellt sein. Hinweise dazu sowie zu Gurobi/HiGHS
stehen in der allgemeinen Methodik. Volljahresrechnungen nutzten lokal SciPy/HiGHS.

## Herkunft und ergänzende Artefakte

Das Projekt entwickelt den Ansatz des ursprünglichen Ammoniakmodells von
Terlouw et al. (2026) zu einem H2-Modell weiter. Die erneuerbare Profilberechnung
wurde übernommen und angepasst; H2-Kern, RED-Prüfung und Runner wurden neu aufgebaut.
Ammoniak- und vollständige LCA-Bausteine gehören nicht zum H2-Kern.

Die [Lizenz](../LICENSE) ist BSD 3-Clause; vorhandene Urheberhinweise bleiben erhalten.
Die [Erklärung als PDF mit Stand Schritt 24](../output/pdf/Schritt_19_Wissenschaftlicher_Modellausbau.pdf) erläutert die Daten-/Faktorenprüfung
und Schritte 20–24 einschließlich der tatsächlichen Basis-, Nachfrage- und
ökonomischen Jahresresultate sowie ihrer Aussagegrenzen.

Die betroffenen Markdown-Dateien werden nach jedem Arbeitsschritt gepflegt.
Seit der Nutzerentscheidung vom 04.10.2026 werden PDFs zu größeren
Meilensteinen oder auf ausdrücklichen Wunsch aktualisiert. Eine vollständige
Modellerklärung kann bei Bedarf anhand der dokumentierten Methodik, Quellen,
Entscheidungen, des Codes und der gespeicherten Ergebnisse erstellt werden.

Die [frühere Modellübersicht als PDF](../H2_Modell_Uebersicht_Einfach_Erklaert.pdf),
das [Übersichtsbild](../modell_uebersicht.svg) und die
[Präsentation](../Systemgrenzen%20der%20Forschungsarbeit.pptx) sind ergänzende Artefakte.
Sie wurden bei der Dokumentationsreorganisation nicht aktualisiert und ersetzen
den aktuellen Masterplan und die Fallstudiendokumente nicht.

**Wissenschaftlicher Ergebnisstand: 4. Oktober 2026.** Schritte 19–25 fachlich abgeschlossen; 66 Ergebnisfälle einschließlich sechs unveränderter D0-Basisfälle und wissenschaftlicher Manuskriptentwurf. Die formale Einreichung bleibt offen.
Die Softwareabnahme vom 4. Oktober umfasste 618 Tests und 6 Unterprüfungen; sie ist
von der jährlichen Ergebnisabnahme getrennt. Die 60 neuen Step24-Fälle bestehen 2240/2240 Exportprüfungen und einen
separaten 4975/4975 Quellen-/Ergebnisaudit. Die ursprünglichen sechs D0-Fälle und ihre 224/224 Exportprüfungen bleiben
unverändert erhalten. Quellenbelege, Aussagegrenzen und Reproduktion stehen
in der EU-Fallstudie; Namibia-Ergebnisse und frühere EU-Archive bleiben erhalten.

## Gemeinsame Namibia-/EU-Sensitivitäten und Grafiken

Die Einzelfaktoranalysen verwenden seit der Nutzerentscheidung vom 04.10.2026
ein gemeinsames Diagnoseprogramm für Namibia, Hamburg und Huelva: je ein Basisfall
und 15 Varianten für S0/S1/S2, also **48 Kombinationen je Standort und 144 insgesamt**.
Die funktionelle Einheit, Jahreslieferung und technischen Kostenannahmen bleiben
erhalten. 66 fehlende EU-Jahresvarianten wurden neu optimiert; 78 passende,
nachweislich gleich definierte Kombinationen werden aus geprüften Exporten übernommen.
Die früheren EU-Preis-/WACC-Bänder und Nachfragefälle bleiben ergänzende Auswertungen.
Die Vereinigung umfasst 132 eindeutige EU-Kombinationen und 48 Namibia-Kombinationen;
erneute Basisrechnungen zählen nicht als weitere wissenschaftliche Varianten.

| Einfluss | Gemeinsame Stufen gegenüber dem jeweiligen Basisfall |
|---|---|
| Strompreisniveau | Jede Stunde um ±50 % des arithmetischen Jahresmittels verschieben |
| Komponenten-WACC | Jede der fünf realen Raten ×7/11 bzw. ×15/11 (±36,36 %) |
| PEM-CAPEX | 75 / 125 % |
| PEM-Strombedarf | 90 / 110 % |
| PV-CAPEX | 75 / 125 % |
| Wind-CAPEX | 25 / 50 / 150 %; die ersten beiden Stufen sind explorativ |
| H2-Speicher-CAPEX | 75 / 125 % |

Diese Stufen sind methodische Diagnoseannahmen, keine empirischen
Unsicherheitsverteilungen, Preisprognosen oder Konfidenzintervalle. Ein Einfluss
wird geändert und Kapazitäten sowie Betrieb werden jeweils neu optimiert.
Fixe absolute PV-/Wind-/PEM-OPEX bleiben bei deren CAPEX-Variation unverändert;
proportionale Speicher-OPEX folgen wie bisher dem Speicher-CAPEX.

[Grafikübersicht](../outputs_h2/cross_case_consistency/alignment_20261004/figures/GRAFIKEN_UEBERSICHT.md); [144-Fall-Tabelle](../outputs_h2/cross_case_consistency/alignment_20261004/results/common_sensitivity_comparison.csv); [Laufvertrag](../outputs_h2/cross_case_consistency/alignment_20261004/experiment_contract.json); [Abnahme](../outputs_h2/cross_case_consistency/alignment_20261004/completion_receipt.json).

Die neue gemeinsame Ausgabe ist die aktive Vergleichsdarstellung; frühere Schritt-24-Bänder bleiben Zusatzanalysen. PDFs werden wie vereinbart nicht nach jedem Arbeitsschritt neu erzeugt.

## Lokale Forschungsmodell-GUI

Die lokale Streamlit-Oberfläche bedient die vorhandenen Runner und lädt gespeicherte EU-/Namibia-Ergebnisse. [GUI-Start, Architektur und Grenzen](gui/GUI_README.md); [GUI-Abnahme](gui/GUI_U2_ABNAHME.md). Neue Aufträge erhalten eigene Ergebnisordner.

Normaler Einstieg: **H2-Modell starten.cmd** im Modellordner doppelt anklicken.
Die GUI-Umgebung liegt ebenfalls hier unter `.venv-gui`; der Chat-Arbeitsordner
ist für den normalen Start nicht erforderlich.
[Vollständige Bedienanleitung](gui/GUI_BEDIENUNGSANLEITUNG.md),
[PDF](../GUI_BEDIENUNGSANLEITUNG.pdf), [Ordnerstruktur](ORDNERSTRUKTUR.md).

## Ergänzende Dokumentation

- [Ordnerstruktur](ORDNERSTRUKTUR.md)
- [GUI-Anleitung](gui/GUI_BEDIENUNGSANLEITUNG.md), [Einrichtung und Technik](gui/GUI_README.md), [Weitergabe](gui/GUI_UEBERGABE.md)
- [GUI-Plan und offene U3/U4-Arbeit](gui/GUI_NEUAUFBAU_PLAN.md), [Entwurf](gui/GUI_OBERFLAECHENENTWURF.md), [aktueller Prüfstand](gui/GUI_U2_ABNAHME.md)
- [Bestandsliste](gui/GUI_BESTANDSLISTE.md), [U1-Verträge](gui/GUI_U1_ABNAHME.md), [fachliche Reviewkriterien](gui/GUI_D1_WISSENSCHAFTLICHER_REVIEW.md)
- [Literaturanalyse und Vorschläge für den Forschungsbeitrag](literatur/Analyse_Brandt_Terlouw_und_Forschungsbeitrag.md); Detailprüfungen zu [Modell](literatur/reviews/model_review.md), [Brandt](literatur/reviews/brandt_review.md) und [Terlouw](literatur/reviews/terlouw_analysis.md). Die dortigen Vorschläge sind keine automatisch beschlossenen Modelländerungen.

## Physische Pipeline-Dateien in acht Schritten, 25.10.2026

[Pipeline/START_HIER.html](Pipeline/START_HIER.html) öffnet die neue Sammlung. In den acht Unterordnern von [Pipeline/](Pipeline/README.md) liegen echte Roh-/Input-/Zwischen-/Ergebnisdateien und Skriptkopien mit Zweck, Originalpfad, Herkunft und Fallzuordnung. Die aktiven Rechenpfade und historischen Originale bleiben erhalten. [Kopierprüfung](Pipeline/PRUEFBERICHT.md).


## Modell von Grund auf erklären — 26.10.2026

[Wie das H₂-Modell rechnet: vom Wetter bis zum Diagramm](MODELL_VERSTEHEN.md) erklärt den tatsächlichen aktuellen Codeweg mit Original-CSVs, Aufbereitung, Anlagenparametern, LP/MILP, beiden Speichern, Strommengenregeln und Diagrammentstehung. Eine echte 2023-Stunde wird vollständig nachgerechnet; historische EU- und Namibia-Wege bleiben getrennt. Die Erklärung verändert weder Modell noch Eingänge oder wissenschaftliche Ergebnisse.


## Phase A: optionale Flächenbegrenzung (13.11.2026)

Die aktiven EU2023-Standortdesigns unterstützen getrennte, standardmäßig deaktivierte PV-/Windbudgets. Implementierung: `h2_land_use.py`, beide Solver, EU-Loader, native Exporte/Sensitivitäten und unabhängiger `h2_land_use_validation.py`. In der GUI steht unter Analyse/Vergleich die Ergebnisansicht **Flächen** zur Verfügung. Bestehende Fälle ohne Flächenvertrag zeigen keine erfundenen Flächenzahlen.

[Methodik und Parameter](MODELL_UND_METHODIK.md) · [Standortquellen und Entscheidungsvorlage](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md) · [Quellen Q078–Q087](Quellen.md).

Reale Nettoflächen und spezifische Faktoren sind weiterhin `null`, alle vier Budgets `false`. Kosten, Physik und historische Ergebnisse bleiben erhalten. Keine wissenschaftlichen Jahresläufe und keine Phase-B-Fixierung ausgeführt.


**Quellenbindung korrigiert, 14.11.2026:** Die ursprünglichen Designs `h2_eu_case_studies_2023_dynamic.json` und `h2_eu_case_studies_2023_battery_dynamic.json` bleiben byteidentisch zum Vorzustand. Insbesondere ist das erste Design Bestandteil der SHA-gebundenen Aufbereitung der vorhandenen 2023-Inputs. Phase A verwendet deshalb neue Versionen `h2_eu_case_studies_2023_land_dynamic.json` und `h2_eu_case_studies_2023_land_battery_dynamic.json` (jeweils in `input_data/`). CLI-Standard, aktive EU2023-Registry und Batterieauswahl wählen diese Versionen; ihre Metadaten nennen Originalpfad und Originalhash. Eingabe-CSV, Aufbereitungsbericht und Quellenvalidator werden nicht geändert. Alle bisherigen Zahlen bleiben identisch; ergänzt sind ausschließlich deaktivierte Flächenverträge und Versionsherkunft.


**Abschlussprüfung 14.11.2026:** 417 Tests im installierten Modell bestanden (0 Fehler/0 übersprungen); isolierte Streamlit-Flächenansicht zusätzlich bestanden. Nur künstliche Solverfälle und reale Quellenvorprüfungen, keine wissenschaftliche Jahresoptimierung. Dateiliste und Grenzen stehen in der EU-Fallstudie, Abschnitt „Technischer Abschluss Phase A“; technische Belege unter `docs/literatur/materialien/phase_a_20261114/`.

**Altmodell weiterhin separat aufrufbar:** `C:\Forschungsarbeit\Opt_H2_Meric-h2\H2-Altmodell starten.cmd` startet die geprüfte Kopie `C:\Forschungsarbeit\H2_Altmodell_20261112` auf `http://127.0.0.1:8511/`. Der bisherige Startweg auf Port 8510 bleibt für die Entwicklung. Die Kopie enthält den gesicherten Modell-/GUI-Code vor Phase A, eigene Eingaben und eigene Ergebnisordner; zukünftige Phase-A-Änderungen werden dort nicht eingespielt. Vollständige Hash-/Herkunftsliste: `_version_control/snapshot_manifest.json` in der Kopie. Die GUI-Umgebung ist kopiert, nutzt aber weiterhin die bestehende gemeinsame Conda-Umgebung `h2-model`.


## Phase A: Gemeinsame Flächen vorbereitet (14.11.2026)

Für Hamburg–Moorburg und Huelva–La Rábida sind identische PV-/Windbudgets und Flächenfaktoren in `common_land_use` vorbereitet. Räumlich gelten nur die jeweiligen Industrieareale. Alle vier Zahlen bleiben `null`, der gemeinsame und die bisherigen Standort-Flächenverträge bleiben deaktiviert. 43 neue Konfigurationsprüfungen bestanden; keine Optimierung. Kosten, Modellgleichungen, Wetter/Preise, WACC und das separat aufrufbare Altmodell bleiben unverändert.

Die [Recherche und konkrete Entscheidungsvorlage](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#phase-a-gemeinsame-industrieareal-budgets--entscheidungsvorlage-14112026) enthält Literaturwerte und eine ausdrücklich hypothetische Planungsalternative. Ein an beiden Arealen realisierbares positives PV-/Wind-Flächenpaar ist noch nicht nachgewiesen. Zahlenfreigabe und spätere Rechenfreigabe stehen aus.


## Phase A: Manuelle Anlagengrenzen und feste PEM-Leistung (15.11.2026)

Unter **Neu berechnen → Anlagen- und Flächenbegrenzungen** können beide EU-Standorte denselben manuellen Vertrag erhalten: PV-/Windfläche und direkte Leistung unabhängig begrenzen, PEM exakt fixieren, gemeinsame Jahresnachfrage festlegen. Keine Zahlen sind voreingestellt. Quellengebundene bestehende Grenzen bleiben erhalten; widersprechende Eingaben werden abgewiesen. Kosten, WACC, historische Quellen und Altmodell bleiben unverändert.

Die neuen gespeicherten Ergebnisfelder zeigen Vorgaben, effektive Grenzen und Auslastung einschließlich PEM-Volllaststunden. Bei Unlösbarkeit gibt es keinen erfundenen LCOH; neue GUI-Aufträge melden den betreffenden Fall und bearbeiten die übrigen angeforderten Fälle weiter. Der gesonderte native Nachweis bleibt erhalten. Manuelle Flächen sind standardisierte Annahmen, kein lokaler Flächennachweis. Methodik, Bedienung, genaue Dateiliste und aktuelle Softwaretests stehen in den jeweiligen bestehenden Eigentümerdokumenten und im neuen Abschnitt der EU-Fallstudie. Keine wissenschaftlichen Jahresoptimierungen wurden gestartet.

## GUI: Fallmeldungen, Ergebnisansicht und Löschen aus Auswahl (15.11.2026)

Neue Aufträge melden nicht erfüllbare S1-/S2-Bedingungen je Fall und setzen die weiteren Szenarien/Varianten/Standorte fort; technische Fehler bleiben Fehler. Geöffnete Ergebnisse bleiben beim Wechsel auf Betrieb, Flächen oder Anlagengrenzen sichtbar. Am Ergebnis-Dropdown kann die ausgewählte Reihe bzw. der Einzelfall **aus der Liste gelöscht** werden. Die Ausblendung bleibt gespeichert, die letzte Aktion ist in derselben Sitzung rückgängig zu machen; Einstellungen und Originaldateien bleiben erhalten.

[Bedienung](gui/GUI_BEDIENUNGSANLEITUNG.md) · [Technischer Stand](gui/GUI_README.md) · [Methodische Grenzen](MODELL_UND_METHODIK.md) · [Forschungsplan](FORSCHUNGSARBEITSPLAN.md). Test- und Hashnachweise: `docs/literatur/materialien/phase_a_20261114/gui_case_outcomes/verification.json`. Keine wissenschaftlichen Jahresoptimierungen, keine Änderung von Kosten-/Finanzierungs-/Technikparametern oder Altmodell.
