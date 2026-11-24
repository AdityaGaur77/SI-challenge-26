"""Outage Ahead — Streamlit dashboard (replay hold-out · live 48-h demo · ZIP priority).

  .venv/Scripts/python -m streamlit run src/app.py
"""
import json, pickle, urllib.request
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from config import (REPORT, WX_URL, FORECAST_URL, FORECAST_URL7, UA, EVENT_THRESHOLD, WX_POINTS,
                    FILES, TEST_YEARS, HOME_ZIPS)
from model import FEATS, WXCOLS, add_features, daily_totals, issue_day_row, weather_df
import net

# Anchor every artifact to this file, not the launch cwd: `streamlit run` from any directory must work.
HERE = Path(__file__).resolve().parent

st.set_page_config(page_title="Outage Ahead · Alameda County", page_icon="⚡", layout="wide")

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
st.caption("A next-day outage forecast for Alameda County, built on public data only: "
           "DOE/ORNL EAGLE-I, HHS emPOWER, NOAA weather. This is an advisory planning aid, "
           "not an emergency alert — real life-safety decisions run through county channels.")


@st.cache_data(show_spinner=False)
def daily():
    return daily_totals(FILES)


@st.cache_data(show_spinner=False)
def priority():
    return pd.read_csv(REPORT / "zip_priority.csv")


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
def archive(start, end):
    """Recent-window daily weather (NOAA aggregates via Open-Meteo, no key)."""
    return _point_max([WX_URL.format(lat=lat, lon=lon, a=start, b=end) for lat, lon, _ in WX_POINTS])


@st.cache_data(show_spinner=False, ttl=1800)
def forecast():
    return _point_max([FORECAST_URL.format(lat=lat, lon=lon) for lat, lon, _ in WX_POINTS])


@st.cache_data(show_spinner=False, ttl=1800)
def forecast7():
    """Week-long outlook: planning context only — the MODEL stays next-day only."""
    return _point_max([FORECAST_URL7.format(lat=lat, lon=lon) for lat, lon, _ in WX_POINTS])


@st.cache_resource
def model_pack():
    with open(HERE / "model.pkl", "rb") as fh:
        return pickle.load(fh)


pk = model_pack()
metrics = json.loads((REPORT / "metrics.json").read_text())

demo_mode = st.sidebar.checkbox(
    "Demo mode (no internet)",
    value=False,
    help="Everything comes from saved files already committed to the repo; no network calls at all.")
st.sidebar.caption("Outage Ahead · advisory planning aid · not an emergency alert")


def frame_with(wx_df):
    g = add_features(daily().join(wx_df, how="outer"))
    for c in WXCOLS:
        g[c] = g[c].interpolate(limit=3)
    return g


@st.cache_data(show_spinner=False)
def replay_pack(tag, year):
    with open(HERE / f"replay_{tag}_{year}.pkl", "rb") as fh:
        return pickle.load(fh)


@st.cache_data(show_spinner=False)
def explanations():
    return json.loads((REPORT / "explanations.json").read_text())["storm_days"]


@st.cache_data(show_spinner=False)
def leadtime():
    return json.loads((REPORT / "leadtime.json").read_text())["leads"]


@st.cache_data(show_spinner=False)
def gap_map():
    return json.loads((REPORT / "resource_gap.json").read_text())["top5"]


tab_replay, tab_live, tab_zip = st.tabs(["Replay the hold-out years", "Live 48-hour demo", "Who needs help first"])

with tab_replay:
    with st.expander("ℹ️ How to read this", expanded=True):
        st.markdown(
            "- This is a forecast for **tomorrow** — not today, not five days.\n"
            "- The whole product is the **rank**: the top few days get checked first. Catch rates "
            "compare the watchlist against month-of-year climatology and 'yesterday was bad' "
            "persistence — always with 'vs what?' on screen.\n"
            "- Numbers come from **hold-out years the model never saw** (era-anchored folds); "
            "every forecast is issued the evening before.\n"
            "- **Alert score ranks days, not a calibrated chance** — days scored 90+ were actual "
            "storms 2 of 8 hold-out times, so this app never prints raw probabilities.\n"
            "- Headline numbers use the **perfect-weather** test — the model was handed the weather "
            "that actually arrived. With the as-issued next-day forecast the same headline is "
            "27%/18% (1 vs 5 nights); other framings are always labeled.")
    with st.expander("🚫 What this cannot do", expanded=False):
        st.markdown(
            "- It never says **why** a day faults — weather, grid error or wildfire mitigation — "
            "only *when* and *where to check first*.\n"
            "- Non-weather events (planned PSPS, equipment faults) are out of scope — the model "
            "looks at weather, season and yesterday's outages. Two hold-out storms had no usable "
            "weather signature and are listed as misses.\n"
            "- 2025's grid hardening means the same weather knocks out roughly **2–4× fewer "
            "customers**; treat 2025 numbers as the honest expectation.\n"
            "- It is **advisory for planners**, never an instruction to residents — life-safety "
            "decisions run through county emergency channels.\n"
            "- Charging-site distances are **not included yet** (pending a verified public source).")
    COUNTY_HELP = {"alameda": ("Alameda", "frozen pipeline; issue-day labels"),
                   "contracosta": ("Contra Costa", "internal-point tripod (fixed rule); same frozen folds"),
                   "santaclara": ("Santa Clara", "internal-point tripod (fixed rule); same frozen folds"),
                   "sonoma": ("Sonoma", "internal-point tripod (fixed rule); same frozen folds")}
    pcol, ycol = st.columns(2)
    county_label = pcol.selectbox("County", ["Alameda", "Contra Costa", "Santa Clara", "Sonoma"])
    tag = county_label.lower().replace(" ", "")
    year = ycol.selectbox("Hold-out year", list(TEST_YEARS), index=1)
    pack = replay_pack(tag, year)
    acc = np.array(pack["actual"])
    n_events = int((acc >= EVENT_THRESHOLD).sum())
    mae = int(round(np.mean(np.abs(acc - np.array(pack["predicted"]))), 0))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Storm-day catch (top-10)", f"{pack['catches']['catch10']:.0%}",
              f"{county_label} {year}")
    c2.metric("Storm-day catch (top-30)", f"{pack['catches']['catch30']:.0%}",
              f"of {n_events} storm days (≥{EVENT_THRESHOLD:,} out)")
    c3.metric("Storm days in window", n_events, f"≥{EVENT_THRESHOLD:,} customers out")
    c4.metric("MAE (customers)", f"{mae:,}", COUNTY_HELP[tag][1])
    df_pack = pd.DataFrame({"actual": pack["actual"], "predicted": pack["predicted"]},
                           index=pd.DatetimeIndex(pack["dates"]))
    st.line_chart(df_pack, height=300)
    top = df_pack.assign(probability=pack["probability"]).nlargest(10, "predicted")[
        ["predicted", "actual", "probability"]]
    top.columns = ["predicted next-day peak", "actual next-day peak", "alert score"]
    top["alert score"] = (top["alert score"] * 100).round(1)
    top["verdict"] = np.where(top["actual next-day peak"] >= EVENT_THRESHOLD, "✅ storm", "–")
    st.dataframe(top, width="stretch")
    st.caption("Alert score ranks days; a calibration test (report/reliability.png) showed it is "
               "NOT a calibrated chance of an outage — days scored 90+ were actual storms 2 of "
               "8 hold-out times — so this app quotes ranks and measured catch rates, never "
               "raw probabilities.")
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
    with st.expander("⏱ Why the wait matters — lead time", expanded=False):
        lt = leadtime()
        ltz = pd.DataFrame({"nights ahead": [1, 2, 3, 5],
                            "perfect-weather top-30 catch": [lt[str(k)]["pooled"]["model30"] for k in (1, 2, 3, 5)],
                            "climatology": [lt[str(k)]["pooled"]["climatology30"] for k in (1, 2, 3, 5)],
                            "persistence": [lt[str(k)]["pooled"]["persist30"] for k in (1, 2, 3, 5)]}).set_index("nights ahead")
        st.line_chart(ltz, height=220)
        st.caption("With the perfect-weather test. With the real as-issued forecast the numbers are "
                   "27% at 1-3 nights and 18% at 5 nights (= climatology — no edge that far out). "
                   "11 storm days pooled; one event = 9 points.")
    with st.expander("🏷 Why these days were flagged", expanded=False):
        rows = explanations()
        expl = pd.DataFrame(
            [{"landing day": r["target_day"], "actual out": f"{r['actual']:,}",
               "why, in plain words": " · ".join(t["words"] for t in r["top_reasons"])}
             for r in rows])
        st.dataframe(expl, width="stretch", hide_index=True)
        st.caption("Top-3 drivers by z-score vs the fold's training-era distribution, with fixed "
                   "plain-word templates (no language model). The two storm days with no usable "
                   "weather signal are shown too, with no fake story.")

with tab_live:
    if demo_mode:
        st.info("**Demo mode is on** — everything shown comes from saved files committed to the "
                "repo, with no network calls. The replay tab is fully populated; the live pulls "
                "(weather, 48-hour forecast) are the only things disabled. Switch **Demo mode** off "
                "in the sidebar to go live.")
        st.caption("Replay tab: 4 counties × 2 hold-out years, each with its own frozen-fold pack "
                   "(no retraining on load).")
    else:
        st.warning("The public outage archive ends 2025-12-31, so live mode runs **weather-only**: the "
                   "model takes the missing outage history as a NaN and leans on weather and season, and "
                   "it says so instead of pretending. The replay tab is where the fully honest evaluation lives.")
    try:
        tm = forecast() if not demo_mode else None
    except Exception as msg:
        tm = None
        st.error(f"Live weather feed unavailable ({type(msg).__name__}) — the replay tab still works offline.")
    if tm is not None:
        try:
            wxa = archive((date.today() - timedelta(days=21)).isoformat(),
                          (date.today() - timedelta(days=1)).isoformat())
        except Exception:
            wxa, msg2 = None, None
            st.warning("Weather archive unreachable — running on the forecast window only.")
        wx = tm if wxa is None else pd.concat([wxa, tm], sort=False)
        try:   # score TODAY's row: its *_next columns hold tomorrow's forecast (see issue_day_row)
            row = issue_day_row(frame_with(wx.groupby(level=0).max().asfreq("D")), date.today(), FEATS)
        except RuntimeError as err:
            st.error(f"Cannot build today's forecast row ({err}) — the replay tab still works offline.")
            st.stop()
        p = float(max(pk["clf"].predict_proba(row)[0, 1],
                      pk["clfw"].predict_proba(row.reindex(columns=pk["wfeats"]))[0, 1]))
        mag = float(np.expm1(pk["reg"].predict(row))[0])
        lo, hi = pk["risk_scale"]                     # hold-out magnitude quantiles
        level = "🟢 Low" if mag < lo else ("🟡 Moderate" if mag < hi else "🔴 High")
        c1, c2 = st.columns([1, 2])
        c1.metric("Tomorrow's storm risk", level)
        c1.metric("Expected peak out", f"{mag:,.0f} customers")
        c2.markdown(f"Alert score for tomorrow: **{p:.2%}** — a ranking number, **not** a "
                    f"calibrated chance (reliability-tested; see the replay tab note)")
        i = min(1, len(tm) - 1)          # tomorrow in the daily forecast window
        c2.markdown(
            f"**{tm.index[i].date()}** — gusts **{tm['gust'].iloc[i]:.0f} km/h**, "
            f"precip **{tm['precip'].iloc[i]:.1f} mm**, max {tm['tmax'].iloc[i]:.0f} °C · "
            f"min {tm['tmin'].iloc[i]:.0f} °C")
        wxg = wx.groupby(level=0).max()
        dry = (wxg["precip"].fillna(0) < 1.0).astype(int)
        streak = int(dry.groupby((1 - dry).cumsum()).cumsum().iloc[-1])
        gust_f = float(tm["gust"].iloc[i])
        if streak >= 7 and gust_f >= 40:
            st.warning(f"**High & dry: dry fuel streak {streak} days, tomorrow's gusts {gust_f:.0f} km/h.** "
                       "This is the PSPS pattern — PG&E may cut power ON PURPOSE to prevent wildfire, "
                       "so outages can arrive with no storm damage at all.")
        top5 = priority().head(5)
        st.markdown("**Pre-stage batteries / charging / wellness checks in:** "
                    + ", ".join(f"{int(r.Zip_Code)} ({r.Power_Dependent_Devices_DME} devices)"
                                for r in top5.itertuples()))
        try:
            f7 = forecast7()
            st.caption("**7-day storm watch** — a plain NOAA outlook for context, not a model "
                       "prediction (the model stays next-day): week's max gusts "
                       f"{f7['gust'].max():.0f} km/h · total rain {f7['precip'].sum():.1f} mm")
            st.bar_chart(f7["gust"], height=140)
        except Exception:
            pass                        # watch strip is optional chrome; live numbers stay
        st.caption("Backup power, utility Medical Baseline alerts, and county shelter info: "
                   "PG&E outage center · empowerprogram.hhs.gov · acgov.org/ready")

with tab_zip:
    z = priority()
    tv = z[z["home_zip"] == "Tri-Valley"]
    c1, c2, c3 = st.columns(3)
    c1.metric("County electricity-dependent devices", f"{int(z['Power_Dependent_Devices_DME'].sum()):,}",
              "HHS emPOWER, public table")
    c2.metric("Tri-Valley devices", f"{int(tv['Power_Dependent_Devices_DME'].sum()):,}",
              f"{tv['Power_Dependent_Devices_DME'].sum() / z['Power_Dependent_Devices_DME'].sum():.1%} of county")
    c3.metric("Best Tri-Valley rank", f"#{int(tv.index.min()) + 1}", "of all county ZIPs")
    st.markdown("How many electricity-dependent Medicare beneficiaries live in each ZIP, ranked "
                "(HHS emPOWER public table, refreshed monthly; counts of 1-10 print as 11+). One "
                "Pleasanton ZIP, 94588, never appears in the table — an open-data quirk I documented "
                "instead of papering over.")
    with st.expander("⛑️ During a shutoff — where to charge", expanded=False):
        st.markdown(
            "There is **no public, machine-readable list of cooling centers** for Alameda County — "
            "the county's list is live-only and changes with each advisory.\n\n"
            "- **Call 2-1-1** (or 833-342-5211) for current charging/cooling locations\n"
            "- **County heat resources:** acgov.org/cda/planning/sustainability/heat-health-resources.htm\n"
            "- **PG&E PSPS page:** pge.com — shutoff timing + community-center notices\n\n"
            "This panel is deliberately a pointer, not a fabricated map: nothing here invents sites, hours, or "
            "capacities. What we *can* measure, honestly, is distance to the nearest always-named civic buildings.")
    with st.expander("🧰 Nearest library & fire station — top device ZIPs (not a gap map)", expanded=False):
        st.markdown("**Libraries** are day-time charge spots; **fire stations** run 24/7 but are **not** "
                    "official cooling sites. Distances are haversine from each ZIP's internal point to "
                    "the nearest named site in OpenStreetMap (community-maintained; verify before relying on it). "
                    "This part is **not AI** and is **not** a cooling-center gap map.")
        gap = pd.DataFrame(gap_map())
        gap["library"] = gap["library"].apply(lambda d: f"{d['name']} ({d['km']} km)")
        gap["fire_station"] = gap["fire_station"].apply(lambda d: f"{d['name']} ({d['km']} km)")
        gap = gap.rename(columns={"zip": "ZIP", "devices": "devices", "library": "nearest library",
                                  "fire_station": "nearest fire station"})
        st.dataframe(gap[["ZIP", "devices", "nearest library", "nearest fire station"]],
                     width="stretch", hide_index=True)
        st.caption("OpenStreetMap (ODbL) inside Alameda County's approximate extent; ZCTA 94604 has no "
                   "centroid in the Census 2023 Gazetteer and is absent. A real gap map needs a published "
                   "cooling-center dataset, which does not exist today.")
    st.bar_chart(z.head(15).set_index(z["Zip_Code"].astype(str).head(15))["Power_Dependent_Devices_DME"])
    st.dataframe(z[["Zip_Code", "Power_Dependent_Devices_DME", "share_pct", "cum_pct", "action", "home_zip"]].fillna(""),
                 width="stretch", hide_index=True, height=320)
    st.caption("Colors and shapes: this dashboard uses the Okabe-Ito colorblind-safe palette and every "
               "chart/badge carries a text label — nothing in meaning depends on color alone.")
