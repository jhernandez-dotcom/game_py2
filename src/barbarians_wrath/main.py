from __future__ import annotations

import time

import glfw

from .config import DISPLAY
from .game import Game
from .renderer import Renderer


def run() -> None:
    if not glfw.init():
        raise RuntimeError("No se pudo iniciar GLFW")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    window = glfw.create_window(
        DISPLAY.window_width,
        DISPLAY.window_height,
        "Barbarian's Wrath - Prototype",
        None,
        None,
    )
    if not window:
        glfw.terminate()
        raise RuntimeError("No se pudo crear la ventana")

    glfw.make_context_current(window)
    glfw.swap_interval(1)

    renderer = Renderer(DISPLAY.logical_width, DISPLAY.logical_height)
    game = Game()

    last = time.perf_counter()
    key_state: dict[int, bool] = {}

    while not glfw.window_should_close(window):
        now = time.perf_counter()
        dt = min(now - last, 1 / 20)
        last = now

        glfw.poll_events()
        for key in (
            glfw.KEY_A,
            glfw.KEY_D,
            glfw.KEY_W,
            glfw.KEY_LEFT,
            glfw.KEY_RIGHT,
            glfw.KEY_SPACE,
            glfw.KEY_Z,
            glfw.KEY_X,
            glfw.KEY_C,
            glfw.KEY_LEFT_SHIFT,
        ):
            key_state[key] = glfw.get_key(window, key) == glfw.PRESS

        if glfw.get_key(window, glfw.KEY_P) == glfw.PRESS:
            time.sleep(0.12)

        game.update(dt, key_state)
        game.draw(renderer)
        glfw.swap_buffers(window)

        title = f"Barbarian's Wrath | Score:{game.score} Lives:{game.lives} HP:{game.player.health} State:{game.state}"
        glfw.set_window_title(window, title)

    game.persist()
    glfw.terminate()


if __name__ == "__main__":
    run()
