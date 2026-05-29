# Changelog

All notable changes to MailAuto Framework.

## v1.0.1 (2026-05-29)

### Added
- Self-contained demo (`examples/demo_parser.py`) that generates its own template and sample data
- `examples/_xlsx_builder.py` — generate valid .xlsx files from Python stdlib (no openpyxl)
- `mail_auto_framework.freight_utils` — isolated freight/logistics domain helpers
- `examples/demo_data/sample.xlsx` — auto-generated sample for Excel parser demo
- `examples/demo_data/template_demo.xlsx` — auto-generated template with merged cells, borders, bold formatting

### Changed
- **README rewritten**: VBS engine centered, new tagline, reordered sections, dead badges removed
- **`mail_auto_framework.utils`**: narrowed to truly generic `safe_int` / `safe_float`
- **`mail_auto_framework.parsers.common`**: removed AWB pattern matching — moved to `freight_utils`
- **`mail_auto_framework/__init__.py`**: version bumped to 1.0.1, added `freight_utils` docs
- Demo now reports PASS/FAIL per step with non-zero exit code on errors
- Demo gracefully handles non-Windows and missing Excel scenarios

### Removed
- Freight/aviation residue from core public API (`utils.py`, `parsers/common.py`)
- Dead badge links from README (to be activated post-push)
- `sys.path.insert()` hack from demo — uses proper package imports

## v1.0.0 (2026-05-28)

### Added
- Initial public release
- EML parser with multi-charset support
- Excel parser (XLSX stdlib, XLS via xlrd)
- VBS template engine with cell-mapping DSL
- cscript.exe executor with cleanup
- File discovery pipeline with deduplication
- YAML/JSON config loader with deep merge
- Tkinter GUI utilities (OutputRedirector, WorkerThread)
- Typed exception hierarchy
- 53 unit tests
- CI via GitHub Actions (Windows, Python 3.11/3.12/3.13)
