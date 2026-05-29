# -*- coding: utf-8 -*-
"""Generate demo .xlsx files from Python stdlib only -- no openpyxl required.

Creates a valid Excel workbook with merged cells, formatting, and borders
so developers can see the VBS template engine's main value: preserving
complex template formatting while filling in data.
"""
import zipfile
from xml.etree.ElementTree import Element, SubElement, tostring, register_namespace


NS_SPREADSHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
NS_CONTENT = "http://schemas.openxmlformats.org/package/2006/content-types"

register_namespace("", NS_SPREADSHEET)
register_namespace("r", NS_REL)


def _qname(tag):
    return f"{{{NS_SPREADSHEET}}}{tag}"


def _el(tag, attrib=None, text=None):
    """Create an XML element, optionally with text content."""
    e = Element(tag, attrib or {})
    if text is not None:
        e.text = str(text)
    return e


def _sub(parent, tag, attrib=None, text=None):
    """Add a sub-element, optionally with text content."""
    e = SubElement(parent, tag, attrib or {})
    if text is not None:
        e.text = str(text)
    return e


def _xml_bytes(el):
    return b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + tostring(el, "utf-8")


def generate_demo_template(output_path: str) -> None:
    """Generate a template .xlsx with merged cells, bold title and borders.

    Sheet layout::

        A1:C1  [INVOICE -- merged, bold, 14pt]
        A2:C2  [Item | Description | Price]  (headers with thin borders)
        A3:C3  (empty -- row duplication target)
    """
    # --- styles.xml: font 0=normal, font 1=bold14pt, border 0=none, border 1=thin ---
    styles_xml = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        b'<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<fonts count="2">'
        b'<font><sz val="11"/><name val="Calibri"/></font>'
        b'<font><b/><sz val="14"/><name val="Calibri"/><color rgb="FF1F3864"/></font>'
        b'</fonts>'
        b'<fills count="2">'
        b'<fill><patternFill patternType="none"/></fill>'
        b'<fill><patternFill patternType="gray125"/></fill>'
        b'</fills>'
        b'<borders count="2">'
        b'<border><left/><right/><top/><bottom/><diagonal/></border>'
        b'<border>'
        b'<left style="thin"><color auto="1"/></left>'
        b'<right style="thin"><color auto="1"/></right>'
        b'<top style="thin"><color auto="1"/></top>'
        b'<bottom style="thin"><color auto="1"/></bottom>'
        b'<diagonal/>'
        b'</border>'
        b'</borders>'
        b'<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        b'<cellXfs count="3">'
        b'<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        b'<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
        b'<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
        b'</cellXfs>'
        b'</styleSheet>'
    )

    # --- sharedStrings.xml ---
    shared_strings_xml = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        b'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="4" uniqueCount="4">'
        b'<si><t>INVOICE</t></si>'
        b'<si><t>Item</t></si>'
        b'<si><t>Description</t></si>'
        b'<si><t>Price</t></si>'
        b'</sst>'
    )

    # --- sheet1.xml ---
    worksheet = _el(_qname("worksheet"))

    merge_cells = _sub(worksheet, _qname("mergeCells"), {"count": "1"})
    _sub(merge_cells, _qname("mergeCell"), {"ref": "A1:C1"})

    sheet_data = _sub(worksheet, _qname("sheetData"))

    # Row 1: merged title with bold style
    r1 = _sub(sheet_data, _qname("row"), {"r": "1"})
    c_a1 = _sub(r1, _qname("c"), {"r": "A1", "s": "1", "t": "s"})
    _sub(c_a1, _qname("v"), text="0")
    _sub(r1, _qname("c"), {"r": "B1", "s": "1"})
    _sub(r1, _qname("c"), {"r": "C1", "s": "1"})

    # Row 2: header labels with border style
    r2 = _sub(sheet_data, _qname("row"), {"r": "2"})
    for col, si in [("A", "1"), ("B", "2"), ("C", "3")]:
        c = _sub(r2, _qname("c"), {"r": f"{col}2", "s": "2", "t": "s"})
        _sub(c, _qname("v"), text=si)

    # Row 3: empty template row (VBS engine will copy+fill this)
    r3 = _sub(sheet_data, _qname("row"), {"r": "3"})
    for col in ["A", "B", "C"]:
        _sub(r3, _qname("c"), {"r": f"{col}3", "s": "2"})

    sheet_xml = _xml_bytes(worksheet)

    # --- workbook.xml ---
    wb = _el(_qname("workbook"))
    sheets = _sub(wb, _qname("sheets"))
    _sub(sheets, _qname("sheet"), {"name": "Sheet1", "sheetId": "1", f"{{{NS_REL}}}id": "rId1"})
    workbook_xml = _xml_bytes(wb)

    # --- workbook.xml.rels ---
    rels = _el("Relationships", {"xmlns": NS_PKG})
    _sub(rels, "Relationship", {"Id": "rId1", "Type": f"{NS_REL}/worksheet", "Target": "worksheets/sheet1.xml"})
    rels_xml = _xml_bytes(rels)

    # --- root .rels ---
    root_rels = _el("Relationships", {"xmlns": NS_PKG})
    _sub(root_rels, "Relationship", {"Id": "rId1", "Type": f"{NS_REL}/officeDocument", "Target": "xl/workbook.xml"})
    root_rels_xml = _xml_bytes(root_rels)

    # --- [Content_Types].xml ---
    ct = _el("Types", {"xmlns": NS_CONTENT})
    _sub(ct, "Default", {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    _sub(ct, "Default", {"Extension": "xml", "ContentType": "application/xml"})
    _sub(ct, "Override", {"PartName": "/xl/workbook.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"})
    _sub(ct, "Override", {"PartName": "/xl/worksheets/sheet1.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"})
    _sub(ct, "Override", {"PartName": "/xl/styles.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"})
    _sub(ct, "Override", {"PartName": "/xl/sharedStrings.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"})
    content_types_xml = _xml_bytes(ct)

    # --- Assemble ZIP ---
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", root_rels_xml)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
        zf.writestr("xl/styles.xml", styles_xml)
        zf.writestr("xl/sharedStrings.xml", shared_strings_xml)


def generate_sample_data_xlsx(output_path: str) -> None:
    """Generate a simple data .xlsx for the Excel parser demo.

    Contains::

        Item,Description,Qty,Price
        W-100,Widget Alpha,5,12.50
        W-200,Widget Beta,3,8.00
        W-300,Gadget Gamma,10,25.30
    """
    # --- sharedStrings.xml ---
    full_sst = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        b'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="8" uniqueCount="8">'
        b'<si><t>Item</t></si>'
        b'<si><t>Description</t></si>'
        b'<si><t>Qty</t></si>'
        b'<si><t>Price</t></si>'
        b'<si><t>W-100</t></si>'
        b'<si><t>Widget Alpha</t></si>'
        b'<si><t>W-200</t></si>'
        b'<si><t>Widget Beta</t></si>'
        b'</sst>'
    )

    # --- sheet1.xml ---
    worksheet = _el(_qname("worksheet"))
    sheet_data = _sub(worksheet, _qname("sheetData"))

    rows_data = [
        [("s", 0), ("s", 1), ("s", 2), ("s", 3)],
        [("s", 4), ("s", 5), ("n", 5), ("n", 12.50)],
        [("s", 6), ("s", 7), ("n", 3), ("n", 8.00)],
        [("inlineStr", "W-300"), ("inlineStr", "Gadget Gamma"), ("n", 10), ("n", 25.30)],
    ]

    for row_idx, cells in enumerate(rows_data, start=1):
        r_el = _sub(sheet_data, _qname("row"), {"r": str(row_idx)})
        for col_idx, (ct, val) in enumerate(cells):
            col_letter = "ABCD"[col_idx]
            ref = f"{col_letter}{row_idx}"
            c_el = _sub(r_el, _qname("c"), {"r": ref})
            if ct == "s":
                c_el.set("t", "s")
                _sub(c_el, _qname("v"), text=str(val))
            elif ct == "inlineStr":
                c_el.set("t", "inlineStr")
                is_el = _sub(c_el, _qname("is"))
                _sub(is_el, _qname("t"), text=str(val))
            else:
                _sub(c_el, _qname("v"), text=str(val))

    sheet_xml = _xml_bytes(worksheet)

    # --- workbook.xml ---
    wb = _el(_qname("workbook"))
    sheets = _sub(wb, _qname("sheets"))
    _sub(sheets, _qname("sheet"), {"name": "Data", "sheetId": "1", f"{{{NS_REL}}}id": "rId1"})
    workbook_xml = _xml_bytes(wb)

    # --- relationships ---
    rels = _el("Relationships", {"xmlns": NS_PKG})
    _sub(rels, "Relationship", {"Id": "rId1", "Type": f"{NS_REL}/worksheet", "Target": "worksheets/sheet1.xml"})
    rels_xml = _xml_bytes(rels)

    root_rels = _el("Relationships", {"xmlns": NS_PKG})
    _sub(root_rels, "Relationship", {"Id": "rId1", "Type": f"{NS_REL}/officeDocument", "Target": "xl/workbook.xml"})
    root_rels_xml = _xml_bytes(root_rels)

    # --- styles (minimal) ---
    styles_xml = (
        b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        b'<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        b'<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
        b'<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
        b'<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        b'<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        b'<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
        b'</styleSheet>'
    )

    # --- [Content_Types].xml ---
    ct = _el("Types", {"xmlns": NS_CONTENT})
    _sub(ct, "Default", {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    _sub(ct, "Default", {"Extension": "xml", "ContentType": "application/xml"})
    _sub(ct, "Override", {"PartName": "/xl/workbook.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"})
    _sub(ct, "Override", {"PartName": "/xl/worksheets/sheet1.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"})
    _sub(ct, "Override", {"PartName": "/xl/styles.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"})
    _sub(ct, "Override", {"PartName": "/xl/sharedStrings.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"})
    content_types_xml = _xml_bytes(ct)

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", root_rels_xml)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)
        zf.writestr("xl/styles.xml", styles_xml)
        zf.writestr("xl/sharedStrings.xml", full_sst)
