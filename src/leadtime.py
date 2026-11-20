"""2.2 Lead time: can the model call a storm 2, 3, or 5 nights out?

  python src/leadtime.py

Writes report/leadtime.json + report/fig_leadtime.png. A planner needs more than one
night to move a generator, so the frozen folds are re-run with the weather block moved
`lead` days ahead and target = peak(lead days ahead). Everything else obeys the locked
protocol (DECISIONS 2026-11-11): same era-anchored folds, TH=10,000, same baselines,
same metric definitions, new artifact under its own label, frozen headline untouched.

Framing label: pooled-rank catch (both hold-out years ranked together) — the SAME
framing as the PDF's frozen headline numbers (metrics.json catch30 36% at lead 1), with
per-year catch also recorded so no framing hides behind the chart.

Guard: at lead=1 the frame must equal the frozen add_features() output exactly, and the
pooled catch numbers must equal metrics.json — the experiment is otherwise the frozen
design with a moved weather window, nothing else.
"""
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import FILES, TEST_YEARS, REPORT
from model import fold, add_features, daily_totals, weather_df, WXCOLS, bl, catch_rate, TH

LEADS = (1, 2, 3, 5)


def add_features_lead(df: pd.DataFrame, lead: int) -> pd.DataFrame:
    """Mirror of model.add_features with the weather block moved `lead` days ahead.

    Non-weather features (lags, rolls, hours, season, dow) are byte-identical to the
    frozen design — they are known at issue time no matter the lead. Only the *_next
    weather columns shift to the target day and the target becomes peak(t+lead).
    """
    g = df.copy()
    for k in (0, 1, 2, 6):
        g[f"peak_lag{k}"] = g["peak"].shift(k)   # issue-day history — unchanged
    g["roll7_mean"], g["roll7_max"] = (g["peak"].rolling(7, min_periods=1).mean(),
                                       g["peak"].rolling(7, min_periods=1).max())
    g["hours_t"] = g["hours_out"]
    g["hours_roll7_mean"] = g["hours_out"].rolling(7, min_periods=1).mean()
    for w in WXCOLS:
        g[f"{w}_next"] = g[w].shift(-lead)
    g["gust3max_next"] = g["gust"].shift(-lead).rolling(3, min_periods=1).max()
    g["precip3_next"] = g["precip"].shift(-lead).rolling(3, min_periods=1).sum()
    g["wet_wind_next"] = g["gust_next"] * g["precip3_next"]
    g["dry_wind_next"] = g["gust_next"] * (g["precip3_next"] < 2)
    dry = (g["precip"] < 1.0).astype(int)
    g["dry_streak_next"] = dry.groupby((1 - dry).cumsum()).cumsum().shift(-lead)
    g["precip30_next"] = g["precip"].shift(-lead).rolling(30, min_periods=1).sum()
    g["psps_wind_next"] = g["gust_next"] * g["dry_streak_next"]
    # season/dow stay on the ISSUE day (frozen design); at 5 days the season offset
    # is negligible next to a 3-year training window, and lead 1 must stay identical
    g["doy_sin"], g["doy_cos"] = np.sin(2 * np.pi * g.index.day_of_year / 365.25), \
                                 np.cos(2 * np.pi * g.index.day_of_year / 365.25)
    g["dow"] = g.index.day_of_week
    g["target"] = g["peak"].shift(-lead)          # the day we must predict
    return g


def r(x):
    return round(float(x), 4)


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    base = daily_totals(FILES).join(weather_df(), how="inner")
    g1 = add_features(base)
    guard = add_features_lead(base, 1)
    pd.testing.assert_frame_equal(guard, g1)      # protocol guard: mirror is faithful

    res = dict(experiment="2.2 lead time",
               label="issue-day labels, perfect-weather (observed) weather at each lead, "
                     "pooled-rank framing (matches the PDF headline), per-year also recorded",
               threshold=TH, leads=list(LEADS), per_fold_framing_note=(
                   "frozen add_features output at lead 1 verified frame-identical; "
                   "pooled catch at lead 1 must equal metrics.json"))
    frozen = json.loads((REPORT / "metrics.json").read_text())
    res["lead1_matches_frozen"] = {}
    leads_out = {}
    for L in LEADS:
        g = g1 if L == 1 else add_features_lead(base, L)
        panels = [fold(ty, g)[0] for ty in TEST_YEARS]
        all_df = pd.concat(panels)
        acts, score = all_df["actual"], all_df["predicted"]
        pooled = {**bl(acts, score, "model"), **bl(acts, all_df["baseline"], "climatology"),
                  **bl(acts, all_df["persistence"], "persist"),
                  **bl(acts, all_df["probability"], "det")}
        per_year = {}
        for df, ty in zip(panels, TEST_YEARS):
            per_year[str(ty)] = {**bl(df["actual"], df["predicted"], "model"),
                                 **bl(df["actual"], df["baseline"], "climatology"),
                                 **bl(df["actual"], df["persistence"], "persist"),
                                 **bl(df["actual"], df["probability"], "det")}
        if L == 1:
            # protocol guard: the lead-1 pooled numbers ARE the frozen headline
            for k in ("model10", "model30", "climatology10", "climatology30",
                      "persist10", "persist30", "det10", "det30"):
                frozen_k = k.replace("model", "catch") if k.startswith("model") else \
                    {"climatology10": "climatology10", "climatology30": "climatology30",
                     "persist10": "persist10", "persist30": "persist30",
                     "det10": "det10", "det30": "det30"}[k]
                same = abs(pooled[k] - frozen[frozen_k]) < 1e-9
                res["lead1_matches_frozen"][k] = same
                if not same:
                    raise RuntimeError(f"lead-1 {k}={pooled[k]} != frozen "
                                       f"{frozen_k}={frozen[frozen_k]} — protocol broken")
        leads_out[str(L)] = dict(pooled=pooled, per_year=per_year,
                                 event_days_pooled=int((acts >= TH).sum()))

    # ---------------- the chart that goes in the PDF
    fig, ax = plt.subplots(figsize=(7.0, 4.6))
    styles = dict(model=("#c0392b", "-", "o"), det=("#1f6fb2", "-", "s"),
                  climatology=("#7f8c8d", "--", "^"), persist=("#e68511", "--", "D"))
    for tag, (color, ls, mk) in styles.items():
        ax.plot(LEADS, [leads_out[str(L)]["pooled"][f"{tag}30"] for L in LEADS],
                color=color, ls=ls, marker=mk, lw=2 if ls == "-" else 1.4,
                label={"model": "model watchlist (top-30)", "det": "alert layer (top-30)",
                       "climatology": "climatology (top-30)",
                       "persist": "persistence (top-30)"}[tag])
    ax.plot(LEADS, [leads_out[str(L)]["pooled"]["model10"] for L in LEADS],
            color="#c0392b", ls=":", marker="o", lw=1.2, alpha=0.75,
            label="model top-10")
    ax.set_xticks(LEADS); ax.set_xlabel("lead time (nights before the storm day)")
    ax.set_ylabel("share of ≥10,000-out storm days caught")
    ax.set_ylim(0, 1)
    ax.set_title("Catch vs lead time (pooled-rank, perfect weather)", fontsize=10)
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(alpha=0.25, lw=0.5)
    fig.tight_layout(); fig.savefig(REPORT / "fig_leadtime.png", dpi=130)

    res["leads"] = leads_out
    (REPORT / "leadtime.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({L: leads_out[L]["pooled"] for L in leads_out}, indent=2))


if __name__ == "__main__":
    main()
