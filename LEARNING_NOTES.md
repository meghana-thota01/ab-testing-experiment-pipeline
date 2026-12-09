# Learning Notes

My revision notes for interviews: concepts, decisions, alternatives, and interview Q&A, updated after every phase.

---

## Phase 0: Project setup

### Git and GitHub basics
- **Repository (repo):** a project folder whose full history Git tracks. GitHub hosts the *remote* copy.
- **Commit:** a saved snapshot with a message. First line says *what* changed, the body says *why*. Keep commits small and meaningful.
- **Push:** uploads local commits to GitHub. Until you push, work exists only on the machine you're on.
- **`git status --short`:** shows new (`??`), added (`A`) and modified (`M`) files.
- **`git check-ignore -v <file>`:** shows which `.gitignore` rule is ignoring a file. This is how you *prove* a file won't be committed.

### `.gitignore`
- Lists files Git must never track. **Create it before the first commit**, so nothing sensitive is ever staged by accident.
- We ignore: raw data (license unknown), secrets (`.env`, private keys, `dbt/profiles.yml`), generated files (`.venv/`, `dbt/target/`, `*.duckdb`), and OS clutter (`.DS_Store`).
- `data/raw/*` plus `!data/raw/.gitkeep`: ignore everything in the folder *except* a placeholder. Git doesn't track empty folders, so `.gitkeep` keeps the folder visible.

### Data licensing and governance
- Kaggle listed the license as **"Unknown"**, so redistribution rights are unclear.
- **Decision:** use the data for analysis, don't redistribute it. Keep it out of Git, and give download instructions and credit in the README.
- Trade-off: CI won't have the real data, so we'll use a small **synthetic** fixture for CI tests (Phase 7). Real results only ever come from real data.

### Python environments
- **Virtual environment (`.venv/`):** an isolated set of packages for one project, so projects can't break each other.
- **`pyproject.toml`:** the project's "ID card": name, Python version, dependencies.
- **Lockfile (`uv.lock`):** exact versions of *every* package, including dependencies of dependencies. Gives reproducible installs.
- **`.python-version`:** pins the exact Python version.
- **Minimum vs pinned versions:** `requires-python = ">=3.12"` is only a minimum. `uv init --python 3.12` still used 3.13. `uv python pin 3.12` actually locks it. **Always verify what you got** (`uv run python --version`).
- **`uv run <command>`:** runs a command inside the project environment, with no manual "activate" step.
- **`uv add` / `uv add --dev`:** adds a runtime or development-only dependency (pytest is dev-only).
- **`uv sync`:** rebuilds `.venv/` exactly from `uv.lock`.

| Tool | Why / why not |
|---|---|
| **uv** ✅ | Very fast, built-in lockfile, works well with CI |
| venv + pip | Built into Python, but no lockfile (you manage `requirements.txt` by hand) |
| conda | Great for scientific/non-Python libraries, but heavier and slower, and awkward in CI |
| Poetry | Has lockfiles, but slower and more complex than uv |

### Key rule: commit the source of truth, ignore what's generated from it
| Commit ✅ | Ignore ❌ (rebuildable) |
|---|---|
| `uv.lock`, `pyproject.toml` | `.venv/` (platform-specific, huge) |
| dbt `.sql` models | `dbt/target/` |
| Code, docs | `*.duckdb` database file |

Exception: `cookie_cats.csv` is a source of truth, but it's excluded for **legal** reasons, not technical ones.

**Interview answer, "Why commit the lockfile but not the venv?":**
> "The lockfile is the source of truth. It makes the environment reproducible, so CI and reviewers install exactly the versions I tested with. The virtual environment is a platform-specific build artifact: a Linux `.venv` won't run on an Apple Silicon Mac. So it's gitignored and rebuilt with `uv sync`."

### Repo structure: why separate folders
- `dbt/` for SQL, `analysis/` for statistics, `docs/` for writing, `tests/` for tests. This separates concerns, so each part can be tested and changed on its own.
- **Functions in `.py` files instead of notebooks:** they can be imported, tested with pytest, and run in CI. Notebooks are for exploring, not for production logic.

### dbt project setup
- **`dbt_project.yml`:** project settings: name, which profile to use, folder paths, default materializations per folder.
- **`profiles.yml`:** *connection* settings: which database and how to log in. A profile has one or more **targets** (e.g. `dev` = DuckDB, later `snowflake`). `target: dev` is the default.
- **Materialization:** how dbt builds a model. `view` = a saved query, recomputed when queried (cheap, always fresh). `table` = stored results (fast to read; good for marts and dashboards). Our defaults: staging = view, marts = table.
- **`dbt debug`:** checks that config files are valid and the database connection works. Run it first whenever you set up a new connection.
- `--profiles-dir .` tells dbt to use the `profiles.yml` in the current folder instead of the default `~/.dbt/`.
- **DuckDB:** an in-process analytical database stored in one file (`cookie_cats.duckdb`, gitignored). No server, no account.

**Decision: commit `profiles.yml`, with secrets in environment variables.**
- It contains no secrets: DuckDB is just a file path. For Snowflake we'll use `{{ env_var('SNOWFLAKE_PASSWORD') }}`, so only the variable *name* is in Git.
- Benefit: CI and anyone who clones can run dbt with no extra setup. Alternative: gitignore it and commit `profiles.example.yml`. Also safe, but adds a manual step.
- **Interview line:** "Config lives in Git; secrets live in environment variables or a secrets manager."
- `dbt/.user.yml` is an anonymous ID dbt creates for usage stats. It's machine-specific, so it's gitignored.

### dbt vs alternatives
| Option | Why / why not |
|---|---|
| **dbt** ✅ | SQL transformations with tests, docs, lineage and build order handled for you |
| Plain SQL scripts | Simple, but you manage order, tests and docs yourself |
| pandas only | Logic is stuck in Python instead of the warehouse where BI tools can use it |

| Database | Why / why not |
|---|---|
| **DuckDB** ✅ | Free, single file, fast analytics, perfect for local dev and CI |
| Postgres | Needs a server; row-oriented (built for apps rather than analytics) |
| **Snowflake** (Phase 7) | Real cloud warehouse; trial has a 30-day limit |

### Debugging lesson
- "The file isn't there" turned out to be "the file was sorted somewhere I didn't expect." Safari had auto-unzipped it and kept an old date. **Search by name (`find`) instead of scanning a sorted list.** Same idea in data work: query for the missing row directly.

### Interview Q&A (Phase 0)
Pattern for every "why" question: **situation → decision → trade-off.**

**Q1. The dataset's license was "Unknown". What did you do, and why?**
- *My first answer:* "No one has given permission to share the data again." (Right definition, but no action.)
- **Strong answer:** "Kaggle listed the license as Unknown, so redistribution rights weren't clear. I used the data for analysis but didn't commit it to my public repo: it's gitignored, and the README links to the source and explains how to download it. For CI, I use a small synthetic sample in the same format, so the pipeline can be tested without redistributing the real data."

**Q2. Why commit the lockfile but not the virtual environment?**
- *My first answer:* "Because it works on any computer and can commit to git." (Described only the lockfile, not the contrast.)
- **Strong answer:** "The lockfile is the source of truth: a small text file with exact versions, so CI and reviewers install exactly what I tested with. The venv is a generated build artifact: large, and specific to the platform that built it (a Linux venv won't run on a Mac). So it's gitignored and rebuilt with `uv sync`." *Hook: recipe vs cooked meal.*

**Q3. Your `profiles.yml` is in a public repo. How do you avoid leaking credentials?**
- *My first answer:* "I don't know."
- **Strong answer:** "`profiles.yml` contains only config, no secrets. Credentials are read at runtime with dbt's `env_var()`, e.g. `{{ env_var('SNOWFLAKE_PASSWORD') }}`, so the file only has the variable *name*. Locally the value comes from my shell environment; in CI from GitHub Actions secrets. `.gitignore` also blocks `.env` files and private keys." *Line: config in Git, secrets in the environment.*

**Q4. Why dbt instead of plain SQL scripts, and DuckDB before Snowflake?**
- *My first answer:* "dbt is the industry standard for warehouse transformation, with testing and docs built in; DuckDB is a single-file database." (Good on dbt; missing *why not Snowflake first*.)
- **Strong answer:** "dbt handles build order through `ref()` and has built-in tests and docs, so every metric is tested and traceable. I developed on DuckDB because it's free, needs no server or account, and runs the same in CI. Then I switched the profile to Snowflake. Because dbt separates SQL from the connection, the switch is mostly config."

**Q5. View vs table in dbt, and why staging = view, marts = table?**
- *My first answer:* skipped.
- **Strong answer:** "A view is a saved query. It stores no data and re-runs on every read, so it's always fresh and uses no storage. A table stores results, so reads are fast, but it only updates when dbt rebuilds it. Staging is light cleanup mostly read by other models, so views are fine. Marts are queried repeatedly by dashboards, so tables make those reads fast and, on Snowflake, cheaper."

**To review:** Q2 (state the contrast), Q3 (env_var pattern), Q5.

---

## Phase 1: A/B testing foundations

### What is an A/B test?
- **Definition:** show two versions to two **random** groups of users, measure which performs better, and use statistics to check whether the difference is real or luck.
- **4 parts:** (1) a change to test, (2) random assignment, (3) a metric, (4) a decision (ship / don't ship).
- **Cookie Cats:** A = `gate_30` (control, current), B = `gate_40` (treatment, new). Metrics: `retention_1`, `retention_7`, `sum_gamerounds`.

### Randomization
- **Why:** random assignment makes the groups the same *on average* in everything, including traits we never measured. So the only systematic difference is the change, and a difference in outcomes is either **caused by the change** or **random noise**.
- **Confounding:** when a hidden factor drives both "who gets the change" and the outcome. Example: users who *chose* to turn on notifications retain better, but they were already more engaged. Correlation, not causation.
- **Large samples make randomization reliable:** 10 coin flips can give 7 heads; 90,000 will be very close to 50%.
- **Counterfactual:** what would have happened without the change. The control group stands in for it.
- **Unit of randomization:** the thing that gets assigned. Here it's the **player** (`userid`), assigned once and kept in their group. Randomizing by session would mix both experiences for the same player.

### Control vs treatment
- **Control (A):** the current experience, the baseline. **Treatment (B):** the new change.
- Control = the version you'd keep if the test shows no improvement.

### When you can't randomize
- Observational analysis: cheap, but open to confounding.
- Quasi-experiments (difference-in-differences, before/after with a comparison group): weaker, need more assumptions.
- Randomized A/B test: the gold standard for causal claims.

### Quick-check answers
- **"Users who turned on notifications retain 2× better, so force them on":** not an A/B test. Users **chose** to turn notifications on, so engaged users self-selected (confounding). Fix: randomly assign users to notifications on vs off, then compare retention.
- **Control vs treatment in Cookie Cats:** control = `gate_30`, because it's the current live experience (the baseline we'd keep); treatment = `gate_40`, the proposed change.

### Hypotheses
- **Null hypothesis (H₀):** "nothing is going on." Cookie Cats: gate position has **no effect** on retention (gate_40 = gate_30).
- **Alternative (H₁):** gate_40 ≠ gate_30. **Two-sided**, because the change could help *or* hurt. Picking one-sided *after* seeing data is a cheat.
- Logic: **assume H₀**, then ask if the data is too extreme to believe it. Like a courtroom: innocent until proven guilty.

### p-value
- **p-value = probability of seeing a difference at least this big *if H₀ were true*.**
- Small p: data surprising under "no effect", so doubt H₀. Large p: consistent with luck.
- ❌ NOT "probability H₀ is true". ❌ NOT "probability B is better".
- A large p-value does **not prove** no effect, only "not enough evidence" (not guilty ≠ innocent).
- Coin intuition: 60+ heads (or 40 or fewer) in 100 fair flips happens only about 5% of the time.

### Significance level (α)
- The cut-off chosen **before** the analysis, usually **0.05**. p < α means statistically significant, reject H₀.
- α = the **false-alarm rate**: if a change does nothing, about 5% of tests still look significant.
- Choosing α after seeing results = p-hacking. Stricter (0.01) for risky changes; looser (0.10) for cheap, reversible ones.

### Type I / Type II errors
| | Meaning | Rate | Business cost |
|---|---|---|---|
| **Type I** (false alarm) | Say there's an effect when there isn't | α | Ship a useless or harmful change |
| **Type II** (missed effect) | Miss an effect that is real | β | Throw away a change that would have helped |

### Power
- **Power = 1 − β**, the chance of detecting an effect *if it really exists*. Standard target: **80%**.
- More power comes from: **more users** (main lever), a bigger true effect, a less noisy metric, or a looser α (more false alarms).

### Minimum detectable effect (MDE)
- The **smallest change worth detecting**. A **business** decision ("what change in retention would matter?").
- Smaller MDE needs many more users.
- **α, power, MDE and sample size are linked:** fix three, and the math gives the fourth. That calculation is a **power analysis** (Phase 2).

### Confidence intervals (CI)
- p-value: *is there* a difference? **CI: how big is it, give or take?**
- 95% CI = range of plausible values for the true difference.
- **95% CI excludes 0 ⟺ p < 0.05** (two-sided).
- Managers prefer CIs: "retention drops 0.5 to 2.5 points" can be acted on; "p = 0.003" can't.

### Primary, secondary and guardrail metrics
| Type | Role | Cookie Cats |
|---|---|---|
| **Primary** (the "OEC", overall evaluation criterion) | The **one** metric the decision hinges on; chosen before the test | **7-day retention** |
| **Secondary** | Helps explain *why* the primary moved; doesn't decide alone | **1-day retention** |
| **Guardrail** | Must **not get worse**; can block a launch even if the primary wins | **Engagement (`sum_gamerounds`)** |
- **One primary metric:** with many "primary" metrics, one will win by luck (multiple testing), and the team picks whichever looks good.
- **Why 7-day over 1-day as primary:** it's closer to long-term value (players who stay become paying players). 1-day is noisier and reacts to short-term novelty.
- **Good metric qualities:** tied to business value, **sensitive** (can move during the test), **robust** (not swung by noise or a few outliers), measurable for every user.
- **Guardrails come in two kinds:** business guardrails (engagement, revenue, crashes, latency) and **trust guardrails** (sample ratio mismatch: is the data itself valid? Phase 4).
- **Trade-off example:** if gate_40 improves retention but sharply cuts rounds played, there may be less monetization. The guardrail forces a conversation instead of a blind ship.

### Interview Q&A (Phase 1)
*Skipped live; model answers below. **Practice these out loud.** These four are near-certain in product analytics interviews.*

**Q1. Explain a p-value to a non-technical PM. What does p = 0.20 mean?**
"If the change truly did nothing, the p-value is how often we'd see a difference this big just by chance. p = 0.20 means a gap like ours would show up 1 in 5 times by luck alone, so it's not convincing. That doesn't prove the change has no effect; it means we don't have enough evidence of one."

**Q2. Type I vs Type II error? Which relates to power?**
"Type I is a false alarm: concluding there's an effect when there isn't. Its rate is α, usually 5%. Type II is a missed effect: failing to detect a real one. Its rate is β. Power is 1 − β, the chance of catching a real effect. We usually target 80%, mainly by having enough users."

**Q3. Why randomize? What if users choose their version?**
"Randomization makes the groups equivalent on average in everything, even things we didn't measure, so any difference in outcomes is caused by the change or by chance, which statistics can quantify. If users choose, the kind of user who chooses B may already behave differently (more engaged, for example). That's confounding, and we can't separate the effect of the change from who picked it."

**Q4. Cookie Cats: primary metric, guardrail, and why?**
"Primary is 7-day retention. It's closest to long-term value and less prone to novelty effects than 1-day retention, which is secondary and helps explain the result. The guardrail is engagement, measured by game rounds played: even if retention improves, a big drop in play could hurt monetization, so it would block or at least question a launch. I'd also check sample ratio mismatch as a trust guardrail before trusting any result."

---

## Phase 2: Experiment plan

### Why write a plan first?
- Like agreeing on football rules **before** the match: if you choose what counts as winning *after* seeing results, you can always "win" (p-hacking).
- Committed to Git, so the timestamp proves the rules came first.
- Our dataset was collected before the plan, so we used **only the control group** (`gate_30`) for planning and never looked at `gate_40` until the plan was locked. Say this honestly in interviews.

### Decisions (in my own reasoning)
- **Primary = 7-day retention:** next-day return can be excitement about something new; still playing after a week shows a habit, and habits predict continued play and spending.
- **Secondary = 1-day retention:** explains, doesn't decide.
- **Guardrail = game rounds:** a free game earns from ads and purchases *during rounds*. More players returning but playing far fewer rounds could mean **less** money.
- **Baseline (control only):** 44,700 players; 1-day 44.82%; 7-day **19.02%** (about 19 of every 100 players).

### The luck wobble and sample size
- Even identical groups differ a bit by chance (two handfuls from identical marble jars).
- **More players → smaller luck wobble → smaller real differences can be seen.**
- My simulation, both groups truly 19%: with 500 per group, luck alone made gaps up to **5.2 points**; with 45,000 per group, under **1 point**.
- Halving the difference you want to detect needs about **4× the players**.

### Power analysis results (`analysis/power.py`)
| Difference to catch | Players needed per group |
|---|---|
| 2 points | 5,794 |
| 1 point | 23,685 |
| **0.75 points (our MDE)** | **42,328** (we have 44,700, giving 82.1% power) |
| 0.5 points | 95,733 (not enough players) |
- Smallest detectable effect with 44,700 per group at 80% power: **0.73 points**.
- **Why MDE = 0.75:** the change is cheap and reversible, so small effects matter; 0.75 is about the smallest our sample can reliably detect.

### Decision rule (summary)
0. Trust check first (sample ratio mismatch, p < 0.001 means stop and investigate).
1. Significantly better and guardrail OK: **ship**.
2. Better but rounds significantly lower: **discuss the trade-off**.
3. Significantly worse: **don't ship**.
4. No significant difference: **don't ship**; the change must *prove* itself (like a new medicine).

### Code concepts learned
- **Function:** a reusable recipe; give it inputs, get an answer.
- **Test (pytest):** a small program that checks the code is right; it warns us if someone breaks it later.
- **SQL trick:** `AVG(true_false_column::INT)` = the share of TRUE values (the average of 1s and 0s).

### Interview Q&A (Phase 2)
**Q. Why did you write the experiment plan before looking at the results?**
- *My first answer:* "Planning makes it clear and trustworthy to work on." (Right direction, but didn't say *what* it protects against.)
- **Strong answer:** "So the results couldn't influence the rules. If you pick the metric, threshold or decision rule after seeing the data, you can always find something that looks like a win: switching to whichever metric happened to be significant, or slicing until a segment wins. That's p-hacking. I fixed the primary metric, α, power, MDE and decision rule up front, and committed the plan to Git so the timestamp proves it came first. Because the data already existed, I used only the control group for planning."
