# Analysen der Wasserstoffherstellung und Empfehlungen für den Forschungsbeitrag

Stand: 10. Oktober 2026. Bewertet wurden die beiden bereitgestellten Papers und das tatsächlich vorhandene Modell unter `C:/Forschungsarbeit/Opt_H2_Meric-h2`. Es wurden keine Modellparameter geändert und keine neuen Optimierungsläufe ausgeführt.

## 1. Empfehlung

Der aussichtsreichste nächste Beitrag ist die **Quantifizierung des wirtschaftlichen Werts zeitlich flexibler H2-Lieferverträge bei begrenztem Wasserstoffspeicher unter monatlicher und stündlicher Stromkorrelation**. Ein kontrollierter Vergleich identischer Lieferfenster zu unterschiedlichen Tageszeiten kann als Einstieg dienen. Entscheidend ist anschließend die gemeinsame Wirkung von Vertragsflexibilität, Speichergrenze und Korrelationsregel.

Diese Fragestellung geht über die bereits untersuchten exogenen Nachfrageprofile, Kostenparameter und frei skalierbaren Anlagen hinaus. Sie kann beantworten, wie viel Speicher ein flexibler Vertrag ersetzt, wann Stundenkorrelation besonders teuer wird und welche Lieferbedingungen unter einem vorgegebenen Speicherbudget überhaupt erfüllbar sind. Das ist eine Abgrenzung gegenüber den beiden untersuchten Papers; eine erstmalige Behandlung in der gesamten Literatur ist damit nicht bewiesen.

## 2. Quellenumfang und Begriffe

Die bereitgestellten PDFs sind Bildscans. Die relevanten Seiten, Figuren und Tabellen wurden visuell gelesen. Seitenangaben sind 1-basierte PDF-Seiten, nicht die gedruckte Journal-Paginierung.

- **Brandt et al. (2024):** 11 PDF-Seiten, Nature Energy 9, 703–713; [Verlagsseite](https://www.nature.com/articles/s41560-024-01511-z). Zusätzlich wurde das offizielle, 23-seitige [Supplement](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41560-024-01511-z/MediaObjects/41560_2024_1511_MOESM1_ESM.pdf) geprüft, insbesondere Supplementary Note 2, Fig. S2 und Tab. S1.
- **Terlouw et al. (2026):** 19 PDF-Seiten, Energy & Environmental Science 19, 4759–4777; [DOI](https://doi.org/10.1039/d6ee01125j). Das Supplement war beim Zugriff nicht zugänglich (HTTP 403). Zusatzanalysen werden daher nur in dem Umfang beschrieben, den der geprüfte Haupttext belegt. Öffentliche Autoren-Skripte wurden ergänzend gelesen, nicht ausgeführt; ihre Detailangaben ersetzen keine Prüfung des Supplements.
- **Eigenes Modell:** aktuelle Methodik, Forschungsplan, Fallstudiendokumentation, Konfiguration, Optimierungskern, Sensitivitätsmodule und veröffentlichte Ergebnis-CSV wurden read-only geprüft.

Ein **Szenariovergleich** verändert beispielsweise die zulässige Stromversorgung. Eine **Sensitivitätsanalyse** verändert Eingangsparameter und untersucht die Ergebnisreaktion. Eine **Unsicherheitsanalyse** benötigt zusätzlich begründete Verteilungen oder andere explizite Unsicherheitsannahmen. Ein Zukunftsszenario ist keine Wahrscheinlichkeitsprognose. Diese Verfahren dürfen nicht gleichgesetzt werden.

## 3. Brandt et al. (2024)

### 3.1 Modell und Hauptanalysen

Das Paper untersucht direkt die Versorgung mit Wasserstoff am Anlagenstandort. Ein lineares Optimierungsmodell bestimmt gleichzeitig Kapazitäten und stündlichen Betrieb eines Jahres für PV, Onshore-Wind, PEM-Elektrolyse, Kompressor und H2-Druckspeicher. Die H2-Abnahme ist vorgegeben. Eine linearisierte Teillastkennlinie des Elektrolyseurs wird berücksichtigt. Hauptkennzahlen sind **On-site hydrogen supply cost (OHSC)**, produktionsbezogene Emissionsintensität, ein Additionality-Index und ein Temporal-correlation-Index. OHSC umfasst Standortproduktion, Verdichtung und Speicherung; es ist keine vollständige externe Lieferkette. Beleg: PDF-S. 2–3 und 8–9, Fig. 1–2, Methods.

| Analyse | Inhalt | Fundstelle |
|---|---|---|
| Stromversorgung und Regulierung | Renewable mit stündlicher EE-Deckung gegen Mix mit frei nutzbarem Netzstrom; ergänzend Balance mit monatlicher Bilanz und RES Share mit mindestens 90 % jährlicher potenzieller EE-Deckung | PDF-S. 2–7, Fig. 3–5 |
| Strompreisstudie | Kosten, Emissionen, EE-Anteil, Kapazitäten und Volllaststunden bei unterschiedlichen konstanten Netzpreisen | PDF-S. 4–5, Fig. 4 |
| Standortstudie | 20 europäische Standorte mit unterschiedlichen PV-/Windprofilen | Supplement PDF-S. 3–5, Fig. S1 |
| Wechselwirkung Preis und Standort | Zweidimensionale Karten der Kostenunterschiede zwischen Versorgungsszenarien | Supplement PDF-S. 13–14, Fig. S5–S6 |
| Kosten- und Emissionszerlegung | Kostenanteile sowie bewertete Emissionen bei unterschiedlichen Netzfaktoren | PDF-S. 5; Supplement PDF-S. 12, Fig. S4 |
| Wettbewerbsfähigkeit | Vergleich mit grauem H2, einschließlich Erdgaspreisvariation 0,01–0,29 EUR/kWh bei festem CO2-Zertifikatspreis | PDF-S. 9; Supplement PDF-S. 18, Tab. S5 |

RES Share ist eine von den Autoren untersuchte alternative Lockerung. Es darf nicht mit dem monatlichen Übergangsszenario gleichgesetzt werden. Das Paper beschreibt die damalige Regulierung; diese Analyse ist keine gesonderte Prüfung der aktuellen Rechtslage.

### 3.2 Globale Sensitivitätsanalyse

Brandt führt eine **varianzbasierte globale Sobol-Analyse** durch. First-order-Indizes erfassen Einzeleffekte, Total-Indizes zusätzlich Wechselwirkungen. Berichtet werden **neun Parametergruppen**, 10.000 Samples und 110.000 Optimierungsprobleme pro Renewable-/Mix-Szenario. Kontinuierliche Eingänge werden über ihre Bereiche gleichverteilt angenommen; Standorte und Nachfrage werden diskret abgebildet. Beleg: Supplementary Note 2, PDF-S. 6–10, Fig. S2, Tab. S1.

| Parametergruppe | Variierter Bereich |
|---|---|
| EE-Verfügbarkeit/Standort | 20 Standorte; Summe potenzieller PV- und Wind-Volllaststunden 1.811–4.767 h/a |
| Realer WACC | EE-Anlagen 2–8 %; H2-System 4–10 % |
| EE-CAPEX | PV 600–1.242 EUR/kW; Wind 1.212–2.347 EUR/kW |
| Elektrolyse-CAPEX | 804–1.790 EUR/kW |
| Elektrolyse-Strombedarf bei Nennlast | 49–56 kWh/kg H2 |
| Speicher-/Kompressor-CAPEX | Speicher 454–1.013 EUR/kg Kapazität; Kompressor 741–8.414 EUR/kW |
| Netzstrompreis | 0,02–0,58 EUR/kWh |
| Netz-Emissionsintensität | 0,01476–0,74376 kg CO2eq/kWh |
| Nachfrageprofil | Zehn synthetische Profile mit gleichem durchschnittlichem Bedarf von 10 t H2/Tag |

Alle Kosten sind in EUR 2023. Die Nachfrageprofile umfassen bereits Tages-, Nacht- und Wochenunterschiede sowie stark gebündelte Abnahme. **Eine bloße Nachfrageprofilvariation wäre deshalb keine neue Abgrenzung zu Brandt.** Saisonale/monatliche Nachfragevariation wird im Supplement ausgeschlossen.

Die EE-Verfügbarkeit dominiert die Kosten des Renewable-Szenarios. Im Mix-Szenario sind EE-Verfügbarkeit und Netzpreis zentrale Kostentreiber; Preis und seine Wechselwirkung mit Netz-Emissionsintensität prägen die bewerteten Emissionen. Daraus folgt keine allgemeine Bedeutungslosigkeit anderer Faktoren: Die Rangfolge gilt für das Modell und die gewählten Unsicherheitsbereiche.

### 3.3 Für das eigene Modell wichtige Grenzen

Netzpreis ist je Lauf ein konstanter Skalar, der Netz-Emissionsfaktor ein Jahresmittel. Die Wetterprofile werden über vier Jahre zeitpunktweise gemittelt; das ist keine Auslegungsprüfung in einzelnen Extremwetterjahren. Die Emissionsintensität wird für das Kostenoptimum bewertet, ohne umfassende Anlagen-LCA oder bindende physische Emissionsobergrenze.

Das monatliche Balance-Szenario verwendet zwölf gleich lange Blöcke von jeweils 730 Stunden und potenzielle EE-Erzeugung. Dein Modell verwendet für die EU-Fälle echte lokale Kalendermonate und eine gesondert dokumentierte Mengenallokation. Das ist eine methodische Verbesserung der Zeitabbildung, allein aber ein begrenzter wissenschaftlicher Beitrag. Beleg: Brandt PDF-S. 9, Gl. 13–14; eigene Methodik.

Im beschriebenen Brandt-Modell fehlen endogene H2-Lieferverträge sowie unabhängige absolute Speicher-/Anschlussbudgets. Anlagen verschiedener Regulierungsregime werden jeweils neu ausgelegt; eine gemeinsame Investitionsplanung über einen Regimewechsel wird nicht durchgeführt.

## 4. Terlouw et al. (2026)

### 4.1 Modell und Hauptanalysen

Terlouw untersucht **Ammoniak**, wobei PEM-Elektrolyse Wasserstoff als Zwischenprodukt liefert. Die Ergebnisgrößen sind Kosten je Tonne NH3 und Umweltwirkungen je Tonne NH3. Sie dürfen nicht durch eine einfache Umrechnung des H2-Gehalts zu eigenständigen Wasserstoffgestehungskosten gemacht werden: Luftzerlegung, Haber-Bosch-Anlage und deren Betriebsanforderungen gehören zur Systemgrenze.

Das stündliche MILP optimiert Auslegung und Betrieb von Netz-, Hybrid- und Offgrid-Systemen. Die nominale Ammoniakproduktion beträgt 20 t/Tag beziehungsweise 7.300 t/Jahr. HB-Mindestlast und kontinuierlicher Betrieb beeinflussen H2-Produktion und Speicherbedarf. Rund 13.000 Konfigurationen werden global untersucht, ergänzt um zehn regionale Fallstudien. Beleg: PDF-S. 3–7, Fig. 1–2, Tabellen 1–2.

| Analyse | Inhalt | Fundstelle |
|---|---|---|
| Globale Standort-/Konfigurationsanalyse | Kosten, Lebenszyklus-GHG und optimale Auslegung von Netz, Hybrid und Offgrid | PDF-S. 7–9, Fig. 3, Tab. 3 |
| Vertiefte Fallstudien | Zehn Standorte; zusätzlich Hybrid-green mit einer NH3-Lebenszyklus-GHG-Grenze | PDF-S. 7, 9–11, Fig. 2, 4–5 |
| Kostenbeitragsanalyse | Strom, Erneuerbare, PEM, H2-Speicher, Batterie, HB, Luftzerlegung, Ersatz und Betrieb | PDF-S. 9–10, Fig. 4 |
| Umweltbeitragsanalyse | Betrieb und Anlagenherstellung; neben GHG weitere Umweltindikatoren | PDF-S. 10–12, Fig. 5–6 |
| Strom-GHG-Schwellen | NH3-GHG in Abhängigkeit von Stromfaktor und spezifischem Strombedarf | PDF-S. 11, Fig. 5b |
| Zukunft 2050 | Technikkosten, Effizienz und prospective LCA auf einem REMIND-Pfad unter 2 °C | PDF-S. 6 und 12–13, Fig. 7 |

Die Strompreise folgen landesspezifischen Tarifen mit zwei Tagesblöcken; nachts wird im Basisfall ein Preisabschlag von 20 % angesetzt. Das ersetzt keine historische stündliche Day-Ahead-Reihe. Die Studie enthält eine attributionale cradle-to-gate-LCA, die dein gegenwärtiges H2-Modell nicht nachbildet.

### 4.2 Lokale Sensitivitätsanalyse

Die Autoren ändern jeden Parameter einzeln um **relativ −20 % und +20 %** und optimieren erneut. Die Studie betrachtet Australien, China und USA, jeweils mit Netz-, Hybrid- und Offgrid-Konfiguration. Ergebnisgröße ist die relative Änderung der jährlichen NH3-Systemkosten. Beleg: PDF-S. 13–14, Abschnitt 3.4, Fig. 8.

Die zehn variierten Faktoren sind:

1. WACC,
2. Netzstrompreis,
3. PEM-Wirkungsgrad,
4. PV-Kapazitätsfaktor,
5. Wind-Kapazitätsfaktor,
6. PV-CAPEX,
7. Wind-CAPEX,
8. Haber-Bosch-CAPEX,
9. PEM-CAPEX,
10. Batterie-Energie-CAPEX in EUR/kWh.

WACC ±20 % bedeutet nicht ±20 Prozentpunkte. Beim PEM-Wirkungsgrad von 62 % ergeben sich 49,6 % und 74,4 %. Weil der Strombedarf invers zum Wirkungsgrad ist, entspricht dies **+25 % beziehungsweise −16,7 % spezifischem Strombedarf**, nicht einer symmetrischen ±20%-Strombedarfsvariation. Diese Endpunkte sind arithmetische Ableitungen aus der angegebenen Regel.

PEM-Wirkungsgrad und, bei Netzversorgung, Strompreis sind starke Einflussgrößen. Offgrid reagiert stärker auf Finanzierung und Technologie-CAPEX. Eine tatsächlich getestete Lebensdauervariation ist in Fig. 8 und der expliziten Parameterliste nicht dokumentiert; ebenso ist H2-Speicher-CAPEX dort kein eigener OAT-Faktor.

### 4.3 Zusätzliche Sensitivitäten

| Faktor | Berichtete Variation | Abgrenzung zu reinem H2 |
|---|---|---|
| HB-Mindestlast | 0–50 %, Basis heute 30 %, im Zukunftsszenario 20 % | Flexibilitätsrestriktion der Ammoniaksynthese |
| HB-Anlagengröße und Kostendegression | 100 statt 20 t NH3/Tag; CAPEX-Skalierungsexponent 0,6–1 | Kein Nachweis von Elektrolyseur-Größenvorteilen |
| Tag-/Nachtpreisunterschied | 0–50 %, Basis 20 % Nachtabschlag | Einfluss vereinfachter Tarifstruktur |

Beleg: PDF-S. 4 und 13–14, Abschnitte 3.4.1–3.4.3. Der Haupttext verweist hierfür auf SI C1.1–C1.3. Das Supplement selbst wurde nicht zugänglich; seine vollständigen Tabellen und Abbildungen sind daher nicht unabhängig geprüft.

Terlouw berichtet **keine probabilistische Unsicherheitsanalyse**. Räumliche Variation, OAT-Bänder und ein deterministischer Zukunftspfad sind keine Monte-Carlo-Verteilung. Das wird in der Diskussion ausdrücklich als Grenze benannt (PDF-S. 16–17).

## 5. Was dein Modell bereits geleistet hat

Die aktive EU-Fallstudie umfasst Hamburg–Moorburg und Huelva–La Rábida mit tatsächlichen Wetter-/Day-Ahead-Reihen 2024, allen 8.784 Stunden, gemeinsamer Kostenbasis EUR 2023 und dokumentierten komponentenspezifischen Finanzierungsproxies. Das Modell optimiert PV, Wind, PEM, Kompressor und 300-bar-Druckspeicher bei stündlicher Pflichtlieferung.

| Bereits durchgeführt | Umfang und Aussage |
|---|---|
| EU-Regelvergleich | Sechs D0-Basisfälle für zwei Standorte und S0/S1/S2 |
| Exogene Nachfrageprofile | D0 konstant; D1 täglich 08–20 Uhr; D2 werktags 08–20 Uhr; zwölf zusätzliche Fälle bei gleicher Jahresmenge |
| Ökonomische OAT | Preisoffset ±20 EUR/MWh, WACC ±1 Prozentpunkt, PEM-CAPEX ±25 %, PEM-Strombedarf ±10 %; 48 Varianten |
| Weiteres harmonisiertes OAT-Programm | Preis, Finanzierung und weitere Komponenten-CAPEX über Namibia/Hamburg/Huelva; 144 Kombinationen laut Dokumentation |
| H2-Jahresmenge | 50/75/100/125/150 % über zwei EU-Standorte, drei Profile und drei Regelszenarien; 90 neu gelöste Fälle |

Quelle: [EU-Fallstudie](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md), insbesondere Abschnitte 13, 17–18b und 24; [Methodik](../MODELL_UND_METHODIK.md). Die Programme überschneiden sich; ihre Fallzahlen dürfen nicht ohne Bereinigung zu einer Zahl einzigartiger Versuche addiert werden.

Die Jahresmengenanalyse zeigt die erwartete Homogenität: Lineare, größenunabhängige Kosten und frei skalierbare Kapazitäten führen zu `C(fQ)=fC(Q)` und konstantem minimalem `LCOH`. Die 90 Fälle bestätigen das numerisch. **Weitere reine Mengensweeps liefern deshalb keine Analyse realer Größenvorteile.** Absolute Kapazitätsgrenzen ermöglichen Engpass- und Größenwirkungen, allein jedoch keine Kostendegression. Für sinkende spezifische Kosten braucht es etwa Projektfixkosten oder empirisch begründete Kostendegression; auch diskrete Modulgrößen können die Größenabhängigkeit verändern.

Ein weiterer wichtiger Unterschied: EU-Betriebsemissionen werden derzeit mit statischen nationalen Jahresfaktoren bewertet. Der Emissionsfaktor beeinflusst keine Zielfunktion oder bindende Emissionsrestriktion. Eine reine Faktorvariation ändert daher die berichteten Emissionen, nicht die Kostenoptimierung. Regulatorische elektrische Nullwerte unter S1/S2 sind weder physische Emissionsfreiheit noch vollständige RFNBO-Zertifizierung.

### Vorhandene Ergebnisse als Motivation

Die folgenden Werte wurden aus der vorhandenen `demand_profile_comparison.csv` abgelesen beziehungsweise als S2 minus S1 nachgerechnet; sie sind keine neuen Solverläufe.

| Standort, Profil | Monatlich: EUR/kg | Stündlich: EUR/kg | Mehrkosten Stundenkorrelation: EUR/kg | Optimaler H2-Speicher bei Stundenkorrelation |
|---|---:|---:|---:|---:|
| Hamburg D0 | 5,5641 | 7,1859 | 1,6218 | 126,54 t |
| Hamburg D1 | 5,5777 | 7,2083 | 1,6306 | 128,50 t |
| Hamburg D2 | 5,7700 | 7,4225 | 1,6526 | 144,05 t |
| Huelva D0 | 4,8640 | 6,4696 | 1,6056 | 34,00 t |
| Huelva D1 | 4,8415 | 6,4080 | 1,5665 | 30,75 t |
| Huelva D2 | 5,0930 | 6,8340 | 1,7409 | 52,02 t |

Diese Speichergrößen sind optimierte Modellentscheidungen, keine nachgewiesenen realen Standortmöglichkeiten. Die schwache Kostenreaktion auf D1 bei frei wählbarem Speicher motiviert die Hypothese, dass Speicher die Wirkung des Lieferprofils abpuffert. **Die Tabelle beweist diese Erklärung noch nicht**; ein Speicherlimit und kontrollierte Nachfrageänderungen können sie prüfen.

## 6. Priorisierte neue Analysen

### Priorität 1: Wert flexibler H2-Abnahme bei begrenztem Speicher

**Forschungsfrage:** Wie verändern vertraglich erlaubte Lieferfenster und absolute H2-Speicherbudgets die Mehrkosten stündlicher gegenüber monatlicher Stromkorrelation?

Ein kompakter Versuchsplan kann D1 als feste Referenz nutzen. Tages- und Jahresmenge bleiben unverändert. Die tatsächlich gelieferte Stundenmenge wird zur Entscheidungsvariable; die maximal zulässige stündliche Lieferung bleibt in allen Vertragsvarianten gleich. Verglichen werden verschachtelte zulässige Lieferfenster, beispielsweise:

- 08–20 Uhr: Referenz, durch Tagesquote und Stundenobergrenze wieder die bestehende D1-Lieferung;
- 04–24 Uhr: erweitertes Lieferfenster;
- ganzer lokaler Tag: größere zeitliche Wahlfreiheit bei gleicher Tagesquote.

Damit ist jede Referenzlösung auch im weiteren Fenster zulässig. Sinkende Kosten lassen sich dann als Wert zusätzlicher Flexibilität interpretieren. Die bereits vorhandenen Profile D0/D1/D2 sind dagegen keine ineinander geschachtelten Flexibilitätsmengen. Abnehmerseitige Umsetzbarkeit und mögliche Vergütung müssen als Vertragsannahmen dokumentiert werden; ohne ein Kundenprozessmodell sind die berechneten Einsparungen eine wirtschaftliche Obergrenze für eine mögliche Flexibilitätsvergütung.

**Illustratives Startdesign, noch keine empirisch begründeten Speicherbudgets:** Zwei Standorte × S1/S2 × drei Vertragsfenster × fünf Speicherstufen = **60 Jahresfälle**. Speicherstufen beispielsweise 0, 6, 24 und 72 Stunden mittlerer Referenzabnahme sowie unbeschränkt. Bei Q=3.650.000 kg und T=8.784 h entspricht eine Speicherstunde 415,528 kg; die positiven Grenzen betragen etwa 2,49 / 9,97 / 29,92 t. Die Nullstufe ist ein Stressfall. Ein kleiner Pilot sollte zeigen, wo das Raster verfeinert werden muss.

Für diesen Versuch benötigt das Modell eine variable Lieferung mit Tagesquoten, Fenster-/Stundenobergrenzen und eine neue absolute Kapazitätsrestriktion `K_H2 <= S_max`. Beide Solver, Runner, Metadaten und unabhängiger Validator sind entsprechend zu erweitern. Ortszeit, 23-/25-Stunden-Tage und die unveränderte Jahresmenge müssen ausdrücklich geprüft werden. Heute sind diese Funktionen nicht implementiert.

**Auswertung:** LCOH; Regelprämie `LCOH(S2)-LCOH(S1)`; Kostenersparnis flexibler gegenüber fester Lieferung; ersetzte Speicherkapazität; PV-/Wind-/PEM-Auslegung; Netzbezug; Abregelung; nicht erfüllbare Kombinationen. Eine Interaktionskennzahl ist die Änderung der Regelprämie durch die Vertragsöffnung. Unzulässige Fälle sind Ergebnisse und dürfen nicht durch unbemerktes Aufweichen der Lieferung verschwinden.

### Priorität 2: Ursache des Standortvorteils zerlegen

**Forschungsfrage:** Wie viel des Hamburg-/Huelva-Kostenunterschieds erklärt im Modell Wetter, Strompreis oder Finanzierung, und wie wirken diese Größen zusammen?

Mit unverändertem LP können die zwei Wetterprofile, zwei Preisreihen und zwei Finanzierungssätze zu einem vollständigen **2³-Design** kombiniert werden. Bei S1/S2 sind das 16 synthetische Fälle für eine festgelegte Nachfrage. Ein gemeinsamer Kalender und eine unveränderte Nachfrage vermeiden zusätzliche Unterschiede. Reihen und Quellen müssen als bewusst gemischte Gegenfaktoren gekennzeichnet werden; sie bilden keine realen Standorte ab.

Auswerten lassen sich die Standortdifferenz, konditionale Faktorwirkungen und Interaktionen. Eine Shapley-Zerlegung kann den Unterschied unter Berücksichtigung der Wechselwirkungen aufteilen. Das ist eine Erklärung innerhalb des Modells, keine statistische Kausalidentifikation der realen Länder. Der heutige reine Standortvergleich verändert Wetter, Preis und WACC gleichzeitig und liefert diese Zerlegung noch nicht.

### Priorität 3: Anschlussgrenzen und Mengenwachstum

**Forschungsfrage:** Ab welcher H2-Jahresmenge wird eine begrenzte Anschluss- oder Speicherkapazität zum Kostentreiber oder verhindert die Lieferung?

Die vorhandenen Mengenstufen können weiterverwendet werden, sobald **absolute** Grenzen für Netzimport und Speicher eingeführt sind. Diese Grenzen müssen über die Mengenstufen in MW beziehungsweise kg konstant bleiben. Werden sie proportional zur Nachfrage mitskaliert, kann die bisherige Homogenität erhalten bleiben und der gewünschte Engpasseffekt verschwinden.

So untersucht die Mengenanalyse Versorgungskapazität und Engpasskosten. Für echte economies of scale braucht es daneben begründete nichtlineare oder stückweise lineare Investitionskosten beziehungsweise Projektfixkosten. Terlouw untersucht Kostendegression der HB-Anlage; daraus folgt keine passende H2-Kostenfunktion.

### Priorität 4: Robustheit eines einmal gebauten Designs

**Forschungsfrage:** Erfüllt ein in 2024 optimiertes Design seine Lieferpflichten auch in anderen Jahren, und was kostet eine robustere Auslegung?

Dafür Kapazitäten nach der Planung festhalten und Betrieb in weiteren zusammenpassenden Wetter-/Preisjahren optimieren. Vergleichsmaßstäbe sind jährliche Neuauslegung und eine gemeinsame Auslegung über mehrere Planungsjahre. Auswerten: Kostenrisiko, Erfüllbarkeit, Regret und Speicherreserve. Das heutige Modell dimensioniert in jedem Lauf neu; ein Modus mit festen Kapazitäten beziehungsweise gemeinsamem Mehrjahresdesign fehlt.

Diese Analyse adressiert eine Grenze beider Papers, ist im gesamten Fachgebiet jedoch bereits bearbeitet. Sie eignet sich vor allem als Belastbarkeitsprüfung des eigenen Hauptbeitrags.

## 7. Einordnung in neuere Literatur

Ein gezieltes Screening zeigt, weshalb breite Erstmaligkeitsbehauptungen vermieden werden sollten:

- [Giovanniello und Mallapragada (2026)](https://pubs.acs.org/doi/10.1021/acs.est.6c00988) untersuchen zeitliches Matching unter neun Wetterszenarien, testen Designs in zehn weiteren Szenarien und behandeln Nachfrageflexibilität sowie Speicherbeschränkungen für Texas. Mehrjahresrobustheit oder die allgemeine Aussage „Flexibilität senkt Matchingkosten“ sind deshalb keine neuen Themen für sich.
- Eine [Studie zu stochastischen PPA-Portfolios in einem deutschen Glaswerk (2025)](https://doi.org/10.1016/j.ecmx.2025.101251) behandelt bereits industrielle H2-Versorgung, Batteriespeicher und unterschiedliche Matchingregeln.
- Das [EWI-Modell SOPHIAA](https://www.ewi.uni-koeln.de/en/methoden/sophiaa/) verbindet RFNBO-Anforderungen, stündlichen Betrieb, Finanzierungs-/Beschaffungsentscheidungen und zahlreiche historische Wetterjahre.

Der Beitrag sollte daher präzise formuliert werden: **standortabhängige Substitution zwischen begrenztem Druckspeicher und definierten H2-Lieferverträgen bei gleicher Tages-/Jahresmenge und monatlicher versus stündlicher Korrelation**, ergänzt durch eine Erklärung der Unterschiede zwischen Hamburg und Huelva. Ob diese genaue Kombination eine Publikationslücke bildet, erfordert ein fokussiertes weiteres Literaturscreening. Für eine Forschungsarbeit kann eine klar begründete, nachvollziehbare Erweiterung bestehender Erkenntnisse bereits angemessen sein.

## 8. Welche Analysen ich nicht als Hauptbeitrag priorisieren würde

- Weitere isolierte Preis-, WACC-, CAPEX- oder Effizienztornados: in Papers und eigenem Modell bereits umfangreich vertreten.
- Nur mehr Standorte oder andere Jahresmengen: mehr Fälle allein erzeugen keine neue Erkenntnisfrage.
- Eine Sobol-Analyse allein: ergänzt dein OAT, grenzt sich aber nicht schon dadurch von Brandt ab.
- Erneuter Nachweis `S1 <= S2`: unter derselben Modellstruktur folgt dies aus der Verschärfung der zulässigen Lösungen. Interessant sind Höhe, Ursachen und Engpassbedingungen der Mehrkosten.
- Umbenennung regulatorischer elektrischer Nullwerte in „emissionsfreien Wasserstoff“: weder vollständige LCA noch physische Netzfolgen werden damit nachgewiesen.
- Vollständige Batterie-, LCA-, Transport-, Degradations- und Mehrjahreserweiterung gleichzeitig: für den dokumentierten Umfang einer 15-CP-Arbeit würde dies die zentrale Frage verwässern.

Bei Aussagen über eindeutige Kapazitäten oder Emissionen sollte zusätzlich die Möglichkeit mehrerer gleich teurer LP-Optima geprüft werden. Eine kleine Kostenabweichung kann für solche Kennzahlen einen Ergebnisbereich ergeben. Das betrifft die Interpretation, nicht die Gültigkeit des berechneten Kostenminimums.

## 9. Mögliche präzise Formulierung des Beitrags

**Arbeitstitel:** „Wert zeitlich flexibler Wasserstofflieferung bei begrenztem Druckspeicher: ein Vergleich monatlicher und stündlicher Stromkorrelation in Hamburg und Huelva“.

**Forschungsfrage:** „Wie beeinflussen zeitliche H2-Lieferfenster und absolute Speicherbudgets die kostenminimale Auslegung und die Mehrkosten stündlicher gegenüber monatlicher Stromkorrelation, wenn Liefermenge und maximaler stündlicher Absatz unverändert bleiben?“

**Prüfbare Hypothesen:** Speicher puffert den Nachfragetermin ab; Vertragsflexibilität gewinnt bei knapper Speicherkapazität an Wert; Stärke und Mechanismus dieser Substitution unterscheiden sich aufgrund von Erzeugungsprofilen und Marktpreisen zwischen den beiden Standorten. Dies sind zu prüfende Hypothesen, keine vorweggenommenen Ergebnisse.

**Praktisches Resultat:** Eine Karte aus zulässigen Lieferverträgen, Speicherbudgets und Regelmehrkosten; daraus lassen sich Mindestbudgets und die maximal wirtschaftlich vertretbare Vergütung von Abnahmeflexibilität ableiten.
