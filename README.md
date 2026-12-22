<div align="center">

# ተስፋ · Tesfa

**Practise the conversation before it happens.**

*Tesfa (ተስፋ) means "hope" in Amharic.*

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.68-red) ![Knowledge base](https://img.shields.io/badge/knowledge%20base-103%20passages%20·%2030%20sources-orange) ![Languages](https://img.shields.io/badge/languages-English%20·%20Hrvatski%20·%20Italiano-green) ![Tests](https://img.shields.io/badge/tests-127%20passing-brightgreen) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

### 🌐 [Try it online: tesfa-interview.streamlit.app](https://tesfa-interview.streamlit.app) · 📄 [Project documentation (PDF)](docs/Tesfa_Project_Documentation.pdf)

</div>

Tesfa is a voice and text chatbot for practising job interviews and other workplace conversations. You paste your CV and the job ad, Tesfa prepares you with a prep sheet, an interviewer asks you questions out loud and follows up on your answers, and at the end a report card scores you on a fixed rubric and quotes your own words. Every tip names the slide of our course, or the official career guide, it comes from. Then you try again and see what changed.

![The home page](docs/images/home.png)

> Seminar project for *Business Communication and Communication Technologies* (doc. dr. sc. Kristian Stančin), Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka, 2026/2027. Author: Nanbon Tadele Alemu, Erasmus student from the University of Messina. The full documentation, with every phase, test and figure, is in [`docs/`](docs/Tesfa_Project_Documentation.pdf).

## Contents

1. [What Tesfa does](#1-what-tesfa-does)
2. [Results](#2-results)
3. [How it works](#3-how-it-works)
4. [The knowledge base](#4-the-knowledge-base)
5. [How it was tested](#5-how-it-was-tested)
6. [Run it yourself](#6-run-it-yourself)
7. [Reproduce the results](#7-reproduce-the-results)
8. [Project structure](#8-project-structure)
9. [Limitations](#9-limitations)

## 1. What Tesfa does

| Part | What happens |
|---|---|
| **Practise a job interview** | Four interview types: an HR screening call (Marco), a behavioural interview (Ana), the five classic questions from the course (Petra) and a one-way AI interview with no human reactions. The questions and follow-ups use your CV and the job ad. |
| **Practise any conversation** | Describe a situation (asking a professor for more time, splitting costs with a roommate, an unhappy client), who you talk to and your goal. Tesfa builds the scenario and plays the other person. |
| **Prep sheet** | Before you talk: who is this person, where are you, what else is happening; likely questions, what to say, what to avoid, and the passages the advice comes from. |
| **Voice both ways** | Answer with the microphone or by typing. Your speech is written down by Whisper; the interviewer speaks with a natural voice and a caption. Works on computers and phones. |
| **Report card** | A score from 1 to 5 on four criteria, a quote from you for every score, one tip per criterion with its source, phrases for next time, and a comparison with your last attempt. Grammar, accent and fluency are not scored. |
| **Ask the coach** | Short questions about interviews, CVs, letters, emails, negotiation, teamwork or presentations, answered only from the knowledge base, with the source shown. Off-topic questions are refused. |
| **Three languages** | The interface, the conversation, the prep sheet, the report card and the coach in English, Croatian or Italian. |

<p align="center"><img src="docs/images/recording.png" width="49%"> <img src="docs/images/report.png" width="49%"></p>
<p align="center"><em>The interview room while answering by voice, and a report card that caught a claim missing from the CV.</em></p>

## 2. Results

Every main result is measured on test data that was committed before the test was run, and given with a 95% confidence interval.

| Question | Result | 95% interval |
|---|---|---|
| Does the AI judge agree with human raters? | weighted kappa **0.90** and **0.84** with two raters (humans with each other: 0.92) | 0.82–0.94 and 0.75–0.90 |
| Does it rank better answers higher? | **37 of 37** pairs of answers in the designed order | 91–100% |
| Is it consistent? | **82%** of scores identical when the same answer is judged three times | 73–89% |
| Is it fair to second-language speakers? | difference fluent minus second-language: **+0.17** on a 1 to 5 scale (judge v1: −0.02); no tip about grammar or fluency | −0.02 to +0.38, not decided |
| Does meaning search find the right passage? | **97%** of 30 questions in three languages, against 43% for keyword search | 83–99% vs 27–61% |
| Does the coach answer from a correct source? | **78 of 80** questions in three languages (23 of 80 before the last 52 passages) | 91–99% |
| Does it refuse what it should not answer? | **15 of 15** off-topic questions refused | 80–100% |
| Do people find it useful? | 8 testers not involved in the project: usefulness **4.5**, ease of use **4.6** out of 5 | descriptive |

The judge is more generous than the human raters (mean 3.03 against 2.68 and 2.44). This and the open fairness point are discussed in the documentation, section 5.15.

## 3. How it works

<p align="center"><img src="docs/images/diagram-mods.png" width="85%"></p>
<p align="center"><em>The modules and how they use each other. Only <code>app.py</code> talks to the user; every model call goes through <code>llm.py</code>, and every passage through the search in <code>knowledge.py</code>.</em></p>

| Role | Model or service |
|---|---|
| The interviewer or other person | Qwen3-30B on Nebius Token Factory |
| The judge (report card) | DeepSeek V4.1 on Nebius, temperature 0, a different model family from the interviewer |
| Speech to text | Whisper on Groq, with a list of words from the CV and the job ad |
| The interviewer's voice | Microsoft neural voices through edge-tts, then Gemini, gTTS and the browser as backups |
| Meaning search | Gemini embeddings in ChromaDB, with BM25 keyword search as backup |

Three design decisions shape the code:

- **Two roles, two model families.** The interviewer never judges, and the judge never talks. The judge scores only after the conversation, at temperature 0, against a fixed rubric.
- **The app checks the model.** Every quote must really appear in what the user said, every score must agree with its tip, every source must exist, and filler sounds are removed before judging.
- **A busy server never ends a conversation.** Every step has time limits and backup models, and the user keeps everything they wrote.

## 4. The knowledge base

`knowledge/kb.json` holds **103 passages written by hand from 30 sources**. Each passage keeps one idea, its exact place in the source (for example *slides 24 to 27*), a label (*general rule* or *depends on context*), keywords in three languages, and the rubric criteria it supports.

| Sources | Passages |
|---|---|
| The slides and material of this course (10 sources: job interview, CV, verbal and nonverbal communication, business messages, negotiation, collaboration and etiquette, public speaking, foundations) | 53 |
| MIT Career Advising (9 guides) | 19 |
| EURES and Europass (5 guides) | 16 |
| UK National Careers Service (3 guides) | 9 |
| Purdue OWL and the University of Oxford | 4 |
| My critical review for this course | 2 |

The judge and the prep sheet of the four interview types search only the original interview topics, so the judge sees exactly the passages it was evaluated with; the coach and own scenarios use all of them.

<p align="center"><img src="docs/images/coach-en.png" width="80%"></p>

## 5. How it was tested

| Level | Data | Measure | Repeat with |
|---|---|---|---|
| Automatic tests | 127 tests in nine files, no API key | pass or fail | `python -m pytest` |
| Test interviews | full interviews, own scenarios and coach questions with real models | problems found and fixed | the online version |
| Retrieval (search alone) | 30 questions in three languages with expected passages | correct passage in the first three | `python evaluation/retrieval.py` |
| Coach (as in the app) | 80 questions in three languages, 15 off-topic | correct source; refused | `python evaluation/coach_test.py` |
| Judge | 24 answers, two human raters, 12 fairness pairs | weighted kappa, ranking, consistency, difference | `python evaluation/run_judge.py` |
| Intervals | saved results | Wilson and bootstrap 95% intervals | `python evaluation/confidence.py` |
| Students | 8 testers, anonymous form | ratings 1 to 5, problems reported | [tester form](https://docs.google.com/forms/d/e/1FAIpQLSdYOGivvCsIqdjFhgtF0iJWQNO7GeFKAfSmp7zcVOnvIgY-1Q/viewform) |

The plan, the rubric and the frozen test set are in [`evaluation/`](evaluation); every judge call and every computed table is in [`evaluation/results/`](evaluation/results).

<p align="center"><img src="docs/images/phone.png" width="85%"></p>
<p align="center"><em>A behavioural interview on an iPhone in Chrome: Ana speaks by herself, the answer is recorded, and the report card follows.</em></p>

## 6. Run it yourself

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # add the Nebius, Gemini and Groq keys to use the real models
streamlit run app.py
```

Without keys, Tesfa starts in **demo mode** with scripted replies, so the whole interface can be seen. Chrome or Edge is recommended for voice; typing works in every browser.

## 7. Reproduce the results

```bash
python -m pytest                       # 127 tests, no key
python evaluation/confidence.py        # all 95% intervals from the saved results, no key
python evaluation/compare_judges.py    # judge v1 against judge v2, no key
python evaluation/coach_test.py        # the coach test, needs a Gemini key
python evaluation/retrieval.py         # the retrieval test, needs a Gemini key
python evaluation/run_judge.py         # judge the frozen test set again, needs a Nebius key
```

## 8. Project structure

| Path | Content |
|---|---|
| `app.py` | The pages, the interview room, the report card and the coach |
| `tesfa/partner.py`, `judge.py`, `prep.py`, `coach.py` | The interviewer, the judge, the prep sheet and the coach |
| `tesfa/knowledge.py`, `vectors.py` | The knowledge base and the search (ChromaDB first, BM25 as backup) |
| `tesfa/llm.py`, `voice.py` | One interface for all models with time limits and backups; speech to text and text to speech |
| `tesfa/recorder.py`, `player.py`, `browser_voice.py` | The microphone, the voice on phones, the last backup voice |
| `tesfa/ui_text.py`, `start_text.py`, `languages.py` | Every text on the screen and every language instruction, in three languages |
| `knowledge/kb.json` | 103 passages from 30 sources |
| `scenarios/*.json` | The four interview types: interviewer, questions and rubric |
| `evaluation/` | Plan, frozen test sets, human ratings, scripts and results |
| `tests/` | 127 automatic tests |
| `docs/` | The project documentation and the images of this page |

## 9. Limitations

- The judge is more generous than the human raters, and the fairness test of its final version is too small to rule out a small advantage for fluent answers.
- The tests use answers and questions I wrote, two raters who are not recruiters and eight testers from my own network, so the results are descriptive.
- I wrote the passages from the sources myself; they are not approved by the course or the organisations.
- The models run on programme credits and free keys, and the neural voices come from an unofficial free service; when it is busy, a backup voice speaks some lines.
- Speech to text keeps the words but not the tone of voice, so there is no feedback on delivery.
- Tesfa is practice feedback, not a hiring decision. The CV, the job ad and the audio are never saved.

## License

MIT. See [LICENSE](LICENSE).

## Author

**Nanbon Tadele Alemu** · Erasmus student at FIDIT, University of Rijeka, from the University of Messina · [github.com/nanbont](https://github.com/nanbont)
