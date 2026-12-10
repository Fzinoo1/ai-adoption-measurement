"""Run the metric queries and build the dashboard page.

Loads data/*.csv into SQLite in memory, runs every named query in sql/metrics.sql,
writes docs/metrics.json and renders docs/index.html from site/template.html.

    python src/build.py
"""
import csv
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INT_COLS = {"is_champion", "week_no", "active_days", "prompts", "champion_led", "minutes_saved_per_week"}


def connect(data_dir=ROOT / "data"):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    for path in sorted(Path(data_dir).glob("*.csv")):
        with path.open(newline="") as f:
            rows = list(csv.DictReader(f))
        cols = list(rows[0].keys())
        decl = ", ".join(f"{c} {'INTEGER' if c in INT_COLS else 'TEXT'}" for c in cols)
        db.execute(f"CREATE TABLE {path.stem} ({decl})")
        db.executemany(f"INSERT INTO {path.stem} VALUES ({', '.join('?' for _ in cols)})",
                       [[r[c] for c in cols] for r in rows])
    return db


def queries(path=ROOT / "sql" / "metrics.sql"):
    out, name = {}, None
    for line in Path(path).read_text().splitlines():
        m = re.match(r"^-- name: (\w+)$", line.strip())
        if m:
            name = m[1]
            out[name] = ""
        elif name and not line.strip().startswith("--"):
            out[name] += line + "\n"
    return out


def run_all(db=None):
    db = db or connect()
    return {name: [dict(r) for r in db.execute(sql)] for name, sql in queries().items()}


def main():
    metrics = run_all()
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    template = (ROOT / "site" / "template.html").read_text()
    (docs / "index.html").write_text(template.replace("/*__DATA__*/null", json.dumps(metrics)))
    print("Built docs/index.html and docs/metrics.json")
    ba = metrics["pilot_before_after"][0]
    print(f"Pilot teams: {ba['baseline_pct']}% baseline to {ba['week12_pct']}% in week 12")


if __name__ == "__main__":
    main()
