---
name: wissenschaftliche-interpretation
description: Interpretiert validierte H2-Modellresultate, vergleicht sie quellenkritisch mit Originalstudien und schreibt belegte Ergebnisdiskussionen; verwenden für Ergebnistext, Literaturvergleich, Abbildungen, Manuskript und wissenschaftliche Schlussfolgerungen.
---

# Wissenschaftliche Interpretation und Diskussion

## Auftrag und Grenze

Formuliere **nur durch Daten, Modell und tatsächlich geprüfte Literatur gedeckte** Aussagen. Mache transparent, was eigener Befund, externe Evidenz, Annahme oder Interpretation ist. `AGENTS.md` und `Quellen.md` bilden den verpflichtenden Rahmen. Bearbeite das derzeit zurückgestellte Manuskript nur bei ausdrücklichem Auftrag.

## Ablauf

1. **Aussagegegenstand festlegen:** Konkreten wissenschaftlichen Vergleich, Szenarien, Standorte, Jahre, Lieferprofile, Mengen, Ergebnisgrößen und gewünschte Textgattung festhalten.
2. **Gesicherte Ergebnisse lesen:** Originaltabellen (`summary.csv`, `scenario_comparison.csv`, Sensitivitätstabellen, Stundenexporte), Run-Metadaten, Prüfberichte und die aktuelle Fachmethodik, soweit vorhanden. Eine bloße GUI-Grafik ohne exakten nativen Fallbezug reicht nicht.
3. **Fakten sortieren:** Externer Literatur-/Datenbefund; eigene Modellannahme oder genehmigter Proxy; eigenes berechnetes Ergebnis; Interpretation/Hypothese. Eigenes Ergebnis an Datei/Fall/Definition binden, externen Befund an Originalquelle und exakte Fundstelle.
4. **Vergleichbarkeit prüfen:** Funktionelle Einheit, Druck/Lieferpunkt, technologischer Umfang, Preisjahr, Finanzierung, Annuität, Wasser-/Stromkosten, Kalender, Region, Emissionsgrenze, Nachfrageprofil, Prognose vs. historischer Wert, Modelltyp. Nicht auf Basis bloß ähnlicher LCOH-Zahlen Gleichwertigkeit behaupten.
5. **Ergebnis präzise berichten:** Werte mit Einheit und sinnvoller Genauigkeit; bei Differenzen Basisfall, Zähler/Nenner, absolute und relative Änderungen unterscheiden. Kausale Formulierungen nur bei tatsächlich kontrolliertem Design; standortübergreifende Gesamtunterschiede sind ohne weitere Kontrolle keine isolierten Standortkausaleffekte.
6. **Literatur kritisch einordnen:** Originalstudie gezielt lesen oder nicht verifizierten Status nennen. „Konsistent mit“ nur bei tatsächlicher Vergleichbarkeit; divergierende Befunde nicht verstecken. Für jede verwendete Quelle in `Quellen.md` präzisen Zweck und Einsatzort ergänzen.
7. **Modellgrenzen ausdrücken:** Perfekte Voraussicht; konstante PEM-spezifische Energie; fehlende Fixkosten/Größeneffekte; nationale statische Emissionsreferenz statt stündlicher Grenzemissionsdaten; OAT ohne Wahrscheinlichkeitsbänder; historisches EU-2024 vs. Namibia-TMY; ggf. alternative gleichwertige LP-Optima.
8. **Regulatorische Grenzen einhalten:** S1/S2 modellieren definierte Korrelationsbedingungen, kein vollständiges RFNBO-Gutachten. Regulatorische Null der elektrischen Teilbilanz ist keine physische Emissionsfreiheit. LCOH-Kostenoptimum zeigt nicht automatisch Investitionsrentabilität oder Wirtschaftlichkeit eines realen Projekts.
9. **Keine neue Annahme ohne Erlaubnis:** Wenn eine Erklärung nur mit unbelegter zusätzlicher Markt-, Technik- oder Vertragsannahme möglich ist, sie als offene Hypothese ohne behauptetes Faktum formulieren oder **vor Verwendung als Untersuchungsannahme** die ausdrückliche Zustimmung des Nutzers einholen. Keine vermutete Erklärungsvariable still als Ursache setzen.
10. **Audit vor Ausgabe:** Prüfe für jede wesentliche Aussage Fallreferenz, Datenwert, zitierte Originalfundstelle, Zugehörigkeit in `Quellen.md`, Vergleichbarkeit, Unsicherheit und angemessene Wortwahl.

## Ausgabe und Abnahme

Nutze die [Aussage-Beleg-Matrix](references/aussagenmatrix.md) und gliedere den wissenschaftlichen Text bei Bedarf als `Befund → Ergebnisnachweis → Literaturvergleich → Interpretation → Limitation`. Fehlende Quellen offen melden und Aussagen entsprechend zurückstufen. Keine nicht durchgeführte Validierung nachträglich behaupten.
