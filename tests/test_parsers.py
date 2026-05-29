# -*- coding: utf-8 -*-
"""Tests for mail_auto_framework parsers."""
import os
import pytest
from mail_auto_framework.parsers.base import BaseParser
from mail_auto_framework.parsers.common import (
    clean_cell_text,
    normalize_row,
    rows_to_text,
)
from mail_auto_framework.freight_utils import is_master_awb, is_house_awb


class TestBaseParser:
    def test_cannot_instantiate(self):
        with pytest.raises(TypeError):
            BaseParser()

    def test_concrete_parser(self):
        class MyParser(BaseParser):
            @property
            def supported_extensions(self):
                return (".txt",)

            def parse(self, file_path):
                return []

        p = MyParser()
        assert p.can_handle(".txt")
        assert p.can_handle(".TXT")
        assert not p.can_handle(".xlsx")


class TestCleanCellText:
    def test_whitespace(self):
        assert clean_cell_text("  hello   world  ") == "hello world"

    def test_newlines(self):
        assert clean_cell_text("hello\nworld\tagain") == "hello world again"

    def test_none(self):
        assert clean_cell_text(None) == ""

    def test_number(self):
        assert clean_cell_text(42) == "42"


class TestNormalizeRow:
    def test_basic(self):
        assert normalize_row(["a", " b ", None, 42]) == ["a", "b", "None", "42"]


class TestRowsToText:
    def test_basic(self):
        rows = [["hello", "world"], ["foo", "bar"]]
        assert rows_to_text(rows) == "hello world foo bar"

    def test_empty_cells_skipped(self):
        rows = [["hello", "", "world"]]
        assert rows_to_text(rows) == "hello  world"


class TestMasterAWBDetection:
    def test_valid(self):
        assert is_master_awb("172-05187744")
        assert is_master_awb("020-50510692")

    def test_invalid(self):
        assert not is_master_awb("hello")
        assert not is_master_awb("123-456")  # too short
        assert not is_master_awb(None)
        assert not is_master_awb("")


class TestHouseAWBDetection:
    def test_valid(self):
        assert is_house_awb("CN12345678")
        assert is_house_awb("E12345678")

    def test_invalid(self):
        assert not is_house_awb("ABC123")
        assert not is_house_awb(None)
        assert not is_house_awb("")
