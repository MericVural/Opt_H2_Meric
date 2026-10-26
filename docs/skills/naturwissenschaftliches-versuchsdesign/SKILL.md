---
name: naturwissenschaftliches-versuchsdesign
description: Entwickelt prüfbare Forschungsfragen, Hypothesen und kontrollierte Szenarien- oder Sensitivitätspläne für das H2-Modell; verwenden vor neuen Untersuchungen zu RED-III-Stromregeln, H2-Nachfrage, Standort, Preis, WACC und technischen Parametern.
---

# Naturwissenschaftliches Versuchsdesign

## Auftrag und Grenze

Entwirf einen **prüfbaren, reproduzierbaren Versuch**, ohne unbemerkt zusätzliche Annahmen oder neue Modellregeln einzuführen. Die Quelle einer Methode ist von der Entscheidung zu unterscheiden, sie im konkreten Fall einzusetzen. `AGENTS.md` und das zentrale `Quellen.md` gelten immer.

## Ablauf

1. **Auftrag und Erkenntnisziel lesen:** Forschungsfrage und Reichweite aus `FORSCHUNGSARBEITSPLAN.md`, Modellgrenzen aus `MODELL_UND_METHODIK.md`, den dokumentierten Versuchsstand und vorhandene Resultate/Fallstudien prüfen.
2. **Prüfbare Frage formulieren:** Was wird verändert, was gemessen, unter welchen Bedingungen? Wo sinnvoll, eine gerichtete/ungerichtete **vorab** formulierte Hypothese angeben. Nach Sichtung existierender Ergebnisse abgeleitete Hypothesen als **explorativ/post hoc** kennzeichnen.
3. **Versuchsidentität schriftlich fixieren:** Systemgrenze, Funktionseinheit (1 kg H₂ am Ausgang des 300-bar-Speichers), Standort, historischer Kalender, Datenquellen, H₂-Menge und -Lieferprofil, Szenario, Solver, Version, Basisfall, feste Parameter, abhängige Kennzahlen und berechnete Fallzahl.
4. **Designart benennen und begründen:** S0/S1/S2-Regelvergleich, D0/D1/D2-Profilvergleich bei gleicher Jahresmenge, OAT-Sensitivität, Nachfragemengenvariation oder explizit genehmigter kombinierter Versuch. Gruppen-/Profilkombination nicht fälschlich als vollfaktorielles Parameterversuchsdesign bezeichnen.
5. **Kontrolle von Einflussgrößen:** Genau deklarieren, welche Variablen geändert und welche konstant gehalten werden. Innerhalb von S0/S1/S2 nach Möglichkeit identische exogene Inputs; bei Standortvergleich tatsächliche Standortunterschiede offenlegen. EU 2024 und Namibia TMY nicht als identisch kontrollierte Datenbasis ausgeben.
6. **Messgrößen und Auswertung vorab definieren:** z. B. LCOH, absolute Jahreskosten, PV/Wind/PEM/Kompressor/Speicher, Netzbezug und getrennte Emissionen. Richtige Einheiten, Nenner, Bilanzgrenzen und Vergleichsbasen. Regulatorische elektrische Teilbewertung nicht als RFNBO-Zertifizierung interpretieren.
7. **Modellstruktur als Grenze prüfen:** Homogenes LP ohne Fixkosten oder diskrete Module kann bei proportional skalierter Nachfrage lineare Jahreskosten und konstante LCOH erzwingen. Diese Strukturwirkung ist keine empirische Skalengesetzmäßigkeit. Perfekte Voraussicht, konstante PEM-Effizienz und weitere bekannte Vereinfachungen nennen.
8. **Abnahmekriterien vor Ergebnissicht festlegen:** Datendeckung, Inputidentität, dokumentierte Intervention, Solverstatus, Bilanzen, H₂-Lieferung, unabhängige Prüfung, Abbildung-/Exportbindung; keine erfundenen Konfidenzintervalle oder Signifikanztests für deterministische Läufe.
9. **Quellenarbeit durchführen:** Methodenherkunft und externe Parameter mit verifizierbaren Fundstellen aus `Quellen.md` verknüpfen und neue verwendete Quellen eintragen.
10. **Genehmigungsgrenze:** Ist ein zusätzlicher Wertebereich, Stützpunkt, hypothetischer Nachfrageverlauf, Bilanzrand, Proxy, Betriebsparameter, statistisches Unsicherheitsmodell oder eine neue Restriktion nötig, **vor dem Entwurf als verbindlich geltender Eingabe** ausdrücklich Nutzerzustimmung einholen. Den vorgeschlagenen Wert/Regel, fehlende Beleglage, Folgen und Alternativen nennen. Ohne Freigabe nur einen gekennzeichneten Entwurf ohne davon abhängige Berechnung liefern.
11. **Kein automatischer Lauf:** Das Dokumentieren des Versuchsplans startet keine Volljahresoptimierung und ändert keinen vorhandenen Forschungsstand. Rechenstart und Implementierung nur im beauftragten Umfang.

## Ausgabe und Abnahme

Lieferung als ausgefüllter [Versuchsvertrag](references/versuchsvertrag.md) mit Bezugsfall, Konstanten, Intervention, Ergebnissen, Fallzahl, Quellen und Prüfstrategie. Offene Entscheidungen vorab kennzeichnen. Bestehende, zuvor genehmigte Annahmen nur in exakt passendem Kontext wiederverwenden.
