<div align="center">

# ተስፋ · Tesfa

### Practise the conversation before it happens.

A voice and text chatbot for practising job interviews and other workplace conversations,<br>
with feedback that quotes your own words and names its source.

*Tesfa (ተስፋ) means "hope" in Amharic.*

[![Live app](https://img.shields.io/badge/Try%20it%20online-tesfa--interview.streamlit.app-1B365D?style=for-the-badge)](https://tesfa-interview.streamlit.app)
[![Seminar paper](https://img.shields.io/badge/Seminar_paper-PDF-C9A227?style=for-the-badge)](docs/Tesfa_Seminar_Paper.pdf)
[![Word version](https://img.shields.io/badge/Seminar_paper-Word-2B579A?style=for-the-badge)](docs/Tesfa_Seminar_Paper.docx)
[![Demo video 1](https://img.shields.io/badge/Demo_video_1-with_voice-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/qI80m7SLBB4)
[![Demo video 2](https://img.shields.io/badge/Demo_video_2-with_captions-CC0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/QJd5P6zmqdo)

> If the live app has been asleep, click **"Yes, get this app back up"** and wait about a minute. The free hosting puts it to sleep when nobody has used it for a while.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)
![ChromaDB](https://img.shields.io/badge/search-ChromaDB%20%2B%20BM25-6E40C9)
![Knowledge base](https://img.shields.io/badge/knowledge%20base-103%20passages%20·%2030%20sources-F08A24)
![Languages](https://img.shields.io/badge/languages-EN%20·%20HR%20·%20IT-2E9E5B)
![Tests](https://img.shields.io/badge/tests-152%20passing-brightgreen)

<br>

<table>
  <tr>
    <td align="center" width="33%"><b>፩ · 📝 Prepare</b><br><sub>A prep sheet from your CV and the job ad</sub><br><br><img src="docs/images/prep.png" alt="Prep sheet"></td>
    <td align="center" width="33%"><b>፪ · 🎤 Practise</b><br><sub>Speak with the interviewer, or anyone you need to talk to</sub><br><br><img src="docs/images/recording.png" alt="Interview room"></td>
    <td align="center" width="33%"><b>፫ · 📋 Get feedback</b><br><sub>Your own words quoted, every tip with its source</sub><br><br><img src="docs/images/report.png" alt="Report card"></td>
  </tr>
</table>

🧑‍⚖️ **0.86 · 0.82** judge agreement with two human raters &nbsp;│&nbsp; ✅ **98%** coach questions with a correct source found &nbsp;│&nbsp; 🎯 **6/6** held-out questions &nbsp;│&nbsp; ⭐ **4.5/5** usefulness from 8 testers

<sub>Every number has its test data and a 95% interval in <a href="#results">Results</a>, including the less good ones.</sub>

</div>

---

## Contents

፩ · 💡 [Why I built this](#why)  
፪ · 💬 [Try these](#try)  
፫ · ✨ [What Tesfa does](#what)  
፬ · 📊 [Results](#results)  
፭ · ⚙️ [How it works](#how)  
፮ · 📚 [The knowledge base](#kb)  
፯ · 🚀 [Run it yourself](#run)  
፰ · 🔁 [Reproduce the results](#reproduce)  
፱ · 🗂️ [Project structure](#structure)  
፲ · 📄 [The seminar paper and this repository](#paper)  
፲፩ · ⚠️ [Limitations](#limits)  

<sub>The numbers are Ge'ez numerals (፩ = 1, ፲ = 10, ፲፩ = 11), from the same script as Tesfa's name.</sub>

---

<a id="why"></a>

## ፩ · 💡 Why I built this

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

<a id="try"></a>

## ፪ · 💬 Try these

Open the [live app](https://tesfa-interview.streamlit.app) and try:

| | What to do | What Tesfa does |
|---|---|---|
| 🎤 | **Prepare for an interview** → *Fill in the example* → HR screening → answer by voice | A prep sheet for the example CV and job ad, a spoken interview, then a report card that quotes your words and names the source of each tip |
| 🤝 | **Practise any conversation** → "Share the cost of a coffee maker with my roommate" | Tesfa plays the roommate and stays in that role; the report card follows your goal |
| ✅ | **Ask the coach** → "What is a BATNA?" | An answer from the negotiation slides of the course, with the passages and slide numbers |
| 🇭🇷 | **Ask the coach** in Croatian → "Kako napisati molbu za posao?" | A Croatian answer from the course slides on business messages |
| 🙅 | **Ask the coach** → "How do I make tiramisu?" | Refused politely, with the five areas Tesfa can help with |

---

<a id="what"></a>

## ፫ · ✨ What Tesfa does

Besides the three steps at the top, you can practise any conversation, ask the coach, and use Tesfa on a phone.

<table>
  <tr>
    <td width="33%" valign="top"><img src="docs/images/scenario.png" alt="Custom scenario"><br><b>Any conversation.</b> Describe the situation, the other person and your goal; Tesfa plays that person.</td>
    <td width="33%" valign="top"><img src="docs/images/coach-en.png" alt="Ask the coach"><br><b>Ask the coach.</b> Answers only from the course slides and career guides, and shows the passages it used.</td>
    <td width="33%" valign="top"><img src="docs/images/phone.png" alt="On a phone"><br><b>On a phone.</b> The same practice works in mobile browsers.</td>
  </tr>
</table>

- **Interview types:** an HR screening call, a behavioural interview, the five classic questions from the course, and a one-way AI interview.
- **Fair by design:** grammar, accent and fluency are not scored.
- **Honest coach:** when the sources do not cover a question, it says so, and points to people who can help: your university's career office, the free EURES advisers in the EU, and the career office of the University of Rijeka.

---

<a id="results"></a>

## ፬ · 📊 Results

Every main result is measured on test data committed before the test was run. The test sets, the human ratings, every judge call and the tables are in [`evaluation/`](evaluation).

| Question | Result | 95% interval |
|---|---|---|
| Does the AI judge agree with human raters? | weighted kappa **0.86** and **0.82** with two raters (the humans with each other: 0.92) | 0.77–0.91 · 0.70–0.88 |
| Does it rank better answers higher? | **37 of 37** pairs in the designed order | 91–100% |
| Is it consistent? | **75%** of scores identical over three runs | 65–83% |
| Is it fair to second-language speakers? | fluent minus second-language: **+0.02** on a 1–5 scale; no tip about grammar or fluency | −0.10 to +0.15 |
| Does semantic search find the right passage? | **93%** of 30 questions in three languages on all 103 passages, against 37% for keyword search | 79–98% · 22–54% |
| Does the coach find a correct source? | **78 of 80** questions in three languages | 91–99% |
| Does it refuse off-topic questions? | **15 of 15** | 80–100% |
| Does it work on questions I did not write? | **6 of 6** held-out questions from three students, **2 of 2** off-topic refused, after fixing a bug this test found | 61–100% |
| Do people find it useful? | 8 outside testers: usefulness **4.5**, ease of use **4.6** out of 5 | descriptive |

> The judge scores higher than the human raters (mean 3.02 against 2.68 and 2.44). This and the open fairness point are discussed in section 5.15 of the seminar paper.

---

<a id="how"></a>

## ፭ · ⚙️ How it works

<p align="center"><img src="docs/images/diagram-mods.png" width="90%"></p>
<p align="center"><sub>Only <code>app.py</code> talks to the user. Every model call goes through <code>llm.py</code>, and every passage through the search in <code>knowledge.py</code>.</sub></p>

| Role | Model or service |
|---|---|
| 🗣️ The interviewer or other person | Qwen3-30B on Nebius Token Factory |
| 🧑‍⚖️ The judge | DeepSeek V4.1 on Nebius, temperature 0, a different model family from the interviewer |
| 🎤 Speech to text | Whisper on Groq, with words from the CV and the job ad as hints |
| 🔊 The interviewer's voice | Microsoft neural voices through Azure Speech (free plan); edge-tts, Gemini, gTTS and the browser as backups |
| 🔎 Semantic search | Gemini embeddings in ChromaDB; BM25 keyword search fills the remaining places |

**Three design decisions**

1. **Two roles, two model families.** The interviewer never judges and the judge never talks. The judge scores after the conversation, against a fixed rubric.
2. **The app checks the model.** Every quote must appear in what the user said, every score must agree with its tip, and every source must exist.
3. **A busy server does not end the conversation.** Every step has time limits and backup models, and the user keeps everything they wrote.

---

<a id="kb"></a>

## ፮ · 📚 The knowledge base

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

<a id="run"></a>

## ፯ · 🚀 Run it yourself

The easiest way to try Tesfa is the [live app](https://tesfa-interview.streamlit.app), with nothing to install. These steps are only for running it on your own computer.

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # add the Nebius, Gemini and Groq keys to use the real models
streamlit run app.py
```

Without keys, Tesfa starts in **demo mode** with scripted English replies, so the whole interface can be seen. Typing works in every browser; for voice, a current Chrome, Edge or Safari is recommended.

---

<a id="reproduce"></a>

## ፰ · 🔁 Reproduce the results

```bash
python -m pytest                       # 152 tests, no key
python evaluation/confidence.py        # all 95% intervals from the saved results, no key
python evaluation/compare_judges.py    # judge v1 against judge v2, no key
python evaluation/coach_test.py        # the coach test, needs a Gemini key
python evaluation/retrieval.py         # the retrieval test, needs a Gemini key
python evaluation/run_judge.py         # judge the frozen test set again, needs a Nebius key
```

The eight outside testers answered an anonymous [feedback form](https://docs.google.com/forms/d/e/1FAIpQLSdYOGivvCsIqdjFhgtF0iJWQNO7GeFKAfSmp7zcVOnvIgY-1Q/viewform); their answers are summarised in section 5.15.10 of the seminar paper.

---

<a id="structure"></a>

## ፱ · 🗂️ Project structure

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
| `tests/` | 152 automatic tests |
| `docs/` | The seminar paper, the knowledge base and the images of this page |

---

<a id="paper"></a>

## ፲ · 📄 The seminar paper and this repository

The full seminar paper is in [docs/Tesfa_Seminar_Paper.pdf](docs/Tesfa_Seminar_Paper.pdf) (Word version: [docs/Tesfa_Seminar_Paper.docx](docs/Tesfa_Seminar_Paper.docx)). This table shows where each chapter can be found in the code and on this page.

| Paper chapter | In this repository |
|---|---|
| 1. Introduction | [Why I built this](#why) |
| 2. Chatbot functionalities | [What Tesfa does](#what), [Try these](#try), `scenarios/*.json` |
| 3. Data sources | [The knowledge base](#kb), `knowledge/kb.json`, `scenarios/*.json` |
| 4. Architecture and logic | [How it works](#how), `app.py`, `tesfa/partner.py`, `tesfa/judge.py`, `tesfa/knowledge.py`, `tesfa/vectors.py`, `tesfa/llm.py`, `tesfa/voice.py` |
| 5.1–5.14 Building the chatbot | The commit and pull request history of this repository |
| 5.15 Testing the solution | [Results](#results), [Reproduce the results](#reproduce), `evaluation/`, `tests/` |
| 6. Conclusion | [Limitations](#limits) |
| Appendix A. How to run Tesfa | [Run it yourself](#run) |
| Appendix B. The knowledge base | `knowledge/kb.json`, [docs/Tesfa_Knowledge_Base.pdf](docs/Tesfa_Knowledge_Base.pdf) |
| Appendix C. The rubrics | `scenarios/*.json` |
| Appendix D. Examples from the test set | `evaluation/frozen/answers.json` |
| Appendix E. The tester form | [Google Form](https://docs.google.com/forms/d/e/1FAIpQLSdYOGivvCsIqdjFhgtF0iJWQNO7GeFKAfSmp7zcVOnvIgY-1Q/viewform) |

---

<a id="limits"></a>

## ፲፩ · ⚠️ Limitations

- The judge scores higher than the human raters, and the fairness test of its final version is too small to rule out a small advantage for fluent answers.
- The test answers and most questions were written by me, the two raters are not recruiters, and the eight testers come from my own network, so the results are descriptive.
- I wrote the passages from the sources myself; they are not approved by the course or the organisations.
- The models run on programme credits and free keys. The interviewer's voice uses the free plan of Azure Speech, with an unofficial free service and the browser's voice as backups; when a backup is used, the voice can sound different.
- Speech to text keeps the words but not the tone of voice, so there is no feedback on delivery.
- Tesfa is practice feedback, not a hiring decision. It does not store the CV, the job ad or the audio; they are only sent to the model services above to produce the replies.

---

<div align="center">

Seminar project for *Business Communication and Communication Technologies* (doc. dr. sc. Kristian Stančin)<br>
Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka, 2026/2027

**Nanbon Tadele Alemu** · Erasmus student from the University of Messina · [github.com/nanbont](https://github.com/nanbont)

MIT License · see [LICENSE](LICENSE)

</div>
