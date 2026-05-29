# Internal Deployment Guide

## For End Users (Colleagues)

### First-Time Setup

1. Install Python 3.10+ from https://python.org
   - **Check "Add Python to PATH" during installation.**

2. Copy this entire `deploy/` folder to your computer.

3. Place your template files in `deploy/templates/`
   - Supported formats: `.xlsx`, `.xls`

4. Place input files in `deploy/input/`
   - Supported formats: `.xlsx`, `.xls`, `.eml`

5. Edit `deploy/configs/config.yaml` (copy from `config.example.yaml`):
   - Set `company_name` to your company name
   - Adjust folder paths if needed

6. Run the framework:
   - Double-click `deploy/run.bat`

### Daily Use

1. Drop input files into `deploy/input/`
2. Double-click `deploy/run.bat`
3. Find output in `deploy/output/`

### Error Messages

| Message | Meaning | Fix |
|---------|---------|-----|
| "Python is not installed" | Python missing | Install Python 3.10+ |
| "No template files found" | Templates missing | Put .xlsx files in `deploy/templates/` |
| "cscript.exe not found" | Windows Script Host missing | Rare — reinstall Windows or enable WSH |
| "VBS execution failed" | Excel protected view | Open template in Excel, click "Enable Editing", close, retry |
| "Excel not found" | No Excel Desktop | Install Microsoft Excel Desktop edition |

## For Developers (Framework Contributors)

See [CONTRIBUTING.md](../CONTRIBUTING.md) and the [Quick Start guide](../docs/quickstart.md).
