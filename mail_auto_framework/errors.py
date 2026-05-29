# -*- coding: utf-8 -*-
"""Exception hierarchy for the MailAuto framework."""


class MailAutoError(Exception):
    """Base exception for all framework errors."""


class ConfigError(MailAutoError):
    """Configuration loading or validation failure."""


class ParserError(MailAutoError):
    """File parsing failure."""


class EmlParseError(ParserError):
    """EML file parsing failure."""


class ExcelParseError(ParserError):
    """Excel file parsing failure."""


class TemplateError(MailAutoError):
    """Template missing or invalid cell mapping."""


class VbsError(MailAutoError):
    """VBS script execution failure."""


class WorkflowError(MailAutoError):
    """Workflow execution failure."""


class ArchiveError(MailAutoError):
    """Archive operation failure."""
