# Dateien und offene Nachweise im Rechenweg

Stand der GUI-Prüfung: 23.10.2026. Originale Wiederbeschaffung: 22.10.2026.

Die Meldung „Herkunft nicht belegt“ bedeutete häufig, dass der Anzeige die Zuordnungsregel fehlte. Eine vorhandene Datei ist damit nicht verschwunden. Der vollständige erfasste Bestand umfasst 7 Konfigurationen und 87 gespeicherte wissenschaftliche Ergebniswege; Softwarefixtures wurden getrennt behandelt. Von 384 vorher offenen produktiven Datei-/Funktionsbezügen konnten 371 anhand vorhandener Belege zugeordnet werden. Die 13 verbleibenden Bezüge betreffen zwei nicht aufgezeichnete ursprüngliche Rohpfade, zehn fehlende historische Codebezüge und einen vorhandenen 168h-Namibia-Input ohne eigenen Erzeugungsbeleg. Diese Zählung bezieht sich auf den ursprünglichen erfassten Bestand; die später wiedergefundenen Literaturdateien sind zusätzliche Nachweise.

## Was in der GUI verfügbar ist

Unter **Analyse / Quellen → Interaktive wissenschaftliche Pipeline → Der Rechenweg: Datei für Datei** erklärt jeder Schritt seine Eingänge, Skripte und Ausgänge. Vorhandene Daten, Tabellen, Skripte, Kostenarbeitsmappen und Quellenmaterial lassen sich ansehen beziehungsweise herunterladen. Die neue aufklappbare **Dateibestand und offene Herkunftsbelege für diesen Rechenweg** enthält die vollständige Dateiliste der gewählten Ansicht mit absoluten Pfaden und CSV-Download. Mehrfach verwendete Dateien zählen dort einmal; Speicherübergaben sind keine fehlenden Dateien.

Verfügbarkeit, Herkunft, historische Laufverwendung und wissenschaftliche Eignung sind eigenständige Nachweise. Ein vorhandener heutiger Code wird nicht zu einer historischen Codekopie. Ein H₂-Exporterzeugnis kann als solches dokumentiert sein, obwohl kein damaliger Outputhash gespeichert wurde. Aktuelle Bibliotheksdaten sind außerhalb des Projektordners installiert; ihre Paketzugehörigkeit wird geprüft und die ausgewählte Datendatei kann lesend heruntergeladen werden. Damit wird keine damalige Bibliotheksversion belegt.

## Wiedergefundene Literaturdateien

Vier Original-PDFs stehen wieder lokal im [Wiederfundordner](../../../docs/literatur/materialien/pipeline_quellen_wiederfund_20261022/README.md). Jede stimmt bytegenau mit ihrem historischen Quellenhash überein. Brandt-Supplement und IRENA-Anhang werden nur bei passenden Quellenangaben des ausgewählten Falls in die Pipeline eingebunden. Die zwei zusätzlich gesicherten Vergleichsberichte werden nicht zu aktiven Parameterquellen. Ursprünglich fehlende Archivpfade bleiben als historische Belege sichtbar; sie wurden nicht umgeschrieben.

## Tatsächliche Grenzen

- Ursprüngliche Namibia-PVGIS-Wetterrohdatei nicht gefunden: In beiden benannten Repositories, den untersuchten ZIP-Inhalten und der erreichbaren Git-Dateihistorie liegt keine eindeutig gebundene Originalantwort vor. Vorhandene Ertragsprofile ersetzen diese Antwort nicht.
- Für 67 gespeicherte historische Ausführungen fehlt eine archivierte damalige Codefassung. Heutige Skripte sind vorhanden, beweisen aber nicht die damaligen Bytes.
- Der vorhandene kurze Namibia-Input ist an den gespeicherten Lauf gebunden; seine ursprüngliche Teilmengenerzeugung ist nicht belegt.
- Das Original-PDF der Verordnung (EU) 2023/1185 fehlt weiterhin; der dokumentierte Wiederabruf lieferte HTTP 202 mit leerem Inhalt. Abrufbeleg und relevanter Textauszug sind vorhanden und ausdrücklich als solche gekennzeichnet.
- Vollständige empirische Quellenprüfung, GPP-Preisjahresklärung und einzelne ursprüngliche Kostenherleitungen werden durch diese Dateisuche nicht nachträglich bestätigt.

## Ausgeführte Prüfung

114 Softwaretests, 10 reale GUI-Fall-/Grafikprüfungen und 12 Datei-/Schutzdialogprüfungen bestanden. Die Prüfungen decken Huelva, Hamburg mit optimaler Batteriegröße null, Namibia-Sensitivität und historischen Gurobi ab. Reale CSV-/Grafikdownloadbytes und fallabhängige Quellenbindungen wurden geprüft. Künstliche Schutzfixtures sind als solche bezeichnet. Keine wissenschaftliche Optimierung wurde gestartet. 803 geschützte Modell-, Input-, Ergebnis- und Belegdateien sowie vier konkrete Original-Ammoniakdateien blieben hashidentisch. Keine neue Browser-Bildabnahme.

Einzelnachweise: [Herkunftsbilanz](HERKUNFT_NACH_KLASSIFIKATIONSFIX.md), [offene Bezüge mit Pfaden](remaining_unknown_paths.csv), [Tests](pipeline_tests.xml), [GUI-Fälle](ui_cases.json), [Dateidialoge](ui_inspector.json), [Installationsprüfung](installed_verification.json).
