"""Tests for the 2.2 lead-time experiment. Run from the repo root:

  .venv\\Scripts\\python.exe -m pytest tests -q

Every test is hermetic: synthetic frames, no network, no live data.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import leadtime as lt                        # noqa: E402  (path shim above)
import model                                 # noqa: E402


def mini_frame(dates, peaks, **wx):
    """Hermetic daily frame shaped exactly like daily_totals' output."""
    idx = pd.DatetimeIndex(dates)
    cols = {"peak": np.asarray(peaks, dtype=float), "hours_out": np.zeros(len(idx), dtype=int)}
    cols.update({c: np.asarray(wx.get(c, [0.0] * len(idx)), dtype=float) for c in model.WXCOLS})
    return pd.DataFrame(cols, index=idx)


# ------------------------------------------------------------- protocol guard
def test_lead1_frame_is_byte_identical_to_frozen():
    df = mini_frame(pd.date_range("2024-01-01", periods=10, freq="D"),
                    np.arange(10) * 100.0, gust=[5, 40, 9, 0, 33, 12, 7, 60, 3, 8],
                    precip=[0, 1.5, 0, 4, 0, 0, 2, 0, 0, 0])
    pd.testing.assert_frame_equal(lt.add_features_lead(df, 1), model.add_features(df))


def test_lead3_weather_and_target_point_three_days_ahead():
    df = mini_frame(pd.date_range("2024-01-01", periods=8, freq="D"),
                    [100, 200, 300, 400, 500, 600, 700, 800],
                    gust=[1, 2, 3, 4, 5, 6, 7, 50])
    g = lt.add_features_lead(df, 3)
    assert g.loc["2024-01-01", "gust_next"] == df.loc["2024-01-04", "gust"]   # exactly t+3
    assert g.loc["2024-01-05", "gust_next"] == 50.0                          # Jan-5 -> Jan-8
    assert g.loc["2024-01-01", "target"] == 400.0            # peak three days ahead
    assert g.loc["2024-01-04", "target"] == 700.0
    assert pd.isna(g.loc["2024-01-06", "target"])            # past the frame end: unknown


def test_nonweather_features_survive_the_lead_shift():
    """Issue-day history must not move when the weather window does."""
    df = mini_frame(pd.date_range("2024-01-01", periods=8, freq="D"),
                    [100, 200, 300, 400, 500, 600, 700, 800], gust=np.arange(8) * 7.0)
    g1, g3 = lt.add_features_lead(df, 1), lt.add_features_lead(df, 3)
    for col in ("peak_lag0", "peak_lag1", "peak_lag6", "roll7_mean", "roll7_max",
                "hours_t", "hours_roll7_mean", "doy_sin", "doy_cos"):
        pd.testing.assert_series_equal(g1[col], g3[col], check_names=False)


def test_gust_envelope_and_dry_streak_end_on_the_target_day():
    df = mini_frame(pd.date_range("2024-01-01", periods=8, freq="D"),
                    [100] * 8,
                    gust=[0, 0, 0, 0, 0, 0, 0, 90],
                    precip=[5, 0, 0, 0, 0, 0, 0, 0])     # wet Jan-1, dry after
    g = lt.add_features_lead(df, 3)
    # gust3max_next at t: rolling(3) over gust shifted by lead -> max of gust[t+1..t+3]
    assert g.loc["2024-01-01", "gust3max_next"] == df.loc["2024-01-04", "gust"]
    # dry streak ending the TARGET day: Jan-1 is wet (0), Jan-2..4 dry -> streak 3 at t=Jan-1
    assert g.loc["2024-01-01", "dry_streak_next"] == 3.0
    # 30-day precip window ending the target day = sum of precip[t+1..t+lead]
    assert g.loc["2024-01-01", "precip30_next"] == pytest.approx(0.0)
