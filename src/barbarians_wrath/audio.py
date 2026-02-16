from __future__ import annotations

import importlib.util
from dataclasses import dataclass


@dataclass
class AudioEvent:
    name: str
    x: float
    y: float


class AudioManager:
    """Minimal audio façade with optional OpenAL backend."""

    def __init__(self) -> None:
        self.enabled = importlib.util.find_spec("openal") is not None
        self.events: list[AudioEvent] = []

    def play(self, name: str, x: float = 0.0, y: float = 0.0) -> None:
        self.events.append(AudioEvent(name=name, x=x, y=y))

    def spatial_gain(self, listener_x: float, source_x: float) -> float:
        distance = abs(listener_x - source_x)
        return max(0.2, 1.0 - min(distance / 500.0, 0.8))
