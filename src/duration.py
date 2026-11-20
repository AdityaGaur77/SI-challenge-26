"""Duration target (WIN_PLAN 1.5): "long outage day" labels + customer-hours harm measure.

  .venv\\Scripts\\python.exe src\\duration.py   -> report/duration.json + console table

Definitions (stated, not hidden):
- A "run" is a maximal chain of samples with customers >= N where consecutive samples are
  <= 15 minutes apart. A data hole (gap > 15 min) BREAKS a run: it counts as neither outage
  time nor zero. A run's duration = last_sample_ts - first_sample_ts (conservative: the final
  interval of the block is not added). Run credit goes to the day the run STARTS.
- customer-hours(day) = sum over samples of customers * min(gap_to_next, 15 min) — a hole
  contributes nothing (no extrapolation into unknown time), which UNDERCOUNTS; stated.
- N = 10,000 (same storm threshold as the frozen model). H in {4, 8, 12} hours because the
  battery-duration source is still VERIFY-pending; if a source lands, H gets re-picked there.
- Experiment mirrors the frozen design: era-anchored folds (2024<-2021-23, 2025<-2022-24),
  same features, same HistGB hyperparameters, same baselines (climatology = month-of-year
  mean, persistence = last observed day), same top-k catch metric. This is a NEW experiment
  — the frozen headline numbers are never touched.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import FILES, PROC, REPORT, TEST_YEARS  # noqa: E402
from model import FEATS, WFEATS, add_features, daily_totals, weather_df  # noqa: E402

TH = 10_000
N_OUT = 10_000        # storm-scale level: shows the spike profile of big days
N_LABEL = 500         # label level for duration targets (the model's own "meaningful outage" bar)
HOURS = (4, 8, 12)
HOLE_MIN = 15          # a gap longer than this breaks a run
SOFT = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
            random_state=0, early_stopping=False)


def run_hours(ts: pd.Series, cust: pd.Series, n_out: int, hole_min: int = HOLE_MIN):
    """Longest continuous >=N run per day (credited to the run's START day).

    Pure function so tests/ can exercise the hole rule: a gap > hole_min minutes breaks
    a run and counts as neither outage time nor zero. Runs may cross midnight.
    """
    d = pd.DataFrame({"ts": ts, "customers": cust}).sort_values("ts").reset_index(drop=True)
    gap_h = d["ts"].shift(-1).sub(d["ts"]).dt.total_seconds() / 3600.0
    m = d["customers"] >= n_out
    gap_ok = ((gap_h > 0) & (gap_h <= hole_min / 60.0)).fillna(False)
    prev_cont = (m.shift(1, fill_value=False) & gap_ok.shift(1, fill_value=False).fillna(False))
    new_block = (m & ~prev_cont).cumsum()
    blocks = d[m].groupby(new_block[m]).agg(first=("ts", "min"), last=("ts", "max"),
                                            day=("ts", "min"))
    if blocks.empty:
        return pd.Series(dtype=float)
    blocks["dur_h"] = (blocks["last"] - blocks["first"]).dt.total_seconds() / 3600.0
    blocks["day"] = blocks["first"].dt.normalize()
    return blocks.groupby("day")["dur_h"].max()


def outage_frame(N_out: int):
    """Per-day longest-run hours at the given 'customers out' level N, + customer-hours."""
    d = pd.concat(pd.read_csv(PROC / f"eaglei_alameda_{y}.csv") for y in FILES)
    d["ts"] = pd.to_datetime(d["ts"], format="%Y-%m-%d %H:%M:%S")
    d = d.sort_values("ts").reset_index(drop=True)
    d["date"] = d["ts"].dt.normalize()
    gap_h = d["ts"].shift(-1).sub(d["ts"]).dt.total_seconds() / 3600.0
    d["dt_h"] = np.where((gap_h > 0) & (gap_h <= HOLE_MIN / 60.0), gap_h, 0.0)
    d["cust_h"] = d["customers"] * d["dt_h"]
    ch = d.groupby("date")["cust_h"].sum().rename("customer_hours")

    longest = run_hours(d["ts"], d["customers"], N_out)
    return ch, longest


def fold_like(year, g, target_col):
    """Same split/training as model.fold(), pointed at a different target column."""
    hist = g[(g.index.year < year) & (g.index.year >= year - 3)]
    h = hist[hist[target_col].notna()]
    te = g[g.index.year == year]
    te = te[te[target_col].notna()]
    usable = [f for f in FEATS if h[f].notna().any()]
    usable_w = [f for f in WFEATS if h[f].notna().any()]
    y = h[target_col].values
    is_ev = (y > 0).astype(int) if target_col.startswith("dur") else None
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0,
                                        early_stopping=False)
    if is_ev is not None:
        w = np.where(is_ev, 10, 1.0)
        reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=w)
    else:
        reg.fit(h[usable], np.log1p(np.clip(y, 0, None)),
                sample_weight=np.where(h["dur4_next"] > 0, 5, 1.0))
    lab = is_ev if is_ev is not None else (h[target_col] > 0).astype(int)
    clf = HistGradientBoostingClassifier(max_iter=600, **SOFT)
    clf.fit(h[usable], lab, sample_weight=np.where(lab > 0, 10, 1.0))
    pr = pd.Series(reg.predict(te[usable]), index=te.index)
    pp = pd.Series(clf.predict_proba(te[usable])[:, 1], index=te.index)
    bm = h.assign(_m=h.index.month).groupby("_m")[target_col].mean()   # train-only climatology
    return pd.DataFrame({"target": te[target_col], "predicted": pr, "probability": pp,
                         "persistence": g[target_col].shift(1).reindex(te.index),
                         "baseline": bm.reindex(te.index.month).values},
                        index=te.index)


def catch(table, pred_col, top):
    """(hits, events) for a binary label column: events = target > 0."""
    ev = table[table["target"] > 0]
    if len(ev) == 0:
        return 0, 0
    best = list(table[pred_col].nlargest(top).index)
    hits = int(sum(table.loc[d, "target"] > 0 for d in best))
    return hits, len(ev)


def main():
    ch, longest_spike = outage_frame(N_OUT)          # N=10,000: the storm-scale level
    ch2, longest = outage_frame(N_LABEL)             # N=500: the meaningful-outage level
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    for H in HOURS:
        g[f"dur{H}"] = (longest.reindex(g.index).fillna(0) >= H).astype(float)
    g["customer_hours"] = ch.reindex(g.index)
    for H in HOURS:
        g[f"dur{H}_next"] = g[f"dur{H}"].shift(-1)
    g["ch_next"] = g["customer_hours"].shift(-1)

    # ---- the 11 hold-out storm days: how long did each actually last? ----
    storms = g[(g.index.year.isin(TEST_YEARS)) & (g["peak"] >= TH)]
    ov = storms[["peak", "customer_hours"] + [f"dur{H}" for H in HOURS]].copy()
    ov["longest_h_at_10k"] = longest_spike.reindex(ov.index).round(2)
    ov["longest_h_at_500"] = longest.reindex(ov.index).round(2)
    print("Storm days 2024-2025 — peak vs how long the outage actually ran:")
    print(ov.rename(columns={"dur4": ">=4h", "dur8": ">=8h", "dur12": ">=12h"}).to_string())

    # ---- same folds, same features, same baselines on the new targets ----
    out = {"definitions": {
        "run": f"customers >= N for consecutive samples <= {HOLE_MIN} min apart; "
               "holes break a run (count as neither); duration = last-first ts",
        "customer_hours": "sum customers * min(gap,15min); holes contribute nothing (undercounts)",
        "N_storm_level": N_OUT,
        "N_label_level": N_LABEL,
        "H": list(HOURS),
        "H_source": "battery-duration source VERIFY-pending; 4/8/12 default",
        "folds": "era-anchored, identical to model.py"},
           "labels": {}, "customer_hours": {}}
    for H in HOURS:
        rows = []
        for ty in TEST_YEARS:
            df = fold_like(ty, g, f"dur{H}_next")
            rows.append(df)
        tab = pd.concat(rows)
        n_ev = int((tab.target > 0).sum())
        res = {"events": n_ev,
               "base_rate": round(float((tab.target > 0).mean()), 3)}
        for name, col in (("model", "probability"), ("climatology", "baseline"),
                          ("persistence", "persistence")):
            h10, _ = catch(tab, col, 10)
            h30, _ = catch(tab, col, 30)
            res[f"{name}_caught10"], res[f"{name}_caught30"] = h10, h30
        out["labels"][H] = res
        print(f"dur{H} (N={N_LABEL}): events {n_ev} | model "
              f"{res['model_caught10']}/{res['model_caught30']} @10/30 | clim "
              f"{res['climatology_caught10']}/{res['climatology_caught30']} | pers "
              f"{res['persistence_caught10']}/{res['persistence_caught30']}")

    tab = pd.concat([fold_like(ty, g, "ch_next") for ty in TEST_YEARS])
    err = (tab["predicted"] - tab["target"]).abs()
    pers = (tab["persistence"] - tab["target"]).abs()
    clim = (tab["baseline"] - tab["target"]).abs()
    out["customer_hours"] = {
        "mae_model": int(err.mean()), "mae_persistence": int(pers.mean()),
        "mae_climatology": int(clim.mean()),
        "median_day_customer_hours": int(tab["target"].median()),
        "note": "predicted on log1p scale, expm1'd; persistence = yesterday's customer-hours",
    }
    print(f"customer-hours: MAE model {err.mean():,.0f} | persistence {pers.mean():,.0f} | "
          f"climatology {clim.mean():,.0f} (median day {tab['target'].median():,.0f} cust-h)")

    (REPORT / "duration.json").write_text(json.dumps(out, indent=1))
    print("wrote report/duration.json")


if __name__ == "__main__":
    main()
