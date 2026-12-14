"""Regenerate this project with 'python run.py' from an installed environment."""
import argparse
from pathlib import Path
import webbrowser

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Build the 707 RocketPy lab, including CSV tables.")
    parser.add_argument("--open", action="store_true", help="Open the finished local report.")
    args = parser.parse_args()

    try:
        from lab707.report import export
        from lab707.study import calculate
    except ModuleNotFoundError as exc:
        raise SystemExit(
            f"Missing module {exc.name!r}. Run python -m pip install -r requirements.txt "
            "with this Python environment first."
        ) from exc

    print("707 / Running five coast cases, refinement checks and the static vector study.")
    data = calculate()
    html = export(data, ROOT / "results")
    print("Fixed case      Rise     Time to apex      Drag work")
    for case in data["coast"]["cases"]:
        s = case["summary"]
        print(f'{s["fixed_pct"]:>8}%   {s["rise_m"]:>6.3f} m   {s["time_s"]:>10.3f} s'
              f'      {s["drag_work_J"]:>6.3f} J')
    print(f'{len(data["bench"])} static orientations. {len(data["checks"])} tolerance checks passed.')
    print(f"Report saved to {html}")
    if args.open:
        webbrowser.open(html.as_uri())


if __name__ == "__main__":
    main()
