# Arquitectura de Barbarian's Wrath (Prototype)

## Módulos principales
- `main.py` / `barbarians_wrath.main`: bootstrap GLFW + loop a 60 FPS.
- `barbarians_wrath.game`: estado global del juego, niveles, checkpoints, combate y HUD.
- `barbarians_wrath.renderer`: renderizador OpenGL 3.3 (shader básico + rectángulos + bitmap de números).
- `barbarians_wrath.physics`: gravedad e integración 2D + colisión AABB.
- `barbarians_wrath.audio`: fachada de audio con awareness espacial básico.
- `barbarians_wrath.particles`: sistema de partículas para sangre/polvo/impactos.
- `barbarians_wrath.persistence`: guardado de progreso/checkpoint/high score en JSON.

## Flujo de actualización
1. Input (WASD/flechas, salto, ataque, correr, item).
2. Simulación física con gravedad y colisiones.
3. Spawn de enemigos por oleadas aleatorias (3-8 segundos).
4. Resolución de combate y drops de power-ups.
5. Actualización de checkpoint activo y sistema de vidas.
6. Render de mundo + HUD.

## Estado del juego
- `RUNNING`: simulación activa.
- `GAME_OVER`: cuando las vidas llegan a 0.

## Persistencia
Se guardan:
- Nivel actual.
- Checkpoint alcanzado.
- Score.
- Vidas restantes.

## Extensión prevista
- Añadir estados `MAIN_MENU`, `PAUSE`, `CINEMATIC`.
- Cambiar rectángulos por spritesheets y atlas.
- Integrar OpenAL real para música/FX.
- Definir bosses y scripts de patrones por data-driven JSON.
