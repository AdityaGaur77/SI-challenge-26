"""Adversarial stress battery: feed the pipeline broken data, require graceful behaviour.

  python src/stress.py

Cases: thin history guard · dead weather feed · all-quiet year (no events) · mid-storm
data cutoff · extreme feature rows · model-pack inference on NaN rows · timing.
"""
import json
import pickle
import time

import numpy as np
import pandas as pd

from config import FILES, TEST_YEARS
from model import FEATS, add_features, daily_totals, fold, weather_df

results, base = [], daily_totals(FILES).join(weather_df(), how="inner")


def case(name, fn):
    t0 = time.perf_counter()
    try:
        results.append((name, "PASS", "\n".join(fn()), f"{time.perf_counter() - t0:.1f}s"))
    except Exception as e:
        results.append((name, "FAIL", f"{type(e).__name__}: {e}", f"{time.perf_counter() - t0:.1f}s"))


def missing_test_year():
    """A fold whose test year has no data must raise a CLEAR error, never train-then-crash."""
    try:
        fold(2027, add_features(base))     # archive ends 2025 — nothing to score
        return ["empty test year was silently accepted — SILENT FAIL"]
    except RuntimeError as e:
        return [f"RuntimeError as designed: {e}"]


def dead_weather():
    """Every weather column NaN (station outage / API dead) — folds must still score."""
    b = base.copy()
    b[["wind", "gust", "precip", "tmax", "tmin"]] = np.nan
    g = add_features(b)
    for ty in TEST_YEARS:
        df, _ = fold(ty, g)
        assert np.isfinite(df["predicted"]).all(), ty
        assert df["probability"].between(0, 1).all(), ty
    return [f"finite predictions + valid probabilities on both folds ({ty}: n={n})"
            for ty, n in zip(TEST_YEARS, (366, 362))]


def all_quiet_year():
    """A world with zero storm days in the training window (peaks scaled x0.05)."""
    b = base.copy()
    b["peak"] = b["peak"] * 0.05
    df, _ = fold(2024, add_features(b))
    assert np.isfinite(df["predicted"]).all() and df["probability"].between(0, 1).all()
    return ["single-class weather training survived; outputs finite",
            f"max predicted {float(df['predicted'].max()):,.0f} (real storms scaled to x0.05)"]


def mid_storm_cutoff():
    """Archive truncated on the day of the year's biggest peak — no crash, honest tail."""
    df, _ = fold(2024, add_features(base[base.index <= "2024-02-04"]))
    assert np.isfinite(df["predicted"]).all()
    last = df.index[-1]
    n_ev, hits, rate, _ = __import__("model").catch_rate(df["actual"], df["predicted"], 10)
    return [f"{len(df)} scored rows survive a mid-storm truncation (last row {last.date()})",
            f"on the truncated window: {n_ev} events, {hits} caught top-10 ({rate:.0%})"]


def pack_row(row, label):
    with open("src/model.pkl", "rb") as fh:
        pk = pickle.load(fh)
    mag = float(np.expm1(pk["reg"].predict(row))[0])
    pr = float(max(pk["clf"].predict_proba(row)[0, 1],
                   pk["clfw"].predict_proba(row.reindex(columns=pk["wfeats"]))[0, 1]))
    assert np.isfinite(mag) and 0 <= pr <= 1, label
    return f"{label}: predicted {mag:,.0f} out · {pr:.1%} alert score"


def extreme_rows_via_pack():
    """Model pack must stay sane on absurd-but-possible live feature vectors."""
    return [
        pack_row(pd.DataFrame([dict.fromkeys(FEATS, 0.0)], columns=FEATS), "all-zero quiet day"),
        pack_row(pd.DataFrame([{**dict.fromkeys(FEATS, np.nan),
                                "gust_next": 300.0, "precip_next": 900.0}], columns=FEATS),
                 "absurd weather extreme"),
        pack_row(pd.DataFrame([dict.fromkeys(FEATS, 1e6)], columns=FEATS), "all-1e6 overflow"),
    ]


def dead_row_inference():
    """Live mode's realistic scenario: a row with zero known history."""
    return [pack_row(pd.DataFrame([dict.fromkeys(FEATS, np.nan)], columns=FEATS), "all-NaN row")]


def timing():
    t0 = time.perf_counter()
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    t_feat = time.perf_counter() - t0
    t0 = time.perf_counter()
    for ty in TEST_YEARS:
        fold(ty, g)
    return [f"feature build {t_feat:.1f}s · both full folds {time.perf_counter() - t0:.1f}s"]


case("missing_test_year_guard", missing_test_year)
case("dead_weather_feed", dead_weather)
case("all_quiet_year", all_quiet_year)
case("mid_storm_cutoff", mid_storm_cutoff)
case("extreme_rows_via_pack", extreme_rows_via_pack)
case("dead_row_inference", dead_row_inference)
case("timing", timing)

print(f"{'case':24} {'status':6} {'time':>6}  note")
bad = 0
for name, st, note, secs in results:
    print(f"{name:24} {st:6} {secs:>6}  {note.replace(chr(10), chr(10) + ' ' * 38)}")
    bad += st == "FAIL"
(report := json.loads('{}')).update(outcomes={n: s for n, _, s, _ in results})
open("report/stress.json", "w").write(json.dumps(report, indent=1))
print("\nSTRESS:", "FAILED" if bad else "ALL CLEAR")
