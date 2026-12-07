"""Read-only process identity checks. An inaccessible process is never dead."""
from datetime import datetime, timezone
from pathlib import Path


def process_snapshot():
    try:
        import psutil
    except ImportError:
        return {"available": False, "reason": "psutil fehlt; Prozessstatus nicht geprüft."}
    processes, inaccessible = [], []
    try:
        for process in psutil.process_iter(['pid', 'name']):
            if 'python' not in (process.info.get('name') or '').lower():
                continue
            try:
                processes.append({'pid': process.pid, 'create_time': process.create_time(),
                                  'cmdline': process.cmdline()})
            except psutil.NoSuchProcess:
                continue
            except psutil.AccessDenied:
                inaccessible.append(process.pid)
    except (OSError, psutil.Error) as exc:
        return {"available": False, "reason": str(exc)}
    return {"available": True, "processes": processes, "inaccessible_pids": inaccessible,
            "checked_at_utc": datetime.now(timezone.utc).isoformat()}


def process_identity(pid):
    try:
        import psutil
        return {"pid": pid, "create_time": psutil.Process(pid).create_time()}
    except (ImportError, OSError):
        return {"pid": pid}
    except psutil.Error:
        return {"pid": pid}


def _same_path(left, right):
    try:
        return Path(left).resolve() == Path(right).resolve()
    except (OSError, ValueError, TypeError):
        return False


def _argument(argv, flag):
    try:
        return argv[argv.index(flag) + 1]
    except (ValueError, IndexError):
        return None


def observe_job(job, record, status, snapshot):
    if not snapshot.get('available'):
        return {"state": "unknown", "reason": snapshot.get('reason', 'Prozessabfrage nicht verfügbar.')}
    workers, native = [], []
    for process in snapshot.get('processes', []):
        argv = process.get('cmdline') or []
        if any(_same_path(arg, job / 'evidence/gui/jobs.py') for arg in argv[1:]) and _same_path(_argument(argv, '--worker'), job):
            expected = status.get('worker_identity', {})
            if expected.get('create_time') is None or (
                    expected.get('pid') == process['pid'] and
                    abs(expected['create_time'] - process['create_time']) < .01):
                workers.append(process['pid'])
        for plan in record.get('execution_plans', []):
            script = Path(plan.get('repo_root', job / 'evidence/code')) / 'run_h2_sensitivity.py'
            if any(_same_path(arg, script) for arg in argv[1:]) and _same_path(_argument(argv, '--output-dir'), plan['output_directory']):
                expected = status.get('native_identity', {})
                if expected.get('pid') == process['pid'] and expected.get('create_time') is not None:
                    if abs(expected['create_time'] - process['create_time']) >= .01:
                        continue
                native.append(process['pid'])
    state = 'alive' if workers or native else ('unknown' if snapshot.get('inaccessible_pids') else 'missing')
    return {"state": state, "worker_pids": workers, "native_pids": native,
            "worker_missing": bool(native and not workers),
            "checked_at_utc": snapshot.get('checked_at_utc'),
            "reason": {'alive': 'Auftrag über Prozessbefehlszeile und Identität zugeordnet.',
                       'missing': 'Kein zugehöriger Worker- oder nativer Rechenprozess vorhanden.',
                       'unknown': 'Mindestens eine Python-Prozessidentität ist nicht lesbar.'}[state]}
