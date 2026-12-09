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

## 3. Secondary metric
*To be decided.*

## 4. Guardrail metric
*To be decided.*

## 5. Statistical settings and decision rule
*To be decided.*
