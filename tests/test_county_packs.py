"""Tests for src/county_packs.py. Hermetic and fast: synthetic data + the committed report."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import county_packs as cp

ALL16 = {"alameda", "contracosta", "kern", "marin", "monterey", "nevada", "placer", "plumas",
         "sacramento", "sanfrancisco", "sanjoaquin", "sanmateo", "santaclara", "santacruz",
         "solano", "sonoma"}


def test_label_rule_edges():
    assert cp.label_for(10, 10, 20) == cp.BASELINE_LABEL      # equal to persistence
    assert cp.label_for(9, 10, 20) == cp.BASELINE_LABEL       # below
    assert cp.label_for(7, 1, 7) == cp.BASELINE_LABEL         # 7 events
    assert cp.label_for(8, 1, 8) == cp.MEASURED_LABEL         # 8 events, above persistence
    assert cp.label_for(11, 10, 20) == cp.MEASURED_LABEL


def _synthetic_h(n=300):
    rng = np.random.default_rng(0)
    h = pd.DataFrame(rng.normal(size=(n, len(cp.FEATS))), columns=cp.FEATS)
    h["target"] = np.where(h["gust_next"] > 1.2, 15000.0, 300.0)
    return h


def test_live_pack_round_trip(tmp_path):
    h = _synthetic_h()
    m = cp.fit_heads(h)
    p = tmp_path / "x_live.pkl"
    cp._atomic_pickle(dict(reg=m["reg"], clf=m["clf"], feats=cp.FEATS), p)
    assert not list(tmp_path.glob("*.tmp"))
    pk = cp.load_pack(p)
    assert np.allclose(pk["reg"].predict(h[cp.FEATS]), m["reg"].predict(h[cp.FEATS]))


def scored(tag):
    return report()["counties"][tag]["events"] is not None


def test_replay_pack_files_load():
    for tag in filter(scored, ALL16):
        for y in (2024, 2025):
            pk = cp.load_pack(ROOT / "src" / "packs" / f"{tag}_{y}.pkl")
            n = len(pk["dates"])
            assert n > 200 and all(len(pk[k]) == n for k in ("actual", "predicted", "probability", "baseline"))
        assert "reg" in cp.load_pack(ROOT / "src" / "packs" / f"{tag}_live.pkl")


def report():
    return json.loads((ROOT / "report" / "county_packs.json").read_text())


def test_report_has_all_16():
    assert set(report()["counties"]) == ALL16
    assert (ROOT / "report" / "county_packs.md").exists()


@pytest.mark.parametrize("tag", sorted(ALL16))
def test_numbers_consistent(tag):
    r = report()["counties"][tag]
    if not scored(tag):                       # forecast could not be fetched: never scored on observed weather
        assert r["label"] == cp.BASELINE_LABEL and r["reason"] == "no as-issued forecast to score"
        assert not (ROOT / "src" / "packs" / f"{tag}_2024.pkl").exists()
        return
    assert r["weather_basis"] == "as-issued previous-day-1 forecast"
    assert "caveat" in r
    ev = r["events"]
    assert ev == sum(r["events_by_year"].values()) > 0
    for k in (10, 30):
        for m in ("model", "persistence", "warning"):
            x = r[f"{m}{k}"]
            if x is None:
                assert m == "warning"
                continue
            assert 0 <= x["caught"] <= ev
            assert x["catch"] == round(x["caught"] / ev, 4)
        lo, hi = r[f"model{k}"]["ci"]
        assert lo <= r[f"model{k}"]["catch"] <= hi
    assert r["model30"]["caught"] >= r["model10"]["caught"]
    assert r["label"] == cp.label_for(r["model30"]["caught"], r["persistence30"]["caught"], ev)


def test_crosscheck_reproduces_b7():
    assert report()["crosscheck"]["matches_b7"] is True
