# Decision log (date, choice, reason, evidence)

Per WIN_PLAN.md rule 7. Newest at top. This file records choices and their evidence; STATUS.md
records work state. Every new model idea gets a tested-and-kept or tested-and-failed line here.

## 2026-12-01 (later) — PRE-REGISTERED: a threshold fixed in advance (prospective check)

Written before this analysis is run. Audit 2 (M5) found that the "ten days" budget is the
year's top ten scores ranked after the year ends; a real user cannot do that. This adds a check
that a family or county could actually run. It does not replace the headline.

- **Rule:** for each test year and county, the alert line is fixed using ONLY that fold's
  training years: the score of the 10th-highest day per training year, averaged over the
  training years (same model, same as-issued test rows as the headline / county packs). In the
  test year every day whose score is at or above that line is flagged, in date order, with no
  look-ahead. Same for k=30 (30th-highest).
- **Report, for the four headline counties and for all 16:** flags actually used per year (it
  can be more or less than k), big days caught, catch rate, and the same for the warning feed
  (which is already prospective). Also the after-the-fact top-k number beside it.
- **Wording rule:** the PDF must say plainly that the headline budget is ranked after the year,
  and give this prospective number next to it, whatever it is.
- **Implementation detail, fixed before the first run (not tuned on any result):** the score of a
  training year's days must be out of sample, because a gradient-boosted model scores the days it
  was trained on far above fresh days. So each training year is scored by the same regression head
  trained on the OTHER training years of that fold (leave-one-training-year-out, inside the fold;
  no test-year row is touched), using the observed-weather training rows. The line for k is the mean
  over the training years of that year's k-th highest score. Warning feed, prospective version: every
  day with an active relevant warning is a flag (no ranking, no cap). `src/prospective.py`.
- **Display wording (audit S4), rule unchanged:** the app now shows the baseline label as "baseline level — use official alerts", because the warning feed was measurable in only some baseline counties. The stored pre-registered label string is unchanged.

## 2026-12-01 — PRE-REGISTERED: product coverage expands from 4 to the 16 B2 counties

Written before any per-county number for the product is computed or looked at.

- **Choice:** the app, briefing and daily log cover all **16 counties that passed the B2 rule**
  (2026-11-12): alameda, contracosta, kern, marin, monterey, nevada, placer, plumas, sacramento,
  sanfrancisco, sanjoaquin, sanmateo, santaclara, santacruz, solano, sonoma. No county is added or
  dropped because of its result. The 31 PG&E counties that failed B2 are named in the app as
  "too few past outage days to measure (0-4 in 2024-25)", never silently left out.
- **Model:** the frozen design (same features, same per-county training, no re-tuning, no new
  features) is fitted per county. This is "coverage", not a new model: B7's verdict stands — the
  pooled LOCO model is "tested and not adopted", and the PDF headline (four counties, 42% vs 18% at
  a ten-day budget) does not change.
- **What each county card shows (fixed now):** that county's own held-out catch rate at k=10 and
  k=30 for 2024+2025 (train on earlier years only, B2/B7 fold rules), its event count, and the
  persistence and warning baselines beside it, from one script whose output file is committed.
- **Honest label rule (fixed now):** a county whose held-out k=30 catch rate is not above
  persistence, or which has fewer than 8 held-out events, gets the label "baseline level — rely on
  the official warning feed" instead of a confident card. It still appears; it is not hidden.
- **"Where" half:** emPOWER ZIP device counts and the nearest library / fire station table are
  pulled for each of the 16 counties with the same method as Alameda. A county with no emPOWER
  ZIP data says so.
- **Why:** the owner asked for the tool to serve beyond one county; B2/B7 already measured the
  frozen design on these counties, so coverage can grow without a new claim. Rules check
  (`.work/RULES_DIGEST.md`): Standard Track has no county limit; no fabricated data.

## 2026-11-19 — Part C decided: the project is a briefing budget, not a forecaster

- **Choice:** keep the domain and the data work; change what the project claims to be. The
  product is now stated as a **triage layer / briefing budget**: it turns the warning a county
  already receives into a ranked, budgeted watchlist (which days) plus a measured ZIP priority
  list (where). The PDF headline moves from "36% of 11 storm days" to the equal-budget
  comparison on four counties (42% at a ten-day budget against 18% for the warning feed, 80
  flags against 73) and the 12-county transfer test (45.7% of 127 big days at a 30-day budget).
- **Rejected number (important):** an earlier draft of this reframe used "4.5x the warning
  feed" from `b7.json` (45.7% against 10.2%). **That comparison is not like for like:** B7's
  warning baseline exists for only 5 of the 12 counties, while its denominator is all 127
  events, so the warning looks worse than it is. It is not used anywhere.
- **Also decided:** the title page no longer carries the words "Solo entry". The team list
  simply names the one student, which is accurate and compliant (a single-student team needs a
  teacher Team Leader, which this entry has a placeholder for). Nothing is hidden from a judge
  who asks.
- **Added:** a `TEAM_LEADER_ROLE` placeholder in Learning Achievements, because the guidebook
  requires describing how the Team Leader supported the team and no such support has happened
  yet. The student writes it; the build fails until it is filled.
- **Reason:** the official scoring guide gives Originality 10 points as the **first tie-break**
  and SI Solution 20 as the second. California awards two State Champions in this category, so
  ties are likely and are settled on exactly those two criteria. The old headline undersold a
  validated result and read as "the model is weak" when the finding is "the model beats the
  warning feed and does not beat a logistic regression".
- **Evidence:** Guidebook for Participation (October 2026) pp.9-10 (eligibility), pp.17-18
  (eight required sections), p.24 (scoring guide, tie-breaks); `report/fairtest.json` curves
  (4 counties, k=10 and k=30, both years); `report/b7.json` `both_years_k30`;
  `report/b7.md` warning-availability note.

## 2026-11-12 — Part B2: PRE-REGISTERED — PG&E county list frozen BEFORE any run

**Source of the candidate set (checked, not guessed):** PG&E Electric tariff book, "Operating
in the Counties of" (PG&E Tariffbook, Advice 6900-E, 2023-04-01) — PG&E "supplies electric
service in all or portions of 47 counties in the northern and central part of the State of
California" (Electric Preliminary Statement Part A). The 47 (FIPS verified against the Census
2023 Gazetteer, cached `data/raw/gaz_counties.zip`):

```
Alameda 06001 · Alpine 06003 · Amador 06005 · Butte 06007 · Calaveras 06009
Colusa 06011 · Contra Costa 06013 · El Dorado 06017 · Fresno 06019 · Glenn 06021
Humboldt 06023 · Kern 06029 · Kings 06031 · Lake 06033 · Lassen 06035 · Madera 06039
Marin 06041 · Mariposa 06043 · Mendocino 06045 · Merced 06047 · Monterey 06053
Napa 06055 · Nevada 06057 · Placer 06061 · Plumas 06063 · Sacramento 06067
San Benito 06069 · San Francisco 06075 · San Joaquin 06077 · San Luis Obispo 06079
San Mateo 06081 · Santa Barbara 06083 · Santa Clara 06085 · Santa Cruz 06087
Shasta 06089 · Sierra 06091 · Siskiyou 06093 · Solano 06095 · Sonoma 06097
Stanislaus 06099 · Sutter 06101 · Tehama 06103 · Trinity 06105 · Tulare 06107
Tuolumne 06109 · Yolo 06113 · Yuba 06115
```

**Tag rule (fixed before extraction):** lowercase county name, spaces and punctuation removed
(`sanluisobispo`, `contra costa` → `contracosta`… final spelling printed in the extraction report). Internal
points and the fixed ±0.35° NE/SW satellite rule come from the Gazetteer (INTPTLAT/INTPTLLONG),
exactly as for Harris TX (run_county) — never hand-picked, never re-picked.

**Inclusion rule (fixed):** a candidate is added to the pooled training/test set iff
  1. it has usable EAGLE-I rows in EVERY year 2021–2025 (file present, column normalizable —
     2023 uses the `sum` rename like the existing pipeline), and
  2. it has at least **5 event-days** (county daily peak ≥ 10,000 customers) pooled across
     2024 + 2025 (the hold-out years).
Every candidate's event count is published; a county failing (2) is excluded by the RULE and the
rule never bends for a result. No county is dropped for having a bad score.

**What B2 will report (fixed):** rows/year per included county; event-days 2024/2025; pooled
training row count; leave-one-county-out CV with the frozen design (same features/seeds/era rule —
no re-tuning); LOCO catch at k=10/15/30/50 vs the per-county frozen models and vs climatology;
per-county results printed for every included county.

**Use of the result (fixed):** B2 feeds B7 only — the untouched 2025 final test on NEW counties.
The four-county 2025 column stays labeled "already known" everywhere. The pooled model replaces
`src/model.pkl` only if B7's clean-held-out result beats the four-county frozen numbers at k=30
(pre-registered; the frozen Alameda pack ships unchanged otherwise).

**Files cached:** extraction streams each national `eaglei_<year>.bin` (zip) filtering FIPS
06001…06115; per-county CSVs cached to `data/processed/eaglei_<tag>_<year>.csv`; extraction report
`report/b2_county_audit.json`. Weather: Open-Meteo pull per included county (3-station NE/SW
±0.35° rule) cached as `data/processed/weather_<tag>_ti.csv`.

## 2026-11-13 — B6: battery-life source for duration thresholds — VERIFIED (Inogen/Zen-O/P2)

Home-oxygen backup batteries are NOT one-size; manufacturer specs:
- Inogen One G4 (pulse flow, common POC): up to ~5 h at Setting 1 (settings 2-3 much shorter)
- Inogen Rove 4: 3h12 / 6h07 (standard / extended battery) at Setting 1
- Inogen Rove 6: 6h15 / 12h45 (standard / extended battery) at Setting 1; at Setting 6, far less
- Rhythm P2: up to 5 h Setting 1, ~1h50 Setting 5
- Zen-O: ~4 h single / ~8 h with 2 batteries (pulse 2)
- OxyGo NEXT: up to 13 h with double battery

emPOWER keeps a count of electricity-dependent DME items — it does NOT identify which specific
unit a patient owns (stationary plugged-in vs pulse portable vs stationary), and the data
cannot tell us. What the public sources can say: these units cover roughly 2 to 13 hours.

**Decision (fixed now):** keep the 4 / 8 / 12-hour labels and state the reasoning — 4 h covers
only low-flow pulse units; 8 h covers the common extended-battery range; 12 h covers the best
portable units. The claims under these thresholds must name the unit dependence: "hours after the
power dies" depends on pulse setting; at higher flows, many units fall below 4 h. No battery-life
claim will EVER be made without naming this. The JUICE needed for the "breathing to live" case is
longer than any patient-level answer this project can verify from public data — say so.

**B2 model re-test for the long-outage label:** blocked until B7's adopted model exists (the
point of B6 is per-county long-term label counts with the held-out SELECTED model and blob
results; running it before B7 re-judges anything would be tuning on nothing). Tracked; not the
critical path for Part C.

## 2026-11-13 — Part B4: RUN — verdict: NO variant ships

`src/b4_variants.py` → `report/b4_variants.json` (2024 chooses, 2025 reported as-is).

2024 pooled catch at k=30: model 18/33 = 55% · logistic 19/33 = 58% · V1_C0.01 18/33 = 55% ·
V1_C0.1 19/33 = 58% · V3_blend 19/33 = 58% · V2 **unavailable** (this sklearn build lacks
`HistGradientBoostingRegressor(monotone_constraints=)`; logged as `v2_errors`, not replaced).
2025 (already known, reported as-is, not used to choose): model 11/17 = 65% · logistic 7/17 =
41% · V1_C0.01 11/17 = 65% · V1_C0.1 11/17 = 65% · V3_blend 11/17 = 65%.
(Full table in `report/b4_variants.json`. V1's k=10 cut is 59% vs logistic's 35% in 2025 — noted
for completeness, not a decision input.)

Paired tests (2024, k=30): every variant vs model and vs logistic — all McNemar p=1.0
(model vs V1: 5/5 and 4/5 discordant pairs; vs V3: 2 vs 1).

**Verdict (pre-registered rule):** logistic bar (58%) not beaten by any variant; nothing is
simpler-and-better. **V1, V3 killed. V2 killed by construction (unavailable).** The frozen
model ships on; the logistic-tie honesty stands. Argue-and-compare-2024-only policy held:
2025 numbers were not used to choose.

## 2026-11-13 — Part B4: PRE-REGISTERED — simpler and steadier model variants (decide on 2024 only)

Question: does a simpler, steadier model family beat the trees on equal budget, or match them
with more stability? The frozen model stays untouched; variants live only inside this line and
ship nowhere unless they survive the rule below.

**Panel:** the same fair-test construction as B1/B5 (four counties; test rows = as-issued
previous_day1 forecast; observed-weather training rows; era-anchored folds on the same frame
add_features et al.), 2024 is the ONLY year used to keep/drop; 2025 reported after, labeled
"already known", never used to choose. Budgets k=10/15/30/50; primary k=30; metric = pooled
event catch; paired McNemar + bootstrap CI for each variant vs (a) frozen model and (b) A3
logistic. n printed next to every number.

**Variants (fixed, no others):**
- **V1** logistic with stronger shrinkage: median-impute + train-fit StandardScaler; L2
  C in {0.01, 0.1}; `class_weight="balanced"`; seed 0. Report both (both are the test).
- **V2** single shallow HGB regressor: max_leaf_nodes=7, min_samples_leaf=30,
  `monotone_constraints` = +1 on {wind_next, gust_next, wet_wind_next} (indices 10, 11, 17 in
  FEATS) and 0 elsewhere, i.e. gust never lowers predicted risk. If monotone constraints are not
  supported on this sklearn build, V2 is logged as unavailable and not replaced by a look-alike.
- **V3** blend: elementwise average of the frozen model's rank and the A3 logistic rank
  (rank-averaged; rank of N items = (N - rank + 1)/N, ties get the same rank).

**Keep/drop rule (fixed):** a variant ships nowhere unless, on 2024 at k=30, it beats the
A3 logistic's pooled catch (58% seen, quoted from fairtest.json for reference only) OR matches
it AND its McNemar-vs-model result is at least as good in the V's favor with no degradation. If
neither bar is met, the variant is killed and reported as tested-and-failed in DECISIONS with
numbers — same kill rule as WIN_PLAN v4. Otherwise the winner is named and carried into B7
(the clean untouched-2025 new-county test).

**Excluded from scope:** any new feature, any re-tuning of the frozen design — this line tests
model families only, not features.

## 2026-11-13 — Part B7: PRE-REGISTERED — the one clean final test on the 12 NEW counties

Purpose (WIN_PLAN B7). The four-county 2025 numbers were seen before (labeled as such) — they
cannot break ties. This is the clean confirmation: the 12 pre-registered-qualified counties the
audit named, their 2024 AND 2025 (never evaluated per county, only the RULE evaluated them), test
rows = as-issued previous-runs day-1 forecasts exactly like B1/B5, training rows observed, 3-year
era-anchored folds, scaled share-of-customers target.

**Zones (fixed by zone geography from the api.weather.gov zones listing 2026-11-13, NOT from any
result): the mapping follows zone-name geography covering the county, the same "cover" convention
as the A3 sets.**

- kern (HNX): CAZ309 CAZ310 CAZ313 CAZ314 CAZ315 CAZ316 CAZ332 CAZ333 CAZ334 CAZ335 CAZ336 CAZ337
  CAZ338 CAZ339 (Buttonwillow/Delano/Buena Vista/Bakersfield/S End/Kern River Valley/Piute Walker/
  Tehachapi/Grapevine/Frazier Mt/Indian Wells/Mojave Desert Slopes/Mojave Desert)
- marin (MTR): CAZ502 CAZ505 CAZ506
- monterey (MTR): CAZ516 CAZ517 CAZ528 CAZ529 CAZ530
- nevada (STO): CAZ131 CAZ132 CAZ133 CAZ134
- placer (STO): CAZ131 CAZ132 CAZ133 CAZ134
- plumas (STO): CAZ129 CAZ130
- sacramento (STO): CAZ154 CAZ157
- sanfrancisco (MTR): CAZ006 CAZ509
- sanjoaquin (STO): CAZ158 CAZ159 CAZ160 CAZ161 CAZ162
- sanmateo (MTR): CAZ508 CAZ509 CAZ512
- santacruz (MTR): CAZ512 CAZ529
- solano (STO): CAZ151 CAZ153 CAZ155 CAZ156

**IEM VTEC files** (watchwarn.py 2021–2025 per office; row counts recorded in the run report):
the STO and HNX archives pull intermittently (archive crates header-only ~50% of attempts);
the retry-wrapper pulls any file repeatedly until it passes an integrity check (bytes > 100 KB and
the embedded CSV parses), and the per-year byte sizes are printed by the run. MTR files are already
cached (iem_mtr_2021..2025_W.csv, used by the fair test). Every pull is cached; nothing re-pulled
for results.

**Methods (fixed):** the fair-test set — model (LOCO, pooled fold: the 15 OTHER counties in each
fold, exactly like src/b2_loco.py's design), per-county model (the county's own frozen design,
like the per-county path in multi_county.py), warning rule (SIG W/Y/A × PHENOM HW/WI/EW/FW/SR/SV/WS
over the county's zone set), gust rule (≥50 km/h), logistic regression, persistence, climatology.
Two framings: (a) LOCO-pooled (the shipping candidate) and (b) per-county frozen models.

**Metrics (fixed):** pooled event catch at k=10/15/30/50 per frame, equal flag budgets, n printed
every time; bootstrap 95% CI (10k, seed 0); paired McNemar + paired bootstrap CI vs logistic and
vs warning; 2024 and 2025 reported separately (both clean) and pooled.

**Decision rule (fixed in advance):** the pooled model is ADOPTED as the product's primary ranker
only if on the 12 clean counties, k=30, both years pooled:
  1. LOCO-pooled catch beats every strong baseline (warning, gust, logistic) by ≥10 points AND
     the paired bootstrap 95% CI vs that baseline excludes 0; OR
  2. (if (1) fails) per-county models beat every strong baseline by ≥10 points with CI excluding 0
     — in which case the adoption is per-county, not pooled.
Otherwise the frozen four-county pack ships unchanged and the pooled model is reported as
"tested and not adopted". WHO DECIDES: the user (Part C) after seeing the table. This rule is not
re-opened after seeing results.

**Failure handling:** if any IEM office archive repeatedly fails its integrity check, that office's
warning baseline is absent from the table (marked), never faked; the model comparison proceeds on
the other baselines and says so. No alert-match count by hand, no zone re-picking after results.

## 2026-11-13 — Part B2 LOCO: RUN (frozen design, reused one_model verbatim; no re-tuning)

`src/b2_loco.py` on the 16 qualified counties, era-anchored folds, all 16 internal-point
tripods (rule applied uniformly; frozen per-county tripods remain only for the four shipped
counties), scaled share-of-customers target, yearly customer counts from EAGLE-I 2024.
`report/one_model_16.json`; rows/year from `report/b2_county_audit.json`.

**Pooled LOCO catch (leave-one-county-out):**
- 2024: all16 105 events catch10 **45%** catch30 **57%**; new12 (clean) 72 events
  **44% / 56%**; all4 33 events **45% / 61%**
- 2025: all16 72 events catch10 **29%** catch30 **42%**; new12 (clean) 55 events
  **25% / 36%**; all4 17 events **41% / 59%**
- both years: all16 177 events **39% / 51%**; new12 (clean) 127 events **36% / 47%**;
  all4 50 events **44% / 60%**

**Read honestly:** the pooled model generalizes to unseen counties at about the same skill
as the per-county frozen models (all4 2025 LOCO 59% vs 65% frozen — county history helps a
little in the harder test year). Sacramento is the hardest nut (2024 42% / 2025 43%) and the
mixture is real: EAGLE-I counts every utility in the county (SMUD included), while the county
features in the pooled model cannot tell utilities apart. Stated as a limitation, not fixed.
No county was re-tuned. The 2025 column is NOT clean for the four original counties — only the
12 new counties are clean.

**What B7 needs now:** the same 12 clean counties run through the FULL fairtest protocol
(real previous-runs day-1 forecasts, equal budgets, warnings + gust + logistic + persistence +
climatology) — see next entry — then P3 decides Ship-pooled vs frozen. The pooled-vs-frozen
decision rule stands as pre-registered (ship pooled only if B7 shows it beating the frozen
four-county numbers at equal budget; otherwise the frozen pack ships and the pooled model is
reported as tested-and-not-adopted).

## 2026-11-12 — Part B2 AUDIT RESULT (after the frozen rule; not a choice)

**Included set after the pre-registered rule: 16 counties** — alameda,
contracosta, kern, marin, monterey, nevada, placer, plumas, sacramento, sanfrancisco,
sanjoaquin, sanmateo, santaclara, santacruz, solano, sonoma. Pooled 2024+2025 event days =
**178** (of 224 across all 47). Big counts: sacramento 26, santaclara 18, monterey 17,
sanmateo 15, santacruz 15, sonoma 15. Exclusions are ALL "fewer than 5 hold-out event days"
(28 counties) — none excluded for missing data; none excluded for bad results. Per-county
detail: `report/b2_county_audit.json`. 2024+2025 event-day table will be printed in full in the
PDF (with the exclusion rule stated).

## 2026-11-13 — Part B7: RUN — the one clean final test, pre-registered cut — verdict recorded as-is

`src/b7_compare.py` → `report/b7.json` (+ figure `report/fig_b7.png`). 12 clean counties
(kern, marin, monterey, nevada, placer, plumas, sacramento, sanfrancisco, sanjoaquin,
sanmateo, santacruz, solano); 2024 and 2025 (both clean — none evaluated per county);
real as-issued previous-runs day-1 forecasts, observed-weather training rows, era-anchored
3-year folds, equal flag budgets k=10/15/30/50, pooled event catch + bootstrap/McNemar.

**Warning baseline coverage (IEM watchwarn.py was NOT answered for HNX/STO offices this
session — recorded 2026-11-13 above):** 5 of 12 counties have verified non-empty IEM files and
pre-registered warning products counts: marin 200, monterey 296, sanfrancisco 162, sanmateo 232,
santacruz 145 (wind/storm/fire-weather, SIG W/Y/A, 2021-2025). The other 7 report
"not available — never faked" in the artifact.

**2024 (72 events), k=30:** loco 38/72 = 53% · per-county 39/72 = 54% · persistence 28/72 = 39%
· logistic 33/72 = 46% · gust 24/72 = 33% · warning 11/72 = 15% · climatology 5/72 = 7%
**2025 (55 events), k=30:** loco 20/55 = 36% · per-county 20/55 = 36% · persistence 21/55 = 38%
· logistic 14/55 = 25% · gust 17/55 = 31% · warning 2/55 = 4% · climatology 4/55 = 7%
**Both years pooled (127 events), k=30:** loco 46% [0.370, 0.543] · per-county 46% [0.378, 0.551]
· persistence 39% [0.299, 0.465] · logistic 37% [0.284, 0.457] · gust 32% [0.244, 0.409] ·
warning 10% [0.055, 0.158] · climatology 7% [0.032, 0.118].

**Paired tests, k=30, both years pooled:**
- loco vs warning +35.4pp, CI [+0.260, +0.449] — excludes 0; McNemar 49:4, p ≈ 0.000
- per_county vs warning +36.2pp, CI [+0.268, +0.457] — excludes 0; McNemar 49:3, p ≈ 0.000
- logistic vs warning +26.8pp, CI [+0.173, +0.362] — excludes 0; McNemar 40:6, p ≈ 0.000
- gust vs warning +22.0pp, CI [+0.126, +0.315] — excludes 0; McNemar 35:7, p ≈ 0.000
- loco vs logistic +8.7pp, CI [+0.008, +0.165] — excludes 0; McNemar 19:8, p = 0.052
- per_county vs logistic +9.4pp, CI [+0.024, +0.165] — excludes 0; McNemar 18:6, p = 0.023
- loco vs persistence: NOT computed this session (add only via a dated amendment before any future run)
- gust vs logistic −4.7pp, CI [−0.142, +0.047], p = 0.418 (gust does not beat logistic reliably)

**Pre-registered decision rule (fixed 2026-11-13, Part B7, unchanged before seeing results):**
adopt the pooled model only if (1) LOCO-pooled beats EVERY strong baseline (warning, gust,
logistic) by ≥10pp with paired bootstrap 95% CI excluding 0 — **FAILS on logistic
(+8.66pp)**; or (2) failing (1), per-county models meet the same bar — **FAILS on logistic
(+9.45pp)**. **Therefore: the frozen four-county pack ships unchanged; the pooled model is
reported as "tested and not adopted".** No new cuts were opened post-hoc; the rule is exact.

**What this means for the story choice (Part C, user decides):**
- Story 1 is dead everywhere. It was already false on 2024 four-county; B7 confirms dead.
- Story 2 is SUPPORTED by the B5 warning-conditional evidence (2024: Spearman 0.34 CI
  [0.10, 0.56]; top third 8/11 warning-day events; size MAE 5,514 vs 8,411 vs warning-day mean).
  B7 shows model > warning in the new counties with decisiveness (+35pp, p ≈ 0.000), though the
  data is partial (5 of 12 counties) and warnings are near-zero capture there.
- **Story 3 (honest non-win: model finishes behind one or more simple rules) is a REAL candidate
  now**: on 2025 alone, persistence edges LOCO-pooled (38% vs 36% k=30). That's one year, n=55.
- the pair product vs warning is decisive, same as fairtest; warning's eligibility-caps are
  aggressive in new counties (flags/county-year 3.2–7.1 vs pre-existing 8.25–19.5 in 2025)

**Product decision implication:** Part C's table will tell the user the four-county pack ships
as-is; the pooled model is honestly "tested and not adopted" (as pre-registered). The fair-test
B5 work stands on its own as the evidence for the ranking-and-size story slice.

## 2026-11-13 — IEM archive outage from this IP (observed Nov 13): B7 warning baseline reduced honestly

The Iowa Environmental Mesonet "watchwarn.py" export flap-fails from this host: repeated straight
300+ empty 1,688-byte responses despite dozens of probes succeeding at other moments; the API v1
VTEC endpoints only offer point-in-time status (`vtec/events_status`) or storm-based polygon
events (`vtec/sbw_interval`), NOT county-zone historical counts — API v1 cannot support the
pre-registered B7 warning-baseline shape without a different definition, and a different
definition cannot be swapped in after the fact.

**B7 decision (fixed now, before running B7):** the warning baseline is computed ONLY for the
5 counties whose IEM office files are cached and verified present: marin, monterey, sanfrancisco,
santacruz, sanmateo (all MTR office, cached `iem_mtr_2021..2025_W.csv`; warning-rule counts
verified present for each: 2021=17-52 products/county, 2023=44-109, 2024=28-57, 2025=28-52).
The 7 counties whose offices did NOT respond in this session — kern (HNX), nevada, placer,
plumas, sacramento, sanjoaquin, solano (STO) — carry the warning baseline as "not available for
this test; never faked; IEM failed from this IP Nov 13 (consecutive header-only responses);
documented by this line". Their model/logistic/gust/persistence/climatology numbers all still run.

Warnings verified present for MTR-covered counties (row counts from the cached IEM files):
marin 2021-2025: 23/29/62/42/44; monterey: 52/26/109/57/52; sanfrancisco: 29/23/44/31/35;
sanmateo: 43/29/68/43/49; santacruz: 25/17/47/28/28.

The MTR office test file succeeded at isolated moments today (Nov 13 10:37 and 12:43
attempts) but became wall-to-wall header-only later the same day — the IEM tooling is NOT
failing because of our params; the IP is rate-limited by the host after our own hammering. Lesson recorded: never fire
IEM requests in bursts; single spaced pulls only; the IEM owner and lessons will be reported in
DECISIONS (their contact = "akrherz@iastate.edu" from the API index page) so the user can, at
their own discretion, email about a higher allowance if this ever matters again.

## 2026-11-13 — Part A2: same-day county outage truth source FOUND and VERIFIED (+ scorer built)

Candidates checked this session (all terms/coverage checked against live endpoints):
- **EAGLE-I current** — NOT same-day: the 2026 file is an empty 22-byte zip today; 2025 was
  released ~Feb 2026. Only annual releases. REJECTED as same-day.
- **ODIN Real-time Outages (County)** (DOE/ORNL Open Energy Data Portal) — 95 CA incidents
  today, ALL from SCE (Fresno/Kern/…) plus one PacifiCorp (Siskiyou); **PG&E is not a participant**;
  zero records for alameda/contracosta/santaclara/sonoma; license not asserted. REJECTED for NorCal.
- **PowerOutageTracker** (CC-BY API) — CA coverage is ODIN-limited (utility-level SCE) + Maryland;
  no NorCal county detail. REJECTED for PG&E counties.
- **MassOutage** (free API) — aggregates PG&E's public map; all four counties report live
  (ALA 30, CONTRA 19, SC 242, SON 21 @ 2026-11-13T07:15Z; matches Cal OES numbers exactly).
  Unofficial, partial coverage, no SLA. Used ONLY as an independent cross-check, NOT as source of record.
- **Cal OES "Statewide Power Outages (Public View)" — "Power Outages by County" ArcGIS layer**
  (`BLN4oKB0N1YSgvY8/arcgis/rest/services/Power_Outages_(View)/FeatureServer/2/query`):
  Public ("no restrictions on public use", data.ca.gov); updated ~15 min by the state from
  utilities' public outage maps; PG&E covers the Bay Area. VERIFIED 2026-11-12: query works,
  county counts match the two independent aggregators digit-for-digit.
  **This is the same-day truth source.** Stated limits: current values only (no history — hence
  snapshots), only incidents located inside the county boundary are counted, PG&E/SCE/SDG&E/SMUD
  only (no smaller munis).

Implementation: `src/daily_log.py --truth` appends a timestamped Cal OES county snapshot to
`data/truth/<date>.json`; `--score` fills `scored` per log from the max snapshot of the target
day (customers by county; Alameda storm flag). `data/truth/2026-11-12.json` snapshot 1 taken
22:xx PT (ALA 30/5i, CC 18/6i, SC 242/9i, SON 21/1i — a routine night, useful live baseline).
Snapshot must be scheduled (hourly) for storm days; scheduling needs the user's approval.
pytest 64 passed (4 new truth tests); stress ALL CLEAR.

**Scoring caveat for judge-facing copy:** Cal OES county counts lag PG&E's map by ~15 min and
locate incidents inside county boundaries; small muni utilities (e.g., Alameda P&T, Palo Alto)
are not in the PG&E feed. So "storm day (≥10k)" from Cal OES is a slightly lower-count estimate
than EAGLE-I's camera-by-camera measurement — say so wherever the live log is used. EAGLE-I
stays the gold standard for the official year-end check.

## 2026-11-12 — Part A1: live log now four counties with the three flags side by side

`src/daily_log.py` rewritten (schema 2). Per county per day, issued BEFORE the target day:
  1. model flag: predicted peak >= 10,000 (Alameda = frozen shipped `src/model.pkl`; the other
     three counties = LIVE-FIT of the frozen design — same FEATS/hyperparameters/seeds, trained
     on the last 3 complete years 2023–2025 and refit at issue time; labeled "NOT the shipped
     product" in the log; 2023 remains outside the headline metrics, per the era rule);
  2. official warning flag: NWS alerts API (api.weather.gov, US gov, public domain; VERIFIED
     2026-11-12 via `zone=` param), wind / red-flag / fire-weather / severe-thunderstorm
     products, zones pre-registered in the A3 entry; flag = covering product for the target day,
     known to the API at issue time. Fetch/parse failure → null flag + error STRING, never faked;
  3. gust flag: forecast gust >= 50 km/h (the frozen rule; threshold never tuned).

- **Weather fallback fired and stayed honest:** at 22:49 PT the open-meteo live forecast host
  refused ALL connections (8 retries, every UA) while archive/previous-runs hosts answered fine
  — a host-specific outage. The script now falls back to the NOAA NWS gridpoint forecast
  (api.weather.gov) for today+tomorrow only, with unit conversion written explicitly (degC/F,
  km/h or m/s, mm or in) and per-county source labels recorded in the file. (The 2026-11-13 log
  ended up using open-meteo — the outage was intermittent — but the fallback is live and tested.)
- **Logged 2026-11-13 at 22:59 PT** (issued for target 2026-11-13): a genuinely windy, rainy
  night (gusts 55–70 km/h, 24–50 mm): warning flag NO ×4; gust flag YES ×4; model flag NO ×4
  (peaks 124–1,746; Alameda shipped model 1,746; alert score 0.00, Moderate).
  This is the first live fair-test-aligned entry; the live log is the one untouched test.
- **Tests:** 8 hermetic tests in `tests/test_daily_log.py` (NWS parser units, day-window filter,
  cover test, products filter, error path). pytest 60 passed; `src/stress.py` ALL CLEAR.
- **NOT done / waiting on user:** the scheduled ~7:00am daily run needs the user's approval;
  until then each day the user says no, one day of proof is lost. Today's entry was run manually.
- Scoring still waits for a verified same-day county outage source (A2, next). If none passes
  VERIFY, the log stays unscored and the PDF says so.

## 2026-11-12 — Part B1/B5: fair test RUN (development year decided: Story 1 FALSE, Story 2 candidate)

`src/fairtest.py` implements the locked protocol above (four counties, real `_previous_day1`
previous-runs forecasts for test rows, observed-weather training, equal budgets 10/15/30/50,
methods = model/warning/gust/logistic/persistence/climatology/warning-first pair). Machine
readable in `report/fairtest.json`; human summary in `report/fairtest.md`; figure
`report/fig_fairtest.png`; gate green: pytest 52 passed (7 new tests in `tests/test_fairtest.py`).

**2024 development, k=30, 33 events (pooled catch):** model 18/33 = 55% [CI 36–73]; logistic
19/33 = 58%; pair 19/33 = 58%; gust 14/33 = 42%; persistence 12/33 = 36%; warning 11/33 = 33%
(19.5 flags available, k=30); climatology 1/33 = 3%.
- model vs warning +21pp (CI [0.00, +0.42], McNemar 10:3, p=0.092)
- model vs gust +12pp (CI [−0.09, +0.33], p=0.388)
- model vs logistic −3pp (CI [−0.18, +0.12], p=1.0) — logistic ties/beats the trees again
- pair vs warning +24pp (CI [+0.09, +0.39], 8:0, p=0.008) — decisive vs the official baseline
- pair vs model +3pp (CI includes 0, p=1.0) — the pair does not beat the model on recall

**B5 2024 (78 warning days, 11 warning-day events):** Spearman 0.34, 95% bootstrap CI
[0.10, 0.56] (excludes 0); top third by model score held 8/11 = 73% of warning-day events
and 70% of warning-day customers; size MAE 5,514 vs 8,411 for the pooled training-window
warning-day mean (mean 8,803 over 105 training warning days) — ~34% closer.

**2025 final pass (already known for these four counties — sanity check, NOT clean):** 17 events;
k=30: model 65% [0.41–0.88], gust 71%, pair 65%, logistic 41%, warning 12%. 2025 B5: n=2 events;
Spearman 0.30, CI [−0.07, 0.61] (includes 0); 2/2 in top third; size MAE 3,876 vs 6,957.

**Pre-registered Part C rule applied to 2024:** Story 1 is FALSE (model does not beat gust or
logistic by 10pp at k=30; no paired CI excludes 0). Story 2 criteria ARE met on the development
year (CI excludes 0; top-third 73% ≥ 50%; size MAE 5,514 < 8,411). **Story is NOT declared** —
the plan's selection waits for B2 (more counties) + B7 (one clean 2025 pass on held-out
counties). If B2/B7 disagree with 2024, Story 3 stays on the table. Four-county 2025 is reported
as-is and labeled known, never used to choose the story.

**What the product claim must say (if Story 2 survives B7):** warnings say WHEN; the model
ranks and sizes (ordering puts 73% of a warning year's big storms in the top third; size
estimates ~34% tighter than the warning-day average) — NOT that the pair finds storms the model
alone would miss (+3pp, p=1.0). No probability quotes anywhere (calibration remains FAILED).

**No silent re-tuning:** the logistic number 19/33 is reported in the same table as the model;
the gust rule's 71% in 2025 is reported; warnings' 12% in 2025 is reported (eligibility-capped,
stated). Every number has a row in `report/claims.md` (Table D).

## 2026-11-12 — Part A3: Part B fair-test protocol PRE-REGISTERED (v4, locked before any run)

This is written before `src/fairtest.py` exists or any Part B number is seen. If the code
cannot implement a line exactly, the line is amended here first and the amendment is dated.

**Question.** At the same number of flagged days per county-year, using the forecast that
actually existed the evening before, does the model catch more next-day >=10,000-customer
storm days than (a) official NWS warnings, (b) a gust rule, (c) logistic regression,
(d) persistence, (e) month-of-year climatology?

**Counties and years.** The four counties already in the frozen battery:
`alameda`, `contracosta`, `santaclara`, `sonoma`, with exactly the tripod points in
`src/config.py` (`COUNTIES[*]["pts"]`; Alameda's three points are the frozen ones). Test
years 2024 and 2025. **2024 is the development year**: every method, cut, and model-family
choice is fixed on 2024. **2025 is the final test**: run once, at the end of Part B, and
reported as-is. 2022 is supplementary only if a fold needs more events; 2023 stays excluded
(reporting-era break). The four-county 2025 numbers were seen in earlier work and are
labeled "already known - sanity check, not clean"; the clean part of B7 is the new B2
counties.

**Target and knowledge horizon.** Event = next-day county peak >= 10,000 customers
(EAGLE-I). Issue day t, target t+1; the row may use outage data through the END of t and
the weather forecast that existed the evening before t+1. No future outage data, no
same-morning warning.

**Weather.** Training rows keep observed weather (the previous-runs archive starts Jan
2024, so training cannot be honestly forecast-based). Test rows 2024-2025 use Open-Meteo
Previous Runs `_previous_day1` (VERIFIED Nov 2026: CC-BY 4.0, archive Jan 2024+),
aggregated to daily county-MAX over the same three tripod points as the frozen county
model. This is the same construction as item 2.1, extended from Alameda to the four
counties; zero re-tuning.

**Methods (scores used for equal-budget ranking).**
- **Model**: the frozen per-county design (same `FEATS`, HGB hyperparameters, seeds,
  era-anchored training), regression head's predicted peak. No re-tuning.
- **Warning**: IEM VTEC archive, wind/storm/fire-weather products (`HW, WI, EW, FW, SR,
  SV, WS`), significance `W/Y/A`, known by END of issue day and covering t+1. UGC sets
  pre-registered from NWS zone names, not from results:
  - alameda: `CAC001, CAZ508, CAZ510, CAZ515`
  - contracosta: `CAC013, CAZ508, CAZ510, CAZ515`
  - santaclara: `CAC085, CAZ512, CAZ513, CAZ515, CAZ529`
  - sonoma: `CAC097, CAZ503, CAZ504, CAZ506`
  Warning score = `100*SIG + 10*PHENOM + gust/1000` (SIG W=3,Y=2,A=1; PHENOM
  WS=7,HW=6,SV=5,EW=4,FW=3,SR=2,WI=1). Binary operating point = any covering warning.
- **Gust rule**: forecast gust (km/h). Binary operating point = >= 50 (the value already
  reported in item 2.4; 40/60 stay sensitivity, never tuned).
- **Logistic regression**: same features and training rows, median-impute + standardize
  with training medians/scales only, L2 `C=1e3`, `class_weight="balanced"`, seed 0.
  Score = P(event).
- **Persistence**: today's final peak. **Climatology**: training-window month-of-year
  event rate.

**Equal budget and metric.** Budgets k in {10, 15, 30, 50} flagged days per county-year.
Within each county-year, rank days by the method's score descending and flag the top k;
ties break by earlier date. A method with fewer eligible days (warnings) flags all it has.
Metric = pooled event catch = sum(caught event days across the four counties) / sum(event
days across the four counties) for that year. Per-county and per-year values are always
reported too. Primary budget = k=30 (the shipped watchlist); the curve is the headline.

**Uncertainty.** 95% bootstrap CI over event days (10,000 resamples, seed 0) for every
catch; paired bootstrap CI for model minus each strong baseline; exact McNemar test on
discordant event pairs (model caught / baseline missed vs the reverse). n is small and is
printed next to every number.

**B5 warning-conditional test (same days).** On days with a covering warning only:
(1) Spearman rank correlation between model score and actual peak; (2) of the warning
days, the top third by model score must hold a stated share of the warning-day storm
events and of warning-day customers; (3) size MAE of the model vs the training-window mean
actual peak on warning days; (4) the pair product (warning says when, model ranks/sizes)
compared with each alone at the same flag budget.

**B2 county list.** Added in a separate dated pre-registration before any B2 run. Inclusion
rule: every county in PG&E's published Northern California service area with complete
2021-2025 EAGLE-I records and at least 5 hold-out event-days; no county dropped for a bad
result. The list is frozen before the pooled model is trained.

**Part C decision rule (fixed now).**
- **Story 1 (model wins)** only if, at k=30 on 2024, the model's pooled catch beats every
  strong baseline (warning, gust, logistic) by at least 10 percentage points AND the paired
  bootstrap 95% CI for each difference excludes 0.
- **Story 2 (pair wins)** if Story 1 is false, but on warning days the model's rank
  correlation is positive with a 95% CI excluding 0, and the top-third by model score holds
  at least 50% of warning-day storm events OR the model's size MAE beats the warning-day
  mean baseline.
- **Story 3 (no edge)** otherwise.
The rule is not changed after seeing 2025.

**Kill rule.** A variant that does not improve the primary metric on 2024 does not ship.
Every kept/dropped call gets a dated line here with the numbers.

**Amendment, same day, written BEFORE the rerun that first computes these** (the first
fair-test run lacked them; no result from them has been seen):
1. The B5 size baseline is the **pooled** training-window mean on warning days — total
   training-window warning-day peak divided by total training warning days across the four
   counties — not an equal average of four county means.
2. The B5 rank correlation gets a 95% bootstrap CI (10,000 day resamples, seed 0), as the
   Part C rule requires.
3. The B5 pair product is implemented literally at equal budget: flag every warning day
   first (ordered by model score), then fill the remaining budget with the highest-scoring
   non-warning days. It is compared at k=10/15/30/50 with warning alone, model alone, and
   the gust rule. This is the pair the Part C rule refers to.

## 2026-11-11 — Phase 2/3 test protocol LOCKED (plan rule: before running anything)
- **Choice:** every Phase-2/3 experiment obeys all of:
  1. Same folds (era-anchored, 2024←2021-23, 2025←2022-24), same 10,000 threshold, same
     baselines (climatology, persistence, detection), same metric definitions.
  2. The frozen headline (metrics.json + multi_county.json + bay_stats.json) is never re-run
     or re-tuned; new experiments write NEW artifacts and carry their own label.
  3. A new signal/feature group is kept ONLY if held-out catch (or MAE for continuous
     targets) improves vs the frozen design under the same protocol; every kept-or-dropped
     call gets a DECISIONS line with the numbers.
  4. Probability quotes in judge-facing copy stay gated until 2.8 (reliability chart + Brier
     vs baselines) passes; if calibration fails, quotes are removed or re-derived.
  5. "Perfect-weather" and "real-forecast" test results are labeled separately, never mixed
     (extends the framing rule to weather truth).
  6. External data sources are used only after VERIFY (coverage years + terms), and the
     verification is recorded in the item's DECISIONS line.
  7. Every kept change re-runs `pytest tests -q` + `src/stress.py` green before it closes.
- **Reason:** WIN_PLAN Phase 2 header requires the protocol fixed first; these rules are the
  Phase-1 conventions extended, so nothing new has to be invented mid-stream.
- **Evidence:** DECISIONS 2026-11-11 entries (framing labels, pooled convention, duration
  hole-rule); MEMORY.md framing rule.

## 2026-11-11 — Item 2.5 more signals: alert feature kept in the ablation; B/C dropped
- **What:** `src/signals.py` → `report/signals.json`, an ablation table over the frozen
  folds (era anchors, TH=10,000, same features/hyperparameters). Heat-wave + warm-night
  trailing-30-day counts; leaf-season binary; IEM alerts known at issue time covering
  t+1..t+3 (Alameda zones).
- **Result:** B_heat flat (pooled 36.4, per-fold 2024 catch10 37.5→ down 12.5pp) — dropped.
  C_leaf flat everywhere — dropped. D_alert pooled catch30 36.4→45.5% (+1 event, 4→5/11),
  per-fold flat (2024 4/8, 2025 1/3). E_all (B+C+D) = D.
- **INTEGRITY CATCH:** the first implementation of the alert feature counted alerts
  overlapping t+2/t+3 as if they were issue-time knowledge — including alerts issued the
  morning OF the storm. The naive run printed D_alert = 45.5% with 2025 going 1/3→2/3.
  Re-specified to alerts KNOWN by END of the issue day (ISSUED ≤ end of t): the 2025 story
  collapsed to flat, and only +1 pooled event survives. The naive number is not quotable
  anywhere judge-facing.
- **Decision:** D_alert stays in the ablation table as a confirmed (marginal, +1 event)
  signal. It is NOT promoted into the frozen design mid-cycle — promoting would re-freeze
  the whole artifact stack (metrics.json, claims chain, PDF) for a gain inside n=11 noise.
  The promotion decision is made at the final freeze with full evidence in view.
- **Shopping list — deliberately refused:** wind direction through a 3-point county-MAX
  tripod (a max of directions is not a direction; would change the frozen weather design);
  lightning (no usable public archive within reach this cycle).
- **Evidence:** report/signals.json, claims.md C43-C46, tests/test_baselines.py issue-time
  helpers. pytest 43 passed, stress ALL CLEAR.

## 2026-11-11 — Items 3.3 complete + ZIP-city correction (the big catch of the phase)
- **Correction (claim-level, caught by the gap-map data work):** ZCTAs 94541 and 94542 are
  HAYWARD ZIPs, and 94587 is UNION CITY — earlier drafts called them Livermore/Fremont.
  Tri-Valley within the 48-ZIP emPOWER table = Livermore 94550 (330), Livermore 94551 (202),
  Pleasanton 94566 (247), ZCTA 94568 (230), Sunol 94586 (11) = 1,020 devices, 11.1%, best
  rank #7. Sweep fixed everywhere it mattered (PDF, video, briefing template EN+ES,
  outreach list incl. the Fremont Fire recipient, IDEAS.md, MODEL_CARD, pdf-skeleton,
  README, zip_priority.csv home_zip relabel). `fix_home_zip.py` asserts every other
  field byte-identical before writing; figures regenerated; PDF rebuilt (10 pp, QA clean).
- **3.3 — a real gap map? Not possible; a real distance table, yes (DONE):** no
  machine-readable public cooling-center list exists for Alameda (county list is
  live-only, changes by advisory). The plan's "if no site list exists, don't invent one"
  applies: the app ships (a) a pointer panel to official live sources (2-1-1 /
  833-342-5211, acgov.org heat resources, PG&E PSPS page), and (b) a distance table —
  haversine from each top device ZIP's Census internal point to the nearest NAMED
  library (day-time charge spot) and nearest NAMED fire station (24/7, not an official
  cooling site) inside Alameda County's approximate extent: 94587 Union City Lib 4.2km /
  ACFD-32 0.3km · 94544 Weekes 1.9km / Hayward FS7 0.7km · 94541 Hayward Public Library
  0.5km / Hayward FS1 0.6km · 94501 West End Alameda 0.5km / Alameda FS2 0.2km ·
  94577 San Leandro Community 1.7km / SL FS10 1.4km. Labels: "not AI, not an official
  cooling-center list" everywhere. OSM data is ODbL-attributed; unnamed nodes excluded —
  every printed name is checkable.
- **3.4 picks it up:** the daily briefing now prints the same table in EN+ES with the
  "not an official cooling site" caveat + 2-1-1 pointer (EN controlling; ES still marked
  BORRADOR SIN REVISIÓN as required).
- **Evidence:** report/resource_gap.json, ZCTA centroid pull (Census 2023 Gazetteer),
  claims.md C59-C61; OSM data ODbL; pytest 45 passed, stress ALL CLEAR.

## 2026-11-11 — Item 3.1 / 3.3: the two honest "no public data exists" endings
- **3.1 (real risk by area):** EAGLE-I outage history exists ONLY at county level (PG&E's
  public outage map is a live snapshot with no bulk historical product and no below-county
  feed). The plan's branch B applies: the ZIP list stays a measured emPOWER demand list,
  NOT a predicted-outage-risk ranking; the README and the app state this plainly (claims
  C57). No county-shared circuit data exists to build on; asking the county for one is the
  user's call, not an implementation detail.
- **3.3 (resource-gap map):** no machine-readable public cooling/charging-site list exists
  for Alameda County — the county's list is live-only and changes with each advisory; the
  statewide NCHH page links to a CPUC page whose PG&E link is stale (lands on a generic
  outages page). VERIFY therefore FAILED. The plan's escape ("if no history exists, don't
  estimate") is applied: the app ships a pointer panel to the official live sources
  (2-1-1 / 833-342-5211, acgov.org heat resources, PG&E PSPS page) with NO site-level data
  whatsoever (claims C58). No distances, no invented capacities.
- **Also synced:** README (scope-limit paragraph), MODEL_CARD (as-issued-forecast numbers
  quoted), claims.md A47, build_pdf.py (perfect-weather paragraph carries the 2.1 numbers),
  requirements.txt completed earlier; all already committed except this batch's new text.

## 2026-11-11 — Item 3.7 public release pack (prepare only; user decides on publish)
- **What:** LICENSE (MIT, code only; third-party data keeps its terms, DATA_CARD.md lists them),
  DATA_CARD.md (sources/licenses/masking promises; every row-count script-written), REPRODUCE.md
  (two commands → 45 tests + stress; one minute to re-score the frozen folds; PDF rebuild optional),
  HOSTED_DEMO.md (3 options: Streamlit Cloud free tier recommended, static PDF/video, local-only),
  requirements.txt completed (PDF toolchain pinned), README repo map synced.
- **Audit:** tracked-file scan for secrets/keys → zero hits. No private tokens anywhere; no
  third-party data slushing through (every pull is from a public endpoint documented in code).
- **Deliberately NOT done:** publishing anything (hosted demo, public repo, tagged release) —
  those are the user's §10 decisions; the PDF reference #10 mentions "github/Outage-Ahead"
  (reworded if the repo stays private — user task, noted in STATUS).
- **Evidence:** LICENSE, DATA_CARD.md, REPRODUCE.md, HOSTED_DEMO.md, claims.md C56; pytest 45
  passed, stress ALL CLEAR.

## 2026-11-11 — Item 3.5 The app: county picker, first-screen honesty panels, demo mode
- **What:** `src/app.py` + `src/replay_packs.py` → 8 replay packs (src/replay_{county}_{year}.pkl,
  ~18 KB each, committed). Replay tab now: first-screen "How to read this" (expanded) and
  "What this cannot do" (collapsed) panels; county selectbox (Alameda/Contra Costa/Santa Clara/
  Sonoma) × year selectbox (2024/2025) loading its frozen-fold pack (NO retraining on load);
  per country/year: line chart, top-10 table with alert score labeled "not a calibrated chance",
  window events + MAE; Alameda keeps the drift warning; other counties get a caption pointing
  to it. New panels: "⏱ Why the wait matters — lead time" (catch-vs-lead, perfect-weather vs
  climatology/persistence, real-forecast 27%/18% noted) and "Why these days were flagged"
  (explanations.json table, fixed templates, no LLM).
- **Demo mode (no internet):** sidebar checkbox turns off ALL network calls; the live tab
  shows the demo banner and no network fetch runs; replay/ZIP tabs are fully populated.
  Okabe-Ito colorblind-safe palette adopted (accent #E69F00 replacing #b45309); text labels
  on every chart/badge.
- **Verification:** no working JS-capable browser was reachable in this session (the in-app
  browser cannot execute JavaScript; chrome extension not connected), so verification ran
  headlessly via Streamlit's AppTest: 8 render states (default, demo-on, demo-off, each
  county, year=2024) — zero exceptions, all metrics/expanders/infos render as designed.
  SyntaxWarning in the caption string fixed (backtick escape). Manual visual check in the
  user's browser remains a 30-second task (`streamlit run src/app.py`).
- **Evidence:** app.py + replay packs, claims.md C53-C55, README/pdf-skeleton updated,
  tests 45 passed, stress ALL CLEAR.

## 2026-11-11 — Item 2.10 explain each forecast: reasons generated and VERIFIED on known storms
- **What:** `src/explain.py` → `report/explanations.json`. For each hold-out 10k storm
  day, the top-3 features vs the fold's training-era distribution, rendered through fixed
  plain-word templates (author-written; no LLM). Verified on the known storms: Feb 3
  (gust 106 km/h, rain 37.6 mm), Feb 4 (106 envelope), Dec 13 (wet-ground +6.7σ), Jul 2
  (41°C high, 21°C warm night), Aug 11 2025 (PSPS-pattern +5.5σ, 91-day dry streak),
  Nov 5 (gust 66 km/h — the PSPS landing day). The two documented gaps show exactly the
  right silence: Jan 11 2024 (no striking driver) and Mar 31 2024 (seasonality only).
- **Similar-days panel:** shipped in the daily briefing (3.4); this completes 2.10 with
  the per-day why.
- **Evidence:** report/explanations.json, claims.md C51-C52; pytest 45 passed, stress
  ALL CLEAR.

## 2026-11-11 — Item 2.6 PSPS watch head: the head FAILS; PSPS stays a stated limit
- **VERIFY (done Nov 11):** the public record EXISTS. CPUC's "PSPS Event Data Since 2018"
  Survey123 layer (`.../FeatureServer/0`, 171 rows, public) lists every utility's events;
  35 de-energized PG&E events 2018-2025; pulled to `data/raw/psps_events.csv`. Layer terms:
  CPUC makes California public PSPS data public — the dashboard itself is the public view;
  the layer carries no access restriction (no sign-in). Attribution with EAGLE-I: **2 of
  the 11 hold-out events fall inside PG&E PSPS windows** — Jul 2-3 2024 (landing Jul 3:
  12,014 out, 1,833 de-energized by PG&E) and Nov 5-8 2024 (landing Nov 6: 13,380 out,
  21,340 de-energized).
- **The head (`src/psps_head.py` → `report/psps_head.json`):** logistic regression on the
  dry-wind subset (wind/gust/gust-envelope/dry-wind/PSPS-wind/dry-streak/precip-3-day/
  precip-30-day). Era-anchored folds, TH n/a (binary target). Result: head cannot beat
  the transparent hand rule — 2024: head top-5 = 3 window hits of 16 window days (AP 0.25)
  vs hand rule 5/16 at 113 flagged days; 2025: corrupted by the Jun 2025 window (Jun 18 →
  Jul 22 = 44 of the fold's 44 PSPS days — one record's plausibility is in doubt; kept
  as recorded, flagged). Head never clears even the trivial base rate reliably.
- **Verdict:** PSPS-watch head NOT adopted; the app keeps the dry-streak/gust hand rule
  and labels it a heuristic ("high-and-dry PSPS pattern"), not a model; PSPS attribution
  stays a stated limit in the PDF/video/outreach; the neighbor hook in the video is a
  USER decision (user task), now with this evidence attached.
- **Evidence:** report/psps_head.json, claims.md C47-C50, claims_evidence.txt §2.6;
  pytest 45 passed, stress ALL CLEAR.

## 2026-11-11 — Item 2.11 more test years: 2022 joins as extra evidence; 2023 EXCLUDED
- **What:** `src/more_test_years.py` → `report/more_test_years.json`. Era-anchored folds
  for 2022 and 2023 on the frozen design (observed weather, TH=10,000 — no retuning).
- **2022 (same reporting era, `customers_out` throughout):** 10 event-days, catch30 40%,
  catch10 20%, MAE 2,088, biggest day 78,293 (Dec 31 2022 atmospheric river — physical).
  **2022 may join as supplementary hold-out evidence** (separately labeled; the frozen
  2024/2025 headline does not change).
- **2023 (the transition file):** 16 "events" — the reporting change (column renamed
  `sum`, rows added) inflates/re-badges counts; the biggest day 75,396 cannot be verified
  against a stable era. **2023 does not join; the reason is stated.** Its fold still
  scored catch30 37.5% (train 2020-22 → test 2023) — reported, not adopted.
- **Evidence:** report/more_test_years.json, claims.md C40-C42; frozen artifacts untouched.

## 2026-11-11 — Item 2.3 one model for many counties: mixed verdict; per-county kept
- **What:** `src/one_model.py` → `report/one_model.json`. Split-target model (next-day
  SHARE of a county's meters out) over the 4 PG&E-dominant Bay Area counties; county
  features: log(customers) [from the 2024 EAGLE-I snapshot, the only year publishing
  `total_customers`] + leakage-safe `usual_log` (training-window median peak). One weather
  rule for every county: census internal point ±0.35° (item 3.6's rule — never
  hand-picked). LOCO protocol: the tested county contributes NOTHING to its own fold.
- **Numbers (pooled 2024+2025, catch30):** alameda 45.5% (per-county 41.7%), contracosta
  66.7% (50.0%), santaclara 61.1% (65.0%), sonoma 40.0% (70.0%). Pooled LOCO ≈ 52% vs
  per-county mean ≈ 57%. Pooled-all: 27.3 / 66.7 / 50.0 / 46.7.
- **Verdict:** Santa Clara and Sonoma keep their per-county edge (65.0/70.0 vs 61.1/40.0);
  Alameda and Contra Costa lean pooled (45.5/66.7 vs 41.7/50.0). Mixed verdict → the
  frozen per-county artifacts stand (no silent re-tuning); the pooled model is reported as
  a documented alternative and generalizes credibly to zero-data counties (alameda 5/11,
  contracosta 4/6, santaclara 11/18, sonoma 6/15). NO county ships on the pooled model
  without its own fold verification.
- **Weather tripod mismatch noted:** multi_county.json used hand-picked tripods; the 2.3
  experiment uses the rule-based internal-point tripods on all 4 (a stricter, uniform
  protocol) — never mix the two framings silently (stated in the artifact label).
- **Evidence:** report/one_model.json, claims.md C37-C39, claims_evidence.txt §2.3;
  county_customers from the 2024 snapshot; pytest 43 passed, stress ALL CLEAR.

## 2026-11-11 — Item 2.9 recency weighting: TESTED-AND-FAILED; drift warning added to app
- **Experiment:** `src/recency.py` → `report/recency.json`. Variants on the frozen folds
  (era anchors, TH=10,000): B = sample_weight ×2/×3 on the freshest training year;
  C = a year-index feature. Keep only if held-out improves — nothing did.
- **Numbers:** A (frozen) reproduces metrics.json exactly (catch30 36.4%, catch10 27.3%,
  MAE 1,644). B_boost2.0: catch10 27.3→18.2 pooled, catch30 flat. B_boost3.0: catch30
  36.4→27.3, catch10 →18.2. C_year_feat: flat (catch30 36.4, catch10 27.3). Per fold,
  2025 catch30 stays 33% everywhere — weighting does not move it.
- **Verdict:** tested-and-failed. The 2025 grid-hardening change is a DATA problem
  (needs accumulated post-hardening years), not a weighting problem; the frozen design
  stands, and the 2025 hold-out stays in the report, warts and all.
- **App drift warning (kept):** replay tab now shows the fold-over-fold drift from
  metrics.json in plain language: typical error grew from 1.76× the median day (2024:
  MAE 1,802 / median 1,023) to 2.21× (2025: MAE 1,484 / median 672), ≈ +25%.
- **Evidence:** report/recency.json, claims.md C34-C36, app.py warning panel; frozen
  artifacts untouched; pytest 43 passed, stress ALL CLEAR.

## 2026-11-11 — Item 2.7 weather vs non-weather storm days: 9 of 11 are wind-driven
- **What:** `src/weathersplit.py` → `report/weathersplit.json`. Each hold-out storm
  day labeled by landing-day observed gust (>=40 km/h = wind-driven; rule fixed,
  never tuned). Label is a convention for analysis, not a model input.
- **Result:** 9 of 11 events are wind-driven (2024: 6 of 8, gusts 42.8-105.8 km/h;
  2025: 3 of 3, 45.0-78.5). The watchlist catches 5 of the 9 (2024 4/6, 2025 1/3);
  0 of the 2 calm days — Jan 11 2024 (25.6 km/h) and Mar 31 2024 (31.7 km/h).
- **Out of scope, stated:** non-weather events (grid operations, PSPS-pattern days)
  are invisible to the model by construction; this quantifies them (2 of 11 = 18%).
  Jan 11 2024 stays the tripod coverage gap (documented in the PDF); Mar 31 2024 is a
  low-wind grid-ops day.
- **Evidence:** report/weathersplit.json, claims.md C31-C33; frozen artifacts untouched.

## 2026-11-11 — Item 2.1 real as-issued forecasts: 27% at 1-3 nights, 18% at 5 (= climatology)
- **What:** `src/realforecast.py` → `report/realforecast.json` + `report/fig_leadtime_real.png`.
  Open-Meteo Previous Runs API (CC-BY 4.0, VERIFIED Nov 11: most models archived from
  Jan 2024; `_previous_dayN` = the value predicted N days before valid time). 2024-2025
  test rows are scored on the as-issued forecast (county-MAX tripod, same era anchors,
  TH=10,000, seeds and hyperparameters identical to the frozen design — zero re-tuning).
  Training rows keep OBSERVED weather (the archive does not reach before Jan 2024 —
  stated limitation). Protocol guard: fold_real(observed frame) reproduces the frozen
  folds BIT-IDENTICALLY (printed at run).
- **Result (pooled-rank, 11 events):** real-forecast top-30: **27% (1n) → 27% (2n) →
  27% (3n) → 18% (5n)**; perfect-weather reference 36/27/27/36%; climatology 9/9/9/18%;
  persistence 27/9/0/0%. Within-year: 2024 37.5/37.5/37.5/25; 2025 33/0/33/0 (n=3 events).
- **The honest findings:** (a) with the real forecast the watchlist still holds its
  lead-1 edge (27% vs 9% climatology, 3×); (b) at 5 nights out the real-forecast
  watchlist EQUALS climatology (18% = 18%) — no edge; the perfect-weather 36% was an
  upper bound the PDF always disclosed, and is now measured (−9pp at 1n, −18pp at 5n);
  (c) the PDF's "next steps" item (4) stays correct (the archived-forecast re-test is done,
  and it is now the reported number, not the headline).
- **Judge-facing use:** the PDF at the final rebuild must quote BOTH numbers — perfect
  weather (upper bound) and the real forecast (operational expectation) side by side;
  it must not headline 36% alone. Video: no perfect-weather figure needs removing (the
  script quotes catch ranks, not probabilities), but the replay narrative stays within
  the perfect-weather framing already disclosed.
- **Evidence:** report/realforecast.json, fig_leadtime_real.png, claims.md C28-C30,
  claims_evidence.txt §2.1; tests/test_realforecast.py (guard test). pytest 43 passed.

## 2026-11-11 — Item 2.4 better baselines: official-alert baseline TIES the model; union catches 6/11
- **What:** `src/baselines.py` → `report/baselines.json`. Three baselines on the frozen
  folds/threshold/era-anchors:
  1. **Official-warning baseline** (IEM VTEC, public domain, VERIFIED Nov 11): wind/storm/
     fire-weather product (HW/WI/EW/FW/SR/SV/WS) covering Alameda's SF-Bay-Area zones
     (CAZ508 shoreline / CAZ510 interior valleys / CAZ515 hills) or CAC001, SIG W/Y/A,
     overlapping the day (ISSUED..EXPIRED UTC). Maritime/other-region zones excluded.
     IEM's filter params are ignored server-side — pulls are per-year, client-side filtered.
  2. **Gust rule** (>=50 km/h forecast, advisory-level; 40/60 recorded as sensitivity;
     never tuned).
  3. **Logistic regression** on the same features/folds (median imputation with TRAIN
     medians, standardization with TRAIN scalers).
- **Result (11 pooled event-days, issue-day framing):** alert baseline catches 4/11 = 36%
  — a statistical TIE with the model's pooled top-30 (36%; per-fold: 2024 3/8 vs model 4/8;
  2025 1/3 vs model 1/3). Landing-day coverage 8/11 = 73% but a night late (model's job is
  the night before). Union model+alert = 6/11 = 55%. Double-misses: Jan 11 2024, Mar 31
  2024, Aug 11 2025 (PSPS/low-wind days — invisible to both).
- **Gust rule:** 5/8 (2024) + 2/3 (2025) = 7/11 pooled, with 47-51 flagged days per year.
- **Logistic regression:** 2024 50% (= model), 2025 67% (> model 33%; n=3 in 2025 — one
  event = 33pp; indicative, not decisive). Honest note: the frozen model does not dominate
  a plain logistic regression on 2025; 2024 ranks the same at 50%. Both crush climatology.
- **Verdict (planner-facing):** the model's edge over the official warning is NOT recall —
  it is magnitude (who to pre-stage), lead time (1/2/3/5 nights: 36% held at 5), and the
  duration target. The union (model OR alert) catches 55%; the PDF says this out loud.
- **Evidence:** report/baselines.json, claims.md C24-C27, claims_evidence.txt §2.4;
  tests/test_baselines.py (hermetic). pytest 40 passed, stress ALL CLEAR.

## 2026-11-11 — Item 3.6 one-command new county: KEEP (Harris County TX proven)
- **What:** `src/run_county.py --fips <5-digit> --name <slug> [--skip-empower]`: re-filters
  the cached national EAGLE-I files (no new downloads) → weather tripod by a FIXED rule
  (Census 2023 Gazetteer internal point — www2.census.gov, public domain, 138 KB — plus
  satellites at (+0.35°, +0.35°) and (−0.35°, −0.35°); no hand-picking; identical for every
  county) → HHS emPOWER county + ZIP layers (county-scoped filenames; Alameda's frozen
  files never touched; ZIP pull caps at 1,000 rows and WARNS if hit — never silent) →
  the same frozen era-anchored folds → `report/county_<tag>_metrics.json` (own artifact;
  the frozen headline is never touched).
- **The outside-California test passed:** Harris County TX (48201, CenterPoint territory):
  41/40 events ≥10k (2024/2025); catch10 17%/18%, catch30 44%/35%; MAE 28,883/4,335 — the
  2024 MAE is dominated by ONE 1.66M-customer day (peak 1,660,703, Houston-scale derecho),
  reported as-is, not trimmed. emPOWER: 673,929 Medicare beneficiaries / 23,638 devices /
  4,364 O2 / 11,746 any-service; ZIP layer 130 rows. The method generalizes outside the Bay
  Area with the same ranking behavior the frozen Alameda folds show — zero re-tuning.
- **Evidence:** report/county_harris_metrics.json, data/processed/weather_harris.csv,
  empower_county_harris.json, empower_zip_harris.csv, claims.md C20-C23,
  claims_evidence.txt §3.6; tests/test_run_county.py (hermetic). pytest 37 passed.

## 2026-11-11 — Item 3.4 daily briefing: KEEP (fixed template, EN+ES, no LLM)
- **What:** `src/briefing.py` → `report/briefing_<date>.html` — one printable page per logged
  forecast. Blocks: tomorrow's call (risk level + hold-out range + alert score labeled
  "not a calibrated chance"), 1/5-night lead-time outlook (36%/36% top-30, 11 events,
  perfect-weather label), plain-words reasons (gusts / rain / dry streak / high-and-dry
  flag), the three most similar recorded days (2018-2025 record, standardized next-day
  gust + dry-streak, nearest match — deterministic and documented, NOT a learned
  similarity model), top-5 emPOWER ZIPs (9,194 ZIP-visible label kept), limits, sources.
- **No language model writes any sentence.** Every number comes from a script-written
  artifact; the template text is fixed by the author.
- **Spanish is a DRAFT.** Ships with a visible BORRADOR SIN REVISIÓN banner; English is
  the controlling text. A native Spanish reader must approve the ES section before any
  external use — flagged as a user task (STATUS); the banner stays until then.
- **2026-11-12 sample:** risk Moderate (1,215 peak), alert score 0.00%, weather-only
  banner, similar days all quiet — the page does not invent a storm.
- **Charge sites:** "not yet included (item 3.3 pending a verified public source)" — the
  slot exists in the template but no site list ships until 3.3 VERIFies a real public
  source (never invented locations).
- **Evidence:** briefing HTML, claims.md C16-C19, tests/test_briefing.py (similarity
  ranking determinism + both-language slot fill + ES banner asserted). pytest 34 passed.

## 2026-11-11 — Item 3.2 emPOWER-vs-census audit: KEEP (descriptive audit, not an index)
- **What:** `src/empower_audit.py` → `report/empower_audit.csv` + `report/empower_audit.json`.
  Per ZCTA: ACS 2024 5-year (2020-2024) via Census Reporter's keyless API (verified
  2026-11-11: direct api.census.gov now requires a key, which this project does not have;
  Census Reporter republishes the same ACS estimates). Batching: >2 tables/4 geos spans a
  service quirk that 400s — one bad ZCTA 400s its whole batch → per-ZIP fallback.
- **Found + handled honestly:** ZCTA **94604** (Oakland) has NO published estimate →
  excluded, not imputed; recorded in the artifact (acs_missing_zips). emPOWER 94588 (Pleasanton)
  stays absent as documented; both stated, never patched.
- **Layer rule kept:** the audit reports the ZIP layer only — 9,194 devices / 1,756 O2 /
  272,791 beneficiaries across the 48 ZIPs — and cross-references the locked county
  convention (9,447/1,808, county file, Nov 2026; DECISIONS 2026-11-10). Layers never mix.
- **Findings (descriptive, no invented weights):** O2 second view top-5 = 94544/94541/94587/
  94536/94605 (3 of 5 overlap the devices top-5: 94541/94544/94587); low device-per-
  beneficiary flags (<0.75× the 32.57/1k-Medicare median) = 94613/94618/94706/94707/94720;
  high (>1.33×) = 94603/94621; low Medicare penetration of ACS 65+ = 94710/94720 (median
  1.10 — >100% expected: Medicare also covers disabled under-65); ~23-38% of non-institutionalized
  65+ have a disability by ZIP; ~19% of devices are home oxygen. Everything reads as
  "look here first" for HHS follow-up; no count is adjusted.
- **PDF: NOT added** — the PDF is at the 10-page contest cap after the 2.2 chart; the audit
  enters at the Phase-5 rebuild (tracked in STATUS).
- **Evidence:** report/empower_audit.json, claims.md C11-C15, claims_evidence.txt §3.2;
  tests/test_empower_audit.py (synthetic joins; flag tails verified). pytest 30 passed.

## 2026-11-11 — Item 2.2 lead time: model holds at 5 nights out, persistence collapses
- **Experiment:** `src/leadtime.py` → `report/leadtime.json` + `report/fig_leadtime.png`.
  Frozen folds re-run with the weather block moved 1/2/3/5 days ahead and target =
  peak(t+lead). Non-weather features byte-identical to the frozen design. Protocol guards:
  lead-1 frame asserted equal to `add_features()` output; lead-1 pooled catch asserted equal
  to frozen metrics.json (36%/27% model top-30/10) before any new numbers were reported.
- **Result (pooled-rank framing, 11 event-days):** model top-30 36% (1n) → 27% (2n) → 27%
  (3n) → 36% (5n); detection layer 18% → 27% → 27% → 27%; climatology flat 9%; persistence
  27% → 9% → 0% → 0%. Per-year: 2024 50% → 37.5% → 50% → 50%; 2025 33% → 0% → 33% → 33%.
- **Decision:** KEEP — the chart goes into the PDF (results page, item 2.2 requirement).
  Stated honestly: n=11 means 9pp per event, so the 2-3n dip is within noise; the finding is
  the LEVEL (model ≈ 3-4× climatology even at 5 nights) and persistence's collapse, which is
  exactly the "yesterday was bad" intuition the tool replaces. 2025 honesty: 1/3 in-year.
- **2025 note:** pooled-rank misses ALL 2025 events at 2 nights (predicted values all fall
  below 2024's top-30); within-year ranking catches 1/3 there. Same three framing problem
  as the frozen headline — never mixed; artifact records both.
- **Evidence:** report/leadtime.json, report/fig_leadtime.png, claims.md C8-C10 +
  claims_evidence.txt §2.2; tests/test_leadtime.py (4 hermetic tests). pytest 28 passed,
  stress ALL CLEAR, lead-1 guard verified by the run itself.

## 2026-11-11 — Item 2.8 calibration: probability quotes REMOVED, quantile ranges killed
- **Experiment:** `src/calibration.py` → `report/calibration.json` + `report/reliability.png`
  (new artifacts; frozen headline untouched). Reliability bins + Brier vs climatology and
  two-cell persistence on the frozen folds (2024←2021-23, 2025←2022-24; issue-day labels;
  perfect-weather features), plus q10/q50/q90 quantile heads for size ranges.
- **Result — quote gate FAILED:** pooled Brier model 0.0223 vs climatology 0.0155 vs
  persistence 0.0146 (BSS −0.44). Days the alert layer scored ≥0.9 were actual storm days
  2/8 pooled (2/2 in 2024, 0/6 in 2025). The event-upweighted classifier overstates
  certainty, worst in the drifted year (2025).
- **Decision (protocol rule 4):** every raw probability quote (94.7%, 99.1%) is REMOVED from
  judge-facing copy — PDF safety table, video script VO + on-screen caption, app replay
  column and live sentence (relabeled "alert score" with the 2-of-8 note), daily-log
  console prints. Judge-facing quantities are ranks and measured catch rates. Measured
  frequencies like "18.2% detection" stay (observed, not model probabilities). The
  live-log JSON field `storm_probability` keeps its name (stable schema) with an in-code
  note; a NEW log schema may rename it later.
- **Result — quantile heads FAILED (protocol rule 3):** coverage_all 65.8%/69.3% (target
  80%), event-day coverage 25%/0%, q90 reached storm scale on 37.5%/0% of event days,
  pinball model 600.2 (2024) / 478.8 (2025) vs trivial global-quantile baseline 613.1/460.9
  — loses on the more recent fold — and quantile crossing appears (2025-02-12: q50 > q90).
  Killed: no size-range feature in the app or PDF.
- **Kept:** the reliability chart + Brier numbers go INTO the PDF (Safety section) as an
  honesty strength; PDF Next-Steps item "(4) add a calibration curve" replaced by "(4)
  re-test on the archived real forecast" (the curve now exists).
- **Evidence:** report/calibration.json, report/reliability.png, claims.md C1-C7 + F1
  RESOLVED, claims_evidence.txt §2.8; tests/test_calibration.py (9 tests). pytest 24 passed,
  stress ALL CLOSE pending the closing run below.

## 2026-11-11 — Issue-day vs storm-day date convention (item 1.2 audit catch)
- **Choice:** internal labels (metrics.json hit/miss dates, event tables, MEMORY, app replay
  rows) keep the ISSUE day (the evening the forecast was issued). Every judge-facing sentence
  names the actual storm day (the next day), and where the evening matters it says "flagged the
  evening before". Applied to the PDF miss table (header now "Flagged evening" with landing
  days in the cause column), the video script, and all outreach drafts.
- **Reason:** saying "20,925 customers lost power on Dec 13" is false — they lost power Dec 14.
  The model's own calendar (target = shift(-1)) makes the data files one day earlier than the
  storm day; judges reading EAGLE-I raw rows would catch the mismatch.
- **Evidence:** `src/events.py` event table (issue-day ranks) + `claims_evidence.txt` storm-day
  peaks (Feb 5 28,382 / Dec 14 20,925 / Jan 12 15,741...); fixed in build_pdf.py, video-script,
  outreach_list.md (grep clean Nov 11).

## 2026-11-11 — Row-count and cadence claims corrected (item 1.2 audit catch)
- **Choice:** 242,470 county rows 2018-2025 (was 242,462); 162,154 rows in 2021-2025 (was
  166,449); "fifteen-minute rows" reworded to "15-minute snapshots in the reporting-comparable
  era, median 96 samples/day in 2023-2025; sparser before" (2018-22 medians 87-95).
- **Reason:** claims_check.py recomputed from the yearly CSVs; hand-typed numbers had drifted.
- **Evidence:** `report/claims_evidence.txt` §EAGLE-I rows; fixes in build_pdf.py + 2 outreach
  emails (EAGLE-I team, Callaway).

## 2026-11-11 — Bay-Area headline uses POOLED-BY-EVENTS (items 1.6/1.7)
- **Choice:** the four-county headline pools by events: each fold flags its own top-k days;
  headline = sum(caught)/sum(events) over 4 counties x 2 folds (50 events). Watchlist 44%/64%
  at top-10/top-30 vs persistence 34%/38%, climatology 4%/10%; paired sign test vs persistence
  at top-30: 17 model-only vs 4 persistence-only, p=0.0072. Alameda's frozen 27%/36% headline
  (metrics.json convention: ranks pooled across both years) keeps its own label and now has a
  bootstrap CI (36% CI 9-64%). Never mix pooled, per-fold-mean, and the frozen convention
  silently — three labels, stated everywhere.
- **Reason:** the plan's rule (pool by events, keep Alameda's weak row, never mix framings).
- **Evidence:** `report/bay_stats.json` (+ `report/bay_events.csv`); convention guard in
  bay_stats.py asserts the reconstructed Alameda hit days equal metrics.json hit_days.

## 2026-11-11 — Duration labels: N=500, H in {4,8,12}; holes break runs (item 1.5)
- **Choice:** "long outage day" = a run of samples with >=500 customers out, consecutive
  samples <=15 min apart; a hole BREAKS a run (counts as neither outage time nor zero); run
  credited to its start day (runs may cross midnight). H=4/8/12 until the battery-duration
  source (VERIFY) picks a real H. At the storm level N=10,000 no hold-out day sustains >=4h
  (spike profile; longest 3.75h) — reported, not hidden. Customer-hours added as a harm
  target; the model does NOT beat persistence on it (MAE 6,735 vs 5,902) — stated.
- **Reason:** the plan asks for the duration target with holes neither counted nor zeroed, and
  4/8/12 h as the no-source default; N=500 matches the model's existing "meaningful outage" bar
  and yields real events (107/30/14), while N=10,000 yields zero events at any H.
- **Evidence:** `report/duration.json`; `src/run_hours` tested hermetically in
  `tests/test_duration.py` (5 tests); full suite 15 passed; stress ALL CLEAR.

## 2026-11-11 — Live prediction log design (item 1.3)
- **Choice:** `src/daily_log.py` mirrors app.py's live tab exactly (same URLs, county-max
  tripod, NaN handling, risk levels, high-and-dry rule), predicts TOMORROW from the real NOAA
  forecast, and writes ONE immutable JSON per target date (`data/live_log/<date>.json`; a
  second run the same day exits without touching it; atomic tmp+replace write). The log states
  `weather_only: true` (public archive ends 2025-12-31; outage lags are NaN). Scoring waits
  for a verified same-day source (`--score` reads `eaglei_alameda_current.csv` when it exists).
  `.gitignore` now re-includes `data/live_log/` so each prediction is git-timestamped before
  the day it predicts.
- **Reason:** the plan calls this the strongest proof available (calendar time), and an
  immutable, timestamped, before-the-day log is what makes it credible.
- **Evidence:** first entry `data/live_log/2026-11-12.json` (issued 2026-11-11 00:14 local:
  peak 1,215, prob 0.00%, Moderate, gust 39 km/h, dry streak 9d); immutability + pending-score
  behavior tested live. Scheduled task awaits user approval (STATUS.md).

## 2026-11-10 — Adopted WIN_PLAN.md v3 as the master brief; verdict accepted
- **Choice:** treat P1-P6 as the work queue. Phase 1 (truth fixes) before any new capability.
- **Reason:** the plan found two claims the repo states that the code does not support (P2, P6).
  Truth problems lose more points than any missing feature.
- **Evidence:** `src/model.py:202-210` (ZIP table = measured device-count sort only; `action`
  column is a static top-5 flag; no model output enters it). `src/model.py:50`
  (`g[f"{w}_next"] = g[w].shift(-1)` on the *observed* Open-Meteo archive — hold-out tests see
  perfect next-day weather, while the PDF/video/app copy said "tomorrow's public weather forecast").

## 2026-11-10 — Wording: the two-layer truth (P2 fix, item 1.1)
- **Choice:** everywhere judge-facing, the design is now stated as: the AI answers WHEN
  (next-day county peak + storm-day watchlist); the public device counts answer WHERE
  (ZIP codes ranked by measured emPOWER counts, a static measured list that does not change
  with the forecast). Until item 2.1 lands, hold-out tests are described as using "observed
  next-day weather" (perfect-weather assumption), listed as a limitation.
- **Reason:** rule 1 (truth first) and P2/P6. The old wording ("ranks ZIP codes by predicted
  risk × device count") described a feature that does not exist in the code.
- **Evidence:** repo grep for "risk ×|risk times|risk share" after the fix returns no false
  claim (checked at the end of item 1.1; result recorded in STATUS.md).

## 2026-11-10 — Bug found while doing 1.1: Tri-Valley "best rank" off by one
- **Choice:** the app's "Best Tri-Valley rank" metric showed the 0-based row index as the rank
  (94541 displayed as #2 when it is the 3rd-highest device ZIP). Fixed to 1-based; the PDF
  sentence "94541 ranks #2" corrected to #3.
- **Reason:** truth rule 1. A judge checking zip_priority.csv would find 94541 on row 3.
- **Evidence:** `report/zip_priority.csv` row order (94587, 94544, 94541, ...);
  `src/app.py` prior line `f"#{int(tv.index.min())}"`.

## 2026-11-10 — Safe base (rule 5)
- **Choice:** the whole project committed to the local git repo with `data/`, `.venv/`,
  `src/model.pkl`, QA/crop images excluded via `.gitignore`; tagged `pre-phase1-2026-11-10`.
  (A stale tag `safebase-2026-11-10` from an earlier unrelated project already existed, so a
  distinct name was used.)
- **Reason:** broken experiments must never block submission.
- **Evidence:** `git log --oneline` at tag.

## 2026-11-10 — 9,447 vs 9,194 reconciliation (for item 1.2)
- **Choice:** state both numbers with their source and why they differ, in one place
  (`report/claims.md`): county total 9,447 devices (HHS emPOWER county file, pulled Nov 2026)
  vs 9,194 summed over the 48 ZIPs of the public ZIP table (ZIP 94588 absent + small counts
  masked as "11+"). Each judge-facing document uses the county figure for county claims and
  the ZIP-visible figure for ZIP-table claims, labeled as such.
- **Reason:** the plan requires one number with its date; the two roles must not be blurred.
- **Evidence:** `data/processed/empower_county.json`, `report/zip_priority.csv` (sum column).
