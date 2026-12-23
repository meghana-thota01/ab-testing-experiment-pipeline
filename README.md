# Experiment Analytics Pipeline: A/B Testing a Mobile Game Progression Gate

> 🚧 **Work in progress.** The experiment plan is locked and the pipeline is being built. Results and the ship/no-ship decision will be added once the analysis is complete — see [PROGRESS.md](PROGRESS.md) for the phase-by-phase status.

## The business question

In the mobile game *Cookie Cats*, players hit a **gate** that forces them to wait or pay before progressing. The first gate currently appears at **level 30**. In a randomized experiment, about 90,000 players were split between two versions:

- `gate_30` (control): first gate at level 30
- `gate_40` (treatment): first gate at level 40

**Should the game move its first gate from level 30 to level 40?**

This project answers that end to end: a dbt data pipeline, an experiment plan written *before* looking at results, validity checks, statistical testing, and a decision memo for a non-technical audience.

## How it works

```
Kaggle CSV (cookie_cats.csv, kept out of repo)
        │
        ▼
dbt source → staging model → experiment metrics mart   (dbt Core on DuckDB, Snowflake planned)
        │
        ▼
Python analysis (validity checks, statistical tests)   (pandas · scipy · statsmodels)
        │
        ▼
Decision memo + Tableau dashboard
```

## What's done so far

- ✅ **Experiment plan locked before analysis** ([docs/experiment_plan.md](docs/experiment_plan.md)): primary metric 7-day retention, secondary 1-day retention, guardrail game rounds, α = 0.05, 80% power, minimum detectable effect 0.75 percentage points, and a pre-committed decision rule.
- ✅ **Power analysis code** in [`analysis/power.py`](analysis/power.py), covered by pytest tests in [`tests/test_power.py`](tests/test_power.py).
- ✅ **dbt project initialized on DuckDB** with the raw CSV declared as a source; staging and metrics models are in progress.
- 🔜 Next: dbt staging/mart models with tests, sample-ratio-mismatch and data-quality checks, two-proportion z-tests with confidence intervals, bootstrap CIs, segment analysis with multiple-comparison correction, then the decision memo and dashboard. Full checklist in [PROGRESS.md](PROGRESS.md).

## Stack

Python (pandas, scipy, statsmodels) · dbt Core on DuckDB, then Snowflake · SQL · pytest · GitHub Actions (planned) · Tableau Public (planned)

## Repository layout

| Folder | Contents |
|---|---|
| `data/raw/` | The raw CSV (not committed; see below) |
| `dbt/` | dbt project: sources, staging, marts, tests |
| `analysis/` | Reusable Python functions for power analysis, validity checks, and statistics |
| `tests/` | pytest tests for `analysis/` |
| `docs/` | Experiment plan, data model, decision memo |
| `dashboard/` | Tableau dashboard screenshots and link |

## Data source and license

- **Dataset:** "Mobile Games A/B Testing - Cookie Cats" on Kaggle: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
- **License:** Kaggle lists the license as **"Unknown"**. Because redistribution rights are unclear, **the data is not included in this repository**. All credit for the data belongs to the original source.
- **Columns:** `userid`, `version`, `sum_gamerounds`, `retention_1`, `retention_7`

### Getting the data

1. Sign in to Kaggle and open the dataset page above.
2. Click **Download** and unzip the file if needed.
3. Put `cookie_cats.csv` in `data/raw/`.

## Running the project

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync            # creates .venv with the exact pinned versions from uv.lock
uv run pytest      # run the analysis tests
```

dbt commands will be added as the pipeline models land.

## License

Code in this repository is released under the [MIT License](LICENSE). The license does not cover the dataset.
