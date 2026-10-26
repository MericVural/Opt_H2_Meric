"""Actual provider files plus explicitly marked structural software fixtures."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path

import pandas as pd
import pytest


ROOT = Path(os.environ.get("H2_PIPELINE_REAL_ROOT",r"C:\Forschungsarbeit\Opt_H2_Meric-h2"))
RAW = ROOT/"outputs_h2/eu_case_studies/historical_2024/step19/raw"


@pytest.fixture(scope="module")
def module():
    source = Path(__file__).resolve().parents[1]/"gui/pipeline_readable_files.py"
    spec = importlib.util.spec_from_file_location("readable_files_under_test",source)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


@pytest.fixture(scope="module")
def actual_raw():
    if not RAW.is_dir():
        pytest.skip("Actual provider archives unavailable; no invented scientific substitute")
    return RAW


def test_real_weather_json_becomes_labelled_readable_csv_without_preprocessing(module,actual_raw):
    path = actual_raw/"weather/huelva_la_rabida_era5_2024_padded.json"
    raw = path.read_bytes()
    original = json.loads(raw)
    result = module.inspect_file(ROOT,{"path":str(path),"role":"Rohdatei: Wetter","expected_sha256":hashlib.sha256(raw).hexdigest()},preview_rows=7)
    assert result["kind"] == "jsonraw"
    assert result["rows_count"] == len(original["hourly"]["time"])
    assert len(result["preview"]) == 7 and result["preview_truncated"]
    assert result["source_binding"]["integrity"] == "matches"
    assert result["csv_origin"] == "derived_readable_view_not_original_csv"
    assert "Original-JSON" in result["label"]
    converted = pd.read_csv(io.BytesIO(result["csv_bytes"]))
    assert list(converted.columns) == list(original["hourly"])
    assert converted.iloc[0]["time"] == original["hourly"]["time"][0]
    assert converted.iloc[0]["temperature_2m"] == original["hourly"]["temperature_2m"][0]
    assert result["units"] == original["hourly_units"]
    assert path.read_bytes() == raw


def test_real_smard_keeps_negative_values_original_epoch_and_explicit_utc_display(module,actual_raw):
    path = next((actual_raw/"smard/price").glob("4169_DE_hour_*.json"))
    original = json.loads(path.read_text(encoding="utf-8-sig"))
    result = module.inspect_file(ROOT,{"path":str(path),"role":"Rohdatei: Strompreis"})
    assert result["kind"] == "jsonraw"
    converted = pd.read_csv(io.BytesIO(result["csv_bytes"]))
    assert len(converted) == len(original["series"])
    assert converted.epoch_ms.tolist() == [r[0] for r in original["series"]]
    assert converted.value.tolist() == [r[1] for r in original["series"]]
    assert (converted.value < 0).any()
    assert converted.timestamp_utc.iloc[0] == pd.to_datetime(original["series"][0][0],unit="ms",utc=True).isoformat()
    assert "Einheit" in " ".join(result["notes"])


def test_real_ree_keeps_all_provider_series_distinct_without_selecting_model_series(module,actual_raw):
    path = actual_raw/"redata/price/spot600_202401.json"
    original = json.loads(path.read_text(encoding="utf-8-sig"))
    result = module.inspect_file(ROOT,{"path":str(path),"role":"Rohdatei: Strompreis"},preview_rows=3)
    assert result["kind"] == "jsonraw"
    converted = pd.read_csv(io.BytesIO(result["csv_bytes"]),dtype={"series_id":str})
    assert len(converted) == sum(len(s["attributes"]["values"]) for s in original["included"])
    assert set(converted.series_id) == {s["id"] for s in original["included"]}
    selected = original["included"][0]
    row = converted[converted.series_id==selected["id"]].iloc[0]
    assert row["datetime"] == selected["attributes"]["values"][0]["datetime"]
    assert row["value"] == selected["attributes"]["values"][0]["value"]
    assert "nicht jede Reihe" in " ".join(result["notes"])


def test_real_existing_csv_preview_is_bounded_but_original_download_is_byte_identical(module):
    path = ROOT/"outputs_h2/eu_case_studies/historical_2024/dynamic_factors_20261018/released_inputs/hamburg_moorburg_D1_dynamic_factors.csv"
    if not path.is_file():
        pytest.skip("Actual input CSV unavailable")
    result = module.inspect_file(ROOT,{"path":str(path)},preview_rows=4)
    assert result["kind"] == "table" and result["preview_truncated"]
    assert len(result["preview"]) == 4 and result["rows_count"] is None
    assert result["csv_bytes"] == path.read_bytes()
    assert result["csv_origin"] == "original_file"


def test_real_metadata_remains_technical_details_without_data_csv(module):
    path = ROOT/"outputs_h2/namibia_case_study/scenarios_wacc11/S0_reference/run_metadata.json"
    result = module.inspect_file(ROOT,{"path":str(path),"role":"Laufmetadaten"})
    assert result["kind"] == "technical_receipt"
    assert result["preview"] is None and result["csv_bytes"] is None
    assert "model_parameters" in result["text_preview"]


def test_real_python_is_displayed_as_text_without_import_or_execution(module):
    path = ROOT/"opt_hydrogen_functions.py"
    result = module.inspect_file(ROOT,{"path":str(path)})
    assert result["kind"] == "script"
    assert "def " in result["text_preview"]
    assert result["preview"] is None and result["csv_bytes"] is None


@pytest.mark.parametrize("payload",[
    {"series":[[1,2]]},
    {"hourly":{"time":["software_fixture"],"value":[1]}},
    {"latitude":0,"longitude":0,"hourly_units":{"time":"software_fixture"},"hourly":{"time":["software_fixture"],"value":[1,2]}},
    {"data":{},"included":[{"id":"software_fixture","attributes":{"values":[{"datetime":"software_fixture","value":{"nested":"unsupported"}}]}}]},
])
def test_explicit_software_fixture_unknown_or_malformed_json_is_not_observation_table(module,tmp_path,payload):
    path = tmp_path/"unknown.json"
    path.write_text(json.dumps(payload),encoding="utf-8")
    result = module.inspect_file(tmp_path,{"path":str(path)})
    assert result["kind"] == "json_details"
    assert result["preview"] is None and result["csv_bytes"] is None


def test_explicit_software_fixture_receipt_wins_over_raw_like_payload(module,tmp_path):
    path = tmp_path/"provider.receipt.json"
    path.write_text(json.dumps({"meta_data":{},"series":[[1,2]]}),encoding="utf-8")
    result = module.inspect_file(tmp_path,{"path":str(path)})
    assert result["kind"] == "technical_receipt"
    assert result["csv_bytes"] is None


def test_explicit_software_fixture_script_is_never_run(module,tmp_path):
    marker = tmp_path/"would_be_execution_marker.txt"
    path = tmp_path/"not_to_be_executed.py"
    path.write_text("from pathlib import Path\nPath("+repr(str(marker))+").write_text('executed')\n",encoding="utf-8")
    result = module.inspect_file(tmp_path,{"path":str(path)})
    assert result["kind"] == "script"
    assert not marker.exists()


def test_explicit_software_fixture_outside_root_missing_and_hash_mismatch_stay_visible(module,tmp_path):
    denied = module.inspect_file(tmp_path,{"path":str(ROOT/"config_h2.py")})
    assert denied["kind"] == "outside_repository"
    assert denied["source_binding"]["actual_sha256"] is None
    missing = module.inspect_file(tmp_path,{"path":"missing.csv"})
    assert missing["kind"] == "missing"
    path = tmp_path/"fixture.csv"
    path.write_text("label\nsoftware_fixture\n",encoding="utf-8")
    changed = module.inspect_file(tmp_path,{"path":str(path),"expected_sha256":"0"*64})
    assert changed["source_binding"]["integrity"] == "mismatch"


def test_explicit_software_fixture_large_json_is_not_eagerly_parsed_or_converted(module,tmp_path,monkeypatch):
    monkeypatch.setattr(module,"MAX_JSON_BYTES",16)
    path = tmp_path/"large.json"
    path.write_text(json.dumps({"description":"explicit structural software fixture"}),encoding="utf-8")
    result = module.inspect_file(tmp_path,{"path":str(path)})
    assert result["kind"] == "large_json"
    assert result["text_preview"] is None and result["csv_bytes"] is None


def test_real_battery_origin_workbook_costs_sheet_values_and_original_binding(module):
    path = ROOT/"input_data/technology_costs.xlsx"
    if not path.is_file():
        pytest.skip("Actual original cost workbook unavailable")
    before = path.read_bytes()
    expected = pd.read_excel(path,sheet_name="costs")
    result = module.inspect_file(ROOT,{"path":str(path),"role":"Originaldatei zur Herkunft der Batteriekosten; kein H2-Laufinput",
                                       "expected_sha256":hashlib.sha256(before).hexdigest()})
    assert result["kind"] == "table" and result["file_format"] == "xlsx"
    assert result["sheet_name"] == "costs" and "lci" in result["sheet_names"]
    assert "costs" in result["label"]
    pd.testing.assert_frame_equal(result["preview"],expected.head(200))
    assert result["rows_count"] == len(expected)
    assert result["source_binding"]["integrity"] == "matches"
    assert result["csv_origin"] == "derived_worksheet_view_not_original_csv"
    converted = pd.read_csv(io.BytesIO(result["csv_bytes"]))
    assert len(converted) == len(expected)
    assert float(converted.iloc[7,1]) == float(expected.iloc[7,1])
    assert "Neuberechnung" in " ".join(result["notes"])
    assert path.read_bytes() == before


def test_explicit_software_fixture_workbook_prefers_costs_and_bounds_preview(module,tmp_path):
    """Sheet selection fixture only; no scientific data or model output."""
    path = tmp_path/"sheets.xlsx"
    fixture = pd.DataFrame({"label":["software_fixture"]*250})
    with pd.ExcelWriter(path,engine="openpyxl") as writer:
        pd.DataFrame({"first":["software_fixture"]}).to_excel(writer,sheet_name="first",index=False)
        fixture.to_excel(writer,sheet_name="costs",index=False)
    result = module.inspect_file(tmp_path,{"path":str(path)},preview_rows=999)
    assert result["sheet_name"] == "costs"
    assert len(result["preview"]) == 200 and result["preview_truncated"]
    assert result["rows_count"] == 250
    assert len(pd.read_csv(io.BytesIO(result["csv_bytes"]))) == 250


def test_explicit_software_fixture_workbook_without_costs_uses_actual_first_sheet(module,tmp_path):
    path = tmp_path/"first_sheet.xlsx"
    with pd.ExcelWriter(path,engine="openpyxl") as writer:
        pd.DataFrame({"actual_column":["software_fixture"]}).to_excel(writer,sheet_name="actual_first",index=False)
        pd.DataFrame({"other":["software_fixture"]}).to_excel(writer,sheet_name="other",index=False)
    result = module.inspect_file(tmp_path,{"path":str(path)})
    assert result["sheet_name"] == "actual_first"
    assert result["columns"] == ["actual_column"]
