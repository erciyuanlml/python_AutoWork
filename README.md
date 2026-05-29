# MailAuto Framework

<p align="center">
  <b>Fill Excel templates from Python — without losing formatting.</b><br>
  <em>Parse EML/Excel, generate VBS, drive Office COM. All on Windows, all from Python.</em>
</p>

<!-- Badges will go live after first push to GitHub -->
<!--
<p align="center">
  <a href="https://github.com/erciyuanlml/python_AutoWork/actions"><img src="https://github.com/erciyuanlml/python_AutoWork/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://pypi.org/project/mailauto-framework/"><img src="https://img.shields.io/pypi/v/mailauto-framework" alt="PyPI"></a>
  <a href="https://pypi.org/project/mailauto-framework/"><img src="https://img.shields.io/pypi/pyversions/mailauto-framework" alt="Python versions"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
</p>
-->

---

## What This Does

You have an Excel template with merged cells, corporate fonts, borders, and logos. You need to fill it with data from emails or spreadsheets — programmatically.

`openpyxl` strips the formatting. `pandas` can't handle merged cells. VBA is unmaintainable.

**MailAuto Framework** generates and executes VBScript through Excel COM — the same engine Excel itself uses. Your output is pixel-perfect.

```
  Python Data                           Excel Template                    Output
  ┌──────────────┐                      ┌──────────────┐                 ┌──────────────┐
  │ records,      │   build_cell_       │ [MERGED]     │    cscript      │ [MERGED]     │
  │ mappings,     │   mapping_vbs()     │  Title       │    .exe         │  Title       │
  │ cell values   │ ──────────────────► │  ┌──┬──┬──┐ │ ──────────────► │  ┌──┬──┬──┐ │
  │               │                     │  │  │  │  │ │                 │  │d1│d2│d3│ │
  └──────────────┘                      │  └──┴──┴──┘ │                 │  └──┴──┴──┘ │
                                        │  borders      │                 │  borders      │
                                        │  logos        │                 │  logos   OK   │
                                        └──────────────┘                 └──────────────┘
```

---

## Quick Start

```bash
pip install mailauto-framework[all]
```

### Parse an EML email

```python
from mail_auto_framework.parsers.eml import parse_eml_to_html, html_to_tables

html = parse_eml_to_html("incoming.eml")
tables = html_to_tables(html)

for row in tables[0]:
    print(row)  # ['Reference', 'Product', 'Qty', 'Weight']
```

### Parse an Excel file (zero extra deps for .xlsx)

```python
from mail_auto_framework.parsers.excel import parse_excel_file

rows = parse_excel_file("data.xlsx")
for row in rows:
    print(row)
```

### Fill a template via Excel COM

```python
from mail_auto_framework.vbs.template_engine import build_cell_mapping_vbs
from mail_auto_framework.vbs.executor import execute_vbs

vbs_path = build_cell_mapping_vbs(
    template_path="template.xlsx",
    output_path="output.xlsx",
    sheet_name="Sheet1",
    cell_values={"A1": "INV-001"},
    row_start=5,
    row_count=10,
    row_cell_map={"A": "product_id", "B": "description", "D": "price"},
    row_data=[
        {"product_id": "W-100", "description": "Widget", "price": 299.80},
    ],
)

execute_vbs(vbs_path)  # opens Excel, fills template, saves, closes
```

> **Requirements**: Windows 10/11, Python >= 3.10, Microsoft Excel Desktop for VBS execution. Parsers work on any platform.

---

## Full Demo

```bash
cd examples
py demo_parser.py
```

This single script generates its own template, sample data, parses both, and fills the template via VBS — all in one run. No external files needed.

---

## Why Not openpyxl?

| openpyxl | MailAuto Framework |
|----------|-------------------|
| Strips merged cells on write | ✅ Preserved |
| Loses cell formatting (borders, fonts) | ✅ Preserved |
| Removes images, logos, headers | ✅ Preserved |
| Cannot replicate complex templates | ✅ Pixel-perfect output |
| Cross-platform | Windows only (VBS/COM) |

The trade-off is clear: if you need cross-platform Excel writing, use openpyxl. If you need **the output to look exactly like the template**, use MailAuto Framework.

---

## Features

| Category | Details |
|----------|---------|
| **VBS Template Engine** | Cell-mapping DSL, row duplication, merge-cell preservation, multiline values, cscript.exe executor |
| **EML Parser** | HTML table extraction (BeautifulSoup or built-in fallback), charset chain (UTF-8/GB18030/GBK/Big5/Latin1) |
| **Excel Parser** | XLSX stdlib-only (zipfile+ElementTree), XLS via xlrd, shared strings, column-aware reads |
| **File Pipeline** | Directory scanning with format priority, record deduplication |
| **Config Loader** | YAML/JSON loading, deep merge, dot-notation access, schema validation |
| **GUI Utilities** | Tkinter OutputRedirector, WorkerThread with exception forwarding |
| **Error Handling** | Typed hierarchy: `MailAutoError` -> `ConfigError`, `ParserError`, `VbsError`, `TemplateError` |
| **Logging** | Structured, timestamped, optional RotatingFileHandler (10MB x 5), 3rd-party noise suppression |

---

## Architecture

```
mail_auto_framework/
├── vbs/              Output layer — the unique value
│   ├── template_engine.py    Cell-mapping -> VBS script
│   ├── executor.py           cscript.exe runner + cleanup
│   └── builder.py            VBS string escape, multiline values
│
├── parsers/          Input layer
│   ├── eml.py                EML -> HTML tables
│   ├── excel.py              XLSX (stdlib) / XLS (xlrd)
│   ├── base.py               Abstract parser interface
│   └── common.py             Row normalization, text cleaning
│
├── pipeline/         Processing layer
│   ├── discovery.py          Scan dirs, sort by priority
│   └── dedup.py              Drop duplicates across formats
│
├── config/           Configuration
│   ├── loader.py             YAML/JSON, deep merge, dot-notation
│   └── schema.py             Key/type validation
│
├── gui/              UI helpers
│   └── worker.py             OutputRedirector + WorkerThread
│
├── errors.py         Exception hierarchy
├── logging_setup.py  Structured logging
├── runtime.py        venv auto-detect, safe pause()
├── console_encoding.py  Windows UTF-8 console
├── utils.py          safe_int, safe_float
└── xlsx_reader.py    Read specific cells from .xlsx
```

---

## Plugin System

The framework is a **toolkit**, not an application. You write plugins on top of it:

```
your_automation/              Your repo (private or public)
├── rules/                    Business logic
│   ├── destinations/         Plugin modules (one per site/region)
│   ├── config/               YAML: cell mappings, regex patterns
│   ├── workflows/            Multi-step orchestration
│   └── templates/            .xlsx template files
├── cli.py                    Entry point
└── requirements.txt          mailauto-framework>=1.0.0
```

The framework imports nothing from your code. Your code imports the framework.

---

## Development

```bash
git clone https://github.com/erciyuanlml/python_AutoWork.git
cd python_AutoWork
pip install -e ".[dev]"
pytest tests/ -v         # 53 tests
```

CI runs on push via GitHub Actions (Windows, Python 3.11/3.12/3.13).

---

## Roadmap

| Milestone | Status |
|-----------|--------|
| VBS template engine + parsers + pipeline | ✅ v1.0 |
| Self-contained demo (generate template, parse, fill) | ✅ v1.0.1 |
| Word (DOCX) template engine via COM | 📋 v1.1 |
| Plugin registry via entry_points | 📋 v1.2 |
| Async pipeline | 📋 v2.0 |
| Web API (FastAPI) reference | 📋 v2.0 |

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Core rule: keep it generic — business logic belongs in plugin repos.

---

## License

MIT — see [LICENSE](LICENSE).
