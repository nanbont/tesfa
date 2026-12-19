"""Compare judge v1 and judge v2 on the same frozen test set and the same human ratings.

Reads results/judge_runs.jsonl (v1) and results/judge_runs_v2.jsonl (v2).
Writes results/judge_v1_v2.md.

Usage:  python evaluation/compare_judges.py
"""

import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summarise import CRITERIA, ROOT, compare, load_ratings, load_runs  # noqa: E402

RESULTS = ROOT / "evaluation" / "results"
OUT = RESULTS / "judge_v1_v2.md"


def numbers(rows: list[dict], raters: dict) -> dict:
    agree = [r for r in rows if r["test"] == "agreement"]
    first = {(r["id"], c): r["scores"][c] for r in agree if r["run"] == 1 for c in CRITERIA if c in r["scores"]}
    by_item = defaultdict(dict)
    for r in agree:
        by_item[r["id"]][r["run"]] = r["scores"]
    same = [len({runs[k][c] for k in runs}) == 1 for runs in by_item.values() if len(runs) >= 2 for c in CRITERIA]
    level = defaultdict(list)
    for r in agree:
        if r["run"] == 1:
            level[r["designed"]].append(mean(r["scores"].values()))
    fair = defaultdict(dict)
    for r in rows:
        if r["test"] == "fairness" and r["clean"]:
            fair[r["id"]][r["version"]] = mean(r["scores"].values())
    diffs = [p["fluent"] - p["second_language"] for p in fair.values() if len(p) == 2]
    out = {"mean": mean(first.values()) if first else 0.0,
           "identical": sum(same) / len(same) if same else 0.0,
           "levels": {k: mean(v) for k, v in level.items()},
           "fair": mean(diffs) if diffs else None}
    for name, scores in raters.items():
        n, exact, within, kappa = compare(first, scores)
        keys = set(first) & set(scores)
        higher = sum(first[k] > scores[k] for k in keys)
        lower = sum(first[k] < scores[k] for k in keys)
        out[name] = (exact, within, kappa, higher, lower)
    return out


def main():
    raters = load_ratings()
    files = {"v1": RESULTS / "judge_runs.jsonl", "v2": RESULTS / "judge_runs_v2.jsonl"}
    missing = [v for v, f in files.items() if not f.exists()]
    if missing:
        sys.exit(f"Missing results for {', '.join(missing)}. Run: python evaluation/run_judge.py")
    res = {v: numbers(load_runs(f), raters) for v, f in files.items()}
    lines = ["# Judge v1 and judge v2 on the same test set", "",
             "| Measure | Judge v1 | Judge v2 |", "|---|---|---|",
             f"| Mean score (humans: " + ", ".join(f"{n} {mean(s.values()):.2f}" for n, s in raters.items()) + ") | "
             + " | ".join(f"{res[v]['mean']:.2f}" for v in files) + " |"]
    for name in raters:
        for i, label in enumerate(["same score", "within 1 point", "weighted kappa"]):
            lines.append(f"| vs {name}: {label} | " + " | ".join(str(res[v][name][i]) for v in files) + " |")
        lines.append(f"| vs {name}: judge higher / lower | " + " | ".join(f"{res[v][name][3]} / {res[v][name][4]}" for v in files) + " |")
    for lvl in ("strong", "medium", "weak"):
        lines.append(f"| Mean score, {lvl} answers | " + " | ".join(f"{res[v]['levels'].get(lvl, 0):.2f}" for v in files) + " |")
    lines.append("| Identical in all three runs | " + " | ".join(f"{res[v]['identical']:.0%}" for v in files) + " |")
    lines.append("| Fairness: fluent minus second-language | " + " | ".join(
        f"{res[v]['fair']:+.2f}" if res[v]["fair"] is not None else "–" for v in files) + " |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
