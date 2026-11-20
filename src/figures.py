"""PDF figures F1/F3/F4 (F2 lives in model.py's pred_vs_actual.png).

  python src/figures.py

F1 architecture diagram  -> report/fig_architecture.png
F3 ZIP priority bars     -> report/fig_zip.png        (from the shipped zip_priority.csv)
F4 per-fold permutation  -> report/fig_importance.png (both hold-out folds averaged,
   importance                                          no era leakage: each year's model
                                                       scores only its own year)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from config import FILES, PROC, REPORT, TEST_YEARS
from model import TH, add_features, daily_totals, fold, weather_df

PLAIN = {  # plain-English driver labels for the callout
    "peak_lag0": "today's final outages (peak_lag0)",
    "peak_lag1": "yesterday's outages (peak_lag1)",
    "roll7_mean": "7-day mean (roll7_mean)",
    "roll7_max": "worst day this week (roll7_max)",
    "gust_next": "tomorrow's peak gust (gust_next)",
    "gust3max_next": "48h gust envelope (gust3max_next)",
    "wet_wind_next": "wind x 3-day rain = tree-fall (wet_wind_next)",
    "psps_wind_next": "wind x dry-fuel streak (psps_wind_next)",
    "dry_wind_next": "wind when soils dry (dry_wind_next)",
    "precip3_next": "3-day rain ahead (precip3_next)",
    "hours_t": "hours-of-outage today (hours_t)",
    "doy_sin": "season (doy_sin)",
    "doy_cos": "season (doy_cos)",
    "peak_lag6": "outages a week ago (peak_lag6)",
    "peak_lag2": "outages 2 days ago (peak_lag2)",
    "hours_roll7_mean": "weekly outage-hours (hours_roll7_mean)",
    "tmin_next": "tomorrow's overnight low (tmin_next)",
    "tmax_next": "tomorrow's daytime high (tmax_next)",
    "precip_next": "tomorrow's rain (precip_next)",
    "wind_next": "tomorrow's sustained wind (wind_next)",
    "precip30_next": "30-day rain = fuel moisture (precip30_next)",
    "dry_streak_next": "dry-fuel streak (dry_streak_next)",
}
GRAY, ORANGE, BLUE = "#333333", "#e68511", "#1f77b4"


def f1_architecture():
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
    box = lambda x, y, w, h, fc: plt.Rectangle((x, y), w, h, fc=fc, ec=GRAY, lw=1.2, zorder=2)
    ax.add_patch(box(0.2, 3.9, 2.7, 1.7, "#f3f0e7"))
    ax.text(1.55, 5.15, "EAGLE-I (DOE/ORNL)", ha="center", fontsize=10.5, weight="bold")
    ax.text(1.55, 4.55, "county outage peaks\ndaily, 2018-2025\n(public archive)", ha="center", fontsize=8.2)
    ax.add_patch(box(0.2, 1.9, 2.7, 1.7, "#eaf3ef"))
    ax.text(1.55, 3.15, "HHS emPOWER", ha="center", fontsize=10.5, weight="bold")
    ax.text(1.55, 2.55, "ZIP counts of Medicare\nresidents on powered\ndevices (public, masked)", ha="center", fontsize=8.2)
    ax.add_patch(box(0.2, -0.1, 2.7, 1.7, "#eef1f7"))
    ax.text(1.55, 1.15, "NOAA via Open-Meteo", ha="center", fontsize=10.5, weight="bold")
    ax.text(1.55, 0.55, "3-station county max\nhistory + tomorrow's\nforecast (km/h)", ha="center", fontsize=8.2)

    ax.add_patch(box(3.5, 1.9, 2.6, 2.2, "#fdf6ec"))
    ax.text(4.8, 3.75, "22 engineered features", ha="center", fontsize=10.5, weight="bold")
    ax.text(4.8, 3.0, "outage lags + weekly windows\nweather LEADS (gust, rain,\ndry streak, wet-wind)\ncalendar (season)", ha="center", fontsize=8.2)
    for y0 in (4.75, 2.75, 0.75):                      # fan-in: every feed reaches the panel
        ax.annotate("", xy=(3.48, 3.0 + (y0 - 2.75) * 0.25), xytext=(2.95, y0), zorder=1,
                    arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.4,
                                    connectionstyle="arc3,rad=0.12"))

    heads = [("Impact regression", "ranks tomorrow's\nexpected customers out\n= the watchlist", 4.6),
             ("Storm classifier\n(all features)", "flags storm days\n(alerting layer)", 2.6),
             ("Storm classifier\n(weather only)", "cold-start crosscheck\n(also live-day input)", 0.6)]
    for t, s, y in heads:
        ax.add_patch(box(6.8, y - 0.85, 2.9, 1.75, "#fde9d0"))
        ax.text(8.25, y + 0.48, t, ha="center", fontsize=9.3, weight="bold")
        ax.text(8.25, y - 0.18, s, ha="center", fontsize=8.0)
        ax.annotate("", xy=(6.75, y), xytext=(6.15, 3.0 + (y - 2.6) * 0.2), zorder=1,
                    arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.4,
                                    connectionstyle="arc3,rad=0.12"))

    ax.add_patch(plt.Rectangle((0.2, 5.75), 9.5, 0.16, fc="#c94f4f", ec="none", zorder=2))
    ax.text(4.95, 5.62, "Rule: a forecast issued at END of day t sees outages through day t + tomorrow's weather (observed archive in tests; real forecast live). Nothing later.",
            ha="center", fontsize=8.4, style="italic", color="#c94f4f")
    ax.text(4.8, -0.55, "The ZIP list ranks measured emPOWER device counts; it does not change day to day. The model answers WHEN; the list answers WHERE.",
            ha="center", fontsize=8.6, color=GRAY)
    fig.savefig(REPORT / "fig_architecture.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def f3_zip():
    z = pd.read_csv(REPORT / "zip_priority.csv").head(10).iloc[::-1]
    labels = [f"{int(r.Zip_Code)}" + ("  (Tri-Valley)" if r.home_zip == "Tri-Valley" else "")
              for r in z.itertuples()]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    colors = [ORANGE if a == "PRE-PRIMARY" else BLUE for a in z["action"]]
    ax.barh(labels, z["Power_Dependent_Devices_DME"], color=colors, height=0.68)
    for i, (v, s) in enumerate(zip(z["Power_Dependent_Devices_DME"], z["share_pct"])):
        ax.text(v + 6, i, f"{int(v)}  ({s:.1f}%)", va="center", fontsize=8.4, color=GRAY)
    ax.set_xlabel("electricity-dependent Medicare devices in ZIP (emPOWER, public counts)")
    ax.set_title("Top-10 ZIPs by measured demand - orange = app's PRE-PRIMARY 'pre-stage first' list",
                 fontsize=9.5)
    ax.tick_params(axis="y", labelsize=9)
    ax.set_xlim(0, int(z["Power_Dependent_Devices_DME"].max() * 1.22))
    fig.tight_layout()
    fig.savefig(REPORT / "fig_zip.png", dpi=150)
    plt.close(fig)


def f4_importance():
    g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    accs = []
    for ty in TEST_YEARS:
        df, fits = fold(ty, g)
        usable = fits["usable"]
        te = g.loc[df.index, usable]                                  # feature matrix for this year
        y = np.log1p(np.clip(df["actual"].values, 0, None))
        r = permutation_importance(fits["reg"], te[usable], y, scoring="neg_mean_absolute_error",
                                   n_repeats=8, random_state=0)
        accs.append(pd.Series(r.importances_mean, index=usable))
    imp = pd.concat(accs, axis=1).mean(axis=1).sort_values()
    imp = imp[imp > 0].tail(12)
    labels = [PLAIN.get(k, k) for k in imp.index]
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.barh(labels, imp.values, color=BLUE, height=0.68)
    ax.set_xlabel("permutation importance (MAE increase on hold-out, log1p)", fontsize=9)
    ax.set_title("What the model leans on: today's outages + tomorrow's wind, rain and dryness",
                 fontsize=9.5)
    ax.tick_params(axis="y", labelsize=8.4)
    fig.savefig(REPORT / "fig_importance.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return imp


if __name__ == "__main__":
    f1_architecture()
    f3_zip()
    top = f4_importance()
    print("figures written:", [p.name for p in REPORT.glob("fig_*.png")])
    print("top drivers:", ", ".join(f"{k}({v:.3f})" for k, v in top.iloc[::-1].head(6).items()))
