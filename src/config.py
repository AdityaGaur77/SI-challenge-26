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

# Open-Meteo (gridded model data: archive = reanalysis, forecast = its default model blend; no API key needed)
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

# County internal points (Census 2023 Gazetteer INTPTLAT/INTPTLONG) for the 16 B2 counties. Used for
# the overview map and for the live weather tripod: the same "internal point, +/-0.35 deg NE/SW"
# rule as b7_weather.gazetteer_points / county_packs (so live uses the point the packs trained on).
CENTROIDS16 = {
    "alameda": (37.647139, -121.912488), "contracosta": (37.919479, -121.951543),
    "kern": (35.346629, -118.729506), "marin": (38.051367, -122.746396),
    "monterey": (36.240104, -121.315578), "nevada": (39.297508, -120.771343),
    "placer": (39.062032, -120.722718), "plumas": (39.992295, -120.824371),
    "sacramento": (38.450136, -121.344329), "sanfrancisco": (37.727239, -123.032229),
    "sanjoaquin": (37.934982, -121.272244), "sanmateo": (37.414672, -122.371546),
    "santaclara": (37.221614, -121.68954), "santacruz": (37.012347, -122.007789),
    "solano": (38.267226, -121.939594), "sonoma": (38.525182, -122.92611),
}


def ti_points(tag):
    """The three weather points (lat, lon, name) the county packs were built on."""
    lat, lon = CENTROIDS16[tag]
    return ((lat, lon, "internal point"), (lat + 0.35, lon + 0.35, "NE +0.35"),
            (lat - 0.35, lon - 0.35, "SW -0.35"))


def wilson95(k, n, z=1.96):
    """95% Wilson score interval for k of n (the PDF's headline ranges; events cluster, so treat as rough)."""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / d
    return c - h, c + h
