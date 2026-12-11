# TD 3 · 11 December 2026 · Quantifying and deciding

Sub-group **DIA5-G3** (DIA5) · assignment: [TD 3](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html) (Beta) · session report: [`reports/td3.md`](../reports/td3.md) · hand-in: Sunday 13 December 2026, 23:59

Same layout as [`td2/`](../td2/README.md): one folder per pair. The graded files of the assignment are at the root of `td3/`.

## Rebuild everything from the repository root (no network call)

```bash
python3 td3/A-costs/calculate-costs.py        # Pair A: configuration table at the day's prices
python3 td3/B-decision/decide.py              # recheck, decision, tipping point, interval, modified case
```

## Where each file is

| File | Content |
|---|---|
| [`day-prices.csv`](day-prices.csv) | prices of the day, USD per million tokens, 02/12/2026 |
| [`traces-day-model.csv`](traces-day-model.csv), [`.jsonl`](traces-day-model.jsonl) | 20 replayed lines of `inclusionai/ling-3.0-flash-sante:free` |
| [`modified-case-en.md`](modified-case-en.md) | the fact of the modified case |
| [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv) | **the six-line configuration table** (Step 1, Pair A) |
| [`decision.md`](decision.md) | use case, E, A, outcomes, recommendation (Step 2, Pair B) |
| [`analysis.md`](analysis.md) | tipping point, 95 % interval, limits (Step 3, Pair C) |
| [`review-A.md`](review-A.md), [`review-B.md`](review-B.md), [`review-C.md`](review-C.md) | cross-reviews (Step 4) |
| [`modified-case.md`](modified-case.md), [`modified-case-table.csv`](modified-case-table.csv) | modified case (Step 5) |
| [`slide3-sources.md`](slide3-sources.md) | evidence of every figure of slide 3 (Step 6) |
| [`B-decision/`](B-decision/README.md) | the computation script and its outputs |

## Hand calculation of one call

Question C05, model `openai/gpt-oss-20b`, cell `groq:openai/gpt-oss-20b:C05` of `td1/traces-td1.csv`: 638 input tokens, 143 output tokens (reasoning already included). Price `day-prices.csv` line 3: 0.17 USD input, 0.36 USD output per million (02/12/2026).
(638 × 0.17 + 143 × 0.36) / 1,000,000 = (108.46 + 51.48) / 1,000,000 = **0.00015994 USD excl. tax**. Printed by `python3 td3/B-decision/decide.py --call C05 openai/gpt-oss-20b`.

Inputs already in the repository: the TD 1 traces and references in [`td1/`](../td1/README.md); the routing rule, the portfolio routes and their prices in [`td2/C-routing/routing-config.json`](../td2/C-routing/routing-config.json); the vote decisions in [`td2/A-quorum/comparaison-votes.csv`](../td2/A-quorum/comparaison-votes.csv).

Expected (assessment C1 to C3): the configuration table with real spend and API equivalent in two separate columns, dated and sourced prices; the named use case, the cost of an error and the recommended configuration; the three slides, the third one on the limits.
