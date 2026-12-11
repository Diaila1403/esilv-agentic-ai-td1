# Pair B · decision (and computation for Pair C and Step 5)

`decide.py` reads the traces, the prices of the day and the TD 2 rule, and prints: the six-line recheck, the decision table, the tipping points, the Wilson intervals, the modified case table and decision.

```bash
python3 td3/B-decision/decide.py
python3 td3/B-decision/decide.py --call C05 openai/gpt-oss-20b   # hand calculation of one call
```

Outputs: `configuration-recheck.csv` (independent recheck of Pair A's table, plus line 6b: TD 2 routing for the customer use), `outcomes.csv` (per question, per configuration, day and modified case), `../modified-case-table.csv`.

Write-ups: [`../decision.md`](../decision.md), [`../analysis.md`](../analysis.md), [`../modified-case.md`](../modified-case.md).
