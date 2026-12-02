# Per-county packs for the 16 B2 counties

Pre-registered in DECISIONS.md (2026-12-01). Frozen design, per-county training, no re-tuning. Held-out 2024 + 2025 pooled, train on earlier years only (3-year era-anchored folds). Machine output: `report/county_packs.json`; packs in `src/packs/`.

Catch = share of held-out big days (>= 10,000 customers out) that land among the k flagged days per year. 95% CI = bootstrap over event days (same method as B7). Warning baseline flags only days with an active relevant NWS warning, so it uses fewer than k flags; `n/a` = no IEM file cached for that county, never faked.

| county | events | k=10 | k=10 CI | k=30 | k=30 CI | persist k=10 | persist k=30 | warning k=10 | warning k=30 | label | caveat |
|---|---|---|---|---|---|---|---|---|---|---|---|
| alameda | 11 | 27.3% (3) | [0.0, 54.5] | 27.3% (3) | [0.0, 54.5] | 27.3% | 27.3% | 36.4% | 36.4% | baseline level — rely on the official warning feed |  |
| contracosta | 6 | 33.3% (2) | [0.0, 66.7] | 66.7% (4) | [33.3, 100.0] | 33.3% | 33.3% | 33.3% | 33.3% | baseline level — rely on the official warning feed |  |
| kern | 7 | 0.0% (0) | [0.0, 0.0] | 14.3% (1) | [0.0, 42.9] | 28.6% | 57.1% | n/a | n/a | baseline level — rely on the official warning feed |  |
| marin | 7 | 57.1% (4) | [14.3, 85.7] | 71.4% (5) | [42.9, 100.0] | 42.9% | 42.9% | 14.3% | 28.6% | baseline level — rely on the official warning feed |  |
| monterey | 17 | 58.8% (10) | [35.3, 82.3] | 64.7% (11) | [41.2, 88.2] | 58.8% | 64.7% | 5.9% | 11.8% | baseline level — rely on the official warning feed |  |
| nevada | 5 | 0.0% (0) | [0.0, 0.0] | 40.0% (2) | [0.0, 80.0] | 20.0% | 20.0% | n/a | n/a | baseline level — rely on the official warning feed |  |
| placer | 4 | 0.0% (0) | [0.0, 0.0] | 25.0% (1) | [0.0, 75.0] | 25.0% | 50.0% | n/a | n/a | baseline level — rely on the official warning feed |  |
| plumas | 6 | 0.0% (0) | [0.0, 0.0] | 33.3% (2) | [0.0, 66.7] | 33.3% | 50.0% | n/a | n/a | baseline level — rely on the official warning feed |  |
| sacramento | 26 | 30.8% (8) | [15.4, 50.0] | 34.6% (9) | [15.4, 53.8] | 11.5% | 19.2% | n/a | n/a | measured | EAGLE-I mixes SMUD and PG&E customers |
| sanfrancisco | 11 | 18.2% (2) | [0.0, 45.5] | 27.3% (3) | [0.0, 54.5] | 27.3% | 36.4% | 9.1% | 9.1% | baseline level — rely on the official warning feed |  |
| sanjoaquin | 8 | 25.0% (2) | [0.0, 62.5] | 37.5% (3) | [12.5, 75.0] | 25.0% | 37.5% | n/a | n/a | baseline level — rely on the official warning feed |  |
| sanmateo | 15 | 40.0% (6) | [13.3, 66.7] | 66.7% (10) | [40.0, 86.7] | 33.3% | 40.0% | 20.0% | 33.3% | measured |  |
| santaclara | 18 | 50.0% (9) | [27.8, 72.2] | 66.7% (12) | [44.4, 88.9] | 33.3% | 44.4% | 11.1% | 16.7% | measured |  |
| santacruz | 15 | 46.7% (7) | [20.0, 73.3] | 53.3% (8) | [26.7, 80.0] | 33.3% | 40.0% | 13.3% | 20.0% | measured |  |
| solano | 6 | 33.3% (2) | [0.0, 66.7] | 66.7% (4) | [33.3, 100.0] | 16.7% | 16.7% | n/a | n/a | baseline level — rely on the official warning feed |  |
| sonoma | 15 | 33.3% (5) | [13.3, 60.0] | 46.7% (7) | [20.0, 73.3] | 40.0% | 40.0% | 6.7% | 26.7% | measured |  |

Label rule (fixed in advance): "baseline level — rely on the official warning feed" if held-out k=30 catch is not above persistence or held-out events < 8; otherwise "measured". Result: 5 measured, 11 baseline-level.

## Cross-check

- 12 new counties pooled, k=30, both years: **59/127 = 46.5%**; B7 per-county arm: 46.5% of 127. Reproduces B7: **True**.
- All 16 counties use the same basis: as-issued previous-runs day-1 forecasts for test rows, observed weather for training rows (B7 construction). Older multi_county / fairtest numbers for alameda, contracosta, santaclara, sonoma came from a hand-built tripod (and multi_county from observed weather and longer history); that is a different setup, so they are not expected to match and nothing was adjusted. Per-county comparison, for reference only:

| county | here events / k10 / k30 | multi_county.json | fairtest.json k30 caught/events |
|---|---|---|---|
| alameda | 11 / 27.3% / 27.3% | 11 / 25.0% / 41.7% | 4/11 (here 3/11) |
| contracosta | 6 / 33.3% / 66.7% | 6 / 40.0% / 50.0% | 4/6 (here 4/6) |
| santaclara | 18 / 50.0% / 66.7% | 18 / 50.0% / 65.0% | 13/18 (here 12/18) |
| sonoma | 15 / 33.3% / 46.7% | 15 / 35.0% / 70.0% | 8/15 (here 7/15) |

## Placer 5 vs 4 events

B2's audit counts event days by the day the outage happened (5: 2024-01-01, 2024-02-05, 2024-02-06, 2024-08-12, 2025-06-30). Held-out scoring labels each row by its ISSUE day (target = next day's peak), so an outage on 2024-01-01 belongs to issue day 2023-12-31, which is outside the 2024 test year, and is not scored; the issue-day count is 4: 2024-02-05, 2024-02-06, 2024-08-12, 2025-06-30. That is the whole difference (applies to any county with an event on 2024-01-01).

## Notes

- Live packs (`src/packs/<tag>_live.pkl`): same three heads, trained on the 3-year era window 2023-2025 (EAGLE-I ends 2025-12-31). Replay packs use the `replay_packs.py` keys plus `persistence`, `warning`, `label`, `events`; their `catches` are county-level (both years pooled).
- sacramento: EAGLE-I mixes SMUD and PG&E customers (B2 note); see the caveat column.
- The 31 PG&E counties that failed B2 are not packed (too few past outage days to measure).
