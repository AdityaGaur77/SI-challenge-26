# Data card — Outage Ahead

Every number below is reproducible via `python src/claims_check.py` →
`report/claims_evidence.txt`. Nothing on this page is hand-typed from memory.

## Sources (all public)

| Source | What it provides | Row counts / cadence | License / terms |
|---|---|---|---|
| **DOE/ORNL EAGLE-I** (`eagle-i.doe.gov`) | County-level 15-minute outage counts (customers out), by county | Alameda 242,470 fifteen-minute rows (2018–2025; per-year cadence in claims_evidence.txt); Contra Costa / Santa Clara / Sonoma pulled identically; the 47 PG&E counties re-filtered for 2021–2025 (16 qualified under the B2 rule, `report/b2_county_audit.json`); archive ends 2025-12-31 | Public research product; no restriction on use with attribution; see EAGLE-I citation (Scientific Data 11, 2024) |
| **HHS emPOWER** (`empowerprogram.hhs.gov`) | Medicare beneficiaries on power-dependent DME, by ZIP code | County file (Nov 2026): 281,922 beneficiaries / 9,447 devices / 1,808 home oxygen. ZIP table: 48 Alameda ZIPs, 272,791 beneficiaries / 9,194 devices / 1,756 home oxygen (two-layer convention — never mixed) | Public domain (HHS); masking intact — small counts print as "11+", never reverse-engineered |
| **Open-Meteo** (`open-meteo.com`; archive API = reanalysis model data, forecast and previous-runs APIs = its default model blend; not station readings and no specific NOAA model is requested) | Historical and 48-hour weather (km/h) | 2,922 days 2018–2025 per county (county MAX over 3 grid points); 48-hour live forecast | Weather data CC-BY 4.0; Open-Meteo API free for non-commercial use (attribution required) |
| **CPUC PSPS events** | Public Safety Power Shutoff event records (2018–2026) | 171 records; 35 de-energized PG&E events 2018–2025 | Public GOV/agency records |
| **Census Bureau ACS 5-year (2020–2024)** | Population, age 65+, disability, ZCTA | 48 of 49 ZCTAs; ZCTA 94604 has NO published estimate → excluded, never imputed | Public domain (US Gov) |
| **Cal OES Statewide Power Outages** (ArcGIS, ArcGIS Hub / `services.arcgis.com`) | Same-day county-level outage counts (only current values; ~15-minute updates); PG&E/SCE/SDG&E/SMUD public feeds | State-wide feed; 58 county polygons; county NAME field joinable; snapshot archived in `data/truth/` | Public; "no restrictions on public use" (data.ca.gov) |
| **IEM VTEC archive** (Iowa Environmental Mesonet, `mesonet.agron.iastate.edu`) | All NWS-issued watches/warnings/advisories with VTEC records (zones & county codes) | Only the MTR (Bay Area) office files are cached, 2021–2025 (`iem_mtr_*.csv`). No STO or HNX files are cached. The B7 warning baseline therefore exists for 5 of the 12 new counties (marin, monterey, sanfrancisco, sanmateo, santacruz); the other 7 say "not available — never faked" (`report/b7.md`). In `report/county_packs.md` the warning baseline exists for 9 of 16 counties (those 5 plus the four original counties); the other 7 print `n/a` | Public domain (US gov/data); attribution requested |
| **HHS emPOWER, 16 counties** (ArcGIS FeatureServer, ZIP layer 1 and county layer 2, filtered by county FIPS) | Electricity-dependent Medicare devices by ZIP for the 16 B2 counties | Data date 2026-11-09, pulled 2026-12-02 UTC; ZIP counts per county from 10 (Nevada) to 59 (Santa Clara); written to `report/where/summary.json` and `report/where/<county>_zip_priority.csv`. A ZIP that straddles counties is counted in full in every county emPOWER lists it under | Public domain (HHS); masking intact ("11+") |
| **OpenStreetMap via Overpass API** | Named libraries and fire stations near each county's top-5 device ZIPs (nearest-site tables, `report/where/<county>_gap.csv`) | One Overpass query per county over the top-5 ZIPs' bounding box plus 0.3 degrees | ODbL 1.0; attribution "© OpenStreetMap contributors"; the table is not an official cooling-center list |
| **Census 2023 ZCTA Gazetteer** (`data/raw/gaz_zcta.zip`) | ZIP (ZCTA) internal points for the distance tables | National file, cached | Public domain (US Gov) |
| **Open-Meteo Previous Runs** (forecast archive, `wxfc_*`) | The day-1 forecast as it was issued, for test rows and live packs | All 16 counties (Alameda untagged files plus `wxfc_<county>_*` for the other 15); archive starts Jan 2024, so training rows use observed weather | CC-BY 4.0; free for non-commercial use (attribution required) |

Full file inventory in `report/claims_evidence.txt`; scripts in `src/` pull
everything the first time they need it.

## EAGLE-I reporting era notes (read before comparing across years)

- **2018–2022**: `customers_out` is the outage column; Alameda first appears in 2018.
- **2023**: column renamed to `sum`; rows added. Counts are NOT directly
  comparable to the reporting-comparable era (2018–2022 vs 2024–2025 are
  consistent). 2023 is a transition file: it is excluded from the test side of the frozen
  headline, but it is still inside the 2024 and 2025 training windows (2021-23 and 2022-24).
  I did not test dropping it.

## Classification / masking promises

- emPOWER small-count masking ("11+") is preserved verbatim in every artifact
  (`empower_zip.csv`, `zip_priority.csv`, `empower_audit.csv`).
- No individual (Medicare beneficiary) appears in any artifact — ZIP and county
  aggregates only.
- No personal data is collected, stored, or transmitted by the app.

## Known data gaps (all documented in code, never patched over)

| Gap | Where it's handled |
|---|---|
| Missing EAGLE-I county-days (155 in 2018) | `daily_totals()` reindexes to the full calendar; a hole = honest NaN (never bridged) |
| emPOWER ZIP 94588 never appears | Documented as open-data quirk in PDF/claims |
| 2023 transition file | Not a test year; still inside the 2024 and 2025 training windows; reported as excluded in the extra-years experiment (2022 joined as supplementary evidence instead) |
| ZCTA 94604 (Oakland) no ACS estimate | Excluded from the census audit join; emPOWER row preserved |
| emPOWER county vs ZIP-table totals differ (9,447/9,194) | Two-layer convention: county-file figure for county claims, ZIP-file figure for ZIP-table claims — never mixed |
| Warning baseline missing for 7 of the 16 counties (no IEM file cached) | Printed as `n/a` in `report/county_packs.md`; never filled in |
| EAGLE-I public archive ends 2025-12-31 | Live mode runs weather-only and says so; replay is the honest evaluation |

## How the pipeline behaves on missing data

- Weather dead feed → NaN features, never 0; model still scores; stress battery covers it.
- Outage hole in training → row skipped from fitting, never interpolated.
- New county lacks weather/history → commands fail loudly with the file they wanted.

## Reuse

By license and terms: free to reuse for research and civic purposes with the
source attributions intact. The emPOWER masking rules must be preserved. Not
for sale; not medical/legal advice; not an emergency alert system.
