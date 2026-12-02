"""Hermetic tests for src/pull_where.py (no network) + the committed report/where outputs."""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import gap_map
import pull_where as pw
from config import COUNTIES16, PROC, REPORT

FEATS = [  # ZIP 94000 listed twice (straddle/dup): keep the highest row once
    dict(Zip_Code="94000", Medicare_Benes=10, Power_Dependent_Devices_DME=100),
    dict(Zip_Code="94000", Medicare_Benes=5, Power_Dependent_Devices_DME=40),
    dict(Zip_Code="94001", Medicare_Benes=10, Power_Dependent_Devices_DME=300),
    dict(Zip_Code="94002", Medicare_Benes=10, Power_Dependent_Devices_DME=600),
]
CENT = pd.DataFrame({"INTPTLAT": [37.0, 37.0, 38.0], "INTPTLONG": [-122.0, -122.1, -121.0]},
                    index=["94000", "94001", "94002"])
OVERPASS = {"elements": [
    dict(type="node", id=1, lat=37.01, lon=-122.0, tags=dict(amenity="library", name="Near Lib")),
    dict(type="node", id=2, lat=37.50, lon=-122.0, tags=dict(amenity="library", name="Far Lib")),
    dict(type="way", id=3, center=dict(lat=37.0, lon=-122.02), tags=dict(amenity="fire_station", name="Stn 1")),
    dict(type="node", id=4, lat=37.0, lon=-122.0, tags=dict(amenity="library")),          # unnamed: dropped
    dict(type="node", id=5, lat=37.0, lon=-122.0, tags=dict(amenity="cafe", name="Cafe")),  # wrong type
]}


def test_priority_math_and_straddle_rule():
    p = pw.priority_table(FEATS)
    assert list(p.Zip_Code) == ["94002", "94001", "94000"]          # ranked, dup collapsed
    assert list(p["rank"]) == [1, 2, 3]
    assert p.Power_Dependent_Devices_DME.sum() == 1000              # 100 kept, not 140
    assert list(p.share_pct) == [60.0, 30.0, 10.0]
    assert list(p.cum_pct) == [60.0, 90.0, 100.0]


def test_overpass_parse_and_nearest():
    sites = gap_map.parse_sites(OVERPASS)
    assert sorted(sites.name) == ["Far Lib", "Near Lib", "Stn 1"]
    rows = gap_map.gap_rows(["94000", "99999"], {"94000": 100}, CENT, sites)
    assert rows[0]["library"]["name"] == "Near Lib" and rows[0]["library"]["km"] == 1.1
    assert rows[0]["fire_station"]["name"] == "Stn 1"
    assert rows[1]["library"] is None                               # no centroid: blank, not guessed


def test_gap_table_and_bbox():
    prio = pw.priority_table(FEATS)
    seen = []
    g = pw.gap_table(prio, CENT, lambda bb: seen.append(bb) or gap_map.parse_sites(OVERPASS))
    assert len(g) == 3 and g.iloc[2]["library"] is not None
    lo_lat, lo_lon, hi_lat, hi_lon = map(float, seen[0].split(","))
    assert (lo_lat, hi_lat) == (36.7, 38.3) and (lo_lon, hi_lon) == (-122.4, -120.7)


def _county(tag, feats):
    return feats, [{pw.DEV: sum(f[pw.DEV] for f in feats)}]


def test_failed_sources_are_recorded_not_invented(tmp_path):
    def boom(*a):
        raise OSError("down")
    s = pw.process("kern", boom, CENT, boom, out=tmp_path)
    assert s["empower_total_devices"] is None and s["zip_count"] is None
    assert s["problems"] and not list(tmp_path.iterdir())
    s = pw.process("kern", lambda t, f: _county(t, FEATS), CENT, boom, out=tmp_path)
    assert s["zip_count"] == 3 and s["gap_rows"] == 0 and "Overpass" in s["problems"][0]
    assert (tmp_path / "kern_zip_priority.csv").exists() and not (tmp_path / "kern_gap.csv").exists()


def test_counties16_fips_match_repo_data():
    assert len(COUNTIES16) == 16
    for tag, c in COUNTIES16.items():
        assert json.loads((PROC / f"county_customers_{tag}.json").read_text())["fips"] == c["fips"]


def test_committed_where_outputs_cover_all_16():
    summ = json.loads((REPORT / "where" / "summary.json").read_text())
    assert set(summ) == set(COUNTIES16)
    for tag, s in summ.items():
        if s["zip_count"]:                                          # pulled: files must exist
            assert (REPORT / "where" / f"{tag}_zip_priority.csv").exists()
        else:
            assert s["problems"], f"{tag}: no data and no stated problem"
