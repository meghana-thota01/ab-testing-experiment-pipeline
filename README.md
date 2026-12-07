# Experiment Analytics Pipeline: A/B Testing a Mobile Game Progression Gate

> 🚧 **Work in progress.** Results, the decision and the architecture diagram will be added once the analysis is complete.

## The business question

In the mobile game *Cookie Cats*, players hit a **gate** that forces them to wait or pay before progressing. The first gate currently appears at **level 30**. In a randomized experiment, about 90,000 players were split between two versions:

- `gate_30` (control): first gate at level 30
- `gate_40` (treatment): first gate at level 40

**Should the game move its first gate from level 30 to level 40?**

This project answers that end to end: a dbt data pipeline, an experiment plan written *before* the analysis, validity checks, statistical testing, and a decision memo for a non-technical audience.

## Planned stack

Python (pandas, scipy, statsmodels) · dbt Core on DuckDB, then Snowflake · SQL · pytest · GitHub Actions · Tableau Public

## Repository layout

| Folder | Contents |
|---|---|
| `data/raw/` | The raw CSV (not committed; see below) |
| `dbt/` | dbt project: sources, staging, marts, tests |
| `analysis/` | Reusable Python functions for validity checks and statistics |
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
uv sync   # creates .venv with the exact pinned versions from uv.lock
```

More steps will be added as the pipeline is built.

## License

Code in this repository is released under the [MIT License](LICENSE). The license does not cover the dataset.
