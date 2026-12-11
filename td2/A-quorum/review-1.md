# Review of Pair A (Step 1, k-of-n vote) by Pair B

**Reviewed:** commit `d9903f3` (`main`, 11 December 2026). Files: `skeleton-multi-llm-en.py` (`vote_k_sur_n`), `atelier-vote.py`, `comparaison-votes.py`, `comparaison-votes.csv`, `check_vote_contract.py`, [`README.md`](README.md) and Step 1 of [`reports/td2.md`](../../reports/td2.md#step-1--k-of-n-vote-pair-a). Pair A: Diaila DIALLO, Meriam BOUMEDIENE. **Reviewers:** Pair B (Simeon SIMEONOV, Arthur GAUCHÉ, Imane BOUNA MOCTAR). **Date:** 11 December 2026. This review was not written at the cross-review of 18 November; it is filed late and reviews the repository as it stands.

**Verdict:** the vote is correct, the twenty-question table is right and every command replays from a fresh clone. Our independent count agrees on all twenty questions. The Q1 level-2 evidence exists in the repository (`check_vote_contract.py`, the C01 and C02 traces), but the report does not show it yet: three of the four changes requested by Pair C are still open. We repeat them here, with one small addition.

## 1. What we re-ran

Python 3.13 on Windows (`py` launcher), no key, no network. `td1/traces-td1.csv` has SHA-256 `889c2dc1…7906d`, the TD 1 version.

| Command | Result |
|---|---|
| `python3 td2/A-quorum/atelier-vote.py` | The four synthetic examples: agreement gives 100 (2 votes), disagreement abstains (1), unavailable abstains (1), wrong consensus gives 0 (2 votes, reference 100). Same as the report table. |
| `atelier-vote.py --traces td1/traces-td1.csv --case` C01, C02, C09, C17 | C01 792800 (2 votes, north-mini-code HTTP 401 kept in n = 3); C02 590320 (2 votes, also with the HTTP 401); C09 **0** (2 votes: north-mini-code, qwen; `matches_reference: false`, reference 487980); C17 abstains (largest count 1) |
| `python3 td2/A-quorum/check_vote_contract.py` | **13/13 PASS**, plus the NOTE: the same model on two providers counts as 2 votes |
| `python3 td2/A-quorum/comparaison-votes.py` | `comparaison-votes.csv` regenerated, `git diff` empty |
| Our own count (our code, not yours: last attempt in file order, strict-majority count) | Value and votes of both configurations identical to `comparaison-votes.csv` on **20/20** questions |
| All 96 executed SQL statements of the traces and the 20 reference queries, re-run read-only on `data/boutique.sqlite` (SHA-256 `0077e235…fec2`, the kit file) | Each statement gives the value stored in the trace; each `correct` or `incorrect` verdict matches the reference. The values your vote counts are the real ones. |
| `py td2/B-consensus/c09_evidence.py` (our Step 2 script, which imports your `vote_k_sur_n`) | Fixed 2-of-3 gives `consensus: true, value: 0, votes: 2`; 3-of-5 gives `consensus: false, votes: 2`. Your code gives the same result on our case. |

## 2. What holds

- `vote_k_sur_n` meets the five points of the contract, in the right order. The bounds on k are checked first, then duplicates (also refused when both proposals are errors), then the count. On abstention, `votes` is the largest count, and no value is invented. The value 0 is counted as a vote (C06 and C14 have a reference of 0, so this matters).
- An unavailable member stays in n: on C01 and C02 the HTTP 401 of north-mini-code does not lower the threshold, so the panel decides with 2 of 3.
- The two changed decisions are explained with the right values: on C02 a correct consensus becomes an abstention, and on C09 a wrong consensus becomes an abstention.
- The conclusion is the right one: a stricter quorum gives more abstentions, not more truth.
- The two reproducibility fixes made by Pair C at the review (no path to a Downloads folder; `sandbox_sqlite.py` and `atelier-vote.py` committed) are in place, and the scripts run from any directory.

## 3. Changes requested

1. **Show the duplicate and k-bound tests in the report (still open from Pair C, change 1).** The hand-in asks for "test outputs for agreement, disagreement, unavailable members and duplicate routes". The report only says "All 13 contract tests passed". Paste the 13 `PASS` lines of `check_vote_contract.py` under *Synthetic Tests*. This is the Q1 level-2 evidence "two accesses to the same provider and model pair count as one vote".
2. **Add `votes` and the agreement with the reference to the twenty-question table (still open from Pair C, change 3).** The columns are already in the CSV (`2_of_3_votes`, `2_of_3_correct`, `3_of_5_votes`, `3_of_5_correct`). The hand-in expects "consensus or abstention, value, votes, agreement with the reference".
3. **Complete the vote margins (still open, partly done, Pair C change 2).** The report names C01 and C20 only. Add the other thin margins from your CSV:
   - C02: decided with 2 votes in 2-of-3 because of the HTTP 401.
   - C08 and C10: only 3 votes in 3-of-5, because north-mini-code and Dots agree on a wrong value (0 on C08, 119410 on C10).
   - C15 and C19: 2 votes in 2-of-3, because qwen is wrong (0 on C15; 83580 on C19, after a retry following an HTTP 429).
   - C09: our case.

   One more failure on any of these cells turns it into an abstention.
4. **Put the Q1 demonstration command in your README.** Section 6 of [`README.md`](README.md) lists three commands, but not the one the instructor asks for: `python3 td2/A-quorum/atelier-vote.py --traces td1/traces-td1.csv --case C17`, which abstains. Add it, together with `--case C01` (unavailable member kept in n). On Windows, write that `python3` is `py`.

## 4. Remarks, no change required

- **Same model, two providers.** The contract refuses the same (provider, model) pair only, so gpt-oss-120b on Groq and on OpenRouter counts twice (`NOTE` line of the contract check). This is acceptable for the contract as written. The report should still say it, because Lecture 2 counts it as one model.
- **The 3-of-5 quorum is not five families.** gpt-oss-120b and gpt-oss-20b belong to the same family. On C09 the two correct votes come from them, so the 2–2 tie rests on two models that are not independent.
- **README section 3** speaks of retries and 5-second timeouts. Nothing in TD 2 measures them. Either cite the TD 1 trace (the qwen HTTP 429 on C17 and C20, two attempts) or say that it is background from the lecture.
- **Wording.** "Increasing the number of models does not necessarily improve the number of consensus decisions" is true here, but the reason is the threshold (3 votes), not the number of models. With 5 models and k = 3, C02 needs a third model to agree.

## 5. Questions we could not answer after the walkthrough

- Which panel would you declare for production? The fixed 2-of-3 is wrong on C09, and 3-of-5 abstains on C02 and C09. Would you keep 3-of-5 and send its abstentions to the reference check, as Pair C's rule does for F2?
- If a member is down, should the vote wait for it (retry, deferral) before abstaining? Your code abstains at once, which is correct for the contract, but the routing rule does not say what happens next.
