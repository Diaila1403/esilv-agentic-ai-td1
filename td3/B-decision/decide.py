#!/usr/bin/env python3
"""TD 3, DIA5-G3 - pairs B and C and step 5: outcomes, decision, tipping point,
95 % interval, and the modified case (openai/gpt-oss-120b withdrawn, HTTP 404).

Run from the repository root, no network call:

    python3 td3/B-decision/decide.py              # day table recheck + decision + analysis + modified case
    python3 td3/B-decision/decide.py --call C05 openai/gpt-oss-20b   # hand calculation of one call

Writes:
    td3/B-decision/configuration-recheck.csv   independent recomputation of pair A's six lines (+ 6b)
    td3/modified-case-table.csv                 the six lines (+ 6b) with gpt-oss-120b withdrawn
    td3/B-decision/outcomes.csv                 per question, per configuration, day and modified case

Inputs: td1/traces-td1.csv (104 real calls, 21/10/2026), td3/traces-day-model.csv (20 replayed
lines), td3/day-prices.csv (prices of 02/12/2026), td2/C-routing/routing-config.json (TD 2 rule).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
N = 20
CASES = [f"C{i:02d}" for i in range(1, N + 1)]

M20, M120 = "openai/gpt-oss-20b", "openai/gpt-oss-120b"
QWEN, COHERE = "qwen/qwen3.8-27b", "cohere/north-mini-code:free"
DOTS, LING = "dots-studio/dots-3-note-preview:free", "inclusionai/ling-3.0-flash-sante:free"
WITHDRAWN = M120

# ---- use case (pair B). See td3/decision.md for where the numbers come from.
USE = "customer"            # TD 2 use: figure shown to a customer
E = 200.0                   # USD per wrong figure delivered
A = 2.0                     # USD per question left without an answer
RECOMMENDED_DAY = "2+ref"   # keys of CONFIGS below
RECOMMENDED_MOD = "1+ref"

TRACE_TD1 = "td1/traces-td1.csv"
TRACE_DAY = "td3/traces-day-model.csv"
PRICES = "td3/day-prices.csv"


# ------------------------------------------------------------------ inputs
def num(x):
    x = (x or "").strip()
    return None if x in ("", "N/A") else float(x)


def load_prices():
    out = {}
    with open(ROOT / PRICES, newline="", encoding="utf-8") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            out[r["model_id"]] = dict(i=num(r["input_usd_per_million"]), o=num(r["output_usd_per_million"]),
                                      date=r["price_date"], line=line)
    return out


PRICE = load_prices()


@dataclass
class Call:
    model: str
    case: str
    status: int | None
    value: int | None
    tin: int | None
    tout: int | None
    native: float | None
    latency: float | None
    attempt: int
    nature: str
    src: str            # "file:line" or "modified case"

    @property
    def refused(self):      # refused before any answer, status is the proof
        return self.status in (401, 404, 429) and self.tin is None

    @property
    def known(self):        # usage counters present
        return not self.refused and self.tin is not None and self.tout is not None

    def cost(self):
        if self.refused:
            return 0.0
        p = PRICE.get(self.model)
        if not self.known or not p or p["i"] is None:
            return None
        # tokens_reasoning is already inside tokens_completion (always <= it in our traces): not added
        return (self.tin * p["i"] + self.tout * p["o"]) / 1_000_000


def load_calls():
    calls = defaultdict(list)
    for rel, nature in ((TRACE_TD1, "real"), (TRACE_DAY, "replay")):
        with open(ROOT / rel, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                line = reader.line_num
                ok = r["verdict"] in ("correct", "incorrect") and r["value"] != ""
                calls[(r["model_requested"], r["case_id"])].append(Call(
                    r["model_requested"], r["case_id"], int(r["http_status"]) if r["http_status"] else None,
                    int(float(r["value"])) if ok else None,
                    int(num(r["tokens_prompt"])) if num(r["tokens_prompt"]) is not None else None,
                    int(num(r["tokens_completion"])) if num(r["tokens_completion"]) is not None else None,
                    num(r["cost_native"]), num(r["latency_ms"]), int(r["attempts"] or 1), nature,
                    f"{rel}:{line}"))
    for k in calls:
        calls[k].sort(key=lambda c: c.attempt)
    return calls


CALLS = load_calls()
REF = {}
for rel in (TRACE_TD1, TRACE_DAY):
    with open(ROOT / rel, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["reference"]:
                v = int(float(r["reference"]))
                assert REF.setdefault(r["case_id"], v) == v, r["case_id"]
ROUTING = json.loads((ROOT / "td2/C-routing/routing-config.json").read_text(encoding="utf-8"))
FAMILY = {c: (name, f["level"]) for name, f in ROUTING["families"].items() for c in f["cases"]}


# ------------------------------------------------------------------ engine
class World:
    def __init__(self, withdrawn=frozenset()):
        self.withdrawn = withdrawn

    def ask(self, model, case, route="groq"):
        """All calls issued to `model` for `case` (retries included). A withdrawn model,
        on any route, gives one refused call: HTTP 404, no value, no tokens, cost 0."""
        if model in self.withdrawn:
            return [Call(model, case, 404, None, None, None, None, None, 1, "modified case",
                         f"modified case: {model}#{route} HTTP 404")]
        return list(CALLS[(model, case)])


def last_value(calls):
    """The last attempt settles the verdict."""
    return calls[-1].value if calls else None


def vote_k_sur_n(values, k):
    counts = defaultdict(int)
    for v in values:
        if v is not None:
            counts[v] += 1
    win = [v for v, c in counts.items() if c >= k]
    return win[0] if len(win) == 1 else None


def single(model, check=False):
    def run(w, case):
        calls = w.ask(model, case)
        v = last_value(calls)
        if check and v is not None and v != REF[case]:
            return None, calls, "reference check: mismatch, not delivered"
        return v, calls, ""
    return run


def quorum(panel, k):
    def run(w, case):
        per = [w.ask(m, case) for m in panel]
        v = vote_k_sur_n([last_value(c) for c in per], k)
        return v, [x for c in per for x in c], "" if v is not None else "vote abstains"
    return run


def routing(use):
    """Our TD 2 rule (td2/C-routing/routing-rule-en.md, policy dia5-g3-routing-v1).
    Level 1 (F1, F3): dashboard -> dots-3, check none; customer -> 2-of-3 panel P1 (dots + 20b + qwen).
    Level 2 (F2b, F1+F2b): gpt-oss-20b#groq; dashboard none, customer reference check.
    Level 3 (F2 and combinations): gpt-oss-120b#groq; dashboard none, customer reference check.
      If gpt-oss-120b#groq is unavailable: defer only if a refill is announced (not the case for a
      withdrawal), else gpt-oss-120b#openrouter (same model), else abstain. Never 20b/qwen/cohere/dots.
    The reference check is the local script (G5, 0 USD): the value is delivered only if equal."""
    def run(w, case):
        fam, level = FAMILY[case]
        if level == 1:
            if use == "dashboard":
                calls = w.ask(DOTS, case)       # dots was never unavailable in TD 1
                return last_value(calls), calls, f"{fam}: dots-3, check none"
            v, calls, note = quorum([DOTS, M20, QWEN], 2)(w, case)
            return v, calls, f"{fam}: P1 2-of-3" + (", abstains" if v is None else "")
        model = M20 if level == 2 else M120
        calls = w.ask(model, case)
        note = f"{fam}: {model.split('/')[1]}"
        if model in w.withdrawn:      # no refill announced -> same model on openrouter -> abstain
            calls += w.ask(model, case, route="openrouter")
            return None, calls, f"{fam}: 120b#groq and 120b#openrouter refused (404), no deferral (no refill), abstain"
        v = last_value(calls)
        if use == "customer" and v is not None and v != REF[case]:
            return None, calls, note + ", reference check mismatch, not delivered"
        return v, calls, note + (", reference check OK" if use == "customer" else ", check none")
    return run


CONFIGS = {   # key: (label, panel text, threshold, runner)
    "1": ("1. GPT-OSS-20B alone", M20, "1", single(M20)),
    "2": ("2. GPT-OSS-120B alone", M120, "1", single(M120)),
    "3": ("3. Day model alone (replay)", LING, "1", single(LING)),
    "4": ("4. TD 2 fixed 2-of-3", f"{M120}; {COHERE}; {QWEN}", "2", quorum([M120, COHERE, QWEN], 2)),
    "5": ("5. 2-of-3 of the day", f"{M120}; {M20}; {LING}", "2", quorum([M120, M20, LING], 2)),
    "6": ("6. TD 2 routing - dashboard", f"{DOTS}; {M20}; {M120}", "rule", routing("dashboard")),
    "6b": ("6b. TD 2 routing - customer", f"{DOTS}; {M20}; {QWEN}; {M120}", "rule", routing("customer")),
}
CHECKED = {   # decision-only variants: same calls as the line, + the deterministic reference check
    "1+ref": ("1 + reference check", single(M20, check=True)),
    "2+ref": ("2 + reference check", single(M120, check=True)),
}


def evaluate(key, w, runner, label, panel="", threshold=""):
    res = {"right": 0, "wrong": 0, "none": 0}
    calls, per_q = [], []
    for case in CASES:
        v, c, note = runner(w, case)
        calls += c
        kind = "none" if v is None else ("right" if v == REF[case] else "wrong")
        res[kind] += 1
        per_q.append((case, v, REF[case], kind, note))
    assert res["right"] + res["wrong"] + res["none"] == N, key
    known = [c for c in calls if c.known]
    costs = [c.cost() for c in known]
    costed = [x for x in costs if x is not None]
    missing = sorted({c.model for c, x in zip(known, costs) if x is None})
    complete = len(costed) == len(known)
    sub = sum(costed)
    natives = [c.native for c in calls if not c.refused]
    spend = sum(x or 0 for x in natives)
    natures = sorted({c.nature for c in calls})
    # price date of every priced model the line calls, refused calls included (line 2, modified case)
    models = sorted({c.model for c in calls if PRICE.get(c.model, {}).get("i") is not None})
    refused = sum(c.refused for c in calls)
    empty = sum(c.native is None for c in calls if not c.refused)
    zero = sum(c.native is not None for c in calls if not c.refused)
    evidence = []
    if empty:
        evidence.append(f"{empty} answered calls with empty cost_native: Groq Free plan, calls of 21/10/2026 "
                        "(td1/five-model-summary-en.csv, access_used; portefeuille-modeles-2026-09-28.csv, "
                        "rows G5 gratuit)")
    if zero:
        evidence.append(f"{zero} answered calls with cost_native = 0 in the trace (OpenRouter :free route)")
    evidence.append(f"{refused} refused calls (HTTP 401/404/429), cost 0" if refused else "refused calls: none")
    files = sorted({c.src.split(':')[0] for c in calls if c.nature != 'modified case'})
    if any(c.nature == "modified case" for c in calls):
        files.append("td3/modified-case-en.md (synthetic HTTP 404 calls)")
    lim = ["20 questions, one run at temperature 0"]
    if "replay" in natures:
        lim.append("day-model lines replayed from 25/09/2026")
    if missing:
        lim.append("no dated price for the exact model: " + ", ".join(missing) +
                   f"; known subtotal = {len(costed)} of {len(known)} known-usage calls, not projected")
    if any(c.nature == "modified case" for c in calls):
        lim.append("modified case: gpt-oss-120b withdrawn, refused calls are synthetic (HTTP 404, cost 0)")
    if key == "6b":
        lim.append("reference check = local validated query (script#script, 0 USD), not an LLM call")
    return {
        "key": key, "configuration": label, "panel": panel, "threshold": threshold, "case_ids": "C01-C20",
        "nature": " + ".join(natures), "questions_submitted": N,
        "correct": res["right"], "incorrect": res["wrong"], "abstentions": res["none"],
        "access_failures": refused, "attempts": len(calls),
        "known_usage_attempts": len(known), "costed_attempts": len(costed),
        "coverage": f"{len(costed)}/{len(known)}",
        "input_tokens": sum(c.tin for c in known), "output_tokens": sum(c.tout for c in known),
        "elapsed_seconds": round(sum(c.latency or 0 for c in calls) / 1000, 1),
        "actual_spend_usd_ex_tax": round(spend, 6),
        "actual_spend_evidence": "; ".join(evidence),
        "api_equivalent_usd_ex_tax": round(sub, 8) if complete else "N/A",
        "known_subtotal_usd_ex_tax": round(sub, 8),
        "api_equivalent_per_question_usd_ex_tax": round(sub / N, 9) if complete else "N/A",
        "price_date": "; ".join(sorted({PRICE[m]["date"] for m in models})) or "N/A",
        "price_source": "td3/day-prices.csv",
        "trace_file": "; ".join(files),
        "limitations": "; ".join(lim),
        "_calls_per_q": sub / N if complete else None, "_known_per_q": sub / N, "_per_q": per_q,
        "_calls": calls,
    }


COLUMNS = ["configuration", "panel", "threshold", "case_ids", "nature", "questions_submitted", "correct",
           "incorrect", "abstentions", "access_failures", "attempts", "known_usage_attempts",
           "costed_attempts", "coverage", "input_tokens", "output_tokens", "elapsed_seconds",
           "actual_spend_usd_ex_tax", "actual_spend_evidence", "api_equivalent_usd_ex_tax",
           "known_subtotal_usd_ex_tax", "api_equivalent_per_question_usd_ex_tax", "price_date",
           "price_source", "trace_file", "limitations"]


def table(w):
    return {k: evaluate(k, w, r, lab, p, t) for k, (lab, p, t, r) in CONFIGS.items()} | \
           {k: evaluate(k, w, r, lab) for k, (lab, r) in CHECKED.items()}


def write(rows, path, keys):
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        wr.writeheader()
        for k in keys:
            wr.writerow(rows[k])


# ------------------------------------------------------------------ decision and analysis
def wilson(x, n=N, z=1.96):
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def total(r, wrong=None, none=None):
    w = r["incorrect"] if wrong is None else wrong
    a = r["abstentions"] if none is None else none
    parts = (w / N * E, a / N * A)
    return parts, (None if r["_calls_per_q"] is None else r["_calls_per_q"] + sum(parts))


def f(x, nd=6):
    return "N/A" if x is None else f"{x:.{nd}f}"


def decision_table(rows, title):
    print(f"\n### {title} — use: figure shown to a customer, E = {E:g} USD/wrong, A = {A:g} USD/no answer")
    print("| Configuration | Right | Wrong | No answer | Calls / question (USD) | Error part | Abstention part | Total / question (USD) |")
    print("|---|---|---|---|---|---|---|---|")
    for k, r in rows.items():
        (ep, ap), t = total(r)
        calls = f(r["_calls_per_q"], 7) if r["_calls_per_q"] is not None else \
            f"N/A (known {r['_known_per_q']:.7f}, coverage {r['coverage']})"
        print(f"| {r['configuration']} | {r['correct']} of 20 | {r['incorrect']} of 20 | {r['abstentions']} of 20 "
              f"| {calls} | {ep:.2f} | {ap:.2f} | {f(t, 6)} |")


def tipping(r, s):
    """E* where total(r) = total(s): c_r + w_r E + a_r A = c_s + w_s E + a_s A."""
    if r["_calls_per_q"] is None or s["_calls_per_q"] is None or r["incorrect"] == s["incorrect"]:
        return None
    return (s["_calls_per_q"] - r["_calls_per_q"] + (s["abstentions"] - r["abstentions"]) / N * A) / \
           ((r["incorrect"] - s["incorrect"]) / N)


def hand(case, model):
    p = PRICE[model]
    for c in CALLS[(model, case)]:
        print(f"{case}, {model}, {c.src}: HTTP {c.status}, {c.tin} input tokens x {p['i']} + {c.tout} output tokens "
              f"x {p['o']} USD per million = ({c.tin} x {p['i']} + {c.tout} x {p['o']}) / 1,000,000 = "
              f"{f(c.cost(), 8)} USD excl. tax (price of {p['date']}, {PRICES} line {p['line']})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--call", nargs=2)
    a = ap.parse_args()
    if a.call:
        return hand(*a.call)

    day, mod = table(World()), table(World({WITHDRAWN}))
    six = list(CONFIGS)
    write(day, HERE / "configuration-recheck.csv", six)
    write(mod, ROOT / "td3/modified-case-table.csv", six)
    with open(HERE / "outcomes.csv", "w", newline="", encoding="utf-8") as fo:
        wr = csv.writer(fo)
        wr.writerow(["scenario", "configuration", "case_id", "family", "value", "reference", "outcome", "note"])
        for scen, rows in (("day", day), ("modified", mod)):
            for r in rows.values():
                for case, v, ref, kind, note in r["_per_q"]:
                    wr.writerow([scen, r["configuration"], case, FAMILY[case][0], v, ref, kind, note])

    print("## Table recheck (prices of 02/12/2026)")
    for k in six:
        r = day[k]
        print(f"  {r['configuration']:32} {r['correct']:>2}/{r['incorrect']:>2}/{r['abstentions']:>2}  attempts {r['attempts']:>3} "
              f"refused {r['access_failures']:>2} known {r['known_usage_attempts']:>3} costed {r['costed_attempts']:>3} "
              f"API-eq {r['api_equivalent_usd_ex_tax']} (known {r['known_subtotal_usd_ex_tax']})")
    decision_table(day, "Decision, day table")

    rec = day[RECOMMENDED_DAY]
    print(f"\n## Recommended (day): {rec['configuration']}")
    print("\n### Tipping points (error cost E* at which the two totals are equal, A fixed)")
    for k in ("1", "1+ref", "6"):
        print(f"  {rec['configuration']} vs {day[k]['configuration']}: E* = {f(tipping(day[k], rec), 6)} USD")
    c1, c2 = day["1"]["_calls_per_q"], day["2"]["_calls_per_q"]
    print(f"  check: (c2 - c1) / (2/20) = ({c2:.9f} - {c1:.9f}) / 0.1 = {(c2 - c1) / 0.1:.6f} USD")
    print(f"  abstention cost at which 20B + check matches 120B + check: A* = (c2 - c1) / (2/20) = {(c2 - c1) / 0.1:.6f} USD")

    print("\n### 95 % Wilson intervals (z = 1.96, n = 20)")
    for x in range(4):
        lo, hi = wilson(x)
        print(f"  {x} of 20 -> [{lo:.3f}, {hi:.3f}]")
    lo, hi = wilson(0)
    _, t_hi_plain = total(day["2"], wrong=hi * N)
    _, t_hi_check = total(rec, none=rec["abstentions"] + hi * N)
    print(f"  120B alone, no check, error rate at upper bound {hi:.3f}: total = {f(t_hi_plain, 4)} USD/question")
    print(f"  120B + reference check, mismatches become abstentions, rate {hi:.3f}: total = {f(t_hi_check, 4)} USD/question")
    lo1, hi1 = wilson(2)
    _, t20 = total(day["1+ref"], none=hi1 * N)
    print(f"  20B + reference check, abstention rate at upper bound {hi1:.3f}: total = {f(t20, 4)} USD/question")

    print("\n## Modified case (gpt-oss-120b withdrawn, HTTP 404)")
    for k in six:
        r, o = day[k], mod[k]
        print(f"  {r['configuration']:32} right {r['correct']}->{o['correct']} wrong {r['incorrect']}->{o['incorrect']} "
              f"none {r['abstentions']}->{o['abstentions']} | attempts {r['attempts']}->{o['attempts']} refused "
              f"{r['access_failures']}->{o['access_failures']} known {r['known_usage_attempts']}->{o['known_usage_attempts']} "
              f"cov {r['coverage']}->{o['coverage']} | API-eq {r['api_equivalent_usd_ex_tax']}->{o['api_equivalent_usd_ex_tax']} "
              f"(known {r['known_subtotal_usd_ex_tax']}->{o['known_subtotal_usd_ex_tax']})")
    decision_table(mod, "Decision, modified table")
    _, t1 = total(day[RECOMMENDED_DAY])
    _, t2 = total(mod[RECOMMENDED_MOD])
    print(f"\nRecommended (modified): {mod[RECOMMENDED_MOD]['configuration']}")
    print(f"Withdrawal cost per question = {t2:.6f} - {t1:.6f} = {t2 - t1:.6f} USD")
    print("\nwrote td3/B-decision/configuration-recheck.csv, td3/modified-case-table.csv, td3/B-decision/outcomes.csv")


if __name__ == "__main__":
    main()
