import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]

TRACE_FILE = ROOT / "td1" / "traces-td1.csv"
REFERENCE_FILE = ROOT / "td1" / "reference-td1.csv"


def load_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def read_number(value):
    """Keep missing measurements separate from zero."""
    if value is None or str(value).strip() in ("", "N/A"):
        return None
    return float(value)


def calculate_cost(input_tokens, output_tokens,
                   input_price, output_price):
    """Calculate API-equivalent cost in USD."""
    values = [
        input_tokens, output_tokens,
        input_price, output_price
    ]

    if any(value is None for value in values):
        return None

    return (
        input_tokens * input_price
        + output_tokens * output_price
    ) / 1_000_000


def group_attempts(traces):
    """Group real attempts by provider, model and case."""
    groups = defaultdict(list)

    for row in traces:
        if row["nature"] != "real":
            continue

        key = (
            row["provider"],
            row["model_requested"],
            row["case_id"]
        )

        groups[key].append(row)

    return groups


def latest_attempt(attempts):
    """Use the last attempt to determine the verdict."""
    return max(
        attempts,
        key=lambda row: (
            int(row["attempts"] or 0),
            row["date_utc"]
        )
    )


if __name__ == "__main__":
    traces = load_csv(TRACE_FILE)
    references = load_csv(REFERENCE_FILE)
    groups = group_attempts(traces)

    print("Trace rows:", len(traces))
    print("Reference questions:", len(references))
    print("Model-question cells:", len(groups))
