@echo Off
Rem Outage Ahead - full reproduction in one command. Run from the repo root.
Rem Requires: .venv with requirements.txt installed; internet on first run.

if not exist .venv (
  echo creating .venv ...
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r requirements.txt
)

echo 1/4_data .......... pull EAGLE-I ^(^~1.3 GB each^) + emPOWER + tripod weather
.venv\Scripts\python.exe src\pull.py all
echo 2/4_counties ...... generalization battery: 3 more counties from cached national files
.venv\Scripts\python.exe src\pull.py counties
echo 3/4_model ......... era-anchored folds, tests, stress battery
.venv\Scripts\python.exe src\model.py
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe src\multi_county.py
.venv\Scripts\python.exe src\stress.py
echo 4/4_serve ......... dashboard on http://localhost:8501
.venv\Scripts\python.exe -m streamlit run src\app.py --server.headless true
