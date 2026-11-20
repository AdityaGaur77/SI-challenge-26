"""Tests for the 2.4 better-baselines experiment. Hermetic: synthetic frames, no data."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import baselines as bl


def write_pull(tmp, year, rows):
    tmp.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(tmp / f"iem_mtr_{year}_W.csv", index=False)


def test_load_alert_days_filters_zones_phenoms_and_expands_ranges(tmp_path):
    write_pull(tmp_path / "raw", 2024, [
        # in Alameda's zones and a wind phenomenon -> flagged Feb 1-2
        dict(WFO="MTR", ISSUED="2024-02-01 06:00", EXPIRED="2024-02-02 12:00",
             INIT_ISS="2024-02-01 06:00", INIT_EXP="2024-02-02 12:00", PHENOM="HW",
             SIG="W", NWS_UGC="CAZ515", ETN=1, GTYPE="C", AREA_KM2=1),
        # same product, county code instead of zone -> also flagged
        dict(WFO="MTR", ISSUED="2024-03-01 00:00", EXPIRED="2024-03-01 23:00",
             INIT_ISS="2024-03-01 00:00", INIT_EXP="2024-03-01 23:00", PHENOM="WI",
             SIG="Y", NWS_UGC="CAC001", ETN=2, GTYPE="C", AREA_KM2=1),
        # Bay Area but NOT Alameda's zones -> excluded
        dict(WFO="MTR", ISSUED="2024-04-01 00:00", EXPIRED="2024-04-01 23:00",
             INIT_ISS="2024-04-01 00:00", INIT_EXP="2024-04-01 23:00", PHENOM="HW",
             SIG="W", NWS_UGC="CAZ503", ETN=3, GTYPE="C", AREA_KM2=1),
        # Alameda zone but not a wind/storm/fire-weather phenom -> excluded
        dict(WFO="MTR", ISSUED="2024-05-01 00:00", EXPIRED="2024-05-01 23:00",
             INIT_ISS="2024-05-01 00:00", INIT_EXP="2024-05-01 23:00", PHENOM="FA",
             SIG="W", NWS_UGC="CAZ510", ETN=4, GTYPE="C", AREA_KM2=1),
    ])
    flags = bl.load_alert_days(tmp_path / "raw", years=(2024,))
    assert flags["2024-02-01"] == {"HWW"}
    assert flags["2024-02-02"] == {"HWW"}          # multi-day product flags every day
    assert flags["2024-03-01"] == {"WIY"}
    assert "2024-04-01" not in flags and "2024-05-01" not in flags
    with pytest.raises(RuntimeError, match="missing alert pull"):
        bl.load_alert_days(tmp_path / "empty", years=(2099,))


def test_alert_flag_matches_flags_dict():
    flags = {"2024-02-01": {"HWW"}}
    idx = pd.date_range("2024-01-30", periods=4)
    s = bl.alert_flag(flags, idx)
    assert s.tolist() == [False, False, True, False]


def test_alert_known_at_issue_excludes_same_morning_alert():
    rows = pd.DataFrame({
        "PHENOM": ["WI", "WI"], "SIG": ["Y", "Y"], "NWS_UGC": ["CAZ515", "CAZ515"],
        "ISSUED": pd.to_datetime(["2024-02-03 06:00", "2024-02-05 06:00"]),
        "EXPIRED": pd.to_datetime(["2024-02-05 23:59", "2024-02-05 23:59"]),
    })
    # the Feb-4 end-of-day briefing knows the storm-day alert under either product
    assert bl.alert_known_at_issue(rows, pd.Timestamp("2024-02-04")) is True
    # the Feb-3 end-of-day briefing knows ONLY the first one (issued Feb 3 evening,
    # covering Feb 4-5) — the second is still in the future
    assert bl.alert_known_at_issue(rows, pd.Timestamp("2024-02-03")) is True
    # a product issued Feb 5 06:00 covering Feb 5 was NOT knowable at Feb 4's end
    rows_late = rows.iloc[[1]]
    assert bl.alert_known_at_issue(rows_late, pd.Timestamp("2024-02-04")) is False


def test_alert_known_covers_next_three_counts_known_days():
    rows = pd.DataFrame({
        "PHENOM": ["HW"], "SIG": ["W"], "NWS_UGC": ["CAZ510"],
        "ISSUED": pd.to_datetime(["2024-02-01 09:00"]),
        "EXPIRED": pd.to_datetime(["2024-02-04 18:00"]),
    })
    # known at Feb-1 end: covers the next three days Feb 2, 3, 4 -> 3
    assert bl.alert_known_covers_next_three(rows, pd.Timestamp("2024-02-01")) == 3
    # issue Feb 3: the count starts the NEXT day — only Feb 4 remains in the window -> 1
    assert bl.alert_known_covers_next_three(rows, pd.Timestamp("2024-02-03")) == 1
    # a product issued AFTER the issue day is not knowable — not counted
    rows_late = pd.DataFrame({
        "PHENOM": ["HW"], "SIG": ["W"], "NWS_UGC": ["CAZ510"],
        "ISSUED": pd.to_datetime(["2024-02-03 06:00"]),
        "EXPIRED": pd.to_datetime(["2024-02-05 00:00"]),
    })
    assert bl.alert_known_covers_next_three(rows_late, pd.Timestamp("2024-02-02")) == 0


def test_gust_rule_flags_when_tomorrow_gust_meets_threshold():
    gust = pd.Series([30.0, 50.0, 61.0, np.nan], index=pd.date_range("2024-01-01", periods=4))
    assert bl.gust_rule(gust, 50.0).tolist() == [False, True, True, False]
    assert bl.gust_rule(gust, 40.0).tolist() == [False, True, True, False]
    assert bl.gust_rule(gust, 65.0).tolist() == [False, False, False, False]
