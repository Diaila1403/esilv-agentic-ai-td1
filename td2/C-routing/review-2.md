# Review of Pair C (Step 3, routing rule) by Pair B

**Reviewed:** commit `d9903f3` (`main`, 11 December 2026). Files: those listed in [`README.md`](README.md) (`routing-rule-en.md`, `routing-config.json`, `td1_families.py`, `family-rates-td1.csv`, both simulators, `priority_demo.py`, `outputs/`) and Step 3 of [`reports/td2.md`](../../reports/td2.md#step-3--the-routing-rule-pair-c). Pair C: Jean VASSEUR, Lina ZAAG. **Reviewers:** Pair B (Simeon SIMEONOV, Arthur GAUCHÉ, Imane BOUNA MOCTAR). **Date:** 11 December 2026. This review was not written at the cross-review of 18 November; it is filed late and reviews the repository as it stands.

**Verdict:** the rule meets the Q3 level-2 evidence. It has one line per family, with the first model and the check, the TD 1 cells and exact rates, and a course of action when the first model is unavailable. Every command replays and gives its committed output. We went one level further than the rates: the SQL behind each TD 1 cell gives the stored value on the kit database, so the cells that justify the rule are real. The blocking problem raised by Pair A (`td1/` edited) is fixed. Four of Pair A's six changes are still open, and the rule still prints on two pages. We add one small change on the stated hash.

## 1. What we re-ran

Python 3.13 on Windows (`py` launcher), no key, no network.

| Check | Result |
|---|---|
| `td1/traces-td1.csv` | SHA-256 `889c2dc1…7906d`: the TD 1 version, restored in `7ecb645` (Pair A's change 1) |
| `td1_families.py --csv <tmp>` | output identical to `family-rates-td1.csv` |
| `atelier-routage-kit.py`, `atelier-routage.py`, `priority_demo.py`, each piped into `diff` against its file in `outputs/` | identical for all three (compared with `--strip-trailing-cr`, because Windows writes CRLF to the terminal) |
| `atelier-routage.py --scenario "first model unavailable"` | run gpt-oss-20b#groq, check 2-of-3 P1 with dots kept in n: as in report §5 |
| All 96 executed SQL statements of the traces, re-run read-only on `data/boutique.sqlite` (SHA-256 `0077e235…fec2`, kit file) | each one gives the value stored in the trace; each `correct` or `incorrect` matches `reference-td1.csv`. The 20 reference queries give their stored value. The cells cited on every line of the rule are reproducible from the SQL, not only from the CSV. |
| The C09 cells cited on the F2 line and in R5 | match our Step 2 evidence (`td2/B-consensus/c09_evidence.py`): north-mini-code 0 and qwen 0 (different causes), Dots 47900, gpt-oss-120b and gpt-oss-20b 487980, reference 487980; fixed 2-of-3 keeps 0, 3-of-5 abstains |
| `sha256sum td2/C-routing/atelier-routage-kit.py` on a Windows clone | `42db2f60…4151`, **not** the `2971555a…9e28d` of the README. `git show HEAD:…` gives `2971555a…`, and the file with CR removed gives it too: the difference is the CRLF conversion made by git on Windows (`core.autocrlf = true`), not a change to the kit. |

**Status of Pair A's review ([`review-1.md`](review-1.md)) at `d9903f3`:**

| Change | Status |
|---|---|
| 1. Restore `td1/`, stop with a clear message on a bad header | **done** (`7ecb645`: `td1/` restored byte-identical, `read_trace_rows` skips blank lines and names the missing columns) |
| 2. Do not credit gpt-oss-120b#openrouter with a TD 1 score | **partly done**. The reason now says "evidence of the same model on its groq route, this route untested in TD 1", but the *urgent* check is still `none (internal dashboard and gpt-oss-120b#openrouter at 100 % on F2 in TD 1)` (`simulator-after.jsonl`, line 4; report §5). |
| 3. Say what happens to the quorum check when its members are down | **open**: no fallback panel and no withholding rule in `routing-config.json`, `panel_note` or the rule |
| 4. Bring the rule to one page | **open**: `routing-rule-en.md` has 1,120 words (Pair A measured 2 pages at 1,085) |
| 5. Make the README commands write what they claim to regenerate | **open**: the README still says "Each command regenerates its file in `outputs/` byte for byte" for commands that print to the terminal |
| 6. One spelling of Lina's name | **done**: "ZAAG" everywhere |

## 2. What holds

- The rule is derived from the evidence, not typed. The rates and levels come from `td1_families.py`, and we confirmed the layer below: the SQL of each cell.
- The F2 line is the right conclusion from our wrong consensus. On C09 a quorum of free models keeps the shared 0 or abstains; it cannot see the cause, which is the completed-age convention. The rule asks for the family's reference query, which catches all three wrong values of C09 (0, 0, 47900). A plausibility rule would miss Dots' 47900.
- There is a second reason not to use a plausibility rule on F1 and F3. The references of C06 and C14 are 0. A "0 is suspicious" rule would raise false alerts there, while both quorums decide them correctly (3 votes in 2-of-3, 5 in 3-of-5, on each). Using a quorum on F1/F3 and the reference on F2 fits the data.
- "Difficulty chooses the model, stakes choose the check" is applied consistently. The check follows the request to the fallback route, and `none` is refused when the answering route is below 100 % on the family.
- The priority analysis (§6) runs the kit code on the exact situation and gives a measurable condition to reverse the priority.
- Simulations are labelled, and the limits name the one-cell families.

## 3. Changes requested

1. **Close changes 2 to 5 of Pair A's review, or say why not.** The two that weigh on Q3 are:
   - change 4: one page, because the instructor asks for "a one-page rule". Move the scenario table and the limits to the report, where they already are (§5, §7), and link to them.
   - change 3: the unavailability answer must not run a model whose check cannot pass. Q3 level 2 asks "what to do when the first model is unavailable".

   For change 2, the smallest fix is to apply `dashboard_if_not_100` when `route_tested_in_td1` is false. Then regenerate `simulator-after.jsonl` and the *urgent* row of §5.
2. **Link the F2 line to the SQL evidence.** When the instructor points at the F2 line and asks which cell justifies "reference, not a quorum", the answer is C09. The queries and the delta that show the cause are now in [`td2/B-consensus/`](../B-consensus/README.md) (`queries-c09.sql`, `delta-c09.sql`). One link in the F2 cell and in R5 puts them on screen in one click. This adds no words to the page.
3. **Make the stated SHA-256 checkable on every machine.** On a Windows clone, `sha256sum atelier-routage-kit.py` does not give the stated hash, because git converts line endings to CRLF. Do one of the following:
   - add a `.gitattributes` with `*.py text eol=lf` (and the same for `*.csv`, `*.jsonl`);
   - or state that the hash is the one of `git show HEAD:td2/C-routing/atelier-routage-kit.py | sha256sum`.

   The same applies to Pair A's suggested hash of `td1/traces-td1.csv`.

## 4. Remarks, no change required

- **Windows.** The README commands use `python3`. On Windows that name opens the Microsoft Store instead of Python; `py` works. One line in the README would save a member a few minutes before the demonstration.
- **gpt-oss-20b on C09** is correct with `BETWEEN '2000-09-27' AND '2001-09-26'`: the dates are computed by the model and written as literals. This is correct for this reference date only. It does not change the rule, since 20b is not eligible on F2 (C02, C11), but it shows that a correct value can come from SQL that does not generalise. This is another argument for the reference check.
- **Pair A's questions are still unanswered.** What does the model add on F2 if the reference query gives the figure alone? Why wait 60 minutes to save 0.0006 USD? A sentence on each in §6 or §7 would prepare the oral.

## 5. Questions we could not answer after the walkthrough

- For an F2 question that fits no validated template (a new age convention, for example), there is no reference to check against. Does the rule abstain, send the figure to human review, or fall back to a quorum with an explicit warning?
- After a wrong value in a new batch, `td1_families.py` lowers the model's level. Who re-runs it, and when: on each batch, or on each change of model version?
