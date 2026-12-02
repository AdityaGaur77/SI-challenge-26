"""Streamlit AppTest: every one of the 16 counties renders in demo mode with the label from county_packs.json."""
import json
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from config import COUNTIES16

CP = json.loads((ROOT / "report" / "county_packs.json").read_text())["counties"]


def test_all_16_counties_render_in_demo_mode():
    at = AppTest.from_file(str(ROOT / "src" / "app.py"), default_timeout=120)
    at.run()
    at.sidebar.checkbox[0].set_value(True)          # demo mode: no network
    for tag, cfg in COUNTIES16.items():
        at.selectbox(key="county").select(cfg["name"])
        at.run()
        assert not at.exception, (tag, [e.value for e in at.exception])
        label = CP[tag]["label"]
        shown = label if label == "measured" else "baseline level — use official alerts"   # display wording
        # county card = the success/warning box that opens with "Label: <label>"
        cards = [e.value for e in list(at.success) + list(at.warning) if e.value.startswith("**Label:")]
        assert len(cards) == 1, (tag, cards)
        assert cards[0].startswith(f"**Label: {shown}"), (tag, cards[0][:80])
        if label != "measured":
            assert "dependable forecast" in cards[0] or "use official alerts" in cards[0]
        df = at.dataframe[0].value                   # overview table: all 16, same labels
        assert len(df) == 16
        assert df.loc[df["county"] == cfg["name"], "label"].iloc[0] == shown
    assert "31 PG&E counties not covered" in [e.label for e in at.expander]
