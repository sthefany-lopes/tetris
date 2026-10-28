"""
Configuração de logging compartilhada entre servidor e cliente.
"""

import logging
import sys

LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

_COLORS = {
    logging.DEBUG: "\033[36m",
    logging.INFO: "\033[32m",
    logging.WARNING: "\033[33m",
    logging.ERROR: "\033[31m",
    logging.CRITICAL: "\033[1;41m",
}

_DIM = "\033[2m"
_RESET = "\033[0m"

_LOG_FORMAT = (
    f"{_DIM}%(asctime)s{_RESET} %(levelname)s {_DIM}%(name)s:{_RESET} %(message)s"
)
_LOG_FORMAT_PLAIN = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
_LOG_DATE_FORMAT = "%H:%M:%S"


class ColorFormatter(logging.Formatter):
    """
    Aplica cores ao nível do log e destaca o timestamp e o nome do logger.
    """

    def format(self, record: logging.LogRecord) -> str:
        color = _COLORS.get(record.levelno, "")
        original = record.levelname
        record.levelname = f"{color}[{original}]{_RESET}"

        try:
            return super().format(record)
        finally:
            record.levelname = original


def setup_logging(level: str = "INFO") -> None:
    """
    Configura o sistema de logging da aplicação.
    """
    use_color = sys.stderr.isatty()
    if use_color:
        formatter = ColorFormatter(
            _LOG_FORMAT,
            datefmt=_LOG_DATE_FORMAT,
        )
    else:
        formatter = logging.Formatter(
            _LOG_FORMAT_PLAIN,
            datefmt=_LOG_DATE_FORMAT,
        )

    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logging.basicConfig(level=level, handlers=[handler])
