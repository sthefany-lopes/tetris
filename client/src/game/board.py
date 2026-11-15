"""
Gerencia o tabuleiro de um jogador, incluindo colisões, fixação de peças, remoção de
linhas completas e inserção de linhas de lixo.
"""

from src.game.pieces import Shape
from shared.constants import BOARD_COLUMNS, BOARD_ROWS, PIECE_TYPES

EMPTY_CELL = 0
GARBAGE_CELL = len(PIECE_TYPES) + 1


class Board:
    """
    Grade retangular composta por células, organizada em linhas e colunas.
    """

    def __init__(self) -> None:
        """
        Cria um tabuleiro vazio.
        """
        self.grid = [self._empty_row() for _ in range(BOARD_ROWS)]

    @staticmethod
    def _empty_row() -> list[int]:
        """
        Retorna uma linha vazia.
        """
        return [EMPTY_CELL] * BOARD_COLUMNS

    def is_valid(self, shape: Shape, row: int, column: int) -> bool:
        """
        Verifica se a peça pode ocupar a posição informada.

        Posições acima do topo do tabuleiro (linhas negativas) são permitidas,
        pois a peça pode girar parcialmente fora da área visível.
        """
        for shape_row, shape_column in shape:
            board_row = row + shape_row
            board_column = column + shape_column

            if not 0 <= board_column < BOARD_COLUMNS or board_row >= BOARD_ROWS:
                return False
            if board_row >= 0 and self.grid[board_row][board_column] != EMPTY_CELL:
                return False

        return True

    def lock(self, shape: Shape, row: int, column: int, value: int) -> bool:
        """
        Fixa a peça no tabuleiro.

        Retorna `False` se alguma posição ficou acima do topo.
        """
        fits = True

        for shape_row, shape_column in shape:
            board_row = row + shape_row

            if board_row < 0:
                fits = False
                continue

            self.grid[board_row][column + shape_column] = value

        return fits

    def clear_lines(self) -> int:
        """
        Remove as linhas completas e retorna quantas foram removidas.
        """
        remaining = [row for row in self.grid if EMPTY_CELL in row]
        cleared = BOARD_ROWS - len(remaining)

        if cleared:
            self.grid = [self._empty_row() for _ in range(cleared)] + remaining

        return cleared

    def add_garbage(self, rows: list[list[int]]) -> bool:
        """
        Insere linhas de lixo na base, empurrando o resto para cima.

        Retorna `False` se algum bloco foi empurrado para fora do topo.
        """
        count = min(len(rows), BOARD_ROWS)
        overflow = any(cell != EMPTY_CELL for row in self.grid[:count] for cell in row)

        self.grid = (self.grid[count:] + [list(row) for row in rows])[-BOARD_ROWS:]

        return not overflow

    def snapshot(self) -> list[list[int]]:
        """
        Retorna uma cópia da grade.
        """
        return [row[:] for row in self.grid]
