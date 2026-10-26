# Validierungsprotokoll – drei getrennte Prüfebenen

**Identität:** Fall / Profil / Standort / Szenario / Datenjahr / Codeversion / Solver / Input-Hash / Ergebnisverzeichnis

| Ebene | Prüfgegenstand | Beleg | Status |
|---|---|---|---|
| A Software | Relevante Unit-, Integrations- und Regressionstests | Exakter Befehl, Version, Testzählung | bestanden / fehlgeschlagen / nicht ausgeführt |
| B Numerik | Inputvollständigkeit, Solverstatus, Strom-/H₂-/Speicher-/Kostenbilanzen, Lieferung, RED-Teilprüfung | Validatorbericht, Fall-ID, Prüftoleranzen | bestanden / fehlgeschlagen / nicht ausgeführt |
| C Wissenschaft | Eignung und Originalherkunft der Parameter, Repräsentativität, Modellgrenzen | Q-IDs, Originalfundstellen, bekannte Proxys | belegt / eingeschränkt / ungeprüft |

Zusätzlich: Originale unverändert? Referenzfallidentität geprüft? Grafikexport reproduzierbar? Externe RFNBO-/LCA-Nachweise ausstehend? Notwendige neue Annahmen **vorher** genehmigt?

**Fazitformat:** „Für [Fall] sind [konkrete Ebenen/Prüfungen] belegt; [Lücken] bleiben offen. Daraus folgt **nicht** [unzulässige Schlussfolgerung].“
