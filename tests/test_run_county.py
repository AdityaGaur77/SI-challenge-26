"""Tests for the 3.6 one-command county runner. Hermetic: no network, no live data."""
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import run_county as rc


def test_tag_slug_validation():
    assert rc.valid_tag("Harris") == "harris"
    assert rc.valid_tag(" Harris_TX ") == "harris_tx"
    with pytest.raises(ValueError):
        rc.valid_tag("harris county!")
    with pytest.raises(ValueError):
        rc.valid_tag("x")
    with pytest.raises(ValueError):
        rc.valid_tag("a" * 33)


def test_fips5_zero_fills_and_validates():
    assert rc.fips5("48201") == "48201"
    with pytest.raises(ValueError):
        rc.fips5("4820A")
    with pytest.raises(ValueError):
        rc.fips5("abc")
    # a 4-digit county FIPS zero-fills instead of corrupting zfill semantics
    assert rc.fips5("7001") == "07001"
    # whitespace-padded input is sanitized, not crashed on
    assert rc.fips5(" 48201 ") == "48201"


def test_tripod_rule_is_fixed_and_centered():
    pts = rc.tripod(37.65, -121.91)
    assert [p[2] for p in pts] == ["center", "ne", "sw"]
    assert pts[0][:2] == (37.65, -121.91)
    assert pts[1][0] == round(37.65 + rc.TRIPOD_OFFSET, 4)
    assert pts[1][1] == round(-121.91 + rc.TRIPOD_OFFSET, 4)
    assert pts[2][0] == round(37.65 - rc.TRIPOD_OFFSET, 4)
    assert pts[2][1] == round(-121.91 - rc.TRIPOD_OFFSET, 4)
