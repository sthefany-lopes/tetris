"""
Traduz as mensagens do servidor em eventos tipados.
"""

import logging
import queue
from dataclasses import dataclass

from shared.protocol import (
    MESSAGE_DISCONNECTED,
    MESSAGE_ERROR,
    MESSAGE_GAME_END,
    MESSAGE_GARBAGE,
    MESSAGE_OPPONENT_LEFT,
    MESSAGE_START,
    MESSAGE_STATE,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GameStarted:
    """
    Início da partida informado pelo servidor.
    """

    seed: int
    player_id: int


@dataclass(frozen=True)
class OpponentState:
    """
    Último estado conhecido do tabuleiro do adversário.
    """

    board: list[list[int]]
    score: int
    next_piece: str


@dataclass(frozen=True)
class GarbageReceived:
    """
    Linhas de lixo enviadas pelo adversário.
    """

    lines: int
    hole_seed: int


@dataclass(frozen=True)
class GameEnded:
    """
    Fim da partida informado pelo servidor.
    """

    winner: int


@dataclass(frozen=True)
class OpponentLeft:
    """
    O adversário saiu da partida.
    """


@dataclass(frozen=True)
class Disconnected:
    """
    A conexão com o servidor foi perdida.
    """


@dataclass(frozen=True)
class ServerError:
    """
    Erro informado pelo servidor.
    """

    reason: str | None


NetworkEvent = (
    GameStarted
    | OpponentState
    | GarbageReceived
    | GameEnded
    | OpponentLeft
    | Disconnected
    | ServerError
)


def _is_int(value: object) -> bool:
    """
    Indica se o valor é um inteiro, excluindo booleanos.
    """
    return isinstance(value, int) and not isinstance(value, bool)


def _parse_start(message: dict) -> GameStarted | None:
    """
    Converte uma mensagem de início, validando os campos obrigatórios.
    """
    seed = message.get("seed")
    player_id = message.get("player_id")

    if not _is_int(seed) or not _is_int(player_id):
        return None

    return GameStarted(seed, player_id)


def _parse_state(message: dict) -> OpponentState | None:
    """
    Converte uma mensagem de estado, validando os campos obrigatórios.
    """
    board = message.get("board")
    score = message.get("score")

    if not isinstance(board, list) or not _is_int(score):
        return None

    return OpponentState(board, score, message.get("next"))


def _parse_garbage(message: dict) -> GarbageReceived | None:
    """
    Converte uma mensagem de lixo, validando os campos obrigatórios.
    """
    lines = message.get("lines")
    hole_seed = message.get("hole_seed")

    if not _is_int(lines) or not _is_int(hole_seed):
        return None

    return GarbageReceived(lines, hole_seed)


def _parse_game_end(message: dict) -> GameEnded:
    """
    Converte uma mensagem de fim de partida.
    """
    winner = message.get("winner")
    return GameEnded(winner if _is_int(winner) else None)


def parse_message(message: dict) -> NetworkEvent | None:
    """
    Converte uma mensagem do servidor em um evento.

    Retorna `None` se o tipo for desconhecido ou a mensagem for inválida.
    """
    kind = message.get("type")

    if kind == MESSAGE_START:
        event = _parse_start(message)
    elif kind == MESSAGE_STATE:
        event = _parse_state(message)
    elif kind == MESSAGE_GARBAGE:
        event = _parse_garbage(message)
    elif kind == MESSAGE_GAME_END:
        event = _parse_game_end(message)
    elif kind == MESSAGE_OPPONENT_LEFT:
        event = OpponentLeft()
    elif kind == MESSAGE_DISCONNECTED:
        event = Disconnected()
    elif kind == MESSAGE_ERROR:
        event = ServerError(message.get("reason"))
    else:
        logger.debug("Mensagem desconhecida ignorada: %r.", kind)
        return None

    if event is None:
        logger.warning("Mensagem inválida ignorada: %r.", kind)

    return event


def drain_events(inbox: queue.Queue) -> list[NetworkEvent]:
    """
    Consome todas as mensagens pendentes da fila e devolve os eventos válidos.
    """
    events = []

    while True:
        try:
            message = inbox.get_nowait()
        except queue.Empty:
            break

        event = parse_message(message)
        if event is not None:
            events.append(event)

    return events
