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
import time

import streamlit as st
import streamlit.components.v1 as components

try:  # read keys from a local .env file if python-dotenv is installed
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from tesfa import coach, demo, examples, guide, languages, start_text, vectors, voice
from tesfa.player import is_phone, needs_tap_player, play_on_phone, unlock_on_tap
from tesfa.ui_text import criterion, shown, steps, t
from tesfa.avatars import avatar_svg
from tesfa.browser_voice import say as browser_say
from tesfa.judge import judge
from tesfa.knowledge import KnowledgeBase
from tesfa.llm import ChatModel, config_from_env
from tesfa.partner import MAX_FOLLOW_UPS, Partner
from tesfa.prep import make_prep_sheet
from tesfa.recorder import browser_words_complete, record
from tesfa.scenarios import build_custom, load_interviews, with_context
from tesfa.session_log import save_session

st.set_page_config(page_title="Tesfa · interview and conversation practice", page_icon="🎙️", layout="wide")

INTERVIEWS = load_interviews()
PARTNER_CFG = config_from_env("PARTNER")
JUDGE_CFG = config_from_env("JUDGE")
# Long written replies (prep sheet, custom scenario) get more time than short spoken turns.
LONG_CFG = dataclasses.replace(PARTNER_CFG, timeout=max(PARTNER_CFG.timeout, float(os.getenv("LONG_TIMEOUT", "60"))))
DEMO = PARTNER_CFG.provider == "mock"
VOICE_ON = os.getenv("VOICE", "on") == "on"
VOICE_IN = VOICE_ON and not DEMO and bool(os.getenv("GEMINI_API_KEY") or os.getenv("GROQ_API_KEY"))


@st.cache_resource
def load_knowledge() -> KnowledgeBase:
    """Course slides + official career guides, loaded once: keyword search, plus ChromaDB meaning search if it can start."""
    kb = KnowledgeBase.load()
    return kb.use_vectors(None if DEMO else vectors.build(kb.passages))


KB = load_knowledge()

WAVE = "".join(f"<span style='animation-delay:{i * 0.07:.2f}s'></span>" for i in range(24))

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&family=Noto+Sans+Ethiopic:wght@600;700&display=swap');
:root {--ink:#0E1526; --muted:#5B6478; --line:#E4E7EF; --bg:#F6F7FB; --blue:#3157F6; --gold:#F4A62A; --green:#12805C; --call:#0B1020;}
html, body, [class*="css"], .stMarkdown, button, input, textarea {font-family: Inter, system-ui, sans-serif;}
.stApp {background: var(--bg);}
.block-container {max-width: 1180px; padding-top: 3.6rem; padding-bottom: 4rem;}
h1, h2, h3, h4 {font-family: 'Space Grotesk', sans-serif !important; letter-spacing: -0.02em; color: var(--ink);}
.st-key-tts {margin-top:-4px;} .st-key-tts audio {height:34px;}
[data-testid="stHeaderActionElements"] {display:none;}
div.stButton > button {border-radius:12px; min-height:46px; font-weight:600; border:1px solid var(--line);}
div.stButton > button[kind="primary"] {background: var(--blue); border-color: var(--blue); color:#fff;}
div.stButton > button[kind="primary"]:disabled {opacity:.45; color:#fff;}

/* header */
.t-head {display:flex; align-items:center; justify-content:space-between; padding:4px 0 16px; margin-bottom:22px; border-bottom:1px solid var(--line);}
.t-logo {display:flex; align-items:center; gap:12px;}
.t-mark {width:44px; height:44px; border-radius:13px; color:#fff; display:flex; align-items:center; justify-content:center;
         background: radial-gradient(circle at 50% 120%, var(--gold) 0 34%, #1B2440 35%); font-family:'Noto Sans Ethiopic', sans-serif; font-size:15px; font-weight:700;}
.t-name {font-family:'Space Grotesk', sans-serif; font-weight:700; font-size:21px; line-height:1; color:var(--ink);}
.t-sub {font-size:12.5px; color:var(--muted); margin-top:3px;}
.t-pill {font-size:12px; font-weight:600; padding:5px 11px; border-radius:999px; background:#FFF1D6; color:#8A5A00;}
.t-pill.live {background:#E1F5EC; color:var(--green);}

/* home */
.t-eyebrow {font-size:12px; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:var(--blue);}
.t-hero {font-family:'Space Grotesk', sans-serif; font-size:52px; line-height:1.02; font-weight:700; margin:10px 0 14px; color:var(--ink); letter-spacing:-0.03em;}
.t-hero em {font-style:normal; background: linear-gradient(90deg, var(--blue), #7A5CFA); -webkit-background-clip:text; color:transparent;}
.t-hero2 {font-family:'Space Grotesk', Inter, sans-serif; font-size:24px; font-weight:600; color:#2B3550; margin:-4px 0 14px; letter-spacing:-0.01em;}
.t-lead {font-size:18px; color:#47506A; line-height:1.6; max-width:560px;}
.t-trust {display:flex; gap:18px; flex-wrap:wrap; margin-top:18px; font-size:13px; color:var(--muted);}
.t-trust b {color:var(--ink);}
.t-preview {background:var(--call); border-radius:26px; padding:18px; box-shadow:0 30px 60px -25px rgba(14,21,38,.55);}
.t-preview .bar {display:flex; justify-content:space-between; color:#9AA4BF; font-size:12px; margin-bottom:12px;}
.t-preview .bar .rec {color:#FF6B6B; font-weight:700;}
.t-preview .tiles {display:grid; grid-template-columns:1.4fr 1fr; gap:10px;}
.t-preview .tile {background:#161D33; border-radius:18px; padding:16px; text-align:center; color:#fff;}
.t-preview .tile.speaking {box-shadow: inset 0 0 0 2px var(--gold);}
.t-preview .nm {font-weight:600; font-size:14px; margin-top:6px;} .t-preview .rl {font-size:11.5px; color:#9AA4BF;}
.t-preview .cap {margin-top:12px; background:rgba(255,255,255,.06); border-radius:14px; padding:12px 14px; color:#E8ECF6; font-size:14px; line-height:1.5;}
.t-preview .chips {display:flex; gap:8px; margin-top:12px; flex-wrap:wrap;}
.t-chip {display:inline-flex; gap:6px; align-items:center; font-size:12px; font-weight:600; padding:5px 10px; border-radius:999px; background:#EEF1FB; color:#2B3A67;}
.t-chip.dark {background:rgba(255,255,255,.08); color:#D9DEEC;}
.t-chip.gold {background:#FFF1D6; color:#8A5A00;} .t-chip.green {background:#E1F5EC; color:var(--green);} .t-chip.blue {background:#E7ECFF; color:var(--blue);}
.t-door {background:#fff; border:1px solid var(--line); border-radius:22px; padding:24px; min-height:290px; transition:.2s; margin-bottom:10px;}
.t-door:hover {box-shadow:0 14px 30px -18px rgba(14,21,38,.35); transform: translateY(-2px);}
.t-door .ic {width:44px; height:44px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:22px; margin-bottom:14px;}
.t-door h4 {margin:0 0 6px; font-size:20px;} .t-door p {color:#4F586E; margin:0; font-size:14.5px; line-height:1.55;}
.t-steps {display:grid; grid-template-columns:repeat(4,1fr); gap:12px;}
.t-step {background:#fff; border:1px solid var(--line); border-radius:18px; padding:16px 18px;}
.t-step .n {font-family:'Space Grotesk', Inter, system-ui, sans-serif; font-weight:700; color:var(--blue); font-size:13px;}
.t-step b {display:block; margin:4px 0 2px; color:var(--ink);} .t-step span {font-size:13.5px; color:var(--muted);}
.t-foot {margin-top:28px; font-size:12.5px; color:var(--muted); text-align:center;}

/* shared cards */
.t-card {background:#fff; border:1px solid var(--line); border-radius:20px; padding:20px 22px; height:100%;}
.t-card h4 {margin:.3rem 0 .4rem;} .t-card p {color:#4F586E; margin:0;}
.t-tag {display:inline-block; font-size:12px; font-weight:600; color:var(--blue); background:#E7ECFF; padding:3px 10px; border-radius:999px;}
.t-tag.green {color:var(--green); background:#E1F5EC;} .t-tag.amber {color:#8A5A00; background:#FFF1D6;} .t-tag.grey {color:#4F586E; background:#EEF0F5;}
.t-rule {color:var(--blue); font-weight:700; font-size:12px;} .t-ctx {color:#A2620A; font-weight:700; font-size:12px;}
.t-src {display:inline-flex; gap:6px; font-size:12.5px; color:#3A4560; background:#F3F5FA; border-radius:10px; padding:6px 10px; margin-top:12px;}
.t-pagehead {margin:2px 0 18px;} .t-pagehead h2 {margin:.15rem 0 .2rem;} .t-pagehead p {color:var(--muted); margin:0;}
.t-list {margin:0; padding-left:18px; color:#333B52; line-height:1.7; font-size:14.5px;}

/* the interview room */
.t-room {background:var(--call); border-radius:28px; padding:16px; box-shadow:0 30px 60px -30px rgba(14,21,38,.6);}
.t-roombar {display:flex; align-items:center; justify-content:space-between; color:#AEB6CC; font-size:13px; padding:2px 6px 14px;}
.t-roombar b {color:#fff; font-family:'Space Grotesk', Inter, system-ui, sans-serif; font-size:15px;}
.t-roombar .live {color:#FF6B6B; font-weight:700;}
.t-tiles {display:grid; grid-template-columns:1.6fr 1fr; gap:12px;}
.t-tile {background:#151C31; border-radius:22px; min-height:300px; padding-bottom:40px; display:flex; flex-direction:column; align-items:center; justify-content:center; position:relative; color:#fff;}
.t-tile .who {font-family:'Space Grotesk', Inter, system-ui, sans-serif; font-weight:700; font-size:20px; margin-top:10px;}
.t-tile .role {font-size:13px; color:#9AA4BF; max-width:80%; text-align:center;}
.t-tile .tag {position:absolute; left:14px; bottom:12px; font-size:12px; background:rgba(0,0,0,.35); padding:4px 10px; border-radius:8px; color:#E8ECF6;}
.t-ring {border-radius:50%; padding:6px;}
.t-ring.on {animation-name: ring; animation-duration: 1.6s; animation-timing-function: ease-in-out;}
@keyframes ring {0%,100% {box-shadow:0 0 0 3px rgba(244,166,42,.9), 0 0 0 10px rgba(244,166,42,.15);} 50% {box-shadow:0 0 0 3px rgba(244,166,42,.9), 0 0 0 22px rgba(244,166,42,0);}}
.t-me {width:110px; height:110px; border-radius:50%; background:linear-gradient(135deg,#3157F6,#7A5CFA); display:flex; align-items:center; justify-content:center; font-family:'Space Grotesk', Inter, system-ui, sans-serif; font-size:34px; font-weight:700;}
.t-wave {display:flex; gap:4px; align-items:center; height:28px; margin-top:12px;}
.t-wave span {width:4px; height:6px; border-radius:2px; background:#7FA2FF; opacity:.35;}
.t-wave.on span {animation-name: wave; animation-duration: 1s; animation-timing-function: ease-in-out; opacity:1;}
@keyframes wave {0%,100% {height:6px;} 50% {height:24px;}}
.t-caption {margin-top:12px; background:rgba(255,255,255,.06); border-radius:18px; padding:16px 18px; color:#F1F4FB; font-size:18px; line-height:1.55;}
.t-caption small {display:block; color:var(--gold); font-weight:700; font-size:11.5px; letter-spacing:.08em; text-transform:uppercase; margin-bottom:4px;}
.t-cap {font-size:12px; font-weight:700;} .t-cap.p {color:var(--blue);} .t-cap.u {color:var(--green);}
.t-line {font-size:14px; line-height:1.5; color:#333A4D; margin:0 0 12px;}
.t-dark {background:var(--call); color:#D5DAE6; border-radius:20px; padding:18px 20px;}
.t-dark b {color:#fff;}
.t-progressbar {height:6px; background:rgba(255,255,255,.1); border-radius:3px; margin:0 6px 14px; overflow:hidden;}
.t-progressbar div {height:6px; background:linear-gradient(90deg,var(--gold),#FFD27A); border-radius:3px;}

@property --t {syntax:'<integer>'; initial-value:0; inherits:false;}
@keyframes tick {from {--t:0;} to {--t:86400;}}
.t-clock {animation: tick 86400s linear infinite; counter-reset: m round(down, calc(var(--t) / 60), 1) s mod(var(--t), 60);}
.t-clock::after {content: counter(m, decimal-leading-zero) ":" counter(s, decimal-leading-zero);}
.t-say, .t-wait {display:inline-block; white-space:nowrap; overflow:hidden; vertical-align:bottom;}
.t-say {max-width:200px; animation: shut 0.01s forwards;}
.t-wait {max-width:0; animation: open 0.01s forwards;}
@keyframes shut {to {max-width:0;}} @keyframes open {to {max-width:200px;}}
.t-w {opacity:0; animation: appear .25s forwards;}
.t-hold .t-w, .t-hold .t-say, .t-hold .t-wait, .t-hold .t-ring.on, .t-hold .t-wave.on span {animation-play-state:paused;}
@keyframes appear {to {opacity:1;}}
.t-rec {display:none;}
html.tesfa-rec .t-me-ring {animation: ring 1.6s ease-in-out infinite;}
html.tesfa-rec .t-me-wave span {animation: wave 1s ease-in-out infinite; opacity:1; background:#6EE7B7;}
html.tesfa-rec .t-rec {display:inline;}
html.tesfa-rec .t-idle {display:none;}
.t-heard {background:#fff; border:1px solid var(--line); border-left:4px solid var(--green); border-radius:16px; padding:14px 16px; margin:6px 0 10px;}
.t-heard small {color:var(--green); font-weight:700; font-size:11.5px; letter-spacing:.08em; text-transform:uppercase;}
details.t-more summary {cursor:pointer; color:var(--blue); font-size:13px; font-weight:600; margin-top:8px;}
details.t-more p {margin-top:6px !important;}
.st-key-transcript {background:#fff; border:1px solid var(--line) !important; border-radius:20px; padding:4px 6px;}

/* report card */
.t-report {background:#fff; border:1px solid var(--line); border-radius:26px; padding:26px; display:grid; grid-template-columns:200px 1fr; gap:28px; align-items:center;}
.t-dial {width:170px; height:170px; border-radius:50%; display:flex; align-items:center; justify-content:center; margin:auto;}
.t-dial div {width:132px; height:132px; border-radius:50%; background:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center;}
.t-dial b {font-family:'Space Grotesk', Inter, system-ui, sans-serif; font-size:40px; color:var(--ink); line-height:1;} .t-dial span {font-size:12.5px; color:var(--muted);}
.t-row {display:grid; grid-template-columns:1fr auto; gap:6px 14px; align-items:center; margin-bottom:12px;}
.t-row .nm {font-weight:600; color:var(--ink); font-size:15px;}
.t-dots {display:flex; gap:5px;} .t-dots i {width:22px; height:9px; border-radius:5px; background:#E6E9F2; display:block;}
.t-dots i.on {background:var(--blue);} .t-dots i.prev {background:#B9C2D6;}
.t-delta {font-size:12.5px; font-weight:700; padding:2px 8px; border-radius:8px;}
.t-delta.up {color:var(--green); background:#E1F5EC;} .t-delta.down {color:#B42318; background:#FDECEA;} .t-delta.same {color:var(--muted); background:#EEF0F5;}
.t-quote {font-style:italic; color:#47506A; border-left:3px solid var(--gold); padding:2px 0 2px 12px; margin:10px 0;}
.t-tip {color:#1F2840; font-size:15px; line-height:1.55;}
.t-mini {display:flex; gap:10px; align-items:flex-end; height:70px; margin-top:8px;}
.t-mini div {flex:1; max-width:72px; border-radius:8px 8px 3px 3px; background:#C9D3F5; position:relative;}
.t-mini div.last {background:var(--blue);}
.t-mini span {position:absolute; top:-18px; left:0; right:0; text-align:center; font-size:11.5px; font-weight:700; color:var(--ink);}
/* product polish */
.t-cta2 div.stButton > button {background:#fff;}
.t-proof {display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:6px 0 4px;}
.t-stat {background:#fff; border:1px solid var(--line); border-radius:18px; padding:16px 18px;}
.t-stat b {display:block; font-family:'Space Grotesk', Inter, sans-serif; font-size:28px; color:var(--ink); letter-spacing:-0.02em; line-height:1.1;}
.t-stat span {display:block; font-size:13px; color:var(--muted); margin-top:4px; line-height:1.4;}
.t-proofnote {font-size:12px; color:var(--muted); margin:6px 2px 0;}
[class*="st-key-door_"] {background:#fff; border:1px solid var(--line) !important; border-radius:22px; padding:22px 22px 18px !important; transition:.2s; height:100%;}
[class*="st-key-door_"]:hover {box-shadow:0 14px 30px -18px rgba(14,21,38,.35); transform:translateY(-2px);}
[class*="st-key-door_"] .ic {width:44px; height:44px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:22px; margin-bottom:12px;}
[class*="st-key-door_"] h4 {margin:0 0 6px; font-size:20px;} [class*="st-key-door_"] p {color:#4F586E; margin:0 0 14px; font-size:14.5px; line-height:1.55; min-height:92px;}
[class*="st-key-door_"] .stButton p {color:inherit; margin:0; min-height:0; font-size:inherit; line-height:inherit;}
[class*="st-key-area_"] {background:#fff; border:1px solid var(--line) !important; border-radius:18px; padding:16px 14px 12px !important; height:100%; transition:.2s;}
[class*="st-key-area_"]:hover {box-shadow:0 12px 26px -18px rgba(14,21,38,.35); transform:translateY(-2px);}
[class*="st-key-area_"][class*="_on"] {border-color:var(--blue) !important; box-shadow:0 0 0 2px #E7ECFF;}
[class*="st-key-area_"] .ic {width:38px; height:38px; border-radius:11px; display:flex; align-items:center; justify-content:center; font-size:19px; margin-bottom:8px;}
[class*="st-key-area_"] .an {margin:0 0 4px; font-size:15.5px; font-weight:700; line-height:1.25; height:40px; overflow:hidden; color:var(--ink, #0E1526);}
[class*="st-key-area_"] .ad {color:#4F586E; margin:0 0 10px; font-size:12.8px; line-height:1.45; height:93px; overflow:hidden;}
[class*="st-key-area_"] .stButton p {color:inherit; margin:0; min-height:0; font-size:13px; line-height:inherit;}
.st-key-coach_answer {background:#fff; border-radius:18px !important;}
.t-passage {background:#fff; border:1px solid var(--line); border-radius:16px; padding:14px 16px; margin:8px 0;}
.t-passage h5 {margin:6px 0 4px; font-size:15px;} .t-passage p {color:#3A4560; font-size:14px; line-height:1.55; margin:0 0 4px;}
.t-passage .t-src a {color:var(--blue); text-decoration:none; font-weight:600;}
.t-stepper {display:flex; gap:8px; align-items:center; margin:0 0 12px; flex-wrap:wrap;}
.t-stepper span {font-size:12.5px; font-weight:600; padding:5px 12px; border-radius:999px; background:#EEF0F5; color:#8A92A6;}
.t-stepper span.done {background:#E1F5EC; color:var(--green);} .t-stepper span.now {background:var(--blue); color:#fff;}
.t-stepper i {width:18px; height:2px; background:var(--line); display:inline-block;}
.t-summary {background:#fff; border:1px solid var(--line); border-left:4px solid var(--blue); border-radius:16px; padding:14px 18px; margin:0 0 14px; color:#1F2840; font-size:15.5px;}
div[role="radiogroup"]:has(input) > label {background:#fff; border:1px solid var(--line); border-radius:12px; padding:8px 14px; margin:0 8px 8px 0;}
div[role="radiogroup"] > label:has(input:checked) {border-color:var(--blue); box-shadow:0 0 0 1px var(--blue); background:#F3F6FF;}
@media (max-width: 760px) {.t-proof {grid-template-columns:1fr 1fr;} .t-steps {grid-template-columns:1fr 1fr;} .t-hero {font-size:40px;}
  .t-report {grid-template-columns:1fr;} .t-tiles {grid-template-columns:1fr;} .t-tile {min-height:220px;}}
</style>""", unsafe_allow_html=True)


def esc(s) -> str:
    return html.escape(str(s))


def model(cfg, mock):
    return ChatModel(cfg, mock_replies=mock if cfg.provider == "mock" else None)


def go(page: str, **kw):
    st.session_state.update(page=page, **kw)


DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "0"))  # 0 = no limit; set it online so a public link cannot use up the key


@st.cache_resource
def _usage() -> dict:
    return {}  # shared by every visitor of this server: {date: number of AI actions started}


def within_daily_limit() -> bool:
    """Count one AI action (a new practice or a coach question). False once today's limit is reached."""
    if not DAILY_LIMIT or DEMO:
        return True
    today = time.strftime("%Y-%m-%d")
    usage = _usage()
    if usage.get(today, 0) >= DAILY_LIMIT:
        st.session_state.notice = t(note_lang(), "limit")
        return False
    usage[today] = usage.get(today, 0) + 1
    return True


log = logging.getLogger("tesfa")
if not log.handlers:  # show model timings in the terminal, e.g. "gemini:gemini-3.8-flash answered in 2.31 s"
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)


def note_lang() -> str:
    """Notes follow the conversation's language during a practice and the interface language elsewhere."""
    s = st.session_state.get("scenario")
    if st.session_state.get("page") not in START_PAGES and s:
        return s.get("language") or "en"
    return st.session_state.get("ui", "en")


def safely(action, *args, message: str | None = None):
    """Run a step that needs the AI model. If it fails, show a friendly note instead of an error page."""
    try:
        return True, action(*args)
    except Exception as error:  # noqa: BLE001 - the user must never see a crash page
        log.exception("Model step failed")  # full details stay in the terminal for the developer
        quota = "RateLimitError" in str(error) or "429" in str(error)
        st.session_state.notice = message or t(note_lang(), "quota" if quota else "busy")
        return False, None


START_PAGES = ("home", "setup_interview", "setup_custom", "coach")


def ui() -> str:
    """The interface language of the start pages (English until the user picks another)."""
    return st.session_state.get("ui", "en")


def U(key: str, **values):
    return start_text.s(ui(), key, **values)


def interface_switch():
    """EN | HR | IT at the top of the start pages. It changes only what the user reads."""
    codes = start_text.INTERFACE
    _, right = st.columns([5, 1])
    right.radio(U("ui_label"), codes, index=codes.index(ui()), key="ui_pick", horizontal=True,
                format_func=start_text.SHORT.get, label_visibility="collapsed",
                on_change=switch_interface)


def switch_interface():
    """A new interface language also becomes the language of every conversation picker.
    The user can still choose another conversation language below it."""
    new = st.session_state.ui_pick
    st.session_state.ui = new
    for key in CONVERSATION_PICKERS:
        st.session_state[key] = new


CONVERSATION_PICKERS = ("lang_interview", "lang_custom", "lang_coach")


def header():
    start = st.session_state.get("page", "home") in START_PAGES
    lang = ui() if start else (st.session_state.get("scenario") or {}).get("language", "en")
    pill = (f"<span class='t-pill'>{start_text.s(lang, 'demo')}</span>" if DEMO
            else f"<span class='t-pill live'>{start_text.s(lang, 'live')}</span>")
    sub = start_text.s(lang, "sub")
    st.markdown(f"""<div class='t-head'><div class='t-logo'><div class='t-mark'>ተስፋ</div>
      <div><div class='t-name'>Tesfa</div><div class='t-sub'>{esc(sub)}</div></div>
      </div>{pill}</div>""", unsafe_allow_html=True)
    if start:
        interface_switch()
    if st.session_state.get("notice"):
        st.warning(st.session_state.pop("notice"), icon="⏳")
    try:
        unlock_on_tap()  # phones: the first tap anywhere unlocks the partner's voice
    except Exception:  # noqa: BLE001 - never block the page for this
        log.exception("Voice unlock failed")


def page_head(eyebrow: str, title: str, sub: str = ""):
    st.markdown(f"<div class='t-pagehead'><div class='t-eyebrow'>{esc(eyebrow)}</div><h2>{esc(title)}</h2>"
                f"{f'<p>{esc(sub)}</p>' if sub else ''}</div>", unsafe_allow_html=True)




def stepper(current: int, lang: str | None = None) -> str:
    """Where the user is in the four steps, as a small bar above the page title."""
    parts = []
    for i, name in enumerate(steps(lang), 1):
        cls = "done" if i < current else "now" if i == current else ""
        parts.append(f"<span class='{cls}'>{'✓ ' if i < current else f'{i} · '}{name}</span>")
    return "<div class='t-stepper'>" + "<i></i>".join(parts) + "</div>"


def page_title(step: int, title: str, sub: str = "", lang: str | None = None):
    st.markdown(stepper(step, lang) + f"<div class='t-pagehead'><h2>{esc(title)}</h2>{f'<p>{esc(sub)}</p>' if sub else ''}</div>",
                unsafe_allow_html=True)


# ---------- pages ----------

def page_home():
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        trust = "".join(f"<span>{x}</span>" for x in U("trust"))
        st.markdown(f"<div class='t-eyebrow'>{esc(U('eyebrow'))}</div>"
                    f"<div class='t-hero'>{U('hero')}</div>"
                    f"<div class='t-hero2'>{esc(U('hero2'))}</div>"
                    f"<div class='t-lead'>{esc(U('lead'))}</div>"
                    f"<div class='t-trust'>{trust}</div>", unsafe_allow_html=True)
        st.write("")
        b1, b2, _ = st.columns([1.25, 1, 0.6])
        b1.button(U("start"), type="primary", on_click=go, args=("setup_interview",), use_container_width=True)
        b2.button(U("ask_coach"), on_click=go, args=("coach",), use_container_width=True, key="hero_coach")
    with right:
        demo_partner = {"name": "Petra", "avatar": "female", "gender": "female"}
        chips = "".join(f"<span class='t-chip dark'>{esc(c)}</span>" for c in U("pv_chips"))
        st.markdown(f"""<div class='t-preview'>
          <div class='bar'><span><span class='rec'>●</span> {esc(U('pv_bar'))}</span><span>04:12</span></div>
          <div class='tiles'>
            <div class='tile speaking'>{avatar_svg(demo_partner, 92)}<div class='nm'>Petra</div><div class='rl'>{esc(U('pv_role'))}</div></div>
            <div class='tile'><div class='t-me' style='width:72px;height:72px;font-size:24px;margin:10px auto 0'>{esc(U('pv_you'))}</div>
              <div class='nm'>{esc(U('pv_you'))}</div><div class='rl'>{esc(U('pv_next'))}</div></div></div>
          <div class='cap'>{esc(U('pv_quote'))}</div>
          <div class='chips'>{chips}</div></div>""", unsafe_allow_html=True)
    st.write("")
    stats = "".join(f"<div class='t-stat'><b>{n}</b><span>{esc(what)}</span></div>" for n, what in U("proof"))
    st.markdown(f"<div class='t-proof'>{stats}</div><div class='t-proofnote'>{esc(U('proof_note'))}</div>",
                unsafe_allow_html=True)
    st.write("")
    looks = [("🎯", "#E7ECFF", "setup_interview", "primary"), ("🗣️", "#E1F5EC", "setup_custom", "secondary"),
             ("📚", "#FFF1D6", "coach", "secondary")]
    for col, (ic, bg, page, kind), (title, text, label) in zip(st.columns(3, gap="medium"), looks, U("doors")):
        with col.container(key=f"door_{page}"):
            st.markdown(f"<div class='ic' style='background:{bg}'>{ic}</div><h4>{esc(title)}</h4><p>{esc(text)}</p>",
                        unsafe_allow_html=True)
            st.button(label, type=kind, use_container_width=True, on_click=go, args=(page,), key=f"go_{page}")
    st.write("")
    four = "".join(f"<div class='t-step'><span class='n'>0{i}</span><b>{esc(b)}</b><span>{esc(x)}</span></div>"
                   for i, (b, x) in enumerate(U("steps4"), 1))
    st.markdown(f"<div class='t-steps'>{four}</div>", unsafe_allow_html=True)
    progress_strip(ui())
    st.markdown(f"<div class='t-foot'>{esc(U('foot'))}</div>", unsafe_allow_html=True)


def progress_strip(lang: str | None = None, title: str | None = None):
    """Attempts in this browser session: a small bar chart of average scores.
    On a report card only the attempts of the same practice are shown, because each interview
    type has its own rubric and their scores should not be compared with each other."""
    hist = [h for h in st.session_state.get("history", []) if title is None or h["title"] == title]
    if not hist:
        return
    st.write("")
    bars = "".join(f"<div class='{'last' if i == len(hist) - 1 else ''}' style='height:{h['avg'] / 5 * 100:.0f}%'>"
                   f"<span>{h['avg']:.1f}</span></div>" for i, h in enumerate(hist[-8:]))
    eyebrow = t(lang, 'progress') + (f" · {esc(shown({**st.session_state.scenario, 'language': lang})[0])}" if title else "")
    st.markdown(f"<div class='t-card'><div class='t-eyebrow'>{eyebrow}</div>"
                f"<p style='margin-top:4px'>{t(lang, 'rounds', n=len(hist), s='s' if len(hist) > 1 else '')}</p>"
                f"<div class='t-mini' style='margin-top:26px'>{bars}</div></div>", unsafe_allow_html=True)


def page_setup_interview():
    page_title(1, U("int_title"), U("int_sub"), ui())
    if st.button(U("int_example")):
        st.session_state.cv_text = examples.EXAMPLE_CV
        st.session_state.ad_text = examples.EXAMPLE_JOB_AD
    left, right = st.columns(2, gap="large")
    cv = left.text_area(U("cv"), key="cv_text", height=260)
    ad = right.text_area(U("ad"), key="ad_text", height=260)
    st.markdown(f"**{U('which')}**")
    labels = {s["id"]: f"{shown({**s, 'language': ui()})[0]} · {U('about', m=s['minutes'])}" for s in INTERVIEWS.values()}
    choice = st.radio(U("which"), list(labels), format_func=labels.get, horizontal=True, label_visibility="collapsed", key="interview_type")
    st.caption(U("desc").get(choice, INTERVIEWS[choice]["description"]))
    lang = language_picker("lang_interview")
    c1, c2 = st.columns([1, 3])
    c1.button(U("back"), on_click=go, args=("home",), use_container_width=True)
    # Always active: a pasted text is only registered when the box loses focus, so a disabled button
    # stayed grey for a moment after pasting. Pressing it registers the text, then we check it.
    if c2.button(U("prepare_me"), type="primary", use_container_width=True):
        if not (cv.strip() and ad.strip()):
            st.warning(U("need_cv_ad"))
        else:
            ok, _ = safely(start_prep, with_context(INTERVIEWS[choice], cv, ad, lang))
            st.rerun()


def page_setup_custom():
    page_title(1, U("cus_title"), U("cus_sub"), ui())
    if st.button(U("cus_example")):
        for k, v in examples.EXAMPLE_SITUATION.items():
            st.session_state[f"c_{k}"] = v
    situation = st.text_area(U("situation"), key="c_situation", height=100)
    l, r = st.columns(2, gap="large")
    other = l.text_input(U("other"), key="c_other_person")
    goal = r.text_input(U("goal"), key="c_goal")
    feeling = st.text_input(U("feeling"), key="c_feeling")
    lang = language_picker("lang_custom")
    c1, c2 = st.columns([1, 3])
    c1.button(U("back"), on_click=go, args=("home",), use_container_width=True)
    if c2.button(U("prepare_me"), type="primary", use_container_width=True):
        if not (situation.strip() and goal.strip()):
            st.warning(U("need_situation"))
        else:
            with st.spinner(U("building")):
                ok, scenario = safely(lambda: build_custom(situation, other, goal, feeling,
                                      model(LONG_CFG, [demo.custom_reply(situation, other, goal)]), lang))
            if ok:
                safely(start_prep, scenario)
            st.rerun()


def language_picker(key: str, label: str = "conv_lang") -> str:
    """The language of the conversation. It starts at the interface language and can be changed on its own."""
    codes = list(languages.LANGUAGES)
    if st.session_state.get(key) not in codes:
        st.session_state[key] = ui() if ui() in codes else codes[0]
    return st.radio(U(label), codes, key=key, horizontal=True,
                    format_func=lambda c: languages.get(c)["native"])


def start_prep(scenario: dict):
    if not within_daily_limit():
        return
    with st.spinner(U("preparing")):
        sheet = make_prep_sheet(scenario, model(LONG_CFG, [demo.prep_reply(scenario)]), KB)
    go("prep", scenario=scenario, sheet=sheet, attempts=[])


def page_prep():
    s, sheet = st.session_state.scenario, st.session_state.sheet
    L = s.get("language")
    title, name, _ = shown(s)
    top_l, top_r = st.columns([3, 1.2])
    with top_l:
        page_title(2, title, t(L, "prep_sub", name=name), L)
    with top_r:
        st.write("")
        st.button(t(L, "enter", name=name), type="primary", use_container_width=True, on_click=start_practice, key="start_top")
    ctx = sheet["context"]
    for col, (q, ans) in zip(st.columns(3), [(t(L, "who"), ctx["who"]), (t(L, "where"), ctx["where"]),
                                             (t(L, "what_else"), ctx["what_else"])]):
        col.markdown(f"<div class='t-card'><span class='t-tag amber'>{q}</span><p style='margin-top:10px'>{esc(ans)}</p></div>",
                     unsafe_allow_html=True)
    st.write("")

    def block(title, items):
        li = "".join(f"<li>{esc(KB.readable(x))}</li>" for x in items)
        return f"<div class='t-card'><h4>{title}</h4><ul class='t-list'>{li}</ul></div>"

    a, b = st.columns(2, gap="medium")
    a.markdown(block(t(L, "likely"), sheet["likely_questions"]), unsafe_allow_html=True)
    b.markdown(block(t(L, "say"), sheet["talking_points"]), unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2, gap="medium")
    a.markdown(block(t(L, "watch"), sheet["watch_out"]), unsafe_allow_html=True)
    b.markdown(block(t(L, "prepare"), sheet["prepare_with"]), unsafe_allow_html=True)
    if sheet.get("guides"):
        st.write("")
        st.markdown(f"#### {t(L, 'guides')}")
        for col, g in zip(st.columns(len(sheet["guides"])), sheet["guides"]):
            col.markdown(guide_card(g, L), unsafe_allow_html=True)
    st.write("")
    c1, c2 = st.columns([1, 3])
    c1.button(t(L, "change"), on_click=go, args=("setup_custom" if s.get("kind") == "custom" else "setup_interview",), use_container_width=True)
    c2.button(t(L, "enter_long", name=name), type="primary", use_container_width=True, on_click=start_practice)


def guide_card(g: dict, lang: str | None = None) -> str:
    lab = f"<span class='t-rule'>{t(lang, 'general_rule')}</span>" if g["kind"] == "general_rule" else f"<span class='t-ctx'>{t(lang, 'depends')}</span>"
    first, _, rest = g["text"].partition(". ")
    more = f"<details class='t-more'><summary>{t(lang, 'read_more')}</summary><p style='font-size:14px'>{esc(rest)}</p></details>" if rest else ""
    return (f"<div class='t-card'>{lab}<h4 style='font-size:16px'>{esc(g['title'])}</h4><p style='font-size:14px'>{esc(first)}.</p>{more}"
            f"<div class='t-src'>📚 {esc(g['source'])}</div></div>")


def start_practice():
    def begin():
        s = st.session_state.scenario
        partner = Partner(s, model(PARTNER_CFG, demo.partner_replies(s)))
        partner.start()
        go("practice", partner=partner, spoken=0, last_audio=None, pending=None, started=time.time(),
           mic_round=0, answer_secs={}, rec_pending=None)
    safely(begin)


def page_practice():
    s, partner = st.session_state.scenario, st.session_state.partner
    p = s["partner"]
    L = s.get("language")
    title, name, role = shown(s)
    turns = partner.transcript()
    attempt = len(st.session_state.attempts) + 1
    # Follow-ups are extra questions, so the main questions alone are not the real count.
    most = len(s["questions"]) + (MAX_FOLLOW_UPS if s.get("follow_ups", True) else 0)
    asked = min(sum(1 for turn in turns if turn["speaker"] == "partner"), most)
    counter = t(L, "finished") if partner.finished else t(L, "question_of", asked=asked, most=most)
    done = 100 if partner.finished else asked / most * 100
    elapsed = int(time.time() - st.session_state.get("started", time.time()))
    last = turns[-1]["text"] if turns and turns[-1]["speaker"] == "partner" else ""
    # The partner "speaks" only in the run where the new line arrives. The voice is made first,
    # so the caption, the animation and the sound all start together and last as long as the audio.
    fresh = bool(last) and st.session_state.spoken != len(turns)
    sound = mime = None
    talk_secs = max(2.0, len(last.split()) / 2.5)
    if fresh:
        st.session_state.spoken = len(turns)
        if VOICE_ON:
            try:
                with st.spinner(t(L, "about_to_speak", name=name)):
                    t0 = time.monotonic()
                    sound, mime, length = voice.speak_timed(last, p, languages.get(s.get("language"))["tts"], any_voice=is_phone())
                log.info("voice out (%s) took %.2f s", mime, time.monotonic() - t0)
                if length:
                    talk_secs = max(1.0, length)
                elif mime == "audio/wav":
                    talk_secs = max(1.0, voice.wav_seconds(sound))
            except voice.NoMatchingVoice:
                sound, mime = None, "silent"  # the caption below is shown instead
            except Exception:
                log.exception("Text to speech failed")  # the caption is still shown
    ring_style = f"animation-iteration-count:{max(1, round(talk_secs / 1.6))}" if fresh else ""
    wave_style = f"animation-iteration-count:{max(1, round(talk_secs))}" if fresh else ""
    waves = WAVE.replace("<span style='", f"<span style='{wave_style};") if fresh else WAVE
    caption = reveal(last, talk_secs) if fresh else esc(last) if last else "…"
    your_turn = bool(last) and not partner.finished
    # The browser's voice starts a moment after the page is drawn, so the caption waits for it.
    hold = "t-hold" if fresh and VOICE_ON and mime == "silent" else ""
    if partner.finished:
        their_tag = f"<span class='t-say' style='animation-delay:{talk_secs:.1f}s'>{t(L, 'speaking')}</span><span class='t-wait' style='animation-delay:{talk_secs:.1f}s'>{t(L, 'done')}</span>" if fresh else t(L, "done")
    elif fresh:
        their_tag = f"<span class='t-say' style='animation-delay:{talk_secs:.1f}s'>{t(L, 'speaking')}</span><span class='t-wait' style='animation-delay:{talk_secs:.1f}s'>{t(L, 'waiting')}</span>"
    else:
        their_tag = t(L, "waiting") if your_turn else "…"
    my_role = t(L, "finished") if partner.finished else t(L, "your_turn") if your_turn else t(L, "listening")
    my_tag = "" if partner.finished else f"<span class='t-idle'>🎙️ {t(L, 'mic_ready') if VOICE_IN else t(L, 'type_answers')}</span><span class='t-rec'>{t(L, 'recording')}</span>"

    room, side = st.columns([2.3, 1], gap="large")
    with room:
        st.markdown(f"""<div class='t-room {hold}'>
          <div class='t-roombar'><span><span class='live'>●</span> <b>{esc(title)}</b> · {t(L, 'attempt', n=attempt)}{' · ' + languages.get(s.get('language'))['native'] if s.get('language', 'en') != 'en' else ''}</span>
            <span>{counter} · <span class='t-clock' style='animation-delay:-{elapsed}s'></span></span></div>
          <div class='t-progressbar'><div style='width:{done:.0f}%'></div></div>
          <div class='t-tiles'>
            <div class='t-tile'><div class='t-ring {'on' if fresh else ''}' style='{ring_style}'>{avatar_svg(p, 150)}</div>
              <div class='who'>{esc(name)}</div><div class='role'>{esc(role)}</div>
              <div class='t-wave {'on' if fresh else ''}'>{waves}</div>
              <div class='tag'>{their_tag}</div></div>
            <div class='t-tile'><div class='t-ring t-me-ring'><div class='t-me'>{t(L, 'you')}</div></div><div class='who'>{t(L, 'you')}</div>
              <div class='role'>{my_role}</div>
              <div class='t-wave t-me-wave'>{WAVE}</div>
              <div class='tag'>{my_tag}</div></div>
          </div>
          <div class='t-caption'><small>{esc(t(L, 'caption', name=name))}</small>“{caption}”</div>
        </div>""", unsafe_allow_html=True)
        if fresh and VOICE_ON and mime == "silent":
            # the AI voice failed: speak in the visitor's browser with a voice that fits the partner
            browser_say(last, str(p.get("gender", "")), f"{id(partner)}_{len(turns)}", languages.get(s.get("language"))["tts"])
            why = "" if os.getenv("TTS", "gemini") == "browser" else t(L, "busy")
            st.caption(t(L, "browser_voice", name=name, why=why))
        if sound:
            with st.container(key="tts"):
                st.caption(t(L, "replay", name=name))
                phone_played = False
                if needs_tap_player():
                    try:
                        # phones block a new player that starts by itself; this one was unlocked by an earlier tap
                        play_on_phone(sound, mime, f"{id(partner)}_{len(turns)}", t(L, "tap_to_hear", name=name))
                        phone_played = True
                    except Exception:  # noqa: BLE001 - the normal player below still works
                        log.exception("Phone voice player failed")
                st.audio(sound, format=mime, autoplay=not phone_played)
        st.write("")
        if partner.finished:
            st.success(t(L, "done_msg", name=name))
            st.button(t(L, "see_report"), type="primary", on_click=finish, use_container_width=True)
        else:
            answer_box()
    with side:
        if not partner.finished:
            st.button(t(L, "end_now"), use_container_width=True, on_click=finish)
            st.write("")
        crit = "".join(f"<div>✓ {esc(criterion(L, c['id'], c['name']))}</div>" for c in s["rubric"])
        st.markdown(f"<div class='t-dark'><b>{t(L, 'scored_on')}</b><div style='margin-top:8px;line-height:1.9;font-size:14px'>{crit}</div></div>",
                    unsafe_allow_html=True)
        st.write("")
        secs = st.session_state.get("answer_secs", {})
        with st.container(height=430, key="transcript"):
            st.markdown(f"<div class='t-eyebrow' style='margin:10px 4px'>{t(L, 'transcript')}</div>", unsafe_allow_html=True)
            lines = ""
            for i, turn in reversed(list(enumerate(turns))):
                who = name if turn["speaker"] == "partner" else t(L, "you")
                took = f" · {int(secs[i]) // 60}:{int(secs[i]) % 60:02d}" if i in secs else ""
                body = reveal(turn["text"], talk_secs) if fresh and i == len(turns) - 1 else esc(turn["text"])
                lines += (f"<div class='t-cap {'p' if turn['speaker'] == 'partner' else 'u'}'>{esc(who)}{took}</div>"
                          f"<p class='t-line'>{body}</p>")
            st.markdown(f"<div class='{hold}' style='padding:0 4px'>{lines}</div>", unsafe_allow_html=True)


def reveal(text: str, seconds: float) -> str:
    """Words appear one by one over `seconds`, in time with the voice, like live captions."""
    words = text.split()
    step = seconds / max(len(words), 1)
    return " ".join(f"<span class='t-w' style='animation-delay:{i * step:.2f}s'>{esc(w)}</span>" for i, w in enumerate(words))


LISTEN_SECONDS = 8  # time to hear the question before the answer time starts


def answer_timer(question: int, seconds: int, lang: str | None):
    """A countdown for each answer, as on real one-way interview platforms. It only shows the time;
    the answer is never cut off. The end time is kept on the server, so a rerun does not restart it."""
    if st.session_state.get("timer_q") != question:
        st.session_state.timer_q = question
        st.session_state.timer_end = time.time() + LISTEN_SECONDS + seconds
    end_ms = int(st.session_state.timer_end * 1000)
    components.html(f"""
<div id="t" style="font-family:'Source Sans 3',sans-serif;font-size:15px;color:#0E1526;display:flex;align-items:center;gap:10px">
  <b id="n" style="font-variant-numeric:tabular-nums;font-size:18px">--:--</b><span id="l">{html.escape(t(lang, "time_left"))}</span>
  <div style="flex:1;height:6px;background:#E4E7EF;border-radius:3px;overflow:hidden"><div id="b" style="height:6px;width:100%;background:#3157F6"></div></div>
</div>
<script>
const end = {end_ms}, total = {seconds * 1000};
function tick() {{
  const left = Math.max(0, end - Date.now());
  const s = Math.ceil(Math.min(left, total) / 1000), m = Math.floor(s / 60);  // full time while the question is heard
  document.getElementById("n").textContent = m + ":" + String(s % 60).padStart(2, "0");
  const bar = document.getElementById("b");
  bar.style.width = Math.min(100, left / total * 100) + "%";
  if (left <= 15000) {{ bar.style.background = "#D64545"; document.getElementById("n").style.color = "#D64545"; }}
  if (left <= 0) {{
    document.getElementById("t").innerHTML = '<b style="color:#D64545">{html.escape(t(lang, "time_up"))}</b>';
    return;
  }}
  setTimeout(tick, 250);
}}
tick();
</script>""", height=34)


def answer_box():
    """Answer by voice (mic, then ✓ to send or ✕ to cancel) or by typing."""
    s, partner = st.session_state.scenario, st.session_state.partner
    L = s.get("language")
    name = shown(s)[1]
    turns = partner.transcript()
    answer, secs = None, 0.0
    if s.get("answer_seconds"):
        answer_timer(len(turns), int(s["answer_seconds"]), L)
    if VOICE_IN:
        key = f"rec_{len(turns)}_{st.session_state.mic_round}"
        rec = record(key=key, lang=languages.get(s.get("language"))["speech"],
                     words={"hint": t(L, "press_to_answer"), "blocked": t(L, "mic_blocked")})
        # The recorder hands over a recording only once. If the run is interrupted while it is being
        # written down (a dropped connection, a second click), it would be lost and the room would wait
        # forever. So it is kept in the session until it has been sent, and the next run picks it up.
        kept = st.session_state.get("rec_pending")
        if rec:
            kept = st.session_state.rec_pending = {"key": key, "rec": rec}
        elif kept and kept.get("key") == key:
            rec = kept["rec"]
        if rec:
            wav, secs, heard = rec
            # With Whisper, the server writes every answer down, the same way in every browser.
            # Without it, the browser's own words are used when they look complete.
            if "text" in kept:
                ok, text = kept["text"]  # written down already, before an interrupted run
            elif not voice.whisper_ready() and browser_words_complete(heard, secs):
                ok, text = True, heard
                log.info("voice in (%.1f s of audio) written by the browser", secs)
            else:
                with st.spinner(t(L, "sending")):
                    t0 = time.monotonic()
                    ok, text = safely(voice.transcribe, wav, None, s.get("language") or "en",
                                      voice.hint_words(s.get("cv", ""), s.get("job_ad", "")),
                                      message=t(L, "not_heard"))
                log.info("voice in (%.1f s of audio) took %.2f s", secs, time.monotonic() - t0)
                if ok and text and voice.looks_garbled(text, s.get("language") or "en"):
                    log.warning("voice in looked garbled and was not sent: %s", text[:80])
                    ok, text = True, ""
                if not (ok and text) and len(heard.split()) >= 2:
                    ok, text = True, heard  # the model failed, but the browser heard something: use it
                kept["text"] = (ok, text)
            if ok and text:
                answer = text
            else:
                if ok:
                    st.session_state.notice = t(L, "no_words")
                st.session_state.rec_pending = None
                st.session_state.mic_round += 1
                st.rerun()
    else:
        st.caption(t(L, "no_voice_in"))
    pending = st.session_state.get("pending")
    if pending and not answer:
        st.info(t(L, "not_sent", answer=pending))
        if st.button(t(L, "send_again"), type="primary"):
            answer = pending
    typed = (st.chat_input(t(L, "type_here")) or "").strip()
    if typed and not answer:
        answer = typed
    if answer:
        # Kept as "not sent yet" until the partner has replied, so an interrupted run shows "send again"
        # instead of losing the answer. The recording itself is no longer needed.
        st.session_state.update(pending=answer, rec_pending=None)
        with st.spinner(t(L, "thinking", name=name)):
            ok, _ = safely(partner.answer, answer)
        if ok:
            if secs:
                st.session_state.answer_secs[len(turns)] = secs  # index of this answer in the transcript
            st.session_state.update(pending=None, mic_round=st.session_state.mic_round + 1)
        else:
            st.session_state.pending = answer
        st.rerun()


def finish():
    s, partner = st.session_state.scenario, st.session_state.partner
    transcript = partner.transcript()
    ok, fb = safely(lambda: judge(s, transcript, model(JUDGE_CFG, [demo.judge_reply(s, transcript)]), KB),
                    message=t(s.get("language"), "fb_fail"))
    if not ok:
        return  # stay on the practice page with the conversation intact
    # Ending early is fine for practice, but the report card should say what the score is based on.
    fb["answers"] = sum(1 for turn in transcript if turn["speaker"] != "partner")
    fb["ended_early"] = not partner.finished
    st.session_state.attempts.append(fb)
    avg = sum(x["score"] for x in fb["scores"]) / max(len(fb["scores"]), 1)
    st.session_state.setdefault("history", []).append({"title": s["title"], "avg": avg})
    try:
        save_session(s["id"], len(st.session_state.attempts), transcript, fb,
                     {"partner": vars(PARTNER_CFG), "judge": vars(JUDGE_CFG)})
    except OSError:
        log.exception("Could not write the session log")  # logging must never block the user
    go("feedback")


def dots(score: int, before: int | None = None) -> str:
    cells = "".join(f"<i class='{'on' if i < score else ('prev' if before and i < before else '')}'></i>" for i in range(5))
    return f"<div class='t-dots'>{cells}</div>"


def page_feedback():
    s, attempts = st.session_state.scenario, st.session_state.attempts
    L = s.get("language")
    fb = attempts[-1]
    named = {x["criterion"]: criterion(L, x["criterion"], x["name"]) for x in fb["scores"]}
    prev = {x["criterion"]: x["score"] for x in attempts[-2]["scores"]} if len(attempts) > 1 else {}
    avg = sum(x["score"] for x in fb["scores"]) / max(len(fb["scores"]), 1)
    prev_avg = sum(prev.values()) / len(prev) if prev else None
    page_title(4, shown(s)[0], t(L, "report_sub", n=len(attempts)), L)

    rows = ""
    for x in fb["scores"]:
        before = prev.get(x["criterion"])
        if before is None:
            delta = ""
        else:
            d = x["score"] - before
            delta = (f"<span class='t-delta up'>▲ {before} → {x['score']}</span>" if d > 0 else
                     f"<span class='t-delta down'>▼ {before} → {x['score']}</span>" if d < 0 else
                     f"<span class='t-delta same'>{t(L, 'same')}</span>")
        rows += (f"<div class='t-row'><span class='nm'>{esc(named[x['criterion']])}</span><span>{delta} <b>{x['score']}</b>/5</span>"
                 f"<div style='grid-column:1 / span 2'>{dots(x['score'], before)}</div></div>")
    change = ""
    if prev_avg is not None:
        d = avg - prev_avg
        change = (f"<span>{t(L, 'same_last')}</span>" if abs(d) < 0.05 else
                  f"<span style='color:{'#12805C' if d > 0 else '#B42318'};font-weight:700'>{'▲' if d > 0 else '▼'} {t(L, 'vs_last', d=abs(d))}</span>")
    best = max(fb["scores"], key=lambda x: x["score"])
    worst = min(fb["scores"], key=lambda x: x["score"])
    if best["score"] == worst["score"]:
        summary = t(L, "even", s=best["score"])
    else:
        summary = t(L, "summary", best=esc(named[best["criterion"]]), bs=best["score"],
                    worst=esc(named[worst["criterion"]]), ws=worst["score"])
    st.markdown(f"<div class='t-summary'>{summary}</div>", unsafe_allow_html=True)
    if fb.get("ended_early"):
        st.caption(t(L, "early_note", n=fb.get("answers", 0)))
    angle = avg / 5 * 360
    st.markdown(f"""<div class='t-report'>
      <div><div class='t-dial' style='background:conic-gradient(var(--blue) {angle:.0f}deg, #E6E9F2 0)'>
        <div><b>{avg:.1f}</b><span>{t(L, 'out_of_5')}</span></div></div>
        <div style='text-align:center;font-size:13px;margin:10px auto 0;max-width:200px'>{change}</div></div>
      <div>{rows}<div style='font-size:12.5px;color:var(--muted)'>{t(L, 'rubric_note')} {t(L, 'grey') + ' ' if prev else ''}
        {t(L, 'not_scored')}</div></div></div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown(f"#### {t(L, 'what_change')}")
    for pair in [fb["scores"][i:i + 2] for i in range(0, len(fb["scores"]), 2)]:
        for col, x in zip(st.columns(2, gap="medium"), pair):
            lab = (f"<span class='t-rule'>{t(L, 'general_rule')}</span>" if x["label"] == "general_rule"
                   else f"<span class='t-ctx'>{t(L, 'depends')}</span>")
            miss = "" if x["quote_found"] else f" <small>{t(L, 'not_found')}</small>"
            src = fb.get("sources", {}).get(x.get("source", ""))
            src_html = f"<div class='t-src'>{esc(t(L, 'based_on', src=src))}</div>" if src else ""
            col.markdown(f"<div class='t-card'><span class='t-tag grey'>{esc(named[x['criterion']])} · {x['score']}/5</span> {lab}"
                         f"<div class='t-quote'>{esc(t(L, 'you_said', q=x['quote']))}{miss}</div><div class='t-tip'>{esc(x['tip'])}</div>{src_html}</div>",
                         unsafe_allow_html=True)
        st.write("")
    if fb["phrases"]:
        items = "".join(f"<div>“{esc(ph)}”</div>" for ph in fb["phrases"])
        st.markdown(f"<div class='t-dark'><b>{t(L, 'phrases')}</b><div style='margin-top:8px;line-height:1.9'>{items}</div></div>",
                    unsafe_allow_html=True)
    st.write("")
    c1, c2, c3 = st.columns(3)
    c1.button(t(L, "try_again"), type="primary", use_container_width=True, on_click=start_practice)
    c2.button(t(L, "back_prep"), use_container_width=True, on_click=go, args=("prep",))
    c3.button(t(L, "new_practice"), use_container_width=True, on_click=go, args=("home",))
    progress_strip(L, s["title"])


def coach_area_cards():
    """The five areas of the knowledge base as cards; a card opens its example questions."""
    names = U("areas")
    for col, a in zip(st.columns(len(guide.AREAS), gap="small"), guide.AREAS):
        n = len(guide.passages_in(KB, a["id"]))
        chosen = st.session_state.get("coach_area") == a["id"]
        with col.container(key=f"area_{a['id']}{'_on' if chosen else ''}"):
            st.markdown(f"<div class='ic' style='background:{a['bg']}'>{a['icon']}</div><div class='an'>{esc(names[a['id']][0])}</div>"
                        f"<div class='ad'>{esc(names[a['id']][1])}</div><span class='t-tag grey'>{esc(U('passages_n', n=n))}</span>",
                        unsafe_allow_html=True)
            st.button(U("examples_for"), key=f"open_{a['id']}", use_container_width=True,
                      type="primary" if chosen else "secondary",
                      on_click=lambda i=a["id"]: st.session_state.update(coach_area=None if st.session_state.get("coach_area") == i else i))
    chosen = st.session_state.get("coach_area")
    if chosen:
        a = guide.area(chosen)
        st.markdown(f"<div class='t-cap u'>{a['icon']} {esc(U('areas')[chosen][0])}</div>", unsafe_allow_html=True)
        for col, q in zip(st.columns(3), U("area_q")[chosen]):
            if col.button(q, use_container_width=True, key=f"q_{chosen}_{q}"):
                st.session_state.coach_q = q


def coach_answer_card(q: str, a: dict):
    st.markdown(f"<div class='t-cap u'>{esc(U('you_asked'))}</div><p class='t-line'>{esc(q)}</p>", unsafe_allow_html=True)
    with st.container(border=True, key="coach_answer"):
        if a["mode"] == "sources":
            st.markdown(f"<span class='t-tag green'>✓ {esc(U('from_sources'))}</span>", unsafe_allow_html=True)
            st.markdown(KB.readable(a["text"]))
            used = a["passages"]
            for p in used[:1]:
                passage_card(p, open_text=True)
            if len(used) > 1:
                with st.expander(U("other_used", n=len(used) - 1)):
                    for p in used[1:]:
                        passage_card(p, open_text=True)
        else:
            tag = {"out_of_scope": ("grey", U("outside")), "general": ("amber", U("general"))}.get(a["mode"])
            if tag:
                st.markdown(f"<span class='t-tag {tag[0]}'>{esc(tag[1])}</span>", unsafe_allow_html=True)
                st.markdown(a["text"])
            else:
                st.info(a["text"])
            if a["mode"] != "general":
                st.markdown(f"**{U('can_help')}**")
                for col, ar in zip(st.columns(len(guide.AREAS)), guide.AREAS):
                    col.button(f"{ar['icon']} {U('areas')[ar['id']][0]}", key=f"help_{ar['id']}", use_container_width=True,
                               on_click=lambda i=ar["id"]: st.session_state.update(coach_area=i))
            if a["mode"] in ("general", "none"):  # no course source for this: point to people who can help
                st.caption(U("person"))


def passage_card(p: dict, open_text: bool = False):
    """One passage of the knowledge base: label, title, text and the exact place in its source."""
    src = KB.sources[p["source"]]
    lab = (f"<span class='t-rule'>{t(ui(), 'general_rule')}</span>" if p["kind"] == "general_rule"
           else f"<span class='t-ctx'>{t(ui(), 'depends')}</span>")
    link = f" · <a href='{src['url']}' target='_blank'>{esc(U('open_source'))} ↗</a>" if src.get("url") else ""
    body = f"<p>{esc(p['text'])}</p>" if open_text else ""
    st.markdown(f"<div class='t-passage'>{lab}<h5>{esc(p['title'])}</h5>{body}"
                f"<div class='t-src'>📚 {esc(KB.source_label(p))}{link}</div></div>", unsafe_allow_html=True)


def coach_guide_tab():
    names = U("areas")
    ids = [a["id"] for a in guide.AREAS]
    pick = st.radio(U("tab_guide"), ids, horizontal=True, key="guide_area", label_visibility="collapsed",
                    format_func=lambda i: f"{guide.area(i)['icon']} {names[i][0]} ({len(guide.passages_in(KB, i))})")
    st.caption(U("guide_intro") + (" " + U("original") if ui() != "en" else ""))
    left, right = st.columns(2, gap="medium")
    for k, p in enumerate(guide.passages_in(KB, pick)):
        with (left if k % 2 == 0 else right):
            passage_card(p, open_text=True)


def page_coach():
    page_head(U("ask_coach"), U("coach_title"), U("coach_sub", n=len(KB.passages)))
    course = sum(1 for p in KB.passages if KB.sources[p["source"]].get("type") == "course")
    chips = "".join(f"<span>{x.format(n=len(KB.passages), s=len(KB.sources), c=course)}</span>" for x in U("stats"))
    st.markdown(f"<div class='t-trust' style='margin-top:0'>{chips}</div>", unsafe_allow_html=True)
    st.write("")
    ask, read = st.tabs([U("tab_ask"), U("tab_guide")])
    with ask:
        coach_area_cards()
        lang = language_picker("lang_coach", "coach_lang")
        history = st.session_state.setdefault("coach_history", [])
        q = st.session_state.pop("coach_q", None)
        if q and within_daily_limit():
            with st.spinner(U("looking")):
                ok, a = safely(coach.answer, q, KB, None if DEMO else model(PARTNER_CFG, None), lang)
            if ok:
                history.append((q, a))
                st.session_state.coach_show = len(history) - 1
        if history:
            show = min(st.session_state.get("coach_show", len(history) - 1), len(history) - 1)
            coach_answer_card(*history[show])
            if len(history) > 1:
                with st.expander(U("earlier", n=len(history) - 1)):
                    for k in range(len(history) - 1, -1, -1):
                        if k != show:
                            st.button(f"↺ {history[k][0]}", key=f"hist_{k}", use_container_width=True,
                                      on_click=lambda k=k: st.session_state.update(coach_show=k))
    with read:
        coach_guide_tab()
    typed = (st.chat_input(U("ask_here")) or "").strip()
    if typed:
        st.session_state.coach_q = typed
        st.rerun()
    st.write("")
    st.button(U("back"), on_click=go, args=("home",))


st.session_state.setdefault("page", "home")
for _k in ("cv_text", "ad_text", "interview_type", "c_situation", "c_other_person", "c_goal", "c_feeling"):
    if _k in st.session_state:  # Streamlit forgets a widget's value while its page is not shown; keep what the user typed
        st.session_state[_k] = st.session_state[_k]
header()
{"home": page_home, "setup_interview": page_setup_interview, "setup_custom": page_setup_custom,
 "prep": page_prep, "practice": page_practice, "feedback": page_feedback, "coach": page_coach}[st.session_state.page]()
