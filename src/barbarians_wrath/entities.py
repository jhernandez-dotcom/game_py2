from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto


class EnemyType(Enum):
    SNAKE = auto()
    WEREWOLF = auto()
    SKELETON = auto()


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float

    def intersects(self, other: "Rect") -> bool:
        return (
            self.x < other.x + other.w
            and self.x + self.w > other.x
            and self.y < other.y + other.h
            and self.y + self.h > other.y
        )


@dataclass
class AnimationState:
    name: str = "idle"
    timer: float = 0.0
    frame: int = 0

    def advance(self, dt: float, fps: float = 8.0) -> None:
        self.timer += dt
        step = 1.0 / fps
        while self.timer >= step:
            self.frame = (self.frame + 1) % 4
            self.timer -= step


@dataclass
class Player:
    x: float = 80.0
    y: float = 120.0
    w: float = 28.0
    h: float = 54.0
    vx: float = 0.0
    vy: float = 0.0
    facing: int = 1
    on_ground: bool = False
    health: int = 100
    invuln_timer: float = 0.0
    animation: AnimationState = field(default_factory=AnimationState)

    def bbox(self) -> Rect:
        return Rect(self.x, self.y, self.w, self.h)


@dataclass
class Enemy:
    kind: EnemyType
    x: float
    y: float
    w: float
    h: float
    speed: float
    hp: int
    damage: int = 10

    def bbox(self) -> Rect:
        return Rect(self.x, self.y, self.w, self.h)


@dataclass
class Projectile:
    x: float
    y: float
    vx: float
    vy: float
    w: float = 10.0
    h: float = 8.0
    damage: int = 12

    def bbox(self) -> Rect:
        return Rect(self.x, self.y, self.w, self.h)
