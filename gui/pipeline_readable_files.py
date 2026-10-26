"""Bounded, read-only inspection of actual pipeline files for human readers.

Original bytes stay unchanged. A readable CSV derived from a recognized provider
JSON is an on-demand display export, never an original CSV or new model input.
Unknown JSON is not coerced into a table of purported scientific observations.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

MAX_JSON_BYTES = 16 * 1024 * 1024
MAX_ORIGINAL_CSV_BYTES = 8 * 1024 * 1024
MAX_CONVERTED_ROWS = 100_000
MAX_TEXT_BYTES = 96 * 1024
MAX_WORKBOOK_CSV_CELLS = 250_000


def _scalar(value):
    return value is None or isinstance(value, (str, int, float, bool))


def _observations(document):
    """Recognize provider data schemas, preserving original fields and values."""
    hourly = document.get("hourly")
    if (isinstance(hourly, dict) and isinstance(document.get("hourly_units"),dict)
            and "time" in document["hourly_units"] and "latitude" in document and "longitude" in document
            and isinstance(hourly.get("time"), list) and hourly["time"]):
        size = len(hourly["time"])
        if (len(hourly) > 1 and all(isinstance(t, str) for t in hourly["time"])
                and all(isinstance(v, list) and len(v) == size and all(_scalar(x) for x in v) for v in hourly.values())):
            return pd.DataFrame(hourly), "Open-Meteo: stündliche Originalwerte", document.get("hourly_units", {}), [
                "Die Spalte time und alle Messvektoren bleiben wie im JSON erhalten; keine Wetterinterpolation oder Modellaufbereitung.",
                "Zeitdefinition laut Originalantwort: timezone=" + str(document.get("timezone")) + "; utc_offset_seconds=" + str(document.get("utc_offset_seconds")) + "."]
    series = document.get("series")
    if isinstance(series, list) and series and isinstance(document.get("meta_data"),dict):
        if all(isinstance(r, list) and len(r) == 2 and isinstance(r[0], (int, float)) and not isinstance(r[0], bool)
               and (r[1] is None or isinstance(r[1], (int, float)) and not isinstance(r[1], bool)) for r in series):
            table = pd.DataFrame(series, columns=["epoch_ms", "value"])
            try:
                table["timestamp_utc"] = pd.to_datetime(table.epoch_ms, unit="ms", utc=True, errors="raise").map(lambda t:t.isoformat())
            except (ValueError, OverflowError, TypeError):
                return None
            return table, "SMARD: Originalzeitreihe", {"epoch_ms":"Millisekunden seit Unix-Epoche", "timestamp_utc":"UTC; eigene lesbare Zeitdarstellung"}, [
                "epoch_ms und value stammen unverändert aus series. timestamp_utc ist nur die zusätzlich lesbar dargestellte UTC-Zeit.",
                "Die Einheit von value wird aus diesem JSON-Schema nicht erfunden; den konkreten Quellenvertrag beachten. Negative Werte bleiben erhalten."]
    included = document.get("included")
    if isinstance(included, list) and included and isinstance(document.get("data"), dict):
        rows = []
        for item in included:
            attributes = item.get("attributes") if isinstance(item, dict) else None
            values = attributes.get("values") if isinstance(attributes, dict) else None
            if not isinstance(values, list) or not values or item.get("id") is None:
                return None
            if not all(isinstance(v, dict) and isinstance(v.get("datetime"), str) and "value" in v
                       and all(_scalar(cell) for cell in v.values()) for v in values):
                return None
            for value in values:
                row = {"series_id":item["id"], "series_title":attributes.get("title", item.get("type")), "magnitude":attributes.get("magnitude")}
                row.update(value)
                rows.append(row)
                if len(rows) > MAX_CONVERTED_ROWS:
                    return None
        return pd.DataFrame(rows), "REE: Originalreihen aus included.attributes.values", {}, [
            "Alle enthaltenen Reihen bleiben über series_id und series_title getrennt; nicht jede Reihe wurde im Modell verwendet.",
            "datetime, value und gegebenenfalls percentage bleiben Originalfelder. Keine stillschweigende Auswahl der Preisreihe und keine erfundene Einheit."]
    return None


def inspect_file(root, item, *, preview_rows=200):
    """Inspect one repository file without executing, changing or acquiring data.

    Returns a dictionary with a bounded ``preview`` DataFrame (or None), optional
    in-memory ``csv_bytes``, ``text_preview``, source binding and explicit limits.
    ``rows_count`` is None when only a bounded CSV prefix was read; this never
    claims that a preview is the full file. Provider JSON conversion is bounded.
    External library data need a separate explicit allowlisted entry point.
    """
    root = Path(root).resolve()
    record = item if isinstance(item, dict) else {"path":str(item)}
    supplied = record.get("path")
    result = {"kind":"missing", "label":"Datei nicht verfügbar", "source_path":str(supplied) if supplied else None,
              "source_binding":{"expected_sha256":record.get("expected_sha256") or record.get("sha256"), "actual_sha256":None,
                                "integrity":"not_checked", "declared_role":record.get("role"), "usage_binding":record.get("binding")},
              "columns":[], "units":{}, "rows_count":None, "preview_rows_count":0, "preview":None,
              "csv_bytes":None, "csv_name":None, "csv_origin":None, "text_preview":None,
              "notes":[], "preview_truncated":False, "read_only":True}
    if not supplied:
        result["notes"].append("Kein konkreter Originaldateipfad gespeichert; es wird keine Ersatzdatei angenommen.")
        return result
    try:
        path = Path(supplied)
        path = (path if path.is_absolute() else root/path).resolve()
        if not path.is_relative_to(root):
            result.update(kind="outside_repository", label="Datei außerhalb des freigegebenen Projektordners")
            result["source_binding"]["integrity"] = "outside_repository"
            result["notes"].append("Externe Bibliotheksdaten benötigen einen gesondert freigegebenen Zugriff; Datei wurde nicht gelesen.")
            return result
        result["source_path"] = str(path)
        if not path.is_file():
            result["source_binding"]["integrity"] = "missing"
            result["notes"].append("Die konkrete Datei fehlt im Projektordner.")
            return result
        size = path.stat().st_size
        result["size_bytes"] = size
        limit = max(1, min(int(preview_rows), 1000))
        suffix = path.suffix.lower()
        if suffix == ".csv":
            table = pd.read_csv(path, nrows=limit+1)
            truncated = len(table) > limit
            result.update(kind="table", label="Original-CSV: " + path.name, columns=list(table.columns),
                          rows_count=None if truncated else len(table), preview=table.head(limit),
                          preview_rows_count=min(limit,len(table)), preview_truncated=truncated,
                          csv_name=path.name, csv_origin="original_file")
            if size <= MAX_ORIGINAL_CSV_BYTES:
                result["csv_bytes"] = path.read_bytes()
            else:
                result["notes"].append("Große Original-CSV: nur der begrenzte Tabellenanfang wird geladen; vollständiger Originaldownload separat über den Dateipfad.")
            if truncated:
                result["notes"].append("Vorschau zeigt nur die ersten " + str(limit) + " Zeilen; Gesamtzeilenzahl wurde nicht vollständig eingelesen.")
        elif suffix == ".xlsx":
            if size > MAX_JSON_BYTES:
                result.update(kind="original_file",label="Große Originalarbeitsmappe: " + path.name)
                result["notes"].append("Arbeitsmappe überschreitet die begrenzte Vorschaugröße; Originaldownload separat.")
                return result
            with pd.ExcelFile(path, engine="openpyxl") as book:
                sheets = list(book.sheet_names)
                if not sheets:
                    raise ValueError("Arbeitsmappe enthält kein sichtbares Tabellenblatt.")
                sheet = "costs" if "costs" in sheets else sheets[0]
                sheet_limit = min(limit, 200)
                table = book.parse(sheet_name=sheet, nrows=sheet_limit+1)
                truncated = len(table) > sheet_limit
                csv_limit = max(1, min(MAX_CONVERTED_ROWS, MAX_WORKBOOK_CSV_CELLS // max(1,len(table.columns))))
                complete = book.parse(sheet_name=sheet, nrows=csv_limit+1) if truncated else table
                csv_complete = len(complete) <= csv_limit
                result.update(kind="table", file_format="xlsx", label="Originalarbeitsmappe: " + path.name + " · Blatt " + sheet,
                              sheet_name=sheet, sheet_names=sheets, columns=list(table.columns),
                              rows_count=len(complete) if csv_complete else None,
                              preview=table.head(sheet_limit), preview_rows_count=min(sheet_limit,len(table)), preview_truncated=truncated,
                              csv_name=path.stem + "." + sheet + ".lesbare_arbeitsblattansicht.csv",
                              csv_origin="derived_worksheet_view_not_original_csv")
                if csv_complete:
                    result["csv_bytes"] = complete.to_csv(index=False).encode("utf-8-sig")
                else:
                    result["notes"].append("Vollständiges Arbeitsblatt überschreitet die CSV-Ansichtsgrenze; keine abgeschnittene Tabelle als vollständigen CSV-Download angeboten.")
                result["notes"].extend([
                    "Tabellenkopf und gespeicherte Zellwerte stammen aus Blatt " + sheet + "; gleichnamige oder leere Spaltenköpfe können für die Tabellenanzeige technisch unterschieden werden.",
                    "Die CSV ist eine abgeleitete lesbare Arbeitsblattansicht, keine beschaffte Original-CSV und kein zusätzlicher Modellinput. Die XLSX-Originaldatei bleibt unverändert.",
                    "Gespeicherte Zellwerte beziehungsweise vorhandene Formelcachewerte werden gelesen. Keine Formelausführung, Neuberechnung oder Rückschreibung."])
        elif suffix == ".py":
            with path.open("rb") as handle:
                raw = handle.read(MAX_TEXT_BYTES+1)
            result.update(kind="script", label="Python-Skript als Text: " + path.name,
                          text_preview=raw[:MAX_TEXT_BYTES].decode("utf-8-sig",errors="replace"), preview_truncated=len(raw)>MAX_TEXT_BYTES)
            result["notes"].append("Reine Textansicht; dieses Skript wird nicht importiert oder ausgeführt.")
        elif suffix == ".json":
            if size > MAX_JSON_BYTES:
                result.update(kind="large_json",label="Großes Original-JSON: " + path.name)
                result["notes"].append("Die Datei überschreitet die Vorschaugrenze; kein vollständiges Einlesen oder Umwandeln. Originaldownload separat.")
                return result
            raw = path.read_bytes()
            payload = json.loads(raw.decode("utf-8-sig"))
            lowered = path.name.lower()
            role = str(record.get("role", "")).casefold()
            technical_name = (lowered.endswith((".receipt.json", ".metadata.json", "_metadata.json"))
                              or any(marker in lowered for marker in ("_report.json", "_manifest.json"))
                              or lowered in {"plan.json", "status.json", "worker.json"})
            technical_role = any(word in role for word in ("sidecar", "quellenvertrag", "receipt", "prüfbericht", "metadaten", "freigabe-registry"))
            observations = None if technical_name or technical_role or not isinstance(payload,dict) else _observations(payload)
            if observations is not None:
                table, description, units, notes = observations
                if len(table) > MAX_CONVERTED_ROWS:
                    result.update(kind="large_json",label="Original-JSON mit zu vielen Beobachtungen: " + path.name)
                    result["notes"].append("Keine unvollständige CSV als vollständigen Datensatz angeboten.")
                    return result
                result.update(kind="jsonraw", label=description + " — lesbare CSV-Ansicht aus Original-JSON",
                              columns=list(table.columns), units=units, rows_count=len(table), preview=table.head(limit),
                              preview_rows_count=min(limit,len(table)), preview_truncated=len(table)>limit,
                              csv_bytes=table.to_csv(index=False).encode("utf-8-sig"),
                              csv_name=path.stem + ".lesbare_ansicht.csv",csv_origin="derived_readable_view_not_original_csv")
                result["notes"].extend(notes)
                result["notes"].append("Diese CSV wird nur für Ansicht/Download aus dem Original-JSON erzeugt. Sie ist keine ursprünglich beschaffte CSV, kein Modellinput und verändert die Originaldatei nicht.")
            else:
                result.update(kind="technical_receipt" if technical_name or technical_role else "json_details",
                              label=("Technischer Vertrag/Nachweis: " if technical_name or technical_role else "JSON-Datei ohne freigegebenes Datentabellenschema: ") + path.name,
                              text_preview=json.dumps(payload,ensure_ascii=False,indent=2)[:MAX_TEXT_BYTES],
                              preview_truncated=len(raw)>MAX_TEXT_BYTES)
                result["notes"].append("Keine wissenschaftlichen Datenzeilen aus unbekanntem oder technischem JSON abgeleitet; Originalinhalt bleibt als Detailtext verfügbar.")
        elif suffix in {".txt", ".md"}:
            with path.open("rb") as handle:
                raw = handle.read(MAX_TEXT_BYTES+1)
            result.update(kind="text", label="Textdatei: " + path.name,
                          text_preview=raw[:MAX_TEXT_BYTES].decode("utf-8-sig",errors="replace"),preview_truncated=len(raw)>MAX_TEXT_BYTES)
        else:
            result.update(kind="original_file",label="Originaldatei: " + path.name)
            result["notes"].append("Für dieses Format wird keine zusätzliche Tabellenumwandlung behauptet; Originaldatei separat bereitstellen.")
        if size <= MAX_JSON_BYTES:
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            expected = result["source_binding"]["expected_sha256"]
            result["source_binding"].update(actual_sha256=actual,integrity="matches" if actual==expected else "mismatch" if expected else "observed_unbound")
        return result
    except (OSError, ValueError, TypeError, pd.errors.ParserError, UnicodeError) as exc:
        result.update(kind="unreadable", label="Dateivorschau nicht verfügbar")
        result["notes"].append(type(exc).__name__ + ": " + str(exc))
        return result


__all__ = ["inspect_file"]
