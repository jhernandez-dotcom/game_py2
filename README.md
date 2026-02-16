# Barbarian's Wrath (Prototype)

Prototipo jugable en Python 3.11+ inspirado en el documento de diseño de **Barbarian's Wrath**.

## Características implementadas
- Ventana GLFW + render OpenGL 3.3 (640x480 lógico, 1280x960 de salida).
- Loop a 60 FPS con simulación 2D (gravedad, salto, colisión por AABB).
- Sistema de vidas + checkpoints + game over.
- Spawn de enemigos exteriores por oleadas con timing aleatorio (3-8s).
- Combate melee con arma básica y power-ups temporales.
- Power-ups de vida/escudo/arma/frasco maldito.
- Partículas para impactos y drops.
- HUD con barra de vida, vidas, score, checkpoint y temporizador de arma.
- Persistencia en JSON (`savegame.json`, `highscores.json`).

## Requisitos
- Python 3.11+
- Drivers OpenGL 3.3+

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Ejecutar
```bash
python main.py
```

## Controles
- WASD/Flechas: mover
- Espacio / W: saltar
- Z: atacar
- X: agacharse
- C: usar ataque de arma proyectil (si aplica)
- Shift izq.: correr
- P: pausa corta

## Build scripts
- Linux: `scripts/build_linux.sh`
- Windows: `scripts/build_windows.bat`

## Estructura
- `src/barbarians_wrath`: código fuente
- `docs/architecture.md`: arquitectura y flujo
- `tests`: tests unitarios base
