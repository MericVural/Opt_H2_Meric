"""Readable saved-result labels; never derive demand from current GUI inputs."""
from __future__ import annotations

from collections import Counter
from datetime import datetime
import math
import re

import pandas as pd

from .analysis_intent import PROFILE_LABELS, SCENARIO_LABELS

SOLVERS = {"scipy_highs_milp": "HiGHS (MILP)", "scipy_highs": "HiGHS",
           "scipy-highs": "HiGHS", "gurobi": "Gurobi"}
STATES = {"completed_with_infeasible": "abgeschlossen mit nicht lösbaren Fällen", "completed": "abgeschlossen", "running": "laufend", "queued": "wartend",
          "failed": "fehlgeschlagen", "interrupted": "unterbrochen", "cancelled": "abgebrochen"}
SCENARIOS = {native: label.split(" · ", 1)[0] for native, label in SCENARIO_LABELS.items()}
SCENARIO_NAMES = {label.split(" · ", 1)[0]: label.replace(" · ", ": ")
                  for label in SCENARIO_LABELS.values()}


def _text(value):
    return str(value).strip() if value is not None and pd.notna(value) else ""


def _values(frame, *fields):
    return sorted({value for _, row in frame.iterrows()
                   if (value := next((_text(row.get(f)) for f in fields if _text(row.get(f))), ""))})


def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number >= 0 else None


def _quantity(value):
    # Display precision only; stored values and scientific comparisons are untouched.
    text = f"{value:,.3f}".rstrip("0").rstrip(".") if value >= .001 or value == 0 else f"{value:.6g}"
    return text.translate(str.maketrans({",": ".", ".": ","}))


def annual_quantity_label(frame):
    values, bases = [], set()
    for _, row in frame.iterrows():
        # The selected experiment's base target is NOT the actual demand of an
        # OAT variant. Use that variant's saved requested/delivered quantity.
        requested = row.get("annual_h2_requested_kg")
        has_request = bool(_text(requested))
        value = _number(requested if has_request else row.get("annual_h2_delivered_kg"))
        if value is not None:
            values.append(value)
            bases.add("Nachfrage" if has_request else "Lieferung")
    if not values:
        return "H₂-Jahresmenge nicht belegt"
    label = "H₂-" + next(iter(bases)) if len(bases) == 1 else "H₂-Jahresmenge"
    low, high = _quantity(min(values)), _quantity(max(values))
    amount = low if low == high else low + "–" + high
    result = f"{label}: {amount} kg/Jahr"
    if low != high:
        result += " (mehrere Mengen)"
    if len(values) != len(frame):
        result += " (teilweise unbelegt)"
    return result


def _created_label(frame):
    dates = []
    for job in _values(frame, "gui_job_id"):
        match = re.fullmatch(r"(\d{8}_\d{6})UTC_[0-9a-f]+", job)
        if match:
            try:
                dates.append(datetime.strptime(match[1], "%Y%m%d_%H%M%S").strftime("%d.%m.%Y %H:%M UTC"))
            except ValueError:
                pass
    if dates:
        return dates[0] if len(set(dates)) == 1 else "mehrere Berechnungszeitpunkte"
    # Human-authored registered collection names remain useful for old archives.
    sources = _values(frame, "source_label", "__collection")
    return ", ".join(value for value in sources if not value.startswith("GUI "))


def distinct_option_labels(labels):
    """Keep equal display texts individually selectable, even within the same minute."""
    counts = Counter(labels.values())
    occurrences = Counter()
    result = {}
    for key, label in labels.items():
        occurrences[label] += 1
        result[key] = f"{label} · Ausführung {occurrences[label]}/{counts[label]}" if counts[label] > 1 else label
    return result


def saved_result_label(frame, *, selected_scenarios=None, include_site=False, include_case=False):
    """Describe the exact supplied rows, without changing their selection IDs."""
    parts = [*_values(frame, "gui_run_name"), annual_quantity_label(frame)]
    if include_site:
        sites = _values(frame, "site_label", "site_id")
        if sites:
            parts.append(", ".join(s.replace("_", " ") for s in sites))
    profiles = _values(frame, "demand_profile", "profile")
    if profiles:
        parts.append(" / ".join(PROFILE_LABELS.get(p, p).replace(" · Lieferung ", ": ") for p in profiles))
    scenarios = sorted({SCENARIOS.get(s, s) for s in _values(frame, "scenario_id", "scenario")})
    if scenarios:
        text = SCENARIO_NAMES.get(scenarios[0], scenarios[0]) if len(scenarios) == 1 else "/".join(scenarios)
        if selected_scenarios is not None:
            text += f" ({len(scenarios)}/{len(set(selected_scenarios))} Szenarien)"
        parts.append(text)
    if include_case:
        cases = [c for c in _values(frame, "case_label", "case_id") if c not in ("baseline", "Basisfall")]
        if cases:
            cases = [re.sub(r"^h2_demand_([0-9.]+)pct$", r"\1 % der Basisnachfrage", c) for c in cases]
            parts.append(", ".join(cases))
    solvers = _values(frame, "solver_name")
    if solvers:
        parts.append(" / ".join(SOLVERS.get(s, s) for s in solvers))
    fixed = _values(frame, "fixed_pem_capacity_mw")
    if fixed:
        parts.append("PEM fest: " + " / ".join(fixed) + " MW")
    created = _created_label(frame)
    if created:
        parts.append(created)
    states = [s for s in _values(frame, "gui_job_state") if s != "completed"]
    if states:
        parts.append("Auftrag " + "/".join(STATES.get(s, s) for s in states))
    if any(s != "passed" for s in _values(frame, "gui_validation_status")):
        parts.append("nicht vollständig geprüft")
    return " · ".join(parts)
