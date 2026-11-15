"""
Estado e regras do jogo de um único jogador.
"""

from dataclasses import dataclass

from shared.constants import (
    BOARD_COLUMNS,
    BOARD_ROWS,
)
from src.game.board import Board
from src.game.garbage import (
    garbage_for_clear,
    make_garbage_rows,
)
from src.game.pieces import (
    PIECE_ROTATIONS,
    PIECE_SIZES,
    Position,
    Shape,
    piece_value,
    spawn_row,
)
from src.game.randomizer import piece_sequence

# Gravidade e progressão de nível
BASE_FALL_INTERVAL = 0.8
MIN_FALL_INTERVAL = 0.08
FALL_INTERVAL_STEP = 0.07
LINES_PER_LEVEL = 10


# Travamento da peça
LOCK_DELAY = 0.5
MAX_LOCK_RESETS = 15


# Pontuação
LINE_SCORES = {
    1: 100,
    2: 300,
    3: 500,
    4: 800,
}
SOFT_DROP_POINTS = 1
HARD_DROP_POINTS = 2


# Deslocamentos tentados ao rotacionar uma peça
ROTATION_KICKS = (
    (0, 0),
    (-1, 0),
    (1, 0),
    (-2, 0),
    (2, 0),
    (0, -1),
)


@dataclass
class ActivePiece:
    """
    Representa uma peça em queda.
    """

    piece_type: str
    rotation: int
    row: int
    column: int

    @property
    def shape(self) -> Shape:
        """
        Forma da peça na rotação atual.
        """
        return PIECE_ROTATIONS[self.piece_type][self.rotation]

    def absolute_cells(self) -> list[Position]:
        """
        Células da peça em coordenadas do tabuleiro.
        """
        return [(self.row + row, self.column + column) for row, column in self.shape]


class PlayerGame:
    """
    Controla a peça atual, a gravidade, a pontuação e o lixo recebido.
    """

    def __init__(self, seed: int) -> None:
        """
        Inicia um jogo novo com a semente da partida.
        """
        self.board = Board()
        self.score = 0
        self.lines = 0
        self.game_over = False
        self.dirty = True
        self.current: ActivePiece | None = None

        self._sequence = piece_sequence(seed)
        self.next_piece: str = next(self._sequence)

        self._pending_garbage: list[list[list[int]]] = []
        self._pending_attack = 0
        self._fall_timer = 0.0
        self._lock_timer = 0.0
        self._lock_resets = 0

        self._spawn_piece()

    @property
    def level(self) -> int:
        """
        Nível atual, baseado nas linhas limpas.
        """
        return self.lines // LINES_PER_LEVEL

    @property
    def fall_interval(self) -> float:
        """
        Tempo, em segundos, entre quedas automáticas.
        """
        return max(
            MIN_FALL_INTERVAL,
            BASE_FALL_INTERVAL - self.level * FALL_INTERVAL_STEP,
        )

    @property
    def incoming_garbage(self) -> int:
        """
        Quantidade de linhas de lixo aguardando a próxima peça travar.
        """
        return sum(len(batch) for batch in self._pending_garbage)

    def receive_garbage(self, lines: int, hole_seed: int) -> None:
        """
        Enfileira linhas de lixo recebidas do adversário.

        Elas entram no tabuleiro quando a peça atual travar.
        """
        lines = max(0, min(lines, BOARD_ROWS))
        if lines and not self.game_over:
            self._pending_garbage.append(
                make_garbage_rows(lines, hole_seed),
            )
            self.dirty = True

    def pop_attack(self) -> int:
        """
        Retorna e zera as linhas de lixo geradas para enviar ao adversário.
        """
        attack = self._pending_attack
        self._pending_attack = 0
        return attack

    def snapshot(self) -> list[list[int]]:
        """
        Retorna o tabuleiro com a peça atual desenhada, pronto para envio.
        """
        grid = self.board.snapshot()

        if self.current is not None:
            value = piece_value(self.current.piece_type)
            for row, column in self.current.absolute_cells():
                if 0 <= row < BOARD_ROWS and 0 <= column < BOARD_COLUMNS:
                    grid[row][column] = value

        return grid

    def ghost_cells(self) -> list[Position]:
        """
        Retorna a posição onde a peça atual pousaria.
        """
        piece = self.current
        if piece is None:
            return []

        landing_row = piece.row
        while self.board.is_valid(piece.shape, landing_row + 1, piece.column):
            landing_row += 1

        return [
            (landing_row + row_offset, piece.column + column_offset)
            for row_offset, column_offset in piece.shape
        ]

    def move(self, direction: int) -> bool:
        """
        Move a peça uma coluna para o lado.
        """
        moved = self._try_move(direction, 0)
        if moved:
            self._register_adjustment()
        return moved

    def rotate(self, direction: int) -> bool:
        """
        Gira a peça, tentando deslocamentos laterais quando a rotação direta é bloqueada.
        """
        piece = self.current
        if piece is None or self.game_over:
            return False

        new_rotation = (piece.rotation + direction) % 4
        shape = PIECE_ROTATIONS[piece.piece_type][new_rotation]

        for kick_column, kick_row in ROTATION_KICKS:
            row = piece.row + kick_row
            column = piece.column + kick_column

            if self.board.is_valid(shape, row, column):
                piece.rotation = new_rotation
                piece.row = row
                piece.column = column
                self.dirty = True
                self._register_adjustment()
                return True

        return False

    def soft_drop(self) -> bool:
        """
        Desce a peça uma linha, somando pontos.
        """
        if self._try_move(0, 1):
            self.score += SOFT_DROP_POINTS
            self._fall_timer = 0.0
            self._lock_resets = 0
            return True

        return False

    def hard_drop(self) -> None:
        """
        Derruba a peça até o fundo e a trava imediatamente.
        """
        if self.current is None or self.game_over:
            return

        distance = 0
        while self._try_move(0, 1):
            distance += 1

        self.score += HARD_DROP_POINTS * distance
        self._lock_piece()

    def update(self, delta_time: float) -> None:
        """
        Avança a gravidade e o tempo de travamento.
        """
        if self.game_over or self.current is None:
            return

        if self._is_grounded():
            self._fall_timer = 0.0
            self._lock_timer += delta_time
            if self._lock_timer >= LOCK_DELAY:
                self._lock_piece()

            return

        self._lock_timer = 0.0
        self._fall_timer += delta_time
        interval = self.fall_interval

        while self._fall_timer >= interval:
            self._fall_timer -= interval
            if not self._try_move(0, 1):
                break

            self._lock_resets = 0

    def _is_grounded(self) -> bool:
        """
        Indica se a peça está apoiada e não pode descer mais.
        """
        piece = self.current
        return piece is not None and not self.board.is_valid(
            piece.shape,
            piece.row + 1,
            piece.column,
        )

    def _try_move(self, delta_column: int, delta_row: int) -> bool:
        """
        Move a peça se a nova posição for válida.
        """
        piece = self.current
        if piece is None or self.game_over:
            return False

        row = piece.row + delta_row
        column = piece.column + delta_column
        if not self.board.is_valid(piece.shape, row, column):
            return False

        piece.row = row
        piece.column = column
        self.dirty = True

        return True

    def _register_adjustment(self) -> None:
        """
        Reinicia o tempo de travamento quando a peça apoiada é ajustada.
        """
        if self._is_grounded() and self._lock_resets < MAX_LOCK_RESETS:
            self._lock_timer = 0.0
            self._lock_resets += 1

    def _spawn_piece(self) -> None:
        """
        Gera a próxima peça no topo do tabuleiro.

        Se ela não couber, o jogador perde.
        """
        piece_type = self.next_piece
        self.next_piece = next(self._sequence)

        piece = ActivePiece(
            piece_type,
            0,
            spawn_row(piece_type),
            (BOARD_COLUMNS - PIECE_SIZES[piece_type]) // 2,
        )

        self._fall_timer = 0.0
        self._lock_timer = 0.0
        self._lock_resets = 0
        self.dirty = True

        if self.board.is_valid(piece.shape, piece.row, piece.column):
            self.current = piece
        else:
            self.current = None
            self.game_over = True

    def _lock_piece(self) -> None:
        """
        Trava a peça, limpa linhas, gera ataque, aplica lixo pendente e gera a próxima
        peça no topo do tabuleiro.
        """
        piece = self.current
        if piece is None:
            return

        self.current = None
        self.dirty = True

        fits = self.board.lock(
            piece.shape,
            piece.row,
            piece.column,
            piece_value(piece.piece_type),
        )
        if not fits:
            self.game_over = True
            return

        cleared = self.board.clear_lines()
        if cleared:
            self.score += LINE_SCORES.get(cleared, 0) * (self.level + 1)
            self.lines += cleared
            self._pending_attack += garbage_for_clear(cleared)

        if not self._apply_pending_garbage():
            self.game_over = True
            return

        self._spawn_piece()

    def _apply_pending_garbage(self) -> bool:
        """
        Insere todo o lixo pendente na base do tabuleiro.

        Retorna `False` se o lixo empurrou blocos para fora do topo.
        """
        if not self._pending_garbage:
            return True

        rows = [row for batch in self._pending_garbage for row in batch]
        self._pending_garbage.clear()

        return self.board.add_garbage(rows)
