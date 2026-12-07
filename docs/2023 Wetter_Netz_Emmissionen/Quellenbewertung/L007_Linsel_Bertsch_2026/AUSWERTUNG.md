# L007 / Q071 — Linsel und Bertsch (2026)

**Quelle:** Linsel, Oliver; Bertsch, Valentin. *Effects of the delegated act on renewable fuels of non-biological origin on production costs and distribution of hydrogen production capacities across Europe*. Energy Policy 212, 115178. [DOI](https://doi.org/10.1016/j.enpol.2026.115178) · [PDF](QUELLE.pdf) · [Sammlung](../LITERATURANALYSE_FORSCHUNGSLUECKE.md). Quantitativer Zeitschriftenartikel.

**Fragestellung und Modell.** Die Studie untersucht, wie unterschiedliche RFNBO-Strombezugswege die europäischen Kosten und Standorte von Elektrolyse beeinflussen. StEAM nutzt Backbone/SpineToolbox zur linearen Minimierung von Investitions- und Betriebskosten eines integrierten Strom-/H₂-Systems. Enthalten sind Erzeugung, Speicherung, Sektorkopplung, Stromverbindungen sowie H₂-Pipeline- und Schiffstransport. Die Szenarioparameter entsprechen dem IEA Announced Pledges Scenario 2030. Europa und benachbarte potenzielle Lieferregionen werden auf Länderebene abgebildet; Russland und Belarus bleiben ausgeschlossen. Vollständige Voraussicht und acht repräsentative Wochen mit stündlichen Schritten ersetzen eine vollständige Jahreschronologie. (PDF-S. 2–4.)

**Vergleiche und Emissionen.** Fünf Fälle: erneuerbarer Basisfall ohne zusätzliche DA-Bedingungen, Inselnetz, ausreichend defossilisiertes Netz, Zusätzlichkeit plus Korrelation sowie eine Kombination der Bezugswege. Ein Vorlauf ohne H₂ prüft modellierte nationale EE-Anteile und Emissionsintensitäten. Dänemark, Frankreich, Schweiz, Schweden, Island und Norwegen erfüllen im Modell die hierfür angesetzten Schwellen. Anschließend dürfen entsprechende Systeme ihre vorhandenen Flexibilitäten nutzen. Die stündliche Korrelation gilt entsprechend dem untersuchten Jahr 2030; Monats-/Stundenmatching werden nicht separat gegeneinander gerechnet. (PDF-S. 4–7.)

| Fall gegenüber erneuerbarem Basisfall | Gesamtsystemkosten / nachfragegewichtete H₂-Grenzkosten |
|---|---|
| Inselnetz | +12,97 % / +35,72 % |
| Defossilisiertes Netz | +1,37 % / +2,44 % |
| Zusätzlichkeit und Korrelation | +6,64 % / +28,08 % |
| Kombinierte Regulierung | +3,07 % Gesamtsystemkosten; wegen abweichender Zeitaggregation nur eingeschränkt vergleichbar |

Die Werte stammen aus Abb. 9, PDF-S. 8–9. Es handelt sich um System- beziehungsweise Grenzkosten, nicht um die LCOH einer konkreten Einzelanlage. Der kombinierte Fall verwendet aus Rechengründen sieben statt acht repräsentative Wochen; die Quelle nennt dadurch abweichende Ergebnisse ausdrücklich.

**Ergebnisse und Sensitivität.** Inselnetze benötigen mehr eigene Ausgleichskapazität; die Möglichkeit, Überschüsse ins allgemeine Netz abzugeben, mildert die Kostenwirkungen im Korrelationsfall. Die Nutzung vorhandener sauberer und regelbarer Erzeugung konzentriert Elektrolyse auf die im Modell qualifizierten Länder. Eine ±20-%-Sensitivität der Elektrolyseurinvestitionskosten verändert die räumliche Verteilung, unter anderem zugunsten marokkanischer Produktionspotenziale. Die Autoren betonen ein flaches Kostenminimum und damit mögliche alternative Kapazitätsverteilungen. (PDF-S. 9–12.)

**Bedeutung und Grenzen für die Forschungsarbeit.** Relevant für die Trennung von Einzelanlagen- und Systemperspektive sowie für den Wert von Netzkopplung und Flexibilität. Geografische Korrelation wird nur näherungsweise über eine 5-GW-Begrenzung grenzüberschreitender Stromkapazitäten und eine angenommene PPA-Erfüllung abgebildet. PPAs sind nicht als konkrete Verträge implementiert; Gebotszonengranularität und Redispatch fehlen. Die Quelle weist auch keine auf Day-ahead-Preisen basierenden Niedrigpreisentscheidungen im Modell aus. Emissionen und CO₂-Grenzen sind Systemgrößen; eine statische/stündliche Ex-post-Bewertung desselben historischen Projektfahrplans oder ein mittelwertgleicher Preisversuch werden nicht ausgewiesen. Die Ergebnisse sind bedingte 2030-Szenarien, keine beobachteten Marktpreise oder Zertifizierungsnachweise.

**Prüfumfang:** Methodik, Ergebnisse, Sensitivität und Einschränkungen im Haupttext; Abb. 8–9 visuell geprüft. Externe StEAM-Daten und Code nicht reproduziert. PDF- und gedruckte Seitenzählung stimmen überein.

---
**Dateinachweis (Prüfstand 09.11.2026):** 16 PDF-Seiten. Ursprünglicher Dateiname: `1-s2.0-S0301421526001126-main.pdf`. SHA-256: `c7bbee2719ddae4ac4c543e84112ec4bad74a0dc5904ddd117fbaf09785c630f`. Die PDF ist eine bytegleiche Kopie des im Hauptordner erhaltenen Originals.
