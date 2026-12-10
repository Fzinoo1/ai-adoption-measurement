# AI adoption measurement

A small, working answer to "how do you measure whether an AI rollout is working?": a measurement framework, the SQL for each metric, tests that check the SQL, and a dashboard page.

**Dashboard:** https://fzinoo1.github.io/ai-adoption-measurement/

All data is synthetic. The organisation, the 150 colleagues and their usage are invented by `src/generate.py`. I set the pilot teams up to move from about a quarter to about three quarters regular use, so there is a real change for the metrics to pick up.

## What the page shows (synthetic figures)

| Metric | Value |
|---|---|
| Pilot teams, regular weekly users | 27.3% baseline to 74.5% in week 12 |
| Other teams, week 12 | 47.4% |
| Week 8 regular users still regular in week 12 | 90.3% (65 of 72) |
| Regular use in week 12, attended training against did not | 83.3% against 22.2% |
| Champion reach in pilot teams | 52.9% (27 of 51) |
| Time saved, self-reported median | 75 minutes per person per week, 51 answers |

## What is in here

| Path | What it is |
|---|---|
| [MEASUREMENT_FRAMEWORK.md](MEASUREMENT_FRAMEWORK.md) | The questions, the definitions and what each metric cannot tell you |
| [sql/metrics.sql](sql/metrics.sql) | Seven named queries, one per metric |
| [src/generate.py](src/generate.py) | Seeded generator for the synthetic data in `data/` |
| [src/build.py](src/build.py) | Runs the SQL in SQLite and builds the page |
| [site/template.html](site/template.html) | The dashboard, plain HTML and SVG with no libraries |
| [tests/test_metrics.py](tests/test_metrics.py) | Recomputes every metric in plain Python and compares it with the SQL |
| `docs/` | The built page that GitHub Pages serves |

## Run it

Python 3.10 or later. Nothing to install apart from pytest for the tests.

```bash
python src/generate.py   # rebuild data/ (same output every time, it is seeded)
python src/build.py      # run the SQL, write docs/index.html and docs/metrics.json
pip install pytest && pytest -q
```

## Decisions

- **Regular user means 2 or more active days in a week.** Counting anyone who logged in once overstates adoption.
- **Median for time saved.** A few large answers pull a mean up.
- **Caveats are written on the page.** Attended against did not attend is a comparison and not proof of cause, and time saved is self-reported. A dashboard that hides this gets quoted wrongly.
- **Every metric is tested twice over.** The SQL result has to equal a separate Python calculation from the same CSVs. CI also regenerates the data and the page and fails if either differs from what is committed.
- **Two chart colours, checked for colour-blind separation,** with a table behind each chart.

Built with Claude as an AI assistant for drafting the code and documents.
