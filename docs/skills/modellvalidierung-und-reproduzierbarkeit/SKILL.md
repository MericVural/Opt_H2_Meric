---
name: modellvalidierung-und-reproduzierbarkeit
description: Prüft H2-Optimierungsläufe, Solverstatus, stündliche Bilanzen, Quellenhashes, Sensitivitätseingriffe und unabhängige Ergebnisvalidierung; verwenden vor wissenschaftlicher Freigabe, nach Code- oder Dateneingriffen und zur Reproduktion gespeicherter Ergebnisse.
---

# Modellvalidierung und Reproduzierbarkeit

## Auftrag und Grenze

Unterscheide **Softwarekorrektheit**, **numerische Modellzulässigkeit/Optimalität** und **wissenschaftliche Eignung externer Daten/Annahmen**. Eine bestandene Testserie beweist keine empirische Richtigkeit und keine RFNBO-Zertifizierung. `AGENTS.md` und `Quellen.md` sind verbindlich.

## Ablauf

1. **Prüfobjekt identifizieren:** Präzise Ergebnis-/Inputpfade, Forschungsfall, Standort, Szenario, Profil, Kalender, Code-/Solverstand, Run-ID und beauftragten Prüfumfang notieren. Nur den tatsächlich vorhandenen Stand prüfen.
2. **Originale schützen:** Historische Rohdaten, akzeptierte Ergebnisse, Quellenverträge und Prüfberichte nicht überschreiben. Prüfausgaben mit eigenen Pfaden und Bezug auf Original-Hashes ablegen; Änderungen an wissenschaftlichen Parametern nicht in einem Validierungslauf verstecken.
3. **Inputkette nachweisen:** `validated_input.csv`, Datenquelle/Sidecar, `run_metadata.json`, effektive Konfiguration und Hashes vergleichen; Zeitstempel, stündliche Vollständigkeit, Jahr, UTC/Ortsmonat, Sommerzeit, NaN, Duplikate und Einheiten kontrollieren. EU-Volljahr 2024 hat 8.784 Stunden; andere Jahre/Fälle entsprechend ihres **eigenen Vertrags**.
4. **Ergebnisstatus prüfen:** Tatsächlichen Solver (z. B. SciPy/HiGHS) und Rückmeldestatus, Optimalitäts- bzw. Zulässigkeitskriterien und Toleranzen berichten. Gurobi-/HiGHS-Unterschiede und Lizenzgrenzen berücksichtigen; kein nicht gelaufenes Verfahren als Gegenprüfung ausgeben.
5. **Bilanzen aus gespeicherten Daten unabhängig prüfen:** Elektrische Erzeugung/Direktnutzung/Netzbezug und Stromverbrauch; H₂-Produktion vor Verlust, Verdichtung, stündliche Pflichtlieferung und zyklischer Speicher; Komponentenrestriktionen; Jahreskosten, Annualisierung, LCOH und Emissionszuordnung. Hierfür `validate_h2_results.py` und die dazugehörigen Prüfberichte nutzen, soweit verfügbar.
6. **Szenarien richtig validieren:** S0-S3 nur entsprechend ihrer implementierten Bedingungen prüfen. Bei S1 lokale Monatsgruppen, bei S2 eindeutige physische Stunden; RFNBO-externe Voraussetzungen separat. Betriebliche und regulatorische Emissionsfaktoren getrennt halten.
7. **Versuche/Plots binden:** Sensitivitätsvariante gegen **eigene** belegte Basiskonfiguration; genau eine deklarierte Intervention. Für Abbildungen Titel, Einheit, Szenario, Standort, Zeitraum und Grafik-CSV auf exakt dieselben gespeicherten Fälle beziehen. Alternative gleich gute LP-Optima nicht automatisch als Fehler werten.
8. **Quellenprüfung ergänzen:** Fehlender Originalbeleg für externe Eingänge wird trotz bestandenem Solverstatus als **wissenschaftliche Quellenlücke** aufgeführt. Tatsächlich geprüfte Quellen mit Einsatzort in `Quellen.md` pflegen; Hash ist kein Ersatz dafür.
9. **Verantwortungsgrenze:** Kleine gezielte Tests im beauftragten Umfang durchführen. Keine unaufgeforderten neuen Volljahresoptimierungen, Validierungstoleranzänderungen, Modellgleichungsänderungen oder neuen Ersatzannahmen. Wenn zur Prüfung eine **neue** fachliche Annahme unvermeidbar ist, vor Verwendung mit exaktem Vorschlag und Auswirkungen ausdrücklich nach Zustimmung fragen.
10. **Prüfbehauptungen begrenzen:** Nur tatsächlich ausgeführte Befehle, getestete Fälle, Versionen und Prüfzähler berichten. Bestehende historische Abnahmezahlen nicht auf neue Dateien oder Codeversionen übertragen.

## Ausgabe und Abnahme

Benutze das [dreistufige Prüfprotokoll](references/validierungsprotokoll.md): Jede Prüfung mit belegtem Laufstatus; Fehlschläge und fehlende Prüfungen getrennt aufführen. Kein pauschales `wissenschaftlich validiert` ohne Quelleneignungsprüfung. Keine Vollständigkeit vortäuschen, wenn Daten, Code oder Originalfälle fehlen.
