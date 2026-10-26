---
name: wissenschaftliche-quellenrecherche
description: Recherchiert und überprüft wissenschaftliche Originalstudien, EU-Rechtsquellen und Primärdatensätze für die H2-Forschungsarbeit; verwendet bei Literaturrecherche, Quellenlücken, neuen Fachbehauptungen, rückwirkendem Quellenabgleich und Pflege von Quellen.md.
---

# Wissenschaftliche Quellenrecherche und Quellenregister

## Auftrag und Grenze

Ermittle **nachprüfbare Originalbelege** für konkrete Aussagen, Daten, Methoden und rechtliche Anforderungen des H₂-Forschungsprojekts. Erstelle keine Scheinbelege. Die Regeln in `AGENTS.md`, insbesondere zu `Quellen.md` und zu neuen Annahmen, gelten uneingeschränkt. Ein Quellenfund beweist noch nicht seine Eignung.

## Wann diesen Skill anwenden

- Für Literaturrecherche, Stand der Forschung, Belege zu technischen oder wirtschaftlichen Aussagen.
- Für historische Quelleninventur und das Zusammenführen von Quellen aus Fallstudien, Code, Provenienzdateien, Abbildungen und Manuskript.
- Wenn DOI, genaue Fundstelle, Veröffentlichungsjahr, Datenherkunft oder Rechtsstand fehlen bzw. widersprüchlich sind.
- Bei künftiger Verwendung **jeder** bisher nicht im Register erfassten externen Quelle.

## Ablauf

1. **Recherchefrage präzisieren:** Notiere die zu belegende konkrete Aussage bzw. die Datenvariable, Einheit, Technologie, Systemgrenze, Jahr und Raumbezug. Keine unspezifische „Quellenliste“ als Ersatz für Einzelnachweise.
2. **Projektbestand lesen:** `AGENTS.md`, `Quellen.md`, `FORSCHUNGSARBEITSPLAN.md`, `MODELL_UND_METHODIK.md` und betroffene Fallstudien, Konfigurationen und Quellenverträge prüfen. Existiert das Material nicht, die Lücke nennen.
3. **Originalquellen suchen:** Für EU-Recht amtliche EUR-Lex-Fassung; für Statistik/Energie/Wetter den zuständigen Datenanbieter; für technische Annahmen relevante Originalstudien bzw. Primärberichte. Review-Artikel als Einordnung, nicht stillschweigend als Primärnachweis. Recherchemethode und Suchbegriffe dokumentieren, soweit für den Auftrag relevant.
4. **Die Quelle selbst prüfen:** Volltext, offizielle Datentabelle oder überprüfbares Originaldokument öffnen. Titel, Autoren/Institution, Publikationsjahr, Version, DOI/URL und **exakte Fundstelle** abgleichen. Bei gesperrtem Volltext nur das tatsächlich Lesbare auswerten; `Originalprüfung offen` melden.
5. **Eignung kontrollieren:** Stützt die Fundstelle genau diese Aussage oder Zahl? Prüfe Technologie, Definition, Anlagengrenze, Währung und Geldbasis, Bezugsjahr, Land/Region, Einheit, Erhebungs-/Modellmethode und Unsicherheit. Für Recht: Rechtsstand, Artikel, Absatz, geltende und historische Fassungen getrennt angeben.
6. **Verwendung und Provenienz verknüpfen:** Für **jede verwendete** Quelle im selben Arbeitsschritt `Quellen.md` aktualisieren: bestehende `Q...`-ID wiederverwenden oder nächste freie ID vergeben; nie doppeln oder alte IDs umnummerieren. In **einem verständlichen Satz** beschreiben, wofür die Quelle genutzt wird und **wo konkret** (Datei, Abschnitt, Parameter, Datensatz, Modellfall oder Abbildung). Genaue Belegstelle und Prüfstatus angeben. Bei Zeitreihen technische Originalmetadaten und Hash referenzieren.
7. **Rückwirkend abgleichen:** Bei Bestandsprüfungen `fallstudien/`, `manuskript/`, `input_data/`, `outputs_h2/`, Literaturvergleiche, CSV/JSON-Sidecars und Zitate systematisch durchsuchen. Eine Quelle, die in Projektunterlagen nur genannt ist, bleibt `nur projektintern belegt` bis zur echten Originalprüfung. „Vollständig“ erst bei dokumentiert abgeschlossenem Inventur-Scope melden.
8. **Lücken behandeln:** Fehlende Quelle als `BELEG FEHLT`, nicht zugängliches Original als `QUELLE NICHT VERIFIZIERT` ausweisen. Keine Werte interpolieren, schätzen, durch beliebige Quellen substituieren oder aus Sekundärtexten still übernehmen. Wenn eine **neue** Annahme unvermeidbar wird, Nutzer **vorher ausdrücklich fragen**, einschließlich Wert/Definition, Grund, Konsequenzen und Alternativen.

## Ausgabe und Abnahme

- Kurze Tabelle `Aussage/Wert | Quelle + exakte Fundstelle | Wo verwendet | Eignung | Prüfstatus | Q-ID`.
- Dokumentieren, welche Registerzeilen neu oder geändert sind und welche Originale tatsächlich geöffnet wurden.
- Nicht verifizierte, widersprechende oder unbelegte Einträge separat benennen; keine „Quellen geprüft“-Pauschalfreigabe.
- Bestehende Daten oder wissenschaftliche Parameter **nicht** im Zuge der Recherche still ändern.

Für die genaue Erfassung siehe [Erfassungscheckliste](references/quellenpruefung-checkliste.md).
