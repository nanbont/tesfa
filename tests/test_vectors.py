"""Tests for the ChromaDB meaning search and the hybrid search (no API key: a small fake embedding model)."""

import pytest

from tesfa import coach, vectors
from tesfa.knowledge import KnowledgeBase, is_relevant

pytest.importorskip("chromadb")

# The fake model knows a few "meanings". A text gets the meaning of every trigger word in it, in any language,
# so "samopouzdano" (Croatian for "confidently") lands next to the passage about body language.
MEANINGS = {
    "confident": 0, "samopouzdan": 0, "body": 0, "posture": 0,
    "weakness": 1, "slabost": 1, "debolezza": 1,
    "star": 2, "situation": 2, "story": 2,
    "cv": 3, "zivotopis": 3, "curriculum": 3,
    "company": 4, "research": 4, "tvrtk": 4,
}
DIMS = 6


class FakeEmbedder:
    model_name = "fake-embedder"

    def __init__(self):
        self.calls = 0

    def __call__(self, texts):
        self.calls += 1
        out = []
        for text in texts:
            v = [0.0] * DIMS
            low = text.lower()
            for word, dim in MEANINGS.items():
                v[dim] += low.count(word)
            if not any(v):
                v[DIMS - 1] = 1.0  # "no known meaning"
            else:
                v[DIMS - 1] = len(low) / 400  # a long text with one trigger word is less about it than a short one
            out.append(v)
        return out


def kb_with_vectors(tmp_path, embed=None):
    kb = KnowledgeBase.load()
    return kb.use_vectors(vectors.VectorIndex(kb.passages, embed or FakeEmbedder(), tmp_path / "db"))


def test_index_is_built_once_and_loaded_from_disk(tmp_path):
    kb = KnowledgeBase.load()
    first = FakeEmbedder()
    vectors.VectorIndex(kb.passages, first, tmp_path / "db")
    assert first.calls >= 1
    again = FakeEmbedder()
    vectors.VectorIndex(kb.passages, again, tmp_path / "db")
    assert again.calls == 0  # nothing changed: no embedding calls, no quota used


def test_index_is_rebuilt_when_the_passages_change(tmp_path):
    kb = KnowledgeBase.load()
    vectors.VectorIndex(kb.passages, FakeEmbedder(), tmp_path / "db")
    changed = [dict(p) for p in kb.passages]
    changed[0]["text"] += " One more sentence."
    again = FakeEmbedder()
    index = vectors.VectorIndex(changed, again, tmp_path / "db")
    assert again.calls >= 1 and index.collection.count() == len(changed)


def test_meaning_search_finds_a_passage_without_shared_words(tmp_path):
    kb = kb_with_vectors(tmp_path)
    question = "Kako izgledati samopouzdano?"  # Croatian: "How do I look confident?"
    assert kb.keyword_search(question) == []  # no shared words: keyword search alone finds nothing
    hits = kb.search(question, k=3)
    assert hits and hits[0].similarity and is_relevant(hits[0])
    assert any("body" in (h.passage["title"] + h.passage["text"]).lower() for h in hits)


def test_fusion_keeps_strong_keyword_matches(tmp_path):
    kb = kb_with_vectors(tmp_path)
    top = [h.passage["id"] for h in kb.fusion_search("STAR method situation task action result", k=3)]
    assert "K50" in top


def test_a_failing_embedding_model_falls_back_to_keyword_search(tmp_path):
    kb = kb_with_vectors(tmp_path)

    def broken(_texts):
        raise RuntimeError("quota")
    kb.vectors.embed = broken
    hits = kb.search("STAR method", k=1)
    assert hits[0].passage["id"] == "K50" and hits[0].similarity is None


def test_coach_answers_an_italian_question_from_the_sources(tmp_path):
    kb = kb_with_vectors(tmp_path)
    question = "Qual è la mia più grande debolezza?"  # Italian: "What is my biggest weakness?"
    assert coach.find(KnowledgeBase.load(), question) == []  # keyword search alone: out of scope
    found = coach.find(kb, question)
    assert found and any("weakness" in h.passage["title"].lower() for h in found)


def test_build_returns_none_without_a_key_or_when_switched_off(tmp_path, monkeypatch):
    kb = KnowledgeBase.load()
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert vectors.build(kb.passages, path=tmp_path / "db") is None
    monkeypatch.setenv("VECTOR_SEARCH", "off")
    assert vectors.build(kb.passages, FakeEmbedder(), tmp_path / "db") is None


def test_build_never_raises(tmp_path, monkeypatch):
    monkeypatch.delenv("VECTOR_SEARCH", raising=False)

    def broken(_texts):
        raise RuntimeError("no network")
    assert vectors.build(KnowledgeBase.load().passages, broken, tmp_path / "db") is None


def test_gemini_embedder_keeps_input_order_even_without_index(monkeypatch):
    """Gemini's OpenAI-compatible API may leave "index" empty: the embedder must not sort by it."""
    from types import SimpleNamespace

    import openai

    class FakeClient:
        def __init__(self, **_kw):
            self.embeddings = SimpleNamespace(create=lambda model, input: SimpleNamespace(
                data=[SimpleNamespace(embedding=[float(i)], index=(0 if i == 0 else None)) for i, _ in enumerate(input)]))
    monkeypatch.setattr(openai, "OpenAI", FakeClient)
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    assert vectors.gemini_embedder()(["a", "b", "c"]) == [[0.0], [1.0], [2.0]]


def test_search_puts_meaning_first_and_fills_with_keywords(tmp_path):
    kb = kb_with_vectors(tmp_path)
    hits = kb.search("What do I say about my weakness? STAR", k=6)
    assert hits[0].similarity is not None  # the best place goes to the meaning search
    ids = [h.passage["id"] for h in hits]
    assert len(ids) == len(set(ids))  # no passage twice


def test_patient_embedder_waits_on_quota_and_tries_again(monkeypatch):
    import time
    monkeypatch.setattr(time, "sleep", lambda s: None)
    calls = []

    def flaky(texts):
        calls.append(1)
        if len(calls) < 3:
            raise RuntimeError("Error code: 429 - quota")
        return [[1.0, 0.0] for _ in texts]

    flaky.model_name = "m"
    embed = vectors.patient(flaky)
    assert embed(["a"]) == [[1.0, 0.0]] and len(calls) == 3 and embed.model_name == "m"


def test_patient_embedder_does_not_hide_other_errors():
    def broken(texts):
        raise ValueError("bad input")

    try:
        vectors.patient(broken)(["a"])
    except ValueError:
        return
    raise AssertionError("the error should not be hidden")


def test_a_question_is_embedded_once_and_kept_on_disk(tmp_path):
    calls = []

    def embed(texts):
        calls.append(len(texts))
        return [[float(len(t)), 1.0] for t in texts]

    embed.model_name = "m"
    passages = [{"id": "K1", "title": "a", "text": "b", "keywords": [], "topic": "cv", "source": "S1"}]
    vectors.VectorIndex(passages, embed, tmp_path).query("hello", k=1)
    vectors.VectorIndex(passages, embed, tmp_path).query("hello", k=1)
    assert calls == [1, 1]  # the passage once, the question once, nothing for the second index
