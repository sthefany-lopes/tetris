"""
Ponto de entrada do servidor.
"""

import argparse
import asyncio
import logging

from server.server import GameServer
from shared.protocol import DEFAULT_HOST, DEFAULT_PORT
from shared.logging_config import LOG_LEVELS, setup_logging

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
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=LOG_LEVELS,
        help="logging level",
    )
    return parser.parse_args()


def main() -> None:
    """
    Executa o servidor.
    """
    args = parse_args()
    setup_logging(args.log_level)

    try:
        asyncio.run(
            GameServer(args.host, args.port).run(),
        )
    except KeyboardInterrupt:
        logger.info("Servidor encerrado.")


if __name__ == "__main__":
    main()
