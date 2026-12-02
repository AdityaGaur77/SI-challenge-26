"""Central settings for Outage Ahead (Alameda County, CA)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, PROC, REPORT = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "report"

FIPS = "06001"                      # Alameda County, CA
YEARS = tuple(range(2014, 2026))    # per-year files that exist on the portal
ALAMEDA_COVERAGE = 2018             # PG&E first appears in EAGLE-I this year
FILES = tuple(range(ALAMEDA_COVERAGE, 2026))   # years with usable Alameda data
TEST_YEARS = (2024, 2025)           # rolling hold-out: train only on years < each test year
LAT, LON = 37.66, -121.87           # Pleasanton (the student's town)
WX_POINTS = ((37.66, -121.87, "Pleasanton"), (37.80, -122.27, "Oakland"),
             (37.55, -121.98, "Fremont"))    # county tripod: inland / coastal ridge / south bay

# Generalization battery: the same frozen pipeline re-run on three more Bay-Area counties
# (all PG&E-dominant, so 2018+ coverage is comparable). One 3-station tripod per county.
COUNTIES = {
    "alameda":     dict(fips="06001", pts=WX_POINTS),
    "contracosta": dict(fips="06013", pts=((37.99, -122.13, "Martinez"), (37.94, -122.35, "Richmond"),
                                           (37.93, -121.69, "Brentwood"))),
    "santaclara":  dict(fips="06085", pts=((37.44, -122.14, "Palo Alto"), (37.34, -121.89, "San Jose"),
                                           (37.13, -121.64, "Morgan Hill"))),
    "sonoma":      dict(fips="06097", pts=((38.52, -123.00, "Guerneville"), (38.44, -122.71, "Santa Rosa"),
                                           (38.29, -122.46, "Sonoma"))),
}
# The 16 counties that passed B2 (DECISIONS 2026-12-01). FIPS = b7_compare.FIPS, cross-checked in
# tests against data/processed/county_customers_<tag>.json. nws: NWS forecast office not recorded in repo.
_C16 = (("alameda", "Alameda", "06001"), ("contracosta", "Contra Costa", "06013"),
        ("kern", "Kern", "06029"), ("marin", "Marin", "06041"), ("monterey", "Monterey", "06053"),
        ("nevada", "Nevada", "06057"), ("placer", "Placer", "06061"), ("plumas", "Plumas", "06063"),
        ("sacramento", "Sacramento", "06067"), ("sanfrancisco", "San Francisco", "06075"),
        ("sanjoaquin", "San Joaquin", "06077"), ("sanmateo", "San Mateo", "06081"),
        ("santaclara", "Santa Clara", "06085"), ("santacruz", "Santa Cruz", "06087"),
        ("solano", "Solano", "06095"), ("sonoma", "Sonoma", "06097"))
COUNTIES16 = {t: dict(name=n, fips=f, nws=None) for t, n, f in _C16}
assert len(COUNTIES16) == 16
UA = "PresidentialAIChallenge-StudentProject/1.0 (contact: student team)"

# Tri-Valley highlight ZIPs (for narrative); full county list comes from emPOWER.
# Verified Nov 2026: the Tri-Valley ZIPs present in the 48-ZIP emPOWER table are
#   94550 Livermore · 94551 Livermore · 94566 Pleasanton · 94568 (Dublin/Tri-Valley) ·
#   94586 Sunol. 94541/94542 are HAYWARD ZIPs (mis-labeled as Tri-Valley before Nov 11).
#   94588 (Pleasanton) never appears in the public table — documented gap, not included.
HOME_ZIPS = ("94550", "94551", "94566", "94568", "94586")

# Eagle-I year file endpoint (county-level, 15-minute, public)
EAGLEI_URL = "https://eagle-i.doe.gov/api/aviary/download?file=eaglei_outages_{y}.csv"

# HHS emPOWER public REST service (ZIP / county layers)
EMPOWER_BASE = ("https://services2.arcgis.com/ZQ4jTQn6k7VPXEwO/ArcGIS/rest/services/"
                "HHS_emPOWER_REST_Service_Public/FeatureServer")
ZIP_FIELDS = "Zip_Code,Medicare_Benes,Power_Dependent_Devices_DME,O2_Services_Any_DME,Any_Healthcare_Srvc_Any_DME"

# Open-Meteo (aggregates NOAA data; no API key needed)
WX_URL = ("https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
          "&start_date={a}&end_date={b}&daily=temperature_2m_max,temperature_2m_min,"
          "precipitation_sum,wind_speed_10m_max,wind_gusts_10m_max"
          "&timezone=America%2FLos_Angeles")
FORECAST_URL = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
                "wind_speed_10m_max,wind_gusts_10m_max&forecast_days=2"
                "&timezone=America%2FLos_Angeles")
FORECAST_URL7 = ("https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
                 "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
                 "wind_speed_10m_max,wind_gusts_10m_max&forecast_days=8"
                 "&timezone=America%2FLos_Angeles")

# Validation target: a day counts as an "event" when peak outages exceed this.
# 10,000 ≈ 1% of Alameda County's ~1.1M EAGLE-I-covered customers — storm scale,
# far above the routine day-to-day incidents that made TH=1,000 meaningless.
EVENT_THRESHOLD = 10_000
