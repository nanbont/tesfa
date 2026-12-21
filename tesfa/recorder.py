"""A simple voice recorder for the interview room, like a chat app's voice input.

Press the mic to start. While recording you see a live wave and a timer, with
two buttons: X cancels, ✓ stops and sends straight away. The browser turns the
recording into a 16 kHz mono WAV file and sends it to Python as base64.

Speed: in browsers that support it (Chrome, Edge), the browser also writes
down the words while you speak and shows them live. Then the answer is sent at
once, with no extra transcription step. If the browser cannot do this, the
audio is transcribed by the model as before.
While recording, the page gets the class "tesfa-rec", so the "You" tile can
light up too.
"""

import base64

import streamlit as st

HTML = """
<div class="rec">
  <button class="mic" title="Record your answer" aria-label="Record your answer">
    <svg viewBox="0 0 24 24" width="22" height="22"><path fill="currentColor" d="M12 15a3 3 0 0 0 3-3V6a3 3 0 1 0-6 0v6a3 3 0 0 0 3 3Zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V21h2v-2.08A7 7 0 0 0 19 12h-2Z"/></svg>
    <span class="hint">Press to answer</span>
  </button>
  <div class="live" hidden>
    <span class="dot"></span><span class="time">0:00</span>
    <div class="bars"></div>
    <button class="cancel" title="Cancel" aria-label="Cancel recording">✕</button>
    <button class="send" title="Send" aria-label="Send answer">✓</button>
  </div>
  <div class="heard" hidden></div>
  <div class="msg" hidden></div>
</div>
"""

CSS = """
.rec {font-family: Inter, system-ui, sans-serif;}
.rec [hidden] {display:none !important;}
.mic {display:flex; align-items:center; gap:12px; width:100%; border:1px solid #E4E7EF; background:#fff; border-radius:999px;
      padding:10px 18px 10px 12px; cursor:pointer; color:#3157F6; font-size:15px; font-weight:600;}
.mic svg {background:#3157F6; color:#fff; border-radius:50%; padding:9px; width:40px; height:40px; box-sizing:border-box;}
.mic:hover {box-shadow:0 8px 20px -12px rgba(49,87,246,.6);}
.live {display:flex; align-items:center; gap:12px; border:1px solid #E4E7EF; background:#fff; border-radius:999px; padding:8px 8px 8px 18px;}
.dot {width:10px; height:10px; border-radius:50%; background:#E5484D; animation: blink 1s infinite;}
@keyframes blink {50% {opacity:.25;}}
.time {font-variant-numeric: tabular-nums; color:#0E1526; font-weight:600; min-width:38px;}
.bars {flex:1; display:flex; align-items:center; gap:3px; height:30px; overflow:hidden;}
.bars i {display:block; width:3px; border-radius:2px; background:#12805C; min-height:3px;}
.cancel, .send {width:40px; height:40px; border-radius:50%; border:none; cursor:pointer; font-size:17px; font-weight:700;}
.cancel {background:#EEF0F5; color:#4F586E;}
.send {background:#3157F6; color:#fff;}
.msg {color:#B42318; font-size:13px; margin-top:6px;}
.heard {color:#12805C; font-size:14px; line-height:1.5; margin:8px 6px 0; font-style:italic;}
"""

JS = """
export default function(component) {
  const { parentElement, setTriggerValue, data } = component;
  const lang = (data && data.lang) || 'en-US';
  const words = (data && data.words) || {};
  const q = (s) => parentElement.querySelector(s);
  const mic = q('.mic'), live = q('.live'), bars = q('.bars'), time = q('.time'), msg = q('.msg'), heard = q('.heard');
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  // On iPhone and iPad every browser uses Safari's engine. There, the browser's own speech recognition
  // and the recording can block each other on the microphone, so only the recording runs
  // (Whisper on the server writes the answer down anyway).
  const IOS = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  let rec = null, finalText = '', interim = '', recDone = Promise.resolve(), keep = false;
  if (!mic || mic.dataset.ready) return;
  mic.dataset.ready = '1';
  if (words.hint) q('.hint').textContent = words.hint;
  for (let i = 0; i < 64; i++) bars.appendChild(document.createElement('i'));
  let ctx, stream, source, proc, analyser, chunks = [], started = 0, timer, raf;

  const stopAll = () => {
    clearInterval(timer); cancelAnimationFrame(raf);
    try { proc && proc.disconnect(); source && source.disconnect(); } catch (e) {}
    stream && stream.getTracks().forEach(t => t.stop());
    ctx && ctx.close();
    document.documentElement.classList.remove('tesfa-rec');
    live.hidden = true; mic.hidden = false; heard.hidden = true;
  };

  const startWords = () => {
    finalText = ''; interim = ''; heard.textContent = ''; rec = null;
    if (!SR || IOS) return;
    try {
      rec = new SR(); rec.lang = lang; rec.continuous = true; rec.interimResults = true;
      rec.onresult = (e) => {
        interim = '';
        for (let i = e.resultIndex; i < e.results.length; i++) {
          if (e.results[i].isFinal) finalText += e.results[i][0].transcript + ' ';
          else interim += e.results[i][0].transcript;
        }
        heard.textContent = (finalText + interim).trim(); heard.hidden = !heard.textContent;
      };
      // Chrome stops listening by itself after a short pause. While the user is still
      // recording, start it again, so the words after the pause are not lost.
      keep = true;
      recDone = new Promise((resolve) => {
        rec.onerror = (e) => { if (e.error === 'not-allowed' || e.error === 'service-not-allowed') keep = false; };
        rec.onend = () => {
          if (keep) { finalText += interim ? interim + ' ' : ''; interim = ''; try { rec.start(); return; } catch (e) {} }
          resolve();
        };
      });
      rec.start();
    } catch (e) { rec = null; }
  };

  const stopWords = async () => {
    if (!rec) return '';
    keep = false;
    try { rec.stop(); } catch (e) {}
    await Promise.race([recDone, new Promise(r => setTimeout(r, 1200))]);  // wait for the last words
    return (finalText + ' ' + interim).replace(/\\s+/g, ' ').trim();
  };

  const toWav = (buffers, rate) => {
    const total = buffers.reduce((n, b) => n + b.length, 0);
    const pcm = new Float32Array(total); let o = 0;
    buffers.forEach(b => { pcm.set(b, o); o += b.length; });
    const step = rate / 16000, n = Math.floor(total / step);
    const view = new DataView(new ArrayBuffer(44 + n * 2));
    const w = (p, s) => { for (let i = 0; i < s.length; i++) view.setUint8(p + i, s.charCodeAt(i)); };
    w(0, 'RIFF'); view.setUint32(4, 36 + n * 2, true); w(8, 'WAVE'); w(12, 'fmt ');
    view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
    view.setUint32(24, 16000, true); view.setUint32(28, 32000, true); view.setUint16(32, 2, true); view.setUint16(34, 16, true);
    w(36, 'data'); view.setUint32(40, n * 2, true);
    for (let i = 0; i < n; i++) {
      const s = Math.max(-1, Math.min(1, pcm[Math.floor(i * step)]));
      view.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
    }
    const bytes = new Uint8Array(view.buffer); let bin = '';
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(bin);
  };

  mic.onclick = async () => {
    msg.hidden = true;
    // Phones let sound processing start only directly inside the tap, so the audio context is made first,
    // before waiting for the microphone. Made later, it stays paused and records silence.
    try { ctx = new (window.AudioContext || window.webkitAudioContext)(); ctx.resume(); } catch (e) {}
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch (e) {
      try { ctx && ctx.close(); } catch (x) {}
      msg.textContent = words.blocked || 'Tesfa cannot use your microphone. Allow it in the browser, or type your answer.'; msg.hidden = false; return;
    }
    try { await ctx.resume(); } catch (e) {}
    source = ctx.createMediaStreamSource(stream);
    analyser = ctx.createAnalyser(); analyser.fftSize = 256; source.connect(analyser);
    proc = ctx.createScriptProcessor(4096, 1, 1); chunks = [];
    proc.onaudioprocess = (e) => chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
    source.connect(proc); proc.connect(ctx.destination);
    started = Date.now(); mic.hidden = true; live.hidden = false;
    startWords();
    document.documentElement.classList.add('tesfa-rec');
    timer = setInterval(() => {
      const s = Math.floor((Date.now() - started) / 1000);
      time.textContent = Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
      if (s >= 180) q('.send').click();  // three minutes is the longest answer
    }, 250);
    const data = new Uint8Array(analyser.frequencyBinCount), items = bars.children;
    const draw = () => {
      analyser.getByteFrequencyData(data);
      for (let i = 0; i < items.length; i++) items[i].style.height = Math.max(3, data[i * 2] / 255 * 30) + 'px';
      raf = requestAnimationFrame(draw);
    };
    draw();
  };
  q('.cancel').onclick = () => { chunks = []; keep = false; if (rec) { try { rec.abort(); } catch (e) {} } stopAll(); };
  q('.send').onclick = async () => {
    const secs = (Date.now() - started) / 1000, rate = ctx ? ctx.sampleRate : 48000, recorded = chunks;
    stopAll();
    const words = await stopWords();
    if (secs < 0.7) return;
    setTriggerValue('audio', { b64: toWav(recorded, rate), secs: secs, text: words });
  };
}
"""

_recorder = st.components.v2.component("tesfa_recorder", html=HTML, css=CSS, js=JS)


def record(key: str, lang: str = "en-US", words: dict | None = None) -> tuple[bytes, float, str] | None:
    """Show the recorder. Returns (wav bytes, seconds, words the browser heard) once, right after ✓.

    `words` holds the button text and the microphone message in the conversation's language.
    """
    result = _recorder(key=key, data={"lang": lang, "words": words or {}}, on_audio_change=lambda: None)
    audio = getattr(result, "audio", None)
    if not audio or not audio.get("b64"):
        return None
    return base64.b64decode(audio["b64"]), float(audio.get("secs", 0)), str(audio.get("text") or "").strip()


def browser_words_complete(heard: str, secs: float) -> bool:
    """True if the browser's live words look like the whole answer.

    People say about 2 words a second. If the browser has far fewer words than the
    length of the recording suggests, it lost part of the answer, so the audio is
    transcribed by the model instead.
    """
    words = len(heard.split())
    return words >= 2 and words >= 0.9 * secs - 2
