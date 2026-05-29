# -*- coding: utf-8 -*-
"""Optional freight/logistics domain helpers.

These functions provide air waybill (AWB) parsing, chargeable weight
calculation, and reference-code pattern matching. They are domain-specific
utilities — not part of the generic framwork core.

Import when you need them::

    from mail_auto_framework.freight_utils import calculate_chargeable_weight

If you are not working in freight/logistics, you can safely ignore this
module.
"""
import re


MASTER_AWB_PATTERN = re.compile(r"^\d{3}-\d{8}$")


def calculate_chargeable_weight(actual_weight, volume):
    """Chargeable weight = max(actual, floor(volume / 0.006 + 0.5)).

    Volume divisor 0.006 is the IATA standard for air freight (1 cbm = 167 kg).
    """
    try:
        aw = float(actual_weight or 0)
        vol = float(volume or 0)
    except (ValueError, TypeError):
        return 0

    volume_weight = vol / 0.006
    return max(aw, int(volume_weight + 0.5))


calculate_cw = calculate_chargeable_weight  # legacy alias


def parse_master_awb(master_awb: str | None) -> tuple[str, str]:
    """Split a master AWB like '172-05187744' into ('172', '0518 7744').

    Master AWB format: 3-digit airline prefix + 8-digit serial number.
    """
    if not master_awb:
        return "", ""

    clean = str(master_awb).replace("-", "")
    prefix = clean[:3] if len(clean) >= 3 else ""
    suffix = clean[3:11] if len(clean) >= 11 else ""
    display = f"{suffix[:4]} {suffix[4:]}" if len(suffix) == 8 else suffix
    return prefix, display


def format_master_awb_for_display(master_awb: str | None) -> str:
    """Format a master AWB like '172-05187744' into '172-0518 7744'."""
    if not master_awb:
        return ""

    clean = str(master_awb).strip()
    if "-" in clean:
        prefix, suffix = clean.split("-", 1)
    else:
        prefix, suffix = clean[:3], clean[3:]

    suffix = suffix.replace(" ", "")
    if len(suffix) == 8:
        suffix = f"{suffix[:4]} {suffix[4:]}"
    return f"{prefix}-{suffix}" if prefix and suffix else clean


def is_master_awb(value: str) -> bool:
    """Return whether *value* matches a master AWB format (NNN-NNNNNNNN)."""
    return bool(value and MASTER_AWB_PATTERN.match(value))


def is_house_awb(value: str) -> bool:
    """Return whether *value* looks like a house AWB (CN... or E...)."""
    return bool(value and (value.startswith("CN") or value.upper().startswith("E")))
