"""
Configurações globais do jogo.
"""

from pathlib import Path

# Caminhos do projeto
BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"


# Fontes
FONT_PATH = FONTS_DIR / "PressStart2P.ttf"
FONT_NAME_FALLBACK = "arial"


# Ícone
ICON_PATH = IMAGES_DIR / "icon.png"


# Música de fundo
BACKGROUND_MUSIC_PATH = SOUNDS_DIR / "background.mp3"


# Janela
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 576
WINDOW_TITLE = "Tetris"
FPS = 60


# Paleta de cores
COLOR_BACKGROUND = (18, 18, 31)

COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (148, 155, 172)
COLOR_ACCENT_BLUE = (129, 140, 248)


# Versão do jogo
APP_VERSION = "v0.1.0"


# Rótulo exibido no rodapé das telas
GAME_MODE_LABEL = "Multiplayer"
