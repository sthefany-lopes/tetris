"""
Representação de um jogador conectado ao servidor.
"""

from __future__ import annotations

import asyncio
import logging
import socket
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from server.match import Match

from shared.protocol import decode, encode

logger = logging.getLogger(__name__)


class Player:
    """
    Representação de um jogador conectado ao servidor.
    """

    def __init__(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
    ) -> None:
        """
        Inicializa o jogador com os fluxos da conexão.
        """
        self.reader = reader
        self.writer = writer
        self.address = self._format_address(
            writer.get_extra_info("peername"),
        )
        self.player_id: int | None = None
        self.match: Match | None = None
        self.closed = False

        sock = writer.get_extra_info("socket")
        if sock is not None:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    @staticmethod
    def _format_address(peername: tuple | None) -> str:
        """
        Formata um endereço remoto para uso em logs.
        """
        if not peername:
            return "unknown"

        return f"{peername[0]}:{peername[1]}"

    async def receive(self) -> dict | None:
        """
        Aguarda a próxima mensagem válida do cliente.
        Linhas vazias ou inválidas são ignoradas.

        Retorna `None` quando a conexão é encerrada ou ocorre um erro de leitura.
        """
        while True:
            try:
                line = await self.reader.readline()
            except (OSError, ValueError):
                return None

            if not line:
                return None
            if not line.strip():
                continue

            message = decode(line)
            if message is not None:
                return message

            logger.warning(
                "Mensagem inválida de '%s' ignorada.",
                self.address,
            )

    async def send(self, message: dict) -> bool:
        """
        Envia uma mensagem ao cliente.

        Retorna `True` se o envio foi concluído e `False` se a conexão já estiver fechada ou
        ocorrer um erro de rede.
        """
        if self.closed:
            return False

        try:
            self.writer.write(encode(message))
            await self.writer.drain()
            return True
        except OSError:
            logger.info(
                "Falha ao enviar mensagem para '%s'.",
                self.address,
            )
            return False

    async def close(self) -> None:
        """
        Encerra a conexão.
        Pode ser chamado mais de uma vez sem causar erro.
        """
        if self.closed:
            return

        self.closed = True

        try:
            self.writer.close()
            await self.writer.wait_closed()
        except OSError:
            pass
