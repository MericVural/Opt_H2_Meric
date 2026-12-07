# Kostenminimale Wasserstoffproduktion unter zeitlicher Stromkorrelation

## Manuskriptentwurf: Hamburg–Moorburg und Huelva–La Rábida

**Stand: 4. Oktober 2026 · Schritt-25-Entwurf mit nachträglicher gemeinsamer Sensitivitätserweiterung.**

Die folgenden Ergebnisabschnitte behandeln die historische EU-Untersuchung für 2024. Die
Namibia-Fallstudie bleibt Entwicklungs- und Validierungsreferenz. Er ist eine
fachliche Schreibgrundlage; eine fachliche Prüfung und die Anpassung an
die formalen Vorgaben der Hochschule stehen vor einer Einreichung noch aus.

**Fortschreibung zur Standortuntersuchung (01.12.2026).** Ein gesonderter Hamburger Großanlagenfall verwendet Wetter und Preise von 2023, 100 MW feste PEM-Leistung und eine Lieferung von 10 Mio. kg H₂/Jahr. Unter den gewählten Ausbaugrenzen war S0 optimal. Für S1 und S2 reicht die anrechenbare Jahresstrommenge nicht aus. Auch S3 ohne Netzimport ist unlösbar. Im geplanten Block B mit 20 MW und 1 Mio. kg H₂/Jahr fehlen weiterhin lokale Flächenbudgets. Die Betreiberangabe von 1,60 ha bezieht sich auf das Baufeld des realen Hubs. Die Ergebnisreihen der nachfolgenden historischen Untersuchung haben eine eigene Datenbasis. [A+-Lauf mit Rechennachweis](../docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) · [Standortbefund und Quellen](../docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

## Kurzfassung

Diese Untersuchung quantifiziert, wie monatliche und stündliche Zuordnung
erneuerbarer Strommengen die kostenminimale Auslegung einer Wasserstoffanlage
verändern. Ein lineares Optimierungsmodell dimensioniert PV, Onshore-Wind,
PEM-Elektrolyse, Verdichtung und Druckspeicher für eine feste Jahreslieferung von
3,65 Mio. kg H2 am Ausgang eines 300-bar-Speichers. Zwei hypothetische Anlagen in
Hamburg–Moorburg und Huelva–La Rábida werden mit allen 8.784 Stunden des lokalen
Kalenderjahrs 2024 unabhängig untersucht. Die Kosten werden in realen EUR 2023
angegeben; reale Finanzierungsbenchmarks von 2021 bleiben ein dokumentierter Proxy.

Der ursprüngliche Versuchsraum aus sechs Basisfällen und 60 zusätzlichen Nachfrage- bzw. Kostenvarianten umfasst 66 akzeptierte Jahreslösungen. Die anschließend angeglichene Sensitivitätsmatrix erweitert die Vereinigung auf 132 eindeutige EU-Kombinationen; ihre 96 gemeinsamen EU-Fälle werden im Nachtrag berichtet. Die D0-Basiskosten reichen von 4,2203 bis
7,1859 EUR/kg in Hamburg und von 3,8886 bis 6,4696 EUR/kg in Huelva. Der Wechsel
von Monats- zu Stundenkorrelation erhöht in beiden Basisfällen die Kosten und den
H2-Speicherbedarf. Huelva bleibt in allen geprüften gepaarten Fällen günstiger.
Diese Ordnung gilt für den untersuchten Versuchsraum; sie isoliert keinen einzelnen
Standorteinfluss. Das werktägliche Abnahmefenster erhöht die Kosten gegenüber
gleichmäßiger Lieferung um 3,29–7,52 %. Statische betriebliche Länderreferenzen
und regulatorische elektrische Teilintensitäten werden getrennt ausgewiesen.
Die Untersuchung belegt modellierte Mengenbedingungen, keine vollständige
RFNBO-Zertifizierung oder Lebenszyklusbilanz. [E1–E3]

## 1. Forschungsfrage und Beitrag

Die Forschungsfrage lautet: Wie beeinflussen zeitliche Stromversorgungskriterien,
historische Strompreise, Finanzierung und die H2-Abnahme die kostenminimale
Auslegung und die Wasserstoffgestehungskosten an zwei europäischen Standorten?
Der Beitrag besteht in einer prüfbaren Übersetzung ausgewählter regulatorischer
Kriterien in stündliche bzw. monatliche Mengenbedingungen, ihrer Verbindung mit
einem Kapazitäts- und Betriebsmodell und einer getrennten physischen und
regulatorischen Emissionsauswertung. Die Kosten- und Auslegungswirkungen werden
unter denselben technischen Annahmen mit historischen Daten quantifiziert. [E4]

Die Standorte bilden standardisierte hypothetische Anlagen in unterschiedlichen
Küstenkontexten ab. Die realen Projektankündigungen dienen der räumlichen Einordnung,
nicht der Übernahme tatsächlicher Auslegung, Finanzierung oder Genehmigungen.
Es gibt keinen Transport oder Energieverbund zwischen beiden Anlagen. [E4]

## 2. Regulatorischer und wissenschaftlicher Hintergrund

Die EU-Regeln für erneuerbare Kraftstoffe nicht biogenen Ursprungs unterscheiden
Anforderungen an erneuerbaren Strom und die Berechnung der Treibhausgasminderung.
Die delegierten Verordnungen 2023/1184 und 2023/1185 bilden die Primärquellen für
die untersuchten Stromkriterien und die elektrische THG-Teilrechnung. Das Modell
untersucht einen abgegrenzten Zuordnungspfad. Zusätzlichkeit, geografische
Korrelation und exklusive Stromallokation werden extern vorausgesetzt. [R1, R2, E5]

Im verwendeten konsolidierten Rechtsstand der Verordnung 2023/1184 vom
10. Juni 2024 beschreibt Artikel 6 grundsätzlich Monatskorrelation bis Ende
2029 und Stundenkorrelation ab 2030; eine nationale Vorziehung ist unter
den dort genannten Voraussetzungen möglich. S2 wird hier mit historischen
2024-Eingaben als Regelvergleich gerechnet und ist keine Prognose für 2030.
Die Niedrigpreis-Ausnahme ist deaktiviert. Die konkrete nationale Anwendung
wird durch diesen Schreibschritt nicht neu abgenommen. [R1, E4]

Der nächstliegende methodische Vergleich ist Brandt et al. (2024): ein
stündliches Jahresmodell zur wirtschaftlichen Bewertung grüner
Wasserstoffproduktion und regulatorischer Kriterien. Zeyen, Riepin und Brown
(2024) untersuchen zeitliche Zuordnung zusätzlich in einem europäischen
Stromsystemmodell. Ruhnau und Schiele behandeln die Wechselwirkung zwischen
historischen Preisen, zeitlichen Freiheitsgraden und Anlagenauslegung.
Die hier geprüften Detailaussagen dieser letzten Quelle beziehen sich ausdrücklich
auf ihr Autoren-Working-Paper von 2022. Die Auswahl ist gezielt und keine
systematische Literaturübersicht. [L1, L2, L5]

## 3. Modell und Systemgrenze

Die funktionelle Einheit ist 1 kg gasförmiger H2 am Ausgang des 300-bar-Speichers.
Elektrolyse, Verdichtung, Wasserbedarf und Druckspeicherung gehören zur Grenze.
Ammoniakproduktion, Transport, eine vollständige LCA und ein vollständiges
Vertrags- oder Zertifikatemodell sind ausgeschlossen. Kontinuierliche Kapazitäten
und stündliche Betriebsgrößen werden bei perfekter Kenntnis des historischen
Jahrs gemeinsam optimiert. Mindestlast, Anfahren, Teillastwirkungsgrade,
Degradation und Stackersatz werden nicht abgebildet. [E5]

Für erneuerbare Technologie j, Stunde t und installierte Kapazität K_j gilt:

\[
0\leq G_{j,t}\leq K_j CF_{j,t}\Delta t,\qquad 0\leq U_{j,t}\leq G_{j,t}.
\]

G bezeichnet modellierte Erzeugung und U ihren unmittelbar genutzten Anteil.
Leistungskapazitäten K werden in MW, G, U und E in MWh je Intervall gerechnet;
H, D, S und K_s sind H2-Mengen in kg. Es gilt Δt=1 h; e_el und e_c haben die
Einheit MWh/kg. λ ist der dimensionslose Verdichtungsverlust vor Speichereintritt;
eine zeitabhängige Tankselbstentladung ist nicht modelliert.
Die physische Strombilanz lautet:

\[
U_{PV,t}+U_{W,t}+E_{g,t}=E_{el,t}+E_{c,t}.
\]

Produktion H_t vor Verdichtungsverlust, PEM-Strombedarf e_el,
Verdichtungsstrombedarf e_c, Speicherzustand S_t und Pflichtlieferung D_t erfüllen:

\[
H_t=E_{el,t}/e_{el},\quad E_{c,t}=H_t e_c,\quad
S_t=S_{t-1}+(1-\lambda)H_t-D_t,\quad 0\leq S_t\leq K_s.
\]

Die Leistungsgrenzen sind 0 ≤ E_el,t ≤ K_el Δt und 0 ≤ E_c,t ≤ K_c Δt.

Die Jahresrandbedingung ist zyklisch: Anfangs- und Endfüllstand sind gleich.
Der Anfangsfüllstand wird mitoptimiert, sodass keine kostenlose Anfangsfüllung
verbraucht werden kann. Jede Stundenlieferung ist verbindlich. Der Speicher
entkoppelt Produktions- und Lieferzeit; das Lieferprofil selbst wird nicht
optimiert. Eine zusätzliche Entnahmeleistungsgrenze fehlt. [E5]

Die Zielfunktion minimiert annualisierte Investitions- und Betriebskosten:

\[
C_a=\sum_i K_i(CAPEX_i\,CRF_i+FOM_i)
+a\left(\sum_{t,j}G_{j,t}VOM_j+\sum_t E_{g,t}p_t+
\sum_t H_t w p_w\right),\qquad LCOH=C_a/Q_a.
\]

Einheiten werden vor der Kostenrechnung angeglichen; w wird in m³ Wasser/kg H2
und p_w in EUR/m³ eingesetzt. Der Kapitalwiedergewinnungsfaktor
ist CRF(r,n)=r(1+r)^n/((1+r)^n−1), mit CRF(0,n)=1/n. Für das vollständige
Schaltjahr gilt a=1 und Q_a=3.650.000 kg gelieferter H2. WACC dient als effektiver
realer Annuitätszins; Steuercashflows und Ersatzinvestitionen fehlen. Die genaue
Implementierung und alle Gleichungen stehen in der allgemeinen Methodik. [E5]

### Drei Stromversorgungsszenarien

| Szenario | Mengenbedingung | Bedeutung für den Vergleich |
|---|---|---|
| S0 | Keine zusätzliche EE-Mengendeckung; G_j,t = U_j,t | Freie Referenz mit Netzbezug |
| S1 | EE-Erzeugung deckt Elektrolyse und Verdichtung im jeweiligen Ortsmonat | Erzeugte Überschüsse dürfen zugeordnet werden |
| S2 | Gleiche Deckung in jeder physischen Stunde | Gleiche Allokationskonvention wie S1, engere zeitliche Korrelation |

Für S1 gilt über die Stunden eines Ortsmonats die Summe von
G_PV+G_W ≥ E_el+E_c; für S2 gilt die Bedingung stündlich. Erzeugter Überschuss
G−U kann zugeordnet werden. Verfügbare, aber nicht erzeugte Energie ist Abregelung
und wird nicht angerechnet. Reale Einspeisung, Vertragsabnehmer und die Vermeidung
einer Doppelzählung werden nicht modelliert. Exporterlöse, Exportgrenzen und
zusätzliche PPA-Kosten fehlen. S0→S1 verändert daher sowohl die EE-Mengendeckung
als auch die Zulässigkeit dieser Allokation. Nur S1→S2 isoliert die zeitliche
Korrelation bei gleichbleibender Allokation. [E4, E5]

## 4. Daten und Versuchsanordnung

Die aktive Beobachtungsbasis ist 2024. Die durch Open-Meteo verarbeiteten
ERA5-Daten werden mit der vorhandenen PV- und Windprofilberechnung in stündliche
Kapazitätsfaktoren übersetzt. Strahlungsintervalle und meteorologische
Zeitpunktwerte werden entsprechend ihren Quellenkonventionen zugeordnet.
SMARD liefert Day-Ahead-Preise der Zone DE-LU; REData-Spotindikator 600 liefert
die spanische Marktpreisreihe mit OMIE als ursprünglicher Marktquelle.
UTC erhält die physische Stundenfolge; Nachfragefenster und Monatsgruppen
verwenden Europe/Berlin bzw. Europe/Madrid. [E4]

| Datengröße | Hamburg | Huelva | Einordnung |
|---|---:|---:|---|
| PV-Profilvolllaststunden | 1.127,24 | 1.846,30 | Modellierte Wetterprofile 2024 |
| Wind-Profilvolllaststunden | 1.959,64 | 1.284,89 | Modellierte Wetterprofile 2024 |
| Preisjahresmittel [EUR 2023/MWh] | 76,6012 | 61,2799 | Ungewichtetes historisches Mittel |
| Stunden mit negativem Preis | 457 | 247 | Negative Werte bleiben erhalten |
| Statischer Betriebsfaktor [kg CO2e/MWh] | 304,6503 | 128,8102 | Nationale Netto-Erzeugungsnäherung 2024 |
| Realer WACC PV / Wind / H2 | 1,30 / 1,30 / 3,30 % | 3,60 / 3,10 / 5,35 % | 2021-Finanzierungsproxy |

Die Marktpreise werden mit dem Verhältnis der nationalen Eurostat-HVPI-Jahresmittel
2023/2024 auf EUR 2023 deflationiert. Das gemeinsame Brandt-Technikpaket nutzt u.a.
52,5 kWh PEM-Strom je kg vor Verdichtungsverlust, 1,7875 kWh/kg effektive
Verdichtung und 0,5 % H2-Verlust. Gleiche Technikwerte sind bewusst gesetzte
Vergleichsannahmen, keine lokalen Angebote. Die vollständige Kostenparametrisierung
mit Lebensdauern und OPEX steht in der EU-Fallstudie. [E4, L1]

IRENA liefert reale Nachsteuerbenchmarks für PV und Wind mit Bezugsjahr 2021.
Für die drei H2-Komponenten wird der vorab festgelegte Mittelwert beider
EE-Raten um zwei Prozentpunkte erhöht. Das ist eine offengelegte Übertragung
des Literatur-Risikoaufschlags und keine beobachtete Projektfinanzierung.
Die Jahresrollen sind damit: Wetter, Markt und Betriebsreferenz 2024;
Geldbasis EUR 2023; Finanzierungsproxy 2021; verwendete normative Länderwerte
mit Referenzjahr 2020. Das Modell behauptet keine vollständige 2024-Übereinstimmung
aller Eingaben. [E4, L1, L4, R2]

Alle Profile liefern dieselbe Jahresmenge. D0 liefert in 8.784 Stunden gleichmäßig,
D1 täglich von 08:00 bis vor 20:00 Ortszeit in 4.392 Stunden, D2 nur
Montag–Freitag in diesem Fenster in 3.144 Stunden. Feiertage werden nicht
ausgeschlossen. Dies sind synthetische Pflichtlieferungsprofile. D1/D2 sind
andere zeitliche Nachfragen, keine optimierten Abnahmeverträge. [E4]

Der Versuch umfasst sechs D0-Basisfälle, zwölf zusätzliche D1/D2-Fälle und
48 ökonomische Varianten mit D0. Die ökonomischen OAT-Interventionen sind:
Preisoffset ±20 EUR 2023/MWh, Verschiebung aller fünf WACC um ±1 Prozentpunkt,
PEM-CAPEX ×0,75/1,25 und PEM-Strombedarf ×0,90/1,10. Je Variante ändert sich
ein Einfluss. Die Bandbreiten sind weder gleich große standardisierte Eingriffe
noch Wahrscheinlichkeits- oder Konfidenzintervalle. Kombinierte Varianten
werden nicht gerechnet. [E2, E4]

## 5. Ergebnisse und Betrieb

### Basisfälle bei gleichmäßiger Lieferung

| Standort | Fall | LCOH [EUR 2023/kg] | Netzbezug [GWh/a] | PV / Wind [MW] | PEM [MW] | H2-Speicher [t] |
|---|---|---:|---:|---:|---:|---:|
| Hamburg | S0 | 4,2203 | 199,145 | 0,000 / 0,000 | 43,131 | 11,063 |
| Hamburg | S1 | 5,5641 | 44,869 | 84,902 / 76,448 | 38,655 | 15,641 |
| Hamburg | S2 | 7,1859 | 24,542 | 91,145 / 73,653 | 49,664 | 126,537 |
| Huelva | S0 | 3,8886 | 137,882 | 43,467 / 0,000 | 33,149 | 6,116 |
| Huelva | S1 | 4,8640 | 69,566 | 138,633 / 0,000 | 48,088 | 9,450 |
| Huelva | S2 | 6,4696 | 40,642 | 151,032 / 10,435 | 75,783 | 34,000 |

Quelle: die sechs originalen D0-Lösungen [E1]. Der Kostenaufschlag gegenüber S0
beträgt für S1/S2 in Hamburg 31,84/70,27 %, in Huelva 25,08/66,37 %.
Diese Aufschläge betreffen den gesamten Szenariowechsel. Der getrennte
S1→S2-Aufschlag beträgt **29,15 % in Hamburg und 33,01 % in Huelva**, berechnet
als 100 × (LCOH_S2/LCOH_S1 − 1). [E3]

Die Kapazitäten beschreiben die gespeicherten optimalen LP-Lösungen.
Die Eindeutigkeit jeder Kapazitätsentscheidung wurde nicht nachgewiesen;
alternative Lösungen mit gleicher minimaler Zielfunktion können bestehen. [E3, E5]

Hamburgs S0-Lösung installiert keine PV und keinen Wind. Die Speicher- und
PEM-Kapazitäten ermöglichen zeitlich selektiven Netzbezug trotz gleichmäßiger
Lieferung. Der bezugsgewichtete Preis beträgt 49,645 EUR/MWh gegenüber
76,601 EUR/MWh im ungewichteten Jahresmittel; rund 20.381,911 MWh werden in
negativen Preisstunden bezogen. Das erklärt die günstige modellierte
Netzreferenz unter dieser Großhandelsgrenze und historischer Voraussicht. [E1, E4]

S2 erhöht gegenüber S1 den nutzbaren H2-Speicher in Hamburg von 15,641 auf
126,537 t, in Huelva von 9,450 auf 34,000 t. Größere PEM-Leistungen und Speicher
erlauben Produktion in zeitlich passenden Stunden und Lieferung in anderen
Stunden. Die konkreten Kapazitäten gelten für diese Profile; ein allgemeiner
Speicherbedarf pro kg Jahreslieferung folgt daraus nicht. [E1, E3]

### Nachfrage und ursprüngliche ökonomische Sensitivität (66-Fall-Versuchsraum)

D1 verändert die Kosten gegenüber dem passenden D0-Fall um −0,95 bis +0,60 %.
In Huelva S1/S2 sinken die Kosten leicht. D2 erhöht sie in allen sechs
Standort-/Szenariokombinationen um 3,29–7,52 %. Die Auslegungsantwort ist
fallspezifisch: Huelva S2 nutzt mit D1 30,752 t und mit D2 52,017 t Speicher
gegenüber 34,000 t bei D0. Die Profile verändern die zeitliche Pflichtlieferung;
eine engere Abnahme ist deshalb nicht automatisch eine teurere, streng
geschachtelte Restriktion desselben Optimierungsproblems. [E2, E3]

| OAT-Einfluss | Beobachtete LCOH-Änderung gegenüber D0 über beide Standorte und S0/S1/S2 |
|---|---:|
| Preisoffset ±20 EUR/MWh | −26,63 bis +17,77 % |
| WACC ±1 Prozentpunkt | −8,56 bis +9,15 % |
| PEM-CAPEX ±25 % | −7,12 bis +7,00 % |
| PEM-Strombedarf ±10 % | −8,87 bis +8,83 % |

Die Spannweiten beruhen auf unterschiedlichen Eingriffen und sind keine
vergleichbaren Elastizitäten. Die Netzreferenz S0 reagiert deutlich auf den
Preisoffset; kapitalintensivere Mengenabdeckung reagiert stärker auf WACC.
Die Lösungen passen Betrieb und Kapazitäten jeweils neu an, sodass Reaktionen
auf positive und negative Stufen asymmetrisch ausfallen können. [E2, E3]

Ein anschaulicher Betriebswechsel ist Huelva S2 bei +20 EUR/MWh: Die LCOH
steigen nur von 6,4696 auf 6,4716 EUR/kg, während der Netzbezug von
40,642 auf 0 GWh/a fällt. Die fünf Kapazitäten bleiben in diesen beiden
Lösungen gleich. Bei −20 EUR/MWh sinken die Kosten dagegen um 7,12 %.
Die geringe Reaktion einer Stufe belegt daher keine allgemeine
Preisunabhängigkeit. [E2, E3]

Bei ausgeschalteter Niedrigpreis-Ausnahme und sonst unveränderten Eingaben und
Nebenbedingungen verändert der globale additive Offset δ nur die Zielfunktion.
Die optimierten Jahreskosten C(δ)=min_x[C_0(x)+δ E_Netz(x)]
sind als Minimum affiner Funktionen konkav und wegen E_Netz ≥ 0 nicht fallend.
Ein höherer Preis kann den optimalen Netzbezug verringern. Alle sechs
Standort-/Szenariotripel −20/0/+20 bestätigen diese Eigenschaften. Huelva S2
hätte bei unverändertem Basisbetrieb einen Mehrkostenposten von
20 × 40.642 MWh / 3.650.000 kg ≈ 0,2227 EUR/kg; die neue optimale Lösung
steigt tatsächlich nur um rund 0,002045 EUR/kg. Dieser Vergleich erklärt die
Anpassung durch Neuoptimierung, ohne sie als zusätzliche Rechenvariante auszugeben. [E3]

Huelva ist in allen 33 gepaarten Standortvergleichen günstiger. In allen
22 Standort-/Varianten-Gruppen bleibt S0 ≤ S1 ≤ S2 erhalten. Das sind
beobachtete Ordnungen im geprüften Versuchsraum; weitere Jahre, kombinierte
Risiken und asymmetrische Standortänderungen wurden nicht geprüft. Die gepaarten
Fälle sind keine unabhängigen statistischen Stichproben. [E2, E3]

### Zwei unterschiedliche Emissionsaussagen

Die betriebliche Referenz wird aus physischem Netzbezug berechnet:

\[
I_{op}=\frac{EF_{Land}^{Proxy}\sum_t E_{g,t}}{\sum_t D_t}.
\]

Der Länderproxy kombiniert die frühe EEA-Bruttoschätzung 2024 mit dem eigenen
Eurostat-Verhältnis Brutto-/Nettoerzeugung. Er ist kein veröffentlichter
EEA-Nettofaktor, Verbrauchsmix oder marginaler Stundenfaktor. Für Huelva wird
Spanien einschließlich Inseln als nationaler Proxy verwendet. Quellenrevisionen
und die Nennernäherung bleiben Unsicherheiten ohne belegtes numerisches
Konfidenzintervall. [E4]

| Standort | S0 betrieblich | S1 betrieblich | S2 betrieblich | S1/S2 regulatorische elektrische Teilintensität |
|---|---:|---:|---:|---:|
| Hamburg | 16,622 | 3,745 | 2,048 | 0,000 |
| Huelva | 4,866 | 2,455 | 1,434 | 0,000 |

Alle Werte in kg CO2e/kg geliefertem H2, Quelle [E1]. Regulatorische Null
entsteht durch qualifiziert vorausgesetzte EE-Mengenzuordnung, obwohl
physischer Netzimport bestehen kann. Sie bedeutet weder physische
Emissionsfreiheit noch einen vollständigen Produkt-Fußabdruck. Der betriebliche
Faktor bewertet hier ausschließlich die Netzbezugsmenge; mit einem konstanten
Faktor kann kein Emissionsvorteil der Wahl einzelner Betriebsstunden nachgewiesen
werden. Betrieb und Kapazitäten werden in S0/S1/S2 kostenbasiert optimiert;
eine neue betriebliche CO2-Obergrenze oder ein CO2-Preis ist nicht Bestandteil
dieser Untersuchung. Der regulatorische THG-Teiltest ist eine nachgelagerte
Ergebnisprüfung und keine zusätzliche LP-Nebenbedingung. Unter vollständig
angenommener EE-Zuordnung in S1/S2 bindet dieser elektrische Nullwerttest
die Optimierung nicht zusätzlich. [E4, E5]

## 6. Diskussion und Literaturvergleich

Brandt et al. verbinden ebenfalls erneuerbare Erzeugung, Elektrolyse,
Verdichtung und H2-Speicherung in einer stündlichen Kostenoptimierung. Das
gemeinsame Kostenjahr und verwandte Komponenten erlauben einen methodischen
Vergleich. Unsere 2024-Stundenreihen, Lieferprofile, konstante PEM-Energieannahme
und Szenariendefinitionen unterscheiden sich jedoch von deren Versuch. Die
Literatur dient deshalb zur Einordnung des Mechanismus, nicht zur numerischen
Bestätigung der hier berechneten LCOH. [L1]

Zeyen et al. zeigen, dass flexible Elektrolyse und H2-Puffer den Kostenaufschlag
enger zeitlicher Zuordnung begrenzen können; Speicherart und Betriebsfreiheit
sind dafür entscheidend. Unsere steigenden S2-Speicher und PEM-Kapazitäten
sind mit diesem Mechanismus vereinbar. Der konkrete Kostenaufschlag ist
wegen unterschiedlicher Systemgrenzen und Speicherannahmen nicht direkt
vergleichbar. Die Autoren berechnen zudem die Änderung von Systememissionen
gegenüber einem Stromsystem ohne zusätzliche H2-Nachfrage. Ein solcher
Gegenfaktualfall ist hier nicht modelliert. [L2, E1, E3]

Das Working-Paper von Ruhnau und Schiele zeigt den wirtschaftlichen Zusammenhang
zwischen historischen Preisen, Lockerung der Gleichzeitigkeit und
Anlagenflexibilität. Andere Preisjahre, ein windgeprägter Standort,
Stromkaufaufschläge, Finanzierung und stündliche Marginalfaktoren verhindern
einen direkten Vergleich absoluter Kosten und Emissionsänderungen. Insbesondere
variiert unsere D1/D2-Untersuchung den verpflichtenden Liefervektor; sie optimiert
keine frei verschiebbare H2-Nachfrage. [L5, E4]

Ricks, Xu und Jenkins unterscheiden zugerechnete Verbrauchsemissionen von
Änderungen der gesamten Stromsystememissionen. Ihr US-Systemmodell mit
zusätzlicher und lieferbarer sauberer Erzeugung untersucht einen anderen
Nachweis als unsere nationale Jahresreferenz. Der qualitativ geprüfte
Autoren-Preprint von 2022 macht diese Grenze deutlich: Ein niedriger
zugerechneter Wert allein beweist keine vermiedenen Systememissionen.
Die regulatorischen Nullwerte unserer S1/S2-Fälle werden daher nicht als
systemischer Klimavorteil ausgegeben. [L3, E4, E5]

IRENA begründet die Angabe von Finanzierung nach Land, Technologie und
Datenjahr. Der Hauptbericht behandelt überwiegend nominale Nachsteuer-
Umfragewerte; die hier verwendeten realen 2021-Annahmen stehen im separaten
Anhang mit ursprünglicher Datenreferenz IRENA (2022). Die WACC-Varianten
adressieren diese Kostenabhängigkeit, ersetzen aber keine aktuelle
Projektfinanzierung. [L4, E4]

Die robuste Aussage über die Literatur hinweg betrifft damit den Mechanismus:
zeitliche Beschaffungsbedingungen, Betriebsfreiheit, Speicher und Finanzierung
prägen Kosten und Auslegung. Unterschiedliche Beobachtungsjahre,
Markt-/Vertragsgrenzen und Emissionsmethoden begrenzen die Übertragung
absoluter Zahlen. Die geprüften Primärdateien, Versionen und Abschnittslokatoren
sind im [Literaturarchiv](../outputs_h2/eu_case_studies/historical_2024/step25/discussion_20261004/literature/STEP25_LITERATURVERGLEICH.md)
mit ihren zulässigen Vergleichsclaims dokumentiert. [L1–L5]

### Datenunsicherheit und Übertragbarkeit

Die konsistente Beobachtungsbasis 2024 erleichtert die gemeinsame Interpretation
von Wetter und Markt. Ein einzelnes Jahr mit perfekter Voraussicht ist jedoch
keine Prognose oder mehrjährige Investitionsbewertung. Reanalysezellen ersetzen
keine Projektvermessung oder Windgutachten; die V90-Profilannahme beschreibt
nicht automatisch die heute vorgesehene Turbine. [E4, E5]

Die Großhandelsgrenze ohne Netzanschlusskosten und Netzanschlussleistungsgrenzen,
Netzentgelte, Steuern, Beschaffungsmarge
und PPA-Zusatzkosten begrenzt die Übertragung auf reale Projekte. Negative
Importkostenposten sind die Summe von Preis mal Netzbezug, keine Exportvergütung.
Die reale Finanzierungsreihe von 2021, der angenommene H2-Risikoaufschlag und
die fehlende detaillierte Ersatzrechnung begrenzen die absolute LCOH-Aussage.
Die WACC-Sensitivität zeigt Reaktionen auf ein festgelegtes Band, schätzt aber
keinen historischen 2024-WACC nachträglich. [E4, E5]

Die statischen Faktoren schließen die Eingabelücke der aktiven Betriebsrechnung
durch eine belegte Jahresreferenz. Sie schließen nicht die offene Untersuchung
zur früheren stündlichen Technologierekonstruktion. Deren fehlende
Kategorie-/KWK-Nachweise werden weder als Nullwerte noch als Fehlerprozentsatz
der statischen Rechnung übertragen. Zeitliche Emissionssteuerung und
konsequenzielle Systemeffekte benötigen zusätzliche Daten und Methoden. [E4]

Die Mengenallokation der erzeugten EE-Überschüsse ist eine zentrale
Modellkonvention. Ohne reale Export- und Vertragsprüfung kann ihr Ergebnis
keinen Zertifizierungsanspruch tragen. Auch ein bestandener THG-Test der
elektrischen Teilbilanz vervollständigt keine Bilanz für Vorleistungen,
Verarbeitung und Transport. Die normative Aktualität der verwendeten
Tabelle-A-Werte ist vor einer Zertifizierung erneut zu prüfen. [E4, E5, R2]

Eine Übertragung auf weitere Standorte setzt eigene Wetter-, Preis-, Faktor-
und Finanzierungsdaten sowie denselben transparenten Systemgrenzenvertrag
voraus. Namibia dient ausschließlich der Entwicklungshistorie; seine
Länderproxies oder Ergebnisse werden nicht als EU-Basisannahmen übertragen.
Prioritäre Erweiterungen wären weitere Wetter-/Marktjahre, reale Strom- und
Allokationskosten, eine Zerlegung der Standorteinflüsse und erst bei ausreichender
Datenlage eine dynamische bzw. systemische Emissionsbewertung. Diese Erweiterungen
sind nicht als bereits durchgeführt zu verstehen. [E4, E5]

## 7. Fazit zur Forschungsfrage

Die untersuchten Stromkriterien verändern unter transparenten Annahmen sowohl
Kosten als auch Auslegung. Der Vergleich S1→S2 zeigt für die D0-Basis höhere
Kosten, größere PEM-Leistung und erheblich größeren H2-Speicher bei
Stundenkorrelation. Huelva ist in den geprüften gemeinsamen Variationen
günstiger, wobei Wetter, Preise und Finanzierung gemeinsam variieren.
Die Lieferform beeinflusst die optimale Speicherung und Kosten; D2 erhöht
hier die Kosten, D1 wirkt klein und teilweise kostensenkend. Preisniveau,
Finanzierung und PEM-Strombedarf erzeugen relevante, fallabhängige Reaktionen.
Diese Ergebnisse beantworten die Forschungsfrage für das historische Jahr
2024 und den definierten Versuchsraum. [E1–E3]

Die getrennten Emissionskennzahlen beantworten verschiedene Fragen:
physischer Netzbezug wird mit einer statischen nationalen Referenz bewertet;
regulatorisch zugeordneter erneuerbarer Strom erhält in der elektrischen
Teilrechnung Faktor null. Daraus folgt keine physische Emissionsfreiheit,
vollständige LCA oder vollständige RFNBO-Zertifizierung. Der wissenschaftliche
Anspruch ist eine nachvollziehbare technoökonomische Kriterienanalyse mit
offengelegten Daten- und Modellgrenzen. [E4, E5]

## 8. Reproduzierbarkeit und Nachweise

Der ursprüngliche Schritt-25-Schreibschritt führte keine neuen Jahresoptimierungen aus. Seine Resultate
stammen aus den abgenommenen sechs Basisfällen und 60 zusätzlichen Varianten.
Die Resultatabnahme umfasst separat 224/224 Prüfungen der ursprünglichen D0-Fälle
und 2240/2240 Prüfungen der neuen Varianten; der zusätzliche Step24-Audit besteht
4975/4975 Prüfungen. Die Softwareabnahme mit 618 Tests und sechs Unterprüfungen
ist ein eigener Nachweis. Diese Zähler werden nicht addiert. Neue abgeleitete
Vergleiche, Quellenzuordnung und Prüfung dieses Manuskripts liegen im Step25-Archiv.
Der Modellkern und ursprüngliche Ergebnisse bleiben unverändert. [E1, E2, E3]

### Gespeicherte Projektnachweise

- **E1:** [Sechs D0-Basisfälle und Figuren](../outputs_h2/eu_case_studies/historical_2024/step23/base_cases_20261004/results/eu_D0_base_cases.csv).
- **E2:** [66 Ergebnisfälle](../outputs_h2/eu_case_studies/historical_2024/step24/sensitivities_20261004/results/all66_result_cases.csv), [Nachfragevergleich](../outputs_h2/eu_case_studies/historical_2024/step24/sensitivities_20261004/results/demand_profile_comparison.csv) und [ökonomischer Vergleich](../outputs_h2/eu_case_studies/historical_2024/step24/sensitivities_20261004/results/economic_OAT_comparison.csv).
- **E3:** [Reproduzierbare Vergleichsableitung](../outputs_h2/eu_case_studies/historical_2024/step25/discussion_20261004/result_analysis/step25_result_claims.json), [Interpretation und Reproduktionsbefehl](../outputs_h2/eu_case_studies/historical_2024/step25/discussion_20261004/result_analysis/INTERPRETATION_FUER_SCHRITT25.md), [Scope-Prüfung](../outputs_h2/eu_case_studies/historical_2024/step25/discussion_20261004/scope_review/STEP25_SCOPE_REVIEW.md) und [Manuskriptabnahme](../outputs_h2/eu_case_studies/historical_2024/step25/discussion_20261004/acceptance_report.json).
- **E4:** [EU-Fallstudie: Daten, Parameter, Systemgrenzen und Laufreproduktion](../docs/fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md).
- **E5:** [Allgemeines Modell und Methodik](../docs/MODELL_UND_METHODIK.md), [Optimierung](../opt_hydrogen_functions.py), [RED-Teilprüfung](../red_iii_data.py).

### Literatur und regulatorische Primärquellen

- **L1:** Brandt, J. et al. (2024). *Cost and competitiveness of green hydrogen and the effects of the European Union regulatory framework*. Nature Energy 9, 703–713. [DOI: 10.1038/s41560-024-01511-z](https://doi.org/10.1038/s41560-024-01511-z). Geprüfte Version: publizierter Originalvolltext; das Supplement liefert das technische Kostenpaket, dessen Parameterprüfung in E4 dokumentiert ist.
- **L2:** Zeyen, E., Riepin, I. und Brown, T. (2024). *Temporal regulation of renewable supply for electrolytic hydrogen*. Environmental Research Letters 19, 024034. [DOI: 10.1088/1748-9326/ad2239](https://doi.org/10.1088/1748-9326/ad2239), [geprüftes publiziertes Original](https://d-nb.info/1341600939/34).
- **L3:** Ricks, W., Xu, Q. und Jenkins, J. D. (2022), Version 2. *Minimizing emissions from grid-based hydrogen production in the United States*. [Geprüfter Autoren-Preprint](https://doi.org/10.5281/zenodo.7349406). Spätere Veröffentlichung: Environmental Research Letters 18, 014025 (2023), [DOI: 10.1088/1748-9326/acacb5](https://doi.org/10.1088/1748-9326/acacb5). Detailprüfung hier anhand des ausdrücklich bezeichneten Preprints; publizierte Bibliografie und qualitative Kernaussagen wurden zusätzlich bestätigt.
- **L4:** IRENA (2023). *The cost of financing for renewable power*. Abu Dhabi. ISBN 978-92-9260-530-8. [Originalbericht](https://www.irena.org/Publications/2023/May/The-cost-of-financing-for-renewable-power) und [separater Anhang mit realen 2021-WACC, Figure A1](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2023/May/IRENA_Cost_of_financing_renewable_power_Appendix_2023.pdf). Der Anhang verweist auf IRENA (2022), *Renewable power generation costs in 2021*.
- **L5:** Ruhnau, O. und Schiele, J. (2022). *Flexible green hydrogen: Economic benefits without increasing power sector emissions*. [Geprüftes Autoren-Working-Paper](https://hdl.handle.net/10419/258999). Spätere, bibliografisch geprüfte Veröffentlichung: *Flexible green hydrogen: The effect of relaxing simultaneity requirements on project design, economics, and power sector emissions*. Energy Policy 182, 113763 (2023), [DOI: 10.1016/j.enpol.2023.113763](https://doi.org/10.1016/j.enpol.2023.113763). Detaillierte Vergleichsaussagen beruhen hier auf der Working-Paper-Version.
- **R1:** Europäische Kommission. Delegierte Verordnung (EU) 2023/1184, [verwendeter konsolidierter Rechtsstand 10.06.2024](https://eur-lex.europa.eu/eli/reg_del/2023/1184/2024-06-10/eng), insbesondere Artikel 4–9.
- **R2:** Europäische Kommission. [Delegierte Verordnung (EU) 2023/1185](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj/eng), insbesondere Anhang A und C, Tabelle A. Verwendete Länderreferenzen 2020: DE 99,3 und ES 54,1 g CO2e/MJ Strom, entsprechend 357,48 und 194,76 kg CO2e/MWh; die Quelle enthält einen Aktualisierungsvorbehalt.

Die direkten Wetter-, Markt-, Eurostat-, EEA- und Standortquellen mit Einheiten,
Bezugsjahren, Abrufen und Hashes stehen bei den jeweiligen Eingaben in E4.
Der Step25-Literaturabruf vom 04.10.2026 ergänzt diesen Datenvertrag und
überschreibt keine früheren Quellen oder Ergebnisdateien.

## 9. Nachtrag: Gemeinsame Sensitivitätsmethodik mit Namibia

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

| Einfluss | Namibia | Hamburg | Huelva |
|---|---:|---:|---:|
| Preisniveau | -34.06 bis +2.23 % | -49.52 bis +26.53 % | -41.55 bis +19.88 % |
| WACC | -25.27 bis +27.37 % | -6.99 bis +7.40 % | -13.46 bis +14.67 % |
| PEM-CAPEX | -9.01 bis +8.76 % | -5.17 bis +4.55 % | -7.12 bis +7.00 % |
| PEM-Strombedarf | -9.40 bis +9.31 % | -8.87 bis +8.82 % | -8.87 bis +8.83 % |
| PV-CAPEX | -10.16 bis +10.03 % | -4.12 bis +3.45 % | -9.91 bis +9.88 % |
| Wind-CAPEX | -3.59 bis +0.00 % | -26.07 bis +15.15 % | -11.49 bis +0.38 % |
| Speicher-CAPEX | -1.74 bis +1.68 % | -7.08 bis +6.96 % | -2.60 bis +2.43 % |

Spannweiten über S0/S1/S2 und die jeweiligen Parameterstufen; keine normierten Elastizitäten.

Gleiche Diagnose- und Grafikmethoden machen die Eingabedaten nicht identisch:
Namibia verwendet TMY-Monate 2007–2016 mit technischem UTC-Index 2025 und 8.760
Stunden, die EU tatsächliches lokales 2024 mit 8.784 Stunden. Beide liefern
3.650.000 kg H2/a und verwenden die gleiche funktionelle Einheit. Namibia nutzt
11 % Regional-WACC, die EU dokumentierte komponentenspezifische 2021-Proxies.
Das Preisjahr des Namibia-Konstantpreises ist nicht vollständig belegt; EUR-2023-
Technologiekosten allein belegen keine Deflation dieses Strompreises.
Ein LCOH-Unterschied zwischen Ländern isoliert daher keinen kausalen Standorteffekt.
Namibias historische regulatorische 220er-Proxybewertung und die EU-Table-A-Faktoren
sind in den Emissionsbildern als unterschiedliche Quellenrollen bezeichnet.
Regulatorische Nullwerte betreffen die elektrische Teilbilanz, keine vollständige
RFNBO-Zertifizierung oder physische Emissionsfreiheit.

Der Haupttext und seine ursprünglichen 33 gepaarten Vergleiche beziehen sich auf den historischen 66-Fall-Versuchsraum. Aussagen werden nicht ungeprüft auf die erweiterten Fälle verallgemeinert. Die neue Matrix ist eine ergänzende Diagnoseanalyse; ursprüngliche Literatur- und Regulatorikbelege bleiben gültig in ihrer dokumentierten Fassung.

**E6:** [Grafikübersicht](../outputs_h2/cross_case_consistency/alignment_20261004/figures/GRAFIKEN_UEBERSICHT.md); [144-Fall-Tabelle](../outputs_h2/cross_case_consistency/alignment_20261004/results/common_sensitivity_comparison.csv); [Laufvertrag](../outputs_h2/cross_case_consistency/alignment_20261004/experiment_contract.json); [Abnahme](../outputs_h2/cross_case_consistency/alignment_20261004/completion_receipt.json).
