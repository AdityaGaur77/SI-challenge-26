Python repo in the current directory (Streamlit app `src/app.py`). Python: `.venv\Scripts\python.exe`. Do NOT run git.

TASK A — accessibility in `src/app.py` (keep the look and all existing text meaning):
1. Never show information by color alone: every colored element (map dots, risk levels, labels) must
   also carry the words (e.g. "measured" / "baseline level"). Map: add a text legend right under it
   if missing.
2. Every image / figure / chart gets a short text caption that says what it shows.
3. Headings in order (title, then section headers); buttons and inputs have clear labels; no emoji
   carries meaning on its own.
4. Keep the existing color palette (it is the colorblind-safe Okabe-Ito set). Do not add dependencies.

TASK B — make the app run on Streamlit Community Cloud from the git repo alone:
1. `data/` is gitignored, so on the cloud it is missing (except `data/live_log/`). Find every place the
   app (and modules it imports at start-up) reads from `data/` and make sure the app still starts and
   every tab works in demo mode when those files are missing: show a short note "full data not
   included in the hosted demo" instead of crashing. Committed files in `report/` and `src/packs/`
   and `src/*.pkl` are available on the cloud.
2. Make demo mode the default when `data/processed` is missing.
3. Check `requirements.txt` has every package the app imports (read the imports), with the versions
   installed in `.venv` (`.venv\Scripts\python.exe -m pip freeze`). Do not remove packages.
4. Update `HOSTED_DEMO.md` with exact deploy steps for Streamlit Community Cloud (repo must be public
   or the owner connects a private repo; main file `src/app.py`; Python version = the one in .venv).
   Do not claim it is deployed.
5. Test: new `tests/test_app_cloud.py` that runs the app with Streamlit AppTest while the code path to
   `data/processed` and `data/raw` points to an empty temp folder (monkeypatch the path constants),
   selects each of the 16 counties and each tab, and asserts no exception.

Run `.venv\Scripts\python.exe -m pytest tests -q` — everything must pass.
Edit ONLY `src/app.py`, `src/config.py` (only path helpers if needed), `requirements.txt`,
`HOSTED_DEMO.md`, `tests/test_app_cloud.py`, and existing app tests if a label changes. Never invent
data. When done write 5 lines to `.work/oc_app_result.md`: files, test result, anything not done.
