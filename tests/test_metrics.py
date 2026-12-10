"""Each SQL metric is recomputed here in plain Python from the CSVs.
If the SQL and the Python disagree, one of them is wrong."""
import csv
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from build import run_all  # noqa: E402

PILOT = {"Finance", "Compliance"}


def read(name):
    with (ROOT / "data" / f"{name}.csv").open(newline="") as f:
        return list(csv.DictReader(f))


USERS = {u["user_id"]: u for u in read("users")}
USAGE = [{**r, "week_no": int(r["week_no"]), "regular": int(r["active_days"]) >= 2} for r in read("usage_weekly")]
SESSIONS = {s["session_id"]: s for s in read("training_sessions")}
ATTENDANCE = read("training_attendance")
SURVEY = [int(r["minutes_saved_per_week"]) for r in read("survey_time_saved")]
M = run_all()


def pct(part, whole):
    return round(100.0 * part / whole, 1)


def rate(rows):
    return pct(sum(r["regular"] for r in rows), len(rows))


def test_weekly_rate_by_group():
    for row in M["weekly_rate_by_group"]:
        pilot = row["grp"] == "Pilot teams"
        rows = [r for r in USAGE if r["week_no"] == row["week_no"]
                and (USERS[r["user_id"]]["team"] in PILOT) == pilot]
        assert row["users"] == len(rows)
        assert row["regular_pct"] == rate(rows)
    assert len(M["weekly_rate_by_group"]) == 24


def test_final_week_rate_by_team():
    for row in M["final_week_rate_by_team"]:
        rows = [r for r in USAGE if r["week_no"] == 12 and USERS[r["user_id"]]["team"] == row["team"]]
        assert row["regular_pct"] == rate(rows)
    assert sum(r["users"] for r in M["final_week_rate_by_team"]) == len(USERS) == 150


def test_pilot_before_after():
    pilot = [r for r in USAGE if USERS[r["user_id"]]["team"] in PILOT]
    got = M["pilot_before_after"][0]
    assert got["baseline_pct"] == rate([r for r in pilot if r["week_no"] <= 4])
    assert got["week12_pct"] == rate([r for r in pilot if r["week_no"] == 12])


def test_retention():
    w8 = {r["user_id"] for r in USAGE if r["week_no"] == 8 and r["regular"]}
    w12 = {r["user_id"] for r in USAGE if r["week_no"] == 12 and r["regular"]}
    got = M["retention_week8_to_12"][0]
    assert got["regular_week8"] == len(w8)
    assert got["still_regular_week12"] == len(w8 & w12)
    assert got["retained_pct"] == pct(len(w8 & w12), len(w8))


def test_trained_vs_not():
    attended = {a["user_id"] for a in ATTENDANCE}
    w12 = {r["user_id"]: r for r in USAGE if r["week_no"] == 12}
    people = [u for u in USERS.values() if u["team"] in PILOT and u["is_champion"] == "0"]
    got = {r["grp"]: r for r in M["trained_vs_not_week12"]}
    for label, flag in [("Attended training", True), ("Did not attend", False)]:
        rows = [w12[u["user_id"]] for u in people if (u["user_id"] in attended) == flag]
        assert got[label]["users"] == len(rows)
        assert got[label]["regular_pct"] == rate(rows)


def test_champion_reach():
    people = {u["user_id"] for u in USERS.values() if u["team"] in PILOT and u["is_champion"] == "0"}
    reached = {a["user_id"] for a in ATTENDANCE if SESSIONS[a["session_id"]]["champion_led"] == "1"} & people
    got = M["champion_reach"][0]
    assert (got["colleagues"], got["reached"]) == (len(people), len(reached))
    assert got["reach_pct"] == pct(len(reached), len(people))


def test_time_saved():
    regular = sum(1 for r in USAGE if r["week_no"] == 12 and r["regular"])
    got = M["time_saved"][0]
    assert got["median_minutes"] == statistics.median(SURVEY)
    assert got["responses"] == len(SURVEY)
    assert got["est_hours_per_week"] == round(statistics.median(SURVEY) * regular / 60, 1)


def test_only_regular_users_answered_the_survey():
    w12 = {r["user_id"] for r in USAGE if r["week_no"] == 12 and r["regular"]}
    assert {r["user_id"] for r in read("survey_time_saved")} <= w12
