"""Prospective (fixed-in-advance threshold) check. Rule pre-registered in DECISIONS.md (2026-12-01 later).

  python src/prospective.py

The headline ranks a year's days AFTER the year ends and takes the top k. A real user cannot do
that, so here the alert line is fixed from the fold's TRAINING years only, then applied day by day
in the test year, in date order, with no look-ahead:

  line_k = mean over training years of (that year's k-th highest out-of-sample score)
  flag   = every test-year day whose score >= line_k

Training-year scores are out of sample: the same regression head, trained on the OTHER training years
of the fold (observed-weather rows). The same model and test rows as the headline (src/fairtest.py,
four counties) and src/county_packs.py (16 counties). The warning feed is already prospective: every
active-warning day is a flag. Nothing is tuned; whatever comes out is reported.
Writes report/prospective.json and report/prospective.md.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

import fairtest as ft
import county_packs as cp
from b7_compare import ALL16
from config import REPORT, wilson95
from model import TH

KS = (10, 30)
YEARS = (2024, 2025)


def alert_line(train_scores, k):
    """Mean over training years of each year's k-th highest score. Takes ONLY training-year scores
    (a list of Series); a year with fewer than k days contributes its lowest score."""
    return float(np.mean([np.sort(np.asarray(s, dtype=float))[::-1][min(k, len(s)) - 1]
                          for s in train_scores]))


def flag_days(scores, line):
    """Days whose score is at or above the line, in date order (day t uses only its own score)."""
    s = scores.sort_index()
    return list(s.index[s.values >= line])


def train_year_scores(h, usable):
    """Out-of-sample score of each training year: regression head fitted on the other years of h."""
    out = []
    for yr in sorted(set(h.index.year)):
        tr, ho = h[h.index.year != yr], h[h.index.year == yr]
        cols = [f for f in usable if tr[f].notna().any()]
        y = tr["target"].values
        reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                            min_samples_leaf=15, random_state=0, early_stopping=False)
        reg.fit(tr[cols], np.log1p(np.clip(y, 0, None)),
                sample_weight=np.where(y >= TH, 5, 1.0))
        out.append(pd.Series(np.expm1(reg.predict(ho[cols])), index=ho.index))
    return out


def fold_row(df, h, usable):
    """One county-year: prospective result for k=10 and 30, beside the after-the-fact top-k and warning."""
    ev = df["actual"] >= TH
    res = dict(events=int(ev.sum()), days=int(len(df)))
    ts = train_year_scores(h, usable)
    for k in KS:
        line = alert_line(ts, k)
        flags = flag_days(df["predicted"], line)
        top = ft.top_k(df["predicted"], k)
        res[f"k{k}"] = dict(
            line=round(line, 1), flags=len(flags), caught=int(sum(bool(ev[d]) for d in flags)),
            flag_dates=[d.strftime("%Y-%m-%d") for d in flags],
            topk_flags=len(top), topk_caught=int(sum(bool(ev[d]) for d in top)))
    wd = [d for d in df.index if df.loc[d, "warning"] == 1]
    res["warning"] = dict(flags=len(wd), caught=int(sum(bool(ev[d]) for d in wd)),
                          flag_dates=[d.strftime("%Y-%m-%d") for d in wd])
    return res


def pool(rows):
    """Sum counts over (county, year) rows; add rates and Wilson 95% ranges."""
    ev = sum(r["events"] for r in rows)
    out = dict(events=ev)
    def rate(c):
        lo, hi = wilson95(c, ev) if ev else (None, None)
        return dict(rate=c / ev if ev else None, wilson=[lo, hi])
    for k in KS:
        d = dict(flags=sum(r[f"k{k}"]["flags"] for r in rows), caught=sum(r[f"k{k}"]["caught"] for r in rows),
                 topk_flags=sum(r[f"k{k}"]["topk_flags"] for r in rows),
                 topk_caught=sum(r[f"k{k}"]["topk_caught"] for r in rows))
        d.update(rate(d["caught"]))
        d["topk_rate"] = d["topk_caught"] / ev if ev else None
        d["topk_wilson"] = list(wilson95(d["topk_caught"], ev)) if ev else [None, None]
        out[f"k{k}"] = d
    wr = [r for r in rows if r["warning"] is not None]       # counties with warning data only
    wev = sum(r["events"] for r in wr)
    if wr:
        c = sum(r["warning"]["caught"] for r in wr)
        lo, hi = wilson95(c, wev)
        out["warning"] = dict(flags=sum(r["warning"]["flags"] for r in wr), caught=c, events=wev,
                              rate=c / wev, wilson=[lo, hi])
    else:
        out["warning"] = None
    return out


def headline_rows():
    panels, _ = ft.build_panels()
    return {tag: {ty: fold_row(panels[(tag, ty)]["df"], panels[(tag, ty)]["h"], panels[(tag, ty)]["usable"])
                  for ty in YEARS} for tag in ft.COUNTIES}


def sixteen_rows():
    out = {}
    for tag in ALL16:
        res, panels, g_obs, _ = cp.county_result(tag)
        if panels is None:
            out[tag] = None
            continue
        out[tag] = {}
        for ty in YEARS:
            h = g_obs[(g_obs.index.year < ty) & (g_obs.index.year >= ty - 3)]
            h = h[h["target"].notna()]
            usable = [f for f in ft.FEATS if h[f].notna().any()]
            df = panels[ty].copy()
            has_w = res["warning30"] is not None
            r = fold_row(df, h, usable)
            if not has_w:
                r["warning"] = None
            out[tag][ty] = r
    return out


def scope(rows):
    per = {}
    for tag, yrs in rows.items():
        if yrs is None:
            per[tag] = None
            continue
        per[tag] = dict(years={str(y): v for y, v in yrs.items()}, pooled=pool(list(yrs.values())))
    live = [v for v in rows.values() if v]
    by_year = {str(y): pool([v[y] for v in live]) for y in YEARS}
    allrows = [r for v in live for r in v.values()]
    return dict(per_county=per, by_year=by_year, pooled=pool(allrows))


def pct(x):
    return "n/a" if x is None else f"{100 * x:.0f}%"


def line_for(d, key="k10"):
    x = d[key]
    return (f"{x['caught']} of {d['events']} ({pct(x['rate'])}, Wilson {pct(x['wilson'][0])}-{pct(x['wilson'][1])}) "
            f"on {x['flags']} flags; after the fact {x['topk_caught']} of {d['events']} ({pct(x['topk_rate'])}) on {x['topk_flags']}")


def write_md(out):
    L = ["# Prospective check: an alert line fixed in advance", "",
         "Pre-registered in DECISIONS.md (2026-12-01, later entry). The headline budget ranks a year's days "
         "after the year ends. Here the line is fixed from the fold's training years only (mean of each "
         "training year's k-th highest out-of-sample score) and every test-year day at or above it is "
         "flagged, in date order. Same model and test rows as the headline (four counties) and the county "
         "packs (16 counties). Nothing was tuned. Ranges are 95% Wilson; big days cluster in storms, so "
         "treat them as rough.", ""]
    for name, label in (("headline4", "Four headline counties (alameda, contracosta, santaclara, sonoma)"),
                        ("sixteen", "All 16 counties (as scored in county_packs)")):
        s = out[name]
        L += [f"## {label}", ""]
        for k in KS:
            L.append(f"- k={k} pooled 2024+2025: " + line_for(s["pooled"], f"k{k}"))
        w = s["pooled"]["warning"]
        if w:
            L.append(f"- Warning feed (every warning day is a flag): {w['caught']} of {w['events']} "
                     f"({pct(w['rate'])}, Wilson {pct(w['wilson'][0])}-{pct(w['wilson'][1])}) on {w['flags']} flags")
        L.append("")
        L += ["| scope | year | big days | k=10 flags | k=10 caught | k=10 top-k caught | k=30 flags | k=30 caught | k=30 top-k caught | warning flags | warning caught |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        def row(nm, yr, d):
            w = d["warning"]
            return (f"| {nm} | {yr} | {d['events']} | {d['k10']['flags']} | {d['k10']['caught']} | {d['k10']['topk_caught']} | "
                    f"{d['k30']['flags']} | {d['k30']['caught']} | {d['k30']['topk_caught']} | "
                    f"{w['flags'] if w else 'n/a'} | {w['caught'] if w else 'n/a'} |")
        for y, d in s["by_year"].items():
            L.append(row("pooled", y, d))
        L.append(row("pooled", "both", s["pooled"]))
        for tag, v in s["per_county"].items():
            if v is None:
                L.append(f"| {tag} | not scored (no as-issued forecast) |" + " |" * 9)
                continue
            for y, d in v["years"].items():
                L.append(row(tag, y, d))
            L.append(row(tag, "both", v["pooled"]))
        L.append("")
    L += ["Flag dates for every county-year are in `report/prospective.json` (`flag_dates`).",
          "Warning feed: every day with an active relevant NWS warning is a flag, so its flag count is the "
          "number of warning days; `n/a` = no warning data for that county.", ""]
    (REPORT / "prospective.md").write_text("\n".join(L), encoding="utf-8")


def rows_from_json():
    """Re-pool the saved per-county rows (no refit) after a pooling fix."""
    old = json.loads((REPORT / "prospective.json").read_text())
    return {n: {t: (None if v is None else {int(y): r for y, r in v["years"].items()})
                for t, v in old[n]["per_county"].items()} for n in ("headline4", "sixteen")}


def main():
    if "--repool" in sys.argv:
        saved = rows_from_json()
        rows4, rows16 = saved["headline4"], saved["sixteen"]
    else:
        rows4, rows16 = headline_rows(), sixteen_rows()
    out = dict(experiment="prospective fixed-in-advance threshold check",
               protocol="DECISIONS 2026-12-01 (later): pre-registered", ks=list(KS), threshold=TH,
               headline4=scope(rows4), sixteen=scope(rows16),
               generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    (REPORT / "prospective.json").write_text(json.dumps(out, indent=1))
    write_md(out)
    for n in ("headline4", "sixteen"):
        for k in KS:
            print(n, f"k={k}:", line_for(out[n]["pooled"], f"k{k}"))
        print(n, "warning:", out[n]["pooled"]["warning"])


if __name__ == "__main__":
    main()
