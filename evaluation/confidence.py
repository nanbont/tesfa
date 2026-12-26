"""95% confidence intervals for the main results in the project documentation.

Shares (for example 78 of 80 questions) get a Wilson interval. The agreement of the judge with
each rater and the fairness difference get a bootstrap interval: the 24 answers (or the 12 pairs)
are drawn again with replacement 2,000 times, so the four scores of one answer stay together.
Needs no API key; it reads the saved judge results and the human ratings.

Usage:  python evaluation/confidence.py
"""

import json
import random
import sys
from collections import defaultdict
from math import sqrt
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summarise import CRITERIA, ROOT, compare, load_ratings  # noqa: E402

RESULTS = ROOT / "evaluation" / "results"
OUT = RESULTS / "confidence.md"
DRAWS = 2000


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


def kappa(a: dict, b: dict) -> float:
    return float(compare(a, b)[3])


def resample(scores: dict, chosen: list[str]) -> dict:
    """The scores of the chosen answers; an answer drawn twice counts twice."""
    return {(f"{i}#{n}", c): scores[(i, c)] for n, i in enumerate(chosen) for c in CRITERIA if (i, c) in scores}


def kappa_interval(a: dict, b: dict, rng: random.Random) -> tuple[float, float, float]:
    ids = sorted({i for i, _ in set(a) & set(b)})
    draws = sorted(kappa(resample(a, s), resample(b, s)) for s in ([rng.choice(ids) for _ in ids] for _ in range(DRAWS)))
    return kappa(a, b), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def main():
    rng = random.Random(7)
    rows = [json.loads(line) for line in (RESULTS / "judge_runs_v2.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    agree = [r for r in rows if r["test"] == "agreement"]
    first = {(r["id"], c): r["scores"][c] for r in agree if r["run"] == 1 for c in CRITERIA if c in r["scores"]}
    raters = load_ratings()
    lines = ["# 95% confidence intervals (judge v2)", "", "| Result | Value | 95% interval | Method |", "|---|---|---|---|"]
    for name, scores in raters.items():
        k, lo, hi = kappa_interval(first, scores, rng)
        lines.append(f"| Judge vs {name}: weighted kappa | {k:.2f} | {lo:.2f} to {hi:.2f} | bootstrap over answers |")
    if len(raters) == 2:
        a, b = raters.values()
        k, lo, hi = kappa_interval(a, b, rng)
        lines.append(f"| Rater A vs rater B: weighted kappa | {k:.2f} | {lo:.2f} to {hi:.2f} | bootstrap over answers |")
    by_item = defaultdict(dict)
    for r in agree:
        by_item[r["id"]][r["run"]] = r["scores"]
    same = [len({runs[k][c] for k in runs}) == 1 for runs in by_item.values() if len(runs) >= 2 for c in CRITERIA]
    lo, hi = wilson(sum(same), len(same))
    lines.append(f"| Identical scores in three runs | {sum(same)}/{len(same)} ({sum(same) / len(same):.0%}) | {lo:.0%} to {hi:.0%} | Wilson |")
    fair = defaultdict(dict)
    for r in rows:
        if r["test"] == "fairness" and r["clean"]:
            fair[r["id"]][r["version"]] = mean(r["scores"].values())
    diffs = [p["fluent"] - p["second_language"] for p in fair.values() if len(p) == 2]
    if diffs:
        boot = sorted(mean(rng.choices(diffs, k=len(diffs))) for _ in range(DRAWS))
        lines.append(f"| Fluent minus second-language (scale 1 to 5) | {mean(diffs):+.2f} | {boot[int(0.025 * DRAWS)]:+.2f} to "
                     f"{boot[int(0.975 * DRAWS) - 1]:+.2f} | bootstrap over pairs |")
    for label, k, n in [("Answer pairs ranked in the designed order", 37, 37),
                        ("Retrieval, final 103 passages: meaning search, correct passage in top 3", 28, 30),
                        ("Retrieval, final 103 passages: keyword search, correct passage in top 3", 11, 30),
                        ("Retrieval, first 37 passages: meaning search, correct passage in top 3", 29, 30),
                        ("Retrieval, first 37 passages: keyword search, correct passage in top 3", 13, 30),
                        ("Coach: answered from a correct source", 78, 80),
                        ("Coach: off-topic questions refused", 15, 15)]:
        lo, hi = wilson(k, n)
        lines.append(f"| {label} | {k}/{n} ({k / n:.0%}) | {lo:.0%} to {hi:.0%} | Wilson |")
    lines += ["", "The other counts come from results/judge_v2.md, results/retrieval.md and results/coach_test.md."]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
