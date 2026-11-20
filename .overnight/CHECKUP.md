# Checkup: Presidential-AI-Challenge
STATUS: NOT DONE
SUMMARY: "Outage Ahead" — a next-day Alameda County (4-county) outage-prediction + medical-baseline ZIP triage tool for the Presidential SI Challenge 2026-27 Standard Track; the analysis pipeline and app are built and metrics are reported honestly, but the contest deliverables (story pick, PDF/video/submission, outreach) are unfinished and blocked on the user.

## Is it done?
The model, evaluation (pre-registered fair test, B2/B4/B7), Streamlit app, live log, briefing, and PDF pipeline all exist in code and match the README/STATUS claims on inspection; 64 hermetic tests are defined (STATUS records "pytest 64 passed" on Nov 13 — not re-run by me; read-only checkup). But it is not "done" in any contest sense: Part C story decision is pending, Story 1 was falsified by the pre-registered test, the video script has [[VIDEO LINK]] placeholders (src/build_pdf.py:25), the PDF still fails final_check.py on Team-Leader/video placeholders, outreach emails are unsent, and 3–5 person usability testing (due Dec 7) hasn't happened. Live-log scheduled run still awaits user approval — data/live_log has entries for Nov 12–14 and nothing since.

## Bugs
- [P1] src/daily_log.py:350,367 and src/app.py:265-266 — live inference scores the TARGET-day row (`g.loc[[tgt_ts]]` / `.tail(1)`), whose `*_next` weather features are `shift(-1)` past the end of the joined frame and therefore NaN (`.interpolate(limit=3)` cannot fill trailing NaNs). The frozen model never sees tomorrow's forecast; it predicts from a seasonality-only row. Fix: score the issue-day row (`pd.Timestamp(today)`), whose `*_next` columns hold exactly the tomorrow forecast the model was trained on (see test_weather_shift_is_tomorrow).
- [P1] src/daily_log.py:412 — `M.daily_totals(FILES)` is called inside issue() for the `archive_last` stamp; after 2026-12-31 this silently goes stale but more importantly the live frame's outage lags are all-NaN past the archive end, so every live prediction is weather-only — that IS documented, but the log should say "archivally blind" for the *training* story too.
- [P2] src/app.py:106,128 and src/model.py:200 — cwd-relative paths (`open("src/model.pkl")`) crash when streamlit/model.py is launched from any other directory; use Path(__file__)-anchored paths like config.py. File handles in pickle.load/dump are never closed (model.py:200).
- [P2] src/daily_log.py:311 — `_live_fit_predict_peak` uses the same `g_full.index.max()` off-by-one row, so the three "live-fit" county predictions are also seasonality-only.
- [P2] Repo hygiene/security: project is not its own git repo — git root is C:\Users\adity, zero project files tracked, yet STATUS.md cites commits (e88d370) and tag pre-part-b-2026-11-12 that don't exist anywhere reachable; the audit trail claim is unbacked.
- [P3] src/app.py:67 — app.py's `_fetch_daily` has no retry/backoff while daily_log.py's does; one transient WinError 10054 kills the live tab's weather with a bare exception panel (seen in data/live_log/2026-11-14.json).
- [P3] src/daily_log.py:379-381 — dry-streak groups by `(1-dry).cumsum()` over the max-aggregated frame; correct today, but any all-NaN precip day silently resets the streak (fillna(0) makes wet? no — fillna(0)<1.0 counts it dry; NaN precipitation is scored as a dry day, undercounting fuel moisture).
- [P3] src/model.py:200 — pickle written to a fixed "src/model.pkl" with no atomic rename; a crash mid-dump corrupts the frozen artifact.

## Missing features
- [P2] Wire `daily_log.py --score` into the same user-approved scheduled task as issuance — the log can never close the loop to "predicted vs actual" without it, and actuals are the whole point of the live-log proof for judges.
- [P2] `st.download_button` for zip_priority.csv and the daily briefing HTML in the app — county planners will want the file, not a screenshot.
- [P2] A weekly auto-summary (one markdown) diffing "yesterday→today" flags across the four counties — judges and the user both need the storm-season narrative without opening four JSONs.
- [P3] PDF export of briefing.py's daily page (currently HTML-only) so it can be printed/stapled into the submission binder.

## New stuff to add
- [P2] ReportLab 5.0 (18 Jun 2026): 5.x is a security release — trustedHosts now defaults to *no host is trusted*; build_pdf.py is unaffected functionally but the pin (4.2.5) ships known-hardening bypasses; upgrade + re-run qa_pdf.py (source: https://docs.reportlab.com/releases/notes/whats-new-50/).
- [P2] scikit-learn 1.9 (June 2026): "improved statistical correctness of fitting with sample weights in HistGradientBoosting" — the frozen model trains HGB with sample_weight=5/10, so its numerics legitimately change; refit and re-verify metrics.json after the bump, don't assume bit-identical (source: https://blog.scikit-learn.org/updates/release-1-9/).
- [P3] Streamlit 1.67.0 (5 Nov 2026, current pin): AppTest now supports st.data_editor — the app's replay/ZIP tables are click-through testable headlessly; extend the 8-state AppTest suite to cover the ZIP tab (source: https://docs.streamlit.io/develop/quick-reference/release-notes).
- [P3] pypdf 7.1.0 and pypdfium2 5.15.2 (both major bumps over the pinned 6.1.3 / 4.30.1) — QA render path for the submission PDF; upgrade together and re-run qa_pdf.py (source: https://pypi.org/pypi/pypdf/json, https://pypi.org/pypi/pypdfium2/json).
- [P3] numpy 2.5.5 is out (pin is 2.5.4) — routine patch bump (source: https://pypi.org/pypi/numpy/json).

## Maintenance
- [P2] requirements.txt is behind on pypdf, pypdfium2, reportlab (majors) and numpy (patch); scikit-learn/pandas/streamlit/matplotlib/pytest pins match the latest PyPI releases as of today.
- [P2] README.md:21 says "15 behavioural tests" and the repo map lists only test_core.py — there are 64 tests across 11 files; stale setup doc for anyone reproducing.
- [P2] No CI anywhere — nothing runs the 64 tests or stress.py on change; add one GitHub Actions workflow (pytest + stress) once the repo is real.
- [P2] .overnight/ (checkup-log/err/raw) and report/_qa_p*.png are build artifacts sitting in the working tree un-ignored inconsistently (model.pkl ignored, replay_*.pkl not); extend .gitignore and purge.
- [P3] Dead code: src/peek.py, src/peek2.py, src/probe.py, src/diag.py, src/audit.py, src/audit2.py (ranking/diagnostic one-offs) never referenced by README/REPRODUCE — delete or move to tools/ with a note.
- [P3] model.pkl loader in app.py/daily_log.py unpickles without sha256 cross-check against the hash daily_log records (it logs sha256[:16] but never verifies); add a verify-on-load assert for the shipped artifact.
- [P3] Spanish text in briefing.py is still "BORRADOR SIN REVISIÓN" — needs the native-speaker pass STATUS says is outstanding before any public/briefing ship.
- [P3] Live-log cadence is the fragile bit: missing Nov 15–17 entries means the "timestamped before the day" evidence chain has a gap on the record; the user-approved 7am task and hourly --truth snapshots are the single highest-leverage action left.

_Checked 2026-11-17 22:57 by opencode/inkling-2-small-free (free, read-only)._
