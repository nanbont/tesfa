"""Compare the ways of searching the knowledge base: keyword (BM25), meaning (ChromaDB), an equal merge of both
(reciprocal rank fusion), and what Tesfa uses: meaning first, keyword matches after.

30 test questions in English, Croatian and Italian, each with the passages a
good answer should come from (evaluation/retrieval_questions.json). Most
questions avoid the exact words of the passage on purpose, like a real
student would ask.

For each method the script reports:
  - hit@3: share of questions where a correct passage is in the top 3
    (the coach and the prep sheet use the top 3);
  - MRR: mean reciprocal rank (1 if a correct passage is first, 1/2 if second...);
  - the same split by language.
It also prints the similarity of the best passage, to check MIN_SIMILARITY.

Usage (needs GEMINI_API_KEY in .env for the meaning and hybrid columns):
    python evaluation/retrieval.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

from tesfa import vectors  # noqa: E402
from tesfa.knowledge import KnowledgeBase  # noqa: E402

# Default: the 30 questions of the first test. Another file can be given, e.g. the coach questions:
#   python evaluation/retrieval.py evaluation/retrieval_questions_coach.json
QUESTIONS_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "evaluation" / "retrieval_questions.json"
QUESTIONS = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))


def rank_of_first_correct(hits, expected) -> int | None:
    for i, h in enumerate(hits, 1):
        if h.passage["id"] in expected:
            return i
    return None


def evaluate(name, search):
    rows = []
    for item in QUESTIONS:
        hits = search(item["q"])
        rank = rank_of_first_correct(hits, set(item["expected"]))
        rows.append((item["lang"], rank, hits[0].similarity if hits else None))
    return name, rows


def summary(rows, lang=None):
    picked = [r for r in rows if lang is None or r[0] == lang]
    hit3 = sum(1 for _, rank, _ in picked if rank and rank <= 3) / len(picked)
    mrr = sum(1 / rank for _, rank, _ in picked if rank) / len(picked)
    return hit3, mrr


def main():
    kb = KnowledgeBase.load()
    results = [evaluate("keyword (BM25)", lambda q: kb.keyword_search(q, k=10))]
    index = vectors.build(kb.passages, embed=vectors.patient(vectors.gemini_embedder()))
    if index is None:
        print("No embedding model available (set GEMINI_API_KEY). Showing keyword search only.\n")
    else:
        kb.use_vectors(index)
        results.append(evaluate("meaning (ChromaDB)", lambda q: kb.meaning_search(q, k=10)))
        results.append(evaluate("fusion (RRF)", lambda q: kb.fusion_search(q, k=10)))
        results.append(evaluate("Tesfa (meaning first)", lambda q: kb.search(q, k=10)))

    langs = ["en", "hr", "it"]
    print(f"{len(QUESTIONS)} questions · hit@3 / MRR\n")
    print(f"{'method':<24}{'all':>14}" + "".join(f"{lang:>14}" for lang in langs))
    for name, rows in results:
        cells = [summary(rows)] + [summary(rows, lang) for lang in langs]
        print(f"{name:<24}" + "".join(f"{h * 100:>8.0f}% {m:.2f}" for h, m in cells))

    if index is not None:
        sims = [s for _, rank, s in results[1][1] if s is not None]
        if sims:
            print(f"\nBest-passage similarity: min {min(sims):.2f}, median {sorted(sims)[len(sims) // 2]:.2f}, max {max(sims):.2f}")
        off_topic = ["What is the capital of France?", "Recipe for chocolate cake", "Kako popraviti bicikl?"]
        best = [kb.vectors.query(q, k=1)[0][1] for q in off_topic]
        print("Off-topic questions, best similarity: " + ", ".join(f"{s:.2f}" for s in best)
              + "  (MIN_SIMILARITY should sit between these and the values above)")


if __name__ == "__main__":
    main()
