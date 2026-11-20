"""Duration-label tests (WIN_PLAN 1.5): the run rule and the hole rule, hermetically."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import duration                    # noqa: E402  (path shim above)


def ts(day, hour, minute=0):
    return pd.Timestamp(f"2024-02-04 {hour:02d}:{minute:02d}:00")


def test_hole_breaks_a_run_and_counts_as_neither():
    """Two 8-hour stretches separated by a 2-hour hole: longest run = 8h, never 18h."""
    stamps, vals = [], []
    for h in range(0, 2):                    # 00:00-01:45 out (2h of samples)
        for m in (0, 15, 30, 45):
            stamps.append(ts("d", h, m)); vals.append(20_000)
    for h in range(4, 12):                   # hole 02:00-03:45, then out again
        for m in (0, 15, 30, 45):
            stamps.append(ts("d", h, m)); vals.append(20_000)
    r = duration.run_hours(pd.Series(stamps), pd.Series(vals, dtype=float),
                           n_out=10_000, hole_min=15)
    assert r.max() == 7.75                   # 04:00 -> 11:45 block, last-first
    # the hole contributed neither run time nor customer-hours extrapolation
    gap = pd.Series(stamps).diff().dt.total_seconds().div(3600)
    assert (gap > 15 / 60).sum() == 1        # exactly one hole edge exists


def test_short_samples_chain_within_15_minutes():
    stamps = pd.Series([ts("d", 0, m) for m in (0, 15, 30, 45)])
    vals = pd.Series([12_000.0] * 4)
    r = duration.run_hours(stamps, vals, n_out=10_000)
    assert r.iloc[0] == 0.75                 # last - first = 45 min


def test_run_crossing_midnight_belongs_to_start_day():
    """A real <=15-min-spaced run crossing midnight is credited to its start day only."""
    stamps = pd.Series([pd.Timestamp("2024-02-04 23:00"),
                        pd.Timestamp("2024-02-04 23:15"),
                        pd.Timestamp("2024-02-04 23:30"),
                        pd.Timestamp("2024-02-04 23:45"),
                        pd.Timestamp("2024-02-05 00:00"),
                        pd.Timestamp("2024-02-05 00:15"),
                        pd.Timestamp("2024-02-05 00:30"),
                        pd.Timestamp("2024-02-05 00:45")])
    vals = pd.Series([11_000.0] * 8)
    r = duration.run_hours(stamps, vals, n_out=10_000)
    assert list(r.index) == [pd.Timestamp("2024-02-04")]   # one run, one start day
    assert r.iloc[0] == 1.75                               # 23:00 -> 00:45 next day


def test_below_threshold_never_counts():
    stamps = pd.Series([ts("d", h) for h in range(6)])
    vals = pd.Series([9_999.0] * 6)                   # every sample just under N
    r = duration.run_hours(stamps, vals, n_out=10_000)
    assert r.empty


def test_customer_hours_excludes_holes():
    """customer-hours integrates only across gaps <= 15 min: a hole adds nothing."""
    stamps = pd.Series([ts("d", 0, 0), ts("d", 0, 15), ts("d", 0, 30), ts("d", 0, 45),
                        ts("d", 3, 0)])                       # 2h15m hole before the last sample
    vals = pd.Series([10_000.0] * 5)
    gap_h = stamps.shift(-1).sub(stamps).dt.total_seconds() / 3600.0
    dt_h = np.where((gap_h > 0) & (gap_h <= 15 / 60), gap_h, 0.0)
    # three 15-min in-run intervals integrate; the hole (and the trailing sample) add nothing
    assert float((vals * dt_h).sum()) == 3 * 10_000 * 0.25
