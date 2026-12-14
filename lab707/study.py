"""Assemble the two independent tables and reject failed numerical checks."""
from importlib.metadata import version
from math import isfinite

from . import bench, coast


def check(data):
    """Named, reproducible acceptance criteria on the calculated results."""
    cases, vectors = data["coast"]["cases"], data["bench"]
    rows = [c["summary"] for c in cases]
    if tuple(s["fixed_pct"] for s in rows) != coast.LEVELS:
        raise ValueError("Brake cases missing or out of order.")
    if [v["angle_deg"] for v in vectors] != list(bench.ANGLES):
        raise ValueError("Orientation sweep is incomplete.")
    for case in cases:
        if case["summary"]["samples"] != len(case["points"]) or len(case["points"]) < 2:
            raise ValueError("Missing coast samples.")
    for row in rows + vectors + [p for case in cases for p in case["points"]]:
        if not all(isfinite(n) for n in row.values()):
            raise ValueError("A result is not finite.")
    criteria = []

    def record(name, value, limit, units):
        if not 0 <= value <= limit:
            raise ArithmeticError(f"{name} failed ({value} > {limit} {units}).")
        criteria.append(dict(check=name, observed=value, limit=limit, unit=units))

    for field in ("rise_m", "time_s"):
        if not all(a[field] > b[field] > 0.0 for a, b in zip(rows, rows[1:])):
            raise ArithmeticError(f"Unexpected order of {field} for the fixed cases.")
    record("Vertical speed at apex", max(abs(c["points"][-1]["vertical_speed_m_s"]) for c in cases),
           1e-4, "m/s")
    record("Side displacement", max(s["max_side_displacement_m"] for s in rows), 1e-8, "m")
    record("Energy residual", max(s["max_balance_error_pct"] for s in rows), 0.05, "%")
    record("Rise change at half step", max(s["refinement_delta_m"] for s in rows), 1e-5, "m")
    record("Squared length error", max(v["norm_error"] for v in vectors), 1e-12, "ratio")
    record("Mirror symmetry error", max(
        max(abs(a["axial"] - b["axial"]), abs(a["horizontal"] + b["horizontal"]))
        for a, b in zip(vectors, reversed(vectors))
    ), 1e-12, "ratio")
    return criteria


def calculate():
    data = {"rocketpy": version("rocketpy"), "coast": coast.sweep(), "bench": bench.sweep()}
    data["checks"] = check(data)
    return data
