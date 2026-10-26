# Terlouw et al. (2026): geprüfte Analysen und Sensitivitäten

**Quelle:** Tom Terlouw, Christian Bauer, Peter Burgherr, Russell McKenna, Lorenzo Rosa: *Haber-Bosch 2.0 for low-carbon ammonia production: a global techno-economic and environmental assessment*, Energy & Environmental Science 2026, 19, 4759-4777; DOI [10.1039/d6ee01125j](https://doi.org/10.1039/d6ee01125j). Veröffentlichungsdatum laut lokaler PDF-Seite 1: 14.07.2026.

**Geprüfter Umfang:** Die bereitgestellte 19-seitige PDF ist ein Bildscan ohne Textschicht. Sämtliche 19 Seiten wurden gerendert und visuell gelesen, insbesondere Tabellen 1-3 und Abbildungen 1-8. Seitenangaben unten meinen die 1-basierten PDF-Seiten; Journal-Seite = PDF-Seite + 4758. Das Supplement wird im Paper erwähnt, konnte jedoch weder über das Webtool noch direkt vom Verlag heruntergeladen werden (HTTP 403). Seine Inhalte sind hier nur insoweit wiedergegeben, wie der Haupttext sie explizit beschreibt. Ergänzend wurden die öffentlich zugänglichen Autoren-Skripte `7_sensitivity_analysis_case_studies.py`, `8_additional_sens_analysis.py` und `config.py` auf GitHub in der aktuellen main-Version gelesen, aber nicht ausgeführt; diese Codeinformationen sind von Paperbefunden getrennt. Ein Archivversionsvergleich war nicht erfolgreich.

## 1. Entscheidende Abgrenzung: Wasserstoff ist ein Zwischenprodukt

Das Paper analysiert **dezentrale Ammoniakproduktion**, in der PEM-Elektrolyse Wasserstoff bereitstellt. Die wesentlichen Resultate sind **EUR/t NH3** und **t CO2-eq/t NH3**, ausdrücklich keine eigenständig berichteten LCOH oder H2-spezifischen Kostenvorteile. Aus NH3-Kosten darf man nicht durch einfaches Dividieren durch den H2-Gehalt einen LCOH konstruieren: NH3-Kosten enthalten auch Haber-Bosch, Luftzerlegung und die damit verbundenen Betriebs-/Flexibilitätsanforderungen. Es gibt keine Erlöse aus Strom- oder H2-Export (PDF 5, Abschnitt 2.3). Die annualisierte NH3-Produktion beträgt 7300 t/Jahr, entsprechend nominal 20 t/Tag; die stündliche Produktion darf unter Einhaltung der Jahresquote variieren (PDF 3, Abschnitt 2.1; PDF 6, Abschnitt 2.4).

Die H2-Produktion ist somit stark durch die nachgelagerte Ammoniaksynthese geprägt. Speicher und Elektrolyseur können überdimensioniert werden, um kontinuierlichen HB-Betrieb mit Mindestlast sicherzustellen. Ein Vergleich mit einem reinen H2-Modell muss diese zusätzliche Nachfragebedingung berücksichtigen.

## 2. Modell und Baseline

| Merkmal | Geprüfte Annahme | Fundstelle |
|---|---|---|
| Optimierung | MILP mit stündlicher Auflösung, 8760 Zeitschritte/Jahr; Kapazität und Betrieb endogen, Massen-/Energiebilanzen, Abregelung, Speicher, Netzinteraktion | PDF 4, Abschnitt 2.2 |
| Zielgröße im Hauptlauf | Kostenminimum; LCA des daraus resultierenden optimalen Betriebs und Systemdesigns; Framework erlaubt auch Umweltziele/-Nebenbedingungen | PDF 4 und 6, Abschnitte 2.2, 2.4 |
| Stromversorgung | Netz; Hybrid aus lokalem PV/Wind plus Netz; Offgrid aus PV/Wind ohne Netz; zusätzlicher Hybrid-green-Fall in Fallstudien | PDF 3-4, Fig. 1, Tabelle 1 |
| H2-Technologie | PEM, gewählt wegen schneller Anpassung an volatile erneuerbare Erzeugung; keine Technologievergleichsstudie zwischen PEM, alkalischer und Hochtemperaturelektrolyse | PDF 3, Abschnitt 2.1 |
| PEM Wirkungsgrad | 62% LHV (2025), 70% (2050) | PDF 5, Tabelle 2; PDF 6, Abschnitt 2.4.1 |
| PEM Druck | 30 bar | PDF 6, Abschnitt 2.4.1 |
| PEM CAPEX | 1940 EUR/kW_el (2025), 500 EUR/kW_el (2050) | PDF 5, Tabelle 2 |
| PEM Lebensdauer | 7 Jahre (2025), 10 Jahre (2050); O&M-Anteil 0.02 in beiden Jahren | PDF 5, Tabelle 2 |
| H2-Speicher | CAPEX 26 EUR/kWh, O&M 0.01; Lebensdauer 20/25 Jahre (2025/2050); Tabelle enthält Ramp rate 4 h | PDF 5, Tabelle 2 |
| H2-Verbrauch Synthese | 0.1764 kg H2/kg NH3 | PDF 5, Tabelle 2 |
| N2-Verbrauch Synthese | 0.823 kg N2/kg NH3; Luftzerlegung 0.563 kWh/kg N2 | PDF 5, Tabelle 2 |
| HB-Strombedarf ohne H2 | 0.556/0.4 kWh/kg NH3 (2025/2050) | PDF 5, Tabelle 2 |
| HB Mindestlast | 30% heute, 20% im 2050-Szenario; kontinuierlicher Betrieb | PDF 4, Abschnitt 2.2; PDF 5, Tabelle 2; PDF 15, Diskussion |
| Zeitabhängiger Strompreis | Landesspezifischer Geschäfts-/Industriepreis; Nacht 20% billiger als Tag, Tag 07-19 Uhr | PDF 6, Abschnitt 2.3 |
| Standortvariablen | PV/Wind-Ertrag, nationaler Strompreis, WACC und Netz-GHG-Faktor; die meisten technischen Parameter global identisch | PDF 7, Abschnitt 2.4.3 |
| Globale Auflösung | 1 x 1 Grad; Hybrid/Offgrid für Zellen mit Stickstoffdemand, Netzsysteme zusätzlich je Land; insgesamt ca. 13000 Optimierungen | PDF 3 und 7 |
| LCA | Attributional, cradle-to-gate, Brightway, ecoinvent 3.12 cut-off; IPCC 2021 für Klima und EF 3.1 für weitere Umweltwirkungen | PDF 6, Abschnitt 2.4 |
| Nebenprodukte | Sämtliche Elektrolyse-Umweltlasten H2 zugeordnet, keine Gutschrift/Allokation an Sauerstoff aus PEM oder ASU | PDF 6, Abschnitt 2.4 |
| Hybrid-green | Lebenszyklus-GHG mindestens 60% unter konventionellem SMR-basiertem NH3 (Referenz 2.8 t CO2-eq/t NH3), daher Grenze ca. 1.12 t/t | PDF 4, Abschnitt 2.1.2 |

**Eigene arithmetische Ableitung, kein eigenständiges Paperresultat:** Mit LHV(H2) ca. 33.33 kWh/kg bedeutet PEM eta=0.62 etwa 53.8 kWh/kg H2. Mit 0.1764 kg H2/kg NH3, HB 0.556 und ASU 0.563 x 0.823 ergibt sich insgesamt ca. 10.50 kWh/kg NH3. Für 2050 ergibt sich ca. 9.26 kWh/kg NH3. Genau diese Größenordnung 10.5 vs. 9.3 kWh/kg NH3 wird in Fig. 5b (PDF 11) verwendet. Damit erklärt sich, warum der PEM-Wirkungsgrad die NH3-Kosten stark beeinflusst.

## 3. Durchgeführte Hauptanalysen

1. **Globale Standort- und Systemkonfigurationsanalyse:** Kosten und Lebenszyklus-GHG für Netz, Hybrid und Offgrid, inklusive Machbarkeit, optimale Auslegung und Betrieb. Globale Karten in Fig. 3 (PDF 8), Methode PDF 7.
2. **Zehn vertiefte Nachfrage-Cluster:** Niederlande (Schagen), Spanien (Jerez), Argentinien (Bahia Blanca), Brasilien (Rio), China (Shandong), Indien (Punjab), USA (Midwest), Australien (Victoria), Südafrika (Bloemfontein), Nigeria (Kano). Auswahl deckt Nachfrage, Klima, Finanzierung und Netze ab (PDF 7, Abschnitt 2.4.4; Fig. 2).
3. **Kostenbeitragsanalyse:** Strombezug, PV, Wind, PEM, Batterie, H2-Speicher, HB, ASU, Netzanschluss, Ersatzinvestitionen und O&M; vier Konfigurationen inklusive Hybrid-green. Fig. 4 (PDF 10) und Abschnitt 3.2.1 (PDF 9-10).
4. **GHG-Beitragsanalyse:** Betriebselektrizität vs. Herstellungs-/Infrastrukturbelastungen je Komponente. Fig. 5a (PDF 11), Abschnitt 3.2.2 (PDF 10-11).
5. **Abhängigkeit von Strom-GHG-Intensität:** Fig. 5b (PDF 11) zeigt NH3-GHG als Funktion des eingesetzten Stromfaktors, mit aktuellem/niedrigerem Strombedarf und Benchmarks SMR, Kohlevergasung sowie -60% gegenüber SMR. Für diese -60%-Grenze ist Strom unter ca. 0.1 kg CO2-eq/kWh erforderlich (Text PDF 11). Das ist eine NH3-Systemaussage und keine direkte Zertifizierungsgrenze für H2.
6. **Umwelt-Trade-offs über GHG hinaus:** u.a. Versauerung, Wassernutzung, Feinstaub, Ozonabbau, Metall-/Mineralressourcen, ionisierende Strahlung, Humantoxizität, Eutrophierung, nicht erneuerbare Energieressourcen, Süßwasser-Ökotoxizität. Fig. 6 (PDF 12) normiert jeden Indikator standortübergreifend auf das jeweils größte berücksichtigte Resultat (0-1); die Radardarstellung ist kein absoluter physikalischer Vergleich zwischen Umweltkategorien. Hauptdarstellung für Australien, China und USA; vollständige Kategorien/weitere Beiträge laut Haupttext in SI C.3 (nicht unabhängig geprüft).
7. **Prospektive Analyse 2050:** deterministische Kosten-/Leistungsannahmen (Tabelle 2), premise-LCA auf Basis eines einzigen REMIND-Pfads deutlich unter 2 Grad; Kostenbeiträge und GHG in Fig. 7 (PDF 13); Abschnitte 2.4 und 3.3 (PDF 6,12-13).
8. **Einordnung CO2-Preis/Kostenparität:** Überschlagsvergleich Hybrid-green mit SMR-basiertem NH3 nennt ca. 460 EUR/t CO2 für nahe Kostenparität heute (PDF 10, Abschnitt 3.2.2; PDF 15 Diskussion). Keine vollständige stochastische CO2-Preisanalyse oder politische Modellierung.

## 4. Explizite Sensitivitätsanalysen

### 4.1 Lokale Ein-Parameter-Analyse (OAT)

**Design:** Jeden ausgewählten Parameter isoliert um **relativ -20% und +20%** ändern; Optimierung erneut lösen. Kein gleichzeitiger Mehrparameter-Sweep und keine Wahrscheinlichkeitsverteilungen. Drei Standorte (Australien/Victoria, China/Shandong, USA/Midwest) x drei Konfigurationen (Netz, Hybrid, Offgrid). Ziel-/Ergebnisgröße: relative Änderung der annualisierten NH3-Systemkosten. Hauptbeleg: Abschnitt 3.4, PDF 13; Fig. 8, PDF 14.

| Variierter Parameter | Konkrete Variationsregel | H2-Relevanz/Interpretation |
|---|---|---|
| WACC | 0.8 x und 1.2 x jeweiliger Standortbaseline; **keine +/-20 Prozentpunkte** | Kapitalintensive PEM/Erneuerbare/Speicher betroffen; besonders Offgrid |
| Netzstrompreis | 0.8 x / 1.2 x | Haupttreiber bei Netzbetrieb, geringer bei Hybrid, Wirkung null Offgrid |
| PEM-Wirkungsgrad | 0.8 x / 1.2 x 0.62 = **0.496 und 0.744** | H2-Energiebedarf verändert sich invers zu eta; -20% eta bedeutet +25% spezifischen Strombedarf, +20% eta bedeutet -16.7% Strombedarf |
| PV-Kapazitätsfaktor | Profil/Ertrag 0.8 x /1.2 x | H2-Erzeugung und Speicher-/Erzeugungsdimensionierung |
| Wind-Kapazitätsfaktor | Profil/Ertrag 0.8 x /1.2 x | Wie PV; stärkere Wirkung in manchen Standort-/Systemkonfigurationen |
| PV CAPEX | 1290 x 0.8/1.2 = 1032/1548 EUR/kW_p | Kosten eigener H2-Strombereitstellung |
| Wind CAPEX | 1350 x 0.8/1.2 = 1080/1620 EUR/kW_p | Wie PV |
| HB CAPEX | 8600 x 0.8/1.2 = 6880/10320 EUR/(kg NH3/h) | Nachgelagerte NH3-Komponente, nicht reine H2-CAPEX |
| PEM CAPEX | 1940 x 0.8/1.2 = 1552/2328 EUR/kW_el | Direkt auf H2-Erzeugung bezogen |
| Batterie-Energie-CAPEX | 560 x 0.8/1.2 = 448/672 EUR/kWh | Stabilisierung Strom-/H2-/NH3-System |

Die absoluten Endpunkte oben sind eigene arithmetische Ableitungen aus Tabelle 2 und der +/-20%-Regel, keine zusätzlich experimentell erhobenen Werte. Die Autoren nennen im methodischen Einleitungstext auch Komponentenlebensdauern (PDF 6); **die tatsächlich in Fig. 8 und Abschnitt 3.4 dokumentierte Parameterliste enthält jedoch keine Lebensdauervariation**. Deshalb ist ein ausdrücklich getesteter Lifetime-Sweep aus dem Hauptpaper nicht belastbar zu behaupten. Ebenso fehlen dort ein +/-20%-Sweep des H2-Speicher-CAPEX und ein PEM-Technologievergleich.

**Befunde:** PEM-Wirkungsgrad ist einer der stärksten Einflussparameter für alle Konfigurationen; Netzstrompreis dominiert bei Netzsystemen. Offgrid reagiert stärker auf WACC und Technologie-CAPEX, weil zusätzliche erneuerbare Erzeugung und Speicher finanziert werden müssen (PDF 13-14). Fig. 8 darf nicht als globale Sobol-Sensitivitätsanalyse oder als Unsicherheitsintervall beschrieben werden.

### 4.2 Zusätzliche Sensitivitäten (Haupttext beschreibt SI-Auswertung)

| Analyse | Range/Baseline | Ergebnis laut geprüftem Haupttext | Fundstelle |
|---|---|---|---|
| **HB Mindestlast** | **0-50%**, Baseline 30% heute (2050 20%) | Höhere Mindestlast erhöht Kosten erneuerbarenbasierter Systeme; bei Hybrid/Offgrid bis ca.12% Anstieg bei hoher Mindestlast, bspw. Niederlande. Netzsysteme weitgehend unempfindlich, da Netz Inflexibilität puffert. | PDF 4, Abschnitt 2.2; PDF 13, Abschnitt 3.4.1; SI C1.1 erwähnt |
| **Größeneffekt HB** | **100 t NH3/Tag statt20 t/Tag**; CAPEX-Skalierungsexponent **0.6-1** | Stärkere economies of scale (kleinerer Exponent) senken größere Anlagenkosten; Gesamtunterschiede typischerweise nur einige Prozent über Fallstudien/Konfigurationen. Kein Beleg für generelle Skalierungsinsensitivität eines reinen Elektrolyseurs. | PDF 3, Abschnitt 2.1; PDF13-14, Abschnitt3.4.2; SI C1.2 erwähnt |
| **Tag-/Nachtstromtarif** | Preisunterschied **0-50%**, Baseline Nacht20% günstiger | Stärkerer Spread ermöglicht Verlagerung in günstige Stunden; Netzsysteme in mehreren Regionen ca.10-20% günstiger (Australien, Niederlande,USA). Hybrid profitiert geringer, Offgrid keine Reaktion. Baseline enthält bereits20% Spread. | PDF13-14, Abschnitt3.4.3; SI C1.3 erwähnt |

Diese drei Zusatzanalysen betreffen größtenteils das **gekoppelte NH3-System**: HB-Mindestlast und HB-Skaleneffekt sind spezifisch für NH3. Eine rein H2-bezogene wissenschaftliche Fortentwicklung müsste die entsprechende Elektrolyseur-/H2-Nachfrageflexibilität eigenständig definieren.

### 4.3 Nur ergänzende Codeprüfung (aktuelle GitHub-main-Version)

Primäre Autorenquellen: [OAT-Skript](https://github.com/tomterlouw/Opt_Ammonia/blob/main/7_sensitivity_analysis_case_studies.py), [Zusatzsensitivitäten](https://github.com/tomterlouw/Opt_Ammonia/blob/main/8_additional_sens_analysis.py), [Konfiguration](https://github.com/tomterlouw/Opt_Ammonia/blob/main/config.py); Paper-Archiv [Zenodo 21066725](https://zenodo.org/records/21066725).

- Skript7 bestätigt zehn Parameter, factors_run=[0.2,-0.2], erneute Kostenoptimierung, AU/China/USA. Entspricht180 Perturbationsläufen (3x3x10x2) ohne separat gezählte Baselines. Kein Monte Carlo.
- Skript8 definiert Mindestlastwerte [0,0.1,0.2,0.3,0.4,0.5], Nachtpreisabschläge ebenso [0,0.1,...,0.5], Anlagenmengen [20,40,60,80,100] t/Tag und Skalierungsexponenten [0.6,0.7,0.8,0.9,1] bei100 t/Tag. Spezifische HB-CAPEX skaliert als (Menge/20)^(Exponent-1), während Größenlimits proportional zur Anlagenmenge wachsen.
- config.py setzt Zusatzsensitivitätsstandorte auf AU/China/USA plus Niederlande und Brasilien.
- Diese zusätzlichen diskreten Endpunkte/Standorte sind **Codebefunde der heutigen main-Version**, nicht unabhängig durch das unzugängliche Supplement bzw. die ursprüngliche archivierte Releaseversion abgesichert. Die README-Bezeichnung 'global sensitivity and uncertainty' ist allgemeine Dokumentation; das konkrete Skript nutzt OAT und das Paper sagt ausdrücklich, dass probabilistische Unsicherheit fehlt.

## 5. Zentrale Ergebnisse mit korrekter Funktionseinheit

- Aktuelle LCOA: Netz ca. **740-2770 EUR_2025/t NH3**, Hybrid **740-2090**, Offgrid **1080-4130**; diese publizierten Kostenbereiche beziehen sich auf Minimum bis90.Perzentil und sind daher **keine vollständigen Min-Max-Spannen**. Konventionelle zentralisierte Herstellung wird mit ca.200-520 EUR/t NH3 verglichen. PDF8-9, Abschnitt3.1, Tabelle3.
- Typische globale GHG-Spannen laut Tabelle3 (PDF9): Netz0.37-10.7, Hybrid0.27-9.5, Offgrid0.25-1.0 t CO2-eq/t NH3. Die zehn Fallstudien enthalten teils höhere Werte (Netz Indien15.4; Hybrid Südafrika13.1), daher diese Tabellenbereiche nicht als absolute Höchstwerte lesen. Fig.5a PDF11.
- Hybrid ist üblicherweise kostengünstigster Entwurf; Offgrid hat niedrige GHG, aber benötigt teure Überdimensionierung und Speicher zur Deckung der HB-Mindestlast. Wirtschaftliche Optimierung kann bei kohlenstoffintensiven Netzen höhere GHG als fossile NH3-Produktion verursachen. PDF8-10.
- Hybrid-green reduziert GHG auf höchstens ca.1.1 t/t NH3 (60%-Reduktion gegenüberSMR), verlangt aber standortabhängige Mehrkosten; z.B. Niederlande praktisch kein Aufpreis, Südafrika fast Faktor3 gegenüber unbeschränktem Hybrid. PDF9-11.
- Im deterministischen2050-Szenario kostenoptimales Hybrid in den Fallstudien bis ca.**325 EUR/t NH3** (Niederlande); Offgrid ca.440-1610. Die Autoren warnen explizit: illustrative Szenarien, keine präzisen Prognosen. PDF12-13 und17.

## 6. Explizite Grenzen und Ansatzpunkte für einen anderen Beitrag

Das Paper benennt folgende Grenzen selbst:

1. **Keine probabilistische Unsicherheitsanalyse.** räumliche/konfigurationale Variation ersetzt keine Verteilung unsicherer Parameter; Monte Carlo, Konfidenzintervalle und mehrere Zukunftspfade werden als künftige Arbeit vorgeschlagen (PDF16, Diskussion).
2. **Nur ein REMIND-Zukunftspfad** und deterministische Kostenlernannahmen. Alternative Strommixe, Preise und Übergangspfade können die Ergebnisse ändern (PDF16-17).
3. **Vereinfachter Stromtarif.** Jahresdurchschnitt plus zwei Tagesblöcke; reale dynamische Preise, day-ahead-Märkte und Marktmechanismen fehlen (PDF15). Code bestätigt 2023-Datumsindex für8760 Stunden, aber das allein beweist noch kein spezifisches Wetterjahr.
4. **Vereinfachte Dynamik der HB-Anlage.** Kontinuierlicher Betrieb plus Mindestlast; Teillastverluste nicht explizit, on/off-Variablen und Mindestlauf-/Stillstandszeiten als Erweiterung vorgeschlagen (PDF15). Eine HB-spezifische Flexibilitätsanalyse allein wiederholt die bekannte Lücke; besonders interessant wäre für H2 eine physisch realistische Elektrolyseur-Degradation-/Teillast-/Start-Stopp-Kopplung.
5. **Keine expliziten Landrestriktionen** oder standortbezogenen Potenzialobergrenzen; Rasterzellen groß und mindestens eine Anlage proZelle angenommen (PDF7,15).
6. **Wasser-/Materialverfügbarkeit und Stromkonkurrenz** werden diskutiert, aber nicht umfassend als Standortrestriktionen modelliert; kritische PEM-Materialien (Iridium/Titan) und Wasser in ariden Regionen werden erwähnt (PDF16).
7. **Reale gemessene PV-/Wind-Leistungsdaten** werden ausdrücklich als vorteilhaft für künftige Studien bezeichnet (PDF16); die OAT-Kapazitätsfaktorvariation bildet weder interannuelle Korrelationen noch längere Dunkelflauten ab.
8. **Kein Transport-/Distributionsmodell**; Zwischenanlagen-/Hubgrößen, Nachfrage-/Transportdichte und break-even-Distanzen bleiben offen (PDF15). Primär NH3-spezifisch, nur mit entsprechender Logistikerweiterung auf H2 übertragbar.
9. **Keine eigenständige H2-Wertschöpfungs-/Technologievergleichsstudie.** Fokus auf PEM mit H2 als Zwischenprodukt; kein separater LCOH, kein H2-Verkauf oder O2-Gutschrift. Für das Modell des Nutzers lässt sich daraus ein H2-spezifischer Beitrag motivieren, aber nicht schon wissenschaftliche Neuheit gegenüber gesamter Literatur garantieren.

## 7. An parent: priorisierte Empfehlungen als Hypothesen

Da der tatsächliche Modellumfang vom Elternagenten geprüft wird, sind diese Vorschläge konditional:

- **Beste Abgrenzung zur OAT-Studie:** H2-Auslegung robust gegen mehrjährige, korrelierte Wetter-/Preisbedingungen prüfen. Baseline in einem Jahr optimal auslegen, Kapazitäten festhalten, danach andere Jahre/Dunkelflauten simulieren; vergleichen mit jedem Jahr neu optimal und mit robuster/Mehrjahresauslegung. Messgrößen: realisierter LCOH, nicht erfüllteH2-Nachfrage, Speicherfehlmengen, Extrempreisexposition, Regret und Speicher-/Elektrolyseurgrößen. So wird aus Sensitivität eine Übertragbarkeits-/Investitionsrisikoanalyse.
- **Gekoppelte wirtschaftliche und klimatische Unsicherheit:** Kosten-Emissionen-Pareto-/Grenzkurve mit realen zeitvariablen Strompreisen und GHG-Faktoren, inklusive Entscheidungsschwellen zwischen Netz/Hybrid/Offgrid. Zeitliche Preis-GHG-Korrelation messen; zunächst robuste Schwellenanalyse, später globale Sensitivität/MonteCarlo mit korreliertenInputs. Das würde gegenüber Terlouw die Zwei-Block-Tarife und einzelne60%-GHG-Grenze erweitern.
- **H2-spezifische physische Betriebsbewertung:** Konstanter eta/kalenderjährlicher Ersatz vs. Teillastkennlinie, Betriebsstunden-/Startzyklen-/Degradationsmodell. Ergebnis wäre, ob flexibles strompreisoptimiertesBetreiben tatsächlich kostengünstiger bleibt, wenn Stackverschleiß berücksichtigt wird. Nicht behaupten, dass dies im gesamten Fachgebiet neu ist.
- **Wenn Daten/Modell dafür fehlen:** Interaktionskarten WACCxStrompreis, ElektrolyseurCAPEXxeta und H2-SpeicherCAPEXxNachfrageflexibilität samt Systemwechseln durchführen. Das geht über einzelne OAT-Tornados hinaus; eigenständigerBeitrag wird stärker, wenn die Karten belastbare Wechselpunkte/Hypothesen erklären, statt lediglich mehr Parameterkombinationen zu berichten.

**Wichtig für die Gesamtsynthese:** Aussagen zu Sensitivitätsstärke sind konfigurationsabhängig. Elektrolyseureffizienz ist eine inverse technische Größe; WACC-Variationen sind relativeProzentänderungen. NH3-LCOA/Emissionsgrenzen/Anlagenskalierung nicht als H2-Resultate übernehmen. Kein Beleg aus diesem Paper für eine bereitsdurchgeführte probabilistische Analyse, PEM-vs.Alkalisch-Vergleich oder simultaneglobale Sensitivitätsanalyse.
