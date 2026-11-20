"""Tests for the B1/B5 fair test helpers. Hermetic: synthetic frames, no data, no network."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import fairtest as ft


def panel():
    idx = pd.date_range("2024-01-01", periods=6)
    return pd.DataFrame({
        "warning": [1, 0, 1, 0, 0, 0],
        "predicted": [1.0, 100.0, 2.0, 90.0, 80.0, 70.0],
    }, index=idx)


def test_pair_product_flags_every_warning_day_then_fills_with_model():
    p = panel()
    got = ft.top_k_warning_first(p, 4)
    # both warning days first (both are in the budget), then the two best non-warnings
    assert got == {p.index[0], p.index[2], p.index[1], p.index[3]}
    assert len(got) == 4


def test_pair_product_at_tight_budget_orders_warnings_by_model():
    p = panel()
    # k=1: the higher-scored warning day, not the higher-scored day overall
    assert ft.top_k_warning_first(p, 1) == {p.index[2]}


def test_pair_product_never_exceeds_available_days():
    p = panel()
    assert len(ft.top_k_warning_first(p, 99)) == len(p)


def test_mcnemar_counts_discordant_pairs_exactly():
    a = [1, 1, 0, 0]
    b = [0, 1, 1, 0]
    out = ft.mcnemar(a, b)
    assert out["model_only"] == 1 and out["baseline_only"] == 1
    assert out["p"] == pytest.approx(1.0)
    assert ft.mcnemar([1, 1], [1, 1])["p"] is None


def test_bootstrap_spearman_needs_enough_days():
    tiny = pd.DataFrame({"predicted": [1.0, 2.0], "actual": [1.0, 2.0]})
    assert ft.bootstrap_spearman(tiny) == [None, None]


def test_bootstrap_spearman_ci_is_bounded_and_positive_when_rank_is_strong():
    rng = np.random.default_rng(0)
    x = np.linspace(0, 1, 30)
    df = pd.DataFrame({"predicted": x, "actual": x + rng.normal(0, 0.01, len(x))})
    lo, hi = ft.bootstrap_spearman(df)
    assert -1.0 <= lo <= hi <= 1.0
    assert lo > 0


def test_bootstrap_edge_cases_do_not_crash_on_one_event_day():
    assert ft.bootstrap_ci([]) == [None, None]
    assert ft.paired_ci([], []) == [None, None]
