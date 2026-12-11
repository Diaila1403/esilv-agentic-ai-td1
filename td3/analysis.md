# Analysis · Pair C (TD 3, Step 3)

Command: `python3 td3/B-decision/decide.py` (sections "Tipping points" and "95 % Wilson intervals"). Recommended configuration (Pair B): line 2, gpt-oss-120b + reference check. E = 200 USD, A = 2 USD.

## Tipping point

Set the two total costs equal and solve for the error cost E:

c_r + (w_r/20)·E + (a_r/20)·A = c_s + (w_s/20)·E + (a_s/20)·A ⇒ E* = (c_r − c_s + (a_r − a_s)/20·A) / ((w_s − w_r)/20)

| Comparison | Calculation | Tipping point | Reading |
|---|---|---|---|
| 2 + check (r) vs 1. gpt-oss-20b alone (s) | (0.00039241 − 0.00020923) / (2/20) | **E\* = 0.0018 USD** | as soon as a wrong customer figure costs more than 0.2 cent, 120b with check is cheaper than 20b alone |
| 2 + check vs 1 + check (20b with check: 0 wrong, 2 of 20 no answer) | same wrong count, so the tipping point is on A: (0.00039241 − 0.00020923) / (2/20) | **A\* = 0.0018 USD** | 20b + check wins only if an abstention costs less than 0.2 cent; at A = 2 USD it is 0.20 USD per question more expensive |
| 2 + check vs lines 3 to 6b | N/A | none | their call cost is N/A (no dated price for the exact model) |

The price difference between the models (0.00018 USD per question) is about 10,000 times smaller than one abstention (2 / 0.00018 ≈ 10,900) and 1,000,000 times smaller than one error (200 / 0.00018 ≈ 1,090,000) (review B, finding 1). The decision is driven by errors and abstentions, not by token prices.

## Uncertainty: 95 % interval (Wilson, z = 1.96, n = 20)

| Wrong of 20 | 95 % interval of the error rate |
|---|---|
| 0 | [0.000, 0.161] |
| 1 | [0.009, 0.236] |
| 2 | [0.028, 0.301] |
| 3 | [0.052, 0.360] |

Quick rule: 0 wrong out of n gives a true rate up to about 3/n = 0.15.

Cost at the upper bound, recommended configuration:

- gpt-oss-120b **without** check, error rate 0.161: 0.00039 + 0.161 × 200 = **32.23 USD per question**. Not acceptable for a customer.
- gpt-oss-120b **with** the reference check: a mismatch is not delivered, so the 16.1 % become abstentions: 0.00039 + 0.161 × 2 = **0.32 USD per question**.
- Next best, gpt-oss-20b + check, 2 of 20 mismatches, upper bound 0.301: 0.00021 + 0.301 × 2 = 0.60 USD per question.

**The recommendation holds** at the upper bound: the check turns the uncertainty on errors into a cost of abstentions, 100 times cheaper.

## Limits

- The 20 questions are neither independent nor drawn from real traffic: they come from 8 families of one schema (period, product list, age), several share the same trap (completed age on a reference date).
- The reference values exist only on this bench; the reference check exists only for questions of our 8 families.
- The 20 lines of the day model are **replayed** (25/09/2026), not called today; its cost is N/A (no endpoint serves the model).
- One run at temperature 0, TD 1 calls of 21/10/2026: 20 questions give no general error rate, no permanent ranking and no guaranteed error bound for a quorum (C09: cohere and qwen agree on a wrong 0).
- Prices: Groq Developer prices of 02/12/2026; north-mini-code, dots-3 and the day model have no paid route for the exact model, so every line that uses them is N/A with its coverage.
- E and A are stated assumptions, not measured costs.
