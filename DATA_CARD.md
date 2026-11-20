# Data card — Outage Ahead

Every number below is reproducible via `python src/claims_check.py` →
`report/claims_evidence.txt`. Nothing on this page is hand-typed from memory.

## Sources (all public)

| Source | What it provides | Row counts / cadence | License / terms |
|---|---|---|---|
| **DOE/ORNL EAGLE-I** (`eagle-i.doe.gov`) | County-level 15-minute outage counts (customers out), by county | Alameda 242,470 fifteen-minute rows (2018–2025; per-year cadence in claims_evidence.txt); Contra Costa / Santa Clara / Sonoma pulled identically; archive ends 2025-12-31 | Public research product; no restriction on use with attribution; see EAGLE-I citation (Scientific Data 11, 2024) |
| **HHS emPOWER** (`empowerprogram.hhs.gov`) | Medicare beneficiaries on power-dependent DME, by ZIP code | County file (Nov 2026): 281,922 beneficiaries / 9,447 devices / 1,808 home oxygen. ZIP table: 48 Alameda ZIPs, 272,791 beneficiaries / 9,194 devices / 1,756 home oxygen (two-layer convention — never mixed) | Public domain (HHS); masking intact — small counts print as "11+", never reverse-engineered |
| **NOAA / Open-Meteo** (`open-meteo.com`) | Historical and 48-hour weather (km/h) | 2,922 days 2018–2025 per county (county MAX over 3 stations); 48-hour live forecast | Weather data CC-BY 4.0; Open-Meteo API free for non-commercial use (attribution required) |
| **CPUC PSPS events** | Public Safety Power Shutoff event records (2018–2026) | 171 records; 35 de-energized PG&E events 2018–2025 | Public GOV/agency records |
| **Census Bureau ACS 5-year (2020–2024)** | Population, age 65+, disability, ZCTA | 48 of 49 ZCTAs; ZCTA 94604 has NO published estimate → excluded, never imputed | Public domain (US Gov) |
| **Cal OES Statewide Power Outages** (ArcGIS, ArcGIS Hub / `services.arcgis.com`) | Same-day county-level outage counts (only current values; ~15-minute updates); PG&E/SCE/SDG&E/SMUD public feeds | State-wide feed; 58 county polygons; county NAME field joinable; snapshot archived in `data/truth/` | Public; "no restrictions on public use" (data.ca.gov) |
| **IEM VTEC archive** (Iowa Environmental Mesonet, `mesonet.agron.iastate.edu`) | All NWS-issued watches/warnings/advisories with VTEC records (zones & county codes) | MTR office files cached 2021–2025 (`iem_mtr_*.csv`); STO/HNX offices used for the B7 test (see `report/b7.json`) | Public domain (US gov/data); attribution requested |

Full file inventory in `report/claims_evidence.txt`; scripts in `src/` pull
everything the first time they need it.

## EAGLE-I reporting era notes (read before comparing across years)

- **2018–2022**: `customers_out` is the outage column; Alameda first appears in 2018.
- **2023**: column renamed to `sum`; rows added. Counts are NOT directly
  comparable to the reporting-comparable era (2018–2022 vs 2024–2025 are
  consistent; 2023 is a transition file and is excluded from the frozen
  headline).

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
| 2023 transition file | Excluded from the frozen headline; reported as excluded in the extra-years experiment (2022 joined as supplementary evidence instead) |
| ZCTA 94604 (Oakland) no ACS estimate | Excluded from the census audit join; emPOWER row preserved |
| emPOWER county vs ZIP-table totals differ (9,447/9,194) | Two-layer convention: county-file figure for county claims, ZIP-file figure for ZIP-table claims — never mixed |
| EAGLE-I public archive ends 2025-12-31 | Live mode runs weather-only and says so; replay is the honest evaluation |

## How the pipeline behaves on missing data

- Weather dead feed → NaN features, never 0; model still scores; stress battery covers it.
- Outage hole in training → row skipped from fitting, never interpolated.
- New county lacks weather/history → commands fail loudly with the file they wanted.

## Reuse

By license and terms: free to reuse for research and civic purposes with the
source attributions intact. The emPOWER masking rules must be preserved. Not
for sale; not medical/legal advice; not an emergency alert system.
