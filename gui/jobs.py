"""Persisted background jobs invoking the existing native H2 CLI runners."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

try:
    from .gui_utils import atomic_json, read_json, sha256
    from .job_processes import process_snapshot, process_identity, observe_job
    from .model_adapter import case_table_rows, preflight_plan
except ImportError:
    from gui_utils import atomic_json, read_json, sha256
    from job_processes import process_snapshot, process_identity, observe_job
    from model_adapter import case_table_rows, preflight_plan

NATIVE_FILES = ("summary.csv", "hourly_operation.csv", "run_metadata.json", "validated_input.csv")
SCENARIO_IDS = {"reference": "S0", "red_monthly": "S1", "red_hourly": "S2", "off_grid": "S3"}


def _now():
    return datetime.now(timezone.utc).isoformat()


def _children(plan):
    return plan["plans"] if plan.get("kind") == "combined" else [plan]


def _safe_label(text):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", str(text))[:80]


def _freeze_dynamic_sources(checks, repo, code, sources):
    """Freeze the verified source closure without rewriting provenance bytes."""
    bindings = {}
    for check in checks:
        for name, expected in check.get("dynamic_source_files", {}).items():
            original = Path(name).resolve()
            if not original.is_relative_to(repo):
                raise ValueError("Dynamische Quelldatei liegt außerhalb des Modellrepositorys.")
            if str(original) in bindings and bindings[str(original)]["sha256"] != expected:
                raise ValueError("Dynamische Quellenbindung änderte sich zwischen den Profilen.")
            relative = original.relative_to(repo)
            target = code / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                shutil.copy2(original, target)
                sources.append({"original": str(original), "copy": str(target), "sha256": expected})
            if sha256(original) != expected or sha256(target) != expected:
                raise ValueError("Dynamische Quelldatei änderte sich beim Einfrieren.")
            bindings[str(original)] = {"path": relative.as_posix(), "sha256": expected}
    if bindings:
        manifest = code / "frozen_dynamic_sources.json"
        atomic_json(manifest, {"schema_version": "frozen-dynamic-sources-1", "files": bindings})
        sources.append({"original": str(manifest), "copy": str(manifest),
                        "sha256": sha256(manifest), "generated": True})


def prepare_job(plan: dict, jobs_root, python_executable=None) -> Path:
    """Freeze a reviewed plan and inputs. This starts no optimizer or worker."""
    checked = preflight_plan(plan)
    checks = checked["children"] if plan.get("kind") == "combined" else [checked]
    children = _children(plan)
    executable = str(Path(python_executable or plan["model_python"]).resolve())
    if not Path(executable).is_file():
        raise ValueError("Python-Interpreter für den GUI-Worker fehlt.")
    root = Path(jobs_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    identifier = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SUTC_") + uuid.uuid4().hex[:12]
    job = root / identifier
    job.mkdir(exist_ok=False)
    evidence = job / "evidence"
    code = evidence / "code"
    code.mkdir(parents=True)
    sources = []
    repo = Path(plan["repo_root"]).resolve()
    for path in sorted(repo.glob("*.py")):
        target = code / path.name
        shutil.copy2(path, target)
        if sha256(target) != children[0]["code_sha256"][path.name]:
            raise ValueError("Modellcode änderte sich beim Einfrieren.")
        sources.append({"original": str(path), "copy": str(target), "sha256": sha256(target)})
    _freeze_dynamic_sources(checks, repo, code, sources)
    gui_copy = evidence / "gui"
    gui_copy.mkdir()
    for name in ("jobs.py", "gui_utils.py", "model_adapter.py", "job_processes.py"):
        original_gui = Path(__file__).resolve().parent / name
        target_gui = gui_copy / name
        shutil.copy2(original_gui, target_gui)
        sources.append({"original": str(original_gui), "copy": str(target_gui), "sha256": sha256(target_gui)})
    frozen = []
    for index, child in enumerate(children):
        current = json.loads(json.dumps(child))
        current["original_repo_root"] = current["repo_root"]
        current["repo_root"] = str(code)
        current["runner_flags"] = ["--continue-on-infeasible", "--solver-output"]
        selected = evidence / f"profile_{index:03d}"
        selected.mkdir()
        for key, name in (("input", "input.csv"), ("source_metadata", "input.metadata.json"), ("design", "design.json")):
            receipt = child.get(key)
            if receipt:
                target = selected / name
                shutil.copy2(receipt["path"], target)
                if sha256(target) != receipt["sha256"]:
                    raise ValueError("Eingabedatei änderte sich beim Einfrieren: " + key)
                current[key] = {"path": str(target), "sha256": receipt["sha256"]}
                sources.append({"original": receipt["path"], "copy": str(target), "sha256": receipt["sha256"]})
        if current.get("manual_limits") is not None:
            limits_path = selected / "manual_limits.json"
            atomic_json(limits_path, current["manual_limits"])
            current["manual_limits_file"] = {"path": str(limits_path), "sha256": sha256(limits_path)}
            sources.append({"original": str(limits_path), "copy": str(limits_path),
                            "sha256": sha256(limits_path), "generated": True})
        table = selected / "cases.csv"
        rows = case_table_rows(current)
        with table.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        current["cases"] = {"path": str(table), "sha256": sha256(table)}
        current["output_directory"] = str(job / "runs" / f"{index:03d}_{_safe_label(child['profile_id'])}")
        frozen.append(current)
    record = {"schema_version": "1.0", "created_at_utc": _now(), "job_id": identifier,
        "requested_plan": plan, "execution_plans": frozen, "source_receipts": sources,
        "optimization_count": plan["optimization_count"], "model_python": plan["model_python"], "worker_python": executable}
    atomic_json(job / "plan.json", record)
    (job / "plan.sha256").write_text(sha256(job / "plan.json") + "\n", encoding="ascii")
    status = {"job_id": identifier, "state": "queued", "created_at_utc": _now(),
        "completed_cases": 0, "total_cases": plan["optimization_count"], "progress": 0,
        "solver": children[0]["solver"], "current_case": None, "validation_status": "not_run"}
    if plan.get("run_name"):
        status["run_name"] = plan["run_name"]
    atomic_json(job / "status.json", status)
    return job


def submit_job(plan: dict, jobs_root, python_executable=None) -> Path:
    job = prepare_job(plan, jobs_root, python_executable)
    worker = job / "evidence/gui/jobs.py"
    log_path = job / "worker.log"
    flags = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS if os.name == "nt" else 0
    try:
        with log_path.open("wb") as log:
            worker_python = read_json(job / "plan.json")["worker_python"]
            process = subprocess.Popen([worker_python, str(worker), "--worker", str(job)],
                cwd=str(worker.parent), stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                shell=False, creationflags=flags,
                env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"},
                start_new_session=os.name != "nt")
    except Exception as exc:
        status = read_json(job / "status.json")
        status.update(state="failed", error=str(exc), error_type=type(exc).__name__, finished_at_utc=_now())
        atomic_json(job / "status.json", status)
        raise
    # The worker alone owns status.json; avoid racing its first progress write.
    atomic_json(job / "worker.json", {"worker_pid": process.pid, "launched_at_utc": _now()})
    return job


def start_job(plan: dict, repo_root) -> Path:
    return submit_job(plan, Path(repo_root) / "outputs_h2/gui_runs")


def _read_verified_plan(job: Path) -> dict:
    path = job / "plan.json"
    if sha256(path) != (job / "plan.sha256").read_text(encoding="ascii").strip():
        raise ValueError("Unveränderlicher GUI-Plan wurde nach Erstellung geändert.")
    return read_json(path)


def read_status(job_dir) -> dict:
    job = Path(job_dir).resolve()
    status = read_json(job / "status.json")
    status.setdefault("state", "unknown")
    status.setdefault("total_cases", 0)
    status.setdefault("completed_cases", 0)
    status["persisted_state"] = status["state"]
    _recover_native_progress(job, status)
    try:
        record = _read_verified_plan(job)
        status["case_progress"] = _job_case_progress(record)
        if status["state"] == "running":
            observation = observe_job(job, record, status, process_snapshot())
            status["process_observation"] = observation
            if observation["state"] == "missing":
                status.update(state="interrupted", error=observation["reason"])
            elif observation["state"] == "unknown":
                status.update(state="process_unknown", process_warning=observation["reason"])
        for row in status["case_progress"]:
            if row.get("started_at_utc") and not row.get("finished_at_utc") and status["state"] == "interrupted":
                row["phase"] = "interrupted"
                row["process_interrupted"] = True
                row["last_reported_solver_status"] = row["solver_status"]
                if row["solver_status"] == "running":
                    row["solver_status"] = "unknown_after_interruption"
                if row["export_status"] == "writing":
                    row["export_status"] = "incomplete_after_interruption"
        active = [row for row in status["case_progress"]
                  if row.get("started_at_utc") and not row.get("finished_at_utc")]
        status["current_case"] = active[-1] if active else None
        confirmed = status.get("case_outcomes", [])
        status["last_confirmed_case"] = confirmed[-1] if confirmed else None
    except (OSError, ValueError, KeyError, TypeError) as exc:
        status["evidence_warning"] = str(exc)
        if status["state"] == "running":
            status["state"] = "process_unknown"
    status["job_path"] = str(job)
    status["status"] = status["state"]
    status["total_runs"] = status["total_cases"]
    status["completed_runs"] = status["completed_cases"]
    if not status.get("case_outcomes") and status.get("infeasibility_receipts"):
        historical_outcomes = []
        for name in status["infeasibility_receipts"]:
            path = Path(name).resolve()
            if not path.is_relative_to(job) or not path.is_file():
                continue
            receipt = read_json(path)
            if receipt.get("solver_status") == "infeasible":
                historical_outcomes.append({"scenario": receipt.get("scenario"), "solver_status": "infeasible",
                    "site_id": (receipt.get("eu_site_configuration") or {}).get("site_id", ""),
                    "case_id": path.parent.parent.name,
                    "message": infeasibility_message(receipt.get("scenario")), "result_directory": str(path.parent)})
        status["case_outcomes"] = historical_outcomes
    if (job / "worker.json").is_file():
        status.setdefault("worker_pid", read_json(job / "worker.json")["worker_pid"])
    for name in ("worker.log", "native.log"):
        path = job / name
        if path.is_file():
            status["log_tail"] = path.read_text(encoding="utf-8", errors="replace")[-8000:]
    return status


job_status = read_status


def list_jobs(jobs_root) -> list[dict]:
    root = Path(jobs_root)
    if not root.is_dir():
        return []
    jobs = []
    for path in sorted(root.iterdir(), reverse=True):
        if path.is_dir() and (path / "status.json").is_file():
            try:
                jobs.append(read_status(path))
            except (OSError, ValueError):
                continue
    return jobs


def _completed(output: Path) -> list[Path]:
    completed = []
    if not output.is_dir():
        return completed
    for path in output.rglob("summary.csv"):
        directory = path.parent
        if all((directory / name).is_file() for name in NATIVE_FILES):
            try:
                with path.open(encoding="utf-8", newline="") as handle:
                    rows = list(csv.DictReader(handle))
                if len(rows) == 1 and rows[0].get("solver_status") == "optimal":
                    completed.append(directory)
            except (OSError, ValueError):
                pass
    return completed



def infeasibility_message(scenario):
    messages = {
        "red_monthly": "S1: Die monatlichen EE-Kriterien können mit den gewählten Eingaben nicht erfüllt werden; kein zulässiger Betrieb gefunden.",
        "red_hourly": "S2: Die stündlichen EE-Kriterien können mit den gewählten Eingaben nicht erfüllt werden; kein zulässiger Betrieb gefunden.",
        "off_grid": "S3: Die H₂-Lieferpflicht kann mit den gewählten Eingaben ohne Netzbezug nicht erfüllt werden.",
        "reference": "S0: Mit den gewählten Eingaben ist kein zulässiger Betrieb zur Erfüllung der H₂-Lieferpflicht möglich.",
    }
    return messages.get(scenario, "Mit den gewählten Eingaben wurde kein zulässiger Betrieb gefunden.")


def _case_outcomes(plan, *, require_complete=False, retry_read=False):
    """Bind solver outcomes to the requested cases, their input and native receipts."""
    output = Path(plan["output_directory"]).resolve()
    manifest_path = output / "case_outcomes.json"
    attempts = 10 if require_complete or retry_read else 1
    for attempt in range(attempts):
        try:
            manifest = read_json(manifest_path)
            break
        except FileNotFoundError:
            return []  # Older completed native runners have optimal exports only.
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(min(.05 * 2 ** attempt, .4))
    if manifest.get("schema_version") != "case-outcomes-1":
        raise ValueError("Unbekannter Fallstatusvertrag.")
    with Path(plan["cases"]["path"]).open(encoding="utf-8-sig", newline="") as handle:
        cases = list(csv.DictReader(handle))
    expected = {(row["case_id"], scenario) for row in cases for scenario in plan["scenarios"]}
    outcomes = manifest.get("outcomes", [])
    identities = [(item["case_id"], item["scenario"]) for item in outcomes]
    if (len(set(identities)) != len(identities) or not set(identities).issubset(expected)
            or manifest.get("requested_count") != len(expected)):
        raise ValueError("Fallstatus enthält doppelte oder nicht angeforderte Fälle.")
    if require_complete and (manifest.get("complete") is not True or set(identities) != expected):
        raise ValueError("Der native Runner hat nicht jeden angeforderten Fall bearbeitet.")
    for item in outcomes:
        directory = (output / item["result_directory"]).resolve()
        intended = output / "runs" / item["case_id"] / item["scenario"]
        if directory != intended.resolve() or not directory.is_relative_to(output):
            raise ValueError("Fallstatus verweist auf eine fremde Ergebnisablage.")
        source = output / "case_inputs" / (item["case_id"] + ".csv")
        if sha256(source) != item.get("input_sha256"):
            raise ValueError("Fallstatus stimmt nicht mit dem eingefrorenen Fallinput überein.")
        if item.get("solver_status") == "infeasible":
            receipt_path = directory / "infeasibility.json"
            receipt = read_json(receipt_path)
            if (sha256(receipt_path) != item.get("receipt_sha256")
                    or receipt.get("solver_status") != "infeasible"
                    or receipt.get("scenario") != item["scenario"]
                    or receipt.get("input_sha256") != item["input_sha256"]
                    or sha256(directory / "validated_input.csv") != item.get("validated_input_sha256")
                    or any((directory / name).exists() for name in NATIVE_FILES if name != "validated_input.csv")):
                raise ValueError("Infeasibilitätsnachweis fehlt, wurde verändert oder widerspricht Ergebnisdateien.")
        elif item.get("solver_status") == "optimal":
            if (not all((directory / name).is_file() for name in NATIVE_FILES)
                    or sha256(directory / "summary.csv") != item.get("summary_sha256")
                    or (directory / "infeasibility.json").exists()):
                raise ValueError("Optimaler Fallstatus ist nicht an vollständige native Ergebnisse gebunden.")
            with (directory / "summary.csv").open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
            if (len(rows) != 1 or rows[0].get("solver_status") != "optimal"
                    or rows[0].get("scenario") != item["scenario"]
                    or rows[0].get("input_sha256") != item["input_sha256"]):
                raise ValueError("Optimaler Fallstatus widerspricht der nativen Zusammenfassung.")
        else:
            raise ValueError("Nicht unterstützter Solverstatus im Fallnachweis.")
    return outcomes


def _display_outcomes(plan, outcomes):
    return [{**item, "study_id": plan["study_id"], "site_id": plan["site_id"],
        "profile_id": plan["profile_id"], "solver": plan.get("solver"),
        "message": infeasibility_message(item["scenario"]) if item["solver_status"] == "infeasible" else "Optimal gelöst.",
        "result_directory": str(Path(plan["output_directory"]) / item["result_directory"])} for item in outcomes]


def _recover_native_progress(job: Path, status: dict) -> None:
    """Read results that the native runner published after the GUI worker failed."""
    recovered = []
    try:
        for plan in _read_verified_plan(job)["execution_plans"]:
            output = Path(plan["output_directory"]).resolve()
            if not output.is_relative_to(job / "runs"):
                raise ValueError("Fallstatus gehört nicht zu diesem GUI-Auftrag.")
            if not (output / "case_outcomes.json").is_file():
                continue
            cases = Path(plan["cases"]["path"]).resolve()
            if not cases.is_relative_to(job) or sha256(cases) != plan["cases"]["sha256"]:
                raise ValueError("Gefrorene OAT-Falltabelle wurde geändert.")
            recovered.extend(_display_outcomes(plan, _case_outcomes(plan)))
    except (OSError, ValueError, KeyError, TypeError):
        return  # Keep the original status when the extra evidence cannot be verified.
    processed = len(recovered)
    total = status["total_cases"]
    if status.get("processed_cases", status["completed_cases"]) < processed <= total:
        solved = sum(item["solver_status"] == "optimal" for item in recovered)
        status.update(case_outcomes=recovered, completed_cases=solved, infeasible_cases=processed - solved,
                      processed_cases=processed, progress=processed / total, case_outcomes_recovered=True)


def _command(plan: dict) -> list[str]:
    command = [plan["model_python"], str(Path(plan["repo_root"]) / "run_h2_sensitivity.py"),
        "--input", plan["input"]["path"], "--cases", plan["cases"]["path"],
        "--output-dir", plan["output_directory"], "--solver", plan["solver"],
        "--scenarios", *plan["scenarios"],
        *plan.get("runner_flags", ["--continue-on-infeasible", "--solver-output"])]
    if plan.get("native_eu_site"):
        command.extend(["--eu-site", plan["native_eu_site"], "--eu-design", plan["design"]["path"],
                        "--require-separate-emission-factors"])
    if plan.get("source_metadata") and plan.get("metadata_kind") == "source_contract":
        command.extend(["--emission-factor-metadata", plan["source_metadata"]["path"]])
    if plan.get("uniform_wacc_fraction") is not None:
        command.extend(["--base-uniform-real-wacc", str(plan["uniform_wacc_fraction"]),
                        "--base-wacc-source", plan["uniform_wacc_source"]])
    if plan.get("annual_h2_delivery_kg") is not None:
        command.extend(["--annual-h2-delivery-kg", str(plan["annual_h2_delivery_kg"])])
    if plan.get("manual_limits_file"):
        receipt = plan["manual_limits_file"]
        if sha256(receipt["path"]) != receipt["sha256"] or read_json(receipt["path"]) != plan["manual_limits"]:
            raise ValueError("Gesicherte Anlagengrenzen wurden nach der Vorprüfung geändert.")
        command.extend(["--manual-limits", receipt["path"]])
    elif plan.get("manual_limits") is not None:
        raise ValueError("Der Auftrag benötigt eine gesicherte Datei der gemeinsamen Anlagengrenzen.")
    return command


def _job_case_progress(record, *, retry_read=False):
    """Read lifecycle events in requested order; never invent legacy timestamps."""
    result = []
    for execution_index, plan in enumerate(record['execution_plans']):
        cases_path = Path(plan['cases']['path'])
        if plan['cases'].get('sha256') and sha256(cases_path) != plan['cases']['sha256']:
            raise ValueError('Gefrorene Falltabelle wurde geändert.')
        with cases_path.open(encoding='utf-8-sig', newline='') as handle:
            cases = list(csv.DictReader(handle))
        expected = [(case['case_id'], scenario) for case in cases for scenario in plan['scenarios']]
        output = Path(plan['output_directory'])
        path = output / 'case_progress.json'
        events = {}
        if path.is_file():
            for attempt in range(10 if retry_read else 1):
                try:
                    payload = read_json(path)
                    break
                except PermissionError:
                    if not retry_read or attempt == 9:
                        raise
                    time.sleep(min(.05 * 2 ** attempt, .4))
            if payload.get('schema_version') != 'case-progress-1':
                raise ValueError('Unbekannter Fallfortschrittsvertrag.')
            entries = payload['cases']
            keys = [(row['case_id'], row['scenario']) for row in entries]
            if len(keys) != len(set(keys)) or set(keys) != set(expected):
                raise ValueError('Fallfortschritt widerspricht dem gespeicherten Plan.')
            for row in entries:
                if row.get('started_at_utc'):
                    source = output / 'case_inputs' / (row['case_id'] + '.csv')
                    if sha256(source) != row.get('input_sha256'):
                        raise ValueError('Fallfortschritt widerspricht dem gespeicherten Input.')
                events[(row['case_id'], row['scenario'])] = row
        outcomes = {(item['case_id'], item['scenario']): item
                    for item in _case_outcomes(plan, retry_read=retry_read)}
        for case_id, scenario in expected:
            row = {'case_id': case_id, 'scenario': scenario, 'phase': 'not_recorded',
                   'solver_status': 'unknown', 'export_status': 'not_recorded',
                   'started_at_utc': None, 'finished_at_utc': None}
            row.update(events.get((case_id, scenario), {}))
            outcome = outcomes.get((case_id, scenario))
            if outcome:
                row.update(solver_status=outcome['solver_status'], phase='completed',
                           export_status='complete' if outcome['solver_status'] == 'optimal' else 'not_applicable',
                           receipt_verified=True)
            row.update(study_id=plan.get('study_id'), site_id=plan.get('site_id'),
                       profile_id=plan.get('profile_id'), execution_index=execution_index)
            result.append(row)
    return result


def verified_partial_summaries(plan):
    """Only complete native exports; use case receipts when the runner has them."""
    output = Path(plan['output_directory']).resolve()
    manifest = output / 'case_outcomes.json'
    if manifest.is_file():
        if plan['cases'].get('sha256') and sha256(plan['cases']['path']) != plan['cases']['sha256']:
            raise ValueError('Gefrorene Falltabelle wurde geändert.')
        return [output / row['result_directory'] / 'summary.csv' for row in _case_outcomes(plan)
                if row['solver_status'] == 'optimal']
    # Legacy runners did not write case receipts. Do not expose a half-written export.
    return [directory / 'summary.csv' for directory in _completed(output)
            if directory.parent.parent == output / 'runs'
            and directory.name in plan.get('scenarios', SCENARIO_IDS)]


def _validate_outputs(plan, log) -> tuple[list[dict], bool]:
    output = Path(plan["output_directory"])
    with (output / "sensitivity_comparison.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    outcomes = _case_outcomes(plan, require_complete=True)
    infeasible = {(item["case_id"], item["scenario"]) for item in outcomes if item["solver_status"] == "infeasible"}
    results, partial = [], bool(infeasible)
    for case in dict.fromkeys(row["case_id"] for row in rows):
        group = [row.copy() for row in rows if row["case_id"] == case]
        directory = output / "runs" / case
        for row in group:
            row["scenario_id"] = SCENARIO_IDS[row["scenario"]]
            row["result_directory"] = row["scenario"]
        with (directory / "scenario_comparison.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(group[0]))
            writer.writeheader()
            writer.writerows(group)
        command = [plan["model_python"], str(Path(plan["repo_root"]) / "validate_h2_results.py"),
            "--results-dir", str(directory), "--expected-hours", str(plan["expected_hours"])]
        process = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, shell=False,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"})
        report = read_json(directory / "validation/validation_report.json")
        if not report["all_checks_passed"]:
            with (directory / "validation/validation_checks.csv").open(encoding="utf-8", newline="") as handle:
                failed = [row["check_id"] for row in csv.DictReader(handle) if row["passed"].lower() == "false"]
            missing = {"reference", "red_monthly", "red_hourly"} - {row["scenario"] for row in group}
            explained = all(scenario not in plan["scenarios"] or (case, scenario) in infeasible for scenario in missing)
            if set(failed) == {"core_scenarios_present"} and explained:
                partial = True
            else:
                raise ValueError(f"Native Validierung fehlgeschlagen ({case}): " + ", ".join(failed))
        elif process.returncode:
            raise ValueError("Native Validierung meldet einen Prozessfehler.")
        results.append({"case_id": case, "directory": str(directory), "all_checks_passed": report["all_checks_passed"],
                        "report_path": str(directory / "validation/validation_report.json")})
    return results, partial


def run_job(job_dir) -> dict:
    """Worker entry point; synchronous for testing, detached when launched by UI."""
    job = Path(job_dir).resolve()
    status = read_json(job / "status.json")
    if status["state"] != "queued":
        raise ValueError("Dieser Auftrag wurde bereits gestartet; vorhandene Outputs werden nicht überschrieben.")
    started = time.monotonic()
    status.update(state="running", started_at_utc=_now(), worker_pid=os.getpid(),
                  worker_identity=process_identity(os.getpid()), phase="preflight",
                  elapsed_time_basis="wall_clock_including_system_sleep")
    atomic_json(job / "status.json", status)
    completed_before = 0
    infeasible_before = 0
    previous_outcomes = []
    validation, partial = [], False
    try:
        record = _read_verified_plan(job)
        for receipt in record["source_receipts"]:
            if sha256(receipt["copy"]) != receipt["sha256"]:
                raise ValueError("Gefrorene Eingabe oder Modellcode wurde geändert.")
        with (job / "native.log").open("ab", buffering=0) as log:
            for plan in record["execution_plans"]:
                preflight_plan(plan)
                if sha256(plan["cases"]["path"]) != plan["cases"]["sha256"]:
                    raise ValueError("Gefrorene OAT-Falltabelle wurde geändert.")
                command = _command(plan)
                atomic_json(Path(plan["cases"]["path"]).parent / "native_command.json", {"argv": command, "shell": False})
                process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                    shell=False, cwd=plan["repo_root"], creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                    env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUNBUFFERED": "1"})
                status.update(native_identity=process_identity(process.pid), phase="native_runner")
                while process.poll() is None:
                    try:
                        current_outcomes = _case_outcomes(plan)
                        current_progress = _job_case_progress(record)
                    except PermissionError:
                        # The native runner can be replacing the manifest on Windows.
                        # Miss one progress update and still check the final output.
                        time.sleep(.5)
                        continue
                    current = _completed(Path(plan["output_directory"]))
                    infeasible_count = sum(item["solver_status"] == "infeasible" for item in current_outcomes)
                    status.update(case_outcomes=previous_outcomes + _display_outcomes(plan, current_outcomes),
                        infeasible_cases=infeasible_before + infeasible_count,
                        processed_cases=completed_before + len(current) + infeasible_before + infeasible_count)
                    status.update(current_case={"study_id": plan["study_id"], "site_id": plan["site_id"],
                        "profile_id": plan["profile_id"], "last_completed":
                            str(Path(plan["output_directory"]) / current_outcomes[-1]["result_directory"]) if current_outcomes else None},
                        completed_cases=completed_before + len(current), elapsed_seconds=time.monotonic() - started)
                    status["case_progress"] = current_progress
                    status["progress"] = status["processed_cases"] / status["total_cases"]
                    try:
                        atomic_json(job / "status.json", status)
                    except PermissionError as exc:
                        # Progress reporting must not abandon a running solver
                        # or skip its eventual exit check and result validation.
                        if "status_write_warning" not in status:
                            print("Fortschrittsanzeige vorübergehend nicht speicherbar: " + str(exc), flush=True)
                        status["status_write_warning"] = str(exc)
                    else:
                        status.pop("status_write_warning", None)
                    time.sleep(.5)
                # Capture a fast final case or export failure even if the polling loop never saw it.
                current_outcomes = _case_outcomes(plan, retry_read=True)
                current = _completed(Path(plan["output_directory"]))
                status.update(case_outcomes=previous_outcomes + _display_outcomes(plan, current_outcomes),
                              completed_cases=completed_before + len(current),
                              case_progress=_job_case_progress(record, retry_read=True))
                final_infeasible = infeasible_before + sum(item['solver_status'] == 'infeasible' for item in current_outcomes)
                status.update(infeasible_cases=final_infeasible,
                              processed_cases=status['completed_cases'] + final_infeasible)
                status['progress'] = status['processed_cases'] / status['total_cases']
                if process.returncode:
                    receipts = sorted(str(path) for path in Path(plan["output_directory"]).rglob("infeasibility.json"))
                    if receipts:
                        status.update(solver_status="infeasible", infeasibility_receipts=receipts)
                        # A nonzero exit can follow a recorded infeasible case because
                        # of an unrelated technical error. Never relabel it as success.
                        if (Path(plan["output_directory"]) / "case_outcomes.json").is_file():
                            status.pop("solver_status", None)
                    raise RuntimeError(f"Nativer Runner beendet mit Code {process.returncode}; Solverfehler, Infeasibilität oder Eingabefehler im Protokoll prüfen.")
                current = _completed(Path(plan["output_directory"]))
                current_outcomes = _case_outcomes(plan, require_complete=True)
                infeasible_count = sum(item["solver_status"] == "infeasible" for item in current_outcomes)
                if len(current) + infeasible_count != plan["optimization_count"]:
                    raise RuntimeError("Anzahl gelöster und nachweislich nicht lösbarer Fälle entspricht nicht dem Plan.")
                completed_before += len(current)
                infeasible_before += infeasible_count
                previous_outcomes.extend(_display_outcomes(plan, current_outcomes))
                status.update(phase="validation", validation_status="running")
                try:
                    atomic_json(job / "status.json", status)
                except PermissionError as exc:
                    # The solver has finished; a display lock must not skip validation.
                    status["status_write_warning"] = str(exc)
                checked, partly = _validate_outputs(plan, log)
                validation.extend(checked)
                status.update(validation=validation, validation_status="partial_completed_plans")
                partial = partial or partly
        status.update(state="completed_with_infeasible" if infeasible_before else "completed",
            completed_cases=completed_before, processed_cases=completed_before + infeasible_before,
            infeasible_cases=infeasible_before, case_outcomes=previous_outcomes, progress=1,
            validation_status=("partial_infeasible_cases" if completed_before else "not_run_no_feasible_cases")
                if infeasible_before else ("partial_scenario_selection" if partial else "passed"), validation=validation,
            finished_at_utc=_now(), elapsed_seconds=time.monotonic() - started, phase="completed")
    except Exception as exc:
        status.update(state="failed", error=str(exc), error_type=type(exc).__name__, finished_at_utc=_now(),
            elapsed_seconds=time.monotonic() - started, failure_stage=status.get("phase"),
            validation_status="failed" if status.get("phase") == "validation" else status.get("validation_status", "not_run"))
    atomic_json(job / "status.json", status)
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", required=True)
    arguments = parser.parse_args()
    try:
        outcome = run_job(arguments.worker)
        print(json.dumps(outcome, ensure_ascii=False))
        sys.exit(0 if outcome["state"] in ("completed", "completed_with_infeasible") else 1)
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
