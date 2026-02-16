from __future__ import annotations

from dataclasses import dataclass
import random


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    color: tuple[float, float, float]


class ParticleSystem:
    def __init__(self) -> None:
        self.items: list[Particle] = []

    def burst(self, x: float, y: float, color: tuple[float, float, float], count: int = 16) -> None:
        for _ in range(count):
            self.items.append(
                Particle(
                    x=x,
                    y=y,
                    vx=random.uniform(-90.0, 90.0),
                    vy=random.uniform(20.0, 160.0),
                    life=random.uniform(0.2, 0.8),
                    color=color,
                )
            )

    def update(self, dt: float) -> None:
        alive: list[Particle] = []
        for p in self.items:
            p.life -= dt
            if p.life <= 0:
                continue
            p.vy -= 300.0 * dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            alive.append(p)
        self.items = alive
