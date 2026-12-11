# Sources of the figures on slide 3

One line per figure. Links are repository paths; long trace files are cited by `cell_id`. Every computed figure is printed by `python3 td3/B-decision/decide.py` from the repository root.

| Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|
| Use case: revenue figure shown to a customer | [`td3/decision.md`](decision.md), "Use case"; [`td2/C-routing/routing-config.json`](../td2/C-routing/routing-config.json), `uses.customer` | — |
| Cost of an error E = 200 USD | [`td3/decision.md`](decision.md), "Use case" (stated assumption, TD 3 assignment order of magnitude) | — |
| Cost of an abstention A = 2 USD | [`td3/decision.md`](decision.md), "Use case" (stated assumption) | — |
| Recommended configuration: gpt-oss-120b + reference check | [`td3/decision.md`](decision.md), "Recommendation"; `decide.py` prints "Recommended (day)" | line 2 of [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv) |
| gpt-oss-120b: 20 of 20 right, 0 wrong | [`td1/traces-td1.csv`](../td1/traces-td1.csv), cells `groq:openai/gpt-oss-120b:C01` to `:C20`, column `verdict` | `value` vs `reference` |
| Calls cost, column 1 (API equivalent): 0.00784820 USD for 20 questions = 0.00039241 USD / question | [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv) line 3, `api_equivalent_usd_ex_tax`; `python3 td3/A-costs/calculate-costs.py` | tokens of cells `groq:openai/gpt-oss-120b:C01`–`C20` in [`td1/traces-td1.csv`](../td1/traces-td1.csv): 12,814 in, 5,098 out; price [`td3/day-prices.csv`](day-prices.csv) line 2 (0.33 / 0.71 USD per million, 02/12/2026) |
| Calls cost, column 2 (real spend): 0 USD | [`A-costs/configuration-comparison-en.csv`](A-costs/configuration-comparison-en.csv) line 3, `actual_spend_usd_ex_tax` | `cost_native` of the same 20 cells (Groq free plan) |
| Total per question = 0.00039 USD | `decide.py`, table "Decision, day table", row "2 + reference check" | 0.00039241 + 0/20 × 200 + 0/20 × 2 |
| Tipping point E* = 0.0018 USD | [`td3/analysis.md`](analysis.md), "Tipping point"; `decide.py` "Tipping points" | (0.00039241 − 0.00020923) / (2/20); 0.00020923 = line 2 of the table ÷ 20 (gpt-oss-20b, price line 3 of `day-prices.csv`) |
| 95 % interval of the error rate, 0 of 20: [0.000, 0.161] | [`td3/analysis.md`](analysis.md), "Uncertainty"; `decide.py` "95 % Wilson intervals" | Wilson, z = 1.96, n = 20, 0 wrong |
| Cost at the upper bound: 32.23 USD / question without check, 0.32 with check | `decide.py`, lines "120B alone, no check" and "120B + reference check" | 0.00039 + 0.161 × 200; 0.00039 + 0.161 × 2 |
| Modified case: withdrawal cost 0.1998 USD / question | [`td3/modified-case.md`](modified-case.md); `decide.py` "Withdrawal cost per question" | 0.200209 (20b + check, 2 of 20 no answer) − 0.000392 |
| What the work does not cover | [`td3/analysis.md`](analysis.md), "Limits" | — |

Three links followed before the commit by: **Arthur GAUCHÉ and Simeon SIMEONOV** (Pair B), 11/12/2026.

1. `td1/traces-td1.csv`, cells `groq:openai/gpt-oss-120b:C01` to `:C20`: 20 lines, all `verdict` = `correct`; 12,814 input and 5,098 output tokens. **Matches** "gpt-oss-120b: 20 of 20 right, 0 wrong".
2. `td3/day-prices.csv` line 2: gpt-oss-120b, Groq Developer, 0.33 / 0.71 USD per million, 2026-12-02, source https://console.groq.com/docs/models. Then (12,814 × 0.33 + 5,098 × 0.71) / 1,000,000 = 0.0078482 USD, equal to `A-costs/configuration-comparison-en.csv` line 3, `api_equivalent_usd_ex_tax`. **Matches** "Calls cost, column 1".
3. `td3/analysis.md`, "Uncertainty": Wilson upper bound for 0 of 20 recomputed = 0.1611; 0.00039241 + 0.1611 × 2 = 0.32 USD and 0.00039241 + 0.1611 × 200 = 32.23 USD. **Matches** "95 % interval" and "Cost at the upper bound".

Note on "Calls cost, column 2 (real spend): 0 USD": the `cost_native` field of the 20 cells is **empty**, not 0. The 0 comes from the free route (Groq free plan, no paid call), not from a counter in the traces.
