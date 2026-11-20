"""2.5 More signals, each one tested (WIN_PLAN 2.5).

  python src/signals.py

Writes report/signals.json — an ablation table of what each signal group adds on
the SAME era-anchored frozen folds, TH=10,000. A group is kept only if held-out
catch improves vs the frozen design; otherwise it is reported as tested-and-failed.

  A  frozen design (reference)
  B  + heat-wave / warm-night features (trailing-30-day counts ending tomorrow;
     the load-driven outage driver)
  C  + leaf-season feature (Mar-Nov = leaf-covered canopy; the tree-fall driver)
  D  + official-alert features (IEM VTEC, same archive as 2.4: alert tomorrow +
     trailing-3-day alert count — both from the Alameda zones)
  E  everything from B/C/D together

Not testable honestly within the schedule, stated plainly:
  - wind direction through a 3-point county MAX tripod (max of directions is not a
    direction) — would need station-level features, which would change the tripwire
    design; skipped rather than faked.
  - lightning: no usable public archive reached (commercial or unwieldy); skipped.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

from config import FILES, TEST_YEARS, RAW, REPORT
from model import add_features, daily_totals, weather_df, FEATS, WFEATS, TH, catch_rate
from baselines import load_alert_rows, alert_known_at_issue, alert_known_covers_next_three


def add_signal_columns(g: pd.DataFrame, alert_rows: pd.DataFrame) -> pd.DataFrame:
    """Return g with the candidate signal columns added (frozen columns untouched)."""
    g = g.copy()
    tmax = g["tmax"]
    tmin = g["tmin"]
    g["heat_wave_next"] = (tmax >= 35.0).rolling(30, min_periods=1).sum().shift(-1)
    g["warm_night_next"] = (tmin >= 21.0).rolling(30, min_periods=1).sum().shift(-1)
    g["leaf_next"] = pd.Series(((g.index.month >= 3) & (g.index.month <= 11)).astype(float),
                               index=g.index).shift(-1).fillna(0.0)
    # alerts: KNOWN at issue time (end of day t), covering t+1 or t+1..t+3
    g["alert_tomorrow_known"] = [float(alert_known_at_issue(alert_rows, d)) for d in g.index]
    g["alert3_known"] = [float(alert_known_covers_next_three(alert_rows, d)) for d in g.index]
    return g


def fold_with_feats(year, g, feats, wfeats):
    hist = g[(g.index.year < year) & (g.index.year >= year - 3)]
    h = hist[hist["target"].notna()]
    usable = [f for f in feats if h[f].notna().any()]
    usable_w = [f for f in wfeats if h[f].notna().any()]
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
    te = g[g.index.year == year]
    te = te[te["target"].notna()]
    acts = te["target"]
    pred = pd.Series(np.expm1(reg.predict(te[usable])), index=te.index)
    return pd.DataFrame({"actual": acts, "predicted": pred})


def r(x):
    return round(float(x), 3)


def catch(df):
    return dict(catch10=r(catch_rate(df["actual"], df["predicted"], 10)[2]),
                catch30=r(catch_rate(df["actual"], df["predicted"], 30)[2]))


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    flags = load_alert_rows(RAW)
    g = add_signal_columns(add_features(daily_totals(FILES).join(weather_df(), how="inner")), flags)

    HEAT = ["heat_wave_next", "warm_night_next"]
    LEAF = ["leaf_next"]
    ALERT = ["alert_tomorrow_known", "alert3_known"]
    variants = {
        "A_frozen": (FEATS, WFEATS),
        "B_heat": (FEATS + HEAT, WFEATS + HEAT),
        "C_leaf": (FEATS + LEAF, WFEATS + LEAF),
        "D_alert": (FEATS + ALERT, WFEATS + ALERT),
        "E_all": (FEATS + HEAT + LEAF + ALERT, WFEATS + HEAT + LEAF + ALERT),
    }
    res = dict(experiment="2.5 more signals, each one tested",
               label="issue-day labels, era-anchored folds, TH=10,000; frozen design = reference",
               variants={})
    for name, (feats, wfeats) in variants.items():
        per_year, panels = {}, []
        for ty in TEST_YEARS:
            df = fold_with_feats(ty, g, feats, wfeats)
            per_year[str(ty)] = catch(df)
            panels.append(df)
        all_df = pd.concat(panels)
        pooled = catch(all_df)
        res["variants"][name] = dict(per_year=per_year, pooled=pooled)
        print(name, "pooled", pooled, per_year)
    (REPORT / "signals.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
