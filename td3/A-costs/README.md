# Pair A – Cost and Usage Analysis

**Members:** Diaila DIALLO and Meriam BOUMEDIENE

## Objective

Compare six configurations in terms of accuracy, token consumption, number of attempts, actual spend and API-equivalent cost.

## Methodology

We used the TD1 traces, the TD2 voting and routing configurations, and the new model traces provided on 11 December 2026.

All recorded attempts are included in the cost calculation. The API-equivalent costs are calculated using the updated prices in `day-prices.csv`.

Actual spend and API-equivalent costs are reported separately. When a price or a required token counter is unavailable, the complete API-equivalent cost remains N/A.

## Results

| Configuration | Correct | Incorrect | Abstentions | API-equivalent cost (USD) |
|---|---:|---:|---:|---:|
| GPT-OSS-20B | 18 | 2 | 0 | 0.00418466 |
| GPT-OSS-120B | 20 | 0 | 0 | 0.00784820 |
| Day model (Ling) | 18 | 2 | 0 | N/A |
| TD2 fixed 2-of-3 | 18 | 1 | 1 | N/A |
| New 2-of-3 (120B, 20B, day model) | 20 | 0 | 0 | N/A |
| TD2 dashboard routing | 20 | 0 | 0 | N/A |

## Limitations

- The comparison is based on only 20 questions.
- Some models have no documented equivalent paid route.
- Replay traces do not represent new API consumption.
- The routing fallback behaviour and actual spend evidence require further verification.

## Deliverables

- `calculate-costs.py`: configuration evaluation and cost calculation.
- `configuration-comparison-en.csv`: detailed initial comparison.

These results represent the initial scenario, before the withdrawal of GPT-OSS-120B.
