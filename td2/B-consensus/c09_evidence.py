#!/usr/bin/env python3
"""TD 2, Step 2 (Pair B): replay the whole C09 wrong-consensus evidence.

No network, no key, Python 3 standard library only. From the repository root:

    python3 td2/B-consensus/c09_evidence.py

1. checks the SHA-256 of data/boutique.sqlite (kit file, byte-identical);
2. checks that each query of queries-c09.sql is the one stored in
   td1/traces-td1.csv (or td1/reference-td1.csv), verbatim;
3. runs each query read-only and compares the value with the trace;
4. runs delta-c09.sql and checks reference - missed + added = faulty value;
5. runs Pair A's vote_k_sur_n (td2/A-quorum/skeleton-multi-llm-en.py) on the
   fixed 2-of-3 panel and on the 3-of-5 quorum of the five TD 1 models.

Writes outputs/values-c09.csv, outputs/delta-c09.csv and outputs/vote-c09.json.
Exits 1 if any check fails.
"""
import csv
import hashlib
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent            # td2/B-consensus/
ROOT = HERE.parents[1]                            # repository root
DB = ROOT / "data" / "boutique.sqlite"
DB_SHA256 = "0077e235adc2ca647b484e3083c98a6d7cae3ef3655ce366a299caf13398fec2"
TRACES = ROOT / "td1" / "traces-td1.csv"
REFERENCES = ROOT / "td1" / "reference-td1.csv"
SKELETON = ROOT / "td2" / "A-quorum" / "skeleton-multi-llm-en.py"
OUT = HERE / "outputs"
CASE = "C09"

FIXED_PANEL = [("groq", "openai/gpt-oss-120b"),
               ("openrouter", "cohere/north-mini-code:free"),
               ("groq", "qwen/qwen3.8-27b")]
ALL_FIVE = FIXED_PANEL + [("groq", "openai/gpt-oss-20b"),
                          ("openrouter", "dots-studio/dots-3-note-preview:free")]
FAULTY = {"north-mini-code": "openrouter:cohere/north-mini-code:free",
          "qwen3.8-27b": "groq:qwen/qwen3.8-27b",
          "dots-3-note-preview": "openrouter:dots-studio/dots-3-note-preview:free"}

failures = []


def check(ok, message):
    print(("ok    " if ok else "FAIL  ") + message)
    if not ok:
        failures.append(message)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        lines = [line for line in f if line.strip()]   # tolerate a blank line above the header
    return list(csv.DictReader(lines))


def parse_queries(path):
    """{id: sql}: the text after each '-- @query <id>' line, our leading comments removed."""
    queries, current, body = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines() + ["-- @query END"]:
        if line.startswith("-- @query "):
            if current:
                while body and (not body[-1].strip()):
                    body.pop()
                queries[current] = "\n".join(body)
            current, body = line.split()[2], []
        elif current and (body or not (line.startswith("--") or not line.strip())):
            body.append(line)
    return queries


def connect():
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)


def main():
    # 1. database
    check(DB.exists(), f"database present: {DB.relative_to(ROOT).as_posix()}")
    if not DB.exists():
        return 1
    sha = hashlib.sha256(DB.read_bytes()).hexdigest()
    check(sha == DB_SHA256, f"SHA-256 of the database = {sha[:12]}... (kit {DB_SHA256[:12]}...)")

    # 2. queries verbatim
    traces = [r for r in read_csv(TRACES) if r["case_id"] == CASE and r["nature"] == "real"]
    last = {}
    for row in traces:                          # last attempt = last row in file order
        last[(row["provider"], row["model_requested"])] = row
    reference = next(r for r in read_csv(REFERENCES) if r["case_id"] == CASE)
    ref_value = int(reference["revenue_cents"])
    stored = {"reference": (reference["sql"], ref_value, "reference")}
    for (provider, model), row in last.items():
        stored[f"{provider}:{model}"] = (row["sql"], int(row["value"]), row["verdict"])

    queries = parse_queries(HERE / "queries-c09.sql")
    for qid, (sql, _, _) in stored.items():
        same = queries.get(qid) == sql.replace("\r\n", "\n").strip()
        check(same, f"{qid}: query in queries-c09.sql identical to the stored one")

    # 3. execution
    rows_out = []
    with connect() as con:
        for qid, (sql, value, verdict) in stored.items():
            got = con.execute(queries.get(qid, sql)).fetchone()[0]
            check(got == value, f"{qid}: executed {got}, stored {value} ({verdict})")
            rows_out.append({"query": qid, "executed_value": got, "stored_value": value,
                             "verdict": verdict, "reference": ref_value})

        # 4. delta
        cur = con.execute((HERE / "delta-c09.sql").read_text(encoding="utf-8"))
        columns = [d[0] for d in cur.description]
        delta = [dict(zip(columns, r)) for r in cur.fetchall()]

    OUT.mkdir(exist_ok=True)
    with (OUT / "values-c09.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows_out)
    with (OUT / "delta-c09.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        w.writeheader()
        w.writerows(delta)

    print()
    print("faulty query          customers  missed_cents  added_cents  reference-missed+added  stored value")
    for name, qid in FAULTY.items():
        part = [d for d in delta if d["faulty_query"] == name]
        missed = sum(d["missed_cents"] for d in part)
        added = sum(d["added_cents"] for d in part)
        result = ref_value - missed + added
        print(f"{name:21} {len(part):9}  {missed:12}  {added:11}  {result:22}  {stored[qid][1]}")
        check(result == stored[qid][1], f"delta {name}: {ref_value} - {missed} + {added} = {stored[qid][1]}")
    print()

    # 5. vote with Pair A's code
    sys.path.insert(0, str(SKELETON.parent))    # the skeleton imports sandbox_sqlite next to it
    spec = importlib.util.spec_from_file_location("student_skeleton", SKELETON)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    def proposals(panel):
        out = []
        for provider, model in panel:
            row = last.get((provider, model), {})
            valid = row.get("verdict") in {"correct", "incorrect"} and row.get("value", "") != ""
            out.append(SimpleNamespace(provider=provider, model_requested=model,
                                       value=int(row["value"]) if valid else None,
                                       verdict="executed" if valid else "error"))
        return out

    votes = {}
    for label, panel, k in (("fixed 2-of-3", FIXED_PANEL, 2), ("3-of-5", ALL_FIVE, 3)):
        decision = module.Orchestrateur.vote_k_sur_n(None, proposals(panel), k)
        votes[label] = {"case": CASE, "nature": "real", "n": len(panel), "k": k,
                        "panel": [f"{p}:{m}" for p, m in panel], "decision": decision,
                        "reference": ref_value,
                        "matches_reference": decision["value"] == ref_value if decision["consensus"] else None}
        print(f"{label}: {json.dumps(decision)}")
    (OUT / "vote-c09.json").write_text(json.dumps(votes, indent=2) + "\n", encoding="utf-8")
    fixed, five = votes["fixed 2-of-3"]["decision"], votes["3-of-5"]["decision"]
    check(fixed["consensus"] and fixed["value"] == 0 and fixed["votes"] == 2,
          "fixed 2-of-3 keeps the wrong value 0 with 2 votes (reference 487980)")
    check(not five["consensus"] and five["votes"] == 2, "3-of-5 abstains, largest count 2")

    print()
    print("all checks passed" if not failures else f"{len(failures)} check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
