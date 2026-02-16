from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LevelDefinition:
    name: str
    screens: int
    checkpoints: tuple[float, float, float]
    palette: tuple[tuple[float, float, float], tuple[float, float, float]]


LEVELS: tuple[LevelDefinition, ...] = (
    LevelDefinition(
        name="Montañas Rocosas",
        screens=15,
        checkpoints=(420.0, 940.0, 1480.0),
        palette=((0.38, 0.31, 0.22), (0.16, 0.35, 0.22)),
    ),
    LevelDefinition(
        name="Castillo Gótico",
        screens=20,
        checkpoints=(500.0, 1120.0, 1760.0),
        palette=((0.18, 0.16, 0.22), (0.25, 0.23, 0.31)),
    ),
)
