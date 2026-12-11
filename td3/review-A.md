# Review A · Pair A recomputes one decision of Pair B

- **Reviewers:** Diaila DIALLO, Meriam BOUMEDIENE (Pair A). **Reviewed:** [`decision.md`](decision.md).
- **What was recomputed by hand, without the script:** the total cost per question of the recommended line (gpt-oss-120b + reference check), of gpt-oss-20b alone and of gpt-oss-20b + check, from our table [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv) and E = 200 USD, A = 2 USD.

| Configuration | Calculation | Ours | Pair B |
|---|---|---|---|
| 2 + reference check | 0.0078482 / 20 + 0/20 × 200 + 0/20 × 2 | 0.00039241 | 0.00039241 · **agrees** |
| 1. gpt-oss-20b alone | 0.00418466 / 20 + 2/20 × 200 + 0/20 × 2 = 0.000209233 + 20 | 20.000209 | 20.0002 · **agrees** |
| 1 + reference check | 0.00418466 / 20 + 0/20 × 200 + 2/20 × 2 = 0.000209233 + 0.2 | 0.200209 | 0.2002 · **agrees** |
| Scale, 48,000 requests | 48,000 × 0.00039241 | 18.84 USD | 18.84 USD · **agrees** |

- **Outcomes re-read** in [`B-decision/outcomes.csv`](B-decision/outcomes.csv): gpt-oss-20b is wrong on C02 (0 vs 590320) and C11 (322160 vs 446690); in "1 + reference check" both lines are `none`, note "reference check: mismatch, not delivered". With gpt-oss-120b + check, C02 and C11 are `right`. **Agrees.**

## What was found

1. **The justification of the recommendation is wrong, not the figure.** `decision.md` said line 2 + check is "the only configuration that meets the customer constraint (deterministic check) **and** has a complete cost (coverage 20/20)". Line "1 + reference check" also has the reference check and a complete cost (coverage 20/20). Line 2 + check wins because it is the **cheapest** of the two (0.00039 vs 0.2002 USD per question), not because it is the only one. The recommendation does not change.

## What was fixed

- Finding 1: the sentence in `decision.md`, "Recommendation", now reads "Of the two configurations that meet the customer constraint (deterministic check) and have a complete cost (coverage 20/20), lines 2 + check and 1 + check, it is the cheapest: 0.00039 vs 0.2002 USD per question."
