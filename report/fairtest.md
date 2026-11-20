# B1 + B5: the fair test — every method on the same days, at the same flag budget

**Protocol:** `DECISIONS.md` 2026-11-12, Part A3 — pre-registered and committed (`d614dcd`,
tag `pre-part-b-2026-11-12`) before this experiment ran. The same file records the same-day
amendment (Spearman CI, pooled size baseline, the warning-first pair product), written before
the rerun computed them. Nothing in this report was tuned: one threshold (10,000 customers),
one budget set (10/15/30/50 per county-year), one feature set, one fold design, fixed or killed
per the kill rule.

**Machine-readable evidence:** `report/fairtest.json` · figure `report/fig_fairtest.png` ·
reproduce with `.venv\Scripts\python.exe src\fairtest.py`.

## What this test asked

At the same number of flagged days per county-year, using the forecast that actually existed
the evening before, does the model catch more next-day >=10,000-customer storm days than (a)
official NWS wind/fire-weather warnings, (b) a gust rule, (c) logistic regression on the same
features, (d) persistence, (e) month of year? And, per B5, does the model add anything on top
of a warning — does it order the big warning days first, and estimate the size?

## Design (all of it fixed by the protocol)

- **Counties:** alameda, contracosta, santaclara, sonoma (Alameda = the home county).
- **Years:** 2024 = development year (methods/cuts fixed here). 2025 = the one final pass,
  run once and reported as-is. The four-county 2025 numbers were already seen in earlier
  work, so they are labeled "already known — sanity check, not clean". The clean held-out
  part of B7 is the B2 counties, which this test does not include yet.
- **Target & horizon:** event = county peak >= 10,000 customers next day (EAGLE-I). Row issue
  day t, target t+1; the row may use outage data through end of t and the as-issued forecast
  for t+1 — nothing later.
- **Weather:** test rows use Open-Meteo Previous Runs `_previous_day1`, aggregated from hourly
  to daily county-MAX over the frozen 3-station tripods. Training rows use observed weather —
  the previous-runs archive starts Jan 2024, so training cannot honestly use issued forecasts.
- **Warning score:** wind/fire-weather products (`HW, WI, EW, FW, SR, SV, WS`) at significance
  `W/Y/A`; county code + pre-registered zone sets (alameda/contracosta shared CAC001/13 +
  CAZ508/510/515; santaclara CAC085 + CAZ512/513/515/529; sonoma CAC097 + CAZ503/504/506).
  Score `100*SIG + 10*PHENOM` (SIG W=3,Y=2,A=1; PHENOM WS=7,HW=6,SV=5,EW=4,FW=3,SR=2,WI=1).
  Binary op point = any covering warning.
- **Metrics:** pooled event catch across the four counties per year; per-county numbers always
  reported too. Primary budget k=30 (the shipped watchlist). 95% bootstrap CI (10,000
  resamples, seed 0); paired bootstrap + exact McNemar for model-vs-each and pair-vs-each.
- **Flag budget fairness:** warnings cannot exceed the days warnings existed (2024: 78 warning
  days, 19.5/county-year < k=30; 2025: 33 warning days, 8.25/county-year). At k=10/15 warning
  is capped at 10/15 as designed; at k>=30 it flags all it has.

## 2024 development — pooled catch (33 storm days)

| method | k=10 | k=15 | k=30 | k=50 |
|---|---|---|---|---|
| model | 15/33 (45%) | 17/33 (52%) | **18/33 (55%)** | 19/33 (58%) |
| warning | 7/33 (21%) | 8/33 (24%) | 11/33 (33%, 19.5 flags) | 11/33 (33%, 19.5 flags) |
| gust rule (>=50 km/h) | 10/33 (30%) | 11/33 (33%) | 14/33 (42%) | 17/33 (52%) |
| logistic regression | 14/33 (42%) | 15/33 (45%) | **19/33 (58%)** | 21/33 (64%) |
| persistence | 11/33 (33%) | 11/33 (33%) | 12/33 (36%) | 13/33 (39%) |
| climatology | 0/33 | 0/33 | 1/33 (3%) | 3/33 (9%) |
| **pair: warning first, model orders/fills** | 8/33 (24%) | 10/33 (30%) | **19/33 (58%)** | 21/33 (64%) |

Curve at k=30 with 95% bootstrap CI: model 0.545 [0.36, 0.73] · logistic 0.576 [0.42, 0.76] ·
pair 0.576 [0.39, 0.73] · gust 0.424 [0.27, 0.61] · persistence 0.364 [0.21, 0.55] ·
warning 0.333 [0.18, 0.52] · climatology 0.030 [0.00, 0.09]. n = 33 events — ranges are wide.

Paired tests at k=30 (2024):
| comparison | diff | paired 95% CI | McNemar (model-only : other) | p |
|---|---|---|---|---|
| model − warning | +0.21 | [0.00, +0.42] | 10 : 3 | 0.092 |
| model − gust | +0.12 | [−0.09, +0.33] | 8 : 4 | 0.388 |
| model − logistic | −0.03 | [−0.18, +0.12] | 3 : 4 | 1.000 |
| model − persistence | +0.18 | [0.00, +0.36] | 9 : 3 | 0.146 |
| model − climatology | +0.52 | [+0.33, +0.70] | 18 : 1 | 0.0001 |
| pair − warning | +0.24 | [+0.09, +0.39] | 8 : 0 | 0.008 |
| pair − model | +0.03 | [−0.09, +0.15] | 3 : 2 | 1.000 |
| pair − gust | +0.15 | [−0.03, +0.33] | 8 : 3 | 0.227 |

Per county at k=30 (2024), model / logistic / pair: alameda 3/8 · 4/8 · 4/8 · contracosta 4/5 ·
2/5 · 4/5 · santaclara 7/10 · 7/10 · 5/10 · sonoma 4/10 · 6/10 · 6/10.

## B5 — what the model adds on top of a warning (2024)

- 78 warning days carried 11 of 33 storm days (33% of events live under warnings).
- Rank order: Spearman 0.34, 95% bootstrap CI **[0.10, 0.56]** — excludes 0.
- Top third of warning days by model score (26 days) held **8 of 11 warning-day events
  (73%)** and **70% of warning-day customers**.
- Size: model absolute error on warning days = **5,514 customers** vs the pooled
  training-window warning-day mean baseline (8,803 customers, mean over 105 training
  warning days) whose error is **8,411** — the model's estimate is ~34% closer.
- The pair at k=30 warnings-first + model fill catches 19/33 events across all days.
  Inside the warning set (per-county budgets): at k=10 the model's order surfaces **8 of 11**
  warning-day events, at k=15 **10 of 11**, at k=30 **11 of 11** — i.e. the ordering is doing
  real work and most of the value lands in the first 10–15 ranked warning days.

## 2025 final pass (already known for these four counties — sanity check, not clean)

17 storm days. At k=30: model **11/17 (65%)** CI [0.41, 0.88] · gust 12/17 (71%) ·
pair 11/17 (65%) · logistic 7/17 (41%) · persistence 7/17 (41%) · warning 2/17 (12%,
8.25 flags/county-year — few warnings met the criteria) · climatology 1/17 (6%).
2025 paired tests: model vs gust −6pp (CI −24…+12), p=1.0; model vs warning +53pp
(CI +29…+76), p=0.004; pair vs warning +53pp, p=0.004; pair vs gust −6pp, p=1.0.
B5 2025: 33 warning days, 2 events; Spearman 0.30, CI [−0.07, 0.61] — includes 0 with n
this small; top third held 2/2 events; size MAE 3,876 vs 6,957 baseline.
k=30 per county (2025), model: alameda 1/3, contracosta 0/1, santaclara 6/8, sonoma 4/5.

## What the pre-registered decision rule says

**Story 1 (the model wins) is FALSE on the development year.** It does not beat the
strongest baseline (logistic, or the warning-first pair) by 10pp at k=30, and no paired CI
for model-minus-strong-baseline excludes 0. The model beats climatology decisively and
edges warning/gust/persistence only with wide intervals.

**Story 2 (the pair wins) is supported on the development year.** The rule (fixed 2026-11-12):
Story 1 false, *and* on warning days the model's rank correlation is positive with its 95%
CI excluding 0 — 0.34 [0.10, 0.56] ✓ — *and* the top third by model score holds ≥50% of
warning-day storm events — 73% ✓ (customer share 70%) — *or* the size MAE beats the
warning-day-mean baseline — 5,514 vs 8,411 ✓. All three sub-conditions are met in 2024.

**The honest reading of the pair at k=30:** pair − warning is decisive (+24pp, CI
[0.09, 0.39], p=0.008 — the pair never missed a warning-day event it should keep while adding
non-warning days), but pair − model is a wash (+3pp). The value the model adds on top of a
warning is **ordering and size**, not recall beyond the model alone. Story 2's framing —
"warnings say when; the model says how big and how bad, in the right order" — is what the
2024 evidence shows.

**The story is NOT declared yet.** The plan's Part C choice happens after B2 (train one model
on a much bigger county set) and B7 (one clean 2025 pass on held-out counties). The four-county
2025 column is already known and is reported above as-is; it is consistent with Story 2's
direction (gust 71% ≥ model 65%, warning 12% — the model's edge over warnings held; warning-size
and rank work was mixed at n=2 events) but cannot break a tie.

**Kill-rule watch items:** the logistic baseline tying/beating the trees (again) and the gust
rule matching or beating the model (2025: 12/17 vs 11/17) are both recorded. No method, feature,
or county in this file was chosen post-hoc to flatter the model; the logistic number is reported
in the same table as the model's.

## Limits (stated wherever these numbers are used)

- n = 33 (2024) / 17 (2025) storm days across four counties — one summer can move these.
- Training uses observed weather; live use runs on forecasts. 2024's test rows ≈ the gap is
  quantified (~15pp for Alameda pooled; see `realforecast.json`).
- Warning flag budgets are eligibility-capped: at k≥30 the warning method flags all 78/33
  warning days (19.5/county-year), not 30/county-year — equal-budget comparisons at k≥30 favor
  no-commit methods; at k=10/15 warning is capped at 10/15 by design.
- 2025 four-county results were known before this run; labeled accordingly.
- No probabilities are quoted here. Calibration FAILED (calibration.json). Catch rates are
  measured frequencies, not calibrated probabilities.
- Interpolation across counties/years is not claimed; per-county tables are printed in the JSON.

## Bottom line

The pre-registered fair test found: **the model is not better than a simple logistic rule or
the warning-first pair at equal budget; the gust rule and warnings are real competitors; the
model decisively beats climatology; and on warning days the model ranks the big storms first
with a bootstrap CI excluding 0 and 34% tighter size estimates.** Story 2 is the only candidate
the 2024 evidence supports. B2 + B7 run next; the Part C story is chosen after those, unchanged.
