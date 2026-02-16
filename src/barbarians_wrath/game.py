from __future__ import annotations

import random
from dataclasses import dataclass

import glfw

from .audio import AudioManager
from .config import DISPLAY, PLAYER, WORLD
from .entities import Enemy, EnemyType, Player, Projectile
from .level import LEVELS
from .particles import ParticleSystem
from .persistence import load_highscores, load_save, save_highscores, save_progress
from .physics import apply_gravity, collide, integrate, resolve_floor
from .renderer import Renderer


@dataclass
class SpawnTimer:
    remaining: float


class Game:
    def __init__(self) -> None:
        save = load_save()
        self.level_index = int(save.get("level", 0)) % len(LEVELS)
        self.level = LEVELS[self.level_index]
        self.player = Player(health=PLAYER.max_health)
        self.projectiles: list[Projectile] = []
        self.enemies: list[Enemy] = []
        self.particles = ParticleSystem()
        self.audio = AudioManager()
        self.score = int(save.get("score", 0))
        self.lives = int(save.get("lives", 3))
        self.extra_life_marker = self.score // 10000
        self.checkpoint_index = int(save.get("checkpoint", 0))
        self.checkpoint_x = 80.0
        self.spawn_timer = SpawnTimer(remaining=self._next_spawn())
        self.attack_timer = 0.0
        self.weapon_timer = 0.0
        self.weapon_name = "SWORD"
        self.shield_timer = 0.0
        self.camera_x = 0.0
        self.state = "RUNNING"

    def _next_spawn(self) -> float:
        return random.uniform(WORLD.spawn_delay_min, WORLD.spawn_delay_max)

    def _spawn_enemy(self) -> None:
        edge_left = random.choice([True, False])
        x = self.camera_x + (20.0 if edge_left else DISPLAY.logical_width - 40.0)
        kind = random.choice([EnemyType.SNAKE, EnemyType.SKELETON, EnemyType.WEREWOLF])
        hp = {EnemyType.SNAKE: 1, EnemyType.SKELETON: 2, EnemyType.WEREWOLF: 3}[kind]
        speed = {EnemyType.SNAKE: 75.0, EnemyType.SKELETON: 55.0, EnemyType.WEREWOLF: 90.0}[kind]
        self.enemies.append(Enemy(kind=kind, x=x, y=WORLD.floor_y, w=24, h=38, speed=speed, hp=hp))

    def update(self, dt: float, keys: dict[int, bool]) -> None:
        if self.state != "RUNNING":
            return
        self._update_player(dt, keys)
        self._update_combat(dt, keys)
        self._update_enemies(dt)
        self._update_checkpoints()
        self.particles.update(dt)
        self.spawn_timer.remaining -= dt
        if self.spawn_timer.remaining <= 0:
            self._spawn_enemy()
            self.spawn_timer.remaining = self._next_spawn()
        if self.player.health <= 0:
            self._lose_life()

    def _update_player(self, dt: float, keys: dict[int, bool]) -> None:
        speed = PLAYER.move_speed * (PLAYER.run_multiplier if keys.get(glfw.KEY_LEFT_SHIFT, False) else 1.0)
        moving = False
        if keys.get(glfw.KEY_A, False) or keys.get(glfw.KEY_LEFT, False):
            self.player.vx = -speed
            self.player.facing = -1
            moving = True
        elif keys.get(glfw.KEY_D, False) or keys.get(glfw.KEY_RIGHT, False):
            self.player.vx = speed
            self.player.facing = 1
            moving = True
        else:
            self.player.vx = 0.0

        if (keys.get(glfw.KEY_SPACE, False) or keys.get(glfw.KEY_W, False)) and self.player.on_ground:
            self.player.vy = PLAYER.jump_velocity
            self.player.on_ground = False
            self.audio.play("jump", self.player.x, self.player.y)

        self.player.vy = apply_gravity(self.player.vy, dt)
        self.player.x, self.player.y = integrate(self.player.x, self.player.y, self.player.vx, self.player.vy, dt)
        self.player.y, self.player.vy, self.player.on_ground = resolve_floor(self.player.y, self.player.vy, self.player.h)
        self.player.x = max(0.0, self.player.x)
        self.camera_x = max(0.0, self.player.x - 140.0)

        if self.player.invuln_timer > 0:
            self.player.invuln_timer -= dt
        if self.attack_timer > 0:
            self.attack_timer -= dt
        if self.weapon_timer > 0:
            self.weapon_timer -= dt
        else:
            self.weapon_name = "SWORD"
        if self.shield_timer > 0:
            self.shield_timer -= dt

        if keys.get(glfw.KEY_X, False):
            self.player.animation.name = "crouch"
        elif not self.player.on_ground:
            self.player.animation.name = "jump"
        elif moving:
            self.player.animation.name = "run" if speed > PLAYER.move_speed else "walk"
        else:
            self.player.animation.name = "idle"
        self.player.animation.advance(dt)

    def _update_combat(self, dt: float, keys: dict[int, bool]) -> None:
        if keys.get(glfw.KEY_Z, False) and self.attack_timer <= 0:
            self.attack_timer = 0.28
            reach = PLAYER.sword_range * (2.0 if self.weapon_name == "MACE" else 1.0)
            attack_x = self.player.x + (self.player.w if self.player.facing > 0 else -reach)
            attack_box = Enemy(kind=EnemyType.SNAKE, x=attack_x, y=self.player.y + 8, w=reach, h=26, speed=0, hp=1).bbox()
            damage = 15 if self.weapon_name == "AXE" else PLAYER.sword_damage
            defeated: list[Enemy] = []
            for enemy in self.enemies:
                if collide(enemy.bbox(), attack_box):
                    enemy.hp -= damage // 10
                    self.particles.burst(enemy.x + 8, enemy.y + 20, (0.8, 0.1, 0.1), count=10)
                    if enemy.hp <= 0:
                        defeated.append(enemy)
                        self.score += 100 if enemy.kind != EnemyType.WEREWOLF else 250
            for enemy in defeated:
                self.enemies.remove(enemy)
                self._maybe_drop_powerup(enemy.x, enemy.y)
            self.audio.play("slash", self.player.x, self.player.y)

        if keys.get(glfw.KEY_C, False) and self.weapon_name == "FIRE":
            self.projectiles.append(
                Projectile(
                    x=self.player.x + self.player.w,
                    y=self.player.y + 24,
                    vx=220.0 * self.player.facing,
                    vy=0.0,
                )
            )

        alive: list[Projectile] = []
        for proj in self.projectiles:
            proj.x += proj.vx * dt
            proj.y += proj.vy * dt
            hit = None
            for enemy in self.enemies:
                if collide(proj.bbox(), enemy.bbox()):
                    enemy.hp -= 2
                    hit = enemy
                    break
            if hit and hit.hp <= 0:
                self.enemies.remove(hit)
                self.score += 250
            if 0 <= proj.x <= self.camera_x + DISPLAY.logical_width:
                alive.append(proj)
        self.projectiles = alive

        if self.score // 10000 > self.extra_life_marker:
            self.extra_life_marker = self.score // 10000
            self.lives += 1

    def _update_enemies(self, dt: float) -> None:
        for enemy in list(self.enemies):
            direction = 1 if self.player.x > enemy.x else -1
            enemy.x += enemy.speed * direction * dt
            if collide(enemy.bbox(), self.player.bbox()) and self.player.invuln_timer <= 0:
                damage = 1 if self.shield_timer > 0 else enemy.damage
                self.player.health = max(0, self.player.health - damage)
                self.player.invuln_timer = 0.6
                self.audio.play("hurt", self.player.x, self.player.y)

    def _update_checkpoints(self) -> None:
        checks = self.level.checkpoints
        for i, marker in enumerate(checks, start=1):
            if self.player.x >= marker:
                self.checkpoint_index = i
                self.checkpoint_x = marker

    def _lose_life(self) -> None:
        self.lives -= 1
        if self.lives <= 0:
            self.state = "GAME_OVER"
            highs = load_highscores()
            highs.append(self.score)
            save_highscores(highs)
            return
        self.player.x = self.checkpoint_x
        self.player.y = WORLD.floor_y
        self.player.health = PLAYER.max_health
        self.player.vx = 0
        self.player.vy = 0
        self.enemies.clear()

    def _maybe_drop_powerup(self, x: float, y: float) -> None:
        roll = random.random()
        if roll < 0.08:
            self.player.health = min(PLAYER.max_health, self.player.health + 20)
        elif roll < 0.12:
            self.shield_timer = 30.0
        elif roll < 0.15:
            self.player.health = max(0, self.player.health - 15)
        elif roll < 0.18:
            self.weapon_name = random.choice(["MACE", "AXE", "FIRE", "THUNDER"])
            self.weapon_timer = 25.0 if self.weapon_name in {"FIRE", "THUNDER"} else 30.0
        if roll < 0.18:
            self.particles.burst(x, y + 20, (0.9, 0.8, 0.2), count=18)

    def draw(self, renderer: Renderer) -> None:
        bg_a, bg_b = self.level.palette
        renderer.begin(bg_a)
        renderer.rect(0, 0, DISPLAY.logical_width, WORLD.floor_y, bg_b)

        for i in range(4):
            px = (i * 230 - (self.camera_x * (0.2 + i * 0.1)) % 920)
            renderer.rect(px, WORLD.floor_y + 80 + i * 20, 180, 90, (0.22, 0.22, 0.28))

        player_color = (0.9, 0.85, 0.72) if self.player.invuln_timer <= 0 else (1.0, 0.35, 0.35)
        renderer.rect(self.player.x - self.camera_x, self.player.y, self.player.w, self.player.h, player_color)

        for enemy in self.enemies:
            color = {
                EnemyType.SNAKE: (0.2, 0.8, 0.2),
                EnemyType.SKELETON: (0.85, 0.85, 0.88),
                EnemyType.WEREWOLF: (0.45, 0.38, 0.33),
            }[enemy.kind]
            renderer.rect(enemy.x - self.camera_x, enemy.y, enemy.w, enemy.h, color)

        for p in self.projectiles:
            renderer.rect(p.x - self.camera_x, p.y, p.w, p.h, (1.0, 0.5, 0.12))

        for p in self.particles.items:
            renderer.rect(p.x - self.camera_x, p.y, 3, 3, p.color)

        self._draw_hud(renderer)

    def _draw_hud(self, renderer: Renderer) -> None:
        health_ratio = self.player.health / PLAYER.max_health
        bar_color = (0.9, 0.1, 0.1) if self.player.health <= 10 else (0.2, 0.9, 0.2)
        if self.player.health <= 10 and self.player.animation.frame % 2 == 0:
            bar_color = (0.8, 0.8, 0.0)
        renderer.rect(10, 450, 200, 16, (0.2, 0.2, 0.2))
        renderer.rect(10, 450, 200 * health_ratio, 16, bar_color)

        for i in range(self.lives):
            renderer.rect(10 + i * 14, 426, 10, 10, (0.86, 0.3, 0.3))

        renderer.draw_number(260, 462, self.score)
        renderer.draw_number(260, 438, self.checkpoint_index)
        timer = int(max(self.weapon_timer, 0))
        renderer.draw_number(520, 462, timer)

    def persist(self) -> None:
        save_progress(
            {
                "level": self.level_index,
                "checkpoint": self.checkpoint_index,
                "score": self.score,
                "lives": self.lives,
            }
        )
