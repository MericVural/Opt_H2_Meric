# Einheitliche Ordnerstruktur des H2-Modells

Stand: 17. Oktober 2026. Maßgeblicher Projektordner:
**C:\Forschungsarbeit\Opt_H2_Meric-h2**.

| Bereich | Zuständigkeit |
|---|---|
| Native `.py` im Hauptordner | Wissenschaftlicher Modellkern, Datenaufbereitung, native Runner, Validierung |
| `gui/` | Benutzeroberfläche, Registry, Adapter, Ergebnisloader, Launcher und explizite GUI-Tests |
| `.venv-gui/` | Lokaler GUI-Interpreter und zusätzliche GUI-Pakete; von Git ausgeschlossen |
| `input_data/` | Modellkonfiguration und dokumentiertes Fallstudiendesign |
| `outputs_h2/` | Freigegebene Stundeninputs, Ergebnisse, Grafiken und nachvollziehbare Verträge |
| `outputs_h2/gui_runs/` | Neue Berechnungsaufträge mit eingefrorenem Plan/Code/Inputs und nativen Exporten |
| `outputs_h2/gui_runtime/` | Aktueller Serverbeleg und Startprotokoll |
| `outputs_h2/gui_validation/` | Historische und aktuelle GUI-Prüfbelege, Sicherungen und Migrationsnachweise |
| `tests/` und `gui/checks/` | Native Tests beziehungsweise explizite Bedienprüfungen im GUI-Interpreter |
| `docs/fallstudien/` | Namibia-/EU-Dokumentation und Abnahmen |
| `manuskript/` | Wissenschaftlicher Manuskriptentwurf |
| `README.md` | Kurzer Einstieg mit Links zur zentralen Dokumentation |
| `docs/` | Projektübersicht, Forschungsplan, Methodik und Ordnerstruktur |
| `docs/gui/` | Aktuelle Bedienung, Technik, Planung und weiterhin relevante Abnahmen |
| `docs/literatur/` | Literaturanalysen und fachliche Detailprüfungen |
| PDF im Hauptordner | Ergänzende historische Fassungen; aktuelle Bedienung steht in `docs/gui/` |

## Was außerhalb bleibt

`C:\Users\meric\anaconda3\envs\h2-model` ist die vorhandene wissenschaftliche
Python-Installation. Sie ist eine bewusst separat installierte Laufzeitumgebung;
die GUI-Migration verändert ihre Pakete nicht.

`C:\Forschungsarbeit\Opt_H2_Meric-main-git` hält die gemeinsame Git-Verwaltung
des Worktrees. Die `.git`-Datei im Modellordner verweist dorthin. Diese notwendige
Git-Struktur wird nicht verschoben oder zusammengeführt.

Der frühere OneDrive-Chat-Arbeitsordner enthält Entwürfe, temporäre Prüfungen und
Hilfsunterlagen. Er ist kein zweites aktives Modellrepository. Die dortigen
Starter wurden durch Weiterleitungen ersetzt. Ihre Originale sind samt Hashes
unter `outputs_h2/gui_validation/unification_20261005/prior_workspace/` gesichert.
Die alte GUI-Venv und alte temporäre Pfade bleiben für historische Belege und
frühere eingefrorene Jobverträge erhalten; neue normale GUI-Aufträge verwenden
die lokale Venv. Das alte `output/` im Modellrepository bleibt ein historischer
Bereich; neue H2-Modellaufträge schreiben unter `outputs_h2/`.

Historische Ergebnispfade und Quellenverträge werden nicht nachträglich
umgeschrieben. Aktuelle Anleitung und Startdatei sind eindeutig hier im Modellordner.

[GUI-Bedienung](gui/GUI_BEDIENUNGSANLEITUNG.md), [technische Einrichtung](gui/GUI_README.md),
[Migrationsnachweis](../outputs_h2/gui_validation/unification_20261005/unification_receipt.json).


## Erklärungskopien nach Pipelineschritt, 23.10.2026

Auf ausdrücklichen Organisationsauftrag enthält **[Pipeline_Dateien](../Pipeline_Dateien/README.md)** zwölf nummerierte Fachordner vom Rohdatenpfad bis zur Diagrammerzeugung. Einstieg: [START_HIER.html](../Pipeline_Dateien/START_HIER.html). Es sind zusätzliche Dateikopien; die bestehenden Rechenpfade und Originaldateien bleiben erhalten.

Wetter, Preise und H₂-Lieferprofil führen zu gemeinsamen Stundeninputs; Technik/Finanzierung und Szenarioregeln ergänzen den Optimierungskern. Gespeicherter Betrieb, Faktorquellen, betriebliche Bewertung, Exporte/Prüfung und Kennzahlen/Diagramme besitzen getrennte Ordner. Gemeinsam verwendete Dateien werden pro Schritt einmal kopiert und behalten alle Fallbindungen. Aktuelle Referenzen, konfigurierte Möglichkeiten und tatsächliche Ausführungen sind unterscheidbar. Die Sammlung umfasst 87 vorhandene wissenschaftliche Ausführungen und 13 bestehende Konfigurationswege einschließlich vorhandener Batterievarianten; keine künstlichen Kombinationen gerechnet.

Die Ordnernummer ist ein Kästchenbezug, kein Nachweis einer neu ausgeführten Berechnung. Die Ablage ist kein separat eingerichteter ausführbarer Modellklon. Original-Ammoniakmaterial und angepasste H₂-Dateien werden über Herkunftskennzeichnung und Originalpfade unterschieden. Fehlende historische Nachweise bleiben offen. Die zusätzliche Dateiablage liegt bewusst außerhalb `outputs_h2`, damit sie nicht als weitere native Ergebnisse entdeckt wird.

[Kopier-/Fallprüfung und Grenzen](../Pipeline_Dateien/PRUEFBERICHT.md). Fachliche Emissionsmethodik und Fortschritt bleiben ausschließlich in `DYNAMISCHE_EMISSIONEN.md`; die neue Ablage enthält dazu nur Originalkopien und Navigation. Keine neue externe Quelle oder wissenschaftliche Annahme, keine Optimierung und keine Änderung von Modellgleichungen oder Laufparametern.

## Physische Pipeline-Schrittordner unter docs, 25.10.2026

[docs/Pipeline](Pipeline/README.md) enthält die acht fachlichen Schritte als Ordner, jetzt jeweils mit echten zusätzlichen Dateikopien und tatsächlichen Skripten. Rohdaten, lesbare CSV-Ansichten, Inputs/Zwischenstände, archivierter Code, heutiger Referenzcode, Ausgaben und technische Nachweise bleiben unterscheidbar. [START_HIER.html](Pipeline/START_HIER.html) führt durch alle Schritte. Die bisherige zwölfteilige Sammlung außerhalb docs bleibt als vorheriger Stand erhalten. Native Modelle und historische Daten wurden weder verschoben noch geändert; die neue Sammlung ist keine zusätzlich lauffähige Modellinstallation. Fachliche Emissionsmethodik ausschließlich in DYNAMISCHE_EMISSIONEN.md. [Kopierprüfung](Pipeline/PRUEFBERICHT.md).
