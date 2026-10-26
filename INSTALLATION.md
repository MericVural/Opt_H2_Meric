# Codex-Forschungsskills – Installation und Einsatz

**Paketstand:** 17. Oktober 2026  
**Zweck:** Fünf projektlokale Skills für die H₂-Forschungsarbeit. **Keine Änderung** an Modellgleichungen, Daten, Parametern, Ergebnissen oder vorhandenen Quellenregistern.

## Installation

1. Vorhandene Dateien `AGENTS.md` und `Quellen.md` **im Hauptverzeichnis beibehalten**. Sie werden durch dieses Paket weder ersetzt noch überschrieben.
2. `Codex_Forschungsskills.zip` **in das Hauptverzeichnis** `C:\Forschungsarbeit\Opt_H2_Meric-h2` entpacken (die Ordnerstruktur beibehalten).
3. Danach muss beispielsweise folgende Datei vorhanden sein: `C:\Forschungsarbeit\Opt_H2_Meric-h2\.agents\skills\wissenschaftliche-quellenrecherche\SKILL.md`.
4. Codex im Kontext dieses Repositories verwenden; nötigenfalls eine **neue Codex-Sitzung** öffnen, damit die neu angelegten Skill-Beschreibungen eingelesen werden.
5. Kontrollieren, dass alle fünf Skill-Ordner unter `.agents/skills/` liegen. Die vorhandenen Projektdateien bleiben unberührt.

## Im Paket

| Skill | Für welche Aufgabe? |
|---|---|
| `wissenschaftliche-quellenrecherche` | Originale und alte/neue Quellen erfassen, Fundstellen prüfen, `Quellen.md` pflegen |
| `parameter-und-datenaudit` | Technisch-ökonomische Modellparameter und historische Inputs gegen Originaldaten prüfen |
| `naturwissenschaftliches-versuchsdesign` | Kontrollierte Forschungsfragen, Hypothesen, Basis- und Sensitivitätspläne entwickeln |
| `modellvalidierung-und-reproduzierbarkeit` | Eingaben, Solver, Bilanzen, Prüfberichte, Hashes und Output-Identität untersuchen |
| `wissenschaftliche-interpretation` | Eigene Resultate belegbar interpretieren und korrekt mit Literatur vergleichen |

Jeder Ordner enthält die `SKILL.md` und eine kleine Vorlage unter `references/`. Zusätzlich gibt es keine Programmbibliotheken und keine Installation per Paketmanager.

## Beispielsätze an Codex

- „Prüfe mit **wissenschaftliche-quellenrecherche** rückwirkend alle Quellen aus der EU-Fallstudie und aktualisiere `Quellen.md`. Markiere alles, was im Original noch nicht überprüft werden konnte.“
- „Nutze **parameter-und-datenaudit**, um sämtliche tatsächlich verwendeten PEM-, WACC- und Strompreisparameter einschließlich Quellfundstellen und Umrechnungen zu prüfen.“
- „Entwerfe mit **naturwissenschaftliches-versuchsdesign** einen kontrollierten Vergleich. **Frage mich zuerst**, wenn neue wissenschaftliche Annahmen nötig werden.“
- „Prüfe einen vorhandenen Jahreslauf mit **modellvalidierung-und-reproduzierbarkeit**, ohne das Ergebnisarchiv zu verändern.“
- „Nutze **wissenschaftliche-interpretation** für eine quellenkritische Diskussion validierter Ergebnisse; ändere das Manuskript nur auf ausdrücklichen Auftrag.“

## Wichtige Grenzen

- Ein Skill verleiht **keinen Zugang zu kostenpflichtigen Publikationen oder fehlenden Daten**. Nicht gelesene Originalquellen müssen entsprechend markiert werden.
- Skills sind **Anleitungen**, keine selbsttätig laufende Forschungs- oder Verifikationssoftware. Codex muss die Prüfungen tatsächlich ausführen und dokumentieren.
- Die historische Bestandsaufnahme in `Quellen.md` ist weiterhin **unvollständig**, bis das gesamte lokale Repository samt Fallstudien und Provenienzdateien geprüft wurde.
- Neue naturwissenschaftlich relevante Annahmen brauchen **vor ihrer Verwendung eine ausdrückliche Zustimmung**. Die Zustimmung ist kein externer wissenschaftlicher Beleg.
- `AGENTS.md` bleibt die globale Projektregel; die Skills konkretisieren nur den Ablauf für ihre Aufgabe.
