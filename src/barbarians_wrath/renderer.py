from __future__ import annotations

import ctypes
import numpy as np
from OpenGL import GL as gl


VERTEX_SHADER = """
#version 330 core
layout(location = 0) in vec2 a_pos;
uniform vec2 u_resolution;
void main() {
    vec2 zero_to_one = a_pos / u_resolution;
    vec2 zero_to_two = zero_to_one * 2.0;
    vec2 clip = zero_to_two - 1.0;
    gl_Position = vec4(clip.x, clip.y, 0.0, 1.0);
}
"""

FRAGMENT_SHADER = """
#version 330 core
out vec4 FragColor;
uniform vec3 u_color;
void main() {
    FragColor = vec4(u_color, 1.0);
}
"""

DIGITS = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "001", "001"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    ":": ["0", "1", "0", "1", "0"],
}


class Renderer:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.program = self._build_program(VERTEX_SHADER, FRAGMENT_SHADER)
        self.vao = gl.glGenVertexArrays(1)
        self.vbo = gl.glGenBuffers(1)
        self.u_resolution = gl.glGetUniformLocation(self.program, "u_resolution")
        self.u_color = gl.glGetUniformLocation(self.program, "u_color")

    def _build_program(self, vertex_src: str, fragment_src: str) -> int:
        vs = gl.glCreateShader(gl.GL_VERTEX_SHADER)
        gl.glShaderSource(vs, vertex_src)
        gl.glCompileShader(vs)
        fs = gl.glCreateShader(gl.GL_FRAGMENT_SHADER)
        gl.glShaderSource(fs, fragment_src)
        gl.glCompileShader(fs)
        prog = gl.glCreateProgram()
        gl.glAttachShader(prog, vs)
        gl.glAttachShader(prog, fs)
        gl.glLinkProgram(prog)
        gl.glDeleteShader(vs)
        gl.glDeleteShader(fs)
        return prog

    def begin(self, clear: tuple[float, float, float]) -> None:
        gl.glViewport(0, 0, self.width, self.height)
        gl.glClearColor(*clear, 1.0)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)
        gl.glUseProgram(self.program)
        gl.glUniform2f(self.u_resolution, float(self.width), float(self.height))
        gl.glBindVertexArray(self.vao)
        gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self.vbo)
        gl.glEnableVertexAttribArray(0)
        gl.glVertexAttribPointer(0, 2, gl.GL_FLOAT, False, 0, ctypes.c_void_p(0))

    def rect(self, x: float, y: float, w: float, h: float, color: tuple[float, float, float]) -> None:
        verts = np.array(
            [
                x,
                y,
                x + w,
                y,
                x,
                y + h,
                x + w,
                y,
                x + w,
                y + h,
                x,
                y + h,
            ],
            dtype=np.float32,
        )
        gl.glUniform3f(self.u_color, *color)
        gl.glBufferData(gl.GL_ARRAY_BUFFER, verts.nbytes, verts, gl.GL_DYNAMIC_DRAW)
        gl.glDrawArrays(gl.GL_TRIANGLES, 0, 6)

    def draw_number(self, x: float, y: float, value: int | str, color=(1.0, 1.0, 1.0), scale: int = 4) -> None:
        cursor = x
        for char in str(value):
            glyph = DIGITS.get(char)
            if not glyph:
                cursor += 4 * scale
                continue
            for row, line in enumerate(glyph):
                for col, bit in enumerate(line):
                    if bit == "1":
                        self.rect(cursor + col * scale, y - row * scale, scale, scale, color)
            cursor += (len(glyph[0]) + 1) * scale
