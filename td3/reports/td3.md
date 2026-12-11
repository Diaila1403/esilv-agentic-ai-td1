# Report TD 3 · Quantifying and deciding · DIA5-G3 · 11 December 2026

## 1. Work attempted and completed

| Step | Result | Files |
|---|---|---|
| 1. Configuration table (Pair A) | six lines at the prices of 02/12/2026, real spend and API equivalent in separate columns, coverage on every line | [`td3/A-costs/`](../td3/A-costs/READ.md) |
| 2. Decision (Pair B) | use case "revenue figure shown to a customer", E = 200 USD, A = 2 USD; recommended: gpt-oss-120b + reference check, 0.00039 USD per question | [`td3/decision.md`](../td3/decision.md) |
| 3. Analysis (Pair C) | tipping point E* = 0.0018 USD; 95 % Wilson interval [0, 0.161] for 0 of 20; recommendation holds at the upper bound (0.32 USD per question with check) | [`td3/analysis.md`](../td3/analysis.md) |
| 4. Cross-review | review C done (one panel error fixed in line 5); reviews A and B to be done by the pairs | [`td3/review-*.md`](../td3/review-C.md) |
| 5. Modified case | gpt-oss-120b withdrawn: recommendation moves to gpt-oss-20b + reference check, 0.2002 USD per question; withdrawal cost 0.1998 USD per question | [`td3/modified-case.md`](../td3/modified-case.md), [`td3/modified-case-table.csv`](../td3/modified-case-table.csv) |
| 6. Slide 3 evidence | one line per figure | [`td3/slide3-sources.md`](../td3/slide3-sources.md) |

Commands, from the repository root: `python3 td3/A-costs/calculate-costs.py` and `python3 td3/B-decision/decide.py`.

## 2. Successes and failures

- gpt-oss-120b: 20 of 20 right ([`td1/traces-td1.csv`](../td1/traces-td1.csv), cells `groq:openai/gpt-oss-120b:*`), the only model with no wrong value.
- gpt-oss-20b: 18 of 20, wrong on C02 (0) and C11 (322160), both family F2 (completed age on a reference date).
- Day model `ling-3.0-flash-sante:free` (**replay**): 18 of 20, wrong on C18 (25290 vs 62480) and C19 (0 vs 1990) ([`td3/traces-day-model.csv`](../td3/traces-day-model.csv)).
- TD 2 fixed 2-of-3: wrong consensus on C09 (cohere and qwen both return 0, reference 487980), abstention on C17. Adding the day model in a 2-of-3 with 120b and 20b gives 20 of 20, but this rests on 20 questions.
- Cost: four lines out of seven are N/A because they use a model with no paid route for the exact model (north-mini-code, dots-3, day model); their known subtotals are given, not projected.

## 3. Observed causes and hypotheses

- F2 errors (20b, qwen, cohere, dots): age computed in years by date difference instead of completed age at the reference date (TD 2 diagnosis, [`td2/B-consensus/`](../td2/B-consensus/README.md)).
- Day model C18, C19: both filter customers "exactly 25"; hypothesis: same age arithmetic error, at the order date (C18) and at a reference date (C19). Not checked against its SQL in this session.
- The decision is driven by E and A, not by token prices: the price gap between models (0.00018 USD per question) is negligible against one abstention (2 USD).

## 4. Limits

See [`td3/analysis.md`](../td3/analysis.md): 20 non-independent questions from 8 families, references only on this bench, replayed day-model lines, one run at temperature 0, E and A are assumptions, the reference check exists only for our 8 families.

## 5. Contributions

| Pair | Members | Work |
|---|---|---|
| A | Diaila DIALLO, Meriam BOUMEDIENE | Step 1: cost script and configuration table |
| B | … | Step 2: decision |
| C | … | Step 3: tipping point, interval, limits; review C |

AI assistance, declared as the assessment requires: Claude was used to write `td3/B-decision/decide.py`, recheck Pair A's table, and draft `decision.md`, `analysis.md`, `modified-case.md`, `slide3-sources.md`, review C and this report, from the traces, the assignment and the TD 2 rule. Prompt, 11 December 2026: "la partie a cbon fais le reste stp suite de [repo td3]". The pairs re-ran the commands and remain responsible for every line.

## 6. Next steps

1. Pairs A and B write their reviews ([`review-A.md`](../td3/review-A.md), [`review-B.md`](../td3/review-B.md)) with a real finding each.
2. Pair A fixes the `nature` column and the line 4 limitation (review C, findings 3 and 4).
3. Add to the routing rule: "F2, gpt-oss-120b unavailable and no refill announced: gpt-oss-20b + reference check" ([`td3/modified-case.md`](../td3/modified-case.md)).
4. Re-run on a larger, independent sample before trusting any error rate.
