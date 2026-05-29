# -*- coding: utf-8 -*-
"""Record deduplication for input pipelines."""
import logging

logger = logging.getLogger(__name__)


def deduplicate_records(records: list, seen_keys: set, source_file: str, identity_fn=None) -> list:
    """Drop duplicate records when the same batch exists in multiple formats.

    Args:
        records: Parsed record dicts.
        seen_keys: Set of record identity keys already seen (mutated in-place).
        source_file: Filename for logging when a duplicate is skipped.
        identity_fn: Callable that returns a stable identity key for a record.
                     Required if records are not dicts or use a non-default key.

    Returns:
        List of records that are not yet in *seen_keys*.
    """
    if identity_fn is None:
        identity_fn = _default_identity

    unique_records = []
    for record in records:
        record_key = identity_fn(record)
        if record_key and record_key in seen_keys:
            logger.info("Skipping duplicate record: %s | source: %s", record_key, source_file)
            continue
        if record_key:
            seen_keys.add(record_key)
        unique_records.append(record)

    return unique_records


def _default_identity(record) -> str | None:
    """Return a default dedup key from a record dict."""
    if isinstance(record, dict):
        return record.get("id") or record.get("house_awb") or record.get("key")
    return None
