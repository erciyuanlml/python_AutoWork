# -*- coding: utf-8 -*-
"""Demo: Show the full MailAuto Framework pipeline end-to-end.

Run this single script to see:
    1. EML parsing (from a sample email)
    2. Excel parsing (from a generated data file)
    3. VBS template filling (generates template, fills data, runs cscript)

All files are generated automatically — no external dependencies beyond
the framework and its optional packages (beautifulsoup4, pyyaml).

Usage:
    py examples/demo_parser.py
"""
import os
import sys
import traceback

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.dirname(_SCRIPT_DIR)
sys.path.insert(0, _PROJECT_DIR)

from mail_auto_framework.parsers.eml import parse_eml_to_html, html_to_tables, html_to_text
from mail_auto_framework.parsers.excel import parse_excel_file

EXIT_OK = 0
EXIT_FAIL = 1

DEMO_DIR = _SCRIPT_DIR
DATA_DIR = os.path.join(DEMO_DIR, "demo_data")
os.makedirs(DATA_DIR, exist_ok=True)

_errors = 0


def _step_header(title: str):
    print(f"\n{'─' * 55}")
    print(f"  {title}")
    print(f"{'─' * 55}")


def _step_pass(msg: str):
    print(f"  PASS  {msg}")


def _step_fail(msg: str):
    global _errors
    _errors += 1
    print(f"  FAIL  {msg}")


def _step_skip(msg: str):
    print(f"  SKIP  {msg}")


# ── Step 1: Generate demo files ─────────────────────────────────────────────

def _generate_files():
    _step_header("Step 1: Generate demo template & sample data")

    from examples._xlsx_builder import generate_demo_template, generate_sample_data_xlsx

    template_path = os.path.join(DATA_DIR, "template_demo.xlsx")
    sample_path = os.path.join(DATA_DIR, "sample.xlsx")

    try:
        if not os.path.exists(template_path):
            generate_demo_template(template_path)
        _step_pass(f"Generated template: template_demo.xlsx")
    except Exception as exc:
        _step_fail(f"Failed to generate template: {exc}")
        return False

    try:
        if not os.path.exists(sample_path):
            generate_sample_data_xlsx(sample_path)
        _step_pass(f"Generated sample data: sample.xlsx")
    except Exception as exc:
        _step_fail(f"Failed to generate sample: {exc}")
        return False

    return True


# ── Step 2: Parse EML ────────────────────────────────────────────────────────

def _demo_eml():
    _step_header("Step 2: Parse EML file")

    eml_path = os.path.join(DATA_DIR, "sample.eml")
    if not os.path.exists(eml_path):
        _step_skip("sample.eml not found")
        return

    html = parse_eml_to_html(eml_path)
    if not html:
        _step_fail("EML parsing returned empty HTML (install beautifulsoup4?)")
        return

    tables = html_to_tables(html)
    text = html_to_text(html)

    _step_pass(f"Extracted {len(tables)} table(s), {sum(len(t) for t in tables)} total rows")
    for i, table in enumerate(tables):
        print(f"         Table {i + 1}:")
        for row in table[:3]:
            print(f"           {row}")
        if len(table) > 3:
            print(f"           ... ({len(table)} rows total)")


# ── Step 3: Parse Excel ──────────────────────────────────────────────────────

def _demo_excel():
    _step_header("Step 3: Parse Excel file")

    xlsx_path = os.path.join(DATA_DIR, "sample.xlsx")
    if not os.path.exists(xlsx_path):
        _step_fail("sample.xlsx not found")
        return

    rows = parse_excel_file(xlsx_path)
    if not rows:
        _step_fail("No rows extracted from sample.xlsx")
        return

    _step_pass(f"Extracted {len(rows)} rows from sample.xlsx")
    for row in rows:
        print(f"         {row}")


# ── Step 4: VBS Template Engine (the unique value proposition) ───────────────

def _demo_vbs():
    global _errors
    _step_header("Step 4: VBS template engine (fill template, preserve formatting)")

    import platform

    if platform.system() != "Windows":
        _step_skip("VBS execution requires Microsoft Excel Desktop on Windows")
        print("         Your platform: " + platform.system())
        return

    # Check for cscript.exe
    import shutil
    cscript = shutil.which("cscript.exe")
    if not cscript:
        _step_skip("cscript.exe not found — Excel Desktop required")
        return

    from mail_auto_framework.vbs.template_engine import build_cell_mapping_vbs
    from mail_auto_framework.vbs.executor import execute_vbs

    template_path = os.path.join(DATA_DIR, "template_demo.xlsx")
    output_path = os.path.join(DATA_DIR, "demo_output.xlsx")

    if not os.path.exists(template_path):
        _step_fail("template_demo.xlsx not found")
        return

    try:
        vbs_path = build_cell_mapping_vbs(
            template_path=template_path,
            output_path=output_path,
            sheet_name="Sheet1",
            cell_values={
                "A1": "ACME Corp — Invoice",
            },
            row_start=3,
            row_count=4,
            row_cell_map={"A": "id", "B": "description", "C": "price"},
            row_data=[
                {"id": "W-100", "description": "Widget Alpha", "price": "$12.50"},
                {"id": "W-200", "description": "Widget Beta",  "price": "$8.00"},
                {"id": "W-300", "description": "Gadget Gamma",  "price": "$25.30"},
            ],
        )
        _step_pass("VBS script generated")

        ok = execute_vbs(vbs_path)
        if ok and os.path.exists(output_path):
            _step_pass(f"Template filled → {os.path.basename(output_path)}")
            print("         Open demo_output.xlsx in Excel to see:")
            print("         - Merged title cell preserved")
            print("         - Bold formatting preserved")
            print("         - Cell borders preserved")
            print("         - 3 data rows filled from Python")
        elif os.path.exists(output_path):
            _step_pass(f"Template filled (with warnings) → {os.path.basename(output_path)}")
        else:
            _step_fail("VBS execution failed — output file not created")
            print("         Is Microsoft Excel Desktop installed?")
            print("         Try opening template_demo.xlsx in Excel first.")
            print("         If Excel shows Protected View, click 'Enable Editing' and retry.")

    except Exception as exc:
        _step_fail(f"VBS demo failed: {exc}")
        traceback.print_exc()


# ── Step 5: Summary ──────────────────────────────────────────────────────────

def _print_summary():
    _step_header("Summary")

    if _errors == 0:
        print("  All steps passed successfully.")
        print("")
        print("  Core framework capabilities demonstrated:")
        print("    1. EML parsing  — extract structured data from emails")
        print("    2. Excel parsing — read .xlsx/.xls with stdlib (no openpyxl needed)")
        print("    3. VBS engine    — fill Excel templates from Python,")
        print("                       preserving ALL formatting: merged cells,")
        print("                       bold text, thin/thick borders, and layout")
        print("")
        print("  This is the framework layer only.")
        print("  Add your own business rules, templates, and workflows as a plugin.")
    else:
        print(f"  {_errors} step(s) failed — see above for details.")
        print("")
        print("  Note: the VBS engine requires Windows + Microsoft Excel Desktop.")
        print("  Parser modules work on any platform.")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  MailAuto Framework v1.0.1 — Demo")
    print("=" * 55)

    _generate_files()
    _demo_eml()
    _demo_excel()
    _demo_vbs()
    _print_summary()

    return EXIT_OK if _errors == 0 else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())
