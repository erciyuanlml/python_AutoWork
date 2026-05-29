# MailAuto Framework v1.0.1

*DX-focused patch release — May 2026*

## Highlights

v1.0.1 makes the developer experience significantly better:

- **Self-contained demo** — `py examples/demo_parser.py` generates its own template, sample data, and fills the template in one run. No external files required.
- **Clean public API** — Freight/logistics domain helpers moved to `mail_auto_framework.freight_utils`. Core `utils.py` and `parsers/common.py` are now truly generic.
- **README rewritten** — VBS template engine centered. New tagline: "Fill Excel templates from Python — without losing formatting."
- **Internal deployment ready** — `deploy/` folder with batch launcher, config template, and colleague-friendly error messages.

## Changes from v1.0.0

### Added
- `mail_auto_framework.freight_utils` — isolated module for AWB parsing and chargeable weight math
- `examples/_xlsx_builder.py` — stdlib-only .xlsx generator (no openpyxl)
- `deploy/` — ready-to-distribute folder structure for internal use
- `CHANGELOG.md`

### Changed
- `mail_auto_framework.utils` — only `safe_int`, `safe_float` (freight functions moved out)
- `mail_auto_framework.parsers.common` — removed AWB pattern matching
- README: VBS-centric, reordered, badges hidden until push
- Demo: PASS/FAIL per step, non-zero exit, handles non-Windows gracefully

### Fixed
- `examples/demo_parser.py` no longer silently reports "Demo complete" on failures
- `sys.path` hack removed from demo
- `mail_auto_framework.config/__init__.py` exports `ConfigLoader` properly

## Installation

```bash
pip install mailauto-framework[all]
```

## Full Release Notes

See [CHANGELOG.md](CHANGELOG.md).
