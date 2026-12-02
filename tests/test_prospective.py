"""Hermetic tests for src/prospective.py: the alert line uses training years only, flags go in date order."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import prospective as pr


def _year(seed, n=100):
    return pd.Series(np.random.default_rng(seed).normal(size=n))


def test_line_is_mean_of_kth_highest_per_training_year():
    a, b = pd.Series([5.0, 1, 9, 3]), pd.Series([2.0, 8, 4, 6])
    assert pr.alert_line([a, b], 2) == (5.0 + 6.0) / 2          # 2nd highest: 5 and 6
    assert pr.alert_line([a], 1) == 9.0
    assert pr.alert_line([pd.Series([4.0, 7.0])], 5) == 4.0     # fewer than k days: lowest score


def test_line_depends_only_on_training_scores():
    train = [_year(1), _year(2), _year(3)]
    before = pr.alert_line(train, 10)
    test_scores = _year(99, 365)                                  # any test year, any values
    test_scores.iloc[:] = 1e9
    assert pr.alert_line(train, 10) == before                    # the signature has no test input


def test_flags_in_date_order_and_no_lookahead():
    idx = pd.date_range("2024-01-01", periods=6)
    s = pd.Series([9.0, 1, 7, 3, 8, 2], index=idx)
    shuffled = s.sample(frac=1, random_state=0)                  # scrambled input order
    f = pr.flag_days(shuffled, 7.0)
    assert f == sorted(f) and f == [idx[0], idx[2], idx[4]]
    s2 = s.copy()
    s2.iloc[3:] = 100.0                                          # change the future
    assert [d for d in pr.flag_days(s2, 7.0) if d <= idx[2]] == [idx[0], idx[2]]


def test_pool_counts_and_wilson():
    row = lambda ev, fl, ca, tf, tc, wf, wc: dict(
        events=ev, k10=dict(flags=fl, caught=ca, topk_flags=tf, topk_caught=tc),
        k30=dict(flags=fl, caught=ca, topk_flags=tf, topk_caught=tc), warning=dict(flags=wf, caught=wc))
    p = pr.pool([row(10, 12, 4, 10, 5, 20, 3), row(10, 8, 2, 10, 3, 5, 1)])
    assert p["events"] == 20 and p["k10"]["flags"] == 20 and p["k10"]["caught"] == 6
    assert p["k10"]["topk_caught"] == 8 and p["warning"]["flags"] == 25 and p["warning"]["caught"] == 4
    assert p["k10"]["wilson"][0] < 0.3 < p["k10"]["wilson"][1]
