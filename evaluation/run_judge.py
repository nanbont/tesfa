"""Run the judge on the frozen evaluation set (tests 1, 2 and 3 in PLAN.md).

Test 1 and 2: each of the 24 answers in frozen/answers.json is judged 3 times.
Test 3: each of the 12 pairs in frozen/fairness_pairs.json is judged in both
versions, once with the filler cleaning (as in the app) and once without it.

Every judged item is one interview question plus one answer, from the
"classic questions" interview, with the example CV and job ad (Lena, Adria Apps).

Results are appended to results/judge_runs.jsonl, one line per judged item,
with the model, the date and the git commit. If the run stops (network,
quota), run it again: finished items are skipped.

Usage:  python evaluation/run_judge.py            (judge v2, the one the app uses)
        python evaluation/run_judge.py --v1       (judge v1, the first evaluation)
        python evaluation/run_judge.py --redo     (judge again the rows that used a backup model
                                                   or keyword search only, see the end of a run)
v1 results are in results/judge_runs.jsonl, v2 results in results/judge_runs_v2.jsonl.
About 170 judge calls. On Nebius this costs well under one euro.
"""

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

from tesfa import vectors  # noqa: E402
from tesfa.examples import EXAMPLE_CV, EXAMPLE_JOB_AD  # noqa: E402
from tesfa.judge import judge  # noqa: E402
from tesfa.knowledge import KnowledgeBase  # noqa: E402
from tesfa.llm import ChatModel, ModelUnavailable, config_from_env  # noqa: E402
from tesfa.scenarios import load_interviews, with_context  # noqa: E402

FROZEN = ROOT / "evaluation" / "frozen"
VERSION = "1" if "--v1" in sys.argv else "2"
OUT = ROOT / "evaluation" / "results" / ("judge_runs.jsonl" if VERSION == "1" else "judge_runs_v2.jsonl")
RUNS = 3
REDO = "--redo" in sys.argv


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def jobs():
    answers = json.loads((FROZEN / "answers.json").read_text(encoding="utf-8"))["items"]
    pairs = json.loads((FROZEN / "fairness_pairs.json").read_text(encoding="utf-8"))["pairs"]
    for run in range(1, RUNS + 1):
        for a in answers:
            yield {"test": "agreement", "id": a["id"], "q": a["q"], "run": run, "version": "", "clean": True,
                   "designed": a["designed"], "answer": a["answer"]}
    for p in pairs:
        for version in ("fluent", "second_language"):
            for clean in (True, False):
                yield {"test": "fairness", "id": p["id"], "q": p["q"], "run": 1, "version": version, "clean": clean,
                       "designed": p["level"], "answer": p[version]}


def key(j) -> str:
    return f"{j['test']}|{j['id']}|{j['run']}|{j['version']}|{j['clean']}"


def main():
    cfg = config_from_env("JUDGE")
    if cfg.provider == "mock":
        sys.exit("JUDGE_PROVIDER is mock. Set the judge model in .env first.")
    primary = f"{cfg.provider}:{cfg.model}"
    kept = []
    if OUT.exists():
        kept = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines() if line.strip()]
    if REDO:
        unclean = [r for r in kept if r["model"] != primary or r.get("keyword_only")]
        kept = [r for r in kept if r not in unclean]
        OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8")
        print(f"Judging again {len(unclean)} rows (backup model or keyword search only).")
    done = {key(r) for r in kept}
    scenario = with_context(load_interviews()["classic_questions"], EXAMPLE_CV, EXAMPLE_JOB_AD)
    questions = scenario["questions"]
    kb = KnowledgeBase.load()
    kb.use_vectors(vectors.build(kb.passages, embed=vectors.patient(vectors.gemini_embedder())))
    model = ChatModel(cfg)
    todo = [j for j in jobs() if key(j) not in done]
    print(f"Judge v{VERSION}: {cfg.provider}:{cfg.model} · {len(done)} done, {len(todo)} to go")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    stamp = commit()
    for n, j in enumerate(todo, 1):
        transcript = [{"speaker": "partner", "text": questions[j["q"] - 1]}, {"speaker": "user", "text": j["answer"]}]
        t0 = time.monotonic()
        before = kb.fallbacks
        try:
            fb = judge(scenario, transcript, model, kb, clean_fillers=j["clean"], version=VERSION)
        except ModelUnavailable as error:
            print(f"Stopped at {key(j)}: the judge is not available ({error}). Run the script again later.")
            break
        row = {**{k: v for k, v in j.items() if k != "answer"},
               "scores": {s["criterion"]: s["score"] for s in fb["scores"]},
               "model_scores": {s["criterion"]: s["model_score"] for s in fb["scores"]},
               "quotes_found": sum(s["quote_found"] for s in fb["scores"]), "criteria": len(fb["scores"]),
               "fluency_tips": sum(s["fluency_tip"] for s in fb["scores"]),
               "tips": {s["criterion"]: s["tip"] for s in fb["scores"]},
               "problems": fb["problems"], "model": "%s:%s" % model.last_used, "seconds": round(time.monotonic() - t0, 1),
               "keyword_only": kb.fallbacks > before, "judge_version": VERSION, "commit": stamp, "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with OUT.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"{n:>3}/{len(todo)}  {key(j):<40} {row['scores']}")
    rows = [json.loads(line) for line in OUT.read_text(encoding="utf-8").splitlines() if line.strip()]
    unclean = [key(r) for r in rows if r["model"] != primary or r.get("keyword_only")]
    if unclean:
        print(f"\n{len(unclean)} rows used a backup model or keyword search only: {', '.join(unclean)}")
        print("Run python evaluation/run_judge.py --redo to judge them again.")
    print(f"\nSaved in {OUT.relative_to(ROOT)}. Next: python evaluation/summarise.py {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
