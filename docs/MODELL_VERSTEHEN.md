# Wie das H₂-Modell rechnet: vom Wetter bis zum Diagramm

Lesefassung zur Vorstellung des implementierten Modells. Stand der Code- und Dateiprüfung: **26. Oktober 2026**. Diese Erklärung setzt keine Kenntnis des Programms voraus. Sie beschreibt vorhandene Daten, Gleichungen und Ergebnisse; sie führt keine neue wissenschaftliche Annahme ein.

**Die Frage des Modells lautet:** Welche Größen von PV, Wind, Elektrolyseur, Kompressor, H₂-Speicher und gegebenenfalls Batterie ergeben zusammen mit einem passenden Stundenbetrieb die geringsten jährlichen Kosten, wenn eine festgelegte H₂-Lieferung und die gewählten Stromversorgungsregeln eingehalten werden müssen?

Das Modell bestimmt **Anlage und Betrieb gemeinsam**. Die Wetterdaten bestimmen die Erzeugungsmöglichkeiten, die Preise die Kosten des Netzbezugs und die Lieferdaten die Verpflichtung gegenüber dem Abnehmer. Technische Gleichungen begrenzen, was möglich ist. Ein mathematischer Solver sucht darin die günstigste Lösung. Anschließend werden der gespeicherte Betrieb bewertet und die Ergebnisse gezeichnet.

Die aktuelle EU-Studie verwendet **2023 mit 8.760 Stunden**. Ältere EU-Ergebnisse verwenden unter anderem 2024 mit 8.784 Stunden. Namibia besitzt einen eigenen historischen Datenweg. Diese Grundlagen werden hier getrennt behandelt. Die älteren Pipelineansichten und Dateikopien sind nicht Grundlage dieser neuen Erklärung.

## 1. Was kommt von außen? Die wirklichen Ausgangsdateien

Die aktuellen Originaldateien befinden sich unter [2023 Wetter_Netz_Emmissionen](<2023 Wetter_Netz_Emmissionen/>). Die neun gebundenen CSV-Dateien waren bei der Prüfung vorhanden und stimmten mit ihren registrierten Prüfsummen überein.

| Inhalt | Hamburg | Huelva | Wozu benötigt? |
|---|---|---|---|
| Wetter | [open-meteo-53.50N10.00E10m.csv](<2023 Wetter_Netz_Emmissionen/Wetterdaten/ERA5_Hamburg/open-meteo-53.50N10.00E10m.csv>) | [open-meteo-37.25N7.00W17m.csv](<2023 Wetter_Netz_Emmissionen/Wetterdaten/ERA5_Huelva/open-meteo-37.25N7.00W17m.csv>) | Aus Strahlung, Temperatur, Wind und Luftdruck die mögliche Stromerzeugung berechnen. |
| Strompreis | [SMARD-Jahresexport](<2023 Wetter_Netz_Emmissionen/Strompreise/Smard_DE_LU/Gro_handelspreise_202301010000_202401010000_Stunde (3).csv>) | [Spanien: lokales Kalenderjahr 2023](<2023 Wetter_Netz_Emmissionen/Strompreise/Ember_Ispanya/Spain_Strompreise_2023_lokales_Kalenderjahr.csv>) und [vollständiger Elternexport](<2023 Wetter_Netz_Emmissionen/Strompreise/Ember_Ispanya/Spain_gesamter_Zeitraum.csv>) | Kosten einer in der jeweiligen Stunde importierten MWh Strom. |
| Netzstromemissionen | [DE 2022](<2023 Wetter_Netz_Emmissionen/Dynamische Emmisionen/Deutschland/snapshots_2026-02-10_DE-2022-hourly.csv>) und [DE 2023](<2023 Wetter_Netz_Emmissionen/Dynamische Emmisionen/Deutschland/snapshots_2026-02-10_DE-2023-hourly.csv>) | [ES 2022](<2023 Wetter_Netz_Emmissionen/Dynamische Emmisionen/Spanien/snapshots_2026-02-10_ES-2022-hourly.csv>) und [ES 2023](<2023 Wetter_Netz_Emmissionen/Dynamische Emmisionen/Spanien/snapshots_2026-02-10_ES-2023-hourly.csv>) | Den tatsächlich importierten Strom nach seinem stündlichen Electricity-Maps-Direct-Faktor bewerten. |

**Es handelt sich um verschiedene räumliche Ebenen.** Hamburgs Wetterdatei beschreibt das Gitter bei 53,50° N / 10,00° E, Huelvas Datei das Gitter bei 37,25° N / 7,00° W. Die Preise beschreiben Deutschland/Luxemburg beziehungsweise Spanien. Die Emissionsdaten beziehen sich auf die Anbieterzonen DE beziehungsweise ES. Keine dieser Reihen ist eine Messung der konkreten H₂-Anlage.

Die Wetter-CSVs enthalten Temperatur in °C, Oberflächendruck in hPa, Windgeschwindigkeit in m/s sowie drei Strahlungsgrößen in W/m². GHI bezeichnet die gesamte Strahlung auf eine horizontale Fläche, DNI den direkten Anteil auf eine zur Sonne senkrechte Fläche und DHI den diffusen Anteil auf eine horizontale Fläche. Daraus berechnet das PV-Modell später die Einstrahlung auf das geneigte Modul.

**Beleggrenzen der gelieferten Dateien:** Die Wetterdateien sind als Open-Meteo/ERA5 eingeordnet. Der CSV-Kopf belegt Koordinaten, UTC und Einheiten; er enthält jedoch nicht die ursprüngliche Modellabfrage. Die Auswahl ERA5 ist für diesen gelieferten Stand über die vorhandene Dokumentation und Ordnerzuordnung belegt, nicht über einen mitgespeicherten API-Aufruf. Beim Ember-Export fehlen ursprüngliche Downloadadresse, Abrufzeit und genaue Online-Version. Die Übereinstimmung des Jahresauszugs mit dem mitgelieferten Elternexport wurde geprüft; das ist kein unabhängiger OMIE-Abgleich. Quellenregister: Q033, Q036, Q065; zur Emissionsquelle Q028–Q032 und die [zuständige Fachdokumentation](DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).

## 2. Wie werden aus Wetter und Preisen brauchbare Stundenwerte?

Der aktuelle Aufbereiter heißt [prepare_eu_local_2023.py](../prepare_eu_local_2023.py). Er liest die vorhandenen lokalen Dateien. Die Lese- und Zuordnungsfunktionen stehen in [eu_local_2023.py](../eu_local_2023.py): `read_weather`, `read_smard`, `read_ember` und `read_emissions`.

### Wetter: Zeitbezug zuerst, Stromertrag danach

Eine Modellstunde mit Beginn 14:00 UTC bedeutet das Intervall **14:00 bis 15:00 UTC**. Die Rohdatei liefert aber nicht für jede Wettergröße dieselbe Zeitdefinition. Deshalb übernimmt `adapt_open_meteo_weather` in [eu_historical_data.py](../eu_historical_data.py) die folgenden Schritte:

1. Temperatur, Wind und Druck: Mittel der Werte am Anfang und Ende des Intervalls.
2. Druck: hPa mit 100 multiplizieren, damit Pa vorliegen.
3. Strahlung: den Wert am folgenden Zeitstempel verwenden. Er beschreibt den Mittelwert der davorliegenden Stunde.
4. Für die Sonnenposition den Zeitpunkt in der Intervallmitte verwenden, hier 14:30 UTC.

Die unterschiedliche Gültigkeitszeit der Wetterfelder ist in der [Open-Meteo-Parameterbeschreibung](https://open-meteo.com/en/docs/historical-weather-api) dokumentiert. Die Mittelung der momentanen Wetterwerte ist die vorhandene projektseitige Aufbereitung. Es werden nicht pauschal alle Spalten um eine Stunde verschoben.

**Ein echtes Beispiel, Hamburg, 1. Januar 2023, 14:00–15:00 UTC:**

| Größe | Rohwert 14:00 | Rohwert 15:00 | Für die Modellstunde verwendet |
|---|---:|---:|---:|
| Lufttemperatur | 12,4 °C | 11,5 °C | 11,95 °C |
| Wind in 10 m Höhe | 5,50 m/s | 5,14 m/s | 5,32 m/s |
| Luftdruck | 1.012,4 hPa | 1.013,0 hPa | 101.270 Pa |
| GHI | 72 W/m² | 25 W/m² | 25 W/m² |
| DNI | 185,7 W/m² | 146,0 W/m² | 146,0 W/m² |
| DHI | 44 W/m² | 15 W/m² | 15 W/m² |

Die beiden Rohzeilen sind die physischen CSV-Zeilen **43 und 44**, einschließlich Vorspann. Das aufbereitete Wetter steht in [hamburg_moorburg_weather_midpoints.csv](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/hamburg_moorburg_weather_midpoints.csv), Zeitstempel 14:30 UTC. Huelva besitzt die entsprechende [Wetter-Zwischendatei](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/huelva_la_rabida_weather_midpoints.csv).

Anschließend ruft `renewable_profiles` in [prepare_eu_historical_data.py](../prepare_eu_historical_data.py) die beiden Ertragsfunktionen aus [calculate_renewable_yield.py](../calculate_renewable_yield.py) auf:

| Funktion | Was wird berechnet? | Tatsächliche aktuelle Anlagenannahmen |
|---|---|---|
| `pv_profile_generator_tmy` | Sonnenstand → Strahlung auf dem Modul → Zelltemperatur → elektrische Gleichstromleistung → Wechselstromleistung → normierter Ertrag | `pvlib`; Sharp NDQ235F4; 35° Neigung; äquatorwärts ausgerichtet, in den EU-Fällen nach Süden; freie Aufständerung; Sandia-Modell und hinterlegtes ABB-Wechselrichtermodell. |
| `wind_profile_generator_tmy` | Wind in 10 m → Wind in Nabenhöhe → Luftdichte → Leistung aus der Turbinenkennlinie → normierter Ertrag | `windpowerlib`; der EU-Aufrufer setzt ausdrücklich **V90/2000, 80 m**, Onshore; logarithmisches Höhenmodell, Rauigkeit 0,15 m, Dichtekorrektur. |

Der Funktionsname mit `tmy` ist historisch. Im aktuellen EU-Weg werden historische Wetterdaten 2023 übergeben. Der allgemeine Windfunktions-Default E-126/4200 mit 135 m wird hier vom Aufrufer überschrieben. Ebenso ist der ältere Kommentar „PV Watts“ nicht die ausgeführte Wechselrichterformel: Der tatsächliche Aufruf lautet `pvlib.inverter.sandia`.

Das Ergebnis sind **Kapazitätsfaktoren**, noch keine optimierten Strommengen. Ein Faktor von 0,4 heißt: In dieser Stunde stehen je MW installierter Leistung 0,4 MW zur Verfügung. Für eine volle Stunde sind das 0,4 MWh je installiertem MW. Die installierte Gesamtleistung wird erst im Optimierer bestimmt.

Die gespeicherten 2023-Profile ergeben folgende Summen, als äquivalente Volllaststunden des Erzeugungspotenzials:

| Standort | PV | Wind |
|---|---:|---:|
| Hamburg | 1.114,94 h/a | 2.153,42 h/a |
| Huelva | 1.902,60 h/a | 1.140,51 h/a |

Diese Summen wurden aus den vorhandenen CSV-Werten berechnet. Die Bibliotheken zur Erzeugung der Profile wurden für diese Erklärung nicht erneut ausgeführt. Die Wetter-Zwischendatei wird beim Aufbereiten als Nachweis geschrieben; der gleiche Aufbereitungsprozess übergibt seine Wettertabelle im Arbeitsspeicher direkt an die Ertragsfunktionen. Ein zusätzlicher Lesevorgang dieser Zwischen-CSV wird nicht vorausgesetzt.

### Preise: die richtige Stunde und die richtige Einheit

`read_smard` liest die Spalte Deutschland/Luxemburg in EUR/MWh. Es verarbeitet deutsche Dezimaltrennzeichen und prüft die vollständige geordnete Folge der lokalen Stunden einschließlich Sommerzeit. `read_ember` prüft die spanischen UTC-Zeitstempel, die lokale Zeit und jede Auszugszeile gegen den Elternexport.

Da Quellen- und Geldjahr beide **2023** sind, beträgt die Preisumrechnung **1**. Die 301 negativen deutschen Stunden bleiben erhalten. Die spanische Reihe hat keine negativen Preise; vorhandene Nullpreise bleiben echte Nullen. Es werden keine fehlenden Preise durch Nullen ersetzt. Der aktuelle Aufbereiter schreibt die Stundenpreise direkt in die gemeinsame Eingangs-CSV; eine weitere reine Preis-Zwischendatei ist für diesen Weg nicht erforderlich.

Der verwendete Preis ist ein Großhandelspreis. Netzgebühren, Steuern, Beschaffungsmargen und Leistungspreise sind im Basisfall nicht ergänzt. Deshalb beschreibt das Ergebnis keine vollständig belegte Rechnung eines konkreten industriellen Stromkunden.

## 3. Welche gemeinsame Tabelle bekommt das Modell?

Nach der Aufbereitung gibt es je Standort und Lieferprofil eine Stunden-CSV unter [local_sources_20261025/inputs](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/):

| Standort | Gleichmäßige Lieferung D0 | Tagsüber D1 | Werktags tagsüber D2 |
|---|---|---|---|
| Hamburg | [D0](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/hamburg_moorburg_D0_dynamic_factors.csv) | [D1](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/hamburg_moorburg_D1_dynamic_factors.csv) | [D2](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/hamburg_moorburg_D2_dynamic_factors.csv) |
| Huelva | [D0](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/huelva_la_rabida_D0_dynamic_factors.csv) | [D1](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/huelva_la_rabida_D1_dynamic_factors.csv) | [D2](../outputs_h2/eu_case_studies/historical_2023/local_sources_20261025/inputs/huelva_la_rabida_D2_dynamic_factors.csv) |

| Spalte | Einheit | Rolle |
|---|---|---|
| `timestamp` | UTC, Stundenanfang | Verbindet alle Werte derselben realen Stunde. |
| `pv_capacity_factor` | dimensionslos | Begrenzt die PV-Erzeugung je MW. |
| `wind_capacity_factor` | dimensionslos | Begrenzt die Winderzeugung je MW. |
| `electricity_price` | EUR2023/MWh | Bewertet den Netzimport in der Kostenfunktion. |
| `h2_demand` | kg je einstündigem Intervall | Fest vorgegebene H₂-Lieferung. |
| `grid_emission_factor` | kg CO₂e/MWh | Betriebliche Bewertung des Netzimports nach der Optimierung. |
| `regulatory_grid_emission_factor` | kg CO₂e/MWh | Separater Faktor für die regulatorische Stromteilbewertung. |

**Die Nachfrage ist im aktuellen Modell weiterhin eine Annahme.** Sie wird durch [eu_demand_profiles.py](../eu_demand_profiles.py) erzeugt, nicht aus gemessenem lokalen H₂-Verbrauch eingelesen. Die EU-Originalprofile und die folgende Beispieltabelle beziehen sich auf **3.650.000 kg H₂ pro Jahr**. Seit dem 02.11.2026 kann jede neue Optimierung eine andere Jahresnachfrage vorgeben. Der Runner skaliert dazu die Stundenmengen proportional. [Freie H₂-Jahresmenge](gui/GUI_JAHRESMENGE_ABNAHME.md)

| Profil 2023 | Verbindliches Lieferfenster, jeweilige Ortszeit | Aktive Stunden | Lieferung je aktiver Stunde |
|---|---|---:|---:|
| D0 | Alle Stunden | 8.760 | 416,6667 kg |
| D1 | Täglich 08:00 bis vor 20:00 | 4.380 | 833,3333 kg |
| D2 | Montag bis Freitag 08:00 bis vor 20:00 | 3.120 | 1.169,8718 kg |

Feiertage werden nicht gesondert behandelt. In jeder anderen Stunde ist die Lieferung null. Die Optimierung darf die Lieferung nicht eigenständig verschieben; sie darf die **Produktion** verschieben und einen Speicher nutzen.

Das lokale Jahr beginnt in beiden EU-Fällen am **31.12.2022 um 23:00 UTC** und endet am **31.12.2023 um 23:00 UTC exklusiv**. Deshalb wird für Electricity Maps zusätzlich eine reale Randstunde aus 2022 benötigt. UTC hält die beiden gleich benannten lokalen Herbststunden auseinander. Monatsregeln und Lieferfenster verwenden Berlin beziehungsweise Madrid.

## 4. Welche Anlage, technischen Werte und Kosten stehen dahinter?

Der physische Weg ist:

```text
PV + Wind + Netz ──► gemeinsamer Strombus ──► Elektrolyse ──► Verdichtung ──► H₂-Speicher ──► Lieferung
                             ↕
                          Batterie
```

**Batterie und H₂-Speicher erfüllen unterschiedliche Aufgaben.** Die Batterie verschiebt elektrische Energie vor dem Prozess. Der H₂-Speicher verschiebt bereits produzierten Wasserstoff zwischen Produktions- und Lieferzeit. Im Modell wird aus gespeichertem H₂ kein Strom zurückgewonnen.

Die skalaren Technikwerte kommen aus [config_h2.py](../config_h2.py). [eu_site_configuration.py](../eu_site_configuration.py) setzt insbesondere den ausgewählten Standort, Kalender und dessen Finanzierung. Das vorhandene Literaturpaket ist im Projekt Brandt et al. (2024), Supplementary Tables 2–4, Q004 zugeordnet. Das [Originalsupplement](literatur/materialien/pipeline_quellen_wiederfund_20261022/Brandt2024_supplement.pdf) und eine [lesbare Parameter- und Quellenübersicht](<2023 Wetter_Netz_Emmissionen/Quellenuebersicht_Technik_CAPEX_WACC_Forschungsarbeit.xlsx>) sind vorhanden. Die Übersicht ist eine projektinterne Zusammenstellung; sie ist kein zweites Optimierungsprogramm.

| Komponente | Investition, vorhandenes Basisniveau | Fixe Betriebskosten | Lebensdauer |
|---|---:|---:|---:|
| PV | 921 EUR2023/kW | 15,10 EUR2023/(kW·a) | 30 a |
| Onshore-Wind | 1.779,50 EUR2023/kW | 22,64 EUR2023/(kW·a), zusätzlich 9 EUR2023/MWh tatsächliche Erzeugung | 25 a |
| PEM-Elektrolyseur | 1.297 EUR2023/kW | 20,20 EUR2023/(kW·a) | 30 a |
| Kompressor | 4.577,50 EUR2023/kW | 4 % der Investition pro Jahr | 15 a |
| H₂-Speicher | 733,50 EUR2023/kg Kapazität | 2 % der Investition pro Jahr | 25 a |
| Batterie: Energie | vorläufig 560 EUR2025/kWh | 2 % der Investition pro Jahr | 13 a |
| Batterie: Leistung | vorläufig 100 EUR2025/kW, zusätzlich zum Energieanteil | 2 % der Investition pro Jahr | 20 a |

Die Batterie wird über 30 Projektjahre mit Ersatzinvestitionen und Restwert gerechnet. Energie- und Leistungspreis werden addiert, weil der implementierte Kostenansatz beide Größen besitzt. Die vorgelagerte Kostenherleitung und mögliche Überschneidungen ihres Umfangs bleiben offen; die Tabelle ist keine neue Bestätigung dieser offenen Punkte.

| Realer Kalkulationszins | Hamburg | Huelva |
|---|---:|---:|
| PV | 1,30 %/a | 3,60 %/a |
| Wind | 1,30 %/a | 3,10 %/a |
| Elektrolyseur, Kompressor, H₂-Speicher | 3,30 %/a | 5,35 %/a |
| Batterie, ausdrücklich genehmigte Übertragung des H₂-Satzes | 3,30 %/a | 5,35 %/a |

Der H₂-Satz ist der ungewichtete Mittelwert aus PV- und Windzins **plus zwei Prozentpunkte**. Die Länderbenchmarks beziehen sich auf 2021, veröffentlicht im [IRENA-Anhang 2023](literatur/materialien/pipeline_quellen_wiederfund_20261022/IRENA_WACC_appendix_2023_real2021.pdf), Q006. Die Übertragung auf H₂ und Batterie ist eine Modellannahme. Es ist kein gemessener Batterie-WACC. Die alte WACC-Datenbank wird nicht bei jedem EU-Lauf neu nach einem passenden Wert durchsucht.

Weitere verwendete Größen:

- Elektrolyse: **52,5 kWh pro kg produziertem H₂**, konstant über alle Lasten.
- Wasser: **14 kg Wasser pro kg produziertem H₂**, Dichte 1.000 kg/m³, Preis 3,74 EUR2023/m³. Eine Wasserverfügbarkeitsgrenze wird nicht optimiert.
- Verdichtung: **1,287 / (0,8 × 0,9) = 1,7875 kWh/kg H₂**; H₂-Verlust 0,5 % vor Speichereintritt.
- Druckannahmen des vorhandenen Pakets: Elektrolyseaustritt 30 bar, Verdichtung bis 350 bar, Tanknenndruck und funktioneller Übergabepunkt 300 bar. Es wird keine zeitabhängige Druckgleichung gelöst.
- Batterie: Lade- und Entladewirkungsgrad jeweils 0,954; Standbyverlust 0,00054/h; zulässiger Inhalt 3,5–96,5 % der nominellen Kapazität. Die im Paket gesetzten Obergrenzen von jeweils 3.000 MWh und 3.000 MW sind Variablengrenzen, keine vorgegebenen optimalen Größen.

Aus dem Ammoniakmodell stammen die angepasste PV-/Windprofilberechnung sowie die ursprünglichen Batteriegleichungen und Batteriekostenfunktionen. Der H₂-Kern und seine Runner bilden dagegen die hier beschriebene H₂-Systemgrenze ab; Ammoniaksynthese, Stickstoffanlage und NH₃-Speicher gehören nicht dazu. Die ursprüngliche Excel-Kostendatei dient bei der Batterie als Herkunftsbeleg. Ein neuer H₂-Lauf liest nicht sämtliche historischen Excel- und LCA-Dateien des Ammoniakmodells ein.

## 5. Wie findet die Optimierung die günstigste Lösung?

### Was ist vorgegeben, und was darf der Solver auswählen?

**Vorgegeben** sind alle Stundenprofile, Technik- und Kostenparameter sowie das ausgewählte Szenario. **Gesucht** sind die installierten Leistungen und Speichergrößen sowie für jede Stunde Erzeugung, Netzimport, Produktion und Speicherbewegungen.

Eine feste PEM-Leistung ändert diese Auswahl. So sind im Hamburger A+-Fall 100 MW installiert, während das Modell den Betrieb stündlich anpasst. Die PV- und Windprofile ergeben an den gewählten Ausbaugrenzen zusammen höchstens 312,02 GWh/Jahr. Für die verlangten 10 Mio. kg H₂ braucht allein die Elektrolyse mindestens 525 GWh/Jahr. Das erklärt, warum S0 mit Netzstrom lösbar ist und die übrigen drei Fälle an der verfügbaren Energiemenge scheitern. Für den geplanten 20-MW-Fall mit lokalen Flächen ist zunächst die nutzbare Fläche je Technologie zu belegen. [Hamburger A+-Rechnung](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) · [Block B](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

Damit konkurrieren beispielsweise eine größere Elektrolyseanlage, mehr erneuerbare Leistung und zusätzliche Speicher gegeneinander. Eine größere Elektrolyseanlage kann mehr H₂ in günstigen Stunden erzeugen, kostet aber mehr Kapital. Ein Speicher kann Lieferung ohne gleichzeitige Produktion erlauben, hat aber ebenfalls Kosten. Welche Kombination günstiger ist, entscheidet die gemeinsame Jahresrechnung.

Der Kern [opt_hydrogen_functions.py](../opt_hydrogen_functions.py) baut aus den folgenden Gleichungen das Optimierungsproblem auf. Dabei bedeutet `t` eine Stunde, `K` eine installierte Kapazität, `G` Erzeugung und `U` die tatsächlich dem Anlagenstrombus zugeführte erneuerbare Energie. Strommengen sind MWh pro Intervall, H₂-Mengen kg pro Intervall.

### Die physischen Regeln

**Erneuerbare Verfügbarkeit:**

\[
0\le G_{PV,t}\le K_{PV}\,CF_{PV,t}\,\Delta t,
\qquad 0\le U_{PV,t}\le G_{PV,t}, \qquad \Delta t=1\,h.
\]

Dieselbe Regel gilt für Wind. Das Wetter ist fest, die installierte Leistung variabel. Deshalb bleibt das Produkt aus Kapazität und Kapazitätsfaktor linear.

Vier Größen sind zu unterscheiden: **Potenzial** = Kapazität × Kapazitätsfaktor × Stunde; **Erzeugung** = tatsächlich modellierte erzeugte Energie; **Abregelung** = Potenzial minus Erzeugung; **zugeordneter Überschuss** = Erzeugung minus Nutzung am Anlagenstrombus. Abregelung und Überschuss sind nicht dasselbe. Überschuss hat im Modell keine Verkaufserlöse und keine gesonderte Exportkapazitätsgrenze.

**Strombilanz in jeder Stunde:**

\[
U_{PV,t}+U_{Wind,t}+E_{Netz,t}+E_{Bat,ent,t}
=E_{El,t}+E_{Kom,t}+E_{Bat,lad,t}.
\]

Jede verbrauchte MWh muss eine Herkunft haben. Batterieentladung liefert Strom; Batterieladung verbraucht Strom. PV- und Windmengen, die nur extern zugeordnet werden, dürfen nicht zusätzlich als Versorgung des Anlagenstrombusses gezählt werden.

**Umwandlung und Leistung:**

\[
H_t=E_{El,t}/0{,}0525,\qquad
E_{Kom,t}=0{,}0017875\,H_t.
\]

Die Koeffizienten haben die Einheit MWh/kg. Außerdem darf jede Anlage in einer Stunde höchstens ihre installierte Leistung mal eine Stunde einsetzen. Mindestlasten, Startkosten, Lastgradienten und ein lastabhängiger Elektrolysewirkungsgrad sind in diesem Kern nicht enthalten.

**H₂-Speicher und Lieferung:**

\[
S_t=S_{t-1}+0{,}995\,H_t-D_t,\qquad 0\le S_t\le K_{H2}.
\]

`S` ist der H₂-Bestand am Stundenende, `D` die verbindliche Lieferung. Produktion oberhalb der Lieferung füllt den Speicher; eine Differenz in Gegenrichtung muss der Speicher decken. Die 0,995 berücksichtigen den Kompressorverlust. Eine zusätzliche zeitabhängige H₂-Tankselbstentladung oder separate Tankentnahmeleistung gibt es nicht.

Der H₂-Speicher ist **zyklisch**: Der Zustand vor der ersten Stunde entspricht dem Zustand nach der letzten Stunde. Der Anfangsbestand wird mitoptimiert; er kann nicht als kostenlose einmalige Jahreslieferung verbraucht werden.

**Batterie:** Für die Stunden nach der ersten gilt bei einer Stunde Dauer:

\[
B_t=(1-0{,}00054)B_{t-1}+0{,}954E_{Bat,lad,t}
-E_{Bat,ent,t}/0{,}954.
\]

Die Batterie speichert weniger Energie, als zum Laden am Strombus gebraucht wurde, und benötigt bei der Entladung mehr Bestandsenergie, als sie am Bus abgibt. Eine Binärvariable je Stunde verhindert gleichzeitiges Laden und Entladen. Leistung und Energieinhalt haben getrennte Kapazitätsgrenzen.

Die erste Batteriestunde verwendet ausdrücklich den eigenen ersten Bestand auf beiden Seiten der Originalgleichung. Am Ende gilt **letzter Bestand mindestens erster Bestand**. Das ist keine zyklische Gleichheit wie beim H₂-Tank. Umsetzung und Originalkosten: [h2_battery.py](../h2_battery.py), `add_battery_block`, `calc_crf`, `rep_annual_int`.

### Was bedeuten S0, S1, S2 und S3 tatsächlich?

| Szenario | Zusätzliche implementierte Bedingung |
|---|---|
| S0 | Wirtschaftliche Referenz; Netzimport erlaubt, keine modellierte zeitliche EE-Mengenkorrelation. |
| S1 | Je lokalem Kalendermonat muss ausreichend anrechenbare erneuerbare Energie der H₂-Strommenge zugeordnet sein. |
| S2 | Diese Mengendeckung muss in jeder einzelnen Stunde erfüllt sein. |
| S3 | Netzimport ist in jeder Stunde auf null gesetzt. |

Ohne Batterie lautet die S1-Bedingung:

\[
\sum_{t\in Monat}(G_{PV,t}+G_{Wind,t})
\ge\sum_{t\in Monat}(E_{El,t}+E_{Kom,t}).
\]

S2 verwendet dieselbe Ungleichung je Stunde. In S0 und S3 muss erneuerbare Erzeugung der Nutzung am Anlagenstrombus entsprechen. S1/S2 erlauben darüber hinaus zugeordnete erzeugte Überschüsse. Daher bedeutet S2 im implementierten Modell **nicht automatisch Netzimport null**. Physischer Strombezug und regulatorische Mengenallokation sind unterschiedliche Aussagen.

Mit Batterie wird die anrechenbare Entladung links und die anrechenbare Ladung rechts ergänzt. Dafür führt der Optimierer ein zusätzliches Konto mit eigenem qualifiziertem Bestand und Verlusten. Der unbekannte Anfangsbestand erhält keine Anrechnung. Dieses Zeitkorrelationskonto ist von der physischen Batterie und vom CO₂-Konto zu unterscheiden; ein anrechenbarer Bestand ist nicht schon ein vollständiger physischer Herkunfts- oder Zertifizierungsnachweis.

Das sind die **implementierten Modellregeln**, keine vollständige Darstellung der rechtlichen RFNBO-Voraussetzungen. Zusätzlichkeit, geografische Korrelation, Vertragsnachweise und weitere Bedingungen sind nicht vollständig nachgewiesen. Die Niedrigpreis-Ausnahme ist nicht aktiviert. Ein gespeichertes positives regulatorisches Teilprüffeld ist kein Zertifikat. Rechtsbezug: Q001–Q003; der erneute direkte EUR-Lex-Abruf wurde bei dieser Erklärung durch eine Zugangsprüfung blockiert. Es wird daher kein neu geprüfter aktueller Rechtsstand behauptet.

### Welche Kosten werden minimiert?

Für die normalen Anlagenkomponenten wird die Investition auf jährliche Kapitalkosten umgerechnet:

\[
CRF(r,n)=\frac{r(1+r)^n}{(1+r)^n-1},\qquad
C_{Kapital}=K\times CAPEX\times CRF.
\]

`r` ist der jährliche reale Kalkulationszins, `n` die Lebensdauer. Vor der Multiplikation werden MW in kW beziehungsweise MWh in kWh umgerechnet, wenn die Preise diese Einheiten verwenden. Dazu kommen fixe Betriebskosten, variable Windkosten, Wasser und stündliche Netzbezugskosten. Für die Batterie gelten die separat übernommenen Funktionen einschließlich Ersatzinvestitionen und Restwert; sie wird nicht still durch die einfache Komponentenannuität ersetzt.

\[
\min C_{Jahr}=C_{Kapital}+C_{fix}+C_{variabel}
+a\sum_t p_tE_{Netz,t}+C_{Wasser}+C_{Batterie}.
\]

`a` ist der Annualisierungsfaktor. Bei einem vollständigen historischen Jahr ist er **1**. Bei kurzen historischen Software- oder Referenzläufen ist er Jahresstunden geteilt durch modellierte Stunden. Ein auf diese Weise hochgerechneter 168-Stunden-Lauf ist kein beobachteter Jahreslauf.

Der Strompreis kann negativ sein. Dann ist auch der entsprechende Importkostenbeitrag negativ; er ist keine Vergütung eines Stromexports. Emissionsfaktoren stehen nicht in dieser Kostenfunktion. Es gibt derzeit keinen dynamischen CO₂-Preis und keine zusätzliche betriebliche CO₂-Obergrenze.

### Was macht der Solver dabei?

Der Code übersetzt Kosten in Koeffizienten und physische Regeln in Gleichungen und Ungleichungen. Der Solver erhält diese zusammen mit Variablengrenzen. Er optimiert über das gesamte Stundenjahr; er entscheidet nicht unabhängig für jede Stunde, weil Speicher die Stunden koppeln.

Ohne Batterie sind die Variablen kontinuierlich: ein **lineares Programm, LP**. Mit Batterie kommt die Lade-/Entladeentscheidung als Ganzzahlbedingung hinzu: ein **gemischt-ganzzahliges lineares Programm, MILP**. PV, Wind und Elektrolyseleistung bleiben kontinuierlich; das Modell wählt keine ganzzahlige Zahl realer Turbinen.

Der Kern unterstützt Gurobi und SciPy/HiGHS. Bei SciPy ruft er ohne Batterie `linprog(method="highs")`, mit Batterie `milp` auf. Diese Schnittstellen und die Bedeutung von Solverstatus und Optimalitätslücke sind in der [LP-Dokumentation](https://docs.scipy.org/doc/scipy-1.17.0/reference/optimize.linprog-highs.html) beziehungsweise [MILP-Dokumentation](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.optimize.milp.html) beschrieben, Q014. Die konkret geprüften aktuellen Exporte nennen SciPy 1.17.1; die verlinkte Dokumentationsfassung ist 1.17.0. Ein bestimmter intern gewählter LP-Algorithmus wird hier nicht aus dem Namen HiGHS abgeleitet.

Der SciPy-MILP-Aufruf setzt eine relative Abbruchlücke von 0,0001, also 0,01 %. Die gespeicherte tatsächlich erreichte Lücke ist davon getrennt. „Optimal“ gilt im implementierten Modell und im Rahmen numerischer Toleranzen. Gleich günstige Lösungen können verschiedene Kapazitäten oder Betriebsverläufe besitzen. Das Modell kennt das gesamte Jahr im Voraus: **perfekte Voraussicht**, keine Wetter- oder Marktpreisprognose.

## 6. Welches Skript läuft wann, und welche Dateien entstehen?

Die Wetter- und Preisaufbereitung ist ein **vorgelagerter Arbeitsschritt**. Der normale GUI-Berechnenknopf wiederholt sie nicht. Er verwendet die bereits vorbereitete Stunden-CSV.

| Reihenfolge im aktuellen GUI-Auftrag | Skript/Funktion | Aufgabe und konkrete Weitergabe |
|---|---|---|
| Auswahl | [gui/research_workspace.py](../gui/research_workspace.py) | Standort, Jahr, Profil, Szenarien, Batterie und Untersuchung wählen. |
| Vorprüfung | [gui/model_adapter.py](../gui/model_adapter.py), `preflight_plan` | Dateibindung, Eingabe, Kalender, Quellen und Parameteränderungen prüfen. |
| Lauf sichern | [gui/jobs.py](../gui/jobs.py), `prepare_job` / `submit_job` | Eingangs-CSV, Quellen und Code in einen eigenen Laufordner kopieren; `cases.csv` enthält Basisfall und gegebenenfalls Varianten. Erst die Ausführung startet den Worker. |
| Fälle organisieren | [run_h2_sensitivity.py](../run_h2_sensitivity.py) | Auch beim reinen Basisfall verwendet. Schreibt die verwendete Fall-CSV nach `case_inputs/baseline.csv`; bei Varianten entsprechend andere Fallnamen. |
| Einzelfall rechnen | [run_single_site_h2.py](../run_single_site_h2.py), `run_single_site_h2` | Liest die Fall-CSV, bindet Standortparameter und prüft sie mit [h2_input_data.py](../h2_input_data.py). |
| Problem lösen | [opt_hydrogen_functions.py](../opt_hydrogen_functions.py), `optimize_hydrogen_system` | Baut LP/MILP, ruft den Solver, sammelt Kapazitäten, Betrieb, Kosten und abgeleitete Kennzahlen. |
| Ergebnis schreiben | `run_single_site_h2.py` | Schreibt `validated_input.csv`, `hourly_operation.csv` und `summary.csv`, ergänzt durch technische Laufbelege. |
| Unabhängig nachrechnen | [validate_h2_results.py](../validate_h2_results.py), mit [h2_battery_validation.py](../h2_battery_validation.py) | Prüft gespeicherte Bilanzen, Grenzen, Kosten, Zeitzuordnung und Quellen. Ergebnisse unter `validation/validation_checks.csv` und `validation_samples.csv`. |
| Laden und zeichnen | [gui/result_loader.py](../gui/result_loader.py), [gui/plotting.py](../gui/plotting.py), [gui/battery_plotting.py](../gui/battery_plotting.py) | Liest genau die ausgewählten gespeicherten Fälle und bereitet die Diagrammwerte auf. |

**Präzisierung gegenüber einer vereinfachten Ablaufbeschreibung:** Der aktuelle GUI-Weg ruft aus `run_h2_sensitivity.py` unmittelbar `run_single_site_h2.py` für jedes Szenario auf. [run_h2_scenarios.py](../run_h2_scenarios.py) ist ein alternativer nativer Szenarien-Stapelrunner, kein zwingender zusätzlicher Zwischenaufruf in jedem GUI-Auftrag.

Die Vorprüfung kann bei einer ausdrücklich gewählten Gurobi-Prüfung einen eigenen kleinen Lizenz-/Größentest ausführen. Das ist von einem wissenschaftlichen H₂-Lauf zu unterscheiden. Das reine Laden und Zeichnen gespeicherter Ergebnisse ruft keinen Optimierer auf.

Eine Sensitivität verändert den in `cases.csv` benannten Parameter und optimiert den betreffenden Fall erneut. Das Ergebnis wird in `sensitivity_comparison.csv` seinem eigenen Basisfall gegenübergestellt. Ein Liniendiagramm dieser gespeicherten Punkte erzeugt keine zusätzlichen Optimierungen zwischen den Punkten. In der historischen Namibia-Tabelle [h2_sensitivity_cases.csv](../input_data/h2_sensitivity_cases.csv) ist beispielsweise der Elektrolyseur-CAPEX im Basisfall 1.297 und in der Variante „minus 25 Prozent“ 972,75 EUR2023/kW. Das ist eine definierte Modellintervention, keine beobachtete Preisprognose.

## 7. Eine vollständige Beispielstunde und ihre Jahreskennzahl

Das folgende Beispiel stammt aus dem tatsächlichen Auftrag **20261026_111414UTC_77f1bd7725d0**, Hamburg, **2023, D0, S0, Batterie zugelassen**. Es sind gespeicherte Ergebnisse, keine erfundenen Demonstrationswerte. Der bei Beginn der Durchsicht noch laufende Auftrag endete am **26.10.2026 um 12:38:56 MEZ (11:38:56 UTC)** mit vier exportierten Fällen S0–S3 und dem Status `completed`. Sein abschließender gespeicherter [Validatorbericht in Tabellenform](../outputs_h2/gui_runs/20261026_111414UTC_77f1bd7725d0/runs/000_D0/runs/baseline/validation/validation_checks.csv) enthält **344 bestandene Prüfungen**. Der Auftrag wurde für diese Erklärung weder gestartet noch verändert. Die eigene lesende Nachrechnung ist von diesem bereits ausgeführten Validator getrennt.

Direkt öffnen: [verwendete Eingangs-CSV](../outputs_h2/gui_runs/20261026_111414UTC_77f1bd7725d0/runs/000_D0/runs/baseline/reference/validated_input.csv), [Stundenbetrieb](../outputs_h2/gui_runs/20261026_111414UTC_77f1bd7725d0/runs/000_D0/runs/baseline/reference/hourly_operation.csv), [Jahresergebnis](../outputs_h2/gui_runs/20261026_111414UTC_77f1bd7725d0/runs/000_D0/runs/baseline/reference/summary.csv).

**1. Januar 2023, 14:00–15:00 UTC = 15:00–16:00 Uhr in Hamburg.** Die Wetteraufbereitung dieser Stunde steht in Abschnitt 2. In der gemeinsamen D0-CSV, physische Zeile 17, stehen:

| Eingang | Wert |
|---|---:|
| PV-Kapazitätsfaktor | 0,0574685747 |
| Wind-Kapazitätsfaktor | 0,4361046561 |
| Strompreis | 23,53 EUR2023/MWh |
| Geforderte H₂-Lieferung | 416,666667 kg |
| Betrieblicher Netzfaktor | 157,90 kg CO₂e/MWh |

Die zugehörige Jahresoptimierung hat **84,578822 MW PV** und **7,604419 MW Wind** gewählt. Damit entsteht das verfügbare Stundenpotenzial:

\[
84{,}578822\times0{,}0574685747\times1h\approx4{,}860624\;MWh\quad(PV),
\]
\[
7{,}604419\times0{,}4361046561\times1h\approx3{,}316323\;MWh\quad(Wind).
\]

In dieser Stunde nutzt die Lösung beides vollständig und importiert zusätzlich **14,556512 MWh**. Die Batterie hat in diesem Fall optimale Größe null. Die gespeicherte Strombilanz lautet, rundungsbedingt dargestellt:

\[
4{,}860624+3{,}316323+14{,}556512
=21{,}984925+0{,}748534
\approx22{,}733459\;MWh.
\]

Die rechte Seite enthält Elektrolyse und Verdichtung. Daraus folgt:

- Produktion: 21,984925 MWh ÷ 0,0525 MWh/kg ≈ **418,760469 kg H₂**.
- Nach 0,5 % Verdichtungsverlust: **416,666667 kg H₂**.
- Lieferung: **416,666667 kg H₂**. In dieser konkreten Stunde bleibt der H₂-Bestand daher bei **13.053,089266 kg**.
- Netzstromkosten dieser Stunde: 14,556512 MWh × 23,53 EUR/MWh ≈ **342,51 EUR**.
- Betrieblicher Netzstrombeitrag: 14,556512 MWh × 157,90 kg CO₂e/MWh ≈ **2.298,47 kg CO₂e**.

**Der Emissionswert wird nach dem Dispatch berechnet.** Die Stromrechnung dieser Stunde enthält weiterhin nur den Strompreis; es wird kein CO₂-Preis hinzugefügt. Die verwendete Direct-Spalte wird aus der Original-CSV übernommen, g CO₂e/kWh und kg CO₂e/MWh sind numerisch gleich. Im aktuellen deutschen Jahr bleiben 24 vom Anbieter geschätzte Werte ausdrücklich gekennzeichnet. Der vollständige Quellen-, Qualitäts- und Systemgrenzennachweis steht ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).

Die Jahressumme des gespeicherten S0-Netzstrombeitrags beträgt **27.416.239,77 kg CO₂e**. Dividiert durch 3.650.000 kg gelieferten H₂ ergibt das **7,5113 kg CO₂e/kg H₂**. Dies ist ein Netzstrombeitrag, keine vollständige H₂-Lebenszyklusbilanz. Eine regulatorische Null in S1/S2 beschreibt eine andere Teilbewertung und ersetzt diesen Stundenproduktpfad nicht.

Bei einer Batterie mit positiven Flüssen ordnet [h2_battery_carbon.py](../h2_battery_carbon.py) der Netzladung den Faktor ihrer Ladestunde zu und verfolgt Bestand, Entladung und Verluste proportional weiter. Der unbekannte Anfangsbestand erhält keinen erfundenen Faktor null. Das Konto läuft über die gesamte Zeitreihe, bevor eine Grafik einen Tag auswählt. Seine Zuordnung wird nicht ein zweites Mal auf die bereits bilanzierten Anlagenemissionen addiert. Fachliche Definition: [Batterie-CO₂-Konto](DYNAMISCHE_EMISSIONEN.md).

**Vom Anlagenpreis zur Jahreskennzahl:** Im gleichen gespeicherten Beispiel hat der Elektrolyseur 48,005011 MW. Bei 1.297 EUR2023/kW, 3,30 % Zins und 30 Jahren beträgt der Annuitätenfaktor 0,05301748. Daraus folgen rund **3.301.000,93 EUR/a** Elektrolyse-Kapitalkosten und zusätzlich **969.701,21 EUR/a** fixe Elektrolyse-OPEX.

Die Summe sämtlicher Kostenbeiträge beträgt **17.323.572,07 EUR/a**. Es gilt:

\[
LCOH=\frac{jährliche\ Modellkosten}{jährlich\ gelieferte\ H₂\!\text{-}Menge}
=\frac{17.323.572{,}07\;EUR/a}{3.650.000\;kg/a}
=4{,}746184\;EUR/kg.
\]

Der Nenner ist die **gelieferte**, nicht die vor Verdichtungsverlust produzierte Menge. Weil die Lieferung im Lauf festliegt, führt die Minimierung der Jahreskosten zugleich zum kleinsten LCOH. Das belegt weder Verkaufspreis noch Gewinn oder Investitionsrentabilität.

## 8. Wie werden daraus genau die Diagramme?

Ein Diagramm ist eine Darstellung gespeicherter Zahlen. Es ist kein neuer Optimierungsschritt.

| Ansicht | Quelldatei und verwendete Größe | Verarbeitung bis zur Grafik |
|---|---|---|
| LCOH | `summary.csv`, `lcoh_eur_per_kg_h2` | `lcoh_figure` zeichnet den gespeicherten Quotienten als Balken. |
| Anlagenkapazitäten | `summary.csv`, Kapazitätsfelder | `capacity_figure`: elektrische Leistungen in MW; H₂-Kapazität kg ÷ 1.000 als t; Batterieenergie separat in MWh. |
| Kostenbestandteile | `summary.csv`, jährliche Einzelkosten und gelieferte H₂-Menge | `cost_components_figure` summiert die benannten Komponentengruppen und teilt jede durch dieselbe Jahreslieferung. |
| Strom im Stundenverlauf | `hourly_operation.csv`, PV/Wind am Bus, Netz, Batterieflüsse, Prozessbedarf | `hourly_frame` wählt die vorhandenen Intervalle; `hourly_figure` beziehungsweise `battery_operation_figure` zeichnet genau diese Stundenmengen. |
| Produktion und Lieferung | `hourly_operation.csv`, `h2_production_kg`, `h2_demand_kg` | kg ÷ 1.000 ergibt t je Stundenintervall. Produktion vor Verlust ist gesondert bezeichnet. |
| H₂- und Batteriebestand | `hourly_operation.csv`, beide Bestandsfelder | Darstellung am Stundenende `t + 1 h`; H₂ in t, Batterie in MWh. |
| Betriebskennzahlen | gespeicherte Stundenwerte | `derived_operational_metrics` in `gui/result_loader.py` bildet Summen und Quotienten, z. B. Netz-MWh/a oder Elektrolyse-Volllaststunden. |
| Emissionen | native oder ausdrücklich separat neu bewertete Betriebsergebnisse | `emissions_figure` stellt betriebliche und regulatorische Teilbilanz getrennt dar. |

Im Beispiel ergibt der Netzstromanteil des Kostenbalkens **5.809.079,40 EUR/a ÷ 3.650.000 kg/a = 1,591529 EUR/kg**. Der ganze Balken addiert sich aus PV/Wind 1,466351, Elektrolyse 1,170055, Kompressor 0,257442, H₂-Speicher 0,208184, Netz 1,591529 und Wasser 0,052623 EUR/kg. Die Batterie trägt hier null Kosten bei, weil der Solver null Kapazität gewählt hat.

![Aus vorhandenen Ergebnissen mit der bestehenden GUI-Funktion gezeichnete Kostenbeiträge](C:/Forschungsarbeit/Opt_H2_Meric-h2/docs/literatur/materialien/modellerklaerung_20261026/Kostenbeispiel.png)

Für den Tagesverlauf werden die 24 gespeicherten Intervalle des 1. Januar 2023 ausgewählt. Links sind elektrische Zuflüsse und Prozessbedarf, daneben H₂-Produktion und Lieferung, danach die beiden getrennten Speicherbestände. Die Batterie-Nulllinie bedeutet hier **„als Option berücksichtigt, optimale Größe null“**.

![Bestehende GUI-Darstellung des gespeicherten Stundenbetriebs](C:/Forschungsarbeit/Opt_H2_Meric-h2/docs/literatur/materialien/modellerklaerung_20261026/Stundenbeispiel.png)

[Stundengrafik in voller Größe](literatur/materialien/modellerklaerung_20261026/Stundenbeispiel.png). Beide Grafiken wurden für diese Erklärung aus demselben gespeicherten S0-Fall mit den bestehenden Plotfunktionen erzeugt. Die 24 Stunden und acht dargestellten wissenschaftlichen Datenspalten wurden exakt gegen den nativen Stundenexport abgeglichen. Das ist keine neue wissenschaftliche Modellrechnung und keine Browserprüfung.

`remember_figure` in [gui/app.py](../gui/app.py) erzeugt aus der Matplotlib-Figure PNG und SVG für den Download. Die parallel herunterladbare `figure_data.csv` enthält die Grafikdatentabelle einschließlich Auswahl und Beschriftungsbezug. Ohne Download muss keine fertige PNG-Datei im Ergebnisordner liegen: Die GUI kann die Abbildung im Arbeitsspeicher erzeugen.

Bei einer späteren Emissionsneubewertung behält der Loader das ursprüngliche Ergebnis gesondert. Er bewertet denselben gespeicherten Netzbezug mit der ausdrücklich gewählten Faktorreihe. Das ist keine erneute Kostenoptimierung; eine neue Emissionszahl darf nicht als damals optimiertes Ergebnis ausgegeben werden.

## Was gilt bei den historischen Fällen anders?

| Weg | Eingaben und Aufbereitung | Was beim Erklären erhalten bleiben muss |
|---|---|---|
| Aktuelle EU-Studie 2023 | Gelieferte Wetter-/SMARD-/Ember-/Electricity-Maps-CSVs → `eu_local_2023.py` und `prepare_eu_local_2023.py` → sechs Stundeninputs | 8.760 Stunden; Technik EUR2023; Finanzierung 2021; Batterie vorläufig EUR2025. |
| Historische EU-Studie 2024 | `acquire_eu_historical_sources.py` archivierte Wetter- und Marktantworten; `prepare_eu_historical_data.py` bereitete sie auf; `prepare_eu_static_inputs.py`, `prepare_electricitymaps_emission_factors.py` und `prepare_eu_dynamic_inputs.py` gehören zu den getrennten historischen Freigabe-/Bewertungsständen | 8.784 Stunden; Spanien damals REData-Spotindikator 600; Preisumrechnung EUR2024 → EUR2023; ursprüngliche und später bewertete Emissionen unterscheiden. |
| Namibia-Referenz | `prepare_single_site_h2_input.py`: PVGIS-TMY, standort-/länderbezogene Proxys und dieselben Ertragsbausteine → [namibia_input_1deg.csv](../outputs_h2/namibia_case_study/namibia_input_1deg.csv) | Ausgewählte Wettermonate 2007–2016, technischer 2025-Index, 8.760 Stunden; im betrachteten Referenzfall 128 EUR/MWh konstant, 220 kg CO₂e/MWh und 11 % WACC. Keine Übertragung der EU-2023-Quellen oder ihrer Batterieoption auf diesen Altfall. |

Der aktuelle GUI-Knopf verwendet auch in Namibia die bereits gespeicherte Stunden-CSV. Er beschafft kein neues TMY. Ein erneuter Wetterabruf würde nicht automatisch den ursprünglichen Abruf rekonstruieren. Die unklare Preisjahreinordnung des historischen Namibia-Proxys bleibt eine Grenze; [Fallstudiendokument](fallstudien/FALLSTUDIE_NAMIBIA.md). Die heutige Erklärung ersetzt keine vollständige Wiederbeschaffung historischer Rohdaten oder archivierter Softwarestände.

Die frühe LP-Stufe und die spätere Batterie-Erweiterung gehören zu unterschiedlichen Entwicklungsständen. Die Methodik beschreibt den LP- und den MILP-Pfad im Abschnitt zum Modellkern. Ebenso ist der Hinweis „keine neuen 2023-Jahresoptimierungen“ im Eintrag vom 25.10. eine Aussage über diesen damaligen Arbeitsstand; am 26.10. sind reale 2023-Einzelergebnisse hinzugekommen. Diese Unterschiede werden nicht rückwirkend umetikettiert.

## Was wurde für diese Erklärung tatsächlich geprüft?

Die Prüfung umfasste die aktuellen Aufbereiter, Standortparameter, beide Solverpfade, Batterie- und H₂-Gleichungen, Runner, unabhängigen Validator sowie Loader und Diagrammfunktionen. Zusätzlich wurden die sechs 2023-Inputs und **15 gespeicherte Einzelergebnisse** nachgerechnet: Hamburg 2023 S0–S3; Hamburg 2024 S0–S3 mit Batterieoption; Huelva 2024 S0–S3 ohne Batterie; Namibia S0–S2.

**346 gezielte Datei- und Rechenprüfungen bestanden**, darunter Originalhashes, 105.120 Wetterfeldwerte, Preis-/Faktorübernahme, Lieferprofile, Strom- und H₂-Bilanzen, zeitliche Mengenkorrelation, Komponentenannuitäten, Stundenprodukte und LCOH. Die Prüfung las 94 gebundene Dateien; diese änderten sich während der Prüfung nicht. Sechs zentrale aktuelle Codedateien stimmten mit den eingefrorenen Kopien des neuen Hamburger Auftrags überein. Die gespeicherten Validatorberichte wurden gelesen, nicht neu ausgeführt. Die eigene Nachrechnung ist eine gezielte Erklärungskontrolle, keine neue vollständige Modellvalidierung.

Ausgeführt wurden ausschließlich die beigefügten [Nachrechnung](literatur/materialien/modellerklaerung_20261026/audit.py) und [Grafikreproduktion](literatur/materialien/modellerklaerung_20261026/plot_trace.py) mit `python -B`; [Rechennachweis](literatur/materialien/modellerklaerung_20261026/evidence.txt), [Grafiknachweis](literatur/materialien/modellerklaerung_20261026/plot_trace.txt). Beim Laden und Zeichnen waren neue Prozesse und Netzverbindungen im Prüfsystem blockiert. Kein Optimierer, keine Wetter-Ertragsneuberechnung und kein Datendownload wurden durch diese Erklärung gestartet. Modellcode, Eingänge und gespeicherte wissenschaftliche Resultate wurden nicht geändert.

Die Originalpublikationen sämtlicher Kostenannahmen wurden in diesem Auftrag nicht erneut vollständig auditiert. Die aktuellen Werte wurden im Code und in konkreten Laufparametern gelesen; die vorhandenen Quellen- und Einschränkungsverweise wurden erhalten. Dateiintegrität, rechnerische Konsistenz, Solveroptimalität und empirische Eignung bleiben verschiedene Prüfungen.

## Ein möglicher Einstieg in das Gespräch mit dem Betreuer

„Ich untersuche eine modellierte Anlage, die eine vorgegebene stündliche Menge Wasserstoff liefern muss. Dafür bereite ich historische Wetter- und Strompreisdaten auf. Aus dem Wetter berechne ich normierte PV- und Windprofile. Das Optimierungsmodell entscheidet anschließend gemeinsam über Anlagenkapazitäten, Speicher und Stundenbetrieb. Es minimiert die jährlichen Kosten und hält Strombilanz, Wasserstoffbilanz, Kapazitätsgrenzen und die ausgewählten zeitlichen Strommengenregeln ein. Der gespeicherte Netzbezug wird mit stündlichen Emissionsfaktoren bewertet. Kosten, Betrieb und Teilbilanzen werden unabhängig nachgerechnet; die Diagramme entstehen unmittelbar aus diesen gespeicherten Tabellen. Meine Aussagen gelten für diese Modellgrenzen und Annahmen, insbesondere die bisher angenommene H₂-Lieferung, perfekte Voraussicht und die begrenzte regulatorische und ökologische Bewertung.“
