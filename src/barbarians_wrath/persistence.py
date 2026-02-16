from __future__ import annotations

import json
from pathlib import Path

SAVE_FILE = Path("savegame.json")
HIGHSCORE_FILE = Path("highscores.json")


def load_save() -> dict:
    if SAVE_FILE.exists():
        return json.loads(SAVE_FILE.read_text(encoding="utf-8"))
    return {"level": 0, "checkpoint": 0, "score": 0, "lives": 3}


def save_progress(payload: dict) -> None:
    SAVE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_highscores() -> list[int]:
    if HIGHSCORE_FILE.exists():
        data = json.loads(HIGHSCORE_FILE.read_text(encoding="utf-8"))
        return [int(x) for x in data.get("scores", [])]
    return []


def save_highscores(scores: list[int]) -> None:
    top = sorted(scores, reverse=True)[:10]
    HIGHSCORE_FILE.write_text(json.dumps({"scores": top}, indent=2), encoding="utf-8")
