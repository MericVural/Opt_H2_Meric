# L002 / Q067 — Ruhnau und Schiele (2023)

**Quelle:** Ruhnau, Oliver; Schiele, Johanna. *Flexible green hydrogen: The effect of relaxing simultaneity requirements on project design, economics, and power sector emissions*. Energy Policy 182, 113763. [DOI](https://doi.org/10.1016/j.enpol.2023.113763) · [PDF](QUELLE.pdf) · [Sammlung](../LITERATURANALYSE_FORSCHUNGSLUECKE.md). Quantitativer Zeitschriftenartikel.

**Fragestellung und Methode.** Ein lineares Optimierungsmodell bestimmt kostenoptimale Kapazitäten und Betrieb eines deutschen Wind-H₂-Projekts mit Elektrolyse, Verdichtung und H₂-Speicherung. Eine gleichmäßige H₂-Lieferung muss erfüllt werden; der Betreiber kennt die Zeitreihen vollständig. Historische Stundenpreise und Wetterdaten 2017–2020 bilden die Hauptfälle. Eine ergänzende Anwendung auf das Hochpreisjahr 2021 verwendet zuvor bestimmte Kapazitäten; dabei ändern sich auch Wetter und erreichbare H₂-Menge. Das isoliert somit nicht allein den Einfluss der Preisschwankungen. Die Windprofile werden für Brandenburg modelliert; PV ist eine Erweiterung. (PDF-S. 2–6, 10–12.)

**Kosten und zeitliche Korrelation.** Die alkalische Elektrolyse wird mit 65 % Wirkungsgrad angesetzt. Kostenannahmen beziehen sich auf 2020; WACC 5 %, Strombezugsaufschlag 27,5 EUR/MWh gegenüber dem Spotpreis. Verglichen werden Inselbetrieb, strenge stündliche Deckung ohne Netzstromzukauf sowie eine jährliche Bilanz mit Stromhandel. Ergänzend untersucht die Quelle monatliche Korrelation und eine Niedrigpreisausnahme. Der jährliche Fall darf die erneuerbare Einspeisung und den Verbrauch zeitlich entkoppeln. (PDF-S. 3–5, 11–12.)

| Ergebnis | Quellenwert |
|---|---|
| Insel / stündlich / jährlich flexibel | Im Mittel 2017–2020: 203 / 137 / 101 EUR/MWh H₂, PDF-S. 9 |
| Monatlich / Niedrigpreisausnahme | 109 / 135 EUR/MWh H₂, PDF-S. 11 |
| Ergänzung um PV | Stündlich 137 → 118; jährlich 101 → 99 EUR/MWh H₂, PDF-S. 10 |
| Netzeffekt im Jahresfall | In 2017–2019 netto Emissionsminderung, 2020 leichte Erhöhung um 0,009 t CO₂/MWh H₂, PDF-S. 7–8 |

**Emissionsmethode.** Die Bewertung folgt nach der wirtschaftlichen Optimierung: Stundenweise marginale Emissionsfaktoren werden mit Netzbezug minus Stromverkauf multipliziert und aufsummiert; Gleichung 10 auf PDF-S. 4. Die Faktoren stammen aus einer Merit-Order-Abbildung mit zeitabhängigen Brennstoff- und CO₂-Preisen. Im Beispiel 2017 stehen dem marginalen Jahresmittel von 0,87 t/MWh einspeisegewichtete 0,88 und bezugsgewichtete 0,83 t/MWh gegenüber. Die Berücksichtigung der Verkaufsstunden ist daher entscheidend. Eine negative Bilanz bezeichnet vermiedene Stromsektoremissionen nach dieser Methode; sie ist kein negativer vollständiger Produktfußabdruck. (PDF-S. 4, 7–8.)

**Bedeutung und Grenzen für die Forschungsarbeit.** Sehr nah an kostenoptimaler Auslegung, zeitlichem Matching und dynamischer Ex-post-Bewertung. Diese Kombination ist bereits untersucht. Ein systematischer konstant/stündlich-Preisvergleich mit identischem Jahresmittel wird nicht ausgewiesen. Jahresmittel werden bei Emissionen als Referenz verwendet; eine umfassende statische/stündliche Neubewertung aller identischen Fahrpläne ist nicht als eigener Versuchsblock dargestellt. Marginale Faktoren, Exportgutschriften und die deutsche Datenbasis begrenzen die direkte Vergleichbarkeit mit Verbrauchsmixfaktoren und einem ausschließlich auf Netzbezug bezogenen Ansatz. Die Quelle untersucht keine Hamburg/Huelva-Paarung und keinen vollständigen RFNBO-Zertifizierungsprozess.

**Prüfumfang:** Haupt-PDF mit Modellgleichungen, Ergebnissen und Sensitivitäten geprüft; zentrale Tabellen und Abbildungen visuell kontrolliert. Ergänzende Dateien und Berechnungen nicht reproduziert. PDF- und gedruckte Seitenzählung stimmen überein.

---
**Dateinachweis (Prüfstand 09.11.2026):** 15 PDF-Seiten. Ursprünglicher Dateiname: `Energy_policy.pdf`. SHA-256: `9e6f9ff4f7eeb0d37e4d1c09ac7d78ac14779d3abd30f1fc67c1ae84b4ddfdb6`. Die PDF ist eine bytegleiche Kopie des im Hauptordner erhaltenen Originals.
