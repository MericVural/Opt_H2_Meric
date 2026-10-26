# Zusätzliche UI-Abnahme mit realen Projektfällen

Am 21.10.2026 ausgeführt mit dem vorhandenen GUI-Interpreter `.venv-gui/Scripts/python.exe`, außerhalb der Socketpaar-Beschränkung der Sandbox. Die aktive lokale GUI und das aktive Repository wurden nicht verändert.

**Ergebnis: 5/5 Abnahmepunkte bestanden, sechs Renderläufe ohne Ausnahme, Exitcode 0, Gesamtdauer 16,063 s.** Der Testhost ruft die unveränderte gestagte `pipeline_view.render` mit echter Registry und echten Laufdateien auf. Der separate Root-Smoke deckt zusätzlich die Einbettung in `gui/app.py` ab. Der genaue Code und die Datenbindungen stehen in [ui_cases.py](ui_cases.py), [ui_case_app.py](ui_case_app.py) und [ui_cases.json](ui_cases.json).

Geprüft wurden:

1. **Huelva, konfiguriertes D2:** Standort und Profil stehen im Pipelinekontext. Die Ansicht enthält keine erfundenen Solverergebnisse. Der tatsächlich für Streamlit bereitgestellte JSON-Download und das JSON im ZIP tragen dieselbe Kontext-ID; die erwarteten Tabellen liegen im ZIP.
2. **Wechsel zu Huelvas gespeichertem D0-S0-Lauf:** Alle Auswahlschritte folgen der konkreten Ablage `20261019_200910UTC_4d3a15324dc4/.../baseline/reference`. D2 wird durch D0 ersetzt; die Kontext-ID wechselt. Der angezeigte native LCOH stimmt mit `summary.csv` überein.
3. **Huelva-Stundenausschnitt:** Nach Laden der ganzen gespeicherten Zeitreihe wird ein Ausschnitt von 24 Stunden ab Index 24 gewählt. Der tatsächliche Streamlit-CSV-Download enthält genau die entsprechenden 24 UTC-Zeitstempel und H₂-Liefermengen der nativen Stunden-CSV. Die zugehörige Kontext-ID bleibt identisch mit der ausgewählten Ausführung.
4. **Namibia-Wind-CAPEX-Sensitivität:** `sensitivity_step14/runs/wind_capex_quarter/reference` zeigt seinen eigenen gespeicherten `runs/baseline/reference`-Basisfall. Basis-LCOH, Varianten-LCOH und deren Differenz stimmen mit den jeweiligen nativen Summaries überein. Es wird kein heutiger Standardbasisfall ergänzt.
5. **Historischer Gurobi-Fall:** `step9_namibia_red_monthly_168_gurobi` ist über den historischen Bestand als eigenständige Ausführung auswählbar. Die Darstellung zeigt tatsächlich Gurobi und 168 Stunden und übernimmt nicht die Kontext-ID der zuvor ausgewählten Jahressensitivität.

Die UI-Prüfung verwendet keine künstlichen wissenschaftlichen Daten. Downloadpayloads werden über die originale Streamlit-Medienspeicherung abgegriffen und als JSON, ZIP bzw. CSV eingelesen. Der Browser-Speicherdialog und ein tatsächlicher HTTP-Download sind durch AppTest nicht abgedeckt.

Während sämtlicher Render-, Auswahl- und Exportaktionen sperren Testguards `subprocess.run`, `subprocess.Popen`, die bekannten Jobstartfunktionen und den nativen Modelladapter-Aufruf. **Kein Startversuch wurde beobachtet; 0 Solveraufrufe.** Die vier ausgewählten nativen Metadaten einschließlich Sensitivitätsbasis besitzen vor und nach dem Test identische Hashes. Die Metadatenhashes und Downloadhashes stehen im JSON-Nachweis.

Alle Huelva-Schritte waren ohne fachliche Warnanzeige. Namibia-Sensitivität und historischer Gurobi-Fall zeigten jeweils die beiden zutreffenden Grenzen: keine eindeutig laufgebundene historische Modellcodekopie und kein ausdrücklich im Lauf verzeichneter ursprünglicher Quellen-Sidecar. Diese fehlenden Nachweise wurden nicht als UI-Fehler unterdrückt und nicht durch heutigen Code ersetzt. Beim programmgesteuerten Ergebniswechsel protokollierte Streamlit außerdem seinen Hinweis auf einen Widgetdefault bei gleichzeitig gesetztem Session-State; es entstand keine Ausnahme und keine fehlerhafte Fallbindung.

Ausgeführter Befehl:

```powershell
$env:PYTHONIOENCODING='utf-8'
$env:PYTHONDONTWRITEBYTECODE='1'
& 'C:\Forschungsarbeit\Opt_H2_Meric-h2\.venv-gui\Scripts\python.exe' -B -u 'C:\Users\meric\OneDrive - Students RWTH Aachen University\Dokumente\ChatGPT\Forschungsarbeit\pipeline_work\qa\ui_cases.py'
```

