"""Persistent GUI selection preferences; native results remain untouched."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3

from .case_study_registry import contained_path


def preference_path(root):
    return contained_path(root, 'outputs_h2/gui_preferences/hidden_results.sqlite')


def _key(root, directory, *, must_exist=False):
    path = contained_path(root, directory, must_exist=must_exist)
    outputs = contained_path(root, 'outputs_h2')
    if path == outputs or not path.is_relative_to(outputs):
        raise ValueError('Nur gespeicherte Ergebnisordner unter outputs_h2 sind auswählbar.')
    return path.relative_to(outputs).as_posix().casefold(), path


def hidden_result_keys(root):
    path = preference_path(root)
    if not path.is_file():
        return set()
    try:
        with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=10) as db:
            return {row[0] for row in db.execute('SELECT result_key FROM hidden_results')}
    except sqlite3.Error as exc:
        raise ValueError('Die gespeicherte Ergebnisauswahl kann nicht gelesen werden.') from exc


def visible_results(frame, root):
    """Filter native rows BEFORE duplicate/family grouping, never alter their values."""
    if frame.empty or '__result_directory' not in frame:
        return frame
    hidden = hidden_result_keys(root)
    if not hidden:
        return frame
    keep = [ _key(root, path)[0] not in hidden for path in frame['__result_directory'] ]
    return frame.loc[keep].copy()


def hide_results(root, frame):
    """Remove precisely the selected rows and their currently represented copies."""
    entries = {}
    for _, row in frame.iterrows():
        copies = row.get('__result_copies')
        if isinstance(copies, str):
            copies = json.loads(copies)
            if not isinstance(copies, list) or not all(isinstance(item, dict) for item in copies):
                raise ValueError('Ungültige Herkunft der ausgewählten Ergebnisfälle.')
        else:
            copies = []
        for item in [row, *copies]:
            key, path = _key(root, item['__result_directory'], must_exist=True)
            summary = path / 'summary.csv'
            if not summary.is_file():
                raise ValueError('Der ausgewählte Fall besitzt keine gespeicherte Zusammenfassung.')
            entries[key] = (str(path), hashlib.sha256(summary.read_bytes()).hexdigest())
    if not entries:
        return []
    path = preference_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    added = []
    try:
        with sqlite3.connect(path, timeout=10) as db:
            db.execute('CREATE TABLE IF NOT EXISTS hidden_results ('
                       'result_key TEXT PRIMARY KEY, result_directory TEXT NOT NULL, '
                       'summary_sha256 TEXT NOT NULL, hidden_utc TEXT NOT NULL)')
            stamp = datetime.now(timezone.utc).isoformat()
            for key, (directory, digest) in entries.items():
                cursor = db.execute('INSERT OR IGNORE INTO hidden_results VALUES (?, ?, ?, ?)',
                                    (key, directory, digest, stamp))
                if cursor.rowcount:
                    added.append(key)
    except sqlite3.Error as exc:
        raise ValueError('Die Fälle konnten nicht aus der Auswahl entfernt werden.') from exc
    return added


def restore_results(root, keys):
    """Undo only one recorded removal; other selections remain hidden."""
    path = preference_path(root)
    if not path.is_file() or not keys:
        return
    try:
        with sqlite3.connect(path, timeout=10) as db:
            db.executemany('DELETE FROM hidden_results WHERE result_key = ?', [(key,) for key in keys])
    except sqlite3.Error as exc:
        raise ValueError('Die Fälle konnten nicht wieder in die Auswahl aufgenommen werden.') from exc
