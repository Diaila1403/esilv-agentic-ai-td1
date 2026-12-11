# Review B · Pair B recomputes Pair C's tipping point

- **Reviewers:** Arthur GAUCHÉ, Simeon SIMEONOV (Pair B). **Reviewed:** [`analysis.md`](analysis.md).
- **Inputs:** cost per question read in [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv), column `api_equivalent_usd_ex_tax` ÷ 20: gpt-oss-120b 0.0078482 / 20 = 0.00039241 USD; gpt-oss-20b 0.00418466 / 20 = 0.00020923 USD.

## What was recomputed by hand

| Figure | Calculation | Ours | Pair C |
|---|---|---|---|
| Tipping point E\*, 120b + check vs 20b alone | (0.00039241 − 0.00020923) / (2/20) = 0.00018318 / 0.1 | 0.0018318 USD | 0.0018 USD · **agrees** |
| Tipping point A\*, 120b + check vs 20b + check | same difference, divided by 2/20 abstentions | 0.0018318 USD | 0.0018 USD · **agrees** |
| Wilson upper bound, 0 of 20, z = 1.96 | centre = (0 + 1.96²/40) / (1 + 1.96²/20) = 0.096040 / 1.192080 = 0.080565; half-width = 1.96 × √(1.96²/1600) / 1.192080 = 0.080565 | 0.1611 | 0.161 · **agrees** |
| Wilson interval, 2 of 20 | p = 0.1: centre 0.16446, half-width 0.13658 | [0.028, 0.301] | [0.028, 0.301] · **agrees** |
| Cost at the upper bound, with check | 0.00039241 + 0.1611 × 2 | 0.3227 USD | 0.32 USD · **agrees** |
| Cost at the upper bound, without check | 0.00039241 + 0.1611 × 200 | 32.23 USD | 32.23 USD · **agrees** |

## What was found

1. **Two orders of magnitude are wrong.** `analysis.md` said the price difference between the models (0.00018 USD per question) is "about 1,000 times smaller than one abstention and 100,000 times smaller than one error". Recomputed: 2 / 0.00018318 = **10,918**, and 200 / 0.00018318 = **1,091,840**. So the price difference is about 10,000 times smaller than one abstention and 1,000,000 times smaller than one error. The conclusion (the decision is driven by errors and abstentions, not by token prices) is unchanged, and stronger.

## What was fixed

- Finding 1: the sentence in `analysis.md`, "Tipping point", now reads "about 10,000 times smaller than one abstention (2 / 0.00018 ≈ 10,900) and 1,000,000 times smaller than one error (200 / 0.00018 ≈ 1,090,000)".
