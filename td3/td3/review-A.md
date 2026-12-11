# Review A · Pair A recomputes one decision of Pair B

- **Reviewers:** Diaila DIALLO, Meriam BOUMEDIENE (Pair A). **Reviewed:** [`decision.md`](decision.md).
- **To recompute by hand, without the script:** the total cost per question of the recommended line (gpt-oss-120b + reference check) and of gpt-oss-20b alone, from the table and E = 200, A = 2.
  - 120b + check: 0.0078482 / 20 + 0/20 × 200 + 0/20 × 2 = … (Pair B: 0.00039241)
  - 20b alone: 0.00418466 / 20 + 2/20 × 200 + 0/20 × 2 = … (Pair B: 20.0002)
  - Re-read in `B-decision/outcomes.csv` that the two 20b mismatches (C02, C11) become no answers with the check.
- **What was found:** … (a checklist with no finding is not a review)
- **What was fixed:** …
