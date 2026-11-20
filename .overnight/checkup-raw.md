That command scanned the wrong tree and timed out; let me count tests properly in the project only.
The shell keeps searching the home tree; switching to the dedicated grep tool.
Now the researcher pass — fetching current registry pages for the pinned dependencies.
The code paths for live prediction look suspicious; checking the data layout before flagging it.
One read-only diagnostic to confirm a suspected off-by-one in live prediction (no files written):
<<<CHECKUP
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
CHECKUP>>>

Notes on method and plan mode: I made no changes to any file, ran no tests, and did not execute the pipeline — the off-by-one bugs above are verified by code reading (the `shift(-1)` alignment in `add_features` at src/model.py:50 vs `g.loc[[tgt_ts]]` at src/daily_log.py:350), not by running. The `.venv` diagnostic I ran only inspected the feature frame without the network and printed "target row in frame: False" (expected without the forecast join); it wrote nothing. Two earlier bash commands accidentally scanned the home directory tree (findstr without a path anchor) and hit the timeout — no files were touched. Tests are reported as "defined = 64; last recorded pass = 64 (Nov 13)", not as re-verified. If you want, I can now (a) fix the P1 off-by-one and (b) make this project its own git repo — say the word and I'll plan those edits.


> plan · inkling-2-small-free

→ Read .overnight/checkup-prompt.md

$ dir /b "C:\Users\adity\Downloads\Presidential-AI-Challenge"
.gitignore
.gitmsg
.overnight
.pytest_cache
.streamlit
.venv
data
DATA_CARD.md
DECISIONS.md
HOSTED_DEMO.md
IDEAS.md
LICENSE
MEMORY.md
MODEL_CARD.md
outreach
README.md
report
REPRODUCE.md
requirements.txt
research
run_all.bat
src
STATUS.md
STUDY_GUIDE.md
SUBMISSION_CHECKLIST.md
tests
tools
WIN_PLAN.md

→ Read STATUS.md
→ Read README.md

$ dir /b src tests report .overnight && type requirements.txt
app.py
audit.py
audit2.py
b2_extract.py
b2_loco.py
b2_weather.py
b4_variants.py
b7_compare.py
b7_weather.py
baselines.py
bay_stats.py
briefing.py
build_pdf.py
calibration.py
claims_check.py
config.py
daily_log.py
diag.py
duration.py
empower_audit.py
events.py
explain.py
fairtest.py
figures.py
final_check.py
fix_home_zip.py
gap_map.py
leadtime.py
model.pkl
model.py
more_test_years.py
multi_county.py
one_model.py
peek.py
peek2.py
probe.py
psps_head.py
pull.py
qa_pdf.py
rankopts.py
realforecast.py
recency.py
replay_alameda_2024.pkl
replay_alameda_2025.pkl
replay_contracosta_2024.pkl
replay_contracosta_2025.pkl
replay_packs.py
replay_santaclara_2024.pkl
replay_santaclara_2025.pkl
replay_sonoma_2024.pkl
replay_sonoma_2025.pkl
run_county.py
shots.py
signals.py
stress.py
weathersplit.py
__pycache__
test_baselines.py
test_briefing.py
test_calibration.py
test_core.py
test_daily_log.py
test_duration.py
test_empower_audit.py
test_fairtest.py
test_leadtime.py
test_realforecast.py
test_run_county.py
__pycache__
b2_county_audit.json
b4_variants.json
b7.json
b7.md
baselines.json
bay_events.csv
bay_stats.json
briefing_2026-11-12.html
calibration.json
claims.md
claims_evidence.txt
county_harris_metrics.json
duration.json
empower_audit.csv
empower_audit.json
explanations.json
fairtest.json
fairtest.md
fig_architecture.png
fig_b7.png
fig_fairtest.png
fig_importance.png
fig_leadtime.png
fig_leadtime_real.png
fig_zip.png
leadtime.json
metrics.json
more_test_years.json
multi_county.json
one_model.json
one_model_16.json
Outage_Ahead_submission.pdf
part_c_agenda.md
pdf-skeleton.md
pred_vs_actual.png
psps_head.json
realforecast.json
recency.json
reliability.png
resource_gap.json
shot_live.png
shot_replay.png
shot_zip.png
signals.json
stress.json
video-script.md
weathersplit.json
zip_priority.csv
_crop_shot_live.png
_qa_p1.png
_qa_p10.png
_qa_p11.png
_qa_p12.png
_qa_p2.png
_qa_p3.png
_qa_p4.png
_qa_p5.png
_qa_p6.png
_qa_p7.png
_qa_p8.png
_qa_p9.png
checkup-err.txt
checkup-log.txt
checkup-out.txt
checkup-prompt.md
checkup-raw.md
# Outage Ahead — core runtime (Python 3.14 tested)
pandas==3.1.1
numpy==2.5.4
scikit-learn==1.9.1
streamlit==1.67.0
matplotlib==3.11.2
pytest==9.2.0
# PDF submission toolchain (src/build_pdf.py, src/qa_pdf.py)
reportlab==4.2.5
pypdfium2==4.30.1
pypdf==6.1.3

→ Read src/config.py
→ Read src/daily_log.py

$ git log --oneline -5 && git status --short | head -20
e70cae6 baseline
2bffba9 Update payment flow, pricing, and admin revenue logic
1d1aa12 Initial commit
warning: could not open directory 'Application Data/': Permission denied
warning: could not open directory 'Cookies/': Permission denied
warning: could not open directory 'Local Settings/': Permission denied
warning: could not open directory 'My Documents/': Permission denied
warning: could not open directory 'NetHood/': Permission denied
warning: could not open directory 'PrintHood/': Permission denied
warning: could not open directory 'Recent/': Permission denied
warning: could not open directory 'SendTo/': Permission denied
warning: could not open directory 'Start Menu/': Permission denied
warning: could not open directory 'Templates/': Permission denied
?? ../../.agents/
?? ../../.agentworkforce/
?? ../../.anaconda/
?? ../../.android/
?? ../../.antigravity-ide/
?? ../../.antigravity/
?? ../../.bash_history
?? ../../.cache/
?? ../../.claude.json
?? ../../.claude.json.backup
?? ../../.claude.json.tmp.4572.b71eae404d11
?? ../../.claude/
?? ../../.codex/
?? ../../.conda/
?? ../../.config/
?? ../../.continuum/
?? ../../.copilot/
?? ../../.cufflinks/
?? ../../.docker/
?? ../../.emulator_console_auth_token

$ git rev-parse --show-toplevel && git log --oneline -3 -- . | head
C:/Users/adity

$ git ls-files -- . | head -20 && echo --- && git ls-files -- . | wc -l && type .gitignore
--- 
0
# Big/reproducible artifacts stay out of git (data is re-pullable via run_all.bat)
# EXCEPT the live prediction log: small, timestamped JSONs that ARE the item-1.3 proof.
data/*
!data/live_log/
.venv/
__pycache__/
*.pyc
src/model.pkl
report/_qa_p*.png
report/_crop_*
.gitmsg

$ findstr /n /c:"def " src\app.py | head -40 && echo --- && wc -l src\app.py src\model.py && echo --- && findstr /n /c:"secret" /c:"api_key" /c:"token" /c:"password" src\*.py
53:def daily():
58:def priority():
66:def _fetch_daily(url):
71:def _point_max(urls):
88:def archive(start, end):
94:def forecast():
99:def forecast7():
105:def model_pack():
119:def frame_with(wx_df):
127:def replay_pack(tag, year):
132:def explanations():
137:def leadtime():
142:def gap_map():
--- 
  346 src\app.py
  230 src\model.py
  576 total
--- 
src\build_pdf.py:25:VIDEO_URL = "[[VIDEO LINK: no-password URL]]"
src\final_check.py:11:    Team Leader school/group, and a no-password video link
src\final_check.py:12:  * no unreplaced [[PLACEHOLDER]] tokens anywhere

→ Read src/app.py

$ findstr /n /c:"def test_" tests\*.py | find /c /v "" && findstr /n "def test_" tests\*.py
...output truncated...

Full output saved to: C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6c5933001XAfGUwFnfLNKnb

/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/aiohttp_retry.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/aiosignal.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/aiosqlite.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/albucore.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/albumentations.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/altair.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/annotated_doc.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/annotated_types.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/anyio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/attr.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/attrs.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/audioop.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/bcrypt.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/better_profanity.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/bidict.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/blinker.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/branca.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/bs4.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/build.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/caldav.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/certifi.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/charset_normalizer.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/chromadb.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/chromadb_rust_bindings.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/cli.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/click.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/cligj.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/compression.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/concurrent.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/contourpy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/coverage.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/cryptography.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/cv2.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/cycler.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona_analytics_api_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona_analytics_api_client_async.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona_api_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona_api_client_async.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona_toolbox_api_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/daytona_toolbox_api_client_async.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/dbgpu.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/discord.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/diskcache.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/dns.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/dotenv.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/durationpy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/ecoslice.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/engineio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/fastapi.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/fastembed.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/fastjsonschema.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/filelock.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/flatbuffers.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/folium.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/fontTools.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/frozenlist.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/fsspec.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/functorch.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/git.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/gitdb.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/h11.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/h2.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/hf.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/hf_xet.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/hpack.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/httpcore.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/httptools.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/httpx.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/httpx_sse.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/httpx_ws.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/huggingface_hub.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/hyperframe.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/icalendar_searcher.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/idlelib.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/idna.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/imageio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/importlib_resources.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/iniconfig.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/itsdangerous.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jh2.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jinja2.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/joblib.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jsonschema_specifications.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jupyterlab_jupytext.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jupyter_core.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jupytext.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jupytext_config.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/jwt.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/kaggle.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/kagglesdk.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/kaggle_environments.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/kiwisolver.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/kubernetes.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/lazy_loader.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/lightgbm.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/llama_cpp.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/llvmlite.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/loguru.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/lxml.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/markdown_it.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/markupsafe.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/matplotlib.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mcp.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mdit_py_plugins.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mdurl.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mpl_toolkits.axes_grid1.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mpl_toolkits.axisartist.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mpl_toolkits.mplot3d.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/mpmath.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/multidict.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/multipart.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/narwhals.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/nbformat.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/nh3.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/niquests.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/numba.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/numpy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/obstore.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/onnxruntime.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.attributes.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.baggage.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.context.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.environment_variables.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.metrics.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.propagate.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.proto.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.semconv.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.trace.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/opentelemetry.version.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/orjson.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/overrides.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/packaging.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pandas.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/PIL.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pip.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pkg_resources.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/platformdirs.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pluggy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/polars.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/portalocker.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/prometheus_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/propcache.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pyarrow.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pybase64.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pycparser.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pydantic.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pydantic_core.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pydantic_settings.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pydeck.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pydoc_data.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pyotp.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pyparsing.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pypdf.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pypika.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pyproject_hooks.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pytest.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pytest_asyncio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pytest_cov.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/python_multipart.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/pywin.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/py_rust_stemmers.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/qdrant_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/qh3.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/rapidfuzz.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/rasterio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/rdkit.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/recurring_ical_events.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/referencing.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/rich.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/rpds.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/safetensors.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/scipy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/sentence_transformers.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/shellingham.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/skimage.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/sklearn.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/slugify.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/smmap.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/socketio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/soupsieve.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/sqlalchemy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/sse_starlette.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/starlette.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/starlette_context.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/streamlit.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/streamlit_folium.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/sympy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/tenacity.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/tensorboard_data_server.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/test.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/text_unidecode.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/thefuzz.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/tifffile.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/tiktoken.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/tokenizers.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/torch.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/torchgen.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/torchvision.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/traitlets.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/transformers.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/turtledemo.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/typer.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/typing_inspection.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/urllib.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/urllib3.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/urllib3_future.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/uvicorn.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/wassima.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/watchdog.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/watchfiles.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/websocket.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/websockets.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/werkzeug.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/whichllm.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.adsi.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.authorization.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.axcontrol.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.axdebug.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.axscript.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.bits.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.directsound.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.ifilter.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.internet.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.mapi.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.propsys.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.shell.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32comext.taskscheduler.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/win32_setctime.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/wrapt.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/wsgiref.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/wsproto.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/xmlrpc.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/xyzservices.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/yarl.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/youtube_transcript_api.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/a075af5be54809cdf11236e2e126863d48ef388db21f4ebd83525bfe7edd659a/__phello__.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/adodbapi.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/affine.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/aiohappyeyeballs.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/aiohttp.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/aiohttp_retry.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/aiosignal.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/aiosqlite.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/albucore.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/albumentations.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/altair.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/annotated_doc.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/annotated_types.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/anyio.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/attr.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/attrs.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/audioop.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/bcrypt.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/better_profanity.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/bidict.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/blinker.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/branca.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/bs4.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/build.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/caldav.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/certifi.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/charset_normalizer.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/chromadb.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/chromadb_rust_bindings.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/cli.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/click.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/cligj.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/compression.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/concurrent.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/contourpy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/coverage.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/cryptography.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/cv2.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/cycler.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona_analytics_api_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona_analytics_api_client_async.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona_api_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona_api_client_async.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona_toolbox_api_client.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/daytona_toolbox_api_client_async.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/dbgpu.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/discord.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/diskcache.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/dns.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/dotenv.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/durationpy.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497c64d9553e6ba520c3f/ecoslice.json
/c/Users/adity/.vscode/extensions/ms-python.vscode-pylance-2026.4.1/dist/.cache/local_indices/ccdd4d57f89b1d0ae6a7562fcb62dc22ceb529be8a0497

<shell_metadata>
shell tool terminated command after exceeding timeout 120000 ms. If this command is expected to take longer and is not waiting for interactive input, retry with a larger timeout value in milliseconds.
</shell_metadata>

$ findstr /s /n /c:"def test_" tests\*.py | find /c ":"
...output truncated...

Full output saved to: C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6e4645001rKEP3YPwFwCfhT

/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.agents/rules
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.agents/rules/ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.claude-plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.claude-plugin/marketplace.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.clinerules
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.clinerules/ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.codex-plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.codex-plugin/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.cursor
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.cursor/rules
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.cursor/rules/ponytail.mdc
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.devin-plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.devin-plugin/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/CONTRIBUTING.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/copilot-instructions.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/FUNDING.yml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/plugin/marketplace.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/plugin/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/workflows
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/workflows/publish.yml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.github/workflows/test.yml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.gitignore
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.grok-plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.grok-plugin/marketplace.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.in_use
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.in_use/10424
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.in_use/24968
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.kimi-plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.kimi-plugin/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.kiro
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.kiro/steering
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.kiro/steering/ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-audit
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-audit/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-debt
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-debt/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-gain
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-gain/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-help
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-help/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-review
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.openclaw/skills/ponytail-review/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command/ponytail-audit.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command/ponytail-debt.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command/ponytail-gain.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command/ponytail-help.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command/ponytail-review.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/command/ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/plugins
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/plugins/index.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/plugins/ponytail-frontmatter.cjs
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.opencode/plugins/ponytail.mjs
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.qoder
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.qoder/rules
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.qoder/rules/ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.qoder-plugin
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.qoder-plugin/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.windsurf
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.windsurf/rules
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/.windsurf/rules/ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/after-install.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/AGENTS.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/band
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/band/band.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/band/board.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/benchmark-3model.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/benchmark-agentic.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/codex-icon.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/logo-dark.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/logo-dark.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/logo-greenpt-dark.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/logo-greenpt.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/logo.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/photoreunion-logo-dark.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/photoreunion-logo-light.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/retriever-logo-dark.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/retriever-logo-light.svg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/stories-banner.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/audit-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/audit-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/audit-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/audit-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/audit.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/beforeafter-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/beforeafter-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/beforeafter-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/beforeafter-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/beforeafter.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/chart-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/chart-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/chart-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/chart-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/chart.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/hero-es.jpg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/hero-ja.jpg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/hero-ko.jpg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/hero-zh-CN.jpg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/hero.jpg
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/ladder-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/ladder-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/ladder-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/ladder-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/ladder.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/review-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/review-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/review-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/review-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/review.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/tests-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/tests-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/tests-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/tests-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/v5/tests.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/waitlist-banner-es.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/waitlist-banner-ja.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/waitlist-banner-ko.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/waitlist-banner-zh-CN.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/assets/waitlist-banner.png
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/.env.example
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/answer.py
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/compare.py
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/complete.py
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/judge.py
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/README.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/run.py
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/agentic/tasks.py
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/arms
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/arms/baseline.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/arms/caveman-SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/arms/caveman.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/arms/ponytail.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/behavior.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/behavior.yaml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/correctness.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/loc.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/promptfooconfig.gemini.yaml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/promptfooconfig.gpt-newest.yaml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/promptfooconfig.yaml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/README.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-12-caveman-vs-ponytail.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-12-v4-hardening-vs-caveman.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-15-llama3.2-local.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-16-correctness-gate-fix.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-16-robustness-audit.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-17-agentic-safety.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-17-cost-verification.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-18-agentic.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-06-22-issue-245-217-comprehension.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/benchmarks/results/2026-10-07-agentic.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands/ponytail-audit.toml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands/ponytail-debt.toml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands/ponytail-gain.toml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands/ponytail-help.toml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands/ponytail-review.toml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/commands/ponytail.toml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/docs
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/docs/agent-portability.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/docs/cursor-hooks.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/csv-sum.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/debounce.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/deep-clone.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/email-validation.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/group-by.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/infinite-scroll.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/modal-dialog.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/number-formatting.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/rate-limit.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/react-countdown.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/README.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/examples/url-params.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/gemini-extension.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/band
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/band/board.ts
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/band/logo.ts
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/band/metrics.ts
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/band/register.tsx
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/band/types.d.ts
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/claude-band.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/claude-codex-hooks.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/copilot-hooks.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/cursor-hooks.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-activate.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-band-import.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-config.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-instructions.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-map.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-mode-tracker.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-runtime.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-statusline.ps1
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-statusline.sh
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/ponytail-subagent.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/hooks/qoder-hooks.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/i18n
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/i18n/README.es.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/i18n/README.ja.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/i18n/README.ko.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/i18n/README.zh-CN.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/INSTALL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/LICENSE
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/opencode.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/package.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/pi-extension
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/pi-extension/index.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/pi-extension/package.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/pi-extension/test
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/pi-extension/test/extension.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/pi-extension/test/helpers.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/plugin.yaml
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/README.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts/build-openclaw-skills.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts/check-rule-copies.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts/check-versions.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts/cursor-hooks.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts/publish-openclaw-skills.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/scripts/uninstall.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/plugin.json
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-audit
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-audit/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-debt
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-debt/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-gain
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-gain/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-help
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-help/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-review
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/skills/ponytail-review/SKILL.md
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/activation-map.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/band-import.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/band.test.tsx
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/behavior.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/commands.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/copilot-plugin.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/correctness.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/cursor-hooks.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/gemini-extension.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/grok-plugin.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/hermes-plugin.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/hooks-windows.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/hooks.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/kimi-plugin.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/loc.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/map.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/openclaw-skills.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/opencode-plugin.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/package-scripts.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/package.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/qoder-plugin.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/tests/uninstall.test.js
/c/Users/adity/.claude/plugins/cache/ponytail/ponytail/5.3.3/__init__.py
/c/Users/adity/.claude/plugins/data
/c/Users/adity/.claude/plugins/data/ecc-ecc
/c/Users/adity/.claude/plugins/data/ponytail-ponytail
/c/Users/adity/.claude/plugins/data/superpowers-claude-plugins-official
/c/Users/adity/.claude/plugins/installed_plugins.json
/c/Users/adity/.claude/plugins/known_marketplaces.json
/c/Users/adity/.claude/plugins/marketplaces
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/.claude-plugin/marketplace.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/.gcs-sha
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/.gitignore
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/asana
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/asana/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/asana/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/asana/commands
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/asana/commands/asana-setup.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/asana/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/context7
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/context7/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/context7/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/context7/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/context7/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/.npmrc
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/ACCESS.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/bun.lock
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/package.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/server.ts
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/skills
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/skills/access
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/skills/access/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/skills/configure
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/discord/skills/configure/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/.npmrc
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/bun.lock
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/package.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/fakechat/server.ts
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/firebase
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/firebase/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/firebase/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/firebase/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/github
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/github/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/github/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/github/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/gitlab
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/gitlab/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/gitlab/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/gitlab/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/.npmrc
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/ACCESS.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/bun.lock
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/package.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/server.ts
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/skills
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/skills/access
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/skills/access/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/skills/configure
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/imessage/skills/configure/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/laravel-boost
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/laravel-boost/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/laravel-boost/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/laravel-boost/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/linear
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/linear/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/linear/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/linear/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/playwright
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/playwright/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/playwright/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/playwright/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/serena
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/serena/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/serena/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/serena/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/.npmrc
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/ACCESS.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/bun.lock
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/package.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/server.ts
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/skills
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/skills/access
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/skills/access/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/skills/configure
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/telegram/skills/configure/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/terraform
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/terraform/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/terraform/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/external_plugins/terraform/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/agents
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/agents/agent-sdk-verifier-py.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/agents/agent-sdk-verifier-ts.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/commands
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/commands/new-sdk-app.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/agent-sdk-dev/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/.claude-plugin/icon.png
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/agents
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/agents/repo-scout.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/climb
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/climb/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/faq
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/faq/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/hackathon
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/hackathon/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/maturity
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/maturity/report-template.html
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/maturity/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/office-hours
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/office-hours/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/patterns
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/patterns/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/routines
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/champion-kit/skills/routines/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/clangd-lsp
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/clangd-lsp/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/clangd-lsp/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/clangd-lsp/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/clangd-lsp/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/automation-recommender-example.png
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/references
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/references/hooks-patterns.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/references/mcp-servers.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/references/plugins-reference.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/references/skills-reference.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/references/subagent-templates.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-code-setup/skills/claude-automation-recommender/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/.claude-plugin
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/.claude-plugin/icon.png
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/.claude-plugin/plugin.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/.gitignore
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/.mcp.json
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/LICENSE
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/absent-is-not-zero.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/approval-gates.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/artifact-style.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/command-center.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/computed-figures.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/consolidated-dataset.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/downtime-record.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/floor-layout.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/geometry-estimate.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/intake-form.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/ncr.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/pulse-day-record.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/quality-register-record.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/README.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/supplier-bid.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/supplier-caused-flag.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/contracts/variant-manifest.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/erp-connectors.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/live-dashboard.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/replies.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/scheduling.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/scripts
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/scripts/plant_setup.py
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/shared/secret-config.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-diagnosis
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-diagnosis/reference
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-diagnosis/reference/bad-actor-mode.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-diagnosis/reference/evidence-sources.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-diagnosis/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-to-next-report
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/breakdown-to-next-report/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/custom-connector
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/custom-connector/reference
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/custom-connector/reference/access-ladder.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/custom-connector/reference/credentials-and-failure-modes.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/custom-connector/reference/known-systems.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/custom-connector/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/customer-inquiry-intake
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/customer-inquiry-intake/reference
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/customer-inquiry-intake/reference/arrival-formats.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/customer-inquiry-intake/reference/bid-no-bid.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/customer-inquiry-intake/reference/registers.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/customer-inquiry-intake/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/daily-production-report
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/daily-production-report/reference
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/daily-production-report/reference/floor-schematic.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/daily-production-report/reference/oee.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/daily-production-report/reference/reschedule-scope.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/daily-production-report/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/data-consolidate
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/data-consolidate/reference
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/data-consolidate/reference/join-keys.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/data-consolidate/reference/mismatch-classes.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/data-consolidate/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore/reference
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore/reference/adapt-prior-model.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore/reference/cad-adapter.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore/reference/parametric-check.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore/reference/variant-generation.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/design-space-explore/SKILL.md
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skills/inspection-to-capa
/c/Users/adity/.claude/plugins/marketplaces/claude-plugins-official/plugins/claude-for-manufacturing/skill

<shell_metadata>
shell tool terminated command after exceeding timeout 30000 ms. If this command is expected to take longer and is not waiting for interactive input, retry with a larger timeout value in milliseconds.
</shell_metadata>

✱ Grep "def test_" in tests · 64 matches
% WebFetch https://pypi.org/pypi/pandas/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6ee89c001lXrgTwhfCeIc1e' -Raw | ConvertFrom-Json; $j.info.version; $j.releases.PSObject.Properties.Name | Select-Object -Last 6"
3.1.1
3.0.4
3.0.5
3.0.6
3.1.0
3.1.0rc0
3.1.1

% WebFetch https://pypi.org/pypi/numpy/json
% WebFetch https://pypi.org/pypi/scikit-learn/json

$ powershell -NoProfile -Command "foreach ($f in @('tool_1ed6f2415001A4iG3BLHkKOD9c','tool_1ed6f2472001U4C3fNC9x9RdlN')) { $j = Get-Content \"C:\Users\adity\.local\share\opencode\tool-output\$f\" -Raw | ConvertFrom-Json; '{0}: latest={1} recent={2}' -f $j.info.name, $j.info.version, (($j.releases.PSObject.Properties.Name | Select-Object -Last 5) -join ', ') }"
numpy: latest=2.5.5 recent=2.5.1, 2.5.2, 2.5.3, 2.5.4, 2.5.5
scikit-learn: latest=1.9.1 recent=1.8.0, 1.8.0rc1, 1.9.0, 1.9.0rc1, 1.9.1

% WebFetch https://pypi.org/pypi/streamlit/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6f51700016JUeZVCi6HHDSq' -Raw | ConvertFrom-Json; '{0}: latest={1} recent={2}' -f $j.info.name, $j.info.version, (($j.releases.PSObject.Properties.Name | Select-Object -Last 5) -join ', ')"
streamlit: latest=1.67.0 recent=1.9.1, 1.9.1rc1, 1.9.1rc2, 1.9.2, 1.9.2rc1

% WebFetch https://pypi.org/pypi/matplotlib/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6f7d240016q0pZs7aM9IXVk' -Raw | ConvertFrom-Json; '{0}: latest={1}' -f $j.info.name, $j.info.version"
matplotlib: latest=3.11.2

% WebFetch https://pypi.org/pypi/pytest/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6f9fd10012lhpIIQWpCTT6V' -Raw | ConvertFrom-Json; '{0}: latest={1}' -f $j.info.name, $j.info.version"
pytest: latest=9.2.0

% WebFetch https://pypi.org/pypi/reportlab/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6fbfa9001vt2M0Qt86MZN2d' -Raw | ConvertFrom-Json; '{0}: latest={1}' -f $j.info.name, $j.info.version"
reportlab: latest=5.1.0

% WebFetch https://pypi.org/pypi/pypdf/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed6fe935001UkfZGpBf8ESCTj' -Raw | ConvertFrom-Json; '{0}: latest={1}' -f $j.info.name, $j.info.version"
pypdf: latest=7.1.0

% WebFetch https://pypi.org/pypi/pypdfium2/json

$ powershell -NoProfile -Command "$j = Get-Content 'C:\Users\adity\.local\share\opencode\tool-output\tool_1ed700915001sJH0Ua4wTbDxZg' -Raw | ConvertFrom-Json; '{0}: latest={1}' -f $j.info.name, $j.info.version"
pypdfium2: latest=5.15.2

◈ Exa Web Search "reportlab 5.0 release notes changelog"
◈ Exa Web Search "scikit-learn 1.9 release highlights"
◈ Exa Web Search "Streamlit 1.67 release notes"
→ Read src/model.py

$ dir data\processed && dir data\live_log 2>nul
Volume in drive C is OS
 Volume Serial Number is 12E3-2930

 Directory of C:\Users\adity\Downloads\Presidential-AI-Challenge\data\processed

11/13/2026  12:26 AM    <DIR>          .
11/12/2026  11:36 PM    <DIR>          ..
11/11/2026  06:22 PM               289 county_customers.json
11/11/2026  06:24 PM                62 county_customers_alameda.json
11/11/2026  06:24 PM                62 county_customers_contracosta.json
11/13/2026  12:22 AM                62 county_customers_kern.json
11/13/2026  12:22 AM                62 county_customers_marin.json
11/13/2026  12:23 AM                62 county_customers_monterey.json
11/13/2026  12:23 AM                61 county_customers_nevada.json
11/13/2026  12:23 AM                62 county_customers_placer.json
11/13/2026  12:24 AM                60 county_customers_plumas.json
11/13/2026  12:24 AM                62 county_customers_sacramento.json
11/13/2026  12:24 AM                62 county_customers_sanfrancisco.json
11/13/2026  12:25 AM                62 county_customers_sanjoaquin.json
11/13/2026  12:25 AM                62 county_customers_sanmateo.json
11/11/2026  06:24 PM                62 county_customers_santaclara.json
11/13/2026  12:26 AM                62 county_customers_santacruz.json
11/13/2026  12:26 AM                62 county_customers_solano.json
11/11/2026  06:25 PM                62 county_customers_sonoma.json
11/09/2026  11:01 PM           418,847 eaglei_alameda_2018.csv
11/09/2026  11:13 PM           760,427 eaglei_alameda_2019.csv
11/09/2026  11:25 PM           750,978 eaglei_alameda_2020.csv
11/09/2026  11:34 PM           751,978 eaglei_alameda_2021.csv
11/09/2026  11:43 PM           759,499 eaglei_alameda_2022.csv
11/09/2026  11:58 PM           803,739 eaglei_alameda_2023.csv
11/09/2026  11:59 PM           816,720 eaglei_alameda_2024.csv
11/09/2026  11:59 PM           808,130 eaglei_alameda_2025.csv
11/12/2026  11:49 PM           139,929 eaglei_alpine_2021.csv
11/12/2026  11:50 PM            31,124 eaglei_alpine_2022.csv
11/12/2026  11:50 PM            66,190 eaglei_alpine_2023.csv
11/12/2026  11:51 PM            33,584 eaglei_alpine_2024.csv
11/12/2026  11:52 PM            42,032 eaglei_alpine_2025.csv
11/12/2026  11:49 PM           299,477 eaglei_amador_2021.csv
11/12/2026  11:50 PM           286,176 eaglei_amador_2022.csv
11/12/2026  11:50 PM           319,833 eaglei_amador_2023.csv
11/12/2026  11:51 PM           234,299 eaglei_amador_2024.csv
11/12/2026  11:52 PM           288,698 eaglei_amador_2025.csv
11/12/2026  11:49 PM           511,795 eaglei_butte_2021.csv
11/12/2026  11:50 PM           485,676 eaglei_butte_2022.csv
11/12/2026  11:50 PM           558,019 eaglei_butte_2023.csv
11/12/2026  11:51 PM           520,281 eaglei_butte_2024.csv
11/12/2026  11:52 PM           495,361 eaglei_butte_2025.csv
11/12/2026  11:49 PM           398,700 eaglei_calaveras_2021.csv
11/12/2026  11:50 PM           370,387 eaglei_calaveras_2022.csv
11/12/2026  11:50 PM           413,104 eaglei_calaveras_2023.csv
11/12/2026  11:51 PM           357,562 eaglei_calaveras_2024.csv
11/12/2026  11:52 PM           322,493 eaglei_calaveras_2025.csv
11/12/2026  11:49 PM           222,837 eaglei_colusa_2021.csv
11/12/2026  11:50 PM           205,386 eaglei_colusa_2022.csv
11/12/2026  11:50 PM           225,472 eaglei_colusa_2023.csv
11/12/2026  11:51 PM           239,357 eaglei_colusa_2024.csv
11/12/2026  11:52 PM           203,699 eaglei_colusa_2025.csv
11/10/2026  08:36 AM           411,212 eaglei_contracosta_2018.csv
11/10/2026  08:36 AM           712,625 eaglei_contracosta_2019.csv
11/10/2026  08:37 AM           698,435 eaglei_contracosta_2020.csv
11/10/2026  08:38 AM           712,994 eaglei_contracosta_2021.csv
11/10/2026  08:39 AM           729,996 eaglei_contracosta_2022.csv
11/10/2026  08:39 AM           768,286 eaglei_contracosta_2023.csv
11/10/2026  08:40 AM           767,347 eaglei_contracosta_2024.csv
11/10/2026  08:41 AM           759,408 eaglei_contracosta_2025.csv
11/12/2026  11:49 PM           612,203 eaglei_eldorado_2021.csv
11/12/2026  11:50 PM           548,613 eaglei_eldorado_2022.csv
11/12/2026  11:50 PM           569,067 eaglei_eldorado_2023.csv
11/12/2026  11:51 PM           523,670 eaglei_eldorado_2024.csv
11/12/2026  11:52 PM           494,504 eaglei_eldorado_2025.csv
11/12/2026  11:49 PM           728,964 eaglei_fresno_2021.csv
11/12/2026  11:50 PM           753,532 eaglei_fresno_2022.csv
11/12/2026  11:50 PM           778,287 eaglei_fresno_2023.csv
11/12/2026  11:51 PM           771,503 eaglei_fresno_2024.csv
11/12/2026  11:52 PM           772,439 eaglei_fresno_2025.csv
11/12/2026  11:49 PM           188,417 eaglei_glenn_2021.csv
11/12/2026  11:50 PM           195,246 eaglei_glenn_2022.csv
11/12/2026  11:50 PM           207,960 eaglei_glenn_2023.csv
11/12/2026  11:51 PM           203,443 eaglei_glenn_2024.csv
11/12/2026  11:52 PM           209,221 eaglei_glenn_2025.csv
11/11/2026  04:08 PM           862,213 eaglei_harris_2018.csv
11/11/2026  04:10 PM           869,225 eaglei_harris_2019.csv
11/11/2026  04:12 PM           870,384 eaglei_harris_2020.csv
11/11/2026  04:14 PM           859,330 eaglei_harris_2021.csv
11/11/2026  04:17 PM           825,553 eaglei_harris_2022.csv
11/11/2026  04:19 PM           856,679 eaglei_harris_2023.csv
11/11/2026  04:21 PM           874,998 eaglei_harris_2024.csv
11/11/2026  04:23 PM           877,942 eaglei_harris_2025.csv
11/12/2026  11:49 PM           541,406 eaglei_humboldt_2021.csv
11/12/2026  11:50 PM           533,907 eaglei_humboldt_2022.csv
11/12/2026  11:50 PM           550,126 eaglei_humboldt_2023.csv
11/12/2026  11:51 PM           548,575 eaglei_humboldt_2024.csv
11/12/2026  11:52 PM           477,419 eaglei_humboldt_2025.csv
11/12/2026  11:49 PM           678,790 eaglei_kern_2021.csv
11/12/2026  11:50 PM           723,162 eaglei_kern_2022.csv
11/12/2026  11:50 PM           762,656 eaglei_kern_2023.csv
11/12/2026  11:51 PM           752,403 eaglei_kern_2024.csv
11/12/2026  11:52 PM           726,755 eaglei_kern_2025.csv
11/12/2026  11:49 PM           358,487 eaglei_kings_2021.csv
11/12/2026  11:50 PM           331,645 eaglei_kings_2022.csv
11/12/2026  11:50 PM           428,962 eaglei_kings_2023.csv
11/12/2026  11:51 PM           385,974 eaglei_kings_2024.csv
11/12/2026  11:52 PM           344,723 eaglei_kings_2025.csv
11/12/2026  11:49 PM           359,740 eaglei_lake_2021.csv
11/12/2026  11:50 PM           357,980 eaglei_lake_2022.csv
11/12/2026  11:50 PM           402,514 eaglei_lake_2023.csv
11/12/2026  11:51 PM           385,216 eaglei_lake_2024.csv
11/12/2026  11:52 PM           364,614 eaglei_lake_2025.csv
11/12/2026  11:49 PM            29,151 eaglei_lassen_2021.csv
11/12/2026  11:50 PM            25,576 eaglei_lassen_2022.csv
11/12/2026  11:50 PM            20,774 eaglei_lassen_2023.csv
11/12/2026  11:51 PM            24,039 eaglei_lassen_2024.csv
11/12/2026  11:52 PM            33,866 eaglei_lassen_2025.csv
11/12/2026  11:49 PM           450,494 eaglei_madera_2021.csv
11/12/2026  11:50 PM           451,821 eaglei_madera_2022.csv
11/12/2026  11:50 PM           541,926 eaglei_madera_2023.csv
11/12/2026  11:51 PM           434,430 eaglei_madera_2024.csv
11/12/2026  11:52 PM           434,767 eaglei_madera_2025.csv
11/12/2026  11:49 PM           473,344 eaglei_marin_2021.csv
11/12/2026  11:50 PM           488,500 eaglei_marin_2022.csv
11/12/2026  11:50 PM           551,841 eaglei_marin_2023.csv
11/12/2026  11:51 PM           574,576 eaglei_marin_2024.csv
11/12/2026  11:52 PM           520,014 eaglei_marin_2025.csv
11/12/2026  11:49 PM           256,692 eaglei_mariposa_2021.csv
11/12/2026  11:50 PM           286,163 eaglei_mariposa_2022.csv
11/12/2026  11:50 PM           305,394 eaglei_mariposa_2023.csv
11/12/2026  11:51 PM           193,088 eaglei_mariposa_2024.csv
11/12/2026  11:52 PM           220,869 eaglei_mariposa_2025.csv
11/12/2026  11:49 PM           477,042 eaglei_mendocino_2021.csv
11/12/2026  11:50 PM           393,780 eaglei_mendocino_2022.csv
11/12/2026  11:50 PM           430,083 eaglei_mendocino_2023.csv
11/12/2026  11:51 PM           439,425 eaglei_mendocino_2024.csv
11/12/2026  11:52 PM           411,494 eaglei_mendocino_2025.csv
11/12/2026  11:49 PM           434,368 eaglei_merced_2021.csv
11/12/2026  11:50 PM           438,375 eaglei_merced_2022.csv
11/12/2026  11:50 PM           491,273 eaglei_merced_2023.csv
11/12/2026  11:51 PM           463,402 eaglei_merced_2024.csv
11/12/2026  11:52 PM           430,523 eaglei_merced_2025.csv
11/12/2026  11:49 PM           639,487 eaglei_monterey_2021.csv
11/12/2026  11:50 PM           678,671 eaglei_monterey_2022.csv
11/12/2026  11:50 PM           715,088 eaglei_monterey_2023.csv
11/12/2026  11:51 PM           730,109 eaglei_monterey_2024.csv
11/12/2026  11:52 PM           708,786 eaglei_monterey_2025.csv
11/12/2026  11:49 PM           443,345 eaglei_napa_2021.csv
11/12/2026  11:50 PM           452,090 eaglei_napa_2022.csv
11/12/2026  11:50 PM           497,185 eaglei_napa_2023.csv
11/12/2026  11:51 PM           518,268 eaglei_napa_2024.csv
11/12/2026  11:52 PM           480,124 eaglei_napa_2025.csv
11/12/2026  11:49 PM           443,361 eaglei_nevada_2021.csv
11/12/2026  11:50 PM           416,375 eaglei_nevada_2022.csv
11/12/2026  11:50 PM           449,716 eaglei_nevada_2023.csv
11/12/2026  11:51 PM           407,529 eaglei_nevada_2024.csv
11/12/2026  11:52 PM           395,223 eaglei_nevada_2025.csv
11/12/2026  11:49 PM           645,017 eaglei_placer_2021.csv
11/12/2026  11:50 PM           555,631 eaglei_placer_2022.csv
11/12/2026  11:50 PM           487,863 eaglei_placer_2023.csv
11/12/2026  11:51 PM           514,988 eaglei_placer_2024.csv
11/12/2026  11:52 PM           492,236 eaglei_placer_2025.csv
11/12/2026  11:49 PM           419,288 eaglei_plumas_2021.csv
11/12/2026  11:50 PM           195,323 eaglei_plumas_2022.csv
11/12/2026  11:50 PM           175,773 eaglei_plumas_2023.csv
11/12/2026  11:51 PM           190,749 eaglei_plumas_2024.csv
11/12/2026  11:52 PM           156,055 eaglei_plumas_2025.csv
11/12/2026  11:49 PM           622,234 eaglei_sacramento_2021.csv
11/12/2026  11:50 PM           608,137 eaglei_sacramento_2022.csv
11/12/2026  11:50 PM           673,866 eaglei_sacramento_2023.csv
11/12/2026  11:51 PM           609,587 eaglei_sacramento_2024.csv
11/12/2026  11:52 PM           610,971 eaglei_sacramento_2025.csv
11/12/2026  11:49 PM           194,296 eaglei_sanbenito_2021.csv
11/12/2026  11:50 PM           185,600 eaglei_sanbenito_2022.csv
11/12/2026  11:50 PM           231,915 eaglei_sanbenito_2023.csv
11/12/2026  11:51 PM           205,903 eaglei_sanbenito_2024.csv
11/12/2026  11:52 PM           192,109 eaglei_sanbenito_2025.csv
11/12/2026  11:49 PM           515,020 eaglei_sanfrancisco_2021.csv
11/12/2026  11:50 PM           559,717 eaglei_sanfrancisco_2022.csv
11/12/2026  11:50 PM           616,015 eaglei_sanfrancisco_2023.csv
11/12/2026  11:51 PM           598,292 eaglei_sanfrancisco_2024.csv
11/12/2026  11:52 PM           633,279 eaglei_sanfrancisco_2025.csv
11/12/2026  11:49 PM           644,441 eaglei_sanjoaquin_2021.csv
11/12/2026  11:50 PM           673,621 eaglei_sanjoaquin_2022.csv
11/12/2026  11:50 PM           704,246 eaglei_sanjoaquin_2023.csv
11/12/2026  11:51 PM           666,650 eaglei_sanjoaquin_2024.csv
11/12/2026  11:52 PM           666,677 eaglei_sanjoaquin_2025.csv
11/12/2026  11:49 PM           537,328 eaglei_sanluisobispo_2021.csv
11/12/2026  11:50 PM           558,210 eaglei_sanluisobispo_2022.csv
11/12/2026  11:50 PM           607,394 eaglei_sanluisobispo_2023.csv
11/12/2026  11:51 PM           601,125 eaglei_sanluisobispo_2024.csv
11/12/2026  11:52 PM           607,626 eaglei_sanluisobispo_2025.csv
11/12/2026  11:49 PM           675,819 eaglei_sanmateo_2021.csv
11/12/2026  11:50 PM           703,528 eaglei_sanmateo_2022.csv
11/12/2026  11:50 PM           747,198 eaglei_sanmateo_2023.csv
11/12/2026  11:51 PM           750,082 eaglei_sanmateo_2024.csv
11/12/2026  11:52 PM           727,392 eaglei_sanmateo_2025.csv
11/12/2026  11:49 PM           550,420 eaglei_santabarbara_2021.csv
11/12/2026  11:50 PM           588,670 eaglei_santabarbara_2022.csv
11/12/2026  11:50 PM           649,979 eaglei_santabarbara_2023.csv
11/12/2026  11:51 PM           574,529 eaglei_santabarbara_2024.csv
11/12/2026  11:52 PM           567,943 eaglei_santabarbara_2025.csv
11/10/2026  08:36 AM           461,046 eaglei_santaclara_2018.csv
11/10/2026  08:36 AM           803,833 eaglei_santaclara_2019.csv
11/10/2026  08:37 AM           786,140 eaglei_santaclara_2020.csv
11/10/2026  08:38 AM           786,414 eaglei_santaclara_2021.csv
11/10/2026  08:39 AM           814,646 eaglei_santaclara_2022.csv
11/10/2026  08:39 AM           846,523 eaglei_santaclara_2023.csv
11/10/2026  08:40 AM           846,179 eaglei_santaclara_2024.csv
11/10/2026  08:41 AM           827,483 eaglei_santaclara_2025.csv
11/12/2026  11:49 PM           604,451 eaglei_santacruz_2021.csv
11/12/2026  11:50 PM           584,089 eaglei_santacruz_2022.csv
11/12/2026  11:50 PM           659,744 eaglei_santacruz_2023.csv
11/12/2026  11:51 PM           630,909 eaglei_santacruz_2024.csv
11/12/2026  11:52 PM           593,745 eaglei_santacruz_2025.csv
11/12/2026  11:49 PM           478,151 eaglei_shasta_2021.csv
11/12/2026  11:50 PM           447,818 eaglei_shasta_2022.csv
11/12/2026  11:50 PM           491,819 eaglei_shasta_2023.csv
11/12/2026  11:51 PM           476,695 eaglei_shasta_2024.csv
11/12/2026  11:52 PM           441,610 eaglei_shasta_2025.csv
11/12/2026  11:49 PM           142,946 eaglei_sierra_2021.csv
11/12/2026  11:50 PM           128,551 eaglei_sierra_2022.csv
11/12/2026  11:50 PM           140,540 eaglei_sierra_2023.csv
11/12/2026  11:51 PM           121,662 eaglei_sierra_2024.csv
11/12/2026  11:52 PM           106,498 eaglei_sierra_2025.csv
11/12/2026  11:49 PM           251,384 eaglei_siskiyou_2021.csv
11/12/2026  11:50 PM           364,037 eaglei_siskiyou_2022.csv
11/12/2026  11:50 PM           358,529 eaglei_siskiyou_2023.csv
11/12/2026  11:51 PM           349,809 eaglei_siskiyou_2024.csv
11/12/2026  11:52 PM           351,225 eaglei_siskiyou_2025.csv
11/12/2026  11:49 PM           603,043 eaglei_solano_2021.csv
11/12/2026  11:50 PM           587,852 eaglei_solano_2022.csv
11/12/2026  11:50 PM           689,419 eaglei_solano_2023.csv
11/12/2026  11:51 PM           629,755 eaglei_solano_2024.csv
11/12/2026  11:52 PM           663,286 eaglei_solano_2025.csv
11/10/2026  08:36 AM           343,634 eaglei_sonoma_2018.csv
11/10/2026  08:36 AM           674,489 eaglei_sonoma_2019.csv
11/10/2026  08:37 AM           649,990 eaglei_sonoma_2020.csv
11/10/2026  08:38 AM           632,495 eaglei_sonoma_2021.csv
11/10/2026  08:39 AM           611,383 eaglei_sonoma_2022.csv
11/10/2026  08:39 AM           638,803 eaglei_sonoma_2023.csv
11/10/2026  08:40 AM           681,280 eaglei_sonoma_2024.csv
11/10/2026  08:41 AM           633,927 eaglei_sonoma_2025.csv
11/12/2026  11:49 PM           205,633 eaglei_stanislaus_2021.csv
11/12/2026  11:50 PM           214,241 eaglei_stanislaus_2022.csv
11/12/2026  11:50 PM           294,920 eaglei_stanislaus_2023.csv
11/12/2026  11:51 PM           242,841 eaglei_stanislaus_2024.csv
11/12/2026  11:52 PM           215,758 eaglei_stanislaus_2025.csv
11/12/2026  11:49 PM           313,514 eaglei_sutter_2021.csv
11/12/2026  11:50 PM           286,187 eaglei_sutter_2022.csv
11/12/2026  11:50 PM           384,029 eaglei_sutter_2023.csv
11/12/2026  11:51 PM           322,296 eaglei_sutter_2024.csv
11/12/2026  11:52 PM           307,329 eaglei_sutter_2025.csv
11/12/2026  11:49 PM           354,838 eaglei_tehama_2021.csv
11/12/2026  11:50 PM           357,214 eaglei_tehama_2022.csv
11/12/2026  11:50 PM           380,882 eaglei_tehama_2023.csv
11/12/2026  11:51 PM           368,362 eaglei_tehama_2024.csv
11/12/2026  11:52 PM           296,197 eaglei_tehama_2025.csv
11/12/2026  11:49 PM           157,384 eaglei_trinity_2021.csv
11/12/2026  11:50 PM           130,754 eaglei_trinity_2022.csv
11/12/2026  11:50 PM           106,731 eaglei_trinity_2023.csv
11/12/2026  11:51 PM            81,376 eaglei_trinity_2024.csv
11/12/2026  11:52 PM            65,792 eaglei_trinity_2025.csv
11/12/2026  11:49 PM           578,643 eaglei_tulare_2021.csv
11/12/2026  11:50 PM           556,157 eaglei_tulare_2022.csv
11/12/2026  11:50 PM           615,189 eaglei_tulare_2023.csv
11/12/2026  11:51 PM           551,935 eaglei_tulare_2024.csv
11/12/2026  11:52 PM           494,083 eaglei_tulare_2025.csv
11/12/2026  11:49 PM           387,182 eaglei_tuolumne_2021.csv
11/12/2026  11:50 PM           341,987 eaglei_tuolumne_2022.csv
11/12/2026  11:50 PM           447,332 eaglei_tuolumne_2023.csv
11/12/2026  11:51 PM           309,258 eaglei_tuolumne_2024.csv
11/12/2026  11:52 PM           320,289 eaglei_tuolumne_2025.csv
11/12/2026  11:49 PM           463,615 eaglei_yolo_2021.csv
11/12/2026  11:50 PM           511,904 eaglei_yolo_2022.csv
11/12/2026  11:50 PM           551,161 eaglei_yolo_2023.csv
11/12/2026  11:51 PM           503,554 eaglei_yolo_2024.csv
11/12/2026  11:52 PM           470,231 eaglei_yolo_2025.csv
11/12/2026  11:49 PM           376,945 eaglei_yuba_2021.csv
11/12/2026  11:50 PM           358,498 eaglei_yuba_2022.csv
11/12/2026  11:50 PM           373,348 eaglei_yuba_2023.csv
11/12/2026  11:51 PM           328,414 eaglei_yuba_2024.csv
11/12/2026  11:52 PM           302,744 eaglei_yuba_2025.csv
11/09/2026  10:20 PM               174 empower_county.json
11/11/2026  04:34 PM               175 empower_county_harris.json
11/09/2026  10:20 PM             1,161 empower_zip.csv
11/11/2026  04:34 PM             2,969 empower_zip_harris.csv
11/10/2026  12:15 AM           156,319 weather.csv
11/11/2026  06:25 PM           104,280 weather_alameda_ti.csv
11/10/2026  08:41 AM           104,246 weather_contracosta.csv
11/11/2026  06:25 PM           104,391 weather_contracosta_ti.csv
11/11/2026  04:32 PM           105,227 weather_harris.csv
11/13/2026  12:12 AM           104,091 weather_kern_ti.csv
11/13/2026  12:12 AM           105,137 weather_marin_ti.csv
11/13/2026  12:13 AM           105,248 weather_monterey_ti.csv
11/13/2026  12:13 AM           104,007 weather_nevada_ti.csv
11/13/2026  12:14 AM           104,118 weather_placer_ti.csv
11/13/2026  12:14 AM           103,666 weather_plumas_ti.csv
11/13/2026  12:15 AM           104,206 weather_sacramento_ti.csv
11/13/2026  12:15 AM           105,301 weather_sanfrancisco_ti.csv
11/13/2026  12:16 AM           104,090 weather_sanjoaquin_ti.csv
11/13/2026  12:16 AM           105,269 weather_sanmateo_ti.csv
11/10/2026  08:41 AM           104,135 weather_santaclara.csv
11/11/2026  06:26 PM           105,069 weather_santaclara_ti.csv
11/13/2026  12:17 AM           105,348 weather_santacruz_ti.csv
11/13/2026  12:17 AM           104,161 weather_solano_ti.csv
11/10/2026  08:47 AM           103,864 weather_sonoma.csv
11/11/2026  06:26 PM           104,945 weather_sonoma_ti.csv
             297 File(s)    123,683,182 bytes
               2 Dir(s)  490,749,493,248 bytes free
 Volume in drive C is OS
 Volume Serial Number is 12E3-2930

 Directory of C:\Users\adity\Downloads\Presidential-AI-Challenge\data\live_log

11/13/2026  12:06 AM    <DIR>          .
11/12/2026  11:36 PM    <DIR>          ..
11/13/2026  02:37 AM             1,578 2026-11-12.json
11/13/2026  02:37 AM             5,356 2026-11-13.json
11/13/2026  12:06 AM             6,937 2026-11-14.json
               3 File(s)         13,871 bytes
               2 Dir(s)  490,749,493,248 bytes free

→ Read data/live_log/2026-11-14.json

$ .venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); import pandas as pd, numpy as np; from datetime import date, timedelta; import model as M; from config import FILES, PROC; from daily_log import _weather_history_path; today=date.today(); target=today+timedelta(days=1); wx=M.weather_df(_weather_history_path('alameda')); print('weather history ends:', wx.index.max()); g=M.add_features(M.daily_totals(FILES,'alameda').join(wx, how='outer')); g=g[~g.index.duplicated(keep='last')].sort_index(); row_t=g.loc[[pd.Timestamp(target)]] if pd.Timestamp(target) in g.index else None; print('target row in frame:', row_t is not None); print('non-NaN FEATS at target row:', row_t[M.FEATS].notna().sum().sum() if row_t is not None else 'n/a'); row_today=g.loc[[pd.Timestamp(today)]] if pd.Timestamp(today) in g.index else None; print('today row exists:', row_today is not None); print('non-NaN FEATS at today row:', row_today[M.FEATS].notna().sum().sum() if row_today is not None else 'n/a')"
weather history ends: 2025-12-31 00:00:00
target row in frame: False
non-NaN FEATS at target row: n/a
today row exists: False
non-NaN FEATS at today row: n/a



