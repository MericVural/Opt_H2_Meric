"""AppTest checks on real stored H2 cases; every solver/process start is blocked.

Run only with the GUI interpreter outside the Windows socketpair sandbox.
The wrapper hosts the unmodified staged pipeline_view.render with real registry
and model contracts, without starting or editing the active local GUI.
"""
from __future__ import annotations

import faulthandler
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import time
import traceback
from unittest.mock import patch
import zipfile

base = Path(__file__).parents[1]
root = Path(r"C:\Forschungsarbeit\Opt_H2_Meric-h2")
sys.path.insert(0, str(base / "staged"))
sys.path.append(str(root))
os.environ["H2_REPO_ROOT"] = str(root)
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
faulthandler.enable(all_threads=True)
faulthandler.dump_traceback_later(45, repeat=True)

import pandas as pd
from streamlit.testing.v1 import AppTest
from streamlit.runtime.memory_media_file_storage import MemoryMediaFileStorage
from gui import jobs, model_adapter

captured: dict[str, bytes] = {}
launches: list[dict] = []
report = {"kind": "real_project_pipeline_ui_cases", "solver_calls": 0, "process_launch_attempts": launches,
          "tests": [], "warnings": [], "exceptions": [], "scope": "Unmodified pipeline_view.render in an AppTest-only host; active GUI untouched."}
original_storage_load = MemoryMediaFileStorage.load_and_get_id


def guard(*args, **kwargs):
    launches.append({"args": str(args)[:700], "kwargs": str(kwargs)[:300]})
    raise AssertionError("UI interaction attempted a forbidden process/model launch.")


def capture(storage, path_or_data, mimetype, kind, filename=None):
    if filename:
        captured[filename] = path_or_data if isinstance(path_or_data, bytes) else Path(path_or_data).read_bytes()
    return original_storage_load(storage, path_or_data, mimetype, kind, filename)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def widget(at, kind, label):
    matches = [w for w in getattr(at, kind) if w.label == label]
    assert len(matches) == 1, (kind, label, [(w.label, w.key) for w in getattr(at, kind)])
    return matches[0]


def run(at, step):
    captured.clear()
    start = time.monotonic()
    at.run(timeout=60)
    errors = [e.message for e in at.exception]
    warnings = [e.value for e in at.warning]
    report["warnings"].append({"step": step, "messages": warnings})
    assert not errors, {"step": step, "errors": errors}
    assert not launches, launches
    print("UI_STEP", step, round(time.monotonic() - start, 3), "warnings", len(warnings), flush=True)
    return at


def pipeline_download():
    choices = [(name, value) for name, value in captured.items() if name.startswith("h2_pipeline_") and name.endswith(".json") and name != "h2_pipeline_inventar.json"]
    assert len(choices) == 1, list(captured)
    name, data = choices[0]
    document = json.loads(data)
    zipped = next(data for name, data in captured.items() if name.startswith("h2_pipeline_") and name.endswith(".zip"))
    with zipfile.ZipFile(io.BytesIO(zipped)) as archive:
        assert json.loads(archive.read("pipeline.json"))["context_hash"] == document["context_hash"]
        assert {"pipeline.json", "knoten.csv", "kanten.csv", "parameter.csv", "dateibelege.csv"}.issubset(archive.namelist())
    return document


def create(study="eu_2024", site="huelva_la_rabida", requested=None):
    at = AppTest.from_file(str(base / "qa/ui_case_app.py"), default_timeout=60)
    at.session_state["qa_study"] = study
    at.session_state["qa_site"] = site
    if requested:
        at.session_state["pipeline_requested_result"] = str(requested)
    return at


def record(name, document, at, extra=None):
    report["tests"].append({"name": name, "passed": True, "context": document["context"],
        "context_hash": document["context_hash"], "mode": document["mode"],
        "downloads": [{"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()} for name, data in captured.items()],
        "selectboxes": [{"label": e.label, "value": str(e.value)} for e in at.selectbox], **(extra or {})})


def main():
    huelva = root / "outputs_h2/gui_runs/20261019_200910UTC_4d3a15324dc4/runs/000_D0/runs/baseline/reference"
    namibia = root / "outputs_h2/namibia_case_study/sensitivity_step14/runs/wind_capex_quarter/reference"
    baseline = root / "outputs_h2/namibia_case_study/sensitivity_step14/runs/baseline/reference"
    gurobi = root / "outputs_h2/step9_namibia_red_monthly_168_gurobi"
    observed = [p / "run_metadata.json" for p in (huelva, namibia, baseline, gurobi)]
    before = {str(path): sha(path) for path in observed}
    patches = [patch("subprocess.run", guard), patch("subprocess.Popen", guard),
               patch.object(jobs, "submit_job", guard), patch.object(jobs, "prepare_job", guard),
               patch.object(jobs, "start_job", guard), patch.object(model_adapter, "_core_request", guard),
               patch.object(MemoryMediaFileStorage, "load_and_get_id", capture)]
    from contextlib import ExitStack
    with ExitStack() as stack:
        for item in patches:
            stack.enter_context(item)
        at = create()
        at.session_state["qa:eu_2024:huelva_la_rabida:pipeline_profile"] = "D2"
        run(at, "Huelva configured D2")
        configured = pipeline_download()
        assert configured["mode"] == "configured"
        assert configured["context"]["site_id"] == "huelva_la_rabida"
        assert configured["context"]["profile"] == "D2"
        assert not configured["summary"], "Configured D2 must not invent solver results."
        record("Huelva D2 configured and coherent JSON/ZIP exports", configured, at)

        at.session_state["pipeline_requested_result"] = str(huelva)
        run(at, "Huelva actual saved D0")
        actual = pipeline_download()
        assert actual["mode"] == "result" and actual["context"]["result_directory"] == str(huelva)
        assert actual["context"]["profile"] == "D0", "Actual D0 must replace configured D2 everywhere."
        assert actual["context_hash"] != configured["context_hash"]
        native = pd.read_csv(huelva / "summary.csv").iloc[0]
        assert abs(float(actual["summary"]["lcoh_eur_per_kg_h2"]) - float(native["lcoh_eur_per_kg_h2"])) < 1e-10
        record("Huelva exact stored execution replaces configured D2 context", actual, at)

        widget(at, "checkbox", "Native Stundenreihe für diese Ausführung laden").set_value(True)
        run(at, "Huelva load whole dispatch before slice")
        widget(at, "selectbox", "Welche Bilanz verfolgen?").set_value("H₂-Produktion, Lieferung und Bestand")
        widget(at, "slider", "Erste angezeigte Stunde (ab 0)").set_value(24)
        widget(at, "select_slider", "Ausschnitt [h]").set_value(24)
        run(at, "Huelva hourly slice and CSV download")
        sliced = pipeline_download()
        hour_name, hour_data = next((name, data) for name, data in captured.items() if name.startswith("pipeline_stunden_") and name.endswith(".csv"))
        table = pd.read_csv(io.BytesIO(hour_data), encoding="utf-8-sig")
        original = pd.read_csv(huelva / "hourly_operation.csv").iloc[24:48]
        assert len(table) == 24
        assert pd.to_datetime(table.timestamp, utc=True).tolist() == pd.to_datetime(original.timestamp, utc=True).tolist()
        assert all(abs(float(a) - float(b)) < 1e-9 for a, b in zip(table.h2_demand_kg, original.h2_demand_kg))
        assert sliced["context_hash"] == actual["context_hash"]
        assert sliced["context_hash"][:12] in hour_name
        record("Huelva 24-hour saved-dispatch slice and exact CSV export", sliced, at, {"slice_start": 24, "slice_hours": 24})

        nt = create("namibia", "namibia", namibia)
        run(nt, "Namibia actual wind CAPEX OAT")
        variant = pipeline_download()
        assert variant["context"]["result_directory"] == str(namibia)
        assert variant["context"]["site_id"] == "namibia"
        assert any(str(baseline) in e.value for e in nt.caption), "Own saved baseline must be displayed."
        assert not any("eigene Basisfall ist nicht eindeutig" in e.value for e in nt.warning)
        delta_tables = [e.value for e in nt.dataframe if {"Größe", "Basis", "Variante", "Änderung"}.issubset(e.value.columns)]
        assert len(delta_tables) == 1
        lcoh = delta_tables[0].loc[delta_tables[0]["Größe"].eq("lcoh_eur_per_kg_h2")].iloc[0]
        native_base = pd.read_csv(baseline / "summary.csv").iloc[0]
        native_variant = pd.read_csv(namibia / "summary.csv").iloc[0]
        assert abs(float(lcoh["Basis"]) - float(native_base.lcoh_eur_per_kg_h2)) < 1e-10
        assert abs(float(lcoh["Variante"]) - float(native_variant.lcoh_eur_per_kg_h2)) < 1e-10
        assert abs(float(lcoh["Änderung"]) - float(native_variant.lcoh_eur_per_kg_h2 - native_base.lcoh_eur_per_kg_h2)) < 1e-10
        record("Namibia wind CAPEX OAT with own exact stored baseline", variant, nt, {"baseline": str(baseline), "lcoh_delta": float(lcoh["Änderung"])})

        nt.session_state["pipeline_requested_result"] = str(gurobi)
        run(nt, "Historical Gurobi 168h selectable")
        historical = pipeline_download()
        assert historical["context"]["result_directory"] == str(gurobi)
        assert historical["summary"]["solver_name"] == "gurobi"
        assert int(historical["metadata"]["input"]["number_of_hours"]) == 168
        assert "historical_unregistered" in widget(nt, "multiselect", "Ergebnisbestände").value
        assert historical["context_hash"] != variant["context_hash"]
        record("Historical Gurobi 168h independently selectable", historical, nt)

    after = {str(path): sha(path) for path in observed}
    assert before == after
    report.update(passed=True, native_metadata_before=before, native_metadata_after=after,
                  native_metadata_unchanged=True, solver_calls=0,
                  active_gui_untouched=True,
                  downloads_tested="Actual Streamlit in-memory download payloads parsed for JSON/ZIP/CSV; browser save-dialog interaction is outside AppTest.")


started = time.monotonic()
try:
    main()
except BaseException as exc:
    report.update(passed=False, failure=str(exc), traceback=traceback.format_exc())
    print(report["traceback"], flush=True)
finally:
    report["elapsed_seconds"] = time.monotonic() - started
    report["pipeline_view_sha256"] = sha(base / "staged/gui/pipeline_view.py")
    (base / "qa/ui_cases.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    faulthandler.cancel_dump_traceback_later()
    print("UI_CASES_RESULT", report.get("passed"), "completed", len(report["tests"]), flush=True)
sys.exit(0 if report.get("passed") else 1)
