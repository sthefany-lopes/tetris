"""
Definições compartilhadas entre cliente e servidor: constantes, tipos de mensagem, regras
do jogo e funções auxiliares do protocolo.
"""

import json
import random
from collections.abc import Iterator

# Rede
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 10000
ENCODING = "utf-8"
DELIMITER = b"\n"


# Tabuleiro
BOARD_COLUMNS = 10
BOARD_ROWS = 20

EMPTY_CELL = 0
GARBAGE_CELL = 8


# Peças
PIECE_TYPES = ["I", "O", "T", "S", "Z", "J", "L"]


# Tipos de mensagem (cliente para o servidor)
MESSAGE_ATTACK = "attack"
MESSAGE_STATE = "state"
MESSAGE_GAME_OVER = "game_over"

# Tipos de mensagem (servidor para o cliente)
MESSAGE_WAITING = "waiting"
MESSAGE_START = "start"
MESSAGE_GARBAGE = "garbage"
MESSAGE_GAME_END = "game_end"
MESSAGE_OPPONENT_LEFT = "opponent_left"
MESSAGE_ERROR = "error"


# Local (evento interno do cliente)
MESSAGE_DISCONNECTED = "disconnected"


# Regras do jogo
ATTACK_TABLE = {2: 1, 3: 2, 4: 4}


def garbage_for_clear(lines_cleared: int) -> int:
    """
    Retorna quantas linhas de lixo uma limpeza de linhas gera.
    """
    return ATTACK_TABLE.get(lines_cleared, 0)


def piece_sequence(seed: int) -> Iterator[str]:
    """
    Gerador infinito de peças.

    Para a mesma semente, produz sempre a mesma sequência, garantindo peças iguais
    para os dois jogadores.
    """
    rng = random.Random(seed)
    while True:
        bag = PIECE_TYPES[:]
        rng.shuffle(bag)
        yield from bag


def make_garbage_rows(lines: int, hole_seed: int) -> list[list[int]]:
    """
    Gera linhas de lixo, cada uma com um buraco em coluna aleatória.

    A mesma semente produz sempre os mesmos buracos.
    """
    rng = random.Random(hole_seed)
    rows = []
    for _ in range(lines):
        hole = rng.randrange(BOARD_COLUMNS)
        rows.append(
            [
                EMPTY_CELL if column == hole else GARBAGE_CELL
                for column in range(BOARD_COLUMNS)
            ]
        )
    return rows


def make_attack(lines: int) -> dict:
    """
    Cria a mensagem enviada pelo cliente ao servidor informando quantas linhas de
    lixo devem ser enviadas ao adversário.
    """
    return {"type": MESSAGE_ATTACK, "lines": lines}


def make_state(board: list[list[int]], score: int, next_piece: str) -> dict:
    """
    Cria a mensagem enviada pelo cliente com o estado atual do seu jogo (tabuleiro,
    pontuação e próxima peça), para que o servidor o repasse ao adversário.
    """
    return {
        "type": MESSAGE_STATE,
        "board": board,
        "score": score,
        "next": next_piece,
    }


def make_game_over() -> dict:
    """
    Cria a mensagem enviada pelo cliente ao servidor indicando que o jogador
    perdeu a partida.
    """
    return {"type": MESSAGE_GAME_OVER}


def make_waiting() -> dict:
    """
    Cria a mensagem enviada pelo servidor indicando que o jogador está na fila,
    aguardando um adversário.
    """
    return {"type": MESSAGE_WAITING}


def make_start(seed: int, player_id: int) -> dict:
    """
    Cria a mensagem enviada pelo servidor para iniciar a partida, com a semente da
    sequência de peças e o identificador do jogador.
    """
    return {"type": MESSAGE_START, "seed": seed, "player_id": player_id}


def make_garbage(lines: int, hole_seed: int) -> dict:
    """
    Cria a mensagem enviada pelo servidor ao jogador atacado, com a quantidade de
    linhas de lixo e a semente usada para sortear a posição dos buracos.
    """
    return {"type": MESSAGE_GARBAGE, "lines": lines, "hole_seed": hole_seed}


def make_game_end(winner: int) -> dict:
    """
    Cria a mensagem enviada pelo servidor aos dois jogadores encerrando a partida,
    com o identificador do vencedor.
    """
    return {"type": MESSAGE_GAME_END, "winner": winner}


def make_opponent_left() -> dict:
    """
    Cria a mensagem enviada pelo servidor informando que o adversário se
    desconectou durante a partida.
    """
    return {"type": MESSAGE_OPPONENT_LEFT}


def make_error(reason: str) -> dict:
    """
    Cria a mensagem enviada pelo servidor informando um erro.
    """
    return {"type": MESSAGE_ERROR, "reason": reason}


def encode(message: dict) -> bytes:
    """
    Serializa uma mensagem para envio pela rede.

    A mensagem é convertida em JSON compacto, codificada em UTF-8 e terminada com o
    delimitador de linha, que marca o fim da mensagem no fluxo TCP.
    """
    return (
        json.dumps(
            message,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode(ENCODING)
        + DELIMITER
    )


def decode(line: bytes) -> dict | None:
    """
    Desserializa uma linha recebida da rede.

    Retorna a mensagem como dicionário, ou `None` se a linha não for um JSON válido,
    não for um objeto ou não possuir o campo `type`.
    """
    try:
        message = json.loads(line)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None

    if not isinstance(message, dict) or "type" not in message:
        return None

    return message
