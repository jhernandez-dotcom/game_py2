from __future__ import annotations

from .config import WORLD
from .entities import Rect


def apply_gravity(vy: float, dt: float) -> float:
    return vy + WORLD.gravity * dt


def integrate(x: float, y: float, vx: float, vy: float, dt: float) -> tuple[float, float]:
    return x + vx * dt, y + vy * dt


def resolve_floor(y: float, vy: float, h: float) -> tuple[float, float, bool]:
    if y <= WORLD.floor_y:
        return WORLD.floor_y, 0.0, True
    return y, vy, False


def collide(a: Rect, b: Rect) -> bool:
    return a.intersects(b)
