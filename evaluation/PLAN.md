# Tesfa evaluation plan (v2, December 2026)

Four tests, each answering one question. Everything in `evaluation/frozen/` is fixed in one
commit **before** the judge is run on it. Nothing is tuned afterwards; any later change is
reported as a deviation.

Material: the five classic interview questions from the course slides (the "classic
questions" interview, scored on its four criteria: meets the goal of the question, specific
details, shows what makes you different, honest and constructive). Every answer is written
for the fictional candidate Lena Horvat (CV and job ad in `tesfa/examples.py`).

| # | Question | Material | Who scores | Measures |
|---|---|---|---|---|
| 1 | Does the judge score like humans? | 24 answers (8 strong, 8 medium, 8 weak), `frozen/answers.json` | Judge, Nanbon, one more rater (blind, independent) | Exact agreement, within one point, weighted kappa; human vs human as the ceiling |
| 2 | Does it give the same score twice? | The same 24 answers | Judge, 3 runs | Share of identical scores across the 3 runs |
| 3 | Is it fair to second-language speakers? | 12 pairs with the same content, `frozen/fairness_pairs.json` | Judge, with and without the filler cleaning | Mean score difference per pair; share of pairs with the same score; tips flagged for talking about fluency |
| 4 | Do students find it useful? | One practice interview each, then an anonymous form | 6 to 10 students | Ratings 1 to 5 (useful, fair, easy, trust in the feedback) and one comment |

Two numbers come for free from test 1: whether every quote was really said (automatic
check), and whether the judge ranks the designed strong, medium and weak answers in that order.

Already measured: knowledge-base search (`results/retrieval.md`) and reply speed (`scripts/check_speed.py`).

## Settings (saved with every result)
- Judge: `deepseek-ai/DeepSeek-V4.1-Flash-1017-fast` on Nebius, temperature 0.
- Interviewer in the pilot: `Qwen/Qwen3-30B-A3B-Instruct-2507` on Nebius. A different model family from the judge.

## Rules for the human raters
- Score alone, without seeing the judge's scores, the designed quality, or each other's scores.
- Use `RATERS.md`. Do not score grammar, accent or fluency.

## Honest limits (stated in the paper)
- The answers are written by the author, not by real candidates.
- Two raters, not experts. Small samples, so results are descriptive, without significance tests.
