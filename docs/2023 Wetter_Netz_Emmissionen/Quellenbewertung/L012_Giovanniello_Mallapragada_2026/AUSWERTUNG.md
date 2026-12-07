# L012 / Q043 — Giovanniello und Mallapragada (2026)

**Quelle:** Giovanniello, Michael A.; Mallapragada, Dharik S. *Emissions and Cost Trade-Offs of Time-Matched Clean Electricity Procurement under Interannual Weather Variability: A Case Study of Hydrogen Production*. Environmental Science & Technology 60, 19854–19865. [DOI](https://doi.org/10.1021/acs.est.6c00988) · [PDF](QUELLE.pdf) · [Sammlung](../LITERATURANALYSE_FORSCHUNGSLUECKE.md). Quantitativer Zeitschriftenartikel, veröffentlicht am 06.07.2026.

**Fragestellung und Modell.** Die Quelle untersucht, wie die gemeinsame Berücksichtigung mehrerer Wetterjahre Kosten und Emissionswirkungen jährlichen/stündlichen Strommatchings verändert. DOLPHYN wird als lineares Kapazitäts- und Betriebsoptimierungsmodell für ein texanisches Strom-/H₂-System formuliert. Die bestehende Stromversorgung und Nachfrage orientieren sich an ERCOT 2021; hinzu kommen 18,4 t H₂ konstanter stündlicher Nachfrage. Investitionen und Betrieb von Stromerzeugung, Elektrolyse und Speichern werden gemeinsam optimiert. Strom- und H₂-Übertragungsbeschränkungen bleiben vereinfachend unberücksichtigt. (PDF-S. 3–5.)

**Daten und Vergleichsdesign.** Stündliche Wind-/Solarprofile basieren auf ERCOT-Wetterdaten 1980–2021. Neun repräsentative Wetterfälle werden für jeweils deterministische Einjahresauslegungen und eine gemeinsame stochastische Auslegung verwendet. Zehn weitere Wetterfälle prüfen die Kapazitäten außerhalb der Auslegungsstichprobe. Nachfrage bleibt zwischen Wetterfällen unverändert. Verglichen werden jährliches und stündliches Matching, 80/90/100 % stündliche Erfüllung, H₂-Speichergrenzen von 24/48 Lieferstunden sowie Renewable Portfolio Standards (RPS) von 60/70/80 %. (PDF-S. 3–5.)

| Kernergebnis | Bezugsfall und Fundstelle |
|---|---|
| Kostenaufschlag stündlich gegenüber jährlich | Deterministisch 0,68–1,18 USD/kg, stochastisch 1,29 USD/kg beziehungsweise rund 35 %, PDF-S. 7 |
| Auslegung außerhalb der Wetterstichprobe | Matching-Verletzungen in 48 von 90 deterministischen Tests; keine in den zehn Tests der stochastischen Auslegung, PDF-S. 7 |
| Lockerung auf 80/90 % | Kostensenkung um 6,8/3,4 % gegenüber vollständigem Stundenmatching bei unbeschränkter H₂-Speicherverfügbarkeit, PDF-S. 7 |
| Emissionen bei jährlichem Matching | Breite Wetterabhängigkeit von nahe null bis etwa 14 t CO₂/t H₂; stündlich in den betrachteten Fällen netto negative Systemänderung, PDF-S. 6–7 |

**Preise, Emissionen und Zusätzlichkeit.** Preise entstehen als Schattenpreise von Strom-, Matching- und weiteren Systemrestriktionen. LCOH enthalten Anlagen-, Speicher-, Kompressions- und Beschaffungskosten sowie Erlöse aus PPA-Stromverkäufen. Emissionen werden als Differenz der Stromsystememissionen mit und ohne H₂-Nachfrage je H₂-Menge berechnet. Erfasst sind CO₂-Emissionen aus Kohle-/Gasverbrennung, keine vollständigen Vorketten, Anlagenherstellung oder vermiedene Emissionen verdrängter fossiler H₂-Produktion. Negative Werte sind daher Gegenfallwirkungen, keine vollständigen negativen Produktfußabdrücke. (PDF-S. 5–6.)

**Bedeutung und Grenzen für die Forschungsarbeit.** Sehr relevant zur Reichweite einer Auslegung für nur ein Wetterjahr: Einjahreskosten und optimale Speicher können die im Modell beobachtete Wetterrobustheit nicht belegen. Ein bindender RPS für übrige Stromnachfrage reduziert hier den zusätzlichen Emissionsnutzen stündlichen gegenüber jährlichem Matching; die Ergebnisse hängen also vom allgemeinen Dekarbonisierungsrahmen ab. Die Modellergebnisse zeigen zudem H₂-Speicherung statt zusätzlicher PPA-Batterien als gewählte Flexibilität, nicht eine allgemeine technische Ungeeignetheit von Batterien. Die US-Datenbasis, fehlende Netzengpässe und vereinfachte Systembilanz begrenzen die Übertragbarkeit auf Hamburg/Huelva. Monatliches RFNBO-Matching, ein mittelwertgleicher konstant/stündlich-Preisversuch und eine statische/stündliche Ex-post-Faktorvariation werden nicht als eigene Vergleiche ausgewiesen.

**Prüfumfang:** Haupttext zu Modell, Wetterstichprobe, Robustheit, Kosten und Emissionen geprüft; zentrale Ergebnisgrafiken visuell kontrolliert. Separates Supporting Information und Code nicht reproduziert. Gedruckte Seite = PDF-Seite + 19853.

---
**Dateinachweis (Prüfstand 09.11.2026):** 12 PDF-Seiten. Ursprünglicher Dateiname: `es6c00988.pdf`. SHA-256: `0bcf6fa39072281ba6f21b8b0c9dc8974b18d2e782fade10043e0af9c68b17bc`. Die PDF ist eine bytegleiche Kopie des im Hauptordner erhaltenen Originals.
