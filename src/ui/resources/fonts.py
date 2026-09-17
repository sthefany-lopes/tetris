"""
Funções para carregamento e cache da fonte utilizada pelo jogo.
"""

from functools import lru_cache
import logging

import pygame

from src.settings import FONT_PATH, FONT_NAME_FALLBACK

logger = logging.getLogger(__name__)

_warned_missing_font = False


@lru_cache(maxsize=None)
def get_font(size: int) -> pygame.font.Font:
    """
    Retorna a fonte do jogo no tamanho pedido.

    O resultado é cacheado por tamanho.
    """
    if FONT_PATH.exists():
        return pygame.font.Font(str(FONT_PATH), size)

    global _warned_missing_font
    if not _warned_missing_font:
        logger.warning(
            "Font not found at '%s'. Falling back to the system font.",
            FONT_PATH,
        )
        _warned_missing_font = True

    return pygame.font.SysFont(
        FONT_NAME_FALLBACK,
        size,
        bold=True,
    )
