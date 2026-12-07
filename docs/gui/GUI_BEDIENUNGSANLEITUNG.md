# H₂-Forschungswerkstatt – Bedienungsanleitung

## Freie Jahresmenge vor dem Start (02.11.2026)

1. **Analyse** öffnen, Standort und Lieferprofil wählen; beispielsweise
   **Anlage auslegen** oder **Stromregeln vergleichen**.
2. **Neu berechnen** wählen. Im bestehenden Formular steht sichtbar
   **Gewünschte H₂-Jahresliefermenge [kg/Jahr]**. Die Vorgabe stammt aus dem
   geprüften Originalprofil; aktuell EU 2023: 3.650.000 kg/Jahr.
3. Die gewünschte positive Zahl ohne Tausendertrennzeichen eingeben, z. B.
   `2345678,91` oder `2345678.91`. Es gibt keine Beschränkung auf Prozentstufen.
   Leere, ungültige, nicht endliche, negative und Nullwerte sperren den Start.
4. Profil, Szenarien, Solver und Batterie wie bisher wählen. Die Startübersicht
   zeigt Originalmenge, gewählte Basismenge und Nachfragefaktor je Profil.
5. **Untersuchung jetzt berechnen** startet neue Optimierungen. Die PEM-Leistung
   wird weiterhin kostenoptimal bestimmt. Vorhandene Ergebnisse bleiben erhalten.

Bei mehreren Standorten gibt es ein Feld je Standort; die Menge gilt jeweils für
alle gewählten Profile. Ein Standort-/Profilwechsel bekommt seinen eigenen
Eingabekontext. Unter **Sensitivitätsanalyse** gilt dasselbe Basisfeld: 100 % ist
die neu gewählte Basismenge, ein zusätzlicher Faktor 1,25 bedeutet 125 % davon.
Die Lieferfenster von D0/D1/D2 ändern sich durch die Mengeneingabe nicht.

Im Ergebnis zeigt **H₂-Lieferauftrag und optimierte Anlage** gewählte Basismenge,
vorgegebene Fallmenge, erfüllte Jahreslieferung, Profil, tatsächliche Faktoren,
Anlagenkapazitäten, LCOH und Jahreskosten. Tabellen-/native Exporte enthalten
dieselben Mengenangaben. **Rechenweg dieser Ausführung** zeigt den gespeicherten
Auftrag und seine konkrete Nachfrageskalierung. Alte Ergebnisse bleiben lesbar;
fehlende historische Eingabefelder werden nicht rückwirkend ergänzt.

Die aktive EU-Studie bleibt 2023; historische 2024- und Namibia-Bezüge behalten
ihren Kalender. Gespeicherte Aufträge bewahren die Wahl auch nach einem erneuten
Öffnen der GUI. Ein abgebrochener Modellprozess wird weiterhin nicht automatisch
fortgesetzt; ein neuer Auftrag muss bewusst gestartet werden. Ein expliziter
neuer Mengenauftrag verwendet keine alte Lösung als skalierbares Ergebnis.
[Prüfnachweis und Grenzen](GUI_JAHRESMENGE_ABNAHME.md).

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](../DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).


**Oberfläche U2 · 12. Oktober 2026.** Die App dient der Forschungsfrage: Wie verändern modellierte Stromversorgungskriterien, Standortbedingungen und H₂-Nachfrage die kostenminimale Anlage und die Wasserstoffkosten? Sie wertet Modellrechnungen aus; sie bewertet keine Investitionsrendite ohne Absatzpreis und keinen vollständigen RFNBO-Zertifizierungsnachweis.

## 1. Öffnen und orientieren

Im Modellordner `C:\Forschungsarbeit\Opt_H2_Meric-h2` die Datei **H2-Modell starten.cmd** öffnen. Die App ist unter <http://127.0.0.1:8510/> erreichbar. Codex wird zum normalen Betrieb nicht benötigt. Die Kopfzeile lautet **H₂-Forschungswerkstatt**, die Seitenleiste trägt **H₂ / Research** und die Revisionsangabe **Oberfläche U2 · 12.10.2026**. Beim Öffnen werden vorhandene Ergebnisse angezeigt; es startet keine Optimierung.

| Arbeitsbereich | Aufgabe |
|---|---|
| Analyse | Stromregeln vergleichen, Anlage auslegen, Tagesbetrieb verstehen, Solver vergleichen |
| Sensitivitätsanalyse | H₂-Menge, Lieferzeiten sowie Preis-, Finanzierungs- und Technikannahmen verändern |
| Vergleich | EU-Standorte bei gleicher Aufgabe oder eigene gespeicherte Fälle gegenüberstellen |
| Quellen | Quellen, Annahmen, Bezugsjahre, Basiskonfiguration und Modellprüfungen nachlesen |
| Export | Tabellen, aktuelle Grafikdaten, native Ergebnisdateien und Nachweise herunterladen |

Die Auswahl von Fallstudie und Standort gilt für den jeweiligen Bereich. **Vergleich** hat eine eigene Fallauswahl; darüber steht kein irreführender einzelner Standortfilter. **Ergebnisstand aktualisieren** liest Änderungen erneut ein. Die Ergebnislisten sind kurzzeitig zwischengespeichert; Dateiänderungen invalidieren den Cache.

## 2. Kosten der Stromregeln untersuchen

1. **Analyse → Stromregeln vergleichen** wählen.
2. Fallstudie **EU-Vergleich 2023** und Standort auswählen.
3. Unter **Untersuchung einstellen · Lieferprofil & Stromregeln** das Profil und die Szenarien festlegen. Vorgabe: D0 und S0/S1/S2.
4. **Ergebnisse auswerten** zeigt gespeicherte Ergebnisse. **Ergebnisstand & ausgeführter Solver** erlaubt die Wahl einer anderen vorhandenen Ausführung.
5. LCOH-Karten, Diagramme, Tabellen und CSV-Exporte zeigen die verfügbaren Fälle in der Reihenfolge **S0 → S1 → S2 → S3**. **Modellbefund** nennt die tatsächliche Differenz von S2 gegenüber S1. Die Kennzeichnung darunter erklärt, ob ein gemeinsamer nativer Vergleichskontext belegt ist.
6. Zwischen **Kosten**, **Auslegung**, **Netz & Emissionen** und **Betrieb** wechseln.

Für eine neue Rechnung **Neu berechnen** wählen. Das oben gewählte Profil
ist bereits enthalten; unter **Weitere Einstellungen** können zusätzliche
Profile und Stromregeln ergänzt werden. Die Startübersicht nennt die gesamte
Auswahl. Beispiel: ein Standort × D0/D1/D2 × S0/S1/S2/S3 × ein Solver ergibt
**12 Modellfälle**. Ein Stromregelvergleich benötigt keinen numerischen
Sensitivitätsparameter. Die entsprechende fehlerhafte Startprüfung wurde am
13. Oktober 2026 korrigiert; danach die geöffnete App einmal neu laden.

**Lesart:** S1 → S2 vergleicht monatliche mit stündlicher Zuordnung. S0 → S1 verändert zusätzlich EE-Mengendeckung und Überschussallokation. Die Differenz darf nicht pauschal ausschließlich als Stundenkorrelationseffekt beschrieben werden. Eine freie oder unvollständig belegte Gegenüberstellung wird als deskriptiv gekennzeichnet.

**Kosten** zeigt LCOH, annualisierte Kostenbestandteile oder Jahreskosten. **Auslegung** trennt Leistungen in MW vom Speicher in t. Alternative kostenoptimale Lösungen können unterschiedliche Kapazitätsaufteilungen besitzen. Das Modell minimiert Kosten je geliefertem kg H₂ am Ausgang des 300-bar-Speichers; Verkaufserlöse und Investitionsrenditen sind keine berechneten Ergebnisse.

## 3. Emissionen sinnvoll vergleichen

Im Ergebnis **Netz & Emissionen → Emissionsintensitäten** öffnen. Zwei nebeneinanderliegende Diagramme unterscheiden:

- **Betrieblich:** physischer Netzbezug mit statischer nationaler Emissionsreferenz. Es werden keine stündlich dynamischen oder marginalen Länderfaktoren unterstellt.
- **Regulatorisch:** elektrische Teilbilanz nach der gespeicherten Stromzuordnung. Die native THG-Produktreferenz wird ausschließlich hier als gestrichelte Linie in passender Einheit gezeigt.

Regulatorische Null bedeutet keine physische Emissionsfreiheit. Die elektrische Teilbilanz allein belegt keine vollständige Zertifizierung. **Netzbezug** und **Absolute Jahresemissionen** bieten andere sachgerechte Achsen ohne unpassenden Intensitätsgrenzwert.

## 4. Tageskurven für Solar, Wind und Netz

**Analyse → Tagesbetrieb verstehen** führt direkt zur Betriebsansicht. In **Untersuchung einstellen** Profil und Szenario wählen, dann Ergebnisreihe und konkreten berechneten Fall auswählen. Alternativ ist **Betrieb** aus einem Szenarienergebnis erreichbar.

Bei **Solar, Wind & Netz am Tag**:

1. **Tag auswählen** setzt den Kalendertag in Ortszeit des Standorts.
2. **Stündlicher Tagesverlauf** zeigt die Stundenwerte; **Kumulative Tagesenergie** summiert ab Tagesbeginn in MWh.
3. **Direktversorgung** zeigt direkt genutzte PV-/Windenergie und Netzstrom. **Erzeugung und Netzbezug** enthält auch erneuerbare Überschüsse; deren Summe entspricht nicht dem Anlagenbedarf.
4. Tages- und Grafik-CSV enthalten die ausgewählten nativen Stunden. Zeitumstellungstage haben 23 bzw. 25 Stunden. Fehlende Stunden werden nicht interpoliert.

**H₂-Produktion & Speicher** erlaubt einen längeren Stundenausschnitt. **Jahreskennzahlen** enthält betriebliche Kennzahlen. Sensitivitätspunkte besitzen zusätzlich **Einen Versuchspunkt im Tagesbetrieb öffnen**: Die Weiterleitung erhält exakt den gewählten Fall, einschließlich Nachfrage-/Technikvariante, und ersetzt ihn nicht durch die Basis.

## 5. H₂-Jahresmenge untersuchen

**Sensitivitätsanalyse → H₂-Jahresmenge verändern → Ergebnisse auswerten** zeigt die vorhandenen Mengenpunkte. Standort, Profil und Szenarien wählen den sichtbaren Ausschnitt. **Gespeicherte Versuchsreihe & Herkunft** bestimmt die zugehörige Untersuchung.

Die Vorgabe zeigt Jahreskosten über der Nachfrage mit **50 / 75 / 100 / 125 / 150 %**. 100 % ist einmal als eigene Basis enthalten. Bei einer Basis von 3.650.000 kg/a entspricht dies 1.825.000 / 2.737.500 / 3.650.000 / 4.562.500 / 5.475.000 kg/a. Weitere Ansichten zeigen LCOH, Leistungen, Speicher, Netzbezug und Emissionen.

**Wissenschaftliche Lesart:** Für jede Menge wird eine Anlage neu ausgelegt. Das homogene lineare Modell enthält keine Größendegression. Bei unveränderten Koeffizienten können Jahreskosten proportional wachsen und LCOH konstant bleiben. Die App prüft diese Aussage an den dargestellten Punkten. Daraus folgt keine Aussage über Engpässe einer fest installierten Anlage. Eine andere Kapazitätsaufteilung kann zu einem alternativen Optimum gehören.

Für eine neue Rechnung **Neu berechnen** wählen. Standort(e), Profil(e), Szenarien und Mengenstufen festlegen. Prozentwerte werden intern in Faktoren umgerechnet; **Weitere Nachfragestufen** akzeptiert zusätzliche positive Prozentwerte. 100 % bleibt automatisch einmal enthalten. Beide Standorte × D0/D1/D2 × S0/S1/S2 × fünf Mengen ergeben **90 Modellfälle**. Der Start erfolgt ausschließlich mit **Untersuchung jetzt berechnen**.

## 6. Lieferzeiten vergleichen

**Sensitivitätsanalyse → Lieferzeiten verändern** vergleicht bei gleicher Jahresmenge:

- D0: Lieferung rund um die Uhr.
- D1: täglich 08–20 Uhr Ortszeit.
- D2: Montag bis Freitag 08–20 Uhr Ortszeit, ohne Feiertagskorrektur.

Zunächst eine Stromregel auswählen, dann LCOH und Speicher vergleichen. Lieferzeiten sind Abnahmebedingungen; Produktion ist außerhalb dieser Zeiten erlaubt. Kleine Rundungsabweichungen der Jahressummen werden innerhalb `rtol=1e-9`, `atol=0,001 kg` toleriert. Unterschiedliche Mengen werden ausdrücklich als Einschränkung angezeigt. Die allgemeine Kontextprüfung unterscheidet einen belegten isolierten Vergleich von einer deskriptiven Gegenüberstellung.

## 7. Preis, Finanzierung und Technik untersuchen

**Sensitivitätsanalyse → Preis, Finanzierung & Technik** öffnet gespeicherte Einzelparameterreihen. Die Auswahl erfolgt über Einflussbereich und Parameter. **Wirkung auf** ordnet Ergebnisgrößen den Themen Kosten, Auslegung, Betrieb oder Emissionen zu. Die Kurve enthält ihre eigene geprüfte Basis; eine fehlende oder fremde Basis wird nicht ersetzt. Prozentänderungen beziehen sich auf diese Basis und die tatsächlich berechneten Stufen, nicht auf eine Wahrscheinlichkeitsverteilung.

Beim EU-Strompreis kann eine historische Parameterbezeichnung einen **additiven Offset** meinen. Die Oberfläche liest die wirkliche Operation aus den nativen Daten: Ein Offset wird zu jeder Stunde addiert. Ein Faktor des Jahresmittels bedeutet dabei keine Multiplikation jedes Stundenpreises. Ein Namibia-Konstanttarif bleibt davon getrennt. WACC-Faktor und WACC-Prozentpunkte bleiben ebenfalls unterschiedliche Eingriffe.

Unter **Neu berechnen** bleiben alle bisher freigegebenen Parameter erreichbar: elf numerische Parameter je Studie, direkte Werte, relative technische Änderungen, Wertebereiche, gemeinsame Namibia-/EU-Stufen und die kategorischen EU-Lieferprofile. Jeder numerische Parameter wird einzeln variiert. Zusätzliche Profile erhalten nur ihre Basisfälle; mehrere ausdrücklich gewählte Basisprofile erhalten getrennte OAT-Reihen.

Bei mehreren Standorten gelten eingegebene absolute Parameterwerte für jeden Standort. Für individuell relative Werte mit verschiedenen Standortbasen getrennte Aufträge anlegen. Die spezielle Nachfrageauswahl ist relativ zur Basis jedes Standorts.

## 8. Solver, Fallgruppen und neue Untersuchungen

**Analyse → Solver vergleichen** zeigt Zielfunktionswerte, Status, Laufzeiten und Optimalitätslücke vorhandener Fälle. Eine einzelne vorhandene Solverlösung ist noch kein Solververgleich. Laufzeiten setzen vergleichbare Hardware und Umgebung voraus; gleiche Kosten können unterschiedliche alternative Optima besitzen.

**Weitere Einstellungen · Solver, Parameter und Quellen** enthält SciPy/HiGHS, Gurobi und Auto, den expliziten Vergleich beider Solver, die Verfügbarkeitsprobe sowie native Basisparameter und Jahresrollen. Zusätzliche Profile/Szenarien können dort als getrennte Fallgruppe gerechnet werden. Der sichtbare Fallumfang wird vor Übergabe an die nativen Runner mit deren Plan verglichen.

Nach einem Start zeigt die App den Auftrag und dessen Fortschritt. **Ergebnisse dieses Auftrags laden** liest dessen Resultate. Bei mehreren Standorten steht zunächst die Gesamttabelle zur Verfügung; die einzelnen Standortansichten öffnen anschließend unter **Ergebnisse auswerten**. Unter **Berechnungen & Laufprotokolle** in der Seitenleiste bleiben ältere Jobdaten und Logs zugänglich. Historische „running“-Meldungen sind gespeicherte Statusangaben und kein verifizierter Nachweis eines aktiven Prozesses. Die vollständige Auftragsüberarbeitung U3 bleibt offen.

## 9. Quellen, Prüfungen und Downloads

**Quellen** enthält Wetter, Preise, Emissionsfaktoren, Technik, WACC, Nachfrage, Eingabeverträge und Hashnachweise. Für EU 2023 werden Betriebs-/Marktjahr 2023, Technikpreisjahr 2023, Finanzierungsjahr 2021 und das vorläufige Batteriepreisjahr 2025 ausgewiesen. Die historische EU-Studie 2024 und Namibia verwenden ihre eigenen Jahresrollen.

Jede Ergebnisansicht besitzt **Diese Grafik herunterladen**: PNG, SVG und exakte Grafikdaten als CSV. **Daten, Quellen & Modellprüfung** enthält die vollständige Ergebnistabelle; per **Prüfnachweis und native Dateien eines Falls laden** werden die zugehörigen Nachweise, ZIP und Metadaten geladen. Das verhindert unnötiges Laden großer Betriebsdateien bei jeder Einstellung.

**Export** bietet weitere Tabellen, native Ergebnisdateien und die zuletzt vorbereitete Grafik mit eigenem Auswahlkontext. Bei einer leeren oder nicht darstellbaren Auswahl wird ein alter Grafikexport verworfen. Ein optimaler Solverstatus ersetzt nicht die unabhängige Validierung. Fehlende Werte sind keine Nullen.

Die ältere PDF-Anleitung vom 5. Oktober bleibt ausdrücklich historisch. Maßgeblich ist diese Markdown-Anleitung. Prüfstand und Grenzen: [GUI_U2_ABNAHME.md](GUI_U2_ABNAHME.md). Einrichtung auf einem anderen Rechner: [GUI_UEBERGABE.md](GUI_UEBERGABE.md).


## Batterie optimieren und Stundenkonto ansehen (20.10.2026)

Bei **Neu berechnen** ist für EU-Standorte **Batterie in Auslegung und Betrieb optimieren** ausgewählt. Abwählen erzeugt einen Fall ohne Batterie. Der Solver bestimmt Energieinhalt, Leistung und Stundenbetrieb gemeinsam mit der H₂-Anlage; eine wirtschaftlich optimale Kapazität von null ist zulässig. Ladung aus Netz sowie PV/Wind ist möglich. Die Original-CAPEX werden vorläufig mit Preisstand 2025 verwendet; die übrige Kostenbasis ist EUR 2023. Dieser Unterschied wird vor dem Start und am Ergebnis angezeigt. Batterie-WACC: Hamburg 3,30 %, Huelva 5,35 % real pro Jahr.

Im Diagramm **Strombus und Prozessbedarf** werden PV (gelb), Wind (türkis), Netzimport (rot) und Batterieentladung (grün) als gestapelte Stundenflächen gezeigt. Batterieladung erscheint als violetter Stromabfluss unterhalb der Nulllinie; der Prozessbedarf bleibt schwarz gestrichelt. Die vier Teilbilder für Strombus, Produktion/Lieferung, Druckspeicher und Batteriebestand bleiben erhalten. Die Tagesgrafik zeigt die Lade- und Entladeflüsse zusätzlich auf einer eigenen Achse und beziffert die Tagessummen. Die Fallauswahl nennt eine installierte Batterie in MWh. Bei einer optimierten Kapazität von 0 MWh weist die Tagesansicht darauf hin.

Unter **Ergebnisse auswerten → Betrieb** den berechneten Fall wählen. Bei einem gespeicherten Vergleich kann **S3 dieses Auftrags anzeigen** den passenden netzfreien Fall ergänzen, wenn S3 im Stromregelfilter fehlt. Für die Zuteilung von Netzstromemissionen **Batterie & CO₂-Konto** und den Stundenausschnitt wählen. Die Grafik und Tabelle zeigen Lade-/Entlademengen, Netzladungsanteil, Ladestundenfaktor, bekannte Emissionszugänge/-abgänge/-verluste und Bestände. Unbekannte Anfangsenergie ist gesondert ausgewiesen; leere vollständige CO₂-Werte bedeuten unbekannt, nicht emissionsfrei. Der CSV-Download enthält die exakten Stunden samt Fallbezug. Das EE-Zeitkorrelationskonto bleibt eine gesonderte Zuordnung. Ohne Batterie oder bei älteren Exporten erscheint ein Hinweis statt erfundener Kontowerte. Methodik: [Dynamische Emissionen](../DYNAMISCHE_EMISSIONEN.md).



## Interaktive wissenschaftliche Pipeline (21.10.2026)

In **Analyse** oder **Quellen** den Schalter **Interaktive wissenschaftliche Pipeline** einschalten. Zuerst Fallstudie und Standort wählen. **Konfigurierter Modellweg** erläutert eine vorhandene Profil-/Szenario-/Batteriekonfiguration ohne Ergebnisbehauptung; **Tatsächlich ausgeführter Ergebnisweg** bindet alle Inhalte an eine konkret gewählte native Ablage. Profil, Szenario, Basis/Sensitivität und Ausführung filtern die vorhandenen Fälle. Historische unregistrierte Ablagen sind ausdrücklich zusätzlich wählbar; Softwarefixtures und retirierte Ergebnisse bleiben ausschließlich im Inventar.

Einen der 25 Knoten anklicken oder über **Pipeline-Schritt** mit der Tastatur auswählen. Die Tabs zeigen Werte/Einheiten, Gleichungen/Code, Quellen/Dateien sowie Grenzen/Prüfstatus. Finanzierung erklärt die Kostenkette je Komponente. Die ausklappbare Stundenansicht zeigt Bilanzen und eine lesende Kennzahlennachrechnung; CSV enthält genau den angezeigten Ausschnitt. Pipeline-JSON/ZIP enthalten denselben Kontext. Quellenbelege sind einzeln herunterladbar. Kein Ansichtswechsel oder Export startet einen Solver.

Eine ausdrücklich gewählte zusätzliche GUI-Direct-Neubewertung bleibt von der ursprünglichen Optimierung getrennt. Fehlende Belege, unbekannte historische Code-/Batteriestände und nicht berechnete Kombinationen werden nicht durch aktuelle Defaults ersetzt. Eine Batterie mit belegten optimalen Nullgrößen wird als berücksichtigte Option ausgewiesen. **Daten, Quellen & Modellprüfung → Rechenweg dieser Ausführung öffnen** übernimmt die konkrete Ergebnisablage.

[Abdeckung, reale Abnahme und verbleibende Grenzen](GUI_PIPELINE_ABNAHME.md).


## Datei für Datei bis zum Diagramm (22.10.2026)

**Analyse oder Quellen → Interaktive wissenschaftliche Pipeline** öffnen und
Fallstudie sowie Standort auswählen. Der konfigurierte Weg bleibt vom tatsächlich
gespeicherten Ergebnisweg getrennt. Für reale Ergebnisse Profil, Szenario,
Basis/Sensitivität und konkrete Ausführung auswählen.

Unter **Der Rechenweg: Datei für Datei** den nummerierten Pfad von oben nach unten
lesen: Original-/Rohdatei → Aufbereitung → fertige Input-CSV → technische
Konfiguration → Vorprüfung → eingefrorener Auftrag → Fallrunner → Einzelrunner →
Modellkern und Solver → Ergebnisexport → gespeicherter Prüfbericht → Ergebnisloader
→ Grafikdaten → Zeichenfunktion → Grafik und Download. Nicht protokollierte
historische Übergänge bleiben ausdrücklich offen; eine konfigurierte Stufe ist
kein ausgeführter Schritt. Wetterbeschaffung und Inputaufbereitung werden beim
gewöhnlichen Berechnenknopf wiederverwendet.

Jede Zeile zeigt **Eingang**, **Skript / Verarbeitung** und **Ausgang**. Unter
**Dateipfade, Berechnung und Nachweise** stehen alle vollständigen Pfade,
Skriptfunktionen, Versionen/Hashes, Berechnungen und Grenzen. Bei umfangreichen
Rohdatenpaketen zeigt die Übersicht die ersten Dateinamen und die Zahl weiterer
Einträge; die aufgeklappte Liste ist vollständig. Pfade im Arbeitsspeicher werden
als solche gekennzeichnet und nicht als fehlende CSV ausgegeben.

**Bis zu welcher Grafik den Rechenweg verfolgen?** wählt eine tatsächlich durch
diesen Lauf unterstützte Grafik: LCOH, Kostenpositionen, Kapazitäten, native
Emissionen, Stundenbetrieb oder vorhandenes Batterie-CO₂-Konto. Stundenbeginn
und Zeitraum filtern nur die Darstellung. Am Pfadende erscheint die echte,
aus dem vorhandenen Ergebnis erzeugte Grafik. PNG, SVG, exakte Grafikdaten als
CSV und der Rechenweg als JSON tragen dieselbe Fall- und Ansichtsbindung.
Der zusätzliche Pipeline-JSON-/ZIP-Export enthält den gesamten Pfad.

Die Grafik zeigt native gespeicherte Werte. Eine optional aktivierte heutige
Emissionsneubewertung bleibt ein gesonderter fachlicher Nachweis; sie wird nicht
still in die native Grafik eingesetzt. Die methodischen Grenzen stehen weiter
in [DYNAMISCHE_EMISSIONEN.md](../DYNAMISCHE_EMISSIONEN.md).

Die 25 wissenschaftlichen Einzelthemen stehen weiterhin im aufklappbaren Bereich
**Wissenschaftliche Vertiefung** mit der Auswahl **Pipeline-Schritt** zur Verfügung.
Der vorherige Abschnitt vom 21.10. beschreibt die damalige Graphbedienung;
maßgeblich für die Übersicht ist nun dieser nummerierte Pfad. Öffnen, Filtern,
Zeichnen und Exportieren starten weder einen Solver noch einen neuen Validatorlauf.


## Rohdateien ansehen und Übernahmen erkennen (22.10.2026)

Im Pipeline-Fachpfad stehen **Eingang → Skript / Verarbeitung → Ausgang**.
**Daten ansehen** öffnet tatsächliche Wetter-, Preis-, Faktor-, Input- oder
Ergebnisdateien als Tabelle. Zusammengehörige umfangreiche Rohdatenpakete sind
nach Datenrolle gruppiert; **Alle … Dateien** öffnet die vollständige Liste.
**Skript ansehen** zeigt den konkreten verfügbaren Quellcode ausschließlich als
Text und bietet den Download. Kein Skript wird dadurch ausgeführt.

**Lesbare Rohdatentabelle (CSV)** ist eine Darstellung der echten Anbieterdatei.
Bei Open-Meteo bleiben Originalzeit und Stundenfelder erhalten; SMARD erhält
zusätzlich eine lesbare UTC-Zeit, negative Preise bleiben erhalten. Bei REE bleiben
die enthaltenen Reihen über ihre ID/Titel getrennt; die Rohvorschau behauptet nicht,
dass jede Anbieterreihe ins Modell eingeht. Die Originalformate bleiben über eine
zusätzliche Auswahl verfügbar. Unbekannte JSON-Strukturen werden nicht als
Beobachtungstabelle interpretiert. Große Dateien erhalten eine begrenzte Vorschau.

Parameterdateien öffnen eine lesbare Tabelle **ihres eigenen gespeicherten
Inhalts**. Die **verwendeten Laufparameter** sind eine ausdrücklich separate
Übersicht und CSV; abweichende historische Belege werden nicht mit heutigen
Laufwerten überschrieben. Die ursprüngliche Kosten-Arbeitsmappe öffnet das
vorhandene Blatt `costs` (sonst erstes Blatt) samt Download. Die GUI berechnet
keine Excel-Formeln neu. Originalarbeitsblatt und tatsächlich verwendete
H₂-Kostenkoeffizienten bleiben getrennte Angaben.

Farben plus Text kennzeichnen:

- **Violett:** originalidentische Übernahme aus dem Ammoniakbestand; Umfang Datei
  oder konkrete Funktion beachten.
- **Orange:** übernommener und angepasster Baustein.
- **Grün:** belegte H₂-Erzeugung oder H₂-Entwicklung.
- **Blau:** belegte externe Daten oder Bibliotheksdatei.
- **Grau:** Herkunft nicht ausreichend belegt.

Die Legende erläutert den Unterschied. Eine originale Kostenfunktion färbt nicht
automatisch das gesamte Batterie- oder H₂-Modul als unverändert übernommen ein.
Die Farbe ersetzt weder Ausführungsstatus noch Quellen- oder Integritätsprüfung.
Eine beim Öffnen festgestellte Hashabweichung wird unmittelbar vor der Vorschau
angezeigt; der CSV-Dateiname kennzeichnet den abweichenden Stand.

**Rechenweg als lesbares Dokument** exportiert einen eigenständig lesbaren
HTML-Bericht mit Dateien, Skripten, Zwecken und Herkunft. Die vorhandenen
technischen JSON-/ZIP-Nachweise bleiben zusätzlich erhalten. Nicht protokollierte
Rohdateien und fehlende historische Codefassungen werden nicht ersetzt.


## Dateien auffinden und Herkunft prüfen, 23.10.2026

1. In der Pipeline zuerst den konfigurierten Weg oder die konkrete gespeicherte Ausführung auswählen.
2. Unter „Der Rechenweg: Datei für Datei“ die Eingangs-, Skript- und Ausgangskarten von oben nach unten lesen. „Datei vorhanden“ beschreibt den Bestand; die Farbe beschreibt die Herkunft.
3. „Dateibestand und offene Herkunftsbelege für diesen Rechenweg“ aufklappen. Die Liste enthält tatsächliche absolute Pfade, Verwendung und offene Begründungen; über „Dateiliste mit Pfaden und offenen Belegen (CSV)“ herunterladen.
4. „Daten ansehen“, „Skript ansehen“, „Parameter ansehen“ beziehungsweise „Quelle ansehen“ öffnen. CSVs bleiben Originaldateien, Anbieter-Roh-JSON erhält eine ausdrücklich abgeleitete Lesetabelle, XLSX eine Arbeitsblattansicht. Quellen-PDFs werden als Originaldatei angeboten; vorhandene Textauszüge lassen sich direkt lesen.
5. Bei wiedergefundenen Quellen die spätere Beschaffung beachten. Ein heutiger Wiederfund schreibt keinen historischen Lauf um. Bei älteren Namibia-Fällen bleiben nicht aufgezeichnete Rohpfade und nicht archivierte Codefassungen sichtbar.

[Bestand und verbleibende Lücken](../../gui/checks/pipeline_origin_coverage_20261023/DATEIBESTAND_UND_OFFENE_LUECKEN.md). Anklicken und Download starten keine Optimierung.

## Acht Hauptschritte bedienen, 24.10.2026

1. In Analyse oder Quellen die wissenschaftliche Pipeline öffnen und den konfigurierten Weg oder eine konkrete gespeicherte Ausführung auswählen.
2. Die Übersicht zeigt die acht Hauptschritte. Mit „1 · Wetter“ beginnen. Die jeweils leuchtende Schaltfläche kennzeichnet das geöffnete Kapitel, keine wissenschaftliche Freigabe.
3. Unter „Dateiübergang in diesem Schritt“ den ursprünglichen Datensatz oder den Aufbereitungsschritt öffnen. Jede Ansicht zeigt echte Eingangsdateien, das verfügbare Skript mit Funktion und die tatsächlichen Ausgänge. Ein fehlender historischer Nachweis bleibt benannt.
4. „Daten ansehen“ zeigt die Daten; „Rohdatentabelle (CSV)“ lädt bei belegter Bindung eine bereits im Projektordner vorhandene CSV-Leseansicht herunter. Ihr Pfad und das unveränderte Anbieteroriginal stehen separat darunter. Es wird kein neuer Datensatz heruntergeladen oder berechnet. CSV-Ansicht und ursprüngliches Anbieterformat sind verschieden.
5. „Warum und wie wird gerechnet?“ erläutert Gleichungen, Einheiten, Werte und Quellen für genau diesen Schritt. In Schritt 5 stehen tatsächliche Parameter und die komponentenweise Kostenkette. In Schritt 6 werden Batterie und H₂-Speicher getrennt gezeigt; in Schritt 7 bleibt die Emissionszuordnung vom Kostenproblem getrennt.
6. Nach dem Erklären über „Weiter zu Schritt …“ fortfahren. Ein direkter Sprung über die acht Schaltflächen ist ebenfalls möglich. Die Navigation startet weder Solver noch Validator oder Aufbereitung.
7. In Schritt 8 die Zielgrafik und gegebenenfalls den Zeitausschnitt auswählen. PNG, SVG und die exakten fallgebundenen Grafikdaten lassen sich herunterladen. Bei einer bloßen Konfiguration gibt es keine Ergebnisgrafik.
8. „Alle acht Schritte als lesbares Dokument (HTML)“ speichert einen Bericht zum Schreiben und Erklären. Die technischen JSON-Nachweise bleiben zusätzlich unter den technischen Exporten; zum Lesen der fachlichen Pipeline sind sie nicht erforderlich.

[Achtteilige Dateisammlung](../../Pipeline_Dateien/START_HIER.html) · [fehlende Originale / erforderliche Beschaffung](../../Pipeline_Dateien/Acht_Schritte/FEHLENDE_ORIGINALE.md). Die Dateisammlung vom 23.10. erhält eine neue Leserführung; physische Dateien, Ergebnisse und aktive Rechenpfade bleiben erhalten.

<a id="lesbare-ergebnisauswahl-03112026"></a>

## Läufe benennen und gespeicherte Ergebnisse auswählen

Unter **Analyse** oder **Sensitivitätsanalyse** wählen Sie **Neu berechnen**.
Unter **Ihre Untersuchung vor dem Start** können Sie im Feld **Laufname (optional)**
einen Namen eingeben, etwa `Block A+ – Hamburg`. Der Name gilt für alle
Standorte, Szenarien und Varianten dieses Auftrags.

Im Menü **Gespeicherter Vergleichsstand** erscheint der eigene Name zuerst.
Danach folgen die gespeicherte H₂-Jahresmenge, das Lieferprofil, die Szenarien,
der ausgeführte Solver und das Berechnungsdatum in UTC. Auch Wiederholungen
mit gleichen Eingaben sind als benannte Aufträge einzeln auswählbar. Bei
älteren Läufen und bei leerem Namensfeld beginnt der Eintrag wie bisher mit
der H₂-Jahresmenge. Ein älterer Eintrag sieht beispielsweise so aus.

> H₂-Nachfrage: 100.000.000 kg/Jahr · D0: rund um die Uhr · S0/S1/S2 (3/3 Szenarien) · HiGHS (MILP) · 02.11.2026 21:23 UTC

Die Einzelfallauswahl in Betrieb, Vergleich und Export sowie gespeicherte
Sensitivitätsreihen verwenden dieselben Mengenangaben. Bei mehreren Mengen
steht ausdrücklich ein Bereich mit „mehrere Mengen“. Jede Sensitivitätsvariante
zeigt ihre eigene Menge; die gewählte Basisnachfrage wird nicht an ihre Stelle
gesetzt. D1/D2 behalten ihre tatsächlich bezeichneten Lieferfenster.

**Nachfrage und Lieferung unterscheiden:** Neue Exporte enthalten
`annual_h2_requested_kg`. Wenn dieses Feld im historischen Ergebnis fehlt,
wird die gespeicherte `annual_h2_delivered_kg` ausdrücklich als **H₂-Lieferung**
angezeigt. Fehlen beide Angaben, steht **H₂-Jahresmenge nicht belegt**;
die aktuelle Eingabe für eine neue Rechnung wird dafür nicht verwendet.
Die Anzeige rundet auf bis zu drei Nachkommastellen in kg; sehr kleine Mengen
behalten eine von null verschiedene Darstellung. Originalwerte bleiben in
den Ergebnisdateien und Tabellen erhalten.

Laufkennung, Exportpfad und Prüfnachweise bleiben unter **Gespeicherte
Ausführungen und Herkunft** bzw. **Ergebnisdetails** verfügbar. Die internen
Auswahlschlüssel und die Trennung verschiedener Daten-/Konfigurationsstände
bleiben unverändert. [Technischer Prüfnachweis](GUI_JAHRESMENGE_ABNAHME.md#lesbare-mengenangaben-in-der-ergebnisauswahl-03112026).


## Ergebnisansicht Flächen — Phase A, 13.11.2026

Unter **Analyse → gespeichertes Ergebnis → Flächen** und im vorhandenen **Vergleich → EU-Standorte bei gleicher Aufgabe → Flächen** stehen PV und Windpark in getrennten Diagrammen. Budget und genutzte Fläche werden in ha gezeigt, einschließlich Auslastung und Bindungskennzeichen. Die Tabelle enthält Leistung, Restfläche und Status. CSV-/Diagrammexport verwendet die ausgewählten gespeicherten Fälle. Künstliche Prüfwerte sind als solche gekennzeichnet; deaktivierte oder nicht dokumentierte Flächen werden nicht als null dargestellt.

Die Auswahl oder das Öffnen der Grafik startet keine Optimierung. Historische Läufe werden nicht mit heutigen Flächenannahmen nachträglich bewertet. Die aktive Konfiguration bleibt EU2023; ältere Beschreibungen von EU2024 sind historische Entwicklungsstände. Die beiden aktuellen Designs enthalten deaktivierte Standortbudgets und leere Werte. Eine Aktivierung erfordert eine ausdrücklich genehmigte Standortkonfiguration mit vollständigem Quellen-/Freigabevertrag; es gibt keinen voreingestellten Flächenwert oder automatisch aktivierenden GUI-Schalter.

Aktive Budgets gehören zur Vergleichsidentität und werden mit dem Auftrag eingefroren. Meldet der Solver Unlösbarkeit, zeigt der Auftrag einen Fehler mit einem gesonderten Infeasibilitätsnachweis; dieser weist keine isolierte Ursache nach. Kostenparameter, Batterie und die bisherigen Grafik-/Exportpfade bleiben erhalten. Ein bereits laufender Server lädt wegen `fileWatcherType=none` neue Pythonmodule erst nach einem gezielten Neustart. Es wurde im Rahmen dieser Erweiterung kein laufender GUI-Server beendet oder wissenschaftlicher Auftrag gestartet.


**Quellenbindung korrigiert, 14.11.2026:** Die ursprünglichen Designs `h2_eu_case_studies_2023_dynamic.json` und `h2_eu_case_studies_2023_battery_dynamic.json` bleiben byteidentisch zum Vorzustand. Insbesondere ist das erste Design Bestandteil der SHA-gebundenen Aufbereitung der vorhandenen 2023-Inputs. Phase A verwendet deshalb neue Versionen `h2_eu_case_studies_2023_land_dynamic.json` und `h2_eu_case_studies_2023_land_battery_dynamic.json` (jeweils in `input_data/`). CLI-Standard, aktive EU2023-Registry und Batterieauswahl wählen diese Versionen; ihre Metadaten nennen Originalpfad und Originalhash. Eingabe-CSV, Aufbereitungsbericht und Quellenvalidator werden nicht geändert. Alle bisherigen Zahlen bleiben identisch; ergänzt sind ausschließlich deaktivierte Flächenverträge und Versionsherkunft.


**Abschlussprüfung 14.11.2026:** 417 Tests im installierten Modell bestanden (0 Fehler/0 übersprungen); isolierte Streamlit-Flächenansicht zusätzlich bestanden. Nur künstliche Solverfälle und reale Quellenvorprüfungen, keine wissenschaftliche Jahresoptimierung. Dateiliste und Grenzen stehen in der EU-Fallstudie, Abschnitt „Technischer Abschluss Phase A“; technische Belege unter `docs/literatur/materialien/phase_a_20261114/`.

**Altmodell weiterhin separat aufrufbar:** `C:\Forschungsarbeit\Opt_H2_Meric-h2\H2-Altmodell starten.cmd` startet die geprüfte Kopie `C:\Forschungsarbeit\H2_Altmodell_20261112` auf `http://127.0.0.1:8511/`. Der bisherige Startweg auf Port 8510 bleibt für die Entwicklung. Die Kopie enthält den gesicherten Modell-/GUI-Code vor Phase A, eigene Eingaben und eigene Ergebnisordner; zukünftige Phase-A-Änderungen werden dort nicht eingespielt. Vollständige Hash-/Herkunftsliste: `_version_control/snapshot_manifest.json` in der Kopie. Die GUI-Umgebung ist kopiert, nutzt aber weiterhin die bestehende gemeinsame Conda-Umgebung `h2-model`.


## Gemeinsame Anlagengrenzen und feste PEM-Leistung — 15.11.2026

1. Unter **Analyse** oder **Sensitivitätsanalyse → Neu berechnen** die gewünschten EU-Standorte auswählen. Für den direkten Vergleich Hamburg und Huelva gemeinsam markieren; Lieferprofile und Stromregeln gelten gemeinsam.
2. Im Bereich **Anlagen- und Flächenbegrenzungen** den Modus **Gemeinsame Grenzen mit fester PEM-Leistung** wählen. Der bisherige kostenoptimale Modus bleibt verfügbar.
3. Für PV und Wind die Flächen- und Leistungsgrenze jeweils separat einschalten und selbst Werte eingeben. Flächen erfordern einen positiven spezifischen Flächenbedarf. Alle neuen Zahlenfelder starten leer; null MW/ha sperrt den entsprechenden Ausbau tatsächlich.
4. Die **fest installierte PEM-Leistung [MW]** eingeben. Sie bleibt über alle Nachfragevarianten identisch und trägt vollständig ihre jährliche CAPEX-Annuität und fixen OPEX. Der stündliche Betrieb bleibt variabel.
5. Das Vergleichsszenario benennen/begründen. Bei zwei aktiven Flächenbudgets ausdrücklich getrennte Flächen oder eine begründete gemeinsame Nutzung wählen. Manuelle Szenarioflächen sind keine lokal nachgewiesenen Flächen.
6. Eine **gemeinsame H₂-Jahresliefermenge** eintragen. Bei der Mengenanalyse beziehen sich die ausgewählten Prozentstufen auf diese Basis. Die GUI zeigt alle Vorgaben, effektive EE-Leistungsobergrenzen und Fallzahl vor dem Start. Ungültige oder widersprüchliche Eingaben sperren den Start.
7. Erst **Untersuchung jetzt berechnen** startet einen wissenschaftlichen Auftrag. Die Softwareabnahme selbst hat keine wissenschaftlichen Jahresoptimierungen ausgeführt und keine konkreten Vorgaben aktiviert.

**Hamburg auswählen und den Lauf lesen.** Ein Ergebnis mit „1 optimal, 3 nicht lösbar“ kann einen vollständig abgearbeiteten Viererauftrag bezeichnen. Im gespeicherten A+-Fall hat nur S0 eine Kosten- und Betriebstabelle. Für S1/S2 gilt die Meldung für die modellierte EE-Zuordnung, für S3 für die Versorgung ohne Netzimport. Beim geplanten Block B sind die lokalen PV- und Windhektar offen. Ein ausgeschaltetes Flächenbudget setzt keine Flächenrestriktion, eine aktivierte Grenze von 0 ha sperrt die Technologie. Das manuelle Formular kennzeichnet Zahlen als standardisiertes Szenario. [A+-Nachweise](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) · [Stand der Block-B-Eingaben](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg)

Unter gespeicherten Ergebnissen zeigt **Anlagengrenzen** die Vorgaben, tatsächlich installierten Leistungen, Flächen-/Leistungsauslastung, PEM-Volllaststunden, H₂-Lieferung, Netzbezug, Kosten und Solverstatus. Die Nachfragesensitivität enthält ebenfalls diese Tabelle; CSV und native Metadaten sichern die fallbezogenen Werte. Vergleiche weisen unterschiedliche Grenzen aus. Alte Ergebnisse werden nicht mit heutigen Vorgaben ergänzt. Unterschiedliche EE-Auslegungen bei verschiedenen Nachfragen sind erlaubt; ihre Grenzen und die feste PEM-Leistung bleiben gleich.

Der native Auftrag sichert `manual_limits.json`, Design, Originalinputs und Modellcode mit Hashes. Ein nachweislich nicht erfüllbarer Fall erzeugt einen Infeasibilitätsnachweis ohne LCOH. Seit 15.11.2026 setzen neue GUI-Aufträge die übrigen Fälle fort; echte technische Fehler bleiben Abbrüche. Ältere bereits abgebrochene Aufträge werden nicht nachträglich vervollständigt. Bereits aktive freigegebene Designgrenzen dürfen nicht durch widersprechende GUI-Werte überschrieben werden. Quellen-/Freigabemetadaten bleiben im Originaldesign erhalten.

Netzbezug ist in S0–S2 weiterhin nicht durch eine Anschlussleistung begrenzt; die Regeln von S1/S2 bleiben aktiv, S3 sperrt Netzimport. EE-Flächenbudgets bilden keinen vollständigen Flächenplan für die übrigen Komponenten. Es wurden keine Kosten, WACC oder Datenquellen geändert. Das separat aufrufbare Altmodell bleibt erhalten.

## Szenarienmeldungen und Ergebnisliste (15.11.2026)

Neue GUI-Aufträge melden für S1 die nicht erfüllbaren monatlichen und für S2 die nicht erfüllbaren stündlichen EE-Kriterien **unter den gemeinsam gewählten Eingaben**. Danach werden die übrigen angeforderten Szenarien, Varianten und Standorte weiter bearbeitet. Die Meldung beweist keine isolierte Ursache. S0/S3 besitzen passende eigene Meldungen; technische Solver-, Eingabe- oder Exportfehler werden weiterhin als Fehler angezeigt. Es entstehen keine künstlichen Kosten- oder Betriebswerte für unlösbare Fälle.

Wenn Windows den Fallstatus beim Aktualisieren kurz sperrt, wird die Fortschrittsanzeige nach dem nächsten erfolgreichen Lesezugriff aktualisiert. Der Hintergrundauftrag prüft den endgültigen Fallstatus vor der Validierung. Liegen nach einem Dateizugriffsfehler weitere verifizierbare native Fallnachweise vor, zeigt die GUI die daraus ermittelte Fallzahl und den technischen Abbruch gemeinsam an.

Am Ende stehen die Anzahl bearbeiteter, optimal gelöster und nicht lösbarer Fälle getrennt. „Abgeschlossen mit nicht lösbaren Fällen“ bedeutet keine vollständige unabhängige Validierung aller Szenarien. Gespeicherte optimale Ergebnisse lassen sich weiterhin öffnen. Nach **Ergebnisse dieses Auftrags laden** bleibt die Ansicht beim Wechsel zwischen **Betrieb**, **Flächen**, **Anlagengrenzen** und **Kosten** erhalten. Der ältere Auftrag `20261114_234710UTC_2f41f8497515` enthält weiterhin nur das tatsächlich gespeicherte S0-Ergebnis und den S1-Unlösbarkeitsnachweis; S2/S3 wurden dort nicht nachträglich berechnet.

Berechnete Einträge aus einem Dropdown entfernen:

1. Unter **Ergebnisstand & ausgeführter Solver** den **Gespeicherten Vergleichsstand** wählen und **Vergleichsstand aus Liste löschen** anklicken. Entfernt werden die in dieser Auswahl enthaltenen Szenarien/Fälle.
2. An einer Einzelfallauswahl entfernt **Fall aus Liste löschen** nur den gewählten Fall; **Versuchsreihe aus Liste löschen** entfernt die ausgewählte gespeicherte Sensitivitätsreihe. Angezeigte identische Ausführungen gehören zur jeweiligen Auswahl.
3. Die Einträge bleiben auch nach erneutem Öffnen der GUI ausgeblendet. Andere Fälle und sämtliche Einstellungen, einschließlich PEM-Leistung, Solver und Flächengrenzen, bleiben erhalten.
4. **Letztes Löschen rückgängig machen** stellt die zuletzt entfernte Auswahl innerhalb derselben Sitzung wieder her. Die Originaldateien bleiben immer archiviert; die Funktion löscht keine Berechnungsnachweise vom Datenträger. Auftragsprotokolle bleiben zur Nachvollziehbarkeit sichtbar.

Die Bedienprüfung verwendet gespeicherte Ergebnisse bzw. synthetische Testablagen und startet beim Laden, Löschen oder Wechseln einer Ansicht keine Optimierung. Technische Testnachweise: `docs/literatur/materialien/phase_a_20261114/gui_case_outcomes/verification.json`.

<a id="fallstatus-20261206"></a>

## Fallstatus, unterbrochene Aufträge und Teilergebnisse (06.12.2026)

Die Fallübersicht zeigt für jeden angeforderten Fall S0–S3 Start und Ende in UTC, Bearbeitungsphase, Solverstatus und Zustand der Ergebnisdateien. `optimal` kann bei einem anschließenden Exportfehler neben „Ergebnisübernahme fehlgeschlagen“ stehen. Ein protokolliertes Zeitlimit ist keine bestätigte Unlösbarkeit. Bei bestätigtem `infeasible` bleibt die eigene Szenariomeldung erhalten; die übrigen ausgewählten Fälle werden weiterbearbeitet. Der unabhängige Prüfstatus bleibt davon getrennt.

Ein gespeichertes `running` wird beim Lesen mit den zugehörigen Prozessen abgeglichen. Fehlen Worker und nativer Rechenprozess, erscheint der Auftrag als unterbrochen. Ist eine Prozessidentität nicht prüfbar, wird dies ausdrücklich angezeigt. Läuft der native Prozess nach Verlust des Workers weiter, weist die GUI auf die nicht gesicherte automatische Abschlussprüfung hin. Das Lesen ändert keine historische Statusdatei und startet keine Berechnung. Alte Fallzeiten bleiben „Nicht protokolliert“; sie werden nicht aus Dateireihenfolgen erfunden. Die verstrichene Auftragszeit kann Standby enthalten und ist keine CPU-Rechenzeit.

**Ergebnisse dieses Auftrags laden** liest vorhandene vollständige Teilergebnisse auch bei unterbrochenen Aufträgen. Bei vorhandenen Fallnachweisen werden deren Identität und Hashbindung geprüft. Ein einzelnes `summary.csv` ohne vollständige native Exportdateien wird nicht mehr als auswertbarer Fall angeboten. Fehlende S2-/S3-Dateien können dadurch nicht wiederhergestellt werden.

Neue GUI-Aufträge aktivieren das Solverprotokoll und schreiben Fallereignisse unmittelbar in `native.log` sowie `case_progress.json`. Bereits eingefrorene Aufträge behalten ihren damaligen Code. Die installierte Korrektur wird in einem bereits laufenden GUI-Server mit `fileWatcherType=none` erst nach einem gezielten Neustart geladen. Für die Abnahme wurde kein produktiver Server neu gestartet. [Einmaliger Befund der fünf Dezember-Aufträge](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#auftragsdiagnose-20261206).


## Optimale Teilergebnisse während eines Auftrags (06.12.2026)

Die Fallübersicht meldet einen bestätigten optimalen Solverabschluss sofort und zeigt den protokollierten Zielfunktionswert sowie die MIP-Lücke. „Optimal gelöst“ und „Vollständig gespeichert“ sind getrennte Angaben. Sobald die vier Ergebnisdateien eines Falls vollständig vorliegen, lässt sich dieser Fall über **Ergebnisse dieses Auftrags laden** öffnen, während spätere Fälle noch rechnen. Die unabhängige Ergebnisprüfung kann dabei noch ausstehen.

„Optimal gelöst · Ergebnisaufbereitung fehlgeschlagen“ bedeutet, dass der Solver erfolgreich war, aber die nachgelagerte Verarbeitung abgebrochen ist. Bei neuen Aufträgen bleiben die Rohlösung und ihr Hashnachweis im Fallordner erhalten. Daraus werden keine ungeprüften Betriebsdiagramme als vollständiges Ergebnis ausgegeben. Ein historischer Solverlog allein ersetzt keine fehlende exportierte Stundenreihe.

Der neue Auftrag heißt **A · Huelva · 1.500.000 kg/Jahr · Gurobi · Neustart 06.12.2026** (`20261206_164109UTC_cb20b91d477b`). Die bisherigen Huelva-Einträge derselben Nachfrage sind aus der Ergebnisauswahl ausgeblendet; ihre Originaldateien bleiben erhalten. [Laufnachweis](../fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#huelva-neustart-20261206).
