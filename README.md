# Outage Ahead ⚡ — a briefing budget for power-outage planning (16 California counties)

Outage Ahead is a **triage layer**, not a forecaster. It takes the warning a county already
gets and turns it into a ranked, budgeted watchlist: *which days* to brief on (a fixed number of
flagged days) and *where* to check first (a measured list of ZIP codes with the most
electricity-dependent Medicare residents). Advisory only.

## Where the project stands (2026-12-01)

**Headline (decided in Part C, 2026-11-19; `DECISIONS.md`).** On four Bay-Area counties
(Alameda, Contra Costa, Santa Clara, Sonoma), 50 held-out big days (2024 + 2025), with real
as-issued forecasts and a ten-day budget per county-year, the model catches **42% (21 of 50)**
against **18% (9 of 50)** for the official warning feed. The model flags 80 days, the warning
feed 73 (`report/fairtest.json`, `report/fairtest.md`). 2024 was the development year and the 2025
half was seen in earlier work, so this four-county test is a sanity check and not a clean test
(the clean tests are B7 and the 16-county packs). The model does **not** beat a logistic
regression on the same features (2024, k=30: 55% vs 58%, p=1.0).

**Transfer test on 12 new counties (B7, `report/b7.md`).** 127 big days, 2024 + 2025, as-issued
forecasts, 30-day budget: pooled model (leave-one-county-out) 45.7%, per-county model 46.5%,
persistence 38.6%, logistic 37.0%, gust rule 32.3%, climatology 7.1%. The pre-registered bar
for adopting the pooled model was +10 points over logistic with a paired CI that excludes 0.
It got +8.66 (pooled) and +9.45 (per-county). **Result: tested and not adopted.** The frozen
four-county pack ships unchanged. The warning baseline exists for only 5 of those 12 counties
(10.2%), so it is not compared like for like and the old "4.5x warnings" figure is not used.

**16-county coverage (pre-registered 2026-12-01; `DECISIONS.md`, `report/county_packs.md`).**
The rule was written after the pooled 12-county B7 result was known and before the 16 county packs were built. The 16-county table reuses the four headline counties (re-scored on the uniform weather setup), so only the 12 others are a clean transfer test. The 16 counties that passed
the B2 rule are: Alameda, Contra Costa, Kern, Marin, Monterey, Nevada, Placer, Plumas,
Sacramento, San Francisco, San Joaquin, San Mateo, Santa Clara, Santa Cruz, Solano, Sonoma.
Each county gets the same frozen design, trained on its own earlier years. The label rule was
also fixed in advance: a county whose held-out k=30 catch is not above persistence, or that has
fewer than 8 held-out events, is labeled **"baseline level — rely on the official warning
feed"** (the app now shows it as "baseline level — use official alerts", because the warning feed was measured in only some of these counties). Result: **5 measured** (Sacramento, San Mateo, Santa Clara, Santa Cruz, Sonoma) and
**11 baseline level**. Nothing is hidden: every county has a card with its events, k=10 and
k=30 catch, a 95% bootstrap CI, and persistence and warning baselines beside it.
The 31 other PG&E counties are named in the app as "too few past outage days to measure
(0-4 in 2024-25)".

**Why Alameda is "baseline level" here but part of the headline.** Alameda has 11 held-out
events. Under the uniform county-pack test it catches 3 of 11 (27.3%, CI 0.0-54.5) at both k=10
and k=30, the same as persistence (27.3%), so the rule labels it baseline level. The headline is
different: it pools four counties (50 events) at k=10 and uses the earlier fair-test setup
(hand-picked three-point weather tripod; the packs use a rule-based three-point tripod around each county's internal point). The two setups are not expected to match
(`report/county_packs.md`, cross-check table). Alameda is the weakest county in the headline too.

**Where to check first, for all 16 counties.** `src/pull_where.py` writes, per county, an
emPOWER ZIP priority table and a table of the nearest named library and fire station for the
top-5 device ZIPs (`report/where/`, summary in `report/where/summary.json`; emPOWER data date
2026-11-09). These are measured device counts and distances. They are **not** a predicted
risk and **not** an official cooling-center list.

**What the app does now (`src/app.py`, four tabs):** *Overview* (a county picker, a map and a
table with every county's label in words), *Replay the hold-out years* (any county with a pack,
2024 or 2025, no retraining on load), *Live 48-hour demo* (real forecast, weather-only, says
so), *Who needs help first* (the ZIP list and the nearest-site table). Demo mode needs no
internet. `src/briefing.py --county` renders a printable EN/ES briefing; `src/daily_log.py`
logs tomorrow's prediction for 16 counties.

**Honest limits.** The headline "ten days" are the year's ten highest scores, ranked after the year ends (the same rule for every baseline), so 42% measures how well the score orders days, not live alerts. The pre-registered fixed-in-advance line (`src/prospective.py`, `report/prospective.md`) gives, at k=10: 22 of 50 (44%, Wilson 31%-58%) on 87 flags, against 21 of 50 (42%) ranked after the fact; warning feed 13 of 50 on 111 flags. 16 counties: 65 of 177 (37%) on 380 flags vs 60 of 177 after the fact. The live app's Low/Moderate/High cut-offs have not been scored. Hold-out counts are small (many counties have 4-18 events), so the CIs are
wide. Training weather is observed, live weather is a forecast. With the as-issued forecast, Alameda's 5-night lead time equals climatology (18%); the
36% at 5 nights with observed weather is not a forecast result. No probability is quoted (calibration failed). EAGLE-I ends 2025-12-31, so
live mode is weather-only. The old Alameda-only headline below ("36% of 11 storm days") is kept
as history: it used perfect next-day weather and is an upper bound.

- **Data:** [EAGLE-I](https://eagle-i.doe.gov) county outage archive (2018–2025 daily frame) ·
  [HHS emPOWER](https://empowerprogram.hhs.gov/empowermap) ZIP-level electricity-dependent
  Medicare counts · Open-Meteo weather (gridded model data: archive = reanalysis, forecast and
  previous-runs = its default model blend; not station readings) at a 3-point county tripod
  (Alameda: Pleasanton / Oakland / Fremont)
- **Who it's for:** county emergency managers / public-health planners (advisory only — it is
  **not** a life-safety tool and contains no personal data)
- **Contest:** Presidential SI Challenge 2026-27, Standard Track, one student (a teacher from the same school is the Team Leader)
- See `IDEAS.md` for the full research, rubric mapping, and the honest "what exists" list.


## Website

`docs/` is a static website for families and judges: type a ZIP to see your county's label, device count, nearest library and fire station, and a printable checklist; a 16-county map; the latest saved forecast; and the honest results. Every number comes from `report/` via `src/build_site.py` (tested in `tests/test_site.py`). Deploy steps: `HOSTED_DEMO.md`.

## AI tools used (disclosure)

Claude Code with Anthropic Claude models. Claude Opus planned, directed and reviewed the work.
Claude Sonnet sub-agents wrote most of the 2026-12-01 code, analysis and text. Claude Haiku wrote
the iterations of the overnight loop (22-23 November 2026; `.overnight/run-log.txt` shows every
free-model attempt in that loop timed out or errored, and Haiku was the quota fallback). DeepSeek
V4.1 Flash, run through OpenCode, wrote the briefing schema-2 fix (commit `d69ef9e`), the
printable checklist pages (`src/checklist.py`) and the app accessibility and hosted-demo changes
(run logs and prompts in `report/ai_logs/`). Claude Opus built the website in `docs/`. Other free OpenCode models (Inkling 2 Small,
GLM 5.3 Flash, MiniMax M3.1 Flash) were tried and produced no work that was used. The student
chose the question, data, rules and metrics, directed the work, read the result files and decided
what each claim could say. Every number is produced by a script in this repository and checked by
`src/claims_check.py` and `tests/test_pdf_claims.py`. The repository is public (github.com/AdityaGaur77/SI-challenge-26)
and the website is live at https://adityagaur77.github.io/SI-challenge-26/.

## Quickstart

```bat
.venv\Scripts\python.exe src\pull.py all      :: EAGLE-I + emPOWER + 3-point weather, idempotent
.venv\Scripts\python.exe src\model.py         :: era-anchored hold-out folds (2024, 2025) -> metrics + charts + model.pkl
.venv\Scripts\python.exe -m pytest tests -q   :: 112 hermetic tests across 17 files
.venv\Scripts\python.exe src\stress.py        :: adversarial battery: dead feeds, empty years, extremes
.venv\Scripts\python.exe -m streamlit run src\app.py   :: overview (16 counties) / replay / live demo / ZIP priorities / demo mode (no internet)
```

Everything caches into `data\`; delete `data\processed\` to force a re-pull.

## Repo map

| path | role |
|---|---|
| `src/config.py` | one place for paths, FIPS, URLs, WX_POINTS, the 10,000-customer storm threshold |
| `src/pull.py`   | stdlib-only downloader + filter (safe to run before numpy exists) |
| `src/model.py`  | features → 3-head ensemble (impact reg + 2 storm classifiers) → folds → metrics |
| `src/app.py`    | Streamlit dashboard: overview (16 counties), replay (frozen-fold packs, no retraining on load), live demo, ZIP priorities, demo mode (no internet) |
| `src/county_packs.py` | per-county packs for the 16 B2 counties on as-issued forecasts; writes `report/county_packs.{json,md}` and `src/packs/` |
| `src/packs/` | per-county replay and live packs (`<county>_2024.pkl`, `_2025.pkl`, `_live.pkl`) |
| `src/pull_where.py` | emPOWER ZIP priority + nearest library / fire station tables for 16 counties → `report/where/` |
| `src/replay_{county}_{year}.pkl` | Replay packs: per-county frozen-fold scoring frames (8 files, ~18 KB each) |
| `src/events.py` | per-event rank diagnostic (the "what did we miss and why" table) |
| `src/rankopts.py` | ranker bake-off artifact (impact-ranking vs probability blends) |
| `src/stress.py` | adversarial battery (dead weather feed, thin history, NaN inference, timing) |
| `src/figures.py` | PDF figures: F1 architecture, F3 ZIP bars, F4 per-fold permutation importance |
| `src/shots.py` | headless app screenshots for the PDF (playwright, works with no visible browser) |
| `src/build_pdf.py` | assembles `report/Outage_Ahead_submission.pdf` (needs `pip install reportlab`) |
| `src/qa_pdf.py` | renders the built PDF to PNGs + prints the page count (needs `pip install pypdf pypdfium2`) |
| `src/daily_log.py` | daily live log: tomorrow's prediction for 16 counties, timestamped before the day |
| `src/net.py` | shared HTTP fetch with retry/backoff (used by app and daily log) |
| `tests/` | 112 hermetic tests in 17 files (`test_core.py` is the frozen-pipeline core) |
| `DATA_CARD.md` | sources, licenses, masking promises, known gaps (nothing hand-typed) |
| `REPRODUCE.md` | "reproduce in 10 minutes" — the exact commands |
| `HOSTED_DEMO.md` | the hosted-demo plan (prepare only; user decides) |
| `LICENSE` | MIT for code; third-party data keeps its own terms (see DATA_CARD.md) |
| `report/`       | metrics.json, fairtest.*, b7.*, county_packs.*, where/ (16 counties), pred_vs_actual.png, zip_priority.csv, stress.json |
| `data/raw`      | untouched EAGLE-I year files (~1.3 GB each) |
| `outreach/`     | `outreach_list.md`: 28 verified contacts, one custom email each + send plan; `interview-kit.md`: one-page brief, feedback form, usability protocol, reviewer request, no-reply wording; `replies.md`: reply log |

## The design, in one paragraph

Each fold predicts a held-out year with a model trained **only on the three
reporting-comparable EAGLE-I years before it** (2024 ← 2021–23, 2025 ← 2022–24), because
per-utility coverage changed ~2023. A row issued at end of day *t* uses outages through end of
day *t* plus tomorrow's weather (never the future beyond that). In the hold-out tests that
weather is the observed record of what actually happened — a perfect-weather assumption, so
catch rates are an upper bound; with the as-issued forecast the old Alameda-only headline
falls to 27% pooled (1-3 nights) and 18% at 5 nights (item 2.1, `report/realforecast.json`);
live mode uses a real forecast too. The daily frame is a true calendar so an EAGLE-I data hole can never
silently pair a target with the wrong day. The watchlist ranks days by **expected impact**
(regression head); a full-features storm classifier and a weather-only classifier (cold-start
safety) form the detection layer. **Scope limit, stated plainly:** EAGLE-I publishes outage
counts at county level only — no public history exists below county granularity, so the tool
cannot rank individual neighborhoods by historical outages; the ZIP list is ranked by measured
emPOWER device counts (the *where*), not by estimated outage risk (which does not exist in
public data). A real sub-county risk share is the day a county shares its circuit-level history.
The same limit applies to the charging-site gap map (3.3): no machine-readable public list of
charging sites exists for Alameda County, so the app ships a pointer to the official live lists
and does not fabricate one.

## History: the original Alameda headline (perfect weather, upper bound)

Kept for the record. The current headline is at the top of this file.

Most county-days have small background outages, so "accuracy" is meaningless padding.
Headline = **storm-day catch**: of the ≥10,000-customer-out days in a held-out year, what share
the top-10 / top-30 ranked days actually contain — against a month-of-year climatology baseline
and a persistence ("yesterday was bad") baseline. Final frozen numbers (see `report/metrics.json`):

| metric | model | climatology | persistence |
|---|---|---|---|
| top-10 catch | 27.3% | 0.0% | 18.2% |
| top-30 catch | 36.4% | 9.1% | 27.3% |
| 2024 alone | 50/50% | 0/12.5% | 25/25% |

**Every county in its own right** — the same frozen pipeline (no re-tuning), era-anchored folds
and 10,000-customer threshold, run on three more Bay-Area counties re-filtered from the same
cached national EAGLE-I files (per-fold mean of the 2024 + 2025 catches; `src/multi_county.py`
→ `report/multi_county.json`):

| county | events (≥10k) | caught | catch10 / catch30 | det10 / det30 | climatology10/30 | persist10/30 | MAE | max peak |
|---|---|---|---|---|---|---|---|---|
| Alameda | 11 | 5 | 25% / 42% | 12% / 25% | 0% / 6% | 29% / 29% | 1,644 | 28,382 |
| Contra Costa | 6 | 5 | 40% / 50% | 30% / 30% | 0% / 0% | 20% / 20% | 1,604 | 41,219 |
| Santa Clara | 18 | 12 | 50% / 65% | 42% / 60% | 0% / 6% | 34% / 45% | 1,965 | 145,840 |
| Sonoma | 15 | 10 | 35% / 70% | 45% / 55% | 0% / 0% | 40% / 40% | 1,166 | 51,885 |

Climatology is ~zero everywhere (storms are rare in every county), and the impact-ranked
watchlist beats persistence in three of four counties — Alameda, the smallest and hardest
event set, ties it on top-10; that's disclosed rather than hidden. (The pooled Alameda
headline above uses one ranking over both years; this table averages the two folds — both
methods are stated wherever a number appears.)

**Pooled across all four counties** (`src/bay_stats.py` → `report/bay_stats.json`; POOLED-BY-
EVENTS convention: each fold flags its own top-k, headline = sum(caught)/sum(events) over the
50 storm events of 4 counties × 2 folds): watchlist **44% top-10 (CI 30–58%) / 64% top-30
(CI 50–76%)** vs persistence 34%/38%, climatology 4%/10%; paired sign test vs persistence at
top-30: 17 model-only vs 4 persistence-only wins, **p = 0.0072**. False-alarm side (observed weather): of 240
top-30 flag-days, 64 were storms or ≥5,000 near-misses (27%). Cost view: **15 flagged days
catch half** of all pooled storms; 90 catch 76%; 80% is not reached even at 90 flags — the
misses are the cold-start and grid-ops days (Phase-2 targets). Alameda's own frozen headline
carries a wide CI (36%, CI 9–64%) — 11 events; the pooled number is the stable one.

`missed_days` in metrics.json lists every storm day we missed; `src/events.py` prints why
(cold-start, calm-weather grid-ops events, and 2025's grid-hardening regime change are the
three named causes — stated, not hidden).

## Fair test — real as-issued forecasts, every method, equal budgets (Nov 12; see DECISIONS)

The perfect-weather numbers above are an upper bound. The **fair test** (`src/fairtest.py`,
pre-registered in DECISIONS before it ran, machine output `report/fairtest.json`, human summary
`report/fairtest.md`; protocol: real `_previous_day1` forecasts for test rows, observed-weather
training rows, era-anchored folds, four counties, budgets 10/15/30/50 flags/county-year, pooled
event catch + bootstrap CIs + paired McNemar) is the canonical evidence:

| method (2024 dev, k=30, 33 events) | caught | catch (CI) |
|---|---|---|
| model | 18 | **55% (36–73%)** |
| logistic regression (same features) | 19 | 58% (42–76%) |
| pair: warning first, model orders/fills | 19 | 58% (39–73%) |
| gust rule (≥50 km/h) | 14 | 42% (27–61%) |
| persistence ("yesterday was bad") | 12 | 36% (21–55%) |
| official weather warnings | 11 | 33% (18–52%) |
| month-of-year climatology | 1 | 3% (0–9%) |

**Story 1 (the model beats warnings and the gust rule at equal budget with real forecasts) is
FALSE.** The model does not beat logistic regression (−3pp, p=1.0). **Story 2** (warnings say
when; the model ranks and sizes) is supported on the development year: Spearman 0.34 (95% CI
[0.10, 0.56]) between model score and actual peak on warning days; the top third by model score
held 8/11 warning-day storm events (73%) and 70% of warning-day customers; model size MAE 5,514
vs 8,411 for the warning-day average (~34% closer). The pair beats the official warning baseline
decisively (+24pp, CI [+0.09, +0.39], p = 0.008). 2025 (four counties, already known — labeled):
model 65% CI [0.41, 0.88] vs gust 71%, warning 12%. All four-county 2025 numbers and the 11-event
sample size are stated with the numbers. No probability quotes anywhere — calibration FAILED.

## Duration + harm (new Nov 11)

`src/duration.py` → `report/duration.json` adds two targets the plan asked for, on the same
folds/features/baselines. "Long outage day" = ≥500 customers out continuously (samples ≤15 min
apart; a data hole **breaks** a run and counts as neither outage time nor zero; 4/8/12 h until
a battery-duration source lands). Labels at N=500: dur4 107 events — model 9/30 top-30 catch
vs persistence 7, climatology 3; dur8 30 events — model 3/3; dur12 14 — model 2 vs 0. At the
storm level N=10,000 nothing sustains ≥4 h (longest 3.75 h) — big days are spikes; the lasting
harm lives in the ≥500 tail (Feb 4 2024: 32.75 h). Customer-hours/day (harm measure): the
model does **not** beat persistence yet (MAE 6,735 vs 5,902) — stated.

## Live prediction log (started Nov 11)

`src/daily_log.py` ran daily from a Windows scheduled task (turned off on 2026-12-14 to freeze the record for judging), predicts **tomorrow**
from the real Open-Meteo forecast (NWS gridpoint fallback), and writes one immutable JSON per target date to
`data/live_log/` (git-timestamped before the day it predicts). Live mode is weather-only while
the public archive ends 2025-12-31 — the log says so in writing. `--score` fills in actuals
once a verified same-day county-outage source exists (VERIFY queue). First entry: forecast
for 2026-11-12 issued 2026-11-11 00:14 (peak 1,215 · Moderate).

## Run it in a new county (Nov 11)

`python src/run_county.py --fips 48201 --name harris` re-filters the cached national
EAGLE-I files (no new downloads), pulls a rule-based weather tripod (Census Gazetteer
internal point ±0.35°, no hand-picking), pulls HHS emPOWER county + ZIP tables (scoped
filenames — Alameda's frozen files are never touched), runs the same frozen folds, and
writes its own `report/county_<tag>_metrics.json`. Harris County TX (CenterPoint) ran
end-to-end: 81 events over the two hold-out years, 44%/35% top-30 catch (2024/2025),
zero re-tuning — the method is not Bay-Area-specific.

## Daily briefing (Nov 11)

`src/briefing.py` renders one printable page per logged forecast (`report/briefing_<date>.html`):
tomorrow's risk level + hold-out range, the 1/5-night lead-time outlook, plain-words reasons,
the three most similar recorded days and what happened to them, the top-5 emPOWER ZIP list,
and the limits — in English and Spanish. **No language model writes any sentence**; the template
is fixed and every number comes from a script-written artifact. The Spanish half is a draft
pending a native speaker's review (English is the controlling text). The nearest-past-days match
is deliberately simple and documented (standardized next-day gust + dry-streak), not learned.
