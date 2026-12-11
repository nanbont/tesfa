"""Compare human scores with AI-judge scores, per rubric criterion.

Input: a CSV with one row per (answer, criterion) and columns
    case_id, criterion, human, judge_run1, judge_run2
(human2 is optional: a second human scorer on some cases).

Reports, per criterion and overall:
- exact agreement   human == judge (run 1)
- within-1          |human - judge| <= 1
- mean abs. error   average |human - judge|
- judge consistency run 1 == run 2 (same answer judged twice)
- human-human       human == human2, where a second scorer exists

Usage:  python evaluation/agreement.py evaluation/scores.csv
"""

import csv
import sys
from collections import defaultdict


def summarise(rows):
    n = len(rows)
    exact = sum(r["human"] == r["judge_run1"] for r in rows)
    within1 = sum(abs(r["human"] - r["judge_run1"]) <= 1 for r in rows)
    mae = sum(abs(r["human"] - r["judge_run1"]) for r in rows) / n
    twice = [r for r in rows if r["judge_run2"] is not None]
    consistent = sum(r["judge_run1"] == r["judge_run2"] for r in twice)
    pairs = [r for r in rows if r["human2"] is not None]
    hh = sum(r["human"] == r["human2"] for r in pairs)
    return {
        "n": n,
        "exact": f"{exact}/{n}",
        "within_1": f"{within1}/{n}",
        "mae": round(mae, 2),
        "judge_consistency": f"{consistent}/{len(twice)}" if twice else "-",
        "human_human": f"{hh}/{len(pairs)}" if pairs else "-",
    }


def load(path):
    def num(v):
        return int(v) if v not in (None, "") else None
    with open(path, newline="", encoding="utf-8") as f:
        return [{"case_id": r["case_id"], "criterion": r["criterion"], "human": num(r["human"]),
                 "judge_run1": num(r["judge_run1"]), "judge_run2": num(r.get("judge_run2")),
                 "human2": num(r.get("human2"))} for r in csv.DictReader(f)]


def main(path):
    rows = [r for r in load(path) if r["human"] is not None and r["judge_run1"] is not None]
    if not rows:
        sys.exit("No scored rows yet.")
    groups = defaultdict(list)
    for r in rows:
        groups[r["criterion"]].append(r)
    header = ["criterion", "n", "exact", "within_1", "mae", "judge_consistency", "human_human"]
    print(" | ".join(header))
    for crit, items in sorted(groups.items()):
        s = summarise(items)
        print(" | ".join([crit] + [str(s[h]) for h in header[1:]]))
    s = summarise(rows)
    print(" | ".join(["ALL"] + [str(s[h]) for h in header[1:]]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "evaluation/scores.csv")
