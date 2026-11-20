"""Tests for the 2.8 calibration experiment. Run from the repo root:

  .venv\\Scripts\\python.exe -m pytest tests -q

Every test is hermetic: synthetic arrays, no network, no live data.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import calibration as cal                    # noqa: E402  (path shim above)


# ---------------------------------------------------------------------- brier
def test_brier_perfect_is_zero_and_half_is_quarter():
    actual = pd.Series([11_000, 100, 12_000, 50])
    assert cal.brier(pd.Series([1.0, 0.0, 1.0, 0.0]), actual) == pytest.approx(0.0)
    assert cal.brier(pd.Series([0.5, 0.5, 0.5, 0.5]), actual) == pytest.approx(0.25)
    assert cal.brier(pd.Series([0.0, 1.0, 0.0, 1.0]), actual) == pytest.approx(1.0)


# --------------------------------------------------------------------- wilson
def test_wilson_stays_in_unit_interval_and_shrinks_with_n():
    assert cal.wilson(0, 10)[0] == 0.0
    assert cal.wilson(10, 10)[1] == 1.0
    lo5, hi5 = cal.wilson(4, 5)               # 80% from 5 draws is very uncertain
    lo50, hi50 = cal.wilson(40, 50)           # same rate, 10x the draws
    assert (hi5 - lo5) > (hi50 - lo50)
    assert 0.0 <= lo50 <= 0.8 <= hi50 <= 1.0


# ------------------------------------------------------------ reliability bins
def test_reliability_bins_match_perfectly_separated_groups():
    prob = np.array([0.1] * 4 + [0.5] * 4 + [0.9] * 4)
    actual = np.array([0, 0, 0, 0, 10_000, 100, 5_000, 0,
                       12_000, 11_000, 13_000, 0])
    bins = cal.reliability_bins(prob, actual, n_bins=3)
    assert len(bins) == 3
    assert sum(b["n"] for b in bins) == 12
    lows, mids, highs = bins
    assert lows["obs"] == 0.0 and lows["pred"] == pytest.approx(0.1)
    assert highs["obs"] == pytest.approx(3 / 4) and highs["pred"] == pytest.approx(0.9)
    assert mids["n"] == 4


def test_reliability_bins_handle_identical_probabilities():
    bins = cal.reliability_bins(np.full(6, 0.3), np.zeros(6), n_bins=4)
    assert bins == [dict(bin=0, n=6, pred=pytest.approx(0.3), obs=0.0)]  # no row lost


# ------------------------------------------------------------------ head bins
def test_head_bins_slice_only_the_high_end():
    prob = np.array([0.2, 0.6, 0.95, 0.91])
    actual = np.array([100, 11_000, 12_000, 50])
    heads = {h["edge"]: h for h in cal.head_bins(prob, actual, edges=(0.5, 0.9))}
    assert heads[0.5]["n"] == 3 and heads[0.5]["events"] == 2
    assert heads[0.9]["n"] == 2 and heads[0.9]["events"] == 1
    assert heads[0.9]["obs"] == pytest.approx(0.5)   # containment of pred is the
    assert 0 <= heads[0.9]["obs_ci"][0] < heads[0.9]["obs_ci"][1] <= 1  # data's job


# -------------------------------------------------------------------- pinball
def test_pinball_zero_on_exact_quantiles_and_penalizes_both_sides():
    assert cal.pinball([1.0], [1.0], 0.9) == pytest.approx(0.0)
    over = cal.pinball([2.0], [1.0], 0.9)      # high quantile: overshoot is cheap
    under = cal.pinball([0.0], [1.0], 0.9)     # ...but missing the bad case is not
    assert under > over > 0.0
    assert cal.pinball([1.0], [1.0], 0.5) == pytest.approx(abs(1.0 - 1.0) * 0.5)


# ------------------------------------------------------------ persist two-bin
def test_persist_two_bin_learns_rates_from_training_years():
    idx = pd.date_range("2021-01-01", periods=5)
    g = pd.DataFrame({"peak": [100.0, 12_000.0, 200.0, 13_000.0, 300.0],
                      "target": [50.0, 11_000.0, 300.0, 0.0, 20.0]}, index=idx)
    p_hi, p_lo = cal.persist_two_bin(g, 2024, th=10_000)
    # after an event yesterday (peak>=TH): targets 11000 (event), 0 -> 1/2
    assert p_hi == pytest.approx(0.5)
    # after a quiet yesterday: targets 50, 300 -> 0
    assert p_lo == 0.0


# ------------------------------------------------------------------- coverage
def test_coverage_counts_event_days_and_bad_case():
    qdf = pd.DataFrame({0.1: [90.0, 9_000.0], 0.5: [100.0, 10_000.0],
                        0.9: [500.0, 20_000.0]})
    cov = cal.coverage(qdf, pd.Series([100.0, 15_000.0]), th=10_000)
    assert cov["coverage_all"] == pytest.approx(1.0)
    assert cov["coverage_events"] == pytest.approx(1.0)
    assert cov["q90_reaches_th"] == pytest.approx(1.0)
    cov2 = cal.coverage(qdf, pd.Series([50.0, 15_000.0]), th=10_000)
    assert cov2["coverage_all"] == pytest.approx(0.5)
    assert cov2["coverage_events"] == pytest.approx(1.0)   # 15k inside [9000, 20000]


# ---------------------------------------------------------------- watch audit
def test_watch_audit_ranks_by_predicted_and_reports_observed_rate():
    n = 12
    idx = pd.date_range("2024-01-01", periods=n)
    df = pd.DataFrame({"predicted": np.arange(1, n + 1, dtype=float),      # 1..12
                       "probability": np.arange(1, n + 1) / n,             # 1/12..1
                       "actual": [100.0] * 10 + [12_000.0, 11_000.0]}, index=idx)
    top = cal.watch_audit(df)["top10"]      # the two lowest-predicted rows drop out
    assert top["n"] == 10 and top["events"] == 2 and top["obs"] == pytest.approx(0.2)
    assert top["pred"] == pytest.approx(np.arange(3, 13).sum() / 12 / 10)
    lo, hi = top["obs_ci"]
    assert 0 <= lo <= 0.2 <= hi <= 1
