"""Test Ask the coach the way a user meets it: does it answer from a right passage, or refuse?

The questions are in evaluation/coach_questions.json: 80 in-scope questions in English, Croatian
and Italian, each with the passages a good answer should come from, and 15 out-of-scope questions
(weather, recipes, football, buses) that the coach should refuse.

For each question the coach's own retrieval (coach.find, the passages it would answer from) is checked:
  - in scope:      answered from a right passage / answered, but not from a right passage / refused
  - out of scope:  refused correctly / answered anyway
Two knowledge bases are compared: "before" (the first 51 passages, ids below K100) and "after"
(all passages), so the effect of the new passages is visible. Each is tested with keyword search
alone and with Tesfa's search (meaning first), which needs GEMINI_API_KEY.

Usage:
    python evaluation/coach_test.py
The result is also written to evaluation/results/coach_test.md.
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

from tesfa import coach, vectors  # noqa: E402
from tesfa.knowledge import KB_PATH, KnowledgeBase  # noqa: E402

DEFAULT = ROOT / "evaluation" / "coach_questions.json"
QUESTIONS = json.loads(DEFAULT.read_text(encoding="utf-8"))
OUT = ROOT / "evaluation" / "results" / "coach_test.md"
LANGS = ["en", "hr", "it"]


def knowledge(before: bool) -> KnowledgeBase:
    data = json.loads(Path(KB_PATH).read_text(encoding="utf-8"))
    if before:
        data["passages"] = [p for p in data["passages"] if int(p["id"][1:]) < 100]
    return KnowledgeBase(data)


def run(kb: KnowledgeBase) -> dict:
    res = {"right": [], "wrong": [], "refused": [], "out_refused": [], "out_answered": []}
    for item in QUESTIONS["in_scope"]:
        found = [h.passage["id"] for h in coach.find(kb, item["q"])]
        key = "refused" if not found else "right" if set(found) & set(item["expected"]) else "wrong"
        res[key].append(item)
    for item in QUESTIONS["out_of_scope"]:
        res["out_refused" if not coach.find(kb, item["q"]) else "out_answered"].append(item)
    return res


def pct(part, whole) -> str:
    return f"{len(part)}/{len(whole)} ({100 * len(part) / max(len(whole), 1):.0f}%)"


def main():
    global QUESTIONS, OUT
    if __name__ == "__main__" and len(sys.argv) > 1:
        qfile = Path(sys.argv[1])
        QUESTIONS = json.loads(qfile.read_text(encoding="utf-8"))
        OUT = ROOT / "evaluation" / "results" / f"{qfile.stem}.md"
    rows = []
    for label, before in (("before (51 passages)", True), ("after (all passages)", False)):
        kb = knowledge(before)
        rows.append((f"{label}, keyword search", run(kb)))
        path = ROOT / "evaluation" / ".chroma_before" if before else vectors.DB_PATH
        index = vectors.build(kb.passages, embed=vectors.patient(vectors.gemini_embedder()), path=path)
        if index is None:
            print("No embedding model (set GEMINI_API_KEY): keyword search only for", label)
            continue
        rows.append((f"{label}, Tesfa's search", run(kb.use_vectors(index))))

    ins, outs = QUESTIONS["in_scope"], QUESTIONS["out_of_scope"]
    lines = [f"# Ask the coach: {len(ins)} in-scope and {len(outs)} out-of-scope questions", "",
             "| Knowledge base and search | Answered from a right passage | Answered, wrong passage | Refused | "
             + " | ".join(f"Right, {lang}" for lang in LANGS) + " | Off-topic refused |",
             "|---|---|---|---|" + "---|" * len(LANGS) + "---|"]
    for name, r in rows:
        by_lang = [pct([x for x in r["right"] if x["lang"] == lang], [x for x in ins if x["lang"] == lang]) for lang in LANGS]
        lines.append(f"| {name} | {pct(r['right'], ins)} | {pct(r['wrong'], ins)} | {pct(r['refused'], ins)} | "
                     + " | ".join(by_lang) + f" | {pct(r['out_refused'], outs)} |")
    last = rows[-1][1]
    misses = last["wrong"] + last["refused"]
    if misses:
        lines += ["", f"Not answered from a right passage in the last row ({len(misses)}):"]
        lines += [f"- [{x['lang']}] {x['q']} (expected {', '.join(x['expected'])})" for x in misses]
    if last["out_answered"]:
        lines += ["", "Off-topic questions that were answered:"] + [f"- [{x['lang']}] {x['q']}" for x in last["out_answered"]]
    text = "\n".join(lines) + "\n"
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    print(f"Saved in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
