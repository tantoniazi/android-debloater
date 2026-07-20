"""Logger simples baseado em logging padrão do Python."""

import logging
import sys
from pathlib import Path
from datetime import datetime


LOGS_DIR = Path(__file__).parent.parent / "logs"


def setup_logger(verbose: bool = False) -> logging.Logger:
    """Configura logger com output para arquivo e console."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("debloater")
    logger.setLevel(logging.DEBUG)

    # Limpar handlers existentes
    logger.handlers = []

    # Handler para arquivo (sempre debug)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOGS_DIR / f"debloater_{timestamp}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Handler para console (só warnings+ ou debug se verbose)
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(logging.DEBUG if verbose else logging.WARNING)
    console_formatter = logging.Formatter("[%(levelname)s] %(message)s")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger
