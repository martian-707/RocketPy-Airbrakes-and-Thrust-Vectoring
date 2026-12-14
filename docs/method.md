# Method and assumptions

## A. The cost of drag during an unpowered coast

The comparison starts when a small idealised object is released moving vertically upwards. Its initial kinetic energy is 2.52 J. Every case uses the same initial conditions and still air. The brake setting remains fixed for that entire case.

| Quantity | Value or assumption |
|---|---|
| Object mass | 0.035 kg |
| Initial speed | 12 m/s upwards |
| Release height | 1 m above the ground |
| Ground elevation | 0 m |
| Gravity | 9.80665 m/s², constant |
| Atmosphere | RocketPy standard atmosphere, still air |
| Reference area | 0.003 m² |
| Drag coefficient | 0.6 + 1.4 × opening fraction |
| Fixed opening fraction | 0, 0.25, 0.5, 0.75, 1 |
| Nominal and refined maximum solver steps | 0.010 s and 0.005 s |

The drag rule is an assumed linear law. It has no calibration to a particular airbrake. In this experiment the opening fraction labels the coefficient increment, with no claim about a physical angle or exposed area.

RocketPy integrates a point mass with an initial state supplied explicitly. The initial state places the object in free motion. There is no motor or rail phase. Each run ends when upward speed first reaches zero. A three-second guard detects a missing apex. No post-apex samples are generated.

The output called *rise* is the apex height minus the release height. For example, a 6.035 m rise corresponds to an apex around 7.035 m above the ground. The percentage reduction is the difference in rise divided by the closed-case rise, multiplied by 100.

### Cross-check 1. Energy accounting

For every recorded sample the software recomputes drag power as half the air density times the drag coefficient, reference area and speed cubed. It integrates this power with trapezoids using the actual times returned by the solver. The initial kinetic energy should equal the sum of the current kinetic energy, gravitational potential energy gained and energy dissipated by drag.

The largest absolute residual in the bundled data is about 0.011% of initial kinetic energy. The tolerance is 0.05%. Rounding each energy independently for display can also cause small differences.

### Cross-check 2. Constant-density bounds

For vertical motion under quadratic drag, write the fixed-density drag factor as $k=\rho C_D A/(2m)$. Separating the velocity and height terms and integrating to zero speed gives the rise

$$
h = \frac{\ln(1 + k v_0^2 / g)}{2 k}.
$$

Density decreases slightly over this short interval. Evaluating the formula with density fixed at release gives a lower bound. Freezing it at the apex gives an upper bound. The tests compare the variable-density numerical result with both bounds, allowing one micrometre for arithmetic and integration error. The formula provides an independent check on the dynamics while drawing density values from the same atmosphere.

### Cross-check 3. Step refinement

The software computes the absolute difference in rise after halving the maximum allowed time step. The limit is 0.00001 m. Agreement under step refinement checks numerical sensitivity. It gives no estimate of real-world drag uncertainty.

## B. Direction of a unit force

The static experiment fixes the origin and the reference axes. For each whole-degree orientation from −45° to +45°, a rotation matrix acts on the positive vertical unit vector. Dot products with the two axes recover the signed components. Positive angles point towards positive x.

The reported percentages are projections relative to force magnitude. The squared components sum to one. The components themselves need not sum to one. The two checks bound the squared-length error and the maximum difference under reflection. The table uses dimensionless components, with the angle in degrees.

## How to interpret the files

- The five rows in the coast summary are five separate runs. Each one has its own time grid and terminal time.
- The sample file groups records by fixed opening. Kinetic energy and potential energy gain are tracked relative to release. Drag work is a positive cumulative loss.
- The static table contains independent orientations. Its rows are not a time sequence.
- The checks file reports six maximum errors with units and limits. The tests also cover file integrity, exact angles, common initial conditions and analytical bounds.

The offline chart interpolates between stored samples for display. Each complete replay lasts six seconds on screen. The horizontal axis and cursor always report simulated seconds. The speed display clips sub-micrometre-per-second negative solver noise at the apex to zero. The CSV retains the original values.

## Reproducibility

The direct dependency is pinned in [requirements.txt](../requirements.txt). The [recorded Linux package versions](verified-versions.txt) identify the original numerical environment. Results can differ in the last few digits across platforms. Compare against the checks and the rounded summary.

The report includes the full numerical data. Its JavaScript handles chart rendering, selection, replay and CSV export locally. The Python code generates the experiments. The screenshot in this repository shows the bundled run.
