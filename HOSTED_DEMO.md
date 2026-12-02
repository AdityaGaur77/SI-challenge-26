# Hosted demo — Outage Ahead (website live on GitHub Pages; Streamlit app not deployed)

This file is instructions, not an announcement: **nothing here is published**. No public URL
exists for this app at the time of writing. The steps below are everything the owner needs to
put it on Streamlit Community Cloud from the git repo alone.

## What the hosted app can and cannot read

- `data/` is gitignored (only `data/live_log/` is committed), so the hosted copy has **no**
  outage CSVs. The app detects that at start-up and turns **Demo mode on by default**: every
  tab renders from committed artifacts and the live weather pull stays off.
- Committed and available on the cloud: `report/` (JSON results, gap tables, ZIP priorities),
  `report/where/`, `src/packs/` and `src/*.pkl` (the frozen models and replay packs), the app
  source, and `.streamlit/config.toml` (the theme).
- No secrets, tokens, or accounts are needed.

## Exact deploy steps (Streamlit Community Cloud)

1. Make sure the repo contains the app: `src/app.py`, `requirements.txt`, `.streamlit/config.toml`,
   `src/packs/`, `src/*.pkl`, and `report/`. The repo must be on GitHub.
2. Repo visibility: the repo must be **public**, or the repo owner must connect their own private
   repo in step 4 (Streamlit Cloud deploys private repos only for the account that authorized
   GitHub access to them).
3. Sign in at <https://share.streamlit.io> with the GitHub account that owns (or can read) the repo.
4. Click **Create app** → **Deploy a public app from GitHub** (or **Yup, I have an app** on the
   dashboard) and fill in:
   - **Repository:** `<owner>/<repo>`
   - **Branch:** `main`
   - **Main file path:** `src/app.py`
   - **App URL:** any free subdomain, e.g. `outage-ahead`
5. Open **Advanced settings** before deploying:
   - **Python version:** `3.14` — this is the version the project is tested on
     (`.venv` here is Python 3.14.7); `requirements.txt` pins the exact package versions from
     that environment. If the dropdown does not yet list 3.14, do not silently switch: pick the
     newest 3.13.x, re-run `pytest tests -q` locally on it first, and record the change.
   - **Secrets:** leave empty — the app needs none.
6. Click **Deploy**. The first build installs `requirements.txt` and takes a few minutes.
7. Check the first load: the sidebar shows **Demo mode** already ticked and the note
   "full data not included in the hosted demo". The Overview, Replay, Live 48-hour demo and ZIP
   tabs must all open with no error.
8. If the build fails on the Python version, fix step 5 in **Settings → Advanced settings** and
   reboot the app; no code change is required.

## What the hosted instance shows

- **Overview:** all 16 counties, each with its label in words (`measured`, or
  `baseline level — use official alerts`), plus the text legend under the map.
- **Replay:** 2 hold-out years for every county that has a committed pack — no retraining on load.
- **Live 48-hour demo:** in demo mode this explains that the live pulls are switched off; it does
  not invent a forecast.
- **Who needs help first:** the committed emPOWER ZIP rankings and the nearest-library/fire-station
  distances.

## Honest limits printed on the page

- The numbers are static hold-out results, not a live forecast.
- The public outage archive ends 2025-12-31; live mode would be weather-only and the app says so.
- It is an advisory planning aid, never an emergency alert.

## The public website (GitHub Pages)

`docs/index.html` is a static website: ZIP lookup, county map, the latest saved forecast,
honest results and the printable checklists. It needs no server and no Python.

1. Rebuild its data after any report or log change: `.venv\Scripts\python.exe src\build_site.py`
   (writes `docs/data.js` and copies `report/checklists/` to `docs/checklists/`). Commit and push.
2. The repository is public (since 2026-12-02); GitHub Pages on a free account needs that.
3. On GitHub: Settings → Pages → Source "Deploy from a branch" → branch `main`, folder `/docs` → Save.
4. After about a minute the site is at `https://adityagaur77.github.io/SI-challenge-26/`.

Preview it locally: `.venv\Scripts\python.exe -m http.server 8512 --directory docs`, then open
http://localhost:8512. The map tiles and fonts load from the internet (OpenStreetMap, cdnjs,
Google Fonts); the ZIP lookup works without them and never sends the ZIP anywhere.
Live since 2026-12-02 at https://adityagaur77.github.io/SI-challenge-26/ (GitHub Pages, branch `main`, folder `/docs`).
