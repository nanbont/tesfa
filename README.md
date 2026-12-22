<div align="center">

# ተስፋ · Tesfa

**Practise the conversation before it happens.**

*Tesfa (ተስፋ) means "hope" in Amharic.*

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-1.68-red) ![Models](https://img.shields.io/badge/models-Qwen%20%C2%B7%20DeepSeek%20%C2%B7%20Whisper%20%C2%B7%20Gemini-informational) ![Knowledge base](https://img.shields.io/badge/knowledge%20base-ChromaDB%20%C2%B7%2051%20passages-orange) ![Languages](https://img.shields.io/badge/languages-English%20%C2%B7%20Hrvatski%20%C2%B7%20Italiano-green) ![Tests](https://img.shields.io/badge/tests-125%20passing-brightgreen)

### 🌐 [Try it online: tesfa-interview.streamlit.app](https://tesfa-interview.streamlit.app)

</div>

Tesfa is a voice chatbot for practising job interviews and other difficult conversations. You paste your CV and the job ad, Tesfa prepares you, an AI interviewer asks you questions out loud, and at the end you get a report card that quotes your own words. Every tip shows which slide of our course, or which official career guide, it comes from. Then you try again and see what improved.

| 🤝 0.85–0.89 | 🎯 97% | ⚖️ 0.02 | ⚡ ~1 s |
|---|---|---|---|
| agreement of the AI judge with two human raters (weighted kappa; the two humans agree at 0.92) | of questions in English, Croatian and Italian find the right course passage | average score difference when a second-language speaker says the same thing (out of 5) | for the interviewer's reply |

*Measured on a fixed test set that was frozen before the judge was run. Details in [section 6](#6-testing), raw results in [`evaluation/results/`](evaluation/results).*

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
| 5 | **Voice in and out** | Answer with the mic (✕ cancels, ✓ sends) in any browser. Whisper writes the answer down on the server, with the technical words of the CV as hints. The interviewer speaks with a natural voice that matches the character and the language, with a caption that follows the voice. Typing works too. |
| 6 | **Report card** | Scores 1 to 5 on a fixed rubric, a quote from the user for each criterion, one tip per criterion with its source, phrases to use next time. |
| 7 | **Try again and compare** | A second attempt shows what went up or down, and a small chart shows progress in the session. |
| 8 | **Ask the coach** | Answers questions such as "Can I say I am a perfectionist?" only from the knowledge base, with the source. Off-topic questions are politely refused. |
| 9 | **Three languages** | The conversation can be in English, Croatian or Italian. |

**What it does not do:** it does not make hiring decisions, it does not score grammar, accent or fluency (unless they stop the meaning), and it never saves CVs or audio.

## 3. Data sources

### The sources

Tesfa's advice comes from a knowledge base of **51 short passages** in [`knowledge/kb.json`](knowledge/kb.json): 37 from the first version and 14 added in phase 12 for Ask the coach. I wrote each passage in my own words from these sources:

| Source | Type | What it gives Tesfa | Passages |
|---|---|---|---|
| *Kreativnost i razgovor za posao* (Stančin, 2026) | Course slides | What employers check, the goal behind each classic question, puzzle questions, creativity | 14 |
| *Izrada životopisa* (Stančin, 2026) | Course slides | CV rules, video CV, LinkedIn, the course final exam | 11 |
| *Kriteriji za bodovanje životopisa* (Stančin, 2026) | Course criteria | How the CV activity is scored | 1 |
| [Europass Hrvatska: Životopis](https://www.europass.hr/europass-dokumenti/zivotopis) | Official guide | Tailoring a CV, keywords, action verbs | 2 |
| [MIT Career Advising: the STAR method](https://capd.mit.edu/resources/the-star-method-for-behavioral-interviews) | University career guide | Structuring behavioural answers, preparing stories | 2 |
| [EURES: impressing employers in interviews](https://eures.europa.eu/how-impress-employers-job-interviews-2022-04-08_hr) | EU employment service | Research, strengths and weaknesses, closing questions, body language | 5 |
| My critical review (Alemu, 2026) | Own work | The three context questions; why cues depend on culture | 2 |
| [EURES: standing out in an online interview](https://eures.europa.eu/how-stand-out-online-job-interview-2020-04-17_en) | EU employment service | Video and recorded interviews: equipment, setting, eye contact | 4 |
| [Europass: the cover letter](https://europass.europa.eu/en/create-europass-cover-letter) | Official guide | Structure, length and style of a cover letter | 2 |
| [MIT Career Advising: LinkedIn profiles](https://capd.mit.edu/resources/linkedin-2/) | University career guide | What LinkedIn is for; headline, photo, summary, skills | 3 |
| [MIT Career Advising: interview primer](https://capd.mit.edu/resources/interview-primer/) | University career guide | "Tell me about yourself", preparing from the job ad, questions to ask, thank-you notes | 4 |
| [MIT Career Advising: salary negotiation](https://capd.mit.edu/resources/demystifying-the-salary-negotiation-process-5-key-takeaways-from-mit-alumni/) | University career guide | Salary questions and job offers | 1 |

The 14 coach passages use their own topics (online interview, cover letter, LinkedIn profile, after the interview, offer). The judge and the prep sheet of the four interview types use only the original topics, so the judge sees exactly the passages it was evaluated with.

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
    S1[Course slides<br/>interviews] --> KB[(knowledge/kb.json<br/>51 passages)]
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

The knowledge base is searched in two ways. **Meaning search** with ChromaDB finds passages that say the same thing in other words, or in another language. **Keyword search** (BM25) fills any free places and takes over if the embedding model is not available. Section 5, phase 8 shows why this order was chosen.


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
        REC[Voice recorder<br/>mic · ✕ cancel · ✓ send<br/>records audio in every browser]
        VO[Voice out<br/>an audio file in the character's voice]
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
        KB[(knowledge/kb.json<br/>51 passages)]
        VDB[(ChromaDB<br/>meaning search)]
        LOG[(logs/sessions.jsonl<br/>text transcripts only)]
    end

    subgraph AI[AI models through one OpenAI-compatible interface]
        Q[Qwen3 30B on Nebius<br/>the interviewer]
        D[DeepSeek V4.1 Flash on Nebius<br/>the judge]
        W[Whisper on Groq<br/>speech to text]
        MS[Microsoft neural voices<br/>the interviewer's voice]
        G[Gemini<br/>embeddings, backup]
    end

    CM --> SC
    CM --> KB
    KB --> VDB
    CM --> LOG
    CM --> AI
```

*Figure 4. The architecture. Each box is a module in the `tesfa/` folder.*

Three design decisions matter most:

- **Two separate AI roles, from different model families.** The partner (Qwen) only plays the person. The judge (DeepSeek) only scores, at temperature 0, after the conversation. Because the judge comes from another family, it does not simply prefer the style of the model it is judging. Whisper writes down what the student says, Microsoft's neural voices speak for the interviewer, and Gemini does the embeddings and is the backup for the others.
- **Scenarios are data.** Each interview type is a JSON file with the questions and the rubric. A new interview type needs no code.
- **It never breaks on a busy server.** A slow or busy model is retried, then a backup model takes over. If the free AI quota is used up, the user sees a clear message and keeps everything they wrote.
- **Voice is handled on the server.** The browser only records and plays audio, which every browser can do. Writing the answer down and making the voice happen on the server, so Chrome, Firefox, Safari and phones behave the same.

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
    H -->|yes, at most 2 in total| I[One short follow-up]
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
    participant M as AI models
    S->>B: presses the mic and speaks
    B-->>S: a moving wave (and live words in Chrome)
    S->>B: presses ✓
    B->>A: the recording
    A->>M: Whisper writes it down (about 0.5 s; Gemini is the backup)
    M-->>A: transcript
    A->>M: conversation so far + the answer (Qwen)
    M-->>A: interviewer's next line
    A->>M: make the voice (Microsoft neural voice; Gemini, then the browser, as backups)
    A-->>S: voice + caption in step with the audio
```

*Figure 6. What happens in one spoken turn.*

## 5. How I built it, step by step

I built Tesfa in Python with Streamlit, the platform from our course material. All work went through GitHub pull requests, from the first version (#1) to the fixes from the student testers (#47).

```mermaid
timeline
    title Tesfa in twelve phases
    Phase 1 : First version : partner, judge, quote check, demo mode, tests
    Phase 2 : Reliability : retries, backup models, time limits
    Phase 3 : Voice : speech in and out, matching voices and pictures
    Phase 4 : Knowledge base : 37 passages, BM25 search, sources in every tip, Ask the coach
    Phase 5 : New design : interview room, report card, progress chart
    Phase 6 : Live testing and fixes : recorder, faster turns, captions in time, quota handling
    Phase 7 : Online and languages : public link, daily limit, Croatian and Italian
    Phase 8 : ChromaDB : meaning search, measured on 30 questions in three languages
    Phase 9 : Models and speed : Qwen interviewer, DeepSeek judge, fairness rule
    Phase 10 : Evaluation : frozen test set, two human raters, fairness pairs
    Phase 11 : Student testers : five testers, voice on the server for every browser, cleaner endings
    Phase 12 : Final round : no repeated questions, judge v2, 14 coach passages, Croatian test
    Phase 13 : Phones and second testers : interface in the chosen language, roles in own scenarios, voice on phones, clean endings
```

*Figure 7. The thirteen phases of the project.*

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

It also folds accents, so *zivotopis* finds *životopis*. (In phase 8, meaning search with ChromaDB was added in front of it.) The judge now names a source for every tip, and the new interview type **The classic questions** uses the five questions from the slides, scored on whether the answer meets the question's hidden goal.

### Phase 5: the interview room

The practice screen looks like a video call, because most first interviews happen that way.

![Interview room](docs/images/final-5-room.png)

*Figure 8. The interview room: the interviewer's tile, your tile, a live clock, the question counter (follow-ups included), the live caption and the transcript.*

### Phase 6: live testing and fixes

I tested Tesfa myself by voice, with a real model, and fixed every problem I found (section 6.2). The biggest change was the recorder: one press to start, **✕** to cancel and **✓** to send, while the browser writes the words down live.

![Recording](docs/images/final-6-recording.png)

*Figure 9. While you speak, your tile lights up, the words appear live, and you send with ✓.*

### Phase 7: online and in three languages

Tesfa runs on Streamlit Community Cloud. The API key is stored as a secret, never in the code, and a daily limit stops a public link from using up the key. The conversation can be in English, Croatian or Italian: the interviewer, the prep sheet, the report card, the coach, the speech recognition and the voice all follow the choice.

![Croatian interview](docs/images/final-10-croatian.png)

*Figure 10. The same interview prepared in Croatian: the prep sheet, the questions and the advice are all in Croatian.*

### Phase 8: meaning search with ChromaDB

Professor Stančin suggested ChromaDB for the knowledge base. Keyword search only finds a passage that shares words with the question, and the passages are in English, so a question in Italian found nothing. I added ChromaDB with Gemini's multilingual embedding model: each passage is stored as a vector, and a question finds the passages closest in meaning. The passages are embedded once and kept on disk, so this costs almost nothing.

Before choosing how to combine the two searches, I measured them on 30 questions written the way a student would ask them (12 English, 9 Croatian, 9 Italian), each with the passages a good answer should come from:

| Method | Correct passage in the top 3 | English | Croatian | Italian |
|---|---|---|---|---|
| Keyword search (BM25) | 43% | 58% | 67% | **0%** |
| Meaning search (ChromaDB) | 97% | 100% | 100% | 89% |
| Both, merged equally (RRF) | 93% | 100% | 89% | 89% |
| **Tesfa: meaning first, keywords fill free places** | **97%** | **100%** | **100%** | **89%** |

Merging both equally was worse, because keyword matches pulled weaker passages up. So Tesfa ranks by meaning first. The similarity threshold (0.62) sits between the related questions (0.64 to 0.82) and off-topic ones such as "chocolate cake" (0.47 to 0.58), so the coach still refuses off-topic questions. Full results: [`evaluation/results/retrieval.md`](evaluation/results/retrieval.md). After the 14 coach passages were added (phase 12), the same test on all 51 passages gave the same 97% for meaning search and Tesfa's search; keyword search fell to 40% and equal merging to 80%, which confirms meaning first.

### Phase 9: models, speed and fairness

A test session with the timing log showed that the Gemini interviewer often timed out (20 s and more), while Qwen on Nebius answered every turn in about 1 s. So the interviewer is now **Qwen3 30B** and the judge **DeepSeek V4.1 Flash**, both through Nebius Token Factory with program credits. One interview costs about one cent. A slow model is no longer retried: Tesfa switches to the backup after 10 s.

The new interviewer brought two new problems, both found in testing: it sometimes ended the interview on its first line, and it asked a follow-up after almost every answer. Now the interview ends only when every main question has been answered, and there are at most two follow-ups.

The judge also took a point off for "uh" and "um". Grammar, accent and fluency must not be scored, because many users speak a second language. So filler sounds are removed before the judge sees the answers, the judge is told that the answers were spoken and transcribed, and any tip about fluency is flagged.

### Phase 10: evaluation

The judge was tested against two human raters and on pairs of fluent and second-language answers, on a test set frozen before the judge was run (section 6.4).

### Phase 11: student testers and voice on the server

Five students who were not part of the project tested Tesfa online, one after the other (section 6.5). They praised the report card, the follow-ups and "try again and compare", but voice was not reliable: on some nights it could not hear the answer, Firefox cut long answers to a few words, the browser's voice sounded robotic and gave Ana a male voice in Firefox.

The Streamlit log showed why. On the bad nights Google's servers were overloaded: the Gemini speech step timed out again and again and returned errors 503 and 429, so one answer could wait 83 s. Chrome also stops writing down words after a short pause, and Firefox cannot write them down at all.

So the voice moved to the server. The browser now only records and plays audio, which every browser can do:

- **Speech to text:** Whisper (large-v3-turbo) on Groq, free, writes every answer down in 0.3 to 0.7 s, with the technical words from the CV as hints (scikit-learn, Node.js). Gemini and the browser's own words are the backups.
- **Text to speech:** Microsoft's neural voices (through edge-tts), with a fixed male or female voice for each character in English, Croatian and Italian. Gemini's voice and the browser's voice are the backups. Because the audio length is known, the caption follows the voice.

The testers also found two conversation bugs, both fixed: the interviewer sometimes asked one more question after the interview had ended, and an own scenario (asking a manager for fewer hours) got job-interview advice in its prep sheet.

### Phase 12: final round

Three changes came from the last tests:

- **No repeated questions.** In a Croatian test with deliberately empty answers ("hvala"), Petra asked the same question four times. Now, when the interviewer is about to repeat a question it already asked, it is asked once more with a note to move on to the next main question.
- **Judge v2.** The evaluation (section 6.4) and a student tester both found the judge too generous: ordinary answers got 4 out of 5. Judge v2 adds a clear scale: 3 is an ordinary answer, 4 needs a concrete, checkable detail in every answer, 5 is rare, and a "thank you" or a few words score at most 2. Judge v2 is run on the same frozen test set and compared with v1 against the same human raters (`python evaluation/run_judge.py`, then `python evaluation/compare_judges.py`); the results are in [`evaluation/results/judge_v1_v2.md`](evaluation/results/judge_v1_v2.md). The scale made the judge **more consistent but not stricter**: the identical score in all three runs went from 65% to 82%, agreement stayed the same (kappa 0.90 and 0.84), but the mean score stayed at about 3.0 against 2.68 and 2.44 for the humans. Judge v2 is kept in the app; v1 stays available with `JUDGE_VERSION=1` (section 6.4).
- **14 new passages for Ask the coach.** The coach could not explain what LinkedIn is. The new passages cover LinkedIn profiles, cover letters, online and recorded interviews, "tell me about yourself", questions to ask at the end, thank-you notes and salary questions, from EURES, Europass and MIT Career Advising. On 15 new test questions in three languages, meaning search puts a correct passage first for all 15 (keyword search alone: 14 of 15).
- **A clean evaluation run.** The first judge v2 run hit Gemini's free embedding limit (100 per minute, 1,000 per day), so the judge got keyword-only passages and could not be compared fairly with v1. The scripts now wait on the per-minute limit, embed each question only once and keep it on disk, and mark every row that used a backup model or keyword search, so it can be judged again with `--redo`. The results above come from a run with no such rows.
- **Roles in own scenarios.** In my own tests, the AI sometimes played the user: the professor asked for the extension, and the roommate asked to buy the coffee maker. The situation is written in the first person, and the prompt did not say who "I" is. Now the AI is told that "I" is the user, it only greets and lets the user raise the topic, it uses the user's names and currency, and the judge and the prep sheet get both roles. An own scenario also gets only the sources that fit it.

## 6. Testing

### 6.1 Automatic tests

125 automatic tests run without an API key (`python -m pytest`):

| File | Tests | What they check |
|---|---|---|
| `test_core.py` | 24 | Every interview type runs from prep sheet to report card; the CV and job ad reach the interviewer; invented quotes are flagged; the interview ends with a goodbye, never with a question; a repeated question is replaced by the next one; in an own scenario the AI plays the other person and the judge gets both roles; a question is never repeated; the interview never ends on a question and always with a goodbye |
| `test_reliability.py` | 16 | Retries, backup models, skipping a model on a quota error or a timeout, error messages never show a key |
| `test_knowledge.py` | 30 | Every passage has a real source; search finds the right passage (also in Croatian); off-topic questions find nothing; a 5/5 with a request to change is capped at 4; each source is shown once; own situations get no interview advice; the coach passages never reach the judge; an own situation gets no unrelated source |
| `test_voices.py` | 25 | Whisper is used first and Gemini is the backup; CV words are passed as hints; each character has a fixed neural voice per language and gender, tried twice before a backup; the transcript keeps only the words; one short retry; on phones a backup voice instead of silence; the phone player and the recording inside the tap; the Azure backup |
| `test_languages.py` | 5 | The chosen language reaches the interviewer, the prep sheet, the judge and the coach; the coach refuses off-topic questions in that language; Croatian prompts ask for standard Croatian and one grammatical gender |
| `test_vectors.py` | 13 | ChromaDB is built once and reused; a question in another language finds the passage; a broken embedding model falls back to keyword search; in the evaluation, a quota error is waited out and a question is embedded only once |
| `test_fairness.py` | 4 | Filler sounds are removed before judging; tips about fluency are flagged; quotes still match |
| `test_ui_text.py` | 4 | Every label exists in Croatian and Italian with the same placeholders; every criterion has a translated name; a missing label never stops the page |
| `test_evaluation.py` | 4 | The agreement numbers (exact, within one point, weighted kappa) are computed correctly; judge v2 adds the strict scale and v1 stays as evaluated |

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
| The Gemini interviewer timed out again and again (up to 70 s for one reply) | The conversation stopped | Qwen on Nebius as the interviewer (about 1 s), switching to a backup after 10 s |
| The interview ended on the first question | The new model added the end mark too early | The interview ends only after all main questions, and never on a question |
| Almost ten questions in a "5 question" interview | A follow-up after every short answer | At most two follow-ups, then the interviewer closes |
| A point lost for "uh" and "um" | Unfair to second-language speakers | Fillers are removed before judging; fluency tips are flagged |

**Measured speed** (from the app's timing log): writing down an answer with Whisper takes 0.3 to 0.7 s, the interviewer's reply (Qwen on Nebius) about 1 s, the interviewer's voice 1 to 4.5 s, and a knowledge-base search 0.4 s. The judge needs 2 to 5 s for a whole report card.

### 6.3 Screens from a full test interview

| | |
|---|---|
| ![Setup](docs/images/final-2-setup.png) | ![Prep sheet](docs/images/final-3-prep.png) |
| *Figure 11. Setup: CV, job ad, interview type and language.* | *Figure 12. The prep sheet starts with the three context questions.* |
| ![Report card](docs/images/final-7-report.png) | ![Tips with sources](docs/images/final-8-tips.png) |
| *Figure 13. The report card: overall score and each criterion.* | *Figure 14. Each tip quotes the user and names its source slide.* |

![Ask the coach](docs/images/final-9-coach.png)

*Figure 15. Ask the coach answers from slide 22 of the course and shows the source.*

### 6.4 Evaluation: can the AI judge be trusted?

The research question is: **does the AI judge score interview answers consistently, in line with human raters, and fairly for second-language speakers?**

**Material.** 24 answers to the five classic interview questions from the course slides (8 strong, 8 medium, 8 weak), all from one fictional candidate, and 12 pairs of answers with the same content, one fluent and one with filler sounds, simple grammar and small speech-recognition errors. All of it was frozen in one commit before the judge was run ([`evaluation/frozen/`](evaluation/frozen)), so nothing could be adjusted afterwards. Plan: [`evaluation/PLAN.md`](evaluation/PLAN.md).

**Raters.** The judge (DeepSeek V4.1 Flash, temperature 0), the author, and a second rater: a fellow Erasmus student who was not involved in the project and did not see the judge's scores or the designed quality. His first sheet was discarded because AI help could not be ruled out, and he scored again by hand.

**Agreement with humans** (96 scores each: 24 answers × 4 criteria):

| Comparison | Same score | Within 1 point | Weighted kappa |
|---|---|---|---|
| Author vs second rater (human vs human) | 71% | 99% | 0.92 |
| Judge vs author | 58% | 97% | 0.89 |
| Judge vs second rater | 45% | 95% | 0.85 |

The judge agrees with each human almost as much as the two humans agree with each other. It is, however, **more generous**: its average score is 2.96, the author's 2.68 and the second rater's 2.44. When it disagrees with the second rater, it is higher 50 times and lower 3 times.

**Designed quality and quotes.** Mean judge score: strong 4.81, medium 2.78, weak 1.28. For every question the judge put the answers in the designed order (37 of 37 pairs). Every quote (100%) was found word for word in the answer.

**Consistency.** Each answer was judged three times. The score was identical in all three runs for 65% of the scores and within one point for 97%. Even at temperature 0 the model is not fully deterministic.

**Fairness to second-language speakers:**

| Filler cleaning | Pairs | Average difference (fluent minus second-language) | Tips about fluency or grammar |
|---|---|---|---|
| On (as in the app) | 12 | −0.02 | 0 |
| Off | 12 | −0.02 | 0 |

With the same content, the second-language version scored the same on average, and no tip mentioned fillers, grammar or accent. The small differences inside single pairs are of the same size as the run-to-run variation above.

Full tables: [`evaluation/results/judge.md`](evaluation/results/judge.md). Every judge call is in [`judge_runs.jsonl`](evaluation/results/judge_runs.jsonl) with the model, the date and the commit, and `python evaluation/summarise.py` recomputes every number.

**Judge v2 on the same test set** (phase 12):

| Measure | Judge v1 | Judge v2 |
|---|---|---|
| Mean score (humans 2.68 and 2.44) | 2.96 | 3.03 |
| Weighted kappa with rater A / rater B | 0.89 / 0.85 | 0.90 / 0.84 |
| Higher / lower than rater B | 50 / 3 | 55 / 2 |
| Strong, medium, weak answers | 4.81, 2.78, 1.28 | 4.81, 2.91, 1.38 |
| Identical in all three runs | 65% | 82% |
| Fairness (fluent minus second-language) | −0.02 | +0.17 |

The stricter scale in words did not lower the scores, but it made them more stable. The fairness difference comes mostly from one pair out of 12 (five pairs higher, two lower, five equal) and is within the run-to-run variation; it is the first number to check again if the judge changes. Every v2 call is in [`judge_runs_v2.jsonl`](evaluation/results/judge_runs_v2.jsonl).

### Phase 13: phones and the second round of testers

Three more testers (T6 to T8) and my own tests on an iPhone (Safari, Chrome, Edge, Opera) found problems a computer never showed:

- **The interface in the chosen language.** A Croatian tester saw English buttons in a Croatian interview. Everything from the prep sheet to the report card now follows the conversation language (`tesfa/ui_text.py`).
- **Microphone and voice on phones.** On iPhone every browser uses Safari's engine, and sound may only start inside a tap. The recording now starts inside the tap (before, it often recorded silence), the browser's own speech recognition is off on iPhone (it competed for the microphone), and a voice player unlocked by the first tap plays every line by itself (`tesfa/player.py`). Safari on a Mac uses the same player.
- **A busy voice service.** The log showed the free neural voice service closing connections when busy. Tesfa retries once after half a second; on phones a backup voice is used instead of the silent browser voice. An Azure Speech backup with the same voices is prepared (`AZURE_SPEECH_KEY`).
- **Clean endings.** The interview never ends on a question, a goodbye is added when the last line has none, and a question is never shown twice.
- **Debugging on the server.** After one update every phone showed a `KeyError`: Streamlit had reloaded `app.py` but kept an older version of a new module in memory. A reboot fixed it, and a missing label now falls back to English instead of stopping the page.

| Device and browser | Partner speaks by itself | Microphone | Ending |
|---|---|---|---|
| Computer, Chrome (Linux) | Yes; once a male backup voice for one line | Yes | Clean goodbye |
| Computer, Firefox (Linux) | Yes | Yes (Whisper) | Clean goodbye |
| iPhone, Chrome | Yes, after the first tap | Yes, every answer | Clean goodbye |
| iPhone, Safari | Yes; one line late when the voice service was busy | Yes; once "send again" was needed | Clean goodbye |
| iPhone, Opera | Yes; two lines in the backup voice | Yes | Clean goodbye |
| Brave (tester T8) | No sound once the browser's backup voice was used | Yes | Fixed afterwards |
| Mac, Safari and Chrome | Not tested yet | | |

Typing, the prep sheet, the report card and Ask the coach work in every browser.

### 6.5 Testing with students

Eight people who were not part of the project (two local students, two Erasmus students, two other international students, two working people) tested Tesfa online in two rounds, T1 to T5 and T6 to T8, and filled in an anonymous form. The problems they reported were fixed before the next round. Between them they tried all four interview types, an own scenario and the coach, in all three languages.

| Statement (1 to 5) | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | Average |
|---|---|---|---|---|---|---|---|---|---|
| The interviewer felt realistic | 4 | 4 | 3 | 5 | 4 | 4 | 4 | 5 | 4.1 |
| The feedback was useful | 5 | 5 | 4 | 4 | 4 | 4 | 5 | 5 | 4.5 |
| The feedback was fair to me | 5 | 4 | 4 | 4 | 4 | 4 | 5 | 5 | 4.4 |
| I trust the scores | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 5 | 4.1 |
| It was easy to use | 5 | 4 | 4 | – | 5 | 4 | 5 | 5 | 4.6 |
| The replies came fast enough | 4 | 4 | 4 | 4 | 5 | 5 | 4 | 4 | 4.3 |
| I would use Tesfa before a real interview | 5 | 4 | 4 | 4 | 5 | 5 | 5 | 5 | 4.6 |

What they found most useful: the report card that quotes their own words and names the course slide, "try again and compare", the realistic follow-ups, practising an own situation in Italian, and the one-way AI interview.

| Tester | What they reported | What changed |
|---|---|---|
| T1 | The clock showed "23:08 / about 12 min" | Only the time so far is shown, next to the question counter |
| T1 | The coach refused an off-topic question in English although Croatian was chosen | The refusal is in the chosen language |
| T1 | After the end, the screen still said "waiting for you" and "mic ready" | Both tiles show that the interview is finished; one button to the report card |
| T1, T2 | The caption appeared before the voice, or stayed empty while "speaking" | The voice is an audio file of known length, and the caption follows it |
| T1 | The Croatian sometimes used Serbian words and changed grammatical gender | The prompts ask for standard Croatian and keep the character's gender |
| T2, T3 | Voice could not hear the answer, or Firefox cut a 14 s answer to a few words | Whisper on the server writes every answer down, the same way in every browser |
| T3, T4 | The voice sounded robotic, and Ana had a male voice in Firefox | Microsoft's neural voices, with a fixed voice for each character |
| T3 | An own scenario got job-interview tips in the prep sheet | Own situations get no interview advice, only passages that fit them |
| T4 | The interviewer asked one more question after the interview had ended | The interviewer is told how many questions are left, and the last line is always a goodbye |
| T5 | "scikit-learn" and "Pandas" were misheard | The technical words from the CV are given to Whisper as hints |
| T2 | "Concise" was too generous for 2-word answers | Partly: judge v2 limits a few words to 2 points; the general leniency remains (section 6.4) |
| T6 | Buttons and labels in English during a Croatian interview | Everything from the prep sheet to the report card follows the chosen language |
| T6 | Small gender and plural mistakes in Croatian | A limitation of the model (section 10) |
| T6, T8 | A question after the last one; Marco ended without a goodbye | Never a question at the end; a goodbye is always added |
| T6, T7, T8 | A robotic browser voice at times; no sound on Brave | One short retry of the neural voice; on phones a backup voice instead of silence |

After the fixes, full voice interviews in Chrome and Firefox worked: every answer was written down completely in under a second, and the interviewer kept one voice to the end.

### 6.6 Every functionality, and how it was tested

| Functionality | Automatic tests | My live tests | Student testers |
|---|---|---|---|
| Interview practice, four types | `test_core.py` | All four types, by voice and text | T1 to T5: all four types |
| Tailoring to the CV and job ad | `test_core.py` | Questions and tips named the CV projects and the company | T5: "pulled my exact Python, Pandas and thesis details" |
| Any conversation (own scenario) | `test_core.py`, `test_knowledge.py` | Asking a manager for fewer hours; a professor and a deadline; a roommate and a coffee maker | T3, in Italian; roles were mixed up at first (fixed) |
| Prep sheet | `test_core.py`, `test_knowledge.py` | Context questions, likely questions, sources | T3 (found the interview tips bug) |
| Voice in and out | `test_voices.py` | Chrome and Firefox, English and Croatian | T2 to T5 |
| Report card | `test_core.py`, `test_knowledge.py`, `test_fairness.py` | Quotes checked by hand; fair to fillers | All five rated usefulness 4 or 5 |
| Try again and compare | `test_core.py` | Second attempt with the changes shown | T2 named it the most useful part |
| Ask the coach | `test_knowledge.py`, `test_vectors.py` | Course questions, off-topic refusal, new topics | T2 |
| Three languages | `test_languages.py` | Croatian interview with Petra's Croatian voice | T1 (Croatian), T3 (Italian) |
| Evaluation of the judge | `test_evaluation.py` | Frozen test set, two human raters, v1 and v2 | T2 confirmed the leniency |

## 7. Conclusion

**Features:** voice interview practice tailored to a CV and job ad, four interview types, any custom conversation, a prep sheet that reads the context first, a report card with quotes, tips with sources and attempt comparison, Ask the coach, three languages, and a public link.

**What the evaluation showed:** the judge ranks answers like humans do and agrees with them almost as much as two humans agree with each other, it never invented a quote, and it does not punish second-language speakers. Its weak points are that it is slightly too generous and not fully consistent from run to run.

**Advantages:**

- **Grounded in the course.** The advice comes from the course slides and official guides, found by meaning search in three languages, and every tip shows its source.
- **Honest by design.** Quotes are checked, scores must match the tips, and grammar and accent are not scored.
- **Reliable.** Backup models, backup voices and clear messages mean the student never sees a crash, and voice works the same in every browser.
- **Cheap to run:** about one cent per interview, with a daily limit to protect the keys.

**Possible improvements:**

1. Make the judge stricter with example answers for each score in the prompt; a scale in words made it more consistent but not stricter (section 6.4). The frozen test set and `compare_judges.py` can check any new version against the same human scores.
2. Judge each answer more than once and use the middle score, to make scores more stable.
3. More raters and real candidate answers instead of written ones.
4. Simple delivery metrics from the voice (speaking speed, filler words, long pauses).
5. The interface itself in Croatian, not only the conversation.

## 8. Run it yourself

```bash
git clone https://github.com/nanbont/tesfa.git
cd tesfa
pip install -r requirements.txt
cp .env.example .env      # add the Nebius, Gemini and Groq keys to use the real models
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
| `tesfa/knowledge.py` | The knowledge base: meaning search first, BM25 keyword search as backup |
| `tesfa/vectors.py` | ChromaDB and the multilingual embeddings |
| `tesfa/coach.py` | Ask the coach |
| `tesfa/scenarios.py` | Interview types and custom scenarios |
| `tesfa/llm.py` | One interface for Gemini, Nebius and demo mode, with retries and backups |
| `tesfa/voice.py` | Speech to text and the AI voice |
| `tesfa/recorder.py` | The mic with ✕ and ✓, records audio in every browser |
| `tesfa/browser_voice.py` | The backup voice from the browser |
| `tesfa/languages.py` | English, Croatian and Italian |
| `knowledge/kb.json` | The knowledge base: 51 passages and 12 sources |
| `scenarios/*.json` | Interview types, questions and rubrics |
| `evaluation/` | Plan, frozen test set, human ratings, scripts and results |
| `scripts/` | Checks for the Nebius setup and the reply speed |
| `tests/` | 83 tests that run without a key |

## 10. Limitations

- The evaluation uses answers I wrote for one fictional candidate, two raters who are not experts, and small samples, so the results are descriptive. I knew the designed quality of the answers when I scored them; the second rater did not.
- The judge is slightly more generous than humans and not fully consistent between runs.
- I wrote the knowledge base passages myself from the sources, and they are not approved by the course or the organisations.
- The models run on program credits and free keys (Gemini, Groq), which limits how many people can practise at the same time. The neural voices come through edge-tts, an unofficial package; if it stops working, the backup voices take over.
- Speech-to-text keeps the words but not the tone of voice.
- Voice mode depends on the browser: on an iPhone the first tap unlocks the sound and rarely one more tap is needed; Brave can block the browser's own backup voice. Typing works everywhere.
- When the free neural voice service is busy, a backup voice speaks some lines, so the voice can change within a conversation.
- The Croatian of the models still has small grammar mistakes (gender, plural). The source cards under a coach answer show the original passage text in English.
- Tesfa is practice feedback, not a hiring decision.

## License

MIT. See [LICENSE](LICENSE).

## Author

**Nanbon Tadele Alemu** · Erasmus student at FIDIT, University of Rijeka, from the University of Messina · [github.com/nanbont](https://github.com/nanbont)
