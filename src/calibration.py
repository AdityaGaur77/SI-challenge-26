"""2.8 Honest probabilities: reliability, Brier vs baselines, and size ranges.

  python src/calibration.py

Writes report/calibration.json + report/reliability.png. Uses the frozen fold design
(src/model.py fold(): TH=10,000, era-anchored 2024<-2021-23 / 2025<-2022-24, same
features/baselines) and writes a NEW artifact under its own experiment label — the
frozen headline artifacts are never touched (DECISIONS 2026-11-11 protocol, rule 2).

Two judge-facing questions:
  1. Is the storm probability honest? Binned reliability + Brier against the two
     baselines (month climatology, two-cell persistence). The probability quotes in
     judge-facing copy stay gated until this passes (DECISIONS protocol rule 4).
  2. How big is tomorrow, as a range? q10/q50/q90 quantile heads on the same features:
     a planner needs the bad case, not just the point forecast. Quantile heads use
     plain sample weights on purpose — they must estimate unconditional quantiles,
     not the event-upweighted storm view.
"""
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingRegressor

from config import FILES, TEST_YEARS, REPORT
from model import fold, add_features, daily_totals, weather_df, TH, FEATS

QUANTILES = (0.1, 0.5, 0.9)
HEAD_EDGES = (0.5, 0.7, 0.9)          # where the quoted probabilities live


# --------------------------------------------------------------- pure helpers
def brier(prob, actual, th=TH):
    """Mean squared error of a probability forecast against event/none."""
    ev = (np.asarray(actual) >= th).astype(float)
    return float(np.mean((np.asarray(prob, dtype=float) - ev) ** 2))


def wilson(k, n, z=1.96):
    """Wilson score interval for an observed rate k/n (never leaves [0, 1])."""
    if n <= 0:
        return 0.0, 1.0
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def reliability_bins(prob, actual, n_bins=8, th=TH):
    """Quantile bins of predicted probability: mean predicted vs observed rate.

    Hand-rolled quantile binning: qcut's duplicates="drop" can silently drop rows
    when probabilities clump (many tied zeros), which would corrupt the reliability
    curve. Here every row is assigned: min goes to bin 0, max to the top bin, and
    tied edges collapse bins (reported honestly as fewer, larger bins).
    """
    prob, actual = np.asarray(prob, dtype=float), np.asarray(actual)
    ev = (actual >= th).astype(float)
    edges = np.unique(np.quantile(prob, np.linspace(0, 1, n_bins + 1)))
    if len(edges) == 1:                     # constant probabilities: one honest bin
        return [dict(bin=0, n=int(len(prob)), pred=float(np.mean(prob)),
                     obs=float(np.mean(ev)))]
    b = np.clip(np.searchsorted(edges, prob, side="left") - 1, 0, len(edges) - 2)
    out = []
    for i in range(len(edges) - 1):
        sel = b == i
        if not sel.any():                   # a collapsed edge can empty a nominal bin
            continue
        out.append(dict(bin=i, n=int(sel.sum()), pred=float(np.mean(prob[sel])),
                        obs=float(np.mean(ev[sel]))))
    return out


def head_bins(prob, actual, edges=HEAD_EDGES, th=TH):
    """Fixed high-risk slices: 'what happened when we said p >= X'."""
    prob, actual = np.asarray(prob, dtype=float), np.asarray(actual)
    ev = (actual >= th).astype(float)
    out = []
    for e in edges:
        sel = prob >= e
        n, k = int(sel.sum()), int(ev[sel].sum())
        lo, hi = wilson(k, n)
        out.append(dict(edge=e, n=n, events=k, obs=float(np.mean(ev[sel])) if n else None,
                        pred=float(np.mean(prob[sel])) if n else None,
                        obs_ci=[round(lo, 3), round(hi, 3)]))
    return out


def pinball(pred, actual, q):
    """Pinball (quantile) loss: 0 when the q-quantile prediction is exact."""
    d = np.asarray(actual, dtype=float) - np.asarray(pred, dtype=float)
    return float(np.mean(np.maximum(q * d, (q - 1) * d)))


def persist_two_bin(g, year, th=TH):
    """Event rate of the fold's training years split by 'yesterday was an event'.

    The calibration counterpart of the persistence ranker: turn yesterday's peak
    into a probability the same way a planner would learn it from history.
    """
    hist = g[(g.index.year < year) & (g.index.year >= year - 3)]
    h = hist[hist["target"].notna()]
    ev = h["target"] >= th
    hi = h["peak"] >= th
    return (float(ev[hi].mean()) if hi.any() else 0.0,
            float(ev[~hi].mean()) if (~hi).any() else 0.0)


def quantile_heads(year, g):
    """q10/q50/q90 quantile regressors, exactly the fold's training frame + features."""
    hist = g[(g.index.year < year) & (g.index.year >= year - 3)]
    h = hist[hist["target"].notna()]
    te = g[g.index.year == year]
    te = te[te["target"].notna()]
    usable = [f for f in FEATS if h[f].notna().any()]
    y = np.log1p(np.clip(h["target"].values, 0, None))
    out = pd.DataFrame(index=te.index)
    for q in QUANTILES:
        m = HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=600,
                                          learning_rate=0.05, max_leaf_nodes=15,
                                          min_samples_leaf=15, random_state=0,
                                          early_stopping=False)
        m.fit(h[usable], y)
        out[q] = np.expm1(m.predict(te[usable]))
    return out, h["target"].values


def coverage(qdf, actual, th=TH):
    """Interval coverage overall, on event days, and does the bad case reach storm scale."""
    actual = np.asarray(actual, dtype=float)
    inside = (np.asarray(qdf[0.1]) <= actual) & (actual <= np.asarray(qdf[0.9]))
    ev = actual >= th
    return dict(n=int(len(actual)), coverage_all=float(np.mean(inside)),
                coverage_events=float(np.mean(inside[ev])) if ev.any() else None,
                q90_reaches_th=float(np.mean(np.asarray(qdf[0.9])[ev] >= th)) if ev.any() else None,
                median_width=float(np.median(np.asarray(qdf[0.9]) - np.asarray(qdf[0.1]))))


def watch_audit(df):
    """Predicted probability on the days the watchlist ranks top — the quote check."""
    ranks = df["predicted"].rank(ascending=False, method="first")
    out = {}
    for top in (10, 30):
        sel = (ranks <= top).to_numpy()
        n, k = int(sel.sum()), int((np.asarray(df["actual"]) >= TH)[sel].sum())
        lo, hi = wilson(k, n)
        out[f"top{top}"] = dict(n=n, events=k, obs=k / n,
                                pred=float(np.mean(np.asarray(df["probability"])[sel])),
                                obs_ci=[round(lo, 3), round(hi, 3)])
    return out


def r(x):
    return round(float(x), 4)


# ------------------------------------------------------------------- pipeline
def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))

    frames, per_year, event_rows = {}, {}, []
    for year in TEST_YEARS:
        df, _ = fold(year, g)
        p_hi, p_lo = persist_two_bin(g, year)
        # a hole day's "yesterday" is unknown (NaN) -> falls to the base-rate cell,
        # which is the honest two-cell persistence probability for no information
        df = df.assign(p_prob=np.where(df["persistence"] >= TH, p_hi, p_lo))
        qdf, y_train = quantile_heads(year, g)
        assert list(qdf.index) == list(df.index), "quantile frame must match fold frame"

        cov = coverage(qdf, df["actual"])
        # global training quantiles: the no-features quantile baseline (pinball race)
        qg = np.quantile(y_train, QUANTILES)
        pin_m = float(np.mean([pinball(qdf[q], df["actual"], q) for q in QUANTILES]))
        pin_g = float(np.mean([pinball(np.full(len(df), v), df["actual"], q)
                               for q, v in zip(QUANTILES, qg)]))
        per_year[year] = dict(
            p_hi_persist=r(p_hi), p_lo_persist=r(p_lo),
            brier=dict(model=r(brier(df["probability"], df["actual"])),
                       climatology=r(brier(df["baseline"], df["actual"])),
                       persistence=r(brier(df["p_prob"], df["actual"]))),
            reliability=reliability_bins(df["probability"], df["actual"]),
            heads=head_bins(df["probability"], df["actual"]),
            watch=watch_audit(df), quantiles=cov,
            pinball=dict(model=r(pin_m), global_baseline=r(pin_g)),
            quantile_baseline=[r(v) for v in qg])
        frames[year] = df

        ev = df[df["actual"] >= TH]
        for d, row in ev.iterrows():
            event_rows.append(dict(date=d.strftime("%Y-%m-%d"), year=year,
                                   actual=int(row["actual"]),
                                   predicted=int(row["predicted"]),
                                   probability=r(row["probability"]),
                                   q10=int(qdf.loc[d, 0.1]), q50=int(qdf.loc[d, 0.5]),
                                   q90=int(qdf.loc[d, 0.9])))

    all_df = pd.concat(frames.values())
    br = dict(model=r(brier(all_df["probability"], all_df["actual"])),
              climatology=r(brier(all_df["baseline"], all_df["actual"])),
              persistence=r(brier(all_df["p_prob"], all_df["actual"])))
    bss = r(1 - br["model"] / br["climatology"]) if br["climatology"] > 0 else None
    heads = head_bins(all_df["probability"], all_df["actual"])
    top = [h for h in heads if h["edge"] == 0.9][0]
    enough = top["n"] >= 5
    inside = top["obs_ci"][0] <= top["pred"] <= top["obs_ci"][1]
    gate = ("PASS" if enough and inside and bss is not None and bss > 0 else
            "INSUFFICIENT" if not enough else "FAIL")

    res = dict(experiment="2.8 calibration",
               label="issue-day labels, perfect-weather features, frozen folds/threshold/baselines",
               threshold=TH, test_years=list(TEST_YEARS), test_days=int(len(all_df)),
               event_days=int((all_df["actual"] >= TH).sum()),
               brier=br, brier_skill_vs_climatology=bss,
               reliability=reliability_bins(all_df["probability"], all_df["actual"]),
               heads=heads, watch=watch_audit(all_df),
               event_day_ranges=sorted(event_rows, key=lambda e: -e["actual"]),
               per_year={str(k): v for k, v in per_year.items()},
               quote_gate=dict(status=gate, top_bin_n=top["n"],
                               top_bin_obs=top["obs"], top_bin_pred=top["pred"],
                               rule="quotes un-gated only if p>=0.9 bin has n>=5, "
                                    "observed rate inside its own Wilson CI, and BSS>0"))

    (REPORT / "calibration.json").write_text(json.dumps(res, indent=1))

    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    ax.plot([0, 1], [0, 1], color="#888", lw=1, ls="--", label="perfect calibration")
    b = res["reliability"]
    ax.scatter([x["pred"] for x in b], [x["obs"] for x in b], s=70, color="#1f6fb2",
               zorder=3, label="probability bins (8 quantile bins)")
    for x in b:                                    # bin sizes, so thin bins stay honest
        ax.annotate(x["n"], (x["pred"], x["obs"]), textcoords="offset points",
                    xytext=(5, 4), fontsize=7, color="#555")
    hz = [h for h in heads if h["n"]]
    ax.scatter([h["pred"] for h in hz], [h["obs"] for h in hz], marker="^", s=80,
               color="#c0392b", zorder=4, label="high-risk slices (p ≥ 0.5 / 0.7 / 0.9)")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xlabel("mean predicted storm probability")
    ax.set_ylabel("observed share of storm days (≥ 10,000 out)")
    ax.set_title(f"Reliability — storm probability on {TEST_YEARS} hold-outs "
                 f"(issue-day labels)\nBrier: model {br['model']:.3f} · "
                 f"climatology {br['climatology']:.3f} · persistence {br['persistence']:.3f}",
                 fontsize=10)
    ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(REPORT / "reliability.png", dpi=130)
    print(json.dumps({k: res[k] for k in ("brier", "brier_skill_vs_climatology",
                                          "heads", "watch", "quote_gate")}, indent=2))


if __name__ == "__main__":
    main()
