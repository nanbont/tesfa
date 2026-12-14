<div align="center">

# ተስፋ · Tesfa

**Practise the conversation before it happens.**

*Tesfa (ተስፋ) means "hope" in Amharic.*

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-app-red) ![Models](https://img.shields.io/badge/models-Gemini%20%7C%20Nebius-informational) ![Status](https://img.shields.io/badge/status-in%20development-orange)

</div>

Tesfa prepares students and junior candidates for real conversations. Paste your CV and the job ad, or describe any conversation you are nervous about. Tesfa tells you what to expect, plays the other person by voice, and gives you honest written feedback that quotes your own words. Then you try again and see what improved.

> Seminar project for *Business Communication and Communication Technologies*, Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka, 2026/2027.

![Home screen](docs/images/live-1-home.png)

---

## 💡 Why I built this

The job market for juniors is hard. There are many applications for each role, and a first interview often decides everything. Some companies now screen candidates with an AI interviewer, with no small talk and no reactions. I met one myself while looking for my first role, and I had no way to practise for it.

General chatbots can play an interviewer, but they are too kind, leave the role quickly, and give different feedback every time. Tesfa is built for one job: realistic practice with honest, consistent feedback, so you can prepare a little every day.

The idea also comes from my critical review in this course. A cue does not mean the same thing in every context. So Tesfa does not teach fixed rules. It starts by reading the context (who is this person, where are you, what else is happening) and labels each tip as a **general rule** or as something that **depends on context**.

## ✨ What it does

| | |
|---|---|
| **Job interview prep** | Paste your CV and the job ad. Choose an HR screening call, a behavioural interview, the five classic questions from our course, or a one-way AI interview. The questions are tailored to your CV and the role. |
| **Any conversation** | Describe your situation: a meeting with your professor, asking for a deadline extension, speaking at a community meeting. Tesfa builds the scenario and plays the other person. |
| **Prep sheet** | Before you practise: the context, the likely questions, what to say, what to avoid, and how to prepare (for example, timed coding practice when the job ad suggests a technical interview). |
| **Voice practice** | Answer out loud with the mic. The other person replies by voice, with live captions. Typing works too. Voice works end to end; response speed is being improved. |
| **Honest feedback** | A separate AI judge scores you on a fixed rubric, quotes your own words, and checks that every quote really appears in what you said. Each tip names the course slide or official guide it is based on. |
| **Ask the coach** | Ask a question such as "Can I say I am a perfectionist?". The answer comes from the knowledge base, with the source shown. If the knowledge base has nothing, the answer is clearly marked as general AI advice. |
| **Try again** | Practise again and compare your attempts on the same criteria. |

## 📚 Knowledge base (data sources)

Tesfa's advice is not made up by the model. It comes from a knowledge base of **37 short passages** in [`knowledge/kb.json`](knowledge/kb.json), which I wrote in my own words from these sources:

| Source | What it gives Tesfa | Passages |
|---|---|---|
| Course slides: *Kreativnost i razgovor za posao* (Stančin, 2026) | What employers check, the goal behind each classic question, puzzle questions, creativity | 14 |
| Course slides: *Izrada životopisa* (Stančin, 2026) | CV rules, video CV, LinkedIn, the course final exam | 11 |
| Course: *Kriteriji za bodovanje životopisa* | How the CV activity is scored | 1 |
| [Europass Croatia](https://www.europass.hr/europass-dokumenti/zivotopis) | Tailoring a CV, keywords, action verbs | 2 |
| [MIT Career Advising](https://capd.mit.edu/resources/the-star-method-for-behavioral-interviews) | The STAR method and preparing stories | 2 |
| [EURES](https://eures.europa.eu/how-impress-employers-job-interviews-2022-04-08_hr) | Research, strengths and weaknesses, closing questions, body language | 5 |
| My critical review (Alemu, 2026) | The three context questions and why cues depend on culture | 2 |

Each passage has a source, the exact place in it (for example *slide 22*), keywords in English and Croatian, the rubric criteria it supports, and a label: **general rule** or **depends on context**.

**How it is used**

1. **Prep sheet:** the passages that fit the scenario's questions are shown under *From the course and official guides*, and the model must base its advice on them.
2. **Feedback:** the judge receives the relevant passages and must name the one each tip is based on. Unknown ids are removed and flagged.
3. **Ask the coach:** BM25 search finds the passages; the model answers only from them. This follows the hybrid design in the course material (search first, AI only when the sources have nothing).

Search is **BM25 written in plain Python** (`tesfa/knowledge.py`): no extra library, no API key, and it also matches Croatian words without accents (*zivotopis* finds *životopis*).

## 📸 Screens

Real screenshots of one practice session with a live Gemini model, using the fictional candidate Lena Horvat and a fictional job ad (Adria Apps). The answers were spoken into the mic.

| Prepare | Prep sheet, tailored to the CV and job ad |
|---|---|
| ![Setup](docs/images/live-2-setup.png) | ![Prep sheet](docs/images/live-3-prep.png) |

| Practise by voice: the interviewer follows up on vague answers | Feedback on the fixed rubric |
|---|---|
| ![Practice](docs/images/live-4-practice.png) | ![Feedback](docs/images/live-5-feedback.png) |

![Feedback tips with quotes from the spoken answers](docs/images/live-6-feedback-tips.png)

*Every tip quotes the user's own words, taken from the transcript of the spoken answers. The first tests also show where the judge still needs work (for example, scores that are too generous for vague answers). This is measured in the evaluation.*

## ⚙️ How it works

```
 CV + job ad, or your own situation
          │
          ▼
   Prep sheet  ── context (who / where / what else), likely questions, what to say
          │                          ▲
          │        knowledge base ───┤ course slides + Europass, EURES, MIT (BM25 search)
          │                          ▼
          │              Ask the coach (answers only from the passages)
          │
          ▼
 ┌─────────────────┐   voice: speech-to-text in, text-to-speech out
 │  Partner model  │   plays the interviewer or the other person,
 └────────┬────────┘   stays in role, asks follow-ups, tailored to the CV and job ad
          │ transcript
          ▼
 ┌─────────────────┐   temperature 0, fixed rubric, fairness rules,
 │   Judge model   │   every point must quote your own words (checked),
 └────────┬────────┘   every tip names its source in the knowledge base
          ▼
   Feedback + attempt comparison ──► logs/sessions.jsonl (transcripts only)
```

- **Scenarios are data.** Each interview type is a JSON file in `scenarios/`. A custom scenario is built in the same shape, so the same engine runs both.
- **Two separate AI roles.** The partner only plays the person. The judge only scores. This keeps the partner in role and the scoring consistent.
- **Fairness rule.** Grammar, accent and fluency are not scored unless they stop the meaning. Many users, including the author, speak English as a second language.
- **Switchable models.** Gemini and Nebius Token Factory (open models) both offer an OpenAI-compatible API, so one setting changes the model. Gemini is used now; Nebius is supported but not yet tested. For the evaluation, the judge will come from a different model family than the partner.
- **Score and tip must agree.** Early tests showed a generous judge: 5 out of 5, with a tip asking for a change. Now the judge is told that a missing point means at most 4, and the app checks it: a 5 that comes with a request to change something is capped at 4, and the original score is kept in the log.
- **Never breaks on a busy server.** A busy or slow model is retried with growing waits, then backup models take over (another Gemini model, then Nebius). If every model is down, the user sees a short friendly note, keeps everything they wrote, and can send it again.
- **Privacy.** CVs and audio are never saved. Only text transcripts are logged, for testing.

## 🚀 Run it

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # optional: add a key to use real models
streamlit run app.py
```

Without a key, Tesfa runs in **demo mode** so anyone can try the interface. To practise for real, set the providers, model names and API key in `.env`.

Tests (no key needed):

```bash
python -m pytest
```

## 📊 Evaluation

The main question: **can an LLM judge, using a fixed rubric, score interview answers consistently and in line with human raters?**

The rubric, the plan, the test answers and the final model choices **will be frozen in one commit before** the judge is run on them, and every result will be reported, including failures. They are still drafts: the known-quality test answers and the practice round with a second rater come first. Tests include judge vs human agreement (exact, within one point, weighted kappa), human vs human agreement, consistency over repeated runs, ranking of answers of known quality, length bias, invented quotes, and whether the partner stays in role.

See [`evaluation/PLAN.md`](evaluation/PLAN.md), [`evaluation/RUBRIC.md`](evaluation/RUBRIC.md) and [`evaluation/PERSONAS.md`](evaluation/PERSONAS.md) (drafts, frozen after the practice round).

## 🗂️ Project structure

| Path | Purpose |
|---|---|
| `app.py` | The Streamlit interface |
| `tesfa/prep.py` | The prep sheet |
| `tesfa/partner.py` | The conversation partner and its role rules |
| `tesfa/judge.py` | The judge, the rubric scoring, the quote check and the score-tip check |
| `tesfa/knowledge.py` | The knowledge base and BM25 search |
| `tesfa/coach.py` | Ask the coach: answers from the knowledge base |
| `knowledge/kb.json` | The knowledge base: 37 passages with their sources |
| `tesfa/scenarios.py` | Interview types and custom scenarios |
| `tesfa/llm.py` | One wrapper for Gemini, Nebius and demo mode |
| `tesfa/voice.py` | Speech to text and text to speech |
| `tesfa/examples.py` | One-click example inputs (fictional) |
| `scenarios/*.json` | Interview types, questions and rubrics (each criterion names its sources) |
| `evaluation/` | Evaluation plan, rubric, personas and the agreement script |
| `tests/` | Tests that run without an API key |

## 🧭 Roadmap

- [x] Job interview prep with CV and job ad
- [x] Custom scenarios for any conversation
- [x] Prep sheet with the context questions
- [x] Partner and judge, with the quote check
- [x] Voice-first practice screen, demo mode and tests
- [x] First full session with a live Gemini model, by voice
- [x] Faster turns (lower thinking for the partner, time limits, backup models)
- [x] Matching voice and picture for each partner (first version)
- [x] Knowledge base from the course slides and official guides, with BM25 search
- [x] Feedback and prep sheet that name their sources, and an Ask-the-coach page
- [x] The five classic questions from the course as an interview type
- [x] Score-tip consistency check for the judge
- [ ] Croatian language
- [ ] Compare models for the partner and the judge
- [ ] Evaluation runs and pilot with students
- [ ] Online deployment
- [ ] More languages: Italian and Amharic (exploratory)

## ⚠️ Limitations

- What makes a good answer is partly subjective. The rubric and the agreement tests make this visible but cannot remove it.
- Feedback is practice support, not a hiring decision.
- Improvement between attempts may come from practice alone.
- English only for now.

## License

MIT, see [LICENSE](LICENSE).

## Author

Nanbon Tadele Alemu, Erasmus student at FIDIT, University of Rijeka.
