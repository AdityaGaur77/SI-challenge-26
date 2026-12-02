# Prospective check: an alert line fixed in advance

Pre-registered in DECISIONS.md (2026-12-01, later entry). The headline budget ranks a year's days after the year ends. Here the line is fixed from the fold's training years only (mean of each training year's k-th highest out-of-sample score) and every test-year day at or above it is flagged, in date order. Same model and test rows as the headline (four counties) and the county packs (16 counties). Nothing was tuned. Ranges are 95% Wilson; big days cluster in storms, so treat them as rough.

## Four headline counties (alameda, contracosta, santaclara, sonoma)

- k=10 pooled 2024+2025: 22 of 50 (44%, Wilson 31%-58%) on 87 flags; after the fact 21 of 50 (42%) on 80
- k=30 pooled 2024+2025: 29 of 50 (58%, Wilson 44%-71%) on 215 flags; after the fact 29 of 50 (58%) on 240
- Warning feed (every warning day is a flag): 13 of 50 (26%, Wilson 16%-40%) on 111 flags

| scope | year | big days | k=10 flags | k=10 caught | k=10 top-k caught | k=30 flags | k=30 caught | k=30 top-k caught | warning flags | warning caught |
|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 2024 | 33 | 53 | 17 | 15 | 132 | 18 | 18 | 78 | 11 |
| pooled | 2025 | 17 | 34 | 5 | 6 | 83 | 11 | 11 | 33 | 2 |
| pooled | both | 50 | 87 | 22 | 21 | 215 | 29 | 29 | 111 | 13 |
| alameda | 2024 | 8 | 8 | 3 | 3 | 15 | 3 | 3 | 19 | 3 |
| alameda | 2025 | 3 | 6 | 0 | 0 | 23 | 1 | 1 | 8 | 1 |
| alameda | both | 11 | 14 | 3 | 3 | 38 | 4 | 4 | 27 | 4 |
| contracosta | 2024 | 5 | 12 | 3 | 3 | 44 | 4 | 4 | 19 | 2 |
| contracosta | 2025 | 1 | 14 | 0 | 0 | 26 | 0 | 0 | 8 | 0 |
| contracosta | both | 6 | 26 | 3 | 3 | 70 | 4 | 4 | 27 | 2 |
| santaclara | 2024 | 10 | 18 | 7 | 5 | 30 | 7 | 7 | 20 | 2 |
| santaclara | 2025 | 8 | 9 | 3 | 4 | 16 | 6 | 6 | 8 | 1 |
| santaclara | both | 18 | 27 | 10 | 9 | 46 | 13 | 13 | 28 | 3 |
| sonoma | 2024 | 10 | 15 | 4 | 4 | 43 | 4 | 4 | 20 | 4 |
| sonoma | 2025 | 5 | 5 | 2 | 2 | 18 | 4 | 4 | 9 | 0 |
| sonoma | both | 15 | 20 | 6 | 6 | 61 | 8 | 8 | 29 | 4 |

## All 16 counties (as scored in county_packs)

- k=10 pooled 2024+2025: 65 of 177 (37%, Wilson 30%-44%) on 380 flags; after the fact 60 of 177 (34%) on 320
- k=30 pooled 2024+2025: 88 of 177 (50%, Wilson 42%-57%) on 1040 flags; after the fact 85 of 177 (48%) on 960
- Warning feed (every warning day is a flag): 26 of 115 (23%, Wilson 16%-31%) on 234 flags

| scope | year | big days | k=10 flags | k=10 caught | k=10 top-k caught | k=30 flags | k=30 caught | k=30 top-k caught | warning flags | warning caught |
|---|---|---|---|---|---|---|---|---|---|---|
| pooled | 2024 | 105 | 225 | 46 | 40 | 578 | 59 | 57 | 163 | 22 |
| pooled | 2025 | 72 | 155 | 19 | 20 | 462 | 29 | 28 | 71 | 4 |
| pooled | both | 177 | 380 | 65 | 60 | 1040 | 88 | 85 | 234 | 26 |
| alameda | 2024 | 8 | 12 | 3 | 3 | 32 | 3 | 3 | 19 | 3 |
| alameda | 2025 | 3 | 9 | 0 | 0 | 19 | 0 | 0 | 8 | 1 |
| alameda | both | 11 | 21 | 3 | 3 | 51 | 3 | 3 | 27 | 4 |
| contracosta | 2024 | 5 | 18 | 4 | 2 | 32 | 4 | 4 | 19 | 2 |
| contracosta | 2025 | 1 | 15 | 0 | 0 | 37 | 0 | 0 | 8 | 0 |
| contracosta | both | 6 | 33 | 4 | 2 | 69 | 4 | 4 | 27 | 2 |
| kern | 2024 | 4 | 40 | 1 | 0 | 78 | 4 | 1 | n/a | n/a |
| kern | 2025 | 3 | 19 | 0 | 0 | 54 | 1 | 0 | n/a | n/a |
| kern | both | 7 | 59 | 1 | 0 | 132 | 5 | 1 | n/a | n/a |
| marin | 2024 | 7 | 15 | 4 | 4 | 24 | 5 | 5 | 16 | 2 |
| marin | 2025 | 0 | 7 | 0 | 0 | 23 | 0 | 0 | 8 | 0 |
| marin | both | 7 | 22 | 4 | 4 | 47 | 5 | 5 | 24 | 2 |
| monterey | 2024 | 8 | 14 | 6 | 6 | 44 | 6 | 6 | 17 | 2 |
| monterey | 2025 | 9 | 8 | 4 | 4 | 31 | 5 | 5 | 6 | 0 |
| monterey | both | 17 | 22 | 10 | 10 | 75 | 11 | 11 | 23 | 2 |
| nevada | 2024 | 2 | 7 | 0 | 0 | 20 | 1 | 1 | n/a | n/a |
| nevada | 2025 | 3 | 4 | 0 | 0 | 22 | 1 | 1 | n/a | n/a |
| nevada | both | 5 | 11 | 0 | 0 | 42 | 2 | 2 | n/a | n/a |
| placer | 2024 | 3 | 6 | 0 | 0 | 41 | 1 | 1 | n/a | n/a |
| placer | 2025 | 1 | 16 | 0 | 0 | 40 | 0 | 0 | n/a | n/a |
| placer | both | 4 | 22 | 0 | 0 | 81 | 1 | 1 | n/a | n/a |
| plumas | 2024 | 4 | 23 | 1 | 0 | 56 | 2 | 1 | n/a | n/a |
| plumas | 2025 | 2 | 4 | 0 | 0 | 21 | 1 | 1 | n/a | n/a |
| plumas | both | 6 | 27 | 1 | 0 | 77 | 3 | 2 | n/a | n/a |
| sacramento | 2024 | 12 | 10 | 4 | 4 | 28 | 4 | 4 | n/a | n/a |
| sacramento | 2025 | 14 | 15 | 4 | 4 | 65 | 6 | 5 | n/a | n/a |
| sacramento | both | 26 | 25 | 8 | 8 | 93 | 10 | 9 | n/a | n/a |
| sanfrancisco | 2024 | 3 | 5 | 0 | 0 | 22 | 1 | 1 | 13 | 1 |
| sanfrancisco | 2025 | 8 | 8 | 1 | 2 | 17 | 2 | 2 | 8 | 0 |
| sanfrancisco | both | 11 | 13 | 1 | 2 | 39 | 3 | 3 | 21 | 1 |
| sanjoaquin | 2024 | 6 | 6 | 2 | 2 | 34 | 3 | 3 | n/a | n/a |
| sanjoaquin | 2025 | 2 | 11 | 0 | 0 | 36 | 0 | 0 | n/a | n/a |
| sanjoaquin | both | 8 | 17 | 2 | 2 | 70 | 3 | 3 | n/a | n/a |
| sanmateo | 2024 | 8 | 6 | 4 | 4 | 22 | 4 | 6 | 20 | 3 |
| sanmateo | 2025 | 7 | 12 | 2 | 2 | 19 | 3 | 4 | 9 | 2 |
| sanmateo | both | 15 | 18 | 6 | 6 | 41 | 7 | 10 | 29 | 5 |
| santaclara | 2024 | 10 | 16 | 5 | 5 | 34 | 6 | 6 | 20 | 2 |
| santaclara | 2025 | 8 | 11 | 5 | 4 | 19 | 6 | 6 | 8 | 1 |
| santaclara | both | 18 | 27 | 10 | 9 | 53 | 12 | 12 | 28 | 3 |
| santacruz | 2024 | 9 | 11 | 5 | 5 | 36 | 6 | 6 | 19 | 3 |
| santacruz | 2025 | 6 | 7 | 1 | 2 | 11 | 2 | 2 | 7 | 0 |
| santacruz | both | 15 | 18 | 6 | 7 | 47 | 8 | 8 | 26 | 3 |
| solano | 2024 | 6 | 13 | 2 | 2 | 32 | 4 | 4 | n/a | n/a |
| solano | 2025 | 0 | 6 | 0 | 0 | 31 | 0 | 0 | n/a | n/a |
| solano | both | 6 | 19 | 2 | 2 | 63 | 4 | 4 | n/a | n/a |
| sonoma | 2024 | 10 | 23 | 5 | 3 | 43 | 5 | 5 | 20 | 4 |
| sonoma | 2025 | 5 | 3 | 2 | 2 | 17 | 2 | 2 | 9 | 0 |
| sonoma | both | 15 | 26 | 7 | 5 | 60 | 7 | 7 | 29 | 4 |

Flag dates for every county-year are in `report/prospective.json` (`flag_dates`).
Warning feed: every day with an active relevant NWS warning is a flag, so its flag count is the number of warning days; `n/a` = no warning data for that county.
