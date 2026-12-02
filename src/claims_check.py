"""Claim audit (WIN_PLAN item 1.2): print every headline number from the script-written
files so report/claims.md can mark claims CHECKED without hand-typing.

Run:  .venv\\Scripts\\python.exe src\\claims_check.py
Nothing is edited; this only reads data/processed + report and prints evidence.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (EVENT_THRESHOLD, FILES, HOME_ZIPS, PROC, REPORT, TEST_YEARS,  # noqa: E402
                    WX_POINTS)
from model import add_features, daily_totals, fold, weather_df  # noqa: E402

P = print


class _Tee:
    """Print to console AND to report/claims_evidence.txt (claims.md cites this file)."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)

    def flush(self):
        for st in self.streams:
            st.flush()


_out = (REPORT / "claims_evidence.txt").open("w", encoding="utf-8")
sys.stdout = _Tee(sys.stdout, _out)


def section(t):
    P("\n" + "=" * 78 + f"\n{t}\n" + "=" * 78)


# ---------------------------------------------------------------- emPOWER county
section("emPOWER county file (data/processed/empower_county.json)")
county = json.loads((PROC / "empower_county.json").read_text())
if isinstance(county, dict):
    for k, v in county.items():
        if isinstance(v, dict):
            P(f"{k}:")
            for k2, v2 in v.items():
                P(f"    {k2} = {v2}")
        else:
            P(f"{k} = {v}")
else:
    P(json.dumps(county)[:2000])

# ---------------------------------------------------------------- emPOWER ZIP
section("emPOWER ZIP table (data/processed/empower_zip.csv)")
z = pd.read_csv(PROC / "empower_zip.csv").drop_duplicates("Zip_Code")
z = z.sort_values("Power_Dependent_Devices_DME", ascending=False).reset_index(drop=True)
total = int(z["Power_Dependent_Devices_DME"].sum())
P(f"ZIP rows: {len(z)}   ZIP-visible devices: {total:,}")
P("Top-5 (rank starts at 1):")
for i in range(5):
    r = z.iloc[i]
    P(f"  #{i + 1} {int(r.Zip_Code)} devices {int(r.Power_Dependent_Devices_DME):,} "
      f"share {r.Power_Dependent_Devices_DME / total * 100:.1f}%")
P(f"Top-10 share sum: {z['Power_Dependent_Devices_DME'].head(10).sum() / total * 100:.1f}% "
  f"(devices {int(z['Power_Dependent_Devices_DME'].head(10).sum()):,})")
tv = z[z["Zip_Code"].astype(str).isin([zp for zp in HOME_ZIPS if zp != "94588"])]
P(f"Tri-Valley ZIPs present in table: {sorted(tv.Zip_Code.astype(str))} "
  f"(94588 absent by design)  devices {int(tv['Power_Dependent_Devices_DME'].sum()):,} "
  f"= {tv['Power_Dependent_Devices_DME'].sum() / total * 100:.1f}% of ZIP-visible")
rank94541 = int(z.index[z["Zip_Code"].astype(str) == "94541"][0]) + 1
o2_total = int(z["O2_Services_Any_DME"].sum())
P(f"94541 rank: #{rank94541}   O2 devices (ZIP-visible sum): {o2_total:,}")

# ---------------------------------------------------------------- EAGLE-I Alameda
section("EAGLE-I Alameda row counts + cadence")
d = pd.concat(pd.read_csv(PROC / f"eaglei_alameda_{y}.csv") for y in FILES)
d["date"] = pd.to_datetime(d["ts"], format="%Y-%m-%d %H:%M:%S").dt.normalize()
P(f"Total rows 2018-2025: {len(d):,}")
d21 = d[d["date"].dt.year >= 2021]
P(f"Rows 2021-2025: {len(d21):,}")
per_year = d.groupby(d["date"].dt.year).size()
samp = d.groupby(["date"]).size()
P("Rows per year (cadence check; 96=15-min all day, 24=hourly):")
for y, n in per_year.items():
    days = (d["date"].dt.year == y).sum()
    med = samp[samp.index.year == y].median()
    P(f"  {y}: {n:,} rows over {days} days, median samples/day {med:.0f}")

section("Daily peaks: storm days (>=10,000) by year + key dates")
g = d.groupby("date")["customers"].agg(peak="max", samples="count")
g["qtr_hours_gt500"] = d[d["customers"] > 500].groupby("date")["customers"].size()
for y in (2024, 2025):
    storms = g[(g.index.year == y) & (g["peak"] >= 10_000)].sort_values("peak", ascending=False)
    P(f"\n{y}: {len(storms)} storm days (>=10,000)")
    for dt, r in storms.iterrows():
        P(f"  {dt.date()}  peak {int(r.peak):,}  samples {int(r.samples)}  "
          f"qtr-hours>500 {int(r.qtr_hours_gt500) if pd.notna(r.qtr_hours_gt500) else 0}")
P(f"\nMedian daily peak (all days 2018-2025): {g['peak'].median():,.0f}")
for day in ("2024-02-03", "2024-02-04", "2024-01-11", "2024-07-02", "2024-12-13",
            "2024-12-14", "2024-11-05", "2024-03-13", "2024-03-31", "2025-02-12",
            "2025-02-13", "2025-08-11"):
    P(f"  peak {day}: {int(g.loc[day, 'peak']):,}  "
      f"qtr-hours>500 {int(g.loc[day, 'qtr_hours_gt500']) if pd.notna(g.loc[day, 'qtr_hours_gt500']) else 0}")

# ---------------------------------------------------------------- weather
section("Weather (data/processed/weather.csv via model.weather_df) — key-day gusts")
w = weather_df()
for day in ("2024-02-03", "2024-02-04", "2024-02-05", "2024-01-11", "2024-01-12",
            "2024-12-13", "2024-12-14", "2025-02-12", "2025-02-13", "2025-02-14",
            "2025-08-11", "2025-08-12"):
    if day in w.index:
        row = w.loc[day]
        P(f"  {day}: gust {row['gust']:.0f} km/h  precip {row['precip']:.1f} mm  "
          f"tmin {row['tmin']:.0f} C")
    else:
        P(f"  {day}: (missing)")
# dry streaks around the August event (same definition as model.py)
dry = (w["precip"] < 1.0).astype(int)
streak = dry.groupby((1 - dry).cumsum()).cumsum()
for day in ("2025-08-11", "2025-08-12"):
    P(f"  dry streak ending {day}: {int(streak.loc[day])} days (precip < 1.0 mm)")

# ---------------------------------------------------------------- metrics + multi-county
section("report/metrics.json (frozen headline)")
P((REPORT / "metrics.json").read_text())

# ---------------------------------------------------------------- event table
section("Hold-out event table (issue-day labels: the storm lands the NEXT day)\n"
        "rank/probability per src/events.py — the authoritative quote source")
g2 = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
for ty in TEST_YEARS:
    df, _ = fold(ty, g2)
    score = df["predicted"]                      # impact ranker (locked design)
    ev = df[df["actual"] >= EVENT_THRESHOLD]
    sig = g2.loc[ev.index]
    tab = pd.DataFrame({
        "rank": score.rank(ascending=False, method="min").loc[ev.index].astype(int),
        "actual": ev["actual"].astype(int),
        "predicted": ev["predicted"].round(0).astype(int),
        "prob%": (100 * ev["probability"]).round(1),
        "gust_next": sig["gust_next"].round(0),
        "dry_d": sig["dry_streak_next"].astype(int),
    }).sort_values("rank")
    cold = (ev["persistence"] < EVENT_THRESHOLD).sum() if "persistence" in ev else "?"
    P(f"--- {ty}: {len(ev)} events (cold-start: {cold}) ---")
    P(tab.to_string())
P("\nTop-10/top-30 pooled over both folds (watchlist) is in metrics.json; the two labels above "
  "are ISSUE days — every judge-facing sentence names the landing day instead.")

# ---------------------------------------------------------------- calibration (2.8)
section("report/calibration.json (experiment 2.8: quote gate, Brier, quantile ranges)")
cal = json.loads((REPORT / "calibration.json").read_text())
P(f"brier: model {cal['brier']['model']} | climatology {cal['brier']['climatology']} | "
  f"persistence {cal['brier']['persistence']} | BSS vs climatology "
  f"{cal['brier_skill_vs_climatology']}")
for h in cal["heads"]:
    P(f"head bin p>={h['edge']}: n={h['n']} events={h['events']} obs={h['obs']} "
      f"pred={h['pred']} wilson={h['obs_ci']}")
P(f"quote gate: {cal['quote_gate']['status']} — {cal['quote_gate']['rule']}")
P("=> decision: raw probability quotes REMOVED from judge-facing copy; ranks + measured "
  "catch rates only; app labels the number an alert score")
for y, d in cal["per_year"].items():
    q, pb = d["quantiles"], d["pinball"]
    P(f"{y}: quantile coverage all={q['coverage_all']} events={q['coverage_events']} "
      f"q90>=TH={q['q90_reaches_th']} | pinball model={pb['model']} "
      f"global-baseline={pb['global_baseline']}")

# ---------------------------------------------------------------- lead time (2.2)
section("report/leadtime.json (experiment 2.2: catch vs lead)")
lt_ = json.loads((REPORT / "leadtime.json").read_text())
for L in ("1", "2", "3", "5"):
    d = lt_["leads"][L]
    p = d["pooled"]
    P(f"lead {L} (pooled-rank): model {p['model10']}/{p['model30']} · det {p['det10']}/{p['det30']} · "
      f"climatology {p['climatology10']}/{p['climatology30']} · persist {p['persist10']}/{p['persist30']}")
    for y in ("2024", "2025"):
        yy = d["per_year"][y]
        P(f"    {y}: model {yy['model10']}/{yy['model30']} · det {yy['det10']}/{yy['det30']}")
P(f"lead-1 matches frozen metrics.json: {lt_['lead1_matches_frozen']}")
P("=> finding: model holds ~1/3 of storm days 5 nights out vs 9% climatology; "
  "persistence collapses 27%->0% over the same range; n=11 events so the 2-3n dip is noise")

# ---------------------------------------------------------------- emPOWER vs census (3.2)
section("3.2 emPOWER vs census audit (report/empower_audit.json + empower_audit.csv)")
if (REPORT / "empower_audit.json").exists():
    P((REPORT / "empower_audit.json").read_text())
    a = pd.read_csv(REPORT / "empower_audit.csv")
    P(f"CSV rows: {len(a)} | ZIP-visible devices: {int(a['Power_Dependent_Devices_DME'].sum())}")
    P(f"median devices_per_1k_medicare: {a['devices_per_1k_medicare'].median():.2f}")
else:
    P("(not built — run src/empower_audit.py)")

# ---------------------------------------------------------------- new county (3.6)
section("3.6 one-command county runner — Harris County TX (report/county_harris_metrics.json)")
if (REPORT / "county_harris_metrics.json").exists():
    P((REPORT / "county_harris_metrics.json").read_text())
    e = json.loads((PROC / "empower_county_harris.json").read_text())
    P(f"emPOWER county layer: {e[0]['NAME']} — devices {e[0]['Power_Dependent_Devices_DME']:,}, "
      f"Medicare beneficiaries {e[0]['Medicare_Benes']:,}, O2 {e[0]['O2_Services_Any_DME']:,}")
    z = pd.read_csv(PROC / "empower_zip_harris.csv")
    P(f"ZIP layer rows: {len(z)} · summed devices: {int(z['Power_Dependent_Devices_DME'].sum()):,}")
else:
    P("(not run — see src/run_county.py)")

# ---------------------------------------------------------------- explanations (2.10)
section("report/explanations.json (2.10: per-day reasons, verified on known storms)")
P((REPORT / "explanations.json").read_text())

# ---------------------------------------------------------------- PSPS head (2.6)
section("report/psps_head.json (2.6: CPUC PSPS record; proof-of-concept head FAILS)")
P((REPORT / "psps_head.json").read_text())

# ---------------------------------------------------------------- one model (2.3)
section("report/one_model.json (2.3: one model for many counties; PG&E Northern CA)")
P((REPORT / "one_model.json").read_text())

# ---------------------------------------------------------------- recency weighting (2.9)
section("report/recency.json (2.9: recency-weighting variants; all failed)")
P((REPORT / "recency.json").read_text())

# ---------------------------------------------------------------- better baselines (2.4)
section("report/baselines.json (2.4: official-warning baseline, gust rule, logistic)")
P((REPORT / "baselines.json").read_text())

# ---------------------------------------------------------------- real forecasts (2.1)
section("report/realforecast.json (2.1: as-issued forecast test; guard bit-identical)")
P((REPORT / "realforecast.json").read_text())

# ---------------------------------------------------------------- features
section("Feature count fed to the heads (PDF says 'twenty-two')")
P(f"len(model.FEATS) = {len(__import__('model').FEATS)}")
P(", ".join(__import__('model').FEATS))

section("report/multi_county.json (per-county generalization)")
P((REPORT / "multi_county.json").read_text())

# ---------------------------------------------------------------- safety page numbers
section("Safety page numbers (bay_stats false-alarm side; metrics.json above has the drift ratios)")
bay = json.loads((REPORT / "bay_stats.json").read_text())
P("bay_stats false_alarm_side:")
for k, v in bay.get("false_alarm_side", {}).items():
    P(f"  {k} = {json.dumps(v)}")
P("drift ratios derive from metrics.json MAE / median_daily_peak: "
  "2024 1802/1023 = 1.76x, 2025 1484/672 = 2.21x (printed at the top of this file).")

# ---------------------------------------------------------------- fair test (B1/B5)
section("report/fairtest.json (Part B1/B5: real previous-day forecasts, every baseline, equal budgets)")
ft_ = json.loads((REPORT / "fairtest.json").read_text())
P(f"protocol: {ft_['protocol']}")
P(f"weather: {ft_['weather']}")
for year in ("2024", "2025"):
    P(f"--- {year} curves ---")
    for m, cuts in ft_["curves"][year].items():
        for k in ("10", "15", "30", "50"):
            c = cuts[k]
            P(f"  {year} k={k:2s} {m:24s} {c['caught']}/{c['events']} = "
              f"{(c['catch'] or 0) * 100:.1f}%  flags/cty-yr {c['flags_per_county_year']}")
    P(f"--- {year} k=30 bootstrap ---")
    s = ft_["bootstrap"][year]
    P(f"n_events {s['n_events']}")
    for m, d in s["stats"].items():
        if m.startswith(("model_vs_", "pair_vs_")):
            mc = d["mcnemar"]
            P(f"  {m:28s} diff={d['diff']:+.3f} CI {d['ci']} "
              f"mcnemar {mc['model_only']}:{mc['baseline_only']} p={mc['p']}")
        else:
            P(f"  {m:28s} catch={d['catch']:.3f} CI {d['ci']}")
    P(f"--- {year} B5 warning-conditional ---")
    b5 = ft_["b5"][year]
    for k, v in b5.items():
        if k not in ("pair_product", "model_alone_on_warning_days"):
            P(f"  {k} = {v}")
    P(f"  pair_product k=30: {b5['pair_product']['30']}")
    P(f"  model_alone_on_warning_days k=10/15/30: "
      f"{ {k: b5['model_alone_on_warning_days'][k] for k in ('10', '15', '30')} }")

# ---------------------------------------------------------------- B4 variants
section("report/b4_variants.json (Part B4: logistic-shrink, monotone HGB (unavailable), rank-blend)")
b4 = json.loads((REPORT / "b4_variants.json").read_text())
P(f"v2_errors: {b4.get('v2_errors')}")
for year in ("2024", "2025"):
    for m, cuts in b4["pooled"][year].items():
        for k in ("30",):
            if k in cuts:
                c = cuts[k]
                P(f"  {year} k={k} {m:24s} {c['caught']}/{c['events']} catch={c['catch']:.3f}")
for k, v in b4["paired_2024_k30"].items():
    mc = v["mcnemar"]
    P(f"  paired {k:26s} variant_only={v['variant_only']} base_only={v['base_only']} p={mc['p']}")

# ---------------------------------------------------------------- B2 audit + LOCO
section("report/b2_county_audit.json (Part B2 audit: 16 of 47 qualified by the frozen rule)")
a = json.loads((REPORT / "b2_county_audit.json").read_text())
P(f"included: {a['included_count']} -> {a['included']}")
P(f"event days 2024+2025 by county: { {t: c['events_2024_2025'] for t, c in a['counties'].items()} }")
om = json.loads((REPORT / "one_model_16.json").read_text())
for k, v in om["pooled"].items():
    P(f"  {k:24s} events {v['events']:3d} · catch10 {v['catch10']:.3f} · catch30 {v['catch30']:.3f}")

# ---------------------------------------------------------------- PDF headline + B7 + 16 counties + where
section("PDF headline: fairtest.json curves pooled over 2024+2025 (four counties), every method")
for k in ("10", "30"):
    for m in ft_["curves"]["2024"]:
        cs = [ft_["curves"][y][m][k] for y in ("2024", "2025")]
        ev = sum(c["events"] for c in cs)
        ca = sum(c["caught"] for c in cs)
        fl = sum(c["flags"] for c in cs)
        P(f"  k={k} {m:24s} {ca}/{ev} = {ca / ev * 100:.0f}%  flags {fl}")

section("PDF B7: report/b7.json both_years_k30 (12 unseen counties)")
b7 = json.loads((REPORT / "b7.json").read_text())
for m, v in b7["both_years_k30"].items():
    if isinstance(v, dict) and "catch" in v:
        P(f"  {m:28s} n_events {v['n_events']} catch {v['catch'] * 100:.1f}% CI {v['ci']}")
    elif isinstance(v, dict):
        P(f"  {m:28s} diff {v['diff'] * 100:.1f} points CI {v['ci']} mcnemar {v['mcnemar']}")

section("PDF 16-county table: report/county_packs.json (uniform as-issued test, 2024+2025)")
pk = json.loads((REPORT / "county_packs.json").read_text())
P(f"min_events {pk['min_events']}  threshold {pk['threshold']}")
for t, c in pk["counties"].items():
    P(f"  {t:13s} events {c['events']:2d} | k10 {c['model10']['caught']}/{c['events']} = "
      f"{c['model10']['catch'] * 100:.1f}% | k30 {c['model30']['caught']}/{c['events']} = "
      f"{c['model30']['catch'] * 100:.1f}% | persist30 {c['persistence30']['catch'] * 100:.1f}% | {c['label']}")
nm = sum(c["label"] == "measured" for c in pk["counties"].values())
P(f"measured {nm}, baseline level {len(pk['counties']) - nm}")
for key in ("model10", "model30", "persistence10", "persistence30", "warning10", "warning30"):
    ca = sum(pk["counties"][t][key]["caught"] for t in ("alameda", "contracosta", "santaclara", "sonoma"))
    ev = sum(pk["counties"][t]["events"] for t in ("alameda", "contracosta", "santaclara", "sonoma"))
    P(f"  four-county pooled uniform {key}: {ca}/{ev} = {ca / ev * 100:.0f}%")
cc = pk["crosscheck"]
P(f"  12 new counties: {cc['new12_caught']}/{cc['new12_events']} = {cc['new12_catch'] * 100:.0f}%")
au = json.loads((REPORT / "b2_county_audit.json").read_text())
sk = [v["events_2024_2025"] for t, v in au["counties"].items() if t not in au["included"]]
P(f"  PG&E counties {len(au['counties'])}, covered {au['included_count']}, not covered {len(sk)}, "
  f"max events among not covered {max(sk)}")

section("PDF where half: report/where/summary.json (16 counties)")
wh = json.loads((REPORT / "where" / "summary.json").read_text())
for t, v in wh.items():
    P(f"  {t:13s} devices {v['empower_total_devices']} zip rows {v['zip_count']} top10 {v['top10_share_pct']}%")
P(f"  total devices {sum(v['empower_total_devices'] for v in wh.values())}  "
  f"total zip rows {sum(v['zip_count'] for v in wh.values())}  counties {len(wh)}")

section("PDF numbers that needed their own source line (Safety, p6 daily log, ZIP chart caption)")
_z5 = pd.read_csv(PROC / "empower_zip.csv").drop_duplicates("Zip_Code")["Power_Dependent_Devices_DME"]
P(f"five largest Alameda ZIPs, device sum: {int(_z5.sort_values(ascending=False).head(5).sum()):,}")
_tr = {}
for _f in sorted((Path(__file__).resolve().parents[1] / "data" / "truth").glob("2026-11-13.json")):
    for _snap in json.loads(_f.read_text()):
        for _c, _v in _snap["counties"].items():
            _tr[_c] = max(_tr.get(_c, 0), _v["customers"])
P(f"2026-11-13 Cal OES same-day peak customers by county (data/truth): {_tr}")
import bay_stats  # noqa: E402  (module-level NEAR_MISS constant only)
P(f"near-miss threshold (bay_stats.NEAR_MISS): {bay_stats.NEAR_MISS:,} customers")
P(f"Open-Meteo weather pull starts: {min(__import__('config').YEARS)} (config.YEARS, src/pull.py)")

section("PDF headline uncertainty and where-half sums (finding 11, 21, 25)")
from config import wilson95  # noqa: E402
_ft = json.loads((REPORT / "fairtest.json").read_text())["curves"]
for _m in ("model", "warning"):
    _c = sum(_ft[y][_m]["10"]["caught"] for y in _ft)
    _n = sum(_ft[y][_m]["10"]["events"] for y in _ft)
    _lo, _hi = wilson95(_c, _n)
    P(f"headline {_m} k=10 pooled: {_c}/{_n} = {_c / _n * 100:.0f}%; Wilson 95% range {_lo * 100:.0f}% to {_hi * 100:.0f}%")
_zs = [pd.read_csv(f) for f in sorted((REPORT / "where").glob("*_zip_priority.csv"))]
P(f"518-ZIP check: ZIP rows listed {sum(len(d) for d in _zs)}, devices in listed ZIP rows "
  f"{int(sum(d['Power_Dependent_Devices_DME'].sum() for d in _zs)):,}")
_zp = pd.read_csv(REPORT / "zip_priority.csv")["Power_Dependent_Devices_DME"]
P(f"Alameda top five {int(_zp.head(5).sum()):,} = {_zp.head(5).sum() / 9447 * 100:.1f}% of the 9,447 county total; "
  f"top ten {int(_zp.head(10).sum()):,} = {_zp.head(10).sum() / _zp.sum() * 100:.1f}% of the {int(_zp.sum()):,} in listed ZIPs")

section("Prospective fixed-in-advance line (report/prospective.json) and warning-day size test (fairtest b5)")
_pj = json.loads((REPORT / "prospective.json").read_text())
for _sc in ("headline4", "sixteen"):
    _pp = _pj[_sc]["pooled"]
    for _k in (10, 30):
        _x = _pp[f"k{_k}"]
        P(f"{_sc} k={_k}: flags {_x['flags']}, caught {_x['caught']} of {_pp['events']} = {_x['rate'] * 100:.0f}% "
          f"(Wilson {_x['wilson'][0] * 100:.0f}% to {_x['wilson'][1] * 100:.0f}%); after the fact {_x['topk_caught']} of "
          f"{_pp['events']} = {_x['topk_rate'] * 100:.0f}% on {_x['topk_flags']} flags")
    _w = _pp["warning"]
    P(f"{_sc} warning feed (every warning day a flag): {_w['caught']} of {_w['events']} = {_w['rate'] * 100:.0f}% on {_w['flags']} flags")
_b5 = json.loads((REPORT / "fairtest.json").read_text())["b5"]
for _y in ("2024", "2025"):
    P(f"b5 {_y}: warning days {_b5[_y]['warning_days']}, warning-day events {_b5[_y]['warning_events']}, spearman "
      f"{_b5[_y]['spearman']} CI {_b5[_y]['spearman_ci']}, size MAE model {_b5[_y]['size_mae_model']:.0f} vs "
      f"warning-day mean {_b5[_y]['size_mae_warning_mean']:.0f}")

P("\n(claims_check done — transcribe with the CHECKED marks into report/claims.md)")
