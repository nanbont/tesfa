"""The five areas of the knowledge base, as the coach page shows them.

Every topic of knowledge/kb.json belongs to exactly one area. A test checks this, so a new topic
cannot be added without a place on the coach page.
"""

AREAS = [
    {"id": "interviews", "icon": "🎯", "bg": "#E7ECFF",
     "topics": ["interview", "cv", "classic_questions", "behavioural", "course", "context", "linkedin", "creativity"]},
    {"id": "situations", "icon": "💼", "bg": "#E1F5EC",
     "topics": ["online_interview", "interview_questions", "after_interview", "phone_interview", "interview_start",
                "assessment", "interview_close", "interview_day", "technical_interview"]},
    {"id": "applications", "icon": "✉️", "bg": "#FFF1D6",
     "topics": ["cover_letter", "linkedin_profile", "email", "job_search", "offer", "references"]},
    {"id": "networking", "icon": "🤝", "bg": "#FDE8EC",
     "topics": ["networking", "elevator_pitch"]},
    {"id": "communication", "icon": "🗣️", "bg": "#EFE7FF",
     "topics": ["nonverbal", "negotiation", "communication", "professional", "public_speaking", "listening",
                "teamwork", "etiquette"]},
]

AREA_OF_TOPIC = {t: a["id"] for a in AREAS for t in a["topics"]}


def passages_in(kb, area_id: str) -> list[dict]:
    """The passages of one area, in the order of the knowledge base."""
    return [p for p in kb.passages if AREA_OF_TOPIC.get(p["topic"]) == area_id]


def area(area_id: str) -> dict:
    return next(a for a in AREAS if a["id"] == area_id)
