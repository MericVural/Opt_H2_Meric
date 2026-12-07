"""Read-only provenance for one exact stored H2 execution.

Only persisted contracts provide historical values. Frozen Python is evidence,
never imported. Large raw source receipts are listed without eagerly hashing
their contents; ``not_checked`` is deliberately distinct from ``matches``.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def _contained(root: Path, value: Any, *, base: Path | None = None) -> Path:
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError("Ein gespeicherter Dateipfad fehlt.")
    path = Path(value)
    if not path.is_absolute():
        path = (base or root) / path
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError("Gespeicherter Provenienzpfad liegt außerhalb des Repositorys: " + str(value))
    return path


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _planned_command(plan: dict) -> list[str]:
    """Reconstruct the persisted worker's argv contract, without executing it."""
    command = [plan["model_python"], str(Path(plan["repo_root"]) / "run_h2_sensitivity.py"),
               "--input", plan["input"]["path"], "--cases", plan["cases"]["path"],
               "--output-dir", plan["output_directory"], "--solver", plan["solver"],
               "--scenarios", *plan["scenarios"], *plan.get("runner_flags", [])]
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
        command.extend(["--manual-limits", plan["manual_limits_file"]["path"]])
    return command


def build_run_provenance(root: Path, directory: Path, metadata: dict) -> dict:
    """Return evidence for exactly ``directory`` without running model code.

    ``plan`` is the complete verified job record; ``selected_plan`` identifies
    the sole child execution containing the selected native result. The actual
    derived sidecar is ``source_contract``. ``input_metadata`` is its bound
    original parent sidecar (or the selected job's explicit descriptive one).
    ``code_binding`` concerns historical code evidence only; it is never a
    source-quality, solver-success or scientific-validity claim.
    """
    root = Path(root).resolve()
    directory = _contained(root, directory)
    if not directory.is_relative_to(root / "outputs_h2"):
        raise ValueError("Laufprovenienz muss unter outputs_h2 liegen.")
    evidence: list[dict] = []
    issues: list[str] = []
    evidence_index: dict[tuple[str, str, str], dict] = {}
    result = {
        "schema_version": "pipeline-run-provenance-1",
        "result_directory": str(directory),
        "evidence": evidence,
        "job_id": None,
        "plan": {},
        "selected_plan": {},
        "native_command": {},
        "code_files": [],
        "source_contract": {},
        "input_metadata": {},
        "source_receipts": [],
        "issues": issues,
        "code_binding": "missing",
        "execution_binding": "not_recorded",
        "archive": {},
        "source_chain": [],
        "hash_scope": "Selected native artifacts, bound contracts and small archived model code; large raw sources may remain not_checked.",
    }

    def receipt(value, expected=None, role="artifact", *, base=None, verify=True):
        try:
            path = _contained(root, value, base=base)
        except (OSError, ValueError, TypeError) as exc:
            item = {"path": str(value), "sha256": None, "expected_sha256": expected,
                    "integrity": "outside_repository", "role": role, "error": str(exc)}
            evidence.append(item)
            issues.append(str(exc))
            return item
        identity = (str(path), str(expected or ""), role)
        if identity in evidence_index:
            return evidence_index[identity]
        item = {"path": str(path), "sha256": None, "expected_sha256": expected,
                "integrity": "not_checked", "role": role}
        if not path.is_file():
            item["integrity"] = "missing"
            issues.append("Dateinachweis fehlt: " + str(path))
        elif verify:
            try:
                item["sha256"] = _sha(path)
                item["integrity"] = ("matches" if expected and item["sha256"] == expected
                                     else "mismatch" if expected else "observed_unbound")
                if item["integrity"] == "mismatch":
                    issues.append("Dateihash widerspricht gespeichertem Vertrag: " + str(path))
            except OSError as exc:
                item.update(integrity="unreadable", error=str(exc))
                issues.append("Dateinachweis nicht lesbar: " + str(path))
        evidence.append(item)
        evidence_index[identity] = item
        return item

    def read(value, expected=None, role="contract", *, base=None, require_bound=False):
        item = receipt(value, expected, role, base=base)
        if item["integrity"] not in {"matches", "observed_unbound"} or (require_bound and item["integrity"] != "matches"):
            return {}, item
        try:
            document = json.loads(Path(item["path"]).read_text(encoding="utf-8-sig"))
            if not isinstance(document, dict):
                raise ValueError("JSON-Vertrag ist kein Objekt.")
            return document, item
        except (OSError, ValueError, TypeError) as exc:
            issues.append("Provenienzvertrag nicht lesbar: " + item["path"] + ": " + str(exc))
            item["content_status"] = "invalid_json_contract"
            return {}, item

    disk_metadata, _ = read(directory / "run_metadata.json", role="native_metadata")
    if disk_metadata:
        if disk_metadata != metadata:
            issues.append("Übergebene Metadaten weichen von der ausgewählten nativen Datei ab; die Dateifassung wird verwendet.")
        metadata = disk_metadata
    native_input = metadata.get("input") or {}
    receipt(directory / "summary.csv", role="native_summary")
    # These four files are the native result boundary; observing bytes alone
    # does not claim that an old validator inspected these current bytes.
    receipt(directory / "validated_input.csv", role="validated_input")
    receipt(directory / "hourly_operation.csv", role="native_hourly", verify=False)
    model_input_record = None
    if native_input.get("source_path"):
        model_input_record = receipt(native_input["source_path"], native_input.get("sha256"), "model_input")
    else:
        issues.append("Der native Lauf verzeichnet keinen ursprünglichen Inputpfad.")

    # A job must be an ancestor of this exact result, and exactly one verified
    # child output directory must contain it. No registry baseline is consulted.
    jobs_root = root / "outputs_h2" / "gui_runs"
    job = None
    for parent in (directory, *directory.parents):
        if not parent.is_relative_to(root / "outputs_h2"):
            break
        if parent.parent == jobs_root and (parent / "plan.json").is_file():
            job = parent
            break
    if job is not None:
        expected = None
        hash_path = receipt(job / "plan.sha256", role="job_plan_digest")
        if hash_path["integrity"] == "observed_unbound":
            try:
                expected = Path(hash_path["path"]).read_text(encoding="ascii").strip()
            except (OSError, ValueError) as exc:
                issues.append("Plan-Hash ist nicht lesbar: " + str(exc))
        plan, plan_evidence = read(job / "plan.json", expected, "job_plan", require_bound=True)
        result["job_id"] = job.name
        if not expected:
            issues.append("Der GUI-Plan besitzt keinen lesbaren erwarteten SHA-256.")
        candidates = []
        for child in plan.get("execution_plans", []):
            if not isinstance(child, dict):
                continue
            try:
                output = _contained(root, child.get("output_directory"))
                if output.is_relative_to(job) and directory.is_relative_to(output):
                    candidates.append(child)
            except (OSError, ValueError, TypeError) as exc:
                issues.append(str(exc))
        if len(candidates) != 1:
            result["code_binding"] = "ambiguous" if len(candidates) > 1 else "mismatch"
            result["execution_binding"] = result["code_binding"]
            issues.append("GUI-Plan kann dem ausgewählten nativen Ergebnis nicht eindeutig zugeordnet werden.")
        else:
            selected = candidates[0]
            result.update(plan=plan, selected_plan=selected)
            execution_ok = model_input_record is not None and model_input_record["integrity"] == "matches"
            copies = {}
            for entry in plan.get("source_receipts", []):
                if not isinstance(entry, dict):
                    continue
                try:
                    copied = _contained(root, entry.get("copy"))
                    small = copied.is_file() and (copied.suffix in {".json", ".py"} or copied.stat().st_size <= 256 * 1024)
                    if not copied.is_relative_to(job):
                        raise ValueError("Gefrorener Quelldateiverweis liegt außerhalb dieses GUI-Auftrags.")
                except (OSError, ValueError, TypeError) as exc:
                    small = False
                    execution_ok = False
                    issues.append(str(exc))
                item = receipt(entry.get("copy"), entry.get("sha256"), "frozen_source", verify=small)
                if item["integrity"] not in {"matches", "not_checked"}:
                    execution_ok = False
                item["original_path"] = entry.get("original")
                result["source_receipts"].append(item)
                if item["integrity"] != "outside_repository":
                    copies[str(Path(item["path"]).resolve())] = entry
            # All root model Python files are small. Verify those bytes, but
            # leave raw CSVs and source-document payloads lazy.
            try:
                code_root = _contained(root, selected.get("repo_root"))
            except (OSError, ValueError, TypeError) as exc:
                code_root = None
                issues.append(str(exc))
            if code_root != job / "evidence" / "code":
                issues.append("Der gespeicherte Modellcode liegt nicht im Codeordner dieses Auftrags.")
                result["code_binding"] = "mismatch"
            else:
                code_ok = bool(selected.get("code_sha256"))
                for name, digest in selected.get("code_sha256", {}).items():
                    if Path(name).name != name or not name.endswith(".py"):
                        issues.append("Ungültiger Modellcode-Schlüssel im GUI-Plan: " + str(name))
                        code_ok = False
                        continue
                    path = code_root / name
                    item = receipt(path, digest, "model_code")
                    item["name"] = name
                    original = copies.get(str(path), {})
                    item["original_path"] = original.get("original")
                    item["receipt_hash_matches_plan"] = original.get("sha256") == digest
                    code_ok = code_ok and item["integrity"] == "matches" and item["receipt_hash_matches_plan"]
                    result["code_files"].append(item)
                result["code_binding"] = "frozen_job_verified" if code_ok else "mismatch"
            for key, role in (("input", "frozen_original_input"), ("source_metadata", "frozen_input_metadata"),
                              ("design", "frozen_design"), ("cases", "frozen_case_table")):
                entry = selected.get(key)
                if isinstance(entry, dict) and entry.get("path"):
                    item = receipt(entry["path"], entry.get("sha256"), role)
                    if item["integrity"] != "matches":
                        execution_ok = False
                    if key == "source_metadata" and item["integrity"] == "matches":
                        result["input_metadata"], _ = read(entry["path"], entry.get("sha256"), role, require_bound=True)
            cases = selected.get("cases") or {}
            if cases.get("path"):
                try:
                    command_path = _contained(root, cases["path"]).parent / "native_command.json"
                    if not command_path.is_relative_to(job):
                        raise ValueError("Der Befehlsnachweis gehört nicht zum gewählten Auftrag.")
                    result["native_command"], _ = read(command_path, role="native_command")
                    try:
                        expected_command = _planned_command(selected)
                        actual_command = result["native_command"].get("argv")
                        if "runner_flags" not in selected and isinstance(actual_command, list):
                            # Older plans did not persist these workflow-only switches.
                            # Keep them visible as observed, while still comparing every
                            # model argument, input path, solver and requested scenario.
                            workflow_flags = {"--continue-on-infeasible", "--solver-output"}
                            result["legacy_runner_flags"] = [arg for arg in actual_command if arg in workflow_flags]
                            actual_command = [arg for arg in actual_command if arg not in workflow_flags]
                        result["native_command_matches_plan"] = (actual_command == expected_command
                                                                  and result["native_command"].get("shell") is False)
                    except (KeyError, TypeError, ValueError) as exc:
                        result["native_command_matches_plan"] = False
                        issues.append("Befehlsvertrag ist unvollständig: " + str(exc))
                    if not result["native_command_matches_plan"]:
                        issues.append("Gespeicherter nativer Befehl stimmt nicht mit der ausgewählten eingefrorenen Teilausführung überein.")
                        execution_ok = False
                except (OSError, ValueError, TypeError) as exc:
                    issues.append(str(exc))
                    execution_ok = False
            else:
                issues.append("Gefrorene Falltabelle und Befehlsnachweis fehlen im GUI-Plan.")
                execution_ok = False
            # Native result inputs are the sensitivity runner's case inputs;
            # they must remain under this exact execution, not another profile.
            if native_input.get("source_path"):
                try:
                    source = _contained(root, native_input["source_path"])
                    if not source.is_relative_to(_contained(root, selected["output_directory"])):
                        issues.append("Nativer Input gehört nicht zur ausgewählten GUI-Teilausführung.")
                        result["code_binding"] = "mismatch"
                        execution_ok = False
                except (OSError, ValueError, TypeError) as exc:
                    issues.append(str(exc))
                    result["code_binding"] = "mismatch"
                    execution_ok = False
            result["execution_binding"] = "verified" if execution_ok else "mismatch"
            if not execution_ok:
                result["code_binding"] = "mismatch"

    # Read only the sidecar actually recorded in native run metadata. Follow
    # its parent binding, keeping original and transformed inputs separate.
    actual = native_input.get("emission_factor_metadata") or {}
    contract = {}
    if actual.get("source_path"):
        contract, contract_receipt = read(actual["source_path"], actual.get("sha256"), "native_source_contract", require_bound=True)
        result["source_contract"] = contract
        if contract_receipt["integrity"] != "matches" or contract.get("input_sha256") != native_input.get("sha256"):
            issues.append("Nativer Quellenvertrag ist nicht unverändert an den ausgewählten Laufinput gebunden.")
            result["execution_binding"] = "mismatch"
            if job is not None:
                result["code_binding"] = "mismatch"
    seen = set()
    current = contract
    for _ in range(8):
        parent = current.get("parent_input") or {}
        if not parent:
            break
        if parent.get("path"):
            parent_record = receipt(parent["path"], parent.get("sha256"), "parent_input")
            if parent_record["integrity"] != "matches":
                result["execution_binding"] = "mismatch"
                if job is not None:
                    result["code_binding"] = "mismatch"
        path = parent.get("metadata_path")
        if not path or str(path) in seen:
            break
        seen.add(str(path))
        original, item = read(path, parent.get("metadata_sha256"), "parent_input_metadata", require_bound=True)
        result["source_chain"].append({"path": item["path"], "integrity": item["integrity"], "metadata": original})
        if item["integrity"] != "matches":
            result["execution_binding"] = "mismatch"
            if job is not None:
                result["code_binding"] = "mismatch"
        if original:
            result["input_metadata"] = original
        current = original
    if not result["input_metadata"] and contract:
        result["input_metadata"] = contract
    # Legacy runners did not log descriptive preparation sidecars. A sibling
    # can document an input only when its own explicit output hash equals the
    # recorded input bytes. This is weaker than an execution-logged snapshot;
    # preserve that distinction instead of substituting a current registry.
    if not result["input_metadata"] and native_input.get("source_path") and native_input.get("sha256"):
        try:
            source = _contained(root, native_input["source_path"])
            linked = []
            for candidate in (source.with_suffix(".metadata.json"), source.with_name(source.stem + "_metadata.json")):
                if not candidate.is_file():
                    continue
                sidecar, item = read(candidate, role="descriptive_input_sidecar")
                stated = sidecar.get("input_sha256") or sidecar.get("output", {}).get("input_sha256")
                if stated == native_input["sha256"]:
                    linked.append((sidecar, item))
            if len(linked) == 1:
                result["input_metadata"] = linked[0][0]
                result["input_metadata_binding"] = "sidecar_links_recorded_input_hash_not_execution_logged"
                issues.append("Deskriptiver Sidecar bindet den gespeicherten Inputhash; seine Verwendung und Dateifassung wurden im historischen Lauf nicht protokolliert.")
            elif len(linked) > 1:
                issues.append("Mehrere deskriptive Sidecars nennen denselben Inputhash; keine stille Auswahl vorgenommen.")
        except (OSError, ValueError, TypeError) as exc:
            issues.append(str(exc))

    provenance = native_input.get("sensitivity_provenance") or {}
    baseline = provenance.get("baseline_configuration") or contract.get("baseline_configuration") or {}
    if (provenance.get("baseline_configuration") and contract.get("baseline_configuration")
            and provenance["baseline_configuration"] != contract["baseline_configuration"]):
        issues.append("Laufmetadaten und Quellenvertrag nennen verschiedene Sensitivitäts-Basiskonfigurationen.")
        result["execution_binding"] = "mismatch"
        if job is not None:
            result["code_binding"] = "mismatch"
    if baseline.get("path"):
        snapshot, baseline_evidence = read(baseline["path"], baseline.get("sha256"), "baseline_configuration", require_bound=True)
        result["baseline_configuration"] = snapshot
        if baseline_evidence["integrity"] != "matches":
            result["execution_binding"] = "mismatch"
            if job is not None:
                result["code_binding"] = "mismatch"
    else:
        result["baseline_configuration"] = {}

    # Old native runs may have archive-local code snapshots instead of jobs.
    # Verify only this run's binding and code, never hash the entire archive.
    if job is None:
        for parent in (directory, *directory.parents):
            if not parent.is_relative_to(root / "outputs_h2"):
                break
            manifest_path = parent / "archive_manifest.json"
            if not manifest_path.is_file():
                continue
            manifest, manifest_evidence = read(manifest_path, role="archive_manifest")
            key = (directory / "run_metadata.json").relative_to(parent).as_posix()
            if key not in manifest:
                continue
            native_evidence = receipt(directory / "run_metadata.json", manifest[key], "archive_bound_native_metadata")
            result["archive"] = {"root": str(parent), "manifest_path": str(manifest_path),
                                 "manifest_sha256": manifest_evidence["sha256"], "external_manifest_anchor": "not_recorded"}
            contract_path = parent / "run_contract.json"
            run_contract = {}
            if contract_path.is_file() and "run_contract.json" in manifest:
                run_contract, _ = read(contract_path, manifest["run_contract.json"], "archive_run_contract", require_bound=True)
            snapshots = run_contract.get("current_code_snapshot") or []
            if not snapshots:
                snapshots = [{"copy": name, "sha256": digest} for name, digest in manifest.items()
                             if isinstance(name, str) and name.endswith(".py") and "code_snapshot/" in name.replace("\\", "/")]
            all_ok = bool(snapshots) and native_evidence["integrity"] == "matches"
            for snapshot in snapshots:
                if not isinstance(snapshot, dict) or not snapshot.get("copy"):
                    all_ok = False
                    continue
                item = receipt(snapshot["copy"], snapshot.get("sha256"), "model_code", base=parent)
                item["name"] = Path(item["path"]).name
                relative = Path(item["path"]).relative_to(parent).as_posix() if item["integrity"] != "outside_repository" and Path(item["path"]).is_relative_to(parent) else ""
                item["manifest_hash_matches_contract"] = manifest.get(relative) == snapshot.get("sha256")
                all_ok = all_ok and item["integrity"] == "matches" and item["manifest_hash_matches_contract"]
                result["code_files"].append(item)
            result["code_binding"] = "archived_manifest_verified" if all_ok else "mismatch" if snapshots else "missing"
            break
    if result["code_binding"] == "missing":
        issues.append("Keine eindeutig diesem Lauf zugeordnete historische Modellcode-Kopie gefunden; heutiger Code wird nicht als Laufcode eingesetzt.")
    if not result["input_metadata"]:
        issues.append("Kein explizit an diesen Lauf gebundener ursprünglicher Quellen-Sidecar vorhanden.")
    # Stable de-duplication keeps exports concise while retaining every issue.
    result["issues"] = list(dict.fromkeys(issues))
    return result


__all__ = ["build_run_provenance"]
