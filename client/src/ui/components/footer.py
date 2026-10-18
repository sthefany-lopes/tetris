"""
Componente de rodapé.
"""

import pygame

from src.settings import (
    APP_VERSION,
    COLOR_GRAY,
    GAME_MODE_LABEL,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


def draw_footer(surface: pygame.Surface, font: pygame.font.Font) -> None:
    """
    Renderiza as informações exibidas no rodapé da tela.
    """
    footer_y = WINDOW_HEIGHT - 20

    left_surface = font.render(
        GAME_MODE_LABEL,
        True,
        COLOR_GRAY,
    )
    left_rect = left_surface.get_rect(
        bottomleft=(24, footer_y),
    )
    surface.blit(left_surface, left_rect)

    right_surface = font.render(
        APP_VERSION,
        True,
        COLOR_GRAY,
    )
    right_rect = right_surface.get_rect(
        bottomright=(WINDOW_WIDTH - 24, footer_y),
    )
    surface.blit(right_surface, right_rect)
