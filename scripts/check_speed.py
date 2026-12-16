"""Measure how long the interviewer takes to reply, with different "thinking" settings.

The interviewer's reply is the wait the user feels after every answer, so it
is the number that matters most for speed. The script runs the same short
HR-screening conversation (the example CV and job ad) with each setting and
prints the reply times. It also times one spoken reply (Gemini voice) and one
knowledge-base search.

Usage:  python scripts/check_speed.py
Uses the PARTNER_* settings from .env. About 10 short model calls in total.
"""

import dataclasses
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

from tesfa import vectors, voice  # noqa: E402
from tesfa.examples import EXAMPLE_CV, EXAMPLE_JOB_AD  # noqa: E402
from tesfa.knowledge import KnowledgeBase  # noqa: E402
from tesfa.llm import ChatModel, config_from_env  # noqa: E402
from tesfa.partner import Partner  # noqa: E402
from tesfa.scenarios import load_interviews, with_context  # noqa: E402

ANSWERS = [
    "Hi, thank you. I'm a third-year computer science student and I built a booking web app with React in a team of four.",
    "I want this job because your team builds booking tools, which is exactly what I did in my course project, and I want to learn from senior developers.",
    "In the project I handled the calendar page. When the dates broke across time zones, I wrote tests and fixed it before the deadline.",
]


def run(reasoning: str | None) -> list[float]:
    cfg = dataclasses.replace(config_from_env("PARTNER"), reasoning=reasoning, fallbacks=[])
    scenario = with_context(load_interviews()["hr_screening"], EXAMPLE_CV, EXAMPLE_JOB_AD)
    model = ChatModel(cfg)
    partner = Partner(scenario, model)
    times = []
    partner.start()
    times.append(model.last_seconds)
    for a in ANSWERS:
        if partner.finished:
            break
        partner.answer(a)
        times.append(model.last_seconds)
    return times


def main():
    cfg = config_from_env("PARTNER")
    if cfg.provider == "mock":
        sys.exit("Demo mode: set PARTNER_PROVIDER, PARTNER_MODEL and the key in .env to measure real speed.")
    print(f"Interviewer model: {cfg.provider}:{cfg.model}\n")
    print(f"{'thinking':<10}{'median':>9}{'slowest':>9}   each reply (s)")
    for i, reasoning in enumerate(["none", "low", None]):
        label = reasoning or "default"
        if i:
            time.sleep(30)  # stay under the free per-minute limit, so 429 errors do not spoil the timing
        try:
            t = run(reasoning)
            print(f"{label:<10}{statistics.median(t):>8.1f}s{max(t):>8.1f}s   {', '.join(f'{x:.1f}' for x in t)}")
        except Exception as error:
            print(f"{label:<10} failed: {type(error).__name__}")

    line = "Thank you. Tell me about a project you are proud of."
    t0 = time.monotonic()
    try:
        sound, _ = voice.speak_gemini(line, voice.VOICES["female"])
        print(f"\nGemini voice for one line: {time.monotonic() - t0:.1f} s ({voice.wav_seconds(sound):.1f} s of speech)")
    except Exception as error:
        print(f"\nGemini voice: not used ({type(error).__name__}); the browser voice starts at once")

    kb = KnowledgeBase.load()
    t0 = time.monotonic()
    kb.use_vectors(vectors.build(kb.passages))
    print(f"Knowledge base start: {time.monotonic() - t0:.1f} s")
    t0 = time.monotonic()
    kb.search("How do I talk about my weakness?")
    print(f"One knowledge-base search: {time.monotonic() - t0:.2f} s")


if __name__ == "__main__":
    main()
