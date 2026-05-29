# -*- coding: utf-8 -*-
"""Configuration schema validation."""
from typing import Any


class ConfigSchema:
    """Validate a config dict against a schema definition.

    Usage::

        schema = ConfigSchema(
            required={"destinations": dict},
            optional={"default_flight": str},
        )
        errors = schema.validate(config_data)
    """

    def __init__(self, required: dict[str, type] | None = None, optional: dict[str, type] | None = None):
        self._required = required or {}
        self._optional = optional or {}

    def validate(self, data: dict) -> list[str]:
        """Return a list of error messages. An empty list means the config is valid."""
        errors: list[str] = []

        for key, expected_type in self._required.items():
            if key not in data:
                errors.append(f"Missing required key: {key}")
            elif not isinstance(data[key], expected_type):
                errors.append(f"Key '{key}' expected {expected_type.__name__}, got {type(data[key]).__name__}")

        for key, expected_type in self._optional.items():
            if key in data and not isinstance(data[key], expected_type):
                errors.append(f"Key '{key}' expected {expected_type.__name__}, got {type(data[key]).__name__}")

        return errors

    @staticmethod
    def require_keys(data: dict, keys: list[str]) -> list[str]:
        """Check that all *keys* exist in *data*. Return a list of missing key names."""
        return [k for k in keys if k not in data]


def require_strings(data: dict, keys: list[str]) -> list[str]:
    """Check that all *keys* in *data* are non-empty strings."""
    errors: list[str] = []
    for key in keys:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"Key '{key}' must be a non-empty string")
    return errors
