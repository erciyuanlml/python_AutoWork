# -*- coding: utf-8 -*-
"""YAML/JSON configuration loader with validation and deep merging."""
import json
import os
from typing import Any

from ..errors import ConfigError

try:
    import yaml as _yaml  # type: ignore

    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False


def load_yaml_file(path: str) -> dict:
    """Load a YAML file and return the parsed dict."""
    if not _HAS_YAML:
        raise ConfigError("PyYAML is required for YAML config files. Install with: pip install pyyaml")

    if not os.path.exists(path):
        raise ConfigError(f"Config file not found: {path}")

    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = _yaml.safe_load(handle)
        return data if isinstance(data, dict) else {}
    except _yaml.YAMLError as exc:
        raise ConfigError(f"YAML parse error in {path}: {exc}") from exc


def load_json_file(path: str) -> dict:
    """Load a JSON file and return the parsed dict."""
    if not os.path.exists(path):
        raise ConfigError(f"Config file not found: {path}")

    with open(path, "r", encoding="utf-8") as handle:
        try:
            data = json.load(handle)
        except json.JSONDecodeError as exc:
            raise ConfigError(f"JSON parse error in {path}: {exc}") from exc

    return data if isinstance(data, dict) else {}


def deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge *override* into *base*. Returns a new dict."""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


class ConfigLoader:
    """Load and merge multiple YAML/JSON config files.

    Usage::

        loader = ConfigLoader(["defaults.yaml", "overrides.yaml"])
        config = loader.load()
        print(loader.get("templates.invoice.cell_mappings.A1"))
    """

    def __init__(self, config_paths: list[str]):
        self._paths = config_paths
        self._data: dict = {}

    def load(self) -> dict:
        """Load and merge all config files in order (later files override earlier)."""
        merged: dict = {}
        for path in self._paths:
            if not os.path.exists(path):
                continue

            ext = os.path.splitext(path)[1].lower()
            if ext in (".yaml", ".yml"):
                data = load_yaml_file(path)
            elif ext == ".json":
                data = load_json_file(path)
            else:
                raise ConfigError(f"Unsupported config format: {path}")

            merged = deep_merge(merged, data)

        self._data = merged
        return merged

    def get(self, key_path: str, default: Any = None) -> Any:
        """Access a nested key with dot notation, e.g. ``templates.invoice.name``."""
        node = self._data
        for part in key_path.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    @property
    def data(self) -> dict:
        return self._data
