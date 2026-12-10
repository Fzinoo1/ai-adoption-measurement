"""Generate a synthetic 16-week AI assistant rollout. Every person and number is invented.

Shape of the scenario, so the metrics have something real to find:
  - 480 licences across four departments, all switched on in week 1.
  - Technology adopts fast and stays high.
  - Operations climbs steadily.
  - Client services starts well, then fades after the novelty wears off.
  - Finance and compliance hold back over accuracy and data concerns (about a quarter use it
    weekly), until a targeted intervention in weeks 6-7: hands-on training built around
    source checking and human review, plus a champion in every team.
  - Half of the finance and compliance teams had their training session led by a champion.
  - A pulse survey in week 12 asks respondents how many minutes a week it saves them.

Seeded, so the same command always writes the same files.
"""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path

WEEKS = 16
APPS = ("Teams", "Outlook", "Word", "Excel", "PowerPoint", "Chat")
APP_WEIGHTS = {
    "Technology": (3, 2, 2, 2, 1, 6),
    "Operations": (4, 4, 2, 4, 1, 3),
    "Client services": (5, 6, 3, 1, 1, 3),
    "Finance and compliance": (3, 4, 4, 5, 1, 2),
}
DEPARTMENTS = {  # name: (people, teams)
    "Technology": (80, 8),
    "Operations": (140, 14),
    "Client services": (140, 14),
    "Finance and compliance": (120, 12),
}
INTERVENTION_WEEK = 6  # finance and compliance: training and champions start


def weekly_propensity(dept: str, week: int, trained: bool, champion_team: bool) -> float:
    """Chance an individual uses the assistant at least once in a given week."""
    if dept == "Technology":
        return 0.62 + 0.2 * (1 - math.exp(-week / 3))
    if dept == "Operations":
        return 0.30 + 0.32 * (1 - math.exp(-week / 6))
    if dept == "Client services":
        return 0.58 - 0.14 * (1 - math.exp(-max(0, week - 3) / 3))
    # Finance and compliance
    base = 0.25
    if week < INTERVENTION_WEEK:
        return base
    ramp = 1 - math.exp(-(week - INTERVENTION_WEEK + 1) / 2.5)
    lift = (0.42 if trained else 0.12) + (0.1 if champion_team else 0)
    return min(0.92, base + lift * ramp)


def generate(out: Path, seed: int = 7) -> None:
    rng = random.Random(seed)
    # A separate stream for which teams' training sessions a champion led, so adding it
    # did not change any other number in the data.
    led = random.Random(seed + 1)
    champion_led_teams = {
        f"FIN-{t:02d}"
        for t in range(1, DEPARTMENTS["Finance and compliance"][1] + 1)
        if led.random() < 0.5
    }
    out.mkdir(parents=True, exist_ok=True)
    users, activity, survey = [], [], []
    uid = 0
    for dept, (n, teams) in DEPARTMENTS.items():
        for i in range(n):
            uid += 1
            user_id = f"U{uid:04d}"
            team = f"{dept[:3].upper()}-{i % teams + 1:02d}"
            champion = i < teams  # one champion per team
            trained_week = ""
            if dept == "Finance and compliance" and rng.random() < 0.8:
                trained_week = rng.choice((INTERVENTION_WEEK, INTERVENTION_WEEK + 1))
            elif dept != "Finance and compliance" and rng.random() < 0.3:
                trained_week = rng.choice((2, 3))
            # champions in finance and compliance are named at the intervention
            champion_from = (
                (INTERVENTION_WEEK if dept == "Finance and compliance" else 1) if champion else ""
            )
            users.append(
                {
                    "user_id": user_id,
                    "department": dept,
                    "team": team,
                    "licensed_week": 1,
                    "champion_from_week": champion_from,
                    "trained_week": trained_week,
                    "champion_led_training": int(bool(trained_week) and team in champion_led_teams)
                    if dept == "Finance and compliance"
                    else "",
                }
            )
            personal = rng.gauss(0, 0.08)
            active_weeks: set[int] = set()
            for week in range(1, WEEKS + 1):
                trained = bool(trained_week) and week > int(trained_week)
                champion_team = dept != "Finance and compliance" or week >= INTERVENTION_WEEK
                p = weekly_propensity(dept, week, trained, champion_team) + personal
                if champion and (dept != "Finance and compliance" or week >= INTERVENTION_WEEK):
                    p = 0.97
                if rng.random() >= max(0.02, min(0.97, p)):
                    continue
                active_weeks.add(week)
                total = max(1, int(rng.expovariate(1 / (12 if champion else 7))))
                for _ in range(total):
                    app = rng.choices(APPS, weights=APP_WEIGHTS[dept])[0]
                    activity.append((user_id, week, app))
            if rng.random() < 0.4:  # week-12 pulse survey, 40% response
                active_recently = bool(active_weeks & {9, 10, 11, 12})
                minutes = int(rng.lognormvariate(math.log(45), 0.8)) if active_recently else 0
                survey.append(
                    {
                        "user_id": user_id,
                        "week": 12,
                        "minutes_saved_per_week": min(minutes, 600),
                        "satisfaction": rng.choice((3, 4, 4, 4, 5))
                        if minutes
                        else rng.choice((1, 2, 3)),
                    }
                )

    counts: dict[tuple[str, int, str], int] = {}
    for key in activity:
        counts[key] = counts.get(key, 0) + 1

    _write(out / "users.csv", users)
    _write(
        out / "activity.csv",
        [
            {"user_id": u, "week": w, "app": a, "actions": n}
            for (u, w, a), n in sorted(counts.items())
        ],
    )
    _write(out / "survey.csv", survey)


def _write(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    generate(Path("data"))
