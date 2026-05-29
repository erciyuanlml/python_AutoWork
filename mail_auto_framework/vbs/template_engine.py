# -*- coding: utf-8 -*-
"""Generic VBS template engine -- generates VBS scripts from cell mappings."""
import os
import tempfile
import uuid

from .builder import vbs_escape, vbs_multiline_value
from ..utils import safe_float, safe_int


def build_cell_mapping_vbs(
    template_path: str,
    output_path: str,
    sheet_name: str,
    cell_values: dict[str, str],
    *,
    row_start: int | None = None,
    row_count: int | None = None,
    row_cell_map: dict[str, str] | None = None,
    row_data: list[dict] | None = None,
    header_values: dict[str, str] | None = None,
    row_template_path: str | None = None,
) -> str:
    """Generate a VBS script that fills an Excel template from cell mappings.

    Args:
        template_path: Path to the Excel template file.
        output_path: Where to save the output file.
        sheet_name: Worksheet name or 1-based sheet index as string (e.g. ``"1"``).
        cell_values: Mapping of cell references to values, e.g. ``{"A1": "Hello"}``.
        row_start: Starting row number for repeated row data.
        row_count: Number of data rows (used for copying the template row).
        row_cell_map: Mapping of column letter to data key, e.g. ``{"B": "product_id"}``.
        row_data: List of dicts for row repetition.
        header_values: Header cell values filled once at the top.
        row_template_path: Alternative template path for per-row operations.

    Returns:
        Path to the generated .vbs file (in the system temp directory).
    """
    tmp_dir = tempfile.gettempdir()
    run_id = uuid.uuid4().hex

    vbs = _vbs_prologue()
    vbs += _vbs_open_workbook("objWorkbook", template_path)

    if isinstance(sheet_name, str) and sheet_name.isdigit():
        vbs += f"Set objSheet = objWorkbook.Sheets({sheet_name})\n"
    else:
        vbs += f'Set objSheet = objWorkbook.Sheets("{vbs_escape(sheet_name)}")\n'

    if header_values:
        for cell_ref, value in header_values.items():
            vbs += f'objSheet.Range("{cell_ref}").Value = "{vbs_escape(value)}"\n'

    for cell_ref, value in cell_values.items():
        formatted = _format_vbs_cell_value(value)
        vbs += f'objSheet.Range("{cell_ref}").Value = {formatted}\n'

    if row_start and row_count and row_count > 1:
        vbs += _vbs_copy_rows(row_start, row_count)

    if row_start and row_cell_map and row_data:
        for i, row in enumerate(row_data):
            r = row_start + i
            vbs += _vbs_fill_row(r, row_cell_map, row)

    vbs += _vbs_save_close(output_path)

    vbs_path = os.path.join(tmp_dir, f"vbs_template_{run_id}.vbs")
    with open(vbs_path, "w", encoding="utf-16") as handle:
        handle.write(vbs)

    return vbs_path


def _vbs_prologue() -> str:
    return """Set objExcel = CreateObject("Excel.Application")
objExcel.Visible = False
objExcel.DisplayAlerts = False

"""


def _vbs_open_workbook(var_name: str, path: str) -> str:
    return f'Set {var_name} = objExcel.Workbooks.Open("{vbs_escape(path)}")\n'


def _vbs_copy_rows(template_row: int, total_rows: int) -> str:
    return f"""For copyRow = {template_row + 1} To {total_rows + template_row - 1}
    objSheet.Rows({template_row}).Copy objSheet.Rows(copyRow)
Next
objExcel.CutCopyMode = False

"""


def _vbs_fill_row(row_num: int, col_map: dict[str, str], data: dict) -> str:
    lines = []
    for col_letter, data_key in col_map.items():
        cell_ref = f"{col_letter}{row_num}"
        value = data.get(data_key, "")
        formatted = _format_vbs_cell_value(value)
        lines.append(f'objSheet.Range("{cell_ref}").Value = {formatted}')
    return "\n".join(lines) + "\n"


def _vbs_save_close(output_path: str) -> str:
    return f'''objWorkbook.SaveAs "{vbs_escape(output_path)}"
objWorkbook.Close False
objExcel.Quit
Set objExcel = Nothing
'''


def _format_vbs_cell_value(value) -> str:
    """Format a cell value for VBS: numbers stay numeric, strings get quoted."""
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value or "")
    if "\n" in text:
        return vbs_multiline_value(text.split("\n"))
    return f'"{vbs_escape(text)}"'
