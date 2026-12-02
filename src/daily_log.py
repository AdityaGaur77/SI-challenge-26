r"""Live prediction log (WIN_PLAN item A1): issue tomorrow's forecast from the real Open-Meteo
forecast and save it, timestamped, BEFORE the day it predicts — for the four original counties plus (additively) the 12 added B2 counties,
with three flags side by side per county:

  1. model flag   — predicted peak >= EVENT_THRESHOLD (10,000 customers)
  2. warning flag — official NWS watch/warning/advisory known by end of issue day and
                   covering the target day (wind / red-flag / fire-weather / severe
                   thunderstorm), from the NWS alerts API (US gov, public domain)
  3. gust flag    — as-issued forecast gust >= 50 km/h (the frozen gust-rule threshold)

  .venv\Scripts\python.exe src\daily_log.py --phase morning   # daily scheduled run (issuance)
  .venv\Scripts\python.exe src\daily_log.py --truth           # one Cal OES county snapshot
                                                               # (run on a schedule, e.g. hourly)
  .venv\Scripts\python.exe src\daily_log.py --score           # fill in actuals from snapshots

Rules this script keeps:
- Alameda uses the exact frozen shipped model (src/model.pkl) — the log records what the
  dashboard shows, nothing more. The other three counties use a LIVE-FIT of the frozen
  design (same features/hyperparameters/seeds, trained on the last 3 complete years),
  plainly labeled "live-fit per-county, not shipped" — never presented as the product.
- Warning data: api.weather.gov alerts API (public domain, US government; VERIFIED
  2026-11-12 — zone= parameter returns a FeatureCollection). No auth. If the fetch or an
  alert's dates cannot be parsed, the flag is null and the raw events are kept — never
  faked. The fair-test (src/fairtest.py) uses the IEM VTEC archive; the two are
  cross-checked in the fair test, not in the live log.
- The archive ends 2025-12-31, so live mode is weather-only by design: outage lags are
  known only through yesterday; weather comes from Open-Meteo. Risk levels that depend on the
  frozen Alameda pack are printed for Alameda; other counties report raw predicted_peak.
- One immutable file per target date: data/live_log/<target>.json. If it exists, the run
  exits without changing it (the first issuance is the prediction; revisions never happen).
- Same-day outage source (VERIFIED 2026-11-12): the Cal OES "Statewide Power Outages
  (Public View)" county layer — public, "no restrictions on public use", updated ~15 min,
  only current values (no history), and counts only incidents located inside the county.
  `--truth` snapshots it; `--score` fills actuals from the worst (max) snapshot on the
  target day. PG&E is absent from ODIN today and EAGLE-I's current-year file is not yet
  published, so this IS the same-day source — stated, with the location caveat, everywhere.
- Weather: Open-Meteo is the primary feed (forecast + archive, CC-BY, as in the rest of the
  pipeline). If the live forecast host is unreachable at issue time (seen once, 2026-11-12),
  the script falls back to the NOAA NWS gridpoint forecast (api.weather.gov, US gov, public
  domain) for today+target only, labeled per county in the log; it never silently swaps.
"""
import argparse
import hashlib
import json
import pickle
import re
import sys
import time
import urllib.error
from urllib.error import URLError
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (COUNTIES, COUNTIES16, EVENT_THRESHOLD, FILES, FORECAST_URL, PROC, REPORT,  # noqa: E402
                    UA, WX_URL, ti_points)
from b7_compare import WARN as _B7_WARN  # noqa: E402  (NWS zones pre-registered for the 12 added counties)
import net  # noqa: E402  (shared retry helper)

ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "data" / "live_log"
PKL = ROOT / "src" / "model.pkl"
PACKS = ROOT / "src" / "packs"
EXTRA_YEARS = tuple(range(2021, 2026))     # EAGLE-I years on disk for the 12 added counties

WXAPI = ("wind_speed_10m_max", "wind_gusts_10m_max", "precipitation_sum",
         "temperature_2m_max", "temperature_2m_min")
WXCOLS = ("wind", "gust", "precip", "tmax", "tmin")          # model.weather_df's renaming

# NWS warnings the fair test counts (wind / fire-weather / severe weather), restricted to
# the county's forecast zones (pre-registered in the Part A3 DECISIONS entry).
WARN_ZONES = {
    "alameda": ("CAZ508", "CAZ510", "CAZ515"),
    "contracosta": ("CAZ508", "CAZ510", "CAZ515"),
    "santaclara": ("CAZ512", "CAZ513", "CAZ515", "CAZ529"),
    "sonoma": ("CAZ503", "CAZ504", "CAZ506"),
}
WARN_ZONES.update({t: tuple(sorted(z)) for t, z in _B7_WARN.items()})   # additive: the 12 added counties
NWS_ALERTS = "https://api.weather.gov/alerts/active?zone={zone}"
WARN_KEYWORDS = ("wind", "red flag", "fire weather", "severe thunderstorm")
SCHEMA = "outage-ahead-live-log/2"
# Same-day truth: Cal OES "Statewide Power Outages (Public View)" — Power Outages by County
# layer. Public; data.ca.gov lists "No restrictions on public use"; updated every 15 minutes
# by the state from utility public outage maps (PG&E / SCE / SDG&E / SMUD — PG&E covers the Bay).
# VERIFIED 2026-11-12: query returns county NAME, impacted customers, incidents; PG&E absent
# from ODIN today, and EAGLE-I's current-year file is not yet populated, so THIS is the
# same-day source. It holds ONLY the current reading (no history), hence snapshotting is
# required. County counts only catch outages located inside the county — documented caveat.
TRUTH_BASE = ("https://services.arcgis.com/BLN4oKB0N1YSgvY8/arcgis/rest/services/"
              "Power_Outages_(View)/FeatureServer/2/query")
TRUTH_LAYER = ("https://services.arcgis.com/BLN4oKB0N1YSgvY8/arcgis/rest/services/"
               "Power_Outages_(View)/FeatureServer/2?f=json")
TRUTH_COUNTY_NAMES = {t: c["name"].upper() for t, c in COUNTIES16.items()}
TRUTH_DIR = ROOT / "data" / "truth"


def _open_with_retry(url, attempts=4):
    """Transient network resets happen; bounded backoff, never fake data (shared in net.py)."""
    return net.open_with_retry(url, attempts=attempts)


def _fetch_daily(url):
    with _open_with_retry(url) as r:
        return json.load(r)["daily"]


def _fetch_json(url):
    with _open_with_retry(url) as r:
        return json.load(r)


def _point_max(urls):
    """Per-day COUNTY MAX over the station tripod (identical to app._point_max / pull.weather)."""
    out = {}
    for url in urls:
        w = _fetch_daily(url)
        for i, day in enumerate(w["time"]):
            e = out.setdefault(day, {})
            for c, nm in zip(WXAPI, WXCOLS):
                v = w[c][i]
                if v is not None and (nm not in e or v > e[nm]):
                    e[nm] = v
    df = pd.DataFrame.from_dict(out, orient="index").dropna(how="all")
    df.index = pd.to_datetime(df.index)
    return df.reindex(columns=list(WXCOLS))


def _parse_iso(s):
    if not s:
        return None
    try:
        ts = pd.Timestamp(s)
        if ts.tzinfo is None:
            ts = ts.tz_localize("UTC")
        return ts
    except Exception:
        return None


# ---- NWS gridpoint fallback (used only when the open-meteo live forecast host is
# unreachable at issue time; every file says so when it is used) -----------------
LO_TZ = ZoneInfo("America/Los_Angeles")
_ISO_DUR = re.compile(r"^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?)?$")


def _epoch_range(iso_range):
    start, _, dur = iso_range.partition("/")
    start_ts = _parse_iso(start)
    days = hours = minutes = 0
    if dur:
        m = _ISO_DUR.match(dur)
        if m:
            days, hours, minutes = (int(x) if x else 0 for x in m.groups())
    if start_ts is None:
        return None, None
    return start_ts, start_ts + pd.Timedelta(days=days, hours=hours, minutes=minutes)


def _grid_unit_conv(key, uom, v):
    u = (uom or "").lower()
    if key in ("maxTemperature", "minTemperature"):
        return v if "degc" in u else (v - 32) * 5 / 9          # degC else degF
    if key in ("windSpeed", "windGust", "windChill", "apparentTemperature"):
        return v if ("km_h" in u or "km/h" in u) else v * 3.6   # else m/s
    if key == "quantitativePrecipitation":
        return v if ("mm" in u or "kg_m2" in u or "kgm2" in u) else v * 25.4   # else inches
    return v


def _day_values(values, key, uom, day_start, day_end):
    out = []
    for v in values or []:
        ran = v.get("validTime", "")
        s, e = _epoch_range(ran)
        if s is None:
            continue
        s_lo, e_lo = s.tz_convert(LO_TZ), e.tz_convert(LO_TZ)
        if s_lo >= day_start and s_lo < day_end:
            out.append(_grid_unit_conv(key, uom, v["value"]))
    return out


def _nws_daily_for_point(lat, lon, day_dates):
    """NWS gridpoint raw grids → per-day WXCOLS for `day_dates` (local days).

    Unit handling is explicit: temperatures degC/degF, speeds km/h (else m/s),
    precipitation mm (else inches). County day = max of hourly wind/gust values, tmax/tmin
    = max/min, precip = sum of hourly-accumulated values attributed to their interval-start
    day (noted in the file). Missing series → NaN, never invented.
    """
    pts = _fetch_json(f"https://api.weather.gov/points/{lat},{lon}")
    grid = _fetch_json(pts["properties"]["forecastGridData"])["properties"]
    rows = {}
    for day in day_dates:
        ds = pd.Timestamp(day, tz=LO_TZ)
        de = ds + pd.Timedelta(days=1)
        row = {}
        for key, col, how in (("maxTemperature", "tmax", "max"),
                              ("minTemperature", "tmin", "min"),
                              ("windSpeed", "wind", "max"),
                              ("windGust", "gust", "max"),
                              ("quantitativePrecipitation", "precip", "sum")):
            prop = grid.get(key) or {}
            vs = _day_values(prop.get("values"), key, prop.get("uom"), ds, de)
            if col == "precip":
                row[col] = float(sum(vs)) if vs else 0.0
            elif vs:
                row[col] = float(max(vs)) if how == "max" else float(min(vs))
            else:
                row[col] = np.nan
        rows[pd.Timestamp(day)] = row
    df = pd.DataFrame.from_dict(rows, orient="index")
    return df[list(WXCOLS)]


def _forecast_frame(pts):
    """(df, source_label) for the tripod forecast of today+tomorrow.

    Primary: Open-Meteo live forecast (documented in the README/data card).
    Fallback when that host refuses connections (seen 2026-11-12): NOAA NWS gridpoint
    forecast — api.weather.gov, US government, public domain. Either way the label is
    recorded in the log file, never silently swapped.
    """
    today = date.today()
    target = today + timedelta(days=1)
    try:
        df = _point_max([FORECAST_URL.format(lat=lat, lon=lon) for lat, lon, _ in pts])
        return df, "open-meteo live forecast (forecast_days=2)"
    except Exception as e:
        per_pt = [_nws_daily_for_point(lat, lon, [today, target]) for lat, lon, _ in pts]
        acc = per_pt[0].copy()
        for p in per_pt[1:]:
            for c in acc.columns:
                acc[c] = np.nanmax(np.vstack([acc[c].values, p[c].values]), axis=0)
        acc = pd.DataFrame(acc, columns=list(WXCOLS), index=per_pt[0].index)
        label = (f"open-meteo live forecast unreachable at issue time ({type(e).__name__}: {e}); "
                 f"today+target rows parsed from NOAA NWS gridpoint forecast "
                 f"(api.weather.gov; US gov, public domain)")
        return acc, label


def live_warning_flag(tag, target):
    """(flag, detail) from the LIVE NWS alerts API. flag is True/False, or None on error.

    An alert counts only if it is a wind / red-flag / fire-weather / severe-thunderstorm
    product known to the API at issue time AND its valid window covers the target day.
    """
    zones = WARN_ZONES[tag]
    events, unknown_cover = [], 0
    try:
        for z in zones:
            data = _fetch_json(NWS_ALERTS.format(zone=z))
            for f in data.get("features", []):
                p = f.get("properties", {})
                event = p.get("event", "")
                if not any(k in event.lower() for k in WARN_KEYWORDS):
                    continue
                eff = _parse_iso(p.get("onset") or p.get("effective"))
                exp = _parse_iso(p.get("expires") or p.get("ends"))
                t0 = pd.Timestamp(target, tz=eff.tzinfo if eff is not None else "UTC") \
                    if eff is not None else pd.Timestamp(target, tz="UTC")
                covers = None
                if eff is not None and exp is not None:
                    covers = eff < t0 + pd.Timedelta(days=1) and exp > t0
                if covers is False:
                    continue                     # issued now, expires before target — not a t+1 warning
                if covers is None:
                    unknown_cover += 1
                events.append(dict(zone=z, event=event,
                                   onset=p.get("onset") or p.get("effective"),
                                   expires=p.get("expires") or p.get("ends"),
                                   covers_target_day=covers))
    except Exception as e:                        # never fake a warning: null + the error text
        return None, {"error": f"{type(e).__name__}: {e}"}
    if unknown_cover:
        return None, {"error": "alert(s) with unparseable dates", "events": events}
    out_ev = [e for e in events if e.get("covers_target_day") is not False]
    return (True if out_ev else False), {"events": out_ev}


def _weather_history_path(tag):
    if tag not in COUNTIES:                      # the 12 added counties: internal-point tripod history
        return PROC / f"weather_{tag}_ti.csv"
    return PROC / ("weather.csv" if tag == "alameda" else f"weather_{tag}.csv")


def dry_streak(precip) -> tuple[int, bool]:
    """Trailing run of consecutive days with known precip < 1.0 mm, walking back from the last
    row. Returns (streak, stopped_by_nan). A NaN day ends the streak and is NEVER counted as dry:
    the old fillna(0) scored missing precip as a dry day and inflated the fuel-dryness streak.
    A wet day ends it normally. Empty input is (0, False)."""
    streak = 0
    for v in reversed(np.asarray(precip, dtype=float)):
        if np.isnan(v):
            return streak, True
        if v >= 1.0:
            return streak, False
        streak += 1
    return streak, False


def _archivally_blind(archive_last, run_date) -> bool:
    """True when the public outage archive ends before the issue day's previous day, so the
    outage-lag features are NaN for the issue day and the live prediction (and the live-fit
    training window) is weather/season-only. Takes date objects (not datetimes) so the
    boundary is explicit: archive_last == run_date - 1 is NOT blind."""
    return archive_last < run_date - timedelta(days=1)


def _live_fit_predict_peak(M, g_full, usable, run_date):
    """Live refit of the frozen design on the last 3 complete years before `run_date`
    (the fold rule). Scores the ISSUE-day row on `run_date` (its *_next columns hold
    tomorrow's forecast), never the target-day row. Deterministic: same features/
    hyperparameters/seeds as src/model.fold(). Not the shipped product — a labeled
    estimate for the log only."""
    yr = pd.Timestamp(run_date).year
    hist = g_full[(g_full.index.year <= yr - 1) & (g_full.index.year >= yr - 3)]
    h = hist[hist["target"].notna()]
    if len(h) < 60:
        raise RuntimeError(f"live fit needs >=60 usable training rows, got {len(h)}")
    y = h["target"].values
    is_ev = (y >= EVENT_THRESHOLD).astype(int)
    from sklearn.ensemble import HistGradientBoostingRegressor
    reg = HistGradientBoostingRegressor(max_iter=600, learning_rate=0.05, max_leaf_nodes=15,
                                        min_samples_leaf=15, random_state=0, early_stopping=False)
    reg.fit(h[usable], np.log1p(np.clip(y, 0, None)), sample_weight=np.where(is_ev, 5, 1.0))
    row = M.issue_day_row(g_full, run_date, usable)
    return float(np.expm1(reg.predict(row))[0]), int(len(h))


def _issue_county(M, pk, tag, today, target):
    """One county's log entry (shared by the original four and the 12 added counties)."""
    pts = COUNTIES[tag]["pts"] if tag in COUNTIES else ti_points(tag)
    files = FILES if tag in COUNTIES else EXTRA_YEARS
    tm, wx_src = _forecast_frame(pts)
    tgt_ts = pd.Timestamp(target)
    if tgt_ts not in tm.index:
        raise RuntimeError(f"forecast did not return {target} (rows: {list(tm.index)})")
    try:
        wxa = _point_max([WX_URL.format(lat=lat, lon=lon,
                                         a=(today - timedelta(days=21)).isoformat(),
                                         b=(today - timedelta(days=1)).isoformat())
                          for lat, lon, _ in pts])
        wx_tail = pd.concat([wxa, tm], sort=False)
    except Exception:
        wx_tail = tm                           # forecast window only; lags stay NaN
    wx_all = pd.concat([M.weather_df(_weather_history_path(tag)), wx_tail], sort=False)
    wx_all = wx_all[~wx_all.index.duplicated(keep="last")].sort_index()
    g = M.add_features(M.daily_totals(files, tag).join(wx_all, how="outer"))
    for c in WXCOLS:
        g[c] = g[c].interpolate(limit=3)
    # Score the ISSUE-day row: its *_next columns hold tomorrow's forecast, which is
    # what the model was trained on. The target-day row has those NaN (see issue_day_row).
    try:
        row = M.issue_day_row(g, today, M.FEATS)
    except RuntimeError as e:
        raise RuntimeError(f"could not build a feature row for {target} ({tag}): {e}") from e

    if tag == "alameda":
        p = float(max(pk["clf"].predict_proba(row)[0, 1],
                      pk["clfw"].predict_proba(row.reindex(columns=pk["wfeats"]))[0, 1]))
        mag = float(np.expm1(pk["reg"].predict(row)[0]))
        lo, hi = pk["risk_scale"]
        level = "Low" if mag < lo else ("Moderate" if mag < hi else "High")
        model_pack = {"path": "src/model.pkl",
                      "sha256": hashlib.sha256(PKL.read_bytes()).hexdigest()[:16],
                      "note": "frozen shipped model (as in the dashboard)"}
        pack_extra = {"alert_score": round(p, 4), "risk_level": level,
                      "risk_scale_holdout": [round(lo, 1), round(hi, 1)]}
    elif tag not in COUNTIES:                  # added county: its own committed live pack
        lp = pickle.loads((PACKS / f"{tag}_live.pkl").read_bytes())
        cols = list(lp["reg"].feature_names_in_)       # heads were fit on the usable subset
        p = float(max(lp["clf"].predict_proba(row.reindex(columns=cols))[0, 1],
                      lp["clfw"].predict_proba(row.reindex(columns=list(lp["clfw"].feature_names_in_)))[0, 1]))
        mag = float(np.expm1(lp["reg"].predict(row.reindex(columns=cols))[0]))
        lo, hi = lp["risk_scale"]
        level = "Low" if mag < lo else ("Moderate" if mag < hi else "High")
        model_pack = {"path": f"src/packs/{tag}_live.pkl",
                      "sha256": hashlib.sha256((PACKS / f"{tag}_live.pkl").read_bytes()).hexdigest()[:16],
                      "note": "per-county live pack, frozen design, trained 2023-2025 "
                              "(src/county_packs.py) — NOT the shipped Alameda model",
                      "label": lp.get("label")}
        pack_extra = {"alert_score": round(p, 4), "risk_level": level,
                      "risk_scale_holdout": [round(lo, 1), round(hi, 1)]}
    else:
        usable = [f for f in M.FEATS if (g["target"].notna() & g[f].notna()).any()]
        mag, n_train = _live_fit_predict_peak(M, g, usable, today)
        model_pack = {"path": None,
                      "note": "LIVE-FIT per-county frozen design (features/seeds identical "
                              "to src/model.py), trained on the last 3 complete years and "
                              "refit at issue time — NOT the shipped product",
                      "train_window_years": [today.year - 3, today.year - 1],
                      "train_rows": n_train}
        pack_extra = {"alert_score": None, "risk_level": None}

    gust_f = float(tm.loc[tgt_ts, "gust"])
    warn_flag, warn_detail = live_warning_flag(tag, target)

    wxg = wx_tail.groupby(level=0).max()
    streak, dry_gap = dry_streak(wxg["precip"])
    high_dry = bool(streak >= 7 and gust_f >= 40)

    entry = {
        "county": tag,
        "predicted_peak": round(mag, 1),
        "model_flag_ge_10k": bool(mag >= EVENT_THRESHOLD),
        "gust_flag_ge_50": bool(gust_f >= 50),
        "warning_flag": warn_flag,
        "warning_detail": warn_detail,
        "forecast_gust_kmh": round(gust_f, 1),
        "forecast_wind_kmh": round(float(tm.loc[tgt_ts, "wind"]), 1),
        "forecast_precip_mm": round(float(tm.loc[tgt_ts, "precip"]), 1),
        "tmax_c": round(float(tm.loc[tgt_ts, "tmax"]), 1),
        "tmin_c": round(float(tm.loc[tgt_ts, "tmin"]), 1),
        "dry_streak_days": streak,
        "dry_streak_gap": dry_gap,
        "high_and_dry": high_dry,
        "weather_source": wx_src,
        "model_pack": model_pack,
        **pack_extra,
    }
    return entry, wx_src


def issue(phase: str) -> int:
    import model as M
    pk = pickle.loads(PKL.read_bytes())
    today = date.today()
    target = today + timedelta(days=1)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    out_path = LOG_DIR / f"{target.isoformat()}.json"
    if out_path.exists():
        old = json.loads(out_path.read_text())
        print(f"already logged for {target} (issued {old['issued_at_local']}, "
              f"phase {old['phase']}) — log is immutable, leaving it untouched")
        return 0

    # Read the archive end ONCE per issue (not per county / per call).
    archive_last_d = M.daily_totals(FILES).index.max().date()
    archive_blind = _archivally_blind(archive_last_d, today)

    counties_doc = {}
    weather_sources = {}
    for tag in list(COUNTIES) + [t for t in COUNTIES16 if t not in COUNTIES]:
        if tag not in COUNTIES and not (PACKS / f"{tag}_live.pkl").exists():
            counties_doc[tag] = {"county": tag, "live_model": False,
                                 "note": "live forecast not available for this county yet "
                                         "(no src/packs/%s_live.pkl)" % tag}
            continue
        try:
            entry, wx_src = _issue_county(M, pk, tag, today, target)
        except Exception as e:             # an added county failing must never lose the original four
            if tag in COUNTIES:
                raise
            counties_doc[tag] = {"county": tag, "live_model": True,
                                 "note": f"entry failed at issue time: {type(e).__name__}: {e}"}
            continue
        weather_sources[tag] = wx_src
        counties_doc[tag] = entry
        warn_flag = entry["warning_flag"]
        print(f"  {tag:11s} peak {entry['predicted_peak']:,.0f} · gust {entry['forecast_gust_kmh']:.0f} km/h · "
              f"warn {('YES' if warn_flag else ('no' if warn_flag is False else 'ERR')):3s} · "
              f"model-flag {'YES' if entry['model_flag_ge_10k'] else 'no'}")

    # top-5 device ZIPs (Alameda layer; Alameda-specific artifact — kept only where true)
    top5 = pd.read_csv(REPORT / "zip_priority.csv").head(5)
    zips = [{"zip": str(int(r.Zip_Code)), "devices": int(r.Power_Dependent_Devices_DME)}
            for r in top5.itertuples()]

    archive_last = archive_last_d.isoformat()
    doc = {
        "schema": SCHEMA,
        "issued_at_local": datetime.now().isoformat(timespec="seconds"),
        "issued_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "phase": phase,
        "run_date": today.isoformat(),
        "target_date": target.isoformat(),
        "knowledge": f"Open-Meteo forecast (NWS gridpoint fallback) pulled at issue time (source per county in weather_sources); "
                     f"public outage archive ends {archive_last}",
        "archive_last_date": archive_last,
        "archivally_blind": archive_blind,
        "archival_note": (
            f"Outage-lag features are NaN past the public archive end ({archive_last}). "
            "Live predictions are weather/season-only, and the live-fit county training "
            "window (last 3 complete years) is archivally blind past that date too."
            if archive_blind else
            f"Public outage archive ends {archive_last}; outage-lag features are populated "
            "for the issue day."),
        "weather_only": True,
        "weather_sources": weather_sources,
        "threshold": EVENT_THRESHOLD,
        "counties": counties_doc,
        "top5_zips_alameda": zips,
        "warning_source": "NWS alerts API (api.weather.gov), zones pre-registered in DECISIONS A3; "
                          "wind / red-flag / fire-weather / severe-thunderstorm products only",
        "gust_rule": "forecast gust >= 50 km/h (frozen threshold, never tuned)",
        "scored": None,
    }
    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(doc, indent=2))
    tmp.replace(out_path)                        # atomic: a half-written log never exists
    print(f"logged {target} for {len(counties_doc)} counties -> {out_path.name}")
    return 0


def fetch_truth_counts():
    """One snapshot from the Cal OES county outage layer. Returns a dict the caller can
    persist: per-county {customers, incidents} + fetch/layer timestamps."""
    names = ",".join(f"'{n}'" for n in TRUTH_COUNTY_NAMES.values())
    params = {
        "where": f"upper(NAME) IN ({names})",
        "outFields": "NAME,Number_Impacted_Customers,Number_Incidents",
        "returnGeometry": "false",
        "f": "json",
    }
    data = _fetch_json(TRUTH_BASE + "?" + urllib.parse.urlencode(params))
    try:
        layer = _fetch_json(TRUTH_LAYER)
        asof = layer.get("editingInfo", {}).get("lastEditDate")
        asof_iso = (datetime.fromtimestamp(asof / 1000, tz=timezone.utc).isoformat(timespec="seconds")
                    if asof else None)
    except Exception:
        asof_iso = None
    rev = {v: k for k, v in TRUTH_COUNTY_NAMES.items()}
    counts = {}
    for f in data.get("features", []):
        a = f.get("attributes", {})
        tag = rev.get(a.get("NAME"))
        if tag:
            counts[tag] = {"customers": int(a.get("Number_Impacted_Customers") or 0),
                           "incidents": int(a.get("Number_Incidents") or 0)}
    return {
        "fetched_at_local": datetime.now().isoformat(timespec="seconds"),
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "layer_last_edit_utc": asof_iso,
        "source": "Cal OES Statewide Power Outages (Public View) — Power Outages by County "
                  "(ArcGIS layer 2); PG&E/SCE/SDG&E/SMUD public maps; public; updated ~15 min; "
                  "counts only incidents located inside the county",
        "counties": counts,
    }


def truth() -> int:
    """Append one snapshot of the Cal OES county outage layer to data/truth/<today>.json."""
    TRUTH_DIR.mkdir(parents=True, exist_ok=True)
    snap = fetch_truth_counts()
    if not snap["counties"]:
        raise RuntimeError("Cal OES layer returned no county features; not writing an empty snapshot")
    day = date.today().isoformat()
    dst = TRUTH_DIR / f"{day}.json"
    snap["taken_at_local"] = snap["fetched_at_local"]
    existing = json.loads(dst.read_text()) if dst.exists() else []
    existing.append(snap)
    tmp = dst.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(existing, indent=2))
    tmp.replace(dst)
    line = " · ".join(f"{t} {c['customers']:,}" for t, c in sorted(snap["counties"].items()))
    print(f"truth snapshot {day} @ {snap['layer_last_edit_utc']}: {line} -> {dst.name}")
    return 0


def truth_peak(target_iso):
    """Max customers-out seen in the snapshots taken ON `target_iso` (the best available
    proxy for the EAGLE-I 15-min county peak). None when no snapshot exists that day."""
    f = TRUTH_DIR / f"{target_iso}.json"
    if not f.exists():
        return None
    snaps = json.loads(f.read_text())
    best = {}
    for s in snaps:
        for tag, c in s.get("counties", {}).items():
            best[tag] = max(best.get(tag, 0), c["customers"])
    return {t: v for t, v in best.items()}


def score() -> int:
    """Fill 'scored' for logs whose target day was snapshotted by `truth()`."""
    pending = []
    for f in sorted(LOG_DIR.glob("2*.json")):
        doc = json.loads(f.read_text())
        t = doc.get("target_date")
        if not t:
            continue
        if doc.get("scored") is not None or date.fromisoformat(t) > date.today():
            continue
        peaks = truth_peak(t)
        if not peaks:
            pending.append(t)
            continue
        doc["scored"] = {
            "actual_peak_by_county": peaks,
            "actual_peak_alameda": peaks.get("alameda"),
            "storm_alameda": bool(peaks.get("alameda", 0) >= EVENT_THRESHOLD),
            "source": "Cal OES Statewide Power Outages (Public View) — county layer; "
                      "snapshots in data/truth/%s.json; counts only incidents inside the county" % t,
            "scored_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        f.write_text(json.dumps(doc, indent=2))
        ap = peaks.get("alameda")
        print(f"scored {t}: Alameda peak snapshot {ap:,} "
              f"(predicted {doc.get('counties', {}).get('alameda', {}).get('predicted_peak')})")
    if pending:
        print(f"{len(pending)} log(s) still pending — no Cal OES snapshot for their target day yet: "
              f"{', '.join(pending)}. Run `python src/daily_log.py --truth` on a schedule.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Live next-day outage prediction log (four counties)")
    ap.add_argument("--phase", default="manual", choices=["morning", "evening", "manual"])
    ap.add_argument("--score", action="store_true", help="fill in actuals from the Cal OES snapshots")
    ap.add_argument("--truth", action="store_true", help="take one Cal OES county snapshot now")
    a = ap.parse_args()
    if a.truth:
        sys.exit(truth())
    sys.exit(score() if a.score else issue(a.phase))
