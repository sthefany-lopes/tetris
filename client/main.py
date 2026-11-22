"""
Ponto de entrada do jogo.
"""

import argparse
import logging
import sys

import pygame

from shared.logging_config import LOG_LEVELS, setup_logging
from shared.protocol import DEFAULT_HOST, DEFAULT_PORT
from src.network.server_address import set_server_address
from src.settings import ICON_PATH, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE
from src.ui.screens.main_menu import show_main_menu

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """
    Lê os argumentos de linha de comando.
    """
    parser = argparse.ArgumentParser(description="Tetris Client")
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help="server address",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help="server port",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=LOG_LEVELS,
        help="logging level",
    )
    return parser.parse_args()


def main() -> None:
    """
    Inicializa o jogo e exibe o menu principal.
    """
    args = parse_args()
    setup_logging(args.log_level)
    set_server_address(args.host, args.port)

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
