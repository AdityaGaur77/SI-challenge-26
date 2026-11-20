# Model card — "Outage Ahead" next-day county outage watch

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
- Live mode is weather-only when the outage archive is stale, and says so in the UI.

## Data (all public, de-identified)
| source | role | notes |
|---|---|---|
| DOE/ORNL EAGLE-I | daily outage peaks (county sums) | coverage ~2023 reporting change handled by era-anchored training |
| HHS emPOWER | ZIP counts of electricity-dependent Medicare beneficiaries | 1–10 masked as ≥11; ZIP 94588 absent (documented) |
| NOAA via Open-Meteo | daily weather, 3-station county max (km/h) | tripods per county |

## Method (frozen 2026-11)
Three heads on HistGradientBoosting: impact regressor (watchlist rank), full-features storm
classifier + weather-only classifier (detection layer). Each hold-out year trains only on the
3 prior reporting-comparable years. A row issued at end of day *t* uses outages through day *t*
plus tomorrow's weather — in the hold-out tests, the observed record of what actually happened
(a perfect-weather assumption); live mode uses a real forecast. True daily calendar; holes stay
NaN; rolling windows use min_periods=1. Storm day = ≥10,000 customers out (~1% of county).

## Headline (rolling hold-out, 2024+2025, 728 days) — perfect weather, UPPER BOUND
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
- **Perfect-weather tests:** hold-out numbers hand the model the next day's *observed* weather,
  not the forecast that existed the evening before, so catch rates are an upper bound under a
  perfect forecast; the same test on the as-issued forecast is done (item 2.1): 27% pooled
  at 1-3 nights, 18% at 5 — quoted beside, never instead of, the upper bound.
- **Impact-ranking misses some cold-start storms**; every missed day is listed with its cause.
- **Grid-hardening regime change (2025):** same weather now produces ~2–4× less outage than
  pre-2024, so 2025 metrics are structurally harder — honesty keeps them in.
- **Calm-weather giant events** (grid operations, heat-load, EPSS-style) exist in EAGLE-I and
  are largely not weather-predictable.
- PSPS-style shutoffs sit inside both weather and non-weather signals; the live tab flags the
  "high & dry" pattern but utilities decide shutoffs independently.
- 3-year training windows are small; tree capacity is clamped deliberately to avoid
  memorization.

## Verify
`run_all.bat` (pull → model → tests → stress → serve) or stepwise commands in README.
64 behavioural tests in `tests/` (model, baselines, leadtime, realforecast, calibration,
duration, empower-audit, briefing, run-county, fairtest, daily-log); adversarial battery in `src/stress.py`.
