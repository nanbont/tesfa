"""Meaning-based search over the knowledge base, with ChromaDB.

Keyword search (BM25, in knowledge.py) finds passages that share words with
the question. It misses a passage that says the same thing in other words,
for example "How do I seem confident?" and a passage about "power cues".
It also misses questions in Croatian or Italian, because the passages are in
English.

Here every passage is turned into an embedding (a list of numbers that
captures its meaning) and stored in ChromaDB. A question is embedded the same
way, and ChromaDB returns the passages closest in meaning. The embedding
model is multilingual, so a Croatian question can find an English passage.

ChromaDB runs inside the app (no server) and keeps its data in a folder, so
the passages are embedded only once: again only when kb.json or the
embedding model changes.

If the embedding model cannot be reached, the app simply keeps using keyword
search. Nothing breaks.
"""

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import Callable

log = logging.getLogger("tesfa.vectors")

Embedder = Callable[[list[str]], list[list[float]]]  # texts in, one vector per text out

DB_PATH = Path(__file__).resolve().parent.parent / "knowledge" / ".chroma"
COLLECTION = "tesfa_kb"


def gemini_embedder(model: str | None = None, timeout: float = 20.0) -> Embedder | None:
    """Gemini's multilingual embedding model, through the same OpenAI-compatible API as the chat models.

    Returns None when no key is set, so the app falls back to keyword search.
    """
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None
    from openai import OpenAI

    client = OpenAI(api_key=key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                    timeout=timeout, max_retries=1)
    name = model or os.getenv("EMBED_MODEL", "gemini-embedding-001")

    def embed(texts: list[str]) -> list[list[float]]:
        vectors = []
        for start in range(0, len(texts), 50):  # small batches keep each request well under the limits
            reply = client.embeddings.create(model=name, input=texts[start:start + 50])
            # Results come back in the order of the input. (Gemini does not always fill in "index", so do not sort by it.)
            vectors += [d.embedding for d in reply.data]
        return vectors

    embed.model_name = name
    return embed


def patient(embed: Embedder | None, waits: tuple[int, ...] = (20, 40, 65)) -> Embedder | None:
    """For the evaluation scripts only: on a quota error (429), wait and try again instead of giving up.

    The app does not use this. A user should not wait a minute, so there the keyword search takes over.
    """
    if embed is None:
        return None
    import time

    def wrapped(texts: list[str]) -> list[list[float]]:
        for wait in (*waits, None):
            try:
                return embed(texts)
            except Exception as error:
                if wait is None or "429" not in str(error) and "RateLimit" not in type(error).__name__:
                    raise
                print(f"embedding quota reached, waiting {wait} s")
                time.sleep(wait)

    wrapped.model_name = getattr(embed, "model_name", "custom")
    return wrapped


def passage_text(p: dict) -> str:
    """What gets embedded: the title says what the passage is about, the keywords add other words for it."""
    return f"{p['title']}. {p['text']} Keywords: {', '.join(p['keywords'])}"


def _fingerprint(passages: list[dict], model_name: str) -> str:
    raw = json.dumps([[p["id"], passage_text(p)] for p in passages], ensure_ascii=False) + model_name
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class VectorIndex:
    """The passages, embedded and stored in a ChromaDB collection."""

    def __init__(self, passages: list[dict], embed: Embedder, path: Path | None = DB_PATH):
        import chromadb

        self.embed = embed
        # The same question is embedded only once, and the vectors are kept on disk next to the index,
        # so running an evaluation again costs no embedding calls for questions already seen.
        self._asked_file = Path(path) / "questions.json" if path else None
        self._asked: dict[str, list[float]] = {}
        if self._asked_file and self._asked_file.exists():
            try:
                self._asked = json.loads(self._asked_file.read_text(encoding="utf-8"))
            except ValueError:
                self._asked = {}
        self.client = chromadb.PersistentClient(path=str(path)) if path else chromadb.EphemeralClient()
        model_name = getattr(embed, "model_name", "custom")
        stamp = _fingerprint(passages, model_name)
        try:
            col = self.client.get_collection(COLLECTION)
            if (col.metadata or {}).get("fingerprint") == stamp and col.count() == len(passages):
                self.collection = col  # already embedded: no API call needed
                log.info("vector index loaded from disk (%d passages)", col.count())
                return
            self.client.delete_collection(COLLECTION)  # kb.json or the model changed: build again
        except Exception:
            pass  # no collection yet
        # cosine distance: only the direction of the vectors matters, not their length
        self.collection = self.client.create_collection(
            COLLECTION, metadata={"fingerprint": stamp, "model": model_name, "hnsw:space": "cosine"})
        self.collection.add(ids=[p["id"] for p in passages],
                            embeddings=embed([passage_text(p) for p in passages]),
                            metadatas=[{"topic": p["topic"], "source": p["source"]} for p in passages])
        log.info("vector index built with %s (%d passages)", model_name, len(passages))

    def query(self, text: str, k: int = 10, topics: set[str] | None = None) -> list[tuple[str, float]]:
        """The k passages closest in meaning, as (id, similarity) with similarity from -1 to 1 (1 = same meaning)."""
        where = {"topic": {"$in": sorted(topics)}} if topics else None
        k = min(k, self.collection.count())
        name = f"{getattr(self.embed, 'model_name', 'custom')}|{text}"
        if name not in self._asked:
            self._asked[name] = self.embed([text])[0]
            if self._asked_file:
                try:
                    self._asked_file.write_text(json.dumps(self._asked), encoding="utf-8")
                except OSError:
                    pass
        res = self.collection.query(query_embeddings=[self._asked[name]], n_results=k, where=where)
        return [(pid, 1.0 - dist) for pid, dist in zip(res["ids"][0], res["distances"][0])]


def build(passages: list[dict], embed: Embedder | None = None, path: Path | None = DB_PATH) -> VectorIndex | None:
    """The index, or None if it cannot be built (no key, no network, quota). The app then uses keyword search only."""
    if os.getenv("VECTOR_SEARCH", "on").lower() == "off":
        return None
    embed = embed or gemini_embedder()
    if embed is None:
        return None
    try:
        return VectorIndex(passages, embed, path)
    except Exception as error:  # never stop the app because of the index
        from .llm import _reason
        log.warning("vector search is off for now: %s %s; using keyword search only", type(error).__name__, _reason(error))
        return None
