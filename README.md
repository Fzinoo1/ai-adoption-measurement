# Measuring AI assistant adoption

A framework for answering "is our AI rollout working?", and a worked example that applies it end to end: metric definitions written as SQL and tested, a 16-week synthetic rollout to measure, and a dashboard built from the results.

**Live dashboard:** https://fzinoo1.github.io/ai-adoption-measurement/

![CI](https://github.com/Fzinoo1/ai-adoption-measurement/actions/workflows/ci.yml/badge.svg)

> **All data here is synthetic.** The organisation, people and numbers are invented. The scenario's shape mirrors a pattern I have worked through in practice (finance and compliance teams holding back over accuracy and data concerns, then moving from about a quarter to about three-quarters weekly use after targeted training and champions), but no real or client data is used.

## What is in here

| Path | What it is |
|---|---|
| [`framework/measurement-framework.md`](framework/measurement-framework.md) | The method: funnel, measures, baseline, time saved without overclaiming, proving an intervention worked, survey questions, privacy, reporting |
| [`sql/`](sql) | Every measure as a short, commented SQL file (DuckDB) |
| [`framework/dax-measures.md`](framework/dax-measures.md) | The same measures in DAX, for building the dashboard in Power BI |
| [`src/adoption/generate.py`](src/adoption/generate.py) | Seeded generator for the synthetic rollout |
| [`metrics/metrics.json`](metrics/metrics.json) | Every result, as data |
| [`docs/index.html`](docs/index.html) | The dashboard, a single static page with no external dependencies |

## What the worked example finds

| | |
|---|---|
| Weekly active rate | 47% in week 1, 64% in week 16 |
| Habitual users (3 of the last 4 weeks) | 52% of licensed people |
| Finance and compliance | 19% weekly active before the week-6 intervention, 74% at week 16 |
| Training effect | Trained people +51 points, untrained +30: about **21 points** associated with training |
| Retention | 67% of week-8 habitual users still habitual at week 16; operations 53%, client services 45% |
| Champion reach | 60% of finance and compliance colleagues attended a training session a champion led |
| Time saved | 128 to 203 hours a week, self-reported (lower quartile to median, recent users only) |

Four things the method is built to catch:

- **The average hides a department going backwards.** Organisation-wide use climbs, while client services starts at about 60% and fades to about 50% once the novelty wears off. Only the department breakdown shows it.
- **Use going up after training is not proof that training worked.** Comparing trained and untrained people over the same weeks separates the training effect (about 21 points) from everything else that changed (about 30 points, mostly champions in every team). The comparison group is 15 people and was not randomly chosen, and the dashboard says so.
- **A steady rate can hide churn.** Operations holds at about 60% weekly use from week 6 onwards, yet only 53% of the people who were habitual users at week 8 still are at week 16. New triers are replacing people who drift off. The weekly rate cannot show this; retention can.
- **Time saved is a range, not a headline.** Quartiles rather than the mean, recent users only, multiplied by active people rather than licences, and labelled as self-reported.

This combines two versions built in parallel. The retention and champion-reach measures come from the first; the rest of the structure, data and dashboard from the second. Both are in the commit history.

## Run it

```bash
pip install -e ".[dev]"
python -m adoption.build     # data -> metrics -> docs/index.html
pytest -q                    # 10 tests
```

The metric tests use a four-person dataset small enough to work every answer out by hand, so the SQL is checked against arithmetic, not against itself. CI rebuilds everything on every push and fails if the committed data, metrics or page differ from what the code produces.

## Using it on real data

Swap the three CSVs in `data/` for real ones with the same columns:

- `users.csv`: user_id, department, team, licensed_week, champion_from_week, trained_week, champion_led_training
- `activity.csv`: user_id, week, app, actions
- `survey.csv`: user_id, week, minutes_saved_per_week, satisfaction

In Microsoft 365 the activity data comes from the Copilot usage reports in the admin centre or the Microsoft Graph reports API. Before you do, read section 9 of the framework: report at team level and above, suppress small groups, and agree the use of the data with your data protection officer. Usage logs are personal data.
