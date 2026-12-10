"""Run the SQL in sql/ over the CSVs in a data folder and return every metric as plain data.

python -m adoption.metrics data metrics/metrics.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "sql"
TARGET_DEPARTMENT = "Finance and compliance"
SURVEY_WEEK = 12


def _rows(con: duckdb.DuckDBPyConnection, name: str, params: dict) -> list[dict]:
    text = (SQL / f"{name}.sql").read_text()
    used = {k: v for k, v in params.items() if f"${k}" in text}
    cur = con.execute(text, used)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, (_plain(v) for v in row), strict=True)) for row in cur.fetchall()]


def _plain(v):
    """DuckDB returns ints, floats and Decimals; keep counts as ints, round the rest."""
    if isinstance(v, bool) or v is None or isinstance(v, int | str):
        return v
    f = float(v)
    return int(f) if f.is_integer() and not isinstance(v, float) else round(f, 4)


def compute(data_dir: Path) -> dict:
    con = duckdb.connect()
    for table in ("users", "activity", "survey"):
        con.read_csv(str(data_dir / f"{table}.csv"), header=True).to_table(table)
    last_week = con.execute("SELECT MAX(week) FROM activity").fetchone()[0]
    params = {
        "last_week": last_week,
        "department": TARGET_DEPARTMENT,
        "survey_week": SURVEY_WEEK,
    }

    weekly = _rows(con, "weekly_active", params)
    total = _rows(con, "weekly_active_total", params)
    funnel = _rows(con, "funnel", params)
    training = _rows(con, "training_effect", params)
    depth = _rows(con, "depth", params)
    retention = _rows(con, "retention", params)
    (reach,) = _rows(con, "champion_reach", params)
    (saved,) = _rows(con, "time_saved", params)

    groups = {r["grp"]: r for r in training}
    t, c = groups["Trained"], groups["Not trained"]
    training_lift = round((t["after"] - t["before"]) - (c["after"] - c["before"]), 3)

    recent = [r["active"] for r in total if r["week"] > last_week - 4]
    avg_weekly_active = sum(recent) / len(recent)
    hours = {
        "low": round(saved["p25_minutes"] * avg_weekly_active / 60),
        "mid": round(saved["median_minutes"] * avg_weekly_active / 60),
    }

    first, last = total[0], total[-1]
    target = [r for r in weekly if r["department"] == TARGET_DEPARTMENT]
    return {
        "last_week": last_week,
        "headline": {
            "licensed": last["licensed"],
            "weekly_active_rate": last["rate"],
            "weekly_active_rate_week1": first["rate"],
            "habitual_share": next(r for r in funnel if r["stage"] == "Habitual")[
                "share_of_licensed"
            ],
            "hours_saved_per_week": hours,
            "target_department": TARGET_DEPARTMENT,
            "target_rate_before": target[4]["rate"],  # week 5, before the intervention
            "target_rate_now": target[-1]["rate"],
        },
        "weekly_active_by_department": weekly,
        "weekly_active_total": total,
        "funnel": funnel,
        "training_effect": {
            "department": TARGET_DEPARTMENT,
            "groups": training,
            "lift": training_lift,
        },
        "depth": depth,
        "retention": retention,
        "champion_reach": {"department": TARGET_DEPARTMENT, **reach},
        "time_saved": {**saved, "avg_weekly_active_last_4": round(avg_weekly_active, 1)},
    }


def main(argv: list[str] | None = None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    data_dir = Path(argv[0] if argv else "data")
    out = Path(argv[1] if len(argv) > 1 else "metrics/metrics.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(compute(data_dir), indent=2) + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
