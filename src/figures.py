"""PDF figures F1/F3/F4/F5 (F2 lives in model.py's pred_vs_actual.png). Every figure is drawn at its
printed width so the 12 pt text is 12 pt on the page.

  python src/figures.py

F1 architecture diagram  -> report/fig_architecture.png
F3 ZIP priority bars     -> report/fig_zip.png        (from the shipped zip_priority.csv)
F5 pooled catch curves   -> report/fig_fairtest_pdf.png (read from fairtest.json, no re-run)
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
    "peak_lag0": "today's final outages",
    "peak_lag1": "yesterday's outages",
    "roll7_mean": "7-day mean",
    "roll7_max": "worst day this week",
    "gust_next": "tomorrow's peak gust",
    "gust3max_next": "48h gust envelope",
    "wet_wind_next": "wind x 3-day rain = tree-fall",
    "psps_wind_next": "wind x dry-fuel streak",
    "dry_wind_next": "wind when soils dry",
    "precip3_next": "3-day rain ahead",
    "hours_t": "hours-of-outage today",
    "doy_sin": "season",
    "doy_cos": "season",
    "peak_lag6": "outages a week ago",
    "peak_lag2": "outages 2 days ago",
    "hours_roll7_mean": "weekly outage-hours",
    "tmin_next": "tomorrow's overnight low",
    "tmax_next": "tomorrow's daytime high",
    "precip_next": "tomorrow's rain",
    "wind_next": "tomorrow's sustained wind",
    "precip30_next": "30-day rain = fuel moisture",
    "dry_streak_next": "dry-fuel streak",
}
GRAY, ORANGE, BLUE = "#333333", "#e68511", "#1f77b4"


W = 6.9      # printed width in inches: every figure is drawn at its printed size so 12 pt is 12 pt
plt.rcParams.update({"font.size": 12, "axes.titlesize": 12, "axes.labelsize": 12,
                     "xtick.labelsize": 12, "ytick.labelsize": 12, "legend.fontsize": 12})


def f1_architecture():
    fig, ax = plt.subplots(figsize=(W, 4.15))
    ax.axis("off"); ax.set_xlim(0, W); ax.set_ylim(0, 4.15)

    def box(x, y, w, h, fc, title, sub, sub_y=None):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=GRAY, lw=1.2, zorder=2))
        ax.text(x + w / 2, y + h - 0.27, title, ha="center", va="center", fontsize=12,
                weight="bold", zorder=3)
        ax.text(x + w / 2, y + (0.3 if sub_y is None else sub_y), sub, ha="center", va="center", fontsize=12, zorder=3)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=1,
                    arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.4))

    h = 0.8
    ys = (3.3, 2.25, 1.2, 0.1)                     # four rows, top to bottom
    box(0.05, ys[0], 2.0, h, "#f3f0e7", "EAGLE-I", "county outages")
    box(0.05, ys[1], 2.0, h, "#eef1f7", "Open-Meteo", "weather, forecast")
    box(0.05, ys[3], 2.0, h, "#eaf3ef", "HHS emPOWER", "ZIP device counts")
    box(2.45, 1.4, 1.7, 2.7, "#fdf6ec", "22 features", "outage lags,\nweather leads,\nseason", sub_y=1.3)
    arrow(2.1, ys[0] + h / 2, 2.4, 3.1)
    arrow(2.1, ys[1] + h / 2, 2.4, 2.65)
    heads = [("Impact regression", "the watchlist"),
             ("Storm classifier", "all features"),
             ("Storm classifier", "weather only")]
    for (t, s_), y in zip(heads, ys[:3]):
        box(4.45, y, 2.4, h, "#fde9d0", t, s_)
        arrow(4.2, 2.75, 4.4, y + h / 2)
    box(4.45, ys[3], 2.4, h, "#e4efe4", "ZIP list", "measured counts")
    arrow(2.1, ys[3] + h / 2, 4.4, ys[3] + h / 2)
    fig.savefig(REPORT / "fig_architecture.png", dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def f3_zip():
    z = pd.read_csv(REPORT / "zip_priority.csv").head(10).iloc[::-1]
    labels = [f"{int(r.Zip_Code)}" for r in z.itertuples()]
    fig, ax = plt.subplots(figsize=(4.4, 2.6))
    colors = [ORANGE if a == "PRE-PRIMARY" else BLUE for a in z["action"]]
    ax.barh(labels, z["Power_Dependent_Devices_DME"], color=colors, height=0.7)
    for i, v in enumerate(z["Power_Dependent_Devices_DME"]):
        ax.text(v + 6, i, f"{int(v)}", va="center", fontsize=12, color=GRAY)
    ax.set_xlabel("devices per ZIP (emPOWER)")
    ax.set_xlim(0, int(z["Power_Dependent_Devices_DME"].max() * 1.15))
    fig.tight_layout()
    fig.savefig(REPORT / "fig_zip.png", dpi=200)
    plt.close(fig)


def f5_fairtest():
    """Pooled 2024+2025 catch curves, read from report/fairtest.json (no re-run of the test)."""
    import json
    cur = json.loads((REPORT / "fairtest.json").read_text())["curves"]
    ks = ["10", "15", "30", "50"]
    sty = [("model", "watchlist (model)", "#c0392b", "-", "o"),
           ("warning", "warning feed", "#1f6fb2", "-", "s"),
           ("logistic", "logistic regression", "#6c3483", "--", "D"),
           ("gust", "gust rule", "#e68511", "--", "^"),
           ("persistence", "persistence", "#7f8c8d", ":", "x")]
    fig, ax = plt.subplots(figsize=(5.4, 3.1))
    for m, lab, c, ls, mk in sty:
        ys = [sum(cur[y][m][k]["caught"] for y in cur) / sum(cur[y][m][k]["events"] for y in cur)
              for k in ks]
        ax.plot([int(k) for k in ks], [v * 100 for v in ys], color=c, ls=ls, marker=mk, lw=2,
                ms=6, label=lab)
    ax.set_xticks([int(k) for k in ks])
    ax.set_xlabel("flagged days per county-year")
    ax.set_ylabel("big days caught (%)")
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 20, 40, 60])
    ax.grid(alpha=0.25, lw=0.5)
    ax.legend(loc="upper center", ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(REPORT / "fig_fairtest_pdf.png", dpi=200)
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
    imp = imp[imp > 0].tail(8)
    labels = [PLAIN.get(k, k) for k in imp.index]
    fig, ax = plt.subplots(figsize=(5.4, 2.9))
    ax.barh(labels, imp.values, color=BLUE, height=0.7)
    ax.set_xlabel("permutation importance (error increase on hold-out)")
    fig.tight_layout()
    fig.savefig(REPORT / "fig_importance.png", dpi=200)
    plt.close(fig)
    return imp


def f6_county_map():
    """16-county dot map (replaces the unreadable app screenshot): blue = measured, orange = baseline level."""
    import json
    from config import CENTROIDS16
    pk = json.loads((REPORT / "county_packs.json").read_text())["counties"]
    names = {"alameda": "Alameda", "contracosta": "Contra Costa", "kern": "Kern", "marin": "Marin",
             "monterey": "Monterey", "nevada": "Nevada", "placer": "Placer", "plumas": "Plumas",
             "sacramento": "Sacramento", "sanfrancisco": "San Francisco", "sanjoaquin": "San Joaquin",
             "sanmateo": "San Mateo", "santaclara": "Santa Clara", "santacruz": "Santa Cruz",
             "solano": "Solano", "sonoma": "Sonoma"}
    # label offsets in points (dx, dy) and alignment; chosen for legibility only
    bay = {"alameda": (8, -2, "left"), "contracosta": (6, 13, "left"), "santaclara": (8, -6, "left"),
           "sanmateo": (-8, -8, "right"), "sanfrancisco": (-8, 4, "right"), "marin": (-8, 4, "right"),
           "sonoma": (-8, 0, "right"), "solano": (8, 3, "left"), "santacruz": (-8, -8, "right"),
           "sanjoaquin": (8, -4, "left"), "sacramento": (8, 3, "left"), "monterey": (8, 0, "left")}
    far = {"kern": (8, 0, "left"), "plumas": (-8, 0, "right"), "nevada": (8, 6, "left"),
           "placer": (8, -8, "left"), "monterey": (8, 0, "left")}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 3.9), gridspec_kw=dict(width_ratios=[1, 1.35]))
    for ax, lab, lim in ((a1, far, (-123.5, -117.0, 35.0, 40.5)), (a2, bay, (-124.5, -119.0, 36.0, 39.0))):
        for t, (lat, lon) in CENTROIDS16.items():
            if not (lim[0] < lon < lim[1] and lim[2] < lat < lim[3]):
                continue
            c = BLUE if pk[t]["label"] == "measured" else ORANGE
            ax.scatter(lon, lat, s=90, color=c, edgecolor="white", lw=0.8, zorder=3)
            if t in lab:
                dx, dy, ha = lab[t]
                ax.annotate(names[t], (lon, lat), xytext=(dx, dy), textcoords="offset points",
                            ha=ha, va="center", fontsize=12, zorder=4)
        ax.set_xlim(lim[0], lim[1])
        ax.set_ylim(lim[2], lim[3])
        ax.set_aspect(1 / np.cos(np.radians(37.8)))
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(alpha=0.25, lw=0.5)
    a1.set_title("Statewide", fontsize=12)
    a2.set_title("Bay Area and Central Coast", fontsize=12)
    from matplotlib.lines import Line2D
    fig.legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, ms=9, label="measured"),
                        Line2D([], [], marker="o", ls="", color=ORANGE, ms=9, label="baseline level")],
               loc="lower center", ncol=2, fontsize=12, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(REPORT / "fig_county_map.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    f1_architecture()
    f3_zip()
    f6_county_map()
    f5_fairtest()
    top = f4_importance()
    print("figures written:", [p.name for p in REPORT.glob("fig_*.png")])
    print("top drivers:", ", ".join(f"{k}({v:.3f})" for k, v in top.iloc[::-1].head(6).items()))
