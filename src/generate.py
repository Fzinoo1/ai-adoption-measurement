"""Generate the synthetic data set. Seeded, so the CSVs in data/ are reproducible.

Nothing here is real. The organisation, people and usage are invented. The pilot
teams are set up to move from about a quarter to about three quarters of colleagues
using the assistant regularly, so the metrics have a visible change to measure.

    python src/generate.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
SEED = 20261210
WEEKS = 12
START = date(2026, 9, 7)  # a Monday
TEAMS = {"Finance": 30, "Compliance": 25, "Operations": 40, "Client Services": 35, "Marketing": 20}
PILOT = {"Finance", "Compliance"}


def target_rate(team, week, attended):
    """Share expected to be regular users in a given week (1-based)."""
    if team in PILOT:
        end = 0.78 if attended else 0.45  # people who came to a session ramp further
        if week <= 4:
            return 0.20
        return 0.20 + (end - 0.20) * (week - 4) / (WEEKS - 4)
    return 0.30 + 0.10 * (week - 1) / (WEEKS - 1)


def write(name, header, rows):
    with (DATA / name).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)

    users, n = [], 0
    for team, size in TEAMS.items():
        for i in range(size):
            n += 1
            users.append({"user_id": f"U{n:03d}", "team": team,
                          "is_champion": 1 if i < 2 else 0,
                          "propensity": rng.random()})
    write("users.csv", ["user_id", "team", "is_champion"],
          [[u["user_id"], u["team"], u["is_champion"]] for u in users])

    sessions, attendance = [], []
    plan = [("S01", 5, "Finance", 1), ("S02", 5, "Compliance", 0),
            ("S03", 6, "Finance", 0), ("S04", 6, "Compliance", 1)]
    for sid, week, team, champion_led in plan:
        sessions.append([sid, START + timedelta(weeks=week - 1), week, team, champion_led])
        pool = [u["user_id"] for u in users if u["team"] == team and not u["is_champion"]]
        for uid in rng.sample(pool, rng.randint(12, 15)):
            attendance.append([sid, uid])
    write("training_sessions.csv", ["session_id", "week_start", "week_no", "team", "champion_led"], sessions)
    write("training_attendance.csv", ["session_id", "user_id"], attendance)
    attended = {uid for _, uid in attendance}

    usage = []
    for u in users:
        for week in range(1, WEEKS + 1):
            # champions adopt early; everyone else follows their team's curve
            rate = 0.95 if u["is_champion"] else target_rate(u["team"], week, u["user_id"] in attended)
            regular = u["propensity"] + rng.uniform(-0.22, 0.22) < rate
            days = rng.randint(2, 5) if regular else rng.choice([0, 0, 0, 1])
            prompts = sum(rng.randint(1, 8) for _ in range(days))
            usage.append([u["user_id"], START + timedelta(weeks=week - 1), week, days, prompts])
    write("usage_weekly.csv", ["user_id", "week_start", "week_no", "active_days", "prompts"], usage)

    final = {r[0]: r[3] for r in usage if r[2] == WEEKS}
    survey = []
    for u in users:
        if final[u["user_id"]] >= 2 and rng.random() < 0.6:
            survey.append([u["user_id"], WEEKS, rng.choice(range(15, 125, 5))])
    write("survey_time_saved.csv", ["user_id", "week_no", "minutes_saved_per_week"], survey)


if __name__ == "__main__":
    main()
