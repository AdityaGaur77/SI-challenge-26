"""Behavioural tests for the Outage Ahead pipeline. Run from the repo root:

  .venv\\Scripts\\python.exe -m pytest tests -q

Every test is hermetic: synthetic frames or patched paths, no network, no live data.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import model                      # noqa: E402  (path shim above)

ROOT = SRC.parent


def mini_frame(dates, peaks, **wx):
    """Hermetic daily frame shaped exactly like daily_totals' output."""
    idx = pd.DatetimeIndex(dates)
    cols = {"peak": np.asarray(peaks, dtype=float), "hours_out": np.zeros(len(idx), dtype=int)}
    cols.update({c: np.asarray(wx.get(c, [0.0] * len(idx)), dtype=float) for c in model.WXCOLS})
    return pd.DataFrame(cols, index=idx)


# ---------------------------------------------------------------- add_features
def test_lags_and_target_use_true_calendar():
    """Row t knows the end-of-day-t tally and predicts the true next calendar day."""
    g = model.add_features(mini_frame(pd.date_range("2024-01-01", periods=4),
                                      [100, 200, 300, 400]))
    assert g.loc["2024-01-01", "target"] == 200      # tomorrow's peak
    assert g.loc["2024-01-03", "target"] == 400
    assert np.isnan(g.loc["2024-01-04", "target"])   # nothing exists after the last day
    assert g.loc["2024-01-03", "peak_lag0"] == 300   # today's FINAL tally is legal knowledge
    assert g.loc["2024-01-03", "peak_lag1"] == 200   # yesterday's
    assert g.loc["2024-01-03", "precip_next"] == 0   # tomorrow's weather = forecast


def test_weather_shift_is_tomorrow():
    g = model.add_features(mini_frame(pd.date_range("2024-01-01", periods=3), [10, 20, 30],
                                      gust=[5.0, 50.0, 9.0]))
    assert g.loc["2024-01-01", "gust_next"] == 50.0
    assert g.loc["2024-01-02", "gust_next"] == 9.0
    assert np.isnan(g.loc["2024-01-03", "gust_next"])


def test_dry_streak_resets():
    """Dry-streak: wet boundary resets the count; streak = days ending tomorrow."""
    g = model.add_features(mini_frame(pd.date_range("2024-01-01", periods=6), [10] * 6,
                                      precip=[1.0, 0.0, 0.0, 5.0, 0.0, 0.0]))
    got = [None if pd.isna(v) else float(v) for v in g["dry_streak_next"]]
    assert got == [1.0, 2.0, 0.0, 1.0, 2.0, None]


def test_weather_features_navigate_missing_weather():
    g = model.add_features(mini_frame(pd.date_range("2024-01-01", periods=3), [10, 20, 30],
                                      gust=[5.0, np.nan, 9.0], precip=[np.nan, 0.0, 2.0]))
    assert np.isnan(g.loc["2024-01-01", "wet_wind_next"])            # honest NaN, not 0
    assert g.loc["2024-01-02", "precip3_next"] == 2.0                # min_periods=1 window


# --------------------------------------------------------------- daily_totals
def test_daily_totals_fills_calendar_holes_without_bridging(tmp_path, monkeypatch):
    monkeypatch.setattr(model, "PROC", tmp_path)
    rows = [("2024-01-01 00:00:00", 500.0), ("2024-01-01 12:00:00", 700.0),
            ("2024-01-02 01:00:00", 200.0), ("2024-01-04 08:00:00", 900.0)]
    pd.DataFrame(rows, columns=["ts", "customers"]).to_csv(
        tmp_path / "eaglei_alameda_2024.csv", index=False)

    g = model.daily_totals(["2024"])
    assert list(g.index) == list(pd.date_range("2024-01-01", periods=4))  # Jan-3 hole filled
    assert g.loc["2024-01-01", "peak"] == 700.0        # max within the day
    assert g.loc["2024-01-01", "hours_out"] == 1       # only the 700 sample exceeds 500
    assert pd.isna(g.loc["2024-01-03", "peak"])        # a hole = honest unknown
    assert pd.isna(g.loc["2024-01-03", "hours_out"])
    f = model.add_features(g.assign(**{c: 0.0 for c in model.WXCOLS}))
    assert f.loc["2024-01-01", "target"] == 200.0      # true next calendar day
    assert np.isnan(f.loc["2024-01-02", "target"])     # the hole must NOT be bridged over
    assert f.loc["2024-01-03", "target"] == 900.0
    # min_periods=1 keeps a hole from cascading NaN through the weekly roll:
    assert f.loc["2024-01-03", "roll7_mean"] == pytest.approx(450)   # 700, 200; hole skipped
    assert f.loc["2024-01-04", "roll7_mean"] == pytest.approx(600)   # (700+200+900)/3


# ----------------------------------------------------------------- catch_rate
def test_catch_rate_ranks_by_prediction_and_respects_threshold():
    actual = pd.Series([100, 12_000, 50, 11_000, 6_000], index=pd.date_range("2024-01-01", periods=5))
    pred = pd.Series([1, 10, 2, 9, 8], index=actual.index)    # Jan-2 & Jan-4 ranked first
    n_ev, hits, rate, best = model.catch_rate(actual, pred, 2)
    assert (n_ev, hits, rate) == (2, 2, 1.0)
    assert best == list(actual.index[[1, 3]])
    n5, h5, r5, _ = model.catch_rate(actual, pred, 2, th=5_000)   # 6k day counts now
    assert (n5, h5, r5) == (3, 2, pytest.approx(2 / 3))


# ----------------------------------------------------------------------- fold
def test_fold_trains_only_on_the_era_before_the_test_year(monkeypatch):
    """2024's model must fit ONLY 2022–2023 rows (era-anchored) and score only 2024."""
    import sklearn.ensemble as ens
    idx = pd.date_range("2022-01-01", "2024-06-30", freq="D")
    rng = np.random.default_rng(0)
    base = pd.DataFrame({"peak": rng.integers(50, 3000, len(idx)).astype(float),
                         "hours_out": rng.integers(0, 3, len(idx)),
                         **{c: rng.random(len(idx)) * 20 + 1 for c in model.WXCOLS}}, index=idx)
    monkeypatch.setattr(model, "daily_totals", lambda files: base.copy())

    calls = {}

    class SpyReg(ens.HistGradientBoostingRegressor):
        def fit(self, X, y, **kw):
            calls.setdefault("reg", []).append((len(X), tuple(sorted(set(X.index.year)))))
            return super().fit(X, y, **kw)

    class SpyClf(ens.HistGradientBoostingClassifier):
        def fit(self, X, y, **kw):
            calls.setdefault("clf", []).append((len(X), tuple(sorted(set(X.index.year)))))
            return super().fit(X, y, **kw)

    monkeypatch.setattr(model, "HistGradientBoostingRegressor", SpyReg)
    monkeypatch.setattr(model, "HistGradientBoostingClassifier", SpyClf)

    df, m = model.fold(2024, model.add_features(base))
    assert set(calls["reg"][0][1]) == {2022, 2023}      # exactly the reporting-comparable era
    assert all(yrs == calls["reg"][0][1] for _, yrs in calls["clf"])   # same rows for all heads
    assert calls["reg"][0][0] == calls["clf"][0][0]     # X and y masked on identical rows
    assert df.index.year.unique().tolist() == [2024]    # scores belong to the test year only
    assert set(m) == {"reg", "clf", "clfw", "usable", "usable_w"}   # heads + fold's usable feats


def test_fold_guard_rejects_thin_history():
    idx = pd.date_range("2024-01-01", periods=30)
    g = model.add_features(mini_frame(idx, np.arange(30.0)))
    with pytest.raises(RuntimeError, match="usable training rows"):
        model.fold(2025, g)


# ------------------------------------------------- frozen artifacts (skip-safe)
def test_metrics_json_honest_schema():
    p = ROOT / "report" / "metrics.json"
    if not p.exists():
        pytest.skip("run `python src/model.py` first to produce report/metrics.json")
    m = json.loads(p.read_text())
    for k in ("threshold", "test_years", "event_days", "catch10", "catch30",
              "climatology10", "climatology30", "persist10", "persist30",
              "det10", "det30", "mae", "rmse", "per_year", "missed_days"):
        assert k in m, f"metrics.json missing {k}"
    assert m["threshold"] == 10_000 and m["test_years"] == [2024, 2025]
    assert "accuracy" not in m        # honesty rule: no bare accuracy headline
    assert m["catch30"] > m["climatology30"]      # the headline claim must actually hold
    assert 0.0 <= m["catch10"] <= 1.0
    assert any(d["year"] == 2024 for d in m["per_year"])


def test_model_pack_predicts_all_nan_row():
    p = SRC / "model.pkl"
    if not p.exists():
        pytest.skip("run `python src/model.py` first to produce src/model.pkl")
    with open(p, "rb") as fh:
        pk = pickle.load(fh)
    row = pd.DataFrame([[np.nan] * len(pk["feats"])], columns=pk["feats"])   # dead data day
    assert np.isfinite(pk["reg"].predict(row))[0]                           # magnitude stays finite
    pr = pk["clf"].predict_proba(row)[0, 1]
    assert 0.0 <= pr <= 1.0
    assert pk["feats"] == model.FEATS and pk["wfeats"] == model.WFEATS       # pack matches code
