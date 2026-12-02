"""Hosted-demo smoke test: `src/app.py` with `data/processed` and `data/raw` pointed at an empty
temp folder, i.e. exactly what Streamlit Community Cloud gets (data/ is gitignored).

The app must start in demo mode, show the "full data not included in the hosted demo" note, and
render all four tabs for all 16 counties with no exception.
"""
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import config   # noqa: E402
import model    # noqa: E402  (app.py imports it at start-up; it binds PROC/RAW at import time)

TAB_HEADERS = ("Overview — all 16 counties", "Replay the hold-out years",
               "Live 48-hour demo", "Who needs help first")
TAB_LABELS = ("Overview", "Replay the hold-out years", "Live 48-hour demo", "Who needs help first")
NOTE = "full data not included in the hosted demo"


@pytest.fixture()
def empty_data(monkeypatch, tmp_path):
    """Every data/ path constant points at an empty folder, as on the hosted demo."""
    proc, raw = tmp_path / "processed", tmp_path / "raw"
    proc.mkdir()
    raw.mkdir()
    for mod in (config, model):
        monkeypatch.setattr(mod, "PROC", proc, raising=False)
        monkeypatch.setattr(mod, "RAW", raw, raising=False)
    return proc


def _run():
    at = AppTest.from_file(str(ROOT / "src" / "app.py"), default_timeout=180)
    at.run()
    return at


def _no_errors(at, where):
    assert not at.exception, (where, [e.value for e in at.exception])
    assert not at.error, (where, [e.value for e in at.error])


def _check_tabs(at, where):
    """All four tabs were selected and rendered their own body for this county."""
    tabs = {t.label: t for t in at.tabs}
    assert set(tabs) == set(TAB_LABELS), (where, sorted(tabs))
    for label in TAB_LABELS:
        tab = tabs[label]
        assert tab.children, (where, label, "tab body rendered nothing")
        assert not tab.exception, (where, label, [e.value for e in tab.exception])
        assert not tab.error, (where, label, [e.value for e in tab.error])
    over, replay, live, zip_tab = (tabs[label] for label in TAB_LABELS)
    assert [h.value for h in over.header] == [TAB_HEADERS[0]]
    assert len(over.dataframe[0].value) == 16                                 # 16-county table
    assert len(replay.metric) >= 4                                            # replay metrics
    assert any(NOTE in i.value for i in live.info)                            # live tab note
    assert any("share_pct" in list(df.value.columns) for df in zip_tab.dataframe)   # ZIP table


def test_missing_data_starts_in_demo_mode_with_the_note(empty_data):
    at = _run()
    _no_errors(at, "start")
    demo = at.sidebar.checkbox[0]
    assert demo.label == "Demo mode (no internet)"
    assert demo.value is True, "demo mode must default on when data/processed is missing"
    assert any(NOTE in i.value for i in at.info), [i.value for i in at.info]


def test_all_four_tabs_render_without_processed_data(empty_data):
    at = _run()
    _check_tabs(at, "no data")


def test_every_tab_for_every_county(empty_data):
    at = _run()
    for tag, cfg in config.COUNTIES16.items():
        at.selectbox(key="county").select(cfg["name"])
        at.run()
        _no_errors(at, tag)
        assert any(s.value == f"{cfg['name']} County" for s in at.subheader), tag   # overview card
        _check_tabs(at, tag)
