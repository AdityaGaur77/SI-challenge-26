"""Outage Ahead — Streamlit dashboard (replay hold-out · live 48-h demo · ZIP priority).

  .venv/Scripts/python -m streamlit run src/app.py
"""
import json, pickle, urllib.request
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from config import (REPORT, PROC, WX_URL, FORECAST_URL, FORECAST_URL7, UA, EVENT_THRESHOLD,
                    WX_POINTS, FILES, TEST_YEARS, HOME_ZIPS, COUNTIES16, CENTROIDS16, ti_points)
from model import FEATS, WXCOLS, add_features, daily_totals, issue_day_row, weather_df
import net

# Anchor every artifact to this file, not the launch cwd: `streamlit run` from any directory must work.
HERE = Path(__file__).resolve().parent

st.set_page_config(page_title="Outage Ahead · 16 California counties", page_icon="⚡", layout="wide")

# Modern skin: kill Streamlit chrome, card the metrics, restyle the tabs. Theme colors
# (warm paper background, amber accent) live in .streamlit/config.toml.
st.markdown(
    """
    <style>
      header[data-testid="stHeader"], footer, #MainMenu,
      [data-testid="stToolbar"], [data-testid="stDecoration"] {display: none !important;}
      .block-container {padding-top: 1.6rem; max-width: 1180px;}
      html, body, [class*="css"] {font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;}
      h1 {letter-spacing: -0.015em;}
      [data-testid="stMetric"] {
          background: #ffffff; border: 1px solid #e8e4da; border-radius: 12px;
          padding: 16px 20px 12px 20px; box-shadow: 0 1px 2px rgba(28, 25, 23, 0.05);}
      [data-testid="stMetricLabel"] p {font-weight: 600; color: #57534e; font-size: 0.86rem;}
      [data-testid="stMetricValue"] {color: #1c1917;}
      [role="tablist"] {gap: 6px; border-bottom: 2px solid #e8e4da; margin-bottom: 0.6rem;}
      [role="tab"] {font-size: 1.02rem; font-weight: 600; color: #78716c;
                    padding: 10px 18px; border-radius: 8px 8px 0 0; border-bottom: none;}
      [role="tab"][aria-selected="true"] {
          color: #E69F00; background: #fdf6e7; box-shadow: inset 0 -2px 0 #E69F00;}
      [data-testid="stAlert"] {border-radius: 10px;}
      [data-testid="stDataFrame"] {border: 1px solid #e8e4da; border-radius: 10px; overflow: hidden;}
      [data-testid="stCaptionContainer"] {color: #6b7280;}
      hr {margin: 0.8rem 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Outage Ahead")
st.caption("A briefing-budget triage layer for 16 California counties (Alameda is the home county), not a forecaster, "
           "built on public data only: DOE/ORNL EAGLE-I, HHS emPOWER, and Open-Meteo weather (gridded model data, "
           "not station readings). This is an advisory planning aid, "
           "not an emergency alert — real life-safety decisions run through county channels. "
           "A calm forecast is not an all-clear.")


FOUR = ("alameda", "contracosta", "santaclara", "sonoma")   # frozen four-county replay packs
NAME2TAG = {c["name"]: t for t, c in COUNTIES16.items()}
FROZEN_NOTE = ("The PDF headline is the frozen four-county result. The county numbers in this app are a "
               "separate per-county test (report/county_packs.md) and do not change that headline.")


@st.cache_data(show_spinner=False)
def daily(tag="alameda"):
    return daily_totals(FILES) if tag == "alameda" else daily_totals(range(2021, 2026), tag)


@st.cache_data(show_spinner=False)
def county_packs():
    """Per-county held-out results, read at run time (null numbers until the forecasts are scored)."""
    return json.loads((REPORT / "county_packs.json").read_text())


@st.cache_data(show_spinner=False)
def audit_excluded():
    d = json.loads((REPORT / "b2_county_audit.json").read_text())["counties"]
    return {k: v["events_2024_2025"] for k, v in d.items() if not v["included"]}


def pretty(tag):
    return {"eldorado": "El Dorado", "sanbenito": "San Benito", "sanluisobispo": "San Luis Obispo",
            "santabarbara": "Santa Barbara"}.get(tag, tag.title())


def pct(x):
    return "—" if x is None else f"{x:.0%}"


def ci_txt(m):
    return "—" if not m or not m.get("ci") else f"{m['catch']:.0%} ({m['ci'][0]:.0%}–{m['ci'][1]:.0%})"


def label_text(r):
    """Display wording of the county label (the stored label string is the pre-registered one)."""
    return r["label"] if r["label"] == "measured" else "baseline level — use official alerts"


def label_note(r):
    """Why a county is labelled baseline-level, from the same integer rule county_packs.py applies."""
    if r["events"] is None:
        return r.get("reason") or "no scored held-out result"
    if r["events"] < county_packs()["min_events"]:
        return f"only {r['events']} held-out big days (the rule needs {county_packs()['min_events']})"
    return "the model did not catch more big days than 'yesterday was bad' persistence at 30 days"


@st.cache_data(show_spinner=False)
def priority():
    return pd.read_csv(REPORT / "zip_priority.csv")


@st.cache_data(show_spinner=False)
def zips_for(tag):
    """Alameda keeps its original table (home-ZIP columns); the others use report/where/."""
    return priority() if tag == "alameda" else pd.read_csv(REPORT / "where" / f"{tag}_zip_priority.csv")


@st.cache_data(show_spinner=False)
def where_summary():
    return json.loads((REPORT / "where" / "summary.json").read_text())


@st.cache_data(show_spinner=False)
def gap_for(tag):
    """Nearest library / fire-station rows for the county's top ZIPs (report/where/<tag>_gap.csv)."""
    g = pd.read_csv(REPORT / "where" / f"{tag}_gap.csv", dtype={"zip": str})
    fmt = lambda n, km: "—" if not isinstance(n, str) else f"{n} ({km} km)"
    return pd.DataFrame({"ZIP": g["zip"], "devices": g["devices"],
                         "nearest library": [fmt(n, k) for n, k in zip(g["library"], g["library_km"])],
                         "nearest fire station": [fmt(n, k) for n, k in zip(g["fire_station"], g["fire_station_km"])]})


WXAPI = ("wind_speed_10m_max", "wind_gusts_10m_max", "precipitation_sum",
         "temperature_2m_max", "temperature_2m_min")


def _fetch_daily(url):
    # Retried with bounded backoff (net.py): one transient reset must not blank the live tab.
    with net.open_with_retry(url, attempts=3) as r:
        return json.load(r)["daily"]


def _point_max(urls):
    """Per-day COUNTY MAX over the station tripod (matches pull.weather exactly)."""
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


@st.cache_data(show_spinner=False, ttl=900)
def archive(start, end, pts=WX_POINTS):
    """Recent-window daily weather (Open-Meteo archive = reanalysis model data, no key)."""
    return _point_max([WX_URL.format(lat=lat, lon=lon, a=start, b=end) for lat, lon, _ in pts])


@st.cache_data(show_spinner=False, ttl=1800)
def forecast(pts=WX_POINTS):
    return _point_max([FORECAST_URL.format(lat=lat, lon=lon) for lat, lon, _ in pts])


@st.cache_data(show_spinner=False, ttl=1800)
def forecast7(pts=WX_POINTS):
    """Week-long outlook: planning context only — the MODEL stays next-day only."""
    return _point_max([FORECAST_URL7.format(lat=lat, lon=lon) for lat, lon, _ in pts])


@st.cache_resource
def model_pack():
    path = HERE / "model.pkl"
    if not path.exists():
        return None            # hosted demo without the pickled model: replay tabs still work
    with open(path, "rb") as fh:
        return pickle.load(fh)


pk = model_pack()
CP = county_packs()["counties"]
metrics = json.loads((REPORT / "metrics.json").read_text())

# `data/` is gitignored, so the hosted demo (Streamlit Community Cloud) ships the repo without the
# processed outage CSVs. Detect that once per run and fall back to demo mode instead of crashing.
DATA_NOTE = ("Note: full data not included in the hosted demo. Every number shown comes from the "
             "saved results committed to the repo; the live scoring path also needs the processed "
             "outage history, which is not in the git repo.")
data_ready = Path(PROC).is_dir() and any(Path(PROC).glob("eaglei_alameda_*.csv"))

demo_mode = st.sidebar.checkbox(
    "Demo mode (no internet)",
    value=not data_ready,
    help="Everything comes from saved files already committed to the repo; no network calls at all.")
if not data_ready:
    st.sidebar.info(DATA_NOTE)
st.sidebar.caption("Outage Ahead · advisory planning aid · not an emergency alert")


def frame_with(wx_df, tag="alameda"):
    g = add_features(daily(tag).join(wx_df, how="outer"))
    for c in WXCOLS:
        g[c] = g[c].interpolate(limit=3)
    return g


@st.cache_data(show_spinner=False)
def replay_pack(tag, year):
    """Frozen four-county pack, or src/packs/<tag>_<year>.pkl for the other 12 (None if missing)."""
    path = HERE / f"replay_{tag}_{year}.pkl" if tag in FOUR else HERE / "packs" / f"{tag}_{year}.pkl"
    if not path.exists():
        return None
    with open(path, "rb") as fh:
        return pickle.load(fh)


@st.cache_resource
def live_pack(tag):
    """Alameda: the shipped model.pkl. Others: src/packs/<tag>_live.pkl, or None if not built."""
    if tag == "alameda":
        return pk
    path = HERE / "packs" / f"{tag}_live.pkl"
    return pickle.loads(path.read_bytes()) if path.exists() else None


def _cols(est, row):
    names = getattr(est, "feature_names_in_", None)     # heads were fit on their usable columns
    return row if names is None else row.reindex(columns=list(names))


@st.cache_data(show_spinner=False)
def explanations():
    return json.loads((REPORT / "explanations.json").read_text())["storm_days"]


@st.cache_data(show_spinner=False)
def leadtime():
    return json.loads((REPORT / "leadtime.json").read_text())["leads"]


@st.cache_data(show_spinner=False)
def gap_map():
    return json.loads((REPORT / "resource_gap.json").read_text())["top5"]


county_label = st.selectbox("County", [c["name"] for c in COUNTIES16.values()], key="county")
tag = NAME2TAG[county_label]
R = CP[tag]
with st.expander("31 PG&E counties not covered", expanded=False):
    st.markdown("These counties are named, not silently left out. Each had too few past outage days to measure:"
                "\n\n" + "\n".join(f"- {pretty(k)}: too few past outage days to measure: {n} in 2024-25"
                                  for k, n in audit_excluded().items()))

tab_over, tab_replay, tab_live, tab_zip = st.tabs(
    ["Overview", "Replay the hold-out years", "Live 48-hour demo", "Who needs help first"])

with tab_over:
    st.header("Overview — all 16 counties")
    rows = []
    for t, c in COUNTIES16.items():
        r = CP[t]
        w = r.get("warning30")
        rows.append({"county": c["name"],
                     "held-out events": "—" if r["events"] is None else str(r["events"]),
                     "catch top-10 (95% CI)": ci_txt(r.get("model10")),
                     "catch top-30 (95% CI)": ci_txt(r.get("model30")),
                     "persistence top-10": pct((r.get("persistence10") or {}).get("catch")),
                     "persistence top-30": pct((r.get("persistence30") or {}).get("catch")),
                     "warning feed": pct(w["catch"]) if w else "not available",
                     "label": label_text(r),
                     "caveat": r.get("caveat") or ("" if r["events"] is not None else r.get("reason", ""))})
    tbl = pd.DataFrame(rows)
    st.markdown("**All 16 counties, measured the same way.** Each county's own held-out 2024 and 2025 big days "
                "(10,000+ customers out), trained on earlier years only. A county is labelled "
                "*measured* only if it has at least 8 held-out events and its top-30 list beat persistence; "
                "otherwise it is **baseline level — use official alerts**.")
    mp = pd.DataFrame({"lat": [CENTROIDS16[t][0] for t in COUNTIES16], "lon": [CENTROIDS16[t][1] for t in COUNTIES16],
                       "color": ["#0072B2" if CP[t]["label"] == "measured" else "#E69F00" for t in COUNTIES16],
                       "size": 12000})
    st.map(mp, latitude="lat", longitude="lon", color="color", size="size", height=360)
    st.caption("Text legend for the map above — blue dot: measured (at least 8 held-out big days and the "
               "top-30 list beat persistence); orange dot: baseline level — use official alerts. "
               "The table below carries the same label in words for every county.")
    st.dataframe(tbl, width="stretch", hide_index=True)
    st.caption("Table: every county's held-out big days, top-10 and top-30 catch with their 95% ranges, "
               "the persistence and warning-feed comparisons, and the label in words.")
    st.subheader(f"{county_label} County")
    if R["label"] == "measured":
        st.success(f"**Label: measured.** {R['events']} big days in 2024-25. Flagging the 10 top-ranked days a year "
                   f"caught {R['model10']['caught']} of them ({R['model10']['catch']:.0%}); the top 30, "
                   f"{R['model30']['caught']} ({R['model30']['catch']:.0%}, 95% range "
                   f"{R['model30']['ci'][0]:.0%}–{R['model30']['ci'][1]:.0%}). 'Yesterday was bad' persistence "
                   f"caught {R['persistence30']['caught']} at 30 days. "
                   + (f"The official warning feed caught {R['warning30']['caught']} using fewer flags."
                      if R.get("warning30") else "A warning-feed comparison is not available for this county."))
    elif R["events"] is None:
        st.warning(f"**Label: {label_text(R)}.** No result is shown: {label_note(R)}. For this county, "
                   "use official alerts (NWS / your utility) — this app does not claim a measured forecast here.")
    else:
        st.warning(f"**Label: {label_text(R)}.** {R['events']} big days in 2024-25; top-10 caught "
                   f"{R['model10']['caught']}, top-30 caught {R['model30']['caught']} "
                   f"(persistence {R['persistence30']['caught']} at 30 days) — {label_note(R)}. "
                   "The numbers are shown for transparency; do not read them as a dependable forecast. "
                   "Use official alerts (NWS and your utility); where this county has warning data the table above shows how the warning feed did.")
    if R.get("caveat"):
        st.caption(f"Caveat: {R['caveat']}.")
    st.caption(FROZEN_NOTE)

with tab_replay:
    st.header("Replay the hold-out years")
    with st.expander("ℹ️ How to read this", expanded=True):
        st.markdown(
            "- This is a score for **tomorrow** — not today, not five days.\n"
            "- The whole product is the **rank**: the top few days get checked first. Catch rates "
            "compare the watchlist against month-of-year climatology and 'yesterday was bad' "
            "persistence — always with 'vs what?' on screen.\n"
            "- Numbers come from the **2024 and 2025 hold-out years** (2024 was the development year; each fold trains only on the three years before it); "
            "every forecast is issued the evening before.\n"
            "- **The model's score ranks days, not a calibrated chance** — days scored 90+ were actual "
            "storms 2 of 8 hold-out times, so this app shows ranks and measured catch rates, never "
            "a probability.\n"
            "- The frozen four-county packs on this tab were scored with the weather that actually "
            "arrived (a perfect-weather upper bound). The report's headline uses the forecast as it "
            "was issued the day before: a ten-day list for four counties catches 42% of big days, "
            "the warning feed 18% (`report/fairtest.json`). In Alameda the as-issued forecast gives "
            "27% at 1-3 nights and 18% at 5 nights, which equals climatology, so there is no "
            "claimed edge beyond about three nights.")
    with st.expander("🚫 What this cannot do", expanded=False):
        st.markdown(
            "- It never says **why** a day faults — weather, grid error or wildfire mitigation — "
            "only *when* and *where to check first*.\n"
            "- Non-weather events (planned PSPS, equipment faults) are out of scope — the model "
            "looks at weather, season and yesterday's outages. Two hold-out storms had no usable "
            "weather signature and are listed as misses.\n"
            "- In Alameda, 2025's same weather knocked out roughly **2–4× fewer customers** "
            "(cause not established; grid hardening is a guess); treat 2025 numbers as the honest "
            "expectation.\n"
            "- It is **advisory for planners**, never an instruction to residents — life-safety "
            "decisions run through county emergency channels.\n"
            "- Charging-site distances are **not included yet** (pending a verified public source).")
    COUNTY_HELP = {"alameda": ("Alameda", "frozen pipeline; issue-day labels"),
                   "contracosta": ("Contra Costa", "internal-point tripod (fixed rule); same frozen folds"),
                   "santaclara": ("Santa Clara", "internal-point tripod (fixed rule); same frozen folds"),
                   "sonoma": ("Sonoma", "internal-point tripod (fixed rule); same frozen folds")}
    year = st.selectbox("Hold-out year", list(TEST_YEARS), index=1)
    pack = replay_pack(tag, year)
    if tag in FOUR:
        st.caption(f"Frozen four-county pack (the one behind the PDF). {county_label}'s per-county label "
                   "is on the Overview tab.")
    elif pack is not None:
        st.caption("Per-county pack from src/county_packs.py (not the frozen four-county pack). "
                   "Catch rates are 2024 + 2025 pooled.")
        if R["label"] != "measured":
            st.warning(f"**{label_text(R)}.** These numbers are shown for transparency only.")
    if pack is None:
        st.info(f"No replay pack for {county_label} yet ({label_note(R)}). The Overview tab explains "
                "what this county's label means.")
    if pack is not None:
        acc = np.array(pack["actual"])
        n_events = int((acc >= EVENT_THRESHOLD).sum())
        mae = int(round(np.mean(np.abs(acc - np.array(pack["predicted"]))), 0))
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Storm-day catch (top-10)", f"{pack['catches']['catch10']:.0%}",
                  f"{county_label} {year}" if tag in FOUR else f"{county_label} 2024+25 pooled")
        c2.metric("Storm-day catch (top-30)", f"{pack['catches']['catch30']:.0%}",
                  f"of {n_events} storm days (≥{EVENT_THRESHOLD:,} out)" if tag in FOUR
                  else f"of {pack['events']} storm days, 2024+25 pooled")
        c3.metric("Storm days in window", n_events, f"≥{EVENT_THRESHOLD:,} customers out")
        c4.metric("MAE (customers)", f"{mae:,}", COUNTY_HELP.get(tag, ("", "frozen design, per-county pack"))[1])
        df_pack = pd.DataFrame({"actual": pack["actual"], "predicted": pack["predicted"]},
                               index=pd.DatetimeIndex(pack["dates"]))
        st.line_chart(df_pack, height=300)
        st.caption("Figure: one line per day of the hold-out window — the model's predicted next-day peak "
                   "customers out against the actual next-day peak. Storm days are the spikes on the "
                   "actual line.")
        top = df_pack.nlargest(10, "predicted")[["predicted", "actual"]]
        top.columns = ["predicted next-day peak", "actual next-day peak"]
        top["verdict"] = np.where(top["actual next-day peak"] >= EVENT_THRESHOLD, "✅ storm", "– not a storm day")
        st.dataframe(top, width="stretch")
        st.caption("Table: the ten top-ranked days; the verdict column says in words whether the actual "
                   "next day was a storm (10,000+ customers out) or not.")
        st.caption("These are the ten top-ranked days. A calibration test (report/reliability.png) showed the "
                   "model's score is NOT a calibrated chance of an outage — days scored 90+ were actual "
                   "storms 2 of 8 hold-out times — so this app quotes ranks and measured catch rates, "
                   "never probabilities.")
        p24, p25 = metrics["per_year"]
        if tag == "alameda":
            r24, r25 = p24["mae"] / p24["peak_median"], p25["mae"] / p25["peak_median"]
            st.warning(f"**Drift check — 2025 weather faults less, errors grow in relative terms.** "
                       f"The model's typical error is **{r24:.1f}× the median day** in the 2024 hold-out "
                       f"(MAE {p24['mae']:,} vs median {p24['peak_median']:,}) and **{r25:.1f}×** in 2025 "
                       f"(MAE {p25['mae']:,} vs median {p25['peak_median']:,}) — about +{(r25/r24 - 1)*100:.0f}%, "
                       f"the grid-hardening change. Treat 2025 numbers as the honest expectation, not 2024's. "
                       f"Weighting recent years more (experiment 2.9) does not fix this — it was tested and "
                       f"held back.")
        else:
            st.caption("Drift framing is told on the Alameda tab (the frozen artifacts' home); "
                       "these numbers carry the same 2025 hardening caveat.")
    if pack is not None and tag in FOUR:   # lead time / explanations are the frozen four-county artifacts
        with st.expander("⏱ Why the wait matters — lead time", expanded=False):
            lt = leadtime()
            ltz = pd.DataFrame({"nights ahead": [1, 2, 3, 5],
                                "perfect-weather top-30 catch": [lt[str(k)]["pooled"]["model30"] for k in (1, 2, 3, 5)],
                                "climatology": [lt[str(k)]["pooled"]["climatology30"] for k in (1, 2, 3, 5)],
                                "persistence": [lt[str(k)]["pooled"]["persist30"] for k in (1, 2, 3, 5)]}).set_index("nights ahead")
            st.line_chart(ltz, height=220)
            st.caption("Figure: catch rate of the top-30 watchlist by nights ahead (1, 2, 3, 5) for the "
                       "model, month-of-year climatology and persistence, on the perfect-weather test. With the "
                       "real as-issued forecast the numbers are 27% at 1-3 nights and 18% at 5 nights "
                       "(= climatology — no edge that far out). 11 storm days pooled; one event = 9 points.")
        with st.expander("🏷 Why these days were flagged", expanded=False):
            rows = explanations()
            expl = pd.DataFrame(
                [{"landing day": r["target_day"], "actual out": f"{r['actual']:,}",
                   "why, in plain words": " · ".join(t["words"] for t in r["top_reasons"])}
                 for r in rows])
            st.dataframe(expl, width="stretch", hide_index=True)
            st.caption("Table: each flagged landing day, its actual outages, and the top-3 drivers by z-score "
                       "vs the fold's training-era distribution, with fixed plain-word templates (no language "
                       "model). The two storm days with no usable weather signal are shown too, with no fake story.")


with tab_live:
    st.header("Live 48-hour demo")
    if demo_mode:
        st.info("**Demo mode is on** — everything shown comes from saved files committed to the "
                "repo, with no network calls. The replay tab is fully populated; the live pulls "
                "(weather, 48-hour forecast) are the only things disabled. Switch **Demo mode** off "
                "in the sidebar to go live.")
        st.caption("Replay tab: every county with a pack × 2 hold-out years, each with its own frozen-fold pack "
                   "(no retraining on load).")
    else:
        st.warning("The public outage archive ends 2025-12-31, so live mode runs **weather-only**: the "
                   "model takes the missing outage history as a NaN and leans on weather and season, and "
                   "it says so instead of pretending. The replay tab is where the fully honest evaluation lives.")
    if not data_ready:
        st.info(DATA_NOTE)
    LP = live_pack(tag)
    lpts = WX_POINTS if tag == "alameda" else ti_points(tag)   # the weather points the county's packs trained on
    if LP is None:
        st.info("Live forecast not available for this county yet. " + (
            "Use official alerts." if R["label"] != "measured" else "Use the Replay tab."))
        tm = None
    elif R["label"] != "measured" and tag != "alameda":
        st.warning(f"**{label_text(R)}.** The live number below is context only.")
    try:
        tm = forecast(lpts) if (not demo_mode and LP is not None and data_ready) else None
    except Exception as msg:
        tm = None
        st.error(f"Live weather feed unavailable ({type(msg).__name__}) — the replay tab still works offline.")
    if tm is not None:
        try:
            wxa = archive((date.today() - timedelta(days=21)).isoformat(),
                          (date.today() - timedelta(days=1)).isoformat(), lpts)
        except Exception:
            wxa, msg2 = None, None
            st.warning("Weather archive unreachable — running on the forecast window only.")
        wx = tm if wxa is None else pd.concat([wxa, tm], sort=False)
        try:   # score TODAY's row: its *_next columns hold tomorrow's forecast (see issue_day_row)
            row = issue_day_row(frame_with(wx.groupby(level=0).max().asfreq("D"), tag), date.today(), FEATS)
        except (RuntimeError, FileNotFoundError) as err:
            st.error(f"Cannot build today's forecast row ({err}) — the replay tab still works offline.")
            st.stop()
        mag = float(np.expm1(LP["reg"].predict(_cols(LP["reg"], row)))[0])
        lo, hi = LP["risk_scale"]                     # hold-out magnitude quantiles
        level = "Low" if mag < lo else ("Moderate" if mag < hi else "High")
        if R["label"] == "measured":   # colour only where the county's label is "measured"; baseline counties stay plain text
            level = ("🟢 " if level == "Low" else "🟡 " if level == "Moderate" else "🔴 ") + level
        c1, c2 = st.columns([1, 2])
        c1.metric("Tomorrow's storm risk", level)
        c1.metric("Expected peak out", f"{mag:,.0f} customers")
        c2.markdown("A ranked level and an expected size, **not** a probability: this app shows none "
                    "(the model's score failed its calibration test; see the replay tab note).")
        i = min(1, len(tm) - 1)          # tomorrow in the daily forecast window
        c2.markdown(
            f"**{tm.index[i].date()}** — gusts **{tm['gust'].iloc[i]:.0f} km/h**, "
            f"precip **{tm['precip'].iloc[i]:.1f} mm**, max {tm['tmax'].iloc[i]:.0f} °C · "
            f"min {tm['tmin'].iloc[i]:.0f} °C")
        st.caption("Risk level is written in words as well as colour: Low, Moderate or High. The word "
                   "carries the meaning; the coloured circle only repeats it. Baseline-level counties "
                   "show the same words with no circle.")
        wxg = wx.groupby(level=0).max()
        dry = (wxg["precip"].fillna(0) < 1.0).astype(int)
        streak = int(dry.groupby((1 - dry).cumsum()).cumsum().iloc[-1])
        gust_f = float(tm["gust"].iloc[i])
        if streak >= 7 and gust_f >= 40:
            st.warning(f"**High & dry: dry fuel streak {streak} days, tomorrow's gusts {gust_f:.0f} km/h.** "
                       "This is the PSPS pattern — PG&E may cut power ON PURPOSE to prevent wildfire, "
                       "so outages can arrive with no storm damage at all.")
        top5 = zips_for(tag).head(5)
        st.markdown("**Pre-stage batteries / charging / wellness checks in:** "
                    + ", ".join(f"{int(r.Zip_Code)} ({r.Power_Dependent_Devices_DME} devices)"
                                for r in top5.itertuples()))
        try:
            f7 = forecast7(lpts)
            st.caption("**7-day storm watch** — a plain Open-Meteo outlook for context, not a model "
                       "prediction (the model stays next-day): week's max gusts "
                       f"{f7['gust'].max():.0f} km/h · total rain {f7['precip'].sum():.1f} mm")
            st.bar_chart(f7["gust"], height=140)
            st.caption("Figure: daily maximum wind gust (km/h) for the next 7 days from the plain "
                       "Open-Meteo outlook — context for planning only; the model itself stays next-day.")
        except Exception:
            pass                        # watch strip is optional chrome; live numbers stay
        st.caption("A calm forecast is not an all-clear, and this tool is never the only warning for anyone who "
                   "depends on medical equipment: keep your utility's Medical Baseline and shutoff alerts and a "
                   "backup power plan. Backup power, utility Medical Baseline alerts, and county shelter info: "
                   "PG&E outage center · empowerprogram.hhs.gov"
                   + (" · acgov.org/ready" if tag == "alameda" else " · your county's emergency-services site"))

with tab_zip:
    st.header("Who needs help first")
    z = zips_for(tag)
    alameda = tag == "alameda"
    if alameda:
        tv = z[z["home_zip"] == "Tri-Valley"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Devices in listed ZIPs", f"{int(z['Power_Dependent_Devices_DME'].sum()):,}",
                  "HHS emPOWER ZIP table (county total 9,447)")
        c2.metric("Tri-Valley devices", f"{int(tv['Power_Dependent_Devices_DME'].sum()):,}",
                  f"{tv['Power_Dependent_Devices_DME'].sum() / z['Power_Dependent_Devices_DME'].sum():.1%} of county")
        c3.metric("Best Tri-Valley rank", f"#{int(tv.index.min()) + 1}", "of all county ZIPs")
        st.markdown("How many electricity-dependent Medicare beneficiaries live in each ZIP, ranked "
                    "(HHS emPOWER public table, refreshed monthly; counts of 1-10 print as 11+). One "
                    "Pleasanton ZIP, 94588, never appears in the table — an open-data quirk I documented "
                    "instead of papering over.")
    else:
        ws = where_summary()[tag]
        c1, c2 = st.columns(2)
        c1.metric("County electricity-dependent devices (county total)", f"{ws['empower_total_devices']:,}",
                  "HHS emPOWER county layer")
        c2.metric("Top-10 ZIPs' share of devices", f"{ws['top10_share_pct']}%", f"{ws['zip_count']} ZIPs in the table")
        st.markdown("How many electricity-dependent Medicare beneficiaries live in each ZIP, ranked "
                    "(HHS emPOWER public table, refreshed monthly; counts of 1-10 print as 11+). "
                    f"This is a measured ranking for {county_label} County, not a forecast.")
    with st.expander("⛑️ During a shutoff — where to charge", expanded=False):
        st.markdown(
            ("There is **no public, machine-readable list of cooling centers** for Alameda County — "
             "the county's list is live-only and changes with each advisory.\n\n"
             "- **Call 2-1-1** (or 833-342-5211) for current charging/cooling locations\n"
             "- **County heat resources:** acgov.org/cda/planning/sustainability/heat-health-resources.htm\n"
             if alameda else
             f"This app does **not** ship a cooling-center list for {county_label} County — it does not "
             "invent sites, hours or capacities.\n\n"
             "- **Call 2-1-1** for current charging/cooling locations\n"
             "- **County emergency-services website:** check your county's own site for heat and shutoff resources\n")
            + "- **PG&E PSPS page:** pge.com — shutoff timing + community-center notices\n\n"
            "This panel is deliberately a pointer, not a fabricated map: nothing here invents sites, hours, or "
            "capacities. What we *can* measure, honestly, is distance to the nearest always-named civic buildings.")
    ck = REPORT / "checklists" / f"{tag}.html"
    if ck.exists():
        st.download_button(f"Download the printable family checklist for {county_label} County (HTML, one page)",
                           ck.read_bytes(), file_name=f"outage_checklist_{tag}.html", mime="text/html")
    with st.expander("🧰 Nearest library & fire station — top device ZIPs (not a gap map)", expanded=False):
        st.markdown("**Libraries** are day-time charge spots; **fire stations** run 24/7 but are **not** "
                    "official cooling sites. Distances are haversine from each ZIP's internal point to "
                    "the nearest named site in OpenStreetMap (community-maintained; verify before relying on it). "
                    "This part is **not AI** and is **not** a cooling-center gap map.")
        if alameda:
            gap = pd.DataFrame(gap_map())
            gap["library"] = gap["library"].apply(lambda d: f"{d['name']} ({d['km']} km)")
            gap["fire_station"] = gap["fire_station"].apply(lambda d: f"{d['name']} ({d['km']} km)")
            gap = gap.rename(columns={"zip": "ZIP", "devices": "devices", "library": "nearest library",
                                      "fire_station": "nearest fire station"})
            gap = gap[["ZIP", "devices", "nearest library", "nearest fire station"]]
        else:
            gap = gap_for(tag)
        st.dataframe(gap, width="stretch", hide_index=True)
        st.caption(("OpenStreetMap (ODbL) inside Alameda County's approximate extent; ZCTA 94604 has no "
                    "centroid in the Census 2023 Gazetteer and is absent. " if alameda else
                    f"OpenStreetMap (ODbL) near {county_label} County's top ZIPs; ZIP points are Census "
                    "ZCTA centroids (Census 2023 Gazetteer), so a ZIP without a centroid is absent. ")
                   + "A real gap map needs a published cooling-center dataset, which does not exist today.")
    st.bar_chart(z.head(15).set_index(z["Zip_Code"].astype(str).head(15))["Power_Dependent_Devices_DME"])
    st.caption("Figure: the 15 ZIPs with the most electricity-dependent devices in ranked order — bar height "
               "is the HHS emPOWER count for that ZIP; the table below gives the same numbers in words.")
    st.dataframe(z[["Zip_Code", "Power_Dependent_Devices_DME", "share_pct", "cum_pct"]
                   + (["action", "home_zip"] if alameda else [])].fillna(""),
                 width="stretch", hide_index=True, height=320)
    st.caption("Table: every listed ZIP with its device count, share and cumulative share of the county "
               "total. Colors and shapes: this dashboard uses the Okabe-Ito colorblind-safe palette and every "
               "chart/badge carries a text label — nothing in meaning depends on color alone.")
