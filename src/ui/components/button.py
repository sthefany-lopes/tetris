"""
Componente de botão reutilizável.
"""

from typing import Callable

import pygame

from src.settings import (
    COLOR_BUTTON_IDLE,
    COLOR_BUTTON_HOVER,
    COLOR_BUTTON_BORDER_HIGHLIGHT,
    COLOR_WHITE,
)


class Button:
    """
    Botão retangular com cantos arredondados, hover, seleção
    e clique.
    """

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        font: pygame.font.Font,
        callback: Callable[[], None] | None = None,
        highlighted: bool = False,
    ) -> None:
        """
        Inicializa o botão e seus estados visuais.
        """
        self.rect = rect
        self.text = text
        self.font = font
        self.callback = callback
        self.highlighted = highlighted

        # Estado controlado pelo mouse
        self.hovered = False

        # Estado controlado pela navegação por teclado
        self.selected = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """
        Processa eventos de clique do mouse.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.callback:
                self.callback()

    def update_hover(self, mouse_pos: tuple[int, int]) -> None:
        """
        Atualiza o estado de hover com base na posição do mouse.
        """
        self.hovered = self.rect.collidepoint(mouse_pos)

    def activate(self) -> None:
        """
        Executa a ação associada ao botão, se houver.
        """
        if self.callback:
            self.callback()

    def draw(self, surface: pygame.Surface) -> None:
        """
        Desenha o botão na superfície informada.
        """
        is_active = self.hovered or self.selected

        bg_color = COLOR_BUTTON_HOVER if is_active else COLOR_BUTTON_IDLE

        pygame.draw.rect(
            surface,
            bg_color,
            self.rect,
            border_radius=10,
        )

        if self.highlighted or self.selected:
            pygame.draw.rect(
                surface,
                COLOR_BUTTON_BORDER_HIGHLIGHT,
                self.rect,
                width=2,
                border_radius=10,
            )

        text_surface = self.font.render(self.text, True, COLOR_WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
