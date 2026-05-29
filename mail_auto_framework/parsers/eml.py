# -*- coding: utf-8 -*-
"""Generic EML email parsing -- extracts HTML tables from .eml files."""
import logging
import re
from email import policy
from email.parser import BytesParser
from html import unescape
from html.parser import HTMLParser

from .common import clean_cell_text

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

logger = logging.getLogger(__name__)


class _TableHTMLParser(HTMLParser):
    """Fallback table parser used when BeautifulSoup is unavailable."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self._current_table = None
        self._current_row = None
        self._current_cell = None
        self._in_cell = False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "table" and self._current_table is None:
            self._current_table = []
        elif tag == "tr" and self._current_table is not None:
            self._current_row = []
        elif tag in {"td", "th"} and self._current_row is not None:
            self._current_cell = []
            self._in_cell = True
        elif tag == "br" and self._in_cell and self._current_cell is not None:
            self._current_cell.append(" ")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in {"td", "th"} and self._in_cell and self._current_row is not None:
            text = clean_cell_text("".join(self._current_cell or []))
            self._current_row.append(text)
            self._current_cell = None
            self._in_cell = False
        elif tag == "tr" and self._current_table is not None and self._current_row is not None:
            if any(self._current_row):
                self._current_table.append(self._current_row)
            self._current_row = None
        elif tag == "table" and self._current_table is not None:
            self.tables.append(self._current_table)
            self._current_table = None

    def handle_data(self, data):
        if self._in_cell and self._current_cell is not None:
            self._current_cell.append(data)


def parse_eml_to_html(eml_path: str) -> str | None:
    """Parse an EML file and extract HTML content.

    Supports UTF-8, GB2312, GBK, and other Chinese charset fallbacks.
    """
    try:
        with open(eml_path, "rb") as handle:
            msg = BytesParser(policy=policy.default).parse(handle)

        html_content = None
        for part in msg.walk():
            if part.get_content_type() != "text/html":
                continue
            html_content = _decode_message_part(part)
            break

        if not html_content and msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() != "text/plain":
                    continue
                plain_text = _decode_message_part(part)
                if plain_text:
                    html_content = f"<html><body>{plain_text}</body></html>"
                break

        return html_content
    except Exception as exc:
        logger.error("EML parse failed: %s | %s", eml_path, exc)
        return None


def _decode_message_part(part) -> str:
    """Decode one EML text part with common Chinese charset fallbacks."""
    payload = part.get_payload(decode=True)
    charset = part.get_content_charset()
    encodings = [charset, "utf-8", "gb18030", "gbk", "gb2312", "big5", "latin1"]

    if payload:
        for encoding in encodings:
            if not encoding:
                continue
            try:
                return payload.decode(encoding)
            except (LookupError, UnicodeDecodeError):
                continue
        return payload.decode("utf-8", errors="replace")

    try:
        return part.get_content()
    except Exception:
        return str(part.get_payload() or "")


def html_to_tables(html_content: str) -> list[list[list[str]]]:
    """Extract all HTML tables as row lists from HTML content."""
    if BeautifulSoup is not None:
        soup = BeautifulSoup(html_content, "html.parser")
        return [_bs_table_to_rows(table) for table in soup.find_all("table")]

    parser = _TableHTMLParser()
    parser.feed(html_content)
    return parser.tables


def html_to_text(html_content: str) -> str:
    """Return searchable plain text from HTML content."""
    if BeautifulSoup is not None:
        return BeautifulSoup(html_content, "html.parser").get_text(" ")
    return clean_cell_text(re.sub(r"<[^>]+>", " ", unescape(html_content)))


def _bs_table_to_rows(table) -> list[list[str]]:
    """Convert a BeautifulSoup table element into stripped row values."""
    rows = []
    for row in table.find_all("tr"):
        cols = [clean_cell_text(cell.get_text(" ", strip=True)) for cell in row.find_all(["td", "th"])]
        if cols:
            rows.append(cols)
    return rows
