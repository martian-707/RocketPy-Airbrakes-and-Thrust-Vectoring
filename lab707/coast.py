"""Experiment A. One fixed brake setting per unpowered, vertical coast."""
from dataclasses import asdict, dataclass
from math import isfinite, pi, sqrt

from rocketpy import AirBrakes, Environment, Flight, PointMassRocket

LEVELS = (0, 25, 50, 75, 100)


@dataclass(frozen=True)
class Conditions:
    """Synthetic classroom inputs for a small, soft object. SI units."""

    mass_kg: float = 0.035
    area_m2: float = 0.003
    start_height_m: float = 1.0
    speed_m_s: float = 12.0
    gravity_m_s2: float = 9.80665
    base_cd: float = 0.6
    extra_cd: float = 1.4


DEFAULT = Conditions()
STEP_S = 0.01


def coast(level_pct, *, max_step_s=STEP_S):
    """Return recorded points, energy accounting and diagnostics for one case."""
    if level_pct not in LEVELS:
        raise ValueError(f"Choose one of the fixed cases {LEVELS}.")
    if not isfinite(max_step_s) or max_step_s <= 0:
        raise ValueError("The solver step must be finite and positive.")

    c = DEFAULT
    level = level_pct / 100.0
    env = Environment(gravity=c.gravity_m_s2, elevation=0.0)
    # An equivalent area is sufficient for a point mass. No motor is fitted.
    body = PointMassRocket(
        radius=sqrt(c.area_m2 / pi), mass=c.mass_kg,
        center_of_mass_without_motor=0.0,
        power_off_drag=c.base_cd, power_on_drag=c.base_cd,
    )

    def brake_increment(deployment, mach):
        # A deliberately synthetic comparison law, independent of Mach.
        return c.extra_cd * deployment

    # A fixed surface has no schedule or controller. Each case owns its state.
    surface = AirBrakes(
        drag_coefficient_curve=brake_increment, reference_area=c.area_m2,
        deployment_level=level, override_rocket_drag=False,
    )
    body.air_brakes.append(surface)
    # Supplying a state bypasses the rail phase. The rail argument is required
    # by the Flight constructor. The state starts at release, already in motion.
    initial = [
        0.0, 0.0, 0.0, c.start_height_m, 0.0, 0.0, c.speed_m_s,
        1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    ]
    flight = Flight(
        body, env, rail_length=1.0, inclination=90.0, heading=0.0,
        initial_solution=initial, simulation_mode="3 DOF",
        terminate_on_apogee=True, max_time=3.0, max_time_step=max_step_s,
        rtol=1e-9, atol=1e-10,
    )
    if abs(surface.deployment_level - level) > 1e-12:
        raise RuntimeError("RocketPy did not retain the fixed brake setting.")
    if not (0.0 < flight.apogee_time < 3.0):
        raise RuntimeError("The coast ended without an observed apex.")

    # Reconstruct drag work separately, using trapezoids on the actual
    # non-uniform solution times. This avoids assuming a uniform sample rate.
    start_energy = 0.5 * c.mass_kg * c.speed_m_s**2
    cd = c.base_cd + level * c.extra_cd
    points = []
    work = 0.0
    peak_side_motion = 0.0
    prev_power = 0.0
    for state in flight.solution:
        time, x, y, z, vx, vy, vz = map(float, state[:7])
        if not all(map(isfinite, (time, x, y, z, vx, vy, vz))):
            raise RuntimeError("Non-finite state encountered.")
        peak_side_motion = max(peak_side_motion, abs(x), abs(y))
        rise = z - c.start_height_m
        speed = sqrt(vx**2 + vy**2 + vz**2)
        power = 0.5 * float(env.density(z)) * cd * c.area_m2 * speed**3
        if points:
            dt = time - points[-1]["time_s"]
            if dt <= 0.0:
                raise RuntimeError("Solver times must increase strictly.")
            work += 0.5 * (prev_power + power) * dt
        kinetic = 0.5 * c.mass_kg * speed**2
        potential = c.mass_kg * c.gravity_m_s2 * rise
        points.append(dict(
            time_s=time, rise_m=rise, vertical_speed_m_s=vz, kinetic_J=kinetic,
            potential_gain_J=potential, drag_work_J=work,
            balance_error_J=start_energy - kinetic - potential - work,
        ))
        prev_power = power

    last = points[-1]
    if abs(last["time_s"] - flight.apogee_time) > 1e-7 or abs(last["vertical_speed_m_s"]) > 1e-4:
        raise RuntimeError("Last sample does not coincide with the apex.")
    if abs(last["rise_m"] - (flight.apogee - c.start_height_m)) > 1e-7:
        raise RuntimeError("Apex height does not match the stored state.")
    return {
        "summary": dict(
            fixed_pct=level_pct, combined_cd=cd, rise_m=last["rise_m"],
            time_s=last["time_s"], drag_work_J=work,
            potential_gain_J=last["potential_gain_J"],
            max_balance_error_pct=100 * max(abs(p["balance_error_J"]) for p in points) / start_energy,
            max_side_displacement_m=peak_side_motion, samples=len(points),
        ),
        "points": points,
    }


def sweep():
    """Compute nominal samples and a second solution with half the step cap."""
    cases = []
    for level in LEVELS:
        nominal = coast(level)
        fine = coast(level, max_step_s=STEP_S / 2)
        s = nominal["summary"]
        s["refinement_delta_m"] = abs(fine["summary"]["rise_m"] - s["rise_m"])
        cases.append(nominal)
    baseline = cases[0]["summary"]["rise_m"]
    for case in cases:
        s = case["summary"]
        s["reduction_pct"] = 100 * (baseline - s["rise_m"]) / baseline
    return {"conditions": asdict(DEFAULT), "step_s": STEP_S, "cases": cases}
