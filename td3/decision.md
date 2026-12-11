# Decision · Pair B (TD 3, Step 2)

Every figure is printed by `python3 td3/B-decision/decide.py` (no network call) and read from the configuration table [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv), rechecked line by line in [`B-decision/configuration-recheck.csv`](B-decision/configuration-recheck.csv). Per-question outcomes: [`B-decision/outcomes.csv`](B-decision/outcomes.csv). Frequencies are written "x of 20".

## Use case

**Revenue figure shown to a customer** (TD 2 use `customer`, [`routing-config.json`](../td2/C-routing/routing-config.json)): the figure leaves the company and the company is bound by what it displays (Lecture 2, Air Canada case). A quorum or a deterministic check is required.

| Parameter | Value | Where it comes from |
|---|---|---|
| Cost of an error, E | **200 USD** per wrong figure delivered | Order of magnitude used in the TD 3 assignment (Step 2) and accepted by the sub-group: a wrong figure sent to a customer triggers a correction, an apology and a commercial gesture. Assumption, not a measurement. |
| Cost of an abstention, A | **2 USD** per question left without an answer | Same source: the question goes to an analyst who runs the validated query by hand (a few minutes). Assumption. |
| Check | `reference`: the validated query of the family, run read-only by the local route `script#script` (portfolio G5, 0 USD); the value is delivered only if equal | TD 2 rule, checks section |

## Outcomes and decision at the day's prices (02/12/2026)

total cost per question = calls cost per question + (wrong / 20) × E + (no answer / 20) × A

| Configuration | Right | Wrong | No answer | Calls / question (USD) | Error part | Abstention part | Total / question (USD) |
|---|---|---|---|---|---|---|---|
| 1. gpt-oss-20b alone | 18 of 20 | 2 of 20 | 0 of 20 | 0.0002092 | 20.00 | 0.00 | 20.0002 |
| 2. gpt-oss-120b alone | 20 of 20 | 0 of 20 | 0 of 20 | 0.0003924 | 0.00 | 0.00 | 0.0004 |
| 3. day model alone (replay) | 18 of 20 | 2 of 20 | 0 of 20 | N/A (known 0, coverage 0/20) | 20.00 | 0.00 | N/A |
| 4. TD 2 fixed 2-of-3 | 18 of 20 | 1 of 20 | 1 of 20 | N/A (known 0.0013320, coverage 38/56) | 10.00 | 0.10 | N/A |
| 5. 2-of-3 of the day | 20 of 20 | 0 of 20 | 0 of 20 | N/A (known 0.0006016, coverage 40/60) | 0.00 | 0.00 | N/A |
| 6. TD 2 routing, dashboard | 20 of 20 | 0 of 20 | 0 of 20 | N/A (known 0.0002187, coverage 10/20) | 0.00 | 0.00 | N/A |
| 6b. TD 2 routing, customer | 20 of 20 | 0 of 20 | 0 of 20 | N/A (known 0.0006943, coverage 29/39) | 0.00 | 0.00 | N/A |
| 1 + reference check | 18 of 20 | 0 of 20 | 2 of 20 | 0.0002092 | 0.00 | 0.20 | 0.2002 |
| **2 + reference check** | **20 of 20** | **0 of 20** | **0 of 20** | **0.0003924** | 0.00 | 0.00 | **0.0004** |

How the outcomes are counted: single model, right = the last attempt equals the reference, wrong = another value, no answer = no value. Quorum: `vote_k_sur_n`, a member with no value stays in n and does not vote, the vote never reads the reference. With the reference check, a mismatching value is not delivered and becomes a no answer. Line 6b is our TD 2 rule applied to the customer use: F1 and F3 go to the 2-of-3 panel P1 (dots, 20b, qwen); F2b to gpt-oss-20b, F2 and its combinations to gpt-oss-120b, both with the reference check.

Lines 3, 4, 5, 6 and 6b have no total: they call a model with no dated paid price for the exact model (day model, north-mini-code, dots-3). Their error and abstention parts are given; their known subtotal is not projected.

## Recommendation

**Line 2, `openai/gpt-oss-120b`, with the reference check** (validated query of the family, deterministic, 0 USD).

- 20 of 20 right, 0 wrong, 0 without answer; calls 0.00784820 USD for 20 questions, **0.00039241 USD per question**, total 0.00039 USD per question.
- Of the two configurations that meet the customer constraint (deterministic check) **and** have a complete cost (coverage 20/20), lines 2 + check and 1 + check, it is the cheapest: 0.00039 vs 0.2002 USD per question (review A, finding 1).
- Without the check, line 2 alone is not acceptable for a customer: 0 of 20 wrong does not bound the error rate (up to 16.1 %, see [`analysis.md`](analysis.md)).
- Line 6b (our TD 2 rule) gives the same 20 of 20 but costs more in what is known (0.00069 USD per question, coverage 29/39) and its total is N/A because of dots-3.
- At scale (Cost method, 20 people × 10 requests × 20 days × 12 months = 48,000 requests): 48,000 × 0.00039241 = **18.84 USD per year** API equivalent. Real spend in TD 1: 0 (free plans, `cost_native` 0 or empty).

Limit of the check: it exists only for questions that belong to one of our eight families with a validated query. A question outside these families has no reference check; it then needs another deterministic check or a human review.
