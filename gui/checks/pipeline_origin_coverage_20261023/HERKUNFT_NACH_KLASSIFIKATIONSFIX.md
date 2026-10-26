# Finale separate Herkunftszuordnung des gespeicherten Bestands

Der finale Klassifikator wurde ohne erneuten Pipelineaufbau auf dieselben **730 Artefaktsignaturen** angewandt. Grundlage bleiben 7 Konfigurationen und 87 reale wissenschaftliche Ausführungen. Keine Solver-, Netzwerk- oder Builderaufrufe.

Von den 566 sichtbaren Signaturen sind 14 staged UI-Laufzeitreferenzen separat behandelt. Für die verbleibenden **552 Produktionssignaturen** sinkt die offene Herkunftszuordnung von **384 auf 13**. **371** zuvor graue Signaturen erhalten nun eine konkret belegte Herkunftszuordnung; **0** zuvor zugeordnete Signaturen bleiben nach strengerer Quellenbindungsprüfung wieder offen.

Der vorher abgeschlossene Zwischenstand mit 37 offenen Produktionssignaturen und Klassifikator `6b5ca437…b830` bleibt einschließlich der damaligen Codefassung und Dateihashes unverändert unter `intermediate_6b5ca437d125/` erhalten. Dieser finale Bericht überschreibt keine Baseline- oder Zwischenstandsbelege.

Die weiterhin offenen Produktionssignaturen:

- Ursprünglicher Rohdateipfad nicht aufgezeichnet: **2 Signaturen**.
- Historische Codefassung nicht archiviert: **10 Signaturen**.
- Datei vorhanden, konkrete Herkunftszuordnung weiterhin offen: **1 Signaturen**.

Technische Klassifikationsgründe: `no_file_path` (12); `no_specific_origin_evidence` (1).

Die einzige weiterhin offene **vorhandene Datei** ist `outputs_h2/step7_namibia_reference/input/h2_namibia_168.csv`. Der gespeicherte Lauf bindet seine tatsächlichen Inputbytes per Hash; eine konkrete belegte historische Erzeugungskette dieser 168-Stunden-Datei fehlt. Der heutige Aufbereitungscode ersetzt diesen historischen Nachweis nicht.

`remaining_unknown_paths.csv` nennt jede offene Signatur samt Pfad, Funktion, Grund und betroffenen Fällen. `reclassification_summary.csv` bietet die Gesamtzahlen als Tabelle. `reclassification_changes.csv` enthält die geänderten Herkunftsklassen. Der vollständige Vergleich mit den ursprünglichen Bindungen steht in `reclassified_origin_inventory.json`.

**Unverändert:** Für 67 historische Ausführungen fehlt eine archivierte Codefassung. Historische Rohpfade werden nicht ergänzt oder rekonstruiert. Im erfassten konkreten Dateibestand bleibt kein als fehlend erkannter Pfad; nicht aufgezeichnete Rohpfade und fehlende historische Codefassungen bleiben hiervon getrennt. Vier später wiederbeschaffte PDFs stehen ausschließlich im getrennten `recovery_addendum.json` und werden nicht nachträglich zu einem historischen Input erklärt.

Baseline-Klassifikator tatsächlich importiert: `983e493023f2191dcc4075896e06445776f87490b690c6f90bcd9952462c35f6`. Sein später auf der Festplatte beobachteter Hash `bd6dfdc988cdf0e1dd37f8b045410ff5e465c2e98497f26e5ca934a3eaefc75b` war nicht importiert. Finaler, in diesem separaten Prozess importierter und am Ende unveränderter Klassifikator: `247637b38f9da509f6e47c4f86c949762ae07fb84fcb0ef0a8c6502e202109aa`. Baselineinventar SHA-256: `344e2284b8f02d64fa94adb86613fcef23828116c4dcba42f0fcefb5249f7c2a`.

Die Prüfung belegt eine technische Herkunftszuordnung, keine empirische Validität der Modelle, keine vollständige historische Ausführungskette und keine Zertifizierung.
