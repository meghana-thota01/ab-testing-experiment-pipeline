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
*(To be filled in after the Phase 0 interview check.)*
