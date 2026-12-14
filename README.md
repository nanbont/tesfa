<div align="center">

# ተስፋ · Tesfa

**Practise the conversation before it happens.**

*Tesfa (ተስፋ) means "hope" in Amharic.*

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.68-red) ![Model](https://img.shields.io/badge/model-Gemini-informational) ![Knowledge base](https://img.shields.io/badge/knowledge%20base-37%20passages%20%C2%B7%207%20sources-orange) ![Languages](https://img.shields.io/badge/languages-English%20%C2%B7%20Hrvatski%20%C2%B7%20Italiano-green) ![Tests](https://img.shields.io/badge/tests-60%20passing-brightgreen)

### 🌐 [Try it online: tesfa-interview.streamlit.app](https://tesfa-interview.streamlit.app)

</div>

Tesfa is a voice chatbot for practising job interviews and other difficult conversations. You paste your CV and the job ad, Tesfa prepares you, an AI interviewer asks you questions out loud, and at the end you get a report card that quotes your own words. Every tip shows which slide of our course, or which official career guide, it comes from. Then you try again and see what improved.

> Seminar project for *Business Communication and Communication Technologies* (doc. dr. sc. Kristian Stančin), Faculty of Informatics and Digital Technologies (FIDIT), University of Rijeka, 2026/2027. Author: Nanbon Tadele Alemu, Erasmus student from the University of Messina.

![Home screen](docs/images/final-1-home.png)

*Figure 1. The home page. The three choices are interview practice, any other conversation, and Ask the coach.*

## Contents

1. [Introduction](#1-introduction)
2. [Functionalities](#2-functionalities)
3. [Data sources](#3-data-sources)
4. [Architecture and conversation logic](#4-architecture-and-conversation-logic)
5. [How I built it, step by step](#5-how-i-built-it-step-by-step)
6. [Testing](#6-testing)
7. [Conclusion](#7-conclusion)
8. [Run it yourself](#8-run-it-yourself) · [Project structure](#9-project-structure) · [Limitations](#10-limitations)

---

## 1. Introduction

### The communication problem

A job interview is one of the most important business conversations a student has. Our course teaches it directly: the lecture *Creativity and job interviewing* explains what employers check and what each classic question is really asking, and the final exam of the course ends with a real application and a job interview.

But students rarely get to **practise** an interview before the real one. Friends are too kind, career offices are busy, and many interviews now happen on a video call or even with an AI interviewer, with no small talk and no reactions.

I know this from my own life. I am actively looking for my first developer job and I have interviews almost every week. Before each one, I wanted somewhere to practise out loud, with honest feedback, at any hour. Tesfa is that tool.

### The idea

Tesfa turns the course material into a practice partner:

- it **plays the interviewer** by voice and stays in role, like a real recruiter,
- it **scores the answers** on a fixed rubric and quotes the candidate's own words,
- it **grounds every tip** in a knowledge base built from the course slides and official career guides,
- it **reads the context first**: who is this person, where are you, what else is happening. These three questions come from my critical review in this course, where I argue that a cue does not mean the same thing in every culture and situation.

**Who it is for:** students and junior candidates, including students preparing for the interview in this course's final exam, and Erasmus and Croatian students in Rijeka.

**Benefit for the organisation (the faculty or a career office):** students can prepare a little every day, on their own, with advice that follows the course. Staff do not have to answer the same interview questions again and again, and every answer shows its source, so it can be checked.

## 2. Functionalities

| # | Functionality | What the chatbot does |
|---|---|---|
| 1 | **Interview practice** | Plays an interviewer by voice. Four interview types: HR screening call, behavioural interview, the five classic questions from our course, and a one-way AI interview. |
| 2 | **Tailored to the CV and job ad** | The questions and the prep sheet use the candidate's real CV and the job ad. |
| 3 | **Any conversation** | The user describes a situation (asking a professor for more time, a first day at work) and Tesfa builds the scenario and plays the other person. |
| 4 | **Prep sheet** | Before practice: the context (who, where, what else), likely questions, what to say, what to avoid, how to prepare, and the matching passages from the course and official guides. |
| 5 | **Voice in and out** | Answer with the mic (✕ cancels, ✓ sends). The browser writes the words down live. The interviewer speaks with a voice that matches the character, with captions that appear word by word. Typing works too. |
| 6 | **Report card** | Scores 1 to 5 on a fixed rubric, a quote from the user for each criterion, one tip per criterion with its source, phrases to use next time. |
| 7 | **Try again and compare** | A second attempt shows what went up or down, and a small chart shows progress in the session. |
| 8 | **Ask the coach** | Answers questions such as "Can I say I am a perfectionist?" only from the knowledge base, with the source. Off-topic questions are politely refused. |
| 9 | **Three languages** | The conversation can be in English, Croatian or Italian. |

**What it does not do:** it does not make hiring decisions, it does not score grammar, accent or fluency (unless they stop the meaning), and it never saves CVs or audio.

## 3. Data sources

### The sources

Tesfa's advice comes from a knowledge base of **37 short passages** in [`knowledge/kb.json`](knowledge/kb.json). I wrote each passage in my own words from these sources:

| Source | Type | What it gives Tesfa | Passages |
|---|---|---|---|
| *Kreativnost i razgovor za posao* (Stančin, 2026) | Course slides | What employers check, the goal behind each classic question, puzzle questions, creativity | 14 |
| *Izrada životopisa* (Stančin, 2026) | Course slides | CV rules, video CV, LinkedIn, the course final exam | 11 |
| *Kriteriji za bodovanje životopisa* (Stančin, 2026) | Course criteria | How the CV activity is scored | 1 |
| [Europass Hrvatska: Životopis](https://www.europass.hr/europass-dokumenti/zivotopis) | Official guide | Tailoring a CV, keywords, action verbs | 2 |
| [MIT Career Advising: the STAR method](https://capd.mit.edu/resources/the-star-method-for-behavioral-interviews) | University career guide | Structuring behavioural answers, preparing stories | 2 |
| [EURES: impressing employers in interviews](https://eures.europa.eu/how-impress-employers-job-interviews-2022-04-08_hr) | EU employment service | Research, strengths and weaknesses, closing questions, body language | 5 |
| My critical review (Alemu, 2026) | Own work | The three context questions; why cues depend on culture | 2 |

The user's own **CV and job ad** are the second data source. They are used only during the session and never saved.

### How the information is organised

Every passage has the same fields, so the chatbot can search it, cite it and show it:

```json
{
  "id": "K11",
  "source": "S1",
  "where": "slide 22",
  "topic": "classic_questions",
  "kind": "general_rule",
  "title": "\"What would your former boss say is your weakness?\"",
  "text": "This is a subtle way of asking about your weaknesses. Talk about a real weakness ...",
  "keywords": ["weakness", "perfectionist", "slabost", "šef", "perfekcionist"],
  "criteria": ["honest_framing", "goal_of_question"]
}
```

| Field | Why it is there |
|---|---|
| `source`, `where` | Every tip can say exactly where it comes from, for example *course slides, slide 22* |
| `topic` | Groups passages: interview, classic questions, behavioural, CV, LinkedIn, context |
| `kind` | **General rule** or **depends on context**, shown as a label on every tip |
| `keywords` | English and Croatian words, so a question in either language finds the passage |
| `criteria` | Links the passage to the rubric criteria it supports, so the judge always has a source for each criterion |

```mermaid
flowchart LR
    S1[Course slides<br/>interviews] --> KB[(knowledge/kb.json<br/>37 passages)]
    S2[Course slides<br/>CV writing] --> KB
    S3[Course CV criteria] --> KB
    S4[Europass] --> KB
    S5[MIT STAR guide] --> KB
    S6[EURES] --> KB
    S7[My critical review] --> KB
    KB --> P[Prep sheet<br/>'From the course and official guides']
    KB --> J[Judge<br/>'Based on: slide 20']
    KB --> C[Ask the coach<br/>answers only from passages]
    R[Rubric criteria<br/>in scenarios/*.json] -. name their sources .-> KB
```

*Figure 2. How the data sources become one knowledge base, and where each part of the app uses it.*

### How the sources are used

1. **Prep sheet:** for each question the interviewer will ask, Tesfa finds the best passage and shows it under *From the course and official guides*. The model must base its advice on these passages.
2. **Report card:** the judge receives the passages for this conversation and must name the one each tip is based on. An unknown id is removed and logged.
3. **Ask the coach:** the question is searched in the knowledge base. If a passage is relevant enough, the model answers only from it and the source is shown. If nothing is relevant, the answer is labelled as general advice, or politely refused if it is off-topic.

![Prep sheet sources](docs/images/final-4-guides.png)

*Figure 3. The prep sheet shows the passages it is based on, with the slide number and the label (general rule or depends on context).*

## 4. Architecture and conversation logic

### Architecture

The structure follows the chatbot architecture from our course material: a channel (the web app), a conversation manager, language understanding, speech in and out, and back-end data.

```mermaid
flowchart TB
    U([Student]) <--> CH

    subgraph CH[Channel: Streamlit web app]
        UI[Pages: home · setup · prep sheet · interview room · report card · coach]
        REC[Voice recorder<br/>mic · ✕ cancel · ✓ send<br/>live words from the browser]
        VO[Voice out<br/>Gemini voice, or the browser's voice<br/>matched to the character]
    end

    CH --> CM

    subgraph CM[Conversation manager]
        PA[Partner model<br/>plays the interviewer, stays in role,<br/>one follow-up for vague answers]
        JU[Judge model<br/>temperature 0, fixed rubric]
        PR[Prep sheet builder]
        CO[Coach]
    end

    subgraph DATA[Back-end data]
        SC[(scenarios/*.json<br/>questions + rubrics)]
        KB[(knowledge/kb.json<br/>37 passages)]
        LOG[(logs/sessions.jsonl<br/>text transcripts only)]
    end

    subgraph AI[AI models through one OpenAI-compatible interface]
        G[Gemini<br/>main + backup model]
        N[Nebius<br/>open models, optional]
    end

    CM --> SC
    CM --> KB
    CM --> LOG
    CM --> AI
```

*Figure 4. The architecture. Each box is a module in the `tesfa/` folder.*

Three design decisions matter most:

- **Two separate AI roles.** The partner only plays the person. The judge only scores, at temperature 0, after the conversation. This keeps the partner in role and the scores consistent.
- **Scenarios are data.** Each interview type is a JSON file with the questions and the rubric. A new interview type needs no code.
- **It never breaks on a busy server.** A slow or busy model is retried, then a backup model takes over. If the free AI quota is used up, the user sees a clear message and keeps everything they wrote.

### Conversation logic

```mermaid
flowchart TD
    A([Start]) --> B{What to practise?}
    B -->|Job interview| C[Paste CV + job ad<br/>choose type and language]
    B -->|Any conversation| D[Describe the situation,<br/>the other person and the goal]
    B -->|Ask the coach| Q[Search the knowledge base]
    Q --> Q1{Relevant passage?}
    Q1 -->|yes| Q2[Answer only from the passages<br/>+ show the source]
    Q1 -->|no, but on topic| Q3[General advice,<br/>clearly labelled]
    Q1 -->|off-topic| Q4[Polite refusal]
    C --> E[Prep sheet:<br/>who · where · what else<br/>+ sources]
    D --> E
    E --> F[Interviewer asks question 1]
    F --> G[Student answers<br/>voice or text]
    G --> H{Answer vague or<br/>avoids the point?}
    H -->|yes, first time| I[One short follow-up]
    I --> G
    H -->|no| J{More questions?}
    J -->|yes| K[Next question]
    K --> G
    J -->|no| L[Interviewer closes]
    L --> M[Judge: scores, quotes, tips with sources]
    M --> N{Quote really said?<br/>Score matches tip?<br/>Source exists?}
    N --> O[Report card]
    O --> P{Try again?}
    P -->|yes| F
    P -->|no| A
```

*Figure 5. The conversation logic from the user's point of view.*

### One voice turn

```mermaid
sequenceDiagram
    participant S as Student
    participant B as Browser
    participant A as Tesfa app
    participant M as AI model
    S->>B: presses the mic and speaks
    B-->>S: live words and a moving wave
    S->>B: presses ✓
    B->>A: words (+ audio as backup)
    alt the browser could not write the words
        A->>M: transcribe the audio
        M-->>A: transcript
    end
    A->>M: conversation so far + the answer
    M-->>A: interviewer's next line
    A->>M: make the voice (or use the browser's voice)
    A-->>S: voice + caption word by word
```

*Figure 6. What happens in one spoken turn.*

## 5. How I built it, step by step

I built Tesfa in Python with Streamlit, the platform from our course material. All work went through GitHub pull requests, from the first version (#1) to the languages (#20).

```mermaid
timeline
    title Tesfa in seven phases
    Phase 1 : First version : partner, judge, quote check, demo mode, tests
    Phase 2 : Reliability : retries, backup models, time limits
    Phase 3 : Voice : speech in and out, matching voices and pictures
    Phase 4 : Knowledge base : 37 passages, BM25 search, sources in every tip, Ask the coach
    Phase 5 : New design : interview room, report card, progress chart
    Phase 6 : Live testing and fixes : recorder, faster turns, captions in time, quota handling
    Phase 7 : Online and languages : public link, daily limit, Croatian and Italian
```

*Figure 7. The seven phases of the project.*

### Phase 1: the first version

The partner and the judge are two separate model calls. The judge must quote the user's own words, and the app checks every quote against the transcript, so the judge cannot invent what the user said:

```python
# tesfa/judge.py: is the quote really in what the user said?
quote = str(s.get("quote", "")).strip().strip('"“”')
found = bool(quote) and _norm(quote) in said   # _norm removes punctuation and case
if not found:
    problems.append(f"{c['id']}: quote not found in transcript")
```

A **demo mode** with scripted replies lets the app and all tests run without an API key.

### Phase 2: reliability

The first live test failed when a model was busy (HTTP 503). Now every call is retried with growing waits, and a backup model takes over. On a quota error (429), Tesfa skips straight to the next model:

```python
# tesfa/llm.py (simplified): one call, many chances
for provider, model, client in self._chain:          # main model, then the backups
    for attempt in range(1, ATTEMPTS_PER_MODEL + 1):
        try:
            return client.chat.completions.create(...).choices[0].message.content
        except Exception as error:
            if status_code(error) == 429:
                break                                  # quota used up: next model now
            self._sleep(wait); wait *= 2               # busy: wait 1 s, 2 s, 4 s
raise ModelUnavailable(...)                            # the app shows a friendly note
```

### Phase 3: voice

Speech goes both ways. The interviewer's voice matches the character (Marco sounds male, Petra and Ana female), and each partner has an original drawn avatar.

### Phase 4: the knowledge base

I wrote 37 passages from the course slides and official guides (section 3). Search uses **BM25**, the standard ranking method of search engines, written in plain Python. A rare word like "perfectionist" counts much more than a common word like "job":

```python
# tesfa/knowledge.py: the BM25 score of one passage for a question
for w in set(query):
    if w in tf:
        f = tf[w]
        total += self.idf[w] * f * (k1 + 1) / (f + k1 * (1 - b + b * length / self.avg_len))
```

It also folds accents, so *zivotopis* finds *životopis*. The judge now names a source for every tip, and the new interview type **The classic questions** uses the five questions from the slides, scored on whether the answer meets the question's hidden goal.

### Phase 5: the interview room

The practice screen looks like a video call, because most first interviews happen that way.

![Interview room](docs/images/final-5-room.png)

*Figure 8. The interview room: the interviewer's tile, your tile, a live clock against the planned length, the question counter, the live caption and the transcript.*

### Phase 6: live testing and fixes

I tested Tesfa myself by voice, with a real model, and fixed every problem I found (section 6.2). The biggest change was the recorder: one press to start, **✕** to cancel and **✓** to send, while the browser writes the words down live.

![Recording](docs/images/final-6-recording.png)

*Figure 9. While you speak, your tile lights up, the words appear live, and you send with ✓.*

### Phase 7: online and in three languages

Tesfa runs on Streamlit Community Cloud. The API key is stored as a secret, never in the code, and a daily limit stops a public link from using up the key. The conversation can be in English, Croatian or Italian: the interviewer, the prep sheet, the report card, the coach, the speech recognition and the voice all follow the choice.

![Croatian interview](docs/images/final-10-croatian.png)

*Figure 10. The same interview prepared in Croatian: the prep sheet, the questions and the advice are all in Croatian.*

## 6. Testing

### 6.1 Automatic tests

60 automatic tests run without an API key (`python -m pytest`):

| File | Tests | What they check |
|---|---|---|
| `test_core.py` | 11 | Every interview type runs from prep sheet to report card; the CV and job ad reach the interviewer; invented quotes are flagged |
| `test_reliability.py` | 13 | Retries, backup models, skipping a model on a quota error, error messages never show a key |
| `test_knowledge.py` | 26 | Every passage has a real source; search finds the right passage (also in Croatian); off-topic questions find nothing; a 5/5 with a request to change is capped at 4; each source is shown once |
| `test_voices.py` | 7 | Each partner gets a matching voice; a male partner never gets a female backup voice; the transcript keeps only the words |
| `test_languages.py` | 3 | The chosen language reaches the interviewer, the prep sheet, the judge and the coach |

### 6.2 Testing with a real model, and what I fixed

I ran full interviews by voice with a live Gemini model, on my laptop and online. Each problem below was found in these tests and fixed in a pull request:

| Problem found | Why it mattered | Fix |
|---|---|---|
| The judge gave 5/5 and still asked for a change | Score and advice disagreed | The judge is told that a missing point means at most 4, and the app caps such a 5 at 4 and logs it |
| A deliberately vague answer still got 5/5 for specific details | The judge scored only the best answer | Every answer now counts: one vague answer lowers the score |
| The transcript contained the model's own notes ("Let's check 0:19 ... looks accurate") | The judge would score text the user never said | The transcription returns JSON and only the transcript is kept |
| Turning speech into text took 8 to 15 s | Long waits after every answer | The browser writes the words down live, so no extra AI call is needed (the AI is the backup) |
| The caption appeared before the interviewer spoke | Felt unnatural | The voice is made first; the caption appears word by word in time with it |
| Marco spoke with a woman's voice when the AI voice failed | The backup voice (gTTS) has only one, female voice | A male partner gets the browser's own male voice instead |
| "The AI is busy" when the free quota was used up | The real reason was hidden | A clear message explains the quota and that nothing is lost |
| The page grew longer with every answer | Scrolling during an interview | The transcript sits in a fixed box, newest first |
| The header was hidden under Streamlit Cloud's toolbar | Only online | More space at the top |

**Measured speed** (from the app's own timing log, online): the interviewer's reply takes about 1 to 8 s, the AI voice 3 to 5 s, and the speech-to-text step disappears when the browser writes the words down.

### 6.3 Screens from a full test interview

| | |
|---|---|
| ![Setup](docs/images/final-2-setup.png) | ![Prep sheet](docs/images/final-3-prep.png) |
| *Figure 11. Setup: CV, job ad, interview type and language.* | *Figure 12. The prep sheet starts with the three context questions.* |
| ![Report card](docs/images/final-7-report.png) | ![Tips with sources](docs/images/final-8-tips.png) |
| *Figure 13. The report card: overall score and each criterion.* | *Figure 14. Each tip quotes the user and names its source slide.* |

![Ask the coach](docs/images/final-9-coach.png)

*Figure 15. Ask the coach answers from slide 22 of the course and shows the source.*

### 6.4 Evaluation plan (next step)

The main research question is: **can an AI judge with a fixed rubric score interview answers consistently and in line with human raters?** The plan in [`evaluation/PLAN.md`](evaluation/PLAN.md) uses 40 answers, two human raters, weighted kappa and within-one-point agreement, a consistency test, a length-bias test and a pilot with Erasmus and Croatian students in Rijeka and students from Messina, with consent. The rubric and the test answers will be frozen in one commit before the judge is run, and every result will be reported, including failures. This part is not done yet.

## 7. Conclusion

**Features:** voice interview practice tailored to a CV and job ad, four interview types, any custom conversation, a prep sheet that reads the context first, a report card with quotes, tips with sources and attempt comparison, Ask the coach, three languages, and a public link.

**Advantages:**

- **Grounded in the course.** The advice comes from the course slides and official guides, and every tip shows its source.
- **Honest by design.** Quotes are checked, scores must match the tips, and grammar and accent are not scored.
- **Reliable.** Backup models, a backup voice and clear messages mean the student never sees a crash.
- **Free to run** for normal use, with a daily limit to protect the key.

**Possible improvements:**

1. Run the human-rater evaluation and the pilot (section 6.4).
2. Faster replies by streaming the interviewer's text while the voice is made.
3. A paid or second AI key for many users at once.
4. Simple delivery metrics from the voice (speaking speed, filler words, long pauses).
5. The interface itself in Croatian, not only the conversation.

## 8. Run it yourself

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # add a Gemini key to use the real model
streamlit run app.py
```

Without a key, Tesfa runs in **demo mode** with scripted replies, so anyone can see the interface. Tests need no key:

```bash
python -m pytest
```

## 9. Project structure

| Path | Purpose |
|---|---|
| `app.py` | The Streamlit app: pages, interview room, report card, coach |
| `tesfa/partner.py` | The interviewer and its role rules |
| `tesfa/judge.py` | The judge: rubric scores, quote check, score-tip check, sources |
| `tesfa/prep.py` | The prep sheet |
| `tesfa/knowledge.py` | The knowledge base and BM25 search |
| `tesfa/coach.py` | Ask the coach |
| `tesfa/scenarios.py` | Interview types and custom scenarios |
| `tesfa/llm.py` | One interface for Gemini, Nebius and demo mode, with retries and backups |
| `tesfa/voice.py` | Speech to text and the AI voice |
| `tesfa/recorder.py` | The mic with ✕ and ✓ and live words |
| `tesfa/browser_voice.py` | The backup voice from the browser |
| `tesfa/languages.py` | English, Croatian and Italian |
| `knowledge/kb.json` | The knowledge base: 37 passages and 7 sources |
| `scenarios/*.json` | Interview types, questions and rubrics |
| `evaluation/` | The evaluation plan, the rubric, personas and the agreement script |
| `tests/` | 60 tests that run without a key |

## 10. Limitations

- The human-rater evaluation and the pilot are planned, not done yet.
- I wrote the knowledge base passages myself from the sources, and they are not approved by the course or the organisations.
- The free AI quota limits how many people can practise at the same time.
- Speech-to-text keeps the words but not the tone of voice.
- The interface is in English; only the conversation changes language.
- Tesfa is practice feedback, not a hiring decision.

## License

MIT. See [LICENSE](LICENSE).

## Author

**Nanbon Tadele Alemu** · Erasmus student at FIDIT, University of Rijeka, from the University of Messina · [github.com/nanbont](https://github.com/nanbont)
