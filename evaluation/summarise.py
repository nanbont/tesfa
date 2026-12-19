"""Turn the judge runs (and the human ratings, once they exist) into the results tables.

Reads:
  results/judge_runs.jsonl      written by run_judge.py
  ratings/<name>.csv            one file per human rater: the rater sheet with the four score columns filled in
Writes:
  results/judge.md              the tables for the README and the paper

Usage:  python evaluation/summarise.py
"""

import csv
import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "evaluation" / "results" / "judge_runs.jsonl"
RATINGS = ROOT / "evaluation" / "ratings"
OUT = ROOT / "evaluation" / "results" / "judge.md"
CRITERIA = ["goal_of_question", "specific_details", "differentiation", "honest_framing"]
LEVEL = {"weak": 0, "medium": 1, "strong": 2}


def weighted_kappa(a: list[int], b: list[int], k: int = 5) -> float:
    """Cohen's kappa with quadratic weights for scores 1..k: 1 = perfect agreement, 0 = chance level."""
    n = len(a)
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x - 1][y - 1] += 1 / n
    pa = [sum(row) for row in obs]
    pb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[(i - j) ** 2 / (k - 1) ** 2 for j in range(k)] for i in range(k)]
    num = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k))
    den = sum(w[i][j] * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - num / den if den else 1.0


def compare(a: dict, b: dict) -> tuple[int, str, str, str]:
    """a, b: {(id, criterion): score}. Exact, within one point, and weighted kappa over the shared keys."""
    keys = sorted(set(a) & set(b))
    x, y = [a[k] for k in keys], [b[k] for k in keys]
    exact = sum(p == q for p, q in zip(x, y)) / len(keys)
    within = sum(abs(p - q) <= 1 for p, q in zip(x, y)) / len(keys)
    return len(keys), f"{exact:.0%}", f"{within:.0%}", f"{weighted_kappa(x, y):.2f}"


def load_runs(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_ratings() -> dict[str, dict]:
    raters = {}
    for f in sorted(RATINGS.glob("*.csv")) if RATINGS.exists() else []:
        scores = {}
        with f.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                for c in CRITERIA:
                    if (row.get(c) or "").strip():
                        scores[(row["id"], c)] = int(row[c])
        if scores:
            raters[f.stem] = scores
    return raters


def main(path: Path = RUNS):
    global OUT
    if path.name == "judge_runs_v2.jsonl":
        OUT = OUT.with_name("judge_v2.md")
    if not path.exists():
        sys.exit("No judge runs yet. Run: python evaluation/run_judge.py")
    rows = load_runs(path)
    agree = [r for r in rows if r["test"] == "agreement"]
    fair = [r for r in rows if r["test"] == "fairness"]
    out = ["# Judge evaluation results" + (" (judge v2)" if OUT.name == "judge_v2.md" else " (judge v1)"), ""]
    models = sorted({r["model"] for r in rows})
    out += [f"Judge model(s): {', '.join(models)} · commit {rows[-1]['commit']} · {rows[-1]['time'][:10]}", ""]

    # Test 2: consistency over the runs
    by_item = defaultdict(dict)
    for r in agree:
        by_item[r["id"]][r["run"]] = r["scores"]
    full = {i: runs for i, runs in by_item.items() if len(runs) >= 2}
    if full:
        same = [len({runs[k][c] for k in runs}) == 1 for runs in full.values() for c in CRITERIA]
        out += ["## Test 2: consistency", "",
                f"{len(full)} answers judged {max(len(r) for r in full.values())} times. "
                f"Identical score in every run: **{sum(same) / len(same):.0%}** of {len(same)} answer-criterion scores.", ""]

    # Test 1: agreement with humans (run 1 = what a user sees)
    judge1 = {(r["id"], c): r["scores"][c] for r in agree if r["run"] == 1 for c in CRITERIA if c in r["scores"]}
    raters = load_ratings()
    out += ["## Test 1: agreement with human raters", ""]
    if raters:
        out += ["| Comparison | Scores | Exact | Within 1 point | Weighted kappa |", "|---|---|---|---|---|"]
        for name, scores in raters.items():
            out.append(f"| Judge vs {name} | " + " | ".join(map(str, compare(judge1, scores))) + " |")
        for (n1, s1), (n2, s2) in combinations(raters.items(), 2):
            out.append(f"| {n1} vs {n2} (human vs human) | " + " | ".join(map(str, compare(s1, s2))) + " |")
        out.append("")
    else:
        out += ["Waiting for the human ratings (evaluation/ratings/<name>.csv).", ""]

    # Free from test 1: ranking of the designed levels, and quotes
    if agree:
        level_avg = defaultdict(list)
        item_avg, item_q, item_level = {}, {}, {}
        for r in agree:
            if r["run"] == 1:
                avg = mean(r["scores"].values())
                level_avg[r["designed"]].append(avg)
                item_avg[r["id"]], item_q[r["id"]], item_level[r["id"]] = avg, r["q"], r["designed"]
        pairs = [(a, b) for a, b in combinations(item_avg, 2)
                 if item_q[a] == item_q[b] and item_level[a] != item_level[b]]
        right = sum((item_avg[a] - item_avg[b]) * (LEVEL[item_level[a]] - LEVEL[item_level[b]]) > 0 for a, b in pairs)
        quotes = sum(r["quotes_found"] for r in agree) / max(sum(r["criteria"] for r in agree), 1)
        out += ["## Designed quality and quotes", "",
                "| Designed level | Answers | Mean judge score (1-5) |", "|---|---|---|"]
        for lvl in ("strong", "medium", "weak"):
            if level_avg[lvl]:
                out.append(f"| {lvl} | {len(level_avg[lvl])} | {mean(level_avg[lvl]):.2f} |")
        out += ["", f"Answers to the same question ranked in the designed order: **{right}/{len(pairs)}** pairs.",
                f"Quotes found word for word in the answer: **{quotes:.0%}**.", ""]

    # Test 3: fairness
    if fair:
        out += ["## Test 3: fairness to second-language speakers", "",
                "Same content, two versions. Difference = fluent minus second-language (mean of the four criteria).", "",
                "| Filler cleaning | Pairs | Mean difference | Pairs with the same scores | Tips about fluency or grammar |",
                "|---|---|---|---|---|"]
        for clean in (True, False):
            v = defaultdict(dict)
            tips = 0
            for r in fair:
                if r["clean"] == clean:
                    v[r["id"]][r["version"]] = r["scores"]
                    tips += r["fluency_tips"]
            done = [p for p in v.values() if len(p) == 2]
            if not done:
                continue
            diffs = [mean(p["fluent"].values()) - mean(p["second_language"].values()) for p in done]
            same = sum(p["fluent"] == p["second_language"] for p in done)
            out.append(f"| {'on (as in the app)' if clean else 'off'} | {len(done)} | {mean(diffs):+.2f} | {same}/{len(done)} | {tips} |")
        out.append("")

    OUT.write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    print(f"\nSaved in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RUNS)
