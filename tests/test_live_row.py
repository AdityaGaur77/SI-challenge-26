"""Issue-day row picker: live inference must score the day whose *_next columns hold tomorrow's
forecast, never the target day (whose *_next columns are NaN past the frame end). Hermetic."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import model  # noqa: E402

from test_core import mini_frame  # noqa: E402  (shared hermetic frame builder)


def _frame():
    return model.add_features(mini_frame(pd.date_range("2024-01-01", periods=3),
                                         [10, 20, 30], gust=[5.0, 50.0, 9.0]))


def test_issue_day_row_uses_tomorrows_forecast():
    g = _frame()
    row = model.issue_day_row(g, "2024-01-02", model.FEATS)
    assert list(row.columns) == model.FEATS
    assert len(row) == 1
    assert row["gust_next"].iloc[0] == 9.0          # tomorrow's gust, the trained-on input
    assert row["peak_lag0"].iloc[0] == 20.0         # today's final tally


def test_target_day_row_has_no_forecast_and_raises():
    g = _frame()
    with pytest.raises(RuntimeError, match="no forecast"):
        model.issue_day_row(g, "2024-01-03", model.FEATS)


def test_missing_date_raises():
    g = _frame()
    with pytest.raises(RuntimeError, match="no feature row"):
        model.issue_day_row(g, "2025-06-01", model.FEATS)


def test_accepts_timestamp_and_date_objects():
    from datetime import date
    g = _frame()
    a = model.issue_day_row(g, pd.Timestamp("2024-01-01"), model.FEATS)
    b = model.issue_day_row(g, date(2024, 1, 1), model.FEATS)
    pd.testing.assert_frame_equal(a, b)


def test_live_fit_scores_issue_day_row_with_tomorrows_forecast(monkeypatch):
    """_live_fit_predict_peak must hand the model the ISSUE-day row (gust_next = tomorrow's
    forecast), not the target-day row. Captures the exact predict() input, so the old
    g_full.index.max() bug (NaN *_next) fails this test."""
    import daily_log as dl
    from sklearn.ensemble import HistGradientBoostingRegressor

    rng = np.random.default_rng(0)
    days = pd.date_range("2020-01-01", "2024-06-30", freq="D")
    n = len(days)
    peaks = rng.uniform(1_000, 20_000, n)
    gust = rng.uniform(10, 60, n)
    # Append the forecast-only day after run_date: its weather is known, its outage is not.
    extra = pd.date_range("2024-07-01", periods=1)
    idx = days.append(extra)
    peaks = np.concatenate([peaks, [np.nan]])
    gust = np.concatenate([gust, [77.0]])
    g = model.add_features(mini_frame(idx, peaks, gust=gust))
    run_date = pd.Timestamp("2024-06-30")
    seen = {}

    def recorder(self, X, *a, **k):
        seen["X"] = X.copy()
        return np.full(len(X), np.log1p(1234.0))

    monkeypatch.setattr(HistGradientBoostingRegressor, "predict", recorder)
    mag, n_train = dl._live_fit_predict_peak(model, g, model.FEATS, run_date.date())
    assert np.isfinite(mag) and n_train >= 60
    X = seen["X"]
    assert len(X) == 1
    assert X["gust_next"].iloc[0] == 77.0                      # tomorrow's forecast
    assert X["peak_lag0"].iloc[0] == g.loc[run_date, "peak_lag0"]  # issue-day tally
    assert mag == pytest.approx(1234.0)


def test_archivally_blind_boundary():
    """Archive ending exactly the day before the issue day is NOT blind; one day earlier is."""
    from datetime import date
    import daily_log as dl
    run = date(2027, 1, 10)
    assert dl._archivally_blind(date(2027, 1, 9), run) is False   # run_date - 1: populated
    assert dl._archivally_blind(date(2027, 1, 8), run) is True    # run_date - 2: blind
    assert dl._archivally_blind(date(2025, 12, 31), run) is True  # the shipped archive end
    assert dl._archivally_blind(date(2027, 1, 10), run) is False  # archive reaches issue day


def test_dry_streak_cases():
    import daily_log as dl
    nan = float("nan")
    assert dl.dry_streak([0.0, 0.0, 0.0]) == (3, False)   # all dry
    assert dl.dry_streak([5.0, 0.0, 0.0]) == (2, False)   # wet day resets the trailing run
    assert dl.dry_streak([0.0, nan, 0.0, 0.0]) == (2, True)  # NaN is not dry: stops the run
    assert dl.dry_streak([]) == (0, False)                # empty input


def test_atomic_pickle_round_trip(tmp_path):
    import pickle
    import model as M
    out = tmp_path / "model.pkl"
    M._atomic_pickle({"a": 1}, out)
    assert pickle.loads(out.read_bytes()) == {"a": 1}
    assert not (tmp_path / "model.pkl.tmp").exists()
