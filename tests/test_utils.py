# -*- coding: utf-8 -*-
"""Tests for mail_auto_framework utilities."""
import pytest
from mail_auto_framework.utils import safe_int, safe_float
from mail_auto_framework.freight_utils import (
    calculate_cw,
    parse_master_awb,
    format_master_awb_for_display,
)


class TestCalculateCW:
    def test_basic_chargeable_weight(self):
        assert calculate_cw(100, 0.3) == 100  # actual > volume
        assert calculate_cw(10, 0.6) == 100   # volume weight = 100

    def test_equal_weights(self):
        assert calculate_cw(50, 0.3) == 50     # 50 vs 50, actual wins

    def test_volume_zero(self):
        assert calculate_cw(100, 0) == 100

    def test_weight_zero(self):
        assert calculate_cw(0, 0.6) == 100     # 0 vs 100

    def test_both_zero(self):
        assert calculate_cw(0, 0) == 0

    def test_none_values(self):
        assert calculate_cw(None, None) == 0
        assert calculate_cw(100, None) == 100

    def test_invalid_strings(self):
        assert calculate_cw("abc", "xyz") == 0

    def test_rounding_up(self):
        # 0.006 * 100.1 = 0.6006, volume weight = 100.1, floor_half_up = 100
        assert calculate_cw(0, 0.6006) == 100
        # 0.006 * 100.5 = 0.603, volume weight = 100.5, floor_half_up = 101
        assert calculate_cw(0, 0.603) == 101


class TestParseMasterAWB:
    def test_standard_format(self):
        assert parse_master_awb("172-05187744") == ("172", "0518 7744")
        assert parse_master_awb("020-50510692") == ("020", "5051 0692")

    def test_without_dash(self):
        assert parse_master_awb("17205187744") == ("172", "0518 7744")

    def test_short_awb(self):
        assert parse_master_awb("123-45678") == ("123", "")  # < 11 chars, suffix truncated

    def test_none(self):
        assert parse_master_awb(None) == ("", "")

    def test_empty(self):
        assert parse_master_awb("") == ("", "")


class TestFormatMasterAWB:
    def test_with_dash(self):
        assert format_master_awb_for_display("172-05187744") == "172-0518 7744"

    def test_without_dash(self):
        assert format_master_awb_for_display("17205187744") == "172-0518 7744"

    def test_empty(self):
        assert format_master_awb_for_display("") == ""

    def test_none(self):
        assert format_master_awb_for_display(None) == ""


class TestSafeInt:
    def test_valid(self):
        assert safe_int("42") == 42
        assert safe_int(42) == 42
        assert safe_int("42.7") == 42

    def test_invalid(self):
        assert safe_int("abc") == 0
        assert safe_int(None) == 0

    def test_custom_default(self):
        assert safe_int("abc", -1) == -1


class TestSafeFloat:
    def test_valid(self):
        assert safe_float("42.5") == 42.5
        assert safe_float(42.5) == 42.5

    def test_invalid(self):
        assert safe_float("abc") == 0.0
        assert safe_float(None) == 0.0

    def test_custom_default(self):
        assert safe_float("abc", -1.0) == -1.0
