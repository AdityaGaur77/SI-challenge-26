# Outage Ahead — 4-minute video script

Pacing: VO = spoken lines, about 510 words total (~140/min, so about 3:39 of speech; the remaining ~15 s is the credits card and pauses inside the 4:00 hard limit, credits included). Record VO beat by beat; cut hard on the timestamps. Captions on for every flash of a number. No music over VO; bed only in the demo beat. B-roll never shows a real person without their written consent on file.

Numbers used in this script, each from a committed file (re-verify the morning of recording):
- Headline: four counties (Alameda, Contra Costa, Santa Clara, Sonoma), 50 held-out big days (2024 + 2025, at least 10,000 customers out), real as-issued forecasts, ten flagged days per county-year: model 21 of 50 = 42%, official warning feed 9 of 50 = 18%; 80 flags vs 73 (`report/fairtest.json`, `report/fairtest.md`). The 2025 half was seen in earlier work.
- A plain logistic regression on the same features does about as well: 2024, k=30, 58% vs the model's 55% (`report/fairtest.md`).
- 16 counties, pre-registered 2026-12-01: 5 measured, 11 baseline level (`report/county_packs.md`). Alameda: 11 events, 3 caught = 27.3%, persistence 27.3%, baseline level.
- Where tables for 16 counties: emPOWER data date 2026-11-09 (`report/where/summary.json`). Alameda: ZIP 94587 tops the list with 473 devices (`report/claims_evidence.txt`).
- Demo replay: the evenings of Feb 3-4, 2024 for the Feb 4-5 atmospheric river; 28,382 customers out at peak (`report/metrics.json`).

## 0:00-0:30 — Hook: the neighbor on oxygen
VO: "Two houses down from mine, my neighbor breathes with the help of a machine plugged into the wall — an oxygen concentrator. Some fall days, PG&E cuts our power on purpose, a Public Safety Power Shutoff, to keep downed lines from starting fires. The blackout is scheduled. What happens to her concentrator is not. This project is about making those hours less dangerous."
On-screen: "PSPS = power cut ON PURPOSE" → "For some neighbors, an outage is medical" → title card "Outage Ahead" at 0:27.
B-roll: dark hallway, concentrator hum cutting out (staged, own equipment), then cut to the machine plugged in and running; no faces without consent.

## 0:30-1:00 — Problem: what exists today
VO: "When a shutoff or a storm is coming, a county's emergency planners get the same notice you do. HHS publishes ZIP-level counts of electricity-dependent Medicare residents, but people look those up during an emergency, not before it. Nobody public connects the warning to the people. That's the gap, and Outage Ahead is a briefing budget: which days to brief on, and where to check first."
On-screen: "Today: notify AFTER · look up DURING" → "Missing: a budget for WHICH DAYS and WHERE".
B-roll: 3-second mock of each tool (registry email, emPOWER map), each stamped then crossed out with one gap frame.

## 1:00-1:50 — The method and the headline
VO: "It runs on three public datasets. The Department of Energy's EAGLE-I archive for outage counts, HHS emPOWER for device counts by ZIP, and Open-Meteo for weather. The test is simple. A planner can brief on only ten days a year. Of the biggest outages, ten thousand customers or more, how many land inside those ten flagged days? On four Bay Area counties, with the forecast that really existed the night before, my model caught 21 of 50 big days, 42 percent. The official warning feed caught 9, 18 percent,. A plain logistic regression does about as well as my model, and I say so."
On-screen: "10 flagged days per county-year" → bars "model 21/50 = 42%" vs "warning feed 9/50 = 18%" → caption "80 flags vs 73 · 4 counties · 2024+2025 · real forecasts" → small note "a logistic regression ties the model".
B-roll/animation: a calendar year with ten days lit; the two bars growing side by side.

## 1:50-2:25 — Sixteen counties, said plainly
VO: "I set the rule before I looked at any result: the same frozen design for the sixteen California counties with enough past outage days. Five clear the bar: they beat the persistence baseline, 'yesterday was bad.' Eleven are honestly labeled baseline level: rely on the official warning feed. That includes Alameda, my home county. Under the same test it catches 3 of 11, exactly what persistence does. The other thirty-one counties are named in the app as too few outage days to measure."
On-screen: "16 counties · rule fixed in advance" → "5 measured · 11 baseline level" → highlight "Alameda: 3 of 11 = persistence 3 of 11" → "31 other counties: too few past outage days".
B-roll: the app's Overview map and table, each county's label in words.

## 2:25-3:00 — Live demo and where to check first (real screencast, no mockups)
VO: "This is the actual app. For Alameda, on the evening of February 4, 2024, the model flagged the next day, and 28,382 customers went dark at the storm's peak. Then the where list, for all sixteen counties: ZIP codes ranked by measured counts of residents on powered medical equipment, with the nearest library and fire station. In Alameda, Union City's 94587 tops it with 473. These are measured counts, not predicted risk."
On-screen: county picker → "REPLAY · issued Feb 4, 2024 → Feb 5: 28,382 out at peak" → "Who needs help first" tab, ZIP bars populating top-down → hover card "94587 — 473 devices" → "nearest library / fire station (not an official cooling-center list)".
B-roll: clean screen recording at 100% zoom, cursor deliberate; keep clicks slower than feels natural.

## 3:00-3:30 — Safety, limits, and who helped
VO: "What this doesn't do matters too. No personal data: everything is an aggregate ZIP count. The output is advisory, for planners, never an instruction to a resident. A calm day is not an all-clear. Test counts are small, so the intervals are wide, and I never quote a probability, because my calibration test failed. I used AI tools: Claude by Anthropic, and free models through OpenCode, such as DeepSeek V4.1 Flash, under my direction. Every number comes from a script and is checked automatically."
On-screen: "No personal data — aggregate counts only" → "Advisory only · A calm forecast is NOT an all-clear" → "Small samples = wide intervals · no probabilities quoted" → "AI tools: Claude (Anthropic) · OpenCode free models, e.g. DeepSeek V4.1 Flash — my direction; numbers from scripts, checked automatically".
B-roll: the app's honesty panel scrolled slowly; one shot of the limits section of the PDF.

## 3:30-4:00 — Next steps, the ask, credits
VO: "Next: a monthly emPOWER refresh, and a real test of the live log as storm season goes on. Planners, what would this list need to say to earn a spot in your shift briefing? Tell me, and I'll build it."
On-screen: "Next: monthly refresh · live log scored against real outages" → contact line → credits card (3-4 s): "Outage Ahead · Aditya Gaur · data: DOE EAGLE-I, HHS emPOWER, Open-Meteo, OpenStreetMap, US Census" (final frame by 4:00).
B-roll: wide shot of the neighborhood at dusk, the concentrator steady, end card over it.

---
Delivery notes
- Re-verify every number against the files listed at the top the morning of recording.
- Demo beat: record at 1920x1080, close every other app, clip restarts allowed per click but VO recorded continuous.
- Time VO with a stopwatch; the demo window (2:25-3:00) is where slop goes, not the end. Credits count toward the 4:00 limit.
- Captions: judge-readable at 360p preview; nothing important below the midline of the frame.
- Ends on the neighbor's house, not on you — the user of the tool is the county planner; the reason is the ZIP code behind you.
