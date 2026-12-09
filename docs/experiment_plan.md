# Experiment Plan: Moving the First Gate from Level 30 to Level 40

> **Status: DRAFT, being written before looking at the experiment's results.**
> Rule while drafting: no comparison between `gate_30` and `gate_40` is looked at until this plan is final and committed. Git commit timestamps record when each decision was made.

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

## 6. Statistical settings and decision rule
*To be decided.*
