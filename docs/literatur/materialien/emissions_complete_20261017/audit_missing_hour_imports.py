"""Read the six existing D0 baseline first-hour imports, without emissions calculation."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    assert not args.report.exists()
    baseline = args.repo / "outputs_h2/eu_case_studies/historical_2024/verification_runs/basis_20261004_121938UTC/runs"
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    records = []
    for site in ("hamburg_moorburg", "huelva_la_rabida"):
        for folder, scenario in (("S0_reference", "reference"), ("S1_red_monthly", "red_monthly"), ("S2_red_hourly", "red_hourly")):
            root = baseline / site / "D0" / folder
            csv_path, meta_path = root / "hourly_operation.csv", root / "run_metadata.json"
            csv_hash, meta_hash = sha(csv_path), sha(meta_path)
            metadata = json.loads(meta_path.read_text(encoding="utf-8"))
            assert metadata["scenario"] == scenario
            assert metadata["input"]["site_id"] == site
            assert metadata["input"]["demand_profile"]["profile"] == "D0"
            with csv_path.open(encoding="utf-8-sig", newline="") as handle:
                row = next(csv.DictReader(handle))
            stamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            assert stamp.isoformat() == "2023-12-31T23:00:00+00:00"
            records.append({"site_id": site, "profile": "D0", "scenario": scenario,
                "timestamp_utc": "2023-12-31T23:00:00Z", "grid_import_mwh": float(row["grid_import_mwh"]),
                "hourly_path": csv_path.relative_to(args.repo).as_posix(), "hourly_sha256": csv_hash,
                "metadata_path": meta_path.relative_to(args.repo).as_posix(), "metadata_sha256": meta_hash})
            assert sha(csv_path) == csv_hash and sha(meta_path) == meta_hash
    report = {"scope": "First-row read of six existing baseline exports; no emissions calculation or run selection approval",
        "auditor_sha256": sha(Path(__file__)), "records": records,
        "interpretation_limit": "Model UTC-label diagnostic only; GGC interval position remains unproved",
        "new_emission_results": False, "model_input_changed": False, "solver_run": False}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
