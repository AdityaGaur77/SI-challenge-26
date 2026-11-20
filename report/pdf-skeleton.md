# "Outage Ahead" — PDF skeleton (Standard Track, solo, 9-12)

Rule layout: one PDF, 12 pt, title page NOT counted against the cap. Pages 2-10 below are the 9 content pages against the 10-page cap, so one page of slack stays for overflow. Every mandated heading (Summary, Objective, Solution, Safety, Learning Achievements, Next Steps, References) appears verbatim.

Final numbers — every one traceable to `report/metrics.json`, headline pooled over the two-year rolling hold-out (test years 2024 and 2025, 728 days; storm threshold ≥10,000 customers out; the 2024 fold trains ONLY on 2021-2023, the 2025 fold only on 2022-2024):
- storm days in the hold-out: 11 (8 in 2024, 3 in 2025)
- top-10 catch 27% / top-30 catch 36% vs month-climatology 0% / 9.1% and persistence ("yesterday was bad") 18.2% / 27.3%
- detection-layer crosscheck (storm classifiers): det10 / det30 = 18.2% / 18.2%
- MAE 1,644 customers · RMSE 2,800 across both hold-out years
- per-year honesty: 2024 alone caught 50% at both cuts; 2025 alone caught 0% top-10 / 33% top-30 — the harder year (grid-hardening regime change); every missed storm day is named in metrics.json with its cause

Figure list (each caption = one sentence stating the takeaway, never "Figure 1: the diagram"). Built Nov 10 by src/figures.py + src/shots.py; the assembled PDF is report/Outage_Ahead_submission.pdf (8 pages, built by src/build_pdf.py):
- F1 architecture diagram: `fig_architecture.png` (p3)
- F2 2024/2025 replay chart: `pred_vs_actual.png` (p4)
- F3 ZIP priority bars: `fig_zip.png` (p5) + cropped live screenshot `shot_live.png` (p5)
- F4 feature-importance callout with plain-English driver labels: `fig_importance.png` (p6)
- F5 "who already did what" table: rendered as a real table inside the PDF (p6)

---

## Page 1 — Title page (not counted)
- Title: "Outage Ahead: a next-day storm-outage forecast for Alameda County, paired with a device-count ranking of the ZIP codes where residents on powered medical equipment live."
- **Aditya · Foothill High School · Pleasanton, CA · solo entry, Standard Track** — verbatim guiding-question line under the title.
- Rubric: judges' first impression only. Budget: ~40 words. Figure: none.

## Page 2 — Summary
- One paragraph: what the tool does (next 24-48h), for whom (County emergency planners), on what data (100% public).
- The local stake: 9,447 Alameda County Medicare beneficiaries depend on powered devices; 1,808 use home oxygen.
- The claim, kept narrow: nothing public does forecast-then-prioritize for a county; this does exactly that, and only claims exactly that.
- Headline numbers in one line: top-30 catch 36% vs climatology 9.1% (persistence: 27%); MAE 1,644 across both hold-out years; the same pipeline transfers to three more counties without re-tuning.
- Rubric: Objective & Relevance (10), first read of SI Solution (20). Budget: ~240 words. Figure: none — keep it fast.

## Page 3 — Objective
- Verbatim guiding question, then our translation: the grid matters most at the meter, next-day, in one specific county.
- One named user: Alameda County OES / public-health emergency planner; the decision is "which neighborhoods get checked first on shift."
- Why an ordered ZIP list beats another dashboard: planning time is short; the output is a ranking, not homework.
- Scope discipline said plainly (one county, one user, one decision) to blunt the obvious "why not statewide" question.
- Rubric: Objective & Relevance (10). Budget: ~200 words. Figure: none.

## Page 4 — Solution, part 1: the data
- Three sources with pull dates: EAGLE-I (DOE/ORNL) county outages, 2018-2025 archive — the model uses the reporting-comparable 2021-2025 years (~162,000 Alameda 15-minute rows, aggregated to daily peaks); HHS emPOWER ZIP device counts, pulled live Nov 9, 2026; NOAA weather via Open-Meteo (history + 48h forecast, km/h).
- What joins what: the model maps weather/calendar/history → daily county outage count (WHEN); the ZIP priority table is a separate measured ranking of emPOWER device counts (WHERE); it does not consume model output.
- Privacy by construction, one line early: aggregate ZIP counts only, no names or addresses anywhere in the pipeline.
- Limits admitted here once: EAGLE-I misses ~8% of customers nationally; emPOWER is Medicare-only and monthly; counts of 1-10 print as "11".
- Rubric: SI Solution (20), Research & Accuracy (15), first Safety groundwork. Budget: ~250 words. Figure: F1.

## Page 5 — Solution, part 2: model and the honest metric
- Features: calendar terms, wind/gust/precipitation leads, recent outage-history lags — each justified by how outages actually happen here.
- Model choice in one sentence: gradient-boosted trees, three heads on one feature panel — a regression head ranks tomorrow's impact (the watchlist), and two storm classifiers (full-features and weather-only) cross-check it; trees take skewed count targets without symmetry assumptions.
- Evaluation setup: rolling two-year hold-out, pooled for the headline — the 2024 fold trains only on the three reporting-comparable EAGLE-I years 2021-2023, the 2025 fold only on 2022-2024 (per-utility reporting coverage changed ~2023). Knowledge horizon, stated once here: each day's forecast is issued at the END of that day, using outages through that day plus tomorrow's public weather forecast — nothing later. MAE 1,644, RMSE 2,800 pooled across both hold-out years (728 days); the median day peaks at 795 customers, so errors concentrate on extreme storm days.
- Why accuracy % is meaningless (most days have zero outages), then the real metric: of the 11 storm days (≥10,000 customers out) pooled across both hold-out years, the top-30 flagged days caught 36% (top-10: 27%), vs 9.1% for month-of-year climatology and 27% for persistence ("yesterday was bad"); the detection layer (storm classifiers) alone flags 18.2%.
- Per-year honesty, stated not hidden: 2024 alone caught 50% (top-10 and top-30) vs climatology 0% / 12.5%; 2025 was the harder year — a grid-hardening regime change — and caught 0% top-10 / 33% top-30 (climatology 0% both cuts). Every missed storm day is listed in `report/metrics.json` with its cause: cold-start storms, calm-weather grid-ops events, and a Dec 2025 storm that peaked at 6.7k, just under the 10k line.
- Transparency cross-county (the anti-"toy" proof, and it doubles as the honest-eval lesson): the frozen pipeline was re-run unchanged on three more PG&E counties, filtered from the same cached national EAGLE-I files — per-fold mean of the 2024+2025 catches (Alameda appears here as the per-fold mean 25%/42%; the 27%/36% headline above is the pooled ranking, both stated): Contra Costa 40%/50%, Santa Clara 50%/65%, Sonoma 35%/70% against climatology ~0% everywhere and persistence ≤45%; every county's top-30 catch clears climatology by 44–70 points (`src/multi_county.py`, `report/multi_county.json`). Zero re-tuning is the point: same threshold, same features, same folds.
- Rubric: Research & Accuracy (15), Use & Validation of SI Concepts (10). Budget: ~330 words, table if room. Figure: F2.

## Page 6 — Solution, part 3: the output people use
- The ZIP priority table with real rows: Union City 94587 (473 devices), Hayward 94544 (456), Hayward 94541 (424), Alameda 94501 (404), San Leandro 94577 (403). Measured demand, not a model output; say so plainly.
- Two app modes from the Streamlit build: replay any hold-out storm day for all four counties (2024 or 2025, each its own frozen-fold pack), or load tomorrow's 48h live forecast.
- One app screenshot, one captioned takeaway; every number traceable to a repo file named in the caption.
- Rubric: SI Solution (20), corroborates the Video score. Budget: ~180 words. Figure: F3 + one screenshot.

## Page 7 — Related work
- F5 fills the page: PG&E PSPS (enrolled Medical Baseline only, no ZIP forecast), HHS emPOWER (counts + mid-event cross-referencing, nothing forward-looking), TAMU-ALERT / NYU capstones (papers, no vulnerability join), MassOutage/ODIN (live maps, no forecast).
- The one-sentence novelty, stated small so it survives Q&A: the forecast-then-prioritize step, pre-event, public, for a real county.
- F4 importance callout read in plain English (wind lead time and recent outage lags dominate); note 2026 ISEF grid-AI finalists sit in fault detection / transformer protection, a different sub-field.
- Rubric: Originality (10), Research & Accuracy (15). Budget: ~240 words. Figures: F5, F4.

## Page 8 — Safety
- Data safety: aggregate counts only; HHS-style masking respected; nothing personal enters or leaves the pipeline.
- Output safety: advisory for planners, never an instruction to residents; a clear-looking forecast never means "you're safe" — after-action notes admit registries undercount.
- Bias toward over-warning: thresholds chosen so a miss costs less than a false all-clear; short table of explicit failure modes.
- The PSPS attribution limitation: deliberate shutoffs sit inside the weather signal — stated, not hidden.
- ZIP 94588 honesty box: absent from the public emPOWER table (parent-ZIP aggregation suspected); documented openly, becomes an honesty point instead of a hole.
- Rubric: Safety (10), Research & Accuracy (15). Budget: ~300 words. Figure: none; small failure-mode table if room.

## Page 9 — Learning achievements + Next steps
- Learning: what the informational interviews with county OES changed in the design; the data-anomaly hunts (94588, PSPS attribution); why "accuracy" was the wrong target, how the metric got rebuilt, and what the year-by-year miss list taught about grid-hardening changing the outage regime.
- Learned by building: gradient-boosted trees on skewed count targets, leakage discipline with era-anchored full-year holds, reproducibility as a habit rather than a chore.
- Next steps, small and dated: monthly emPOWER refresh; PSPS as a learnable flag; scale the already-validated four-county core to the rest of the Bay Area's nine; calibration curve before any public release; pilot request to the county.
- Rubric: Process & Learning (15), SI Solution (20), forward-looking expectation. Budget: ~380 words. Figure: none.

## Page 10 — References
- Numbered, only sources actually used: contest rules/scoring PDFs; EAGLE-I portal + Nature Scientific Data descriptor; emPOWER quick-reference guide, job aids, REST feature server; Open-Meteo docs; PG&E Medical Baseline + PSPS pages; Pepco/Delmarva no-restoration-priority statement; TAMU NSF ALERT pages; NYU CUSP dashboard capstone; MassOutage/ODIN docs; ASTHO emPOWER brief.
- Rubric: Research & Accuracy (15), citation honesty. Budget: ~140 words. Figure: none.

---

Writing rules for whoever fills this in
1. 12 pt body, headings may run larger; no font tricks to squeeze pages.
2. Every caption states its takeaway in one sentence; no screenshot walls, one screenshot max.
3. Re-check every number against report/metrics.json before export.
4. Voice: 11th grade, first person, direct; "leverage," "utilize," and "robust" banned on sight.
