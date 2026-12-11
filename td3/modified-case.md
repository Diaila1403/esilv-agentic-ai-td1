# Modified case of the day · `openai/gpt-oss-120b` withdrawn (TD 3, Step 5)

**The fact** ([`modified-case-en.md`](modified-case-en.md)): this morning, 11/12/2026, the provider withdrew `openai/gpt-oss-120b`. Every call is refused with HTTP 404 before any answer or token counter. No other route serves this exact model. Prices of the day and the other models are unchanged.

**How it is applied** (no network call, from our traces): `python3 td3/B-decision/decide.py`, section "Modified case". Each question sent to gpt-oss-120b is one refused call: it stays in `attempts`, goes into `access_failures`, has no tokens, costs 0 (proof: HTTP 404). Quorums keep n = 3, k = 2; gpt-oss-120b stays in n and does not vote. Routing: we keep the text of our TD 2 rule. For F2 and its combinations it says: defer only if a refill is announced (a withdrawal is not a refill), else `gpt-oss-120b#openrouter`, else abstain, never 20b, qwen, cohere or dots. The openrouter route serves the same withdrawn model, so it is refused too: **two refused calls, then abstention**.

## 1. New table

[`modified-case-table.csv`](modified-case-table.csv), same columns. The 15:30 table [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv) is unchanged. Checks done by the script: right + wrong + no answer = 20 on every line; refused calls are in `attempts` and `access_failures`, never in `known_usage_attempts`.

| Line | Right | Wrong | No answer | Attempts | Access failures | Known usage | Coverage | API equivalent (USD) | Known subtotal (USD) |
|---|---|---|---|---|---|---|---|---|---|
| 1. gpt-oss-20b alone | 18 | 2 | 0 | 20 | 0 | 20 | 20/20 | 0.00418466 | 0.00418466 |
| 2. gpt-oss-120b alone | 0 | 0 | 20 | 20 | 20 | 0 | 0/0 | 0 | 0 |
| 3. day model alone | 18 | 2 | 0 | 20 | 0 | 20 | 0/20 | N/A | 0 |
| 4. TD 2 fixed 2-of-3 | 11 | 1 | 8 | 64 | 28 | 36 | 18/36 | N/A | 0.01879200 |
| 5. 2-of-3 of the day | 16 | 0 | 4 | 60 | 20 | 40 | 20/40 | N/A | 0.00418466 |
| 6. TD 2 routing, dashboard | 12 | 0 | 8 | 28 | 16 | 12 | 2/12 | N/A | 0.00041543 |
| 6b. TD 2 routing, customer | 12 | 0 | 8 | 49 | 18 | 31 | 21/31 | N/A | 0.00992851 |

## 2. New decision

Same use case (revenue figure shown to a customer), E = 200 USD, A = 2 USD.

| Configuration | Right | Wrong | No answer | Calls / question (USD) | Error part | Abstention part | Total / question (USD) |
|---|---|---|---|---|---|---|---|
| 2 + reference check (first recommendation) | 0 of 20 | 0 of 20 | 20 of 20 | 0 | 0.00 | 2.00 | 2.0000 |
| 5. 2-of-3 of the day | 16 of 20 | 0 of 20 | 4 of 20 | N/A (known 0.0002092, coverage 20/40) | 0.00 | 0.40 | N/A |
| 6b. TD 2 routing, customer | 12 of 20 | 0 of 20 | 8 of 20 | N/A (known 0.0004964, coverage 21/31) | 0.00 | 0.80 | N/A |
| 1. gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | 0.0002092 | 20.00 | 0.00 | 20.0002 |
| **1 + reference check** | **18 of 20** | **0 of 20** | **2 of 20** | **0.0002092** | 0.00 | 0.20 | **0.2002** |

**Recommendation: line 1, `openai/gpt-oss-20b`, with the reference check.** 18 of 20 delivered, the two wrong values (C02 = 0, C11 = 322160, family F2) are stopped by the check and become no answers. It is the cheapest total that is fully costed (coverage 20/20) and it keeps the deterministic check required for a customer. Line 5 (quorum 20b + day model) is close on errors and abstentions (0.40 USD) but its cost is N/A and it abstains twice as often.

## 3. Difference

| Line | What changes, or why not |
|---|---|
| 1. gpt-oss-20b alone | Never calls gpt-oss-120b: **unchanged**. |
| 2. gpt-oss-120b alone | 20 attempts, all refused (20 access failures, 0 known usage), cost 0, coverage 0/0; 20 right → 0 right, 20 no answer. |
| 3. day model alone | Never calls gpt-oss-120b: **unchanged** (still N/A, coverage 0/20). |
| 4. TD 2 fixed 2-of-3 | 120b's 20 calls become refusals (access failures 8 → 28, known 56 → 36, coverage 38/56 → 18/36, known subtotal 0.02664 → 0.01879). Only cohere and qwen vote: right 18 → 11, wrong stays 1 (C09: both return 0, wrong consensus), no answer 1 → 8 (C01, C02, C08, C10, C15, C17, C19, C20). |
| 5. 2-of-3 of the day | 120b refused 20 times (known 60 → 40, coverage 40/60 → 20/40, known subtotal 0.01203 → 0.00418). 20b and the day model must agree: right 20 → 16, no answer 0 → 4 (C02, C11: 20b wrong; C18, C19: day model wrong). No wrong consensus. |
| 6. TD 2 routing, dashboard | The 8 level-3 questions (C02, C08, C09, C11, C15, C16, C17, C19) get 2 refused calls each (120b#groq, 120b#openrouter) then abstention: attempts 20 → 28, access failures 0 → 16, right 20 → 12, no answer 0 → 8. Level 1 and 2 questions unchanged. |
| 6b. TD 2 routing, customer | Same 8 questions abstain: attempts 41 → 49, access failures 2 → 18, coverage 29/39 → 21/31, right 20 → 12, no answer 0 → 8. |

**Does the recommendation change? Yes**: gpt-oss-120b + check (2.00 USD per question, 20 no answers) → gpt-oss-20b + check (0.20 USD per question).

**Withdrawal cost per question** = total of the new recommendation − total of the first = 0.200209 − 0.000392 = **0.1998 USD per question**, i.e. about 9,591 USD per year at 48,000 requests. Almost all of it is the cost of the 2 questions out of 20 that 20b cannot answer correctly.

**Lesson for our TD 2 rule**: "never fall back to 20b on F2" made sense without a check (20b is wrong on C02, C11). With the reference check, 20b is a safe fallback on F2: it would answer 6 of the 8 level-3 questions instead of abstaining on all 8. We propose to add "F2, 120b unavailable and no refill: gpt-oss-20b + reference check" to the rule (not applied here: the case asks to keep the rule's text).
