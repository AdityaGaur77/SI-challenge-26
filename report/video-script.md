# Outage Ahead — 4-minute video script

Pacing: VO = spoken lines, about 585 words total (~145/min; generalization beat added Nov 10, so cut 3 s somewhere soft if needed). Record VO beat by beat; cut hard on the timestamps. Captions on for every flash of a number. No music over VO; bed only in the demo beat. B-roll never shows a real person without their written consent on file.

Final numbers, locked from `report/metrics.json` (headline pooled over the two-year hold-out 2024+2025, storm threshold ≥10,000 customers out): top-10 catch 27%, top-30 catch 36% vs climatology 0% / 9.1% and persistence 18.2% / 27.3%; MAE 1,644, RMSE 2,800 across both hold-out years. Generalization beat, locked from `report/multi_county.json` (PER-FOLD-MEAN of 2024+2025 catches — do not mix with the pooled headline): Contra Costa 40%/50%, Santa Clara 50%/65%, Sonoma 35%/70% top-10/top-30, climatology ≈ 0% in every county. Demo replay: the evenings of Feb 3-4, 2024 (issue days) for the Feb 4-5 back-to-back atmospheric river (both are 2024 hold-out storms).

## 0:00-0:30 — Hook: the neighbor on oxygen
VO: "Two houses down from mine, my neighbor breathes with the help of a machine plugged into the wall — an oxygen concentrator. Some fall days, PG&E cuts our power on purpose. They call it a PSPS: a Public Safety Power Shutoff, to keep downed lines from starting fires. The blackout is scheduled. What happens to her concentrator is not. This project is about making those hours less dangerous."
On-screen: "PSPS = power cut ON PURPOSE" → "For some neighbors, an outage is medical" → title card "Outage Ahead" at 0:27.
B-roll: dark hallway, concentrator hum cutting out (staged, own equipment), then cut to the machine plugged in and running; no faces without consent.

## 0:30-1:00 — Problem: what exists today
VO: "When a shutoff is coming, the county's emergency planners get the same notice you do. PG&E can warn customers who signed up for its medical registry — but signing up is optional. HHS publishes ZIP-level counts of electricity-dependent Medicare residents, but you look those up during an emergency, not before it. And outage prediction lives in papers, not in tools a planner can open the night before a storm. Nobody public connects the forecast to the people. That's the gap."
On-screen: "Today's tools: notify AFTER · look up DURING · publish papers" → "Nothing says forecast BEFORE → prioritize."
B-roll: 3-second mock of each tool (registry email, emPOWER map, a paper PDF), each stamped then crossed out with one gap frame.

## 1:00-2:15 — The method
VO: "Outage Ahead runs on three public datasets, nothing else. The Department of Energy's EAGLE-I archive logs daily outage counts — for Alameda County I use the reporting-comparable years, 2021 through 2025. HHS's emPOWER program publishes per-ZIP counts of Medicare residents who depend on powered devices — 9,447 such devices in this county, 1,808 of them on home oxygen. And Open-Meteo turns NOAA weather into history plus a 48-hour forecast, in kilometers per hour.
The model learns one thing: a forecast issued at the end of a day — using the outages seen through that day plus tomorrow's weather, never anything later — says how many customers go dark tomorrow. And it trains only on the three reporting-comparable years before each test year. It's one panel of features feeding gradient-boosted trees in three heads: the regression head ranks tomorrow's impact, and two storm classifiers cross-check it.
Which is also why you'll never hear me quote an accuracy percent. When almost every day has no outages, an always-zero model looks brilliant and is useless. So the metric asks what a planner asks: of the hold-out's biggest outages — ten thousand customers dark or more — how many did my thirty flagged days catch? 36%, against 9.1% for a plain climatology baseline and 27% for persistence — 'yesterday was bad.' Mean absolute error across both hold-out years: 1,644 customers.
Every one of those numbers re-runs from code in the repo — nothing is hand-typed."
On-screen: data-source logos/text stack → "rolling hold-out: 2024 ← 2021-2023 · 2025 ← 2022-2024" → small note "tests assume perfect next-day weather (observed archive); live mode uses the real forecast" → "why not accuracy?" → big "top-30 catch: 36%" vs "climatology: 9.1%" bars, small caption "persistence: 27%" → "detection crosscheck (storm classifiers): 18.2%" → "MAE 1,644 · RMSE 2,800 — pooled, both hold-out years".
B-roll/animation: three streams (outages, device counts, weather) flowing into one pipe; a timeline where each hold-out year keeps only its three prior years shaded as training; the two bars growing side by side.

## 2:15-3:00 — Live demo (real screencast, no mockups)
VO: "This is the actual app. Replay mode first: the back-to-back atmospheric river that hit February 4-5, 2024. On the evening of February 4, the model had the next day ranked 2nd of the whole year's outlooks, and at the storm's peak 28,382 customers went dark. The model's forecast plays out against what really happened. Next to it, the county's device-count list: ZIP codes ranked by measured counts of residents on powered medical equipment — Union City's 94587 tops that list with 473 — so when a storm day is called, that list is where to look first. Now the live side: tomorrow's 48-hour forecast pulled from NOAA weather. On a calm day the list is quiet. On a storm day it tells a planner which five neighborhoods to check first."
On-screen: "REPLAY · issued Feb 3-4, 2024" mode badge → caption "issued Feb 4 · rank 2 of the year → Feb 5: 28,382 out at peak" → playback slider running → ZIP bars populating top-down → toggle "LIVE · next 48h" → hover card "94587 — 473 devices".
B-roll: clean screen recording at 100% zoom, cursor deliberate; keep clicks slower than feels natural so judges can follow.

## 3:00-3:35 — Safety and honesty
VO: "What this doesn't do matters too. There's no personal data anywhere — everything is an aggregate ZIP count, and HHS masks small counts, which I keep. The output is advisory, for planners on shift — never an instruction to any resident. And a calm forecast never means you're safe: medical registries undercount, and I'd rather over-warn than false-clear. The scoreboard is public too: every storm day the model missed is listed with its reason — 2025 was the harder year, after a grid-hardening change. I also document what I can't explain. ZIP 94588 is missing from the public table, probably rolled into a parent ZIP — it's written up, not patched over. And the PSPS events sit inside the weather signal; the paper states that limitation instead of hiding it."
On-screen: "No personal data — aggregate counts only" → "Advisory only" → "A clear forecast is NOT an all-clear" → "Every missed storm day: listed + reason · 2025 = harder year" → "ZIP 94588: absent from public table — documented" → "Limit: PSPS inside the weather signal".
B-roll: the safety panel of the app scrolled slowly; one shot of the limitations section of the PDF.

## 3:35-4:00 — Next steps and the ask
VO: "It already travels: the same pipeline, zero re-tuning, three more counties — and every single one beat climatology, up to 70 percent at the top-30 cut. Next: monthly emPOWER refresh, PSPS as its own signal, the four-county core across the region. Planners — what would this list need to say to earn a spot in your shift briefing? Tell me, and I'll build it."
On-screen: "generalized: 3 more counties · zero re-tuning" → "top-30 catch — Sonoma 70% · Santa Clara 65% · Contra Costa 50% · climatology ≈ 0%" → "Next: monthly refresh · PSPS as a signal · scale the 4-county core" → contact line → "Outage Ahead — Alameda County".
B-roll: wide shot of the neighborhood at dusk, the concentrator steady, end card over it.

---
Delivery notes
- Re-verify every number against `report/metrics.json` the morning of recording; re-record the metric beat if anything changed.
- Demo beat: record at 1920x1080, close every other app, clip restarts allowed per click but VO recorded continuous.
- Total VO checked with a stopwatch: target 3:50 with demo-run slop inside the 2:15-3:00 window, not at the end.
- Captions: judge-readable at 360p preview; nothing important below the midline of the frame.
- Ends on the neighbor's house, not on you — the user of the tool is the county planner; the reason is the ZIP code behind you.
