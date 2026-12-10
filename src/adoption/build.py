"""Build everything from scratch: synthetic data -> metrics -> the dashboard page.

    python -m adoption.build

Writes data/*.csv, metrics/metrics.json and docs/index.html (served by GitHub Pages).
"""

from __future__ import annotations

import json
from pathlib import Path

from adoption.generate import generate
from adoption.metrics import ROOT, compute

TEMPLATE = Path(__file__).with_name("dashboard.html")


def render(metrics: dict) -> str:
    data = json.dumps(metrics, separators=(",", ":")).replace("</", "<\\/")
    return TEMPLATE.read_text().replace("/*__METRICS__*/null", data)


def main() -> None:
    data = ROOT / "data"
    generate(data)
    metrics = compute(data)
    (ROOT / "metrics").mkdir(exist_ok=True)
    (ROOT / "metrics" / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(render(metrics))
    print("Wrote data/, metrics/metrics.json and docs/index.html")


if __name__ == "__main__":
    main()
