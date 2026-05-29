# -*- coding: utf-8 -*-
"""Abstract base classes for file parsers."""
from abc import ABC, abstractmethod


class BaseParser(ABC):
    """Interface for a file format parser.

    Subclasses must define ``supported_extensions`` and implement ``parse()``.
    """

    @property
    @abstractmethod
    def supported_extensions(self) -> tuple[str, ...]:
        """File extensions this parser handles (e.g. ('.eml',))."""

    @abstractmethod
    def parse(self, file_path: str) -> list[list[str]]:
        """Parse *file_path* and return a list of non-empty rows."""

    def can_handle(self, extension: str) -> bool:
        """Return True if this parser supports the given extension."""
        return extension.lower() in self.supported_extensions
