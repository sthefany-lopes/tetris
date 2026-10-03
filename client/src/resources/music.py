"""
Funções para carregamento e reprodução da música de fundo do jogo.
"""

import logging

import pygame

from src.settings import BACKGROUND_MUSIC_PATH

logger = logging.getLogger(__name__)

music_loaded = False


def _load_music() -> bool:
    """
    Carrega o arquivo de música de fundo.
    """
    global music_loaded
    if music_loaded:
        return True

    if not BACKGROUND_MUSIC_PATH.exists():
        logger.warning(
            "Background music not found at '%s'. Skipping playback.",
            BACKGROUND_MUSIC_PATH,
        )
        return False

    pygame.mixer.music.load(str(BACKGROUND_MUSIC_PATH))
    music_loaded = True

    return True


def play_music(volume: float = 0.3, loop: bool = True) -> None:
    """
    Inicia a reprodução da música de fundo.
    """
    if not _load_music():
        return

    pygame.mixer.music.set_volume(volume)
    pygame.mixer.music.play(-1 if loop else 0)


def stop_music() -> None:
    """
    Para a música de fundo.
    """
    pygame.mixer.music.stop()


def pause_music() -> None:
    """
    Pausa a música de fundo.
    """
    pygame.mixer.music.pause()


def unpause_music() -> None:
    """
    Retoma a música de fundo pausada.
    """
    pygame.mixer.music.unpause()
