<div align="center">

# ተስፋ · Tesfa

**Practise the conversation before it happens.**

*Tesfa (ተስፋ) means "hope" in Amharic.*

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.68-red) ![Knowledge base](https://img.shields.io/badge/knowledge%20base-103%20passages%20·%2030%20sources-orange) ![Languages](https://img.shields.io/badge/languages-English%20·%20Hrvatski%20·%20Italiano-green) ![Tests](https://img.shields.io/badge/tests-138%20passing-brightgreen) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

### 🌐 [Try it online: tesfa-interview.streamlit.app](https://tesfa-interview.streamlit.app) · 📄 [Project documentation (PDF)](docs/Tesfa_Project_Documentation.pdf)

</div>

Tesfa is a voice and text chatbot for practising job interviews and other workplace conversations. You paste your CV and the job ad, Tesfa prepares you with a prep sheet, an interviewer asks you questions out loud and follows up on your answers, and at the end a report card scores you on a fixed rubric and quotes your own words. Every tip names the slide of our course, or the official career guide, it comes from. Then you try again and see what changed.

<table>
  <tr>
    <td align="center" width="25%"><h2>0.90 · 0.84</h2>agreement of the AI judge<br>with <b>two human raters</b> (kappa)</td>
    <td align="center" width="25%"><h2>98%</h2>coach answers from a<br><b>correct source</b>, in 3 languages</td>
    <td align="center" width="25%"><h2>6/6</h2>held-out student questions<br><b>answered from the right passage</b></td>
    <td align="center" width="25%"><h2>4.5/5</h2>usefulness from<br><b>8 outside testers</b></td>
  </tr>
</table>

<sub>All numbers come with their test data and 95% intervals in <a href="#2-results">Results</a>, including the less good ones.</sub>

![The home page](docs/images/home.png)

## Try these

Open the [live app](https://tesfa-interview.streamlit.app) and try:

| What to do | What Tesfa does |
|---|---|
| **Prepare for an interview** → *Fill in the example* → HR screening → answer by voice | A prep sheet for the example CV and job ad, a spoken interview, then a report card that quotes your own words and names the course slide behind each tip |
| **Practise any conversation** → "Share the cost of a coffee maker with my roommate" | Tesfa plays the roommate and stays in that role; the report card follows your goal |
| **Ask the coach** → "What is a BATNA?" | An answer from the negotiation slides of the course, with the passages and slide numbers |
| **Ask the coach** in Croatian → "Kako napisati molbu za posao?" | A Croatian answer from the course slides on business messages |
| **Ask the coach** → "How do I make tiramisu?" | Refused politely; Tesfa shows the five areas it can help with |


> Seminar project for *Business Communication and Communication Technologies* (doc. dr. sc. Kristian Stančin), Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka, 2026/2027. Author: Nanbon Tadele Alemu, Erasmus student from the University of Messina. The full documentation, with every phase, test and figure, is in [`docs/`](docs/Tesfa_Project_Documentation.pdf).

## Contents

1. [What Tesfa does](#1-what-tesfa-does)
2. [Results](#2-results)
3. [How it works](#3-how-it-works)
4. [The knowledge base](#4-the-knowledge-base)
5. [Run it yourself](#5-run-it-yourself)
6. [Reproduce the results](#6-reproduce-the-results)
7. [Project structure](#7-project-structure)
8. [Limitations](#8-limitations)

## 1. What Tesfa does

- **Practise a job interview:** an HR screening call, a behavioural interview, the five classic questions from the course, or a one-way AI interview, built from your CV and the job ad.
- **Practise any conversation:** describe the situation, the person and your goal; Tesfa plays the other person.
- **Prep sheet:** who is this person, where are you, what else is happening; likely questions and what to say, with sources.
- **Voice both ways:** answer with the microphone or by typing, on computers and phones.
- **Report card:** four criteria scored 1 to 5, your own words quoted, one tip with its source per criterion, and a comparison with your last attempt. Grammar, accent and fluency are not scored.
- **Ask the coach:** answers only from the knowledge base, with the source shown; off-topic questions are refused.
- **Three languages:** English, Croatian and Italian.

<table>
  <tr>
    <td width="33%"><img src="docs/images/prep.png" alt="Prep sheet"><br><b>1. Prep sheet.</b> Who, where, what else is happening, likely questions and sources.</td>
    <td width="33%"><img src="docs/images/recording.png" alt="Interview room"><br><b>2. Interview room.</b> Answer by voice or by typing; the interviewer speaks.</td>
    <td width="33%"><img src="docs/images/report.png" alt="Report card"><br><b>3. Report card.</b> Four criteria, your own words quoted, a tip with its source.</td>
  </tr>
  <tr>
    <td><img src="docs/images/scenario.png" alt="Custom scenario"><br><b>4. Any conversation.</b> Describe the situation, the person and your goal.</td>
    <td><img src="docs/images/coach-en.png" alt="Ask the coach"><br><b>5. Ask the coach.</b> Answers only from the course slides and career guides.</td>
    <td><img src="docs/images/phone.png" alt="On a phone"><br><b>6. On a phone.</b> The same practice works in mobile browsers.</td>
  </tr>
</table>
<p align="center"><em>The interview room while answering by voice, and a report card that caught a claim missing from the CV.</em></p>

## 2. Results

Every main result is measured on test data that was committed before the test was run, and given with a 95% confidence interval. The test sets, human ratings, every judge call and the computed tables are in [`evaluation/`](evaluation); section 6 shows how to rerun them.

| Question | Result | 95% interval |
|---|---|---|
| Does the AI judge agree with human raters? | weighted kappa **0.90** and **0.84** with two raters (humans with each other: 0.92) | 0.82–0.94 and 0.75–0.90 |
| Does it rank better answers higher? | **37 of 37** pairs of answers in the designed order | 91–100% |
| Is it consistent? | **82%** of scores identical when the same answer is judged three times | 73–89% |
| Is it fair to second-language speakers? | difference fluent minus second-language: **+0.17** on a 1 to 5 scale (judge v1: −0.02); no tip about grammar or fluency | −0.02 to +0.38, not decided |
| Does semantic search find the right passage? | **97%** of 30 questions in three languages, against 43% for keyword search | 83–99% vs 27–61% |
| Does the coach answer from a correct source? | **78 of 80** questions in three languages (23 of 80 before the last 52 passages) | 91–99% |
| Does it refuse what it should not answer? | **15 of 15** off-topic questions refused | 80–100% |
| Does the coach work on questions I did not write? | **6 of 6** held-out questions from three students answered from a right passage, **2 of 2** off-topic refused (after fixing a bug this test found) | 61–100% |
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

<p align="center"><img src="docs/images/coach-hr.png" width="80%"></p>

## 5. Run it yourself

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # add the Nebius, Gemini and Groq keys to use the real models
streamlit run app.py
```

Without keys, Tesfa starts in **demo mode** with scripted replies, so the whole interface can be seen. Chrome or Edge is recommended for voice; typing works in every browser.

## 6. Reproduce the results

```bash
python -m pytest                       # 138 tests, no key
python evaluation/confidence.py        # all 95% intervals from the saved results, no key
python evaluation/compare_judges.py    # judge v1 against judge v2, no key
python evaluation/coach_test.py        # the coach test, needs a Gemini key
python evaluation/retrieval.py         # the retrieval test, needs a Gemini key
python evaluation/run_judge.py         # judge the frozen test set again, needs a Nebius key
```

Eight students not involved in the project also tested the online version with an anonymous [form](https://docs.google.com/forms/d/e/1FAIpQLSdYOGivvCsIqdjFhgtF0iJWQNO7GeFKAfSmp7zcVOnvIgY-1Q/viewform).

## 7. Project structure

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
| `tests/` | 138 automatic tests |
| `docs/` | The project documentation and the images of this page |

## 8. Limitations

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
