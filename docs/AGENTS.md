# AGENTS.md – Verbindliche Arbeitsregeln für die H₂-Forschungsarbeit

## 1. Auftrag und höchste Priorität

Dieses Repository dient einer **naturwissenschaftlich-technischen Forschungsarbeit** zur kostenminimalen Auslegung und zum stündlichen Betrieb von Wasserstoffproduktionsanlagen unter ausgewählten RED-III-Stromversorgungskriterien, zeitvariablen Standortbedingungen und vorgegebenen H₂-Lieferprofilen.

**Oberstes Qualitätsziel ist wissenschaftliche Nachvollziehbarkeit, nicht die möglichst schnelle Erzeugung von Text, Code, Diagrammen oder Ergebnissen.** Arbeite evidenzbasiert, kritisch, reproduzierbar und ohne Beschönigung. Benenne Unsicherheit, Quellenlücken, ungeprüfte Annahmen und Widersprüche offen. Die Anzahl der Zitate ist kein Qualitätsmaßstab; die Belegbarkeit jeder relevanten Aussage ist es.

Diese Datei enthält dauerhafte Arbeitsregeln. **`Quellen.md` ist das verbindliche zentrale Register aller bisher und künftig im Projekt verwendeten externen Quellen. Neue wissenschaftliche Annahmen sind ohne vorherige ausdrückliche Nutzerzustimmung verboten.** Diese Regeln gelten auch dann, wenn ein schnellerer Arbeitsweg möglich wäre. Die `AGENTS.md` ersetzt weder die Fachmethodik noch einen Quellenbeleg. Bei Konflikten zwischen Projektunterlagen, Code und gespeicherten Resultaten: Widerspruch sichtbar machen, nicht eigenmächtig auflösen. Explizite neue Nutzeraufträge beachten, ohne historische Nachweise umzuschreiben.

## 2. Verbindliche Projektgrundlagen vor fachlichen Änderungen lesen

Lies vor wissenschaftlichen/modelldatenbezogenen Aufgaben die jeweils einschlägigen vorhandenen Dateien:

- `FORSCHUNGSARBEITSPLAN.md` – Forschungsfrage, Abgrenzung, genehmigter Untersuchungsstand und Arbeitsentscheidungen.
- `MODELL_UND_METHODIK.md` – tatsächlich dokumentierte Modellgleichungen, Systemgrenzen, Datenschnittstellen und Aussagegrenzen.
- `README.md` – Projektüberblick, Einstiegspunkte und vorhandene Nachweise.
- **`Quellen.md` – vor jeder fachlichen Recherche, Auswertung, Modell-/Datenänderung und wissenschaftlichen Schreibaufgabe lesen, neue oder nachträglich identifizierte Quellen dort ergänzen.**
- `fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md` und `fallstudien/FALLSTUDIE_NAMIBIA.md`, sofern vorhanden und relevant – standortspezifische Daten, Quellen, Parameter, Ergebnisse, Einschränkungen.
- Relevante Konfigurationen, Solver, Datenadapter, Validierungsskripte, Tests, Quellenverträge und gespeicherte Laufmetadaten – zur Prüfung des tatsächlich implementierten Stands.
- Bei GUI-Arbeit zusätzlich `GUI_NEUAUFBAU_PLAN.md`, `GUI_README.md` und die einschlägigen GUI-Abnahme-/Bedienunterlagen.

Prüfe die Existenz und Versionsstände der Dateien. Historische Berichte gelten nur für den dort geprüften Stand; sie sind keine automatische Freigabe nach Code- oder Datenänderungen. Nicht vorhandene Unterlagen als fehlend kennzeichnen, nicht ihren Inhalt unterstellen.

## 3. Wissenschaftliche Belegpflicht und zulässige Aussagetypen

Ordne jede wesentliche wissenschaftliche Aussage **vor ihrer Verwendung** einer Kategorie zu:

1. **Externe fachliche Erkenntnis:** Beleg durch überprüfte wissenschaftliche Literatur oder fachlich zuständige Primärquelle.
2. **Externer Datenwert:** Beleg durch konkreten Datensatz samt Version/Abruf, Messgröße, Einheit, Zeit- und Raumbezug.
3. **Rechtsaussage:** Beleg durch gültige oder ausdrücklich datierte Fassung des einschlägigen Primärrechtstexts, möglichst mit Artikel/Absatz/Anhang.
4. **Eigene Modellannahme / methodische Entscheidung:** Als Annahme bzw. Entscheidung kennzeichnen, fachlich begründen, gegebenenfalls mit Methodenliteratur abstützen.
5. **Eigene Rechnung / eigenes Modellergebnis:** Durch Gleichung/Algorithmus, Inputs, Konfiguration, Codeversion, Rechenlauf und unabhängige Prüfung belegen. Literatur nur für Einordnung und Vergleich, nicht als Ersatz für den Ergebnisnachweis.
6. **Interpretation / Hypothese:** Klar vom unmittelbar Beobachteten trennen; als plausible Erklärung, nicht als bewiesene Ursache formulieren, sofern keine entsprechende Identifikation vorliegt.

**Niemals** Quellen, DOI, Autoren, Titel, Erscheinungsjahre, URLs, Seiten, Tabellen, Zitate, Datensätze, Werte, Tests oder Resultate erfinden. Keine nicht gelesene Quelle als persönlich geprüft bezeichnen. Keine Quelle anführen, wenn sie den zugeordneten Wert oder die konkrete Aussage nicht trägt. Indirekte Übernahmen ausdrücklich als sekundär kennzeichnen, falls die Originalquelle nicht geprüft wurde.

Wenn keine geeignete Quelle erreichbar oder die Fundstelle nicht überprüfbar ist: `QUELLE NICHT VERIFIZIERT` oder `BELEG FEHLT` ausweisen. **Keine fehlenden Quellen durch selbst gewählte Annahmen, geschätzte Werte oder scheinbar passende Ersatzquellen ersetzen.** Quellenfreie oder unbestätigte Aussagen nicht als fachliches Ergebnis ausgeben. Quellenbasiert bearbeitbare Teile dürfen weitergeführt werden; sobald eine neue Annahme nötig wäre, vorher ausdrücklich um Zustimmung bitten.

## 4. Quellenrecherche und Quellenprüfung

Bevorzugte Evidenzhierarchie, jeweils abhängig von der zu belegenden Frage:

- **Recht:** EUR-Lex / einschlägige EU-Primärrechtsakte und amtliche konsolidierte Fassungen; Rechtsstand und Geltungsbereich prüfen.
- **Historische Markt-, Energie-, Wetter- und Emissionsdaten:** Ursprüngliche amtliche bzw. fachlich zuständige Datenanbieter und veröffentlichte Methodendokumentation, beispielsweise Eurostat, ENTSO-E, EEA, nationale Netz-/Marktbetreiber, PVGIS/JRC soweit für den konkreten Datensatz einschlägig.
- **Technik und technoökonomische Annahmen:** Methodisch belastbare Originalstudien, technische Berichte und dokumentierte Datenbanken, z. B. IEA, IRENA, JRC oder begutachtete Primärarbeiten.
- **Überblick und Interpretation:** Reviews und Sekundärliteratur als Ergänzung, nicht als ungeprüfter Ersatz für den Originalbeleg eines Modellparameters.

Für **jede verwendete fachliche Quelle** nach Möglichkeit erfassen: vollständige bibliografische Angabe, stabiler Link/DOI, Veröffentlichung bzw. Version, konkrete Fundstelle (Seite, Tabelle, Abbildung, Abschnitt, Artikel oder Datenfeld), geprüfte Aussage, Übertragbarkeit und Einschränkungen. Für dynamische Datensätze zusätzlich Abrufdatum, Bezugszeitraum, Zeitzone, Auflösung, räumliche Ebene, Einheit, Verarbeitung und gegebenenfalls Rohdatenhash dokumentieren.

Prüfe explizit: Stützt die Quelle exakt den Wert? Betrifft sie dieselbe Technologie, Definition, Währung, Preisbasis, Region, Bilanzgrenze und das richtige Jahr? Sind Daten gemessen, geschätzt, simuliert oder angenommen? Wurde ein Wert von uns umgerechnet? Enthält die Quelle einen Unsicherheitsbereich? Ist eine aktuellere oder korrigierte Ausgabe relevant?

Bei widersprechenden Quellen nicht unbegründet mitteln oder eine auswählen. Unterschiede und Entscheidungsgrund dokumentieren. Wenn eine öffentliche oder geschützte Quelle nicht zugänglich ist, nicht behaupten, sie sei vollständig geprüft.

## 5. `Quellen.md` – vollständiges, dauerhaftes Quellenregister (Pflicht)

`Quellen.md` im Dokumentationsordner `docs/` ist das **einzige projektweite Verzeichnis externer wissenschaftlicher, rechtlicher und datenbezogener Quellen**. **Alle bislang verwendeten und jede künftig verwendete Quelle** müssen dort erfasst werden, auch wenn sie bereits in alten Fallstudien, Manuskripten, Quell-JSON, Datenverträgen, Kommentaren oder Abbildungen genannt ist. Das Register ist kein Ersatz für genaue Fundstellen in den jeweiligen Texten oder für technische Provenienzdateien.

**Pflichtablauf für jede fachliche Aufgabe:**

1. **Vorher:** `Quellen.md` lesen. Bestehende Einträge auf den geplanten Anwendungsfall und auf die genaue Fundstelle prüfen. Quellen in Literaturverzeichnis, Fallstudien, Konfigurationen, Eingabedaten-/Provenienzdateien und alten Ergebnisberichten abgleichen.
2. **Bei Nutzung:** Neue Quelle **sofort** mit einer dauerhaft stabilen Quellen-ID (`Q001`, `Q002`, …) ergänzen; bei bereits bekannter Quelle den vorhandenen Eintrag erweitern statt eine Dublette anzulegen. Auch Quellen, die nur als historischer Proxy oder als Vergleich herangezogen wurden, entsprechend kenntlich machen.
3. **Mindesteintrag:** Quelle/Titel oder Datensatz, Autor bzw. Institution, Jahr/Version, DOI oder stabile URL (falls vorhanden), konkrete verwendete Aussage/Wert/Regel, **wo sie im Projekt verwendet wird** (Datei + Abschnitt, Parameternamen, Modellfall, Abbildung oder Tabelle), Fundstelle in der Quelle sowie `geprüft` / `nur projektintern belegt` / `nicht verifiziert`. Bei Zeitreihen zusätzlich Jahr, Region, Einheit, ggf. Abrufdatum/Hash und Verweis auf technische Metadaten.
4. **Verwendung kurz und verständlich erklären:** Nicht nur „Kostenquelle“, sondern z. B. „Begründet den verwendeten Elektrolyseur-CAPEX im Parameter `…`; verwendet in Konfiguration X und Ergebnisvergleich Y“. Ein Satz genügt, sofern eindeutig. Für mehrere Nutzungen mehrere konkrete Stellen aufführen.
5. **Vor Abschluss:** Prüfen, dass **jede benutzte externe Quelle** in `Quellen.md` steht und jede wesentliche fremde Aussage/Parameterangabe im Text bzw. in den Metadaten zur passenden Quellen-ID und möglichst exakten Fundstelle zurückführt. `Quellen.md` **im selben Arbeitsschritt** aktualisieren wie Code, Eingaben, Tabellen, Grafiken oder Text.
6. **Rückwirkende Bestandsaufnahme:** Bestehende Dokumentationen, Fallstudien, Manuskripte, Literaturdateien, Rohdatenmetadaten, Eingabe- und Ergebnisverträge systematisch auf frühere Quellen durchsuchen, im Register zusammenführen und Dubletten auflösen. **Nicht auffindbare Fundstellen als offen kennzeichnen, niemals erfinden.** Die historische Vollständigkeit erst behaupten, wenn diese Bestandsaufnahme abgeschlossen und geprüft ist.

**Ohne Quelle keine externe Tatsachenbehauptung.** Ist für einen Wert keine belastbare Quelle verfügbar, als `BELEG FEHLT` markieren; nicht stillschweigend einen Standardwert einsetzen. Eine projektinterne Dokumentation, ein Git-Hash oder ein bestandener Softwaretest ist kein Ersatz für die Originalquelle eines externen Wertes. Eigene Berechnungen brauchen eine nachvollziehbare Berechnungskette und Verweise auf ihre Eingangsdaten; sie sind **keine erfundenen externen Literaturquellen**.

## 6. Verbot eigenmächtiger Annahmen – ausdrückliche Zustimmung einholen

**Treffe keine neue wissenschaftlich relevante Annahme ohne vorherige ausdrückliche Freigabe durch den Nutzer.** Das gilt insbesondere für fehlende Parameter, nicht vorliegende Literaturwerte, angenommene Wirkungsgrade, Kosten oder Finanzierungsraten, Proxydaten/-jahre, Inter- und Extrapolation, imputierte Zeitreihen, erfundene Unsicherheitsbänder, neue Systemgrenzen, zusätzliche Modellrestriktionen, veränderte Datengrundlagen und angenommene Rechts- oder Zertifizierungsvoraussetzungen.

- **Zuerst versuchen, den Wert oder Sachverhalt anhand geeigneter überprüfbarer Quellen nachzuweisen.** Wenn eine Quelle fehlt, nicht automatisch durch eine Annahme ersetzen.
- **Ist eine Annahme tatsächlich unvermeidbar**, vor Verwendung anhalten und dem Nutzer konkret erklären: **Welche Information fehlt, warum ist sie nicht quellenbasiert verfügbar, welche exakte Annahme (Wert, Einheit, Jahr, Geltungsbereich) wird vorgeschlagen, welche Auswirkungen hat sie und welche Alternativen bestehen?** Anschließend eine ausdrückliche Entscheidungsfrage stellen („Darf ich diese Annahme für diesen Fall verwenden?“). Mehrere klar unterscheidbare Optionen sind zulässig, aber niemals eine voreingestellte Zustimmung.
- **Erst nach eindeutigem Ja** die genehmigte Annahme verwenden; die Freigabe, genaue Formulierung, Geltungsbereich und betroffene Dateien im Forschungsplan/Fallstudiendokument dokumentieren. Die Zustimmung selbst ist **keine wissenschaftliche Evidenz**: In Auswertungen weiterhin klar als `vom Nutzer genehmigte Annahme`, nicht als Literaturfaktum bezeichnen. Eine passende methodische Quelle nach Möglichkeit zusätzlich vermerken.
- **Ohne Antwort oder bei Ablehnung** keine Annahme einsetzen und keine davon abhängige Modellrechnung, Ergebnisbehauptung oder Freigabe erzeugen. Andere vollständig quellenbasierte Teilschritte dürfen bearbeitet werden; die offene Entscheidung konkret dokumentieren.
- **Bereits dokumentierte, zuvor genehmigte Annahmen** dürfen in ihrem exakt festgelegten Kontext unverändert reproduziert und als Annahmen gekennzeichnet werden. Eine Übertragung in einen neuen Kontext, zusätzliche Abweichung oder neue Annahme verlangt eine neue ausdrückliche Zustimmung. Bei unklarem Freigabestatus nachfragen.

**Keine fingierte Zustimmung, keine stillschweigenden Defaults, keine aus einem Programm-Default abgeleitete wissenschaftliche Freigabe.** Vermeide auch „zur Demonstration“ erfundene wissenschaftliche Zahlen, wenn sie sich mit echten Projektdaten verwechseln lassen.

## 7. Parameter- und Datenprovenienz – verpflichtender Prüfvertrag

Jeder für die wissenschaftliche Aussage relevante Eingangsparameter soll mindestens dokumentieren:

`Name | Symbol/Codefeld | Wert | Einheit | Daten-/Geldbasis | Bezugsjahr | Ort/Bilanzgrenze | Quellentyp | exakte Fundstelle | eigene Verarbeitung | Unsicherheit/Limitierung | verwendeter Fall/Version`

Unterscheide strikt **publizierten Originalwert**, **selbst berechneten/umgerechneten Wert** und **gewählten Szenariowert**. Eine eigene EEA-/Eurostat-Umrechnung ist keine direkt von der EEA publizierte Zahl. Zeitreihen dürfen nur mit geprüfter Zeitdefinition, UTC-/Ortszeitumrechnung, Sommerzeitbehandlung, Kalenderabdeckung und Einheit zusammengeführt werden. Negative historische Strompreise nicht ohne methodische Begründung entfernen oder kappen. Keine fehlenden Faktoren durch unbelegte Nullen ersetzen.

Im aktiven EU-Kontext sind ausdrücklich **verschiedene Jahresrollen** zu unterscheiden: historische Wetter-/Marktdaten 2023 mit 8.760 Stunden, Technikbasis EUR 2023, dokumentierter Finanzierungsproxy 2021, vorläufige Batteriepreisgrundlage EUR 2025 und gesonderte normative/regulatorische Referenzen. Die archivierte EU-Studie 2024 umfasst 8.784 Stunden. Eine gemeinsame Jahresangabe darf diese Rollen nicht still vereinheitlichen. Namibia ist eine historische Referenz mit anderen Wetter-/Kalender-/Preis- und Finanzierungsgrundlagen; Vergleiche müssen das offenlegen.

Speichere Provenienz passend zur bestehenden Repository-Struktur und nutze bereits vorhandene Quellenverträge, Metadaten und Hashes. **Das projektweite Register `Quellen.md` ist ab jetzt verpflichtend und bündelt die externe Quellenübersicht.** Bestehende Quellenverträge/Metadaten/Hashes bleiben als detaillierte, technische Originalnachweise erhalten; `Quellen.md` verweist darauf und ersetzt sie nicht.

Ein Anwendungsbeispiel zur Flächenprovenienz bieten die [Moorburger Standortnachweise](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#block-b-hamburg). Die Angaben betreffen das Baufeld der Elektrolyse, die Umweltvorprüfung, eine mögliche Freiflächen-PV-Variante oder die verfügbare Windparkfläche. Der [A+-Fall](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md#a-plus-hamburg) zeigt die Zuordnung manueller Vergleichswerte und nativer Solverstatus zu einem konkreten Auftrag.

## 8. Modell- und Untersuchungsdesign

Grundlage ist das **deterministische Kostenoptimierungsmodell** mit stündlicher Auflösung und perfekter Voraussicht. Ohne Batterie ist es ein LP. Mit konfigurierter Batterie führt der binäre Lade-/Entladeausschluss zu einem MILP. Funktionsbezogene Referenz: **1 kg gasförmiger H₂ am Ausgang des 300-bar-Druckspeichers**. Komponenten und Systemgrenzen nicht stillschweigend ändern; Einzelheiten stehen in `MODELL_UND_METHODIK.md`.

Vor einer neuen fachlichen Untersuchung schriftlich festlegen (**jede dafür neu benötigte Annahme vorher explizit zur Entscheidung vorlegen**):

- **Forschungsfrage bzw. prüfbare Hypothese** und konkretes Analyseziel.
- **Bezugsfall**, Standort, Kalender-/Datenbasis, Lieferprofil und Szenario.
- **Geänderte unabhängige Größe(n)** und tatsächlich konstant gehaltene Parameter.
- **Abhängige Ergebnisgrößen** mit Formel und Einheit (z. B. LCOH, Jahreskosten, Kapazitäten, Speicher, physischer Netzbezug, betriebliche bzw. regulatorische Emissionskennzahlen).
- **Versuchsplan**, geprüfte Eingabedaten, erwartete Fallzahl, Auswertung und Akzeptanzkriterien.
- **Systemgrenzen, Annahmen, potenzielle Störfaktoren und geplante Plausibilitäts-/Validitätsprüfungen**.

Ein Szenarienvergleich, eine Einzelfaktor-Sensitivität (OAT), ein mehrdimensionaler Versuch, eine Modellvalidierung und eine Unsicherheitsanalyse sind **unterschiedliche Methoden**. OAT-Bänder sind weder Konfidenzintervalle noch Wahrscheinlichkeitsverteilungen oder Prognosen. Das Fehlen statistischer Fehlerbalken ist bei einer deterministischen Modellrechnung nicht automatisch ein Defekt; empirische Unsicherheit muss jedoch ehrlich behandelt werden. Statistische Inferenz nur bei geeignetem Design und Datengrundlage.

Die dokumentierte Nachfrage-Mengenanalyse ist innerhalb des homogenen linearen Modells eine **kostenoptimale Neuauslegung**, keine Aussage über industrielle Skaleneffekte oder eine fest installierte Anlage. Kostenproportionalität und nahezu konstante LCOH sind unter den bestehenden Annahmen strukturell erwartbar; sie dürfen nicht als allgemeines empirisches Gesetz verkauft werden. Alternative gleichwertige LP-Optima bei Kapazitäten oder Betrieb berücksichtigen.

## 9. RED III, RFNBO und Emissionen: keine Überinterpretation

Unterscheide die dokumentierten Szenarien: `S0` wirtschaftliche Referenz ohne modellierte zeitliche RED-Korrelation, `S1` monatliche Mengenkorrelation, `S2` stündliche Mengenkorrelation und optional `S3` ohne Netzimport. Prüfe die tatsächlich implementierten Gleichungen und den explizit datierten Rechtsstand; behaupte nicht, dass eine modellierte Teilbedingung automatisch vollständige Rechtskonformität nachweist.

Insbesondere gilt:

- **Physischer Netzbezug** und **regulatorische Zuordnung erneuerbarer Strommengen** sind verschieden.
- **Betriebliche Netzstromemissionen** und die **regulatorische elektrische Teilbewertung** haben unterschiedliche Faktoren und Bilanzgrenzen.
- Regulatorische Nullwerte aus S1/S2 sind weder der Nachweis physisch emissionsfreier Produktion noch eine vollständige Produkt-LCA.
- Zusätzliche RFNBO-Kriterien, etwa Zusätzlichkeit, geografische Korrelation, Vertrags-/Allokationsnachweise und Ausschluss von Doppelzählung, liegen teilweise außerhalb des Modells bzw. sind explizite Szenarioannahmen.
- Ein Grenzwert darf nur mit einer Ergebnisgröße gleicher Einheit, Heizwertbasis und Bilanzgrenze verglichen werden.
- Vor **aktuellen Rechtsbehauptungen** primäre Rechtsfassungen erneut prüfen; ohne Prüfung nur den im Projekt dokumentierten Stand mit Datum beschreiben.

Begriffe wie „RED-III-konform“, „zertifiziert“, „klimaneutral“, „vollständig emissionsfrei“ oder „wirtschaftlich rentabel“ nur verwenden, wenn die **jeweils erforderlichen vollständigen** externen Nachweise tatsächlich vorliegen. Eine reine LCOH-Minimierung beweist keine Investitionsrentabilität.

## 10. Validierung, Reproduzierbarkeit und Qualitätssicherung

Jedes neue oder geänderte wissenschaftliche Ergebnis muss einen nachvollziehbaren Pfad besitzen:

`Originalquelle/Rohdaten → Datenbereinigung und Transformationscode → Eingangs-CSV/Parameter/Quellenvertrag → Modell-/Solverversion → Ergebnisdateien → unabhängige Validierung → Abbildung/Tabelle → Interpretation`

Überprüfe nach Umfang des Eingriffs insbesondere:

1. Datendeckung, Zeitindex, Einheiten, NaN/Duplikate, Kalender, Zeitzone und Quellenhashes.
2. Strom-, H₂-, Speicher- und Kostenbilanzen sowie zugehörige Modellrestriktionen.
3. Vollständige H₂-Lieferung, Solverstatus, Zielfunktionswert, Toleranzen und gegebenenfalls alternative Optima.
4. Reproduzierbarkeit von Kennzahlen, Tabellen und Plots aus den tatsächlich gespeicherten Ergebnissen.
5. Unabhängige Ergebnisprüfung durch den vorhandenen Validator – nicht nur dieselbe Implementierung ein zweites Mal aufrufen.
6. Bei Sensitivitäten genau deklarierte Intervention, unveränderte restliche Daten und eindeutig zugeordneter Basisfall.
7. Bei Emissionen beide getrennten Quellen-/Bewertungspfade und ihre Aussagegrenzen.

**Trenne drei Prüfbehauptungen:** (a) Softwaretests bestanden, (b) Solver fand ein zulässiges/optimales Ergebnis im implementierten Modell, (c) externe Daten, Parameter und Modellannahmen sind für die Forschungsfrage wissenschaftlich geeignet. Keine dieser Prüfungen ersetzt die anderen. Eine bestandene numerische Validierung beweist keine empirische Modellgültigkeit.

Nenne für Prüfungen die **wirklich ausgeführten Befehle**, Dateiversionen, Anzahl bestanden/fehlgeschlagen, Laufart (Test oder Volljahr) und verbleibende Lücken. Keine Tests, Datenabrufe oder Solverläufe als durchgeführt melden, wenn sie nicht durchgeführt wurden. Gekürzte Stichproben nicht als vollständiges historisches Jahr ausgeben.

## 11. Wissenschaftliches Schreiben und Zitieren

**Öffentlich teilbare Markdown-Dokumentation:** Sachlich und neutral formulieren; persönliche Beziehungsverhältnisse und private Gesprächszuordnungen nicht erwähnen. Externe Materialien bibliografisch über Titel, Repository, Version und Fundstelle zuordnen. Diese Schreibvorgabe wurde am 17.10.2026 ausdrücklich vom Nutzer festgelegt.

Schreibe präzise, nüchtern und prüfbar auf Deutsch, sofern nichts anderes beauftragt wird. Jede wissenschaftlich relevante Aussage soll für Lesende identifizierbar sein als **Literaturbefund**, **externer Datenwert**, **eigene Annahme/Methodik**, **eigenes Ergebnis** oder **Interpretation**. Nutze den im Manuskript tatsächlich verwendeten Zitierstil konsistent; keinen Stilwechsel ungefragt erzwingen.

Struktur für Ergebnisdiskussionen:

1. **Befund:** Welches eigene Ergebnis wurde unter welchen Modellbedingungen berechnet?
2. **Nachweis:** Auf welche konkrete Ergebnisdatei, Tabelle, Gleichung bzw. Prüfung stützt sich dies?
3. **Literaturvergleich:** Welche tatsächlich geprüfte externe Arbeit berichtet unter welchen abweichenden/ähnlichen Grenzen was?
4. **Interpretation:** Welche Erklärungen sind plausibel, welche durch das Design tatsächlich gestützt?
5. **Limitation:** Was kann daraus nicht geschlossen werden?

Keine „Quelle bestätigt unser Ergebnis“-Formulierung, wenn Systemgrenze, Jahr, Anlagenkonfiguration oder Kennzahl nicht vergleichbar sind. Keine Behauptung kausaler Standorteffekte allein aus unterschiedlichen Gesamtfallparametern. Trenne Ergebnisse und Diskussion; spekulative Erklärungen kennzeichnen. Zahlen stets mit Einheit, Bezugsbasis und sinnvoller Präzision. Abbildungen nur mit eindeutiger Fall-/Datenbindung, Achsen, Quellenherkunft und zutreffender Bildunterschrift.

**Dokumentationsumfang für dynamische Emissionen (Nutzerwunsch 17.10.2026):** Fachliche Entscheidungen, Literaturprüfung, Datenaudits und Implementierungsfortschritt ausschließlich in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md) fortführen. Keine zusätzlichen Schritt- oder Review-Markdown-Dateien für dieses Thema erzeugen. Das allgemeine Quellenregister, übrige Projektdokumente und technische Originalnachweise bleiben erhalten; dort genügen Quellen-/Statusverweise.

## 12. Umgang mit Code, vorhandenen Ergebnissen und Dokumentation

- **Nicht still ändern:** Zielfunktion, Gleichungen, Systemgrenzen, Basisparameter, regulatorische Kriterien, Datenquellen, Validierungstoleranzen oder akzeptierte Alt-Ergebnisse.
- **Vor Eingriff abgrenzen:** Fehlerkorrektur, neue Forschungsannahme, neue Versuchsdimension, reine Darstellung und redaktionelle Präzisierung getrennt behandeln.
- **Reproduzierbarkeit erhalten:** Originalinputs, Rohdaten, historische Ergebnisse, Hashes und Abnahmeberichte nicht überschreiben. Neue Läufe in klar getrennten Ausgabepfaden dokumentieren.
- **Keine Scheinkorrektur:** Eine GUI-Darstellung nicht dadurch „reparieren“, dass Modellwerte, regulatorische Referenzen oder alte Exporte ohne fachlichen Anlass verändert werden.
- **Gezielt testen:** Relevante kleine Tests zuerst; Volljahresoptimierungen nur bei fachlichem Bedarf oder explizitem Auftrag. Solverlaufzeiten und Lizenzgrenzen beachten.
- **Keine erfundenen Projekterfolge:** Alte Testzählungen nur mit Datum/Version referenzieren, nicht als aktuelle Prüfung neuer Änderungen ausgeben.
- **Dokumentation fortschreiben:** Nach einem tatsächlich durchgeführten fachlichen Arbeitsschritt die betroffenen Markdown-Dokumente passend zur bestehenden Regel aktualisieren; **jede verwendete Quelle gleichzeitig in `Quellen.md` anlegen oder aktualisieren**. PDF nur zu größeren Meilensteinen oder auf ausdrücklichen Auftrag.
- **Manuskript und GUI nicht ungefragt bearbeiten:** Entsprechend dem dokumentierten Projektstand nur bearbeiten, wenn sie zum aktuellen Nutzerauftrag gehören. Wissenschaftliche Qualität gilt dennoch auch für GUI-Beschriftungen, Exporte und Statusanzeigen.

## 13. Verbindlicher Abschlusscheck für jede wissenschaftliche Aufgabe

Vor dem Abschluss intern prüfen und im Ergebnis knapp berichten:

- **Auftrag und Umfang:** Was wurde tatsächlich untersucht, gelesen, verändert oder berechnet?
- **Quellenlage und `Quellen.md`:** Welche Originalquellen/Fundstellen wurden konkret überprüft, wo genau benutzt und im Register eingetragen/aktualisiert? Welche fehlen oder sind nur indirekt belegt?
- **Methodik und Freigaben:** Was ist belegt, welche bestehenden Annahmen wurden unverändert benutzt und welche neuen Annahmen hat der Nutzer ausdrücklich genehmigt? Warum passt das Versuchsdesign zur Frage?
- **Reproduzierbarkeit:** Welche Inputs, Codeversionen, Verträge, Ergebnisdateien und Prüfungen gehören zur Aussage?
- **Ergebnis und Grenze:** Was lässt sich tatsächlich sagen, und was ausdrücklich nicht?
- **Änderungen/Tests:** Welche Dateien wurden geändert, welche Prüfungen liefen mit welchem Status, und was bleibt offen?

Falls ein wesentliches Kriterium nicht erfüllt ist, kennzeichne die betroffene Aussage oder Arbeit ausdrücklich als **vorläufig / nicht unabhängig geprüft / nicht quellenbelegt**. Keine pauschale „wissenschaftlich validiert“-Freigabe.

## 14. Zusammenarbeit und Arbeitsweise

Arbeite bei klaren, quellenbasiert erfüllbaren Aufträgen selbstständig und effizient. **Sobald eine neue wissenschaftliche/technisch-wirtschaftliche Annahme erforderlich wird, MUSST du den Nutzer vorher ausdrücklich fragen, selbst wenn die Annahme plausibel, branchenüblich oder scheinbar unbedeutend ist. Schweigen ist keine Zustimmung.** Erstelle keinen neuen Modellzweig, keine neue Untersuchung und keinen breiten Umbau ohne passenden Auftrag. Bei blockiertem Quellenzugang sind geprüfte Teilbefunde und eine präzise Liste offener Nachweise besser als erfundene Vollständigkeit.

**Grundregel:** Nicht mehr behaupten, als Quellen, Daten, Methode und tatsächlich durchgeführte Prüfungen tragen.
