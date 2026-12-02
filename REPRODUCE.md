# Reproduce this project in 10 minutes

From a clean clone of this folder on Windows (tested Python 3.14.7):

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest tests -q        :: 111 hermetic tests in 16 files, no network
.venv\Scripts\python.exe src\stress.py             :: adversarial battery, prints ALL CLEAR
```

Those two commands exercise the whole pipeline against the committed frozen artifacts.
No data downloads happen yet.

Re-run the frozen evaluation (Alameda, ~1 minute):

```powershell
.venv\Scripts\python.exe src\model.py            :: re-scores 2024/2025, prints metrics.json
```

Run the app:

```powershell
.venv\Scripts\python.exe -m streamlit run src\app.py
:: http://localhost:8501 — replay tab works fully offline; live tab needs internet.
:: Tick "Demo mode" in the sidebar to run everything from committed files only.
```

Re-run the audit (claims chain back to script-written files):

```powershell
.venv\Scripts\python.exe src\claims_check.py     :: rebuild report/claims_evidence.txt
```

Rebuild the PDF (optional):

```powershell
.venv\Scripts\python.exe src\build_pdf.py        :: needs reportlab + pypdfium2 (pip install -r requirements.txt covers these)
.venv\Scripts\python.exe src\qa_pdf.py           :: renders every page to report/_qa_p*.png
```

## What takes longer

Fresh pulls (EAGLE-I national files ≈ 1.4 GB, weather ≈ 60 MB) only happen via
`src/pull.py`, `src/replay_packs.py`, `src/run_county.py` and `src/pull_where.py`. If files are
missing the scripts fail loudly with the exact path they wanted. Nothing is
downloaded by the default repro above.

## What the frozen artifacts are

`report/metrics.json` (Alameda headline), `report/multi_county.json` (4-county
generalization), `report/county_packs.json` (16-county packs), `report/where/summary.json` (16-county where tables), `report/bay_stats.json` (statistical robustness),
`report/duration.json` (duration/harm), `report/calibration.json` (2.8),
`report/leadtime.json` (2.2), `report/realforecast.json` (2.1),
`report/baselines.json` (2.4), `report/recency.json` (2.9),
`report/weathersplit.json` (2.7), `report/one_model.json` (2.3),
`report/signals.json` (2.5), `report/more_test_years.json` (2.11),
`report/psps_head.json` (2.6), `report/explanations.json` (2.10),
`report/empower_audit.json` (3.2), `report/bay_stats.json` (1.6/1.7).
Every one was produced by its named script; none is hand-authored.

## Guardrails so you can't fool yourself

- 111 hermetic tests + the stress battery must pass before any number moves.
- The frozen artifacts are never re-run to make a number better; experiments
  get their own artifacts and their own honest labels (see DECISIONS.md).
- pytest count is stated by running, not by memory: `pytest tests -q`.
