"""
Entrada do teclado para ações imediatas e repetição automática de movimentos.
"""

import pygame

from src.game.player_game import PlayerGame

# Teclas para cada ação
KEYS_LEFT = (pygame.K_LEFT, pygame.K_a)
KEYS_RIGHT = (pygame.K_RIGHT, pygame.K_d)
KEYS_SOFT_DROP = (pygame.K_DOWN, pygame.K_s)
KEYS_ROTATE = (pygame.K_UP, pygame.K_w)
KEYS_HARD_DROP = (pygame.K_SPACE,)


# Intervalos de repetição dos movimentos
DAS_DELAY = 0.17
ARR_INTERVAL = 0.05
SOFT_DROP_INTERVAL = 0.04


class Controls:
    """
    Traduz o teclado em ações do jogo, com repetição ao segurar as teclas.
    """

    def __init__(self) -> None:
        """
        Inicializa os temporizadores de repetição.
        """
        self._timers = {
            "left": 0.0,
            "right": 0.0,
            "down": 0.0,
        }
        self._last_horizontal_direction: str | None = None
        self._repeating: str | None = None

    def handle_keydown(self, key: int, game: PlayerGame) -> None:
        """
        Executa a ação da tecla pressionada.
        """
        if key in KEYS_LEFT:
            game.move(-1)
            self._timers["left"] = DAS_DELAY
            self._last_horizontal_direction = "left"
        elif key in KEYS_RIGHT:
            game.move(1)
            self._timers["right"] = DAS_DELAY
            self._last_horizontal_direction = "right"
        elif key in KEYS_SOFT_DROP:
            game.soft_drop()
            self._timers["down"] = SOFT_DROP_INTERVAL
        elif key in KEYS_ROTATE:
            game.rotate(1)
        elif key in KEYS_HARD_DROP:
            game.hard_drop()

    def update(self, delta_time: float, game: PlayerGame) -> None:
        """
        Aplica a repetição automática das teclas mantidas pressionadas.
        """
        pressed = pygame.key.get_pressed()

        left = any(pressed[key] for key in KEYS_LEFT)
        right = any(pressed[key] for key in KEYS_RIGHT)

        if left and right:
            active = self._last_horizontal_direction
        elif left:
            active = "left"
        elif right:
            active = "right"
        else:
            active = None

        for direction in ("left", "right"):
            if direction != active:
                self._timers[direction] = 0.0

        if active != self._repeating:
            self._repeating = active
            if active is not None and self._timers[active] <= 0:
                self._timers[active] = DAS_DELAY

        if active is not None:
            step = -1 if active == "left" else 1
            self._timers[active] -= delta_time
            while self._timers[active] <= 0:
                game.move(step)
                self._timers[active] += ARR_INTERVAL

        if any(pressed[key] for key in KEYS_SOFT_DROP):
            self._timers["down"] -= delta_time
            while self._timers["down"] <= 0:
                game.soft_drop()
                self._timers["down"] += SOFT_DROP_INTERVAL
        else:
            self._timers["down"] = 0.0
