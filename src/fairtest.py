"""B1/B5 fair test: every method on the same days, at the same flag budget.

  python src/fairtest.py

Protocol is locked in DECISIONS.md (2026-11-12, Part A3). Nothing here is tuned.
Writes report/fairtest.json + report/fig_fairtest.png.

Methods, all ranked on the same county-days:
  model       frozen per-county design, regression head (predicted peak)
  warning     NWS VTEC wind/storm/fire-weather products known by end of issue day,
              covering t+1; county code + pre-registered NWS zones
  gust        as-issued forecast gust (km/h); binary point >= 50
  logistic    same features/rows, L2 logistic, P(event)
  persistence today's final peak
  climatology training-window month-of-year event rate

Years: 2024 is the development year; 2025 is the final test, run once and reported
as-is (the four-county 2025 numbers were already seen earlier and are labeled).
"""
import json
import math
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import COUNTIES, FILES, PROC, RAW, REPORT, UA
from model import FEATS, TH, add_features, daily_totals, weather_df
from leadtime import add_features_lead
from realforecast import (combine_observed_and_forecast, daily_from_hourly, fold_real)

try:
    from scipy.stats import binomtest
except Exception:                                    # pragma: no cover
    binomtest = None

LEAD = 1
DEV_YEAR = 2024
FINAL_YEAR = 2025
BUDGETS = (10, 15, 30, 50)
ALERT_PHENOMS = ("HW", "WI", "EW", "FW", "SR", "SV", "WS")
ALERT_SIGS = ("W", "Y", "A")
SIG_RANK = {"W": 3, "Y": 2, "A": 1}
PHENOM_RANK = {"WS": 7, "HW": 6, "SV": 5, "EW": 4, "FW": 3, "SR": 2, "WI": 1}
WARN_UGC = {
    "alameda": {"CAC001", "CAZ508", "CAZ510", "CAZ515"},
    "contracosta": {"CAC013", "CAZ508", "CAZ510", "CAZ515"},
    "santaclara": {"CAC085", "CAZ512", "CAZ513", "CAZ515", "CAZ529"},
    "sonoma": {"CAC097", "CAZ503", "CAZ504", "CAZ506"},
}
ARCHIVE_START = "2024-01-01"
ARCHIVE_END = "2025-12-31"
WXURL = ("https://previous-runs-api.open-meteo.com/v1/forecast"
         "?latitude={lat}&longitude={lon}&timezone=America%2FLos_Angeles"
         "&start_date={a}&end_date={b}"
         "&hourly=temperature_2m_previous_day{L},wind_speed_10m_previous_day{L},"
         "wind_gusts_10m_previous_day{L},precipitation_previous_day{L}"
         "&wind_speed_unit=kmh&format=csv")


def r(x, n=3):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return round(float(x), n)


# ---------------------------------------------------------------- weather pulls
def pull_point(tag, i, lat, lon):
    """Cache one county tripod point's as-issued previous-day forecast."""
    dst = RAW / f"wxfc_{tag}_{i}_day{LEAD}.csv"
    if dst.exists() and dst.stat().st_size > 10_000:
        return dst
    # Alameda's frozen 2.1 pull already exists under the old point-index name.
    old = RAW / f"wxfc_{i}_day{LEAD}.csv"
    if tag == "alameda" and old.exists() and old.stat().st_size > 10_000:
        return old
    url = WXURL.format(lat=lat, lon=lon, a=ARCHIVE_START, b=ARCHIVE_END, L=LEAD)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                dst.write_bytes(resp.read())
            time.sleep(1.5)
            print(f"  kept {dst.name} ({dst.stat().st_size:,} bytes)")
            return dst
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 5:
                time.sleep(15 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"could not pull {dst.name}")


def real_weather(tag, pts):
    daily = [daily_from_hourly(pull_point(tag, i, lat, lon))
             for i, (lat, lon, _) in enumerate(pts)]
    acc = daily[0].copy()
    for p in daily[1:]:
        for c in acc.columns:
            acc[c] = np.maximum(acc[c], p[c])
    return acc[["wind", "gust", "precip", "tmax", "tmin"]].reindex(
        pd.date_range(ARCHIVE_START, ARCHIVE_END, freq="D"))


# ---------------------------------------------------------------- warnings
def load_warning_rows():
    frames = []
    for y in range(2021, 2026):
        p = RAW / f"iem_mtr_{y}_W.csv"
        if not p.exists():
            raise RuntimeError(f"missing alert pull {p}")
        d = pd.read_csv(p, parse_dates=["ISSUED", "EXPIRED"])
        frames.append(d[d["PHENOM"].isin(ALERT_PHENOMS)
                        & d["SIG"].isin(ALERT_SIGS)
                        & d["NWS_UGC"].isin(set().union(*WARN_UGC.values()))])
    return pd.concat(frames, ignore_index=True)


def warning_for_day(rows, issue_day):
    """(flag, score) for a warning known by END of issue_day and covering t+1."""
    end = issue_day + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    tgt = issue_day + pd.Timedelta(days=1)
    sub = rows[(rows["ISSUED"] <= end) & (rows["EXPIRED"] >= tgt)]
    if sub.empty:
        return 0, 0.0
    sev = max(SIG_RANK.get(s, 0) for s in sub["SIG"])
    ph = max(PHENOM_RANK.get(p, 0) for p in sub["PHENOM"])
    return 1, 100.0 * sev + 10.0 * ph


def add_warnings(df, rows):
    out = []
    for d in df.index:
        out.append(warning_for_day(rows, d))
    df = df.copy()
    df["warning"] = [x[0] for x in out]
    df["warning_score"] = [x[1] for x in out]
    return df


# ---------------------------------------------------------------- logistic
def logistic_scores(h, usable, te, C=1e3):
    y = (h["target"].values >= TH).astype(int)
    med = h[usable].median()
    pipe = Pipeline([("sc", StandardScaler()),
                     ("lr", LogisticRegression(max_iter=2000, C=C,
                                               class_weight="balanced", random_state=0))])
    pipe.fit(h[usable].fillna(med), y)
    return pd.Series(pipe.predict_proba(te[usable].fillna(med))[:, 1], index=te.index)


# ---------------------------------------------------------------- evaluation
def top_k(score, k, eligible=None):
    s = score.dropna()
    if eligible is not None:
        s = s[eligible.reindex(s.index).fillna(False).astype(bool)]
    return set(s.sort_values(ascending=False).index[:k])


def top_k_warning_first(panel, k):
    """B5 pair product at an equal flag budget: every warning day first (ordered by
    the model), then the highest-scoring non-warning days until k flags are used."""
    warn = panel.index[panel["warning"] == 1]
    rest = panel.index[panel["warning"] != 1]
    ordered = list(panel.loc[warn, "predicted"].sort_values(ascending=False).index) + \
              list(panel.loc[rest, "predicted"].sort_values(ascending=False).index)
    return set(ordered[:k])


def caught_vector(panel, flagged):
    """One row per event day: caught 1/0. Event = actual >= TH."""
    ev = panel[panel["actual"] >= TH]
    return pd.DataFrame({"county": panel.attrs.get("county", ""),
                         "date": ev.index,
                         "actual": ev["actual"].values,
                         "caught": [int(d in flagged) for d in ev.index]})


def bootstrap_ci(caught, n_boot=10000, seed=0):
    a = np.asarray(caught, dtype=float)
    if len(a) == 0:
        return [None, None]
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(n_boot, len(a)))
    vals = a[idx].mean(axis=1)
    return [r(float(np.percentile(vals, 2.5)), 4), r(float(np.percentile(vals, 97.5)), 4)]


def paired_ci(model_caught, base_caught, n_boot=10000, seed=0):
    a = np.asarray(model_caught, dtype=float)
    b = np.asarray(base_caught, dtype=float)
    if len(a) == 0:
        return [None, None]
    d = a - b
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    vals = d[idx].mean(axis=1)
    return [r(float(np.percentile(vals, 2.5)), 4), r(float(np.percentile(vals, 97.5)), 4)]


def mcnemar(model_caught, base_caught):
    a = np.asarray(model_caught, dtype=int)
    b = np.asarray(base_caught, dtype=int)
    n01 = int(((a == 1) & (b == 0)).sum())
    n10 = int(((a == 0) & (b == 1)).sum())
    n = n01 + n10
    if n == 0:
        return dict(model_only=0, baseline_only=0, p=None)
    if binomtest is not None:
        p = float(binomtest(n01, n, 0.5).pvalue)
    else:                                            # exact two-sided fallback
        k = min(n01, n10)
        p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return dict(model_only=n01, baseline_only=n10, p=r(p, 4))


def bootstrap_spearman(df, n_boot=10000, seed=0):
    """95% CI for the warning-day Spearman rank correlation (resample days)."""
    if len(df) < 4:
        return [None, None]
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n_boot):
        s = df.iloc[rng.integers(0, len(df), len(df))]
        if s["predicted"].nunique() > 1 and s["actual"].nunique() > 1:
            v = s["predicted"].corr(s["actual"], method="spearman")
            if not math.isnan(v):
                vals.append(v)
    if not vals:
        return [None, None]
    return [r(float(np.percentile(vals, 2.5)), 4), r(float(np.percentile(vals, 97.5)), 4)]


# ---------------------------------------------------------------- main
def build_panels():
    """Build every (county, year) panel once; shared by src/fairtest.py and src/b4_variants.py.
    Returns (panels, train_warning_mean): panels keyed (tag, ty) -> dict(df, te, h, usable)."""
    warn_rows = load_warning_rows()
    panels = {}
    train_warning_mean = {}
    for tag, cfg in COUNTIES.items():
        print(f"\n=== {tag} ===")
        base = daily_totals(FILES, tag).join(
            weather_df(PROC / ("weather.csv" if tag == "alameda" else f"weather_{tag}.csv")),
            how="inner")
        g_obs = add_features_lead(base, LEAD)
        rw = real_weather(tag, cfg["pts"])
        full = combine_observed_and_forecast(base, rw)
        g_fc = add_features_lead(full, LEAD)
        wrows = warn_rows[warn_rows["NWS_UGC"].isin(WARN_UGC[tag])]
        for ty in (DEV_YEAR, FINAL_YEAR):
            df = fold_real(ty, g_obs, g_fc)
            df["gust"] = g_fc.loc[df.index, "gust_next"]
            df = add_warnings(df, wrows)
            hist = g_obs[(g_obs.index.year < ty) & (g_obs.index.year >= ty - 3)]
            h = hist[hist["target"].notna()]
            usable = [f for f in FEATS if h[f].notna().any()]
            te = g_fc.loc[df.index]
            df["logistic"] = logistic_scores(h, usable, te)
            df.attrs["county"] = tag
            panels[(tag, ty)] = dict(df=df, te=te, h=h, usable=usable)
            print(f"  {ty}: {len(df)} days, {int((df['actual'] >= TH).sum())} events, "
                  f"{int(df['warning'].sum())} warning days")
        # training-window mean actual peak on warning days (for B5 size baseline).
        # Store the SUM and the COUNT so the pooled baseline is weighted by days,
        # not an equal average of four county means (protocol amendment noted in
        # DECISIONS 2026-11-12: pooling method fixed before rerun, not by result).
        for ty in (DEV_YEAR, FINAL_YEAR):
            hist = g_obs[(g_obs.index.year < ty) & (g_obs.index.year >= ty - 3)]
            h = hist[hist["target"].notna()]
            wd = [d for d in h.index if warning_for_day(wrows, d)[0]]
            if wd:
                train_warning_mean[(tag, ty)] = dict(
                    sum=float(h.loc[wd, "target"].sum()), n=int(len(wd)),
                    mean=float(h.loc[wd, "target"].mean()))
            else:
                train_warning_mean[(tag, ty)] = dict(
                    sum=float(h["target"].sum()), n=int(len(h)),
                    mean=float(h["target"].mean()))
    return panels, train_warning_mean


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    panels, train_warning_mean = build_panels()

    methods = {
        "model": "predicted",
        "warning": "warning_score",
        "gust": "gust",
        "logistic": "logistic",
        "persistence": "persistence",
        "climatology": "baseline",
        "pair_warning_then_model": None,   # warning says when; model orders/fills
    }
    out = dict(experiment="B1/B5 fair test",
               protocol="DECISIONS 2026-11-12 Part A3 (locked before this run)",
               counties=list(COUNTIES), development_year=DEV_YEAR, final_year=FINAL_YEAR,
               budgets=list(BUDGETS), threshold=TH,
               weather="Open-Meteo Previous Runs _previous_day1, county-MAX over the "
                       "frozen tripod; training rows observed (archive starts 2024)",
               label="2024 development; 2025 final (four-county 2025 already known - sanity check)",
               per_county={}, curves={}, binary={}, b5={}, bootstrap={}, generated_at=datetime.now(timezone.utc).isoformat())

    # -------- equal-budget curves, per year and pooled
    for year in (DEV_YEAR, FINAL_YEAR):
        out["per_county"][str(year)] = {}
        curve = {m: {} for m in methods}
        for tag in COUNTIES:
            panel = panels[(tag, year)]["df"]
            out["per_county"][str(year)][tag] = {}
            for m, col in methods.items():
                out["per_county"][str(year)][tag][m] = {}
                for k in BUDGETS:
                    if m == "pair_warning_then_model":
                        flagged = top_k_warning_first(panel, k)
                    else:
                        elig = panel["warning"] == 1 if m == "warning" else None
                        flagged = top_k(panel[col], k, elig)
                    ev = panel[panel["actual"] >= TH]
                    hits = int(sum(d in flagged for d in ev.index))
                    out["per_county"][str(year)][tag][m][k] = dict(
                        events=len(ev), caught=hits, catch=(hits / len(ev)) if len(ev) else None,
                        flagged=len(flagged))
                    curve[m].setdefault(k, []).append(
                        dict(events=len(ev), caught=hits, flagged=len(flagged)))
        # pooled-by-events for each method/budget
        pooled = {m: {} for m in methods}
        for m in methods:
            for k in BUDGETS:
                events = sum(x["events"] for x in curve[m][k])
                caught = sum(x["caught"] for x in curve[m][k])
                flags = sum(x["flagged"] for x in curve[m][k])
                pooled[m][k] = dict(events=events, caught=caught,
                                    catch=(caught / events) if events else None,
                                    flags=flags, flags_per_county_year=r(flags / (4 * 1), 2))
        out["curves"][str(year)] = pooled

    # -------- binary operating points
    for year in (DEV_YEAR, FINAL_YEAR):
        rows = []
        for tag in COUNTIES:
            p = panels[(tag, year)]["df"]
            flags = {
                "model_peak_ge_10k": p["predicted"] >= TH,
                "warning_any": p["warning"] == 1,
                "gust_ge_50": p["gust"] >= 50,
            }
            ev = p["actual"] >= TH
            for m, f in flags.items():
                rows.append(dict(county=tag, method=m, events=int(ev.sum()),
                                 flagged=int(f.sum()), caught=int((f & ev).sum())))
        agg = {}
        for m in sorted({r["method"] for r in rows}):
            sub = [r for r in rows if r["method"] == m]
            events = sum(r["events"] for r in sub)
            caught = sum(r["caught"] for r in sub)
            flags = sum(r["flagged"] for r in sub)
            agg[m] = dict(events=events, caught=caught, flagged=flags,
                          catch=(caught / events) if events else None,
                          flags_per_county_year=r(flags / len(COUNTIES), 2))
        out["binary"][str(year)] = agg

    # -------- bootstrap + paired tests at k=30 (primary)
    for year in (DEV_YEAR, FINAL_YEAR):
        ev_rows = []
        for tag in COUNTIES:
            p = panels[(tag, year)]["df"]
            ev = p[p["actual"] >= TH]
            if ev.empty:
                continue
            d = pd.DataFrame({"county": tag, "date": ev.index, "actual": ev["actual"].values})
            for m, col in methods.items():
                if m == "pair_warning_then_model":
                    flagged = top_k_warning_first(p, 30)
                else:
                    elig = p["warning"] == 1 if m == "warning" else None
                    flagged = top_k(p[col], 30, elig)
                d[f"caught_{m}"] = [int(x in flagged) for x in ev.index]
            ev_rows.append(d)
        E = pd.concat(ev_rows, ignore_index=True)
        stats = {}
        for m in methods:
            stats[m] = dict(catch=r(E[f"caught_{m}"].mean(), 4),
                            ci=bootstrap_ci(E[f"caught_{m}"].values))
        for base in ("warning", "gust", "logistic", "persistence", "climatology",
                     "pair_warning_then_model"):
            key = "model_vs_" + base
            stats[key] = dict(diff=r(E["caught_model"].mean() - E[f"caught_{base}"].mean(), 4),
                              ci=paired_ci(E["caught_model"].values, E[f"caught_{base}"].values),
                              mcnemar=mcnemar(E["caught_model"].values, E[f"caught_{base}"].values))
        # The pair is its own candidate: compare it with warning alone and model alone.
        for base in ("warning", "model", "gust"):
            key = "pair_vs_" + base
            stats[key] = dict(
                diff=r(E["caught_pair_warning_then_model"].mean() - E[f"caught_{base}"].mean(), 4),
                ci=paired_ci(E["caught_pair_warning_then_model"].values,
                             E[f"caught_{base}"].values),
                mcnemar=mcnemar(E["caught_pair_warning_then_model"].values,
                                E[f"caught_{base}"].values))
        out["bootstrap"][str(year)] = dict(n_events=int(len(E)), stats=stats,
                                           event_rows=E.assign(
                                               date=E["date"].dt.strftime("%Y-%m-%d")).to_dict("records"))

    # -------- B5 warning-conditional test
    for year in (DEV_YEAR, FINAL_YEAR):
        w = []
        for tag in COUNTIES:
            p = panels[(tag, year)]["df"]
            sub = p[p["warning"] == 1].copy()
            sub["county"] = tag
            w.append(sub)
        W = pd.concat(w) if w else pd.DataFrame()
        if W.empty:
            out["b5"][str(year)] = dict(note="no warning days")
            continue
        n_top = max(1, int(math.ceil(len(W) / 3)))
        top = W.sort_values("predicted", ascending=False).head(n_top)
        ev = W["actual"] >= TH
        ev_top = top["actual"] >= TH
        spearman = W["predicted"].corr(W["actual"], method="spearman") if len(W) > 2 else None
        spearman_ci = bootstrap_spearman(W)
        size_err = (W["predicted"] - W["actual"]).abs().mean()
        # Pooled baseline: total training-window warning-day peak / total warning days,
        # across the four counties. (Equal-average-of-county-means was the earlier
        # placeholder; pooling was fixed before this rerun — DECISIONS 2026-11-12.)
        tw = [train_warning_mean[(tag, year)] for tag in COUNTIES]
        base_pred = sum(x["sum"] for x in tw) / max(sum(x["n"] for x in tw), 1)
        base_err = (W["actual"] - base_pred).abs().mean()
        # The pair product at equal budget, all days: warning first, model fills.
        pair_product = {}
        for k in BUDGETS:
            pair_product[k] = {m: out["curves"][str(year)][m][k]
                               for m in ("pair_warning_then_model", "warning", "model", "gust")}
        # Model alone inside the warning set, budgeted per county (same rule as the
        # curves): for each county, top-k warning days by model score, summed across
        # the four counties — never pool-then-dedupe (duplicate calendar dates across
        # counties would silently shrink the budget).
        alone = {}
        for k in BUDGETS:
            c_caught = c_flags = c_events = 0
            for tag in COUNTIES:
                sub = panels[(tag, year)]["df"]
                sub = sub[sub["warning"] == 1]
                ev_sub = sub[sub["actual"] >= TH]
                c_events += int(len(ev_sub))
                flagged = top_k(sub["predicted"], k)
                c_flags += int(len(flagged))
                c_caught += int(ev_sub.index.isin(flagged).sum())
            alone[k] = dict(events=c_events, caught=c_caught, flagged=c_flags)
        out["b5"][str(year)] = dict(
            warning_days=int(len(W)), warning_events=int(ev.sum()),
            spearman=r(spearman, 4) if spearman is not None else None,
            spearman_ci=spearman_ci,
            top_third_days=int(n_top), top_third_events=int(ev_top.sum()),
            top_third_event_share=r(ev_top.sum() / max(ev.sum(), 1), 4),
            top_third_customer_share=r(top["actual"].sum() / max(W["actual"].sum(), 1), 4),
            size_mae_model=r(size_err, 0), size_mae_warning_mean=r(base_err, 0),
            warning_mean_train=r(base_pred, 0),
            warning_mean_n_days=int(sum(x["n"] for x in tw)),
            pair_product=pair_product, model_alone_on_warning_days=alone)

    (REPORT / "fairtest.json").write_text(json.dumps(out, indent=1))

    # -------- figure: one panel per year
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8), sharey=True)
    styles = {"model": ("#c0392b", "-", "o"), "warning": ("#1f6fb2", "-", "s"),
              "gust": ("#e68511", "-", "^"), "logistic": ("#6c3483", "-", "D"),
              "persistence": ("#7f8c8d", "--", "x"), "climatology": ("#b3b3b3", ":", "+"),
              "pair_warning_then_model": ("#117a65", "-", "v")}
    for ax, year in zip(axes, (DEV_YEAR, FINAL_YEAR)):
        for m in methods:
            xs = [out["curves"][str(year)][m][k]["flags_per_county_year"] for k in BUDGETS]
            ys = [out["curves"][str(year)][m][k]["catch"] for k in BUDGETS]
            color, ls, mk = styles[m]
            ax.plot(xs, ys, color=color, ls=ls, marker=mk, lw=1.8, ms=5, label=m)
        ax.set_title(f"{year} - {'development' if year == DEV_YEAR else 'final (known counties)'}")
        ax.set_xlabel("flagged days per county-year")
        ax.grid(alpha=0.25, lw=0.5)
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("share of >=10,000-out storm days caught")
    axes[0].legend(fontsize=8, loc="best")
    fig.suptitle("Fair test: same days, same flag budget, real as-issued forecast", fontsize=11)
    fig.tight_layout()
    fig.savefig(REPORT / "fig_fairtest.png", dpi=150)
    print("\nwrote report/fairtest.json and report/fig_fairtest.png")
    for year in (DEV_YEAR, FINAL_YEAR):
        print(f"\n{year} pooled at k=30:")
        for m in methods:
            x = out["curves"][str(year)][m][30]
            print(f"  {m:12s} {x['caught']}/{x['events']} = {x['catch']:.0%} "
                  f"({x['flags_per_county_year']} flags/county-year)")
    print("\nB5 2024:", json.dumps(out["b5"]["2024"], indent=1))


if __name__ == "__main__":
    main()
