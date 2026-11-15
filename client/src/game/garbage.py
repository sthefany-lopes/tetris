"""
Gerenciamento das linhas de lixo.
"""

from shared.constants import ATTACK_TABLE, BOARD_COLUMNS
from src.game.board import EMPTY_CELL, GARBAGE_CELL
from src.game.randomizer import garbage_holes


def garbage_for_clear(lines_cleared: int) -> int:
    """
    Retorna quantas linhas de lixo uma limpeza de linhas gera.
    """
    return ATTACK_TABLE.get(lines_cleared, 0)


def make_garbage_rows(lines: int, hole_seed: int) -> list[list[int]]:
    """
    Monta as linhas de lixo a serem adicionadas ao tabuleiro.

    Cada linha é totalmente preenchida com células de lixo, exceto por
    um único buraco.
    """
    return [
        [
            EMPTY_CELL if column == hole else GARBAGE_CELL
            for column in range(BOARD_COLUMNS)
        ]
        for hole in garbage_holes(lines, hole_seed)
    ]
