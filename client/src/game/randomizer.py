"""
Geração determinística de elementos aleatórios do jogo.
"""

import random
from collections.abc import Iterator

from shared.constants import BOARD_COLUMNS
from shared.protocol import PIECE_TYPES


def piece_sequence(seed: int) -> Iterator[str]:
    """
    Gerador infinito de peças.

    Para a mesma semente, produz sempre a mesma sequência.
    """
    rng = random.Random(seed)
    while True:
        bag = PIECE_TYPES[:]
        rng.shuffle(bag)
        yield from bag


def garbage_holes(lines: int, seed: int) -> list[int]:
    """
    Sorteia a coluna do buraco de cada linha de lixo.

    A mesma semente produz sempre os mesmos buracos.
    """
    rng = random.Random(seed)
    return [rng.randrange(BOARD_COLUMNS) for _ in range(lines)]
