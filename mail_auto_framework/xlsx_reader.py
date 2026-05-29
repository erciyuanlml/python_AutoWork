# -*- coding: utf-8 -*-
"""Generic XLSX workbook reader -- read cell values from .xlsx files."""
import os
import zipfile
from xml.etree import ElementTree as ET

from .parsers.excel import _load_shared_strings

SPREADSHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
OFFICE_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def read_cells(workbook_path: str, cell_refs: list[str], sheet_name: str = "Sheet1") -> dict[str, str]:
    """Read selected cell values from a named worksheet in a .xlsx file.

    Args:
        workbook_path: Path to the .xlsx file.
        cell_refs: List of cell references like ``["A3", "A7", "AE22"]``.
        sheet_name: Name of the target worksheet (default ``"Sheet1"``).

    Returns:
        Dict mapping each cell reference to its string value.
        Missing cells get an empty string.

    Raises:
        PermissionError: If the file is locked by another process.
        zipfile.BadZipFile: If the file is corrupt.
        ValueError: If the named sheet is not found.
    """
    try:
        workbook_zip = zipfile.ZipFile(workbook_path)
    except PermissionError:
        raise PermissionError(f"File is locked by another process: {os.path.basename(workbook_path)}")
    except zipfile.BadZipFile:
        raise zipfile.BadZipFile(f"File may be corrupt: {os.path.basename(workbook_path)}")

    with workbook_zip:
        shared_strings = _load_shared_strings(workbook_zip)
        sheet_path = _find_sheet_path(workbook_zip, sheet_name)
        if not sheet_path:
            raise ValueError(f"Worksheet '{sheet_name}' not found: {os.path.basename(workbook_path)}")

        root = ET.fromstring(workbook_zip.read(sheet_path))
        wanted = set(cell_refs)
        values = {cell_ref: "" for cell_ref in cell_refs}

        for cell_node in root.iter(f"{{{SPREADSHEET_NS}}}c"):
            cell_ref = cell_node.attrib.get("r")
            if cell_ref not in wanted:
                continue
            values[cell_ref] = _read_cell_value(cell_node, shared_strings)

        return values


def find_workbook(output_folder: str, token: str, extension: str = ".xlsx") -> str | None:
    """Find a workbook file in *output_folder* whose name contains *token* as a word.

    Uses word-boundary matching so that ``CN123`` does not match ``CN1234.xlsx``.
    """
    target = str(token or "").upper()
    if not target:
        return None

    for filename in sorted(os.listdir(output_folder)):
        if filename.startswith("~$") or not filename.lower().endswith(extension):
            continue
        tokens = set(filename.upper().replace(".", " ").split())
        if target in tokens:
            return os.path.join(output_folder, filename)
    return None


def _find_sheet_path(workbook_zip: zipfile.ZipFile, sheet_name: str) -> str | None:
    """Locate the XML file path for a named worksheet."""
    workbook_root = ET.fromstring(workbook_zip.read("xl/workbook.xml"))
    rels_root = ET.fromstring(workbook_zip.read("xl/_rels/workbook.xml.rels"))
    relationships = {
        relationship.attrib.get("Id"): relationship.attrib.get("Target", "")
        for relationship in rels_root.findall(f"{{{PACKAGE_REL_NS}}}Relationship")
    }

    for sheet in workbook_root.findall(f".//{{{SPREADSHEET_NS}}}sheet"):
        if sheet.attrib.get("name") != sheet_name:
            continue
        rel_id = sheet.attrib.get(f"{{{OFFICE_REL_NS}}}id")
        target = relationships.get(rel_id, "").replace("\\", "/").lstrip("/")
        if not target:
            return None
        return target if target.startswith("xl/") else f"xl/{target}"

    return None


def _read_cell_value(cell_node: ET.Element, shared_strings: list[str]) -> str:
    """Extract a string value from a worksheet cell XML node."""
    cell_type = cell_node.attrib.get("t")
    value_node = cell_node.find(f"{{{SPREADSHEET_NS}}}v")

    if cell_type == "s":
        if value_node is None or not str(value_node.text or "").isdigit():
            return ""
        index = int(value_node.text)
        return shared_strings[index] if 0 <= index < len(shared_strings) else ""

    if cell_type == "inlineStr":
        inline_node = cell_node.find(f"{{{SPREADSHEET_NS}}}is")
        if inline_node is None:
            return ""
        return "".join(text_node.text or "" for text_node in inline_node.iter(f"{{{SPREADSHEET_NS}}}t"))

    if cell_type == "b":
        return "TRUE" if (value_node is not None and value_node.text == "1") else "FALSE"

    return "" if value_node is None else str(value_node.text or "")
