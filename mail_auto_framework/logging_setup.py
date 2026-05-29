# -*- coding: utf-8 -*-
"""Structured logging configuration with optional file rotation."""
import logging
import os
from logging.handlers import RotatingFileHandler


def configure_logging(
    level: int = logging.INFO,
    log_dir: str | None = None,
    file_rotation: int = 5,
    console: bool = True,
) -> logging.Logger:
    """Configure root logger with consistent formatting.

    Args:
        level: Logging level for the root logger.
        log_dir: If provided, enable RotatingFileHandler at this path.
        file_rotation: Number of rotated log files to keep (10 MB each).
        console: Emit log records to stderr.

    Returns:
        The configured root logger.
    """
    root = logging.getLogger()
    root.setLevel(level)

    if root.handlers:
        return root

    fmt = logging.Formatter(
        "[%(asctime)s %(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if console:
        handler = logging.StreamHandler()
        handler.setFormatter(fmt)
        root.addHandler(handler)

    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
        file_handler = RotatingFileHandler(
            os.path.join(log_dir, "mailauto_framework.log"),
            maxBytes=10 * 1024 * 1024,
            backupCount=file_rotation,
            encoding="utf-8",
        )
        file_handler.setFormatter(fmt)
        root.addHandler(file_handler)

    for noisy in ("bs4", "beautifulsoup", "xlrd", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    return root
