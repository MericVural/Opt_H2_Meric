# Erweiterungsplan: dynamische Netzemissionen, Batterie und GUI-Rechenweg

**2023-Umstellung vom 25.10.2026:** Die aktuelle EU-Studie verwendet jetzt die vom Nutzer bereitgestellten lokalen Wetter-, Preis- und Electricity-Maps-Dateien für 2023. Sechs D0/D1/D2-Eingaben mit je 8.760 Stunden sind aktiv; 2024 bleibt historisch und Namibia erhalten. Die 24 deutschen Provider-Schätzstunden wurden ausdrücklich unverändert freigegeben und bleiben gekennzeichnet. Technikpreise: EUR2023; WACC: weiterhin belegter 2021-Proxy; optionale Batterie: weiterhin vorläufig EUR2025. Die beigefügte Quellenübersicht und lokalen Belege tragen keine vollständige WACC-/Batterieharmonisierung auf 2023. **243 Tests bestanden**, GUI-Standard und Schätzstatus geprüft; keine neuen 2023-Jahresoptimierungen. [Umstellung, Quellen und Grenzen](DYNAMISCHE_EMISSIONEN.md#modelljahr-2023).


**Stand: 17. Oktober 2026 · Gesamtplan; Fachstand dynamischer Emissionen in der zentralen Themendatei. Keine neue Faktorenfreigabe.**

## 1. Auftrag und bereits festgelegter Rahmen

Der Nutzer möchte drei zusammenhängende Erweiterungen: eine literaturgestützte dynamische Bewertung der Netzemissionen anstelle des bisher aktiven statischen Betriebsfaktors, einen Batteriespeicher unter Prüfung des vorhandenen Ammoniakmodells und einen interaktiven, wissenschaftlich nachvollziehbaren Rechenweg in der GUI.

**Ausdrückliche Nutzerentscheidung vom 17.10.2026:** Zunächst wird ausschließlich die betriebliche Emissionsbilanz dynamisch bewertet. Die Kostenoptimierung bleibt bestehen. CO₂-Preis, CO₂-Obergrenze und Emissionsminimierung gehören nicht zu diesem Erweiterungsauftrag. Eine Batterie kann durch ihre Einbindung in die Energiebilanz künftig die kostenoptimale Auslegung und den Betrieb verändern; die Emissionsfaktoren bleiben dabei Bewertungsparameter.

Ausgangspunkt ist die bestehende EU-Fallstudie Hamburg/Huelva mit historischem 2024, 8.784 Stunden und den dokumentierten Jahresrollen. Namibia bleibt historische Referenz; eine spätere Übertragung benötigt eigene passende Quellen. Manuskriptarbeit bleibt zurückgestellt. Die bisherige Priorität allein auf U3 wird durch dieses Erweiterungsprogramm abgelöst; die weiterhin offene Auftragsverwaltung U3 und Produktabnahme U4 werden darin berücksichtigt.

Die Planung beauftragt noch keine neue wissenschaftliche Annahme oder Jahresrechnung. Methodenauswahl, neue Parameter und neue Bilanzregeln werden nach Quellenprüfung konkret zur Entscheidung vorgelegt. Bereits dokumentierte Freigaben gelten in ihrem bisherigen Kontext weiter.

## 2. Historischer Ausgangsstand vom 17.10.2026

| Bereich | Vorhanden und geprüft | Noch nicht vorhanden bzw. nicht freigegeben |
|---|---|---|
| Betriebliche Faktoren | `h2_input_data.py` akzeptiert stündliche `grid_emission_factor`; beide Solver und der unabhängige Validator lesen diese Reihe. | Keine freigegebene dynamische EU-Reihe. Die aktuelle Freigabe nennt ausdrücklich `hourly_dynamic_operational_factors_released: false`. |
| Aktive Emissionsbasis | Statische nationale EEA-/Eurostat-Referenz; getrennte betriebliche und regulatorische Quellenverträge. | Kein CO₂-Preis und keine betriebliche Emissionsrestriktion. Ein bloßer Faktorenwechsel steuert den heutigen Dispatch nicht. |
| Frühere dynamische Arbeiten | Quellenadapter, Erzeugungsdiagnostik, Faktor-, KWK-, Kategorien- und Spanien-Audits sind vorhanden. | Wesentliche historische Prüfungen betreffen 2025-Erzeugung mit 2024-Jahresproxies. Sie sind keine Freigabe der aktiven 2024-Reihe. |
| Batterie | Im lokalen Ammoniakmodell sind getrennte Energie-/Leistungsdimensionierung, SOC, Verluste und Lade-/Entladeausschluss vorhanden. | Der H₂-Kern enthält keine Batterie. Das Original verwendet Binärvariablen; der heutige H₂-HiGHS-Pfad verwendet `linprog`. |
| GUI | Ergebnisidentität, Quellen-/Inputverträge, eingefrorene Aufträge, native Metadaten und Prüfberichte existieren. | Kein vollständiger interaktiver, ausführungsgebundener Rechenweg von der Originalquelle bis zur Ergebnisdarstellung. U3/U4 sind offen. |

Maßgebliche Nachweise: [Methodik](MODELL_UND_METHODIK.md), [EU-Fallstudie](fallstudien/FALLSTUDIE_HAMBURG_ANDALUSIEN.md), [Quellenregister](Quellen.md), [GUI-Plan](gui/GUI_NEUAUFBAU_PLAN.md) und die vorhandene [statische Inputfreigabe](../outputs_h2/eu_case_studies/historical_2024/step19/static_factors_20261003/released_inputs/static_factor_release_report.json). Historische Freigaben werden durch diesen Plan nicht verändert.

## 3. Reihenfolge und Abhängigkeiten

```mermaid
flowchart TD
    A0[Bestand und Quellen für die Erweiterungen prüfen] --> A1[Emissionsmethode und Bilanz entscheiden]
    A1 --> A2[2024-Stundenfaktoren erzeugen und unabhängig prüfen]
    A2 --> A3[Vorhandene Lösungen separat neu bewerten]
    A0 --> B1[Batteriequellen und Übernahmevertrag prüfen]
    B1 --> B2[Batterieformulierung und Parameter freigeben]
    B2 --> B3[Beide Solver und Validator erweitern]
    A3 --> B4[Genehmigte gemeinsame Jahresvergleiche]
    B3 --> B4
    A0 --> C1[Rechenweg für bestehende Ergebnisse entwickeln]
    C1 --> C2[Dynamische Bewertung und Batterie anbinden]
    A3 --> C2
    B3 --> C2
    C2 --> C3[U3-Zustände und U4-Gesamtabnahme]
    B4 --> C3
```

Emissions- und Batteriequellenprüfung können parallel laufen. Der erste Rechenweg kann schon bestehende Ergebnisse erklären. Erweiterungsknoten erhalten erst dann aktive Ergebnisverbindungen, wenn die jeweilige Methode implementiert, freigegeben und im ausgewählten Lauf tatsächlich verwendet wurde.

| Paket | Konkretes Ergebnis | Abnahme vor dem Folgeschritt |
|---|---|---|
| A0 | Bestands-/Quellenmatrix für diese drei Erweiterungen; genaue offene Nachweise | Relevante externe Quellen mit stabiler ID, Fundstelle, Nutzungsort und ehrlichem Prüfstatus im Register; bestehende Daten und Alt-Ergebnisse identifiziert. |
| A1 | Vergleich geeigneter Emissionsmethoden und begründete Entscheidungsvorlage | Produktions-/Verbrauchsbilanz, Gasumfang, Raum, Zeitauflösung, Quellenzugang und Umgang mit offenen Kategorien ausdrücklich festgelegt. |
| A2 | Reproduzierbare dynamische Stundenreihe samt Freigabevertrag | Vollständiger 2024-Kalender; geprüfte Einheiten, Kategorien, Nenner, Umrechnungen, Herkunft und unabhängige Kontrollrechnungen; keine unbelegten Ersatzwerte. |
| A3 | Separate Neubewertung vorhandener kostenoptimaler Lösungen | Derselbe physische Netzbezug; korrekte Stunden-/Jahressummen; unveränderte ursprüngliche Kosten-/Kapazitäts-/Exportdateien und regulatorische Bewertung. |
| B1/B2 | Übernahmematrix und genehmigter Batterie-Modellvertrag | Originalquellen der Parameter geprüft; alle neuen Annahmen und Abweichungen vom Original entschieden; Solverklasse und Randbilanz eindeutig. |
| B3 | Batterie in Konfiguration, beiden Backends, Export und Validator | Kleine nachvollziehbare Fälle, unabhängige Nachrechnung, negative Preise, Herkunft, Randzustände und Altmodell-Rückfall geprüft. |
| B4 | Abgegrenzter neuer Jahresvergleich mit/ohne Batterie | Genehmigter Versuchsplan und Fallzahl; Solverstatus, ggf. MIP-Gap, Lieferung, Bilanzen und unabhängige Prüfdeckung pro Fall nachgewiesen. |
| C1/C2 | Anklickbarer allgemeiner und laufbezogener Rechenweg | Knoten und Kanten aus vorhandenen Artefakten; exakte Ausführungs-/Profilbindung; Quellen- und Prüfstatus getrennt; kein unbeabsichtigter Solverstart. |
| C3 | Integrierte Produktabnahme und aktualisierte Anleitung | U3-Zustandsdienst, Bedienung, Kontextwechsel, Exporte, Zugänglichkeit und reproduzierbare Übergabe geprüft. |

## 4. A – Dynamische betriebliche Netzemissionen

Der vollständige Fachstand steht in [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md): Bilanzentscheidungen, Literatur-/Softwareprüfung, Originaldateien, Audits, offene Freigaben und technischer Implementierungsweg. Hier verbleiben die Abhängigkeiten A0–A3 im Gesamtprogramm. Beschlossen ist die Verbrauchsbewertung einschließlich Stromaustausch bei fortbestehender Kostenoptimierung. Die neueste Dateiprüfung enthält alle Zielzeitlabels, jedoch je Zone eine Consumption-Wertlücke; der größere DE_LU-Kontrollexport behebt sie nicht. A2-Faktorenfreigabe und A3-Neubewertung stehen weiter aus.

## 5. B – Batterie aus dem Ammoniakmodell übernehmen

**Fortschreibung 20.10.2026:** B1–B4 dokumentieren die ursprüngliche Planung. Die danach ausdrücklich beschlossene unveränderte Übernahme, der implementierte Umfang und die offene Kostenfreigabe stehen in B5. Insbesondere wurde der dort vorgeschlagene neue zyklische Randvertrag nicht eingeführt.

### B1. Geprüfte Übernahmematrix

Lokale Referenz: `C:/Forschungsarbeit/Opt_H2_Meric-main-git/opt_ammonia_functions.py`, insbesondere Batterievariablen ab Zeile 122, Kapazitäten ab 152 und Speicherrestriktionen ab 280. Das zugehörige Kostenblatt ist `input_data/technology_costs.xlsx`, Blatt `costs`, Batteriezeilen 9–21. Diese Bestandsprüfung ersetzt keine Prüfung der externen Parameterquellen (Q005, Q015, Q016).

| Bestandteil des Originals | Geplante Behandlung |
|---|---|
| Energie in MWh und Leistung in MW getrennt dimensioniert | Struktur als Ausgangspunkt übernehmen; technisch zulässige Verhältnisse und Grenzen prüfen und entscheiden. |
| SOC, Lade-/Entladewirkungsgrad und Standby-Verlust | Gleichungsstruktur nachvollziehen; Werte, Zeitbasis und Quellen vollständig prüfen. |
| Binärvariable je Stunde für Lade-/Entladeausschluss | Entscheidung über MILP oder eine ausdrücklich begründete LP-Näherung vor Implementierung. |
| Erste Stunde mit `E_batt[0]` auf beiden Seiten; Endbedingung `E_batt[T-1] >= E_batt[0]` | Eigenen zeitlichen Randvertrag entwickeln und prüfen; dies entspricht nicht einer durchgängigen zyklischen Vorperiodenbilanz. |
| Gemeinsamer PV-/Wind-/Netzbus ohne Herkunftsverfolgung | Physische Flüsse und regulatorische Zuordnung für das H₂-Modell gesondert spezifizieren. |
| Gemeinsamer numerischer Grenzwert `max_bat` für MW und MWh | Keine ungeprüfte Übernahme; Größen und Einheiten getrennt behandeln. |
| Kosten in kEUR; Ersatz-/Restwertrechnung des Originalprojekts | Mit EUR-2023-Basis und komponentenspezifischer H₂-Annuität abgleichen; Ersatzkosten nicht doppelt zählen. |

Die im Blatt genannten Quellenschlüssel `Agora2025` und `terlouw2022a` sind noch nicht bibliografisch und anhand der Originalfundstellen aufgelöst. Geldbasis, Technologie, Lebensdauer, WACC, Standby-Zeitbasis und Übertragbarkeit sind offen. Tabellenwerte werden dadurch nicht zu genehmigten H₂-Parametern.

### B2. Entscheidungen vor der Umsetzung

1. Batterietechnologie und belegtes Parameterpaket: Energie-/Leistungskosten, fixe bzw. variable OPEX, Wirkungsgrade, SOC, Verluste, Lebensdauern, Finanzierung und ggf. Alterung.
2. Freie Energie-/Leistungsdimensionierung oder belegte technische Verhältnis-/Kapazitätsgrenzen.
3. Netzladung, EE-Ladung, zulässige Verbraucher und Behandlung gespeicherter Energie bei S0/S1/S2/S3.
4. Anfangs-/Endzustand und Umgang mit Verlusten über Jahresgrenzen. Eine saubere zyklische Bilanz analog zum bestehenden H₂-Speicher ist ein Vorschlag, keine bereits erteilte Freigabe.
5. Exakter Lade-/Entladeausschluss als MILP oder begründete LP-Näherung. Negative Preise verlangen einen expliziten Test auf wirtschaftliche Verlustzirkulation und Beschränktheit.
6. Konsistente Annuitäten-/Ersatzmethodik und Behandlung der Alterung. Ein vereinfachtes Weglassen ist ebenfalls eine zu dokumentierende Annahme.

Das Original liefert eine MILP-Struktur. Für einen offenen Solverpfad ist eine entsprechende Anbindung zu entwickeln; SciPy dokumentiert dafür `milp` mit HiGHS (Q014). Installierte Version, Jahreslaufleistung und lizenzbedingte Grenzen werden erst in der technischen Erprobung nachgewiesen. Die bisherige `linprog`-Anbindung ist keine vorhandene Batterie-MILP-Implementierung.

### B3. Physische und regulatorische Bilanz gemeinsam entwerfen

Der neue physische Bus benötigt zusätzlich Ladeverbrauch und Entladeversorgung. Ein zu entscheidender Speicheransatz ist `E_t = (1 − sigma × Delta_t) × E_prev + eta_ch × P_ch,t × Delta_t − P_dis,t × Delta_t / eta_dis`. Jede Größe, insbesondere die Zeitbasis von `sigma`, muss belegt sein; erster und letzter Zeitschritt gehören ausdrücklich zum Vertrag.

Betriebliche Netzstromemissionen werden beim tatsächlichen Netzbezug in der jeweiligen Ladestunde erfasst. Ein späteres Entladen darf dieselbe Energie in dieser Anlagenbilanz nicht nochmals mit Netzemissionen belasten. Ladeverluste verändern den notwendigen Netzbezug; sie dürfen nicht durch eine emissionsfreie Entladung verschwinden. Eine feinere zeitliche Produktzuordnung wäre eine zusätzliche Methode.

Für die regulatorische Rechnung ist vorab festzulegen, welche Ladeenergie und welche gespeicherten Bestände welcher Quelle/Periode zugeordnet werden dürfen. Keine pauschale EE-Gutschrift für Batterieentladung, keine doppelte Zählung derselben Erzeugung und keine stillschweigende Übertragung einer Qualifikation über Monatsgrenzen. Der einschlägige Rechtsstand und die Modellabgrenzung werden hierfür separat an Primärquellen geprüft; dieser Plan behauptet keine bereits bestätigte Rechtskonformität.

### B4. Schnittstellen und Prüfung

Betroffen sind mindestens `config_h2.py`, beide Pfade in `opt_hydrogen_functions.py`, `red_iii_data.py`, Runner, `eu_site_configuration.py`, Sensitivitätsparameter, Export-/Metadatenlisten, `validate_h2_results.py`, Plotter und GUI-Adapter. Der Ergebnisvertrag erhält eine Version sowie Energie-/Leistungskapazität, Lade-/Entladeenergien, SOC, Verluste, Quellenzuordnung und Batterie-Kostenpositionen. Historische Konfigurationen bleiben mit ausdrücklich deaktivierter Batterie reproduzierbar.

Vor Jahresläufen: Batterie aus bzw. Nullkapazität reproduziert den bisherigen Fall; getrennte MW-/MWh-Grenzen; analytisch nachrechenbare Lade-/Entladefolge; Verluste und SOC; keine kostenlose Anfangsenergie; erster/letzter Zeitschritt; Simultanbetrieb; negative Preise und Beschränktheit; Monats-/Jahreswechsel; richtige Netz-/EE-Herkunft; Kosten-/Einheitenhandrechnung; beide Solver; absichtlich manipulierte Exporte fallen beim unabhängigen Validator durch.

Ein späterer kompakter Jahresvergleich verwendet gleiche Standorte, Nachfrage, Szenarien und nicht variierte Parameter mit/ohne Batterie. Ausgewertet werden LCOH, Auslegung, Batterie und H₂-Speicher, Netzbezug, Abregelung und dynamisch bewertete Betriebsemissionen. Es wird keine Kosten- oder Emissionssenkung vorweggenommen. Eine Batterie mit zusätzlicher zulässiger Betriebsflexibilität und null zulässiger Kapazität darf die theoretisch minimalen Kosten bei sonst identischen Modellbedingungen nicht erhöhen; numerische Abnahme berücksichtigt die jeweilige Solverlücke.

### B5. Implementierter optionaler Batteriepfad, 20.10.2026

**Entscheidungsstand:** Freigegeben wurden die Übernahme der ursprünglichen Batterie ohne Änderung ihrer internen Gleichungen, die Ladung auch aus Netzstrom sowie ein zusätzliches Herkunftskonto außerhalb der physikalischen Batteriegleichungen. Die Umrechnung der Batteriekosten auf EUR 2023 wurde ausdrücklich zurückgestellt. In der anschließenden Entscheidung vom 20.10.2026 wurden die ursprünglichen CAPEX von 560 EUR/kWh und 100 EUR/kW als vorläufige Parameterbasis genehmigt. Die beiden Kostenanteile werden addiert; die Freigabe bestimmt keinen Batteriezinssatz. Der maschinenlesbare [Parameterbeleg](../input_data/h2_battery_cost_basis.json) hält Originalzellen, Einheitenumrechnung, Hash und offene Jahres-/Finanzierungszuordnung fest. Er ist noch keine ausführbare Standortkonfiguration. Die aktiven EU-Designs enthalten weiterhin keine Batterie; keine Jahresrechnung mit Batterie wurde gestartet.

**Umsetzung:** `ModelConfig.battery=None` erhält den bisherigen LP-Pfad. Eine ausdrücklich konfigurierte Batterie aktiviert den MILP-Pfad in Gurobi und `scipy.optimize.milp`/HiGHS. Der generische Gleichungsbaustein liegt in `h2_battery.py`; `h2_battery_validation.py` rechnet die exportierten Zustände und Kosten unabhängig nach. Eine EU-Aktivierung erfordert einen expliziten Standortvertrag mit Kostenfreigabe, konsistenter Preisbasis und realer Finanzierung. Testwerte werden nicht in diesen Vertrag eingesetzt.

Mit Energieinhalt \(E_t\) [MWh], Lade-/Entladeleistung \(C_t,D_t\) [MW], Zeitschritt \(\Delta t\) [h] und Standby-Rate \(\sigma\) wird exakt die lokale Originalform erhalten:

```text
E_0 = (1 - sigma*dt)*E_0 + eta_ch*C_0*dt - D_0*dt/eta_dis
E_t = (1 - sigma*dt)*E_(t-1) + eta_ch*C_t*dt - D_t*dt/eta_dis, t >= 1
E_last >= E_0
SOC_min*E_cap <= E_t <= SOC_max*E_cap
0 <= C_t,D_t <= P_cap
C_t <= M*z_t, D_t <= M*(1-z_t), z_t binary
```

Die letzte Big-M-Ungleichung ist bei der endlichen ursprünglichen Obergrenze algebraisch äquivalent zum Originalindikator `z_t=True -> D_t=0`. Getrennte MW-/MWh-Kapazitäten bleiben erhalten. Der ungewöhnliche Selbstbezug der ersten Stunde und die Endungleichung wurden bewusst nicht durch eine zyklische Gleichheit ersetzt. Deshalb ist ein kurzer Batterie-Testzeitraum keine nachgewiesen wiederholbare Jahresbetriebsperiode. Seine Hochrechnung wird in den Metadaten als `finite_period_annualization_with_original_battery_boundary` ausgewiesen. Bei kompletter Kalenderabdeckung bleibt die Kennzeichnung des historischen Jahres bestehen.

Der physische Strombus lautet:

```text
PV-Eigenzufuhr + Wind-Eigenzufuhr + Netzimport + Batterieentladung
    = Elektrolyse + Verdichtung + Batterieladung
```

Die vorhandene H₂-Systemgrenze enthält keine Stromexportvergütung. Die Batterie ist an diesen vorhandenen Bus angeschlossen; dies ist keine vollständige Übernahme des Ammoniak-Energiesystems. Das Originalrepository wird nicht editiert.

**Separates Herkunftskonto:** Für S1/S2 gibt es qualifizierte Ladeenergie, Entladeenergie und einen qualifizierten Bestand, jeweils nichtnegativ und durch den entsprechenden physischen Wert begrenzt. Der Bestand führt dieselben Lade-, Entlade- und Standby-Verluste mit. In der ersten Originalstunde sind alle drei qualifizierten Größen null: Die zum Anfangsbestand gehörende Herkunft ist nicht belegt. Später gilt:

```text
Q_t = (1 - sigma*dt)*Q_(t-1) + eta_ch*C_qual,t*dt - D_qual,t*dt/eta_dis
Summe(PV-Erzeugung + Wind-Erzeugung + D_qual*dt)
    >= Summe(Elektrolyse + Verdichtung + C_qual*dt)
```

Die Summen gelten über den lokalen Monat in S1 und über die physische Stunde in S2. So wird qualifizierte Ladeenergie in ihrer Ladekorrelationsperiode berücksichtigt und kann später nur nach Verlusten ausgebucht werden. Die Zuordnung ist ein rechnerisches Herkunftskonto, keine Messung der Stromherkunft am Mischbus. Es gibt keine doppelte Gutschrift für dieselbe qualifizierte Ladeenergie als unmittelbaren Prozessbedarf. In S0/S3 erfolgt kein Anspruch über dieses Konto. Anforderungen an neue Speicher, Netzanschlusspunkt, Zusätzlichkeit, Geografie und Vertragsnachweise werden dadurch nicht vollständig geprüft; Art. 6 wurde gezielt in Q002/Q060 abgeglichen. Eine Zertifizierung wird nicht behauptet.

**Originalparameter, lokal geprüft; CAPEX vorläufig genehmigt, vollständiger Standortvertrag offen:**

| Originalfeld / Fundstelle | Unveränderter Wert | Bedeutung / Status |
|---|---|---|
| `bat_en_capex`, Blatt `costs`, Zeile 9 | 560 kEUR/MWh (= 560 EUR/kWh) | Q015; vorläufig genehmigt, EUR 2025 laut visuell geprüftem Tabellenkopf Q005, Tabelle 2; Herkunftsgrenzen in B6; keine Preisjahrumrechnung |
| `bat_p_capex`, Zeile 12 | 100 kEUR/MW (= 100 EUR/kW) | Q016 → Q046; vorläufig genehmigt, Zahlenabweichung der Vorquelle in B6 |
| `bat_en_om`, `bat_p_om`, Zeilen 10/13 | je 0,02/a des jeweiligen Investitionswerts | Q016 |
| Energie-/Leistungslebensdauer, Zeilen 11/14 | 13 / 20 Jahre | Q016 |
| `project_lt`, Zeile 2 | 30 Jahre | Projektzeit des Originals |
| `bat_eff_ch`, `bat_eff_dis`, Zeilen 20/19 | je 0,954 | Wirkungsgrade der Originalgleichungen; Produkt 0,910116 |
| `bat_dis_loss`, Zeile 21 | 0,00054 je einstündigem Schritt | Verwendung exakt wie im Originalcode; Einheit je Stunde in Q046, Tabelle 1, bestätigt |
| SOC-Grenzen, Zeilen 16/17 | etwa 0,035 / 0,965 | Zellwerte werden nicht durch `bat_dod` oder einen gerundeten Gesamtwirkungsgrad ersetzt |
| `max_bat`, Originaladapter | 3.000 MW und 3.000 MWh | `st_max=150`, Multiplikation mit 20; gleiche numerische Obergrenze in zwei getrennten Einheiten |
| `bat_dod=0,93`, `bat_re=0,91`, Zeilen 15/18 | dokumentierte Hilfswerte | Keine zusätzlichen Gleichungen daraus erfunden |

Das Kostenmodul erhält die Originalarithmetik von `calc_crf` und `rep_annual_int`, inklusive Ersatzanteil 0,75 und Restwertregel. Sechs getrennte Kostenpositionen werden exportiert: Kapital, Ersatz und fixe OPEX für Energie- und Leistungsteil. Dies prüft die Rechnung; es entscheidet weder Preisjahr noch Zinswert. Die Originaldatenbank enthält als nominal nach Steuern bezeichnete WACC (Q061). Das aktive H₂-Modell verwendet reale WACC. Die vorläufige CAPEX-Übernahme ersetzt keine Entscheidung über den **Umgang mit unterschiedlichen Preisbasen und die reale versus nominale Finanzierung**. Diese Punkte bleiben für den vollständigen Standortvertrag offen; ein pauschaler oder aus anderen Komponenten abgeleiteter Batteriezinssatz wurde nicht eingesetzt. Die historischen Zeitreihen 2024, die reale Geldbasis EUR 2023 und der bisherige Finanzierungsproxy 2021 sind verschiedene Jahresrollen. Ein CSV-Zeitstempel ersetzt keine Kostenpreisangabe.

**Pipeline und Anzeige:** Runner speichern die Batteriekonfiguration einschließlich Herkunftsangaben, Optimierungsklasse und MIP-Gap; Batterieschema `ammonia-battery-h2-1`, Laufmetadaten bei Batterie Version 1.8. Sensitivitäts-Basissnapshots und Wiederverwendung enthalten den Batterievertrag. Explizite gemeinsame WACC-Variationen berücksichtigen auch den Batteriezinssatz. Die GUI-/PNG-Auswertung ergänzt Batterie-MW, nominale MWh, Lade-/Entladeenergie, Verluste, Bestand und Kosten. Am Mischbus wird lokale EE-Zufuhr auf den gesamten Verbrauch einschließlich Batterieladung bezogen; sie wird nicht als direkter EE-Anteil am Elektrolyseur ausgegeben. Die ausführliche interaktive Quellenpipeline C1/C2 bleibt ein eigener offener Arbeitsschritt.

**Prüfumfang:** Ausschließlich künstliche kurze Softwarefälle. Enthalten sind S0–S3, Netzladung, negative Preise, Nullkapazitätsrückfall, Verlust-/SOC-/Endbedingungen, Monatswechsel, qualifizierter Anfangsbestand, Exportmanipulation, Originalkostenfunktionen sowie Ausführung des tatsächlichen Original-Batterieabschnitts gegen den Adapter. Beide Solver werden verglichen. Der gesonderte technische Prüfbeleg unter `literatur/materialien/batterie_integration_20261020/technical_receipt.json` enthält den abschließenden Teststand und die Hashprüfung geschützter Originaldateien. Softwaretests sind keine externe Parameterverifikation, kein empirischer Nutzenbeleg und kein Jahreslaufnachweis. Die CAPEX-Festlegung wurde anschließend vorläufig genehmigt; vollständiger Standortvertrag und B4 bleiben offen.


### B6. Herkunft der vorläufigen CAPEX, geprüft am 20.10.2026

Die Kette ist jetzt über die Originalzellen hinaus bibliografisch dokumentiert: `h2_battery_cost_basis.json` → Ammoniak-Kostenblatt → Q005, Tabelle 2 (S. 4763) → Q015 bzw. Q046. Q016 ist ein historischer Alias von Q046. Der [Quellennachtrag](Quellen.md#capex-quellenprüfung-20102026) enthält die konkreten Originalfundstellen und den [technischen Prüfbeleg](literatur/materialien/batterie_capex_quellen_20261020/review.json).

Die unmittelbare Übernahme der 560 EUR/kWh und 100 EUR/kW ist durch Q005 belegt. Bei den zitierten Vorquellen bleiben jedoch drei Punkte offen: die Rundungs-/Übernahmerechnung des Energiepreises, die abweichende Leistungs-CAPEX-Zahl und die Trennung zwischen Batteriepaket und vollständigen Systemkosten. Der Quellenpfad über Q062 macht einen möglichen überlappenden Kostenansatz prüfpflichtig; ein Fehler ist damit nicht nachgewiesen. Die genehmigten vorläufigen Parameter werden nicht eigenmächtig korrigiert.

Für C2a muss deshalb neben jeder Quelle der **Prüfstatus der jeweiligen Übernahmeverbindung** sichtbar sein: bibliografisch identifiziert, Tabellenwert bestätigt, Umrechnung reproduziert oder noch offen. Die in Q005 deklarierte EUR-2025-Basis ist belegt; eine vollständige Rekonstruktion der Preisjahrumrechnung aus den Vorquellen ist dies nicht. Neue Quellenprüfung ist kein neuer Solverlauf.

## 6. C – Interaktiver wissenschaftlicher Rechenweg in der GUI

### C1. Zwei klar bezeichnete Ansichten

**„So funktioniert das Modell“** erläutert den implementierten allgemeinen Ablauf. **„Rechenweg dieses Ergebnisses“** zeigt die tatsächlich verwendete Ausführung mit Standort, Profil, Szenario, Solver, Varianten, eigener Basis und Versionen. Vorgeschlagen ist eine Ansicht innerhalb von Analyse und Quellen; die fünf bestehenden Hauptbereiche bleiben bestehen.

Von „Schritt 0“ bis zum Ergebnis umfasst die Darstellung: Forschungsfrage/Versuchsdesign → Originalquellen → Zeit-/Raum-/Einheitenprüfung → Wetter zu PV-/Windprofilen, Preise zur Geldbasis, Emissionsfaktoren und Nachfrage → freigegebene Stundeninputs/Konfiguration → Vorabprüfung → eingefrorener Auftrag → native Modellgleichungen/Solver → Ergebnisse → unabhängige Prüfung → Kennzahlen/Diagramme/Export. Physischer Energiefluss und Daten-/Rechenfluss werden jeweils passend beschriftet.

**Tatsächlicher heutiger GUI-Pfad:** `model_adapter` → Vorabprüfung → `jobs` mit eingefrorenen Belegen → `run_h2_sensitivity.py` auch bei einer Basis ohne Varianten → native Szenarien-/Einzelfallrunner → Modellkern → unabhängiger Validator → Ergebnisloader → GUI-Darstellung. Wetterbeschaffung und Inputaufbereitung werden beim normalen Berechnenknopf nicht erneut ausgeführt. Solche Knoten heißen daher „für diesen Lauf wiederverwendet“, nicht „gerade berechnet“.

Namibia bekommt seinen eigenen TMY-/Legacy-Pfad. Neue dynamische Faktoren und Batterie bleiben bis zu ihrer tatsächlichen Verwendung als geplant bzw. nicht freigegeben gekennzeichnet. Nicht benutzte Solver und optionale Zweige werden nicht als ausgeführt dargestellt.

### C2. Was ein Klick erklärt

Jeder Knoten zeigt zunächst in verständlicher Sprache **Was passiert hier? Warum ist es nötig? Welche Modellgröße beeinflusst es?** Darunter folgen die tatsächlichen Eingänge/Ausgänge, Einheit und Jahresrolle, Gleichung mit Variablenerklärung, Originalwert/eigene Umrechnung/Annahme/Ergebnis, Quelle mit Register-ID und Fundstelle, verwendete Codefunktion/Version, Dateinachweise und konkrete Grenzen.

Wesentliche Beispiele sind Ertragsprofil und Kapazitätsfaktor, lokale Nachfragefenster, Preisdeflation, getrennte betriebliche/regulatorische Bewertung, Energiebilanz, Speicherzustand, Annuität und LCOH. Fachliche Gleichungen erklären den nativen Kern; die GUI erhält keine zweite Optimierungsimplementierung.

Vorgeschlagenes minimales Datenmodell:

```text
Kontext: schema_version, mode, study/site/profile/scenario,
         case_id, execution_id, result_directory, context_hash, year_roles
Knoten: id, kind, explanation, implementation_status,
        inputs/outputs, fields(value/unit/year_role/basis/origin),
        formulas(expression/code_symbol/code_hash), source_refs,
        evidence(path/hash/status), limitations
Kante: source, target, relation, artifact_refs, transformation, evidence_status
Status getrennt: artifact_integrity, source_review, execution, solver, validation
```

Quellen zuerst aus der ausgewählten nativen Ausführung, Metadaten und eingefrorenen Belegen rekonstruieren. Die heutige allgemeine Quellenansicht mit D0-Standard darf keine scheinbaren Laufquellen für D1/D2 oder Sensitivitätsfälle liefern. Fehlende Registerzuordnungen und fehlende historische Codebelege bleiben sichtbar.

### C2a. Gesicherte Anforderungen für die spätere vollständige Pipeline, 20.10.2026

Die vorläufige CAPEX-Entscheidung und alle Batterieanschlüsse müssen in der späteren Darstellung nachvollziehbar bleiben. Der Parameterbeleg `input_data/h2_battery_cost_basis.json` ist derzeit dokumentiert, aber noch kein Laufinput. Sobald daraus eine aktive Konfiguration entsteht, müssen der gewählte Lauf und sein eingefrorener Auftrag genau diese Fassung mit Hash nachweisen.

| Knoten / Zusammenhang | Verpflichtende Erklärung und Nachweise |
|---|---|
| Originalquelle → CAPEX | Original-Ammoniakdatei, Blatt `costs`, B9/I9 und B12/I12, Quellen-IDs Q005/Q015/Q016 und SHA-256; lokale Zellprüfung und offene externe Literaturprüfung getrennt anzeigen. |
| Einheiten → Investition | 560 kEUR/MWh → 560.000 EUR/MWh = 560 EUR/kWh; 100 kEUR/MW → 100.000 EUR/MW = 100 EUR/kW. Investition = Energiepreis × MWh + Leistungspreis × MW. Keine pauschale Batterie-Einheitszahl. |
| Jahresrollen / Entscheidung | Zeitreihen 2024, H₂-Geldbasis EUR 2023, Batterie-Referenz 2025, bisheriger Finanzierungsproxy 2021. CAPEX vorläufig genehmigt; keine Deflation durchgeführt; die endgültige Preisbasis und Batteriefinanzierung bleiben offen. |
| Finanzierung → Jahreskosten | Tatsächlich gewählten Zinssatz samt real/nominal, Standort, Quelle und Freigabe zeigen. Originalfunktionen `calc_crf`/`rep_annual_int`, Ersatzanteil 0,75, Restwert, Lebensdauern und sechs jährliche Kostenpositionen bis zur Zielfunktion und LCOH verfolgen. |
| Strombus → Batterie → Prozess | PV, Wind und Netz dürfen laden. MW und MWh, Lade-/Entladeausschluss, Wirkungsgrade, Standby-Verlust, SOC sowie ursprünglicher Selbstbezug der ersten Stunde und Endungleichung erklären. H₂-Speicher getrennt darstellen. |
| Herkunftskonto → S1/S2 | Qualifizierte Ladung, Bestand, Verluste und spätere Entladung mit Monats-/Stundenbezug; keine EE-Gutschrift für unbelegten Anfangsbestand. Physische Stromflüsse und regulatorische Mengenzuordnung getrennt erklären; Grenzen des RED-Nachweises sichtbar halten. |
| Netzbezug → Emissionsbewertung | Tatsächlich verwendete Stundenreihe, Faktorquelle, Zeitzuordnung und Bilanzgrenze zeigen; methodische Festlegungen ausschließlich aus `DYNAMISCHE_EMISSIONEN.md` referenzieren. |
| Auftrag → Solver → Prüfung → Grafik | GUI-Vorabprüfung, eingefrorene Inputs/Code, tatsächlicher Runner, LP/MILP, Solverstatus/MIP-Gap, unabhängige Bilanzprüfung und dieselbe Fallbindung für Kennzahlen, Diagramme und Export. |

Für jeden Knoten sind **vorläufig dokumentiert**, **technisch implementiert**, **in diesem Lauf verwendet** und **geprüft** verschiedene Angaben. Die vollständige Visualisierung ist ein späterer Arbeitsschritt; dieser Eintrag belegt ihre Anforderungen, nicht ihre Umsetzung.

### C3. Wahrheit der Anzeige und Abnahme

Eine Datei mit passendem Hash ist kein Originalquellenreview. Ein gespeicherter Prüfbericht ist keine beim Anzeigen neu ausgeführte Prüfung. Ein gespeichertes `running` beweist keine aktuelle Prozessaktivität. Diese Aussagen erhalten getrennte Statusfelder. Die Prozessanzeige verwendet künftig denselben U3-Zustandsdienst wie die übrige GUI; es entsteht keine zweite Überwachung.

Bei fehlenden oder veränderten Belegen bleiben vorhandene Ergebnisse mit konkreter Einschränkung lesbar. Unterschiedliche Ausführungen werden nicht zusammengemischt. Ein aktueller neuerer Code macht einen unveränderten historischen Lauf nicht automatisch falsch. Kontextwechsel aktualisieren Knoten, Werte und Downloads gemeinsam.

Abnahmefälle: vorhandener EU-D0-Lauf; D1/D2; Namibia; ein numerischer Sensitivitätspunkt mit eigener Basis; dynamische Neubewertung; später Batterie; fehlende Datei; falscher Hash; offene Quelle; Teilvalidierung; abgebrochener Auftrag. Jede Ergebnisgröße muss bis zum tatsächlichen Input verfolgt werden können. Anklicken und Export starten keine Optimierung. Graph, Tabelle, Grafik und Download beziehen sich auf denselben Fall. Tastaturbedienung, Lesbarkeit und Export werden unter U4 geprüft.

## 7. Geplantes Vergleichsprogramm und Umfangskontrolle

Die erste Emissionsbewertung verwendet vorhandene Dispatchdaten; sie benötigt keine neue Kostenoptimierung. Danach folgen kleine Batterieprüfungen. Jahresfälle werden erst nach Daten- und Modellfreigabe festgelegt.

Eine mögliche spätere Stufung ist zunächst D0, Hamburg/Huelva, S0/S1/S2 mit/ohne Batterie; D1/D2 werden erst nach einem erfolgreichen Pilot und begründetem Analyseziel ergänzt. Dies ist eine Umfangsempfehlung, kein freigegebener Versuchsplan. Die Fallzahl wird aus den tatsächlich gewählten Dimensionen berechnet. Statische/dynamische Neubewertungen desselben Dispatchs zählen nicht als zusätzliche Optimierungen. Ein Vergleich mehrerer Faktoren ist keine reine OAT-Studie.

Für einen zeitlichen Bewertungseffekt werden dieselben Netzimporte und dieselbe Bilanzmethode verwendet. Für einen Batterieeffekt werden Fälle unter gleicher Emissionsmethode und gleichem übrigen Modellkontext verglichen. Ein Unterschied zwischen EEA-Altbilanz und neuer Methode wird gesondert ausgewiesen. Keine erwarteten Vorteile werden als bereits berechnetes Ergebnis dokumentiert.

## 8. Nächster Arbeitsblock und Abnahme

Für dynamische Emissionen gelten die konkreten offenen Belege und Abnahmekriterien in [DYNAMISCHE_EMISSIONEN.md, §9](DYNAMISCHE_EMISSIONEN.md#freigabe). Originaldaten und generischer Prüfer liegen vor; neue Faktoren und Ergebnisse sind noch nicht freigegeben. Parallel kann B1 die Originalquellen des Batterieblatts auflösen; C1 kann den GUI-Datenvertrag anhand eines vorhandenen Ergebnisses entwerfen. Die übrigen Batterie-/GUI-Pakete aus §§5–7 bleiben erhalten. Neue wissenschaftliche Annahmen sind vor ihrer Verwendung ausdrücklich zu entscheiden.


### B7. GUI-Anschluss und Finanzierungsentscheidung, 20.10.2026

Die H₂-Finanzierungssätze sind ausdrücklich auch für die Batterie genehmigt: 3,30 %/a real in Hamburg und 5,35 %/a real in Huelva. Das ausführbare neue EU-Batteriepaket übernimmt die originalen technischen Parameter und die vorläufigen CAPEX ohne Preisjahrumrechnung. Die GUI reicht das gewählte JSON durch die vorhandene Vorprüfung und eingefrorene Auftragskopie an den nativen Solver weiter. Die ursprüngliche Standortdatei ohne Batterie bleibt verfügbar. Bei Finanzierungssensitivitäten wird die Batterierate mitvariiert; Vergleichsidentitäten enthalten jetzt auch die Batterieparameter.

Die fehlende Aktivierung aus B5/B6 ist damit fachlich durch den neuen Auftrag konkretisiert. Eine optimale Batteriegröße darf null sein: Die Optimierung erzwingt keine Investition. Gesamt-LCOH mit Batterie werden vorläufig mit gemischten Preisständen berechnet und als solche gekennzeichnet. Kostenherkunft und mögliche Abgrenzungslücken aus B6 sind nicht gelöst. Stundenkonto und Prüfstand: [DYNAMISCHE_EMISSIONEN.md](DYNAMISCHE_EMISSIONEN.md). Die vollständige interaktive Pipeline bleibt der anschließende Auftrag; der jetzige Anschluss bewahrt dafür Laufkonfiguration, Quellenverweise, stündliche Konten und Prüfpfad.



## C1–C3 / C2a: GUI-Pipeline implementiert, 21.10.2026

Die allgemeinen und ausführungsgebundenen Rechenwege sind in Analyse und Quellen umgesetzt. Die Darstellung verwendet einen gemeinsamen fallabhängigen Vertrag und ein lesendes Inventar sämtlicher registrierter und physisch vorhandener Pfade; sie erzeugt keine Kombinationen oder Solverläufe. 25 Knoten erklären tatsächliche Eingaben, Kosten/Finanzierung, nativen Kern, Solver, Export, Prüfung und Kennzahlen. Der normale GUI-Auftrag verwendet den Sensitivitätsrunner mit direktem Einzelrunner-Aufruf; der eigenständige Szenarienrunner wird nur als eigener unterstützter Pfad erklärt.

Die früheren Angaben in C2a zur noch offenen Batterieaktivierung/-finanzierung dokumentieren den damaligen Planungsstand. Im Ergebnisweg stammen Werte aus dem ausgewählten Laufvertrag; im konfigurierten EU-Weg aus dem ausdrücklich gewählten aktuellen Design. Der ursprüngliche Kostenherkunftsbeleg wird nicht mit einer ausgeführten Standortkonfiguration gleichgesetzt. Fehlende historische Code-/Quellenbelege bleiben offen. Fachfortschritt zu Emissionen bleibt ausschließlich in DYNAMISCHE_EMISSIONEN.md.

[Installierter Umfang, Inventar, reale Abnahme und Grenzen](gui/GUI_PIPELINE_ABNAHME.md). Keine neue Batterie-Wirtschaftlichkeitsuntersuchung und keine pauschale U3/U4-Gesamtabnahme.
