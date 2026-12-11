# Report TD 3 · Quantifying and deciding · DIA5-G3 · 11 December 2026

## 1. Work attempted and completed

| Step | Result | Files |
|---|---|---|
| 1. Configuration table (Pair A) | six lines at the prices of 02/12/2026, real spend and API equivalent in separate columns, coverage on every line | [`td3/A-costs/`](../td3/A-costs/README.md) |
| 2. Decision (Pair B) | use case "revenue figure shown to a customer", E = 200 USD, A = 2 USD; recommended: gpt-oss-120b + reference check, 0.00039 USD per question | [`td3/decision.md`](../td3/decision.md) |
| 3. Analysis (Pair C) | tipping point E* = 0.0018 USD; 95 % Wilson interval [0, 0.161] for 0 of 20; recommendation holds at the upper bound (0.32 USD per question with check) | [`td3/analysis.md`](../td3/analysis.md) |
| 4. Cross-review | three reviews, one real finding each at least, all fixed: A (wrong justification of the recommendation in `decision.md`), B (two orders of magnitude in `analysis.md`), C (wrong panel on line 5, `nature` column, line 4 limitation) | [`review-A.md`](../td3/review-A.md), [`review-B.md`](../td3/review-B.md), [`review-C.md`](../td3/review-C.md) |
| 5. Modified case | gpt-oss-120b withdrawn: recommendation moves to gpt-oss-20b + reference check, 0.2002 USD per question; withdrawal cost 0.1998 USD per question | [`td3/modified-case.md`](../td3/modified-case.md), [`td3/modified-case-table.csv`](../td3/modified-case-table.csv) |
| 6. Slide 3 evidence | one line per figure; three links followed by Arthur GAUCHÉ and Simeon SIMEONOV | [`td3/slide3-sources.md`](../td3/slide3-sources.md) |

Commands, from the repository root: `python3 td3/A-costs/calculate-costs.py` and `python3 td3/B-decision/decide.py`.

## 2. Successes and failures

- gpt-oss-120b: 20 of 20 right ([`td1/traces-td1.csv`](../td1/traces-td1.csv), cells `groq:openai/gpt-oss-120b:*`), the only model with no wrong value.
- gpt-oss-20b: 18 of 20, wrong on C02 (0) and C11 (322160), both family F2 (completed age on a reference date).
- Day model `ling-3.0-flash-sante:free` (**replay**): 18 of 20, wrong on C18 (25290 vs 62480) and C19 (0 vs 1990) ([`td3/traces-day-model.csv`](../td3/traces-day-model.csv)).
- TD 2 fixed 2-of-3: wrong consensus on C09 (cohere and qwen both return 0, reference 487980), abstention on C17. Adding the day model in a 2-of-3 with 120b and 20b gives 20 of 20, but this rests on 20 questions.
- Cost: five lines out of seven (3, 4, 5, 6, 6b) are N/A because they use a model with no paid route for the exact model (north-mini-code, dots-3, day model); their known subtotals are given, not projected.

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
| B | Arthur GAUCHÉ, Simeon SIMEONOV | Step 2: decision |
| C | Lina ZAAG, Jean VASSEUR, Imane BOUNA MOCTAR | Step 3: tipping point, interval, limits; review C |

AI assistance, declared as the assessment requires: Claude was used to write `td3/B-decision/decide.py`, recheck Pair A's table, and draft `decision.md`, `analysis.md`, `modified-case.md`, `slide3-sources.md`, review C and this report, from the traces, the assignment and the TD 2 rule. Prompt, 11 December 2026: "la partie a cbon fais le reste stp suite de [repo td3]". The pairs re-ran the commands and remain responsible for every line.

## 6. Next steps

Done since the session: reviews A and B written and their findings fixed; review C findings 3 and 4 fixed by Pair A (`nature` column, line 4 limitation, `A-costs/README.md` table); slide 3 links checked; files moved from `td3/td3/` to `td3/`. Final check: `coverage` column added to Pair A's table; `trace_file` now lists only the trace files a line reads; `actual_spend_evidence` now gives, per line, the answered calls with empty `cost_native` (Groq Free plan, dated source), those with `cost_native` = 0 (OpenRouter :free) and the refused calls; in the modified-case table, line 2 has its price date and its source (synthetic HTTP 404 calls); `A-costs/READ.md` renamed `README.md`. No count or cost changed.

1. Add to the TD 2 routing rule: "F2, gpt-oss-120b unavailable and no refill announced: gpt-oss-20b + reference check" ([`td3/modified-case.md`](../td3/modified-case.md)). With the check, 20b answers 6 of the 8 level-3 questions instead of abstaining on all 8.
2. Find a dated paid price for the exact models north-mini-code, dots-3 and ling-3.0-flash-sante, or replace them in the panels, so that lines 3 to 6b get a complete cost instead of N/A.
3. Measure E and A on the real use case (cost of a correction sent to a customer, analyst time per abstention) instead of stated assumptions, then recompute the tipping point.
4. Re-run on a larger, independent sample, drawn from real traffic and outside our 8 families, before trusting any error rate: with 0 of 20 wrong, the error rate can still be up to 16.1 %.
5. Write a deterministic check for questions outside the 8 families, which today have no reference check and need a human review.
