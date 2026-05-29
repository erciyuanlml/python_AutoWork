# Quick Start Guide

## Installation

```bash
pip install mailauto-framework[all]
```

## 5-Minute Walkthrough

### 1. Parse an EML File

```python
from mail_auto_framework.parsers.eml import parse_eml_to_html, html_to_tables

html = parse_eml_to_html("email.eml")
tables = html_to_tables(html)
for i, table in enumerate(tables):
    print(f"Table {i + 1}:")
    for row in table:
        print(f"  {row}")
```

### 2. Parse an Excel File

```python
from mail_auto_framework.parsers.excel import parse_excel_file

rows = parse_excel_file("data.xlsx")
for row in rows:
    print(row)
```

### 3. Build a VBS Template Filler

```python
from mail_auto_framework.vbs.template_engine import build_cell_mapping_vbs

vbs_path = build_cell_mapping_vbs(
    template_path="template.xlsx",
    output_path="output.xlsx",
    sheet_name="Sheet1",
    cell_values={"A1": "Hello World"},
    row_start=3,
    row_count=10,
    row_cell_map={"A": "id", "B": "name"},
    row_data=[
        {"id": "1", "name": "Alice"},
        {"id": "2", "name": "Bob"},
    ],
)
```

### 4. Execute the VBS Script

```python
from mail_auto_framework.vbs.executor import execute_vbs

execute_vbs(vbs_path)
print("Done! Check output.xlsx")
```

### 5. Scan a Directory for Files

```python
from mail_auto_framework.pipeline.discovery import get_input_files

files = get_input_files("./input", supported_extensions=(".xlsx", ".eml"))
for f in files:
    print(f)
```

### 6. Deduplicate Records

```python
from mail_auto_framework.pipeline.dedup import deduplicate_records

seen = set()
all_records = [
    {"id": "REC-001", "value": "First"},
    {"id": "REC-002", "value": "Second"},
    {"id": "REC-001", "value": "First (dup)"},
]
unique = deduplicate_records(all_records, seen, "source.xlsx",
                              identity_fn=lambda r: r.get("id"))
print(len(unique))  # 2
```

## Next Steps

- Read the full [README](../README.md)
- Browse the [examples](../examples/)
- Configure your own YAML rules following [demo_config.yaml](../examples/demo_config.yaml)
