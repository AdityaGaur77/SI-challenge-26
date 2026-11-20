"""2.3 One model for many counties — PG&E Northern California (WIN_PLAN 2.3).

  python src/one_model.py

Writes report/one_model.json. Same frozen design (era-anchored folds, TH=10,000,
identical features/hyperparameters/seeds). Scaled target: next-day share of the
county's customers out (counties are 749,404 / 485,326 / 844,031 / 213,483 people,
2024 EAGLE-I snapshot — the only file that publishes `total_customers`). Two county
features, both leakage-safe: log(customers) and log(1 + usual outage level), where
'usual outage level' is the county's training-window median peak, computed inside
each fold from training rows only. Training includes the other counties; the TEST
county contributes nothing to its own fold (\"a county it never saw\").

Weather points per county follow ONE rule for every county (census internal point
±0.35 deg, the same rule as item 3.6 — never hand-picked), pulled fresh here and
cached as data/processed/weather_{tag}_ti.csv. Report both framings and keep the
winner per the plan — no silent re-tuning in either direction.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import urllib.request
import urllib.error
import time

from config import RAW, PROC, REPORT, UA, FILES, TEST_YEARS, WX_URL
from model import add_features, daily_totals, weather_df, TH, FEATS, WFEATS, catch_rate
from run_county import internal_point, tripod

from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

COUNTIES = {"alameda": "06001", "contracosta": "06013", "santaclara": "06085", "sonoma": "06097"}
WX_KEYS = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum",
           "wind_speed_10m_max", "wind_gusts_10m_max")


def county_customers(tag, fips) -> int:
    """Median total_customers for the 2024 snapshot (median over the year's rows)."""
    cache = PROC / f"county_customers_{tag}.json"
    if cache.exists():
        return int(json.loads(cache.read_text())["median_customers"])
    from pull import open_any
    vals, fi, ci = [], None, None
    with open_any(RAW / "eaglei_2024.bin") as r:
        for line in r:
            if fi is None:
                keys = [c.strip().lower().lstrip("\ufeff") for c in line.strip().split(",")]
                fi = next(i for i, c in enumerate(keys) if "fips" in c)
                ci = next(i for i, c in enumerate(keys) if c == "total_customers")
                continue
            parts = line.rstrip("\n").split(",")
            if parts[fi].strip().zfill(5) == fips:
                try:
                    vals.append(int(float(parts[ci])))
                except ValueError:
                    pass
    out = dict(fips=fips, median_customers=int(np.median(vals)), n_rows=len(vals))
    cache.write_text(json.dumps(out))
    return out["median_customers"]


def fetch_tripod_weather(tag, pts):
    """Internal-point tripod weather for a county (3-station county-MAX), cached."""
    out = PROC / f"weather_{tag}_ti.csv"
    if out.exists() and out.stat().st_size > 1000:
        print(f"cached  {out.name}")
        return out
    acc = {}
    for lat, lon, label in pts:
        url = WX_URL.format(lat=lat, lon=lon, a="2018-01-01", b="2025-12-31")
        for attempt in range(5):
            try:
                with urllib.request.urlopen(
                        urllib.request.Request(url, headers={"User-Agent": UA}),
                        timeout=300) as r:
                    wx = json.load(r)["daily"]
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or attempt == 4:
                    raise
                time.sleep(15 * (attempt + 1))
        for i, day in enumerate(wx["time"]):
            e = acc.setdefault(day, {})
            for k in WX_KEYS:
                v = wx[k][i]
                if v is not None:
                    e[k] = max(e.get(k, -1e9), v)
    import csv
    with open(out, "w", newline="") as w:
        wr = csv.writer(w); wr.writerow(["time", *WX_KEYS])
        wr.writerows([d, *[acc[d].get(k, "") for k in WX_KEYS]] for d in sorted(acc))
    print(f"saved   {out.name} ({len(acc)} days, 3 stations, county-MAX)")
    return out


def build_frame(tag, wx_path, files=None):
    files = FILES if files is None else files
    d = daily_totals(files, tag).join(weather_df(wx_path), how="inner")
    g = add_features(d)
    return g


def usual_log_of(g_tag, year) -> float:
    """log1p of the county's median peak in the 3 years before `year` — issue-time
    knowledge (the county's own past), identical legality to lag features."""
    h = g_tag[(g_tag.index.year >= year - 3) & (g_tag.index.year < year)]["peak"].dropna()
    return float(np.log1p(h.median())) if len(h) else 0.0


def fold_one(year, train_tags, test_tag, frames, cust_map):
    """Era-anchored pooled fold; scoring stays in customers (>=10,000 = event)."""
    hist = []
    for t in train_tags:
        h = frames[t][(frames[t].index.year < year) & (frames[t].index.year >= year - 3)]
        h = h[h["target"].notna()].copy()
        h["log_cust"] = np.log(cust_map[t])
        h["usual_log"] = usual_log_of(frames[t], year)
        h["y_share"] = h["target"] / cust_map[t]
        hist.append(h)
    h = pd.concat(hist)
    usable = [f for f in FEATS if h[f].notna().any()] + ["log_cust", "usual_log"]
    usable_w = [f for f in WFEATS if h[f].notna().any()] + ["log_cust", "usual_log"]
    y = h["y_share"].values
    y_ev = h["target"].values >= TH
    w = np.ones(len(h))
    soft = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                random_state=0, early_stopping=False)
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0,
                                        early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=w * np.where(y_ev, 5, 1.0))
    clf = HistGradientBoostingClassifier(max_iter=600, **soft)
    clf.fit(h[usable], y_ev.astype(int), sample_weight=w * np.where(y_ev, 10, 1.0))
    clfw = HistGradientBoostingClassifier(max_iter=600, **soft)
    clfw.fit(h[usable_w], y_ev.astype(int), sample_weight=w * np.where(y_ev, 10, 1.0))
    te = frames[test_tag][frames[test_tag].index.year == year]
    te = te[te["target"].notna()].copy()
    te["log_cust"] = np.log(cust_map[test_tag])
    te["usual_log"] = usual_log_of(frames[test_tag], year)
    acts = te["target"]
    # predicted share -> customers (rank identical either way; back-out for the artifact)
    pred = pd.Series(np.expm1(reg.predict(te[usable])) * cust_map[test_tag], index=te.index)
    prob = pd.Series(np.maximum(clf.predict_proba(te[usable])[:, 1],
                                clfw.predict_proba(te[usable_w])[:, 1]), index=te.index)
    base = pd.Series(h.assign(ev=y_ev).groupby(h.index.month)["ev"]
                     .mean().reindex([d.month for d in te.index]).values, index=te.index)
    return pd.DataFrame({"actual": acts, "predicted": pred, "probability": prob,
                         "baseline": base, "persistence": te["peak"]})


def r(x):
    return round(float(x), 3)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    cust = {tag: county_customers(tag, fips) for tag, fips in COUNTIES.items()}
    print("county customers:", json.dumps(cust))

    frames = {}
    for tag in COUNTIES:
        ilat, ilon = internal_point(COUNTIES[tag])
        pts = tripod(ilat, ilon)
        print(f"{tag}: internal point ({ilat:.4f}, {ilon:.4f})")
        wx = fetch_tripod_weather(tag, pts)
        g = build_frame(tag, wx)
        g = g.assign(cust=cust[tag], tag=tag)
        frames[tag] = g

    # two framings: LOCO (a county the model never saw) and pooled_all (all four in)
    runs = {}
    for kind in ("LOCO", "pooled_all"):
        per_year_out = {}
        for leave in COUNTIES:
            train_tags = [t for t in COUNTIES if t != leave] if kind == "LOCO" else list(COUNTIES)
            print(f"\n=== {kind}: hold out {leave} ===")
            for ty in TEST_YEARS:
                df = fold_one(ty, train_tags, leave, frames, cust)
                acts = df["actual"]
                n, _, r10, _ = catch_rate(acts, df["predicted"], 10)
                _, _, r30, _ = catch_rate(acts, df["predicted"], 30)
                ma = int(round((acts - df["predicted"]).abs().mean(), 0))
                per_year_out.setdefault(leave, {})[str(ty)] = dict(
                    event_days=int(n), catch10=r(r10), catch30=r(r30), mae=ma)
                print(f"  {ty}: events {n} · catch10 {r10:.0%} · catch30 {r30:.0%} · MAE {ma:,}")
        runs[kind] = per_year_out

    # compare with the per-county models (frozen multi_county.json) — same folds
    frozen_raw = json.loads((REPORT / "multi_county.json").read_text())
    frozen = {r["county"]: r for r in frozen_raw if isinstance(r, dict) and "county" in r}
    summary = {}
    for tag in COUNTIES:
        loco_ev = sum(runs["LOCO"][tag][y]["event_days"] for y in (str(TEST_YEARS[0]), str(TEST_YEARS[1])))
        loco_hits = sum(runs["LOCO"][tag][y]["catch30"] * runs["LOCO"][tag][y]["event_days"]
                        for y in (str(TEST_YEARS[0]), str(TEST_YEARS[1])))
        pooled_ev = sum(runs["pooled_all"][tag][y]["event_days"]
                        for y in (str(TEST_YEARS[0]), str(TEST_YEARS[1])))
        pooled_hits = sum(runs["pooled_all"][tag][y]["catch30"] * runs["pooled_all"][tag][y]["event_days"]
                          for y in (str(TEST_YEARS[0]), str(TEST_YEARS[1])))
        summary[tag] = dict(
            loco_catch30_pooled=r(loco_hits / loco_ev) if loco_ev else None,
            pooled_all_catch30_pooled=r(pooled_hits / pooled_ev) if pooled_ev else None,
            per_county_model_catch30=frozen.get(tag, {}).get("catch30"),
            per_county_model_catch10=frozen.get(tag, {}).get("catch10"),
            event_days=loco_ev)
    res = dict(experiment="2.3 one model for many counties (PG&E Northern California)",
               label="issue-day labels, era-anchored folds, TH=10,000; internal-point tripod "
                     "rule (±0.35°, no hand-picking); scaled share-of-customers target; "
                     "leakage-safe county features",
               customers=cust, runs=runs, comparison=summary,
               note=("LOCO = tested county excluded from its own fold. Rankings use the same "
                     "10,000-customer event definition as the per-county models. Reference: "
                     "report/multi_county.json (hand-picked tripods, unscaled target)."))
    (REPORT / "one_model.json").write_text(json.dumps(res, indent=1))
    print("\n--- comparison (pooled over 2024+2025) ---")
    for tag, s in summary.items():
        print(f"{tag}: LOCO {s['loco_catch30_pooled']} · pooled-all {s['pooled_all_catch30_pooled']} "
              f"· per-county {s['per_county_model_catch30']} (n={s['event_days']})")
    print("\nwrote report/one_model.json")


if __name__ == "__main__":
    main()
