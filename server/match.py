"""
Lógica de uma partida entre dois jogadores.
"""

import asyncio
import logging
import random

from shared.constants import (
    ATTACK_TABLE,
    BOARD_COLUMNS,
    BOARD_ROWS,
    PIECE_TYPES,
)
from shared.protocol import (
    MESSAGE_ATTACK,
    MESSAGE_GAME_OVER,
    MESSAGE_STATE,
    make_error,
    make_game_end,
    make_garbage,
    make_opponent_left,
    make_start,
    make_state,
)
from server.player import Player

logger = logging.getLogger(__name__)

MAX_ATTACK_LINES = max(ATTACK_TABLE.values())


class Match:
    """
    Controla uma partida, gerenciando o início, o repasse de mensagens, os ataques e
    o fim de jogo.
    """

    def __init__(self, first_player: Player, second_player: Player) -> None:
        """
        Cria a partida e associa os jogadores a ela.
        """
        self.players = (first_player, second_player)
        self.seed = random.getrandbits(32)
        self.finished = False

        for player_id, player in enumerate(self.players):
            player.player_id = player_id
            player.match = self

    def _opponent_of(self, player: Player) -> Player:
        """
        Retorna o adversário do jogador informado.
        """
        return self.players[1 - player.player_id]

    async def start(self) -> None:
        """
        Envia a cada jogador a semente compartilhada e o seu identificador.
        """
        logger.info(
            "Partida iniciada entre '%s' e '%s' (seed=%d).",
            self.players[0].address,
            self.players[1].address,
            self.seed,
        )
        await asyncio.gather(
            *(
                player.send(
                    make_start(self.seed, player.player_id),
                )
                for player in self.players
            )
        )

    async def handle_message(self, sender: Player, message: dict) -> None:
        """
        Processa uma mensagem recebida de um jogador durante a partida.
        """
        if self.finished:
            return

        kind = message.get("type")

        if kind == MESSAGE_STATE:
            await self._handle_state(sender, message)
        elif kind == MESSAGE_ATTACK:
            await self._handle_attack(sender, message)
        elif kind == MESSAGE_GAME_OVER:
            await self._handle_game_over(sender)
        else:
            await sender.send(make_error("unknown_message_type"))

    async def handle_disconnect(self, player: Player) -> None:
        """
        Trata a saída de um jogador, avisando o adversário e encerrando a partida.
        """
        if self.finished:
            return

        self.finished = True
        logger.info("Jogador '%s' saiu durante a partida.", player.address)

        opponent = self._opponent_of(player)
        await opponent.send(make_opponent_left())
        await opponent.close()

    async def _handle_state(self, sender: Player, message: dict) -> None:
        """
        Valida o estado enviado por um jogador e o repassa ao adversário.
        """
        board = message.get("board")
        score = message.get("score")
        next_piece = message.get("next")

        if not (
            self._is_valid_board(board)
            and isinstance(score, int)
            and not isinstance(score, bool)
            and score >= 0
            and next_piece in PIECE_TYPES
        ):
            await sender.send(make_error("invalid_state"))
            return

        await self._opponent_of(sender).send(
            make_state(board, score, next_piece),
        )

    async def _handle_attack(self, sender: Player, message: dict) -> None:
        """
        Converte um ataque em linhas de lixo para o adversário.

        O servidor sorteia a semente dos buracos, assim a mesma semente chega ao jogador atacado e o
        resultado é determinístico no cliente.
        """
        lines = message.get("lines")

        if (
            not isinstance(lines, int)
            or isinstance(lines, bool)
            or not 1 <= lines <= MAX_ATTACK_LINES
        ):
            await sender.send(make_error("invalid_attack"))
            return

        hole_seed = random.getrandbits(32)
        await self._opponent_of(sender).send(
            make_garbage(lines, hole_seed),
        )

    async def _handle_game_over(self, loser: Player) -> None:
        """
        Encerra a partida e o jogador que perdeu dá a vitória ao adversário.
        """
        self.finished = True

        winner = self._opponent_of(loser)
        logger.info("Partida encerrada. Vencedor: '%s'.", winner.address)

        await asyncio.gather(
            *(
                player.send(
                    make_game_end(winner.player_id),
                )
                for player in self.players
            )
        )
        await asyncio.gather(
            *(player.close() for player in self.players),
        )

    @staticmethod
    def _is_valid_board(board: object) -> bool:
        """
        Verifica se o tabuleiro tem as dimensões esperadas e só contém números inteiros.
        """
        return (
            isinstance(board, list)
            and len(board) == BOARD_ROWS
            and all(
                isinstance(row, list)
                and len(row) == BOARD_COLUMNS
                and all(isinstance(cell, int) for cell in row)
                for row in board
            )
        )
