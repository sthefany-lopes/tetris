"""
Renderiza a tela da partida com tabuleiros, painéis e sobreposições.
"""

from typing import Sequence

import pygame

from shared.constants import BOARD_COLUMNS, BOARD_ROWS
from src.game.board import EMPTY_CELL, GARBAGE_CELL
from src.game.pieces import PIECE_ROTATIONS, piece_value
from src.game.player_game import PlayerGame
from src.network.message_handler import OpponentState
from src.resources.fonts import get_font
from src.settings import COLOR_ACCENT_BLUE, COLOR_GRAY, COLOR_WHITE

# Cores
COLOR_PANEL = (29, 33, 46)
COLOR_GRID = (42, 47, 62)
COLOR_BORDER = (65, 70, 92)
COLOR_GHOST = (110, 115, 135)
COLOR_DANGER = (240, 80, 80)

CELL_COLORS = {
    1: (0, 220, 235),
    2: (240, 220, 40),
    3: (170, 80, 230),
    4: (70, 210, 90),
    5: (235, 70, 70),
    6: (70, 110, 240),
    7: (240, 150, 50),
    GARBAGE_CELL: (120, 125, 140),
}
DEFAULT_CELL_COLOR = (200, 200, 200)


# Configuração do tabuleiro
EMPTY_GRID = [[EMPTY_CELL] * BOARD_COLUMNS for _ in range(BOARD_ROWS)]


# Dimensões e espaçamentos
BOARD_CELL = 22
OPPONENT_CELL = 8
PREVIEW_CELL = 17

SIDE_PANEL_WIDTH = 6 * BOARD_CELL
OPPONENT_INFO_WIDTH = 70

BOARD_TOP = 74

BOARD_SIDE_GAP = 24
SIDE_OPPONENT_GAP = 44
OPPONENT_INFO_GAP = 16


# Largura total ocupada pelos elementos
LAYOUT_WIDTH = (
    BOARD_COLUMNS * BOARD_CELL
    + BOARD_SIDE_GAP
    + SIDE_PANEL_WIDTH
    + SIDE_OPPONENT_GAP
    + BOARD_COLUMNS * OPPONENT_CELL
    + OPPONENT_INFO_GAP
    + OPPONENT_INFO_WIDTH
)


# Textos
GAME_BOARD_TITLE_LOCAL = "YOU"
GAME_BOARD_TITLE_OPPONENT = "OPPONENT"

GAME_PANEL_LABEL_SCORE = "SCORE"
GAME_PANEL_LABEL_LINES = "LINES"
GAME_PANEL_LABEL_LEVEL = "LEVEL"
GAME_PANEL_LABEL_NEXT = "NEXT"
GAME_PANEL_LABEL_INCOMING_GARBAGE = "INCOMING"


def _shade(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    """
    Clareia ou escurece uma cor.
    """
    return tuple(min(255, int(channel * factor)) for channel in color)


class GameRenderer:
    """
    Desenha o jogo local, o tabuleiro do adversário e os painéis de status.
    """

    def __init__(self, screen: pygame.Surface) -> None:
        """
        Carrega as fontes e calcula o layout conforme o tamanho da janela.
        """
        self.screen = screen

        self.font_board_title = get_font(14)
        self.font_panel_label = get_font(9)
        self.font_panel_value = get_font(11)

        self.font_opponent_board_title = get_font(8)
        self.font_opponent_panel_label = get_font(7)
        self.font_opponent_panel_value = get_font(8)

        self.font_overlay_title = get_font(26)
        self.font_overlay_text = get_font(10)
        self.font_countdown = get_font(60)

        self._build_layout()

    def _build_layout(self) -> None:
        """
        Calcula a posição de cada elemento, centralizando na tela.
        """
        width = self.screen.get_width()
        left = (width - LAYOUT_WIDTH) // 2

        self.board_rect = pygame.Rect(
            left,
            BOARD_TOP,
            BOARD_COLUMNS * BOARD_CELL,
            BOARD_ROWS * BOARD_CELL,
        )
        self.side_rect = pygame.Rect(
            self.board_rect.right + BOARD_SIDE_GAP,
            BOARD_TOP,
            SIDE_PANEL_WIDTH,
            BOARD_ROWS * BOARD_CELL,
        )

        self.opponent_rect = pygame.Rect(
            self.side_rect.right + SIDE_OPPONENT_GAP,
            BOARD_TOP,
            BOARD_COLUMNS * OPPONENT_CELL,
            BOARD_ROWS * OPPONENT_CELL,
        )
        self.opponent_info_rect = pygame.Rect(
            self.opponent_rect.right + OPPONENT_INFO_GAP,
            BOARD_TOP,
            OPPONENT_INFO_WIDTH,
            BOARD_ROWS * OPPONENT_CELL,
        )

    def draw_game(self, game: PlayerGame, opponent: OpponentState | None) -> None:
        """
        Desenha o jogo local e a visão do adversário.
        """
        self._draw_text(
            GAME_BOARD_TITLE_LOCAL,
            self.font_board_title,
            COLOR_ACCENT_BLUE,
            bottomleft=(self.board_rect.x, self.board_rect.y - 14),
        )
        self._draw_text(
            GAME_BOARD_TITLE_OPPONENT,
            self.font_opponent_board_title,
            COLOR_ACCENT_BLUE,
            bottomleft=(self.opponent_rect.x, self.opponent_rect.y - 14),
        )

        active = []
        ghost = []
        if game.current is not None:
            value = piece_value(game.current.piece_type)
            active = [
                (row, column, value) for row, column in game.current.absolute_cells()
            ]
            ghost = game.ghost_cells()

        self._draw_board(self.board_rect, BOARD_CELL, game.board.grid, ghost, active)
        self._draw_side_panel(game)
        self._draw_opponent(opponent)

    def draw_countdown(self, text: str) -> None:
        """
        Escurece a tela e desenha a contagem regressiva no centro.
        """
        self._draw_dim()
        self._draw_text(
            text,
            self.font_countdown,
            COLOR_WHITE,
            center=self.screen.get_rect().center,
        )

    def draw_overlay(
        self,
        title: str,
        lines: list[str],
        color: tuple[int, int, int],
    ) -> None:
        """
        Escurece a tela e exibe um título com linhas de texto abaixo.
        """
        self._draw_dim()

        center_x, center_y = self.screen.get_rect().center

        self._draw_text(
            title,
            self.font_overlay_title,
            color,
            center=(center_x, center_y - 30),
        )

        y = center_y + 20

        for line in lines:
            self._draw_text(
                line,
                self.font_overlay_text,
                COLOR_WHITE,
                center=(center_x, y),
            )
            y += 26

    def _draw_dim(self) -> None:
        """
        Escurece a tela inteira com uma camada translúcida.
        """
        shade = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 180))
        self.screen.blit(shade, (0, 0))

    def _draw_side_panel(self, game: PlayerGame) -> None:
        """
        Desenha pontuação, linhas, nível, próxima peça e lixo pendente.
        """
        x = self.side_rect.x
        y = self.side_rect.y

        stats = (
            (GAME_PANEL_LABEL_SCORE, str(game.score)),
            (GAME_PANEL_LABEL_LINES, str(game.lines)),
            (GAME_PANEL_LABEL_LEVEL, str(game.level + 1)),
        )
        for label, value in stats:
            self._draw_text(
                label,
                self.font_panel_label,
                COLOR_GRAY,
                topleft=(x, y),
            )
            self._draw_text(
                value,
                self.font_panel_value,
                COLOR_WHITE,
                topleft=(x, y + 16),
            )
            y += 52

        self._draw_text(
            GAME_PANEL_LABEL_NEXT,
            self.font_panel_label,
            COLOR_GRAY,
            topleft=(x, y),
        )
        box = pygame.Rect(x, y + 16, 4 * PREVIEW_CELL, 4 * PREVIEW_CELL)
        self._draw_preview(box, game.next_piece, PREVIEW_CELL)

        y = box.bottom + 18

        incoming = game.incoming_garbage
        self._draw_text(
            GAME_PANEL_LABEL_INCOMING_GARBAGE,
            self.font_panel_label,
            COLOR_GRAY,
            topleft=(x, y),
        )
        self._draw_text(
            str(incoming),
            self.font_panel_value,
            COLOR_DANGER if incoming else COLOR_WHITE,
            topleft=(x, y + 16),
        )

    def _draw_opponent(self, opponent: OpponentState | None) -> None:
        """
        Desenha o tabuleiro do adversário, a pontuação e a próxima peça.
        """
        if opponent is not None:
            grid = opponent.board
            score = opponent.score
            next_piece = opponent.next_piece
        else:
            grid = EMPTY_GRID
            score = 0
            next_piece = None

        self._draw_board(self.opponent_rect, OPPONENT_CELL, grid, compact=True)

        x = self.opponent_info_rect.x
        y = self.opponent_info_rect.y

        self._draw_text(
            GAME_PANEL_LABEL_SCORE,
            self.font_opponent_panel_label,
            COLOR_GRAY,
            topleft=(x, y),
        )
        self._draw_text(
            str(score),
            self.font_opponent_panel_value,
            COLOR_WHITE,
            topleft=(x, y + 12),
        )

        y += 40

        self._draw_text(
            GAME_PANEL_LABEL_NEXT,
            self.font_opponent_panel_label,
            COLOR_GRAY,
            topleft=(x, y),
        )
        box = pygame.Rect(x, y + 13, 4 * OPPONENT_CELL, 4 * OPPONENT_CELL)
        self._draw_preview(box, next_piece, OPPONENT_CELL, compact=True)

    def _draw_board(
        self,
        rect: pygame.Rect,
        cell: int,
        grid: list[list[int]],
        ghost: Sequence[tuple[int, int]] = (),
        active: Sequence[tuple[int, int, int]] = (),
        compact: bool = False,
    ) -> None:
        """
        Desenha um tabuleiro, com sombra da peça e peça ativa opcionais.
        """
        pygame.draw.rect(self.screen, COLOR_PANEL, rect)

        for column in range(1, BOARD_COLUMNS):
            x = rect.x + column * cell
            pygame.draw.line(
                self.screen,
                COLOR_GRID,
                (x, rect.top),
                (x, rect.bottom),
            )
        for row in range(1, BOARD_ROWS):
            y = rect.y + row * cell
            pygame.draw.line(
                self.screen,
                COLOR_GRID,
                (rect.left, y),
                (rect.right, y),
            )

        for row_index, row in enumerate(grid):
            for column_index, value in enumerate(row):
                if value != EMPTY_CELL:
                    self._draw_cell(
                        rect.x + column_index * cell,
                        rect.y + row_index * cell,
                        cell,
                        value,
                        compact,
                    )

        for row, column in ghost:
            if row >= 0:
                pygame.draw.rect(
                    self.screen,
                    COLOR_GHOST,
                    pygame.Rect(
                        rect.x + column * cell,
                        rect.y + row * cell,
                        cell,
                        cell,
                    ),
                    1,
                )
        for row, column, value in active:
            if row >= 0:
                self._draw_cell(
                    rect.x + column * cell,
                    rect.y + row * cell,
                    cell,
                    value,
                    compact,
                )

        if compact:
            pygame.draw.rect(self.screen, COLOR_BORDER, rect.inflate(2, 2), 1)
            pygame.draw.rect(
                self.screen,
                _shade(COLOR_BORDER, 0.6),
                rect.inflate(4, 4),
                1,
            )
        else:
            pygame.draw.rect(self.screen, COLOR_BORDER, rect.inflate(4, 4), 2)

    def _draw_cell(
        self,
        x: int,
        y: int,
        size: int,
        value: int,
        compact: bool = False,
    ) -> None:
        """
        Desenha uma célula preenchida.
        """
        color = CELL_COLORS.get(value, DEFAULT_CELL_COLOR)
        rect = pygame.Rect(x, y, size, size)

        border_factor = 0.75 if compact else 0.55

        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, _shade(color, border_factor), rect, 1)

        if not compact:
            light = _shade(color, 1.35)
            pygame.draw.line(
                self.screen,
                light,
                (x + 1, y + 1),
                (x + size - 3, y + 1),
            )
            pygame.draw.line(
                self.screen,
                light,
                (x + 1, y + 1),
                (x + 1, y + size - 3),
            )

    def _draw_preview(
        self,
        box: pygame.Rect,
        piece_type: str | None,
        cell: int,
        compact: bool = False,
    ) -> None:
        """
        Desenha uma peça centralizada em uma caixa de pré-visualização.
        """
        pygame.draw.rect(self.screen, COLOR_PANEL, box)

        if compact:
            pygame.draw.rect(self.screen, COLOR_BORDER, box.inflate(2, 2), 1)
            pygame.draw.rect(
                self.screen,
                _shade(COLOR_BORDER, 0.6),
                box.inflate(4, 4),
                1,
            )
        else:
            pygame.draw.rect(self.screen, COLOR_BORDER, box.inflate(4, 4), 2)

        if piece_type not in PIECE_ROTATIONS:
            return

        cells = PIECE_ROTATIONS[piece_type][0]

        min_row = min(row for row, _ in cells)
        max_row = max(row for row, _ in cells)
        min_column = min(column for _, column in cells)
        max_column = max(column for _, column in cells)

        origin_x = box.centerx - (max_column - min_column + 1) * cell // 2
        origin_y = box.centery - (max_row - min_row + 1) * cell // 2

        for row, column in cells:
            self._draw_cell(
                origin_x + (column - min_column) * cell,
                origin_y + (row - min_row) * cell,
                cell,
                piece_value(piece_type),
                compact,
            )

    def _draw_text(
        self,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        **anchor: int | tuple[int, int],
    ) -> pygame.Rect:
        """
        Renderiza um texto ancorado conforme os argumentos.
        """
        surface = font.render(text, True, color)
        rect = surface.get_rect(**anchor)
        self.screen.blit(surface, rect)
        return rect
