@echo off
rem Scheduled by Windows Task Scheduler (tasks "OutageAhead-*"). Usage: daily_log_task.bat morning|truth|score|publish
rem morning and score also rebuild the website data and push the log + docs/ (public proof of the live record).
cd /d "%~dp0.."
if "%1"=="morning" .venv\Scripts\python.exe src\daily_log.py --phase morning >> data\live_log\task.log 2>&1
if "%1"=="truth"   .venv\Scripts\python.exe src\daily_log.py --truth         >> data\live_log\task.log 2>&1
if "%1"=="score"   .venv\Scripts\python.exe src\daily_log.py --score         >> data\live_log\task.log 2>&1
if "%1"=="truth" goto :eof
.venv\Scripts\python.exe src\build_site.py >> data\live_log\task.log 2>&1
git add docs "data/live_log/*.json" >> data\live_log\task.log 2>&1
git diff --cached --quiet -- docs data/live_log && goto :eof
rem commit only these paths, so unrelated work in progress is never swept in
git commit -q -m "Daily log and website update (automatic)" -- docs data/live_log >> data\live_log\task.log 2>&1
git push -q origin HEAD:main >> data\live_log\task.log 2>&1
