"""The static site in docs/ is built only from committed report files."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import build_site  # noqa: E402
from config import COUNTIES16  # noqa: E402


def _site():
    build_site.build()
    txt = (ROOT / "docs" / "data.js").read_text(encoding="utf-8")
    return json.loads(re.search(r"window\.SITE = (.*);\s*$", txt, re.S).group(1))


def test_headline_matches_readme():
    h = _site()["headline"]
    assert (h["model"]["caught"], h["model"]["events"], h["model"]["flagged"]) == (21, 50, 80)
    assert (h["warning"]["caught"], h["warning"]["flagged"]) == (9, 73)


def test_prospective_matches_report():
    p = _site()["prospective"]
    assert (p["four"]["caught"], p["four"]["events"], p["four"]["flags"]) == (22, 50, 87)
    assert (p["four"]["warn_caught"], p["four"]["warn_flags"]) == (13, 111)
    assert (p["sixteen"]["caught"], p["sixteen"]["events"], p["sixteen"]["flags"]) == (65, 177, 380)


def test_counties_and_labels():
    s = _site()
    packs = json.loads((ROOT / "report" / "county_packs.json").read_text(encoding="utf-8"))["counties"]
    assert [c["tag"] for c in s["counties"]] == list(COUNTIES16)
    assert sum(c["measured"] for c in s["counties"]) == 5
    for c in s["counties"]:
        assert c["label"] == packs[c["tag"]]["label"]
        assert c["zips"] and sum(1 for z in c["zips"] if z["library"]) == 5
        assert (ROOT / "docs" / "checklists" / f"{c['tag']}.html").exists()
    assert s["total_devices"] == 79852


def test_page_has_no_placeholders_and_no_probabilities():
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert "[[" not in html and 'src="data.js"' in html
    assert "probability" not in html.lower()


def test_big_days_match_prospective_counts():
    b = _site()["big_days"]
    assert len(b["events"]) == 50
    assert sum(e["model"] for e in b["events"]) == 22 and len(b["quiet"]["model"]) == 87 - 22
    assert sum(e["warning"] for e in b["events"]) == 13 and len(b["quiet"]["warning"]) == 111 - 13


def test_track_record_lists_every_saved_log():
    s = _site()
    logs = sorted((ROOT / "data" / "live_log").glob("????-??-??.json"))
    assert len(s["record"]) == len(logs)
    for d in s["record"]:
        assert (d["big"] is None) == (not d["scored"])
    for tag in COUNTIES16:
        assert (ROOT / "docs" / "zips" / f"{tag}_zip_priority.csv").exists()


def test_offline_cache_lists_every_checklist():
    sw = (ROOT / "docs" / "sw.js").read_text(encoding="utf-8")
    tags = re.search(r"TAGS = \[(.*?)\]", sw, re.S).group(1)
    assert re.findall(r'"(\w+)"', tags) == list(COUNTIES16)
