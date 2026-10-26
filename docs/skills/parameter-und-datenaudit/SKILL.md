---
name: parameter-und-datenaudit
description: Prüft Quellenbindung, Werte, Einheiten, Bezugsjahre, Zeitreihen und Umrechnungen im H2-Optimierungsmodell; verwenden beim Audit von CAPEX, OPEX, PEM-Strombedarf, WACC, Wetter, Strompreisen, Emissionsfaktoren und anderen Modellinputs.
---

# Parameter- und Datenaudit

## Auftrag und Grenze

Prüfe, ob **tatsächlich verwendete** Werte und Eingangsdaten mit Originalquellen und dokumentierter Verarbeitung übereinstimmen. Ein Software-Default, eine Projekt-Dokumentation oder ein Hash allein ist kein externer Originalbeleg. Die verbindlichen Regeln stehen in `AGENTS.md` und `Quellen.md`.

## Ablauf

1. **Auditumfang festlegen:** Parameter/Fall/Standort/Zeitbasis benennen. Bestehende Forschungskonfigurationen lesen, insbesondere `config_h2.py`, `eu_site_configuration.py`, `h2_input_data.py`, Eingangs-CSV, Sidecars, Fallstudien und relevante Runner. Fehlen Dateien, dies melden, nicht aus Dokumentation auf deren Inhalt schließen.
2. **Aktiv verwendete Werte feststellen:** Codewerte, wirksame Overrides nach Standortwahl, Metadaten und gesicherte Inputs gegeneinander abgleichen. Zwischen vorhandener, aber nicht verwendeter Quelle und tatsächlichem Solverinput unterscheiden.
3. **Jeden Eintrag klassifizieren:** (a) publizierter Originalwert, (b) **eigene Umrechnung**, (c) dokumentiert genehmigte Szenarioannahme/Proxy, (d) ungeprüft. Zu (a) gehört Originalfundstelle, zu (b) Gleichung und Originaleingaben, zu (c) Umfang und Freigabebeleg.
4. **Evidenz prüfen:** Primärquelle tatsächlich einsehen, Werte und Tabellenfelder abgleichen; zugehörige `Q...`-ID aus `Quellen.md` zuweisen oder ergänzen. Prüfe Währung, reale/nominale Preisbasis, Steuern, Annuität, Strom-/Energiebezug, Leistung/Menge, Standort-/Zeitzonenbezug und Bilanzgrenzen.
5. **Zeitsynchronisation kontrollieren:** UTC-Index und Ortszeit, Sommerzeit, Intervallbedeutung, Auflösung und Anzahl der Datenpunkte; Lücken/Duplikate/NaN, negative Marktpreise und geeignete Aggregation. Im aktiven EU-Fall: 2024 = 8.784 Stunden, reale EUR 2023, Finanzierungsproxy aus 2021, getrennte regulatorische Referenz; nicht als ein Datenjahr ausgeben. Namibia-TMY separat behandeln.
6. **Physische und regulatorische Emissionsfaktoren getrennt prüfen:** Nationale statische EEA-Referenz ist keine stündliche Grenzemission; die modellierte eigene Brutto-/Netto-Umrechnung benötigt Eurostat-Eingaben und einen eigenen Rechenbeleg. Nicht betrieblichen mit regulatorischem Faktor vertauschen. Eine Null der regulatorischen Teilrechnung ersetzt keine Produkt-LCA.
7. **Effektive Eingriffe kontrollieren:** OAT nur mit exakt einer deklarierten Veränderung; Originaldaten erhalten. Für die dokumentierte gemeinsame Preisdiagnose additive Verschiebung `p'_t = p_t ± 0,5 · Mittelwert(p)`, **keine** pauschale stündliche Multiplikation. WACC-Faktoren auf alle vorgesehenen Komponenten **nach** der Standortwahl anwenden. Nur prüfen, keine Alternativen unaufgefordert einsetzen.
8. **Befunde priorisieren:** `belegt`, `belegt als eigene Ableitung`, `genehmigter Proxy`, `Beleglücke`, `Widerspruch`, `nicht prüfbar`. Kritische Lücken vor Freigabe der davon abhängigen Aussage melden.
9. **Änderungsstopp:** Keine neue Kostenrate, Lückenfüllung, Wetterersatzreihe, Extrapolation, Korrektur oder Modellannahme ohne **ausdrückliche Zustimmung**. Vor einer zwingenden Annahme konkret fragen: exakter Vorschlag, Grund, Folgen, Alternativen. Bestehende Inputs nicht überschreiben.
10. **Quellen.md pflegen:** Für jede tatsächlich verwendete externe Quelle die konkrete Verwendung und Originalfundstelle eintragen oder aktualisieren; Register und tiefe Provenienzdateien ergänzen einander.

## Ausgabe und Abnahme

Verwende die [Auditmatrix](references/parameter-auditmatrix.md). Pro Befund klare Referenz auf tatsächliche Datei/Spalte/Parameter und Belegstatus. Trenne Datenvalidierung, wissenschaftliche Parametereignung und Rechenmodellvalidierung. Falls der Auftrag nur das Audit umfasst: keine Solverläufe, Datenersetzungen oder methodische Änderungen starten.
