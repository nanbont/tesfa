"""Simple illustrated avatars, so the picture matches who is speaking.

Three kinds: "male", "female" and "system" (for the one-way AI interview,
where there is no person on the other side). Colours vary by name, so two
partners of the same kind still look different. All drawings are original SVG.
"""

import html
import zlib

SKIN = ["#F2C9A6", "#E0A882", "#C68863", "#8D5A3B", "#F5D5BA"]
HAIR = ["#141B2D", "#4A2E1F", "#2B2B2B", "#3B2314", "#1F1A17"]  # dark, so the face always stands out
SHIRT = ["#1F4FD1", "#0F7A55", "#8A3FFC", "#C2410C", "#0E7490"]


def _pick(options: list, name: str, salt: int) -> str:
    return options[(zlib.crc32(name.encode()) + salt) % len(options)]


def avatar_svg(partner: dict, size: int = 150) -> str:
    name = partner.get("name", "")
    label = html.escape(name or "Conversation partner")
    kind = partner.get("avatar") or partner.get("gender") or "male"
    if kind == "system":
        return f"""<svg viewBox="0 0 120 120" width="{size}" height="{size}" role="img" aria-label="{label}">
<circle cx="60" cy="60" r="58" fill="#E6ECFB"/>
<rect x="30" y="34" width="60" height="52" rx="14" fill="#141B2D"/>
<circle cx="47" cy="56" r="6" fill="#7FA2FF"/><circle cx="73" cy="56" r="6" fill="#7FA2FF"/>
<rect x="44" y="70" width="32" height="5" rx="2.5" fill="#7FA2FF"/>
<rect x="57" y="22" width="6" height="12" rx="3" fill="#141B2D"/><circle cx="60" cy="20" r="5" fill="#1F4FD1"/></svg>"""
    skin, hair, shirt = _pick(SKIN, name, 0), _pick(HAIR, name, 1), _pick(SHIRT, name, 2)
    if kind == "female":
        hair_back = f'<path d="M34 50c0-18 12-28 26-28s26 10 26 28v30c-6 4-12 5-18 5H52c-6 0-12-1-18-5z" fill="{hair}"/>'
        hair_front = f'<path d="M38 46c2-14 11-21 22-21s20 7 22 21c-8-7-16-10-22-10-7 0-15 3-22 10z" fill="{hair}"/>'
    else:
        hair_back = ""
        hair_front = f'<path d="M38 46c0-16 10-24 22-24s22 8 22 22c-6-6-14-9-22-9s-16 4-22 11z" fill="{hair}"/>'
    return f"""<svg viewBox="0 0 120 120" width="{size}" height="{size}" role="img" aria-label="{label}">
<circle cx="60" cy="60" r="58" fill="#E6ECFB"/>{hair_back}
<path d="M22 112c4-22 20-34 38-34s34 12 38 34" fill="{shirt}"/>
<circle cx="60" cy="48" r="22" fill="{skin}"/>{hair_front}
<circle cx="52" cy="50" r="2.2" fill="#141B2D"/><circle cx="68" cy="50" r="2.2" fill="#141B2D"/>
<path d="M53 59c4 3 10 3 14 0" stroke="#141B2D" stroke-width="2" fill="none" stroke-linecap="round"/></svg>"""
