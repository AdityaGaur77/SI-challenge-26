"""Tests for the 3.2 emPOWER-vs-census audit. Hermetic: synthetic joins, no network."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import empower_audit as ea


def acs_frame():
    idx = ["94501", "94502"]
    return pd.DataFrame({
        "Zip_Code": idx, "NAME": ["ZCTA5 94501", "ZCTA5 94502"],
        "B01001_001E": [100_000, 200_000], "B18101_001E": [98_000, 196_000],
        # male 65+ + female 65+ cells (sum = 20,000 each ZIP)
        **{v: [1_000, 2_000] for v in ea.AGE65},
        # civilian noninst 65+ cells (sum = 19,000)
        **{v: [4_750, 9_500] for v in ea.NONINST_65},
        # 65+ with disability cells (sum = 1,900 = 10% of noninst 65+)
        **{v: [475, 950] for v in ea.DIS_65},
        # any-age with-disability cells (sum = 9,500 = 10% of noninst pop)
        **{v: [np.nan] * 2 for v in ea.DIS_ALL if v not in ea.DIS_65},
        **{v: [475, 950] for v in ea.DIS_ALL if v in ea.DIS_65},
    })


def emp_frame():
    return pd.DataFrame({
        "Zip_Code": ["94501", "94502"],
        "Medicare_Benes": [15_000, 30_000],
        "Power_Dependent_Devices_DME": [500, 600],
        "O2_Services_Any_DME": [100, 120],
        "Any_Healthcare_Srvc_Any_DME": [300, 400],
    })


def test_audit_joins_and_computes_descriptive_columns():
    m = ea.audit(emp_frame(), acs_frame())
    assert list(m["Zip_Code"]) == ["94501", "94502"]
    assert m.loc[0, "pop_65plus"] == pytest.approx(12_000)   # 12 ACS cells, 1,000 each
    assert m.loc[0, "share_65plus"] == pytest.approx(0.12)
    assert m.loc[0, "medicare_share_of_65plus"] == pytest.approx(1.25)   # <65 disabled covered too
    assert m.loc[0, "dis_rate_65plus"] == pytest.approx(0.1)
    assert m.loc[0, "devices_per_1k_medicare"] == pytest.approx(500 / 15_000 * 1000)
    assert m.loc[1, "devices_per_1k_medicare"] == pytest.approx(600 / 30_000 * 1000)


def test_flag_marks_low_and_high_density_tails():
    m = pd.DataFrame({
        "Zip_Code": ["11111", "22222", "33333"],
        "Medicare_Benes": [10_000, 10_000, 10_000],
        "Power_Dependent_Devices_DME": [100, 400, 440],
        "O2_Services_Any_DME": [20, 80, 88],
        "devices_per_1k_medicare": [10.0, 40.0, 44.0],
        "medicare_share_of_65plus": [0.50, 0.70, 0.72],
    })
    f = ea.flag(m)
    assert f["median_devices_per_1k_medicare"] == pytest.approx(40.0)
    assert f["low_density_zips"] == ["11111"]          # below 0.75 x median
    assert f["high_density_zips"] == []                # none above 1.33 x median
    assert f["low_medicare_coverage_zips"] == ["11111"]
    assert f["zip_visible_devices"] == 940
    assert f["zip_visible_o2_share"] == pytest.approx(188 / 940, abs=1e-3)
    assert set(f["top5_overlap"]) == {"11111", "22222", "33333"}   # only 3 ZIPs exist
    assert "median" in f["note"] and "convention" in f
