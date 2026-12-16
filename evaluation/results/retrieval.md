# Retrieval test: keyword vs meaning search

Run on 16 December 2026 with `python evaluation/retrieval.py`.
30 questions (12 English, 9 Croatian, 9 Italian) from `evaluation/retrieval_questions.json`, each with the passages a good answer should come from.
Embedding model: `gemini-embedding-001` in ChromaDB. Similarity threshold: 0.62.

hit@3 = share of questions with a correct passage in the top 3 (the coach and the prep sheet use the top 3).
MRR = mean reciprocal rank (1 if the correct passage is first, 1/2 if second, ...).

| Method | All hit@3 | All MRR | English | Croatian | Italian |
|---|---|---|---|---|---|
| Keyword (BM25) | 43% | 0.37 | 58% | 67% | 0% |
| Meaning (ChromaDB) | 97% | 0.97 | 100% | 100% | 89% |
| Fusion of both (RRF) | 93% | 0.81 | 100% | 89% | 89% |
| **Tesfa (meaning first, keyword fill)** | **97%** | **0.97** | **100%** | **100%** | **89%** |

Similarity of the best passage: min 0.64, median 0.73, max 0.82.
Off-topic questions ("capital of France", "chocolate cake", "repair a bike" in Croatian): 0.47, 0.49, 0.58.
The threshold of 0.62 sits between the two groups.

## What it shows

- Keyword search cannot handle questions in other words or other languages: 0% in Italian, because the passages are in English.
- Meaning search with ChromaDB found a correct passage in the top 3 for 29 of 30 questions.
- Merging both rankings equally (RRF) was worse, because keyword matches pulled weaker passages up. So Tesfa ranks by meaning first and uses keyword matches only to fill free places, or alone if the embedding model is unavailable.
- An earlier run with a threshold of 0.65 gave 93% for meaning search: one correct passage had a similarity of 0.64 and was cut off. The threshold was then set to 0.62, still above the highest off-topic value (0.58).
