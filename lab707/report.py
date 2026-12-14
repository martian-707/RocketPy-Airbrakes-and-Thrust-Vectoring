"""Write local, portable reports. Each report embeds its own verified data."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .study import check

TEMPLATE = Path(__file__).with_name("viewer.html")
MARKER = "__STUDY_DATA__"


def tables(data):
    cases = data["coast"]["cases"]
    return {
        "coast_summary.csv": [case["summary"] for case in cases],
        "coast_samples.csv": [
            {"fixed_pct": c["summary"]["fixed_pct"], **point}
            for c in cases for point in c["points"]
        ],
        "bench_vectors.csv": data["bench"],
        "checks.csv": data["checks"],
    }


def render(data):
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Expected exactly one data slot in the report template.")
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")
    return template.replace(MARKER, payload)


def export(data, folder):
    """Verify and stage all generated files before replacing individual outputs."""
    data = dict(data, checks=check(data))
    destination = Path(folder)
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as tmp:
        stage = Path(tmp)
        for filename, rows in tables(data).items():
            with (stage / filename).open("w", newline="", encoding="utf-8") as out:
                writer = csv.DictWriter(out, fieldnames=tuple(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        (stage / "index.html").write_text(render(data), encoding="utf-8")
        for path in stage.iterdir():
            path.replace(destination / path.name)
    return destination / "index.html"
