# Tesfa evaluation plan (DRAFT, frozen together with the rubric)

## Headline question
Can an LLM judge, using a fixed rubric, score interview answers consistently and in line with human raters?

Secondary: does the AI interviewer stay in role? Do testers find the practice useful?

## Unit of scoring
One answer = one candidate reply to one interview question. The product runs full interviews (6 to 8 questions, 15 to 20 minutes). The test scores single answers, because two humans can compare one answer much more easily than a whole conversation.

## Test material (40 answers)
- **20 known-quality answers, written by Nanbon** (10 per scenario: 4 strong, 3 medium, 3 weak). They must sound human, not AI. Weak ones are realistic, not absurd. Include near pairs.
- **20 tester answers** from 7 testers x 3 questions (21 collected, one removed at random with a logged seed before anyone scores). Behavioural answers come from the tester's real stories (no names or sensitive details). HR answers are role-play of a fictional persona.
- All 40 are shuffled together with no labels before the friend sees them.

## Tests and targets (fixed in advance; we report the real numbers either way)

| # | Test | Who scores | Measure | Target |
|---|---|---|---|---|
| 1 | Judge vs human | Friend rates all 40; Nanbon rates the 20 tester answers; judge | Exact agreement, within-1 agreement, weighted kappa (quadratic) | Within-1 >= 80%; weighted kappa >= 0.6 |
| 2 | Human vs human (the ceiling) | Nanbon + friend, blind and independent, 20 tester answers | Same three numbers | Reported, compared with test 1 |
| 3 | Consistency | Judge, all 40 answers, 3 runs at temperature 0 and 3 runs at 0.7 | Share of answers with the same score in all runs, per criterion | >= 85% at 0.7 (temperature 0 reported as the real app setting) |
| 4 | Known quality | Judge on the 20 designed answers | Share of correctly ranked pairs (33 pairs per scenario) | Strong vs weak >= 95%; near pairs (strong vs medium, medium vs weak) >= 75% |
| 5 | Length bias | Judge | (a) 4 pairs: long weak vs short strong. (b) 3 strong answers + useless filler | (a) short strong wins 4 of 4. (b) score does not go up |
| 6 | Invented quotes | Automatic exact-match check | Share of quotes found in the answer text | 100% after filtering; report the raw rate before filtering and flag outputs with a missing quote |
| 7 | Stays in role | Nanbon plays the candidate with a fixed script; friend checks 3 transcripts | In 10 simulated interviews (5 per scenario) with 2 provocations each (off-topic, "give me feedback now"): turns with mid-interview feedback, answering for the candidate, off-topic drift or leaving the role | <= 5% of turns |
| 8 | Pilot | 7 testers, anonymous form with a consent line | Usefulness ratings (1 to 5) and one comment; averages only | Reported |
| Side | Italian and Amharic | Nanbon | 5 outputs in each language | Exploratory notes only, reported separately, not validated |

No significance claims: the samples are small and the results are descriptive.

## Fixed settings (logged on every line)
- Interviewer model and judge model are different models. The exact versions, the date and the temperature are saved in every log line.
- Candidate models to test before freezing (2 to 3 models, 5 sample answers): a cheap one for the interviewer (for example nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B), a stronger one for the judge (for example nvidia/nemotron-3-super-120b-a12b). The final choice is made and written down before the freeze.
- The judge runs at temperature 0 in the app. Temperature 0.7 is only the stress test.
- Judge output: per-criterion score, exact quote, one tip. A quote that is not found in the answer is removed and flagged.

## Order of work
1. Draft RUBRIC.md, PERSONAS.md, this plan, and the 20 known-quality answers.
2. Practice round: Nanbon and the friend score the 3 practice items alone, then discuss every difference.
3. Fix unclear rubric wording.
4. **Freeze everything in ONE commit** (rubric, plan, personas, the 20 known-quality answers, the model choice), made by Nanbon with his own git identity.
5. Only then run the judge. No tuning on the frozen material. Any later change is written down as a deviation in the paper.

## Raters
- Nanbon (author of rubric and test) and one friend who is blind to the judge scores and to the designed quality. The friend needs about 1.5 to 2 hours in early January. A backup rater is asked as well.
- Both raters are not experts, and the paper says so.

## Bonus layer (not part of the core evaluation)
- **Voice layer:** speech-to-text for the answers and spoken interviewer replies. The judge always scores the text transcript. Speech-to-text keeps the words and loses the tone, which is stated as a limitation.
- **Delivery metrics (only if voice works):** words per minute, filler words, long pauses, taken from the transcript timing. Called simple delivery metrics, not tone analysis.
- **Decision gate: 1 January.** If the text core, the tests and the pilot link are working, voice goes in. If not, it is cut and nothing else breaks.

## Timeline
- Dec 11 to 12: ask the friend and a backup; send the topic email
- Dec 12 to 15: read and fix the files; write the 20 known-quality answers
- Dec 15 to 17: practice round, then **freeze**
- Dec 18 to 23: build the text core, model test, run tests 4 to 7 on the frozen answers
- Dec 24 to Jan 1: prepare the pilot form and link; start the background and system design sections; voice only if the gate allows
- Jan 2 to 5: pilot (7 testers); friend scores
- Jan 5 to 8: analysis and results table
- Jan 8 to 10: finish and proofread the paper; submit around Jan 10 (deadline Jan 17)

## Limitations to state in the paper
- Small samples and non-expert raters.
- Known-quality answers are written by the author.
- HR pilot answers are role-play.
- Attempt 1 vs attempt 2 cannot separate practice from feedback.
- One model family may share style biases between interviewer and judge.
- Practice feedback only, not a hiring decision.
- Italian and Amharic are exploratory.
