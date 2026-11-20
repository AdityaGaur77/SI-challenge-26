# Presidential SI Challenge 2026-27 — RESEARCH + LOCKED PROJECT

Version 3, November 9, 2026. Raw scraped pages are in `research\raw\`.

**What changed in v3:** the lead-pipe idea is dead for Pleasanton (the city's own EPA filing says so). The power-outage idea is no longer generic — it is now built for Alameda County with real numbers I pulled live from the HHS emPOWER API, plus a corrected "what already exists" list (the old one was too rosy), and a working code repo has started in this folder.

## 1. The locked decision

**Project: "Outage Ahead" — a next-day county outage forecast (when), paired with a measured emPOWER device-count ranking of ZIP codes (where), for Alameda County emergency planners.** *(two-layer wording updated Nov 10, 2026 — the ZIP list is measured device counts, not model output)*

One-line pitch: *Before the storm hits, this tool tells Alameda County's emergency managers how many customers are likely to be out tomorrow county-wide, flags the storm days worth watching, and hands them the county's measured list of which neighborhoods have the most residents on powered medical equipment.*

- Standard Track, solo (3 of 4 recent 9-12/middle national champions were solo entries).
- Data: 100% public. EAGLE-I (DOE/ORNL), emPOWER (HHS), NOAA weather (via Open-Meteo). No personal records anywhere.
- Official guiding question (verbatim from orise.orau.gov): *"Electricity demand is forecast to soar in the coming years. How can SI technologies be used to help strengthen the nation's electric grid?"*
- Why this survives the "who else did it" question: everything out there either notifies *enrolled* individuals after an event (utilities), cross-references data *during* an event (HHS's own job aids train emergency managers to do that mid-emergency), or is a *research paper* not a tool (NSF-funded ALERT team at Texas A&M, NYU hurricane dashboard). Nothing public pairs a *next-day forecast* (when) with a *measured pre-event priority list* (where) before anyone knows where it will hurt. That is the only novelty claim we will make — and it is true.

## 2. Facts, all verified in v3 (do not re-verify)

### The contest (dates from the official timeline page, saved locally)
- Register by **Dec 18, 2026, 5:00 p.m. ET**; submit by **Dec 23, 2026, 5:00 p.m. ET** (≈6 weeks).
- Submit: one PDF (≤10 pages + title page, 12 pt) and one ≤4-minute public video link.
- PDF sections: Summary, Objective, Solution, Safety, Learning Achievements, Next Steps, References.
- Scoring (Standard Track, 100): SI Solution 20 · Research & Accuracy 15 · Process & Learning 15 · Objective & Relevance 10 · Safety 10 · Use & Validation of SI Concepts 10 · Originality 10 · Video 10.
- Team: 1–4 students, same grade band (9–12), one adult leader; US citizens/LPRs; all work made after Aug 1, 2026; cite every tool and source; you keep your IP.
- Prizes (high school): state $1,000/$1,500 · national $10,000 Standard / $12,500 Trailblazer. Regional champions get Washington, D.C. June 6–9, 2027. Regional round, state round with live Q&A, then national.

### The local facts that made the decision
- **Lead pipes: DEAD for us.** City of Pleasanton's own LCRR filing (Oct 2024, and echoing in their annual water-quality reports): no lead or galvanized-requiring-replacement service lines; 764 field inspections verified; EPA/SDWIS numbers confirm **0 lead, 0 galvanized, 0 unknown of 21,668 lines.** Nothing for a model to predict. (Funny aside: Pleasanton, TX has 3; Pleasanton, KS has 30 — judges may mention them only if we're unlucky enough to cross-examined from lead-pipemap.com.)
- **emPOWER, pulled live on Nov 9, 2026** (records can be re-checked monthly):
  - Alameda County: **281,922** Medicare beneficiaries; **9,447** electricity-dependent DME/device users; **1,808** with home-oxygen services + DME; **4,975** with any home health service + DME.
  - Tri-Valley: 94566 = **247** device users · 94550 Livermore = **330** · 94551 Livermore = **202** · 94568 = **230** · 94586 Sunol = **11** (total 1,020, 11.1%) · Hayward 94541 = **424**. Union City 94587 is the county high (473); Hayward 94544 (456); San Leandro 94577 (403); Alameda city 94501 (404).
  - Anomality we must explain in the PDF: **ZIP 94588 does not appear** in the public ZIP table — it is plausible the parent-ZIP aggregation rolled it elsewhere. We say this openly; it becomes an honesty point, not a hole.
  - Counts 1–10 are masked as "11" (HHS privacy) — state it, use it, do not pretend otherwise.
- **PG&E territory**: Pleasanton power comes from PG&E (medical baseline registries + PSPS are the "existing tools" to cite). PG&E admits: no restoration priority for life-support customers during major storms (Pepco/Exelon says it explicitly; PG&E operates the same way).
- **The grid question fit is exact** — see the verbatim quote above.

### What already exists (name all of it in the PDF — the form demands it)
| Who | What they do | What they do NOT do |
|---|---|---|
| PG&E & other utilities | PSPS notifications 48/24h ahead for **enrolled** Medical Baseline customers | No county/ZIP-level **forecast**; enrollment is voluntary (their own after-action note admits registries undercount) |
| HHS emPOWER (Map / REST / AI) | Public ZIP-level counts of device-dependent residents; Alexa query tool; cross-referencing **during** events (Wyoming, Arizona stories) | No weather-driven **prediction**; query-only, not forward-looking |
| NSF-funded TAMU "ALERT", NYU DRAL, U. Adelaide capstone, arXiv 2510.03959 | Research-grade outage prediction models, mostly hurricanes / grid frequency | Published as papers, not usable planning tools; none joins predictively with a resident-vulnerability layer |
| MassOutage / ODIN (DOE) | Live outage aggregation & county history views | History & live maps, no forward risk, no vulnerability join |
| ISEF collision check | ISEF grid-AI finalists (2024/2025) did fault detection & transformer protection | Different sub-field; no student project found doing county forecast + emPOWER priorization |

## 3. Winning-pattern mapping (why this scores)

| Rubric row | What we do |
|---|---|
| SI Solution (20) | Gradient-boosted three-head model (impact regressor + 2 storm classifiers), era-anchored folds; exact features & validation walk-through in the PDF |
| Research & Accuracy (15) | Rolling hold-out on 2024 **and** 2025 (each trained only on its 3 prior reporting-comparable years), event-catch metric + MAE; 4-county generalization table; every number reproducible from the repo |
| Process & Learning (15) | Real 15-minute informational interviews (kit being drafted in `outreach/`), data-anomaly hunt (the 94588 mystery, PSPS attribution), stress test + adversarial battery documenting graceful failure |
| Objective & Relevance (10) | One county, one named user (county OES / PH officer), verbatim guiding question |
| Safety (10) | No personal data; advisory only; calibrated misses (we prefer abundance of caution); explicit failure modes (a "cleared" forecast is never a "you're safe" — cite the EmPOWER-after-action note) |
| SI Concepts (10) | Zero-inflation honesty (why we never brag about accuracy%), impact-ranked vs detection-layer heads, era-anchored training for covariate shift, leakage guards verified by tests (fit-spies) |
| Originality (10) | The forecast→prioritize step nobody public offers; the emPOWER × EAGLE-I join in an *anticipatory* direction |
| Video (10) | 4 min: 30-s hook (grandma next door on oxygen) → problem → live demo replay of a real storm → metric flash → safety → next steps |

## 4. The build (this folder IS weeks 1–4 already)

Repo layout (lean by design — fewer, denser files):
```
src/config.py   paths/URLs/thresholds + 4-county table, one place
src/pull.py     stdlib-only fetch+filter (national year files -> per-county; emPOWER REST; NOAA/Open-Meteo tripods)
src/model.py    features -> impact reg + 2 storm classifiers -> era-anchored folds -> metrics PNG/JSON -> model.pkl
src/app.py      Streamlit: replay hold-out, live 48h demo (+PSPS advisory, 7-day watch), ZIP priority card
src/multi_county.py  the frozen pipeline re-run on 3 more counties (generalization battery)
src/stress.py   adversarial battery: dead feeds, missing years, extremes -> report/stress.json
tests/test_core.py   10 hermetic behavioural tests (pytest)
data/raw, data/processed, report/   curated outputs
outreach/interview-kit.md           emails + questions (subagent-drafted)
IDEAS.md, README.md, MEMORY.md, MODEL_CARD.md   docs (this file)
run_all.bat      one-command reproduction (pull -> model -> tests -> stress -> serve)
```

Remaining weeks (status as of Nov 10, 2026 — the build itself is DONE and honest-tested):

- **DONE:** data pulls (incl. 3 more counties), features + frozen 3-head model, climatology +
  persistence baselines, honest evaluation (metrics.json), Streamlit replay/live/ZIP tabs
  (PSPS advisory + 7-day watch + Tri-Valley card included), 10/10 tests, stress battery,
  4-county generalization table, repro pack (requirements.txt, run_all.bat, MODEL_CARD.md).
- **Wk of Nov 10 (user):** register in the portal (hard deadline Dec 18, 5pm ET) — this is the user,
  this week. Send the 3 informational-interview emails in `outreach/interview-kit.md` (they do the
  talking-only contact PART of the grading; interviews ideally land before the PDF is frozen).
- **Wk of Nov 17:** assemble the 10-page PDF from `report/pdf-skeleton.md` (numbers are already
  in it — grep-verified twice). Produce `report/pred_vs_actual.png` stills for it.
- **Wk of Nov 24:** record the ≤4-min video from `report/video-script.md` (storyboard is per-slide).
- **Buffer / Dec:** rehearse Q&A; submit early (target Dec 21, hard deadline Dec 23).

**The metric, stated so judges can't call it fake accuracy:** most days have small background outages, so "accuracy %" is meaningless. We report: (a) MAE 1,644 customers (median day ≈ 795) across 728 hold-out days; (b) storm-day **event catch** — of the days with ≥10,000 customers out in a hold-out year, what share the top-10 / top-30 ranked risk days actually contain — vs month-of-year climatology (0%/9%) and persistence (18%/27%); 2024+2025 pooled catch10 **27%** / catch30 **36%**, plus a per-county generalization table and a per-event miss list with causes. Big-number honesty is a feature.

## 5. Dead ideas (with the check that killed them — in case Topic #2 is ever needed)

- Lead pipe finder — Pleasanton: 0/0/0. Teriffic idea for a city like Pleasanton **KS** (551 unknown of 581!) — irrelevant here.
- S11 street-flood forecasting — dense academic scene (NOAA/CUNY Agonafir et al., MDPI Norfolk, Chicago IOP): crowded ground, low originality score.
- Medical-bill checker — existing apps everywhere; the viral "80% have errors" stat has no traceable study.
- Wildfire home check — ≥3 tools exist; also matched an official guiding question (wildfire risk) *too* well, guaranteeing a crowded field of lookalike projects.
- Blocked rail-crossing predictor — TRAINFO sells it; hardware-heavy.
- Speech practice partner — real need but unrealistic in 6 weeks without clinical data.

## 5b. The documented fallback (recon done Nov 10 — NOT a second project)

**Decision: no second build.** The contest allows one entry, and splitting effort halves both.
What follows is a *demonstrated risk position*, in case the primary claim is ever challenged:

1. **The real hedge is architecture, not a new idea:** the same frozen pipeline already ran
   unchanged on Contra Costa, Santa Clara, and Sonoma (`src/multi_county.py`,
   `report/multi_county.json`) with no re-tuning. That converts the strongest judge objection
   ("single-county toy") into a strength with zero new design risk.
2. **If a distinct topic ever becomes necessary** (e.g., a future year's theme shift): energy
   burden × health is the vetted backup. DOE's **LEAD Tool** publishes per-state, per-tract
   low-income energy-affordability raw datasets (CC BY, data.gov, verified Nov 10: data.openei
   LEAD flute CSVs). Viable design: *county-rank "heat-health burden days" — hot-day count (NOAA)
   × LMI energy burden (LEAD) × electricity-dependent census (emPOWER)* for Alameda County,
   reusing the tripod-weather pull and the honest-metric framing already built here. Data
   pipeline cost: one CSV + joins — lower than the outage build. Not started on purpose.
3. **Dead-on-recon candidates stay dead** (section 5 above) — re-checks Nov 10 found no new
   opening: lead-pipe still 0/0/0 in Pleasanton; flood/rail/wildfire fields unchanged.

## 6. Limits of this research (keep them visible in the PDF)

- ~300 state-winning project titles from 2026 remain unpublished; no idea can be screened against those.
- emPOWER counts are Medicare only and monthly; enrolment files undercount (documented by utilities' own after-action notes).
- EAGLE-I misses ~8% of US customers and counties are absent in some rural co-ops; PG&E coverage for Alameda is believed near-complete but its per-year coverage row must be confirmed when the coverage_history CSV is opened.
- The 2024/2025 files we downloaded include actual PSPS events inside the outage series, which is conceptually distinct from weather-caused outages (the "attribution" is a limitation we state, not hide).

## 7. Sources (v3 additions in italics)

Contest: official site, rules, scoring guides, requirements, timeline, guiding-questions PDFs — all saved under `research\raw\orise_orau_gov_*` (checked Nov 9, 2026).
Winners: national/regional/state pages; White House ceremony; Education Week; news links listed in v2 (section 7 of the prior file).
*Idea-verification v3:* EAGLE-I data portal aviary download pages + Nature Sci-Data descriptor (s41597-024-03095-5); HHS emPOWER Map REST FeatureServer (queried live for 06001); HHS emPOWER Quick-Data-Reference-Guide + Emergency-Planning-Dataset job aids (privacy masks, cross-ref practice); ASTHO brief "Leveraging the HHS emPOWER Program…"; PG&E Medical-Baseline/PSPS pages; Pepco/Delmarva "cannot prioritize restoration"; TAMU/NSF ALERT pages; NYU CUSP outage-dashboard capstone; MDPI 24:4313; arXiv 2510.03959; ISEF project pages EGSD013, ROBO084T; City of Pleasanton LCRR statement PDF + 2024/2025 water-quality reports + tap-truth/ECHO SDWIS extract; leadpipemap.com & checkclearwater.com cross-checks; Open-Meteo docs; MassOutage API docs incl. ODIN mention.
