# Progress

## Setup
- [x] Create public GitHub repo (MIT license)
- [x] Connect repo to Claude Code session
- [x] Download Cookie Cats dataset from Kaggle (license: Unknown, so kept out of the repo)
- [ ] Snowflake trial: deliberately postponed to Phase 7 (30-day trial)

## Phase 0: Setup
- [x] `.gitignore` (raw data, secrets, generated files)
- [x] Python 3.12 environment with uv (`pyproject.toml`, `uv.lock`, `.python-version`)
- [x] Repo folder structure, README stub, LEARNING_NOTES.md, PROGRESS.md
- [x] Initialize dbt project with DuckDB (`dbt debug` passes)
- [x] Phase 0 interview check (review Q2, Q3, Q5)

## Phase 1: A/B testing foundations
- [x] Randomization; control vs treatment
- [x] Hypotheses; p-value; significance level
- [x] Power; MDE; confidence intervals
- [x] Type I and Type II errors
- [x] Primary, secondary and guardrail metrics
- [x] Interview check (skipped live; practice model answers)

## Phase 2: Experiment design (before looking at results)
- [ ] `docs/experiment_plan.md`, including power analysis and decision rule
- [x] Interview check (skipped live; practice model answers)

## Phase 3: dbt pipeline
- [ ] Source, `stg_players`, `fct_experiment_metrics`
- [ ] dbt tests and docs
- [ ] Data model write-up
- [x] Interview check (skipped live; practice model answers)

## Phase 4: Validity checks
- [ ] Sample ratio mismatch (chi-square)
- [ ] Data quality: duplicates, `sum_gamerounds` outliers
- [ ] Threats to validity: novelty, contamination, peeking
- [x] Interview check (skipped live; practice model answers)

## Phase 5: Analysis
- [ ] Two-proportion z-tests with CIs (1-day and 7-day retention)
- [ ] Bootstrap CIs
- [ ] Guardrail: engagement (Mann-Whitney or bootstrap)
- [ ] Segments with Holm/Bonferroni correction
- [ ] `analysis/` functions with pytest tests
- [x] Interview check (skipped live; practice model answers)

## Phase 6: Decision and communication
- [ ] `docs/decision_memo.md`
- [ ] 5-slide summary and 3-minute video
- [ ] Tableau Public dashboard
- [x] Interview check (skipped live; practice model answers)

## Phase 7: Production polish
- [ ] dbt on Snowflake (sign up for the trial here)
- [ ] GitHub Actions CI (dbt build on DuckDB + pytest) and badge
- [ ] Final README with findings, decision and diagram
- [x] Interview check (skipped live; practice model answers)

## Phase 8 (stretch): Reusable tool
- [ ] Generalize the analysis into a module or CLI
- [ ] Run it on a second public A/B dataset

## After the project
- [ ] Resume bullets (real numbers only)
- [ ] LinkedIn post
- [ ] 20 interview questions with answers
- [ ] Keyword coverage list

---

## Session log
- **2026-12-07:** Setup steps 1–3 done. Phase 0: `.gitignore`, uv environment, repo structure. dbt project initialized on DuckDB. Phase 0 interview check done. **Next:** Phase 1, A/B testing foundations (starting with randomization and control vs treatment).
- **2026-12-09:** Phase 1 lessons done (hypotheses, p-value, α, errors, power, MDE, CIs, metric types). **Next:** Phase 1 interview check, then Phase 2 experiment plan.
