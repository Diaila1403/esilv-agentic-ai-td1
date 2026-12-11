import csv
import json
from pathlib import Path
from collections import defaultdict, Counter

ROOT = Path(__file__).resolve().parents[2]
TD3 = ROOT / "td3"

M20 = "openai/gpt-oss-20b"
M120 = "openai/gpt-oss-120b"
QWEN = "qwen/qwen3.8-27b"
COHERE = "cohere/north-mini-code:free"
DOTS = "dots-studio/dots-3-note-preview:free"
LING = "inclusionai/ling-3.0-flash-sante:free"


def load_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def number(value):
    if value in ("", None, "N/A"):
        return None
    return float(value)


def load_traces(rel):
    rows = load_csv(ROOT / rel)
    for row in rows:
        row["_file"] = rel
    return rows


traces = (
    load_traces("td1/traces-td1.csv")
    + load_traces("td3/traces-day-model.csv")
)

prices = {
    row["model_id"]: row
    for row in load_csv(TD3 / "day-prices.csv")
}

with open(ROOT / "td2/C-routing/routing-config.json") as f:
    routing = json.load(f)

groups = defaultdict(list)
references = {}

for row in traces:
    key = (row["model_requested"], row["case_id"])
    groups[key].append(row)

    if row["reference"] != "":
        references[row["case_id"]] = number(row["reference"])

cases = sorted(references)


def attempts(model, case):
    return groups[(model, case)]


def last_value(model, case):
    rows = attempts(model, case)

    if not rows:
        return None

    last = max(
        rows,
        key=lambda r: (int(r["attempts"]), r["date_utc"])
    )

    if last["verdict"] not in ("correct", "incorrect"):
        return None

    return number(last["value"])


def vote(panel, case, k):
    values = [
        last_value(model, case)
        for model in panel
    ]

    counts = Counter(v for v in values if v is not None)

    for value, count in counts.items():
        if count >= k:
            return value

    return None


def api_cost(row):
    price = prices.get(row["model_requested"])

    if price is None:
        return None

    values = [
        number(row["tokens_prompt"]),
        number(row["tokens_completion"]),
        number(price["input_usd_per_million"]),
        number(price["output_usd_per_million"])
    ]

    if any(v is None for v in values):
        return None

    ti, to, pi, po = values

    return (ti * pi + to * po) / 1_000_000


def evaluate(name, panel, k=1, routed=False):
    selected = []
    correct = incorrect = abstentions = 0

    for case in cases:
        if routed:
            family = next(
                f for f in routing["families"].values()
                if case in f["cases"]
            )

            model = {
                1: DOTS,
                2: M20,
                3: M120
            }[family["level"]]

            active_panel = [model]
        else:
            active_panel = panel

        for model in active_panel:
            selected.extend(attempts(model, case))

        value = vote(active_panel, case, k)

        if value is None:
            abstentions += 1
        elif value == references[case]:
            correct += 1
        else:
            incorrect += 1

    costs = [api_cost(row) for row in selected]
    known = [c for c in costs if c is not None]

    subtotal = sum(known)
    complete = len(known) == len(selected)

    total = subtotal if complete else "N/A"

    usage = [
        row for row in selected
        if number(row["tokens_prompt"]) is not None
        and number(row["tokens_completion"]) is not None
    ]

    models = sorted({
        row["model_requested"] for row in selected
    })

    # A refused call (no token counter) costs 0: it is not a missing price.
    # Only a call with known usage and no dated price is missing.
    missing = sorted({
        row["model_requested"]
        for row, cost in zip(selected, costs)
        if cost is None and row in usage
    })

    # TD 1 calls are real (21/10/2026); only the day-model lines are replayed.
    natures = {
        "replay" if row["model_requested"] == LING else "real"
        for row in selected
    }
    nature = " + ".join(n for n in ("real", "replay") if n in natures)

    refused = sum(
        row["http_status"] in ("401", "404", "429")
        for row in selected
    )

    # Real spend: cost_native when given (OpenRouter :free routes write 0);
    # empty on Groq, where 0 is proved by the Groq Free plan (dated source).
    answered = [
        row for row in selected
        if row["http_status"] not in ("401", "404", "429")
    ]
    empty = sum(row["cost_native"] == "" for row in answered)
    zero = sum(row["cost_native"] not in ("", None) for row in answered)
    evidence = []
    if empty:
        evidence.append(
            f"{empty} answered calls with empty cost_native: Groq Free plan, "
            "calls of 21/10/2026 (td1/five-model-summary-en.csv, access_used; "
            "portefeuille-modeles-2026-09-28.csv, rows G5 gratuit)"
        )
    if zero:
        evidence.append(
            f"{zero} answered calls with cost_native = 0 in the trace "
            "(OpenRouter :free route)"
        )
    evidence.append(
        f"{refused} refused calls (HTTP 401/404/429), cost 0"
        if refused else "refused calls: none"
    )

    return {
        "configuration": name,
        "panel": "; ".join(models),
        "threshold": k,
        "case_ids": "; ".join(cases),
        "nature": nature,
        "questions_submitted": len(cases),
        "correct": correct,
        "incorrect": incorrect,
        "abstentions": abstentions,
        "access_failures": refused,
        "attempts": len(selected),
        "known_usage_attempts": len(usage),
        "costed_attempts": len(known),
        "coverage": f"{len(known)}/{len(usage)}",
        "input_tokens": sum(
            number(row["tokens_prompt"]) for row in usage
        ),
        "output_tokens": sum(
            number(row["tokens_completion"]) for row in usage
        ),
        "elapsed_seconds": sum(
            number(row["latency_ms"]) or 0
            for row in selected
        ) / 1000,
        "actual_spend_usd_ex_tax": 0,
        "actual_spend_evidence": "; ".join(evidence),
        "api_equivalent_usd_ex_tax": total,
        "known_subtotal_usd_ex_tax": subtotal,
        "api_equivalent_per_question_usd_ex_tax":
            subtotal / len(cases) if complete else "N/A",
        "price_date": "; ".join(sorted({
            prices[m]["price_date"] for m in models
        })),
        "price_source": "; ".join(sorted({
            prices[m]["price_source"] for m in models
        })),
        "trace_file": "; ".join(sorted({
            row["_file"] for row in selected
        })),
        "limitations":
            "20 questions; missing prices: "
            + (", ".join(missing) or "none")
    }


results = [
    evaluate("GPT-OSS-20B alone", [M20]),
    evaluate("GPT-OSS-120B alone", [M120]),
    evaluate("Day model alone", [LING]),
    evaluate("TD2 fixed 2-of-3", [M120, COHERE, QWEN], 2),
    evaluate("New 2-of-3", [M120, M20, LING], 2),
    evaluate("TD2 routing - dashboard", [], routed=True)
]

output = Path(__file__).parent / "configuration-comparison-en.csv"

with open(output, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

for row in results:
    print(
        row["configuration"],
        "| Correct:", row["correct"],
        "| Incorrect:", row["incorrect"],
        "| Abstentions:", row["abstentions"],
        "| API cost:", row["api_equivalent_usd_ex_tax"]
    )

print("CSV generated:", output)
