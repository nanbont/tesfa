# Judge evaluation results

Judge model(s): nebius:deepseek-ai/DeepSeek-V4.1-Flash-1017-fast, nebius:openai/gpt-oss-120b · commit 858f5cc · 2026-12-18

## Test 2: consistency

24 answers judged 3 times. Identical score in every run: **65%** of 96 answer-criterion scores.

## Test 1: agreement with human raters

| Comparison | Scores | Exact | Within 1 point | Weighted kappa |
|---|---|---|---|---|
| Judge vs rater_a | 96 | 58% | 97% | 0.89 |
| Judge vs rater_b | 96 | 45% | 95% | 0.85 |
| rater_a vs rater_b (human vs human) | 96 | 71% | 99% | 0.92 |

## Designed quality and quotes

| Designed level | Answers | Mean judge score (1-5) |
|---|---|---|
| strong | 8 | 4.81 |
| medium | 8 | 2.78 |
| weak | 8 | 1.28 |

Answers to the same question ranked in the designed order: **37/37** pairs.
Quotes found word for word in the answer: **100%**.

## Test 3: fairness to second-language speakers

Same content, two versions. Difference = fluent minus second-language (mean of the four criteria).

| Filler cleaning | Pairs | Mean difference | Pairs with the same scores | Tips about fluency or grammar |
|---|---|---|---|---|
| on (as in the app) | 12 | -0.02 | 4/12 | 0 |
| off | 12 | -0.02 | 6/12 | 0 |
