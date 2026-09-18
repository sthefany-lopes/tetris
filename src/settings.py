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
COLOR_BACKGROUND = (13, 13, 22)
COLOR_PANEL = (30, 30, 46)

COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (148, 155, 172)
COLOR_GRAY_DARK = (110, 116, 132)
COLOR_ACCENT_BLUE = (129, 140, 248)


# Cores dos tetrominos
COLOR_PIECE_CYAN = (0, 255, 255)
COLOR_PIECE_PURPLE = (128, 0, 255)
COLOR_PIECE_PINK = (255, 0, 128)
COLOR_PIECE_YELLOW = (255, 215, 0)


# Botões
COLOR_BUTTON_IDLE = (35, 35, 54)
COLOR_BUTTON_HOVER = (50, 50, 72)
COLOR_BUTTON_BORDER_HIGHLIGHT = (129, 140, 248)


# Versão do jogo
APP_VERSION = "v0.1.0"


# Textos do menu principal
GAME_TITLE = "TETRIS"
GAME_SUBTITLE = "BATTLE ARENA"
GAME_TAGLINE = "Two players • One battle"

MENU_LABEL_PLAY_ONLINE = "PLAY ONLINE"
MENU_LABEL_TRAINING = "TRAINING"
MENU_LABEL_HOW_TO_PLAY = "HOW TO PLAY"
MENU_LABEL_EXIT = "EXIT"

MENU_LABEL_MUSIC_ON = "Music: ON"
MENU_LABEL_MUSIC_OFF = "Music: OFF"

FOOTER_LEFT_TEXT = "Multiplayer"
