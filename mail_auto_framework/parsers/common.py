# -*- coding: utf-8 -*-
"""Generic row-parsing utilities shared across all parsers."""
import re


def normalize_row(row: list) -> list:
    """Normalize a parsed row into a list of stripped strings."""
    return [str(cell).strip() for cell in row]


def clean_cell_text(value: str) -> str:
    """Normalize table cell text by collapsing whitespace."""
    return re.sub(r"\s+", " ", str(value or "")).strip()


def rows_to_text(rows: list[list[str]]) -> str:
    """Flatten rows into a single searchable text blob."""
    return " ".join(" ".join(normalize_row(row)) for row in rows if row)
