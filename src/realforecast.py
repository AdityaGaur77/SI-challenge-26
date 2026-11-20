"""2.1 Real past forecasts — the honest test (WIN_PLAN P6, item 2.1).

  python src/realforecast.py

Writes report/realforecast.json + report/fig_leadtime_real.png. The frozen hold-out
hands the model tomorrow's OBSERVED weather (perfect weather); this experiment
re-scores the same frozen folds with the forecast that actually existed the evening
BEFORE — Open-Meteo's Previous Runs API, `_previous_day{1,2,3,5}` offsets:
`hourly=..._previous_day1` is "the value that was predicted 24 hours before valid
time" (VERIFIED Nov 2026: most models archived from Jan 2024).

Construction (the plan's fallback, stated plainly):
  - TRAINING rows (2021-23, or 2022-24 for the 2025 test) keep the frozen design —
    observed weather features. The previous-runs archive does not reach before Jan
    2024 for most models, so training cannot use issued forecasts honestly.
  - TEST rows (2024/2025) use the as-issued forecast features for their target day:
    wind, gusts, precip, tmax/tmin aggregated from the hourly archived forecast,
    county MAX over the same tripod as the frozen pipeline, same era anchors, same
    TH=10,000, same seeds, same hyperparameters — zero re-tuning.
  - Perfect-weather numbers at each lead come from leadtime.json (frozen design on
    observed data); the real-forecast numbers come from this script. The GAP is the
    finding, and both framings are labeled.
- League: catch (top-10/top-30), same metric definitions as the frozen artifacts.

Guard: when the forecast frame IS the observed frame, fold_real() must reproduce
fold() exactly (per-year catch10/30 asserted) — same seeds, same rows, same mask.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import FILES, TEST_YEARS, PROC, RAW, REPORT, UA, WX_POINTS
from model import fold, add_features, daily_totals, weather_df, WXCOLS, bl, TH
from leadtime import add_features_lead
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from model import FEATS, WFEATS

LEADS = (1, 2, 3, 5)
ARCHIVE_START = "2024-01-01"
ARCHIVE_END = "2025-12-31"
WXURL = ("https://previous-runs-api.open-meteo.com/v1/forecast"
         "?latitude={lat}&longitude={lon}&timezone=America%2FLos_Angeles"
         "&start_date={a}&end_date={b}"
         "&hourly=temperature_2m_previous_day{L},wind_speed_10m_previous_day{L},"
         "wind_gusts_10m_previous_day{L},precipitation_previous_day{L}"
         "&wind_speed_unit=kmh&format=csv")


def pull_point(lat, lon, lead, tag):
    dst = RAW / f"wxfc_{tag}_day{lead}.csv"
    if dst.exists() and dst.stat().st_size > 10_000:
        print(f"cached  {dst.name}")
        return dst
    url = WXURL.format(lat=lat, lon=lon, a=ARCHIVE_START, b=ARCHIVE_END, L=lead)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                dst.write_bytes(r.read())
            time.sleep(2)                              # be polite to the free tier
            print(f"kept    {dst.name} ({dst.stat().st_size:,} bytes)")
            return dst
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 4:
                time.sleep(20 * (attempt + 1)); continue
            raise


def daily_from_hourly(path: Path) -> pd.DataFrame:
    """CSV (2-line header) -> per-day county-max-eligible hourly aggregates."""
    try:
        df = pd.read_csv(path, skiprows=3, encoding="utf-8")   # 2 metadata rows + blank
    except UnicodeDecodeError:                       # some API responses carry raw 0xB0 (°)
        df = pd.read_csv(path, skiprows=3, encoding="latin-1")
    df["time"] = pd.to_datetime(df["time"])
    df = df.set_index("time")
    # single-day variables are named with the offset suffix and a unit suffix:
    # "wind_gusts_10m_previous_day1 (km/h)" -> "wind_gusts_10m"
    df.columns = [c.split(" ")[0].rsplit("_previous_day", 1)[0] for c in df.columns]
    g = df.resample("D").agg({"temperature_2m": ["max", "min"],
                              "wind_speed_10m": "max",
                              "wind_gusts_10m": "max",
                              "precipitation": "sum"})
    g.columns = ["tmax", "tmin", "wind", "gust", "precip"]
    return g


def build_real_weather(lead: int, tag: str) -> pd.DataFrame:
    """County-MAX over the tripod, for one lead. Column names match weather_df()."""
    pts = []
    for i, (lat, lon, name) in enumerate(WX_POINTS):
        p = pull_point(lat, lon, lead, i)
        pts.append(daily_from_hourly(p))
    acc = pts[0].copy()
    for p in pts[1:]:
        for c in acc.columns:
            acc[c] = np.maximum(acc[c], p[c])
    acc = acc.rename(columns={"tmax": "tmax", "tmin": "tmin"})[
        ["wind", "gust", "precip", "tmax", "tmin"]]
    return acc.reindex(pd.date_range(ARCHIVE_START, ARCHIVE_END, freq="D"))


def combine_observed_and_forecast(base, real_wx, start=ARCHIVE_START):
    """Observed history before the archive opens; as-issued forecast from it on.

    The frozen design needs the full history for training and rolls; the previous-runs
    archive only exists 2024+, so training rows keep observed values and test rows get
    the forecast that existed the evening before (the whole point of the experiment).
    """
    full = base.copy()
    mask = full.index >= pd.Timestamp(start)
    full.loc[mask, real_wx.columns] = real_wx.reindex(full.index[mask]).values
    return full


def fold_real(year, g_obs, g_fc):
    """model.fold() split across two frames: observed training, forecast test."""
    hist = g_obs[(g_obs.index.year < year) & (g_obs.index.year >= year - 3)]
    h = hist[hist["target"].notna()]
    te = g_fc[g_fc.index.year == year]
    te = te[te["target"].notna()]
    usable = [f for f in FEATS if h[f].notna().any()]
    usable_w = [f for f in WFEATS if h[f].notna().any()]
    y = h["target"].values
    is_ev = (y >= TH).astype(int)
    soft = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                random_state=0, early_stopping=False)
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0,
                                        early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=np.where(is_ev, 5, 1.0))
    clf = HistGradientBoostingClassifier(max_iter=600, **soft)
    clf.fit(h[usable], is_ev, sample_weight=np.where(is_ev, 10, 1.0))
    clfw = HistGradientBoostingClassifier(max_iter=600, **soft)
    clfw.fit(h[usable_w], is_ev, sample_weight=np.where(is_ev, 10, 1.0))
    acts = te["target"]
    pred = pd.Series(np.expm1(reg.predict(te[usable])), index=te.index)
    prob = pd.Series(np.maximum(clf.predict_proba(te[usable])[:, 1],
                                clfw.predict_proba(te[usable_w])[:, 1]), index=te.index)
    base = pd.Series(h.assign(ev=is_ev).groupby(h.index.month)["ev"]
                     .mean().reindex([d.month for d in te.index]).values, index=te.index)
    return pd.DataFrame({"actual": acts, "predicted": pred, "probability": prob,
                         "baseline": base, "persistence": te["peak"]})


def r(x):
    return round(float(x), 4)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    base = daily_totals(FILES).join(weather_df(), how="inner")   # observed, frozen
    g1fc = add_features_lead(base, 1)
    # guard: an observed-forecast frame must reproduce the frozen folds EXACTLY
    for ty in TEST_YEARS:
        a = fold_real(ty, g1fc, g1fc)
        b, _ = fold(ty, g1fc)
        assert list(a.index) == list(b.index), f"guard index mismatch for {ty}"
        pd.testing.assert_series_equal(a["actual"], b["actual"])
        pd.testing.assert_series_equal(a["predicted"], b["predicted"])
        pd.testing.assert_series_equal(a["probability"], b["probability"])
        print(f"guard {ty}: fold_real == frozen fold (bit-identical)")

    leads_out = {}
    for L in LEADS:
        real_wx = build_real_weather(L, "alameda")
        full = combine_observed_and_forecast(base, real_wx)
        g_obs = add_features_lead(base, L)              # observed training, frozen design
        g_fc = add_features_lead(full, L)               # 2024+ = as-issued forecast
        per_year, panels = {}, []
        for ty in TEST_YEARS:
            df = fold_real(ty, g_obs, g_fc)
            panels.append(df)
            acts = df["actual"]
            per_year[str(ty)] = {**bl(acts, df["predicted"], "model"),
                                 **bl(acts, df["baseline"], "climatology"),
                                 **bl(acts, df["persistence"], "persist"),
                                 **bl(acts, df["probability"], "det"),
                                 "event_days": int((acts >= TH).sum())}
        all_df = pd.concat(panels)
        acts = all_df["actual"]
        pooled = {**bl(acts, all_df["predicted"], "model"),
                  **bl(acts, all_df["baseline"], "climatology"),
                  **bl(acts, all_df["persistence"], "persist"),
                  **bl(acts, all_df["probability"], "det"),
                  "event_days": int((acts >= TH).sum())}
        leads_out[str(L)] = dict(pooled=pooled, per_year=per_year)
        print(f"lead {L}: pooled model {pooled['model10']}/{pooled['model30']} "
              f"(perfect-weather reference: see leadtime.json)")

    res = dict(experiment="2.1 real past forecasts (perfect-weather gap)",
               label="issue-day labels; training on observed weather (frozen design); "
                     "test rows 2024-2025 scored on the as-issued previous_day{lead} forecast; "
                     "pooled-rank framing matches the PDF headline",
               threshold=TH, source="Open-Meteo Previous Runs API (CC-BY 4.0), "
                     f"pulls {ARCHIVE_START}..{ARCHIVE_END}, county-MAX over {len(WX_POINTS)} points",
               leads=leads_out)
    (REPORT / "realforecast.json").write_text(json.dumps(res, indent=1))

    leadtime = json.loads((REPORT / "leadtime.json").read_text())["leads"]
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    ax.plot(LEADS, [leads_out[str(L)]["pooled"]["model30"] for L in LEADS],
            color="#c0392b", ls="-", marker="o", lw=2, label="real forecast (top-30)")
    ax.plot(LEADS, [leadtime[str(L)]["pooled"]["model30"] for L in LEADS],
            color="#888", ls="--", marker="o", lw=2, label="perfect weather (top-30)")
    ax.plot(LEADS, [leads_out[str(L)]["pooled"]["climatology30"] for L in LEADS],
            color="#7f8c8d", ls=":", lw=1.4, label="climatology")
    ax.plot(LEADS, [leads_out[str(L)]["pooled"]["persist30"] for L in LEADS],
            color="#e68511", ls=":", lw=1.4, label="persistence")
    ax.set_xticks(LEADS); ax.set_xlabel("lead time (nights before the storm day)")
    ax.set_ylabel("share of ≥10,000-out storm days caught")
    ax.set_ylim(0, 1)
    ax.set_title("Catch vs lead time — as-issued forecast vs perfect weather", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout(); fig.savefig(REPORT / "fig_leadtime_real.png", dpi=130)
    print(json.dumps({L: leads_out[L]["pooled"] for L in leads_out}, indent=2))


if __name__ == "__main__":
    main()
