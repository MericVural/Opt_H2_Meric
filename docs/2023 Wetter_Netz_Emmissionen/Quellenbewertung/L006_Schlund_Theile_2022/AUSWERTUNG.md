# L006 / Q070 — Schlund und Theile (2022)

**Quelle:** Schlund, David; Theile, Philipp. *Simultaneity of green energy and hydrogen production: Analysing the dispatch of a grid-connected electrolyser*. Energy Policy 166, 113008. [DOI](https://doi.org/10.1016/j.enpol.2022.113008) · [PDF](QUELLE.pdf) · [Sammlung](../LITERATURANALYSE_FORSCHUNGSLUECKE.md). Quantitativer Zeitschriftenartikel.

**Fragestellung und Methode.** Ein gemischt-ganzzahliges lineares Betriebsmodell maximiert den kurzfristigen Deckungsbeitrag eines netzgekoppelten Elektrolyseurs. Eine Markov-Chain-Monte-Carlo-Simulation erzeugt 1.000 Windjahre mit dazugehörigen synthetischen Day-ahead- und Intraday-Preisen; die Preisregressionen basieren auf deutschen Marktdaten 2015–2019. Die Fallstudie orientiert sich an 2019 und wird viertelstündlich gerechnet. Pro Realisation wird der Betrieb optimiert. Die Studie untersucht somit Wind-/Preisrisiken und keine gleichzeitige kostenoptimale Dimensionierung aller Anlagen. (PDF-S. 2–4, 11–13.)

**Annahmen und Matching.** Elektrolyseurleistung 1 MW, festes Verhältnis Wind-/Elektrolyseleistung 2:1, Mindestlast 20 %, Basis-H₂-Verkaufspreis 3 EUR/kg. Die angenommene lastabhängige Effizienz reicht von 52 bis 61 % auf Brennwertbasis. Stromaufschlag 2,39 EUR/MWh. Investitions- und fixe Betriebskosten gehen nicht in die kurzfristige Dispatch-Zielfunktion ein. Verglichen werden keine Gleichzeitigkeit sowie Intervalle von einem Jahr, 12 Stunden, 8 Stunden, einer Stunde und 15 Minuten. Die mathematische Abbildung beschreibt eine zeitlich begrenzte virtuelle Speicherung der erneuerbaren Eigenschaft; sie ist nicht ohne Weiteres mit heutigen RFNBO-Kalendermonatsbilanzen gleichzusetzen. (PDF-S. 3–6, 11.)

| Ergebnis | Bezugsfall |
|---|---|
| Ohne Gleichzeitigkeit | Mittlerer jährlicher Deckungsbeitrag 40 EUR/kW, 3.517 Volllaststunden, PDF-S. 6 |
| Jährliche Gleichzeitigkeit | Deckungsbeitrag 98 %, Volllaststunden 78 % des unbeschränkten Basisfalls, Tab. 3, PDF-S. 6 |
| Stündlich / viertelstündlich | Deckungsbeitrag 71 / 67 %, Volllaststunden 51 / 47 % des Basisfalls, Tab. 3 |
| Viertelstündlich | Relative Streuung des Deckungsbeitrags steigt um 43 % gegenüber dem Basisfall; keine Aussage über einen entsprechenden LCOH-Aufschlag |

**Emissionsmethode.** Nach der wirtschaftlichen Betriebsrechnung werden zwei Ansätze auf die erzeugten Fahrpläne angewendet: ein konstanter Jahresnetzfaktor von 408 g CO₂/kWh und zeitvariable marginale Faktoren aus einer Zuordnung von Marktpreisen zu Kraftwerkstypen. Für Preise unter 35,5 EUR/MWh wird marginal vereinfachend null angesetzt. Nur der gegenüber gleichzeitiger Winddeckung zusätzliche Netzstrom erhält Emissionen. Viertelstündliche Deckung wird definitionsgemäß mit null zusätzlichen indirekten Emissionen angesetzt; Vorketten und Anlagenherstellung fehlen. Der Übergang von keiner zu jährlicher Gleichzeitigkeit senkt die relative Intensität bei beiden Faktoren um über 50 %. (PDF-S. 3–4, 8–9, Abb. 6–7.)

**Bedeutung und Grenzen für die Forschungsarbeit.** Besonders wichtiger Vorläufer: wirtschaftliche Betriebsoptimierung, zeitliches Matching und statische gegenüber zeitvariabler Ex-post-Emissionsbewertung sind bereits gemeinsam vorhanden. Allerdings verändern sich zwischen beiden Emissionsansätzen zugleich Zeitauflösung und Durchschnitts-/Marginalkonzept. Die Studie isoliert keine reine zeitliche Auflösung innerhalb derselben Faktordefinition. Ein mittelwertgleicher konstant/stündlich-Strompreisvergleich, monatliche RFNBO-Fälle und eine Hamburg/Huelva-Auslegung werden nicht ausgewiesen. Sensitivität: H₂-Verkaufspreis 2–4,5 EUR/kg. Aus dem Deckungsbeitrag allein folgt keine langfristige Wirtschaftlichkeit; die Quelle nennt 119 EUR/kW jährliche Fix-/Annuitätskosten gegenüber 40 EUR/kW Deckungsbeitrag. (PDF-S. 6–10.)

**Prüfumfang:** Hauptmethodik, Ergebnisse und mathematischer Anhang A gezielt geprüft; Tab. 3 und Emissionsdiagramme visuell kontrolliert. Keine Modellreproduktion. PDF- und gedruckte Seitenzählung stimmen überein.

---
**Dateinachweis (Prüfstand 09.11.2026):** 15 PDF-Seiten. Ursprünglicher Dateiname: `1-s2.0-S0301421522002336-main.pdf`. SHA-256: `5d492e8d5b0f02e42871d9f9fffca5f7e6010635ce13de8aca1f140a7515a5ad`. Die PDF ist eine bytegleiche Kopie des im Hauptordner erhaltenen Originals.
