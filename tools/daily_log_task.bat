@echo off
rem Scheduled by Windows Task Scheduler (tasks "OutageAhead-*"). Usage: daily_log_task.bat morning|truth|score
cd /d "%~dp0.."
if "%1"=="morning" .venv\Scripts\python.exe src\daily_log.py --phase morning >> data\live_log\task.log 2>&1
if "%1"=="truth"   .venv\Scripts\python.exe src\daily_log.py --truth         >> data\live_log\task.log 2>&1
if "%1"=="score"   .venv\Scripts\python.exe src\daily_log.py --score         >> data\live_log\task.log 2>&1
