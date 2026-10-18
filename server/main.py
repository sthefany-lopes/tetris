"""
Ponto de entrada do servidor.
"""

import argparse
import asyncio
import logging

from shared.protocol import DEFAULT_HOST, DEFAULT_PORT
from server.server import GameServer

logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    """
    Lê os argumentos de linha de comando.
    """
    parser = argparse.ArgumentParser(description="Tetris Server")
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help="listening address",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help="listening port",
    )
    return parser.parse_args()


def main() -> None:
    """
    Executa o servidor.
    """
    args = parse_args()
    try:
        asyncio.run(
            GameServer(args.host, args.port).run(),
        )
    except KeyboardInterrupt:
        logger.info("Servidor encerrado.")


if __name__ == "__main__":
    main()
