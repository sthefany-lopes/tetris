"""
Definição das peças do jogo e de suas rotações.
"""

from shared.protocol import PIECE_TYPES

Cell = tuple[int, int]
Cells = tuple[Cell, ...]


_BASE_SHAPES = {
    "I": (4, ((1, 0), (1, 1), (1, 2), (1, 3))),
    "O": (2, ((0, 0), (0, 1), (1, 0), (1, 1))),
    "T": (3, ((0, 1), (1, 0), (1, 1), (1, 2))),
    "S": (3, ((0, 1), (0, 2), (1, 0), (1, 1))),
    "Z": (3, ((0, 0), (0, 1), (1, 1), (1, 2))),
    "J": (3, ((0, 0), (1, 0), (1, 1), (1, 2))),
    "L": (3, ((0, 2), (1, 0), (1, 1), (1, 2))),
}
PIECE_SIZES = {piece_type: size for piece_type, (size, _) in _BASE_SHAPES.items()}


# Deslocamentos tentados ao rotacionar uma peça
ROTATION_KICKS = (
    (0, 0),
    (0, -1),
    (0, 1),
    (0, -2),
    (0, 2),
    (-1, 0),
)


def _rotate_clockwise(cells: Cells, size: int) -> Cells:
    """
    Gira as células 90 graus no sentido horário dentro da matriz quadrada.
    """
    return tuple((column, size - 1 - row) for row, column in cells)


def _build_rotations() -> dict[str, list[Cells]]:
    """
    Calcula as quatro rotações de cada peça.
    """
    rotations = {}

    for piece_type, (size, cells) in _BASE_SHAPES.items():
        states = [cells]
        for _ in range(3):
            states.append(_rotate_clockwise(states[-1], size))
        rotations[piece_type] = states

    return rotations


PIECE_ROTATIONS = _build_rotations()


def piece_value(piece_type: str) -> int:
    """
    Retorna o valor inteiro que representa a peça no tabuleiro.
    """
    return PIECE_TYPES.index(piece_type) + 1


def spawn_row(piece_type: str) -> int:
    """
    Retorna a linha inicial da peça, de modo que sua célula mais alta apareça na
    primeira linha do tabuleiro.
    """
    return -min(row for row, _ in PIECE_ROTATIONS[piece_type][0])
