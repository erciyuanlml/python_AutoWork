# -*- coding: utf-8 -*-
"""VBScript string building utilities."""


def vbs_escape(value) -> str:
    """Escape a Python value for safe use in a VBScript string literal.

    - Replaces newlines and carriage returns with spaces.
    - Strips null bytes.
    - Doubles double-quotes (VBScript escaping convention).
    """
    text = str(value or "")
    text = text.replace("\n", " ").replace("\r", " ").replace("\0", "")
    return text.replace('"', '""')


def vbs_multiline_value(lines: list[str]) -> str:
    """Build a VBScript expression that joins multiple lines with Chr(10).

    Returns a VBS expression like::

        Join(Array("line1","line2"), Chr(10))

    If *lines* is empty, returns ``""``.
    """
    if not lines:
        return '""'
    escaped_lines = [f'"{vbs_escape(line)}"' for line in lines]
    return f'Join(Array({",".join(escaped_lines)}), Chr(10))'
