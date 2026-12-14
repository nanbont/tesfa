"""ተስፋ · Tesfa: practise the conversation before it happens.

Flow: choose (job interview or your own scenario) -> prep sheet -> practise
by voice or text -> written feedback -> try again.
Ask the coach: questions about interviews and CVs, answered from the knowledge base.
Run with:  streamlit run app.py
"""

import dataclasses
import html
import logging
import os

import streamlit as st

try:  # read keys from a local .env file if python-dotenv is installed
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from tesfa import coach, demo, examples, voice
from tesfa.avatars import avatar_svg
from tesfa.judge import judge
from tesfa.knowledge import KnowledgeBase
from tesfa.llm import ChatModel, config_from_env
from tesfa.partner import Partner
from tesfa.prep import make_prep_sheet
from tesfa.scenarios import build_custom, load_interviews, with_context
from tesfa.session_log import save_session

st.set_page_config(page_title="Tesfa · interview and conversation practice", page_icon="🎙️", layout="wide")

INTERVIEWS = load_interviews()
KB = st.cache_resource(KnowledgeBase.load)()  # course slides + official career guides, loaded once
PARTNER_CFG = config_from_env("PARTNER")
JUDGE_CFG = config_from_env("JUDGE")
# Long written replies (prep sheet, custom scenario) get more time than short spoken turns.
LONG_CFG = dataclasses.replace(PARTNER_CFG, timeout=max(PARTNER_CFG.timeout, float(os.getenv("LONG_TIMEOUT", "60"))))
DEMO = PARTNER_CFG.provider == "mock"
VOICE_ON = os.getenv("VOICE", "on") == "on"
VOICE_IN = VOICE_ON and not DEMO and bool(os.getenv("GEMINI_API_KEY"))

WAVE = "".join(f"<span style='height:{h}px'></span>" for h in [10, 18, 28, 16, 34, 24, 12, 30, 38, 22, 14, 26, 36, 20, 30, 16, 24, 32, 18, 12])

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&family=Noto+Sans+Ethiopic:wght@600&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {font-family: Inter, system-ui, sans-serif;}
.block-container {max-width: 1140px; padding-top: 1.2rem;}
.st-key-tts {margin-top:-6px;} .st-key-tts audio {height:34px;}
h1, h2, h3, h4 {font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -0.01em;}
.t-head {display:flex; align-items:center; justify-content:space-between; padding:6px 0 18px; border-bottom:1px solid #E3E6EE; margin-bottom:24px;}
.t-logo {display:flex; align-items:center; gap:12px;}
.t-mark {width:42px; height:42px; border-radius:12px; background:#141B2D; color:#fff; display:flex; align-items:center; justify-content:center;
         font-family:'Noto Sans Ethiopic', sans-serif; font-size:17px;}
.t-name {font-family:'Space Grotesk', sans-serif; font-weight:700; font-size:21px; line-height:1;}
.t-sub {font-size:12.5px; color:#5A6275;}
.t-pill {font-size:12px; font-weight:600; padding:4px 10px; border-radius:999px; background:#FFF1D6; color:#8A5A00;}
.t-hero {font-family:'Space Grotesk', sans-serif; font-size:46px; line-height:1.05; font-weight:700; margin:8px 0 12px;}
.t-lead {font-size:18px; color:#4A5265; line-height:1.55; max-width:720px;}
.t-eyebrow {font-size:12.5px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:#1F4FD1;}
.t-card {background:#fff; border:1px solid #E3E6EE; border-radius:18px; padding:22px 24px; height:100%;}
.t-card h4 {margin:.3rem 0 .4rem;}
.t-card p {color:#4A5265; margin:0;}
.t-tag {display:inline-block; font-size:12px; font-weight:600; color:#1F4FD1; background:#E6ECFB; padding:3px 10px; border-radius:999px;}
.t-tag.green {color:#0F7A55; background:#E0F4EC;} .t-tag.amber {color:#8A5A00; background:#FFF1D6;}
.t-stage {background:#141B2D; color:#fff; border-radius:24px; padding:30px 26px 26px; text-align:center;}
.t-stage .who {font-family:'Space Grotesk', sans-serif; font-size:21px; font-weight:700; margin-top:8px;}
.t-stage .role {font-size:13.5px; color:#B8C0D3;}
.t-stage .say {font-size:19px; line-height:1.5; margin:14px auto 0; max-width:560px;}
.t-wave {display:flex; gap:5px; align-items:center; justify-content:center; height:40px; margin-top:12px;}
.t-wave span {width:5px; border-radius:3px; background:#7FA2FF; display:inline-block;}
.t-cap {font-size:12px; font-weight:600;} .t-cap.p {color:#1F4FD1;} .t-cap.u {color:#0F7A55;}
.t-line {font-size:14px; line-height:1.5; color:#333A4D; margin:0 0 12px;}
.t-dark {background:#141B2D; color:#D5DAE6; border-radius:18px; padding:20px 22px;}
.t-dark b {color:#fff;}
.t-quote {font-style:italic; color:#4A5265; border-left:3px solid #E3E6EE; padding-left:12px; margin:8px 0;}
.t-rule {color:#1F4FD1; font-weight:600; font-size:12px;} .t-ctx {color:#8A5A00; font-weight:600; font-size:12px;}
.t-score {display:grid; grid-template-columns: minmax(0,1fr) 72px; gap:4px 16px; align-items:center; margin-bottom:10px;}
.t-bar {height:10px; border-radius:5px; background:#EEF0F5; grid-column: 1 / span 2;}
.t-bar div {height:10px; border-radius:5px; background:#1F4FD1;}
.t-bar.prev div {background:#B9C2D6;}
div.stButton > button {border-radius:12px; min-height:46px; font-weight:600;}
.t-src {font-size:12.5px; color:#5A6275; margin-top:10px; border-top:1px solid #EEF0F5; padding-top:8px;}
</style>""", unsafe_allow_html=True)


def esc(s) -> str:
    return html.escape(str(s))


def model(cfg, mock):
    return ChatModel(cfg, mock_replies=mock if cfg.provider == "mock" else None)


def go(page: str, **kw):
    st.session_state.update(page=page, **kw)


BUSY = "The AI is busy right now. Nothing you wrote is lost. Please try again in a moment."
log = logging.getLogger("tesfa")
if not log.handlers:  # show model timings in the terminal, e.g. "gemini:gemini-3.8-flash answered in 2.31 s"
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)


def safely(action, *args, message: str = BUSY):
    """Run a step that needs the AI model. If it fails, show a friendly note instead of an error page."""
    try:
        return True, action(*args)
    except Exception:  # noqa: BLE001 - the user must never see a crash page
        log.exception("Model step failed")  # full details stay in the terminal for the developer
        st.session_state.notice = message
        return False, None


def header():
    pill = "<span class='t-pill'>Demo mode · no AI model connected</span>" if DEMO else ""
    st.markdown(f"""<div class='t-head'><div class='t-logo'><div class='t-mark'>ተስፋ</div>
      <div><div class='t-name'>Tesfa</div><div class='t-sub'>ተስፋ means hope · practise the conversation before it happens</div></div>
      </div>{pill}</div>""", unsafe_allow_html=True)
    if st.session_state.get("notice"):
        st.warning(st.session_state.pop("notice"), icon="⏳")


# ---------- pages ----------

def page_home():
    st.markdown("<div class='t-eyebrow'>For students and junior candidates</div>"
                "<div class='t-hero'>Practise the conversation<br>before it happens.</div>"
                "<div class='t-lead'>Paste your CV and the job ad, or describe any conversation you are nervous about. "
                "Tesfa prepares you, plays the other person by voice, and gives you honest written feedback that quotes your own words.</div>",
                unsafe_allow_html=True)
    st.write("")
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        st.markdown("<div class='t-card'><span class='t-tag'>Job interview</span><h4>Prepare for a real interview</h4>"
                    "<p>Your CV + the job ad → likely questions, what to say, and a practice interview: "
                    "HR screening, behavioural, or a one-way AI interview.</p></div>", unsafe_allow_html=True)
        st.button("Prepare for an interview", type="primary", use_container_width=True, on_click=go, args=("setup_interview",))
    with c2:
        st.markdown("<div class='t-card'><span class='t-tag green'>Any conversation</span><h4>Create your own scenario</h4>"
                    "<p>A meeting with your professor, asking for a deadline extension, speaking at a community meeting: "
                    "describe it, and practise it.</p></div>", unsafe_allow_html=True)
        st.button("Create a scenario", use_container_width=True, on_click=go, args=("setup_custom",))
    with c3:
        st.markdown(f"<div class='t-card'><span class='t-tag amber'>Ask the coach</span><h4>Ask about interviews and CVs</h4>"
                    f"<p>“How do I answer the weakness question?” Answers come from our course slides and official career guides, "
                    f"with the source shown ({len(KB.passages)} passages).</p></div>", unsafe_allow_html=True)
        st.button("Ask a question", use_container_width=True, on_click=go, args=("coach",))
    st.write("")
    a, b, c = st.columns(3)
    for col, (n, t, d) in zip((a, b, c), [
        ("1", "Read the context", "Who is this person? Where are you? What else is happening? Tesfa answers these first."),
        ("2", "Practise out loud", "The other person speaks, follows up and stays in role, like the real thing."),
        ("3", "Improve", "Feedback on a fixed rubric, with your own words quoted. Try again and compare.")]):
        col.markdown(f"<div class='t-card'><span class='t-tag'>{n}</span><h4>{t}</h4><p>{d}</p></div>", unsafe_allow_html=True)


def page_setup_interview():
    st.markdown("### Prepare for a job interview")
    st.caption("Your CV and the job ad are used only in this session. They are never saved.")
    if st.button("Fill in an example (Lena, junior web developer)"):
        st.session_state.cv_text = examples.EXAMPLE_CV
        st.session_state.ad_text = examples.EXAMPLE_JOB_AD
    left, right = st.columns(2, gap="large")
    cv = left.text_area("Your CV (paste the text)", key="cv_text", height=260)
    ad = right.text_area("The job ad", key="ad_text", height=260)
    st.markdown("**Which interview do you want to practise?**")
    labels = {s["id"]: f"{s['title']} · about {s['minutes']} min" for s in INTERVIEWS.values()}
    choice = st.radio("Interview type", list(labels), format_func=labels.get, horizontal=True, label_visibility="collapsed")
    st.caption(INTERVIEWS[choice]["description"])
    c1, c2 = st.columns([1, 3])
    c1.button("← Back", on_click=go, args=("home",), use_container_width=True)
    if c2.button("Prepare me", type="primary", use_container_width=True, disabled=not (cv.strip() and ad.strip())):
        ok, _ = safely(start_prep, with_context(INTERVIEWS[choice], cv, ad))
        st.rerun()


def page_setup_custom():
    st.markdown("### Create your own scenario")
    st.caption("Describe a real conversation you want to practise.")
    if st.button("Fill in an example (asking a professor for more time)"):
        for k, v in examples.EXAMPLE_SITUATION.items():
            st.session_state[f"c_{k}"] = v
    situation = st.text_area("What is the situation?", key="c_situation", height=100)
    l, r = st.columns(2, gap="large")
    other = l.text_input("Who will you talk to?", key="c_other_person")
    goal = r.text_input("What do you want to achieve?", key="c_goal")
    feeling = st.text_input("How do you feel about it? (optional)", key="c_feeling")
    c1, c2 = st.columns([1, 3])
    c1.button("← Back", on_click=go, args=("home",), use_container_width=True)
    if c2.button("Prepare me", type="primary", use_container_width=True, disabled=not (situation.strip() and goal.strip())):
        with st.spinner("Building your scenario..."):
            ok, scenario = safely(lambda: build_custom(situation, other, goal, feeling,
                                  model(LONG_CFG, [demo.custom_reply(situation, other, goal)])))
        if ok:
            safely(start_prep, scenario)
        st.rerun()


def start_prep(scenario: dict):
    with st.spinner("Preparing your prep sheet..."):
        sheet = make_prep_sheet(scenario, model(LONG_CFG, [demo.prep_reply(scenario)]), KB)
    go("prep", scenario=scenario, sheet=sheet, attempts=[])


def page_prep():
    s, sheet = st.session_state.scenario, st.session_state.sheet
    p = s["partner"]
    st.markdown(f"<div class='t-eyebrow'>Prep sheet</div><h2 style='margin:.2rem 0 1rem'>{esc(s['title'])}</h2>", unsafe_allow_html=True)
    ctx = sheet["context"]
    a, b, c = st.columns(3)
    for col, (q, ans) in zip((a, b, c), [("Who is this person?", ctx["who"]), ("Where are you?", ctx["where"]),
                                         ("What else is happening?", ctx["what_else"])]):
        col.markdown(f"<div class='t-card'><span class='t-tag amber'>{q}</span><p style='margin-top:10px'>{esc(ans)}</p></div>",
                     unsafe_allow_html=True)
    st.write("")
    l, r = st.columns(2, gap="large")
    with l:
        st.markdown("#### What they will probably ask")
        for q in sheet["likely_questions"]:
            st.markdown(f"- {q}")
        st.markdown("#### Watch out for")
        for w in sheet["watch_out"]:
            st.markdown(f"- {w}")
    with r:
        st.markdown("#### What to say")
        for t in sheet["talking_points"]:
            st.markdown(f"- {t}")
        st.markdown("#### How to prepare")
        for t in sheet["prepare_with"]:
            st.markdown(f"- {t}")
    if sheet.get("guides"):
        st.write("")
        st.markdown("#### From the course and official guides")
        cols = st.columns(len(sheet["guides"]))
        for col, g in zip(cols, sheet["guides"]):
            col.markdown(guide_card(g), unsafe_allow_html=True)
    st.write("")
    c1, c2 = st.columns([1, 3])
    c1.button("← Change", on_click=go, args=("home",), use_container_width=True)
    c2.button(f"Start practice with {p['name']}", type="primary", use_container_width=True, on_click=start_practice)


def guide_card(g: dict) -> str:
    lab = "<span class='t-rule'>General rule</span>" if g["kind"] == "general_rule" else "<span class='t-ctx'>Depends on context</span>"
    return (f"<div class='t-card'>{lab}<h4 style='font-size:16px'>{esc(g['title'])}</h4><p style='font-size:14px'>{esc(g['text'])}</p>"
            f"<div class='t-src'>📚 {esc(g['source'])}</div></div>")


def start_practice():
    def begin():
        s = st.session_state.scenario
        partner = Partner(s, model(PARTNER_CFG, demo.partner_replies(s)))
        partner.start()
        go("practice", partner=partner, spoken=0, last_audio=None, pending=None)
    safely(begin)


def page_practice():
    s, partner = st.session_state.scenario, st.session_state.partner
    p = s["partner"]
    turns = partner.transcript()
    attempt = len(st.session_state.attempts) + 1
    top_l, top_r = st.columns([3, 1])
    top_l.markdown(f"<div class='t-eyebrow'>Attempt {attempt}</div><h3 style='margin:.2rem 0 1rem'>{esc(s['title'])}</h3>",
                   unsafe_allow_html=True)
    top_r.button("End and get feedback", use_container_width=True, on_click=finish)

    main, side = st.columns([3, 2], gap="large")
    with main:
        last = turns[-1]["text"] if turns and turns[-1]["speaker"] == "partner" else ""
        st.markdown(f"<div class='t-stage'>{avatar_svg(p, 150)}"
                    f"<div class='who'>{esc(p['name'])}</div><div class='role'>{esc(p['role'])}</div>"
                    f"<div class='t-wave' aria-hidden='true'>{WAVE}</div>"
                    f"<div class='say'>“{esc(last)}”</div></div>", unsafe_allow_html=True)
        if VOICE_ON and last and st.session_state.spoken != len(turns):
            st.session_state.spoken = len(turns)
            try:
                sound, mime = voice.speak(last, p)
                with st.container(key="tts"):
                    st.caption(f"🔊 {p['name']} is speaking · press play to hear it again")
                    st.audio(sound, format=mime, autoplay=True)
            except Exception:
                log.exception("Text to speech failed")  # the caption is still shown
        st.write("")
        if partner.finished:
            st.success("The conversation is over.")
            st.button("Get my feedback", type="primary", on_click=finish, use_container_width=True)
        else:
            answer = None
            # a fresh recorder for every turn, so an old recording is never sent twice
            audio = st.audio_input("Press the mic to start. Press it again to stop and send.", key=f"mic_{len(turns)}")
            if audio is not None and audio.file_id != st.session_state.last_audio:
                st.session_state.last_audio = audio.file_id
                if VOICE_IN:
                    with st.spinner("Writing down what you said..."):
                        _, answer = safely(voice.transcribe, audio.getvalue(),
                                           message="I could not hear that recording. Please record again, or type your answer.")
                    if not answer:
                        st.rerun()
                else:
                    st.info("Voice answers need a model key. In demo mode, type your answer below.")
            pending = st.session_state.get("pending")
            if pending:
                st.info(f"Your last answer was not sent yet: “{pending}”")
                if st.button("Send it again", type="primary"):
                    answer = pending
            typed = st.chat_input("...or type your answer")
            answer = answer or typed
            if answer:
                with st.spinner(f"{p['name']} is thinking..."):
                    ok, _ = safely(partner.answer, answer)
                st.session_state.pending = None if ok else answer
                st.rerun()
    with side:
        lines = "".join(
            f"<div class='t-cap {'p' if t['speaker'] == 'partner' else 'u'}'>{esc(p['name'] if t['speaker'] == 'partner' else 'You')}</div>"
            f"<p class='t-line'>{esc(t['text'])}</p>" for t in turns)
        st.markdown(f"<div class='t-card'><div class='t-eyebrow' style='margin-bottom:10px'>Live captions</div>{lines}</div>",
                    unsafe_allow_html=True)
        st.write("")
        crit = "".join(f"<div>✓ {esc(c['name'])}</div>" for c in s["rubric"])
        st.markdown(f"<div class='t-dark'><b>You are scored on</b><div style='margin-top:8px;line-height:1.9'>{crit}</div></div>",
                    unsafe_allow_html=True)


def finish():
    s, partner = st.session_state.scenario, st.session_state.partner
    transcript = partner.transcript()
    ok, fb = safely(lambda: judge(s, transcript, model(JUDGE_CFG, [demo.judge_reply(s, transcript)]), KB),
                    message="The feedback could not be prepared right now. Your conversation is saved here. "
                            "Please press the feedback button again in a moment.")
    if not ok:
        return  # stay on the practice page with the conversation intact
    st.session_state.attempts.append(fb)
    try:
        save_session(s["id"], len(st.session_state.attempts), transcript, fb,
                     {"partner": vars(PARTNER_CFG), "judge": vars(JUDGE_CFG)})
    except OSError:
        log.exception("Could not write the session log")  # logging must never block the user
    go("feedback")


def page_feedback():
    s, attempts = st.session_state.scenario, st.session_state.attempts
    fb = attempts[-1]
    prev = {x["criterion"]: x["score"] for x in attempts[-2]["scores"]} if len(attempts) > 1 else {}
    st.markdown(f"<div class='t-eyebrow'>Feedback · attempt {len(attempts)}</div><h2 style='margin:.2rem 0 1rem'>{esc(s['title'])}</h2>",
                unsafe_allow_html=True)
    rows = ""
    for x in fb["scores"]:
        before = prev.get(x["criterion"])
        label = f"{before} → {x['score']}" if before else f"{x['score']} / 5"
        prev_bar = f"<div class='t-bar prev'><div style='width:{before * 20}%'></div></div>" if before else ""
        rows += (f"<div class='t-score'><b>{esc(x['name'])}</b><span style='text-align:right;font-weight:600'>{label}</span>"
                 f"{prev_bar}<div class='t-bar'><div style='width:{x['score'] * 20}%'></div></div></div>")
    note = "Attempt before in grey, this attempt in blue. " if prev else ""
    st.markdown(f"<div class='t-card'>{rows}<div style='font-size:13px;color:#5A6275'>{note}Scores from 1 to 5 on a fixed rubric.</div></div>",
                unsafe_allow_html=True)
    st.write("")
    st.markdown("#### What to change, in your own words")
    for x in fb["scores"]:
        lab = ("<span class='t-rule'>General rule</span>" if x["label"] == "general_rule"
               else "<span class='t-ctx'>Depends on context</span>")
        miss = "" if x["quote_found"] else " <small>(not found in your answers)</small>"
        src = fb.get("sources", {}).get(x.get("source", ""))
        src_html = f"<div class='t-src'>📚 Based on: {esc(src)}</div>" if src else ""
        st.markdown(f"<div class='t-card'>{lab} · {esc(x['name'])}<div class='t-quote'>“{esc(x['quote'])}”{miss}</div>{esc(x['tip'])}{src_html}</div>",
                    unsafe_allow_html=True)
        st.write("")
    if fb["phrases"]:
        items = "".join(f"<div>“{esc(ph)}”</div>" for ph in fb["phrases"])
        st.markdown(f"<div class='t-dark'><b>Phrases you can use next time</b><div style='margin-top:8px;line-height:1.9'>{items}</div></div>",
                    unsafe_allow_html=True)
    st.write("")
    c1, c2, c3 = st.columns(3)
    c1.button("Try again", type="primary", use_container_width=True, on_click=start_practice)
    c2.button("Back to the prep sheet", use_container_width=True, on_click=go, args=("prep",))
    c3.button("New practice", use_container_width=True, on_click=go, args=("home",))


COACH_EXAMPLES = ["How do I answer “Where do you see yourself in five years?”", "Can I say I am a perfectionist?",
                  "What does STAR mean?", "How long should a video CV be?", "What should I ask at the end of an interview?"]


def page_coach():
    st.markdown("<div class='t-eyebrow'>Ask the coach</div><h2 style='margin:.2rem 0 .3rem'>Questions about interviews and CVs</h2>",
                unsafe_allow_html=True)
    st.caption(f"Answers come from {len(KB.passages)} passages written from our course slides and official career guides "
               f"(Europass, EURES, MIT Career Advising). The source is always shown.")
    cols = st.columns(len(COACH_EXAMPLES))
    for col, q in zip(cols, COACH_EXAMPLES):
        if col.button(q, use_container_width=True):
            st.session_state.coach_q = q
    q = st.chat_input("Ask about interviews, CVs, LinkedIn or application letters...") or st.session_state.pop("coach_q", None)
    if q:
        with st.spinner("Looking in the guide..."):
            ok, a = safely(coach.answer, q, KB, None if DEMO else model(PARTNER_CFG, None))
        if ok:
            st.session_state.coach_last = (q, a)
    if st.session_state.get("coach_last"):
        q, a = st.session_state.coach_last
        st.markdown(f"<div class='t-cap u'>You asked</div><p class='t-line'>{esc(q)}</p>", unsafe_allow_html=True)
        if a["mode"] == "sources":
            st.markdown("<span class='t-tag green'>From the course and official guides</span>", unsafe_allow_html=True)
            st.markdown(a["text"])
            for p in a["passages"]:
                with st.expander(f"📚 {p['id']} · {p['title']} — {KB.source_label(p)}"):
                    st.write(p["text"])
                    url = KB.sources[p["source"]]["url"]
                    if url:
                        st.markdown(f"[Open the source]({url})")
        elif a["mode"] == "general":
            st.markdown("<span class='t-tag amber'>General advice from the AI · not from the course sources</span>", unsafe_allow_html=True)
            st.markdown(a["text"])
        else:
            st.info(f"{a['text']} Try one of the example questions above, or practise an interview.")
    st.write("")
    st.button("← Back", on_click=go, args=("home",))


st.session_state.setdefault("page", "home")
header()
{"home": page_home, "setup_interview": page_setup_interview, "setup_custom": page_setup_custom,
 "prep": page_prep, "practice": page_practice, "feedback": page_feedback, "coach": page_coach}[st.session_state.page]()
