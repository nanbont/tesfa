"""Check the Nebius Token Factory setup: the key, the address, and which models answer.

Usage:  python scripts/check_nebius.py
It reads NEBIUS_API_KEY from .env and never prints it.
"""

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

from openai import OpenAI  # noqa: E402

KEY = os.getenv("NEBIUS_API_KEY")
if not KEY:
    sys.exit("NEBIUS_API_KEY is empty in .env")

ADDRESSES = ["https://api.tokenfactory.nebius.com/v1/", "https://api.tokenfactory.eu-south1.nebius.com/v1/"]
WANTED = ["deepseek-v4.1-flash", "gpt-oss-120b", "qwen3-30b-a3b-instruct", "nemotron-3.5-lightning", "nemotron-3-nano"]

for url in ADDRESSES:
    print(f"\n== {url}")
    client = OpenAI(api_key=KEY, base_url=url, timeout=30, max_retries=0)
    try:
        ids = sorted(m.id for m in client.models.list().data)
    except Exception as error:
        print(f"   cannot list models: {type(error).__name__}")
        continue
    print(f"   {len(ids)} models available")
    picked = [i for i in ids if any(w in i.lower() for w in WANTED)]
    for model_id in picked:
        t0 = time.monotonic()
        try:
            reply = client.chat.completions.create(
                model=model_id, temperature=0, max_tokens=60,
                messages=[{"role": "user", "content": 'Reply with JSON only: {"ok": true, "lang": "hr", "word": "<the Croatian word for interview>"}'}])
            text = (reply.choices[0].message.content or "").strip().replace("\n", " ")
            print(f"   OK   {model_id:<55} {time.monotonic() - t0:5.1f} s  {text[:60]}")
        except Exception as error:
            print(f"   FAIL {model_id:<55} {type(error).__name__}: {str(error)[:80]}")
    break  # the first address that lists models is enough
