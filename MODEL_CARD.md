# Model card — "Outage Ahead" briefing budget for county outage planning

## Current framing (Part C, 2026-11-19; coverage expanded 2026-12-01)
Outage Ahead is a **triage layer / briefing budget**, not a forecaster. It ranks days (which
days to brief on) and ZIP codes (where to check first), at a fixed number of flags.
- **Headline, four counties (Alameda, Contra Costa, Santa Clara, Sonoma):** 50 held-out big days
  (2024 + 2025, as-issued forecasts), ten-day budget per county-year: **42% (21 of 50) vs 18%
  (9 of 50)** for the official warning feed; 80 flags vs 73 (`report/fairtest.json`). 2024 was the
  development year and the 2025 part was already known, so this is a sanity check, not a clean test. The model does not beat logistic regression (2024, k=30:
  55% vs 58%).
- **B7, 12 new counties:** 127 big days, k=30: pooled model 45.7%, per-county 46.5%, persistence
  38.6%, logistic 37.0%, warning 10.2% (that warning number covers 5 of 12 counties only, so it
  is not like for like). The pooled model missed the pre-registered +10-point bar over logistic
  (+8.66 pooled, +9.45 per-county): **tested and not adopted**; the frozen four-county pack ships
  (`report/b7.md`).
- **16-county coverage (pre-registered 2026-12-01):** the frozen design is fitted per county
  with no re-tuning (`report/county_packs.md`, `src/packs/`). Label rule fixed in advance:
  "baseline level — rely on the official warning feed" if held-out k=30 catch is not above
  persistence or held-out events < 8. Result: **5 measured** (Sacramento, San Mateo, Santa Clara,
  Santa Cruz, Sonoma), **11 baseline level**. Alameda (11 events, 27.3% at k=10 and k=30, equal
  to persistence) is baseline level under this uniform test. The headline differs: it pools four
  counties and uses the earlier fair-test weather setup (hand-picked three points per county; the packs use three rule-based points around each county's internal point). The 31 other PG&E counties have too few
  past outage days (0-4 in 2024-25) and are named, not hidden.
- **Where half:** emPOWER ZIP device counts and nearest library / fire station for the top-5 ZIPs,
  for all 16 counties (`report/where/`, data date 2026-11-09). Measured, not predicted.
- Everything below the line is the earlier Alameda-first record, kept for history.

---

# Earlier record: "Outage Ahead" next-day county outage watch

## What it is
A next-day advisory forecast for **how many customers will be out at peak tomorrow** and
**which days belong on an emergency-management watchlist**, plus a ZIP priority list of
electricity-dependent Medicare beneficiaries (HHS emPOWER) to pre-stage first. Two layers,
stated plainly: the model answers **when**; the ZIP list is a **measured** device-count
ranking that does not change with the forecast — it answers **where**.

## Intended use / not use
- For county emergency managers and public-health planners as a **planning aid**, alongside —
  never instead of — utility alerting, county emergency channels, and official warnings.
- It does not decide shutoffs, does not send alerts, and contains **no personal data**.
- It is **never the only warning** for anyone who depends on medical equipment: those households keep
  their utility Medical Baseline / PSPS alerts and a backup power plan. A calm forecast is not an
  all-clear, and the app shows no probabilities and no alarm colors for baseline-level counties.
- Live mode is weather-only when the outage archive is stale, and says so in the UI.

## Data (all public, de-identified)
| source | role | notes |
|---|---|---|
| DOE/ORNL EAGLE-I | daily outage peaks (county sums) | coverage ~2023 reporting change handled by era-anchored training |
| HHS emPOWER | ZIP counts of electricity-dependent Medicare beneficiaries | 1–10 masked as ≥11; ZIP 94588 absent (documented) |
| Open-Meteo (archive = reanalysis; forecast and previous-runs = default model blend; gridded model data, not station readings) | daily weather, 3-point county max (km/h); previous-runs forecasts for test rows | tripods per county; 16 counties |
| Census 2023 ZCTA Gazetteer, OpenStreetMap | ZIP centroids; named libraries / fire stations | distance table only; not an official list |

## Method (frozen 2026-11; the headline numbers above are as-issued forecasts, the perfect-weather numbers below are the older upper bound)
Three heads on HistGradientBoosting: impact regressor (watchlist rank), full-features storm
classifier + weather-only classifier (detection layer). Each hold-out year trains only on the
3 prior reporting-comparable years. A row issued at end of day *t* uses outages through day *t*
plus tomorrow's weather — in the hold-out tests, the observed record of what actually happened
(a perfect-weather assumption); live mode uses a real forecast. True daily calendar; holes stay
NaN; rolling windows use min_periods=1. Storm day = ≥10,000 customers out (~1% of county).

## Alameda-first headline (history; rolling hold-out, 2024+2025, 728 days) — perfect weather, UPPER BOUND
Top-10 catch **27%** / top-30 **36%** vs month-climatology 0/9% and persistence 18/27%;
detection-layer 18/18%; MAE 1,644 customers (median day ≈ 795). Per-county generalization on
3 more CA counties: catch30 50–70%, always above climatology (see `report/multi_county.json`).
Pooled across all four counties (POOLED-BY-EVENTS, 50 storm events, each fold flags its own
top-k; `src/bay_stats.py`): **44%/64%** top-10/top-30 vs persistence 34%/38%, paired sign test
vs persistence p=0.0072; 15 flagged days catch half of all pooled storms. **This framing is the
upper bound (perfect weather); the honest evidence with real, as-issued forecasts and every
strong baseline is the fair test below.**

## Fair test, real forecasts (Nov 12, `src/fairtest.py`, `report/fairtest.md`) — canonical
Same folds, same threshold, budgets 10/15/30/50 flags/county-year, pooled event catch, real
previous-runs day-1 forecasts for test rows:
2024 dev, k=30: model 55% (CI 36–73%) · logistic 58% · pair 58% · gust 42% · persistence 36% ·
warnings 33% (19.5 flags eligible) · climatology 3%. Story 1 FALSE (model does not beat logistic,
p = 1.0). Story 2 (part 2 of pre-registered rule) supported on the development year: Spearman
0.34 [0.10, 0.56] on warning days; top third holds 8/11 warning-day events (73%); size MAE 5,514
vs 8,411 warning-day mean (~34% closer). Pair beats the official warning baseline (+24pp, CI
[+0.09, +0.39], p = 0.008) and ties the model on recall. 2025 (already known, labeled): model 65%
[0.41–0.88] vs gust 71%, warning 12%. No probability quotes — calibration FAILED.

## Duration + harm (Nov 11, `src/duration.py` → `report/duration.json`)
Long-outage-day labels at ≥500 customers out (holes break runs, counting as neither);
4/8/12 h until a battery-duration source lands. dur4 107 events — model 9/30 top-30 catch vs
persistence 7; dur8 30 — model 3/3; dur12 14 — model 2 vs 0. At N=10,000 nothing sustains ≥4 h
(spike profile). Customer-hours: model does not beat persistence yet (MAE 6,735 vs 5,902).

## Known limits (stated, not hidden)
- **The ten-day budget is ranked after the year ends.** The headline top-k picks each county-year's highest scores with every day of the year in hand (same rule for every baseline). The fixed-in-advance line (`report/prospective.md`) at k=10: 22 of 50 (44%, Wilson 31%-58%) on 87 flags, against 21 of 50 (42%) ranked after the fact; warning feed 13 of 50 on 111 flags. 16 counties: 65 of 177 (37%) on 380 flags vs 60 of 177 after the fact. The app's Low/Moderate/High cut-offs have not been scored.
- **Baseline label wording:** the app shows "baseline level — use official alerts"; the warning feed (NWS wind, fire-weather and storm warnings) was measurable in only some counties.
- **Perfect-weather tests:** hold-out numbers hand the model the next day's *observed* weather,
  not the forecast that existed the evening before, so catch rates are an upper bound under a
  perfect forecast; the same test on the as-issued forecast is done (item 2.1, Alameda only, 11 events): 27%
  at 1-3 nights, 18% at 5 (= climatology) — quoted beside, never instead of, the upper bound.
- **Impact-ranking misses some cold-start storms**; every missed day is listed with its cause.
- **2025 regime change (Alameda):** the same weather produced roughly 2–4× fewer customers out
  than before; the cause is not established (grid hardening is a guess), so 2025 metrics are
  structurally harder and honesty keeps them in.
- **Calm-weather giant events** (grid operations, heat-load, EPSS-style) exist in EAGLE-I and
  are largely not weather-predictable.
- PSPS-style shutoffs sit inside both weather and non-weather signals; the live tab flags the
  "high & dry" pattern but utilities decide shutoffs independently.
- 3-year training windows are small; tree capacity is clamped deliberately to avoid
  memorization.

## Verify
`run_all.bat` (pull → model → tests → stress → serve) or stepwise commands in README.
112 tests in 17 files in `tests/` (model, baselines, leadtime, realforecast, calibration,
duration, empower-audit, briefing, run-county, fairtest, daily-log, county packs, app counties, where tables, live row, net); adversarial battery in `src/stress.py`.
