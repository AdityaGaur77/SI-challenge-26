"""Tests for the 2.1 real-forecast experiment. Hermetic: synthetic frames, no network."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import model                                # noqa: E402
import realforecast as rf                   # noqa: E402


def write_prevruns_csv(path, rows):
    path.write_text("latitude,longitude,elevation,utc_offset_seconds,timezone,timezone_abbreviation\n"
                    "37.65,-121.87,116,0,UTC,UTC\n"
                    "\n"
                    "time,temperature_2m_previous_day1 (C),wind_speed_10m_previous_day1 (kmh),"
                    "wind_gusts_10m_previous_day1 (kmh),precipitation_previous_day1 (mm)\n"
                    + "\n".join(",".join(str(v) for v in r) for r in rows))


def test_daily_from_hourly_aggregates_by_date(tmp_path):
    p = tmp_path / "wx.csv"
    write_prevruns_csv(p, [
        ("2024-02-03 00:00", 10, 5, 20, 0.5),
        ("2024-02-03 06:00", 15, 25, 55, 1.0),
        ("2024-02-03 12:00", 16, 30, 40, 0.0),
        ("2024-02-04 00:00", 12, 10, 30, 2.0),
    ])
    g = rf.daily_from_hourly(p)
    assert list(g.columns) == ["tmax", "tmin", "wind", "gust", "precip"]
    assert g.loc["2024-02-03", "tmax"] == 16 and g.loc["2024-02-03", "tmin"] == 10
    assert g.loc["2024-02-03", "gust"] == 55.0 and g.loc["2024-02-03", "wind"] == 30.0
    assert g.loc["2024-02-03", "precip"] == pytest.approx(1.5)
    assert g.loc["2024-02-04", "precip"] == pytest.approx(2.0)


def test_combine_observed_and_forecast_keeps_era_split():
    idx = pd.date_range("2023-12-30", periods=5)
    base = pd.DataFrame({"wind": [1, 1, 1, 1, 1], "gust": [9, 9, 9, 9, 9],
                         "precip": [0, 0, 0, 0, 0], "tmax": [20] * 5, "tmin": [10] * 5},
                        index=idx)
    fc = pd.DataFrame({"wind": [7, 8], "gust": [70, 80], "precip": [3, 0],
                       "tmax": [25, 26], "tmin": [13, 14]},
                      index=pd.DatetimeIndex(["2024-01-01", "2024-01-02"]))
    full = rf.combine_observed_and_forecast(base, fc, start="2024-01-01")
    assert full.loc["2023-12-31", "gust"] == 9        # before the archive: untouched
    assert full.loc["2024-01-01", "gust"] == 70       # archive rows: forecast replaces observed
    assert full.loc["2024-01-02", "tmin"] == 14


def _synth_daily():
    idx = pd.date_range("2022-01-01", "2024-06-30", freq="D")
    rng = np.random.default_rng(0)
    peaks = np.where(rng.random(len(idx)) < 0.02,
                     rng.integers(12_000, 30_000, len(idx)),
                     rng.integers(50, 3_000, len(idx))).astype(float)
    cols = {"peak": peaks, "hours_out": rng.integers(0, 3, len(idx)).astype(int)}
    cols.update({c: rng.random(len(idx)) * 20 + 1 for c in model.WXCOLS})
    return pd.DataFrame(cols, index=idx)


def test_fold_real_reproduces_frozen_fold_on_identical_frames():
    g = model.add_features(_synth_daily())
    a = rf.fold_real(2024, g, g)
    b, _ = model.fold(2024, g)
    assert list(a.index) == list(b.index)
    pd.testing.assert_series_equal(a["actual"], b["actual"])
    pd.testing.assert_series_equal(a["predicted"], b["predicted"])
    pd.testing.assert_series_equal(a["probability"], b["probability"])
