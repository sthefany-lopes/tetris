"""
Implementa o servidor TCP responsável por aceitar conexões e estabelecer partidas entre
dois jogadores.
"""

import asyncio
import logging

from shared.protocol import make_waiting
from server.match import Match
from server.player import Player

logger = logging.getLogger(__name__)


class GameServer:
    """
    Aceita clientes, mantém a fila de espera e inicia partidas de dois jogadores.
    """

    def __init__(self, host: str, port: int) -> None:
        """
        Inicializa o servidor com o endereço de escuta.
        """
        self.host = host
        self.port = port
        self._player_waiting: Player | None = None

    async def run(self) -> None:
        """
        Inicia o servidor e atende conexões até ser interrompido.
        """
        server = await asyncio.start_server(
            self._handle_client,
            self.host,
            self.port,
        )
        logger.info(
            "Servidor ouvindo em '%s:%d'.",
            self.host,
            self.port,
        )

        async with server:
            await server.serve_forever()

    async def _handle_client(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        """
        Gerencia o ciclo de vida de uma conexão com um cliente.

        Estabelece a conexão, registra o cliente na sala de espera e processa as mensagens
        recebidas durante a partida.

        Encerra o atendimento quando o cliente se desconecta, garantindo a execução da rotina
        de limpeza e remoção do jogador.
        """
        player = Player(reader, writer)
        logger.info("Cliente '%s' conectado.", player.address)

        try:
            await self._enter_lobby(player)

            while True:
                message = await player.receive()
                if message is None:
                    break

                if player.match is not None:
                    await player.match.handle_message(player, message)
        finally:
            await self._handle_disconnect(player)

    async def _enter_lobby(self, player: Player) -> None:
        """
        Coloca o jogador na fila ou o pareia com quem já espera.
        """
        player_waiting = self._player_waiting

        if player_waiting is not None and player_waiting.closed:
            player_waiting = self._player_waiting = None

        if player_waiting is None:
            self._player_waiting = player
            await player.send(make_waiting())
            return

        self._player_waiting = None
        await Match(player_waiting, player).start()

    async def _handle_disconnect(self, player: Player) -> None:
        """
        Remove o jogador da fila ou encerra a partida em que ele estava.
        """
        if self._player_waiting is player:
            self._player_waiting = None

        if player.match is not None:
            await player.match.handle_disconnect(player)

        await player.close()
        logger.info("Cliente '%s' desconectado.", player.address)
