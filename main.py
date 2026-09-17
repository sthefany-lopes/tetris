"""
Ponto de entrada do jogo.
"""

import sys

import pygame

from src.settings import ICON_PATH, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE
from src.ui.screens.main_menu import show_main_menu


def main() -> None:
    """
    Inicializa o jogo e exibe o menu principal.
    """
    pygame.init()

    icon = pygame.image.load(ICON_PATH)
    pygame.display.set_icon(icon)

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)

    show_main_menu(screen)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
