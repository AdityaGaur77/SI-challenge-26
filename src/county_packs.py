"""Per-county packs for the 16 B2 counties (pre-registered DECISIONS 2026-12-01).

  python src/county_packs.py

Frozen design only (same features, per-county training, era-anchored 3-year folds,
no re-tuning). Held-out years 2024 and 2025, train on earlier years only. Evaluation
is B7's per-county arm: 2021-2025 EAGLE-I, `weather_<tag>_ti.csv`, test rows use the
as-issued previous-day-1 forecast where one is cached (the 12 B7 counties); the four
original counties' ti-tripod forecasts are fetched with B7's own API/URL/tripod rule and
cached as data/raw/wxfc_<tag>_ti_<i>_day1.csv. All 16 use the same basis; a county whose
forecast cannot be fetched is labelled baseline ("no as-issued forecast to score"),
never scored on observed weather.

Writes src/packs/{tag}_{2024,2025,live}.pkl, report/county_packs.json and .md.
The four-county src/replay_*.pkl and src/model.pkl are untouched.
"""
import json
import pickle
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

import fairtest as ft
import b7_weather as bw
from b7_compare import ALL16, FIPS, NEW, OFFICE, WARN, warn_rows_for
from config import PROC, RAW, REPORT
from leadtime import add_features_lead
from model import FEATS, TH, WFEATS, _atomic_pickle, daily_totals, weather_df
from realforecast import combine_observed_and_forecast, daily_from_hourly, fold_real

SRC = Path(__file__).resolve().parent
PACKS = SRC / "packs"
YEARS = (2021, 2022, 2023, 2024, 2025)
TEST_YEARS = (2024, 2025)
MIN_EVENTS = 8
BASELINE_LABEL = "baseline level — rely on the official warning feed"
MEASURED_LABEL = "measured"


CAVEATS = {"sacramento": "EAGLE-I mixes SMUD and PG&E customers"}   # B2 note


def label_for(caught30, persist_caught30, events):
    """Pre-registered rule (integer counts, same event set): not above persistence or <8 events."""
    if events < MIN_EVENTS or caught30 <= persist_caught30:
        return BASELINE_LABEL
    return MEASURED_LABEL


def load_pack(path):
    """Safe-load convention used by app/daily_log: read bytes first, then unpickle."""
    return pickle.loads(Path(path).read_bytes())


def fit_heads(h):
    """The three frozen heads (identical to realforecast.fold_real) on training rows h."""
    usable = [f for f in FEATS if h[f].notna().any()]
    usable_w = [f for f in WFEATS if h[f].notna().any()]
    y = h["target"].values
    is_ev = (y >= TH).astype(int)
    soft = dict(learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=20,
                random_state=0, early_stopping=False)
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0, early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=np.where(is_ev, 5, 1.0))
    clf = HistGradientBoostingClassifier(max_iter=600, **soft)
    clf.fit(h[usable], is_ev, sample_weight=np.where(is_ev, 10, 1.0))
    clfw = HistGradientBoostingClassifier(max_iter=600, **soft)
    clfw.fit(h[usable_w], is_ev, sample_weight=np.where(is_ev, 10, 1.0))
    return dict(reg=reg, clf=clf, clfw=clfw, usable=usable, usable_w=usable_w)


def fc_path(tag, i):
    """B7's cache names for the 12; the four originals get `_ti_` names so their hand-tripod
    wxfc_<tag>_<i>_day1.csv caches (fairtest) are never overwritten."""
    return RAW / (f"wxfc_{tag}_{i}_day1.csv" if tag in NEW else f"wxfc_{tag}_ti_{i}_day1.csv")


def fetch_forecasts(tag):
    """Same API, URL and tripod rule as b7_weather.main(); cached, retried on 429."""
    import time, urllib.error, urllib.request
    from config import UA
    bw.NEW = {**bw.NEW, tag: FIPS[tag]}
    tripod = bw.gazetteer_points()[tag]
    for i, (lat, lon) in enumerate(tripod):
        dst = fc_path(tag, i)
        if dst.exists() and dst.stat().st_size > 10_000:
            continue
        for attempt in range(6):
            try:
                req = urllib.request.Request(bw.BASE.format(lat=lat, lon=lon), headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=90) as r:
                    dst.write_bytes(r.read())
                time.sleep(1.5)
                break
            except (urllib.error.URLError, TimeoutError, OSError) as e:   # 429, stall, reset
                if attempt < 5:
                    time.sleep(15 * (attempt + 1))
                    continue
                raise


def frames(tag):
    """(g_obs, g_fc, weather_basis, files); g_fc is None if no as-issued forecast exists.
    Same construction as b7_compare.main(). Never falls back to observed weather."""
    wpath = PROC / f"weather_{tag}_ti.csv"
    base = daily_totals(YEARS, tag).join(weather_df(wpath), how="inner")
    g_obs = add_features_lead(base, 1)
    files = [f"eaglei_{tag}_{y}.csv" for y in YEARS] + [wpath.name]
    try:
        if tag not in NEW and "--no-fetch" not in sys.argv:
            fetch_forecasts(tag)
        pts = [daily_from_hourly(fc_path(tag, i)) for i in range(3)]
    except Exception as e:                      # network or file failure: say so, do not fake
        return g_obs, None, f"no as-issued forecast to score ({type(e).__name__})", files
    acc = pts[0].copy()
    for p in pts[1:]:
        for c in acc.columns:
            acc[c] = np.maximum(acc[c], p[c])
    rw = acc[["wind", "gust", "precip", "tmax", "tmin"]].reindex(
        pd.date_range(ft.ARCHIVE_START, ft.ARCHIVE_END, freq="D"))
    files += [fc_path(tag, i).name for i in range(3)]
    return g_obs, add_features_lead(combine_observed_and_forecast(base, rw), 1),         "as-issued previous-day-1 forecast", files


def warning_rows(tag):
    """(rows or None, office, ugc). Four originals: MTR + fairtest zones; new: B7 zones."""
    if tag in NEW:
        office, ugc = OFFICE[tag], WARN[tag]
    else:
        office, ugc = "mtr", ft.WARN_UGC[tag]
    rows = [warn_rows_for(y, office, ugc) for y in YEARS]
    rows = [r for r in rows if r is not None and not r.empty]
    return (pd.concat(rows, ignore_index=True) if rows else None), office, ugc


def caught_vec(df, col, k, eligible=None):
    flagged = ft.top_k(df[col], k, eligible)
    return [int(d in flagged) for d in df.index[df["actual"] >= TH]]


def county_result(tag):
    g_obs, g_fc, basis, files = frames(tag)
    if g_fc is None:
        return dict(tag=tag, events=None, weather_basis=basis, data_files=files,
                    label=BASELINE_LABEL, reason="no as-issued forecast to score",
                    caveat=CAVEATS.get(tag, "")), None, None, None
    wrows, office, _ = warning_rows(tag)
    panels = {}
    for ty in TEST_YEARS:
        df = fold_real(ty, g_obs, g_fc)
        if wrows is not None:
            df = ft.add_warnings(df, wrows)
        else:
            df["warning"], df["warning_score"] = 0, 0.0
        panels[ty] = df

    vec = {}                                   # (method, k) -> caught list over both years
    for k in (10, 30):
        for m, col in (("model", "predicted"), ("persistence", "persistence"),
                       ("warning", "warning_score")):
            vec[m, k] = sum((caught_vec(panels[ty], col, k,
                                        panels[ty]["warning"] == 1 if m == "warning" else None)
                             for ty in TEST_YEARS), [])
    events = len(vec["model", 30])
    res = dict(tag=tag, events=events,
               events_by_year={str(ty): int((panels[ty]["actual"] >= TH).sum()) for ty in TEST_YEARS},
               weather_basis=basis, data_files=files,
               warning_source=(f"{office} office IEM VTEC, zones {sorted(wrows['NWS_UGC'].unique())}"
                               if wrows is not None else
                               "not available — no IEM file cached for this county's office; never faked"))
    for k in (10, 30):
        for m in ("model", "persistence", "warning"):
            a = vec[m, k]
            if m == "warning" and wrows is None:
                res[f"{m}{k}"] = None
                continue
            res[f"{m}{k}"] = dict(caught=int(sum(a)), catch=round(sum(a) / events, 4) if events else None,
                                  ci=ft.bootstrap_ci(a) if m == "model" else None)
    res["caveat"] = CAVEATS.get(tag, "")
    res["label"] = label_for(res["model30"]["caught"], res["persistence30"]["caught"], events)

    live_h = g_obs[(g_obs.index.year < 2026) & (g_obs.index.year >= 2023)]
    live_h = live_h[live_h["target"].notna()]
    res["n_train_rows_live"] = int(len(live_h))
    res["n_train_rows_by_year"] = {}
    for ty in TEST_YEARS:
        hh = g_obs[(g_obs.index.year < ty) & (g_obs.index.year >= ty - 3)]
        res["n_train_rows_by_year"][str(ty)] = int(hh["target"].notna().sum())
    return res, panels, g_obs, live_h


def write_packs(tag, res, panels, live_h):
    PACKS.mkdir(exist_ok=True)
    for ty, df in panels.items():
        cr = {f"catch{k}": res[f"model{k}"]["catch"] for k in (10, 30)}
        _atomic_pickle(dict(
            county=tag, year=ty, actual=df["actual"].tolist(),
            predicted=[round(float(v), 1) for v in df["predicted"]],
            probability=[round(float(v), 4) for v in df["probability"]],
            baseline=[round(float(v), 4) for v in df["baseline"]],
            dates=[d.strftime("%Y-%m-%d") for d in df.index],
            catches=cr,    # county-level, both years pooled (not this year alone)
            persistence=[float(v) for v in df["persistence"]],
            warning=[int(v) for v in df["warning"]],
            label=res["label"], events=res["events"]), PACKS / f"{tag}_{ty}.pkl")
    m = fit_heads(live_h)
    pooled = pd.concat(panels.values())["predicted"]
    _atomic_pickle(dict(reg=m["reg"], clf=m["clf"], clfw=m["clfw"], feats=FEATS, wfeats=WFEATS,
                        fips=None, county=tag, label=res["label"],
                        risk_scale=[round(float(q), 4) for q in np.quantile(pooled, (0.5, 0.9))],
                        trained_through=2025, n_train_rows=len(live_h),
                        trained_at=datetime.now(timezone.utc).isoformat(timespec="seconds")),
                   PACKS / f"{tag}_live.pkl")


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def crosscheck(results):
    b7 = json.loads((REPORT / "b7.json").read_text())["both_years_k30"]["per_county_model"]
    new = [results[t] for t in NEW]
    ev, ca = sum(r["events"] for r in new), sum(r["model30"]["caught"] for r in new)
    out = dict(new12_events=ev, new12_caught=ca, new12_catch=round(ca / ev, 4),
               b7_events=b7["n_events"], b7_catch=b7["catch"],
               matches_b7=(ev == b7["n_events"] and round(ca / ev, 4) == b7["catch"]))
    mc = {r["county"]: r for r in json.loads((REPORT / "multi_county.json").read_text())}
    ftj = json.loads((REPORT / "fairtest.json").read_text())["per_county"]
    out["four_originals"] = {}
    for t in ("alameda", "contracosta", "santaclara", "sonoma"):
        r = results[t]
        if r["events"] is None:
            continue
        out["four_originals"][t] = dict(
            here=dict(events=r["events"], catch10=r["model10"]["catch"], catch30=r["model30"]["catch"]),
            multi_county_json=dict(events=mc[t]["event_days"], catch10=mc[t]["catch10"], catch30=mc[t]["catch30"]),
            fairtest_json_k30=dict(events=sum(ftj[y][t]["model"]["30"]["events"] for y in ftj),
                                   caught=sum(ftj[y][t]["model"]["30"]["caught"] for y in ftj)),
            here_k30_caught=r["model30"]["caught"])
    return out


def placer_note():
    """Event-day count by landing day vs by issue day (the 5-vs-4 discrepancy)."""
    d = daily_totals(YEARS, "placer")["peak"]
    land = d[(d >= TH) & d.index.year.isin(TEST_YEARS)]
    issue_in_test = [x for x in land.index if (x - pd.Timedelta(days=1)).year in TEST_YEARS]
    return dict(landing_day_events=[str(x.date()) for x in land.index],
                issue_day_events=[str(x.date()) for x in issue_in_test])


def write_md(results, cc, placer):
    L = ["# Per-county packs for the 16 B2 counties",
         "",
         "Pre-registered in DECISIONS.md (2026-12-01). Frozen design, per-county training, no re-tuning. "
         "Held-out 2024 + 2025 pooled, train on earlier years only (3-year era-anchored folds). "
         "Machine output: `report/county_packs.json`; packs in `src/packs/`.",
         "",
         "Catch = share of held-out big days (>= 10,000 customers out) that land among the k flagged days "
         "per year. 95% CI = bootstrap over event days (same method as B7). Warning baseline flags only "
         "days with an active relevant NWS warning, so it uses fewer than k flags; `n/a` = no IEM file "
         "cached for that county, never faked.",
         "",
         "| county | events | k=10 | k=10 CI | k=30 | k=30 CI | persist k=10 | persist k=30 | warning k=10 | warning k=30 | label | caveat |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in ALL16:
        r = results[t]
        if r["events"] is None:
            L.append(f"| {t} | n/a | | | | | | | | | {r['label']} (no as-issued forecast to score) | {r['caveat']} |")
            continue
        ci = lambda k: ("n/a" if r[f"model{k}"]["ci"] is None else
                        f"[{r[f'model{k}']['ci'][0]*100:.1f}, {r[f'model{k}']['ci'][1]*100:.1f}]")
        w = lambda k: pct(r[f"warning{k}"]["catch"]) if r[f"warning{k}"] else "n/a"
        L.append(f"| {t} | {r['events']} | {pct(r['model10']['catch'])} ({r['model10']['caught']}) | {ci(10)} | "
                 f"{pct(r['model30']['catch'])} ({r['model30']['caught']}) | {ci(30)} | "
                 f"{pct(r['persistence10']['catch'])} | {pct(r['persistence30']['catch'])} | {w(10)} | {w(30)} | "
                 f"{r['label']} | {r['caveat']} |")
    n_meas = sum(r["label"] == MEASURED_LABEL for r in results.values())
    L += ["", f"Label rule (fixed in advance): \"{BASELINE_LABEL}\" if held-out k=30 catch is not above "
          f"persistence or held-out events < {MIN_EVENTS}; otherwise \"{MEASURED_LABEL}\". "
          f"Result: {n_meas} measured, {16 - n_meas} baseline-level.",
          "", "## Cross-check", "",
          f"- 12 new counties pooled, k=30, both years: **{cc['new12_caught']}/{cc['new12_events']} = "
          f"{pct(cc['new12_catch'])}**; B7 per-county arm: {pct(cc['b7_catch'])} of {cc['b7_events']}. "
          f"Reproduces B7: **{cc['matches_b7']}**.",
          "- All 16 counties use the same basis: as-issued previous-runs day-1 forecasts for test rows, "
          "observed weather for training rows (B7 construction). Older multi_county / fairtest numbers for "
          "alameda, contracosta, santaclara, sonoma came from a hand-built tripod (and multi_county from "
          "observed weather and longer history); that is a different setup, so they are not expected to match "
          "and nothing was adjusted. Per-county comparison, for reference only:",
          "", "| county | here events / k10 / k30 | multi_county.json | fairtest.json k30 caught/events |", "|---|---|---|---|"]
    for t, v in cc["four_originals"].items():
        h, m, f = v["here"], v["multi_county_json"], v["fairtest_json_k30"]
        L.append(f"| {t} | {h['events']} / {pct(h['catch10'])} / {pct(h['catch30'])} | "
                 f"{m['events']} / {pct(m['catch10'])} / {pct(m['catch30'])} | "
                 f"{f['caught']}/{f['events']} (here {v['here_k30_caught']}/{h['events']}) |")
    L += [
          "", "## Placer 5 vs 4 events", "",
          f"B2's audit counts event days by the day the outage happened ({len(placer['landing_day_events'])}: "
          f"{', '.join(placer['landing_day_events'])}). Held-out scoring labels each row by its ISSUE day "
          f"(target = next day's peak), so an outage on 2024-01-01 belongs to issue day 2023-12-31, which is "
          f"outside the 2024 test year, and is not scored; the issue-day count is "
          f"{len(placer['issue_day_events'])}: {', '.join(placer['issue_day_events'])}. "
          "That is the whole difference (applies to any county with an event on 2024-01-01).",
          "", "## Notes", "",
          "- Live packs (`src/packs/<tag>_live.pkl`): same three heads, trained on the 3-year era window "
          "2023-2025 (EAGLE-I ends 2025-12-31). Replay packs use the `replay_packs.py` keys plus "
          "`persistence`, `warning`, `label`, `events`; their `catches` are county-level (both years pooled).",
          "- sacramento: EAGLE-I mixes SMUD and PG&E customers (B2 note); see the caveat column.",
          "- The 31 PG&E counties that failed B2 are not packed (too few past outage days to measure)."]
    (REPORT / "county_packs.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    results = {}
    for tag in ALL16:
        res, panels, _, live_h = county_result(tag)
        results[tag] = res
        if panels is None:
            print(f"{tag}: {res['weather_basis']} -> {res['label']}")
            continue
        write_packs(tag, res, panels, live_h)
        print(f"{tag}: events {res['events']} k10 {pct(res['model10']['catch'])} "
              f"k30 {pct(res['model30']['catch'])} pers30 {pct(res['persistence30']['catch'])} -> {res['label']}")
    cc, placer = crosscheck(results), placer_note()
    out = dict(experiment="per-county packs for the 16 B2 counties",
               protocol="DECISIONS 2026-12-01 (pre-registered); frozen design, B2/B7 fold rules",
               threshold=TH, test_years=list(TEST_YEARS), min_events=MIN_EVENTS,
               baseline_label=BASELINE_LABEL, counties=results, crosscheck=cc, placer_note=placer,
               generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    (REPORT / "county_packs.json").write_text(json.dumps(out, indent=1))
    write_md(results, cc, placer)
    print(json.dumps(cc, indent=1))


if __name__ == "__main__":
    main()
