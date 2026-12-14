"""The knowledge base: short passages from the course slides and official career guides.

Search is BM25, written in plain Python, so it needs no extra library and no
API key. BM25 gives a rare word (like "STAR" or "perfectionist") much more
weight than a common one (like "job"), and stops long passages from winning
just because they are long.

The knowledge base is used in three places:
  1. the prep sheet ("From the course and official guides"),
  2. the judge, whose tips must name the passage they are based on,
  3. the "Ask the coach" page, which answers questions from the passages only.
"""

import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "knowledge" / "kb.json"

STOPWORDS = set("""a an and are as at be but by can do does for from have how i if in is it its me my of on or
our so that should would could about there then much many did get just the their them they this to was we what when where which who why will with you your
i u je su se na za da od do kao ili ali što kako koji koja koje biti sam smo ste""".split())


def _fold(text: str) -> str:
    """Lower case and remove accents, so 'životopis' and 'zivotopis' match."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def _stem(word: str) -> str:
    """A very light English stemmer: 'interviews' -> 'interview', 'skills' -> 'skill'."""
    for suffix in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", _fold(text))
    return [_stem(w) for w in words if w not in STOPWORDS and len(w) > 1]


MIN_SCORE = 4.0  # below this, a passage is only loosely related to the question


@dataclass
class Hit:
    passage: dict
    score: float


class KnowledgeBase:
    def __init__(self, data: dict, k1: float = 1.5, b: float = 0.75):
        self.sources = {s["id"]: s for s in data["sources"]}
        self.passages = data["passages"]
        self.by_id = {p["id"]: p for p in self.passages}
        self.k1, self.b = k1, b
        # Title and keywords count twice: they say what a passage is about.
        self.docs = [tokenize(f"{p['title']} {p['title']} {' '.join(p['keywords'])} {' '.join(p['keywords'])} {p['text']}")
                     for p in self.passages]
        self.lengths = [len(d) for d in self.docs]
        self.avg_len = sum(self.lengths) / len(self.docs)
        self.tf = [Counter(d) for d in self.docs]
        df = Counter(w for d in self.docs for w in set(d))
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    @classmethod
    def load(cls, path: Path = KB_PATH) -> "KnowledgeBase":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def _score(self, query: list[str], i: int) -> float:
        tf, length, total = self.tf[i], self.lengths[i], 0.0
        for w in set(query):
            if w in tf:
                f = tf[w]
                total += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg_len))
        return total

    def search(self, query: str, k: int = 3, topics: set[str] | None = None) -> list[Hit]:
        q = tokenize(query)
        hits = [Hit(p, self._score(q, i)) for i, p in enumerate(self.passages)
                if topics is None or p["topic"] in topics]
        hits = [h for h in hits if h.score > 0]
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]

    def for_criteria(self, criteria: list[str]) -> list[dict]:
        """Passages linked to rubric criteria (the 'criteria' field in kb.json)."""
        wanted = set(criteria)
        return [p for p in self.passages if wanted & set(p.get("criteria", []))]

    def source_label(self, passage: dict) -> str:
        s = self.sources[passage["source"]]
        return f"{s['short']}, {passage['where']}"

    def tag(self, pid: str) -> str:
        """A short, readable tag for a passage id, e.g. 'course slides, slide 22' or 'MIT Career Advising'."""
        p = self.by_id.get(pid)
        if not p:
            return ""
        s = self.sources[p["source"]]
        if s["type"] == "course":
            return f"course, {p['where']}"
        if s["type"] == "own":
            return "my critical review"
        return s["short"].split(":")[0]

    def readable(self, text: str) -> str:
        """Replace ids like [K08] or [K29, K41] in model text with readable tags like (📚 course, slide 19).

        Each source is tagged only the first time it appears in the text, so the text stays easy to read.
        """
        seen: set[str] = set()

        def swap(m):
            ids = [i.strip() for i in m.group(1).split(",")]
            new = [i for i in ids if i in self.by_id and i not in seen]
            seen.update(new)
            tags = list(dict.fromkeys(self.tag(i) for i in new))
            return f" (📚 {'; '.join(tags)})" if tags else ""
        return re.sub(r"\s*\[(K\d+(?:\s*,\s*K\d+)*)\]", swap, text)

    def as_prompt(self, passages: list[dict]) -> str:
        """Numbered passages for a model prompt, e.g. '[K50] The STAR method (MIT ...): ...'."""
        return "\n".join(f"[{p['id']}] {p['title']} ({self.source_label(p)}; {p['kind']}): {p['text']}" for p in passages)


def select_for_conversation(kb: KnowledgeBase, scenario: dict, transcript: list[dict] | None = None, k: int = 8) -> list[dict]:
    """Pick the passages a judge or prep sheet should see for this conversation.

    The questions asked (and the answers, if any) find passages by meaning of words;
    the rubric criteria add the passages written for those criteria. Fixed order, no duplicates.
    """
    chosen: list[dict] = []
    for q in scenario.get("questions", []):  # the best passage for each question first, so the mix stays broad
        hits = kb.search(q, k=1)
        if hits and hits[0].score >= MIN_SCORE and hits[0].passage not in chosen:
            chosen.append(hits[0].passage)
    text = " ".join(scenario.get("questions", []))
    if transcript:
        text += " " + " ".join(t["text"] for t in transcript)
    text += " " + scenario.get("job_ad", "")[:600]
    for h in kb.search(text, k=k):
        if len(chosen) >= k:
            break
        if h.passage not in chosen:
            chosen.append(h.passage)
    rubric = scenario.get("rubric", [])
    for c in rubric:  # the sources a rubric criterion names, then any passage written for it
        named = [kb.by_id[i] for i in c.get("sources", []) if i in kb.by_id]
        linked = named or kb.for_criteria([c["id"]])
        if linked and not any(p in chosen for p in linked):
            chosen.append(linked[0])
    return chosen[: k + len(rubric)]
