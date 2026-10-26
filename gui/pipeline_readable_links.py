"""Bind existing physical raw-data CSV views to the exact original bytes."""
import csv
from functools import lru_cache
import hashlib
from pathlib import Path


@lru_cache(maxsize=256)
def _sha(path, size, mtime):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _digest(path):
    stat=path.stat()
    return _sha(str(path),stat.st_size,stat.st_mtime_ns)


@lru_cache(maxsize=4)
def _rows(path, size, mtime):
    if size>512*1024:return []
    with Path(path).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream,delimiter=';'))


def readable_raw_view(root, item, *, index_path=None):
    """No substitute is returned on a source/view mismatch or missing file.

    index_path is only for checking the staged real index before installation;
    the UI always uses the fixed in-project index. Paths in it must remain
    within Pipeline_Dateien. No generated view becomes a historical input.
    """
    root=Path(root).resolve()
    expected=item.get('expected_sha256') or item.get('sha256')
    if not expected or not item.get('path') or item.get('integrity')=='mismatch' or item.get('status')=='mismatch':return None
    try:
        original=Path(item['path']).resolve()
        if not original.is_relative_to(root) or not original.is_file() or _digest(original)!=expected:return None
        index=Path(index_path) if index_path else root/'Pipeline_Dateien/Acht_Schritte/LESBARE_ROHDATEN.csv'
        stat=index.stat()
        rows=_rows(str(index),stat.st_size,stat.st_mtime_ns)
        candidates=[r for r in rows if r.get('Original_SHA256')==expected]
        for row in candidates:
            path=(root/'Pipeline_Dateien'/row['CSV_Leseansicht']).resolve()
            if not path.is_relative_to(root/'Pipeline_Dateien') or not path.is_file():continue
            if _digest(path)!=row['CSV_SHA256']:continue
            return {**row,'path':str(path),'binding':'readable_derived_view_not_model_input'}
    except (OSError,KeyError,ValueError,TypeError):
        return None
    return None
