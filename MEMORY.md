# Presidential AI / SI Challenge — Outage Ahead (Aditya, senior, Pleasanton CA)

**Decisions locked (Nov 10, 2026):** Standard Track · solo · next-day outage prediction for
Alameda County × HHS emPOWER ZIP priority. Lead-pipe idea is DEAD for Pleasanton; rail / bills
/ wildfire / speech / 311-flood ideas killed earlier.

**Locked since Nov 12-13 (v4):** WIN_PLAN v4 is the sole plan (Parts A–E, story chosen from
the fair test at Part C, FEATURE FREEZE Dec 5). Part B protocol + B7 pre-registration + the
fair-test amendment are committed. A1/A2 done (four-county live log + Cal OES same-day truth
source + scorer). B2 audited (47 candidates → 16 qualify, 178/224 event-days; 12 NEW counties
are clean). B2 LOCO on new counties: 25%/36% (2025) — recorded as-is. B4: NO variant ships
(V1 ties logistic, V3 ties model, V2 monotone unavailable). Fair-test headline: **Story 1
FALSE** (model 55% vs logistic 58% 2024). **Story 2 candidate** on 2024: Spearman 0.34 CI
[0.10, 0.56]; top third 8/11 (73%); size MAE 5,514 vs 8,411. Pair beats warning (+24pp,
p=0.008); ties model on recall. 2025 four-county column is already known (labeled); B7 (one
clean final test on the 12 new counties with real day-1 forecasts + warnings) is done — per
the pre-registered rule, the pooled model ships only on a ≥10pp win over EVERY strong baseline
with CI excluding 0; it does not ship (loco+8.66pp / per-county+9.45pp) — pooled is
"tested and not adopted"; the frozen pack stays.

**Contest facts verified 2026-11-13 on official pages:**
- Official name: **Presidential SI Challenge 2026-27** (the 2026 competition was branded
  "SI/AI" — "Presidential" branding shifted to "Super Intelligence (SI) Challenge" for 2026-27;
  the scoring rubric is documented exactly in MEMORY notes: Standard Track —
  Objective 10 / SI Solution 20 / Research 15 / Safety 10 / Process&Learning 15 /
  Use+Validation 10 / Originality 10 / Video 10; SI Solution = second tiebreak, Originality/
  creativity = first tiebreak. See https://orise.orau.gov/si-challenge/resources/scoring-guides.html).
- Registration opens 2026-09-15; **closes 2026-12-18 5:00pm ET**; submission deadline 2026-12-23
  5:00pm ET. No-password video link on the title page is required. 100% original content after
  Aug 1, 2026.
- Official submission portal: https://wdts.orau.gov/sichallenge/Account/Login
- Consent PDFs (youth + adult) verified downloaded on 2026-11-13 (216 KB + 147 KB)
- Scoring Guides live at orise.orau.gov/si-challenge/resources/scoring-guides.html
- CA gets two State Champions per track/category; California is in the West region
- California High School Standard Track route: 1–4 students + Team Leader (teacher or approved
  community-group leader); Team Leader 21+, US citizen/national/LPR; student same requirements.
- En-queue order for the submission tasks: see SUBMISSION_CHECKLIST.md (verified site-wide,
  all links return 200s 2026-11-13). Contact mailbox: SI.Challenge@doe.gov.
- Judge-facing rule edit pass: "Presidential AI Challenge 2026-27" → **Presidential SI
  Challenge 2026-27** everywhere (internal raw research files stay unchanged — they are
  historical sources with their original names, cited as-is).

## The frozen design (do not re-open without cause)

- **Two-layer truth (locked Nov 10-11):** the AI answers WHEN (next-day county peak + storm-day
  watchlist); measured HHS emPOWER device counts answer WHERE (static ZIP ranking, no model
  output). Hold-out tests use observed next-day weather = perfect-weather assumption, disclosed
  everywhere; catch rates are an upper bound.
- **Watchlist = impact-ranked** (regression head `predicted`); detection = `clf` (full feats) +
  `clfw` (weather-only, cold-start safety). Bake-off artifact: `src/rankops.py`— wait, spelled
  `src/rankopts.py`. prob-blends lose to impact ranking; ranks-averaging destroys signal.
- **Era-anchored folds:** TEST_YEARS=(2024,2025); each fold trains ONLY on year-3..year-1
  (2024←2021–23, 2025←2022–24) because EAGLE-I per-utility coverage changed ~2023.
- **Knowledge horizon:** row t uses outages through END of day t (peak_lag0 = today's final) +
  tomorrow's weather forecast only. Target = peak(t+1) on a true daily calendar (holes stay
  NaN; rolling windows use min_periods=1 so holes can't cascade NaN).
- **Weather = 3-station tripod** (Pleasanton/Oakland/Fremont county-max) — single inland point
  under-reported ridge wind (Jan 2024 AR: gust 26 → 15,741 out).
- **Storm threshold = 10,000 customers out.** catch10/catch30 headline + climatology +
  persistence baselines + det10/30 detection crosscheck. 5k sensitivity stays appendix-only.
- **Honest misses documented:** hit/missed_days in metrics.json; events.py names the why:
  cold-start storms, calm-weather grid-ops events (2023-02-18: 55,724 out, gust 24), and 2025
  grid-hardening regime change (Dec 2025 storm 6.7k under the line).
- **DATE CONVENTION (locked Nov 11):** internal labels are ISSUE days (evening the forecast was
  issued); the storm lands the NEXT day. Judge-facing prose names the storm day (Feb 4-5, Jan
  12, Dec 14, Nov 6, Mar 14, Apr 1, Jul 3 2024; Feb 13-14, Aug 12 2025) and says "flagged the
  evening before" where the evening matters. metrics.json hit/miss dates stay issue-day.

## FINAL frozen metrics (report/metrics.json)

pooled: catch10 0.273 · catch30 0.364 vs climatology 0.0/0.091 · persistence 0.182/0.273 ·
det10/30 0.182 · MAE 1,644 · RMSE 2,800 · 11 storm days · hit_days=2024-02-03/04, 07-02,
12-13; missed=2024-01-11/03-13/03-31/11-05 + 2025-02-12/02-13/08-11 (ALL ISSUE-DAY LABELS).
2024 alone 0.5/0.5. risk_scale=[764, 2125]. NOTE: pooled catch30 co-ranks 2025's ~11k events
against 2024's 20k+ (parsed per-year for the honest per-year story in the PDF).

## Phase-1 additions (Nov 11; sources: bay_stats.json, duration.json, live_log/)

- **Pooled-by-events 4-county headline** (`src/bay_stats.py`, guard-verified vs metrics.json):
  50 storm events, each fold flags its own top-k — watchlist 44%/64% top-10/30 (CI 30-58 /
  50-76) vs persistence 34%/38%, climatology 4%/10%, detection 38%/52%; paired sign test vs
  persistence top-30: 17 vs 4, p=0.0072; false alarms: 240 top-30 flags → 32 storm + 32
  near-miss (27% useful); cost: 15 flags catch half, 90 catch 76%, 80% unreachable. Alameda
  frozen CI: 36% [9-64]. THIRD framing label: pooled-by-events ≠ per-fold-mean ≠ frozen
  pooled-rank; never mix silently.
- **Duration/harm** (`src/duration.py`): labels at N=500 (holes break runs = neither; start-day
  credit): dur4 107 ev (model 9/30 vs pers 7, clim 3), dur8 30 (3/3), dur12 14 (2 vs 0). At
  N=10k nothing sustains ≥4h (spike profile; longest 3.75h Feb 4 2024) — harm lives in the
  ≥500 tail (32.75h). Customer-hours: persistence WINS (5,902 vs 6,735) — stated, Phase-2 idea.
- **Live log** (`src/daily_log.py`, immutable JSON per target in data/live_log/, git-timestamped
  via .gitignore exception): first entry forecast for 2026-11-12 issued 2026-11-11 00:14
  (1,215 peak · 0.00% · Moderate). Scoring waits on a verified same-day source (--score).
- **Claims audit** (`report/claims.md` + claims_evidence.txt): A1-A54 + B1-B19 rows checked;
  conventions section; P1-P10 pre-audited Phase-1 additions. Flags left: neighbor hook (user),
  ref #10 repo-publicity (user), probability quotes (gated by 2.8 calibration). Tests 15/15,
  stress ALL CLEAR.

## Phase-2 additions (Nov 11; source: calibration.json)

- **ALERT SCORE ≠ PROBABILITY (frozen wording rule).** Experiment 2.8 (`src/calibration.py`
  → report/calibration.json + reliability.png) FAILED the quote gate: pooled Brier model
  0.0223 vs climatology 0.0155 vs two-cell persistence 0.0146 (BSS −0.44); days the alert
  layer scored ≥0.9 were actual storm days 2/8 (pooled; 2/2 in 2024, 0/6 in 2025). Every raw
  probability quote (94.7%, 99.1%) is REMOVED from judge-facing copy; app says "alert score";
  judge-facing quantities are ranks + measured catch rates. Measured catch rates ("18.2%
  detection") stay — they are observed frequencies. Never reintroduce chance phrasing.
- **Quantile size-ranges KILLED** (keep-only-if-held-out-improves): coverage 66%/69% vs 80%
  target, event coverage 25%/0%, q90 reached storm scale on 37.5%/0% of event days, pinball
  model 600.2/478.8 vs trivial global-quantile baseline 613.1/460.9, quantile crossing seen
  (2025-02-12: q50 > q90). Ranges stay out until something beats the history baseline.
- **Lead time** (`src/leadtime.py` → leadtime.json + fig_leadtime.png, 4 hermetic tests):
  frozen folds with the weather block moved 1/2/3/5 nights ahead; lead-1 frame asserted
  byte-identical to `add_features()` and lead-1 pooled catch == frozen headline (36%).
  Pooled top-30: model 36%→27%→27%→36%; alert layer 18%→27%→27%→27%; climatology flat
  9%; persistence 27%→9%→0%→0%. n=11 → the 2-3n dip is within noise; the LEVEL is the
  finding. Chart in the PDF (results page). 2025 honesty: 1/3 in-year, 0 at pooled 2n.
- **2.4 better baselines** (`src/baselines.py` → baselines.json, 3 tests): official-warning
  baseline (IEM VTEC, public domain) on issue-days = **36% pooled — statistical tie with
  the model's top-30** (2024 3/8 vs 4/8; 2025 1/3 = 1/3). Landing-day = 73% (8/11) — a
  night late. 55 issue-days flagged of 727; union model+alert = 6/11 (55%); double-misses
  Jan 11/Mar 31/Aug 11 2024+2025 (PSPS/low-wind). Gust≥50 rule = 7/11 pooled at 47-51
  flagged days/yr; logistic regression = 50%/67% (2024/2025; 2025 > model, n=3, indicative).
  Model's edge = magnitude, lead time, duration — not raw recall.
- **2.1 real as-issued forecasts** (`src/realforecast.py` → realforecast.json +
  fig_leadtime_real.png): with the Previous Runs archive (CC-BY 4.0, Jan 2024+), test-year
  rows scored on the forecast that existed the evening before: pooled top-30 **27% at
  1-3 nights, 18% at 5 nights = climatology** (no edge that far out; perfect-weather 36%
  was the disclosed upper bound). Within-year: 2024 37.5/37.5/37.5/25; 2025 33/0/33/0.
  Fold guard: fold_real(observed frame) == frozen folds, bit-identical. Training stays
  observed (archive starts Jan 2024 — stated limit).
- **2.7 weather vs non-weather storm days** (`src/weathersplit.py` → weathersplit.json):
  landing-day gust ≥ 40 km/h (fixed rule, not tuned) labels 9 of 11 hold-out events
  wind-driven (2024 6 — 42.8–105.8 km/h; 2025 3 — 45.0–78.5). Watchlist catches 5 of 9
  (2024 4/6, 2025 1/3); 0 of the 2 calm days (Jan 11 25.6 km/h, tripod gap; Mar 31 31.7
  km/h, grid-ops). Non-weather causes out of scope, quantified: 18% of the hold-out.
- **2.9 recency weighting FAILED** (`src/recency.py` → recency.json): boost ×2/×3 on the
  freshest training year and a year-index feature — none improves held-out catch (A
  reproduces metrics.json exactly; B2 catch10 27→18; B3 catch30 36→27; C flat). Frozen
  design stands; 2025's difficulty is a data problem, not a weighting problem. **App drift
  warning added** (replay tab): typical error 1.76×→2.21× median day (2024→2025, +25%).
- **2.5 signals ablated** (`src/signals.py` → signals.json): B heat/warm-night flat,
  C leaf-season flat, D alerts **known at issue time** = pooled catch30 36.4→45.5% (+1
  event) — per-fold flat. D stays in the ablation as a confirmed marginal signal; NOT
  promoted into the frozen design mid-cycle (promotion is a re-freeze decision for the
  final build). Integrity catch: the first alert feature counted post-issue-time alerts
  (naive 2025 1/3→2/3) — re-specified to known-at-issue; the inflated number is quotable
  nowhere. Wind direction through a tripod refused (a max of directions is not a
  direction); lightning skipped (no reachable public archive).
- **2.6 PSPS head FAILED** (`src/psps_head.py` → psps_head.json): CPUC Survey123 layer
  (171 rows; 35 de-energized PGE events 2018-2025; public) pulled. Head can't beat the
  app's hand rule (2024: top-5 = 3 hits/16 window days, AP 0.25 vs hand rule 5/16 at 113
  flagged days; 2025 dominated by the Jun 2025 35-day record's 44 window days). Head NOT
  adopted; hand rule stays a labeled heuristic; PSPS stays a stated limit. **Attribution
  finding:** 2 of 11 hold-out events are PG&E-declared PSPS days — Jul 2-3 2024 (landing
  Jul 3, 12,014 out) and Nov 5-8 2024 (landing Nov 6, 13,380 out).
- **2.10 per-day reasons** (`src/explain.py` → explanations.json): script-written top-3
  drivers for the 11 hold-out storm days, verified against known storms (Feb 3 gust
  106 km/h +5.3σ; Dec 13 wet-ground +6.7σ; Jul 2 41°C +3.0σ; Aug 11 2025 PSPS-pattern
  +5.5σ); the 2 honest gaps produce NO fake story (Jan 11 2024 — no striking driver;
  Mar 31 2024 — seasonality only). Similar-days panel shipped in the briefing (3.4).
- **3.5 app upgrades COMPLETE** (`src/app.py` + `src/replay_packs.py` → 8 packs): county ×
  year picker (4 counties × 2 hold-out years; frozen-fold packs, no retraining on load);
  first-screen "How to read this" + "What this cannot do" panels; lead-time outlook panel
  (perfect-weather vs climatology/persistence + real-forecast 27%/18%); "Why these days
  were flagged" (explanations.json, fixed templates); demo-mode checkbox (no network
  calls); Okabe-Ito colorblind-safe accent; every chart/badge carries text labels.
  Verified headlessly via Streamlit AppTest (8 states, zero exceptions).
- **3.7 release pack COMPLETE (prepare only)**: MIT LICENSE (code only), DATA_CARD.md
  (sources/licenses/masking; every number script-written), REPRODUCE.md (two commands →
  full tests + stress), HOSTED_DEMO.md (3 host options; nothing published),
  requirements.txt pinned + PDF toolchain added; tracked-file secrets scan = zero hits.
  Publishing (repo/hosted demo) stays the user's decision.
- **3.1 / 3.3 resolved**: 3.1 — no public below-county history; emPOWER ZIP list = demand
  ranking only. 3.3 — no public site list exists; app ships official pointers (2-1-1,
  acgov.org heat resources, PG&E) + a distance table (named library/fire station per
  top ZIP, haversine from Census internal points, OSM ODbL) labeled "not AI, not an
  official cooling site". Briefing EN+ES prints it. ZCTA 94604 absent (no centroid).
- **ZIP-city correction (Nov 11)**: 94541/94542 are Hayward; 94587 is Union City;
  Tri-Valley = 94550/94551/94566/94568/94586 = 1,020 devices (11.1%), best rank #7.
  `fix_home_zip.py` relabels zip_priority.csv (all other fields byte-identical);
  PDF/outreach/video/etc. fixed; figures + PDF rebuilt.
- **2.3 one model for many counties** (`src/one_model.py` → one_model.json): 4 PG&E-dominant
  counties, internal-point tripod rule (never hand-picked), share-of-customers scaled
  target (customers from the 2024 EAGLE-I snapshot), leakage-safe usual_log. LOCO catch30:
  alameda 45.5% / contracosta 66.7% / santaclara 61.1% / sonoma 40.0% (vs per-county frozen
  41.7/50/65/70; pooled LOCO ≈ 52%). Santa Clara + Sonoma keep per-county; Alameda + Contra
  Costa lean pooled (mixed). Frozen per-county artifacts stand; pooled model reported as a
  documented alternative — no county ships it without its own fold verification.
- **2.11 more test years** (`src/more_test_years.py` → more_test_years.json): 2022 (same
  reporting era): 10 events, catch30 40%, MAE 2,088 — clean extra evidence. 2023 EXCLUDED
  (transition file: column renamed `sum`, rows added — 16 "events" unverifiable against a
  stable era; catch30 37.5% reported, not adopted). Frozen 2024/2025 headline unchanged.
- **VERIFY results (recorded):** Open-Meteo Historical Forecast API — archive ~2021+ (GFS
  2021-03-23, HRRR 2018-01-01, NBM 2024-10-08); free non-commercial ≤10k calls/day, CC-BY 4.0
  with attribution → 2.1 is GO. IEM (Iowa St.) VTEC warning archive — public domain,
  attribution requested, WWA alerts back to 2008/2005 → 2.4 is GO. CPUC/PG&E PSPS reports +
  ORNL OpenEnergy Hub machine-readable PSPS dataset located (terms check pending) → 2.6.
- Tests 24/24 (15 pipeline/duration + 9 calibration), stress ALL CLEAR.

## Phase-3 additions (Nov 11; source: empower_audit.json)

- **Who the emPOWER counts miss (item 3.2):** `src/empower_audit.py` — 48 ZCTAs joined to
  ACS 2024 5-year via Census Reporter's keyless API (the direct ACS API now requires a
  key; "Missing Key" page confirmed Nov 11). ZIP layer only: 9,194 devices / 1,756 O2 /
  272,791 beneficiaries (county headline stays 9,447 / 1,808, Nov 2026 county file —
  layers never mix). ZCTA 94604 excluded — no published estimate, not imputed.
- **Flags for HHS follow-up:** low devices-per-beneficiary (<0.75× median 32.57/1k
  Medicare) = 94613 / 94618 / 94706 / 94707 / 94720; high (>1.33×) = 94603 / 94621;
  low Medicare penetration of ACS 65+ = 94710 / 94720 (median 1.10, >100% expected —
  Medicare covers disabled <65). O2 second view top-5: 94544 / 94541 / 94587 / 94536 /
  94605 (3 of 5 overlap the devices top-5). ~23-38% of non-institutionalized 65+ have a
  disability by ZIP; 19% of devices are home oxygen. Audit only — no count is adjusted.
- **Harris County TX generalization probe (item 3.6, Nov 11):** same frozen design end-to-end
  via `src/run_county.py` — 41/40 events ≥10k (2024/2025), catch30 44%/35%, catch10 17%/18%,
  MAE 28,883 (2024, dominated by one 1.66M-customer derecho day — reported as-is) / 4,335
  (2025). emPOWER pulled in-command: 673,929 beneficiaries / 23,638 devices / 4,364 O2; ZIP
  layer 130 rows. Weather tripod rule: Census Gazetteer internal point ±0.35° — fixed rule,
  never hand-picked.
- **Daily briefing (item 3.4, Nov 11):** `src/briefing.py` → report/briefing_<date>.html —
  one page, EN+ES, fixed template, NO LLM. Lead-time line from leadtime.json; similar
  past days = 3 nearest by standardized gust + dry streak (deterministic, documented);
  2026-11-12 issue: risk Moderate, 1,215 peak, similar days all quiet (no invented storm).
  ES section ships marked BORRADOR SIN REVISIÓN — native Spanish checker required (owner:
  user). Charge sites absent until 3.3 VERIFies a public source.

## Completion loop status (Nov 10, 2026)

- [x] model frozen + tests: 10/10 pass (`pytest tests -q`, hermetic)
- [x] stress: ALL CLEAR (`src/stress.py`) — dead-weather feed, missing test year, all-quiet
  world, mid-storm cutoff, extreme/NaN pack inference survive; timing: features 0.2 s,
  both folds 16 s
- [x] bugs the stress caught and fixed: clfw was fed FEATS instead of WFEATS in app live tab
  (sklearn name mismatch crash); app.py had positional [1] on datetime Series (KeyError);
  set_page_config wrong kwargs; calendar holes now min_periods=1 (no NaN cascade);
  fold() guards for empty test year + drops all-NaN training columns
- [x] app browser-tested: all 3 tabs render with real content (replay metrics 27/36/11/1644;
  live ⚪/🟡 badge + tomorrow weather; ZIP table with Tri-Valley highlight)
- [x] README rewritten (tests, stress, design paragraph, honesty table)
- [x] report/*.md: {{NUMBER}} / {{DATE}} placeholders filled from metrics.json Nov 10 (pdf-skeleton + video-script: pooled 2024+2025 hold-out, 27/36% catch, 0/9.1% climatology, MAE 1,644 / RMSE 2,800, 11 storm days, replay = Feb 3-4 2024 AR); title page set (Aditya · Foothill High School · Pleasanton, CA · solo, Standard Track)
- [x] multi-county battery Nov 10: frozen pipeline re-run on Contra Costa / Santa Clara / Sonoma
  from cached national EAGLE-I files (src/pull.py counties + src/multi_county.py) →
  report/multi_county.json; per-fold-mean catch10/30: CC 40/50, SC 50/65, SO 35/70 vs
  climatology ~0, persistence 20-45, det10/30 30/30-45/55. FRAMING RULE: pooled vs
  mean-of-folds must never be mixed silently (alameda 27/36 pooled vs 25/42 per-fold).
- [x] app polish Nov 10: PSPS advisory (dry streak >=7 AND gust >=40 km/h, conditional not
  always-on), 7-day watch strip (outlook, not prediction), Tri-Valley card (county 9,194
  devices / TV 1,020 = 11.1% / best rank #7 — 1-based fix had the right rank for the wrong set;
  the set itself was wrong (94541/94542 are Hayward) — corrected Nov 11); browser content-verified
  all 3 tabs
- [x] repro pack Nov 10: requirements.txt (pandas 3.1.1/numpy 2.5.4/sklearn 1.9.1/streamlit
  1.67.0/pytest 9.2.0), run_all.bat (venv -> pull all+counties -> model -> pytest ->
  multi_county -> stress -> serve), MODEL_CARD.md
- [x] drafts carry the generalization evidence: pdf-skeleton p5 (per-fold table + zero
  re-tuning line, pooled-vs-fold caveat), video beat 5 (It already travels... up to 70%);
  stale Poisson wording purged from both (frozen = 3-head HistGB, squared-error reg head)
- [x] IDEAS.md: 6-week plan reset to remaining-work (user: register this week, send 3
  interview emails; PDF assembly; video); section 5b = documented fallback (LEAD-tool
  energy-burden x heat-health days, data-verified, NOT started on purpose; the real hedge
  is the multi-county battery)
- [x] user: register (hard Dec 18 5pm ET), send outreach emails, then PDF assembly + video
- [x] PDF BUILT Nov 10: report/Outage_Ahead_submission.pdf (all mandated headings verbatim;
  every number from artifacts; figures F1 fig_architecture / F2 pred_vs_actual / F3 fig_zip /
  F4 fig_importance / shot_live cropped; F5 related-work + failure-mode tables as real tables).
  Build chain: src/figures.py -> src/shots.py -> src/build_pdf.py (reportlab) -> src/qa_pdf.py QA.
  fold() now also returns usable/usable_w (schema test updated; 10/10 green after).
- [x] PDF humanized Nov 10: zero em-dashes (was ~20), "deliberately narrow" purged, caption
  template ("Takeaway:") varied per figure, First/Second/Third scaffolding dropped, and the
  FALSE claim that informational interviews were "running" replaced with the true one (emails
  drafted, sending alongside this work, replies are the real test). Voice docstring in
  build_pdf.py records the rules. Numbers untouched (checked against metrics.json).
  Final: 8 pages = title + 7 content (leading 15.0/spaceAfter 6.5 pulled the spilled
  references back onto p8; "(page 4)" cross-reference re-verified against the reflow).
- [x] App UI modernized Nov 10: .streamlit/config.toml theme (warm paper bg, amber accent)
  + CSS block in app.py (chrome hidden, metric cards, restyled tabs); microcopy rewritten in
  the same human voice; metric labels shortened so cards don't ellipsis. shots.py replay
  settle 25s -> 60s (cold server made the fold miss the old window).
- [x] Outreach research + list Nov 10: outreach/outreach_list.md = 28 real, individually
  verified contacts (names/titles checked on official pages or rosters; no guessed emails,
  no-email entries give the verified public channel), each with a custom email. Highlights:
  Pleasanton Leo Lopez + Michele Crose; county OES Brentt Blaser (bblaser@acgov.org) + PHEP
  Ron Seitz; Oakland Jessica Feil (jfeil@oaklandca.gov); LPFD cert@lpfire.org; HHS
  empower@hhs.gov; ORNL doi_support@ornl.gov; UC Berkeley dcal@berkeley.edu; Stanford
  ram.rajagopal@stanford.edu; Pleasanton Weekly editor@pleasantonweekly.com. Send plan is
  inside the file. (Pleasanton-TX trap documented: croberson@pleasantontx.gov is WRONG city.)
- [ ] user: register (hard Dec 18 5pm ET), send the outreach_list.md emails (drafts ready),
  record video from report/video-script.md (shot_replay/shot_zip PNGs ready as footage)
- [x] Phase 1 items 1.1/1.2/1.3/1.5/1.6/1.7 done Nov 11 (1.4 waits on a sub-county feed):
  wording sweep + claim audit + live log started + pooled 4-county stats + duration targets;
  tests 15/15, stress ALL CLEAR; DECISIONS/STATUS/README/MODEL_CARD/claims.md all current
- [x] two-layer + perfect-weather wording applied to every judge-facing surface (item 1.1);
  miss table re-dated to landing days with "Flagged evening" header (Nov 11)
- [x] video script corrected Nov 10-11: 99.1% (was 99.3), rank-2 line, Feb 4-5 landings,
  "issued Feb 3-4" badge, 9,447 devices (was "people")
- [ ] user: approve the daily 7:00am scheduled run of src/daily_log.py --phase morning

## Practical notes

- Windows cmd inline `python -c ...` is fragile — always write real .py files.
- `pytest` must run from repo root (src on path via tests shim).
- Streamlit shows "File change → Rerun" after edits; judge demos should start from a fresh run.
- km/h everywhere (Open-Meteo default); weather.csv = API column names, model.py renames.
- ZIP 94588 absent from public emPOWER table (documented); masked counts 1–10 shown as ≥11.
- Contest: register by Dec 18, 2026 5pm ET; submit PDF (≤10pp) + ≤4-min video by Dec 23, 2026.
