"""Frozen worker data closure; synthetic file tests and real no-solver preflight."""
import json
import os
from pathlib import Path
import sys

import pytest

ROOT = Path(os.environ.get("H2_MODEL_REPO", Path(__file__).resolve().parents[1])).resolve()
sys.path.insert(0, str(Path(os.environ.get("H2_GUI_SOURCE_ROOT", ROOT))))

from gui import jobs, model_adapter
from gui.gui_utils import sha256
import reassess_h2_grid_emissions as reader


@pytest.fixture
def snapshot(tmp_path, monkeypatch):
    original_root = tmp_path / "original"
    original = original_root / "input_data/source.csv"
    original.parent.mkdir(parents=True)
    original.write_bytes(b"synthetic,value\r\n2024,2\r\n")
    root = tmp_path / "frozen"
    root.mkdir()
    sources = []
    jobs._freeze_dynamic_sources(
        [{"dynamic_source_files": {str(original): sha256(original)}}], original_root, root, sources)
    monkeypatch.setattr(reader, "REPO_ROOT", root)
    return original, root, sources


def test_snapshot_reads_byte_identical_copy_after_original_removed(snapshot):
    original, root, sources = snapshot
    expected = sha256(original)
    original.unlink()
    watched = {}
    copied = reader.bound_file(original, expected, watched)
    assert copied == root / "input_data/source.csv"
    assert watched[str(copied)] == expected
    manifest = root / "frozen_dynamic_sources.json"
    assert watched[str(manifest)] == sha256(manifest)
    assert any(item["copy"] == str(manifest) for item in sources)


@pytest.mark.parametrize("change", ["unmapped", "escape", "absolute", "copy_changed", "wrong_hash"])
def test_invalid_snapshot_mapping_rejected(snapshot, change):
    original, root, _ = snapshot
    manifest = root / "frozen_dynamic_sources.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    entry = data["files"][str(original)]
    if change == "unmapped": data["files"] = {}
    elif change == "escape": entry["path"] = "../original/input_data/source.csv"
    elif change == "absolute": entry["path"] = str(original)
    elif change == "copy_changed": (root / entry["path"]).write_bytes(b"changed")
    else: entry["sha256"] = "0" * 64
    manifest.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        reader.bound_file(original, sha256(original), {})


def test_native_file_resolution_without_snapshot_unchanged(tmp_path, monkeypatch):
    monkeypatch.setattr(reader, "REPO_ROOT", tmp_path)
    source = tmp_path / "native.csv"
    source.write_bytes(b"synthetic\n")
    watched = {}
    assert reader.bound_file(source, sha256(source), watched) == source
    assert watched == {str(source): sha256(source)}


def test_freeze_rejects_changed_source_without_overwriting_existing_code(tmp_path):
    repo, frozen = tmp_path / "repo", tmp_path / "code"
    repo.mkdir()
    frozen.mkdir()
    original = repo / "processing.py"
    original.write_bytes(b"original processing code\n")
    copied = frozen / original.name
    copied.write_bytes(b"different frozen code\n")
    with pytest.raises(ValueError, match="beim Einfrieren"):
        jobs._freeze_dynamic_sources([{"dynamic_source_files": {str(original): sha256(original)}}],
                                    repo, frozen, [])
    assert copied.read_bytes() == b"different frozen code\n"


def test_shared_dependencies_frozen_once(snapshot):
    original, root, sources = snapshot
    before = (root / "input_data/source.csv").read_bytes()
    jobs._freeze_dynamic_sources(
        [{"dynamic_source_files": {str(original): sha256(original)}}] * 2,
        original.parents[1], root, [])
    assert (root / "input_data/source.csv").read_bytes() == before
    assert len(json.loads((root / "frozen_dynamic_sources.json").read_text())["files"]) == 1


@pytest.mark.skipif(not (ROOT / "input_data/h2_dynamic_factor_releases.json").is_file(),
                    reason="Local licensed source data required for real frozen-worker preflight")
def test_actual_two_zone_dynamic_worker_preflight_without_solver(tmp_path):
    from gui.case_study_registry import load_registry
    registry = load_registry(ROOT)
    plans = [model_adapter.build_plan(registry, "eu_2023", site, ["D0"],
                  ["reference", "red_monthly", "red_hourly", "off_grid"], "scipy-highs")
             for site in ("hamburg_moorburg", "huelva_la_rabida")]
    children = [child for plan in plans for child in jobs._children(plan)]
    artifact_root = Path(os.environ.get("H2_GUI_TEST_ARTIFACT_ROOT", tmp_path))
    job = jobs.prepare_job(model_adapter.combine_plans(children), artifact_root / "jobs")
    record = json.loads((job / "plan.json").read_text(encoding="utf-8"))
    for plan in record["execution_plans"]:
        result = model_adapter.preflight_plan(plan)
        assert result["ok"] and result["expected_hours"] == 8760
        assert result["dynamic_source_files"]
        assert all(Path(name).is_relative_to(job / "evidence/code")
                   for name in result["dynamic_source_files"])
    assert json.loads((job / "status.json").read_text())["state"] == "queued"
    assert not list(job.rglob("summary.csv"))
    source = next(item for item in record["source_receipts"]
                  if str(item["copy"]).endswith("frozen_dynamic_sources.json"))
    Path(source["copy"]).write_text("{}", encoding="utf-8")
    status = jobs.run_job(job)
    assert status["state"] == "failed" and status["completed_cases"] == 0
    assert "Gefrorene Eingabe" in status["error"]
    assert not (job / "native.log").exists()
