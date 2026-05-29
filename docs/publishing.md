# PyPI Publishing Guide

## Prerequisites

1. Create a PyPI account: https://pypi.org/account/register/
2. Create an API token: https://pypi.org/manage/account/token/
   - Scope: "Entire account" or "Upload to mailauto-framework"
3. Save the token (shown only once)

## Build

```bash
cd D:\mailauto-framework

# Ensure build tools
py -m pip install --upgrade build twine

# Remove old dist
Remove-Item -LiteralPath dist\ -Recurse -Force -ErrorAction SilentlyContinue

# Build wheel + sdist
py -m build
```

Output:
```
dist/
├── mailauto_framework-1.0.0-py3-none-any.whl
└── mailauto_framework-1.0.0.tar.gz
```

## Upload

```bash
# Set token
$env:TWINE_USERNAME = "__token__"
$env:TWINE_PASSWORD = "pypi-xxxxxxxxxxxx"

# Upload
py -m twine upload dist/*

# Or: test PyPI first
py -m twine upload --repository testpypi dist/*
```

## Verify Installation

```bash
# Fresh environment
py -m venv C:\tmp\test_mailauto
C:\tmp\test_mailauto\Scripts\python -m pip install mailauto-framework[all]

# Test import
C:\tmp\test_mailauto\Scripts\python -c "import mail_auto_framework; print(mail_auto_framework.__version__)"

# Test all subpackages
C:\tmp\test_mailauto\Scripts\python -c "
from mail_auto_framework.errors import MailAutoError
from mail_auto_framework.utils import calculate_cw
from mail_auto_framework.config import ConfigLoader
from mail_auto_framework.parsers import BaseParser
from mail_auto_framework.pipeline import get_input_files
from mail_auto_framework.vbs import vbs_escape
from mail_auto_framework.gui import OutputRedirector
print('All imports OK')
"
```

## For Future Releases

```bash
# 1. Update version in pyproject.toml and mail_auto_framework/__init__.py
# 2. Update CHANGELOG.md
# 3. Rebuild
py -m build

# 4. Tag and push
git tag -a v1.1.0 -m "v1.1.0: Word template engine"
git push origin v1.1.0

# 5. Upload
py -m twine upload dist/*
```
