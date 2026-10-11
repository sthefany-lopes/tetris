"""
Componente de texto com alternância de estado.
"""

from typing import Callable

import pygame


class TextToggle:
    """
    Texto clicável que alterna entre dois estados (ligado e desligado).
    """

    def __init__(
        self,
        font: pygame.font.Font,
        label_on: str,
        label_off: str,
        color_on: tuple[int, int, int],
        color_off: tuple[int, int, int],
        topright: tuple[int, int],
        callback: Callable[[bool], None] | None = None,
        initial_state: bool = True,
    ) -> None:
        """
        Inicializa o texto de alterância.
        """
        self.font = font
        self.label_on = label_on
        self.label_off = label_off
        self.color_on = color_on
        self.color_off = color_off
        self.topright = topright
        self.callback = callback

        self.enabled = initial_state
        self.rect = pygame.Rect(0, 0, 0, 0)

    def toggle(self) -> None:
        """
        Alterna o estado e notifica o callback.
        """
        self.enabled = not self.enabled
        if self.callback:
            self.callback(self.enabled)

    def handle_event(self, event: pygame.event.Event) -> None:
        """
        Processa cliques do mouse sobre o texto de alterância.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.toggle()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            self.toggle()

    def draw(self, surface: pygame.Surface) -> None:
        """
        Renderiza o texto de alterância na superfície informada.
        """
        label = self.label_on if self.enabled else self.label_off
        color = self.color_on if self.enabled else self.color_off

        text_surface = self.font.render(label, True, color)
        text_rect = text_surface.get_rect(topright=self.topright)

        self.rect = text_rect
        surface.blit(text_surface, text_rect)
