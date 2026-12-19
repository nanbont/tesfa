"""A backup voice that runs in the visitor's own browser (Web Speech API).

Used when the AI voice is not available, for example when the AI quota is used
up. It costs nothing, needs no key, and can pick a male or a female voice, so
Marco never speaks with a woman's voice. Which voices exist depends on the
browser and the computer (Chrome has "Google UK English Male", for example).
"""

import streamlit as st

JS = """
export default function(component) {
  const { data } = component;
  // The caption and the animations wait (class t-hold) until the voice really starts.
  const release = () => {
    const docs = [document];
    try { if (window.parent && window.parent.document !== document) docs.push(window.parent.document); } catch (e) {}
    docs.forEach(d => d.querySelectorAll('.t-hold').forEach(el => el.classList.remove('t-hold')));
  };
  setTimeout(release, 900);  // the voice usually starts within a second; never wait longer
  if (!data || !data.text || !window.speechSynthesis) { release(); return; }
  window.__tesfaSpoken = window.__tesfaSpoken || {};
  if (window.__tesfaSpoken[data.id]) { release(); return; }  // speak each line only once
  window.__tesfaSpoken[data.id] = true;
  const male = /\\b(male|david|mark|daniel|alex|fred|george|james|guy|ryan|thomas)\\b/i;
  const female = /\\b(female|zira|samantha|susan|karen|victoria|hazel|aria|jenny|libby|kate)\\b/i;
  const speak = () => {
    const voices = window.speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().startsWith(data.lang));
    const want = data.gender === 'male' ? male : data.gender === 'female' ? female : null;
    const voice = (want && voices.find(v => want.test(v.name) && !(data.gender === 'male' && /female/i.test(v.name))))
                  || voices.find(v => v.default) || voices[0];
    const say = new SpeechSynthesisUtterance(data.text);
    if (voice) say.voice = voice;
    say.lang = voice ? voice.lang : data.lang;
    say.pitch = data.gender === 'male' ? 0.9 : 1.0;
    say.onstart = release;
    say.onerror = release;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(say);
  };
  let done = false;
  const once = () => { if (!done) { done = true; speak(); } };
  if (window.speechSynthesis.getVoices().length) once();
  else {
    window.speechSynthesis.onvoiceschanged = once;  // voices load a moment after the page
    setTimeout(once, 800);  // if they never load, speak with the default voice
  }
}
"""

_voice = st.components.v2.component("tesfa_browser_voice", js=JS)


def say(text: str, gender: str, line_id: str, lang: str = "en") -> None:
    """Speak one line in the browser with a voice that fits the partner."""
    _voice(key=f"bv_{line_id}", data={"text": text, "gender": gender, "id": line_id, "lang": lang})
