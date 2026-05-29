# -*- coding: utf-8 -*-
"""MailAuto Framework -- reusable document automation infrastructure.

This package provides generic, business-agnostic components for building
document automation workflows on Windows:

- :mod:`~mail_auto_framework.errors` -- exception hierarchy
- :mod:`~mail_auto_framework.logging_setup` -- structured logging
- :mod:`~mail_auto_framework.config` -- YAML/JSON config loading
- :mod:`~mail_auto_framework.parsers` -- EML/Excel format parsers
- :mod:`~mail_auto_framework.pipeline` -- file discovery and dedup
- :mod:`~mail_auto_framework.vbs` -- VBS generation and execution
- :mod:`~mail_auto_framework.gui` -- Tkinter GUI utilities
- :mod:`~mail_auto_framework.freight_utils` -- optional freight/logistics helpers

Quick Start
-----------

.. code-block:: python

    from mail_auto_framework.parsers.eml import parse_eml_to_html, html_to_tables
    from mail_auto_framework.parsers.excel import parse_excel_file
    from mail_auto_framework.pipeline.discovery import get_input_files
    from mail_auto_framework.vbs.template_engine import build_cell_mapping_vbs

Plugin Architecture
-------------------

The framework is designed to be extended via plugins. Override base classes
in ``parsers.base``, ``config.schema``, and compose workflows from the
``pipeline`` and ``vbs`` modules.

``mail_auto_framework`` itself contains zero business logic -- it is a pure
automation toolkit. Your domain-specific rules, templates, and workflows
live in a separate plugin package.
"""

__version__ = "1.0.1"
