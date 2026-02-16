from barbarians_wrath.physics import apply_gravity, collide, integrate, resolve_floor
from barbarians_wrath.entities import Rect


def test_apply_gravity_reduces_vertical_velocity() -> None:
    assert apply_gravity(0.0, 0.5) < 0.0


def test_integrate_moves_position() -> None:
    x, y = integrate(10.0, 20.0, 4.0, -2.0, 0.5)
    assert x == 12.0
    assert y == 19.0


def test_resolve_floor_clamps_values() -> None:
    y, vy, grounded = resolve_floor(10.0, -20.0, 50.0)
    assert grounded is True
    assert vy == 0.0
    assert y >= 0.0


def test_collision_bbox() -> None:
    assert collide(Rect(0, 0, 10, 10), Rect(5, 5, 10, 10))
    assert not collide(Rect(0, 0, 2, 2), Rect(5, 5, 2, 2))
