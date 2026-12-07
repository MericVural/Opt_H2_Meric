"""Case lifecycle evidence; no optimization parameters or model equations."""
from datetime import datetime, timezone


def now():
    return datetime.now(timezone.utc).isoformat()


class CaseProgress:
    def __init__(self, path, cases, scenarios, write_json):
        self.path, self.write_json = path, write_json
        self.rows = [{"case_id": case.case_id, "case_label": case.label,
                      "scenario": scenario.value, "phase": "pending",
                      "solver_status": "not_started", "export_status": "not_started",
                      "started_at_utc": None, "finished_at_utc": None}
                     for case in cases for scenario in scenarios]
        self.current = None
        self.save()

    def save(self):
        try:
            self.write_json({"schema_version": "case-progress-1", "updated_at_utc": now(),
                             "cases": self.rows}, self.path)
        except OSError as exc:
            # Telemetry must not discard an optimal solution on a sharing lock.
            print(f"H2_PROGRESS_WRITE_ERROR {now()} {type(exc).__name__}: {exc}", flush=True)

    def start(self, outcome):
        self.current = next(row for row in self.rows
                            if (row['case_id'], row['scenario']) ==
                            (outcome['case_id'], outcome['scenario']))
        self.current.update(outcome, started_at_utc=now(), phase="input_validation")
        self.save()
        print(f"H2_CASE_START {self.current['started_at_utc']} "
              f"{outcome['case_id']} / {outcome['scenario']}", flush=True)

    def update(self, **fields):
        self.current.update(fields, updated_at_utc=now())
        self.save()
        print(f"H2_CASE_PHASE {self.current['updated_at_utc']} "
              f"{self.current['case_id']} / {self.current['scenario']} "
              f"{self.current['phase']} solver={self.current['solver_status']} "
              f"export={self.current['export_status']}", flush=True)

    def finish(self, **fields):
        self.update(**fields, finished_at_utc=now())
        print(f"H2_CASE_END {self.current['finished_at_utc']} "
              f"{self.current['case_id']} / {self.current['scenario']} "
              f"solver={self.current['solver_status']} export={self.current['export_status']}", flush=True)

    def fail(self, exc):
        # A successfully solved model can still fail while exporting its files.
        phase = self.current['phase']
        fields = {"phase": phase + "_failed", "error_type": type(exc).__name__, "error": str(exc)}
        if phase == "exporting":
            fields['export_status'] = 'failed'
        elif phase == "postprocessing":
            fields['export_status'] = 'not_started'
        elif phase == "solving":
            fields['solver_status'] = getattr(exc, 'solver_status', None) or 'error'
        self.finish(**fields)
