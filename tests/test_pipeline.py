# -*- coding: utf-8 -*-
"""Tests for mail_auto_framework pipeline."""
import pytest
from mail_auto_framework.pipeline.discovery import get_input_files
from mail_auto_framework.pipeline.dedup import deduplicate_records


class TestDeduplicateRecords:
    def test_no_duplicates(self):
        seen = set()
        records = [
            {"house_awb": "CN001"},
            {"house_awb": "CN002"},
        ]
        result = deduplicate_records(records, seen, "test.xlsx")
        assert len(result) == 2
        assert seen == {"CN001", "CN002"}

    def test_with_duplicates(self):
        seen = set()
        records = [
            {"house_awb": "CN001"},
            {"house_awb": "CN001"},
            {"house_awb": "CN002"},
        ]
        result = deduplicate_records(records, seen, "test.xlsx")
        assert len(result) == 2

    def test_custom_identity_fn(self):
        seen = set()
        records = [
            {"id": "A", "val": 1},
            {"id": "A", "val": 2},
            {"id": "B", "val": 3},
        ]
        result = deduplicate_records(records, seen, "test.xlsx",
                                      identity_fn=lambda r: r["id"])
        assert len(result) == 2
        assert seen == {"A", "B"}

    def test_preserves_seen_set(self):
        seen = {"EXISTING"}
        records = [{"house_awb": "CN001"}]
        deduplicate_records(records, seen, "test.xlsx")
        assert "EXISTING" in seen
        assert "CN001" in seen

    def test_empty_records(self):
        seen = set()
        assert deduplicate_records([], seen, "test.xlsx") == []

    def test_none_identity(self):
        seen = set()
        records = [{"house_awb": None}, {"house_awb": None}]
        result = deduplicate_records(records, seen, "test.xlsx")
        assert len(result) == 2
