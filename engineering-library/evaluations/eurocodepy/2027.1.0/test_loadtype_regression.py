"""Diagnostic regression probes for EurocodePy 2027.1.0.

These tests intentionally use strict xfail: the pinned release is expected to
exhibit the documented defects. If a future audited release fixes either
behaviour, XPASS(strict) makes the audit fail and forces review of this record.
"""
import pytest

from eurocodepy.ec1.combos import LoadType


@pytest.mark.xfail(
    strict=True,
    reason="v2027.1.0 LoadType.__str__ returns an int instead of str",
)
def test_load_type_string_conversion_returns_symbolic_name() -> None:
    assert str(LoadType.PERMANENT) == "PERMANENT"


@pytest.mark.xfail(
    strict=True,
    reason="v2027.1.0 LoadType.from_string passes the name to an int-valued Enum",
)
def test_load_type_from_string_accepts_symbolic_name() -> None:
    assert LoadType.from_string("PERMANENT") is LoadType.PERMANENT
