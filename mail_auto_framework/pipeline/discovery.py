# -*- coding: utf-8 -*-
"""File discovery -- scan directories for supported files."""
import os

EXTENSION_PRIORITY = {
    ".xlsx": 0,
    ".xls": 1,
    ".eml": 2,
}


def get_input_files(input_folder: str, supported_extensions: tuple[str, ...] | None = None) -> list[str]:
    """Return supported input files from *input_folder*, sorted by priority.

    Args:
        input_folder: Directory to scan.
        supported_extensions: File extensions to include. Defaults to Excel + EML.

    Returns:
        Sorted list of filenames (not full paths). Excel files come before EML.
    """
    if supported_extensions is None:
        supported_extensions = (".xlsx", ".xls", ".eml")

    os.makedirs(input_folder, exist_ok=True)

    files = []
    for filename in os.listdir(input_folder):
        if filename.startswith("~$"):
            continue
        _, extension = os.path.splitext(filename.lower())
        if extension in supported_extensions:
            files.append(filename)

    return sorted(files, key=lambda f: _input_sort_key(f))


def _input_sort_key(filename: str) -> tuple[int, str]:
    """Prefer Excel inputs over EML when both exist in the same batch."""
    _, extension = os.path.splitext(filename.lower())
    return EXTENSION_PRIORITY.get(extension, 99), filename.lower()
