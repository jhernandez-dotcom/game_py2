from dataclasses import dataclass


@dataclass(frozen=True)
class DisplayConfig:
    logical_width: int = 640
    logical_height: int = 480
    window_width: int = 1280
    window_height: int = 960
    target_fps: int = 60


@dataclass(frozen=True)
class PlayerConfig:
    move_speed: float = 180.0
    run_multiplier: float = 1.45
    jump_velocity: float = 305.0
    max_health: int = 100
    sword_range: float = 48.0
    sword_damage: int = 10


@dataclass(frozen=True)
class WorldConfig:
    gravity: float = -760.0
    floor_y: float = 70.0
    checkpoint_count: int = 3
    spawn_delay_min: float = 3.0
    spawn_delay_max: float = 8.0


DISPLAY = DisplayConfig()
PLAYER = PlayerConfig()
WORLD = WorldConfig()
