"""Build the static website in docs/ (GitHub Pages: branch master, folder /docs).

  python src/build_site.py   -> docs/data.js + docs/checklists/<tag>.html

Every number the site shows comes from a committed file in report/ or data/live_log/.
The page (docs/index.html) is a fixed template; it only reads window.SITE from data.js.
"""
import csv
import json
import shutil
from datetime import date
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import CENTROIDS16, COUNTIES16, REPORT

ROOT = REPORT.parent
DOCS = ROOT / "docs"
LIVE = ROOT / "data" / "live_log"


def _csv(path):
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _j(path):
    return json.loads(path.read_text(encoding="utf-8"))


def headline():
    """Four-county fair test, k=10, both years pooled (report/fairtest.json)."""
    f = _j(REPORT / "fairtest.json")
    out = {}
    for m in ("model", "warning", "persistence"):
        e = c = fl = 0
        for year in f["per_county"].values():
            for v in year.values():
                x = v[m]["10"]
                e, c, fl = e + x["events"], c + x["caught"], fl + x["flagged"]
        out[m] = dict(events=e, caught=c, flagged=fl)
    return out


def prospective():
    p = _j(REPORT / "prospective.json")
    h, s = p["headline4"]["pooled"], p["sixteen"]["pooled"]
    return dict(four=dict(events=h["events"], caught=h["k10"]["caught"], flags=h["k10"]["flags"],
                          ci=h["k10"]["wilson"], warn_caught=h["warning"]["caught"],
                          warn_flags=h["warning"]["flags"]),
                sixteen=dict(events=s["events"], caught=s["k10"]["caught"], flags=s["k10"]["flags"],
                             ci=s["k10"]["wilson"]))


def counties():
    packs = _j(REPORT / "county_packs.json")["counties"]
    where = _j(REPORT / "where" / "summary.json")
    out = []
    for tag, meta in COUNTIES16.items():
        pk, w = packs[tag], where[tag]
        prio = _csv(REPORT / "where" / f"{tag}_zip_priority.csv")
        gap = {r["zip"].strip(): r for r in _csv(REPORT / "where" / f"{tag}_gap.csv")}
        zips = []
        for r in prio:
            z = r["Zip_Code"].strip()
            g = gap.get(z)
            zips.append(dict(zip=z, rank=int(r["rank"]), devices=int(float(r["Power_Dependent_Devices_DME"])),
                             share=float(r["share_pct"]),
                             library=g and g["library"], library_km=g and g["library_km"],
                             fire=g and g["fire_station"], fire_km=g and g["fire_station_km"]))
        out.append(dict(
            tag=tag, name=meta["name"], lat=CENTROIDS16[tag][0], lon=CENTROIDS16[tag][1],
            label=pk["label"], measured=pk["label"] == "measured", events=pk["events"],
            model30=pk["model30"]["caught"], persistence30=pk["persistence30"]["caught"],
            warning30=pk["warning30"]["caught"] if pk.get("warning30") else None,
            devices=w["empower_total_devices"], zip_count=w["zip_count"],
            top10_share=w["top10_share_pct"], data_date=w["data_date"], zips=zips))
    return out


def big_days():
    """The 50 four-county big days (report/bay_events.csv) and whether each was flagged by the
    fixed-in-advance k=10 line or by an NWS warning (report/prospective.json flag dates)."""
    p = _j(REPORT / "prospective.json")["headline4"]["per_county"]
    events, seen = [], set()
    for e in _csv(REPORT / "bay_events.csv"):
        y = p[e["county"]]["years"][e["date"][:4]]
        seen.add((e["county"], e["date"]))
        events.append(dict(date=e["date"], county=COUNTIES16[e["county"]]["name"], out=int(e["actual"]),
                           model=e["date"] in y["k10"]["flag_dates"],
                           warning=e["date"] in y["warning"]["flag_dates"]))
    quiet = {"model": [], "warning": []}  # flagged days with no big outage
    for tag, c in p.items():
        for y in c["years"].values():
            for kind, key in (("model", "k10"), ("warning", "warning")):
                quiet[kind] += [dict(date=d, county=COUNTIES16[tag]["name"])
                                for d in y[key]["flag_dates"] if (tag, d) not in seen]
    return dict(events=sorted(events, key=lambda e: e["date"]), quiet=quiet)


def checklist_lines():
    from checklist import CHECKS
    return [c.replace("&amp;", "&") for c in CHECKS]


def latest_log():
    logs = sorted(LIVE.glob("????-??-??.json"))
    for path in reversed(logs):
        d = _j(path)
        if d.get("schema") == "outage-ahead-live-log/2":
            cs = {t: dict(level=c.get("risk_level"), gust=c.get("forecast_gust_kmh"),
                          rain=c.get("forecast_precip_mm"), warning=bool(c.get("warning_flag")),
                          tmax=c.get("tmax_c"))
                  for t, c in d["counties"].items()}
            return dict(file=path.name, issued=d["issued_at_local"], target=d["target_date"], counties=cs)
    return None


def track_record(threshold=10000):
    """Every saved live forecast and, once scored, what Cal OES reported that day."""
    days = []
    for path in sorted(LIVE.glob("????-??-??.json")):
        d = _j(path)
        if d.get("schema") == "outage-ahead-live-log/2":
            flags = {t for t, c in d["counties"].items() if c.get("model_flag_ge_10k")}
            n = len(d["counties"])
        else:  # schema 1: Alameda only
            flags = {"alameda"} if (d.get("predicted_peak") or 0) >= threshold else set()
            n = 1
        sc = d.get("scored")
        big = ({t for t, v in sc["actual_peak_by_county"].items() if v >= threshold} if sc else None)
        days.append(dict(date=d["target_date"], counties=n,
                         flagged=sorted(COUNTIES16[t]["name"] for t in flags),
                         scored=sc is not None, past=d["target_date"] < date.today().isoformat(), scored_counties=len(sc["actual_peak_by_county"]) if sc else 0,
                         big=sorted(COUNTIES16[t]["name"] for t in big) if big is not None else None,
                         hits=len(flags & big) if big is not None else None))
    return days


def planner_csvs():
    out = DOCS / "zips"
    out.mkdir(exist_ok=True)
    for tag in COUNTIES16:
        shutil.copyfile(REPORT / "where" / f"{tag}_zip_priority.csv", out / f"{tag}_zip_priority.csv")


def final_pdf():
    """Copy the report to the site only once it is final (no [[placeholders]] left)."""
    from pypdf import PdfReader
    pdf = REPORT / "Outage_Ahead_submission.pdf"
    final = "[[" not in "".join(pg.extract_text() or "" for pg in PdfReader(pdf).pages)
    if final:
        shutil.copyfile(pdf, DOCS / pdf.name)
    elif (DOCS / pdf.name).exists():
        (DOCS / pdf.name).unlink()
    return final


def build():
    DOCS.mkdir(exist_ok=True)
    site = dict(headline=headline(), prospective=prospective(), counties=counties(),
                log=latest_log(), big_days=big_days(), checks=checklist_lines(),
                record=track_record(), pdf=final_pdf())
    site["total_devices"] = sum(c["devices"] for c in site["counties"])
    (DOCS / "data.js").write_text(
        "// generated by src/build_site.py - do not edit\nwindow.SITE = "
        + json.dumps(site, separators=(",", ":")) + ";\n", encoding="utf-8")
    ck = DOCS / "checklists"
    ck.mkdir(exist_ok=True)
    for tag in COUNTIES16:
        shutil.copyfile(REPORT / "checklists" / f"{tag}.html", ck / f"{tag}.html")
    planner_csvs()
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    return site


if __name__ == "__main__":
    s = build()
    h = s["headline"]
    print(f"docs/ built: {len(s['counties'])} counties, {s['total_devices']} devices, "
          f"model {h['model']['caught']}/{h['model']['events']}, log {s['log'] and s['log']['file']}")
