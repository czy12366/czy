import logging
import os
from typing import Optional


_LOGGER_INITIALIZED = False


def get_logger(name: Optional[str] = None, level: Optional[str] = None) -> logging.Logger:
    global _LOGGER_INITIALIZED

    logger = logging.getLogger(name if name else "czy")

    if not _LOGGER_INITIALIZED:
        # Determine level from env or argument
        level_name = level or os.getenv("CZY_LOG_LEVEL", "INFO")
        try:
            lvl = getattr(logging, level_name.upper())
        except AttributeError:
            lvl = logging.INFO

        logger.setLevel(lvl)

        if not logger.handlers:
            handler = logging.StreamHandler()
            fmt = os.getenv(
                "CZY_LOG_FMT",
                "[%(asctime)s] %(levelname)s %(name)s: %(message)s",
            )
            handler.setFormatter(logging.Formatter(fmt))
            logger.addHandler(handler)

        _LOGGER_INITIALIZED = True

    return logger
