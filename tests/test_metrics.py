"""Every metric checked against a four-person dataset small enough to work out by hand."""

import csv
from pathlib import Path

import pytest

from adoption.metrics import compute

FC = "Finance and compliance"


def write(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


@pytest.fixture(scope="module")
def m(tmp_path_factory) -> dict:
    d = tmp_path_factory.mktemp("data")
    users = [
        # id, department, trained week, champion from week, champion-led training
        ("U1", FC, 6, "", 1),  # trained, in a session a champion led
        ("U2", FC, "", "", 0),  # not trained: the comparison group
        ("U3", "Technology", "", "", ""),
        ("U4", FC, "", 6, 0),  # a champion: left out of the training comparison
    ]
    write(
        d / "users.csv",
        [
            {
                "user_id": u,
                "department": dep,
                "team": "T1",
                "licensed_week": 1,
                "champion_from_week": ch,
                "trained_week": tw,
                "champion_led_training": led,
            }
            for u, dep, tw, ch, led in users
        ],
    )
    weeks = {
        "U1": [2, 3, 10, 11, 12, 13],  # before 2/4, after 4/4
        "U2": [2, 10],  # before 1/4, after 1/4
        "U3": list(range(1, 17)),  # every week
        "U4": [6, 7, 8, 14],  # habitual at week 8, not by week 16
    }
    write(
        d / "activity.csv",
        [
            {"user_id": u, "week": w, "app": "Chat", "actions": 2}
            for u, ws in weeks.items()
            for w in ws
        ],
    )
    write(
        d / "survey.csv",
        [
            {"user_id": u, "week": 12, "minutes_saved_per_week": mins, "satisfaction": 4}
            for u, mins in (("U1", 30), ("U2", 60), ("U3", 90), ("U4", 0))
        ],
    )
    return compute(d)


def test_weekly_active_rate_counts_unused_licences(m):
    week1 = m["weekly_active_total"][0]
    assert (week1["licensed"], week1["active"], week1["rate"]) == (4, 1, 0.25)
    fc_week2 = next(
        r for r in m["weekly_active_by_department"] if r["week"] == 2 and r["department"] == FC
    )
    assert (fc_week2["licensed"], fc_week2["active"]) == (3, 2)


def test_funnel_stages(m):
    assert [(r["stage"], r["users"]) for r in m["funnel"]] == [
        ("Licensed", 4),
        ("Activated", 3),  # U1, U2 in week 2 and U3 in week 1; U4 not until week 6
        ("Weekly active", 1),  # only U3 in week 16
        ("Habitual", 1),  # U3; U1 used it once in weeks 13-16
    ]


def test_training_effect_is_change_minus_comparison_change(m):
    groups = {g["grp"]: g for g in m["training_effect"]["groups"]}
    assert (groups["Trained"]["before"], groups["Trained"]["after"]) == (0.5, 1.0)
    assert (groups["Not trained"]["before"], groups["Not trained"]["after"]) == (0.25, 0.25)
    assert groups["Trained"]["people"] == 1 and groups["Not trained"]["people"] == 1  # no U4
    assert m["training_effect"]["lift"] == 0.5


def test_time_saved_uses_recent_users_and_quartiles(m):
    t = m["time_saved"]
    # U4 was not active in weeks 9-12, so their 0 is not counted
    assert t["recent_user_responses"] == 3
    assert (t["p25_minutes"], t["median_minutes"]) == (45, 60)
    assert t["avg_weekly_active_last_4"] == 1.5  # weeks 13-16: 2, 2, 1, 1
    # 45 x 1.5 / 60 = 1.1 -> 1; 60 x 1.5 / 60 = 1.5 -> 2
    assert m["headline"]["hours_saved_per_week"] == {"low": 1, "mid": 2}


def test_retention_counts_who_was_habitual_at_week_8_and_still_is(m):
    r = {row["department"]: row for row in m["retention"]}
    # habitual at week 8: U3 (every week) and U4 (6, 7, 8). Still habitual at 16: U3 only
    total = r["All departments"]
    assert (total["habitual_week8"], total["still_habitual"], total["retained"]) == (2, 1, 0.5)
    assert r[FC]["retained"] == 0.0 and r["Technology"]["retained"] == 1.0


def test_champion_reach_excludes_the_champions_themselves(m):
    reach = m["champion_reach"]
    assert (reach["colleagues"], reach["reached"], reach["reach"]) == (2, 1, 0.5)


def test_counts_are_whole_numbers(m):
    assert isinstance(m["headline"]["licensed"], int)
    assert isinstance(m["funnel"][0]["users"], int)
