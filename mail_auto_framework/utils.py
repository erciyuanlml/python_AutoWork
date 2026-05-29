# -*- coding: utf-8 -*-
"""Generic utility functions: type conversion, formatting, helpers."""


def safe_int(value, default=0):
    """Convert value to int, returning *default* on failure."""
    try:
        return int(float(str(value or 0)))
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Convert value to float, returning *default* on failure."""
    try:
        return float(str(value or 0))
    except (ValueError, TypeError):
        return default
