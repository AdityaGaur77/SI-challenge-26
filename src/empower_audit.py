"""3.2 Who the device counts miss: an audit of emPOWER coverage vs the census.

  python src/empower_audit.py

Writes data/raw/acs_zcta_<year>.csv (cached pull; gitignored like all raw data) and
report/empower_audit.csv + report/empower_audit.json. Never invents an index or merges
weights: it prints what each public dataset says per ZIP and flags ZIPs whose
emPOWER counts look thin relative to census need. HHS follows up; the audit only
points.

Sources (both public):
  HHS emPOWER public REST service (ZIP layer, pulled Nov 2026; data/processed copy)
  U.S. Census Bureau, ACS 5-year estimates (2024, via Census Reporter's keyless API at
  api.censusreporter.org — the direct api.census.gov endpoint now requires a key, which
  this project does not have; Census Reporter republishes the same ACS estimates)

The emPOWER counts cover Medicare beneficiaries; children and non-Medicare adults are
invisible to them. The census denominators here are descriptive context, NOT the basis
of any risk score.
"""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import numpy as np

from config import PROC, RAW, REPORT, UA

AGE65 = ("B01001_020E", "B01001_021E", "B01001_022E", "B01001_023E", "B01001_024E",
         "B01001_025E", "B01001_044E", "B01001_045E", "B01001_046E", "B01001_047E",
         "B01001_048E", "B01001_049E")
DIS_65 = ("B18101_016E", "B18101_019E", "B18101_035E", "B18101_038E")     # 65+ with disability
DIS_ALL = DIS_65 + ("B18101_004E", "B18101_007E", "B18101_010E", "B18101_013E",
                    "B18101_023E", "B18101_026E", "B18101_029E", "B18101_032E")
NONINST_65 = ("B18101_015E", "B18101_018E", "B18101_034E", "B18101_037E")


def _release_of(raw: dict) -> str:
    return raw.get("release", {}).get("id", "unknown")      # e.g. acs2024_5yr


def parse_row(geo: str, tables: dict, geography: dict, release: str) -> dict:
    row = {"Zip_Code": geo[len("86000US"):],
           "NAME": geography.get(geo, {}).get("name", geo),
           "acs_release": release}
    for tname, tdata in tables.items():
        for col, val in tdata.get("estimate", {}).items():
            row[f"{tname}_{col[len(tname):]}E"] = val   # B01001001 → B01001_001E
    return row


def fetch_acs(year: int, zips: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """One cached pull of the ACS 5-year tables for the Alameda ZCTAs -> (df, skipped).

    Keyless Census Reporter API (verified 2026-11-11: serves ACS 2024 5-year at
    api.censusreporter.org; columns come back as e.g. B01001001 → normalized to the
    ACS `B01001_001E` style the audit expects; the raw ACS API requires a key).
    A ZCTA with no published estimate (e.g. 94604 in the 2024 5-yr) 400s its batch,
    so failing batches fall back to per-ZIP pulls and the missing ZIPs are skipped
    and REPORTED, never imputed. `year` is kept for the signature only — the service
    picks the latest release.
    """
    cache = RAW / "censusreporter_zcta_acs_latest.csv"
    skip_file = RAW / "acs_zcta_skipped.json"
    if cache.exists():
        skipped = json.loads(skip_file.read_text()) if skip_file.exists() else []
        return pd.read_csv(cache, dtype={"Zip_Code": str}), skipped
    RAW.mkdir(parents=True, exist_ok=True)
    geos = [f"86000US{z}" for z in zips]
    rows, skipped, release = [], [], None

    def pull(batch):
        url = (f"https://api.censusreporter.org/1.0/data/show/latest"
               f"?table_ids=B01001,B18101&geo_ids={','.join(batch)}")
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)

    for i in range(0, len(geos), 12):
        batch = geos[i:i + 12]
        try:
            raw = pull(batch)
            release = release or _release_of(raw)
            for geo, tables in raw["data"].items():
                rows.append(parse_row(geo, tables, raw.get("geography", {}), release))
        except Exception:                           # a single bad ZCTA 400s the batch
            for geo in batch:
                try:
                    raw = pull([geo])
                except Exception:
                    skipped.append(geo[len("86000US"):])
                    continue
                release = release or _release_of(raw)
                for g2, tables in raw["data"].items():
                    rows.append(parse_row(g2, tables, raw.get("geography", {}), release))
    df = pd.DataFrame(rows)
    df.to_csv(cache, index=False)
    if skipped:
        skip_file.write_text(json.dumps(skipped))
    elif skip_file.exists():
        skip_file.unlink()
    return df, skipped


def audit(empower: pd.DataFrame, acs: pd.DataFrame) -> pd.DataFrame:
    """Join on ZIP and compute descriptive context columns. Pure — no network."""
    a = acs.copy()
    a["pop_total"] = a["B01001_001E"]
    a["pop_65plus"] = a[list(AGE65)].sum(axis=1, min_count=1).astype(float)
    a["civnoninst_65plus"] = a[list(NONINST_65)].sum(axis=1, min_count=1).astype(float)
    a["with_dis_65plus"] = a[list(DIS_65)].sum(axis=1, min_count=1).astype(float)
    a["with_dis_anyage"] = a[list(DIS_ALL)].sum(axis=1, min_count=1).astype(float)
    a["civnoninst_total"] = a["B18101_001E"]
    e = empower.copy()
    e["Zip_Code"] = e["Zip_Code"].astype(str)
    m = e.merge(a[["Zip_Code", "NAME", "pop_total", "pop_65plus", "civnoninst_65plus",
                   "with_dis_65plus", "with_dis_anyage", "civnoninst_total"]], on="Zip_Code",
                how="left", suffixes=("", "_acs"))
    m["share_65plus"] = m["pop_65plus"] / m["pop_total"]
    m["medicare_share_of_65plus"] = m["Medicare_Benes"] / m["pop_65plus"]
    m["dis_rate_65plus"] = m["with_dis_65plus"] / m["civnoninst_65plus"]
    m["dis_rate_anyage"] = m["with_dis_anyage"] / m["civnoninst_total"]
    m["devices_per_1k_65plus"] = m["Power_Dependent_Devices_DME"] / m["pop_65plus"] * 1000
    m["devices_per_1k_total"] = m["Power_Dependent_Devices_DME"] / m["pop_total"] * 1000
    m["devices_per_1k_medicare"] = m["Power_Dependent_Devices_DME"] / m["Medicare_Benes"] * 1000
    m["o2_share_of_devices"] = m["O2_Services_Any_DME"] / m["Power_Dependent_Devices_DME"]
    m["o2_per_1k_medicare"] = m["O2_Services_Any_DME"] / m["Medicare_Benes"] * 1000
    return m


def flag(m: pd.DataFrame) -> dict:
    """Plain-language flags only — no weights, no index. Compares each ZIP to the
    county median and reports both tails."""
    med = m["devices_per_1k_medicare"].median()
    cov = m["medicare_share_of_65plus"].median()
    lo_dev = sorted(m.loc[m["devices_per_1k_medicare"] < 0.75 * med, "Zip_Code"])
    hi_dev = sorted(m.loc[m["devices_per_1k_medicare"] > 1.33 * med, "Zip_Code"])
    lo_cov = sorted(m.loc[m["medicare_share_of_65plus"] < 0.85 * cov, "Zip_Code"])
    county_devices = int(m["Power_Dependent_Devices_DME"].sum())
    county_o2 = int(m["O2_Services_Any_DME"].sum())
    top5 = list(m.nlargest(5, "Power_Dependent_Devices_DME")["Zip_Code"])
    top5_o2 = list(m.nlargest(5, "O2_Services_Any_DME")["Zip_Code"])
    return dict(zip_visible_devices=county_devices, zip_visible_o2=county_o2,
                zip_visible_o2_share=round(county_o2 / county_devices, 4),
                median_devices_per_1k_medicare=round(float(med), 2),
                median_medicare_share_of_65plus=round(float(cov), 4),
                low_density_zips=lo_dev, high_density_zips=hi_dev,
                low_medicare_coverage_zips=lo_cov,
                top5_devices=top5, top5_o2=top5_o2, top5_overlap=sorted(set(top5) & set(top5_o2)),
                note=("flags are relative to the county median, not weights; "
                      "an under-count flag means 'look here first', not 'adjust the count'; "
                      "medicare_share_of_65plus > 100% is expected (Medicare also covers the "
                      "disabled under 65), not an error"),
                convention=("county-wide headline = 9,447 devices / 1,808 O2 (HHS emPOWER county "
                            "file, Nov 2026). This audit reports the 48 ZIP-table rows = 9,194 / "
                            "1,756 (ZIP 94588 absent; small counts masked). The two layers never mix."))


def main():
    e = pd.read_csv(PROC / "empower_zip.csv")
    zips = sorted(e["Zip_Code"].astype(str).unique())
    try:
        acs, skipped = fetch_acs(2024, zips)
    except Exception as ex:
        raise RuntimeError(f"Census Reporter pull failed ({ex!r}) — audit not produced")
    release = str(acs["acs_release"].iloc[0]) if "acs_release" in acs.columns else "unknown"
    if skipped:
        print(f"ZCTAs with no ACS estimate (excluded, not imputed): {', '.join(skipped)}")

    m = audit(e, acs)
    m = m.sort_values("Power_Dependent_Devices_DME", ascending=False).reset_index(drop=True)
    out_cols = ["Zip_Code", "NAME", "Medicare_Benes", "Power_Dependent_Devices_DME",
                "O2_Services_Any_DME", "pop_total", "pop_65plus", "share_65plus",
                "medicare_share_of_65plus", "dis_rate_65plus", "dis_rate_anyage",
                "devices_per_1k_65plus", "devices_per_1k_total", "devices_per_1k_medicare",
                "o2_share_of_devices"]
    m[out_cols].to_csv(REPORT / "empower_audit.csv", index=False)
    summary = flag(m)
    summary["acs_release"] = release
    summary["acs_missing_zips"] = skipped      # no published estimate; not imputed
    summary["zips_audited"] = int(m["Zip_Code"].notna().sum())
    (REPORT / "empower_audit.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
