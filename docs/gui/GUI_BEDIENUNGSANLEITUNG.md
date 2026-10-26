# H₂-Forschungswerkstatt – Bedienungsanleitung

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
2. Fallstudie **EU-Vergleich 2024** und Standort auswählen.
3. Unter **Untersuchung einstellen · Lieferprofil & Stromregeln** das Profil und die Szenarien festlegen. Vorgabe: D0 und S0/S1/S2.
4. **Ergebnisse auswerten** zeigt gespeicherte Ergebnisse. **Ergebnisstand & ausgeführter Solver** erlaubt die Wahl einer anderen vorhandenen Ausführung.
5. Die LCOH-Karten zeigen die Szenarioergebnisse. **Modellbefund** nennt die tatsächliche Differenz von S2 gegenüber S1. Die Kennzeichnung darunter erklärt, ob ein gemeinsamer nativer Vergleichskontext belegt ist.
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

**Quellen** enthält Wetter, Preise, Emissionsfaktoren, Technik, WACC, Nachfrage, Eingabeverträge und Hashnachweise. Betriebs-/Marktjahr 2024, Geldbasis EUR 2023 und WACC-Quelle 2021 werden nicht zu einem einzigen „Datenjahr“ zusammengezogen. Namibia bleibt historisch und nur eingeschränkt mit EU 2024 vergleichbar.

Jede Ergebnisansicht besitzt **Diese Grafik herunterladen**: PNG, SVG und exakte Grafikdaten als CSV. **Daten, Quellen & Modellprüfung** enthält die vollständige Ergebnistabelle; per **Prüfnachweis und native Dateien eines Falls laden** werden die zugehörigen Nachweise, ZIP und Metadaten geladen. Das verhindert unnötiges Laden großer Betriebsdateien bei jeder Einstellung.

**Export** bietet weitere Tabellen, native Ergebnisdateien und die zuletzt vorbereitete Grafik mit eigenem Auswahlkontext. Bei einer leeren oder nicht darstellbaren Auswahl wird ein alter Grafikexport verworfen. Ein optimaler Solverstatus ersetzt nicht die unabhängige Validierung. Fehlende Werte sind keine Nullen.

Die ältere PDF-Anleitung vom 5. Oktober bleibt ausdrücklich historisch. Maßgeblich ist diese Markdown-Anleitung. Prüfstand und Grenzen: [GUI_U2_ABNAHME.md](GUI_U2_ABNAHME.md). Einrichtung auf einem anderen Rechner: [GUI_UEBERGABE.md](GUI_UEBERGABE.md).


## Batterie optimieren und Stundenkonto ansehen (20.10.2026)

Bei **Neu berechnen** ist für EU-Standorte **Batterie in Auslegung und Betrieb optimieren** ausgewählt. Abwählen erzeugt einen Fall ohne Batterie. Der Solver bestimmt Energieinhalt, Leistung und Stundenbetrieb gemeinsam mit der H₂-Anlage; eine wirtschaftlich optimale Kapazität von null ist zulässig. Ladung aus Netz sowie PV/Wind ist möglich. Die Original-CAPEX werden vorläufig mit Preisstand 2025 verwendet; die übrige Kostenbasis ist EUR 2023. Dieser Unterschied wird vor dem Start und am Ergebnis angezeigt. Batterie-WACC: Hamburg 3,30 %, Huelva 5,35 % real pro Jahr.

Im Diagramm **Strombus und Prozessbedarf** werden PV (gelb), Wind (türkis), Netzimport (rot) und Batterieentladung (grün) als gestapelte Stundenflächen gezeigt. Batterieladung erscheint als violetter Stromabfluss unterhalb der Nulllinie; der Prozessbedarf bleibt schwarz gestrichelt. Die vier Teilbilder für Strombus, Produktion/Lieferung, Druckspeicher und Batteriebestand bleiben erhalten. Kumulierte Tagesenergie und die Ansicht der gesamten Erzeugung behalten ihre bisherige Darstellung.

Nach einer neuen Rechnung: **Ergebnisse auswerten → Betrieb → Batterie & CO₂-Konto**, berechneten Fall und Stundenausschnitt wählen. Die Grafik und Tabelle zeigen Lade-/Entlademengen, Netzladungsanteil, Ladestundenfaktor, bekannte Emissionszugänge/-abgänge/-verluste und Bestände. Unbekannte Anfangsenergie ist gesondert ausgewiesen; leere vollständige CO₂-Werte bedeuten unbekannt, nicht emissionsfrei. Der CSV-Download enthält die exakten Stunden samt Fallbezug. Das EE-Zeitkorrelationskonto bleibt eine gesonderte Zuordnung. Ohne Batterie oder bei älteren Exporten erscheint ein Hinweis statt erfundener Kontowerte. Methodik: [Dynamische Emissionen](../DYNAMISCHE_EMISSIONEN.md).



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

