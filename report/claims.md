# Claims audit — every factual sentence in the PDF and the video script

Re-run any time: `.venv\Scripts\python.exe src\claims_check.py` → writes `report/claims_evidence.txt`
(county + ZIP emPOWER numbers, row counts, storm days, weather, metrics.json, hold-out event
table, feature count, multi_county.json). This file transcribes that evidence; the event ranks
and probabilities come from the same event-table section.

Status key: **CHECKED** = verified against the named evidence this audit · **APPROX** = honest
hedge, documented approximation · **OK-QUAL** = qualitative, supported by research notes ·
**FLAG** = pending an action (user task or later plan item).

## Conventions (read before any number)

1. **Issue day vs storm day.** `metrics.json` hit/miss dates and the event table label the
   *evening a forecast was issued*; the storm lands the next calendar day. Internal files keep
   issue-day labels; every judge-facing sentence (PDF, video, outreach) names the landing day
   and, where the evening matters, says "flagged the evening before". Audit catches from
   Nov 10-11: the PDF and outreach previously wrote "customers lost power on Dec 13 / Jan 11 /
   Feb 3" — fixed to Dec 14 / Jan 12 / Feb 4-5 landings.
2. **9,447 vs 9,194.** 9,447 = county-level devices from `empower_county.json`. 9,194 = the sum
   of the public ZIP table (48 ZIPs). The gap (~253 devices) is HHS's privacy masking: ZIPs
   with 1-10 devices print as 11, and some ZIPs (94588) roll into parents. County file for the
   county number; ZIP table for anything per-ZIP. Both used correctly in current copy
   (PDF p2/p4/p6; video says 9,447; outreach says "9,194 ZIP-visible" where per-ZIP).
3. **Pooled vs per-fold-mean.** Headline catch 27%/36% = pooled over the 11 events of both
   hold-out years (metrics.json). The generalization beat uses per-fold-mean (multi_county.json;
   Alameda 25%/42%). Never mixed; both framings are stated wherever a number appears.
4. **Two medians, different frames.** "Median day of 795" = hold-out-era median daily peak
   (metrics.json `peak_median`, 2024+2025). The raw all-days 2018-2025 median is 622. Never mix.
5. **Storm day** = ≥10,000 customers out (~1% of the county). Catch at ≥5,000 exists in
   metrics.json (`catch5k*`) but is not quoted in judge-facing copy.
6. **Wind units are km/h only** everywhere.

## Table A — PDF (`src/build_pdf.py` → Outage_Ahead_submission.pdf)

| # | Location | Claim (abbreviated) | Evidence source | Status |
|---|----------|---------------------|-----------------|--------|
| A1 | Title | Guiding question quote, verbatim | `research/raw/orise_orau_gov_si_challenge_resources_guiding_questions_html.txt` line 20 | **CHECKED** |
| A2 | Title | Aditya · Foothill High School · Pleasanton, CA · solo, Standard Track | user identity | CHECKED |
| A3 | Summary | SUPERSEDED 2026-12-01: the neighbor story was removed from the PDF, video and README; no neighbor claim is made | n/a | REMOVED |
| A4 | Summary | Every evening forecasts tomorrow's county peak + watchlist; only public data (EAGLE-I, emPOWER, NOAA/Open-Meteo) | design; `src/model.py`, `src/config.py` | CHECKED |
| A5 | Summary | Second list built from public emPOWER counts; model answers when, counts answer where | P2 verdict `src/model.py:202-210` | CHECKED |
| A6 | Summary | 9,447 devices among 281,922 Medicare beneficiaries; 1,808 home oxygen | `claims_evidence.txt` §emPOWER county | CHECKED |
| A7 | Summary | Rolling 2-year hold-out 2024+2025, 728 days, each year from the 3 reporting-comparable years before it | `metrics.json` test_days; `config.py` TEST_YEARS + fold | CHECKED |
| A8 | Summary | Caught 36% of the 11 storm days at top-30 (27% top-10) vs 9.1% climatology, 27% persistence | `metrics.json` catch30 0.364 / catch10 0.273 / climatology30 0.091 / persist30 0.273 / event_days 11 | CHECKED |
| A9 | Summary | MAE 1,644 on a median day of 795 | `metrics.json` mae / peak_median (convention 4) | CHECKED |
| A10 | Summary | Same frozen pipeline re-ran on 3 more Bay Area counties, beat climatology in all three | `multi_county.json` (clim 0.0 top-10 all; catches 35-50%) | CHECKED |
| A11 | Objective | Named user = Alameda County OES / public-health planner; decision = order neighborhoods for welfare checks | design intent | OK-QUAL |
| A12 | Solution 1 | 242,470 county rows 2018-2025 | `claims_evidence.txt` §EAGLE-I rows | CHECKED |
| A13 | Solution 1 | 15-minute snapshots in the comparable era; median 96 samples/day in 2023-25; sparser before | per-year medians 87-95 (2018-22) vs 96 (2023-25) | CHECKED |
| A14 | Solution 1 | Trains on 2021-2025, 162,154 rows; per-utility coverage changed ~2023 | row count + cadence table; DECISIONS era note | CHECKED |
| A15 | Solution 1 | Pre-2023 winters under-record mid-level events | DECISIONS.md era analysis + cadence | CHECKED |
| A16 | Solution 1 | emPOWER: 48 ZIP codes, 9,194 ZIP-visible devices; counts of 1-10 print as 11 | `claims_evidence.txt` §ZIP; masking honored in app | CHECKED |
| A17 | Solution 1 | Open-Meteo gridded model data at a 3-point tripod (Pleasanton / Oakland / Fremont), not NOAA stations, county max per day | `config.py` WX_POINTS; weather.csv | CHECKED |
| A18 | Solution 1 | Jan 2024 AR: 26 km/h gusts recorded, 15,741 customers out | weather 2024-01-12 gust 26; storm day 2024-01-12 peak 15,741 | CHECKED |
| A19 | Solution 1 | WHEN/WHERE separation; no personal data enters or leaves | P2 verdict; app reads aggregate CSV only | CHECKED |
| A20 | Solution 1 fig | Knowledge rule: end-of-day t sees outages through t + tomorrow's weather (observed in tests, real live), nothing later | P6 verdict `src/model.py:50` | CHECKED |
| A21 | Solution 2 | Twenty-two engineered features, three gradient-boosted heads | event/feature section: len(FEATS)=22 | CHECKED |
| A22 | Solution 2 | Leads: gust, rain, dry streak, wind×wet-soil, wind×dry-fuel PSPS; regression head = the watchlist; two classifiers cross-check | GEATS list (gust/precip/dry_streak/wet_wind/dry_wind/psps_wind) + model design | CHECKED |
| A23 | Solution 2 | Era-anchored folds 2024←2021-23, 2025←2022-24; knowledge horizon by construction | `config.py`/`model.py` fold | CHECKED |
| A24 | Solution 2 | Hold-out tests use observed next-day weather = perfect-weather assumption; live uses real forecast; catch rates are an upper bound | P6 verdict; README/MODEL_CARD disclosures | CHECKED |
| A25 | Solution 2 | 11 storm days ≥10,000 across 2024-25; 36%/27% vs 9.1%/27%, detection 18%; MAE 1,644, RMSE 2,800 | `metrics.json` | CHECKED |
| A26 | Solution 2 | 2024: 50% both cuts (clim 0%/12.5%); 2025: 0%/33%; grid-hardening makes 2025 structurally harder | `metrics.json` per_year | CHECKED |
| A27 | Solution 2 | Same weather knocks out roughly 2-4× fewer customers after hardening | MODEL_CARD.md + MEMORY.md regime note (approx multiplier, hedged "roughly") | **APPROX — documented** |
| A28 | Solution 2 | Three counties per-fold-mean 40%/50%, 50%/65%, 35%/70%; climatology ~0% everywhere; persistence 20-45% | `multi_county.json` (persist range 20→45) | CHECKED |
| A29 | Solution 2 | Alameda per-fold-mean 25%/42%; pooled headline 27%/36%; both framings stated | `multi_county.json` alameda; `metrics.json` | CHECKED |
| A30 | Solution 2 fig | Geb 4-5, 2024 back-to-back AR, flagged evenings Feb 3-4; 20,676 and 28,382 out | event table + storm-day table | CHECKED |
| A31 | Solution 3 | ZIP table = measured list, 48 ZIPs by device counts, does not change daily | P2 verdict; app code | CHECKED |
| A32 | Solution 3 | Top five: Union City 94587 473 (5.1%), Hayward 94544 456, Hayward 94541 424, Alameda 94501 404, San Leandro 94577 403 | `claims_evidence.txt` §ZIP top-5 | CHECKED |
| A33 | Solution 3 | Tri-Valley ZIPs present in the table (Livermore 94550 330, Livermore 94551 202, Pleasanton 94566 247, ZCTA 94568 230, Sunol 94586 11) hold 1,020 devices = 11.1%; best Tri-Valley rank #7 (94550); 94541 (Hayward) is #3 county-wide | `claims_evidence.txt` §ZIP Tri-Valley row | CHECKED |
| A34 | Solution 3 | App: replay ANY hold-out storm day for **all 4 counties × both years** (frozen-fold packs, no retraining on load); live pulls tomorrow's 48-h Open-Meteo forecast; weather-only banner when archive stale; 7-day watch strip as outlook; demo mode (no internet); first-screen "How to read" / "What this cannot do" panels; lead-time outlook; flagged-day reasons panel; drift warning; Okabe-Ito colorblind-safe palette with text labels on every chart | `src/app.py` | CHECKED |
| A35 | Solution 3 fig | Ten ZIPs hold about 42% of devices | §ZIP top-10 share 41.8% | CHECKED |
| A36 | Related work | PG&E PSPS notifies enrolled customers when utility decides; emPOWER = mid-event lookup; research = papers; live maps = during-event snapshot | research/raw notes (pge, empower, TAMU, mass.gov) | OK-QUAL |
| A37 | Related work | None of them connects tomorrow's forecast to a pre-event priority list — the step added | novelty claim (narrow, by design) | OK-QUAL |
| A38 | Related work | Importance order: peak gust + 48-h envelope dominate, then outage-hours/lags, then seasonal moisture | `src/figures.py` output (gust_next .032, gust3max_next .019, hours_t .010, tmin_next .010, precip30_next .009, peak_lag0 .008) | CHECKED |
| A39 | Safety | Aggregate ZIP counts only; HHS masking preserved; advisory not instruction; registries undercount so bias to over-warning | app + research (PG&E after-action notes) | OK-QUAL |
| A40 | Safety table | Geb 3-4 flagged evenings → landed Feb 4-5: 20,676/28,382; 106 then 63 km/h; ranks 1-2 of the year's outlooks (probability quote removed by 2.8) | event table 2024-02-03/04 | CHECKED |
| A41 | Safety table | Jul 2 flagged → landed Jul 3: 12,014; caught at rank 3 by impact ranking, not weather (gust_next 43, dry 39d, prob 0.2%) | event table 2024-07-02 | CHECKED |
| A42 | Safety table | Dec 13 flagged → landed Dec 14: 20,925; 94 km/h; watchlist rank 7; detection layer missed (prob 0.3%) | event table 2024-12-13 | CHECKED |
| A43 | Safety table | Jan 11 flagged → landed Jan 12: 15,741; only 26 km/h at the tripod; rank 268 | event table 2024-01-11 + weather 2024-01-12 | CHECKED |
| A44 | Safety table | Nov 5 / Mar 13 / Mar 31 flagged → landed Nov 6 / Mar 14 / Apr 1: 13,380/14,504/11,785; largely not weather-predictable; classifier 0% | event table (ranks 115/196/215; prob 0.0) | CHECKED |
| A45 | Safety table | Geb 12-13 flagged → landed Feb 13-14: 11,925/11,889; post-hardening, same weather fewer outages | event table 2025 rows | CHECKED |
| A46 | Safety table | Aug 11 flagged → landed Aug 12: 10,593; 91-day dry streak; PSPS attribution unresolved | event table dry_d 91; streak section | CHECKED |
| A47 | Safety | Perfect-weather paragraph: upper bound, with the as-issued-forecast numbers quoted beside it (27% pooled at 1-3 nights, 18% at 5; item 2.1 done) | P6; README + realforecast.json | CHECKED |
| A48 | Safety | PSPS attribution limit + "high and dry" pattern (7+ day dry streak, 40+ km/h forecast gusts) | app rule; weather history | CHECKED |
| A49 | Safety | ZIP 94588 absent from public table, probably rolled into parent ZIP; documented openly | §ZIP Tri-Valley row (94588 absent) | CHECKED |
| A50 | Learning | Accuracy→event-catch lesson; era-anchored folds; 2025 ground truth moved | narrative (no new numbers) | OK-QUAL |
| A51 | Learning | "one command re-runs everything ... the behavior tests, the adversarial stress battery" (count-free after Nov 11: repo now has 15 tests and the count would drift) | `pytest tests -q` → 15 passed; `src/stress.py` → ALL CLEAR | CHECKED |
| A52 | Next steps | 5 concrete next steps (emPOWER refresh, PSPS signal, 9 counties, archived-real-forecast re-test, OES pilot) | plan items 2.x/3.x | OK-QUAL |
| A53 | References | 10 references, all real; cited from research/raw | research/raw files | CHECKED except ↓ |
| A54 | Ref #10 | Repository "github/Outage-Ahead" publicly cited | repo-publicity decision not yet made | **FLAG — user task (decide public repo; if private, reword ref)** |
| A55 | Solution, 16 counties | Coverage grew 4 -> 16 counties under the DECISIONS 2026-12-01 rule (16 of 47 PG&E counties, none added or dropped for its result); 5 measured, 11 baseline level | `claims_evidence.txt` §PDF 16-county table (`county_packs.json`, `b2_county_audit.json`); table rows read from the JSON at build time | CHECKED |
| A56 | Solution, 16 counties | Alameda is baseline level: 3 of 11 at k=10 and k=30, ties persistence (3 of 11); the difference from the 4-county headline is the weather point (hand-built tripod vs county internal point) | §PDF 16-county table; `county_packs.md` cross-check note | CHECKED (explanation per county_packs.md) |
| A57 | Solution, 16 counties | Four counties pooled under the uniform setup, k=10: 19/50 = 38% (persistence 17/50 = 34%, warning 9/50 = 18%); k=30 not quoted. Headline stays 42% vs 18% | §PDF 16-county table, "four-county pooled uniform" lines; §PDF headline for 42%/18% | CHECKED |
| A58 | Solution, 16 counties | The 12 counties outside the headline: 59 of 127 = 46%, reproduces B7 | `county_packs.json` crosscheck; §PDF B7 (`b7.json` both_years_k30 per_county_model 46.5%) | CHECKED |
| A59 | Solution, 16 counties | 31 PG&E counties not covered, each with 4 or fewer big days in 2024-25 | §PDF 16-county table, last line (`b2_county_audit.json`) | CHECKED |
| A60 | Solution, 16 counties | Where half covers 16 counties: 79,852 devices, 518 ZIP rows | §PDF where half (`report/where/summary.json`) | CHECKED |
| A61 | Learning, References | AI disclosure (corrected 2026-12-01): Claude Code with Anthropic Claude models: Opus planned, directed and reviewed; Sonnet sub-agents wrote most of the 2026-12-01 code, analysis and text; Haiku wrote the overnight-loop iterations (`.overnight/run-log.txt`: every worker attempt by DeepSeek timed out or errored, Haiku was the quota fallback); DeepSeek V4.1 Flash via OpenCode wrote the briefing fix (commit d69ef9e), `src/checklist.py` and the app accessibility/hosted-demo changes (run logs and prompts in `report/ai_logs/`); Opus built the `docs/` website; other free models tried, nothing used. The student directed the work. Numbers checked by `claims_check.py` and `tests/test_pdf_claims.py` | process fact; `.overnight/run-log.txt`; `git log` | OK-QUAL |
| A62 | Solution headline | 42% (21/50) and 18% (9/50) at 10 days, flags 80 vs 73; all table-p4 rows | §PDF headline (fairtest.json curves pooled 2024+2025) | CHECKED |
| A63 | Automatic | Every percentage and every integer >= 10 in the built PDF traces to `claims_evidence.txt` or a sourced allow-list | `tests/test_pdf_claims.py` | CHECKED (automatic) |

## Table B — Video script (`report/video-script.md`)

| # | Beat | Claim | Evidence source | Status |
|---|------|-------|-----------------|--------|
| B1 | 0:00 hook | SUPERSEDED 2026-12-01: hook is the Feb 2024 storm (28,382 customers, 9,447 devices); no neighbor; PSPS = deliberate shutoff | report/video-script.md | CHECKED |
| B2 | 0:30 | PG&E medical registry is opt-in; emPOWER is a during-event lookup; prediction lives in papers | research notes (pge/empower) | OK-QUAL |
| B3 | 1:00 | Three public datasets; EAGLE-I comparable years 2021-2025 | config FILES/design | CHECKED |
| B4 | 1:00 | emPOWER per-ZIP counts — **9,447 devices** county-wide, 1,808 home oxygen (was "people"; fixed Nov 11) | §emPOWER county | CHECKED |
| B5 | 1:00 | Open-Meteo: gridded reanalysis history + 48-h forecast (not NOAA stations), km/h | app live path | CHECKED |
| B6 | 1:15 | Knowledge rule: end-of-day + tomorrow's weather, never later; 3 prior comparable years only | P6 + fold | CHECKED |
| B7 | 1:15 | Three heads: regression ranks impact, two classifiers cross-check | model design | CHECKED |
| B8 | 1:35 | Why not accuracy; of ≥10,000-out days, top-30 caught 36% vs 9.1% climatology, 27% persistence; MAE 1,644 | `metrics.json` | CHECKED |
| B9 | 1:35 on-screen | "tests assume perfect next-day weather (observed archive); live mode uses the real forecast" | P6 disclosure | CHECKED |
| B10 | 1:35 on-screen | "detection crosscheck: 18.2%" · "MAE 1,644 · RMSE 2,800 — pooled, both hold-out years" | `metrics.json` det10 0.182, rmse 2800 | CHECKED |
| B11 | 2:15 demo | Replay of Feb 4-5, 2024 AR; issued Feb 4: rank 2 of the year's outlooks; 28,382 at peak (probability quote removed by 2.8) | event table 2024-02-04 | CHECKED |
| B12 | 2:15 demo | 94587 tops the measured device list with 473 | §ZIP top-5 | CHECKED |
| B13 | 2:15 demo | Live side pulls tomorrow's 48-h Open-Meteo forecast; names top five neighborhoods on a storm day | app | CHECKED |
| B14 | 3:00 | No personal data; aggregates; HHS mask kept; advisory only; registries undercount → over-warn | app + research | OK-QUAL |
| B15 | 3:00 | Every missed storm day listed with reason; 2025 the harder year after grid-hardening change | `metrics.json` missed_days + per_year | CHECKED |
| B16 | 3:00 | ZIP 94588 missing from public table — written up, not patched | §ZIP | CHECKED |
| B17 | 3:00 | PSPS sits inside the weather signal; stated as limitation | MODEL_CARD/README/PDF | CHECKED |
| B18 | 3:35 | Zero re-tuning, 3 more counties, every one beat climatology, up to 70% at top-30 (Sonoma) | `multi_county.json` sonoma catch30 0.7 | CHECKED |
| B19 | 3:35 on-screen | "Sonoma 70% · Santa Clara 65% · Contra Costa 50% · climatology ≈ 0%" | `multi_county.json` | CHECKED |

## Table C — Phase-2 additions (experiment 2.8, Nov 11)

| # | Where | Claim | Evidence source | Status |
|---|-------|-------|-----------------|--------|
| C1 | PDF Safety/limitations | Quote gate FAILED: Brier model 0.022 vs climatology 0.016 vs persistence 0.015 (BSS −0.44); days scored 90%+ were actual storms 2 of 8 | `calibration.json` + claims_evidence §2.8 | CHECKED |
| C2 | PDF + app + video | Probability quotes REMOVED; ranks + measured catch only; app column relabeled "alert score" | grep sweep (94.7/99.1 gone from judge-facing files) | CHECKED |
| C3 | PDF (feature killed) | Quantile size-ranges failed: coverage 66-69% (target 80%), event coverage 25%/0%, pinball model 600.2/478.8 vs global baseline 613.1/460.9 → dropped per keep-only-if-held-out-improves | `calibration.json` per_year | CHECKED |
| C4 | PDF Next steps | Item (4) swapped to "re-test on the archived real forecast" (calibration curve now exists) | `build_pdf.py` | CHECKED |
| C5 | Reliability chart | `report/reliability.png`: binned predicted vs observed storm rate, both folds, issue-day labels | `src/calibration.py` | CHECKED |
| C6 | App live tab | "Alert score for tomorrow … a ranking number, not a calibrated chance" + replay-tab caption | `src/app.py` | CHECKED |
| C7 | Live log | `daily_log.py` prints "alert score"; JSON field `storm_probability` kept (stable schema) with an in-code note it is not calibrated | `src/daily_log.py` | CHECKED |
| C8 | PDF (new fig) | Lead-time chart: pooled top-30 36% (1n) → 27% (2n) → 27% (3n) → 36% (5n); climatology flat 9.1%; persistence 27.3% → 9.1% → 0% → 0% | `leadtime.json` | CHECKED |
| C9 | PDF (chart caption) | n=11 pooled event-days; one event = 9.1pp; 2-3n dip labeled noise; 2025 within-year 1/3 at 1n, 0n, 3n, 5n (n=3); pooled catches all 2024 days | `leadtime.json` per_year | CHECKED |
| C10 | Protocol guard | lead-1 frame byte-identical to frozen `add_features()`; lead-1 pooled catch == metrics.json frozen headline | `src/leadtime.py` + `tests/test_leadtime.py` | CHECKED |
| C11 | 3.2 audit | ZIP-visible layer: 9,194 devices / 1,756 O2 (19.1% share) / 272,791 Medicare beneficiaries, 48 ZIPs — the audit never mixes with the county layer | `empower_audit.json` + county file | CHECKED |
| C12 | 3.2 audit | ACS 2024 5-year via Census Reporter (keyless; direct ACS API requires a key); ZCTA 94604 has NO published estimate — excluded, not imputed, recorded | `empower_audit.json` acs_missing_zips | CHECKED |
| C13 | 3.2 audit | O2 second-view top-5 = 94544/94541/94587/94536/94605; devices top-5 = 94587/94544/94541/94501/94577; overlap 3 (94541/94544/94587) | `empower_audit.json` | CHECKED |
| C14 | 3.2 audit | Low device-per-beneficiary (<0.75× median 32.57/1k Medicare) = 94613/94618/94706/94707/94720; high (>1.33×) = 94603/94621 — "look here first" for HHS, never adjusted counts | `empower_audit.json` | CHECKED |
| C15 | 3.2 audit | Medicare penetration of ACS 65+ median 1.10 (>100% expected — Medicare also covers disabled <65); lowest 94710/94720; ~23-38% of non-inst 65+ have a disability by ZIP (~1/3) | `empower_audit.csv` | CHECKED |
| C16 | 3.4 briefing | report/briefing_2026-11-12.html — one page, EN+ES; fixed template, no LLM; every number from artifacts (live log, zip_priority, leadtime, metrics); weather-only banner present; similar days = 3 nearest by standardized gust+dry-streak | `src/briefing.py` + HTML | CHECKED |
| C17 | 3.4 briefing | Spanish section ships marked "BORRADOR SIN REVISIÓN — pendiente de revisión por hablante nativo"; English is the controlling text; native Spanish checker required before any external use | HTML + STATUS (user) | CHECKED |
| C18 | 3.4 briefing | Similar-day match is transparent, not learned: 2018-09-07 / 2022-09-27 / 2025-08-23 (all quiet) for the calm 2026-11-12 call — the page does not invent a storm | briefing HTML | CHECKED |
| C19 | 3.4 briefing | Layer labels kept: 9,194 ZIP-visible vs 9,447 county; 94588 absent; nearest-sites table prints (ODbL-attributed library/fire station, haversine km, "not an official cooling site" + 2-1-1 pointer in EN and ES) | briefing HTML | CHECKED |
| C20 | 3.6 Harris TX | One command (`--fips 48201 --name harris`): 41/40 events ≥10k (2024/2025); catch30 44%/35%; catch10 17%/18%; MAE 28,883/4,335 — 2024 dominated by a 1.66M-customer day (peak 1,660,703), reported as-is; zero re-tuning vs Alameda | `county_harris_metrics.json` | CHECKED |
| C21 | 3.6 Harris TX | emPOWER pulled in the same command: county layer Harris = 673,929 Medicare beneficiaries / 23,638 devices / 4,364 O2 / 11,746 any-service; ZIP layer 130 rows | `empower_county_harris.json` / `empower_zip_harris.csv` | CHECKED |
| C22 | 3.6 tripod rule | Census 2023 Gazetteer (www2.census.gov, public domain) internal point + fixed ±0.35° NE/SW rule — no hand-picking; applied identically to any county | `run_county.py`, verified Nov 11 | CHECKED |
| C23 | 3.6 weather | Open-Meteo (CC-BY 4.0) county-MAX tripod 2018-2025 cached, 2,922 days | `weather_harris.csv` | CHECKED |
| C24 | 2.4 official baseline | Issue-day coverage: alert baseline (MTR HW/WI/EW/FW/SR/SV/WS over CAZ508/510/515/CAC001, SIG W/Y/A) catches 4/11 pooled = 36% — a TIE with the model's pooled top-30 (36%). Landing-day coverage 8/11 = 73% (one night late). 55 issue-days flagged of 1,460 test days; 4 of 55 were events | `baselines.json` | CHECKED |
| C25 | 2.4 official baseline | Union model+alert = 6/11 pooled (55%); double-misses: Jan 11 2024, Mar 31 2024, Aug 11 2025 (PSPS-pattern/low-wind days) | `baselines.json` + event table | CHECKED |
| C26 | 2.4 logistic baseline | Plain logistic regression, same features/folds (median imputation, train-fit scalers): 2024 50% top-30 (= model), 2025 67% (> model 33%; n=3 — indicative, not decisive) | `baselines.json` | CHECKED |
| C27 | 2.4 gust rule | gust≥50 km/h forecast rule: 5/8 (2024) and 2/3 (2025) = 7/11 pooled, at the cost of 47-51 flagged days per year; threshold never tuned (40/60 recorded) | `baselines.json` | CHECKED |
| C28 | 2.1 real forecast | Pooled top-30 with the as-issued day-1 forecast: 27% (1-3 nights), 18% (5 nights) vs climatology 9%/18%; per-year 2024 37.5%/37.5%/37.5%/25%; 2025 33%/0%/33%/0% at 1/2/3/5 nights | `realforecast.json` | CHECKED |
| C29 | 2.1 real forecast | The perfect-weather gap measured: 36%→27% (1n), 36%→18% (5n); at 5 nights the real-forecast watchlist EQUALS climatology (18%) — no edge that far out; PDF headline keeps its "upper bound" framing, now with the real number beside it | `realforecast.json` + `leadtime.json` | CHECKED |
| C30 | 2.1 real forecast | Gold guard: fold_real(observed frame) reproduces the frozen folds bit-identically; previous-runs archive starts Jan 2024 → training stays observed (stated limit); 2021-2023 training untouched | `realforecast.py` + `tests/test_realforecast.py` | CHECKED |
| C31 | 2.7 weather split | 9 of 11 hold-out storm days are wind-driven (landing-day gust ≥ 40 km/h; rule fixed, never tuned): 2024 6 (gale range 42.8-105.8), 2025 3 (45.0-78.5); non-weather: Jan 11 2024 (25.6 km/h) + Mar 31 2024 (31.7 km/h) | `weathersplit.json` | CHECKED |
| C32 | 2.7 weather split | The watchlist catches 5 of 9 wind-driven storms (2024 4/6, 2025 1/3) — and 0 of 2 calm days (out of scope, as designed: non-weather causes are invisible to the tool) | `weathersplit.json` | CHECKED |
| C33 | 2.7 weather split | The 2 calm misses = Jan 12 (tripod coverage gap, documented) and Apr 1 (low-wind grid-ops day) — the plan's "some giant days have calm weather" finding, quantified: 82% of the hold-out is wind-driven | `weathersplit.json` + metrics missed_days | CHECKED |
| C34 | 2.9 recency weighting | NO variant improves held-out: B_boost2.0 pooled catch10 27.3→18.2 (catch30 flat 36.4); B_boost3.0 catch30 36.4→27.3; C_year_feat flat everywhere; variant A reproduces metrics.json exactly (36.4/27.3/MAE 1,644). Frozen design stands | `recency.json` | CHECKED |
| C35 | 2.9 drift warning | App now warns from metrics.json: typical error grew 1.76× (2024: MAE 1,802 / median 1,023) → 2.21× (2025: MAE 1,484 / median 672) the median day, ≈ +25% — the hardening signal in plain language | `app.py` + metrics.json | CHECKED |
| C36 | 2.9 finding | Recency weighting cannot conjure post-hardening training data; 2025's difficulty is a DATA problem (needs accumulating post-hardening years), not a weighting problem — the 2.9 experiment failed it, stated plainly | `recency.json` | CHECKED |
| C37 | 2.3 one model | Shared-PG&E model (scaled share-of-customers target, internal-point tripods ±0.35°): pooled LOCO catch30 ≈ 52% across all 4 counties vs per-county frozen mean ≈ 57% (41.7/50/65/70). Winners mixed: Alameda (45.5% vs 41.7%) + Contra Costa (66.7% vs 50.0%) lean pooled; Santa Clara (61.1% vs 65.0%) + Sonoma (40.0% vs 70.0%) keep per-county | `one_model.json` + `multi_county.json` | CHECKED |
| C38 | 2.3 LOCO test | Held-out county contributes NOTHING to its fold — the model generalizes with zero county-specific fitting: alameda 5/11, contracosta 4/6, santaclara 11/18, sonoma 6/15 on the 2024+2025 windows; MAEs in the counties' typical-day ranges | `one_model.json` | CHECKED |
| C39 | 2.3 county features | Customers from the single 2024 EAGLE-I snapshot (only year publishing total_customers): alameda 749,404 / contracosta 485,326 / santaclara 844,031 / sonoma 213,483; log_cust + leakage-safe usual_log (training-window median); rankings stay comparable with per-county catch | `one_model.json` | CHECKED |
| C40 | 2.11 extra test years | 2022 (same reporting era): 10 event-days, catch30 40%, catch10 20%, MAE 2,088 — clean extra evidence | `more_test_years.json` | CHECKED |
| C41 | 2.11 excluded year | 2023 EXCLUDED despite scoring (16 events, catch30 37.5%): the 2023 file is the transition file (column renamed `sum`, rows added) — mid-era counts cannot be verified against a stable era, so it never joins the headline; stated plainly | `more_test_years.json` | CHECKED |
| C42 | 2.11 verdict | 2023's event avalanche (16) vs 2024/2025 (8/3) is exactly the inflation signature of the reporting change; a year that re-badges its recording does not get to count as evidence | `more_test_years.json` + DECISIONS | CHECKED |
| C43 | 2.5 ablation | B (heat-wave + warm-night trailing-30-day counts): flat everywhere (pooled 36.4%; 2024 catch10 37.5%→50%→… no change) → dropped | `signals.json` | CHECKED |
| C44 | 2.5 ablation | C (leaf-season Mar-Nov binary): flat everywhere (50%/50%, 0%/33.3%) → dropped | `signals.json` | CHECKED |
| C45 | 2.5 ablation | D (IEM alerts KNOWN at issue time, covering t+1..t+3, Alameda zones): pooled catch30 36.4%→45.5% (+1 event, 4→5/11); per-fold flat (2024 4/8, 2025 1/3). Kept as a confirmed signal in the ablation table; NOT adopted into the frozen design mid-cycle — adoption is a re-freeze decision for the final rebuild | `signals.json` | CHECKED |
| C46 | 2.5 integrity catch | Girst pass of D_alert showed 45.5% with 2025 going 1/3→2/3 — inspection showed the feature counted alerts issued AFTER issue time (leakage). Corrected to the known-at-issue filter; the 2025 story vanished (now flat) — the naive number is never quoted judge-facing | DECISIONS | CHECKED |
| C47 | 2.6 PSPS record | CPUC Survey123 layer "PSPS Event Data Since 2018" VERIFIED Nov 11: 171 rows, 35 de-energized PG&E events 2018-2025; used as the label for a separate watch head (PG&E-wide windows, not Alameda-specific) | `psps_events.csv` + DECISIONS 2026-11-11 | CHECKED |
| C48 | 2.6 PSPS head | Head FAILS to beat the app's hand rule: 2024 top-5 = 3 window hits of 16; avg_precision 0.25; hand rule 5/16 recall at 113 flagged days; 2025 = dominated by the June 2025 35-day window (44 labeled days). PSPS stays a stated attribution limit | `psps_head.json` | CHECKED |
| C49 | 2.6 attribution | 2 of the 11 hold-out events fall in PG&E-declared PSPS windows: Jul 2-3 2024 (landing Jul 3, 12,014 out) and Nov 5-8 2024 (landing Nov 6, 13,380 out) — both verified against the CPUC layer; the other 9 are weather/grid days, not PSPS | `psps_events.csv` + EAGLE-I | CHECKED |
| C50 | 2.6 decision | The PSPS head is NOT adopted into the app/video hook without the user's call; the hand rule stays as a transparent heuristic, labeled as such, and the machine-checked PSPS claim in judge-facing copy stays "(PSPS-pattern, attribution unresolved)" | `psps_head.json` + DECISIONS | CHECKED |
| C51 | 2.10 explanations | Per-day top-3 reasons on 11 hold-out storm days are produced by script (top z-scores vs train era) and are physically correct: Feb 3 (gust 106 km/h +5.3σ, wet-ground +5.6σ), Dec 13 (wet-ground +6.7σ, gust 94), Jul 2 (40.6→41°C +3.0σ, overnight 21°C +2.9σ), Aug 11 2025 (PSPS-pattern +5.5σ, dry-fuel streak 91 days +5.4σ) | `explanations.json` | CHECKED |
| C52 | 2.10 honesty check | The known gaps produce NO fake story: Jan 11 2024 shows nothing striking (wind 12 km/h −1.8σ, low 4°C) and Mar 31 2024 shows only seasonality (doy_sin) — exactly the tripod/grid-ops honesty the model owes those days | `explanations.json` | CHECKED |
| C53 | 3.5 app | Replay picker now covers all 4 counties × 2 hold-out years via frozen-fold packs (~18 KB each, committed to `src/`; no retraining on load); per county/year: line chart + top-10 table + window MAE/events; demo-mode checkbox disables ALL network calls | `app.py` + `src/replay_*.pkl` | CHECKED |
| C54 | 3.5 app panels | Girst-screen panels: "How to read this" (overview) + "What this cannot do" (collapsed); lead-time outlook chart (perfect-weather model vs climatology/persistence; real-forecast 27%/18% noted); "Why these days were flagged" (explanations.json, no LLM); drift warning intact on Alameda | `app.py` | CHECKED |
| C55 | 3.5 accessibility | Okabe-Ito colorblind-safe palette (accent #E69F00); every chart/badge carries a text label; tab/chart chrome keeps Streamlit's default keyboard-focusable widgets; no information by color alone | `app.py` | CHECKED |
| C56 | 3.7 release pack | Clean repo audit (zero secrets in tracked files); MIT `LICENSE` (code only; data keeps source terms); `DATA_CARD.md` (sources, licenses, masking promises, every number script-written); `REPRODUCE.md` (two commands → full test/stress; PDF rebuild optional); `HOSTED_DEMO.md` (prepare only; user decides); emPOWER two-layer convention applied throughout | LICENSE, DATA_CARD.md, REPRODUCE.md, HOSTED_DEMO.md, requirements.txt | CHECKED |
| C57 | 3.1 scope limit | No public history exists below county granularity (EAGLE-I is county-level only; PG&E outage map has no bulk historical feed) → the tool does NOT rank neighborhoods by predicted outage; ZIP list is ranked by measured emPOWER counts only. README states it plainly | README + EAGLE-I terms | CHECKED |
| C58 | 3.3 gap map | No public cooling-center list exists (live-only county list); app ships official pointers (2-1-1 / 833-342-5211, acgov.org heat, PG&E PSPS page) and a separate haversine distance table — nearest NAMED library + fire station for the top-5 device ZIPs — labeled "not AI, not an official cooling site" | `app.py`, `resource_gap.json`, VERIFY notes | CHECKED |
| C59 | 3.3 gap-map data | Distances from Census 2023 ZCTA internal points to named OSM sites (ODbL) inside Alameda County's approximate extent; ZCTA 94604 excluded (no centroid); table: 94587 Union City Lib 4.2km/ACFD-32 0.3km · 94544 Weekes 1.9km/Hayward FS7 0.7km · 94541 Hayward PL 0.5km/Hayward FS1 0.6km · 94501 West End Alameda 0.5km/Alameda FS2 0.2km · 94577 San Leandro 1.7km/SL FS10 1.4km | `resource_gap.json` | CHECKED |
| C60 | Correction catch | 94541/94542 are HAYWARD ZIPs, and 94587 is UNION CITY — not Tri-Valley/Fremont as earlier surfaces said. Tri-Valley in the table = 94550/94551/94566/94568/94586 = 1,020 devices (11.1%), best rank #7. Claim sweep + `fix_home_zip.py` relabel (every other zip_priority.csv field asserted byte-identical); figures regenerated; PDF rebuilt (10pp); outreach/paper corrected | DECISIONS 2026-11-11 | CHECKED |
| C61 | 3.4 briefing sites | Briefing now prints the nearest-sites table in EN and ES (haversine km, "not an official cooling site" + 2-1-1 pointer) | `briefing_2026-11-12.html` | CHECKED |
| C62 | PDF rules compliance | Ginal build: 11 pages total (title + 10 content; rule allows 10 + title), 0.92 MB (limit 30), every text glyph >= 12 pt (rule: 12 pt or larger), exact headings Summary / The Objective / The Solution / Safety / Learning Achievements / Next Steps / References and Acknowledgements | `src/final_check.py` output on `Outage_Ahead_submission.pdf` | CHECKED |
| C63 | Title page fields | Title; "Aditya, Grade 12, Foothill High School, Pleasanton CA"; Team Leader line (placeholder until the user supplies name/group); video link line (placeholder until recorded); solo / Standard Track; official guiding question verbatim | PDF p1; `final_check.py` (fails while `[[...]]` remains) | CHECKED (placeholders open) |
| C64 | Safety: bias | emPOWER covers Medicare only; ACS 2024 5-yr audit flags low devices per beneficiary in 94613/94618/94706/94707/94720, high in 94603/94621, low Medicare penetration in 94710/94720; ZCTA 94604 has no ACS estimate and is excluded, never imputed | `empower_audit.csv` (claims C11-C13) | CHECKED |
| C65 | Safety: oversight + misuse | Advisory to a trained planner; no alert channel, no chatbot, no resident-facing message; four misuse modes named with a guard each (ZIP rank != risk, alert score != probability, no deprioritization, no out-of-county use without its own fold) | `app.py` design; PDF Safety | CHECKED |
| C66 | Safety: alert fatigue | 240 top-30 flag-days; 32 storm + 32 near-miss (>=5,000) = 64 useful (26.7% -> 27%); 176 quiet (73%); design response = planner audience, top-30 watchlist, published false-alarm side | `bay_stats.json` false_alarm_side (claims P4) | CHECKED |
| C67 | Safety: drift | Typical error 1.76x (2024: MAE 1,802 / median 1,023) -> 2.21x (2025: MAE 1,484 / median 672) the median day, +25% relative; shipped as an app warning | `metrics.json`; claims C35 | CHECKED |
| C68 | Safety: NIST mapping | NIST AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1, 26 Jan 2023, four functions GOVERN/MAP/MEASURE/MANAGE; mapped in a 4-row table to practices that exist here. VERIFIED on nist.gov, 11 Nov 2026 | nist.gov/itl/ai-risk-management-framework; NIST AI 100-1 | CHECKED |
| C69 | References + AI disclosure | Added NIST AI 100-1, Census 2023 ZCTA Gazetteer + ACS 2024 via Census Reporter, OpenStreetMap ODbL, IEM VTEC, CPUC PSPS data, and an explicit statement naming the AI coding tool (OpenCode / DeepSeek V4.1 Flash) with the script-check rule | PDF p11; WIN_PLAN section 11 | CHECKED |
| C70 | Stale-claim sweep in PDF | Removed "testing against archived real forecasts is the next step" (2.1 done: 27% at 1-3 nights, 18% at 5); removed the duplicated "re-testing on archived real forecasts" phrase; Next Steps item 4 changed from re-testing Alameda to extending the real-forecast test to the other counties | `build_pdf.py`; `realforecast.json` | CHECKED |

## Table D — Part B fair test (2026-11-12, `report/fairtest.json`; `report/fairtest.md`)

Canonical numbers for B1/B5. 2024 = development year; 2025 = final pass labeled "already
known — sanity check, not clean". All statements below trace to fairtest.json; figure
`report/fig_fairtest.png`. These numbers are approved for judge-facing copy ONLY in the
framing stated in `report/fairtest.md` (n small, warnings eligibility-capped, probabilities
not quoted).

| # | Claim (abbreviated) | Evidence source | Status |
|---|---|---|---|
| D1 | 2024 pooled k=30: model 18/33 (55%) CI [0.36, 0.73]; logistic 19/33 (58%); pair 19/33 (58%); gust 14/33 (42%); persistence 12/33 (36%); warning 11/33 (33%, 19.5 flags available); climatology 1/33 (3%) | fairtest.json curves.2024 + bootstrap.2024 | CHECKED |
| D2 | 2024 paired tests: model−warning +0.21 (CI [0.00, +0.42], 10:3, p=0.092); model−gust +0.12 (CI [−0.09, +0.33], p=0.388); model−logistic −0.03 (CI [−0.18, +0.12], p=1.0); model−persistence +0.18 (CI [0.00, +0.36], p=0.146); model−climatology +0.52 (CI [+0.33, +0.70], p=0.0001) | fairtest.json bootstrap.2024 | CHECKED |
| D3 | 2024 pair comparisons: pair−warning +0.24 (CI [+0.09, +0.39], 8:0, p=0.008); pair−model +0.03 (CI includes 0, p=1.0); pair−gust +0.15 (CI [−0.03, +0.33], p=0.227) | fairtest.json bootstrap.2024 | CHECKED |
| D4 | 2024 curves at k=10/15/30/50: model 45/52/55/58%; warning 21/24/33/33%; gust 30/33/42/52%; logistic 42/45/58/64%; pair 24/30/58/64%; persistence 33/33/36/39%; climatology 0/0/3/9% | fairtest.json curves.2024 | CHECKED |
| D5 | Per-county k=30 2024 model/logistic/pair: alameda 3/8·4/8·4/8; contracosta 4/5·2/5·4/5; santaclara 7/10·7/10·5/10; sonoma 4/10·6/10·6/10 | fairtest.json per_county.2024 | CHECKED |
| D6 | B5 2024: 78 warning days, 11 warning-day events; Spearman 0.34, 95% bootstrap CI [0.10, 0.56]; top third (26 days) holds 8/11 events (73%) and 70% of warning-day customers | fairtest.json b5.2024 | CHECKED |
| D7 | B5 2024 size: model MAE 5,514 vs 8,411 for the pooled training-window warning-day mean (8,803; 105 training warning days) — model ~34% closer | fairtest.json b5.2024 | CHECKED |
| D8 | 2025 (known 4 counties, sanity check): 17 events; k=30 model 11/17 (65%) CI [0.41, 0.88]; gust 12/17 (71%); pair 11/17 (65%); logistic 7/17 (41%); persistence 7/17 (41%); warning 2/17 (12%, 8.25 flags available); climatology 1/17 (6%) | fairtest.json curves.2025 + bootstrap.2025 | CHECKED |
| D9 | 2025 paired: model−gust −0.06 (CI [−0.24, +0.12], p=1.0); model−warning +0.53 (CI [+0.29, +0.76], 9:0, p=0.004); pair−warning +0.53 (p=0.004); pair−model 0.00 (p=None, 0:0) | fairtest.json bootstrap.2025 | CHECKED |
| D10 | 2025 B5: 33 warning days, 2 events; Spearman 0.30, CI [−0.07, 0.61] (includes 0); top third 2/2; size MAE 3,876 vs 6,957; warning-mean 8,751 | fairtest.json b5.2025 | CHECKED |
| D11 | Pre-registered rule applied to 2024 development: Story 1 FALSE; Story 2 criteria met (rank CI excludes 0 AND top-third event share 73% ≥ 50% AND size MAE 5,514 < 8,411) | DECISIONS 2026-11-12 B1/B5; fairtest.json | CHECKED |
| D12 | Pair product semantics: warnings first (model-ordered), model fills the budget; 2024 k=10/15 pair catches 24/30% — BELOW model alone (45/52%); superiority only at k≥30 | fairtest.json curves.2024, b5 pair_product | CHECKED |
| D13 | Warning-day model recall (per-county budgets, 2024): surfacing the top-k warning days by model score catches 8/11 events at k=10, 10/11 at k=15, 11/11 at k=30+ | fairtest.json b5.2024 model_alone_on_warning_days | CHECKED |
| D14 | Test-set weather rule: Open-Meteo Previous Runs `_previous_day1` hourly → daily county-MAX over the frozen tripod; training rows observed weather (archive starts Jan 2024) | fairtest.py; realforecast.py (same construction) | CHECKED |
| D15 | Warning eligibility: wind/fire-weather products HW/WI/EW/FW/SR/SV/WS at SIG W/Y/A, county code + pre-registered zones (alameda/contracosta CAC001/13 + CAZ508/510/515; santaclara CAC085 + CAZ512/513/515/529; sonoma CAC097 + CAZ503/504/506) | fairtest.py WARN_UGC; DECISIONS A3 | CHECKED |
| D16 | Gairtest helpers are unit-tested (pair ordering, tight-budget, never-exceeds-depth, McNemar exact, Spearman CI bounds) — pytest 52 passed | tests/test_fairtest.py | CHECKED |

## Table E — Live prediction log (`data/live_log/`, `src/daily_log.py`)

| # | Claim (abbreviated) | Evidence source | Status |
|---|---|---|---|
| E1 | Log schema `outage-ahead-live-log/2`: one immutable JSON per target date, issued before the day; all four counties side by side, each with model flag (peak ≥ 10,000), official-warning flag (NWS alerts, pre-registered zones), and gust flag (≥50 km/h, never tuned); Alameda = frozen shipped model (sha256 5c2f59384350bfcb) | 2026-11-13.json; src/daily_log.py docstring | CHECKED |
| E2 | Warning flag source: NWS alerts API (api.weather.gov), US gov public domain; called with `zone=`; filter = wind / red-flag / fire-weather / severe-thunderstorm; covering test = onset ≤ target < expires (end-of-day issue); parse/fetch failure = null flag + error string, never faked; IEM VTEC archive stays the fair-test source | `live_warning_flag()`; tests/test_daily_log.py; VERIFIED 2026-11-12 | CHECKED |
| E3 | Weather fallback: open-meteo live forecast host refused connections 2026-11-12 22:49 PT (archive/previous-runs hosts fine); fallback = NOAA NWS gridpoint forecast for today+target only, explicit unit conversion (degC/F, km/h/m/s, mm/in), per-county source label recorded in the file; never silently swapped; 2026-11-13 was issued on open-meteo after it recovered | `_forecast_frame()`; daily_log.py docstring | CHECKED |
| E4 | 2026-11-13 issuance (issued 2026-11-12 22:59 PT): gusts 68/70/55/62 km/h, precip 42/33/24/50 mm, no warnings active, model peaks 1,746 / 507 / 124 / 1,519 (Alameda shipped model; others live-fit labeled "not the shipped product", train 2023–2025, 1,093 rows) | 2026-11-13.json | CHECKED |
| E5 | Live log NOT yet approved for the scheduled ~7:00am run (user action); no log before 2026-11-12 exists; scoring waits for a verified same-day source (A2) | daily_log.py --score; STATUS | CHECKED (limits) |
| E6 | A1 gates green: 8 hermetic tests added; pytest 60 passed; src/stress.py ALL CLEAR | tests/test_daily_log.py; stress.json | CHECKED |
| E7 | Same-day truth source VERIFIED: Cal OES "Statewide Power Outages (Public View)" county layer (PG&E/SCE/SDG&E/SMUD public maps; "no restrictions on public use" on data.ca.gov; ~15-min updates; current values only; only incidents located inside the county counted). ODIN/PowerOutageTracker/EAGLE-I-current all REJECT — see DECISIONS 2026-11-12 A2 | ArcGIS layer query 2026-11-12; data.ca.gov listing | CHECKED |
| E8 | First snapshot taken 2026-11-12 (22:xx PT): ALA 30/5i · CONTRA 18/6i · SC 242/9i · SON 21/1i — routine night; identical to MassOutage's PG&E readout → independent cross-check passes | data/truth/2026-11-12.json | CHECKED |
| E9 | Scorer built: `daily_log.py --truth` (snapshot append) · `--score` (fills scored from the max snapshot of the target day); 4 hermetic tests; routine day counts (~30–250 customers) expected far below the 10k storm threshold | src/daily_log.py; tests/test_daily_log.py | CHECKED |
| E10 | Live log still NOT scheduled (needs user approval for ~7:00am run + hourly truth snapshots); 2026-11-12 was a MANUAL run; Nov-13 onward may not exist until approved | STATUS; WIN_PLAN sec. 7 | FLAG — user |

## Table G — B2 LOCO (`report/one_model_16.json`, frozen design reused; no tuning)

| # | Claim (abbreviated) | Evidence source | Status |
|---|---|---|---|
| G1 | 2024 LOCO (leave-one-county-out): all16 105 events, catch10 45%, catch30 57%; new12 clean 72 events 44%/56%; all4 33 events 45%/61% | one_model_16.json loco.2024 + pooled.2024_* | CHECKED |
| G2 | 2025 LOCO: all16 72 events 29%/42%; new12 clean 55 events **25%/36%**; all4 17 events 41%/59% | one_model_16.json loco.2025 + pooled.2025_* | CHECKED |
| G3 | Both years pooled: all16 177 events 39%/51%; new12 clean 127 events 36%/47%; all4 50 events 44%/60% | one_model_16.json pooled.both_* | CHECKED |
| G4 | Sacramento hardest (2024 42% / 2025 43%); EAGLE-I counts every utility in-county (SMUD included); utility-mix limitation stated, not fixed | one_model_16.json; DECISIONS B2 LOCO | CHECKED |
| G5 | 16 qualified counties selected ONLY by the pre-registered rule (complete 2021-25 + >=5 hold-out event-days; 178/224 event-days; exclusions all <5 events) | b2_county_audit.json; DECISIONS | CHECKED |
| G6 | LOCO numbers are perfect-weather (observed), label as such; the B7 real-forecast pass on the same 12 counties is the next step | DECISIONS B2 LOCO + fairtest.py construction | CHECKED (limit labeled) |

| E11 | 2026-11-13 scored: actual peaks ALA 30 · CONTRA 18 · SC 241 · SON 21; Alameda storm NOT called; predicted peaks 1,746/507/124/1,519; gust rule YES ×4; model NO ×4 | data/live_log/2026-11-13.json; data/truth/2026-11-13.json | CHECKED |
| E13 | Battery-life source VERIFIED: Inogen One G4 (~5h @ setting 1), Rove 4 (3h12/6h07), Rove 6 (6h15/12h45), Rhythm P2 (~5h/1h50), Zen-O (~4-8h), OxyGo NEXT (~13h); keep 4/8/12h duration labels; unit dependence named; no battery-life claim without it | DECISIONS 2026-11-13 B6 | CHECKED |
| E14 | IEM watchwarn.py export Flap-Failed from this IP Nov 13 (300+ consecutive header-only responses; server bounced healthy only in short bursts). API v1 VTEC endpoints only offer point-in-time/storm-polygon views, not county-zone historical counts. Warning baseline runs on the 5 MTR counties only (marin, monterey, sanfrancisco, santacruz, sanmateo); HNX (kern) and STO (nevada, placer, plumas, sacramento, sanjoaquin, solano) recorded as not-available; never faked | DECISIONS 2026-11-13 IEM outage; b7.json | CHECKED |
| E12 | 2026-11-14 issuance: gusts 13-19 km/h, calm day forecast; model peaks 1,232-1,329; no warnings active at issue time | data/live_log/2026-11-14.json | CHECKED |

## Table H — B7 clean 12-county test (`report/b7.json`, pre-registered in DECISIONS)

| # | Claim (abbreviated) | Evidence source | Status |
|---|---|---|---|
| H1 | 2024 clean 12-county real-forecast k=30 (72 events): loco 38/72 = 53%; per-county 39/72 = 54%; persistence 28/72 = 39%; logistic 33/72 = 46%; gust 24/72 = 33%; warning 11/72 = 15%; climatology 5/72 = 7% | b7.json pooled.2024 + tests on 2024 rows | CHECKED |
| H2 | 2025 clean 12-county k=30 (55 events): loco 20/55 = 36%; per-county 20/55 = 36%; persistence 21/55 = 38%; logistic 14/55 = 25%; gust 17/55 = 31%; warning 2/55 = 4%; climatology 4/55 = 7% | b7.json pooled.2025 | CHECKED |
| H3 | Both years pooled (127 events), k=30: loco 46% CI [0.370, 0.543]; per-county 46% [0.378, 0.551]; persistence 39%; logistic 37%; gust 32%; warning 10% CI [0.055, 0.158]; climatology 7% | b7.json both_years_k30 | CHECKED |
| H4 | Paired k=30 both years: loco_vs_logistic +8.66pp (CI excludes 0; 19:8; p = 0.052); per_county_vs_logistic +9.45pp (CI excludes 0; 18:6; p = 0.023); loco_vs_warning +35.4pp (CI excludes 0; 49:4; p ≈ 0.000); per_county_vs_warning +36.2pp (CI excludes 0; 49:3; p ≈ 0.000); logistic_vs_warning +26.8pp; gust_vs_warning +22.0pp | b7.json both_years_k30 paired | CHECKED |
| H5 | Pre-registered adoption rule applied EXACTLY: loco fails "≥10pp over EVERY strong baseline" on logistic (+8.66); per-county fails on logistic (+9.45). **The frozen four-county pack ships unchanged; pooled model is reported "tested and not adopted"** | DECISIONS 2026-11-13 B7 | CHECKED |
| H6 | Warning baseline ran on 5 of 12 counties ONLY (marin 200, monterey 296, sanfrancisco 162, sanmateo 232, santacruz 145 wind/storm/fire-weather products 2021-2025 from IEM office MTR). Kern (HNX) and STO office counties (nevada, placer, plumas, sacramento, sanjoaquin, solano) NOT available — IEM watchwarn.py unreachable from this IP (DECISIONS 2026-11-13). Never faked | DECISIONS 2026-11-13 IEM outage | CHECKED |
| H7 | 2025 on new counties is the clean year; 2024 also clean; four-county 2025 stays labeled "already known" — none of the 12 were evaluated per county for any project decision | DECISIONS; b2_county_audit.json | CHECKED |

## Flags (nothing judge-facing ships until cleared)

| Glag | What it needs | Owner |
|------|---------------|-------|
| F1 | ~~Probability quotes (94.7%, 99.1%) must pass 2.8 calibration before staying in the final PDF/video~~ RESOLVED Nov 11: 2.8 ran and FAILED the gate (Brier model 0.022 vs climatology 0.016 vs persistence 0.015; days scored 90%+ were storms 2/8) → quotes REMOVED everywhere; ranks + measured catch rates only; app relabeled "alert score". ("18.2% detection" stays — it is a measured catch rate, not a probability) | agent (done) |
| F2 | Neighbor hook: REMOVED from PDF Summary and video on 2026-12-01; nothing to confirm | n/a |
| F3 | Ref #10 names a public GitHub repo; user decides repo-publicity (item 3.7). If private, reword to "reproducible package available on request" | **user** |
| F4 | ~~A51 test-count "10 behavior tests" re-verifies at this session's pytest run~~ RESOLVED Nov 11: pytest 15 passed; PDF wording made count-free | agent (done) |

Audit history: Nov 10 first pass caught and fixed — issue-day vs storm-day dates in PDF/outreach,
99.3%→99.1% in the video, row counts 242,462→242,470 and 166,449→162,154, "fifteen-minute rows"
cadence wording, video "9,447 people"→"9,447 devices" (Nov 11). Guiding question verified
verbatim Nov 11 (was a flag; now CHECKED A1). Test-count wording made count-free Nov 11 (A51).

## Phase-1 additions — computed Nov 11, sources on file, NOT yet in judge-facing copy

These numbers exist in `report/bay_stats.json`, `report/duration.json`, `data/live_log/`.
When they enter the PDF or video, they inherit these CHECKED rows.

| # | Claim | Evidence source | Status |
|---|-------|-----------------|--------|
| P1 | Bay-Area pooled-by-events (4 counties x 2 folds, 50 storm events, each fold flags its own top-k): watchlist catches 44% at top-10 (CI 30-58%) and 64% at top-30 (CI 50-76%) | `bay_stats.json` pooled.caught10_wl/caught30_wl; `bay_events.csv` | CHECKED |
| P2 | Same pooling for baselines: persistence 34%/38% (CI 22-48 / 24-52), climatology 4%/10%, detection layer 38%/52% | `bay_stats.json` pooled | CHECKED |
| P3 | Paired test vs persistence at top-30: model-only 17, persistence-only 4, both 15, neither 14 → diff +26pp, exact two-sided sign test p=0.0072 | `bay_stats.json` paired_watchlist_vs_persistence_top30 | CHECKED |
| P4 | Galse-alarm side: of 240 top-30 flag-days, 32 storms + 32 near-misses (≥5,000) = 64 useful (27%), 176 quiet | `bay_stats.json` false_alarm_side | CHECKED |
| P5 | Cost view: 5 flagged days catch 32%, 15 catch 56% (half), 90 catch 76%; 80% is NOT reached even at 90 flagged days — honest Phase-2 story (cold starts + grid-ops days) | `bay_stats.json` cost_view | CHECKED |
| P6 | Alameda frozen headline CI (metrics.json convention, guard-verified hit days): catch30 36% CI 9-64% — 11 events make it wide; the pooled 4-county number is the stable one | `bay_stats.json` alameda_frozen_headline_ci | CHECKED |
| P7 | Duration labels (N=500, holes break runs): dur4 107 events — model 3/9 @top-10/30 vs persistence 2/7, climatology 2/3; dur8 30 events — model 3/3 vs pers 1/2; dur12 14 events — model 0/2 vs pers 0/0 | `duration.json` labels | CHECKED |
| P8 | At the storm level N=10,000, no hold-out day sustains ≥4h (longest 3.75h, Feb 4 2024) — county-scale outage is a spike profile; the lasting harm lives in the ≥500 tail (Feb 4: 32.75h, Nov 6: 31h) | `duration.json` + storm-day table in console/evidence | CHECKED |
| P9 | Customer-hours harm target: model MAE 6,735 vs persistence 5,902 — the model does NOT beat yesterday's number on this smooth target (stated honestly; Phase-2 idea) | `duration.json` customer_hours | CHECKED |
| P10 | Live prediction log started: first forecast for 2026-11-12 issued 2026-11-11 00:14 local (weather-only, archive ends 2025-12-31, predicted peak 1,215, prob 0.00%, Moderate, gust 39 km/h, dry streak 9d); log immutable; scoring pending a verified same-day source | `data/live_log/2026-11-12.json`; `src/daily_log.py` | CHECKED |
