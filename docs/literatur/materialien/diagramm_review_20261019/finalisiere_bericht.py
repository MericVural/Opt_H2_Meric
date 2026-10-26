from pathlib import Path
import json, hashlib

out = Path(__file__).resolve().parent
items = json.loads((out/'literatur.json').read_text(encoding='utf-8'))
assert len(items) == 25
assert len({x['doi'].lower() for x in items}) == 25
assert len({x['qid'] for x in items}) == 25
report = out/'DIAGRAMM_LITERATURREVIEW.md'
body = report.read_text(encoding='utf-8').split('<!-- GENERATED REFERENCES -->')[0]
body += '<!-- GENERATED REFERENCES -->\n'
for x in items:
    body += f"\n### {x['nr']}. {x['qid']} — {x['title']}\n\n"
    body += f"{x['authors']} ({x['year']}). *{x['venue']}*. [Originalquelle/DOI](https://doi.org/{x['doi']}). **Typ:** {x['type']}.\n\n"
    body += f"**Prüfumfang:** {x['access']}.\n\n**Verwendung:** {x['use']}\n"
body += '''
## 9. Zusätzlich herangezogene Referenzen – getrennt von den 25 Publikationen

26. **Q002 — Delegierte Verordnung (EU) 2023/1184.** [Ursprünglicher Rechtsakt](https://eur-lex.europa.eu/eli/reg_del/2023/1184/oj). Originaltext zu zeitlicher Korrelation, insbesondere Art. 6, gezielt abgefragt; die konsolidierte Fassung war beim Abruf zugangsbeschränkt. Keine vollständige Prüfung des geltenden Rechtsstands oder RFNBO-Zertifizierbarkeit. Verwendung: Begrenzung der Szenariobezeichnungen und Trennung modellierter Kriterien von vollständiger Konformität.
27. **Q003 — Delegierte Verordnung (EU) 2023/1185.** [Ursprünglicher Rechtsakt](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj). Identität und Titel bestätigt; kein vollständiger aktueller Rechts-/Anlagenaudit. Verwendung: Systemgrenzenhinweis zur in der GUI dokumentierten Gesamtproduktreferenz; der Wert 3,384 stammt hier aus der Projektimplementierung und wird nicht als neu rechtlich validierter Grenzwert behauptet.
28. **Q006 — IRENA (2023), The cost of financing for renewable power.** [Offizielle Publikationsseite](https://www.irena.org/Publications/2023/May/The-cost-of-financing-for-renewable-power). Titel, Jahr und Untersuchungsgegenstand anhand der institutionellen Beschreibung verifiziert. Kein neuer Tabellenabgleich der im Projekt verwendeten Länder-/Technologie-WACC; die genaue Herkunft jedes Zahlenwerts bleibt gesondert zu prüfen. Verwendung: Finanzierungsbasis als eigene Vergleichsdimension, keine neuen WACC-Werte übernommen.

## 10. Abgrenzung der Aussagen

Externe Erkenntnisse sind mit Quellen-IDs und Links belegt. Werte aus Abschnitt 4 sind eigene Rechnungen aus benannten Bestandsläufen. Die Verbesserungsvorschläge in Abschnitt 2 und 5 sind eigene methodische/redaktionelle Empfehlungen. Der mögliche wissenschaftliche Beitrag ist eine begründete Forschungsrichtung; seine Neuheit gegenüber allen Vorarbeiten ist nicht nachgewiesen. Ungeprüfte Ergänzungsparameter oder erfundene Unsicherheitsbänder wurden nicht verwendet.
'''
report.write_text(body,encoding='utf-8')
register = '''

## Diagramm- und Literaturreview, 19.10.2026

Verwendung und vollständiger Prüfumfang: [Review](literatur/materialien/diagramm_review_20261019/DIAGRAMM_LITERATURREVIEW.md), insbesondere §§2–6 und §8. 25 wissenschaftliche Veröffentlichungen (24 Zeitschriftenbeiträge einschließlich Reviews/Perspectives, ein Preprint), davon 22 neue Quellen Q038–Q059 und drei vorhandene Q004/Q011/Q017. Zusätzlich Q002/Q003 und Q006. Gezieltes Screening, keine vollständig systematische Literaturübersicht. Keine neuen Modellparameter, Annahmen oder Solverläufe. Eigene vier Fallauswertungen und zwei Abbildungen sind keine externen Quellen.

### Ergänzungen vorhandener Einträge

'''
for x in items:
    if x['qid'] in {'Q004','Q011','Q017'}:
        register += f"**{x['qid']} ergänzt:** {x['authors']} ({x['year']}), *{x['title']}*, {x['venue']}. [DOI](https://doi.org/{x['doi']}). **Geprüft, begrenzt am 19.10.2026:** {x['access']}. **Verwendung im Review:** {x['use']} Frühere Parameter-/Supplementprüfungen werden damit weder ersetzt noch pauschal bestätigt.\n\n"
register += '''**Q002 ergänzt:** Originaltext der [Verordnung (EU) 2023/1184](https://eur-lex.europa.eu/eli/reg_del/2023/1184/oj) zu zeitlicher Korrelation/Art. 6 gezielt abgefragt. Konsolidierter Abruf zugangsbeschränkt; keine vollständige Bestätigung des geltenden Rechtsstands. **Q003 ergänzt:** [Verordnung (EU) 2023/1185](https://eur-lex.europa.eu/eli/reg_del/2023/1185/oj), Identität/Titel bestätigt, aktuelle vollständige Anlagenprüfung weiterhin offen. Verwendung beider Quellen: Review §§2/9, klare Trennung von Modell-Teilbewertung und vollständiger Produkt-/Rechtsbewertung; kein neuer Rechtsparameter.

**Q006 ergänzt, begrenzter bibliografischer Abgleich:** IRENA (2023), *The cost of financing for renewable power*, International Renewable Energy Agency, Abu Dhabi. [Offizielle Publikationsseite](https://www.irena.org/Publications/2023/May/The-cost-of-financing-for-renewable-power), Titel/Jahr/Thema am 19.10.2026 geprüft. Identifizierte einschlägige Publikation; kein abschließender Nachweis, dass jeder bisherige Projekt-WACC exakt aus dieser Ausgabe/Tabelle stammt. Länder-, Technologie- und Zahlenwertprüfung bleibt offen. Verwendung: Review §§3/6/9, Finanzierungsgrenzen; keine neuen Werte.

### Neue Quellen Q038–Q059

'''
for x in items:
    if int(x['qid'][1:]) >= 38:
        register += f"**{x['qid']} — {x['authors']} ({x['year']}).** *{x['title']}*. {x['venue']}. [DOI](https://doi.org/{x['doi']}). Beitragstyp: {x['type']}.\n\n"
        register += f"- **Verwendung:** Diagramm-/Literaturreview §§2–6 und §8, Eintrag {x['nr']}: {x['use']}\n"
        register += f"- **Fundstelle und Prüfstatus, 19.10.2026:** Geprüft ausschließlich im folgenden Umfang: {x['access']}. Kein weitergehender Volltext-, Parameter- oder Reproduktionsnachweis behauptet.\n\n"
(out/'quellen_ergaenzung.md').write_text(register,encoding='utf-8')
receipt=json.loads((out/'pruefnachweis.json').read_text(encoding='utf-8'))
assert len(receipt['checks'])==40 and all(x['passed'] for x in receipt['checks'])
for p,digest in receipt['input_sha256'].items():
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==digest,p
checks={'scientific_publications':len(items),'new_register_entries':sum(int(x['qid'][1:])>=38 for x in items),'additional_selected_references':3,'numerical_checks_passed':40,'source_files_unchanged':True,'figure_files_present':all((out/f).is_file() for f in ['kosten_netzemissionen.png','kosten_netzemissionen.svg','emissionszerlegung.png','emissionszerlegung.svg'])}
(out/'abschlusspruefung.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False))
