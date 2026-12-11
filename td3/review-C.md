# Review C · Pair C recomputes one cost line of Pair A

- **Reviewers:** Lina ZAAG, Jean VASSEUR, Imane BOUNA MOCTAR (Pair C). **Reviewed:** Pair A, [`A-costs/calculate-costs.py`](A-costs/calculate-costs.py) and [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv).
- **What was recomputed:** the six lines with an independent script, [`B-decision/decide.py`](B-decision/decide.py) (own trace reader, own vote, own routing), output [`B-decision/configuration-recheck.csv`](B-decision/configuration-recheck.csv); line 2 by hand.

## Line 2 by hand (gpt-oss-120b alone)

20 cells `groq:openai/gpt-oss-120b:C01`–`C20` of `td1/traces-td1.csv`, all HTTP 200, attempt 1: 12,814 input tokens, 5,098 output tokens (`tokens_reasoning` ≤ `tokens_completion` on all 40 gpt-oss calls, so reasoning is already inside the completion count and is not added). Price `td3/day-prices.csv` line 2, 0.33 / 0.71 USD per million: (12,814 × 0.33 + 5,098 × 0.71) / 1,000,000 = (4,228.62 + 3,619.58) / 1,000,000 = **0.00784820 USD**. Pair A: 0.0078482. **Agrees.**

## Findings

1. **Line 5 used the wrong panel (fixed).** The assignment defines the 2-of-3 of the day as gpt-oss-120b + gpt-oss-20b + day model. `calculate-costs.py` used gpt-oss-120b + day model + qwen. Result before: 19 right, 0 wrong, 1 no answer, 64 attempts, 6 access failures. After `evaluate("New 2-of-3", [M120, M20, LING], 2)`: **20 right, 0 wrong, 0 no answer, 60 attempts, 0 access failures, 60 known, 40 costed, known subtotal 0.01203286 USD**, identical to the recheck.
2. **After the fix, all six lines agree** with the independent recheck on right / wrong / no answer, access failures, attempts, known usage, costed attempts, tokens, known subtotal and API equivalent.
3. **Column `nature` (fixed):** every line said `replay`. The TD 1 lines are real calls of 21/10/2026; only the day model is replayed. Lines 1, 2, 4, 6 should read `real`, line 3 `replay`, line 5 `real + replay`.
4. **Line 4 `limitations` (fixed):** it listed qwen3.8-27b as missing a price. qwen has a dated price (line 4 of `day-prices.csv`); its 6 HTTP 429 calls are refused calls with cost 0, not unknown usage. Only north-mini-code lacks a price (coverage 38/56 is right).

## Fixed
- Finding 1: one line changed in `calculate-costs.py`, CSV regenerated (commit "TD3: fix panel of the 2-of-3 of the day").
- Finding 3, fixed by Pair A: `calculate-costs.py` now derives `nature` from the calls of each line (`replay` for the day-model lines, `real` for the TD 1 lines). Regenerated table: lines 1, 2, 4, 6 `real`, line 3 `replay`, line 5 `real + replay`, identical to the recheck.
- Finding 4, fixed by Pair A: `limitations` now lists only the models whose calls have token counts but no dated price; a refused call with no tokens is no longer reported as a missing price. Line 4 now reads "missing prices: cohere/north-mini-code:free", identical to the recheck.
- After both fixes, `python3 td3/A-costs/calculate-costs.py` changes only the `nature` and `limitations` columns: right / wrong / no answer, attempts, coverage and costs are unchanged.
- `A-costs/README.md` (then named `READ.md`) updated: line "New 2-of-3" now reads 20 / 0 / 0 (it still showed 19 / 0 / 1 from before finding 1).
