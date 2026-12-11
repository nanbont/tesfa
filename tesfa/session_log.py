"""Save every practice session as one JSON line, for testing and reproducibility."""

import json
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


def save_session(scenario_id: str, attempt: int, transcript: list[dict], feedback: dict,
                 models: dict, path: Path | None = None) -> Path:
    path = path or LOG_DIR / "sessions.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scenario": scenario_id,  # CVs and audio are never saved, only the transcript
        "attempt": attempt,
        "models": models,  # provider and exact model name for each role
        "transcript": transcript,
        "feedback": {k: v for k, v in feedback.items() if k != "raw"},
        "judge_raw": feedback.get("raw"),
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return path
