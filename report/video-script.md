# Outage Ahead — 4-minute video script

Pacing: VO = spoken lines, about 500 words total (~140/min, so about 3:39 of speech; the remaining ~15 s is the credits card and pauses inside the 4:00 hard limit, credits included). Record VO beat by beat; cut hard on the timestamps. Captions on for every flash of a number. No music over VO; bed only in the demo beat. B-roll never shows a real person, a house or an address; nothing identifies a private individual.

Numbers used in this script, each from a committed file (re-verify the morning of recording):
- Headline: four counties (Alameda, Contra Costa, Santa Clara, Sonoma), 50 held-out big days (2024 + 2025, at least 10,000 customers out), real as-issued forecasts, ten flagged days per county-year: model 21 of 50 = 42%, official warning feed 9 of 50 = 18%; 80 flags vs 73 (`report/fairtest.json`, `report/fairtest.md`). 2024 was my development year and the 2025 half was seen in earlier work, so this four-county test is not clean.
- A plain logistic regression on the same features does about as well: 2024, k=30, 58% vs the model's 55% (`report/fairtest.md`).
- 16 counties, rule pre-registered 2026-12-01 (after the 12-county test, before the 16 packs were built): 5 measured, 11 baseline level (`report/county_packs.md`). Alameda: 11 events, 3 caught = 27.3%, persistence 27.3%, baseline level.
- Where tables for 16 counties: emPOWER data date 2026-11-09 (`report/where/summary.json`). Alameda: ZIP 94587 tops the list with 473 devices (`report/claims_evidence.txt`).
- Hook and demo replay: the Feb 4-5, 2024 atmospheric river; 28,382 Alameda customers out at the peak (landing day 5 Feb; issue evening 4 Feb) (`report/calibration.json`, `report/claims.md` A30); HHS counts 9,447 electricity-dependent devices in Alameda County (`report/claims_evidence.txt`).

## 0:00-0:30 — Hook: the February 2024 storm
VO: "On February fourth and fifth, 2024, an atmospheric river took out power to 28,382 Alameda County customers at its peak. HHS counts 9,447 electricity-dependent devices in that county, some of them oxygen concentrators that stop when the power does. Some fall days PG&E also cuts power on purpose, a Public Safety Power Shutoff. This project is about who gets checked first."
On-screen: "Feb 4-5, 2024 · 28,382 customers out · Alameda County" → "9,447 electricity-dependent devices (HHS emPOWER)" → "PSPS = power cut ON PURPOSE" → title card "Outage Ahead" at 0:27.
B-roll: the app's real replay chart of that storm (screen recording). No person, no house, no address.

## 0:30-1:00 — Problem: what exists today
VO: "When a shutoff or a storm is coming, a county's emergency planners get the same notice you do. HHS publishes ZIP-level counts of electricity-dependent Medicare residents, but people look those up during an emergency, not before it. I found no public tool that connects the warning to the people. That's the gap. Outage Ahead is a briefing budget: which days to brief on, and where to check first."
On-screen: "Today: notify AFTER · look up DURING" → "Missing: a budget for WHICH DAYS and WHERE".
B-roll: plain text cards naming each kind of tool (utility alert, emPOWER lookup, outage map), no logos or screenshots of other organizations' pages, each followed by one gap frame.

## 1:00-1:50 — The method and the headline
VO: "It runs on three public datasets: the Department of Energy's EAGLE-I outage archive, HHS emPOWER device counts by ZIP, and Open-Meteo weather. A planner can brief on only ten days a year. Of the biggest outages, ten thousand customers or more, how many land inside those ten flagged days? On four Bay Area counties, with the forecast that really existed the night before, my model caught 21 of 50 big days, 42 percent. The National Weather Service warning feed caught 9, 18 percent. Those ten days are the year's top scores, ranked after the year ends; with an alert line fixed in advance, the same counties caught 22 of 50, 44 percent. That test is not clean: I had already seen the 2025 numbers. A plain logistic regression does about as well as my model, and I say so."
On-screen: "10 flagged days per county-year" → bars "model 21/50 = 42%" vs "NWS warnings 9/50 = 18%" · "line fixed in advance: 22/50 = 44%" → caption "80 flags vs 73 · 4 counties · 2024+2025 · real forecasts" → small note "a logistic regression ties the model".
B-roll/animation: a calendar year with ten days lit; the two bars growing side by side.

## 1:50-2:25 — Sixteen counties, said plainly
VO: "I wrote the rule down before I built the sixteen county packs: the same frozen design for sixteen California counties. Five passed my rule: they beat persistence, 'yesterday was bad,' and had at least eight big days to prove it. Eleven are labeled baseline level, because they either did not beat persistence or had too few big days to tell. That includes Alameda, my home county, where the model catches 3 of 11, exactly what persistence does. Thirty-one more counties have too few outage days to measure."
On-screen: "16 counties · rule fixed in advance" → "5 measured · 11 baseline level" → highlight "Alameda: 3 of 11 = persistence 3 of 11" → "31 other counties: too few past outage days".
B-roll: the website's county map and buttons (How the 16 counties compare), each county's label in words.

## 2:25-3:00 — Live demo: the public website (real screencast, no mockups)
VO: "This is the public website. Each bar is one of the fifty big outage days, and a solid bar means the model flagged it the night before. Type a ZIP code, like Union City's 94587. It shows 473 powered medical devices, the nearest library and fire station, and a checklist to print. A family can save a plan with a battery clock, and the page still works with no internet. Every daily forecast goes up here and gets scored. The device counts come from HHS. The site does not guess who is at risk."
On-screen: adityagaur77.github.io/SI-challenge-26 → the 50-day bar chart filling in, toggle "Weather warnings" then back to "Outage Ahead" → type 94587 in "Find your ZIP" → result card "473 devices · nearest library / fire station (not an official cooling-center list)" → "Your plan" with the battery clock → "Live record" day cards.
B-roll: clean screen recording at 100% zoom, cursor deliberate; keep clicks slower than feels natural. Load the site once before recording so it is fast.

## 3:00-3:40 — Safety, limits, and who helped
VO: "What this doesn't do matters too. No personal data, only aggregate ZIP counts. It is advisory for planners, never an instruction to a resident, and never the only warning for anyone on medical equipment: keep your utility's alerts and a backup power plan. A calm day is not an all-clear. I never quote a probability, because my calibration test failed. Claude, an AI from Anthropic, helped write the code and this script, under my direction; the full list is on screen."
On-screen: "No personal data — aggregate counts only" → "Advisory only · never the only warning for medical-device users · A calm forecast is NOT an all-clear" → "Small samples = wide intervals · no probabilities quoted" → "AI tools: Claude Code (Anthropic): Opus planned and reviewed; Sonnet sub-agents wrote most of the code, analysis and text; Haiku wrote the overnight-loop iterations · DeepSeek V4.1 Flash (OpenCode, free) wrote a bug fix, the checklists and accessibility changes · other free models tried, nothing used · all under my direction; numbers come from scripts, checked automatically".
B-roll: the website's "What it can't do" list scrolled slowly; one shot of the limits section of the PDF.

## 3:40-4:00 — Next steps, the ask, credits
VO: "Next: tag shutoffs as their own label, use one weather rule everywhere, and hand the list to one county for a storm season. Planners, what would this list need to say to earn a spot in your shift briefing?"
On-screen: "Next: PSPS label · one weather rule · a storm-season pilot with one county" → credits card (3-4 s): "Outage Ahead · Aditya Gaur · data: DOE EAGLE-I, HHS emPOWER, Open-Meteo, OpenStreetMap, US Census · AI tools: Claude Code (Anthropic), DeepSeek V4.1 Flash via OpenCode · video tools: [STUDENT FILLS IN BEFORE RECORDING: screen recorder, video editor, caption tool, voice or microphone tool, each by name; the PDF's Reference 15 promises the credits name them]" (final frame by 4:00). No personal contact line on screen; add one only if the Team Leader approves a school address.
B-roll: the website's county map (blue and orange dots), end card over it.

---
Delivery notes
- Re-verify every number against the files listed at the top the morning of recording.
- Demo beat: record at 1920x1080, close every other app, clip restarts allowed per click but VO recorded continuous.
- Time VO with a stopwatch; the demo window (2:25-3:00) is where slop goes, not the end. Credits count toward the 4:00 limit.
- Captions: judge-readable at 360p preview; nothing important below the midline of the frame.
- Ends on the county map and the credits card, not on a person or a home — the user of the tool is the county planner. Optional: a real, consented personal story could replace the Feb 2024 hook; get written consent first and show no name or address.
