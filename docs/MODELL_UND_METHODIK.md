# Allgemeines H2-Modell und wissenschaftliche Methodik

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).


**Aktiver EU-Stand 19.10.2026:** Auf ausdrücklichen Nutzerauftrag ersetzen stündliche Electricity-Maps-Direct-Faktoren die bisherigen statischen Betriebsreferenzen für Hamburg und Huelva. Sechs D0/D1/D2-Inputs sind aktiv; Runner und Validator prüfen den registrierten Quellenvertrag. Aktive GUI-Ansichten bewerten gespeicherte Betriebspläne mit derselben Reihe und erhalten ihre Originaldaten. Kostenoptimierung und regulatorische Faktoren bleiben unverändert. Direct-Netzstrombeitrag mit dokumentierten Grenzen, keine vollständige H₂-LCA. Einzelheiten und tatsächliche Prüfungen stehen in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md#aktive-integration).

**Grundfassung vom 04.10.2026, mit Nachträgen.** Für den Arbeitsstand vom 07.11.2026 gelten der LP-/MILP-Kern in Abschnitt 1 und die am 02.11.2026 dokumentierte frei wählbare Jahresliefermenge. Geplante Erweiterungen sind ausdrücklich gekennzeichnet.
Forschungsfrage und Reihenfolge stehen im [Masterplan](FORSCHUNGSARBEITSPLAN.md);
konkrete Daten und Ergebnisse stehen in den [Fallstudien](fallstudien/README.md).

**GUI-Stand 12.10.2026:** Die aktive [Forschungswerkstatt U2](gui/GUI_U2_ABNAHME.md)
ordnet bestehende Untersuchungen nach Forschungsfragen und stellt ihre
Bezugsfälle sowie Interpretation dar. Modellgleichungen, Systemgrenzen und
Datenannahmen dieses Dokuments bleiben unverändert. Die Nachfrageansicht
prüft die Homogenität der dargestellten Neuauslegungen; sie unterstellt keine
Größendegression. Betriebliche und regulatorische elektrische Emissionen bleiben
getrennt. Die [Bedienung](gui/GUI_BEDIENUNGSANLEITUNG.md) dokumentiert diese Einordnung.

## 1. Forschungsansatz und Herkunft

Der Standard ohne Batterie ist ein lineares Optimierungsmodell (LP). Bei ausdrücklich
konfigurierter Batterie verwendet der Kern ein MILP mit binärem Lade-/Entladeausschluss.
Beide bestimmen gleichzeitig Anlagenkapazitäten und
stündlichen Betrieb. Beide minimieren die annualisierten Kosten zur Erfüllung einer
vorgegebenen H2-Abnahme. Unterschiedliche Stromkorrelationsregeln werden bei
gleichen Eingaben verglichen; Sensitivitäten verändern gezielt einzelne Einflüsse.

Der wissenschaftliche Ablauf umfasst Literatur-/Rechtsscreening, Definition von
Systemgrenze und quantifizierbaren Kriterien, Quellenprüfung, Datennormalisierung,
Optimierung, unabhängige Nachrechnung sowie Interpretation und Literaturvergleich.
Die Weiterentwicklung macht die Auslegungs- und Kostenwirkung der modellierten
Regeln sowie die Unterschiede physischer und regulatorischer Strombewertung prüfbar.

Aus dem Ammoniakmodell von Terlouw et al. wurde die Profilberechnung in
[calculate_renewable_yield.py](../calculate_renewable_yield.py) übernommen und angepasst.
Lineare Bilanzen, Annuitäten und Gurobi-Struktur dienten als geprüfte Vorbilder.
H2-Konfiguration, Optimierungskern, RED-Prüfer, Runner und unabhängiger Validator
wurden für die neue Systemgrenze aufgebaut. Ammoniaksynthese, Stickstoffnachfrage,
NH3-Speicher/-Transport, globale Vorverarbeitung und alte LCA-Verarbeitung entfallen.

Der frühere `energy_data_processor.py` verlangte nicht versionierte
`ghg_factors*.json`. Der H2-Kern importiert ihn nicht. Faktoren werden stattdessen
belegt und ausdrücklich über die H2-Datenschnittstelle bereitgestellt.
Die [BSD-3-Clause-Lizenz](../LICENSE) und Urheberhinweise bleiben erhalten.

## 2. Systemgrenze und funktionelle Einheit

**Funktionelle Einheit: 1 kg gasförmiger H2 am Ausgang des Druckspeichers bei 300 bar.**

Die Strombereitstellung erfolgt über PV, Onshore-Wind oder Netzbezug.
Der PEM-Elektrolyseur liefert H2 bei 30 bar; elektrische Verdichtung wird bis
350 bar abgebildet, der Tank besitzt 300 bar Nenndruck. Diese Druckannahmen gehören
zum gewählten Literaturpaket und werden auf Konsistenz geprüft. Dynamische
Druckgleichungen oder ein detaillierter Verdichtungsprozess werden nicht gelöst.

| Komponente | Abbildung im Kern |
|---|---|
| PV / Onshore-Wind | Kontinuierliche MW-Kapazität und stündliche Verfügbarkeitsprofile |
| Netz | Nichtnegativer physischer Import; stündlicher Preis und Emissionsfaktor |
| PEM | MW-Kapazität, konstanter spezifischer Strombedarf, variable Produktion |
| Kompressor | MW-Kapazität, proportionaler Strombedarf und H2-Verlust vor Speicherung |
| Druckspeicher | Nutzbare kg-Kapazität und zyklischer Stundenfüllstand |
| Batterie (optional) | Getrennte MW-/MWh-Dimensionierung mit Lade-/Entladeausschluss und Herkunftskonto. In EU-Läufen wählbar, mit vorläufiger Batteriepreisgrundlage EUR 2025 |
| H2-Abnahme | Vorgegebene Lieferung je Stunde; vollständig zu erfüllen |
| Wasser | Bedarf proportional zur Produktion; Kosten, keine Wasserverfügbarkeitsrestriktion |

Transport und Nutzung hinter dem Speicherausgang, Ammoniak, Sauerstofferlöse,
Anlagen-LCA, detaillierte Wasseraufbereitung, Genehmigungen und
Netzanschlussplanung liegen außerhalb des Kerns. Der wirtschaftliche Umfang
der Stromkosten wird in jeder Fallstudie ausdrücklich festgelegt.

## 3. Räumliche und zeitliche Struktur

Ein Lauf betrachtet einen Einzelstandort. Eine Koordinate beschreibt die Anlage;
Wetterzelle, Stromgebotszone, Emissionssystem und Finanzierungsregion dürfen davon
abweichende räumliche Ebenen haben. Jede Zuordnung wird getrennt dokumentiert.
Eine neue Koordinate allein liefert keine neue Nachfrage oder Finanzierung.

Der implementierte Optimierer verwendet **Stundenschritte**. Eingabezeitstempel
werden nach UTC normalisiert; zeitzonenlose Angaben behandelt der Validator als UTC.
Dies ersetzt keine korrekte Umrechnung lokaler Quelldaten einschließlich Sommerzeit.
Die Bedeutung einer Quellzeit, etwa Intervallbeginn oder Intervallende, muss vor
der Zusammenführung geklärt sein.

Das Modell kennt den gesamten Eingabeverlauf vor der Optimierung: perfekte Voraussicht.
Es ist keine Wetter-/Marktprognose und keine Optimierung einer Echtzeithandelsstrategie.
Historische Jahresdaten und ein typisches meteorologisches Jahr sind unterschiedliche
Datenarten; ihre konkrete Verwendung steht im Fallstudiendokument.

**Implementierter Kalenderstand:** `StudyConfig.temporal_correlation_timezone`
legt die Monatszeitzone ausdrücklich fest. Beide Solver und RED-Prüfer bilden
YYYY-MM-Gruppen aus dem UTC-Index nach Umrechnung in diese Zeitzone.
Der unabhängige Validator rechnet die Gruppen aus der gespeicherten Konfiguration
und dem Quellenvertrag nach. Default ist UTC für Legacy-Fälle; die EU-Auswahl
setzt die jeweilige Ortszeitzone. S2 nutzt weiterhin eindeutige physische UTC-
Stunden, auch bei doppelt vorkommenden lokalen Herbstuhrzeiten. Das gewählte
Untersuchungsjahr ist keine universelle Modellregel.

**Implementierte Kalenderannualisierung:** `StudyConfig.annual_hours` und
`annualization_basis` bestimmen die Jahresreferenz ausdrücklich.
`historical_calendar_year` prüft das tatsächliche `profile_calendar_year`
(8.784 Stunden im Schaltjahr, sonst 8.760). Für einen vollständigen historischen
Kalender ist der Faktor 1. `legacy_365_day_reference` behält die bisherige
8.760-Stunden-Referenz für bestehende Fälle. Die unabhängige Ergebnisprüfung
rekonstruiert diese Referenz aus Konfiguration und Kalender und weist
widersprüchliche gespeicherte Faktoren zurück. Eine Zeilenzahl allein genügt
nicht als Jahresnachweis; Quellenvertrag und lokale Zeitachse werden ebenfalls geprüft.

## 4. Datenschnittstelle und Eingabeprüfung

[h2_input_data.py](../h2_input_data.py) stellt `validate_hourly_input()` bereit.
Der numerische Kern erhält eine Tabelle mit folgenden Pflichtspalten:

| Spalte | Einheit | Bedeutung / Prüfung |
|---|---|---|
| `timestamp` | UTC-Zeitstempel | Eindeutig, sortiert, lückenlos stündlich |
| `pv_capacity_factor` | 0–1 | Verfügbarer Anteil der PV-Nennleistung |
| `wind_capacity_factor` | 0–1 | Verfügbarer Anteil der Wind-Nennleistung |
| `electricity_price` | EUR/MWh | Endlicher Stundenpreis; negative Werte erlaubt |
| `grid_emission_factor` | kg CO2e/MWh | Endlicher nichtnegativer Netzfaktor |
| `h2_demand` | kg/h | Nichtnegative Stundenabnahme, positive Gesamtsumme |

Fehlende Spalten, NaN/Unendlich, Lücken, Duplikate und ungültige Werte werden
abgewiesen. `expected_hours` kann zusätzlich die Zeilenzahl prüfen; nicht jeder
Aufruf setzt diese Option. Vollständigkeit eines Fallstudienjahrs muss daher
zusätzlich nachgewiesen werden. Zusätzliche Spalten bleiben erhalten, werden
dadurch aber nicht automatisch validiert oder vom Optimierer verwendet.

Technik-, Kosten-, Lebensdauer- und WACC-Parameter kommen aus
[config_h2.py](../config_h2.py) beziehungsweise einer ausdrücklich übergebenen
`ModelConfig`. Jeder skalare Kernparameter besitzt Wert, Einheit, Quelle und
gegebenenfalls Bezugsjahr. Die Konfiguration führt keine Excel-/LCA-Importe aus.

**Implementierte Faktortrennung:** `grid_emission_factor` bleibt der betriebliche
Pflichtfaktor im Modus `complete`. Die zusätzliche Spalte `regulatory_grid_emission_factor` aktiviert
`explicit_separate_factors` und muss endlich und nichtnegativ sein. Beide
Quellen werden mit Bezugsjahr, Raumebene, Einheit und Emissionsgrenze verlangt.
CSV-Eingaben verwenden einen an ihren SHA-256 gebundenen Quellenvertrag;
`--emission-factor-metadata` lädt ihn. `--require-separate-emission-factors`
verhindert den Legacy-Rückfall vor dem Solverstart. Ohne Zusatzspalte gilt
ausdrücklich `legacy_shared_factor`, damit historische Eingaben reproduzierbar bleiben.
Der ausdrücklich gewählte Modus `regulatory_only` verlangt stattdessen nur
`regulatory_grid_emission_factor` mit eigenem Quellenvertrag. Die betriebliche
Spalte muss fehlen; Kennzahlen sind `null`, Status `not_evaluated`. Standardmäßig
bleibt `complete` aktiv und verlangt den betrieblichen Faktor. Ein fehlender
Faktor wird niemals als Null ergänzt. Kosten und regulatorische Teilprüfungen
werden unabhängig nachgerechnet; operative Prüfungen sind hier nicht ausgewertet.

## 5. Mathematische Formulierung

### Indizes, Parameter und Einheiten

\(t\in T\) bezeichnet Stunden, \(m\in M\) Monate und \(T_m\) deren Stunden.
\(\Delta t=1\,h\). Leistung wird in MW, Energie je Intervall in MWh,
H2-Mengen und Speicherzustände in kg gerechnet.
Bei einer Stunde ist der numerische Wert der kg/h-Abnahme zugleich die kg-Menge
des Intervalls; im Folgenden bezeichnet \(D_t\) diese geforderte Liefermenge.

Parameter: Kapazitätsfaktoren \(CF_{j,t}\), Netzpreis \(p_t\), Netzfaktor \(EF_t\),
spezifischer PEM-Strombedarf \(e_{el}\) und Verdichtungsbedarf \(e_c\) in MWh/kg,
Kompressorverlust \(\lambda\), CAPEX, fixe/variable OPEX, Lebensdauer \(n_i\)
und realer Kalkulationszins \(r_i\).

### Entscheidungsvariablen

| Variable | Einheit | Bedeutung |
|---|---|---|
| \(K_{PV},K_W,K_{el},K_c\) | MW | Installierte Leistung |
| \(K_s\) | kg H2 | Nutzbare Speicherkapazität |
| \(G_{j,t}\), \(U_{j,t}\) | MWh | Modellierte EE-Erzeugung bzw. unmittelbar genutzter Anteil |
| \(E_{g,t}\) | MWh | Physischer Netzimport |
| \(E_{el,t},E_{c,t}\) | MWh | Elektrolyse- bzw. Verdichtungsstrom |
| \(H_t\) | kg H2 | Produktion vor Kompressorverlust |
| \(S_t\) | kg H2 | Speicherfüllstand am Intervallende |

Alle Variablen sind kontinuierlich und nichtnegativ. Es gibt keine ganzzahlige
Modulanzahl oder binäre Ein-/Ausschaltentscheidung.

### Erzeugung, Direktnutzung und Strombilanz

Für \(j\in\{PV,W\}\):

\[
0\leq G_{j,t}\leq K_j CF_{j,t}\Delta t,\qquad 0\leq U_{j,t}\leq G_{j,t}.
\]

In **S0 und S3** gilt zusätzlich \(U_{j,t}=G_{j,t}\).
Nur S1/S2 erlauben eine zugeordnete Erzeugungsmenge oberhalb der Direktnutzung.

\[
U_{PV,t}+U_{W,t}+E_{g,t}=E_{el,t}+E_{c,t}.
\]

Abregelung ist verfügbare Energie \(K_j CF_{j,t}\Delta t\) minus modellierte
Erzeugung \(G_{j,t}\). Der zugeordnete Überschuss ist hingegen
\(\sum_j(G_{j,t}-U_{j,t})\). Diese Größen dürfen nicht gleichgesetzt werden.
Überschuss besitzt derzeit keine Exportvergütung, Exportkapazitätsgrenze oder
zusätzliche PPA-/Netzkosten. Er ist eine vereinfachte Mengenallokation.

### Elektrolyse und Verdichtung

\[
H_t=E_{el,t}/e_{el},\qquad 0\leq E_{el,t}\leq K_{el}\Delta t.
\]

\[
E_{c,t}=H_t e_c,\qquad 0\leq E_{c,t}\leq K_c\Delta t.
\]

Der spezifische PEM-Verbrauch ist konstant. Mindestlast, Anfahrkosten,
Lastgradienten und Teillastwirkungsgrad sind nicht implementiert.
Der effektive Verdichtungsbedarf wird aus dem isentropen Bedarf und den
isentropen/mechanischen Wirkungsgraden der Konfiguration berechnet.

### H2-Bilanz, Speicher und Lieferung

\[
S_t=S_{t-1}+(1-\lambda)H_t-D_t,\qquad 0\leq S_t\leq K_s.
\]

\[
S_{\text{vor erster Stunde}}=S_{\text{nach letzter Stunde}}.
\]

Der zyklische Anfangsfüllstand wird mitoptimiert und muss am Ende wiederhergestellt
werden. Dadurch lässt sich keine kostenlose Anfangsfüllung verbrauchen.
Jede Stundenlieferung ist verbindlich; Lastabwurf oder zusätzliche H2-Verkäufe fehlen.
Die Tankentnahme besitzt keine separate Leistungsgrenze.
\(\lambda\) bezeichnet den Verlust bei der Verdichtung **vor Speichereintritt**.
Es gibt keine zeitabhängige Tankselbstentladung.

## 6. Kosten, Annualisierung und LCOH

Der Kapitalwiedergewinnungsfaktor lautet:

\[
CRF(r_i,n_i)=\frac{r_i(1+r_i)^{n_i}}{(1+r_i)^{n_i}-1},
\qquad CRF(0,n_i)=1/n_i.
\]

Einheiten werden vor Anwendung der Kostenkoeffizienten angeglichen: beispielsweise
MW × 1.000 für CAPEX in EUR/kW. Speicher-CAPEX beziehen sich auf kg Kapazität.
WACC wird als Dezimalzahl eingesetzt; reale und nominale Größen dürfen nicht
unbegründet vermischt werden. Quelle, Preisjahr und Zinsdefinition gehören zum Fall.

Für \(N\) modellierte Stunden:

\[
a=\frac{H_{Jahr}}{N\Delta t},\qquad H_{Jahr}=\text{explizit geprüfte Jahresstunden}.
\]

Die Zielfunktion ist:

\[
\min C_a=
\sum_i K_i\bigl(CAPEX_i\,CRF_i+FOM_i\bigr)
+a\left[\sum_{t,j}G_{j,t}\,VOM_j+
\sum_t E_{g,t}p_t+\sum_t H_t\,w\,p_w\right].
\]

Die Darstellung setzt bereits angeglichene Einheiten voraus. \(w\) ist der
Wasserbedarf in m³/kg H2 und \(p_w\) der Wasserpreis in EUR/m³.
Wasser- und Verdichtungsbedarf beziehen sich auf Produktion vor H2-Verlust.
Variable EE-OPEX fallen auf modellierte Erzeugung an, auch auf zugeordneten Überschuss.

CAPEX-Annuitäten und fixe OPEX sind bereits Jahreskosten und werden nicht nochmals
mit \(a\) multipliziert. Zeitabhängige Betriebskosten, Mengen und Emissionen werden
annualisiert. Für ein vollständiges historisches Kalenderjahr ist \(a=1\),
auch im Schaltjahr; die Legacy-Referenz bleibt ausdrücklich 8.760 Stunden.
Ein kurzer zyklisch wiederholter Testzeitraum ist kein repräsentativer Jahresfall.

\[
Q_a=a\sum_t D_t,\qquad LCOH=C_a/Q_a.
\]

LCOH wird in EUR/kg **geliefertem** H2 ausgewiesen. Es gibt keine eigene
Stackersatz-/Ersatzinvestitionsrechnung, Steuercashflows oder Restwertrechnung.
Der reale WACC ist der effektive Annuitätszins des vereinfachten Kostenmodells.

## 7. RED-III-Abbildung

### Rechtsbezug und untersuchter Pfad

Grundlage sind [RED III / Richtlinie 2023/2413](https://eur-lex.europa.eu/eli/dir/2023/2413/oj),
[Verordnung 2023/1184](https://eur-lex.europa.eu/eli/reg_del/2023/1184/2024-06-10)
für die Stromkriterien und [Verordnung 2023/1185](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj)
für die THG-Methode. Der Kern untersucht einen vereinfachten allgemeinen
Strombezugsweg nach Artikel 4 Absatz 4, keine vollständige Auswahl aller Rechtswege.

Der im Code gespeicherte Rechtssnapshot ist 10.09.2026; die frühere Dokumentation
vermerkt eine Rechtsprüfung am 13.09.2026. Diese Reorganisation ist keine neue
Rechtsprüfung. Vor Abgabe bzw. Zertifizierungsanwendung sind aktuelle Fassungen,
nationale Anwendung und Projektbedingungen erneut zu prüfen.

### S0, S1, S2 und optionale S3

| Szenario / Codewert | Modellregel | Zweck |
|---|---|---|
| S0 / `reference` | Keine RED-Zeitkorrelation; EE-Erzeugung = Direktnutzung | Wirtschaftliche Referenz, kein RFNBO-Nachweis |
| S1 / `red_monthly` | Vollständige EE-Mengendeckung je Monat | Wirkung monatlicher Korrelation |
| S2 / `red_hourly` | Vollständige EE-Mengendeckung je Stunde | Wirkung stündlicher Korrelation |
| S3 / `off_grid` | Netzimport = 0; EE-Erzeugung = Direktnutzung | Implementierte optionale Inselvariante |

S3 wird im Szenarienrunner nur mit `--include-off-grid` ergänzt; es ist kein
automatischer vierter Kernfall. Das zeitliche RED-Prüfflag bleibt dort `None`.
Null Netzemissionen allein sind kein Zertifizierungsnachweis.

Für S1:

\[
\sum_{t\in T_m}(G_{PV,t}+G_{W,t})\geq
\sum_{t\in T_m}(E_{el,t}+E_{c,t})\quad\forall m.
\]

Für S2:

\[
G_{PV,t}+G_{W,t}\geq E_{el,t}+E_{c,t}\quad\forall t.
\]

Verdichtungsstrom wird aufgrund der funktionellen Einheit mit zugeordnet.
S1 erlaubt zeitversetzte Erzeugung innerhalb eines Monats; S2 erlaubt keine
Anrechnung aus anderen Stunden. In beiden Fällen ist physischer Netzbezug technisch
möglich, sofern die regulatorische Mengenbilanz ausreichend erneuerbare Erzeugung enthält.
Die Mengenallokation ist keine physische Stromspeicherung.

Im hinterlegten Rechtsstand: grundsätzlich monatlich bis Ende 2029, stündlich ab
2030, mögliche frühere nationale Anwendung ab Juli 2027. Beide Regeln werden als
Vergleichsszenarien auf dieselben Daten angewandt. Daraus folgt keine Prognose oder
automatische Aussage zur Rechtsgültigkeit eines konkreten Inbetriebnahmejahrs.

### Externe Nachweise und Ausnahmen

Zusätzlichkeit, Förderstatus, Inbetriebnahme, geografische Korrelation,
Strombezugsvertrag/eigene Erzeugung, eindeutige Allokation und Ausschluss von
Doppelzählung benötigen externe Projekt-/Vertragsnachweise.
Sie werden nicht aus Koordinate, Wetter oder Gebotszonenpreis abgeleitet.
Der Prüfbaustein dokumentiert die 36-Monats-Altersregel und den Übergang der
Zusätzlichkeit bis 2038 für vor 2028 in Betrieb genommene Anlagen als Rechtsparameter.
Das LP optimiert diese Fristen nicht.

Im internen Kontrollaufruf werden Zusätzlichkeit, geografische Korrelation und
exklusive Allokation auf `True` gesetzt, um Zeit- und THG-Teilprüfung zu isolieren.
Dies sind **Szenarioannahmen**, keine bestätigten Nachweise.

Die Niedrigpreis-Ausnahme ist im Optimierer deaktiviert. Der unabhängige Prüfer
besitzt dafür eine Option mit tatsächlichen Day-Ahead-/gegebenenfalls ETS-Daten:
höchstens 20 EUR/MWh oder unter 0,36 × ETS-Preis nach dem hinterlegten Rechtsstand.
Dynamische Preise allein aktivieren diese Option nicht.
Die Sonderwege >90 % erneuerbare Gebotszonenerzeugung, <18 g CO2e/MJ Netzintensität
oder vermiedener Redispatch werden im Kern nicht optimiert.

## 8. Betriebliche und regulatorische Emissionen

### Betriebliche Rechnung

\[
GHG_{op,a}=a\sum_t E_{g,t}EF_{op,t},\qquad I_{op}=GHG_{op,a}/Q_a.
\]

Diese Kennzahl bewertet den physischen Netzimport mit dem dokumentierten Faktor.
Seine Bilanzgrenze und räumliche Ebene gehören in jede Fallstudie.
Sie ist weder automatisch ein marginaler Faktor noch eine vollständige Produkt-LCA.
Der Kern erhebt keinen CO2-Preis und keine betriebliche CO2-Obergrenze;
der Faktor beeinflusst daher die Berichterstattung, nicht das Kostenminimum.

### Statische Länderreferenz in der aktuellen EU-Basis

Ein Stundenformat verlangt keinen variablen Faktor: Für Hamburg/Huelva gilt
\(EF_{op,t}=EF_{Land,2024}\) für alle Stunden des historischen Modelljahres 2024.
Damit folgt \(GHG_{op,a}=EF_{Land,2024}\,E_{Netz,a}\). Stündlicher Netzbezug
bestimmt weiter die jeweiligen Emissionsmengen; eine emissionsärmere Bezugsstunde
kann dieser statische Ansatz jedoch nicht erkennen.

`prepare_eu_static_inputs.py` übernimmt die veröffentlichte EEA-Inventarkonvention
und rechnet den Bruttofaktor mit nationalem Eurostat-GEP/NEP näherungsweise auf
Nettoerzeugung um. Quellen, Bezugs-/Anwendungsjahr und Übertragungsunsicherheiten
stehen in `input_data/h2_eu_static_factors.json` und den CSV-Quellenverträgen.
Dies ist eine nationale Erzeugungsreferenz zur Bewertung des modellierten Imports,
keine Verbrauchsflusszuordnung, marginale Intensität oder vollständige LCA.
Die eigene Brutto/Netto-Umrechnung ist kein neu veröffentlichtes EEA-Inventar.
EEA-Nullansätze für Erneuerbare einschließlich Biomasse sind eine übernommene
Inventarkonvention. Separate JRC-CH4/N2O-Werte werden nicht in diese Quelle hineingemischt.
Keine numerischen Konfidenzgrenzen werden ohne Datengrundlage erfunden.

### Regulatorische Teilrechnung

Für S1/S2 ist die ungedeckte Menge je Korrelationsperiode \(b\):

\[
L_b=\max\{0,\sum_{t\in b}(E_{el,t}+E_{c,t})-
\sum_{t\in b}(G_{PV,t}+G_{W,t})\}.
\]

Im Code wird eine verbleibende Lücke proportional zum physischen Netzimport
der Periode auf Stunden verteilt. Eine Lücke ohne zuordenbaren Import löst einen
Fehler aus. S0 bewertet diagnostisch den gesamten Netzimport; S3 besitzt keine Lücke.
Vollständig qualifiziert zugeordneter EE-Strom erhält in diesem Modellpfad Faktor null.

\[
GHG_{reg,a}=a\sum_t E_{reg,nonEE,t}EF_{reg,t},\qquad I_{reg}=GHG_{reg,a}/Q_a.
\]

Die Symbole \(EF_{op}\) und \(EF_{reg}\) trennen die Konzepte. Beide Solverpfade
lesen nun separate Faktoren, sofern der dokumentierte getrennte Eingabevertrag
vorliegt. Die Zielfunktion und Dispatch-Nebenbedingungen wurden dabei nicht
verändert. Der unabhängige Ergebnisvalidator prüft beide Exportspalten
gegen ihre jeweiligen Eingabequellen. Legacy-Eingaben verwenden weiter einen
gemeinsamen Faktor und nennen diesen Modus ausdrücklich.
In S1/S2 ist die Lücke wegen der erzwungenen vollständigen Mengendeckung ohnehin
numerisch null. Das bedeutet nicht, dass physischer Netzstrom emissionsfrei wird.


### Quellenbasierte Faktorenprüfung vor Freigabe

`eu_emission_factor_audit.py` stellt keine fertigen Solverinputs her. Es decodiert
JSON-stat anhand der tatsächlichen Dimensionen, prüft Rohquellenhashes und
unterscheidet fehlende Zellen, veröffentlichte Nullen und Beobachtungsflags.
Überlappende Brennstoffaggregate werden separat ausgewiesen statt addiert.
Direkte Brennstofffaktoren verwenden die NCV-Basis; Lebenszyklusspalten werden
nicht als direkte Emissionen übernommen. Gedruckte gerundete Tabellenwerte
behalten ihr Präzisionslimit.

Für vollständige kompatible KWK-Daten ist die Effizienzmethode vorgesehen:
`A_el=(P/eta_el)/((P/eta_el)+(H/eta_h))`,
`f_el=f_fuel*B*A_el/P_net`. Bei Eigenerzeugern (APCHP) enthält der Eurostat-Input
Strom und verkaufte Wärme; Brennstoff für selbst verbrauchte Wärme ist bereits
dem Endverbrauch zugeordnet. Eine erneute Allokation auf die unbekannte
selbst genutzte Wärme wäre daher nicht zulässig. Die implementierte Rechnung
des gemeldeten Teilprozesses ist ausdrücklich eine bedingte Bilanznäherung.

Referenzszenarien unterscheiden Baujahr-/Wärmeformkonventionen und Brutto-/
Netto-Bezugsgrößen. Die Referenzbandbreite ist weder ein Konfidenzintervall
noch die vollständige Unsicherheit eines übertragenen Jahres oder Stromsystems.
Ein veröffentlichter Nullwert beweist nach Eurostat nicht zwingend physische
Abwesenheit; diese Einschränkung bleibt in den Rechennachweisen sichtbar.
Eine positive unbekannte Kategorie blockiert weiterhin die eigene dynamische
Technologie-Punktfaktorfreigabe. Dieses Audit bleibt eine optionale Untersuchung;
die vom Nutzer anschließend gewählte statische EEA-Jahresreferenz rekonstruiert
diese Kategorien nicht selbst und ist als getrennte Methode freigegeben.

Der Szenarienrunner reicht den getrennten Faktorvertrag unverändert an alle
Einzelläufe weiter. Der Sensitivitätsrunner erzeugt für jede abgeleitete CSV einen
eigenen SHA-256-gebundenen Vertrag mit Originalrückverweis und einer dokumentierten
Einzelfaktortransformation. Diese Quellen- und Konfigurationsbindung wird vor
der Optimierung geprüft. Ein stiller Legacy-Fallback ist ausgeschlossen.

### THG-Grenzwert und Bedeutung der Flags

Im hinterlegten Teiltest gilt:

\[
94(1-0{,}70)=28{,}2\;g\,CO2e/MJ;
\qquad 28{,}2\cdot120/1000=3{,}384\;kg\,CO2e/kg\,H2.
\]

Verwendet werden 70 % Minderung, fossiler Vergleichswert 94 g/MJ und unterer
H2-Heizwert 120 MJ/kg. Dieser Grenzwert betrifft rechtlich die Produktbilanz;
der vorhandene Kern berechnet davon eine vereinfachte elektrische Teilkomponente.
Weitere erforderliche Produktbeiträge werden dadurch nicht nachgewiesen.

Der THG-Test erfolgt **nach** dem Solverlauf. S1/S2 brechen bei Verletzung ab;
S0 erhält eine diagnostische Bewertung. Der Test ist keine zusätzliche LP-
Nebenbedingung und unter vollständiger EE-Zuordnung keine bindende Auslegungsrestriktion.

`red_iii_temporal_compliant` und `red_iii_ghg_compliant` bedeuten jeweils nur,
dass die implementierte Teilprüfung bestanden wurde. Sie belegen weder externe
Projektkriterien noch vollständige RFNBO-Zertifizierung.

## 9. Skript- und Dateifluss einfach erklärt

Eine CSV ist eine Tabelle, JSON enthält strukturierte Parameter/Quellinformationen,
PNG ist eine Abbildung. Ein Hash ist der Fingerabdruck einer Datei.
CAPEX bezeichnet Investitionen, OPEX laufende Kosten, WACC den Kalkulationszins,
LCOH die Kosten je geliefertem Kilogramm. Ein Solver sucht die günstigste zulässige Lösung.

```mermaid
flowchart TD
    A[Koordinate und belegte Quelldaten] --> B[Standortaufbereitung]
    B --> C[Stunden-CSV]
    B --> D[Quellen- und Standortmetadaten]
    E[config_h2.py: Technik und Kosten] --> F[run_h2_scenarios.py]
    C --> F
    F --> G[run_single_site_h2.py je Szenario]
    G --> H[opt_hydrogen_functions.py und RED-Prüfer]
    H --> I[Einzelergebnisse und Vergleichstabelle]
    I --> J[validate_h2_results.py]
    I --> K[plot_h2_results.py]
    C --> L[run_h2_sensitivity.py plus Falltabelle]
    L --> M[Varianten und sensitivity_comparison.csv]
    M --> N[plot_h2_sensitivity.py]
```

### Aufbereitung und Quellen

Der bestehende [Aufbereiter](../prepare_single_site_h2_input.py) kann PVGIS-TMY oder
lokales Wetter verwenden und die [Profilfunktionen](../calculate_renewable_yield.py)
aufrufen. Er ordnet Länder über Natural Earth oder einen expliziten ISO-Code zu.
Optional kann er auf einen vorgegebenen Rastermittelpunkt abbilden.
Preise/Faktoren kommen aus versionierten Länderdateien, ausdrücklich vorgegebenen
Konstanten oder Stundenreihen. Die bisherige Nachfrageoption setzt konstante Tagesabnahme.

Ausgabe: die Standort-Stunden-CSV und `<dateistamm>_metadata.json` mit Quellen,
Koordinaten, Einheiten und Zeitzuordnung. Der Solver liest die Stunden-CSV;
die Aufbereitungsmetadaten sind kein automatisch eingelesener numerischer Zusatzinput.
Ihre vollständige Weitergabe durch alle Runner ist noch zu erweitern.

`gpp_2025_country_pages_numeric.json`, `h2_country_factors.json` und Natural-Earth-
Ländergrenzen dienen dem bisherigen Aufbereiter. `technology_costs.xlsx` und die
Steffen-WACC-Datenbank sind Quellen-/Vergleichsbestände; sie werden im normalen
bisherigen Lauf nicht automatisch als aktuelle Modellparameter geöffnet.
Die EU-Entwurfs-JSON wird vom heutigen Modell ebenfalls nicht automatisch eingelesen.

Der bisherige TMY-Aufbereiter kann gleich lange Quellen positionsweise auf sein
technisches Indexjahr abbilden. Diese Funktion ist **kein geprüfter Adapter für
gleichzeitige historische Reihen**. Der zusätzliche historische Pfad
[eu_historical_data.py](../eu_historical_data.py) verlangt stattdessen einen expliziten
UTC-Index aus lokalen Jahresgrenzen und vollständige native Quellintervalle.
Er verwirft falsche Jahre, Lücken, Dubletten, ungeordnete Zeiten und ungültige Einheiten;
Preise werden dauergewichtet gemittelt, belegte Intervallleistung zu Energie integriert.
Momentanmessungen bleiben als Energieapproximation gekennzeichnet.

[prepare_eu_historical_data.py](../prepare_eu_historical_data.py) berechnet aus diesem
Zeitvertrag Profile und Preise sowie getrennte Erzeugungsdiagnostik. Rohantworten
werden vor Verwendung gegen Abrufnachweise und SHA-256 geprüft. Fehlende Faktoren
für positive Kategorien oder ein Erzeugungsnenner null verhindern die Faktorfreigabe.
Dieser Quellenpfad bleibt getrennt von der Freigabe.
`prepare_eu_regulatory_inputs.py` erhält die frühere separate Kosten-/
Regulatorik-Freigabe ohne betriebliche Bewertung. Die aktuelle Basis wird mit
`prepare_eu_static_inputs.py` und dem belegten jährlichen Länderfaktorkatalog
als vollständige getrennte D0/D1/D2-Faktoreingabe erzeugt;
Ortsmonate sind über den expliziten Konfigurationskalender umgesetzt. Getrennte regulatorische
Faktoren wurden als technische Voraussetzung bereits während Schritt 19 implementiert.
Quelladapter ersetzen keine fachliche Kategorien-/Bilanz- und Datenfreigabe.

`eu_site_configuration.py` lädt die gewählte EU-Standortkonfiguration ausdrücklich
über `--eu-site`. Fünf reale WACC-Komponenten, Quellenjahr 2021 und Designhash
werden gespeichert. Reale Nachsteuerbenchmarks sind effektive Annuitätenzinsen;
kein zweiter Inflationsabzug oder zusätzlicher Steuerschutz. Historisches
Wetter-/Kalenderjahr 2024 wird getrennt vom Finanzierungsjahr dokumentiert.
Das ältere Finanzierungsjahr ist ein ausdrücklicher zeitlicher Proxy. Die reale
Geldbasis bezeichnet die Kostenmaßeinheit; sie ist kein Wetter-/Marktbeobachtungsjahr.

`eu_demand_profiles.py` bildet vorgegebene D0/D1/D2-Fenster im tatsächlichen
Ortskalender ab und normiert jedes Profil auf dieselbe Jahresmenge. Nullstunden
sind erlaubt; positive Pflichtlieferungen bleiben fest. Das Schaltjahr verändert
bei unveränderter Jahresmenge die stündliche Normierung. Die Lieferprofile sind
synthetische Versuchsparameter, keine Nachfragebeobachtungen.

### Optimierung und Exporte

| Einstieg | Input | Verarbeitung | Output / nächste Verwendung |
|---|---|---|---|
| `run_single_site_h2.py` | Stunden-CSV, Szenario, Konfiguration, Solver | Validieren, optimieren, nachprüfen | Vier Einzelergebnisdateien für Validator/Plots |
| `run_h2_scenarios.py` | Eine gemeinsame Stunden-CSV und Parameter | S0/S1/S2 nacheinander; S3 optional | Szenarienordner, Vergleichs-CSV und Metadaten |
| `validate_h2_results.py` | Gespeicherte Ergebnis-CSV/JSON | Unabhängig nachrechnen | Prüftabelle, Stichproben, JSON-Bericht |
| `plot_h2_results.py` | Vergleichs- und Stunden-CSV | Konsistenz prüfen, visualisieren | Sechs PNGs und Quellenmanifest |
| `run_h2_sensitivity.py` | Stunden-CSV, Faktorvertrag, Falltabelle, Basisparameter, optional akzeptierte Basisläufe | Einzelfaktortransformation nach Standortwahl; neue Varianten lösen und akzeptierte Basis referenzieren | Einzelläufe, CSV-/Sidecar-/Basiskonfigurationsverträge, Sensitivitätsvergleich, Metadaten |
| `plot_h2_sensitivity.py` | Sensitivitätsvergleich | Vergleich zum jeweiligen Szenariobasisfall | Sensitivitätsgrafiken und Manifest |

Jeder Einzelrunner schreibt `validated_input.csv`, `summary.csv`,
`hourly_operation.csv` und `run_metadata.json`. Der Szenarienrunner ergänzt
`scenario_comparison.csv` und `scenario_comparison_metadata.json`.
Ergebnisordner heißen `S0_reference`, `S1_red_monthly`, `S2_red_hourly`, optional `S3_off_grid`.

`summary.csv` enthält Jahreskennzahlen und Kosten; `hourly_operation.csv` erklärt
den Betrieb. Metadaten enthalten Parameter mit Einheiten/Quellen und Eingabehashes.
Identische Eingabehashes belegen identische Dateibytes; korrekte Parametervergleiche
erfordern zusätzlich Prüfung der Konfiguration. Ein Hash belegt keine wissenschaftliche
Qualität oder inhaltliche Gleichwertigkeit unterschiedlich formatierter Tabellen.

Die sechs Hauptplots zeigen LCOH, Kapazitäten, Kostenkomponenten, Betriebsindikatoren,
Emissionen/RED-Teilprüfung und einen wählbaren Stundenausschnitt. Das Manifest
dokumentiert Quellenhashes, Zeitraum und Ausgabepfade. Plotten optimiert nicht erneut.
Konkrete Dateinamen/Ordner und Befehle stehen in der jeweiligen Fallstudie.

## 10. Solver, Umgebung und praktische Fehlerhilfe

Gurobi und SciPy/HiGHS lösen dasselbe kontinuierliche LP. Kleine Fälle erlauben
einen Vergleich von Zielfunktion, Bilanzen und Kapazitäten. Bei gleichwertigen
Optima können Betriebspläne abweichen; entscheidend sind Kosten und Zulässigkeit.

Die lokale Gurobi-Lizenz hat große Jahresmodelle abgewiesen. Jahresläufe wurden
mit `--solver scipy-highs` gelöst. `auto` wechselt nur bei der spezifischen
größenbeschränkten Gurobi-Lizenzmeldung; es ist kein allgemeiner Fallback für
fehlende Pakete, ungültige Lizenzen oder beliebige Optimierungsfehler.

Die Conda-Umgebung ist in [environment_h2.yml](../environment_h2.yml) beschrieben.
Bei vorhandenem Environment: `conda activate h2-model`, dann aus dem Projektordner
starten. Bei Spyder denselben Interpreter einstellen, lokal
`C:\Users\meric\anaconda3\envs\h2-model\python.exe`; für die verwendete Spyder-Version
ist `spyder-kernels` 3.0 erforderlich. Der Pfad wird in den Interpreter-Einstellungen
eingetragen, nicht als Befehl am Python-Prompt `>>>`.

In Windows-CMD gehören Befehle vollständig in eine Zeile; PowerShell-Backticks
sind dort keine Zeilenfortsetzung. `python <skript> --help` zeigt benötigte Argumente.
Vorhandene Ausgaben sind ohne `--overwrite` geschützt; bewusstes Ersetzen verlangt diese Option.

| Beobachtung | Bedeutung / nächster Check |
|---|---|
| `SystemExit: 2` / erforderliche Argumente fehlen | CLI-Aufruf prüfen; Spyder startet sonst ohne die benötigten Argumente |
| Skript nicht gefunden | Im Projektordner starten oder vollständigen Skriptpfad angeben |
| Eingabe nicht gefunden | Tatsächlichen Namen/Pfad der erzeugten CSV prüfen; ein Ergebnisordner ersetzt sie nicht |
| Paket fehlt | Aktiven Interpreter/Conda-Umgebung prüfen und deren Abhängigkeiten installieren |
| Länderfaktor fehlt | Belegten Wert bzw. Reihe übergeben; keine unbegründete Null einsetzen |
| Windkapazität null | Kann Kostenoptimum sein; Profil, Kosten und Sensitivität prüfen |
| Plot/Validierung funktionieren nach fehlgeschlagenem Lauf | Möglicherweise alte Ergebnisse gelesen; Erfolgsmeldung, Hashes und Laufmetadaten prüfen |

## 11. Sensitivität und Validierung

Der Sensitivitätsrunner prüft die vollständige Falltabelle und alle Interventionen
vor der ersten Optimierung. Pro Variante wird ein Einfluss geändert und gegen den
passenden Standort-/Szenariobasisfall verglichen. Konfigurationen werden kopiert;
abgeleitete Stundenreihen erhalten eigene CSVs. Die Originaleingabe bleibt erhalten.
Nachfrageprofile werden im vorgegebenen Ortskalender erzeugt und auf dieselbe
Jahreslieferung normiert; sie sind exogene Vergleichsannahmen.

Der additive Preisoffset lautet `p_t' = p_t + Δp` für jede historische Stunde.
Alle Zeitstempel und Preisabstände bleiben erhalten. Negative Preise werden weder
gekappt noch durch ein konstantes Preisniveau ersetzt. Ein additiver Offset darf
das Vorzeichen einzelner Stunden ändern; es gibt keine Nullkappung. Die bisherige absolute
Konstantpreisvariante bleibt als gesonderte Legacy-Option verfügbar.

Eine reale WACC-Verschiebung addiert denselben Betrag zu allen fünf Komponentenraten:
PV, Onshore-Wind, PEM, Kompressor und H2-Speicher. Sie wird **nach der expliziten
EU-Standortwahl** angewandt, damit der Standortlader die Intervention nicht zurücksetzt.
Technologieabstände und der dokumentierte historische Basisbenchmark bleiben
erkennbar. Die effektiven Sensitivitätsraten werden getrennt vom genehmigten
Basis-WACC gespeichert; sie sind Szenarioannahmen, keine neuen Finanzierungsbelege.
Alle resultierenden Raten müssen im zulässigen Konfigurationsbereich liegen.
Die frühere einheitliche absolute WACC-Option bleibt ausdrücklich unterscheidbar.

PEM-CAPEX- und PEM-Strombedarfsfaktoren multiplizieren jeweils nur den entsprechenden
Basisskalar. Fixe jährliche PEM-OPEX bleiben beim CAPEX-Faktor unverändert;
Kompressorwirkungsgrade, Verdichtungsparameter und H2-Verlustparameter bleiben
beim PEM-Strombedarfsfaktor unverändert. Der implizierte PEM-LHV-Wirkungsgrad
`implied_lhv_efficiency_fraction = H2_LHV_KWH_PER_KG / e_PEM` folgt dem geänderten
spezifischen Strombedarf; dies ist keine zweite unabhängig gesetzte Intervention.
Multiplikatoren müssen positiv und endlich sein. Die konkreten Bänder stehen
in der jeweiligen Fallstudie.

Jede abgeleitete CSV besitzt einen eigenen Schema-1.0-Sidecar mit ihrem SHA-256,
Pfad und SHA-256 von Original-CSV und Original-Sidecar, `case_transformation` sowie
einer SHA-gebundenen `baseline_configuration`. Vor dem Solve werden Parent-Bytes,
Basiskonfiguration, Quellen, Kalender-/Nachfragekontext und die deklarierte
Einzelfaktoränderung geprüft. Nur die deklarierte Preisintervention darf eine
Stundenwertespalte verändern; zusätzliche Textmetadaten bleiben erhalten.
Die ursprünglichen Quellenhashes werden während des gesamten Aufrufs festgehalten.

Akzeptierte Basisläufe können über `reuse_baseline_directory` beziehungsweise
`--reuse-baseline-dir` aus vorhandenen Exporten referenziert werden. Dafür werden
Originalquellen, Konfiguration, Szenarien, optimale Ergebnisstatus und die
unveränderte Abnahme geprüft; der unabhängige Validator prüft die gespeicherten
Ergebnisse erneut in einem separaten Ausgabeordner. Dieser Weg führt **keinen
neuen Basissolve** aus und schreibt nicht in das Basisarchiv. Vergleichszeilen und
Metadaten unterscheiden neue Optimierungen von wiederverwendeten Ergebnissen.

Qualitätssicherung erfolgt auf drei Ebenen:

1. Automatisierte Tests für Komponenten, Datenfehler, kleine Bilanzfälle,
   Korrelationsgrenzen, Solververgleich, Export, OAT-Provenienz und Integration.
2. Nachrechnung der Strom-, H2- und Kostenresiduen nach jeder optimalen Lösung.
3. Unabhängiges Einlesen gespeicherter CSV/JSON durch
   [validate_h2_results.py](../validate_h2_results.py): Zeitindex, Eingaben, Kapazitäten,
   Elektrolyse/Verdichtung, zyklischer Tank, Lieferung, Kosten/LCOH und Emissions-/RED-Teiltests.
   Bei abgeleiteten Quellen ergänzen `sensitivity_parent_input_contract` und
   `sensitivity_one_factor_configuration` die unabhängige Rekonstruktion von
   unveränderten Parent-Daten und der einzigen Intervention. Der Validator verwendet
   dafür keinen Optimierungs- oder Transformationshelfer. Entfernte Sensitivitätsfelder
   umgehen die Prüfung nicht, weil der abgeleitete Sidecar sie weiterhin auslöst.

Diese Runner-/Metadatenerweiterung ändert weder LP-Gleichungen, Basisparameter,
RED-Zuordnung noch Solver- oder Validierungstoleranzen. Bestehende Kalender- und
Legacy-Prüfungen bleiben bestehen. Unterschiedliche Codeversionen werden mit
eigenen Quellenhashes und Snapshots den zugehörigen Läufen zugeordnet.

Stufenfolge: synthetische 24 Stunden, technische 168 Stunden, freigegebenes Volljahr.
Testzahlen und Abnahmedaten gehören zum konkreten Entwicklungs-/Fallstudienstand;
sie sind keine dauerhafte Garantie für spätere Änderungen. Einzelfaktorbänder
belegen Wirkungen unter festgehaltenen übrigen Annahmen, keine Prognosen oder
Konfidenzintervalle.

## 12. Allgemeine Aussagegrenzen

- Kontinuierliche Kapazitäten, konstanter PEM-Verbrauch und perfekte Voraussicht
  ersetzen keine detaillierte Anlagenplanung oder Betriebsprognose.
- Netzanschluss-, Export- und Wasserverfügbarkeitsgrenzen fehlen. Flächengrenzen sind seit Phase A optional verfügbar; im aktiven Basisfall bleiben sie deaktiviert.
- Netz-/PPA-Zusatzkosten und Erlöse werden nicht automatisch ergänzt.
- H2-Abnahme ist exogen; das Modell optimiert Produktion und Speicherung,
  keinen Absatzmarkt oder frei verschiebbaren Liefervertrag.
- Periodenweise EE-Zuordnung und physischer Netzimport sind getrennte Konzepte.
- Der THG-Teiltest und angenommene externe Nachweise ergeben keine vollständige
  RFNBO-Konformität oder vollständige Produkt-LCA.
- Standortdaten müssen hinsichtlich Raum, Zeit, Bilanzgrenze und Preisjahr geprüft sein.
  Eine andere Koordinate passt nicht automatisch alle wirtschaftlichen Annahmen an.
- Einzelfaktor-Sensitivitäten zeigen Effekte unter festgehaltenen übrigen Annahmen;
  sie sind keine Wahrscheinlichkeitsverteilung oder vollständige Kombination aller Risiken.

Der zulässige Anspruch ist die Quantifizierung der Kosten-/Auslegungswirkung der
untersuchten Kriterien **unter transparenten Annahmen**. Weitere Aussagen benötigen
zusätzliche Daten, Methoden oder externe Nachweise.

## 13. Quellen und Nachweise

- [RED III](https://eur-lex.europa.eu/eli/dir/2023/2413/oj),
  [Stromkriterien](https://eur-lex.europa.eu/eli/reg_del/2023/1184/2024-06-10),
  [THG-Methode](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj): regulatorische Primärquellen.
- [Brandt et al. (2024), Supplement](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41560-024-01511-z/MediaObjects/41560_2024_1511_MOESM1_ESM.pdf):
  Technik-/Kostenpaket; konkrete verwendete Werte stehen in den Fallstudien.
- Terlouw et al. (2026), *Haber–Bosch 2.0 for low-carbon ammonia production —
  a global techno-economic and environmental assessment*: Ursprung des Repository-Ansatzes.
- [Konfiguration](../config_h2.py), [Optimierung](../opt_hydrogen_functions.py),
  [RED-Prüfung](../red_iii_data.py) und [Tests](../tests): tatsächlicher Implementierungsstand.
- [Namibia](fallstudien/FALLSTUDIE_NAMIBIA.md) und
  [Hamburg/Huelva](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md): Datenherkunft,
  Annahmen, Fallstudienabnahme und Ergebnisse.

## 13. Gemeinsame standortübergreifende Diagnosemethodik

Für eine Preisreihe mit arithmetischem Mittel μ gilt `p_t' = p_t ± 0,5 μ`.
Damit betragen die jährlichen Mittelwerte 50 / 150 % des Basiswerts. Preisabstände
bleiben unverändert; einzelne Vorzeichen dürfen wechseln, es wird nicht bei null
gekappt. Es handelt sich nicht um `p_t' = 0,5 p_t` bzw. `1,5 p_t` und nicht um eine
Variation des nach der Optimierung gezahlten, strommengengewichteten Einkaufspreises.
Namibias konstanter Wert 128 ergibt genau die bisherigen 64 / 192 EUR/MWh.

Der WACC-Faktor wird erst nach der Standortwahl auf PV, Wind, PEM, Kompressor und
Speicher angewandt. Er erhält die Verhältnisse der Komponentenraten; ihre absoluten
Prozentpunktabstände skalieren mit. Der H2-Aufschlag von 2 Prozentpunkten im
EU-Basisfall beträgt im niedrigen/hohen Sensitivitätsfall deshalb 1,2727 / 2,7273
Prozentpunkte. Dies ist eine Finanzierungssensitivität des gesamten Ratensatzes;
die ursprünglichen Länderbenchmarks und der Basisaufschlag werden nicht neu geschätzt.
Namibias einheitliche 11 % ergeben unverändert die bisherigen 7 / 15 %.

Die konkreten Stufen und Ergebnisse stehen in den Fallstudien. `real_wacc_multiplier` ist eine explizite, SHA-gebundene Runner-Intervention. Der unabhängige Validator rekonstruiert die fünf wirksamen Raten eigenständig und erkennt zusätzliche oder fehlende Änderungen. LP-Gleichungen, Basisparameter und Prüfgrenzen bleiben unverändert.

Alle drei Fälle erhalten denselben sechs Themen umfassenden Basissatz:
LCOH, Kapazitäten, Kostenbestandteile, Betriebskennzahlen, getrennte betriebliche /
regulatorische Emissionen und Stundenbetrieb. Hinzu kommen je drei S2-Sensitivitäts-
bilder sowie gemeinsame LCOH-Sensitivitätsvergleiche für S0/S1/S2 und ein Basiskostenbild.
Farben, Reihenfolge, Einheiten und Vergleichsachsen sind einheitlich; die PNGs haben
200 dpi. Negative Netzimportkosten werden unter null gestapelt. Windkapazität wird
in MW dargestellt, weil Namibia eine Nullbasis hat. Prozentänderungen anderer
Kapazitäten mit Nullbasis bleiben undefiniert und werden entsprechend gekennzeichnet.
Die Windgrafik zeigt nur getestete CAPEX-Stützpunkte, keine exakte Eintrittsschwelle.
Stundenbilder zeigen physische Direktnutzung und Netzimport, H2-Produktion vor Verlust,
Lieferung sowie Speicher am Stundenende. Der feste Ausschnitt 10.–17. Februar ist
illustrativ: Namibia Index 2025/UTC, EU 2024/lokale Zeit; keine Behauptung gleicher Wetterereignisse.
Bestehende Grafik- und Ergebnisarchive bleiben historische Nachweise.

[Grafikübersicht](../outputs_h2/cross_case_consistency/alignment_20261004/figures/GRAFIKEN_UEBERSICHT.md); [144-Fall-Tabelle](../outputs_h2/cross_case_consistency/alignment_20261004/results/common_sensitivity_comparison.csv); [Laufvertrag](../outputs_h2/cross_case_consistency/alignment_20261004/experiment_contract.json); [Abnahme](../outputs_h2/cross_case_consistency/alignment_20261004/completion_receipt.json).


## Optionale Batterieintegration – Stand 20.10.2026

Die unveränderte physikalische Batterie aus dem lokalen Ammoniakmodell ist optional in beide Solver eingebunden. Netzladung und ein separates verlustbehaftetes Herkunftskonto wurden ausdrücklich beschlossen. Der erste Speicherzustand hat den Selbstbezug des Originals, der letzte muss mindestens so groß sein wie der erste; dies ist keine zyklische Gleichheit. Ohne Batteriekonfiguration bleibt der bisherige LP-Pfad bestehen.

Gleichungen, Einheiten, Quellenstatus, Originalkosten und Aussagegrenzen sind im [Erweiterungsplan, B5](ERWEITERUNGSPLAN_CO2_BATTERIE_PIPELINE.md#b5-implementierter-optionaler-batteriepfad-20102026) vollständig dokumentiert. Der neue Pfad erfasst Batterieflüsse am bestehenden Strombus, sechs jährliche Kostenpositionen und qualifizierte Bestände für die zeitliche S1-/S2-Zuordnung. Betriebliche Emissionsbewertung folgt weiterhin dem tatsächlichen Stunden-Netzbezug; fachliche Festlegungen dazu ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md).

Die ursprünglichen CAPEX von 560 EUR/kWh Energie und 100 EUR/kW Leistung wurden anschließend am 20.10.2026 als vorläufige Parameterbasis genehmigt; siehe [Parameterbeleg](../input_data/h2_battery_cost_basis.json). Preisjahrumrechnung und Batteriefinanzierung bleiben gesondert zu klären. Der Beleg ist noch kein aktiver Laufinput: Für Hamburg/Huelva gibt es noch kein vollständiges aktiviertes Batterieparameterpaket und keine neue Jahresrechnung. Die zuvor geprüften kurzen Testfälle verwenden ausdrücklich künstliche Kosten und sind keine Wirtschaftlichkeitsaussage. Anforderungen an die spätere vollständige Pipeline sind im Erweiterungsplan C2a gesichert.


## Neuer GUI-Batterieanschluss, 20.10.2026

Neue EU-Berechnungen bieten eine aktivierte, abwählbare Batterieoption für gemeinsame Auslegungs- und Betriebsoptimierung. Das separate Paket `input_data/h2_eu_case_studies_battery_dynamic.json` verwendet die genehmigten H₂-Finanzierungssätze und die vorläufigen Original-CAPEX; Batterie EUR 2025 und übrige Modellkosten EUR 2023 bleiben sichtbar getrennt. Bestehende Standortinputs und Ergebnisse bleiben erhalten. Unter **Betrieb → Batterie & CO₂-Konto** stehen Stundenkurven, Tabelle und CSV bereit. Fachmethodik und Aussagegrenzen des Kontos: `docs/DYNAMISCHE_EMISSIONEN.md` (im Dokumentationsordner `DYNAMISCHE_EMISSIONEN.md`). Frühere Abschnitte ohne aktivierten GUI-Anschluss sind historische Entwicklungsstände. Die technische Prüfung ist im zugehörigen Nachweis dokumentiert; kein vollständiger wissenschaftlicher Jahreslauf wird dadurch behauptet.



## Frei gewählte H₂-Jahresliefermenge (02.11.2026)

Die Jahresliefermenge kann vor einer normalen Optimierung frei vorgegeben werden.
Sie ist eine feste Eingangsgröße. Die installierte PEM-Leistung bleibt eine
Optimierungsvariable; Kapazitäten und Stundenbetrieb werden für jeden Fall neu
kostenminimal bestimmt. Technik, Kosten, Stromversorgungskriterien, Batterie-
und H₂-Speichergleichungen werden durch diese Bedienerweiterung nicht geändert.

Aus dem geprüften **Originalprofil** folgt bei vollständigem Jahr
`Q_ref = sum(D_ref,t * dt)`. Der bestehende stündliche Eingangsvertrag prüft die
UTC-Zeitachse und `dt = 1 h`. Die explizite Eingabe `Q_wunsch > 0` muss endlich sein.
Mit `f_basis = Q_wunsch / Q_ref` wird `D_basis,t = f_basis * D_ref,t` gebildet.
`h2_sensitivity_overrides.apply_hourly_demand_multiplier` ist der gemeinsame
Skalierungspfad für diese Basiswahl und die bisherige `h2_demand_multiplier`-
Sensitivität; er verwendet `apply_sensitivity_override` und
`scaled_demand_profile`. D0 bleibt konstant; D1/D2 behalten sämtliche
Lieferfenster und Nullstunden. Alle übrigen CSV-Spalten bleiben erhalten.
Die Jahresmengentoleranz beträgt `rtol=1e-12`, `atol=1e-6 kg`.

Der aktuelle GUI-Fall ist **EU 2023 mit 8.760 Stunden**. Der historische
2024-Kalender mit 8.784 Stunden und Namibia mit seiner vorhandenen TMY-Zeitachse
werden nach ihrem eigenen Vertrag behandelt. Die Erweiterung aktiviert keine
historische Studie erneut. Bei kurzen Softwaretests gilt die bereits vorhandene
Annualisierung `Jahresstunden / modellierte Stunden`; die Referenz ist dann die
annualisierte Summe dieses Testzeitraums. Dies ist kein empirischer Jahreslauf.
Bei einem vollständigen Jahr ist dieser Faktor exakt 1. Es gibt keine ungeprüfte
Division der Eingabe durch pauschal 8.760 oder 8.784 Stunden.

Eine zusätzliche Nachfragesensitivität `f_OAT` bezieht sich auf die gewählte
Basis: `D_Fall,t = D_ref,t * f_basis * f_OAT`. Ohne Nachfrageintervention gilt
`f_OAT=1`; Preis-, Finanzierungs- und Technikvarianten ändern die gewählte
Nachfragebasis nicht. Das Originalprofil wird pro Auftrag gelesen und niemals
durch den skalierten Export ersetzt. Bereits abgeleitete Fall-CSVs werden als
Quelle einer neuen expliziten Basiswahl abgewiesen.

`annual_demand_selection` bindet Ziel, tatsächlich geprüfte Referenzsumme,
Basisfaktor, Zeitschritt, Kalenderstunden und Annualisierung. Auftragsplan und
native Kommandozeile (`--annual-h2-delivery-kg`) speichern die Wahl. Jeder Fall
erhält eine eigene CSV und einen SHA-256-gebundenen Quellenvertrag mit originalem
Elterninput, ursprünglicher Basiskonfiguration und separatem OAT-Eingriff. Beim
Legacy-Input ohne Faktor-Sidecar wird ein Hashnachweis mit unverändertem
`legacy_shared_factor` und leerer Liste getrennter Quellen angelegt; keine
Emissionsquelle oder getrennte Faktorreihe wird ergänzt.

Der Einzelrunner wendet die Basiskonfiguration nach der Standortwahl genau einmal
an und prüft den Mengenvertrag vor dem Solver. Der unabhängige Ergebnisvalidator
rekonstruiert Referenzsumme, Basis-/OAT-Faktoren und erwartete Stundenwerte selbst,
prüft übrige Spalten und Konfiguration sowie angeforderte/erfüllte Jahresmenge.
Er verwendet dafür keinen Skalierungshelfer des Runners. Vorhandene Bilanz- und
Quellenprüfungen bleiben aktiv. CSVs enthalten `selected_annual_h2_delivery_kg`,
`annual_h2_requested_kg`, `annual_h2_delivered_kg`,
`base_h2_demand_multiplier`, `oat_h2_demand_multiplier` und
`effective_h2_demand_multiplier`. Ohne explizite Eingabe bleibt die bisherige
Nachfrage unverändert. Alte Exporte erhalten keine erfundene Nutzereingabe.

Die Eingabefreiheit fügt weder Größendegression noch eine Bestandsanlagenrestriktion
hinzu. Explizite Jahresmengen werden neu optimiert; native Wiederverwendung einer
alten Basis wird zusammen mit dieser Option abgewiesen. Wissenschaftliche
Aussagegrenzen und Jahresrollen gelten weiterhin. [Technische Abnahme und
ausgeführte Tests](gui/GUI_JAHRESMENGE_ABNAHME.md).


## Phase A — optionale getrennte Flächenrestriktionen (13.11.2026)

**Aktueller technischer Stand:** `ModelConfig.land_use` (`h2_land_use.py`) ergänzt ausschließlich die beiden Ungleichungen

\[
K_{PV}\,a_{PV}\leq A_{PV,max},\qquad K_{Wind}\,a_{Wind}\leq A_{Wind,max}.
\]

Sie werden bei `enabled=true` zusätzlich zu den bestehenden Erzeugungs-, Strom-, H₂-, Speicher- und Szenariogleichungen in **beiden** Solverpfaden von `opt_hydrogen_functions.py` aufgebaut. Ohne aktivierte Budgets werden keine zusätzlichen Solverzeilen eingefügt. Im bisherigen Modus bleiben Kapazitäten und stündlicher Betrieb Entscheidungsvariablen. Die Erweiterung vom 14.11.2026 ergänzt eine optionale feste PEM-Leistung und direkte PV-/Windleistungsgrenzen (siehe neuen Abschnitt unten); eine vollständig fixierte Gesamtanlage ist weiterhin nicht implementiert. Ohne Batterie bleibt das Modell LP, mit dem bisherigen binären Lade-/Entladeausschluss MILP.

### Parametervertrag

Alle Felder liegen je Standort unter `sites[].land_use` in den beiden aktiven Designs `input_data/h2_eu_case_studies_2023_land_dynamic.json` und `input_data/h2_eu_case_studies_2023_land_battery_dynamic.json`; der vorhandene EU-Loader liest sie. Historische Designs ohne diesen Block bleiben deaktiviert.

| Codefeld, jeweils Präfix `land_use.pv` oder `land_use.wind` | Einheit / zulässige Bedeutung | Aktive Basis Hamburg und Huelva |
|---|---|---|
| `enabled` | Boolean, je Technologie unabhängig | `false` |
| `available_area_ha` | ha; endlich, ≥ 0; Nullbudget ist eine echte Restriktion | `null` |
| `specific_area_ha_per_mw` | ha/MW; endlich, > 0 | `null` |
| `capacity_basis` | PV `MWp_DC`; Wind `MW_rated` | `null`, bei Aktivierung zwingend |
| `area_basis` | PV `total_pv_site`; Wind `total_wind_park` | `null`, bei Aktivierung zwingend |
| `provenance.status` | `user_approved` oder ausdrücklich `synthetic_test` bei Aktivierung | kein Freigabestatus |
| `provenance.area_source`, `specific_area_source` | Quellen-ID und exakte Fundstelle für beide Zahlen | fehlen; keine Ersatzwerte |
| `provenance.area_reference_year`, `specific_area_reference_year` | getrennte Bezugsjahre | fehlen |
| `provenance.geographic_boundary`, `limitations`, `approval_reference` | Gebiet, Grenzen/Unsicherheit und dokumentierte Freigabe | fehlen |

Zusätzlich: `land_use.site_id` bindet das Objekt an den Standort. Bei gleichzeitig aktiven Budgets verlangt `overlap_policy` entweder `separate_areas` mit `overlap_evidence` oder `approved_co_use` zusätzlich mit `overlap_approval_reference`. Dies dokumentiert die externe Prüfung; der Solver führt selbst keine GIS-Verschneidung durch. Fehlende Werte, falsche Leistungs-/Flächendefinitionen oder fehlende Freigabefelder führen vor Optimierung zum Fehler. Ein Freigabetext im JSON ersetzt keine tatsächlich erteilte Nutzerzustimmung.

**PV-Einheit im vorhandenen Code geprüft:** `calculate_renewable_yield.py`, Funktion `pv_profile_generator_tmy`, berechnet `kWp = Impo * Vmpo / 1000`, dann AC-Leistung mit `pvlib.inverter.sandia` und normiert mit `ac_mod/kWp`. Die optimale PV-Leistung entspricht daher MWp **DC**, obwohl das Exportfeld aus Kompatibilitätsgründen `pv_capacity_mw` heißt. Windprofile werden auf die Turbinen-Nennleistung normiert. Es erfolgt keine angenommene AC/DC-Umrechnung. Ein Flächenwert aus reiner Modul-/Fundamentfläche passt nicht ohne belegte Umrechnung zum Gesamtflächenbudget.

### Ergebnisse und unabhängige Prüfung

`summary.csv` enthält je Technologie `*_land_enabled`, `*_available_area_ha`, `*_used_area_ha`, `*_remaining_area_ha`, `*_area_utilization_percent`, `*_area_binding` sowie `land_use_status`. Nutzung = Kapazität × spezifischer Flächenbedarf; Rest = Budget − Nutzung; Auslastung = 100 × Nutzung / Budget. Bei deaktivierter Restriktion bleiben die flächenbezogenen Zahlen und das Bindungsflag leer; bei aktivem Nullbudget ist die Prozentzahl undefiniert und bleibt leer. Bindend bedeutet |Rest| ≤ 10⁻⁶ × max(1, Budget in ha), eine numerische Auslastungskennzeichnung, kein Schattenpreis-/Kausalnachweis.

Die bereits vorhandenen MW-, kg-, EUR/a- und EUR/kg-Ergebnisse bleiben erhalten. Ergänzt sind `annual_grid_import_mwh`, `annual_h2_produced_t`, `annual_h2_delivered_t`. Annualisierung wie bisher, t = kg/1.000. `run_metadata.json` sichert den vollständigen `land_use`-Vertrag und `land_use_results`; die Standortspezifikation und Design-SHA bleiben gebunden. Nachfrage-/Kosten-Sensitivitäten übernehmen dieselben Budgets und enthalten sie im Basissnapshot. Die GUI-Vergleichsidentität berücksichtigt aktive Flächenbudgets, sodass begrenzte und unbegrenzte Fälle nicht als identische Konfiguration gruppiert werden. Die GUI-Auftragssicherung kopiert die neuen Module und das unveränderte, ausgewählte Design in den Auftragsordner.

`h2_land_use_validation.py`, aufgerufen vom bestehenden `validate_h2_results.py`, rechnet aus gespeicherten Parametern, Kapazitäten und Stundeninput selbst nach: Dimension/Freigabevertrag, Standort-/Designbindung, Grenzen, Nutzung/Rest/Prozente/Bindung, Übereinstimmung der Metadaten, Kapazität × Kapazitätsfaktor × Zeitschritt sowie Jahresnetzbezug und H₂-Tonnen. Es importiert keine Optimierungs- oder Flächenberichtshelfer. Altresultate ohne Flächenvertrag werden nicht nachträglich um erfundene Zahlen ergänzt.

Ein Solverstatus „infeasible“ erzeugt nur in einem neuen/leeren Laufordner `infeasibility.json` mit Konfiguration und `validated_input.csv`; keine fiktiven Kapazitäten oder LCOH. Bestehende Ergebnisdateien werden bei einem solchen Fehler nicht überschrieben. Der Nachweis benennt aktive Budgets, bestätigt aber keine isolierte Ursache. Im damaligen Stand brach der Stapelläufer beim ersten nicht lösbaren Fall ab. Seit 15.11.2026 verwenden neue GUI-Aufträge die unten dokumentierte fallweise Fortsetzung; fehlgeschlagene Fälle erhalten weiterhin keine künstlichen Ergebniswerte.

### Kosten, Netz und Aussagegrenzen

CAPEX bleiben 921 / 1.779,50 / 1.297 / 4.577,50 EUR 2023/kW für PV/Wind/PEM/Kompressor und 733,50 EUR 2023/kg H₂-Speicher. OPEX, WACC, Lebensdauern, technische Parameter und Kostenformeln sind unverändert. Die optionale Batterie behält ihre vorläufige EUR-2025-Kostenbasis, bisherigen Grenzen und Zustandsgleichungen. Es gibt keine neuen Flächen-, Grundstücks-, Erschließungs- oder Netzanschlusskosten und keine neue Netzleistungsrestriktion.

Die frühere Aussage „Flächengrenzen fehlen“ gilt weiter für deaktivierte Basisfälle; bei Aktivierung gilt nun die obige Ergänzung. Netzimport bleibt in S0–S2 ohne eigene Anschlussleistungsgrenze; S1/S2 verlangen weiterhin ihre monatliche/stündliche EE-Mengenkorrelation, S3 sperrt Netzimport. Absolute Flächenbudgets durchbrechen die zuvor beschriebene homogene Nachfrageskalierung. Steigende Nachfrage kann Budgetbindung, Mix-/Netzänderung, höhere LCOH oder Unlösbarkeit hervorrufen; keines dieser Ergebnisse folgt automatisch. Insbesondere kann S0 auf Netzstrom ausweichen. Kostenproportionalität aus unbegrenzten Fällen ist keine industrielle Skaleneffektaussage.

**Keine wissenschaftliche Aktivierung:** Alle realen Standortwerte bleiben offen und deaktiviert. Recherche/Quellen Q078–Q087 und Freigabeentscheidungen stehen in der [EU-Fallstudie](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md). Künstliche kurze Regressionen sind Softwareprüfungen und keine Standort-/Jahresergebnisse.


**Quellenbindung korrigiert, 14.11.2026:** Die ursprünglichen Designs `h2_eu_case_studies_2023_dynamic.json` und `h2_eu_case_studies_2023_battery_dynamic.json` bleiben byteidentisch zum Vorzustand. Insbesondere ist das erste Design Bestandteil der SHA-gebundenen Aufbereitung der vorhandenen 2023-Inputs. Phase A verwendet deshalb neue Versionen `h2_eu_case_studies_2023_land_dynamic.json` und `h2_eu_case_studies_2023_land_battery_dynamic.json` (jeweils in `input_data/`). CLI-Standard, aktive EU2023-Registry und Batterieauswahl wählen diese Versionen; ihre Metadaten nennen Originalpfad und Originalhash. Eingabe-CSV, Aufbereitungsbericht und Quellenvalidator werden nicht geändert. Alle bisherigen Zahlen bleiben identisch; ergänzt sind ausschließlich deaktivierte Flächenverträge und Versionsherkunft.


**Abschlussprüfung 14.11.2026:** 417 Tests im installierten Modell bestanden (0 Fehler/0 übersprungen); isolierte Streamlit-Flächenansicht zusätzlich bestanden. Nur künstliche Solverfälle und reale Quellenvorprüfungen, keine wissenschaftliche Jahresoptimierung. Dateiliste und Grenzen stehen in der EU-Fallstudie, Abschnitt „Technischer Abschluss Phase A“; technische Belege unter `docs/literatur/materialien/phase_a_20261114/`.

**Altmodell weiterhin separat aufrufbar:** `C:\Forschungsarbeit\Opt_H2_Meric-h2\H2-Altmodell starten.cmd` startet die geprüfte Kopie `C:\Forschungsarbeit\H2_Altmodell_20261112` auf `http://127.0.0.1:8511/`. Der bisherige Startweg auf Port 8510 bleibt für die Entwicklung. Die Kopie enthält den gesicherten Modell-/GUI-Code vor Phase A, eigene Eingaben und eigene Ergebnisordner; zukünftige Phase-A-Änderungen werden dort nicht eingespielt. Vollständige Hash-/Herkunftsliste: `_version_control/snapshot_manifest.json` in der Kopie. Die GUI-Umgebung ist kopiert, nutzt aber weiterhin die bestehende gemeinsame Conda-Umgebung `h2-model`.


## Phase A: Gemeinsame Flächen im Standortvergleich (14.11.2026)

Auf Nutzerauftrag ist in beiden aktiven EU-2023-Designs `common_land_use` mit den vier Feldern `common_pv_area_ha`, `common_wind_area_ha`, `common_pv_specific_area_ha_per_mwp_dc` und `common_wind_specific_area_ha_per_mw` vorbereitet. Alle Zahlen bleiben `null`, `enabled=false`. Die räumliche Abgrenzung ist ausdrücklich auf die jeweiligen Industrieareale beschränkt; ein gemeinsames Verfügbarkeitsjahr ist noch offen.

`load_eu_land_use` validiert beide Standorte und leitet nach späterer Freigabe identische `AreaBudget`-Grenzen ab. Die vorhandenen Ungleichungen `K*a <= A` und sämtliche Kosten-/Betriebsgleichungen bleiben unverändert. Quellen- und Freigabeangaben, gleiche Faktorquellen/Jahre und Überschneidungsregeln werden geprüft; aktive gemeinsame Verträge werden in der bestehenden Flächenprovenienz und damit der Fall-/Sensitivitätsidentität mitgeführt. Die unabhängige Exportvalidierung rekonstruiert den Vertrag aus dem hashgebundenen Design ohne Import des Konfigurationsladers. Der Batterieadapter verhindert einen Wechsel zu abweichenden gemeinsamen Budgets.

`standardized_scenario` bezeichnet eine ausdrücklich genehmigte Vergleichsannahme. `verified_local_availability` verlangt zusätzlich lokale Flächen-, Planungs- und Nutzungsrechtsnachweise beider Standorte und eine gemeinsame Obergrenze unterhalb beider lokaler Werte. Formale Metadatenvalidierung ersetzt keine Prüfung der Belege. Gleichheit der Flächen isoliert weder Wetter- noch Preiseffekte, da Wetter, Preise und WACC standortspezifisch unverändert bleiben. Andere Vergleichsparameter müssen gleich ausgewählt werden.

Ergebnisse der Recherche, konkrete nur hypothetische Planungsalternative und nicht geschlossene Nachweislücken stehen in der [EU-Fallstudie, gemeinsame Industrieareal-Budgets](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#phase-a-gemeinsame-industrieareal-budgets--entscheidungsvorlage-14112026). Ein realisierbares positives PV-/Wind-Flächenpaar ist nicht belegt. Keine Optimierungen; 43 neue Konfigurationsprüfungen. Keine neue Gelände-, Grundstücks-, Erschließungs- oder Netzanschlusskostenposition.


## Phase A: Manuelle PV-/Windgrenzen und feste PEM-Leistung (15.11.2026)

**Autorisierter Methodenwechsel, keine numerische Freigabe:** Zusätzlich zum unveränderten bisherigen Auslegungsmodus kann ein gemeinsamer standardisierter Vergleich gewählt werden. Nur die PEM-Leistung wird dabei exakt fixiert. PV, Wind, Kompressor, H₂-Speicher und der stündliche Betrieb bleiben im Rahmen ihrer jeweiligen Grenzen optimierbar. Es handelt sich weder um eine vollständig feste Gesamtanlage noch um einen Nachweis lokaler Flächenverfügbarkeit.

Die bestehende `ModelConfig.land_use`/`LandUseConfig` wird erweitert; die vorhandenen `AreaBudget`-Verträge bleiben der einzige Flächenpfad. Die GUI-Namen werden einmal auf diesen Vertrag abgebildet:

| GUI-/JSON-Feld | Effektives Konfigurationsfeld | Einheit / Bedeutung |
|---|---|---|
| `max_pv_area_ha` | `land_use.pv.available_area_ha`, `enabled` | ha gesamte PV-Anlagenfläche |
| `pv_specific_area_ha_per_mw` | `land_use.pv.specific_area_ha_per_mw` | ha/MWp DC; strikt positiv bei aktiver Fläche |
| `max_pv_capacity_mw` | `land_use.max_pv_capacity_mw` | MWp DC; unabhängige Leistungsobergrenze |
| `max_wind_area_ha` | `land_use.wind.available_area_ha`, `enabled` | ha Gesamtwindpark, einschließlich Abständen |
| `wind_specific_area_ha_per_mw` | `land_use.wind.specific_area_ha_per_mw` | ha/MW Nennleistung; keine Fundamentfläche |
| `max_wind_capacity_mw` | `land_use.max_wind_capacity_mw` | MW; unabhängige Leistungsobergrenze |
| `fixed_pem_capacity_mw` | `land_use.fixed_pem_capacity_mw` | MW tatsächlich installierte PEM-Leistung |

Deaktivierung wird durch `None`/`null` dargestellt, niemals durch null MW oder null ha. Eine numerische Null ist eine echte Restriktion. Negative, boolesche, nicht endliche oder fehlende aktive Werte werden zurückgewiesen. Eine direkte Leistungsgrenze benötigt keinen Flächenfaktor. Bei beiden aktiven Grenzen gilt:

\[
K_{PV}a_{PV}\le A_{PV,max},\quad K_{PV}\le K_{PV,max},\qquad
K_{Wind}a_{Wind}\le A_{Wind,max},\quad K_{Wind}\le K_{Wind,max},\qquad
K_{PEM}=K_{PEM,fixed}.
\]

Die effektive Obergrenze je EE-Technologie ist das Minimum der tatsächlich aktivierten Grenzen; fehlt jede Grenze, bleibt sie unbeschränkt. PV- und Windflächen werden weder summiert noch automatisch doppelt genutzt. Bei beiden aktiven Budgets sind eine ausdrückliche Überschneidungsannahme und ihre Begründung erforderlich. Unverändert gilt stündlich `0 <= E_PEM,t <= K_PEM * dt`; es werden keine Mindestlast, Rampe, Wirkungsgradkurve oder zusätzlichen Netzanschlussgrenzen eingeführt.

**Kosten:** Die vorhandene Zielfunktion und beide Kostenberechnungspfade bleiben unverändert. Für jede Nachfrage gilt vollständig
`C_PEM,capex,a = K_PEM,fixed * CAPEX_PEM,EUR/MW * CRF(WACC_PEM, Lebensdauer)` und
`C_PEM,opex_fix,a = K_PEM,fixed * OPEX_PEM,EUR/(MW*a)`.
Kein Auslastungs- oder Nachfragefaktor reduziert diese Jahresfixkosten. Die Annualisierung kurzer künstlicher Tests betrifft weiterhin die zeitabhängigen Mengen/Kosten; die vollen jährlichen Kapital- und Fixkosten bleiben erhalten. Ein vollständiges historisches Jahr hat Annualisierungsfaktor eins. LCOH = gesamte Jahreskosten / tatsächlich gelieferte Jahresmenge.

CAPEX/OPEX, WACC, Lebensdauern und physikalische Koeffizienten bleiben unverändert. Insbesondere bleiben die vorhandenen PV-/Wind-/PEM-/Kompressor-CAPEX 921/1.779,50/1.297/4.577,50 EUR2023/kW sowie 733,50 EUR2023/kg H₂-Speicher bestehen; Batterie und ihre vorläufige EUR2025-Basis bleiben separat. Standort-WACC, Wetter und Strompreise behalten ihre bestehenden Quellen und Jahresrollen.

**Gemeinsamer Vertrag und Freigabe:** `manual-plant-limits-1` enthält die sieben Eingaben sowie `comparison_kind=standardized_scenario`, `geographic_scope=industrial_sites_only`, `assumption_reference`, `overlap_policy` und `overlap_evidence`. Die GUI verlangt im neuen Modus eine feste PEM-Leistung und eine gemeinsame positive Jahresnachfrage. Profile, Szenarien, Solver und Varianten werden für beide ausgewählten Standorte gleich übertragen. Die Standortprüfung liest auch den jeweils anderen Standort und weist widersprüchliche aktive Designwerte zurück. Bereits freigegebene aktive Flächengrenzen können nicht still ersetzt oder deaktiviert werden; sie müssen mit der manuellen Eingabe übereinstimmen. Originaldesigns und ihre Nachweise werden nicht überschrieben. Ein manueller Flächenkoeffizient wird als gewählte Annahme (`user_scenario`), nicht als Literaturfaktum oder erfundenes Quellenjahr behandelt.

**Speicherung:** Der GUI-Auftrag friert eine `manual_limits.json` je Ausführungsplan samt SHA256 ein; beide Dateien haben denselben Inhalt. Die native CLI übergibt `--manual-limits <Pfad>`. Der Standortloader bindet Datei und Hash, speichert die effektiven Felder im vorhandenen `land_use`-Block sowie den gemeinsamen Vertrag als `manual_comparison` und `input.eu_site_configuration.manual_limits`. Alternativ kann ein ausdrücklich bearbeitetes Design den gemeinsamen Wurzelblock `common_plant_limits` enthalten; ein widersprechender Datei-Override wird abgewiesen. Im ausgelieferten Design bleibt dieser neue Modus inaktiv. Sensitivitäts-Basissnapshots und Vergleichsidentitäten enthalten die aktiven Grenzen; der deaktivierte Modus behält seine bisherige Identität.

**Export und Prüfung:** Zusätzlich zu den bisherigen Kapazitäten, Kosten, Mengen und Flächen werden direkte und effektive Leistungsobergrenzen, ihre Auslastung, `fixed_pem_capacity_mw`, `pem_capacity_mode`, `electrolyzer_full_load_hours` und `electrolyzer_utilization_percent` gespeichert. Volllaststunden = annualisierte PEM-Strommenge / installierte PEM-Leistung; Auslastung = Volllaststunden / Kalenderjahresstunden. Bei einer Nullgrenze bleibt eine undefinierte Prozentzahl leer. Der unabhängige Validator rekonstruiert gemeinsame Vorgaben und Dateihashes, beide Standorte, Gleichheit/Leistungsgrenzen, Dispatch, Flächennutzung, Volllaststunden und vollständige jährliche PEM-Fixkosten ohne Import der Optimierungs-/Konfigurationshelfer. Die bisherigen Energie-, H₂-, Kosten-, Quellen- und Sensitivitätsprüfungen bleiben aktiv.

**Unlösbarkeit:** Eine unzureichende feste PEM-Leistung kann trotz unbegrenztem Netzbezug unlösbar sein. Solver melden `infeasible`; der Runner schreibt den bestehenden gesonderten Nachweis mit aktiver Konfiguration, ohne künstliche Kapazitäten oder LCOH. Neue GUI-Aufträge setzen seit 15.11.2026 die übrigen angeforderten Fälle nach einem belegten `infeasible` fort. Ohne das neue CLI-Flag gilt weiterhin der Abbruch beim ersten unlösbaren Fall. Nicht berechnete oder unlösbare Fälle werden nicht als erfolgreiche Vergleichszeilen ausgegeben.

**Aussagegrenzen:** Im freien, unbegrenzten Modell bleibt die bisherige homogene Nachfrageskalierung relevant. Feste PEM-Leistung und absolute EE-Grenzen ändern diese Versuchsanordnung: Auslastung, Fixkosten je kg und Engpässe können nachfrageabhängig werden. S0 kann weiterhin unbegrenzt Netzstrom beziehen; S1/S2 behalten zusätzliche monatliche/stündliche EE-Mengenbedingungen, S3 verbietet Netzimport. Es existiert keine vollständige Standortflächenbilanz für PEM, Kompressor, H₂-Speicher oder Batterie. Manuelle Budgets belegen keine Genehmigung, Grundstücksrechte oder tatsächliche lokale Verfügbarkeit. Literaturkandidaten bleiben ohne explizite Zahlenwahl deaktiviert.

<a id="methodik-block-b"></a>

## Kontrollgrößen und lokale Flächengrenzen im Hamburger Vergleich

Block B verwendet die Hamburger Referenzaufgabe aus Block A (20 MW PEM, 1.000.000 kg H₂/Jahr, D0, Stromregeln S0–S3). Das Untersuchungsmerkmal ist die am ehemaligen Kraftwerksstandort verfügbare Fläche je Technologie. Die Flächenbedarfe von 1,106 ha/MWp DC und 16,05 ha/MW bleiben als gemeinsame Szenariowerte erhalten. Auch Wetter, Preise, WACC, Technik, Batterieoption und direkt gesetzte Leistungsgrenzen sind bei einem Vergleich zum jeweiligen A-Fall konstant zu halten. Die wirksame Leistungsgrenze ist jeweils die kleinere aus der direkten MW-Grenze und dem Quotienten aus verfügbarer Fläche und spezifischem Flächenbedarf. Eine zusätzliche Flächengrenze kann daher ohne Wirkung bleiben, wenn die direkte Leistungsgrenze bereits strenger ist. [Hamburger Fall und Eingabebelege](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

Das Baufeld der Elektrolyse hat die Bezugsgröße MW PEM. Das PV-Potenzial der historischen Freiräumungsvariante hat die Bezugsgröße MWp DC. Nur ein datierter Nachweis der nutzbaren PV- bzw. Windparkfläche innerhalb derselben Arealgrenze kann die lokalen Budgets belegen. Offene Hektarangaben liefern keine Zahl für die Restriktion. [Quellen und Flächendefinitionen](Quellen.md#block-b-hamburg-quellen)

**Jahresenergiebilanz bei unlösbaren Stromregeln.** Eine notwendige Bedingung für S1/S2 folgt durch Summation der monatlichen bzw. stündlichen Mengenkorrelationen. Für S3 folgt sie aus der physischen Strombilanz ohne Netzimport. Bei zyklischem H₂-Speicher benötigt die Jahreslieferung mindestens Liefermenge × spezifischen PEM-Strombedarf. Dem steht als großzügige Obergrenze die Summe der stündlichen PV- und Windprofile bei maximal erlaubter installierter Leistung gegenüber. Die Batterie kann Energie zeitlich verschieben, ihr anrechenbarer Anfangsbestand ist null. Ist schon der reine PEM-Mindestbedarf größer als die EE-Obergrenze, reicht die Jahresenergie für diese drei Fälle nicht aus. Im umgekehrten Fall bleibt die Machbarkeit in den einzelnen Monaten und Stunden zu prüfen. [Anwendung auf den gespeicherten A+-Lauf](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg)

## Behandlung unlösbarer Fälle und reine GUI-Auswahl (15.11.2026)

Die beauftragte Änderung betrifft Auftragssteuerung und Darstellung, nicht die zulässige Lösungsmenge oder Zielfunktion. Der Runner fängt ausschließlich den nativen `HydrogenModelInfeasibleError` mit neu geschriebenem, zum Fall passenden Nachweis ab. Technische Fehler bleiben Fehler. Für S1/S2 heißt die Meldung, dass kein Betrieb sämtliche gewählten Eingaben und die modellierten monatlichen/stündlichen EE-Bedingungen zugleich erfüllt; eine isolierte Ursache oder vollständige RFNBO-Bewertung folgt daraus nicht.

`case_outcomes.json` unterscheidet `optimal` und `infeasible` mit Fall-/Szenarioidentität und Hashbindung. Nur optimale Fälle erhalten Kosten-, Kapazitäts- und Dispatch-Ergebniszeilen. Ist die Basis eines Szenarios unlösbar, können dennoch lösbare Nachfragevarianten gespeichert werden; relative Änderungen zu dieser fehlenden Basis bleiben undefiniert. Sind alle Fälle unlösbar, bleibt die Ergebnistabelle leer. Der unabhängige Validator prüft die vorhandenen optimalen Exporte unverändert; ein nur wegen fehlender/nachweislich unlösbarer Kern-Szenarien unvollständiger Vergleich wird ausdrücklich teilweise ausgewiesen, nicht als vollständige Abnahme umgedeutet.

Die GUI-Löschfunktion ändert ausschließlich die Sichtbarkeit gespeicherter Fälle. Originalinputs, native Ergebnisse, unlösbare Fallnachweise, Auftragsstatus und Prüfberichte bleiben erhalten. Ausgeblendete Fälle sind aus den normalen Ergebnisauswahlen entfernt; dies ändert weder ein historisches Experiment noch dessen ursprünglich angeforderte Fallzahl. CAPEX, OPEX, WACC, Technik, Wetter-/Preisdaten und alle Anlagen-/Flächengleichungen wurden in diesem Schritt nicht geändert. Keine wissenschaftlichen Jahresoptimierungen ausgeführt.
