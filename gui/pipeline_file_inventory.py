"""Availability and origin are independent facts of the selected file path.

This inventory reads file status only. It never searches by basename to replace
a historical input, changes a source, or starts preprocessing/optimization.
"""
from __future__ import annotations

from pathlib import Path

from gui.pipeline_display_data import classify_artifact
from gui.pipeline_origins import classify_origin


FIELDS = ("inputs", "scripts", "outputs", "source_material", "parameter_evidence", "evidence")


def file_status(root, item):
    """Report physical availability without claiming source quality/run use."""
    if item.get("binding") == "in_memory_not_a_file" or item.get("kind") == "memory":
        return {"id": "memory", "label": "Übergabe im Arbeitsspeicher · keine eigene Datei"}
    value = item.get("path")
    if not value:
        if item.get("binding") == "historical_code_missing":
            return {"id": "historical_version_unavailable", "label": "Historische Codefassung nicht archiviert / nicht zugeordnet"}
        return {"id": "path_not_recorded", "label": "Originaldateipfad nicht protokolliert"}
    try:
        path = Path(value)
        path = (path if path.is_absolute() else Path(root) / path).resolve()
        if path.is_file():
            return {"id": "present", "label": "Datei vorhanden", "path": str(path)}
        if path.is_dir():
            return {"id": "directory", "label": "Verzeichnis vorhanden · keine einzelne Datei", "path": str(path)}
    except (OSError, ValueError, TypeError):
        return {"id": "unreadable", "label": "Dateipfad kann nicht geprüft werden"}
    return {"id": "missing", "label": "Datei am protokollierten Pfad nicht vorhanden", "path": str(path)}


def origin_explanation(origin, status):
    """Keep an open attribution distinct from a genuinely absent artifact."""
    if status["id"] == "memory":
        return status["label"]
    if status["id"] in {"path_not_recorded", "historical_version_unavailable", "missing", "unreadable"}:
        return status["label"]
    if origin.get("kind") != "unproven":
        return "Herkunftsbeleg zugeordnet; Verwendung und wissenschaftliche Eignung separat prüfen."
    reason = origin.get("reason")
    if reason:
        return str(reason)
    limits = origin.get("limits") or []
    return str(limits[-1]) if limits else "Datei ist vorhanden; ein ausreichender Herkunftsbeleg ist noch nicht zugeordnet."


def collect_file_inventory(steps, root):
    """One row per actual path; unresolved slots remain separate by step/role.

    Repeated reads and multiple functions do not inflate physical file counts.
    In-memory objects do not count as missing files. Hash statuses are copied
    from existing bound receipts; this does not introduce new hash assertions.
    """
    grouped = {}
    for step in steps:
        for field in FIELDS:
            for item in step.get(field, []):
                if not isinstance(item, dict):
                    continue
                status = file_status(root, item)
                if status["id"] == "memory":
                    continue
                identity = status.get("path") or (step.get("id"), field, item.get("role"), item.get("name"))
                record = grouped.setdefault(identity, {"item": item, "status": status, "steps": [], "roles": [], "functions": [], "bindings": [], "origins": [], "integrities": []})
                for key, value in (("steps", step.get("title") or step.get("id")), ("roles", item.get("role")),
                                   ("functions", item.get("function")), ("bindings", item.get("binding")),
                                   ("integrities", item.get("integrity") or item.get("status"))):
                    if value and str(value) not in record[key]:
                        record[key].append(str(value))
                # Function-scoped original/adapted evidence must stay scoped;
                # a whole-file row never borrows one function's origin label.
                record["origins"].append(item)
    rows = []
    for record in grouped.values():
        item = record["item"]
        status = record["status"]
        file_item = {k: v for k, v in item.items() if k != "function"}
        origin = classify_origin(root, file_item)
        kind = classify_artifact(item)["kind"]
        rows.append({"Datei": status.get("path") or item.get("name") or "Kein gespeicherter Dateipfad",
                     "Dateistatus": status["label"], "Herkunft": origin.get("label"),
                     "Herkunftsstatus": origin.get("kind"), "Erklärung": origin_explanation(origin, status),
                     "Rolle": " · ".join(record["roles"]), "Schritte": " · ".join(record["steps"]),
                     "Funktionen": " · ".join(record["functions"]), "Verwendungsbeleg": " · ".join(record["bindings"]),
                     "Vorhandene Integritätsangaben": " · ".join(record["integrities"]),
                     "Dateityp": kind, "Statuscode": status["id"]})
    return rows


def inventory_counts(rows):
    return {"files": sum(r["Statuscode"] in {"present", "missing", "unreadable"} for r in rows),
            "present": sum(r["Statuscode"] == "present" for r in rows),
            "missing": sum(r["Statuscode"] == "missing" for r in rows),
            "unrecorded": sum(r["Statuscode"] in {"path_not_recorded", "historical_version_unavailable"} for r in rows),
            "origin_open_present": sum(r["Statuscode"] == "present" and r["Herkunftsstatus"] == "unproven" for r in rows)}


__all__ = ["file_status", "origin_explanation", "collect_file_inventory", "inventory_counts"]
