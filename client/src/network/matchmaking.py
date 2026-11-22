"""
Busca de partida que conecta ao servidor e aguarda um adversário.
"""

import logging
import threading
from dataclasses import dataclass
from enum import Enum, auto

from src.network.client import NetworkClient
from src.network.message_handler import (
    Disconnected,
    GameStarted,
    parse_message,
)
from src.network.server_address import get_server_address

logger = logging.getLogger(__name__)


class MatchStatus(Enum):
    """
    Situação da busca por partida.
    """

    CONNECTING = auto()
    WAITING = auto()
    MATCHED = auto()
    FAILED = auto()
    LOST = auto()


@dataclass(frozen=True)
class Match:
    """
    Partida encontrada e conexão disponível para o cliente.
    """

    client: NetworkClient
    seed: int
    player_id: int


class Matchmaker:
    """
    Conecta ao servidor sem travar a janela e aguarda o início da partida.
    """

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
    ) -> None:
        """
        Prepara a busca.

        A conexão só começa em `start()`.
        """
        address = get_server_address()
        self._host = host if host is not None else address.host
        self._port = port if port is not None else address.port

        self._client = NetworkClient()
        self._lock = threading.Lock()

        self._status = MatchStatus.CONNECTING
        self._cancelled = False
        self._match: Match | None = None

    @property
    def status(self) -> MatchStatus:
        """
        Situação atual da busca.
        """
        with self._lock:
            return self._status

    def start(self) -> None:
        """
        Inicia a conexão em segundo plano.
        """
        threading.Thread(target=self._connect, daemon=True).start()

    def _connect(self) -> None:
        """
        Conecta ao servidor.

        Se a busca for cancelada durante a conexão, ela é encerrada assim que
        terminar.
        """
        try:
            self._client.connect(self._host, self._port)
        except OSError:
            logger.warning(
                "Não foi possível conectar a '%s:%d'.",
                self._host,
                self._port,
            )
            with self._lock:
                if not self._cancelled:
                    self._status = MatchStatus.FAILED
            return

        with self._lock:
            cancelled = self._cancelled
            if not cancelled:
                self._status = MatchStatus.WAITING

        if cancelled:
            self._client.close()

    def poll(self) -> Match | None:
        """
        Processa as mensagens pendentes do servidor.

        Retorna a partida quando ela começa. Caso contrário, `None`.

        Uma desconexão muda a situação para `LOST`.
        """
        if self.status is not MatchStatus.WAITING:
            return None

        while not self._client.inbox.empty():
            event = parse_message(self._client.inbox.get())

            if isinstance(event, GameStarted):
                match = Match(self._client, event.seed, event.player_id)
                with self._lock:
                    self._match = match
                    self._status = MatchStatus.MATCHED
                return match

            if isinstance(event, Disconnected):
                with self._lock:
                    self._status = MatchStatus.LOST
                return None

        return None

    def cancel(self) -> None:
        """
        Encerra a busca, a menos que a conexão tenha sido entregue a uma partida.
        Pode ser chamado mais de uma vez.
        """
        with self._lock:
            self._cancelled = True
            handed_off = self._match is not None
            connecting = self._status is MatchStatus.CONNECTING

        if not handed_off and not connecting:
            self._client.close()
