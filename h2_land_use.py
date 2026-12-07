"""Optional, independently released PV and wind land budgets (ha, MW).

No empirical land values or cost assumptions are supplied by this module.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
import math


@dataclass(frozen=True, slots=True)
class AreaBudget:
    enabled: bool = False
    available_area_ha: float | None = None
    specific_area_ha_per_mw: float | None = None
    capacity_basis: str | None = None
    area_basis: str | None = None
    provenance: dict = field(default_factory=dict)

    def validate(self, technology: str) -> None:
        if type(self.enabled) is not bool:
            raise ValueError(f"{technology}: enabled must be boolean.")
        for name, value in (("available_area_ha", self.available_area_ha),
                            ("specific_area_ha_per_mw", self.specific_area_ha_per_mw)):
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))
                    or not math.isfinite(value) or value < 0
                    or (name == "specific_area_ha_per_mw" and value == 0)):
                raise ValueError(f"{technology}.{name}: invalid land parameter.")
        if not isinstance(self.provenance, dict):
            raise ValueError(f"{technology}: provenance must be an object.")
        if not self.enabled:
            return
        if self.available_area_ha is None or self.specific_area_ha_per_mw is None:
            raise ValueError(f"{technology}: enabled land budget requires both area parameters; no defaults.")
        expected_capacity = "MWp_DC" if technology == "pv" else "MW_rated"
        expected_area = "total_pv_site" if technology == "pv" else "total_wind_park"
        if self.capacity_basis != expected_capacity or self.area_basis != expected_area:
            raise ValueError(f"{technology}: expected {expected_capacity} and {expected_area}.")
        if self.provenance.get("status") not in ("user_approved", "synthetic_test", "user_scenario"):
            raise ValueError(f"{technology}: explicit scientific release or synthetic_test declaration required.")
        for name in ("area_source", "specific_area_source", "geographic_boundary",
                     "limitations", "approval_reference"):
            if not isinstance(self.provenance.get(name), str) or not self.provenance[name].strip():
                raise ValueError(f"{technology}: missing provenance.{name}.")
        if self.provenance.get("status") == "user_scenario":
            return  # A chosen scenario has no invented literature/reference year.
        for name in ("area_reference_year", "specific_area_reference_year"):
            if type(self.provenance.get(name)) is not int or not 1900 <= self.provenance[name] <= 2200:
                raise ValueError(f"{technology}: missing or invalid provenance.{name}.")


@dataclass(frozen=True, slots=True)
class LandUseConfig:
    site_id: str | None = None
    pv: AreaBudget = field(default_factory=AreaBudget)
    wind: AreaBudget = field(default_factory=AreaBudget)
    overlap_policy: str = "unresolved"
    overlap_evidence: str | None = None
    overlap_approval_reference: str | None = None
    max_pv_capacity_mw: float | None = None
    max_wind_capacity_mw: float | None = None
    fixed_pem_capacity_mw: float | None = None
    manual_comparison: dict | None = None

    def validate(self) -> None:
        for name in CAPACITY_FIELDS:
            _finite_nonnegative(getattr(self, name), name)
        if self.manual_comparison is not None:
            validate_manual_limits(self.manual_comparison)
            for name in CAPACITY_FIELDS:
                if getattr(self, name) != self.manual_comparison[name]:
                    raise ValueError(f"{name}: shared manual input and effective capacity disagree.")
            for tech in ("pv", "wind"):
                area = self.manual_comparison[f"max_{tech}_area_ha"]
                if area is not None:
                    budget = getattr(self, tech)
                    if (not budget.enabled or budget.available_area_ha != area
                            or budget.specific_area_ha_per_mw != self.manual_comparison[f"{tech}_specific_area_ha_per_mw"]):
                        raise ValueError(f"{tech}: shared manual input and effective area disagree.")
        for name in ("pv", "wind"):
            budget = getattr(self, name)
            if not isinstance(budget, AreaBudget):
                raise ValueError(f"land_use.{name} must be an AreaBudget.")
            budget.validate(name)
            if budget.enabled and budget.provenance.get("status") == "user_scenario" and self.manual_comparison is None:
                raise ValueError("Manual scenario land requires its shared manual comparison contract.")
        if self.pv.enabled or self.wind.enabled:
            if not isinstance(self.site_id, str) or not self.site_id.strip():
                raise ValueError("Active land budgets require an explicit site_id.")
        if self.pv.enabled and self.wind.enabled:
            if (self.overlap_policy not in ("separate_areas", "approved_co_use")
                    or not isinstance(self.overlap_evidence, str) or not self.overlap_evidence.strip()):
                raise ValueError("PV/wind overlap must be resolved explicitly before using both budgets.")
            if self.overlap_policy == "approved_co_use" and (
                    not isinstance(self.overlap_approval_reference, str) or not self.overlap_approval_reference.strip()):
                raise ValueError("Shared PV/wind land requires explicit co-use approval.")

    def metadata(self) -> dict:
        values = asdict(self)
        # Do not change historical exports/identities when the extension is unused.
        for key in (*CAPACITY_FIELDS, "manual_comparison"):
            if values[key] is None:
                values.pop(key)
        return {"schema_version": "land-use-1", **values}


def load_land_use(spec: dict | None, *, site_id: str) -> LandUseConfig:
    if spec is None:
        return LandUseConfig(site_id=site_id)
    if not isinstance(spec, dict) or spec.get("schema_version") != "land-use-1":
        raise ValueError("land_use requires schema_version land-use-1.")
    values = {k: v for k, v in spec.items() if k != "schema_version"}
    if values.get("site_id") != site_id:
        raise ValueError("Land budget site_id differs from the selected EU site.")
    try:
        for name in ("pv", "wind"):
            values[name] = AreaBudget(**values[name])
        result = LandUseConfig(**values)
    except (KeyError, TypeError) as exc:
        raise ValueError("Incomplete or unknown land_use fields.") from exc
    result.validate()
    return result


def land_use_identity(metadata: dict) -> dict | None:
    """Preserve legacy identities when no land constraint is active."""
    spec = metadata.get("land_use")
    if spec is None:
        return None
    if not isinstance(spec, dict) or any(not isinstance(spec.get(name), dict) for name in ("pv", "wind")):
        raise ValueError("Malformed land-use identity.")
    if not any(spec[name].get("enabled") for name in ("pv", "wind")) and not any(spec.get(k) is not None for k in CAPACITY_FIELDS):
        return None
    return spec


def land_use_results(config: LandUseConfig, capacities: dict) -> dict:
    """Missing/inactive assumptions stay null, never zero or a default factor."""
    result = {}
    for name in ("pv", "wind"):
        budget = getattr(config, name)
        result[f"{name}_land_enabled"] = budget.enabled
        values = dict(available_area_ha=None, used_area_ha=None, remaining_area_ha=None,
                      area_utilization_percent=None, area_binding=None)
        if budget.enabled:
            area = budget.available_area_ha
            used = capacities[f"{name}_capacity_mw"] * budget.specific_area_ha_per_mw
            tolerance = 1e-6 * max(1.0, area)
            values.update(available_area_ha=area, used_area_ha=used, remaining_area_ha=area-used,
                          area_utilization_percent=100*used/area if area > 0 else None,
                          area_binding=abs(area-used) <= tolerance)
        result.update({f"{name}_{key}": value for key, value in values.items()})
    result["land_use_status"] = ("standardized_scenario" if config.manual_comparison is not None else "synthetic_test" if any(
        getattr(config, name).enabled and getattr(config, name).provenance.get("status") == "synthetic_test"
        for name in ("pv", "wind")) else "user_approved" if config.pv.enabled or config.wind.enabled else "disabled")
    return result


# A shared design controls both EU sites; no empirical values are supplied here.
_COMMON_FIELDS = {
    "schema_version", "enabled", "common_pv_area_ha", "common_wind_area_ha",
    "common_pv_specific_area_ha_per_mwp_dc", "common_wind_specific_area_ha_per_mw",
    "comparison_kind", "geographic_scope", "geographic_rule",
    "availability_reference_year", "approval_reference",
}
_COMMON_SITES = {"hamburg_moorburg", "huelva_la_rabida"}
_COMMON_NUMBERS = {
    "pv": ("common_pv_area_ha", "common_pv_specific_area_ha_per_mwp_dc"),
    "wind": ("common_wind_area_ha", "common_wind_specific_area_ha_per_mw"),
}


def load_eu_land_use(design: dict, *, site_id: str) -> LandUseConfig:
    """Resolve shared values and validate BOTH sites before returning either one.

    The existing solver consumes the resulting AreaBudget objects unchanged.
    Site-specific evidence remains mandatory; a common scenario is not evidence
    of local availability. Inactive/absent common contracts preserve legacy use.
    """
    from copy import deepcopy
    common = design.get("common_land_use")
    records = design["sites"]
    selected = [row for row in records if row.get("site_id") == site_id]
    if len(selected) != 1:
        raise ValueError("Exactly one selected site is required for land budgets.")
    if common is None:
        return load_land_use(selected[0].get("land_use"), site_id=site_id)
    if (not isinstance(common, dict) or set(common) != _COMMON_FIELDS
            or common["schema_version"] != "common-land-use-1"
            or type(common["enabled"]) is not bool
            or common["geographic_scope"] != "industrial_sites_only"):
        raise ValueError("Incomplete or invalid common_land_use contract.")
    for area_key, factor_key in _COMMON_NUMBERS.values():
        AreaBudget(available_area_ha=common[area_key],
                   specific_area_ha_per_mw=common[factor_key]).validate("common")
    if not common["enabled"]:
        return load_land_use(selected[0].get("land_use"), site_id=site_id)
    if (len(records) != 2 or {row.get("site_id") for row in records} != _COMMON_SITES):
        raise ValueError("Common land budgets require exactly Hamburg and Huelva.")
    if common["comparison_kind"] not in ("standardized_scenario", "verified_local_availability"):
        raise ValueError("Declare standardized scenario or verified local availability explicitly.")
    for key in ("geographic_rule", "approval_reference"):
        if not isinstance(common[key], str) or not common[key].strip():
            raise ValueError(f"common_land_use.{key} requires an explicit reference.")
    if (type(common["availability_reference_year"]) is not int
            or not 1900 <= common["availability_reference_year"] <= 2200):
        raise ValueError("Common availability reference year is missing or invalid.")
    resolved = {}
    for row in records:
        current_id = row["site_id"]
        # Validate stored fields before replacing them; never hide malformed inputs.
        stored = load_land_use(row.get("land_use"), site_id=current_id)
        payload = deepcopy(stored.metadata())
        for tech, (area_key, factor_key) in _COMMON_NUMBERS.items():
            if common[area_key] is None or common[factor_key] is None:
                raise ValueError("Enabled common budgets require all four numeric values.")
            budget = payload[tech]
            shared = {
                "available_area_ha": common[area_key],
                "specific_area_ha_per_mw": common[factor_key],
                "capacity_basis": "MWp_DC" if tech == "pv" else "MW_rated",
                "area_basis": "total_pv_site" if tech == "pv" else "total_wind_park",
            }
            for key, value in shared.items():
                if budget[key] is not None and budget[key] != value:
                    raise ValueError(f"{current_id}.{tech}.{key} contradicts the common budget.")
            evidence = budget["provenance"]
            if "common_land_use" in evidence and evidence["common_land_use"] != common:
                raise ValueError("Site provenance contradicts the common comparison.")
            if evidence.get("area_reference_year") != common["availability_reference_year"]:
                raise ValueError("Both sites require the common area reference year.")
            if common["comparison_kind"] == "verified_local_availability":
                local = evidence.get("locally_available_area_ha")
                AreaBudget(available_area_ha=local).validate(tech)
                if local is None or local < common[area_key]:
                    raise ValueError("Common area exceeds the evidenced local availability.")
                for key in ("local_availability_evidence", "planning_evidence", "rights_evidence"):
                    if not isinstance(evidence.get(key), str) or not evidence[key].strip():
                        raise ValueError(f"{current_id}.{tech}: missing {key}.")
            evidence["common_land_use"] = deepcopy(common)
            budget.update(shared, enabled=True)
        resolved[current_id] = load_land_use(payload, site_id=current_id)
    left, right = (resolved[key] for key in sorted(_COMMON_SITES))
    if left.overlap_policy != right.overlap_policy:
        raise ValueError("Common comparison requires the same PV/wind overlap policy.")
    for tech in ("pv", "wind"):
        for key in ("specific_area_source", "specific_area_reference_year", "status"):
            if getattr(left, tech).provenance[key] != getattr(right, tech).provenance[key]:
                raise ValueError(f"Common {tech} factors require identical source, year and release status.")
    # The existing optional battery must use the same technical/cost package;
    # only the already approved site WACC and its provenance may differ.
    batteries = [{k: v for k, v in (row.get("battery") or {}).items()
                  if k not in ("real_wacc_fraction", "provenance")} for row in records]
    if batteries[0] != batteries[1]:
        raise ValueError("Common comparison requires identical battery technology and expansion limits.")
    return resolved[site_id]


# Capacity decisions belong to the existing Phase-A configuration. None means
# disabled; zero is an actual constraint. No cost/technology defaults live here.
CAPACITY_FIELDS = ("max_pv_capacity_mw", "max_wind_capacity_mw", "fixed_pem_capacity_mw")
MANUAL_FIELDS = set(CAPACITY_FIELDS) | {
    "schema_version", "max_pv_area_ha", "max_wind_area_ha",
    "pv_specific_area_ha_per_mw", "wind_specific_area_ha_per_mw",
    "comparison_kind", "geographic_scope", "assumption_reference",
    "overlap_policy", "overlap_evidence"}


def _finite_nonnegative(value, name):
    if value is not None and (type(value) not in (int, float)
            or not math.isfinite(value) or value < 0):
        raise ValueError(f"{name}: finite nonnegative number required (None disables the constraint).")


def validate_manual_limits(spec):
    if not isinstance(spec, dict) or set(spec) != MANUAL_FIELDS:
        raise ValueError("Manual limits require exactly the documented manual-plant-limits-1 fields.")
    if (spec["schema_version"] != "manual-plant-limits-1"
            or spec["comparison_kind"] != "standardized_scenario"
            or spec["geographic_scope"] != "industrial_sites_only"):
        raise ValueError("Manual limits are a standardized industrial-site scenario, not verified local availability.")
    if not isinstance(spec["assumption_reference"], str) or not spec["assumption_reference"].strip():
        raise ValueError("Document the explicit scenario assumption before starting.")
    for name in CAPACITY_FIELDS:
        _finite_nonnegative(spec[name], name)
    if spec["fixed_pem_capacity_mw"] is None:
        raise ValueError("The manual comparison requires an explicitly fixed PEM capacity.")
    for tech in ("pv", "wind"):
        area, factor = spec[f"max_{tech}_area_ha"], spec[f"{tech}_specific_area_ha_per_mw"]
        _finite_nonnegative(area, f"max_{tech}_area_ha")
        _finite_nonnegative(factor, f"{tech}_specific_area_ha_per_mw")
        if area is not None and (factor is None or factor == 0):
            raise ValueError(f"{tech}: an active area limit needs a strictly positive specific area.")
        if factor == 0:
            raise ValueError(f"{tech}: specific area must be positive.")
    if spec["overlap_policy"] not in ("unresolved", "separate_areas", "approved_co_use"):
        raise ValueError("Unknown PV/wind overlap assumption.")
    if spec["max_pv_area_ha"] is not None and spec["max_wind_area_ha"] is not None:
        if spec["overlap_policy"] == "unresolved" or not isinstance(spec["overlap_evidence"], str) or not spec["overlap_evidence"].strip():
            raise ValueError("Explicitly specify disjoint budgets or approved co-use; areas are never added automatically.")


def apply_manual_limits(land, spec):
    """Map GUI names to existing AreaBudget objects; never edit the source design.

    Released active design limits cannot be silently overwritten or disabled.
    Inactive source values and all their provenance remain in the source design.
    """
    import copy
    validate_manual_limits(spec)
    updates = {name: spec[name] for name in CAPACITY_FIELDS}
    for name in CAPACITY_FIELDS:
        current = getattr(land, name)
        if current is not None and current != spec[name]:
            raise ValueError(f"{name}: manual input contradicts the active source design.")
    for tech in ("pv", "wind"):
        budget = getattr(land, tech)
        area, factor = spec[f"max_{tech}_area_ha"], spec[f"{tech}_specific_area_ha_per_mw"]
        if budget.enabled:
            if area != budget.available_area_ha or factor != budget.specific_area_ha_per_mw:
                raise ValueError(f"{tech}: manual input contradicts the active source land budget.")
            continue
        if area is not None:
            updates[tech] = AreaBudget(True, area, factor,
                "MWp_DC" if tech == "pv" else "MW_rated",
                "total_pv_site" if tech == "pv" else "total_wind_park", {
                    "status": "user_scenario", "area_source": "Explicit manual standardized scenario",
                    "specific_area_source": spec["assumption_reference"],
                    "geographic_boundary": "industrial_sites_only; no verified local availability",
                    "limitations": "No local area proof; excludes total PEM/compressor/storage/battery land demand",
                    "approval_reference": spec["assumption_reference"]})
    updates.update(manual_comparison=copy.deepcopy(spec))
    if spec["max_pv_area_ha"] is not None and spec["max_wind_area_ha"] is not None:
        if land.pv.enabled and land.wind.enabled and land.overlap_policy != spec["overlap_policy"]:
            raise ValueError("Manual overlap assumption contradicts the active source design.")
        updates.update(overlap_policy=spec["overlap_policy"], overlap_evidence=spec["overlap_evidence"],
                       overlap_approval_reference=spec["assumption_reference"] if spec["overlap_policy"] == "approved_co_use" else None)
    result = replace(land, **updates)
    result.validate()
    return result


def load_manual_eu_limits(design, site_id, spec):
    """Validate BOTH sites and resolve one shared set of limits."""
    validate_manual_limits(spec)
    if len(design["sites"]) != 2 or {r["site_id"] for r in design["sites"]} != _COMMON_SITES:
        raise ValueError("Manual comparison requires exactly Hamburg and Huelva.")
    resolved = {key: apply_manual_limits(load_eu_land_use(design, site_id=key), spec) for key in _COMMON_SITES}
    first, second = resolved.values()
    for tech in ("pv", "wind"):
        a, b = getattr(first, tech), getattr(second, tech)
        if a.enabled != b.enabled or (a.enabled and (a.available_area_ha, a.specific_area_ha_per_mw, a.capacity_basis, a.area_basis) != (b.available_area_ha, b.specific_area_ha_per_mw, b.capacity_basis, b.area_basis)):
            raise ValueError("Hamburg and Huelva must have identical effective PV/wind limits.")
    batteries = [{k: v for k, v in (row.get("battery") or {}).items()
                  if k not in ("real_wacc_fraction", "provenance")} for row in design["sites"]]
    if batteries[0] != batteries[1]:
        raise ValueError("The comparison requires the same battery package apart from site financing/provenance.")
    return resolved[site_id]


def plant_limit_results(config, capacities, hourly, annualization_factor, annual_hours):
    result = {"fixed_pem_capacity_mw": config.fixed_pem_capacity_mw,
              "pem_capacity_mode": "fixed" if config.fixed_pem_capacity_mw is not None else "optimized"}
    for tech in ("pv", "wind"):
        budget = getattr(config, tech)
        maximum = getattr(config, f"max_{tech}_capacity_mw")
        area_max = budget.available_area_ha / budget.specific_area_ha_per_mw if budget.enabled else None
        limits = [x for x in (maximum, area_max) if x is not None]
        effective = min(limits) if limits else None
        capacity = capacities[f"{tech}_capacity_mw"]
        result.update({f"max_{tech}_area_ha": budget.available_area_ha if budget.enabled else None,
                       f"{tech}_specific_area_ha_per_mw": budget.specific_area_ha_per_mw if budget.enabled else None,
                       f"max_{tech}_capacity_mw": maximum, f"{tech}_effective_capacity_limit_mw": effective,
                       f"{tech}_capacity_limit_utilization_percent": 100*capacity/maximum if maximum is not None and maximum > 0 else None,
                       f"{tech}_effective_limit_utilization_percent": 100*capacity/effective if effective is not None and effective > 0 else None,
                       f"{tech}_capacity_limit_binding": abs(capacity-maximum) <= 1e-6*max(1,maximum) if maximum is not None else None})
    capacity = capacities["electrolyzer_capacity_mw"]
    energy = float(hourly.electrolyzer_electricity_mwh.sum()) * annualization_factor
    full_load = energy / capacity if capacity > 0 else None
    result["electrolyzer_full_load_hours"] = full_load
    result["electrolyzer_utilization_percent"] = 100*full_load/annual_hours if full_load is not None else None
    return result
