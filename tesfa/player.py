"""The partner's voice on phones.

Phones (on iPhone and iPad every browser uses Safari's engine) play sound only if it was started
by a tap. A new audio player for every line, as on a computer, is therefore blocked there. This
player keeps one audio element for the whole visit and unlocks it at the first tap anywhere on
the page (for example "Enter the room"). After that, every line plays by itself. If a phone still
blocks it, a button asks for one tap and the line plays.

Computers keep the normal player, which already plays by itself.
"""

import base64
import re
import struct

import streamlit as st

PHONE = re.compile(r"iPhone|iPad|iPod|Android|Mobile", re.I)
# Safari on a Mac blocks sound that starts by itself, like a phone (Chrome, Edge, Firefox and Opera
# on a Mac also say "Safari" in their name, so they are excluded).
MAC_SAFARI = re.compile(r"^(?!.*(Chrome|Chromium|CriOS|Edg|Firefox|FxiOS|OPR)).*Macintosh.*Version/[\d.]+.*Safari", re.I)


def _silent_wav() -> str:
    """A tenth of a second of silence, played inside the first tap to unlock the audio element."""
    rate, n = 8000, 800
    head = (b"RIFF" + struct.pack("<I", 36 + n * 2) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", n * 2))
    return "data:audio/wav;base64," + base64.b64encode(head + b"\0\0" * n).decode()


HTML = "<button class='tap' hidden></button>"

CSS = """
.tap {display:flex; align-items:center; gap:10px; width:100%; border:none; border-radius:999px; padding:12px 18px;
      background:#3157F6; color:#fff; font:600 15px Inter, system-ui, sans-serif; cursor:pointer;}
.tap[hidden] {display:none;}
"""

JS = """
export default function(component) {
  const { parentElement, data } = component;
  const w = window;
  if (!w.__tesfaVoice) {
    const V = w.__tesfaVoice = { el: new Audio(), unlocked: false, played: {} };
    V.el.setAttribute('playsinline', '');
    V.unlock = () => {
      if (V.unlocked) return;
      V.unlocked = true;
      // Playing something inside a tap unlocks this element for the rest of the visit.
      try { V.el.src = data.silent; V.el.play().catch(() => { V.unlocked = false; }); } catch (e) { V.unlocked = false; }
      // The browser's own voice (the last backup) needs the same unlock.
      try { if (w.speechSynthesis) { const u = new SpeechSynthesisUtterance(' '); u.volume = 0; w.speechSynthesis.speak(u); } } catch (e) {}
    };
    ['touchend', 'pointerdown', 'click', 'keydown'].forEach(ev => document.addEventListener(ev, V.unlock, { capture: true, passive: true }));
  }
  const V = w.__tesfaVoice;
  const tap = parentElement.querySelector('.tap');
  if (!data || !data.src) return;  // only unlocking on this page
  const play = () => {
    V.el.src = data.src;
    return V.el.play().then(() => { V.played[data.id] = true; tap.hidden = true; });
  };
  tap.textContent = '▶ ' + data.tap;
  tap.onclick = () => { V.unlocked = true; play().catch(() => {}); };
  if (!V.played[data.id]) play().catch(() => { tap.hidden = false; });
}
"""

_player = st.components.v2.component("tesfa_phone_voice", html=HTML, css=CSS, js=JS)
SILENT = _silent_wav()


def _agent() -> str:
    try:
        return st.context.headers.get("User-Agent", "") or ""
    except Exception:  # noqa: BLE001 - no headers (tests): behave like a computer
        return ""


def is_phone() -> bool:
    return bool(PHONE.search(_agent()))


def needs_tap_player() -> bool:
    """Phones and Safari on a Mac: sound must be unlocked by a tap first."""
    agent = _agent()
    return bool(PHONE.search(agent) or MAC_SAFARI.search(agent))


def unlock_on_tap():
    """Put the unlocking on the page, so the first tap anywhere (for example "Enter the room") unlocks the sound."""
    if needs_tap_player():
        _player(key="voice_unlock", data={"silent": SILENT})


def play_on_phone(sound: bytes, mime: str, line_id: str, tap_text: str):
    """Play one line of the partner on a phone; if the phone blocks it, show one button to tap."""
    src = f"data:{mime};base64," + base64.b64encode(sound).decode()
    _player(key=f"voice_{line_id}", data={"silent": SILENT, "src": src, "id": line_id, "tap": tap_text})
