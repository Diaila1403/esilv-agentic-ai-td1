# TD 2 · Pair B · Step 2: the wrong consensus

**Members:** Simeon SIMEONOV, Arthur GAUCHÉ, Imane BOUNA MOCTAR · **Session:** 18 November 2026 · **Pack:** 2026-11-18-students-5
**Report section:** [`reports/td2.md`, Step 2](../../reports/td2.md#step-2--the-wrong-consensus-pair-b) · **Reviews received:** [`review-1.md`](review-1.md) by Pair A, [`review-2.md`](review-2.md) by Pair C

> The analysis was written in the report on 18 November 2026 (commit `04c8f06`). The evidence files in this folder were added on 11 December 2026 to apply the changes requested by both reviews. The figures are unchanged.

## The case

| | |
|---|---|
| Question | **C09**: total revenue excluding VAT, in euro cents, of the customers who are exactly 25 years old on the reference date 2026-09-26 (all their orders) |
| Nature | **real**: our own TD 1 batch (`td1/traces-td1.csv`, 21 October 2026, one attempt per model), not synthetic and not DEMO-SQL-C11 |
| Models that agree on the wrong value | `openrouter:cohere/north-mini-code:free` and `groq:qwen/qwen3.8-27b` |
| Shared wrong value | **0** |
| Independent reference | **487980** cents (`td1/reference-td1.csv`) |
| Other models | gpt-oss-120b 487980 and gpt-oss-20b 487980 (correct); dots-3-note-preview 47900 (wrong, alone) |

Why C09: it is one of three shared wrong values in the batch (C08: 0, C09: 0, C10: 119410), and the only one that wins the fixed panel. In C08 and C10 the second model is Dots, which is not in the fixed panel.

## Panel, threshold and quorum result (Pair A's `vote_k_sur_n`)

| Panel | n | k | Votes | Result |
|---|---:|---:|---|---|
| Fixed panel of `atelier-vote.py`: gpt-oss-120b, north-mini-code, qwen3.8-27b | 3 | 2 | 0: 2 (north-mini-code, qwen) · 487980: 1 | **consensus 0, wrong** (`matches_reference: false`) |
| All five TD 1 models | 5 | 3 | 487980: 2 · 0: 2 · 47900: 1 | **abstention** (largest count 2) |

The agreement (two models return 0) is not the same as the quorum result: the same 0 wins 2-of-3 and is blocked by 3-of-5. The 3-of-5 quorum has a price: it also abstains on C02, where 2-of-3 is right (Pair A, [`comparaison-votes.csv`](../A-quorum/comparaison-votes.csv)). The two correct votes come from gpt-oss-120b and gpt-oss-20b, which belong to the same family, so they are not fully independent.

## The cause in the SQL

The complete queries, copied **verbatim** from the traces (comments included) with the faulty clause marked, are in [`queries-c09.sql`](queries-c09.sql).

- **north-mini-code (0).** `WHERE (CAST(SUBSTR(c.birth_date, 1, 4) AS INTEGER) - CASE … END) = 25`. The model's own comment says "Compute age on 2026-09-26", but 2026 never appears. The left-hand side is the birth year minus 0 or 1. On this database it ranges from 1958 to 2006, never 25, so no row passes.
- **qwen3.8-27b (0).** Two mistakes:
  1. The age is taken at the order date `o.date`, not at 2026-09-26.
  2. `date(c.birth_date, '+26 years')` keeps the month and day, so `m-d >= X AND m-d < X` is an empty interval. No customer is born on 29 February.
- **dots-3-note-preview (47900, not part of the agreement).** `2026-09-26 = birth_date + 25 years` is a window of one day instead of one year: only C003 (born 2001-09-26) is kept.

The two wrong 0 values have **different** causes: the agreement is an accident, not evidence of correct reasoning.

## Delta query

[`delta-c09.sql`](delta-c09.sql) evaluates, on each order line, the reference condition and the `WHERE` condition of each faulty query. It returns, per customer, the cents counted by the reference but missed by the faulty query, and the cents added by the faulty query but not counted by the reference. Output: [`outputs/delta-c09.csv`](outputs/delta-c09.csv).

| Faulty query | Customers that differ | Missed (cents) | Added (cents) | 487980 − missed + added |
|---|---|---:|---:|---:|
| north-mini-code | C001, C002, C003, C007, C008, C009 | 487980 | 0 | **0** |
| qwen3.8-27b | the same six | 487980 | 0 | **0** |
| dots-3-note-preview | C001, C002, C007, C008, C009 (C003 counted by both) | 440080 | 0 | **47900** |

Per customer: C001 (born 2001-09-25) 135000, C002 (2001-09-24) 25920, C003 (2001-09-26) 47900, C007 (2000-11-30) 118740, C008 (2001-05-15) 99090, C009 (2001-03-10) 61330, for a total of 487980. The window of the reference is ]2000-09-26 ; 2001-09-26]. C003 is 25 on the reference date and is counted. C005 (born 2000-09-26, 26 that day) and C004 (2000-09-25) are not counted.

## The independent check that detects it

- **The family's validated reference query** (completed age on a reference date, the convention of `reference-td1.csv`), run read-only and compared with the model's value. It catches all three wrong values. This is the check Pair C's rule requires on the F2 family for a customer figure or a payout ([`routing-rule-en.md`](../C-routing/routing-rule-en.md)).
- A plausibility rule such as "revenue 0 for an age group that has customers is suspicious" catches the two 0 values, but **not** Dots' 47900. That is why the rule keeps the reference check and not a sanity rule alone.
- A different panel or an escalation to a stronger model is a candidate check, not a guarantee.

## Files

| File | Content |
|---|---|
| [`queries-c09.sql`](queries-c09.sql) | The reference and the five model queries for C09, verbatim, faulty clauses annotated |
| [`delta-c09.sql`](delta-c09.sql) | The delta query (reference condition against each faulty condition, same order lines) |
| [`c09_evidence.py`](c09_evidence.py) | Replays everything and checks it (exit code 1 on any mismatch) |
| [`outputs/values-c09.csv`](outputs/values-c09.csv) | Each query executed, against the value stored in the trace |
| [`outputs/delta-c09.csv`](outputs/delta-c09.csv) | Output of the delta query |
| [`outputs/vote-c09.json`](outputs/vote-c09.json) | Decisions of `vote_k_sur_n` for the fixed 2-of-3 panel and the 3-of-5 quorum |
| [`../../data/boutique.sqlite`](../../data/boutique.sqlite) | Kit database, byte-identical, SHA-256 `0077e235adc2ca647b484e3083c98a6d7cae3ef3655ce366a299caf13398fec2` |

## Replay (from the repository root, Python 3 standard library, no key, no network)

```bash
python3 td2/B-consensus/c09_evidence.py                                     # every check, writes outputs/
python3 td2/A-quorum/atelier-vote.py --traces td1/traces-td1.csv --case C09 # the fixed panel keeps 0 (Pair A's driver)
sqlite3 -readonly data/boutique.sqlite < td2/B-consensus/delta-c09.sql      # the delta alone, if the sqlite3 CLI is installed
```

`c09_evidence.py` checks the SHA-256 of the database. It checks that each query in `queries-c09.sql` is identical to the one stored in the traces, runs the queries and compares their values, then checks reference − missed + added = faulty value. Finally it runs the votes. It ends with `all checks passed` (checked on 11 December 2026).

## Limits

- One batch of 20 questions and one run at temperature 0: this is a hypothesis about this batch, not a general error rate or a guarantee on the quorum.
- The shared wrong values of C08 and C10 involve Dots, which is not in the fixed panel, so they do not test it.

## Contribution and AI assistance

Pair B: Simeon SIMEONOV, Arthur GAUCHÉ, Imane BOUNA MOCTAR. Claude Code was used on 11 December 2026 to write `c09_evidence.py`, the files of this folder and Pair B's reviews, from the traces, the reviews received and the assignment. Prompts as used: "peut tu verifie que tout nos rendus sont correctes du td2 tout est remplis, tous les documents sont déposés et tout est coherent"; "corrige td2/B-consensus/, ecris les deux reviews manquantes et pour le point 3 est-ce que c'est grave ne pas avoir appliqués les changements". Pair B re-ran the commands above and is responsible for every line.
