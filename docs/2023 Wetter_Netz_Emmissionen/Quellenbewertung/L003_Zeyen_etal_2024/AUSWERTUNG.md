# L003 / Q038 — Zeyen, Riepin und Brown (2024)

**Quelle:** Zeyen, Elisabeth; Riepin, Iegor; Brown, Tom. *Temporal regulation of renewable supply for electrolytic hydrogen*. Environmental Research Letters 19, 024034. [DOI](https://doi.org/10.1088/1748-9326/ad2239) · [PDF](QUELLE.pdf) · [Sammlung](../LITERATURANALYSE_FORSCHUNGSLUECKE.md). Quantitativer Zeitschriftenartikel.

**Fragestellung und Methode.** Die Studie analysiert Kosten und Stromsystememissionen bei jährlicher, monatlicher und stündlicher erneuerbarer Deckung für Elektrolyse. PyPSA-Eur bildet hypothetische europäische Systeme 2025/2030 ab; Hauptfälle sind Deutschland 2025, Niederlande 2025 und Deutschland 2030. Der Haupttext zeigt außerdem Länderunterschiede einschließlich Spanien. Zunächst wird das Stromsystem ohne zusätzliche H₂-Nachfrage optimiert; danach bleibt dessen Kraftwerksbestand fixiert und zusätzliche Elektrolyse-, EE- und Speicherkapazitäten werden optimiert. Dieser zweistufige Ansatz ist von einer vollständigen gemeinsamen Neuauslegung zu unterscheiden. (PDF-S. 3–6, 9.)

**Untersuchte Varianten.** Die Fälle umfassen Netzbezug ohne zusätzliche EE, jährliches und monatliches Matching sowie stündliches Matching ohne beziehungsweise mit begrenzten Überschussverkäufen. Jährliche/monatliche Bilanzen koppeln Erzeugung und Verbrauch über die jeweilige Periode. Der strenge Stundenfall lässt keinen ungedeckten Netzstrombezug zu; geeignete Batteriespeicherung kann beitragen. H₂-Nachfrage: 28 TWh/Jahr mit konstantem Lieferprofil. Fünf Flexibilitätsfälle reichen von kostenloser H₂-Speicherung als Abbildung vollständig flexibler Nachfrage über Kavernen und Druckspeicher bis zu keiner Speicherung. (PDF-S. 4–6.)

| Ergebnis unter den jeweiligen Annahmen | Quelle |
|---|---|
| Deutschland 2025: jährlich 3,35–3,70 EUR/kg; monatlich 3,48–4,35 EUR/kg über die Flexibilitätsfälle | Abb. 3, PDF-S. 7 |
| Stündlich ohne Überschussverkauf und ohne H₂-Speicher: 11,27 EUR/kg bei konstanter Lieferung | Abb. 3, PDF-S. 7 |
| Bei unflexibler Nachfrage zusätzliche Emissionen bis etwa 4 kg CO₂/kg H₂ jährlich und 2 kg monatlich | PDF-S. 7–8 |
| Stündlich ohne Überschussverkauf kein zusätzlicher Systemausstoß; mit Überschussverkauf in einzelnen Fällen netto Minderung bis rund 9 kg CO₂/kg | PDF-S. 7–8 |

**Preise und Emissionsbilanz.** Strompreise ergeben sich endogen aus den stündlichen Strombilanzrestriktionen. CO₂-Preise betragen im Modell 80 EUR/t für 2025 und 130 EUR/t für 2030. Die Emissionswirkung ist die Differenz der gesamten modellierten Stromsystememissionen mit und ohne zusätzliche H₂-Nachfrage. Sie wird nicht als Summe aus historischem Netzbezug und einem externen Stundenfaktor berechnet. Negative Werte bezeichnen vermiedene Systememissionen gegenüber dem Gegenfall, keine vollständige negative H₂-Lebenszyklusbilanz. (PDF-S. 5–6.)

**Bedeutung und Grenzen für die Forschungsarbeit.** Direkte Vergleichsquelle für monatliche/stündliche Deckung, Speicherkosten, Lieferflexibilität und Länderunterschiede. Die Ergebnisse erlauben keinen allgemeingültigen prozentualen Matching-Aufschlag: Referenzfall, Speicher und Überschussverkauf bestimmen die Aussage. Abstract und Haupttext beziehen den genannten Aufschlag von 7–8 % auf unterschiedliche Vergleiche; dieser wird deshalb nicht als eindeutiger Kennwert übernommen. Ein mittelwertgleicher konstant/stündlich-Preisvergleich und eine statische/stündliche Ex-post-Bewertung desselben Netzbezugsfahrplans sind im Haupttext nicht ausgewiesen.

**Prüfumfang:** Hauptartikel einschließlich Methoden und Länderabbildung geprüft; zentrale Diagramme visuell kontrolliert. Separates Supplement und Code nicht reproduziert; dort beschriebene Erweiterungen gelten nicht als eigenständig verifiziert. Alle Fundstellen oben sind PDF-Seiten; gedruckte Seite = PDF-Seite − 1.

---
**Dateinachweis (Prüfstand 09.11.2026):** 12 PDF-Seiten. Ursprünglicher Dateiname: `Zeyen_2024_Environ._Res._Lett._19_024034.pdf`. SHA-256: `5f7eec55aab3e59096fe48c853a8d7a464a53bf5ee40973de5593c9e89f1b354`. Die PDF ist eine bytegleiche Kopie des im Hauptordner erhaltenen Originals.
