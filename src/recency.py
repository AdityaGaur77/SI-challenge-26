"""2.9 Handle the 2025 change: weight recent years more, or a year-level factor.

  python src/recency.py

Writes report/recency.json. The 2025 hold-out showed the same weather producing
~2-4x fewer outages (grid hardening). Three variants are scored on the SAME
era-anchored folds / TH=10,000 / baselines as the frozen design; each is kept
only if held-out catch30 improves vs the frozen design, otherwise recorded as
tested-and-failed. Nothing is re-tuned silently.

  A  frozen (reference, re-scoped on the same folds)
  B  sample_weight x boost for the freshest training year (boost in {2.0, 3.0})
  C  + a year-index feature (position in the training window 0..2)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

from config import FILES, TEST_YEARS, REPORT
from model import fold, add_features, daily_totals, weather_df, WXCOLS, FEATS, WFEATS, TH
from model import catch_rate


def fold_variant(year, g, boost=None, year_feat=False):
    """model.fold() with optional recency weighting / year-index feature."""
    hist = g[(g.index.year < year) & (g.index.year >= year - 3)]
    h = hist[hist["target"].notna()].copy()
    if len(h) < 60:
        raise RuntimeError("too little history")
    h["yr_idx"] = h.index.year - (year - 3)         # 0 (oldest) .. 2 (freshest)
    feats = FEATS + (["yr_idx"] if year_feat else [])
    usable = [f for f in feats if h[f].notna().any()]
    usable_w = [f for f in WFEATS if h[f].notna().any()] + (["yr_idx"] if year_feat else [])
    y = h["target"].values
    is_ev = (y >= TH).astype(int)
    w = np.ones(len(h))
    if boost is not None:
        w = np.where(h["yr_idx"] >= 2, boost, 1.0)
    soft = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                random_state=0, early_stopping=False)
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0,
                                        early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=w * np.where(is_ev, 5, 1.0))
    clf = HistGradientBoostingClassifier(max_iter=600, **soft)
    clf.fit(h[usable], is_ev, sample_weight=w * np.where(is_ev, 10, 1.0))
    clfw = HistGradientBoostingClassifier(max_iter=600, **soft)
    clfw.fit(h[usable_w], is_ev, sample_weight=w * np.where(is_ev, 10, 1.0))
    te = g[g.index.year == year]
    if year_feat:
        te = te.assign(yr_idx=year - (year - 3))     # score-time position, constant
    te = te[te["target"].notna()]
    acts = te["target"]
    pred = pd.Series(np.expm1(reg.predict(te[usable])), index=te.index)
    prob = pd.Series(np.maximum(clf.predict_proba(te[usable])[:, 1],
                                clfw.predict_proba(te[usable_w])[:, 1]), index=te.index)
    base = pd.Series(h.assign(ev=is_ev).groupby(h.index.month)["ev"]
                     .mean().reindex([d.month for d in te.index]).values, index=te.index)
    df = pd.DataFrame({"actual": acts, "predicted": pred, "probability": prob,
                       "baseline": base, "persistence": te["peak"]}, index=te.index)
    return df


def r(x):
    return round(float(x), 3)


def score(df):
    acts = df["actual"]
    return dict(catch10=r(catch_rate(acts, df["predicted"], 10)[2]),
                catch30=r(catch_rate(acts, df["predicted"], 30)[2]),
                mae=int(round((acts - df["predicted"]).abs().mean(), 0)))


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    variants = {"A_frozen": dict(),
                "B_boost2.0": dict(boost=2.0),
                "B_boost3.0": dict(boost=3.0),
                "C_year_feat": dict(year_feat=True)}
    res = dict(experiment="2.9 2025 recency weighting",
               label="issue-day labels, perfect-weather features, frozen folds/threshold; "
                     "each variant kept ONLY if held-out catch30 improves (pooled or per fold)",
               variants={})
    for name, kw in variants.items():
        per_year, panels = {}, []
        for ty in TEST_YEARS:
            if name == "A_frozen":
                df, _ = fold(ty, g)
            else:
                df = fold_variant(ty, g, **kw)
            per_year[str(ty)] = score(df)
            panels.append(df)
        all_df = pd.concat(panels)
        pooled = score(all_df)
        res["variants"][name] = dict(per_year=per_year, pooled=pooled)
        print(name, "pooled", pooled, "per_year", per_year)
    (REPORT / "recency.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
