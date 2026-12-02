"""Tests for the daily log's NWS fallback parser and warning flag helpers. Hermetic — no network."""
import sys
import json
from pathlib import Path
from urllib.error import URLError
from datetime import date

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import daily_log as dl
from config import COUNTIES, COUNTIES16, PROC


def test_epoch_range_parses_iso_durations():
    s, e = dl._epoch_range("2026-11-13T06:00:00+00:00/PT1H")
    assert e - s == pd.Timedelta(hours=1)
    s, e = dl._epoch_range("2026-11-13T00:00:00+00:00/P1D")
    assert e - s == pd.Timedelta(days=1)
    s, e = dl._epoch_range("2026-11-13T06:00:00+00:00/PT2H")
    assert e - s == pd.Timedelta(hours=2)
    assert dl._epoch_range("junk")[0] is None


def test_grid_unit_conv_temperatures_and_units():
    assert dl._grid_unit_conv("maxTemperature", "wmoUnit:degC", 15.0) == pytest.approx(15.0)
    assert dl._grid_unit_conv("maxTemperature", "wmoUnit:degF", 32.0) == pytest.approx(0.0)
    assert dl._grid_unit_conv("windSpeed", "wmoUnit:km_h-1", 20.0) == pytest.approx(20.0)
    assert dl._grid_unit_conv("windSpeed", "wmoUnit:m_s-1", 10.0) == pytest.approx(36.0)
    assert dl._grid_unit_conv("quantitativePrecipitation", "wmoUnit:mm", 3.0) == pytest.approx(3.0)
    assert dl._grid_unit_conv("quantitativePrecipitation", "wmoUnit:in", 1.0) == pytest.approx(25.4)


def test_day_values_filters_to_local_day_window():
    ds = pd.Timestamp("2026-11-13", tz=dl.LO_TZ)
    de = ds + pd.Timedelta(days=1)
    vals = [
        {"validTime": "2026-11-13T15:00:00+00:00/PT1H", "value": 3.0},   # local 07:00, in window
        {"validTime": "2026-11-14T09:00:00+00:00/PT1H", "value": 9.0},   # local NEXT day, excluded
        {"validTime": "2026-11-12T09:00:00+00:00/PT1H", "value": 1.0},   # previous day, excluded
    ]
    out = dl._day_values(vals, "quantitativePrecipitation", "wmoUnit:mm", ds, de)
    assert out == [3.0]


def test_parse_iso_naive_becomes_utc_and_junk_is_none():
    ts = dl._parse_iso("2026-11-13 06:00")
    assert ts is not None and ts.tzinfo is not None
    assert dl._parse_iso("definitely not a date") is None
    assert dl._parse_iso(None) is None


def test_live_warning_flag_true_when_covering_alert(monkeypatch):
    def fake_fetch(url):
        return {"features": [
            {"properties": {"event": "Wind Advisory",
                            "onset": "2026-11-12T23:00:00+00:00",
                            "expires": "2026-11-14T06:00:00+00:00"}}]}
    monkeypatch.setattr(dl, "_fetch_json", fake_fetch)
    flag, detail = dl.live_warning_flag("alameda", __import__("datetime").date(2026, 11, 13))
    assert flag is True and len(detail["events"]) == 3      # same alert seen on each of Alameda's 3 zones


def test_live_warning_flag_false_when_alert_expires_before_target(monkeypatch):
    def fake_fetch(url):
        return {"features": [
            {"properties": {"event": "Red Flag Warning",
                            "onset": "2026-11-12T00:00:00+00:00",
                            "expires": "2026-11-12T18:00:00+00:00"}}]}
    monkeypatch.setattr(dl, "_fetch_json", fake_fetch)
    flag, detail = dl.live_warning_flag("sonoma", __import__("datetime").date(2026, 11, 13))
    assert flag is False and detail["events"] == []


def test_live_warning_flag_none_on_fetch_error(monkeypatch):
    def fake_fetch(url):
        raise URLError("boom")
    monkeypatch.setattr(dl, "_fetch_json", fake_fetch)
    flag, detail = dl.live_warning_flag("contracosta", __import__("datetime").date(2026, 11, 13))
    assert flag is None and "error" in detail


def test_live_warning_flag_ignores_non_wind_non_fire_products(monkeypatch):
    def fake_fetch(url):
        return {"features": [
            {"properties": {"event": "Dense Fog Advisory",
                            "onset": "2026-11-12T23:00:00+00:00",
                            "expires": "2026-11-14T06:00:00+00:00"}}]}
    monkeypatch.setattr(dl, "_fetch_json", fake_fetch)
    flag, detail = dl.live_warning_flag("santaclara", __import__("datetime").date(2026, 11, 13))
    assert flag is False


def test_fetch_truth_counts_parses_counties_and_stamp(monkeypatch):
    def fake_fetch(url):
        if "/query" in url:
            return {"features": [
                {"attributes": {"NAME": "ALAMEDA", "Number_Impacted_Customers": 30,
                                "Number_Incidents": 5}},
                {"attributes": {"NAME": "SANTA CLARA", "Number_Impacted_Customers": 242,
                                "Number_Incidents": 9}},
                {"attributes": {"NAME": "MARIN", "Number_Impacted_Customers": 9,
                                "Number_Incidents": 2}},
            ]}
        return {"editingInfo": {"lastEditDate": 1794554039124}}
    monkeypatch.setattr(dl, "_fetch_json", fake_fetch)
    snap = dl.fetch_truth_counts()
    assert snap["counties"]["alameda"] == {"customers": 30, "incidents": 5}
    assert snap["counties"]["santaclara"]["customers"] == 242
    assert snap["counties"]["marin"] == {"customers": 9, "incidents": 2}   # all 16 B2 counties are tracked
    assert set(dl.TRUTH_COUNTY_NAMES) == set(COUNTIES16) and dl.TRUTH_COUNTY_NAMES["sanfrancisco"] == "SAN FRANCISCO"
    assert snap["layer_last_edit_utc"] and snap["layer_last_edit_utc"].startswith("2026-")


def test_truth_peak_takes_max_over_day_and_missing_day_is_none(tmp_path, monkeypatch):
    monkeypatch.setattr(dl, "TRUTH_DIR", tmp_path)
    (tmp_path / "2026-11-13.json").write_text(json.dumps([
        {"counties": {"alameda": {"customers": 30, "incidents": 5}}},
        {"counties": {"alameda": {"customers": 9000, "incidents": 8}}},
    ]))
    peaks = dl.truth_peak("2026-11-13")
    assert peaks["alameda"] == 9000
    assert dl.truth_peak("1999-01-01") is None


def test_score_marks_storm_from_snapshot_max(tmp_path, monkeypatch):
    log_dir, truth_dir = tmp_path / "log", tmp_path / "truth"
    log_dir.mkdir()
    truth_dir.mkdir()
    monkeypatch.setattr(dl, "LOG_DIR", log_dir)
    monkeypatch.setattr(dl, "TRUTH_DIR", truth_dir)
    (truth_dir / "2026-11-12.json").write_text(json.dumps([
        {"counties": {"alameda": {"customers": 12500, "incidents": 40}}}]))
    (log_dir / "2026-11-12.json").write_text(json.dumps({
        "target_date": "2026-11-12",
        "counties": {"alameda": {"predicted_peak": 800, "alert_score": 0.1}}}))
    dl.score()
    doc = json.loads((log_dir / "2026-11-12.json").read_text())
    assert doc["scored"]["storm_alameda"] is True
    assert doc["scored"]["actual_peak_alameda"] == 12500


def test_score_leaves_pending_when_no_snapshot(tmp_path, monkeypatch):
    log_dir, truth_dir = tmp_path / "log", tmp_path / "truth"
    log_dir.mkdir()
    truth_dir.mkdir()
    monkeypatch.setattr(dl, "LOG_DIR", log_dir)
    monkeypatch.setattr(dl, "TRUTH_DIR", truth_dir)
    (log_dir / "2026-11-11.json").write_text(json.dumps({
        "target_date": "2026-11-11", "counties": {}, "scored": None}))
    dl.score()
    doc = json.loads((log_dir / "2026-11-11.json").read_text())
    assert doc["scored"] is None


def test_warn_zones_cover_all_16_and_keep_the_original_four():
    assert set(dl.WARN_ZONES) == set(COUNTIES16)
    assert dl.WARN_ZONES["alameda"] == ("CAZ508", "CAZ510", "CAZ515")      # unchanged
    assert dl.WARN_ZONES["marin"] == ("CAZ502", "CAZ505", "CAZ506")


def _fake_forecast(pts):
    days = [pd.Timestamp(date.today()), pd.Timestamp(date.today()) + pd.Timedelta(days=1)]
    return pd.DataFrame({"wind": 12.0, "gust": 30.0, "precip": 0.0, "tmax": 20.0, "tmin": 10.0},
                        index=days), "fake forecast (test)"


def test_issue_logs_all_16_counties_additively(tmp_path, monkeypatch):
    if not (PROC / "weather_marin_ti.csv").exists():
        pytest.skip("local processed data not present")
    monkeypatch.setattr(dl, "LOG_DIR", tmp_path)
    monkeypatch.setattr(dl, "_forecast_frame", _fake_forecast)
    monkeypatch.setattr(dl, "_point_max", lambda urls: (_ for _ in ()).throw(RuntimeError("no network")))
    monkeypatch.setattr(dl, "live_warning_flag", lambda tag, target: (False, {"events": []}))
    assert dl.issue("manual") == 0
    doc = json.loads(next(tmp_path.glob("2*.json")).read_text())
    assert doc["schema"] == "outage-ahead-live-log/2"
    assert set(doc["counties"]) == set(COUNTIES16)
    assert list(doc["counties"])[:4] == list(COUNTIES)                    # original four first, same entries
    for tag in COUNTIES:
        assert {"predicted_peak", "model_flag_ge_10k", "warning_flag", "model_pack", "alert_score",
                "risk_level"} <= set(doc["counties"][tag])
    assert doc["counties"]["alameda"]["model_pack"]["path"] == "src/model.pkl"
    for tag in set(COUNTIES16) - set(COUNTIES):
        e = doc["counties"][tag]
        if (dl.PACKS / f"{tag}_live.pkl").exists():
            assert e["model_pack"]["path"] == f"src/packs/{tag}_live.pkl" and e["alert_score"] is not None
        else:
            assert e["live_model"] is False and "not available" in e["note"] and "predicted_peak" not in e
