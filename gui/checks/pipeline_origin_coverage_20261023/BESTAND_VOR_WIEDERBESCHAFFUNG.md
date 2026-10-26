# Herkunftsbestand vor der Quellenwiederbeschaffung am 22.10.2026

Der gespeicherte Bestandslauf umfasst **7 registrierte Konfigurationen und alle 87 auswählbaren realen wissenschaftlichen Ausführungen**. Es wurden keine Modell- oder Solverläufe gestartet, keine Ergebnisdateien geändert und keine Diagramme gerendert. Die Builder lieferten **0 Fehler**.

Erfasst sind **730 Artefaktsignaturen**, davon **566 mit Herkunftsanzeige**. Eine Signatur unterscheidet auch Funktion, gebundene Version und Hash; diese Zahlen sind keine Anzahl verschiedener physischer Dateien. Die sichtbaren Signaturen verweisen auf **519 konkrete Pfade**. Ein einzelnes nur im Arbeitsspeicher vorhandenes Artefakt hat gemäß GUI keine Dateiherkunftsanzeige und ist ausgeschlossen.

Im zuerst importierten Klassifikator waren **398 sichtbare Signaturen als Herkunft offen** markiert:

| Tatsächlicher Zustand | Signaturen | Bedeutung |
|---|---:|---|
| Datei im H₂-Repository vorhanden | 372 | Bisherige Herkunftsregel oder dokumentierte Erzeugungszuordnung fehlt. Das ist kein fehlender Dateifund. |
| Staged GUI-Referenz außerhalb des Repositorys | 14 | Temporäre Laufzeitpfade der Darstellungsprüfung; separat in `staging_ui_references.csv`, nicht zur Produktionslücke zählen. |
| Historischer Quellcode nicht archiviert | 10 | Gebundene Funktions-/Dateisignaturen ohne gespeicherte historische Codefassung; betrifft insgesamt 67 historische Ausführungen. |
| Kein ursprünglicher Dateipfad aufgezeichnet | 2 | Namibia-Rohwetter und ursprüngliche EU-Regulatorik-Rohdateizuordnung. |

Damit verbleiben im Baselinestand **384 offene Produktionssignaturen** einschließlich historischer Lücken. **Kein in dieser Ansicht konkret angegebener Dateipfad war physisch fehlend.** Diese Prüfung deckt die tatsächlich angebotenen Artefakte ab; sie erklärt nicht jeden irgendwo in alten Berichten erwähnten Quellenpfad als verfügbar.

Die grauen Signaturen nach Dateityp: 309 CSV, 74 Python-Funktionen/-Dateien (einschließlich der 14 staged GUI-Referenzen), 13 JSON-Verträge/-Parameterdateien und 2 Einträge ohne Rohpfad. Viele CSVs sind vorhandene Modelleingaben oder Ergebnisse wie `validated_input.csv`, `hourly_operation.csv`, `summary.csv` und Sensitivitätsdateien. Die frühere Anzeige unterschied fehlende Herkunftszuordnung unzureichend von fehlenden Dateien. Diese Bestandsaufnahme erfindet daraus keine Originalquelle.

## Konkrete Quellensuche

Es wurden ausschließlich beide ausdrücklich benannten Projekt-Repositories mit ihren vorhandenen Projektarchiven geprüft: 5.633 physische Dateien im begrenzten Suchbestand, 9 ZIP-Inhaltsverzeichnisse sowie 741 CSV-Kopfzeilen. Keine Archive wurden wiederhergestellt und keine Binärdaten deserialisiert. Die ergänzende Suche fand **keine archivierte Namibia-PVGIS-Rohantwort**. Der vorhandene Namibia-Input und sein Sidecar dokumentieren TMY und die technische Jahresindexierung; eine Rohantwort wird vom aktuellen Einzelfall-Aufbereitungsskript nicht gespeichert. Das ist kein Nachweis, dass außerhalb der geprüften Projektbestände niemals eine Antwortdatei existierte.

Die drei zunächst vermuteten Original-PDFs `EU2023_1185_original_2023.pdf`, `IRENA_WACC_appendix_2023_real2021.pdf` und `Brandt2024_supplement.pdf` waren an ihren historischen Pfaden **nicht vorhanden**. Receipt-Dateien und extrahierte Texte sind vorhanden, ersetzen aber keine lesbaren PDF-Bytes. Die Hashsuche in beiden Projektbeständen und ihren ZIP-Verzeichnissen fand keine Kopie dieser drei PDFs. Eine frühere Meldung aus einem Receipt-Pfad wurde deshalb ausdrücklich korrigiert.

Für die EU-Regulatorik existiert ein konkreter nachträglicher interner Beleg: `PARAMETERKONSISTENZ_2024_BELEGE.json` ordnet Deutschland 99,3 und Spanien 54,1 g CO₂e/MJ dem Anhang Teil C Tabelle A zu (historisch dokumentierte PDF-Seiten 13–14; Faktorenjahr 2020), mit eigener Umrechnung ×3,6 auf 357,48 und 194,76 kg CO₂e/MWh. Der vorhandene extrahierte Text enthält Tabelle A bei `PDF PAGE 13`. Das Original-PDF war im Baselinebestand nicht verfügbar; keine aktuelle visuelle Originalprüfung wird behauptet. Namibia verwendet einen anderen in seinem Länderfaktorenvertrag dokumentierten Pfad; dieser wird nicht mit den EU-Faktoren vermischt.

## Getrennter Nachtrag zur Wiederbeschaffung

Der Parent hat anschließend vier Original-PDFs in einen **neuen staged Dokumentationsordner** beschafft: Brandt-Supplement, IRENA-Finanzierungsanhang, IRENA-Erzeugungskostenbericht und EurObservER-Bericht. Eine unabhängige gezielte Dateiprüfung bestätigt für **4 von 5** Kandidaten vorhandene Bytes und Übereinstimmung mit dem jeweils historisch gespeicherten SHA-256. Die EU-Verordnung 2023/1185 bleibt in diesem Wiederbeschaffungsstand ohne passende PDF-Bytes (HTTP 202, leere HTML-Antwort). `recovery_addendum.json` enthält die konkreten Dateien und Hashes. Diese neuen Kopien ändern weder historische Pfade noch den obigen Baselinebestand und beweisen keinen damaligen Dateigebrauch.

## Versionsbindung und maschinenlesbare Belege

Importierter Baseline-Klassifikator: `983e493023f2191dcc4075896e06445776f87490b690c6f90bcd9952462c35f6`. Während des langen Bestandslaufs änderte sich nur die Datei auf der Festplatte; ihr Endhash `bd6dfdc988cdf0e1dd37f8b045410ff5e465c2e98497f26e5ca934a3eaefc75b` wurde **nicht erneut importiert** und beeinflusst keine Baseline-Klassifikation. Ein separater späterer Klassifikationslauf darf ausschließlich die gespeicherten 730 Artefakte neu zuordnen und muss seinen eigenen Hash ausweisen.

- `displayed_origin_inventory.json`: vollständige erfasste Artefakte, Bindungen, Fälle und Auftreten.
- `unknown_paths.csv`: alle 398 offenen Baselinesignaturen mit Grund und Fallzahl.
- `staging_ui_references.csv`: 14 separat behandelte UI-Prüfpfade.
- `source_candidate_search.json`, `weather_raw_schema_search.json`, `missing_primary_pdf_hash_search.json`: begrenzte lokale Suchbelege.
- `recovery_addendum.json`: nachträglich vorhandene Original-PDFs, getrennt vom Baselineinventar.

Grenze: Eine Herkunftsklasse oder Hashgleichheit belegt keine empirische Modelleignung, keine historische Ausführung und keinen vollständigen Zertifizierungsnachweis. Fehlende historische Codefassungen und nicht aufgezeichnete Rohpfade werden nicht rekonstruiert.
