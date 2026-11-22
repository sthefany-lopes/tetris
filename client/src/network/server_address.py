"""
Endereço do servidor usado pelo cliente.
"""

from dataclasses import dataclass

from shared.protocol import DEFAULT_HOST, DEFAULT_PORT


@dataclass(frozen=True)
class ServerAddress:
    """
    Endereço do servidor ao qual o cliente se conecta.
    """

    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT


_address = ServerAddress()


def set_server_address(host: str, port: int) -> None:
    """
    Define o endereço do servidor. Deve ser chamado na inicialização.
    """
    global _address
    _address = ServerAddress(host, port)


def get_server_address() -> ServerAddress:
    """
    Retorna o endereço do servidor atualmente configurado.
    """
    return _address
