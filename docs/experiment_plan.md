# Experiment Plan: Moving the First Gate from Level 30 to Level 40

> **Status: FINAL, locked on 2026-12-09, before any comparison between `gate_30` and `gate_40` was looked at.**
> Only control-group (`gate_30`) data was used while planning. Git commit timestamps record when each decision was made. Any later change to this plan must be recorded in a "Changes after locking" section with the reason.

## 1. Background
In *Cookie Cats*, players hit a gate that makes them wait (or pay) before continuing. Today the first gate is at **level 30**. The proposal is to move it to **level 40**, giving players 10 more free levels first.

About 90,000 new players were randomly assigned to one of two versions:
- **Control (A): `gate_30`**, the current game
- **Treatment (B): `gate_40`**, the proposed change

**Business question:** should we move the first gate from level 30 to level 40?

## 2. Primary metric: 7-day retention
**Definition:** the share of players in a group who came back and played 7 days after installing (`retention_7 = TRUE`).

**Why this metric decides the experiment:**
- A player who is still playing a week later is much more likely to keep playing, and eventually spend money, than one who only came back the next day.
- Coming back after 1 day can just be first-day excitement about something new; 7 days shows a habit forming.
- We pick **one** deciding metric in advance, so we can't choose whichever number looks best after seeing the results.

## 3. Secondary metric: 1-day retention
**Definition:** the share of players in a group who came back and played 1 day after installing (`retention_1 = TRUE`).

**Role:** helps explain *why* the primary metric moved (for example, whether a change shows up immediately or only later). It does **not** decide the experiment on its own.

## 4. Guardrail metric: game rounds played
**Definition:** game rounds played per player in their first 14 days (`sum_gamerounds`).

**Why it's a guardrail:** the game is free and earns money from ads and purchases, which happen while people play rounds. If `gate_40` brought more players back but each played far fewer rounds, the company could earn **less** overall. So even if the primary metric improves, a clear drop in rounds played is a warning sign that blocks an automatic "ship" decision and needs a business discussion.

*How exactly we compare rounds between groups is decided in section 5.*

## 5. Baseline (control group only)
A real team would take the baseline from historical data before launch. This dataset was collected after the experiment ran, so the honest stand-in is the **control group (`gate_30`) only**: it describes the current game and says nothing about the treatment's effect. **The treatment group was not looked at.**

| Control (`gate_30`) | Value |
|---|---|
| Players | 44,700 |
| 1-day retention | 44.82% |
| 7-day retention | 19.02% |

Query (DuckDB):
```sql
SELECT COUNT(*), AVG(retention_1::INT), AVG(retention_7::INT)
FROM 'data/raw/cookie_cats.csv'
WHERE version = 'gate_30';
```

**Business framing:** moving the gate is a cheap, easily reversible configuration change, so even fairly small changes in 7-day retention matter.

## 6. Statistical settings

| Setting | Value | Meaning in plain words |
|---|---|---|
| Hypotheses | H₀: 7-day retention is the same in both groups. H₁: it differs | We assume "no difference" unless the data clearly says otherwise |
| Direction | **Two-sided** | The later gate could help **or** hurt; we watch for both |
| Significance level (α) | **0.05** | We accept being fooled by luck at most 5 times in 100 |
| Power | **80%** target | If a real difference of the MDE size exists, we catch it at least 80 times in 100 |
| Minimum detectable effect (MDE) | **0.75 percentage points** (absolute) | Smallest change in 7-day retention we want to reliably detect: 19.02% → about 18.27% or 19.77% |

### Power analysis
Computed with `analysis/power.py` (statsmodels, Cohen's h), tested in `tests/test_power.py`.

| Question | Answer |
|---|---|
| Players needed per group for a 0.75-point MDE | **42,328** |
| Players available (smaller group, `gate_30`) | **44,700** ✅ |
| Power we actually have for 0.75 points | **82.1%** ✅ (target 80%) |
| Smallest effect detectable at 80% power with 44,700 per group | 0.73 points |

**Why 0.75 points:** moving the gate is a cheap, reversible change, so small effects matter; 0.75 points is about the smallest effect this sample can reliably detect. For scale: 1 million new players × 0.75 points ≈ 7,500 more (or fewer) players still active after a week.

### Methods
| Question | Method | Why |
|---|---|---|
| Was the split fair? (trust check) | Chi-square test on group sizes (sample ratio mismatch) | Checks that randomization worked before trusting anything else |
| 7-day and 1-day retention | Two-proportion z-test with 95% confidence intervals | Standard test for comparing two rates with large samples |
| Second opinion on retention | Bootstrap 95% confidence intervals | Makes almost no assumptions; should agree with the z-test |
| Guardrail (game rounds) | Mann-Whitney U test, plus bootstrap CI for the difference in means | Rounds are very skewed (a few players play huge amounts), so a t-test on means would be unreliable |
| Segments (e.g. by engagement level) | Same tests, with Holm correction | **Exploratory only**: slicing data many times creates false wins by luck; segments cannot change the decision |

## 7. Decision rule (fixed before looking at results)

**Step 0, trust check:** if the sample ratio mismatch test gives p < 0.001, the split is suspicious; we **stop and investigate** before trusting any result. (Strict threshold because large samples flag even harmless tiny imbalances.)

**Then, based on 7-day retention (the primary metric):**

| Result | Decision |
|---|---|
| `gate_40` **significantly higher** (p < 0.05) **and** the guardrail is not significantly worse | ✅ **Ship** the gate at level 40 |
| `gate_40` significantly higher, **but** rounds played are significantly lower | ⚠️ **Don't ship automatically**: discuss the trade-off with the business (retention vs. play time and revenue) |
| `gate_40` **significantly lower** (p < 0.05) | ❌ **Don't ship**: keep the gate at level 30 |
| **No significant difference** | ❌ **Don't ship**: keep level 30 (the current game, and no evidence the change helps). Report the confidence interval so the business sees which effect sizes are ruled out |

- 1-day retention (secondary) and segments help **explain** the result; they **do not change** the decision.
- No peeking or changing these rules after seeing the results. Any analysis not listed here will be labelled **exploratory**.

## 8. Known limitations
- The experiment already ran before this plan was written. To limit bias, only control-group data was used to plan, and the plan is committed to Git before any comparison between groups.
- Retention is measured only at 1 and 7 days; long-term retention and revenue aren't in the data.
- Rounds played (`sum_gamerounds`) covers each player's first 14 days.
