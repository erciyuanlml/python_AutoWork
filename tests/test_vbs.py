# -*- coding: utf-8 -*-
"""Tests for mail_auto_framework VBS utilities."""
import pytest
from mail_auto_framework.vbs.builder import vbs_escape, vbs_multiline_value


class TestVbsEscape:
    def test_simple_string(self):
        assert vbs_escape("hello") == "hello"

    def test_double_quotes(self):
        assert vbs_escape('say "hello"') == 'say ""hello""'

    def test_newline(self):
        assert vbs_escape("line1\nline2") == "line1 line2"

    def test_carriage_return(self):
        assert vbs_escape("line1\rline2") == "line1 line2"

    def test_null_byte(self):
        assert vbs_escape("hello\0world") == "helloworld"

    def test_none(self):
        assert vbs_escape(None) == ""

    def test_int(self):
        assert vbs_escape(42) == "42"


class TestVbsMultilineValue:
    def test_empty(self):
        assert vbs_multiline_value([]) == '""'

    def test_single_line(self):
        result = vbs_multiline_value(["hello"])
        assert 'Join(Array(' in result
        assert '"hello"' in result
        assert 'Chr(10)' in result

    def test_multiple_lines(self):
        result = vbs_multiline_value(["line1", "line2"])
        assert '"line1","line2"' in result

    def test_escapes_quotes_in_lines(self):
        result = vbs_multiline_value(['say "hi"'])
        assert 'say ""hi""' in result
