# STATUS — what is done, next, blocked, and what waits on the user

Working through `WIN_PLAN.md` (**v4**) top to bottom. Gates: Part A Nov 14 · Part B Nov 24 ·
Part C Dec 1 · FEATURE FREEZE Dec 5 · PDF final Dec 12 · video Dec 16 · submit Dec 19.
Official hard gates, re-verified against the Guidebook (Oct 2026): **registration Dec 18,
5:00 pm ET**; **submission Dec 23, 5:00 pm ET**.

## Now (2026-12-01)

**Done today**
- [x] Overnight branch merged. 16-county expansion pre-registered (DECISIONS 2026-12-01) and built:
  per-county packs (5 measured, 11 baseline level; `report/county_packs.md`), where-to-check-first
  tables for all 16 (`report/where/`), app overview / picker / replay / live / where for all 16,
  `briefing --county`, daily log for 16.
- [x] Briefing schema-2 fix (it crashed with `KeyError` on the 11-13 and 11-14 logs); tests now use
  the real logs. Four dead one-off scripts removed (`peek.py`, `peek2.py`, `probe.py`, `diag.py`).
- [x] Docs brought to the current numbers (README, MODEL_CARD, DATA_CARD, STUDY_GUIDE, checklist).
- [x] PDF, video script and docs corrected after the strict audit (`.work/AUDIT.md`); the neighbor hook is
  removed and replaced with the real Feb 4-5, 2024 storm (28,382 customers out).
- Tests: `pytest tests --co -q` collects **112 tests in 17 files** (the older "64 passed" and
  "76" lines below are history).

**Only the student can do**
1. **Register by Dec 18, 2026, 5:00 pm ET.** The Team Leader (a teacher from the same school)
   does the registration and the submission (`.work/RULES_DIGEST.md` section 2).
2. Parent/guardian signs the youth consent form; the Team Leader signs the adult form.
3. Write the Team Leader's name and the role sentences into the PDF (the build fails until filled).
4. Record the 4-minute video and add its no-password link to the title page.
5. Decide: public repo and hosted demo, or not (`HOSTED_DEMO.md`; the PDF's reference #10).
6. Have a native Spanish speaker check the Spanish half of the briefing.
7. Approve the daily log run (a ~7:00 am task that writes only to `data/live_log/`).
8. Optional: a real, consented personal story could replace the Feb 2024 hook (no name, no address on screen).
9. Name the video recording, editing, caption and voice tools in the video credits (the PDF says the credits name them).
10. The PDF cites the repository as "private; available to judges on request". Decide public repo or not (item 5); if public, reword reference 10.

User testing is optional for the Standard Track; it is not in the scoring rubric
(`.work/RULES_DIGEST.md` section 4). Blocked item 5 below is no longer a requirement.

---

## Done (Nov 19 — Part C decided, PDF rebuilt around it)

- [x] **Guidebook read end to end** (27 pages, `guidebook.pdf`). New hard facts now in
  DECISIONS 2026-11-19: 8 required PDF sections, 12 pt, 10 + 1 pages, 4-minute video,
  Originality 10 pts is the **first tie-break**, SI Solution 20 the second, California gets two
  State Champions in High School Standard.
- [x] **Part C decided: triage reframe.** The project is a *briefing budget* (which days + which
  ZIPs), not a forecaster. PDF rebuilt around it (`src/build_pdf.py`).
- [x] **Headline corrected to a like-for-like comparison:** four counties, 50 held-out big days,
  ten-day budget: **42% vs 18%** for the warning feed at 80 vs 73 flags. The earlier "4.5x"
  figure from B7 was rejected as not like-for-like (warning baseline covers 5 of 12 counties).
- [x] **PDF now 10 pages, 0.63 MB, all fonts >= 12 pt**, headings exact; `final_check.py` fails
  only on the three intended placeholders (Team Leader, Team Leader role, video link).
- [x] **New sections:** per-county table (including the fact that Alameda is the weakest), a
  "where every number comes from" trace table, the honest null result, and the 13 November log
  anecdote (gust rule fired, model did not, truth agreed).
- [x] Tests green at the time: `pytest` 64 passed (now 111 collected, 2026-12-01).

## Done (Nov 13 — SI Challenge submission prep verified)

- [x] **Contest scraped + verified 2026-11-13** (orise.orau.gov + wdts.orau.gov portal):
  name "Presidential SI Challenge 2026-27"; registration opens Sep 15 / closes Dec 18 5:00pm ET;
  submission deadline Dec 23 5:00pm ET; portal `https://wdts.orau.gov/sichallenge/Account/Login`;
  rules, scoring guides (Standard Track rubric matches v4 plan exactly), requirements,
  deliverables, consent forms (youth + adult), and the email SI.Challenge@doe.gov; all URLs
  fetched and returned live content.
- [x] **PDF rebuild done** (`src/build_pdf.py`): title-page line now reads "Presidential SI
  Challenge 2026-27"; references updated to the SI site; PDF 11 pages, 0.92 MB, fonts ≥12 pt,
  headings exact — only Team-Leader + video placeholders fail `final_check.py`, as intended.
- [x] **SUBMISSION_CHECKLIST.md** — step-by-step for registration, countdown, video
  requirements, upload-before-submit, and the final-submit checklist; URLs verified.
- [x] **MEMORY.md** updated with official SI facts (portal URL, consent forms, deadlines,
  two CA champions rule). MEMORY.md keeps historical 2026 notes as "Presidential AI Challenge"
  raw filings (research/raw — historical sources, cited as-is).

## Done (Nov 13 — Part B2 LOCO verdict + B4 + B6 verification)

- [x] **B2 LOCO COMPLETE** (`src/b2_loco.py` → `report/one_model_16.json`): pooled catch 2025
  29%/42% (all16), 25%/36% (new12 clean), 41%/59% (4 original). Both years 39%/51%.
- [x] **B4 COMPLETE** (`src/b4_variants.py` → `report/b4_variants.json`): logistic shrink V1
  ties everywhere; rank-blend V3 ties the model; monotone-HGB V2 not available on this sklearn
  (recorded, not replaced); **no variant ships** (all McNemar p=1.0).
- [x] **B6 battery source VERIFIED** (Inogen/Zen-O/etc.): keep 4/8/12-hour duration labels;
  units differ by pulse setting; no battery-life claim will ship without naming the unit class.
- [x] **B7 pre-registered** (pre-reg + failure handling written before run): IEM outage from this
  IP recorded (MTR-only warning baseline for 5 of 12 counties; HNX/STO unavailable — never faked).
- [x] **Claims audit extended** to fairtest/B4/B2 (regenerated `claims_evidence.txt`).
- [x] **STUDY_GUIDE.md** written for the finals (60 true-false-proofed questions; user reads).
- [x] **IEM watchwarn.py outage** handled honestly: server serves only header-only responses in
  bursts; MTR office files (2021-2025) verified intact and used; STO/HNX marked not available.
- [x] **2026-11-13 scored** (snapshot: ALA 30/18/241/21/21 — calm day); 2026-11-14 logged; truth
  snapshots saved; log artifacts committed.
- [x] **B7 RUN + audit row (Nov 13):** real-forecast 12 clean counties 2024+2025; 127 pooled
  events; pooled bring as-written rule applied exactly — **frozen pack ships; pooled NOT adopted**;
  `report/b7.json`, `report/b7.md`, `fig_b7.png`, claims H1-H7.

## Done (Nov 12 — Part A2 same-day truth source, VERIFIED and scorer built)

- [x] **Cal OES "Power Outages by County" county layer VERIFIED** (public, no restrictions on
  use; ~15-min updates from PG&E/SCE/SDG&E/SMUD public maps; current-only). PG&E absent from
  ODIN today; EAGLE-I current file empty; PowerOutageTracker covers SCE only. MassOutage used
  as a read-only cross-check — identical numbers.
- [x] **`src/daily_log.py --truth` snapshot collector + `--score`** built and tested (4 new
  hermetic tests; pytest 64 passed). First snapshot saved: routine night, counts ALA 30 /
  CC 18 / SC 242 / SON 21. Hourly scheduling needs the user's approval.

## Done (Nov 12 — Part A1 live log, four counties, three flags)

- [x] **`src/daily_log.py` rewritten (schema 2):** all four counties, each with model flag
  (peak ≥ 10k; Alameda = frozen `model.pkl`; the other three = live-fit of the frozen design,
  clearly labeled not-the-product), NWS official-warning flag (api.weather.gov, wind/red-flag/
  fire-weather/severe-thunderstorm over the pre-registered zones, cover=target-day test, null
  + error string on failure — never faked), gust flag (≥50 km/h, never tuned). Atomic write,
  immutable per target; scoring path kept for Alameda only and still waits for a verified
  same-day source.
- [x] **Weather fallback built and honestly labeled** after the open-meteo live forecast host
  refused all connections at 22:49 PT (archive hosts fine). Fallback = NOAA NWS gridpoint
  forecast for today+target only, explicit unit conversion; per-county source recorded in file.
- [x] **2026-11-13 log issued** (22:59 PT): gusts 55–70, rain 24–50 mm; no warnings; gust rule
  YES ×4; model NO ×4. 8 hermetic tests; pytest 60 passed; stress ALL CLEAR.

## Done (Nov 12 — Part B1/B5 fair test)

- [x] **Part A3 PRE-REGISTERED** (DECISIONS 2026-11-12, tag `pre-part-b-2026-11-12` `d614dcd` — from an earlier local repo, not in this repo's history):
  four counties (Alameda/Contra Costa/Santa Clara/Sonoma), real `_previous_day1` previous-runs
  forecasts for test rows, observed-weather training, 2024 = development / 2025 = final pass,
  equal budgets 10/15/30/50 per county-year, methods = model / warning / gust ≥ 50 / logistic /
  persistence / climatology / warning-first pair, bootstrap + paired McNemar, B5
  warning-conditional tests, Part C decision rule fixed in advance. Same-day amendment dated
  before the rerun computed Spearman CI + pooled size baseline + the pair product.
- [x] **B1/B5 fair test RUN** (`src/fairtest.py` → `report/fairtest.json` +
  `report/fairtest.md` + `report/fig_fairtest.png`; 7 new hermetic tests):
  - **2024 development (33 events, k=30):** model 55%, logistic 58%, pair 58%, gust 42%,
    persistence 36%, warning 33% (19.5 flags available), climatology 3%.
    **Story 1 is FALSE by the pre-registered rule.**
  - Model − warning +21pp (CI [0.00, +0.42], p=0.092); model − logistic −3pp (p=1.0);
    **pair − warning +24pp (CI [+0.09, +0.39], 8:0, p=0.008)**; pair − model +3pp (p=1.0).
  - **B5 2024 (78 warning days, 11 events):** Spearman 0.34, 95% CI [0.10, 0.56] excludes 0;
    top third by model score held 8/11 events (73%) and 70% of warning-day customers;
    size MAE 5,514 vs 8,411 (pooled training warning-day mean) — ~34% closer.
  - **2025 final (already known, sanity check):** model 65%, gust 71%, warning 12%; n=17.
  - **Story 2 is the only candidate the 2024 evidence supports** — NOT declared; Part C waits
    for B2 (more counties) + B7 (clean held-out 2025). 2025 four-county labeled known, never
    used to choose. All numbers in `report/claims.md` Table D.

## Next (in WIN_PLAN order)

1. **A1 + A2 (done code; schedule waiting on user):** four-county live log issued for
   Nov 13/14; same-day Cal OES truth source VERIFIED; scorer built; Nov-13 scored.
   **User must still approve the ~7:00am log run + hourly truth snapshots.**
2. **B2 / B4 / B6 / B7 — ALL DONE and recorded:**
   - B2: 16 of 47 counties qualify (178/224 event days; 12 NEW are clean);
     LOCO 2025: 25%/36% clean; LOCO (pooled model) both years, k=10/k=30, 36%/47%; `report/one_model_16.json`.
   - B4: no variant ships (V1 ties logistic, V3 ties model, V2 unavailable; McNemar p = 1.0).
   - B6: battery source VERIFIED (Inogen/Zen-O/P2/NEXT); keep 4/8/12-hour labels.
   - **B7: RUN.** `report/b7.json` (+ `report/b7.md`, `fig_b7.png`). Real as-issued forecasts,
     both clean years, 127 events. Loco 45.7% (pooled model) / per-county 46.5% / logistic 37% / gust 32% /
     persistence 39% / warning 10% / climatology 7%. Loco−logistic +8.66pp (CI excl. 0, p=0.052,
     BELOW pre-registered 10pp bar); per-county−logistic +9.45pp (same story).
     Per the pre-registered rule, **the frozen four-county pack ships unchanged; the pooled
     model is reported "tested and not adopted".** No re-tuning, no new cuts.
3. ~~**Part C (waiting on user):** story choice — Story 1 is FALSE everywhere, Story 2 survives
   on the B5 warning-conditional evidence; Story 3 (honest non-win) is now a live rival.
   Table ready in `report/b7.md` + `report/part_c_agenda.md`.~~ **SUPERSEDED: Part C was decided on 2026-11-19** (triage layer / briefing budget; see DECISIONS).
4. ~~**Part D + Part E (blocked by C):** app + PDF rebuild + claim audit + judge reviews +
   video script + STUDY_GUIDE final pass — frozen until the story is picked.~~ **SUPERSEDED:** Part C is decided; the PDF was rebuilt on 11-19 and is being updated again now.

## Done (Nov 11 — Phase 2 started)

- [x] **2.0 protocol LOCKED** in DECISIONS.md (7 rules: same folds/threshold/baselines;
  frozen artifacts never re-run; keep only if held-out improves; quotes gated on 2.8;
  perfect-weather vs real-forecast labeled; VERIFY before external sources; tests+stress
  to close). Committed `e88d370` (earlier local repo; not in this repo's history).
- [x] **2.8 calibration COMPLETE** (`src/calibration.py` → calibration.json + reliability.png;
  9 hermetic tests): quote gate **FAILED** — Brier model 0.0223 vs climatology 0.0155 vs
  persistence 0.0146 (BSS −0.44); p≥0.9 days were storms 2/8 pooled (2/2 in 2024, 0/6 in
  2025). **Probability quotes REMOVED** from PDF, video script, app (relabeled "alert
  score"), daily-log prints; claims rows C1-C7 added, F1 RESOLVED. Quantile size-ranges
  also FAILED (coverage 66-69%, pinball loses to global baseline on 2025, quantile
  crossing) → killed per protocol. PDF rebuilt: 9 pages (QA render clean, calibration
  paragraph + Next-Steps swap added; the pending "behavior tests" wording edit is in).
- [x] **VERIFY round (partial):** Open-Meteo Historical Forecast API VERIFIED (archive
  ~2021+, GFS 2021-03-23/HRRR 2018/NBM 2024-10-08; free non-commercial ≤10k calls/day,
  CC-BY 4.0 attribution) → **2.1 is GO**. IEM VTEC archive VERIFIED (public domain,
  attribution requested, alerts back to 2008/2005) → **2.4 is GO**. CPUC/PG&E PSPS reports
  + ORNL OpenEnergy Hub PSPS dataset located → 2.6 (terms check pending).
- [x] **2.2 lead time COMPLETE** (`src/leadtime.py` → leadtime.json + fig_leadtime.png; 4
  tests): frozen folds with weather moved 1/2/3/5 nights ahead; lead-1 byte-identical to
  frozen (protocol guard passed). Pooled top-30: model 36%→27%→27%→36% (≈4× climatology at
  5 nights); persistence collapses 27→9→0→0; alert layer 18→27→27→27. PDF rebuilt with the
  chart; claims.md C8-C10; DECISIONS entry. pytest 28 passed.
- [x] **3.2 emPOWER-vs-census audit COMPLETE** (`src/empower_audit.py` → empower_audit.csv
  + empower_audit.json; 2 tests): ACS 2024 5-year via Census Reporter's keyless API (the
  direct ACS API requires a key). ZIP layer only (9,194 devices / 1,756 O2 / 272,791
  beneficiaries vs county 9,447/1,808 — layers never mix). ZCTA 94604 excluded (no
  published estimate — not imputed). Flags for HHS: low devices-per-beneficiary
  94613/94618/94706/94707/94720, high 94603/94621, low Medicare penetration 94710/94720;
  O2 second view top-5 = 94544/94541/94587/94536/94605 (3 of 5 overlap). ~1/3 of non-inst
  65+ have a disability. Audit enters the PDF at the Phase-5 rebuild (10-page cap).
- [x] **3.4 daily briefing COMPLETE** (`src/briefing.py` → report/briefing_2026-11-12.html;
  4 tests): one printable page per logged forecast, EN+ES, fixed template, **no LLM**.
  Lead-time line (36%/36% top-30 at 1/5 nights), plain-words reasons, similar past days
  (3 nearest by standardized gust+dry streak; 2026-11-12 issue: all quiet days — no
  invented storm), top-5 ZIPs (9,194 label kept), limits, sources. ES section ships
  marked BORRADOR SIN REVISIÓN — **user task: native Spanish checker** before public use;
  English is controlling. pytest 34 passed, stress ALL CLEAR.
- [x] **3.6 one-command new county COMPLETE** (`src/run_county.py --fips 48201 --name
  harris`): cached national EAGLE-I re-filter + rule-based weather tripod (Census
  Gazetteer internal point ±0.35° — public domain, VERIFIED; no hand-picking) + emPOWER
  county/ZIP pulls (Harris: 673,929 beneficiaries / 23,638 devices / 4,364 O2; 130 ZIP
  rows) + frozen folds, zero re-tuning → report/county_harris_metrics.json. Outside-
  California result: 41/40 events, catch30 44%/35%, catch10 17%/18%, MAE 28,883 (one
  1.66M-customer derecho day, as-is) / 4,335 (2025). pytest 37 passed.
- [x] **2.4 better baselines COMPLETE** (`src/baselines.py` → baselines.json): official-
  warning baseline ties the model (4/11 = 36% issue-day; landing-day 73% but a night
  late); model+alert union = 6/11 (55%); gust≥50 rule 7/11 at 47-51 flagged days/yr;
  logistic regression 50%/67% (ties 2024, beats model in 2025, n=3 indicative). The
  model's edge is magnitude + lead time + duration, not recall. pytest 40 passed,
  stress ALL CLEAR.
- [x] **2.1 real as-issued forecast test COMPLETE** (`src/realforecast.py` →
  realforecast.json + fig_leadtime_real.png): Open-Meteo Previous Runs (Jan 2024+,
  CC-BY 4.0, guard-verified bit-identical folds). Pooled top-30 with the real forecast:
  27% at 1-3 nights, 18% at 5 nights (= climatology — no edge that far out; the
  perfect-weather 36% headline is measured to drop 9pp at 1n and 18pp at 5n). Per-year:
  2024 37.5/37.5/37.5/25; 2025 33/0/33/0. The PDF at the final rebuild must quote both
  perfect-weather and real-forecast numbers side by side (it currently caveats "perfect
  weather is an upper bound" — now it has the real one too). pytest 43 passed.
- [x] **2.7 weather vs non-weather storm days COMPLETE** (`src/weathersplit.py` →
  weathersplit.json): 9 of 11 hold-out events are wind-driven (landing-day gust ≥40
  km/h; rule fixed, not tuned). Watchlist catches 5 of the 9 (2024 4/6, 2025 1/3);
  0 of the 2 calm days (Jan 11 25.6 km/h — tripod gap; Mar 31 31.7 — grid-ops).
  Non-weather causes out of scope, quantified (18% of the hold-out). pytest 43
  passed (no new tests — pure labeling script, assertions live in the artifact note).
- [x] **2.9 recency weighting FAILED; drift warning added** (`src/recency.py` →
  recency.json): no variant improves held-out catch (B2/B3/C vs frozen, which
  reproduces metrics.json exactly). Frozen design stands; 2025 difficulty is a
  data problem, not a weighting problem. App now warns fold-over-fold: typical
  error 1.76×→2.21× the median day (+25%). pytest 43 passed.
- [x] **2.6 PSPS watch head COMPLETE — head FAILS; PSPS stays a stated limit**
  (`src/psps_head.py` → psps_head.json; CPUC Survey123 layer public, VERIFIED):
  171 rows; 35 de-energized PGE events 2018-2025. Head can't beat the app's hand
  rule (2024 top-5 = 3 hits/16; AP 0.25 vs hand rule 5/16 at 113 flagged days; 2025
  dominated by the Jun 2025 35-day window's 44 days). Head NOT adopted; dry-streak/
  gust heuristic stays, labeled as heuristic. **Attribution finding: 2 of 11
  hold-out events are PG&E-declared PSPS days** (Jul 2-3 2024 landing Jul 3 12,014;
  Nov 5-8 2024 landing Nov 6 13,380). Neighbor hook = user decision with this
  evidence attached. pytest 45 passed.
- [x] **2.10 explain each forecast COMPLETE** (`src/explain.py` →
  explanations.json): script-written top-3 drivers, verified on known storms
  (Feb 3/Dec 13/Jul 2/Aug 11 all named correctly; Jan 11 & Mar 31 gaps stay
  silent — no fake story). Similar-days panel already ships in the briefing.
  pytest 45 passed.
- [x] **2.5 signals ablation COMPLETE** (`src/signals.py` → signals.json): heat/
  warm-night flat, leaf flat, alerts (known-at-issue) → pooled catch30 36.4→45.5%
  (+1 event; per-fold flat). D kept in the ablation as a marginal confirmed
  signal; NOT promoted into the frozen design mid-cycle. Caught + fixed a
  post-issue-time leakage in the first alert feature (naive 2025 1/3→2/3 —
  retracted, never quoted). pytest 45 passed.
- [x] **2.3 one model for many counties COMPLETE** (`src/one_model.py` →
  one_model.json): 4 PG&E-dominant counties, internal-point tripod rule (no
  hand-picking), scaled share-of-customers target, leakage-safe county features.
  LOCO (a county the model never saw): alameda 45.5% / contracosta 66.7% /
  santaclara 61.1% / sonoma 40.0% (pooled ≈52%) vs per-county frozen 41.7/50/
  65/70 (mean ≈57%). Santa Clara + Sonoma keep per-county; Alameda + Contra Costa
  lean pooled — mixed verdict, frozen artifacts stand; pooled model is a documented
  alternative, no county ships it without its own fold. pytest 43 passed.
- [x] **2.11 more test years COMPLETE** (`src/more_test_years.py` →
  more_test_years.json): 2022 joins as supplementary evidence (same reporting
  era: 10 events, catch30 40%, MAE 2,088). 2023 EXCLUDED — the transition file
  (column renamed `sum`, rows added); its 16 "events" cannot be verified against
  a stable era (catch30 37.5% reported, not adopted). Frozen 2024/2025 headline
  unchanged. pytest 43 passed.
- [x] claims_check.py extended with the 2.8 section; claims_evidence.txt regenerated.

## Done (Nov 10-11, Phase 1)

- [x] Read WIN_PLAN.md end to end + required files; verified P2/P6 in code (`model.py:202-210`,
  `model.py:50`); safe base tagged `pre-phase1-2026-11-10`.
- [x] **Item 1.1** two-layer truth + perfect-weather wording in build_pdf.py, figures.py,
  pdf-skeleton, video-script, app.py (rank #2→#3 + fillna), README, MODEL_CARD, IDEAS.md, and
  ALL ~24 false sentences in outreach_list.md + interview-kit check. Repo grep clean.
- [x] Figures regenerated; PDF rebuilt; `qa_pdf.py` 9 pages; pages 1-8 visually verified
  (three mid-review catches on p3/p7 fixed and rebuilt).
- [x] **Item 1.2** claim audit: `src/claims_check.py` → `report/claims_evidence.txt`;
  `report/claims.md` = one row per factual sentence in PDF + video (A1-A54, B1-B19) +
  conventions (issue-day vs storm-day; 9,447 vs 9,194; pooled vs per-fold vs frozen; two
  medians; km/h). Catches FIXED: dates (Dec 14/Jan 12/Feb 4-5 landings, "Flagged evening"
  header), 99.3%→99.1%, row counts 242,470 / 162,154, cadence wording, video "9,447 people"
  → "9,447 devices", test-count made count-free. Guiding question verified verbatim.
  Flag rows: neighbor hook (user), ref #10 repo-publicity (user), probability quotes
  (pending 2.8 calibration).
- [x] **Item 1.3** live log: `src/daily_log.py` (mirrors app live path; immutable JSON per
  target date; atomic write; `--score` stub; weather_only disclosure). First prediction
  logged for **2026-11-12** (issued 2026-11-11 00:14: peak 1,215 · prob 0.00% · Moderate ·
  gust 39 km/h · dry 9d). `.gitignore` re-includes `data/live_log/` (git timestamps each
  prediction). Scheduled task = user approval below.
- [x] **Item 1.6** `src/bay_stats.py` → `report/bay_stats.json` + `bay_events.csv`:
  pooled-by-events 4 counties × 2 folds, 50 storm events. Watchlist 44%/64% top-10/30
  (CI 30-58 / 50-76) vs persistence 34%/38%, climatology 4%/10%, detection 38%/52%.
  Convention guard: reconstructed Alameda hits == metrics.json hit_days.
- [x] **Item 1.7** in the same file: bootstrap CIs (10,000 draws, seed 0); paired sign test
  vs persistence top-30: 17 vs 4, **p=0.0072**; false-alarm side (240 top-30 flags: 32 storm +
  32 near-miss ≥5k = 27% useful); cost view (15 flags catch half; 90 catch 76%; 80% not
  reached — honest Phase-2 story); Alameda frozen headline CI 36% [9-64].
- [x] **Item 1.5** `src/duration.py` → `report/duration.json`: run-labels at N=500 (holes
  break runs, count as neither; start-day credit; midnight-crossing runs OK); dur4 107 ev
  (model 9/30 vs pers 7, clim 3), dur8 30 (3/3), dur12 14 (2 vs 0); at N=10k nothing
  sustains ≥4h (spike finding); customer-hours MAE model 6,735 vs **persistence 5,902**
  (model does NOT beat it — stated). H=4/8/12 until battery-duration source lands.
- [x] Tests: `pytest tests -q` → **15 passed** (10 pipeline + 5 new `test_duration.py`);
  `src/stress.py` → **ALL CLEAR**.
- [x] Docs updated: DECISIONS.md (+5 dated entries), README (pooled + duration + live-log
  sections), MODEL_CARD (headline + duration + counts), claims.md (A51/F4 resolved +
  Phase-1 additions P1-P10 pre-audited).

## Next (order per plan)

- [x] ~~2.1 real-forecast test~~ DONE Nov 11 — the perfect-weather number now sits next to
  the measured real-forecast one (27%/18%) in the claims ledger and the Phase-5 PDF plan.
- [x] **2.7 weather vs non-weather** DONE Nov 11 — 9 of 11 hold-out events are
  wind-driven; watchlist catches 5 of them; the 2 calm misses are named (tripod gap,
  grid-ops). Non-weather stays out of scope by design.
- [x] 2.10 similar-days reasons panel DONE (explanations.json + briefing).
- [x] **3.5 app upgrades COMPLETE** (`src/app.py` + `src/replay_packs.py`): county ×
  year replay picker (4 counties × 2 years; frozen-fold packs committed, no retraining
  on load); first-screen "How to read" / "What this cannot do" panels; lead-time
  outlook panel; reasons panel; demo mode (no network); Okabe-Ito palette; text labels
  everywhere. Verified headlessly with Streamlit AppTest (8 states, zero exceptions);
  claims.md C53-C55. A 30-second human eyeball (`streamlit run`) recommended before
  judges see it.
- [x] **3.7 public release pack (prepare only) COMPLETE**: MIT LICENSE (code only),
  DATA_CARD.md (sources/licenses/masking, all script-written), REPRODUCE.md (two
  commands → 45 tests + stress), HOSTED_DEMO.md (3 options incl. Streamlit Cloud;
  NOTHING published), requirements.txt completed + PDF toolchain; tracked-file scan:
  zero secrets. claims.md C56.
- [x] **3.1 scope limit WRITTEN** (README + app truthful): no public below-county
  outage history → emPOWER ZIP list = measured demand, never predicted risk;
- [x] **3.3 gap map COMPLETE (honest form)**: no public site list exists → app ships
  pointer panel to official live sources (2-1-1 / 833-342-5211, acgov.org heat
  resources, PG&E PSPS page) **plus a real distance table** — nearest named library and
  fire station for the top-5 device ZIPs, haversine from Census 2023 ZCTA internal
  points; OSM (ODbL) verified; labeled "not AI, not an official cooling-center list".
  Briefing EN+ES prints it. ZCTA 94604 absent (no centroid). claims.md C59-C61.
- [x] **ZIP-city correction COMPLETE**: 94541/94542 = Hayward, 94587 = Union City
  (sweep across PDF/video/outreach/IDEAS/briefing/pdf-skeleton/zip_priority.csv —
  relabel via `fix_home_zip.py`, all other fields byte-identical); Tri-Valley = **1,020
  devices, 11.1%** (best rank #7); PDF rebuilt (10pp, QA clean).
- [ ] Phase 3 remaining: ~~3.1 scope line~~ DONE (README/app); ~~3.3 gap map~~ DONE as
  honest limit (pointer panel).
- [ ] Phase 4/5 items: PDF final integration at the Phase-5 rebuild (leadtime fig +
  real-forecast numbers), video final edit, outreach send, user-blocked tasks.
- [ ] PDF integration of P1-P10 + C rows at the Phase-3/5 rebuild — claims rows pre-audited.
- [ ] Item 1.4 snapshot collector once the sub-county feed VERIFY lands.

## Blocked (waiting on user)

1. **Register now** (hard deadline Dec 18, 5pm ET) + confirm the adult Team Leader and
   permission forms.
2. **Approve the daily scheduled run** for the live log: a daily task (suggest ~7:00am local)
   running `.venv\Scripts\python.exe src\daily_log.py --phase morning`. It only writes files in
   `data\live_log\` and reads public weather. Approve so the log gets calendar time — every
   day it doesn't run is a lost storm-season proof point.
3. **Send the outreach emails** (drafts in `outreach/outreach_list.md` are fully updated to
   the honest two-layer wording + correct dates; re-skim before sending) and reviewer requests.
4. ~~Confirm the video-hook neighbor~~ RESOLVED 2026-12-01: the neighbor hook is removed everywhere
   (unconfirmed, no consent). The hook is the real Feb 4-5, 2024 storm. A real consented story is optional.
5. **Usability test** with 3-5 people (4.2) — optional for the Standard Track (not in the rubric).
6. Decide on public repository / hosted demo (3.7; ref #10 in the PDF says "github/Outage-Ahead"
   — if the repo stays private, that reference gets reworded).
7. **Spanish checker for the 3.4 daily briefing** — the briefing ships in EN+ES; a native
   Spanish reader must approve the Spanish text before it ships.

## VERIFY queue (agent-side)

- **Same-day county outage counts** — now doubles as the live-log scorer (`--score` waits on
  it): utility public outage page / state feed / EAGLE-I current. Terms must allow.
- Public sub-county outage feed (city/ZIP) for item 1.4 snapshot collection.
- ~~Open-Meteo historical forecast archive (2.1)~~ VERIFIED Nov 11: archive ~2021+ (GFS
  2021-03-23, HRRR 2018-01-01, NBM 2024-10-08); free non-commercial ≤10k calls/day; CC-BY 4.0,
  attribution required. Next: pull and run the 2.1 experiment.
- ~~Census 2023 Gazetteer county internal points (3.6)~~ VERIFIED Nov 11: www2.census.gov,
  public domain, 138 KB, tab-separated with INTPTLAT/INTPTLONG.
- ~~Past-alerts archive (2.4)~~ VERIFIED Nov 11: IEM VTEC archive, public domain, attribution
  requested, WWA alerts back to 2008/2005, shapefile/API download. Next: pull Alameda alerts.
- **PSPS record terms check (2.6)** — ORNL OpenEnergy Hub "California PSPS Events" (CPUC
  source) + CPUC dashboard located; licence/terms of the hub layer still to confirm.
- **Battery-duration source for 1.5** (concentrators/ventilators) — picks the real H.
- Exact required PDF headings vs `research/raw/orise_orau_gov_*_rules_html.txt` before the
  Phase 5 rebuild.
