"""The knowledge base: short passages from the course slides and official career guides.

Search is hybrid, with two parts:
  - Keyword search (BM25), written in plain Python. BM25 gives a rare word
    (like "STAR" or "perfectionist") much more weight than a common one (like
    "job"), and stops long passages from winning just because they are long.
  - Meaning-based search with ChromaDB (vectors.py), which also finds passages
    that use other words, or another language, for the same idea.
Tesfa ranks by meaning first, and fills any free places with keyword matches.
This order was chosen from the test in evaluation/retrieval.py: on 30
questions in English, Croatian and Italian, meaning search found a correct
passage in the top 3 for 93% of questions, keyword search for 43% (0% in
Italian), and an equal merge of both (reciprocal rank fusion) for 90%.
Without an embedding model (no key, demo mode, quota), keyword search works
alone, exactly as before.

The knowledge base is used in three places:
  1. the prep sheet ("From the course and official guides"),
  2. the judge, whose tips must name the passage they are based on,
  3. the "Ask the coach" page, which answers questions from the passages only.
"""

import json
import logging
import math
import os
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger("tesfa.knowledge")

KB_PATH = Path(__file__).resolve().parent.parent / "knowledge" / "kb.json"

STOPWORDS = set("""a an and are as at be but by can do does for from have how i if in is it its me my of on or
our so that should would could about there then much many did get just the their them they this to was we what when where which who why will with you your
i u je su se na za da od do kao ili ali što kako koji koja koje biti sam smo ste li ce će mi te ne o s sa
zašto gdje kada kad tko ti bio bila bilo kojem kojoj kojeg moj moja tvoj tvoja
il lo la le gli un una uno di da del della dei delle al alla nel nella sul con per tra fra che chi come
cosa si ci non mi ti ne ma e è o se anche più molto perché dove quando quale sono hai ho""".split())  # English, Croatian and Italian small words


def _fold(text: str) -> str:
    """Lower case and remove accents, so 'životopis' and 'zivotopis' match."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


# The words are compared after accents are removed, so the list must be folded too ("zašto" -> "zasto").
STOPWORDS = {_fold(w) for w in STOPWORDS}


def _stem(word: str) -> str:
    """A very light English stemmer: 'interviews' -> 'interview', 'skills' -> 'skill'."""
    for suffix in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", _fold(text))
    return [_stem(w) for w in words if w not in STOPWORDS and len(w) > 1]


MIN_SCORE = 4.0  # BM25: below this, a passage is only loosely related to the question
# Meaning search: cosine similarity at which a passage counts as related. Check it with evaluation/retrieval.py.
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", "0.62"))  # first test: related 0.64-0.82, off-topic 0.47-0.58
RRF_K = 60  # standard constant for reciprocal rank fusion


@dataclass
class Hit:
    passage: dict
    score: float  # BM25 score (0 if only the meaning search found it)
    similarity: float | None = None  # cosine similarity from the meaning search, if it ran


def is_relevant(hit: Hit) -> bool:
    """Related enough to answer from: a strong keyword match or a close match in meaning."""
    return hit.score >= MIN_SCORE or (hit.similarity or 0.0) >= MIN_SIMILARITY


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
        self.vectors = None  # set by use_vectors(); None = keyword search only
        self.fallbacks = 0  # how many times meaning search failed and keyword search was used alone

    def use_vectors(self, index) -> "KnowledgeBase":
        """Turn on meaning-based search with a vectors.VectorIndex (or None to keep keyword search only)."""
        self.vectors = index
        return self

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

    def keyword_search(self, query: str, k: int = 3, topics: set[str] | None = None) -> list[Hit]:
        q = tokenize(query)
        hits = [Hit(p, self._score(q, i)) for i, p in enumerate(self.passages)
                if topics is None or p["topic"] in topics]
        hits = [h for h in hits if h.score > 0]
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]

    def meaning_search(self, query: str, k: int = 3, topics: set[str] | None = None) -> list[Hit]:
        """Passages close in meaning, above MIN_SIMILARITY. Empty if the vector index is off or fails."""
        if self.vectors is None:
            return []
        try:
            found = self.vectors.query(query, k=max(k, 10), topics=topics)
        except Exception as error:  # quota, network: keyword search still works
            self.fallbacks += 1
            log.warning("meaning search failed (%s); keyword search only for this question", type(error).__name__)
            return []
        return [Hit(self.by_id[pid], 0.0, sim) for pid, sim in found if pid in self.by_id and sim >= MIN_SIMILARITY][:k]

    def search(self, query: str, k: int = 3, topics: set[str] | None = None) -> list[Hit]:
        """Meaning first, then keyword matches for any free places. Keyword only if meaning search is off or fails."""
        lexical = self.keyword_search(query, k=max(k, 10), topics=topics)
        semantic = self.meaning_search(query, k=k, topics=topics)
        if not semantic:
            return lexical[:k]
        by_meaning = {h.passage["id"]: h for h in semantic}
        for h in lexical:  # keep the keyword score on passages both searches found (used by is_relevant)
            if h.passage["id"] in by_meaning:
                by_meaning[h.passage["id"]].score = h.score
        hits = list(semantic)
        hits += [h for h in lexical if h.passage["id"] not in by_meaning]
        return hits[:k]

    def fusion_search(self, query: str, k: int = 3, topics: set[str] | None = None) -> list[Hit]:
        """Both rankings merged equally with reciprocal rank fusion. Kept for the comparison in evaluation/retrieval.py."""
        lexical = self.keyword_search(query, k=max(k, 10), topics=topics)
        if self.vectors is None:
            return lexical[:k]
        semantic = self.meaning_search(query, k=max(k, 10), topics=topics)
        fused: dict[str, float] = {}
        merged: dict[str, Hit] = {}
        for rank, h in enumerate(lexical):
            pid = h.passage["id"]
            fused[pid] = fused.get(pid, 0.0) + 1 / (RRF_K + rank + 1)
            merged[pid] = Hit(h.passage, h.score)
        for rank, h in enumerate(semantic):
            pid = h.passage["id"]
            fused[pid] = fused.get(pid, 0.0) + 1 / (RRF_K + rank + 1)
            merged.setdefault(pid, Hit(h.passage, 0.0)).similarity = h.similarity
        order = sorted(fused, key=lambda pid: fused[pid], reverse=True)
        return [merged[pid] for pid in order[:k]]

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


# The topics the judge and the prep sheet use for interviews. The passages added in phase 12
# (online interviews, cover letters, LinkedIn profiles, salary...) are for the coach; keeping them out
# here means the judge sees the same passages as in its evaluation.
INTERVIEW_SOURCES_TOPICS = {"interview", "classic_questions", "behavioural", "cv", "course", "linkedin",
                            "context", "creativity"}
INTERVIEW_TOPICS = {"interview", "classic_questions", "behavioural", "cv", "course", "linkedin"}  # not for own situations


def _for_own_situation(kb: KnowledgeBase, scenario: dict, transcript: list[dict] | None, k: int) -> list[dict]:
    """An own situation (asking a manager for fewer hours, talking to a roommate) is not a job interview.

    It gets only the passages that clearly fit it. Interview advice (such as the five-year question) is
    left out. If nothing fits, it gets none, and the advice is shown as general advice without a source.
    """
    text = " ".join([scenario.get("situation", "")] + scenario.get("questions", []))
    if transcript:
        text += " " + " ".join(t["text"] for t in transcript)
    chosen = []
    for h in kb.search(text, k=k):
        if len(chosen) >= k:
            break
        if is_relevant(h) and h.passage["topic"] not in INTERVIEW_TOPICS and h.passage not in chosen:
            chosen.append(h.passage)
    return chosen[:k]


def select_for_conversation(kb: KnowledgeBase, scenario: dict, transcript: list[dict] | None = None, k: int = 8) -> list[dict]:
    """Pick the passages a judge or prep sheet should see for this conversation.

    The questions asked (and the answers, if any) find passages by meaning of words;
    the rubric criteria add the passages written for those criteria. Fixed order, no duplicates.
    """
    if scenario.get("kind") == "custom":
        return _for_own_situation(kb, scenario, transcript, k)
    chosen: list[dict] = []
    for q in scenario.get("questions", []):  # the best passage for each question first, so the mix stays broad
        hits = kb.search(q, k=1, topics=INTERVIEW_SOURCES_TOPICS)
        if hits and is_relevant(hits[0]) and hits[0].passage not in chosen:
            chosen.append(hits[0].passage)
    text = " ".join(scenario.get("questions", []))
    if transcript:
        text += " " + " ".join(t["text"] for t in transcript)
    text += " " + scenario.get("job_ad", "")[:600]
    for h in kb.search(text, k=k, topics=INTERVIEW_SOURCES_TOPICS):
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
