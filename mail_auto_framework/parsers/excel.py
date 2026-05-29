# -*- coding: utf-8 -*-
"""Generic Excel file parsing -- reads .xlsx and .xls into row lists."""
import logging
import os
import re
import zipfile
from xml.etree import ElementTree as ET

try:
    import xlrd
except ImportError:
    xlrd = None

logger = logging.getLogger(__name__)

SHARED_STRING_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si"
TEXT_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"
VALUE_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}v"
INLINE_STRING_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}is"
CELL_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c"
ROW_TAG = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row"
RELATIONSHIP_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
COLUMN_REF_PATTERN = re.compile(r"([A-Z]+)")

SPREADSHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
OFFICE_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def parse_excel_file(file_path: str) -> list[list[str]]:
    """Parse an Excel file and return non-empty rows."""
    try:
        extension = os.path.splitext(file_path.lower())[1]
        if extension == ".xlsx":
            return _parse_xlsx_file(file_path)
        if extension == ".xls":
            return _parse_xls_file(file_path)
        logger.error("Unsupported Excel file type: %s", file_path)
        return []
    except Exception as exc:
        logger.error("Excel parse failed: %s | %s", file_path, exc)
        return []


def _parse_xlsx_file(file_path: str) -> list[list[str]]:
    """Read an .xlsx workbook with only the Python standard library."""
    all_rows = []
    with zipfile.ZipFile(file_path) as workbook_zip:
        shared_strings = _load_shared_strings(workbook_zip)
        for sheet_path in _iter_sheet_paths(workbook_zip):
            all_rows.extend(_parse_xlsx_sheet(workbook_zip, sheet_path, shared_strings))
    return all_rows


def _parse_xls_file(file_path: str) -> list[list[str]]:
    """Read a legacy .xls workbook with xlrd when available."""
    if xlrd is None:
        logger.error("xlrd is required to parse .xls files: %s", file_path)
        return []

    workbook = xlrd.open_workbook(file_path)
    all_rows = []
    for sheet in workbook.sheets():
        for row_idx in range(sheet.nrows):
            row_data = []
            for col_idx in range(sheet.ncols):
                cell_value = sheet.cell_value(row_idx, col_idx)
                row_data.append(_normalize_excel_value(cell_value))
            if any(row_data):
                all_rows.append(row_data)
    return all_rows


def _load_shared_strings(workbook_zip: zipfile.ZipFile) -> list[str]:
    """Load shared strings from an .xlsx archive."""
    if "xl/sharedStrings.xml" not in workbook_zip.namelist():
        return []

    root = ET.fromstring(workbook_zip.read("xl/sharedStrings.xml"))
    shared_strings = []
    for string_item in root.findall(SHARED_STRING_TAG):
        texts = [text_node.text or "" for text_node in string_item.iter(TEXT_TAG)]
        shared_strings.append("".join(texts).strip())
    return shared_strings


def _iter_sheet_paths(workbook_zip: zipfile.ZipFile) -> list[str]:
    """Return workbook sheet XML paths in workbook order."""
    fallback_paths = sorted(
        name for name in workbook_zip.namelist()
        if name.startswith("xl/worksheets/") and name.endswith(".xml")
    )
    if "xl/workbook.xml" not in workbook_zip.namelist() or "xl/_rels/workbook.xml.rels" not in workbook_zip.namelist():
        return fallback_paths

    workbook_root = ET.fromstring(workbook_zip.read("xl/workbook.xml"))
    rels_root = ET.fromstring(workbook_zip.read("xl/_rels/workbook.xml.rels"))
    relationships = {
        relationship.attrib.get("Id"): relationship.attrib.get("Target", "")
        for relationship in rels_root.findall("{*}Relationship")
    }

    sheet_paths = []
    for sheet in workbook_root.findall(".//{*}sheet"):
        rel_id = sheet.attrib.get(RELATIONSHIP_ID)
        target = relationships.get(rel_id)
        if not target:
            continue
        normalized_target = target.replace("\\", "/").lstrip("/")
        if not normalized_target.startswith("xl/"):
            normalized_target = f"xl/{normalized_target}"
        sheet_paths.append(normalized_target)

    return sheet_paths or fallback_paths


def _parse_xlsx_sheet(workbook_zip: zipfile.ZipFile, sheet_path: str, shared_strings: list[str]) -> list[list[str]]:
    """Parse one worksheet XML file into visible rows."""
    root = ET.fromstring(workbook_zip.read(sheet_path))
    rows = []
    for row_node in root.iter(ROW_TAG):
        row_values = []
        for cell_node in row_node.findall(CELL_TAG):
            column_index = _cell_column_index(cell_node.attrib.get("r", ""))
            while len(row_values) < column_index - 1:
                row_values.append("")
            row_values.append(_xlsx_cell_value(cell_node, shared_strings))
        if any(row_values):
            rows.append(row_values)
    return rows


def _cell_column_index(cell_reference: str) -> int:
    """Convert an Excel cell reference like 'C12' into a 1-based column index."""
    match = COLUMN_REF_PATTERN.match(cell_reference.upper())
    if not match:
        return 1
    column_name = match.group(1)
    column_index = 0
    for char in column_name:
        column_index = column_index * 26 + (ord(char) - ord("A") + 1)
    return column_index


def _xlsx_cell_value(cell_node: ET.Element, shared_strings: list[str]) -> str:
    """Extract a normalized string value from one worksheet cell node."""
    cell_type = cell_node.attrib.get("t")

    if cell_type == "s":
        shared_index = cell_node.findtext(VALUE_TAG, default="").strip()
        if shared_index.isdigit():
            index = int(shared_index)
            if 0 <= index < len(shared_strings):
                return shared_strings[index]
        return ""

    if cell_type == "inlineStr":
        inline_string = cell_node.find(INLINE_STRING_TAG)
        if inline_string is None:
            return ""
        texts = [text_node.text or "" for text_node in inline_string.iter(TEXT_TAG)]
        return "".join(texts).strip()

    if cell_type == "b":
        return "TRUE" if cell_node.findtext(VALUE_TAG, default="0").strip() == "1" else "FALSE"

    return _normalize_excel_value(cell_node.findtext(VALUE_TAG, default=""))


def _normalize_excel_value(value) -> str:
    """Normalize an Excel value into a compact string."""
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    text = str(value).strip()
    if re.fullmatch(r"-?\d+\.0+", text):
        return text.split(".", 1)[0]
    if re.fullmatch(r"-?\d+\.\d+", text):
        try:
            return format(float(text), ".15g")
        except ValueError:
            pass
    return text
