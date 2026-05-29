# Contributing to MailAuto Framework

Thank you for your interest in contributing!

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a virtual environment and install dev dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

4. Run the tests:

```bash
pytest tests/ -v
```

## Code Style

- Python 3.10+ with type hints
- UTF-8 encoding throughout
- Follow existing patterns in the codebase
- Keep the framework business-agnostic -- no domain-specific logic

## Pull Request Process

1. Create a feature branch from `main`
2. Add tests for new functionality
3. Ensure all tests pass
4. Update documentation if needed
5. Submit a PR with a clear description

## What Belongs in This Repo

- **YES**: Generic parsers, VBS engine, config loading, pipeline utilities, GUI helpers
- **NO**: Business rules, customer-specific templates, company names, real-world data, proprietary logic

If your contribution adds business-specific behavior, it should be a separate plugin package that depends on `mailauto-framework`.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
