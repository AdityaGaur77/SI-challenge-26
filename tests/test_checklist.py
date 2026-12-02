"""Tests for the one-page family checklist (src/checklist.py). Hermetic: reads committed artifacts."""
import csv
import html as _html
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
import checklist as ck

PACKS = json.loads((ROOT / "report" / "county_packs.json").read_text(encoding="utf-8"))["counties"]

PHONE_RE = re.compile(r"\b(?:\d{3}-\d{3}-\d{4}|2-1-1)\b")
URL_RE = re.compile(r"https?://[^\s\"'<>)]+|\b[\w-]+\.(?:com|org|gov|edu|net)\b")
LABEL_RE = re.compile(r'<p class="label">(.*?)</p>', re.S)


def test_every_county_renders_a_full_page():
    for tag, meta in ck.COUNTIES16.items():
        page = ck.render(tag)
        assert page.startswith("<!DOCTYPE html>")
        assert f"{meta['name']} County — power outage checklist for home medical devices" in page
        assert "Where help may be nearest" in page
        assert "Before an outage" in page
        assert ck.FOOTER in page
        assert page.count("<tr>") >= 5                      # top-5 ZIP rows


def test_label_is_printed_word_for_word_from_county_packs():
    for tag in ck.COUNTIES16:
        want = PACKS[tag]["label"]
        got = LABEL_RE.search(ck.render(tag)).group(1)
        assert _html.unescape(got) == want, tag


def test_baseline_counties_get_the_extra_sentence_and_measured_ones_do_not():
    for tag in ck.COUNTIES16:
        page = ck.render(tag)
        label = PACKS[tag]["label"]
        assert ck.DISCLAIMER in page
        if label.startswith("baseline level"):
            assert ck.BASELINE_NOTE in page, tag
        else:
            assert ck.BASELINE_NOTE not in page, tag


def test_every_phone_and_url_on_the_page_is_sourced_in_the_repo():
    sources = "".join((SRC / name).read_text(encoding="utf-8")
                      for name in ("app.py", "briefing.py")) \
        + (ROOT / "README.md").read_text(encoding="utf-8")
    unexpected = set()
    for tag in ck.COUNTIES16:
        page = ck.render(tag)
        for token in PHONE_RE.findall(page) + URL_RE.findall(page):
            if token not in sources:
                unexpected.add(token)
    assert not unexpected, f"not found in app.py/briefing.py/README.md: {sorted(unexpected)}"


def test_top_five_zips_come_from_the_where_tables():
    for tag in ck.COUNTIES16:
        with (ck.WHERE / f"{tag}_gap.csv").open(newline="", encoding="utf-8") as fh:
            want = [r["zip"] for r in list(csv.DictReader(fh))[:5]]
        with (ck.WHERE / f"{tag}_zip_priority.csv").open(newline="", encoding="utf-8") as fh:
            devs = {r["Zip_Code"]: r["Power_Dependent_Devices_DME"] for r in csv.DictReader(fh)}
        rows = ck.top_sites(tag, 5)
        assert [r["zip"] for r in rows] == want, tag
        assert [r["devices"] for r in rows] == [devs[z] for z in want], tag


def test_output_has_no_unrendered_placeholders():
    for tag in ck.COUNTIES16:
        page = ck.render(tag)
        assert "[[" not in page and "]]" not in page
        assert "None" not in page
        body = page.split("</style>", 1)[1]          # CSS braces are not placeholders
        assert "{" not in body and "}" not in body


def test_unknown_county_fails_loudly():
    with pytest.raises(ValueError):
        ck.render("napa")
