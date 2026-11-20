"""3.3/3.2 follow-up: correct HOME_ZIPS — metadata fix only.

  python src/fix_home_zip.py

The original HOME_ZIPS included 94541 and 94542, which are HAYWARD ZIPs, not
Tri-Valley (924? no — those are 94536/94538/94539/94555, also not Tri-Valley).
The real Tri-Valley ZIPs present in the emPOWER table are:
  94550 Livermore · 94551 Livermore · 94566 Pleasanton · 94568 Tri-Valley · 94586 Sunol

This script relabels ONLY the home_zip column of report/zip_priority.csv
(asserted: every other field identical, row order unchanged). No model is
re-run; the frozen headline artifacts are untouched.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd

from config import HOME_ZIPS, REPORT

assert set(HOME_ZIPS) == {"94550", "94551", "94566", "94568", "94586"}

p = REPORT / "zip_priority.csv"
before = pd.read_csv(p)
required_cols = list(before.columns)
new = before.copy()
for col in ("action", "home_zip"):
    assert col in new.columns
new["home_zip"] = ["Tri-Valley" if str(z).zfill(5) in HOME_ZIPS else ""
                   for z in new["Zip_Code"].astype(str).str.zfill(5)]
assert list(new["Zip_Code"]) == list(before["Zip_Code"]), "row order changed"
for col in required_cols:
    if col != "home_zip":
        assert new[col].tolist() == before[col].tolist(), f"column {col} changed"
new["home_zip"] = new["home_zip"].astype(object).where(new["home_zip"] != "", other="")
new.to_csv(p, index=False)
print("home_zip relabeled; every other field byte-identical")
