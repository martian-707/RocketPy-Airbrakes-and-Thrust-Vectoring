"""Experiment B. Resolve a unit thrust vector on an ideal stationary stand."""
from math import cos, radians, sin

from rocketpy.mathutils.vector_matrix import Matrix, Vector

X = Vector([1.0, 0.0, 0.0])
Z = Vector([0.0, 0.0, 1.0])
ANGLES = range(-45, 46)


def projection(angle_deg):
    """Angle is measured from +z towards +x. All outputs are dimensionless."""
    if angle_deg not in ANGLES:
        raise ValueError("Choose a whole degree between -45 and +45.")
    a = radians(angle_deg)
    c, s = cos(a), sin(a)
    rotation = Matrix([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])
    force = rotation @ Z
    x, z = force @ X, force @ Z
    return dict(
        angle_deg=angle_deg, horizontal=x, axial=z, magnitude=abs(force),
        norm_error=abs(x * x + z * z - 1.0),
    )


def sweep():
    return [projection(a) for a in ANGLES]
