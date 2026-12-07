# L005 / Q069 — Besseau et al. (2026)

**Quelle:** Besseau, Romain; Scarlat, Nicolae; Buffi, Marco; Hurtig, Oliver; Dolci, Francesco; Arrigoni, Alessandro. *Hydrogen production from grid electricity in Europe: A temporal analysis combining economic and climate dimensions*. Energy Conversion and Management: X 31, 101922. [DOI](https://doi.org/10.1016/j.ecmx.2026.101922) · [PDF](QUELLE.pdf) · [Sammlung](../LITERATURANALYSE_FORSCHUNGSLUECKE.md). Quantitativer Zeitschriftenartikel.

**Fragestellung und Methode.** Die Studie verbindet Stromkosten, H₂-Produktionskosten und Treibhausgasintensität für europäische Netzelektrolyse. Ein fester 10-MW-PEM-Elektrolyseur wird anhand historischer Daten 2024 bewertet; Deutschland und Spanien erhalten ausführliche Fallanalysen. Für einen vorgegebenen Lastfaktor werden Betriebsstunden nach Strompreis oder Emissionsintensität sortiert ausgewählt. Es gibt keine gemeinsame Kapazitätsoptimierung von Elektrolyse, Wind, PV und H₂-Speicher und keine verbindliche stündliche H₂-Lieferung. Mit dem Lastfaktor ändert sich die Jahresproduktionsmenge. Das Schaltjahr umfasst 8.784 Stunden. (PDF-S. 2–5.)

**Daten und wirtschaftliche Annahmen.** Stundenpreise stammen von ENTSO-E; nationale Netzabgaben/Steuern aus Eurostat für die Verbrauchskategorie 20–70 GWh/Jahr. Die Referenzparameter umfassen 2.500 EUR/kW CAPEX, 20 Jahre Anlagenlebensdauer sowie Stackersatz nach 30.000 Stunden zu 22 % der CAPEX. Der anfängliche Wirkungsgrad beträgt 62,5 %, im Mittel etwa 59 % beziehungsweise rund 56 kWh/kg. Die Hauptgröße COH ist ausdrücklich nicht levelisiert und enthält zunächst keine Finanzierung; Investitionskosten sind dennoch enthalten. (PDF-S. 3–5.)

| Relevantes Ergebnis | Beleg und Einordnung |
|---|---|
| Spanien: berichtetes Kostenminimum rund 6,85 EUR/kg; bei angenommener Befreiung von Netzsteuern 4,45 EUR/kg | PDF-S. 7–8; keine allgemeine Aussage zur tatsächlichen Befreiungsberechtigung |
| Deutschland: Kosten über 12 EUR/kg unter den angesetzten nationalen Abgaben | PDF-S. 8–9 |
| Wirtschaftlicher Lastfaktor für DE/ES etwa 40–45 % | PDF-S. 8–9; abhängig von den Kostenannahmen |
| Lastfaktor beim Minimum der THG-Vermeidungskosten | Deutschland 15 %, Spanien 40 %, PDF-S. 8–11 |

**Emissionsansatz und Sensitivitäten.** EcoDynElec_xr liefert stündliche Faktoren für den nationalen Verbrauchsmix einschließlich Importen. Erfasst werden Brennstoffvorketten und Verbrennung, nicht die Infrastruktur des Kraftwerksparks und keine vollständige H₂-LCA. Preisoptimierte Stunden werden emissionsseitig bewertet; bei Auswahl emissionsarmer Stunden beeinflusst das Emissionskriterium dagegen den Betrieb. Vier Strategien umfassen wirtschaftliches Optimum, 90 % günstigste Stunden, eine 70-%-THG-Minderungsanforderung und minimale Vermeidungskosten. Sensitivitäten betreffen Diskontierung 0–10 % sowie CAPEX von 1.500/2.000/2.500/3.000 EUR/kW. Höhere CAPEX erhöhen den wirtschaftlichen Lastfaktor. (PDF-S. 5, 10–14.)

**Bedeutung und Grenzen für die Forschungsarbeit.** Sehr starke thematische Überschneidung: historische Stundenpreise, dynamische Netzemissionen und Deutschland/Spanien sind bereits gemeinsam untersucht. Ein berechneter monatlicher/stündlicher EE-Mengenvergleich mit zusätzlich ausgelegten EE-Anlagen fehlt jedoch. Ein regulatorischer THG-Schwellentest ist nicht gleichbedeutend mit vollständiger RFNBO-Zertifizierung. Ebenso wird kein systematischer mittelwertgleicher konstant/stündlich-Preisversuch ausgewiesen. Die unterschiedliche Funktionseinheit, variable Jahresproduktion und fehlende Finanzierung in der Hauptkennzahl verhindern einen unmittelbaren LCOH-Vergleich mit einer festen Lieferaufgabe. Die textliche Prozentangabe zum Diskontierungseffekt ist nicht für alle Länder konsistent mit Abb. 8 und wird deshalb nicht übernommen.

**Prüfumfang:** Haupt-PDF einschließlich Anhängen A–E; zentrale Methoden-, Länder- und Sensitivitätsabbildungen visuell geprüft. Externe Datensätze und Code nicht reproduziert. PDF- und gedruckte Seitenzählung stimmen überein.

---
**Dateinachweis (Prüfstand 09.11.2026):** 20 PDF-Seiten. Ursprünglicher Dateiname: `Energy_ConversionandManagement.pdf`. SHA-256: `b798a4bedfac86ac5bd607033a3527b978962469a567934be1843a8dfe851192`. Die PDF ist eine bytegleiche Kopie des im Hauptordner erhaltenen Originals.
