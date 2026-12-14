# 707 | Airbrakes and thrust vectoring

Two independent experiments in Python and RocketPy. One measures the effect of fixed drag settings on an unpowered coast. The other resolves a unit thrust vector into horizontal and axial components on an ideal stationary stand.

**Open the report** by downloading the project, extracting it and opening [results/index.html](results/index.html) in a browser. It works offline with JavaScript enabled. The report, data and source code are included.

![The 707 lab with a coast comparison, vector diagram and five measured simulation outcomes](docs/preview.png)

## What the experiments show

**A. Airbrakes.** Holding the initial speed and mass constant lets us compare how much kinetic energy goes into height and how much is lost to drag. In this synthetic example, opening the brake fully reduces the rise from 6.035 m to 4.443 m. That is a 26.4% reduction relative to the closed case, calculated before rounding.

**B. Thrust vectoring.** The direction of a force can change while its magnitude stays fixed. At +30° from the vertical, the horizontal component is 0.500 and the axial component is approximately 0.866. At −30°, the horizontal component changes sign and the axial component stays the same. This is a static geometric demonstration.

Try **Drag work** and then **Replay** in A. In B, press **Mirror** to compare opposite angles. The two panels have independent state. Changing the angle never changes a coast result.

## Run from source

The project was tested with Python 3.12.16 and 3.14.10 with RocketPy 1.14.0 on Linux. The Python scripts need no external weather service, account or data file. The initial package installation needs an internet connection.

### Windows

With Python 3.14 and the Windows `py` launcher installed, double-click **RUN_707.bat** in the extracted folder. It creates a local environment, installs the dependency, runs the tests, rebuilds the results and opens the report. To perform those steps individually, open a terminal in the extracted project folder and run the following commands.

```powershell
py -3.14 -m venv .venv\707-314
.\.venv\707-314\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\707-314\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\707-314\Scripts\python.exe run.py --open
```

### macOS or Linux

```sh
python3.12 -m venv .venv707
.venv707/bin/python -m pip install -r requirements.txt
.venv707/bin/python -m unittest discover -s tests -v
.venv707/bin/python run.py --open
```

Omit `--open` to regenerate the files without opening a browser. With an installed environment, `python run.py` is the single entry point. Each run replaces the five generated files in `results/` after the numerical checks pass. Keep any earlier results you need in a separate folder.

## Results

| Fixed opening | Rise from release (m) | Time to apex (s) | Reduction in rise | Work lost to drag (J) |
|---:|---:|---:|---:|---:|
| 0% | 6.035 | 1.075 | 0.0% | 0.449 |
| 25% | 5.509 | 1.012 | 8.7% | 0.629 |
| 50% | 5.086 | 0.961 | 15.7% | 0.774 |
| 75% | 4.737 | 0.917 | 21.5% | 0.894 |
| 100% | 4.443 | 0.880 | 26.4% | 0.995 |

The [summary](results/coast_summary.csv) and [sample history](results/coast_samples.csv) use SI units. The [vector sweep](results/bench_vectors.csv) contains 91 static orientations at whole-degree intervals. The [checks](results/checks.csv) give observed errors and acceptance limits. The interactive report exports the same four tables.

## How it works

- [coast.py](lab707/coast.py) creates a fresh RocketPy point mass and airbrake for every case, records the coast and separately integrates drag work.
- [bench.py](lab707/bench.py) calculates the independent static orientations with RocketPy matrices and vectors.
- [study.py](lab707/study.py) checks completeness, physical trends and numerical tolerances.
- [report.py](lab707/report.py) embeds the results in a [local HTML template](lab707/viewer.html) and writes the CSVs.
- [test_study.py](tests/test_study.py) checks the results against physical bounds, exact geometric identities and file round trips. The [GitHub workflow](.github/workflows/verify.yml) is configured to run the suite and rebuild on Windows and Linux.

See the [method and assumptions](docs/method.md) for the energy balance, constant-density cross-check and limitations. The numerical checks establish consistency within the two models. No physical test data were used.

## Scope and sources

This project supplies its own experiment definitions, checks, presentation and export code. It uses [RocketPy](https://github.com/RocketPy-Team/RocketPy) as an installed dependency. It contains no copied RocketPy example, existing vehicle file or upstream repository history.

The inputs are illustrative. The coast uses no motor and ends at its apex. The static vector never feeds the coast. The project does not model vehicle steering, stabilisation, actuator behaviour or a coupled flight controller.

RocketPy documentation covers [Flight](https://docs.rocketpy.org/en/latest/reference/classes/Flight.html), [AirBrakes](https://docs.rocketpy.org/en/latest/reference/classes/aero_surfaces/AirBrakes.html), [Vector](https://docs.rocketpy.org/en/latest/reference/classes/utils/vector.html) and [Matrix](https://docs.rocketpy.org/en/latest/reference/classes/utils/matrix.html).
