"""The generator is repeatable, the scenario has the shape the README describes, and the page
carries the metrics it was built from."""

import filecmp
import json

from adoption.build import render
from adoption.generate import generate
from adoption.metrics import compute


def test_generator_is_deterministic(tmp_path):
    generate(tmp_path / "a")
    generate(tmp_path / "b")
    for name in ("users.csv", "activity.csv", "survey.csv"):
        assert filecmp.cmp(tmp_path / "a" / name, tmp_path / "b" / name, shallow=False)


def test_scenario_has_the_shape_the_readme_describes(tmp_path):
    generate(tmp_path)
    m = compute(tmp_path)
    h = m["headline"]
    assert h["licensed"] == 480
    assert h["target_rate_before"] < 0.3 and h["target_rate_now"] > 0.65  # the intervention
    rates = {}
    for r in m["weekly_active_by_department"]:
        rates.setdefault(r["department"], []).append(r["rate"])
    cs = rates["Client services"]
    assert sum(cs[:5]) / 5 > sum(cs[-4:]) / 4 + 0.08  # the novelty fade the average hides
    assert m["training_effect"]["lift"] > 0.1
    assert h["hours_saved_per_week"]["low"] < h["hours_saved_per_week"]["mid"]


def test_page_embeds_the_metrics_and_says_the_data_is_synthetic(tmp_path):
    generate(tmp_path)
    m = compute(tmp_path)
    html = render(m)
    assert "/*__METRICS__*/" not in html
    assert "All data on this page is synthetic" in html
    assert json.dumps(m["headline"], separators=(",", ":")) in html
