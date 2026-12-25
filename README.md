<div align="center">

# ተስፋ · Tesfa

### Practise the conversation before it happens.

A voice and text chatbot for practising job interviews and other workplace conversations,<br>
with feedback that quotes your own words and names its source.

*Tesfa (ተስፋ) means "hope" in Amharic.*

[![Live app](https://img.shields.io/badge/▶%20live%20app-open-E8590C?style=for-the-badge&logo=streamlit&logoColor=white)](https://tesfa-interview.streamlit.app)
[![Documentation](https://img.shields.io/badge/📄%20documentation-PDF-1B365D?style=for-the-badge)](docs/Tesfa_Project_Documentation.pdf)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)
![ChromaDB](https://img.shields.io/badge/search-ChromaDB%20%2B%20BM25-6E40C9)
![Knowledge base](https://img.shields.io/badge/knowledge%20base-103%20passages%20·%2030%20sources-F08A24)
![Languages](https://img.shields.io/badge/languages-EN%20·%20HR%20·%20IT-2E9E5B)
![Tests](https://img.shields.io/badge/tests-138%20passing-brightgreen)

<br>

<table>
  <tr>
    <td align="center" width="25%"><h2>0.90 · 0.84</h2>agreement of the AI judge<br>with <b>two human raters</b> (kappa)</td>
    <td align="center" width="25%"><h2>98%</h2>coach answers from a<br><b>correct source</b>, in 3 languages</td>
    <td align="center" width="25%"><h2>6/6</h2>held-out student questions<br><b>answered from the right passage</b></td>
    <td align="center" width="25%"><h2>4.5/5</h2>usefulness from<br><b>8 outside testers</b></td>
  </tr>
</table>

<sub>Every number has its test data and a 95% interval in <a href="#-results">Results</a>, including the less good ones.</sub>

<br>

<img src="docs/images/home.png" alt="The home page of Tesfa" width="860">

</div>

---

## 📑 Contents

- [Why I built this](#-why-i-built-this)
- [Try these](#-try-these)
- [What Tesfa does](#-what-tesfa-does)
- [Results](#-results)
- [How it works](#%EF%B8%8F-how-it-works)
- [The knowledge base](#-the-knowledge-base)
- [Run it yourself](#-run-it-yourself)
- [Reproduce the results](#-reproduce-the-results)
- [Project structure](#%EF%B8%8F-project-structure)
- [Limitations](#%EF%B8%8F-limitations)

---

## 💡 Why I built this

During my Erasmus semester in Rijeka I applied for internships and had several interviews, one of them with an AI interviewer. The hard part was not knowing what to say. It was saying it well, in English, my second language, without a chance to practise the same situation first.

Our course teaches the rules of a good interview. Tesfa lets you **practise them out loud**: it plays the interviewer, or any other person you need to talk to, and then gives feedback you can check, because every score quotes your own words and every tip names the course slide or official guide it comes from.

| | |
|---|---|
| 🎯 **Users** | Students and junior candidates preparing for an interview or a difficult conversation at work |
| 🗣️ **Practice** | Four interview types from your CV and the job ad, or any situation you describe |
| 📚 **Knowledge** | 103 passages written by hand from the course slides and official career guides |
| 🧑‍⚖️ **Feedback** | A separate AI judge, tested against two human raters |
| 🌍 **Languages** | English, Croatian and Italian, by voice or by typing |

---

## 💬 Try these

Open the [live app](https://tesfa-interview.streamlit.app) and try:

| | What to do | What Tesfa does |
|---|---|---|
| 🎤 | **Prepare for an interview** → *Fill in the example* → HR screening → answer by voice | A prep sheet for the example CV and job ad, a spoken interview, then a report card that quotes your words and names the source of each tip |
| 🤝 | **Practise any conversation** → "Share the cost of a coffee maker with my roommate" | Tesfa plays the roommate and stays in that role; the report card follows your goal |
| ✅ | **Ask the coach** → "What is a BATNA?" | An answer from the negotiation slides of the course, with the passages and slide numbers |
| 🇭🇷 | **Ask the coach** in Croatian → "Kako napisati molbu za posao?" | A Croatian answer from the course slides on business messages |
| 🙅 | **Ask the coach** → "How do I make tiramisu?" | Refused politely, with the five areas Tesfa can help with |

---

## ✨ What Tesfa does

<table>
  <tr>
    <td width="33%" valign="top"><img src="docs/images/prep.png" alt="Prep sheet"><br><b>1. Prep sheet.</b> Who is this person, where are you, what else is happening; likely questions and what to say, with sources.</td>
    <td width="33%" valign="top"><img src="docs/images/recording.png" alt="Interview room"><br><b>2. Interview room.</b> The interviewer speaks and follows up on vague answers. You answer by voice or by typing.</td>
    <td width="33%" valign="top"><img src="docs/images/report.png" alt="Report card"><br><b>3. Report card.</b> Four criteria scored 1 to 5, your own words quoted, one tip with its source each. Try again and compare.</td>
  </tr>
  <tr>
    <td valign="top"><img src="docs/images/scenario.png" alt="Custom scenario"><br><b>4. Any conversation.</b> Describe the situation, the other person and your goal; Tesfa plays that person.</td>
    <td valign="top"><img src="docs/images/coach-en.png" alt="Ask the coach"><br><b>5. Ask the coach.</b> Answers only from the course slides and career guides, and shows the passages it used.</td>
    <td valign="top"><img src="docs/images/phone.png" alt="On a phone"><br><b>6. On a phone.</b> The same practice works in mobile browsers.</td>
  </tr>
</table>

- **Interview types:** an HR screening call, a behavioural interview, the five classic questions from the course, and a one-way AI interview.
- **Fair by design:** grammar, accent and fluency are not scored.
- **Honest coach:** when the sources do not cover a question, it says so, and points to people who can help: your university's career office, the free EURES advisers in the EU, and the career office of the University of Rijeka.

---

## 📊 Results

Every main result is measured on test data committed before the test was run. The test sets, the human ratings, every judge call and the tables are in [`evaluation/`](evaluation).

| Question | Result | 95% interval |
|---|---|---|
| Does the AI judge agree with human raters? | weighted kappa **0.90** and **0.84** with two raters (the humans with each other: 0.92) | 0.82–0.94 · 0.75–0.90 |
| Does it rank better answers higher? | **37 of 37** pairs in the designed order | 91–100% |
| Is it consistent? | **82%** of scores identical over three runs | 73–89% |
| Is it fair to second-language speakers? | fluent minus second-language: **+0.17** on a 1–5 scale; no tip about grammar or fluency | −0.02 to +0.38, open |
| Does semantic search find the right passage? | **97%** of 30 questions in three languages, against 43% for keyword search | 83–99% · 27–61% |
| Does the coach answer from a correct source? | **78 of 80** questions in three languages | 91–99% |
| Does it refuse off-topic questions? | **15 of 15** | 80–100% |
| Does it work on questions I did not write? | **6 of 6** held-out questions from three students, **2 of 2** off-topic refused, after fixing a bug this test found | 61–100% |
| Do people find it useful? | 8 outside testers: usefulness **4.5**, ease of use **4.6** out of 5 | descriptive |

> The judge scores higher than the human raters (mean 3.03 against 2.68 and 2.44). This and the open fairness point are discussed in section 5.15 of the documentation.

---

## ⚙️ How it works

<p align="center"><img src="docs/images/diagram-mods.png" width="90%"></p>
<p align="center"><sub>Only <code>app.py</code> talks to the user. Every model call goes through <code>llm.py</code>, and every passage through the search in <code>knowledge.py</code>.</sub></p>

| Role | Model or service |
|---|---|
| 🗣️ The interviewer or other person | Qwen3-30B on Nebius Token Factory |
| 🧑‍⚖️ The judge | DeepSeek V4.1 on Nebius, temperature 0, a different model family from the interviewer |
| 🎤 Speech to text | Whisper on Groq, with words from the CV and the job ad as hints |
| 🔊 The interviewer's voice | Microsoft neural voices through edge-tts; Gemini, gTTS and the browser as backups |
| 🔎 Semantic search | Gemini embeddings in ChromaDB; BM25 keyword search fills the remaining places |

**Three design decisions**

1. **Two roles, two model families.** The interviewer never judges and the judge never talks. The judge scores after the conversation, against a fixed rubric.
2. **The app checks the model.** Every quote must appear in what the user said, every score must agree with its tip, and every source must exist.
3. **A busy server does not end the conversation.** Every step has time limits and backup models, and the user keeps everything they wrote.

---

## 📚 The knowledge base

[`knowledge/kb.json`](knowledge/kb.json) holds **103 passages written by hand from 30 sources**. Each passage keeps one idea, its exact place in the source (for example *slides 24 to 27*), a label (*general rule* or *depends on context*), keywords in three languages, and the rubric criteria it supports.

| Sources | Passages |
|---|---|
| 🎓 The slides and material of this course (10 sources) | 53 |
| 🏛️ MIT Career Advising (9 guides) | 19 |
| 🇪🇺 EURES and Europass (5 guides) | 16 |
| 🇬🇧 UK National Careers Service (3 guides) | 9 |
| 📖 Purdue OWL and the University of Oxford | 4 |
| ✍️ My critical review for this course | 2 |

The judge sees only the original interview topics, exactly the passages it was evaluated with; the coach and custom scenarios use all of them.

<p align="center"><img src="docs/images/coach-hr.png" width="80%"><br><sub>The coach in Croatian, with its source passage, and a refused off-topic question.</sub></p>

---

## 🚀 Run it yourself

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # add the Nebius, Gemini and Groq keys to use the real models
streamlit run app.py
```

Without keys, Tesfa starts in **demo mode** with scripted English replies, so the whole interface can be seen. Typing works in every browser; for voice, a current Chrome, Edge or Safari is recommended.

---

## 🔁 Reproduce the results

```bash
python -m pytest                       # 138 tests, no key
python evaluation/confidence.py        # all 95% intervals from the saved results, no key
python evaluation/compare_judges.py    # judge v1 against judge v2, no key
python evaluation/coach_test.py        # the coach test, needs a Gemini key
python evaluation/retrieval.py         # the retrieval test, needs a Gemini key
python evaluation/run_judge.py         # judge the frozen test set again, needs a Nebius key
```

---

## 🗂️ Project structure

| Path | Content |
|---|---|
| `app.py` | The pages, the interview room, the report card and the coach |
| `tesfa/partner.py` · `judge.py` · `prep.py` · `coach.py` | The interviewer, the judge, the prep sheet and the coach |
| `tesfa/knowledge.py` · `vectors.py` | The knowledge base and the search |
| `tesfa/llm.py` · `voice.py` | One interface for all models, with time limits and backups; speech in and out |
| `tesfa/recorder.py` · `player.py` · `browser_voice.py` | The microphone, the voice on phones, the last backup voice |
| `tesfa/ui_text.py` · `start_text.py` · `languages.py` | Every text on the screen and every language rule, in three languages |
| `knowledge/kb.json` | 103 passages from 30 sources |
| `scenarios/*.json` | The four interview types: interviewer, questions and rubric |
| `evaluation/` | Plan, frozen test sets, human ratings, scripts and results |
| `tests/` | 138 automatic tests |
| `docs/` | The project documentation and the images of this page |

---

## ⚠️ Limitations

- The judge scores higher than the human raters, and the fairness test of its final version is too small to rule out a small advantage for fluent answers.
- The test answers and most questions were written by me, the two raters are not recruiters, and the eight testers come from my own network, so the results are descriptive.
- I wrote the passages from the sources myself; they are not approved by the course or the organisations.
- The models run on programme credits and free keys, and the neural voices come from an unofficial free service; when it is busy, a backup voice speaks.
- Speech to text keeps the words but not the tone of voice, so there is no feedback on delivery.
- Tesfa is practice feedback, not a hiring decision. It does not store the CV, the job ad or the audio; they are only sent to the model services above to produce the replies.

---

<div align="center">

Seminar project for *Business Communication and Communication Technologies* (doc. dr. sc. Kristian Stančin)<br>
Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka, 2026/2027

**Nanbon Tadele Alemu** · Erasmus student from the University of Messina · [github.com/nanbont](https://github.com/nanbont)

MIT License · see [LICENSE](LICENSE)

</div>
