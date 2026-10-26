# Brandt et al. (2024): geprüfte Analyse zu Wasserstoffherstellung

Stand: 10.10.2026. Analyse der vom Nutzer genannten PDF und des offiziellen Verlags-Supplements. Seitenangaben sind **1-basierte PDF-Seiten**; im Hauptpaper entsprechen PDF-Seiten 1–11 den gedruckten Seiten 703–713. Im Supplement ist die gedruckte Seitennummer jeweils PDF-Seite minus eins.

## Quellen und Prüfung

- Nutzer-PDF: `C:\Forschungsarbeit\Brandt et al 2024_Cost and competitiveness of GH2 and the effects of the EU regulatory framework.pdf - bwSync&Share.pdf`, 11 Seiten. PDF enthält Seitenbilder ohne extrahierbaren Text. Die relevanten Haupttextseiten 1–9 wurden gerendert und visuell gelesen, insbesondere Fig. 4, Fig. 5 und Methods.
- Offizielle Verlagsfassung: https://www.nature.com/articles/s41560-024-01511-z.pdf, 11 Seiten, heruntergeladen und mit Seitenmarken extrahiert; Struktur, Seitenzahl, relevante Figuren und Text stimmen mit Nutzer-PDF überein.
- DOI/Verlagsseite: https://www.nature.com/articles/s41560-024-01511-z ; DOI 10.1038/s41560-024-01511-z; Nature Energy 9, 703–713; publiziert 14.05.2024.
- Offizielles Supplement: https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41560-024-01511-z/MediaObjects/41560_2024_1511_MOESM1_ESM.pdf ; 23 PDF-Seiten, **zugänglich, vollständig textextrahiert**, relevante Fig. S1/S2/S5/S6 und Tab. S1 visuell geprüft.
- Modell und Ergebnisdaten sind laut Hauptpaper PDF-S. 9–10 auf https://doi.org/10.5281/zenodo.10776992 publiziert. Code nicht heruntergeladen oder ausgeführt; keine Aussage über Reproduzierbarkeit eines eigenen Laufs.

## 1. Modell und Fragestellung

Fragestellung: Kosten- und Emissionsfolgen der 2023 eingeführten EU-Regeln für die Einstufung erneuerbaren Wasserstoffs, insbesondere Einschränkungen beim Strombezug. Die Studie untersucht die Perspektive **einer einzelnen Elektrolyseanlage**, kein endogenes europäisches Strommarkt-/Netzmodell.

Das lineare Optimierungsmodell minimiert annualisierte CAPEX plus jährliche OPEX bei vorgeschriebener H2-Nachfrage. Optimiert werden sowohl **Dimensionierung als auch Betrieb** von PV, Onshore-Wind, PEM-Elektrolyse (Stack + Nebenaggregate), Kolbenkompressor und Druckgasspeicher. Netzstrom ist je nach Szenario erlaubt. Ein Jahr wird mit **stündlicher Auflösung** optimiert. H2-Speicher wird zyklisch über die Jahresgrenze bilanziert. Die PEM-Teillastkennlinie wird mit **20 linearen Schritten** abgebildet, um das LP zu erhalten. Preisbasis ist EUR2023, angeglichen mit CEPCI. Quelle: Hauptpaper PDF-S. 2–3, Fig. 1–2; PDF-S. 8–9, Methods, Gl. (2)–(14); Table 1 PDF-S. 7.

Vier Hauptkennzahlen:

1. **OHSC**: On-site hydrogen supply cost = annualisierte Gesamtkosten / jährlich gedeckte H2-Nachfrage; beinhaltet Elektrolyse, Kompression und Speicher am Standort, keine komplette externe Lieferkette.
2. **EI**: produktionsbezogene CO2eq-Intensität aus gekauftem Netzstrom; explizit keine vollständige Lebenszyklusanalyse.
3. **Additionality-Index**: installierte PV- und Wind-Nennleistung / Elektrolyse-Nennleistung.
4. **Temporal-correlation-Index**: Gleichzeitigkeit von EE-Erzeugung und Elektrolyse, kombiniert mit EE-Stromanteil; Werte 0–1.

Zusätzlich: optimale PV-/Wind-/Elektrolyseleistung und Elektrolyse-Volllaststunden; Kostenzerlegung im Supplement. Quellen: Hauptpaper PDF-S. 3, „Evaluation indices“; PDF-S. 9, Gl. (15)–(18); Fig. 4–5 PDF-S. 5–6; Supplement PDF-S. 12, Fig. S4.

## 2. Szenarien: keine Parameter-Sensitivität

| Szenario | Modellierte Regel | Einordnung |
|---|---|---|
| Renewable | Ausschließlich neue PV-/Wind-Kapazitäten, stündliche Deckung des Stromverbrauchs | Als DA-konform modellierter Hauptvergleich |
| Mix | PV/Wind plus frei verfügbarer Netzstrommix | Nicht DA-konformer Gegenvergleich im Paper |
| Balance | Netzstrom möglich; je Monat potenzielle EE-Erzeugung mindestens so hoch wie gesamter Anlagenstromverbrauch | Monatliches Matching als Übergangsregel, im historischen Paper bis 2030 |
| RES Share | Netzstrom möglich; jährliche potenzielle EE-Erzeugung mindestens 90 % des Anlagenstromverbrauchs | **Alternative von Autoren vorgeschlagene Lockerung**, nicht einfach mit geltendem monatlichem Matching gleichzusetzen |

DC und DC+PPA werden zum Renewable-Szenario zusammengefasst, weil Stromsteuern und Netzentgelte null gesetzt werden und alle EE-Anlagen als neu gelten. Regeln für 90%-EE-Gebotszonen und erneuerbaren Redispatch werden aus dem Hauptvergleich ausgeschlossen. Quellen: Hauptpaper PDF-S. 2–4, Fig. 3; Übergangsszenarien PDF-S. 5–7, Fig. 5; Gl. (13)–(14) PDF-S. 9.

Technische Nuance: Gl. (13) und (14) rechnen mit `Pnom,WT*pWT,t + Pnom,PV*pPV,t`, also **potenzieller** EE-Erzeugung. Das ist eine Bilanzbedingung, keine durchgängig stündliche physische Deckung. Balance nutzt zwölf gleich große Blöcke von je **730 Stunden** (PDF-S. 9, Gl. 13), keine unterschiedlich langen Kalendermonate. Aktuelle Rechtslage im Jahr 2026 wurde hier nicht gesondert rechtlich geprüft; die Aussagen sind Beschreibungen des Papers.

## 3. Tatsächlich durchgeführte Sensitivitäts-/Unsicherheitsanalysen

### 3.1 Globale varianzbasierte Sensitivität: Sobol-VIA

**Neun Parametergruppen P1–P9**, nicht zehn. Mehrere Gruppen umfassen zwei gemeinsam betrachtete technische Größen. Die Studie verwendet First-order- und Total-Sobol-Indizes, damit sowohl Einzeleffekte als auch Interaktionen in der Unsicherheit sichtbar werden. Alle unsicheren Inputs werden über ihre Bereiche als gleichverteilt angenommen; Standort und Nachfrage werden durch diskrete Profile abgebildet. **10.000 Samples und 110.000 gelöste Optimierungsprobleme je Szenario** werden berichtet. Die Indizes besitzen 95%-Bootstrap-Konfidenzintervalle; 110.000 Bootstrap-Replikate werden angegeben. Quelle: Supplement Note 2 PDF-S. 6–8; Fig. S2 PDF-S. 9; Tab. S1 PDF-S. 10.

| Gruppe | Unsicherer Eingang | Berichteter Bereich / Darstellung |
|---|---|---|
| P1 | Verfügbarkeit erneuerbarer Energie / Standort | 20 europäische NUTS3-Standorte; Summe potenzieller PV- und Wind-Volllaststunden **1.811–4.767 h/a** |
| P2 | Realer WACC | EE-Anlagen **2–8 %**; H2-Anlage **4–10 %**; 2 Prozentpunkte Differenz begründet durch Finanzierung/Risiko |
| P3 | CAPEX EE-Anlagen | Onshore-Wind **1.212–2.347 EUR2023/kW**; Utility-PV **600–1.242 EUR2023/kW** |
| P4 | Elektrolyse-CAPEX | **804–1.790 EUR2023/kW** |
| P5 | Spezifischer Energieverbrauch Elektrolyseanlage bei Nennlast | **49–56 kWh/kg H2** |
| P6 | CAPEX H2-Speicher und Kompressor | Speicher **454–1.013 EUR2023/kg H2**; Kompressor **741–8.414 EUR2023/kW** |
| P7 | Netzstrompreis | **0,02–0,58 EUR2023/kWh** |
| P8 | Netzstrom-Emissionsintensität | **0,01476–0,74376 kg CO2eq/kWh** |
| P9 | H2-Nachfrageprofil | **10 synthetische Profile** mit identischem Mittelwert **10.000 kg/Tag**, von konstant bis stark intra-täglich/-wöchentlich schwankend; Profileigenschaft **313–8.760 h/a** |

P9 umfasst bereits konstante Nachfrage, Tages-/Nacht-/Wochenendunterschiede, drei oder zwei kurze tägliche Bezugspunkte bis zum kompletten Tagesbezug in einer Stunde. Das sind **keine** endogen optimierten Abnahmeverträge. Saisonale bzw. monatliche Nachfragevariation wird ausdrücklich ausgeschlossen. Quellen: Supplement PDF-S. 7–8. Standortzeitreihen basieren auf coastDat-2 COSMO-CLM und Referenzanlagen (Vestas V117/3450 bzw. V126/3450; Solitek-PV); die Kapazitätsfaktorzeitreihen werden **über vier Wetterjahre gemittelt**, um Extremwetterjahre zu glätten (PDF-S. 7). Deshalb nicht als robuste Mehrjahres-/Extremwetterplanung beschreiben.

Ergebnisse der VIA (Fig. S2):

- **Renewable**: AoR/P1 dominiert OHSC und Additionality. EI und zeitliche Korrelation werden nicht in Sobol untersucht, weil EI durch die Abgrenzung stets 0 und zeitliche Korrelation stets 1 ist. Grobe visuelle Werte: OHSC P1 First-order ca. 0,73 / Total ca. 0,77; WACC ca. 0,13 / 0,15; EE-CAPEX ca. 0,06 / 0,08. Additionality P1 etwa 0,90–0,93. Zahlen sind aus Balken geschätzt, keine numerische Datentabelle.
- **Mix-OHSC**: AoR/P1 und Netzpreis/P7 beide stark. Grob P1 First-order ca. 0,35 / Total ca. 0,45; P7 ca. 0,33 / 0,45. Gaps zeigen Interaktionen; WACC und EE-CAPEX tragen kleiner bei.
- **Mix-EI**: Netzpreis/P7 dominiert, mit großem Total-Effekt; Netz-EI/P8 ist besonders über Interaktionen relevant. Grob P7 ca. 0,56 / 0,84; P8 ca. 0,10 / 0,31; AoR ca. 0,03 / 0,11.
- **Mix-Additionality und temporal correlation**: P7 dominiert, gefolgt von AoR/P1; alle weiteren Inputs deutlich geringer. Grob P7 Additionality ca. 0,69 / 0,80; temporal correlation ca. 0,75 / 0,85. **Nicht** folgern, Elektrolyse-CAPEX oder Nachfrage seien universell unwichtig; Rangfolge gilt für diese Bereiche, Gruppierung und Modellannahmen.
- Die Sobol-Analyse bezieht sich auf **Renewable und Mix**, nicht auf eine ausgewiesene eigene globale Sobol-Analyse der Übergangsszenarien Balance/RES Share.

### 3.2 Deterministische Parameterstudien nach dem Screening

| Untersuchung | Was wurde variiert? | Ergebnisse und Beleg |
|---|---|---|
| Netzstrompreissweep | Netzpreis von niedrigen bis hohen Preisen, passend zum Bereich 0,02–0,58 EUR2023/kWh; mittlerer EE-Standort konstant | OHSC, EI, Additionality, Korrelation, Anlagenleistungen und FLH; **Fig. 4 PDF-S. 5** und Text PDF-S. 4 |
| Standort/AoR | **20 europäische** PV-/Windprofile, aufsteigend nach Summe potenzieller FLH | Alle Indizes, Dimensionierung, Elektrolyse-FLH; **Supp. Note 1 PDF-S. 3–4, Fig. S1 PDF-S. 5** |
| Netz-EI | Länderwerte Frankreich, Spanien, Deutschland, Griechenland und EU-Referenz | Über Eq. (16) Änderung der bewerteten H2-EI; **Fig. 4b PDF-S. 5; Fig. S1b Supp. PDF-S. 5**. Da Kosten das alleinige Ziel sind und EI nicht im Dispatch steht, ist dies **Emissionsbewertung**, kein kosten-/emissionsoptimierter Pareto-Dispatch |
| Übergangsregeln × Preis | Balance und RES Share zusätzlich zu Renewable/Mix über Netzpreissweep | **Fig. 5 PDF-S. 6**, Diskussion PDF-S. 6–7 |
| Preis × Standort | Zweidimensionale Kostenunterschiede Renewable–Mix bzw. Renewable–Balance/RES Share | **Fig. S5/S6 Supplement PDF-S. 13–14**; reine Heatmap über die beiden zuvor gewählten Haupttreiber |
| Kostenzerlegung | Komponentenanteile über Preis und AoR | **Fig. S4 Supplement PDF-S. 12**; Ergebniszerlegung, nicht unabhängige Sensitivität |
| Grauer H2 als Benchmark | Erdgaspreis **0,01–0,29 EUR2023/kWh**, bei fixem Emissionszertifikatspreis 90 EUR2023/tCO2eq | Steam-Reforming-LCOH zum Vergleich; **Supplement Tab. S5 PDF-S. 18**, Methods Gl. 19–23 PDF-S. 9; kein eigener Elektrolyseparameter |

Die anderen VIA-Parameter werden in diesen nachfolgenden Sweeps grundsätzlich auf Mitte des Unsicherheitsbereichs gesetzt, mit Netzpreis und Netz-EI als Ausnahmen nach Referenzdaten. Eine einzelne eigene one-at-a-time-Tornadoanalyse ausschließlich für Ely-CAPEX/WACC ist nicht zusätzlich ausgewiesen; diese Faktoren sind aber in der globalen VIA enthalten.

### 3.3 Feste Referenzannahmen in den Sweeps

Mittlerer EE-Standort: Wind **1.980 h/a**, PV **1.036 h/a** potenzielle FLH, Summe 3.016. H2-Nachfrage 10 t/Tag im Durchschnitt. Netzpreis **0,18 EUR2023/kWh**, Netz-EI **0,293 kg CO2eq/kWh** als Referenzen. CAPEX: Wind 1.779,5 EUR/kW, PV 921, PEM 1.297, Speicher 733,5 EUR/kg, Kompressor 4.577,5 EUR/kW. WACC EE 5 %, H2-System 7 %. PEM Nennlastverbrauch 52,5 kWh/kg inkl. Peripherie; Peripherie 3,33 kWh/kg; Stackverbrauch sinkt um 1 % je 10 % Lastreduktion. Wasser 14 kg/kgH2 bei 3,74 EUR/m³. Elektrolyseausgang 30 bar, Kompressor 30→350 bar, Speicher 300 bar; H2-Verlust Kompressor 0,5 %. Abschreibungszeiten Wind 25 a/PV 30 a/PEM 30 a/Kompressor 15 a/Speicher 25 a. Quelle: Fig. 4 Hauptpaper PDF-S. 5; Supp. Tab. S2–S4 PDF-S. 15–17.

## 4. Wesentliche Ergebnisse (als Paper-Ergebnisse, keine Aktualitätsprognose)

- Beim mittleren EE-Standort sinkt der Kostenvorteil von Mix gegenüber Renewable über den Netzpreissweep von **5,93 auf 0,23 EUR2023/kgH2**; am EU-Referenznetzpreis beträgt er **ca. 1 EUR/kgH2**. PDF-S. 4–5.
- Beim EU-Referenzpreis liegen die Mix-Vorteile in **den meisten** betrachteten europäischen Standorten bei **0,55–1,62 EUR/kgH2**. PDF-S. 4/7 und Supp. Note 1.
- Bei niedrigen Netzpreisen **unter 0,12 EUR/kWh** können Mix-Emissionen bis **2,73-mal** den grauen H2-Benchmark erreichen. Für den Referenzpreis entstehen dagegen im mittleren Standort etwa **75–95 %** niedrigere produktionsbezogene Emissionen (unterschiedliche Netz-EI Griechenland bis Frankreich). PDF-S. 4–5.
- Ab dem EU-Referenzpreis erreichen die Optima hohen erneuerbaren Strombezug; Mix-Additionality ca. **95 %** des Renewable-Werts; zeitliche Korrelation über 90 % für höhere Preise. Hohe Netzpreise lassen die Elektrolyseauslegung und FLH näher zusammenrücken. Niedrige Preise begünstigen kleinere Elektrolyse mit höheren FLH. PDF-S. 4–5.
- Balance/RES Share erlauben am mittleren Standort Kostenentlastungen ähnlich Mix bei Referenz-/höherem Preis; die Conclusion nennt **ca. 1 EUR/kgH2 Kostenvorteil und rund 85 % produktionsbezogene Emissionseinsparung gegenüber grauem H2**. Balance benötigt eher Wind und kleinere stärker ausgelastete Ely; RES Share nutzt eher PV und ähnelt in Ely-Größe dem späteren Renewable-Optimum. PDF-S. 6–7, Fig. 5.

Zwei redaktionelle Inkonsistenzen beachten:

1. Supp. Note 1 PDF-S. 3 nennt für AoR-Ergebnisse einen fixen Netzpreis **0,16 EUR/kWh**, aber Fig. S1-Caption PDF-S. 5, Fig. S4-Caption PDF-S. 12 und Tab. S4 PDF-S. 17 nennen **0,18 EUR/kWh**. Für Berichte die konsistente Referenz **0,18** verwenden und den Extremwert von 7,28 EUR/kg aus Note 1 nicht unkritisch exakt daran knüpfen.
2. Ein Satz PDF-S. 7 formuliert EI als „being at least 85% that of grey hydrogen“, obwohl Fig. 5 und die Conclusion **rund 85 % Emissionsreduktion** zeigen/benennen. Die Conclusion zitieren; nicht behaupten, die Rest-EI betrage 85 %.

## 5. Grenzen und Beitragspotenziale, relativ zu diesem Paper

### Von den Autoren explizit genannt

- Einzelanlagenperspektive, keine Bewertung der systemweiten Strommarkt-/Netzfolgen (PDF-S. 7–8).
- Keine volle LCA; Emissionen für Herstellung, Entsorgung und Rückbau von Anlagen werden null gesetzt. EI aus EE-Erzeugung und Anlagenbau ist im Modell null (PDF-S. 9).
- Jährlich durchschnittliche statt zeitabhängiger Netz-EI (PDF-S. 9); die Autoren nennen zeitlich veränderliche Netz-EI, Offshore-Wind und künftige Kostendaten als Erweiterungen (PDF-S. 8).
- Keine geographischen Netzeffekte; geographische Korrelation angenommen (PDF-S. 3).
- Saisonale/monatliche Nachfrageprofile ausgeschlossen; Wetterextreme geglättet (Supp. PDF-S. 7).

### Aus Modell/Methodik ableitbare weitere Grenzen (eigene Schlussfolgerung)

- Konstanter Netzstrompreis als skalarer Preis pro Sweep, kein stündlicher Day-ahead-Preis-/EE-/CO2-Kovarianzeffekt; erkennbar Gl. (6) PDF-S. 8.
- Perfekt bekannte Zeitreihen im jährlichen Dispatch, ohne Prognosefehler-/Rolling-horizon-Vergleich; aus deterministischem Gesamtjahres-LP abgeleitet.
- Keine ausgewiesene Stack-Degradation, Startkosten, Rampen, Mindestlast, Mindestbetriebs-/Stillstandszeiten oder unplanmäßigen Ausfälle in den vollständig beschriebenen Constraints Gl. (7)–(14). Teillasteffizienz wird jedoch sehr wohl berücksichtigt.
- Nachfrageprofile exogen vorgegeben, keine Optimierung vertraglicher Flexibilität/Fenster; kein explizit begrenztes Netzanschlussbudget und keine unabhängigen absoluten Kapazitätsobergrenzen für EE-/Speicherflächen in gezeigten Constraints.
- Vergleich verschiedener Übergangs-/Nachübergangsoptima, aber keine gemeinsam über Übergang **und** Folgejahre optimierte Investitionsstrategie mit irreversiblen Erstinvestitionen/Retrofits. Aussagen zur Anschlussfähigkeit des Designs sind qualitativ.
- Keine ausgewiesene Emissionsnebenbedingung oder Kosten–CO2-Paretofront. EI-Varianten sind Bewertung kostenoptimaler Systeme.

### Für Empfehlungen relevant

**Keine Neuheitsbehauptung** für bloße Preisvariation, Ely-CAPEX-/WACC-Sensitivität, Nachfrageprofilvariation, Standortvariation, Monats- versus Stundenmatching oder Preis×Standort-Heatmap: all dies ist hier schon abgedeckt. Neuheit muss aus anderer entscheidungsrelevanter Fragestellung kommen.

Mögliche eigenständige Anschlussfragen:

1. **Abnahmeflexibilität × absolute Netz-/Speichergrenzen**: Wert eines endogenen H2-Lieferfensters bei 0/2/6/12/24 h Verschiebbarkeit (illustrative neue Versuchsbereiche), maximaler Anschlussleistung und Speicherbudgets. Kernbeitrag: Mindestflexibilität bzw. Mindeststorage für zuverlässige stundengenaue EE-Konformität; Grenzkosten der Kapazitätsgrenzen. Nachfrageprofil alleine wäre Wiederholung.
2. **Planung mit mehreren einzelnen Wetterjahren und Außerstichprobentest**: Anlagen für gemitteltes Jahr, einzelne Jahre und robuste Mehrjahresplanung auslegen, anschließend Größe fixieren und in nicht genutzten Jahren dispatchen. Ergebnis: Versorgungslücken, Sicherheitsreserven, Regret und Kostenrisiko. Kernbeitrag: Konsequenz des Glättens/extremer Dunkelflauten für die Versorgbarkeit.
3. **Übergang→Stundenmatching als gemeinsame Investitionsentscheidung**: Optimierung über zwei Regimes mit bestehenden Kapazitäten, Zubau und Restwerten, statt jeweils vollständiger Neuauslegung. Ergebnis: Umrüstungskosten, stranded capacity, Wert vorausschauender Erstinvestition.
4. **Zeitabhängige Emissionsbegrenzung × Matching**: korrelierte stündliche Preis-/EE-/CO2-Zeitreihen, max. H2-EI als Nebenbedingung und Kosten–CO2-Paretofront; Geltungsbereich regulatory EI versus vollständige LCA transparent unterscheiden. Jahresdurchschnittliche Emissionsbewertung allein ist schon untersucht.
5. **Degradation bei operativer Flexibilität**: Teilast plus Lastwechsel-/Betriebsstundenabhängige Stackalterung, Ersatzinvestitionen, Start/Stop-Limits; Ziel Ermittlung, wann Stromkostenvorteil flexible Fahrweise langfristige Lebenszykluskosten erhöht. Mit linearer statischer Teillastkennlinie allein noch kein neuer Beitrag.

Diese Fragen sind **Abgrenzungen gegenüber Brandt**, keine Beweise, dass entsprechende Analysen in der gesamten Literatur fehlen. Modellimplementierbarkeit und Vergleich zum zweiten Paper müssen vom Hauptagenten mit dem vorhandenen Nutzer-Modell abgeglichen werden.
