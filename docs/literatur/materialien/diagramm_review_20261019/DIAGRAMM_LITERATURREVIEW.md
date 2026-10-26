# Wissenschaftlicher Review der H₂-GUI und ihrer Diagramme

Stand: 19.10.2026. Gegenstand: bestehende GUI, gespeicherte Ergebnisse und Literaturvergleich. Verfasser: KI-gestützte Analyse im Auftrag des Projektverantwortlichen. Keine neue Modellannahme, keine Optimierungsrechnung und keine Änderung an GUI oder Modell.

**Dokumentationsstatus: im Forschungsrepository abgelegt und im zentralen `docs/Quellen.md` erfasst.** Die 22 neuen Quellen besitzen die IDs Q038–Q059; vorhandene Einträge wurden um den tatsächlichen Prüfumfang dieses Reviews ergänzt. Die vorherige technische Blockierung der Ablage ist behoben. Inhaltliche Grenzen des Screenings und offene Originalprüfungen gelten weiterhin.

## 1. Ergebnis und Prüfungsumfang

**Die GUI besitzt eine brauchbare wissenschaftliche Grundlage. Der stärkste mögliche Beitrag liegt jedoch in der Erklärung der Betriebs- und Auslegungsmechanismen, nicht in zusätzlichen Ergebnisbalken.** Besonders relevant ist, wie zeitliche Stromzuordnung und feste H₂-Lieferprofile Netzbezug, Speicherbedarf, Kosten und zugerechnete Netzstromemissionen verändern. Eine Neuheit gegenüber der gesamten Fachliteratur ist mit diesem Screening noch nicht nachgewiesen.

Direkt in der laufenden Streamlit-GUI geprüft wurden EU/Hamburg, D0, die Ergebnisdarstellung von S0/S1/S2, LCOH-, Emissions- und Kapazitätsdiagramme sowie ein Tagesverlauf und die Sensitivitätsseite. Die Sensitivitätsseite meldete für diesen Standort keine gespeicherte Reihe. Ihre Darstellungslogik und die Nachfrage-Mengenanalyse wurden deshalb anhand von Code und Dokumentation beurteilt, nicht als vollständig sichtgeprüfte aktuelle Ergebnisplots. Die zusätzliche quantitative Auswertung umfasst gespeicherte Hamburg-D0-Fälle S0–S3. Eine vollständige visuelle Abnahme sämtlicher Standorte, Lieferprofile und GUI-Zustände wurde nicht durchgeführt.

Gelesene Projektgrundlagen: `docs/AGENTS.md`, `docs/Quellen.md`, `docs/FORSCHUNGSARBEITSPLAN.md`, `docs/MODELL_UND_METHODIK.md`, GUI-Bestandsliste, Bedienungsanleitung und D1-Review sowie einschlägige Auswertungs-/Plotfunktionen und Laufmetadaten. Maßgeblich sind die gespeicherten Ergebnisdateien und die aktive dynamische Emissionsmethodik; ältere Screenshots und statische Emissionsbeschreibungen gelten nicht automatisch für den heutigen Stand.

Aktueller Projektstand nach erneutem Abgleich: Die aktive Konfiguration heißt `input_data/h2_eu_case_studies_dynamic.json`. Die älteren EU-Ergebnisse wurden am 19.10.2026 auf Nutzerauftrag zurückgesetzt; Namibia blieb erhalten. Die zwei danach gestarteten Hamburg-Aufträge sind neue Bestandsläufe. Dieser Review wertet ausschließlich den ausdrücklich benannten Auftrag `20261019_020603UTC_afc269fd5fec` numerisch aus. Frühere Nachfragemengen- und GUI-Abnahmen sind historische Nachweise. Die fachliche Methodik und Freigabehistorie dynamischer Faktoren bleibt in `docs/DYNAMISCHE_EMISSIONEN.md`; dieser bereichsübergreifende GUI-Review ersetzt sie nicht.

**Rechercheumfang: 25 eindeutig identifizierte wissenschaftliche Veröffentlichungen, davon 24 Zeitschriftenbeiträge einschließlich Reviews/Perspectives und ein Preprint.** Drei waren bereits im Quellenregister enthalten (Q004, Q011, Q017); 22 wurden ergänzt (Q038–Q059). Hinzu kommen zwei Rechtsquellen und ein institutioneller Finanzierungsbericht, getrennt gezählt. Das sind 28 ausgewählte Referenzen dieses Reviews, keine Behauptung, sämtliche weltweit existierenden einschlägigen Publikationen erfasst zu haben. Suchmaschinentreffer ohne Verwendung zählen nicht mit. Der 2026er Artikel und sein Preprint werden nur einmal gezählt.

Es handelt sich um ein thematisch breites, gezieltes Literatur-Screening, keine systematische Review mit vollständigem Datenbankexport und PRISMA-Auswahlfluss. Gesucht wurde nach zeitlichem Matching, Zusätzlichkeit, Netzkopplung, Strombilanzierung, Elektrolyseflexibilität, Speicher, Degradation, Wettervariabilität, Finanzierung, Export, Netzen, E-Fuels, Wasser und wissenschaftlicher Visualisierung. Primärverlage und Autoren-/Universitätsrepositorien wurden bevorzugt. Der tatsächliche Leseumfang steht für jede Quelle in Abschnitt 8; häufig wurden Abstracts oder gezielte Textabschnitte gelesen, nicht der vollständige Artikel einschließlich Supplement.

## 2. Befunde zu Diagrammen und Beschriftungen

Die folgenden Prioritäten sind eigene redaktionelle und methodische Empfehlungen, keine bereits umgesetzten GUI-Änderungen.

| Priorität | Befund | Konkrete Verbesserung und wissenschaftlicher Grund |
|---|---|---|
| Hoch | Die Überschrift „Physische Strombilanz und regulatorische Zuordnung“ steht über Emissionsintensitäten. | „Zugerechnete Netzstromemissionen und regulatorische elektrische Teilbilanz“. Eine Strombilanz benötigt Energiemengen; die gezeigte Größe ist kg CO₂e/kg H₂. |
| Hoch | „Betriebliche Stromteilbilanz“ bleibt für sich genommen zu unspezifisch. | „Zugerechnete Emissionen des Netzstrombezugs – Electricity Maps Direct“. Die Anlage wird nicht emissionsoptimal gerechnet; die Faktoren bewerten den kostenoptimalen Betrieb nachträglich. |
| Hoch | Regulatorische Nullwerte könnten beim isolierten Lesen als emissionsfreie H₂-Produktion verstanden werden. | Im Untertitel ausdrücklich „Elektrische Teilbewertung; keine vollständige Produktbilanz und kein Zertifizierungsnachweis“. S1/S2 können trotz regulatorischer Null physisch Netzstrom beziehen. |
| Hoch | Die Linie bei 3,384 kg CO₂e/kg H₂ wird bereits als Gesamtproduktreferenz kenntlich gemacht; sie steht dennoch neben einer Teilbilanz. | Im Standardvergleich ausblenden oder in ein getrenntes Referenzfeld setzen. Bei Beibehaltung unmittelbar: „Projektinterne Gesamtproduktreferenz; nicht als Bestehen/Nichtbestehen dieser Teilbilanz interpretierbar“. Kein aktuelles vollständiges Rechtsgutachten erfolgt. |
| Hoch | S0→S1 verändert außer dem Zeitbezug auch EE-Deckung und Zuordnung. | Nicht als reinen Effekt monatlichen Matchings bezeichnen. Für den engeren Vergleich monatlich/stündlich S1→S2 verwenden und die übrigen Gleichungen kontrollieren. |
| Hoch | Tagesplots und Jahreskennzahlen zeigen Ergebnisse, erklären aber das Zusammenwirken von Preis, Emissionsfaktor, EE-Erzeugung und Speicher nur teilweise. | Synchronisierte Zeitpanels, Jahresdauerlinien und monatliche Gegenüberstellungen ergänzen; reale Perioden nach offengelegter Regel auswählen. Kein einzelner Tag als repräsentatives Jahr ausgeben. |
| Mittel | LCOH-Einheit enthält „gelieferter H₂“, aber die reale Geldbasis steht teilweise außerhalb des exportierbaren Plots. | Achse „LCOH [EUR₂₀₂₃/kg H₂ am 300-bar-Speicherausgang]“. Standort, Profil, Wetter-/Marktjahr und Finanzierungsbasis in die Bildunterschrift. |
| Mittel | Lange Szenarien-/Standortlabels überlagern sich besonders im Speicherdiagramm. | Auf der x-Achse nur S0, S1, S2, S3; Standort und Profil einmal darüber. Szenariodefinitionen unterhalb oder in einer gemeinsamen Legende. |
| Mittel | MW und t H₂ sind bereits sinnvoll getrennt. Eine große Speichermasse ist für den Leser dennoch schwer einzuordnen. | Zusätzlich Kapazität geteilt durch mittlere Lieferleistung in Stunden angeben; ausdrücklich „Äquivalente Stunden bei mittlerer Lieferung“, keine garantierte Autonomie. |
| Mittel | Farbe unterscheidet viele Größen; kleine Fußnoten verlieren in Exporten Lesbarkeit. | Feste Zuordnung je Szenario bzw. Technologie, ergänzende Marker/Textlabels, ausreichende Schriftgröße. Sequenzielle Skalen für Intensitäten; keine Regenbogenskala. Q059. |
| Mittel | Ältere Bedienungsunterlagen beschreiben noch statische Emissionen. | Aktuelle Anleitung an den aktiven Provider-Direct-Pfad anpassen; historische Prüfberichte mit Datum erhalten. Insbesondere `GUI_BEDIENUNGSANLEITUNG.md`, §3, ist mit dem heutigen Stand abzugleichen. |
| Mittel | OAT- und Mengenanalysen können leicht als Unsicherheits- bzw. Skaleneffektnachweis gelesen werden. | „Einzelfaktor-Sensitivität bei Neuauslegung“ bzw. „Liefermengenvariation im linearen Modell“. Weder Konfidenzband noch industrielle Skaleneffekte behaupten. Q058. |

Positiv sind die getrennten technischen Einheiten, sichtbare Systemgrenzen, lokale Zeitangaben im Tagesverlauf sowie die Unterscheidung von Nullwerten und nicht bewerteten Fällen. Diese Elemente erhalten. Eine Stunde mit x MWh ist ein Energieintervall; eine Leistungsachse in MW nur nach expliziter Division durch die Intervalllänge verwenden. Jahresenergie, Stundenenergie und kumulierte Energie nicht gleich beschriften.

### Empfohlenes einheitliches Beschriftungsschema

| Abbildung | Präzise Titel-/Achsenfassung | Erforderliche Ergänzung |
|---|---|---|
| Kosten | „Kostenminimaler H₂-Bezug am 300-bar-Speicherausgang“; „LCOH [EUR₂₀₂₃/kg H₂]“ | Jahresmenge, Standort, D-Profil, Zeitjahr, Finanzierungsbasis; keine Rentabilitätsbehauptung. |
| Direkte Netzstromemissionen | „Zugerechnete Netzstromemissionen [kg CO₂e/kg gelieferter H₂]“ | Electricity Maps Direct, Verbrauchsbezug, Anbieter-/Zonengrenzen, keine LCA. |
| Regulatorik | „Regulatorische elektrische Teilbewertung [kg CO₂e/kg gelieferter H₂]“ | Modellierte Teilbedingungen und normativer Faktor separat nennen. |
| Technische Auslegung | „Kostenoptimale installierte Leistung [MW]“ | PEM-, PV-, Wind- und Kompressordefinitionen; AC/DC-Bezug aus Modellmetadaten übernehmen, nicht erraten. |
| Speicher | „Kostenoptimale H₂-Speicherkapazität [t H₂]“ | Zyklische Randbedingung; optional Stunden bezogen auf mittlere Lieferung. |
| Netzbezug | „Physischer Netzstrombezug [MWh/a]“ und „Spezifischer Netzbezug [kWh/kg H₂]“ | Verbrauchsanteil nur mit eindeutigem Nenner. |
| EE-Überschuss | „EE-Erzeugungsüberschuss gegenüber direkter Nutzung [MWh]“ | Nicht automatisch „Abregelung“ oder „Stromexport“; fehlende physische Einspeisung/Netzrestriktionen offenlegen. |
| Zeitverlauf | „Stündliche Strommengen und H₂-Speicherstand – [Datum]“ | Getrennte Panels für MWh je Intervall und t H₂; lokale Zone und Intervallkonvention. |
| Kosten–Emissionen | „Kosten und zugerechnete Netzstromemissionen der untersuchten Szenarien“ | Keine Paretofront: vier kostenoptimale Szenarien, keine multikriterielle Optimierung. |
| Nachfrage | „Kostenoptimale Neuauslegung für vorgegebene Jahresliefermengen“ | D0/D1/D2 sind feste Abnahmeprofile; keine optimierte Nachfrageflexibilität. |

Muster-Bildunterschrift: „Kostenoptimale Auslegung und Betrieb in Hamburg–Moorburg, Lieferprofil D0, 3,65 Mio. kg H₂/a, 1 kg H₂ am Ausgang des 300-bar-Speichers. Historischer lokaler Kalender 2024 mit 8.784 Stunden; reale Geldbasis EUR 2023; Finanzierungsproxy 2021 gemäß bestehender Konfiguration. S0: wirtschaftliche Referenz; S1: monatliche; S2: stündliche EE-Mengenzuordnung; S3: ohne Netzimport. Emissionen: quellenspezifische Electricity-Maps-Direct-Zuordnung des Netzbezugs, keine vollständige Produkt-LCA. Quelle: eigener gespeicherter Modelllauf [Auftrags-ID], Nachrechnung [Prüfnachweis].“

## 3. Was die Literatur für die Interpretation bedeutet

**Engste Modellreferenz:** Brandt et al. verknüpfen Regeln mit Kosten, Anlagenkonfiguration und Nutzung. Das unterstützt eine gemeinsame Ergebnisdarstellung dieser Größen. Das untersuchte Modell ist dennoch keine vollständige Reproduktion: Die dort behandelte Teillastlinearisierung darf nicht der eigenen konstanten PEM-Kennlinie zugeschrieben werden. [Q004](https://doi.org/10.1038/s41560-024-01511-z).

**Matching ist keine universelle Emissionsgarantie:** Zeyen et al., Ricks et al. und Giovanniello et al. untersuchen unterschiedliche Systemgrenzen und Annahmen zur zusätzlichen EE-Erzeugung. Ihre Ergebnisse dürfen nicht zu „stündliches Matching ist immer besser“ verkürzt werden. Die Konkurrenz um neue erneuerbare Kapazität und das gewählte Gegenfaktum sind entscheidend für den Vergleich. Das untersuchte Modell ermittelt zugeordnete Emissionen einer Anlage mit vorgegebenen Stromfaktoren; es berechnet nicht die systemweite Emissionsänderung einer zusätzlich gebauten Anlage. [Q038](https://doi.org/10.1088/1748-9326/ad2239), [Q039](https://doi.org/10.1088/1748-9326/acacb5), [Q040](https://doi.org/10.1038/s41560-023-01435-0).

Der von Zeyen et al. im Abstract berichtete Kostenaufschlag von etwa 7–8 % betrifft einen anderen Vergleich (stündliche gegenüber jährlicher Beschaffung unter den dortigen Bedingungen). Die hier berechneten 29,15 % beziehen sich auf S2 gegenüber S1, also stündlich gegenüber monatlich, in Hamburg D0. Diese Zahlen sind weder unmittelbar vergleichbar noch ein Widerspruch. [Q038](https://doi.org/10.1088/1748-9326/ad2239).

**Attribution, LCA und Regulierung getrennt halten:** Verbrauchsbezogenes Flow-tracing, zeitaufgelöste Lebenszyklusinventare und eine technoökonomische Produkt-LCA beantworten verschiedene Fragen. Für den heutigen Electricity-Maps-Direct-Pfad gelten die dokumentierten EU-ETS-CO₂-, Verlust-, KWK-, Zonen- und Versionsgrenzen. Die Anbieter-Einheit CO₂e ist kein eigenständiger Nachweis eines vollständigen Mehrgasinventars. DE als Emissionszone und DE_LU als Marktpreiszone nicht gleichsetzen. [Q011](https://doi.org/10.1016/j.esr.2019.100367), [Q017](https://doi.org/10.1016/j.softx.2025.102362), [Q046](https://doi.org/10.1039/D2EE01023B); lokale Quellenverträge Q028–Q032.

**Flexibilität braucht technische Grenzen:** Lastwechsel, Teillast und nutzungsabhängige Alterung werden in der Fachliteratur gesondert betrachtet. Das eigene LP besitzt konstante spezifische PEM-Verbräuche, perfekte Voraussicht und keine Startkosten, Rampenbeschränkungen, Mindestlasten oder Stackersatzmodellierung. Das macht Ergebnisse nicht wertlos, begrenzt aber Aussagen über real erzielbare Betriebsflexibilität und langfristige Kosten. [Q048](https://doi.org/10.1002/aic.18635), [Q049](https://doi.org/10.1016/j.rser.2023.113883), [Q050](https://doi.org/10.1016/j.rser.2017.09.003).

**Robustheit ist eine eigene Untersuchung:** Ein einzelnes historisches Jahr ist kein Nachweis über Wetterjahre oder Preisprognosen. Die 2026er Arbeit behandelt interannuelle Wettervariabilität; der Marktgebots-Preprint untersucht Unsicherheit. Beide liefern sinnvolle Erweiterungsrichtungen, keine nachträgliche Validierung der vorliegenden deterministischen Ergebnisse. [Q043](https://doi.org/10.1021/acs.est.6c00988), [Q057](https://doi.org/10.48550/arXiv.2507.20702).

**Standortvorteil ist nicht Exportvorteil:** Finanzierung, lokale Energiewende und Transportketten verändern die Fragestellung. Namibia-Produktionskosten am Speicherausgang sind nicht gleich europäischen Importkosten oder nationalem Nutzen. Netz- und Sektorkopplungsstudien benötigen außerdem räumliche Infrastruktur und konkurrierende Verwendungen, die das untersuchte Einzelstandortmodell nicht abbildet. [Q041](https://doi.org/10.1038/s41467-025-62873-w), [Q051](https://doi.org/10.1038/s41560-025-01768-y), [Q052](https://doi.org/10.1038/s41560-024-01606-7), [Q053](https://doi.org/10.1016/j.joule.2023.06.016), [Q054](https://doi.org/10.1038/s41560-025-01752-6).

## 4. Eigene Nachrechnung vorhandener Ergebnisse

Quelle: Auftrag `20261019_020603UTC_afc269fd5fec`, Hamburg–Moorburg, D0, vier gespeicherte Szenarien, je 8.784 Stunden und 3.650.000 kg Lieferung. Kein neuer Solverlauf. Rundung ausschließlich für die Darstellung.

| Szenario | LCOH EUR₂₀₂₃/kg | Netzbezug kWh/kg H₂ | Bezugsgewichteter Direct-Faktor kg CO₂e/MWh | Zugeordnete Netzstromemissionen kg CO₂e/kg H₂ | Regulatorische elektrische Teilbewertung kg CO₂e/kg H₂ | Speicher t H₂ |
|---|---:|---:|---:|---:|---:|---:|
| S0 | 4,220 | 54,560 | 232,84 | 12,704 | 19,504 | 11,063 |
| S1 | 5,564 | 12,293 | 224,39 | 2,758 | 0,000 | 15,641 |
| S2 | 7,186 | 6,724 | 110,95 | 0,746 | 0,000 | 126,537 |
| S3 | 7,257 | 0,000 | nicht definiert | 0,000 | 0,000 | 126,264 |

S3 hat keinen Netzbezug; deshalb ist der bezugsgewichtete Faktor nicht definiert, nicht null. Die Netzstromemissionen sind null, ohne dass daraus eine emissionsfreie Lebenszyklusbilanz folgt. „Off-grid“ im Szenarionamen bedeutet hier die implementierte Restriktion ohne Netzimport und belegt keine technische Inselnetzstabilität.

![Kosten und zugeordnete Netzstromemissionen](kosten_netzemissionen.png)

Die Abbildung zeigt die vier untersuchten Szenarien, keine Paretofront und keinen gesellschaftlichen CO₂-Vermeidungskostenvergleich. Eine Verbindung der Punkte wäre keine kontinuierlich realisierbare Betriebsalternative.

### Emissionsunterschied: Netzmenge und zeitliche Bezugsverteilung auseinanderhalten

Mit Gₜ als Netzenergie eines Zeitintervalls, fₜ als dessen Direct-Faktor und M als gelieferter H₂-Masse gilt für die vorhandenen Daten:

`I = Σ(Gₜ · fₜ) / M = q · f̄_G`, mit `q = ΣGₜ/M` in MWh/kg und `f̄_G = Σ(Gₜfₜ)/ΣGₜ` in kg CO₂e/MWh.

Für zwei Szenarien mit positivem Netzbezug kann die Differenz exakt und symmetrisch zerlegt werden:

`ΔI = (q₂ − q₁) · (f̄_G,₂ + f̄_G,₁)/2 + (f̄_G,₂ − f̄_G,₁) · (q₂ + q₁)/2`.

Der erste Summand beschreibt den spezifischen Netzmengenteil, der zweite den Teil des bezugsgewichteten Faktors. Der zweite Teil entsteht hier bei identischer exogener Faktorreihe aus einer anderen zeitlichen Verteilung des Netzbezugs. Er ist kein kausal isolierter Klimaschutzbeitrag: Auslegung, Mengen und Zeitverteilung ändern sich gemeinsam.

Für **S2 minus S1** ergeben sich:

- LCOH: **+1,622 EUR₂₀₂₃/kg H₂ bzw. +29,15 %**.
- Zugeordnete Netzstromemissionen: **−2,012 kg CO₂e/kg H₂**.
- Algebraischer Netzmengenteil: **−0,934 kg CO₂e/kg H₂**.
- Algebraischer Teil des bezugsgewichteten Faktors: **−1,079 kg CO₂e/kg H₂**.

![Symmetrische Zerlegung des Emissionsunterschieds](emissionszerlegung.png)

Damit erklärt die Auswertung mehr als ein Emissionsbalken: In diesem gespeicherten Ergebnis unterscheiden sich sowohl Netzstrommenge als auch Bezugszeitverteilung. Die Zerlegung ist eine eigene Rechnung, kein aus Literatur übernommener Modellparameter und kein behauptet neues mathematisches Verfahren.

Optional bereits in der CSV enthalten: `I = q·f̄ + q·(f̄_G−f̄)`, wobei f̄ das ungewichtete Mittel derselben Stundenfaktorreihe ist. Damit lässt sich Zeitgewichtung bei konstantem Anbieter und gleicher Bilanzgrenze beschreiben. Dagegen vermischt ein Vergleich historischer statischer EEA-Faktoren mit heutigen Electricity-Maps-Direct-Faktoren Zeitauflösung, Anbieter und Methode; er isoliert keinen reinen Zeitauflösungseffekt.

## 5. Welche Abbildungen einen wissenschaftlichen Beitrag unterstützen

Die folgende Auswahl ist ein Vorschlag für die Ergebnisargumentation. Sie ersetzt weder einen freigegebenen Versuchsplan noch noch fehlende Vergleichsläufe.

| Reihenfolge | Wissenschaftliche Frage | Abbildung und Auswertung | Mit vorhandenen Daten möglich? |
|---|---|---|---|
| 1 | Welche Regeln und Systemgrenzen werden tatsächlich verglichen? | System-/Bilanzschema plus Szenariomatrix: physischer Netzbezug, EE-Zuordnung, Zeitrestriktion, Emissionsverfahren. | Aus Methodik und Code, ohne neue Annahmen. |
| 2 | Wie ändern sich Kosten und ihre Ursachen? | LCOH und nachvollziehbare Kostenkomponenten; daneben Kapazität, Auslastung und Speicher. | Aus vorhandenen Kosten-/Betriebsdateien; Summen prüfen. |
| 3 | Warum ändern sich zugeordnete Emissionen? | Kosten–Emissionen-Punkte plus Netzmenge/Faktor-Zerlegung. | Für Hamburg D0 hier erstellt. |
| 4 | Welche Stunden/Monate verursachen die Unterschiede? | Monatliche Netzenergie und Emissionen, Jahresdauerlinien, synchronisierte Zeitpanels für Preise, Faktoren, EE, PEM und Speicher. | Aus vollständigen Stundenreihen; Auswahlregel dokumentieren. |
| 5 | Welche Rolle spielen feste Lieferfenster? | S1/S2-Differenzen für D0/D1/D2 bei gleicher Jahresmasse; zusätzliche Darstellung von Speicher und Netzbezug. | Nur für tatsächlich gespeicherte, vergleichbare Läufe; hier nicht neu gerechnet. |
| 6 | Ist ein Standortunterschied durch Wetter, Preise oder Finanzierung geprägt? | Kontrollierter Vergleich mit offengelegten konstanten und veränderten Eingaben; Produktions- und Importgrenze trennen. | Neue kontrollierte Varianten ggf. gesondert zu planen. |
| 7 | Wie belastbar ist die Aussage? | OAT als lokale Sensitivität; später mehrere Wetterjahre und Unsicherheitsdesign. | OAT-Code vorhanden, aktuelle Hamburger Reihe fehlte; Mehrjahres-/Unsicherheitsanalyse erfordert eigenen Plan. |

Mögliche Forschungsfrage: **Wie verändern monatliche gegenüber stündlichen EE-Zuordnungsbedingungen bei festen H₂-Lieferprofilen die kostenoptimale Auslegung, die Menge und zeitliche Verteilung des Netzbezugs sowie dessen zugeordnete Direct-Emissionen?**

Eine belastbare Beitragsformulierung wäre: „Die Arbeit verbindet eine kontrollierte Szenarienauswertung mit einer transparenten Trennung physischer Stromflüsse, regulatorischer elektrischer Zuordnung und zeitaufgelöster Netzstromemissionen. Die Emissionsunterschiede werden nach spezifischer Netzmenge und Bezugszeitverteilung aufgeschlüsselt.“ Diese Formulierung beschreibt einen vorgesehenen Arbeitsbeitrag. Einen Anspruch wie „erstmals nachgewiesen“ trägt die bisherige Recherche nicht.

## 6. Randthemen und Grenzen

| Themenfeld | Relevante Quellen | Bedeutung für diese Arbeit |
|---|---|---|
| EE-Zusätzlichkeit, PPA, Beschaffungsregeln | Q038–Q040, Q044 | Annahmen und Gegenfaktum nennen; bilanzielle Zuordnung nicht mit zusätzlicher Systementlastung gleichsetzen. |
| Netzanschluss, H₂-Speicher, Sektorkopplung | Q042, Q050, Q053, Q054 | Netzanschlussgrenzen und räumliche Netze fehlen; Speicherfüllstand erklärt Flexibilität, beweist aber keine Netzstabilität. |
| Technologieentwicklung und Degradation | Q047–Q050 | Kostenlernen und nutzungsabhängige Lebensdauer nicht mit linearer Mengenvariation verwechseln. |
| Mehrjahreswetter und Marktunsicherheit | Q043, Q057 | Historischer perfekter Vorausblick ist keine Prognose- oder Gebotsstrategie. |
| Finanzierung, Standort und Export | Q041, Q051, Q052, Q006 | Finanzierungsproxy transparent halten; Transport, Umwandlung und heimische Energiesystemeffekte nicht in LCOH hineininterpretieren. |
| LCA, Materialien, Flächen | Q017, Q046 | Direct-Netzstromteilbilanz lässt Anlagenherstellung und weitere Lebenszyklusbeiträge aus. |
| Wasser, Entsalzung | Q056 | Als relevante offene Dimension identifiziert; Haupttext nicht geprüft, keine örtliche Wasserzahl übernommen. |
| E-Fuels, direkte Elektrifizierung | Q055 | Niedrige H₂-Kosten allein belegen keine optimale Endverwendung. |
| Sensitivität und visuelle Kommunikation | Q058, Q059 | OAT-Grenzen und gut lesbare, barrierearme Beschriftung verbessern Nachvollziehbarkeit. |

Nicht vertieft geprüft wurden unter anderem konkrete Netzentgelte, Regelenergieerlöse, Verteilnetzengpässe, Anlagen-Zuverlässigkeit, Wasserrechte, ortsspezifischer Wasserstress und detaillierte Exportlogistik. Hierzu wird weder Vollständigkeit noch eine quantitative Aussage behauptet.

## 7. Reproduzierbarkeit und nächste Arbeitsschritte

Die eigene Nachrechnung verwendet 13 gehashte Ergebnis-/Metadatendateien. Geprüft wurden vier Stundenreihen, insgesamt 35.136 Stundenprodukte, mit 40 bestandenen numerischen Vergleichen bzw. Identitätsprüfungen. Dazu gehören Stundenanzahl und Schrittweite, Jahresfaktor, Lieferung, Netzenergie, Emissionssumme, Emissionsintensität, LCOH sowie die Zerlegungsidentität. Die Standort-/Szenariozuordnung wurde zusätzlich anhand der Metadaten abgesichert. Die Quelldateien blieben unverändert.

Ausgeführte Rechenbefehle (PowerShell, aus dem freigegebenen Arbeitsordner):

```powershell
& 'C:/Forschungsarbeit/Opt_H2_Meric-h2/.venv-gui/Scripts/python.exe' 'output/diagramm_literaturreview_20261019/analyse_bestand.py'
& 'C:/Forschungsarbeit/Opt_H2_Meric-h2/.venv-gui/Scripts/python.exe' 'output/diagramm_literaturreview_20261019/finalisiere_bericht.py'
```

Das ist eine unabhängige arithmetische Ergebnisprüfung, keine erneute vollständige Optimierungs-, Modell- oder Anbieter-Validierung. Insbesondere wurden nicht sämtliche Strom-/H₂-Bilanzen und Restriktionen erneut mit dem Projektvalidator geprüft. Beide erzeugten Abbildungen wurden visuell auf Lesbarkeit kontrolliert.

Dateien: [Kennzahlen](bestandskennzahlen.csv), [Prüfnachweis einschließlich Input-Hashes](pruefnachweis.json), [Auswertungsskript](analyse_bestand.py), [Literatur-Screeningdaten](literatur.json), [Kosten–Emissionen als SVG](kosten_netzemissionen.svg), [Zerlegung als SVG](emissionszerlegung.svg). Das Skript erwartet den dokumentierten lokalen Projektpfad und Python mit Matplotlib. Es startet keinen Solver. Die Dateien enthalten aggregierte Ergebnisse; originale stündliche Anbieterfaktoren werden nicht als neue Anlage weitergegeben.

Priorität für eine spätere Umsetzung: zuerst Titel, Grenzen und eigenständig verständliche Bildunterschriften korrigieren; danach Zerlegung und Betriebsmechanismen integrieren; anschließend einen kontrollierten Vergleich von Standorten/Lieferprofilen ausführen. Neue Parameter, technische Restriktionen oder Unsicherheitsannahmen benötigen einen gesondert abgestimmten Untersuchungsplan. Die Auswertung hier benötigte solche Änderungen nicht.

## 8. Vollständige Liste der 25 wissenschaftlichen Veröffentlichungen

Die Liste dokumentiert den Recherchebestand dieses Reviews. Das projektweite zentrale Quellenregister bleibt `docs/Quellen.md`; die folgende Liste ist dessen auf diesen Review bezogener Auszug. DOI, Beitragstyp, tatsächlicher Leseumfang und konkrete Verwendung werden einzeln angegeben.

<!-- GENERATED REFERENCES -->

### 1. Q004 — Cost and competitiveness of green hydrogen and the effects of the European Union regulatory framework

Brandt, J.; Iversen, T.; Eckert, C.; Peterssen, F.; Bensmann, B.; Bensmann, A.; Beer, M.; Weyer, H.; Hanke-Rauschenbach, R. (2024). *Nature Energy 9, 703–713*. [Originalquelle/DOI](https://doi.org/10.1038/s41560-024-01511-z). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsvolltext gezielt: System set-up, Abb. 1–5, Szenarien und Methoden; kein vollständiger Supplementaudit.

**Verwendung:** Engste Modellreferenz; Kosten, Auslegung und Nutzung gemeinsam darstellen. Eigene konstante PEM-Kennlinie von der dortigen Teillastlinearisierung unterscheiden.

### 2. Q038 — Temporal regulation of renewable supply for electrolytic hydrogen

Zeyen, E.; Riepin, I.; Brown, T. (2024). *Environmental Research Letters 19, 024034*. [Originalquelle/DOI](https://doi.org/10.1088/1748-9326/ad2239). **Typ:** Forschungsartikel.

**Prüfumfang:** Autorenabstract auf iriepin.com gelesen; bibliografische Angaben beim Verlag/Universität bestätigt; keine Volltextprüfung.

**Verwendung:** Zeitliche Korrelation und Speicherflexibilität; Kostenaufschläge nur bei gleichem Bezugsfall vergleichen. Stromsystemmodell ist keine Einzelanlagenrechnung.

### 3. Q039 — Minimizing emissions from grid-based hydrogen production in the United States

Ricks, W.; Xu, Q.; Jenkins, J. D. (2023). *Environmental Research Letters 18, 014025*. [Originalquelle/DOI](https://doi.org/10.1088/1748-9326/acacb5). **Typ:** Forschungsartikel.

**Prüfumfang:** Abstract und Metadaten im Princeton-Forschungsportal gelesen.

**Verwendung:** Zusätzlichkeit, stündliche Deckung und physische Lieferbarkeit; systemweit zusätzlich verursachte Emissionen von zugeordneten Netzstromemissionen trennen.

### 4. Q040 — The influence of additionality and time-matching requirements on the emissions from grid-connected hydrogen production

Giovanniello, M. A.; Cybulsky, A. N.; Schittekatte, T.; Mallapragada, D. S. (2024). *Nature Energy 9, 197–207*. [Originalquelle/DOI](https://doi.org/10.1038/s41560-023-01435-0). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract, Abbildungstitel 1–6 und Korrekturhinweis vom 05.02.2024 gelesen; Haupttext zugangsbeschränkt, Korrekturinhalt nicht geprüft.

**Verwendung:** Gegenposition zu pauschalen Matching-Aussagen: Konkurrenz um neue EE verändert Ergebnisse. Annahmen beim Literaturvergleich offenlegen.

### 5. Q041 — The impact of temporal hydrogen regulation on hydrogen exporters and their domestic energy transition

Schumm, L.; Abdel-Khalek, H.; Brown, T.; Ueckerdt, F.; Sterner, M.; Parzen, M.; Fioriti, D. (2025). *Nature Communications 16, 7486*. [Originalquelle/DOI](https://doi.org/10.1038/s41467-025-62873-w). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsmetadaten und öffentlich sichtbare Textauszüge; Abstract zusätzlich im Autorenpreprint gelesen.

**Verwendung:** Marokko: Export und heimisches Energiesystem gemeinsam betrachten. Namibia-Produktionskosten sind keine Export- oder Wohlfahrtsaussage.

### 6. Q042 — Role of Technology Flexibility and Grid Coupling on Hydrogen Deployment in Net-Zero Energy Systems

Law, J. W.; Mignone, B. K.; Mallapragada, D. S. (2025). *Environmental Science & Technology 59(10), 4974 ff.*. [Originalquelle/DOI](https://doi.org/10.1021/acs.est.4c12166). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract und Metadaten gelesen.

**Verwendung:** Netzkopplung und H₂-Speicher verändern Flexibilitätsoptionen; isolierte Anlage nicht mit sektorübergreifendem Systemoptimum gleichsetzen.

### 7. Q043 — Emissions and Cost Trade-Offs of Time-Matched Clean Electricity Procurement under Interannual Weather Variability: A Case Study of Hydrogen Production

Giovanniello, M. A.; Mallapragada, D. S. (2026). *Environmental Science & Technology 60(28); online 06.07.2026*. [Originalquelle/DOI](https://doi.org/10.1021/acs.est.6c00988). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagstitel und Publikationsstatus bestätigt; Methodenumfang über Autorenabstract arXiv:2601.13202v2 gelesen; Verlagsvolltext nicht geprüft.

**Verwendung:** Mehrere Wetterjahre und stochastische Auslegung; Einjahresoptimum 2024 nicht als allgemeine Robustheit ausgeben. Preprint und Artikel nur einmal zählen.

### 8. Q044 — Ensuring low-emission electricity purchasing requires a broader systems perspective

Langer, L.; Bruninx, K.; Bjørn, A.; Barner, L.; Lavalley, J.; Vatankhah Ghadim, H.; Bramstoft, R. (2025). *iScience 28(5), 112349*. [Originalquelle/DOI](https://doi.org/10.1016/j.isci.2025.112349). **Typ:** Perspective.

**Prüfumfang:** Verlagszusammenfassung und Results-Auszüge der Originalarbeit auf PMC gelesen.

**Verwendung:** Netzbedingungen, Nachfrageflexibilität und überlagerte Politik berücksichtigen; bilanzielle Beschaffung nicht als universelle Emissionswirkung darstellen.

### 9. Q045 — Economics of converting renewable power to hydrogen

Glenk, G.; Reichelstein, S. (2019). *Nature Energy 4, 216–222*. [Originalquelle/DOI](https://doi.org/10.1038/s41560-019-0326-1). **Typ:** Forschungsartikel.

**Prüfumfang:** Autoreninstitution Stanford: Abstract; Verlagsmetadaten gelesen.

**Verwendung:** Elektrolyseauslegung und zeitvariable Preise zusammen betrachten; ältere Kostenwerte nicht als aktuelle Benchmark übernehmen.

### 10. Q046 — Large-scale hydrogen production via water electrolysis: a techno-economic and environmental assessment

Terlouw, T.; Bauer, C.; McKenna, R.; Mazzotti, M. (2022). *Energy & Environmental Science*. [Originalquelle/DOI](https://doi.org/10.1039/D2EE01023B). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract und Einleitung gelesen.

**Verwendung:** Kosten und Umweltwirkungen einschließlich Anlagen/Materialien abgrenzen; eigene Netzstromteilbilanz nicht mit vollständiger LCA vergleichen.

### 11. Q047 — Advances in power-to-gas technologies: cost and conversion efficiency

Glenk, G.; Holler, P.; Reichelstein, S. (2023). *Energy & Environmental Science 16, 6058–6070*. [Originalquelle/DOI](https://doi.org/10.1039/D3EE01208E). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract, Metadaten und Modellbeschreibung im zugänglichen Auszug gelesen.

**Verwendung:** Technischer Fortschritt von einfacher Mengenvergrößerung trennen; lineare Neuauslegung ist keine Lernkurve.

### 12. Q048 — Dynamic optimization of proton exchange membrane water electrolyzers considering usage-based degradation

Schofield, L.; Paren, B.; Macdonald, R.; Shao-Horn, Y.; Mallapragada, D. S. (2025 (online 2024)). *AIChE Journal 71(1), e18635*. [Originalquelle/DOI](https://doi.org/10.1002/aic.18635). **Typ:** Forschungsartikel.

**Prüfumfang:** MIT-Abstract/DOI, Verlags-Jahrgang und Autorenpreprint geprüft; kein Verlagsvolltextaudit.

**Verwendung:** Lastprofil, Degradation und Ersatz zusammen auswerten; fehlenden Stackersatz als Grenze der eigenen Kostenkurven nennen.

### 13. Q049 — Dynamic operation of proton exchange membrane electrolyzers—Critical review

Sayed-Ahmed, H.; Toldy, Á. I.; Santasalo-Aarnio, A. (2024). *Renewable and Sustainable Energy Reviews 189, 113883*. [Originalquelle/DOI](https://doi.org/10.1016/j.rser.2023.113883). **Typ:** Review.

**Prüfumfang:** Verlagsauszug und Abstract im Aalto-Forschungsportal gelesen.

**Verwendung:** Grenzen idealisierter stündlicher Flexibilität; Wirkungsgrad, Lebensdauer und Betriebsbedingungen gemeinsam diskutieren.

### 14. Q050 — Current status of water electrolysis for energy storage, grid balancing and sector coupling via power-to-gas and power-to-liquids: A review

Buttler, A.; Spliethoff, H. (2018). *Renewable and Sustainable Energy Reviews 82, 2440–2454*. [Originalquelle/DOI](https://doi.org/10.1016/j.rser.2017.09.003). **Typ:** Review.

**Prüfumfang:** Indexierter Verlagstext: Abstract, Einleitung und Grundlagen; direkter Volltextabruf gescheitert.

**Verwendung:** Technologie- und Betriebsparameter systematisch ordnen; kein aktuelles CAPEX-Paket aus alten Übersichtsangaben übernehmen.

### 15. Q011 — Real-time carbon accounting method for the European electricity markets

Tranberg, B.; Corradi, O.; Lajoie, B.; Gibon, T.; Staffell, I.; Andresen, G. B. (2019). *Energy Strategy Reviews 26, 100367*. [Originalquelle/DOI](https://doi.org/10.1016/j.esr.2019.100367). **Typ:** Forschungsartikel.

**Prüfumfang:** Autorenabstract arXiv:1812.06679v3 und Journal-DOI erneut geprüft; früherer Projektvolltextcheck bleibt separat.

**Verwendung:** Verbrauchs- und Erzeugungsbilanz unterscheiden; Flow-tracing liefert keine marginale Systemwirkung einer zusätzlichen Last.

### 16. Q017 — Time-aware life cycle inventories for electricity consumption

Bednářová, S.; Gibon, T.; Benetto, E. (2025). *SoftwareX 32, 102362*. [Originalquelle/DOI](https://doi.org/10.1016/j.softx.2025.102362). **Typ:** Softwareartikel.

**Prüfumfang:** Verlagsabstract und Metadaten erneut gelesen; früherer Volltextcheck im Projekt nicht als heutige Wiederholungsprüfung ausgegeben.

**Verwendung:** Zeitauflösung kann LCIA beeinflussen; shrecc-LCA und Electricity-Maps-Direct besitzen verschiedene Bilanzgrenzen.

### 17. Q051 — Mapping the cost competitiveness of African green hydrogen imports to Europe

Egli, F.; Schneider, F.; Leonard, A.; Halloran, C.; Salmon, N.; Schmidt, T.; Hirmer, S. (2025). *Nature Energy 10, 750–761*. [Originalquelle/DOI](https://doi.org/10.1038/s41560-025-01768-y). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract/Autoren und Oxford-Repositorium gelesen.

**Verwendung:** Finanzierung und Transportkette begrenzen Standortvergleiche; Ammoniakexportkosten nicht als 300-bar-H₂-Werkskosten behandeln.

### 18. Q052 — Reducing the cost of capital to finance the energy transition in developing countries

Calcaterra, M. et al. (2024). *Nature Energy 9, 1241–1251*. [Originalquelle/DOI](https://doi.org/10.1038/s41560-024-01606-7). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract und Abschnitte Main sowie Empirical work and study design gelesen.

**Verwendung:** Regionale und technologiespezifische Finanzierung transparent halten; keine direkte Quelle für neue H₂-WACC-Werte.

### 19. Q053 — The potential role of a hydrogen network in Europe

Neumann, F.; Zeyen, E.; Victoria, M.; Brown, T. (2023). *Joule 7, 1793–1817*. [Originalquelle/DOI](https://doi.org/10.1016/j.joule.2023.06.016). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsauszüge, Autorenpreprint-Metadaten und TU-Berlin-Repositorium identifiziert; kein vollständiger Methodencheck.

**Verwendung:** Stromnetz, H₂-Netz und räumlicher Ausgleich; ein Einzelstandortdiagramm belegt keinen Netzausbaunutzen.

### 20. Q054 — H₂ and CO₂ network strategies for the European energy system

Hofmann, F.; Tries, C.; Neumann, F.; Zeyen, E.; Brown, T. (2025). *Nature Energy 10, 715–724*. [Originalquelle/DOI](https://doi.org/10.1038/s41560-025-01752-6). **Typ:** Forschungsartikel.

**Prüfumfang:** Verlagsabstract, Main und Hinweis auf Autorenkorrektur 25.04.2025 gelesen; Korrekturinhalt nicht geprüft.

**Verwendung:** H₂- und CO₂-Transport als eigenständige Erweiterung abgrenzen; keine Netzstrategien aus Anlagenimportdaten ableiten.

### 21. Q055 — Potential and risks of hydrogen-based e-fuels in climate change mitigation

Ueckerdt, F.; Bauer, C.; Dirnaichner, A.; Everall, J.; Sacchi, R.; Luderer, G. (2021). *Nature Climate Change*. [Originalquelle/DOI](https://doi.org/10.1038/s41558-021-01032-7). **Typ:** Wissenschaftlicher Zeitschriftenbeitrag.

**Prüfumfang:** PIK-Autorenrepositorium und indexierte Verlagsabschnitte zu Systemperspektive und Kostenabbildungen gelesen.

**Verwendung:** Endverwendung und direkte Elektrifizierung als Vergleichsperspektive; LCOH allein belegt keine volkswirtschaftlich beste Nutzung.

### 22. Q056 — Does the Green Hydrogen Economy Have a Water Problem?

Beswick, R. R.; Oliveira, A. M.; Yan, Y. (2021). *ACS Energy Letters 6(9), 3167–3169*. [Originalquelle/DOI](https://doi.org/10.1021/acsenergylett.1c01375). **Typ:** Viewpoint.

**Prüfumfang:** Verlagsmetadaten, Beitragstyp und Themen gelesen; Haupttext nicht geprüft.

**Verwendung:** Randthema Wasser und Entsalzung identifiziert; keine konkrete Wasserzahl oder Aussage zur örtlichen Wasserverfügbarkeit übernommen.

### 23. Q057 — Electrolyzers Bidding in Electricity Markets under Green Hydrogen Regulations and Uncertainty

Johnsen, A. G.; Mitridati, L.; Kazempour, J.; Roald, L. (2025). *arXiv:2507.20702v1*. [Originalquelle/DOI](https://doi.org/10.48550/arXiv.2507.20702). **Typ:** Preprint; Journalstatus nicht belegt.

**Prüfumfang:** Autorenabstract und Versionsdatum 28.07.2025 gelesen; kein Volltextaudit.

**Verwendung:** Gebotsstrategie unter Unsicherheit als Gegenstand außerhalb perfekter Voraussicht; keine Rendite aus deterministischem Dispatch ableiten.

### 24. Q058 — Why so many published sensitivity analyses are false: A systematic review of sensitivity analysis practices

Saltelli, A.; Aleksankina, K.; Becker, W.; Fennell, P.; Ferretti, F.; Holst, N.; Li, S.; Wu, Q. (2019). *Environmental Modelling & Software 114, 29–39*. [Originalquelle/DOI](https://doi.org/10.1016/j.envsoft.2019.01.012). **Typ:** Methodischer Review.

**Prüfumfang:** Abstract und bibliografische Angaben im UCL-Repositorium gelesen.

**Verwendung:** OAT und Unsicherheitsanalyse unterscheiden; Wechselwirkungen und nicht erkundete Parameterräume als Grenze nennen.

### 25. Q059 — The misuse of colour in science communication

Crameri, F.; Shephard, G. E.; Heron, P. J. (2020). *Nature Communications 11, 5444*. [Originalquelle/DOI](https://doi.org/10.1038/s41467-020-19160-7). **Typ:** Perspective.

**Prüfumfang:** Indexierter Verlagsabstract und Einleitung gelesen; direkter Abruf nicht verfügbar.

**Verwendung:** Barrierearme Farbwahl und wahrnehmungstreue Skalen; Szenarien zusätzlich mit Text/Markern identifizieren.

## 9. Zusätzlich herangezogene Referenzen – getrennt von den 25 Publikationen

26. **Q002 — Delegierte Verordnung (EU) 2023/1184.** [Ursprünglicher Rechtsakt](https://eur-lex.europa.eu/eli/reg_del/2023/1184/oj). Originaltext zu zeitlicher Korrelation, insbesondere Art. 6, gezielt abgefragt; die konsolidierte Fassung war beim Abruf zugangsbeschränkt. Keine vollständige Prüfung des geltenden Rechtsstands oder RFNBO-Zertifizierbarkeit. Verwendung: Begrenzung der Szenariobezeichnungen und Trennung modellierter Kriterien von vollständiger Konformität.
27. **Q003 — Delegierte Verordnung (EU) 2023/1185.** [Ursprünglicher Rechtsakt](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj). Identität und Titel bestätigt; kein vollständiger aktueller Rechts-/Anlagenaudit. Verwendung: Systemgrenzenhinweis zur in der GUI dokumentierten Gesamtproduktreferenz; der Wert 3,384 stammt hier aus der Projektimplementierung und wird nicht als neu rechtlich validierter Grenzwert behauptet.
28. **Q006 — IRENA (2023), The cost of financing for renewable power.** [Offizielle Publikationsseite](https://www.irena.org/Publications/2023/May/The-cost-of-financing-for-renewable-power). Titel, Jahr und Untersuchungsgegenstand anhand der institutionellen Beschreibung verifiziert. Kein neuer Tabellenabgleich der im Projekt verwendeten Länder-/Technologie-WACC; die genaue Herkunft jedes Zahlenwerts bleibt gesondert zu prüfen. Verwendung: Finanzierungsbasis als eigene Vergleichsdimension, keine neuen WACC-Werte übernommen.

## 10. Abgrenzung der Aussagen

Externe Erkenntnisse sind mit Quellen-IDs und Links belegt. Werte aus Abschnitt 4 sind eigene Rechnungen aus benannten Bestandsläufen. Die Verbesserungsvorschläge in Abschnitt 2 und 5 sind eigene methodische/redaktionelle Empfehlungen. Der mögliche wissenschaftliche Beitrag ist eine begründete Forschungsrichtung; seine Neuheit gegenüber allen Vorarbeiten ist nicht nachgewiesen. Ungeprüfte Ergänzungsparameter oder erfundene Unsicherheitsbänder wurden nicht verwendet.
