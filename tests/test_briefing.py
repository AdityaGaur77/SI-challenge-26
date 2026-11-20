"""Tests for the 3.4 daily briefing. Hermetic: synthetic data, no network."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import briefing as br


def sim_frame():
    idx = pd.date_range("2024-01-01", periods=6)
    return pd.DataFrame({
        "gust_next": [10.0, 100.0, 40.0, np.nan, 41.0, 12.0],
        "dry_streak_next": [1.0, 0.0, 9.0, 9.0, 3.0, 15.0],
        "actual": [100.0, 25_000.0, 12_000.0, 99.0, 300.0, 150.0],
    }, index=idx)


def test_similar_days_picks_nearest_and_is_deterministic():
    got = br.similar_days(sim_frame(), gust_kmh=42.0, dry_streak=10.0, n=2)
    assert [s["date"] for s in got] == ["2024-01-03", "2024-01-05"]  # nearest two
    assert got[0]["actual"] == 12_000.0 and got[0]["is_event"] is True
    assert got[1]["is_event"] is False
    assert got == br.similar_days(sim_frame(), gust_kmh=42.0, dry_streak=10.0, n=2)
    assert all(s["distance"] >= 0 for s in got)


def test_similar_days_skips_rows_with_missing_values():
    got = br.similar_days(sim_frame(), gust_kmh=40.0, dry_streak=9.0, n=5)
    assert "2024-01-04" not in [s["date"] for s in got]    # NaN gust -> not ranked


def data_dict():
    return dict(target_date="2026-11-12", issued_at_local="2026-11-11T00:14:57",
                phase="manual", weather_only=True, risk_level="Moderate",
                predicted_peak=1215.0, alert_score=0.0012,
                risk_scale_holdout=[764.4, 2125.0],
                gust_kmh=38.9, precip_mm=0.0, tmax_c=22.6, tmin_c=13.1,
                dry_streak_days=9, high_and_dry=False,
                top5_zips=[dict(zip="94587", devices=473), dict(zip="94544", devices=456),
                           dict(zip="94541", devices=424), dict(zip="94501", devices=404),
                           dict(zip="94577", devices=403)],
                similar_days=[dict(date="2024-02-04", gust=106.0, dry=30, actual=28382,
                                   is_event=True, distance=0.41)],
                leadtime=dict(lead1=0.364, lead5=0.364, n_events=11),
                model_pack_short="5c2f59384350")


def test_render_fills_every_slot_in_both_languages():
    html = br.render(data_dict())
    for needle in ("Tomorrow — 2026-11-12", "Mañana — 2026-11-12", "1,215",
                   "764 – 2,125", "0.12%", "Moderate", "39 km/h", "94587",
                   "473", "2024-02-04", "28,382", "28,382 out",
                   "WEATHER-ONLY", "SOLO METEOROLOGÍA",
                   "BORRADOR SIN REVISIÓN", "a calibrated chance",
                   "No language model writes this page"):
        assert needle in html, f"missing: {needle}"
    assert "None" not in html


def test_render_marks_spanish_pending_native_review():
    html = br.render(data_dict())
    assert "SIN REVISIÓN" in html
    assert "borrador" in html.lower()
