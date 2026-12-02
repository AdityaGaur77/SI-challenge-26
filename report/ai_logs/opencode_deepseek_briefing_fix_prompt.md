You are working in the Python repo in the current directory. Python: `.venv\Scripts\python.exe`.

BUG: `briefing.collect()` in `src/briefing.py` raises `KeyError: 'forecast_for_target'` on the current
"schema 2" live-log files `data/live_log/2026-11-13*.json` and `data/live_log/2026-11-14*.json`. It only
works on the older schema-1 log from 2026-11-12. `tests/test_briefing.py` uses a synthetic dict, so it
does not catch this.

Do exactly this:
1. Open the schema-1 and schema-2 log files in `data/live_log/` and `src/daily_log.py` (the writer) and
   find how the schema-2 layout stores what schema 1 called `forecast_for_target`.
2. Fix `src/briefing.py` so `collect()` reads BOTH schema 1 and schema 2 correctly (small change, keep the
   existing style; do not change what the briefing says for schema 1).
3. Add tests to `tests/test_briefing.py` that load the REAL committed schema-2 file(s) from
   `data/live_log/` and the schema-1 file, call `collect()`, and check it returns without error and
   with the expected fields. Skip a test cleanly with pytest.skip only if the file is missing.
4. Run `.venv\Scripts\python.exe -m pytest tests/test_briefing.py -q` and then the whole suite
   `.venv\Scripts\python.exe -m pytest tests -q`. Both must pass.

Rules: edit ONLY `src/briefing.py` and `tests/test_briefing.py`. Do not edit any other file. Do not run
git commands. Do not invent data. When done, write a 5-line summary of what you changed and the test
result to `.work/oc_briefing_result.md`.
