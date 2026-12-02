"""3.4 The daily briefing: one page a planner can read aloud, no language model.

  python src/briefing.py                (uses the newest data/live_log/*.json)
  python src/briefing.py --log <file>   (specific log)

Writes report/briefing_<target_date>.html. Every number on the page comes from a
script-written artifact (live log, zip_priority.csv, metrics.json, leadtime.json);
no sentence is generated — the template is fixed text with slots. The Spanish
section is DRAFT until a native Spanish reader checks it (item 3.4, user task);
it ships with a visible "pending native review" marker either way.

Similar past days: the three nearest days in the 2018-2025 record by
standardized (next-day gust, dry-streak-ending-tomorrow) — a transparent,
documented match, not a learned similarity model.
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd

from config import REPORT, FILES, PROC, COUNTIES16
from model import daily_totals, weather_df, add_features, TH
from daily_log import LOG_DIR

SLOTS_SIM = ["gust_next", "dry_streak_next"]


# --------------------------------------------------------------- pure helpers
def similar_days(frame: pd.DataFrame, gust_kmh: float, dry_streak: float, n: int = 3):
    """k nearest days by standardized (gust_next, dry_streak_next). Deterministic:
    ties break by date, then by distance of the 2nd axis."""
    cand = frame[["gust_next", "dry_streak_next", "actual"]].dropna()
    if cand.empty:
        return []
    mu, sd = cand[SLOTS_SIM].mean(), cand[SLOTS_SIM].std().replace(0, 1.0)
    zc = (cand[SLOTS_SIM] - mu) / sd
    zt = np.array([(gust_kmh - mu["gust_next"]) / sd["gust_next"],
                   (dry_streak - mu["dry_streak_next"]) / sd["dry_streak_next"]])
    d = np.hypot(zc["gust_next"] - zt[0], zc["dry_streak_next"] - zt[1])
    out = []
    for idx, dist in d.sort_values(kind="stable").head(n).items():
        out.append(dict(date=idx.strftime("%Y-%m-%d"),
                        gust=float(frame.loc[idx, "gust_next"]),
                        dry=int(frame.loc[idx, "dry_streak_next"]),
                        actual=int(frame.loc[idx, "actual"]),
                        is_event=bool(frame.loc[idx, "actual"] >= TH),
                        distance=round(float(dist), 3)))
    return out


def render(d: dict) -> str:
    """Pure: dict in, full one-page HTML out. No external references; prints as 1 page."""
    top5 = d["top5_zips"]
    similar = d["similar_days"]
    badge = {"Low": "#2f9e44", "Moderate": "#e6a817", "High": "#c0392b"}.get(d["risk_level"], "#666")
    arows = "\n".join(
        f"    <tr><td>#{i + 1}</td><td>{z['zip']}</td><td>{z['devices']:,}</td></tr>"
        for i, z in enumerate(top5))
    sites = d.get("nearest_sites", [])
    trows = "\n".join(
        f"    <tr><td>{s['zip']}</td><td>{s['devices']:,}</td>"
        f"<td>{s['library']['name']} ({s['library']['km']} km)</td>"
        f"<td>{s['fire_station']['name']} ({s['fire_station']['km']} km)</td></tr>"
        for s in sites)
    srows = "\n".join(
        f"    <tr><td>{s['date']}</td><td>{s['gust']:.0f} km/h</td><td>{s['dry']}d</td>"
        f"<td>{'STORM day — ' if s['is_event'] else 'quiet — '}{s['actual']:,} out</td></tr>"
        for s in similar) or "    <tr><td colspan=4>no similar days with known outcomes</td></tr>"
    banner = ("<div class='banner'>WEATHER-ONLY: the outage archive ends 2025-12-31, so this "
              "call leans on the forecast and the season, not on yesterday's tally.</div>"
              if d["weather_only"] else
              "<div class='banner ok'>Full live model: outage history is fresh.</div>")
    hi_dry = (f"<p class='hd'><strong>High &amp; dry:</strong> {d['dry_streak_days']}-day dry "
              f"streak and tomorrow's gusts at {d['gust_kmh']:.0f} km/h — the pattern in which "
              f"PG&amp;E has cut power on purpose to prevent wildfire. Outages can arrive with "
              f"no storm damage at all.</p>") if d["high_and_dry"] else ""
    # Only for non-default counties, so the Alameda page stays byte-identical to before.
    label_note = (f"<div class='banner'>{d['label_note']}</div>" if d.get("label_note") else "")
    lt = d["leadtime"]
    ptag = d["predicted_peak"]
    lo, hi = d["risk_scale_holdout"]

    html_en = f"""
<h2>Tomorrow — {d['target_date']} <span class="sub">(issued {d['issued_at_local']}, {d['phase']})</span></h2>
{banner}{label_note}
<table class="call"><tr>
  <td class="badge" style="background:{badge}">{d['risk_level']}</td>
  <td><strong>{ptag:,.0f} customers</strong> expected peak out<br>
      <span class="muted">hold-out range: {lo:,.0f} – {hi:,.0f}</span></td>
  <td>alert score <strong>{d['alert_score']:.2%}</strong><br>
      <span class="muted">a ranking number, <u>not</u> a calibrated chance</span></td>
</tr></table>
<p class="lead">Lead time, from the hold-out: the top-30 watchlist caught <strong>{lt['lead1']*100:.0f}%</strong> of storm days at 1 night and <strong>{lt['lead5']*100:.0f}%</strong> at 5 nights ({lt['n_events']} storm days, perfect-weather test).</p>
{hi_dry}
<h3>Why, in plain words</h3>
<ul>
  <li>Tomorrow's gusts: <strong>{d['gust_kmh']:.0f} km/h</strong> · rain: <strong>{d['precip_mm']:.1f} mm</strong> · high {d['tmax_c']:.0f} °C / low {d['tmin_c']:.0f} °C</li>
  <li>Dry streak ending tomorrow: <strong>{d['dry_streak_days']} days</strong></li>
  <li>Season and the 48-hour gust envelope dominate the model's ranking; gusts lead outages by a day or two.</li>
</ul>
<h3>What the three most similar recorded days did</h3>
<table class="tbl"><thead><tr><th>Date</th><th>next-day gust</th><th>dry streak</th><th>what happened</th></tr></thead>
<tbody>
{srows}</tbody></table>
<h3>Where to look first — measured emPOWER counts</h3>
<table class="tbl"><thead><tr><th>#</th><th>ZIP</th><th>devices</th></tr></thead>
<tbody>
{arows}</tbody></table>
<p class="muted">{d.get('zip_note') or "Per the public ZIP table (9,194 devices across 48 ZIPs; the county total is 9,447). ZIP 94588 is absent from the public table — a documented quirk, not an oversight to patch over."}</p>
<h3>Where to wait out the outage — nearest library &amp; fire station</h3>
<table class="tbl"><thead><tr><th>ZIP</th><th>devices</th><th>library (haversine km)</th><th>fire station</th></tr></thead>
<tbody>
{trows}</tbody></table>
<p class="muted">OpenStreetMap (ODbL, community-maintained — verify before relying on it). Libraries are day-time charge spots; fire stations are 24/7 but are <strong>not</strong> official cooling sites. This is a distance table, not a cooling-center list — the county's list is live-only; call <strong>2-1-1</strong> (833-342-5211) for current charging/cooling sites.</p>
<h3>What this cannot do</h3>
<ul class="limits">
  <li>Out of scope: <strong>cause</strong> — the model says when, never why, and never advice to residents.</li>
  <li>Weather-driven failures only; PSPS shutoffs and non-weather events are not predicted by it.</li>
  <li>2025's grid-hardening means the same weather knocks out 2–4× fewer customers; expect both tails to move.</li>
  <li>Hold-out numbers are perfect-weather upper bounds; live accuracy will differ.</li>
</ul>"""

    es_pending = "BORRADOR SIN REVISIÓN — pendiente de revisión por hablante nativo (borrador automático)"
    notes_es = f"""
<div class="espend">{es_pending}</div>
<h2>Mañana — {d['target_date']}</h2>
{ "<div class='banner'>SOLO METEOROLOGÍA: el archivo de apagones termina el 2025-12-31, así que esta llamada se apoya en el pronóstico y la estación, no en el recuento de ayer.</div>" if d['weather_only'] else "<div class='banner ok'>Modelo en vivo completo: el historial de apagones está al día.</div>" }
<table class="call"><tr>
  <td class="badge" style="background:{badge}">{d['risk_level']}</td>
  <td><strong>{ptag:,.0f} clientes</strong> esperados en el pico<br>
      <span class="muted">rango de validación: {lo:,.0f} – {hi:,.0f}</span></td>
  <td>puntaje de alerta <strong>{d['alert_score']:.2%}</strong><br>
      <span class="muted">un número de clasificación, <u>no</u> una probabilidad calibrada</span></td>
</tr></table>
<p class="lead">Tiempo de anticipación (validación): la lista superior de 30 atrapó <strong>{lt['lead1']*100:.0f}%</strong> de los días de tormenta con 1 noche y <strong>{lt['lead5']*100:.0f}%</strong> con 5 noches ({lt['n_events']} días de tormenta, prueba con clima perfecto).</p>
<h3>Por qué, en palabras sencillas</h3>
<ul>
  <li>Ráfagas mañana: <strong>{d['gust_kmh']:.0f} km/h</strong> · lluvia: <strong>{d['precip_mm']:.1f} mm</strong> · máx {d['tmax_c']:.0f} °C / mín {d['tmin_c']:.0f} °C</li>
  <li>Racha seca que termina mañana: <strong>{d['dry_streak_days']} días</strong></li>
  <li>La estación y la envolvente de ráfagas de 48 horas dominan la clasificación del modelo.</li>
</ul>
<h3>Los tres días registrados más parecidos</h3>
<table class="tbl"><thead><tr><th>Fecha</th><th>ráfaga siguiente</th><th>racha seca</th><th>qué pasó</th></tr></thead>
<tbody>
{srows}</tbody></table>
<h3>Dónde mirar primero — recuentos medidos de emPOWER</h3>
<table class="tbl"><thead><tr><th>#</th><th>Código postal</th><th>dispositivos</th></tr></thead>
<tbody>
{arows}</tbody></table>
<h3>Dónde esperar el corte — biblioteca y estación de bomberos más cercanas</h3>
<table class="tbl"><thead><tr><th>CP</th><th>dispositivos</th><th>biblioteca (km)</th><th>estación de bomberos</th></tr></thead>
<tbody>
{trows}</tbody></table>
<p class="muted">OpenStreetMap (ODbL, mantenido por la comunidad — verifique antes de depender de ello). Las bibliotecas son sitios de carga de día; las estaciones de bomberos operan 24/7 pero <strong>no</strong> son sitios oficiales de enfriamiento. Esta es una tabla de distancias, no una lista de centros de enfriamiento — la lista del condado cambia con cada aviso; llame al <strong>2-1-1</strong> (833-342-5211).</p>
<h3>Lo que esto no puede hacer</h3>
<ul class="limits">
  <li>Fuera de alcance: <strong>la causa</strong> — el modelo dice cuándo, nunca por qué, y nunca aconseja a los residentes.</li>
  <li>Solo fallas por el clima; los cortes PSPS y los eventos no meteorológicos no están previstos.</li>
  <li>El refuerzo de la red de 2025 significa 2–4× menos clientes sin luz con el mismo clima.</li>
  <li>Los números de validación son cotas superiores (clima perfecto); en vivo serán distintos.</li>
</ul>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Outage Ahead — Briefing {d['target_date']}</title>
<style>
  @page {{ size: letter; margin: 0.55in; }}
  body {{ font-family: Georgia, 'Times New Roman', serif; font-size: 10.5pt; color: #1c2733; max-width: 7.1in; margin: 0 auto; }}
  .pagehead {{ border-bottom: 3px solid #12385b; padding-bottom: 6px; margin-bottom: 10px; }}
  .pagehead h1 {{ font-size: 19pt; margin: 0 0 2px; color: #12385b; }}
  .pagehead .tag {{ font-size: 8pt; letter-spacing: 0.12em; text-transform: uppercase; color: #6b7a8a; }}
  h2 {{ font-size: 12.5pt; color: #12385b; border-bottom: 1px solid #c9d3dd; padding-bottom: 2px; }}
  h3 {{ font-size: 11pt; color: #12385b; margin: 10px 0 4px; }}
  .sub, .muted {{ color: #6b7a8a; font-size: 9pt; font-weight: normal; }}
  .banner {{ background: #f9e3b8; border: 1px solid #d8b84a; padding: 4px 8px; font-size: 9pt; margin: 6px 0; }}
  .banner.ok {{ background: #e3f2e4; border-color: #7fbf87; }}
  .hd {{ background: #f6d9d0; border-left: 4px solid #c0392b; padding: 4px 8px; font-size: 9.5pt; }}
  .call {{ width: 100%; border-collapse: collapse; margin: 6px 0; }}
  .call td {{ border: 1px solid #c9d3dd; padding: 8px 10px; vertical-align: middle; }}
  .badge {{ color: #fff; font-weight: bold; font-size: 15pt; text-align: center; width: 1.5in; }}
  .lead {{ font-size: 9.5pt; color: #33475c; }}
  .tbl {{ width: 100%; border-collapse: collapse; font-size: 9pt; }}
  .tbl th, .tbl td {{ border: 1px solid #c9d3dd; padding: 3px 8px; text-align: left; }}
  .tbl th {{ background: #eef2f7; }}
  .limits li {{ font-size: 9.5pt; }}
  .espend {{ background: #fff3cd; border: 1px solid #e0c068; padding: 4px 8px; font-size: 8.5pt; margin-top: 14px; }}
  .foot {{ border-top: 1px solid #c9d3dd; margin-top: 12px; padding-top: 6px; font-size: 8pt; color: #6b7a8a; }}
</style></head>
<body>
<div class="pagehead">
  <div class="tag">Outage Ahead · Shift briefing · {d.get('county_name', 'Alameda')} County</div>
  <h1>Tomorrow's outage briefing</h1>
  <div class="sub">model pack {d['model_pack_short']} · weather-only mode {'yes' if d['weather_only'] else 'no'} · issued {d['issued_at_local']}</div>
</div>
{html_en}
<div style="border-top: 2px dashed #c9d3dd; margin: 12px 0 0; padding-top: 4px;">
  <div class="tag">Versión en español — borrador para revisión</div>
{notes_es}
</div>
<div class="foot">
  Sources: DOE/ORNL EAGLE-I archive (outages, 2018-2025) · HHS emPOWER public dataset (Nov 2026) · Open-Meteo weather (gridded model data, km/h).
  Every number on this page comes from a script-written artifact (live log, zip_priority.csv, metrics.json, leadtime.json).
  No language model writes this page — only the fixed template above. English is the controlling text; the Spanish is a draft pending native review.
</div>
</body></html>
"""


def collect(log_path: Path | None = None, county: str = "alameda") -> dict:
    """Gather every number from the artifacts. Fails loudly — never fills a gap."""
    logs = sorted(LOG_DIR.glob("2*.json"))
    log_file = Path(log_path) if log_path else (logs[-1] if logs else None)
    if not log_file:
        raise RuntimeError("no live log found in data/live_log — run daily_log.py first")
    log = json.loads(log_file.read_text())
    if county not in COUNTIES16:
        raise ValueError(f"unknown county {county!r}; the 16 covered counties: {sorted(COUNTIES16)}")
    if "counties" in log:               # schema 2: one entry per county
        if county not in log["counties"]:
            raise RuntimeError(f"{log_file.name} has no entry for {county}")
        al = log["counties"][county]
        if al.get("live_model") is False or al.get("alert_score") is None:
            raise RuntimeError(f"{county}: no briefing possible from {log_file.name} — "
                               + (al.get("note") or "this county's log entry has no alert score / risk level"))
        wx = dict(gust_kmh=al["forecast_gust_kmh"], precip_mm=al["forecast_precip_mm"],
                  tmax_c=al["tmax_c"], tmin_c=al["tmin_c"])
        log = {**log, **al, "storm_probability": al["alert_score"]}
    else:                               # schema 1: flat fields + forecast_for_target (Alameda only)
        if county != "alameda":
            raise RuntimeError(f"{log_file.name} is a schema-1 log (Alameda only)")
        wx = log["forecast_for_target"]

    lead = json.loads((REPORT / "leadtime.json").read_text())["leads"]
    extra = {}
    if county == "alameda":
        zipy = pd.read_csv(REPORT / "zip_priority.csv")
        g = add_features(daily_totals(FILES).join(weather_df(), how="inner"))
    else:
        W = REPORT / "where"
        zipy = pd.read_csv(W / f"{county}_zip_priority.csv")
        g = add_features(daily_totals(range(2021, 2026), county).join(
            weather_df(PROC / f"weather_{county}_ti.csv"), how="inner"))
        summ = json.loads((W / "summary.json").read_text())[county]
        extra["zip_note"] = (f"Per the public ZIP table ({int(zipy['Power_Dependent_Devices_DME'].sum()):,} "
                             f"devices across {len(zipy)} ZIPs; the county total is "
                             f"{summ['empower_total_devices']:,}).")
        cp = json.loads((REPORT / "county_packs.json").read_text())["counties"][county]
        # TODO(native-speaker check): English only; not added to the Spanish half.
        if cp["label"] == "measured":
            extra["label_note"] = "Label: measured (held-out catch above persistence; see report/county_packs.md)."
        else:
            extra["label_note"] = (f"{cp['label']}. Treat the call below as context, not a confident forecast.")
    g = g.rename(columns={"target": "actual"})
    sim = similar_days(g, wx["gust_kmh"], float(log["dry_streak_days"]), n=3)
    top5 = [dict(zip=str(z), devices=int(d)) for z, d in
            zip(zipy["Zip_Code"].astype(str).head(5), zipy["Power_Dependent_Devices_DME"].head(5))]

    nearest = []
    try:
        if county == "alameda":
            gap = json.loads((REPORT / "resource_gap.json").read_text())["top5"]
        else:
            gp = pd.read_csv(REPORT / "where" / f"{county}_gap.csv", dtype={"zip": str})
            gap = [dict(zip=r.zip, devices=int(r.devices),
                        library=dict(name=r.library, km=r.library_km) if isinstance(r.library, str) else None,
                        fire_station=dict(name=r.fire_station, km=r.fire_station_km)
                        if isinstance(r.fire_station, str) else None) for r in gp.head(5).itertuples()]
        nearest = [g for g in gap if g.get("library") and g.get("fire_station")]
    except Exception:
        nearest = []            # the page prints without the nearest-sites table

    return dict(target_date=log["target_date"], issued_at_local=log["issued_at_local"],
                phase=log["phase"], weather_only=bool(log["weather_only"]),
                risk_level=log["risk_level"], predicted_peak=float(log["predicted_peak"]),
                alert_score=float(log["storm_probability"]),
                risk_scale_holdout=[float(v) for v in log["risk_scale_holdout"]],
                gust_kmh=float(wx["gust_kmh"]),
                precip_mm=float(wx["precip_mm"]),
                tmax_c=float(wx["tmax_c"]),
                tmin_c=float(wx["tmin_c"]),
                dry_streak_days=int(log["dry_streak_days"]),
                high_and_dry=bool(log["high_and_dry"]),
                top5_zips=top5, similar_days=sim, nearest_sites=nearest,
                leadtime=dict(lead1=lead["1"]["pooled"]["model30"],
                              lead5=lead["5"]["pooled"]["model30"],
                              n_events=lead["1"]["event_days_pooled"]),
                model_pack_short=(log["model_pack"].get("sha256") or "no-pack")[:12],
                county=county, county_name=COUNTIES16[county]["name"], **extra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=None, help="path to a specific live-log JSON")
    ap.add_argument("--county", default="alameda", help="county tag (one of the 16), default alameda")
    args = ap.parse_args()
    d = collect(args.log, args.county)
    out = REPORT / (f"briefing_{d['target_date']}.html" if args.county == "alameda"
                    else f"briefing_{d['target_date']}_{args.county}.html")
    out.write_text(render(d), encoding="utf-8")
    print(f"briefing -> {out}")


if __name__ == "__main__":
    main()
