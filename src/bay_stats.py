"""Bay-Area pooled headline (WIN_PLAN 1.6) + statistics that survive a hard question (1.7).

  .venv\\Scripts\\python.exe src\\bay_stats.py     -> report/bay_stats.json + report/bay_events.csv

Conventions (never mix silently — MEMORY.md rule):
- POOLED-BY-EVENTS: a storm event is one (county, fold, day) triple. Each fold flags its own
  top-k days (that is how multi_county.py counts caught_days). Headline = sum(caught) /
  sum(events) over all four counties and both folds (50 events expected: 11+6+18+15).
- The frozen Alameda headline in metrics.json uses a different convention (ranks pooled across
  BOTH test years, then top-k). This script recomputes it only to add a bootstrap CI, and
  asserts the reconstructed hit days equal metrics.json's hit_days before reporting.
- Baselines get the identical pooling and flagging treatment.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import COUNTIES, FILES, PROC, REPORT, TEST_YEARS  # noqa: E402
from model import add_features, daily_totals, fold, weather_df  # noqa: E402

TH = 10_000
NEAR_MISS = 5_000
RNG = np.random.default_rng(0)
N_BOOT = 10_000
K_GRID = (5, 10, 15, 20, 25, 30, 40, 50, 60, 90)
WX_PATH = {tag: (PROC / "weather.csv" if tag == "alameda" else PROC / f"weather_{tag}.csv")
           for tag in COUNTIES}


def sign_test(b: int, c: int) -> float:
    """Exact two-sided sign test on discordant pairs (b: model-only, c: baseline-only)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n * 2
    return float(min(1.0, p))


def boot_ci(mask: np.ndarray) -> dict:
    """Percentile CI for a mean of booleans, resampling the events with replacement."""
    est = float(mask.mean())
    draws = np.array([mask[RNG.integers(0, len(mask), len(mask))].mean() for _ in range(N_BOOT)])
    return {"n": int(len(mask)), "caught": int(mask.sum()), "rate": round(est, 3),
            "ci95": [round(float(np.percentile(draws, 2.5)), 3),
                     round(float(np.percentile(draws, 97.5)), 3)]}


def main():
    events = []            # one row per (county, fold, storm day)
    flags = []             # one row per (county, fold, flagged day in top-30 or top-10)
    per_county = {}

    for tag in COUNTIES:
        g = add_features(daily_totals(FILES, tag).join(weather_df(WX_PATH[tag]), how="inner"))
        ev_c = fl_c = 0
        for ty in TEST_YEARS:
            df, _ = fold(ty, g)
            rk = {
                "wl": df["predicted"].rank(ascending=False, method="min"),
                "det": df["probability"].rank(ascending=False, method="min"),
                "pers": df["persistence"].rank(ascending=False, method="min"),
                "clim": df["baseline"].rank(ascending=False, method="min"),
            }
            for d in df.index[df["actual"] >= TH]:
                a = df.loc[d, "actual"]
                events.append(dict(county=tag, fold=ty, date=d.date().isoformat(), actual=int(a),
                                   rank_wl=int(rk["wl"].loc[d]),
                                   **{f"caught{k}_{m}": int(rk[m].loc[d] <= k)
                                      for k in (10, 30) for m in rk}))
                ev_c += 1
            for k in (10, 30):
                top = df["predicted"].nlargest(k).index
                for d in top:
                    a = df.loc[d, "actual"]
                    flags.append(dict(county=tag, fold=ty, k=k, date=d.date().isoformat(),
                                      actual=int(a),
                                      band=("storm" if a >= TH else
                                            "near_miss" if a >= NEAR_MISS else "quiet")))
                    fl_c += 1
        per_county[tag] = dict(events=ev_c, top30_flag_days=fl_c)

    ev = pd.DataFrame(events)
    fl = pd.DataFrame(flags)
    (REPORT / "bay_events.csv").write_text(ev.to_csv(index=False))

    n_events = len(ev)
    pooled = {f"caught{k}_{m}": boot_ci(ev[f"caught{k}_{m}"].values == 1)
              for k in (10, 30) for m in ("wl", "det", "pers", "clim")}

    # paired test: watchlist vs persistence, both at top-30 (the planner's watchlist size)
    b = int(((ev.caught30_wl == 1) & (ev.caught30_pers == 0)).sum())
    c = int(((ev.caught30_wl == 0) & (ev.caught30_pers == 1)).sum())
    both = int(((ev.caught30_wl == 1) & (ev.caught30_pers == 1)).sum())
    neither = int(((ev.caught30_wl == 0) & (ev.caught30_pers == 0)).sum())
    diff_boot = np.array([
        (ev.caught30_wl.values == 1)[RNG.integers(0, n_events, n_events)].mean()
        - (ev.caught30_pers.values == 1)[RNG.integers(0, n_events, n_events)].mean()
        for _ in range(N_BOOT)])
    paired = {"b_model_only": b, "c_persistence_only": c, "both": both, "neither": neither,
              "diff_pooled": round(b / n_events - c / n_events, 3),
              "diff_ci95": [round(float(np.percentile(diff_boot, 2.5)), 3),
                            round(float(np.percentile(diff_boot, 97.5)), 3)],
              "sign_test_p_two_sided": round(sign_test(b, c), 4)}

    # false-alarm side of the same flagging convention
    fa = {}
    for k in (10, 30):
        f_k = fl[fl.k == k]
        fa[f"top{k}"] = {"flag_days": int(len(f_k)),
                         **{band: int((f_k.band == band).sum())
                            for band in ("storm", "near_miss", "quiet")},
                         "useful_share_storm_plus_near": round(
                             float((f_k.band != "quiet").mean()), 3)}

    # cost view: how many flagged days to accept for half / most of the storms.
    # caught@k = the event's watchlist rank within its own fold is <= k (rank_wl is stored
    # per event, so any k works — not just the 10/30 recorded as flags).
    cost = {}
    k50 = k80 = None
    for k in K_GRID:
        got = int((ev["rank_wl"] <= k).sum())
        cost[k] = {"caught": got, "of": n_events, "rate": round(got / n_events, 3)}
        if k50 is None and got / n_events >= 0.5:
            k50 = k
        if k80 is None and got / n_events >= 0.8:
            k80 = k

    # ---- frozen Alameda headline CI (metrics.json convention: ranks over both years) ----
    gal = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    frames = [fold(ty, gal)[0] for ty in TEST_YEARS]
    both_pred = pd.concat([f["predicted"] for f in frames])
    both_act = pd.concat([f["actual"] for f in frames])
    rank_all = both_pred.rank(ascending=False, method="min")
    ev_al = both_act[both_act >= TH]
    ranks = rank_all.loc[ev_al.index]
    mjson = json.loads((REPORT / "metrics.json").read_text())
    recon_hits = sorted(str(d.date()) for d in ev_al.index[ranks <= 30])
    if recon_hits != sorted(mjson["hit_days"]):
        raise RuntimeError(f"convention guard failed: reconstructed {recon_hits} != "
                           f"metrics.json hit_days {sorted(mjson['hit_days'])}")
    al_boots10 = np.array([(ranks.values[RNG.integers(0, len(ranks), len(ranks))] <= 10).mean()
                           for _ in range(N_BOOT)])
    al_boots30 = np.array([(ranks.values[RNG.integers(0, len(ranks), len(ranks))] <= 30).mean()
                           for _ in range(N_BOOT)])
    alameda_ci = {
        "convention": "metrics.json: ranks pooled over both hold-out years, then top-k",
        "events": int(len(ev_al)),
        "catch10": {"rate": mjson["catch10"],
                    "ci95": [round(float(np.percentile(al_boots10, 2.5)), 3),
                             round(float(np.percentile(al_boots10, 97.5)), 3)]},
        "catch30": {"rate": mjson["catch30"],
                    "ci95": [round(float(np.percentile(al_boots30, 2.5)), 3),
                             round(float(np.percentile(al_boots30, 97.5)), 3)]},
    }

    per_c = {}
    for tag in COUNTIES:
        e = ev[ev.county == tag]
        per_c[tag] = {"events": int(len(e)),
                      "caught30_wl": int(e.caught30_wl.sum()),
                      "caught10_wl": int(e.caught10_wl.sum()),
                      "caught30_pers": int(e.caught30_pers.sum()),
                      "caught10_pers": int(e.caught10_pers.sum())}

    out = {
        "convention": "pooled-by-events: each fold flags its own top-k; headline = sum(caught)/sum(events) over 4 counties x 2 folds",
        "counties": list(COUNTIES),
        "events_total": n_events,
        "pooled": pooled,
        "paired_watchlist_vs_persistence_top30": paired,
        "false_alarm_side": fa,
        "cost_view": {"grid_k": list(K_GRID), "caught_at_k": {str(k): v for k, v in cost.items()},
                      "k_to_catch_half": k50, "k_to_catch_most_80pct": k80},
        "per_county": per_c,
        "alameda_frozen_headline_ci": alameda_ci,
        "seed": 0, "n_boot": N_BOOT,
    }
    (REPORT / "bay_stats.json").write_text(json.dumps(out, indent=1))

    print(f"events pooled: {n_events}")
    for k in (10, 30):
        r = pooled[f"caught{k}_wl"]
        p = pooled[f"caught{k}_pers"]
        cl = pooled[f"caught{k}_clim"]
        d = pooled[f"caught{k}_det"]
        print(f"top-{k}: watchlist {r['caught']}/{r['n']} = {r['rate']:.0%} "
              f"(CI {r['ci95'][0]:.0%}-{r['ci95'][1]:.0%}) | persistence {p['rate']:.0%} "
              f"(CI {p['ci95'][0]:.0%}-{p['ci95'][1]:.0%}) | climatology {cl['rate']:.0%} "
              f"| detection {d['rate']:.0%}")
    print(f"paired top-30: model-only {b}, persistence-only {c}, both {both}, neither {neither} "
          f"-> diff {paired['diff_pooled']:+.0%}, p={paired['sign_test_p_two_sided']}")
    print(f"false alarms: top-30 flags {fa['top30']['flag_days']} -> storms {fa['top30']['storm']}, "
          f"near-miss(>=5k) {fa['top30']['near_miss']}, quiet {fa['top30']['quiet']}")
    print(f"cost: catch half with k={k50}, catch 80% with k={k80}")
    print(f"alameda frozen headline CI: catch30 {alameda_ci['catch30']['rate']:.0%} "
          f"CI {alameda_ci['catch30']['ci95'][0]:.0%}-{alameda_ci['catch30']['ci95'][1]:.0%}")
    print("per county:", json.dumps(per_c))
    print("wrote report/bay_stats.json + report/bay_events.csv")


if __name__ == "__main__":
    main()
