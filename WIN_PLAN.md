# Outage Ahead: final plan

Version 4, November 12, 2026. This replaces version 3. It is the one plan for all work that is left. Read it from start to end before you start.

Read these first: `MEMORY.md`, `STATUS.md`, `DECISIONS.md`, `report/claims.md`.

## 0. Hard limits and dates

Contest limits. None can move.

- Register by December 18, 2026, 5:00 p.m. Eastern.
- Submit by December 23, 2026, 5:00 p.m. Eastern.
- PDF: 10 pages maximum plus a title page, 12-point font or larger, 30 MB maximum.
- Video: 4 minutes maximum, 300 MB maximum, link opens with no password.
- All content original, made after August 1, 2026. Cite every tool and source. No invented data. No presenting another's work as your own.

Internal dates.

| Date | Gate |
|---|---|
| November 14 | Part A done: daily log runs each day, truth source found, protocol for Part B written |
| November 24 | Part B done: the fair test and the model push |
| December 1 | Part C done: the story is chosen from the evidence |
| December 5 | FEATURE FREEZE. No new model or app work after this day |
| December 12 | PDF final. Judge reviews passed. Video script final |
| December 16 | Video recorded. All checks green |
| December 19 | Submit. Four days of margin |

## 1. Where the project stands (checked November 12)

### What is good

- 45 tests pass. I ran them.
- Phases 1, 2, and 3 of version 3 are built: pooled 4-county statistics, duration labels, real-forecast test, lead time, strong baselines, calibration test, signal ablations, PSPS test, explanations, the app upgrades, the briefing, the census audit, the one-command county run, the release pack, and the claim audit.
- The false ZIP claim is gone from the PDF. The perfect-weather limit is stated.
- Failed ideas were killed by rule and written down: probability quotes, size ranges, recency weights, the PSPS head. This is strong evidence of honest work.

### What is not good. Seven problems.

**N1. The AI has no proven edge under real conditions. This is the main risk.**
- Alameda, real forecasts, top-30: model 27%, persistence 27% (`report/realforecast.json`). A tie.
- Alameda, official weather warnings on the issue day: 36%. A tie with the model's perfect-weather number (`report/baselines.json`).
- A plain rule "gust of 50 km/h or more" caught 7 of 11, with about 50 flagged days per year. The model's top-30 list caught 4 of 11 with 15 flagged days per year. These use different numbers of flags, so nobody knows yet which is better at an equal number.
- Logistic regression ties or beats the trees.
- The one clear win is pooled over 4 counties: 64% against 38% for persistence, p = 0.007 (`report/bay_stats.json`). But that test used perfect weather, and it did not include the strong baselines.
- Duration: the model beats persistence only a little (9 against 7 of 107). On customer-hours, persistence wins.
- A judge who asks "why not just watch the weather alerts?" has no answer today. SI Solution is 20 points and Use and Validation is 10.

**N2. The PDF is behind the evidence, and it reports selectively.**
- The Summary still leads with "36% of the 11 storm days". The 50-event result is not in the PDF.
- The strong baselines (warnings, gust rule, logistic regression) are not in the PDF. The PDF compares only with the two weak baselines. Leaving out a baseline that ties you is not honest reporting.
- Page 5 says the watchlist "still catches about a third of storm days five nights out". That is the perfect-weather number. With real forecasts, five nights out equals climatology (18%).
- Next Steps lists PSPS as future work. It was tested and it failed. Items 3 and 4 are partly done.
- Internal labels leak into the text: "item 2.1", "the 3.2 audit".
- The title page says "Presidential AI Challenge". The official name is now "Presidential SI Challenge".
- Two placeholders are open: Team Leader and video link.
- Reference 10 names a public repository that does not exist.
- The PDF is exactly at the page limit. There is no slack.
- The body is heavy with terms a general judge does not know: "era-anchored", "gradient-boosted heads", "pinball loss", "Brier".
- Safety takes about 2.5 pages for 10 points. The Solution has 20 points and needs the space.

**N3. The Learning section is not the student's.**
- It is written in the first person ("Three things changed how I think", "my tests spy on...") by an AI tool.
- The only notice of AI help is one line in reference 15. It names one tool. More than one AI tool was used (the coding agent, and Claude for research and review).
- The rules ask what each member learned, what the Team Leader did, and how outputs were verified. The Team Leader part is missing.

**N4. The live prediction log has one entry.**
- `data\live_log\` holds only the forecast for November 12. The daily run was never approved. Each day without a run is lost proof.
- No source of same-day outage counts is verified, so nothing can be scored.

**N5. No real person is in the project.**
- `outreach\replies.md` is empty. The emails are not sent. No usability test is done.

**N6. The story is not settled.**
- The Summary opens on a neighbor with an oxygen machine and on PSPS. The neighbor is not confirmed. The PSPS model failed. 2 of 11 storm days were PSPS days.

**N7. Open checks from version 3.**
- Battery life source for the duration threshold.
- Sub-county outage feed and the snapshot collector.
- `STUDY_GUIDE.md` and the practice questions.
- Judge reviews, video, regional-round pack, final checks.

## 2. Rules for how you work

1. Every number in any judge-facing text comes from a file that a script wrote.
2. Items marked VERIFY name a source nobody has checked. Check it exists, covers the years, and allows the use, before you build.
3. Write the test protocol in `DECISIONS.md` before you look at any result. Do not pick a cut, a threshold, or a county list because the number looks better. Report every county and year you run.
4. Kill rule: an idea that does not beat the baselines on held-out data does not ship. Record it as tested and failed.
5. Tag the working state before each part. A broken experiment must never block submission.
6. Tests and `src/stress.py` stay green. Add tests for each new label, feature, and join.
7. Keep `STATUS.md`, `DECISIONS.md`, `MEMORY.md`, `README.md`, `MODEL_CARD.md`, and `report/claims.md` current.
8. Do not send email, publish, register, or submit. Prepare, then put it on the user's list.
9. Never write the student's learning section. Never write that an interview or test with people happened if it did not.
10. Plain words in all judge-facing text.

## 3. Part A: start today (by November 14)

### A1. Daily log, every day
- Ask the user to approve the scheduled run (section 7). Until approved, tell the user each day that a day was lost.
- Log all four counties, not only Alameda.
- Log three things side by side for each day: the model's flag, the official-warning flag, and the gust-rule flag. Then the live log is a fair test too.

### A2. Truth source for the log
- VERIFY a public source of same-day county outage counts and its terms. Candidates: the utility's public outage page, a state emergency data feed, EAGLE-I current data.
- If one exists, save a snapshot on a schedule and build the scorer.
- If the same source gives areas below county level, save those too. Six weeks cannot train a model, but it can show where a real storm hit.
- If no source exists, keep logging and say in the PDF that scoring waits for the yearly EAGLE-I file.

### A3. Pre-register Part B
- Write the full protocol for Part B in `DECISIONS.md` and commit it before any Part B run. Include: the counties, the years, the flag budgets, the baselines, the one final test set, and the rule for choosing the final model.

## 4. Part B: prove the edge, or find the truth (by November 24)

### B1. The fair test
One table decides the story. Build it first.
- Counties: the four now. Add more in B2.
- Weather: real as-issued forecasts for the test rows.
- Methods, all on the same days: the model watchlist, official warnings known at issue time, the gust rule, logistic regression, persistence, climatology.
- Equal budget: compare every method at the same number of flagged days per year. Do this at several budgets (for example 10, 15, 30, 50 per year) and draw one curve per method: storms caught against days flagged.
- Give ranges and a paired test for model against each strong baseline.

### B2. More data for the model
Three years of one county is too little. That is the likely reason simple rules tie the trees.
- Train one model on many counties. Start with every county in the utility's Northern California area. Go to all of California if it helps. Use the scaled target and the weather-point rule from `src/one_model.py`.
- Keep leave-one-county-out as a test.
- Report how many storm days the larger set gives.

### B3. Train on the kind of weather it will get
- The model trains on observed weather and is used with forecasts. Test training on archived forecasts where the archive allows, or on both.
- Add forecast-spread features if the archive gives more than one model run.

### B4. Simpler and steadier models
- Logistic regression did as well as the trees. Test a short list, fixed in A3: regularized logistic, small trees with monotone rules (more gust never lowers risk), and a blend.
- Add the alerts-known-at-issue feature, which gave one more catch in the ablation.

### B5. What the AI adds on top of a warning
A warning says a storm is coming. It does not say how big. Test whether the model does.
- On days with an official warning, does the model rank the bigger outage days higher? Report a rank measure and "of the warning days, the top third by model score held X% of the storm days".
- Test the pair as one product: flag when a warning is out, order and size by the model. Compare the pair with each alone at equal budget.
- Test size error on warning days: model against "the average outage on a warning day".

### B6. Duration, second try
- Re-test the long-outage label with the B2 model. More counties means many more long-outage days.
- VERIFY a source for backup battery life of home oxygen concentrators and ventilators, and set the hours from it. If none, keep 4, 8, and 12 and say why.

### B7. One final test, used once
- Hold back the year 2025, for all counties, from every Part B choice. Choose the final model on earlier years only.
- Run 2025 one time at the end. Report it as is.
- The live log is the second untouched test.
- Note: 2025 results for the four counties are already known from earlier work. Say so in the PDF. The new counties in B2 are the clean part of this test.

## 5. Part C: choose the story from the evidence (by December 1)

Pick the one that the B1 and B7 tables support. Do not pick first and then look for support.

- **Story 1: the model wins.** It beats warnings and the gust rule at equal budget with real forecasts. Headline: "catches more storms for the same number of watch days".
- **Story 2: the pair wins.** Warnings say when. The model says how big and how long, and puts the worst days first. Headline: "turns a general wind warning into a county outage size and a ranked watch list". I think this is the most likely result.
- **Story 3: no edge.** The model does not beat simple rules. Then the honest project is: "I tested whether AI beats what planners already have. It does not yet, here is the evidence, and here is the working tool built on the rule that does work, joined to the device counts." Keep every part of the tool. Lead with the rigor and the product.

Tell the user which story the evidence supports and show the table. The user decides.

Then settle the hook (N6): it must match the story. If the neighbor is not confirmed by December 1, use a real, cited local storm as the opening.

## 6. Part D: the product (by December 5)

- The app shows the chosen product from Part C. If Story 2, the live tab shows the warning status first and the model's size and rank second.
- The live tab shows the daily log: each past forecast and what happened.
- The briefing matches the chosen story. Spanish text stays marked as a draft until a Spanish reader checks it.
- One last pass on speed, phone layout, and the "what this cannot do" panel.
- Demo mode works with no internet. Record a backup demo video for live rounds.
- Freeze. Tag the state.

## 7. What only the user can do

Do the first four this week.

1. **Register.** Confirm the adult Team Leader and the permission forms. Give the Team Leader's name and school or group for the title page.
2. **Approve the daily scheduled run** of the prediction log.
3. **Send the outreach emails** in `outreach\outreach_list.md`. Read each one first.
4. **Say if the neighbor with the oxygen machine is real** and agrees to be described.
5. **Usability test** with 3 to 5 people. The agent prepares three tasks and a form. Write down what each person did and said.
6. **Write the Learning Achievements section yourself.** The agent gives you the questions the rules ask and a list of true events to draw from. The agent may fix grammar. It must stay your words.
7. **Read `STUDY_GUIDE.md` and practice the questions** until you can answer without notes.
8. **Decide** on a public repository and a hosted demo.
9. **Get a Spanish reader** to check the briefing, or the Spanish part is removed.
10. **Record the video.** You must be its subject and voice.
11. **Submit.**

## 8. Part E: the documents (December 1 to 16)

### E1. Rebuild the PDF around the chosen story
- Page budget: Summary 1, Objective 0.75, Solution 4, Safety 1.25, Learning 1.25, Next Steps 0.5, References 1. Leave a quarter page free.
- Summary leads with the Part B and B7 result, with its range, at equal budget, with real forecasts. Remove "36% of 11" as the headline. Alameda stays as the home-county close-up.
- One table shows every method, including the ones that tie or beat the model.
- The lead-time text uses real-forecast numbers. Perfect-weather numbers are labeled as an upper bound wherever they appear.
- Figures, five at most: the fair-test curve, the county table, the ZIP list or map, one app screen, the miss table.
- Remove internal labels ("item 2.1"). Remove or explain every technical term. Move method detail to one short box.
- Cut Safety to the strongest points: privacy, who the counts miss, human control, false alarms, the probability test that failed. The framework table goes to the repository.
- Next Steps lists only things that are truly not done.
- Fix the contest name to "Presidential SI Challenge 2026-27". Fill the Team Leader and video link. Fix or remove reference 10.
- Check the headings against the saved rules page in `research\raw\`. Answer each question the rules list under each heading. Add the Team Leader's role.

### E2. AI help, stated plainly
- In References and Acknowledgements: name every AI tool used and what each did. Include the coding agent and Claude.
- The Learning section (the student's own) says how the student directed the tools, checked their work, and what errors were found and fixed. The found errors (the ZIP claim, the weather leak, the probability quotes, the alert-feature leak) are the best true material.

### E3. Claim audit, again
- Re-run `src/claims_check.py`. Every sentence in the final PDF and script has a row and a proof.

### E4. Judge reviews
- Three fresh agents, each given only the PDF and the official scoring guide, each scoring every criterion and naming the weakest part.
- One more agent told to find any false, unproven, or selective claim.
- One more agent acting as a general reader: list every sentence it did not understand.
- Fix and repeat until no criterion is below 80% in any review.

### E5. Video
- Rewrite the script to the chosen story. Target 3:50.
- Beats: a person or a real storm, the gap, the tool, the proof at equal budget, the daily log (a forecast saved before the day), the limits, the ask.
- The rules ask that the video add things the PDF does not have. Use the live demo and the daily log for that.
- Prepare a shot list and a recording guide. Captions on. Readable at small size.
- Test the link in a private window, on a phone, and on a second computer.

### E6. Help the student own it
- `STUDY_GUIDE.md`: each part in plain words, with the reason for each choice.
- 60 likely judge questions with short true answers. Include: "Why not just watch the weather alerts?", "What did you do yourself?", "Why did your first number sound low?", "Where does it fail?", "What would a planner do differently tomorrow?"
- A one-page map: what the student decided, what the tools built, what the student checked.

### E7. Pack for the live rounds
- A slide outline, the backup demo video, and a "what I would add next" list from real findings.

### E8. Final checks
- PDF: pages, font size, file size, links, readable in black and white, no placeholder text.
- Video: length, size, link, captions.
- Every number matches its source on the final day.
- Fresh copy, one command, same numbers. All tests green.
- A list for the user of each form and field the submission site asks for. VERIFY this on the official site.

## 9. If time runs short

Cut from the bottom. Never cut the first group.

| Tier | Items |
|---|---|
| Must | A1, A3, B1, B5, B7, Part C, E1, E2, E3, E4, E5, E6, E8, all of section 7 |
| High | A2, B2, B4, Part D |
| Medium | B3, B6, E7 |

## 10. What stays out

- No chatbot and no alerts to residents.
- No deep learning model only to look advanced. Use one only if B2 gives enough data and it wins on held-out years.
- No Trailblazer Track.
- No index with hand-picked weights.
- No claim of use by any agency unless an agency used it.
- No new feature after December 5.

## 11. How this wins, by the scoring guide

| Criterion | Points | Today | After this plan |
|---|---|---|---|
| SI Solution | 20 | Solid tool, but no proven edge over a warning | A clear, tested statement of what the AI adds |
| Research and Accuracy | 15 | Deep, but the PDF leaves out the strong baselines | Fair test, real forecasts, one final held-back year, a live log |
| Process and Learning | 15 | Written by a tool | The student's own account, with real found-and-fixed errors |
| Objective and Relevance | 10 | No reply from any planner | Feedback and a usability test, if people answer |
| Safety | 10 | Strong, too long | Strong, in half the space |
| Use and Validation of SI Concepts | 10 | Strong | Same, in plain words |
| Originality | 10 | Forecast paired with device counts | Adds a warning-to-outage-size step and a public log of forecasts saved before the day |
| Video | 10 | Hook not settled | One true story that matches the tool |

## 12. Limits of this plan

- I ran the tests and read the built PDF text, the status files, and five result files. I did not run the app or re-run any experiment.
- I did not read `DECISIONS.md`, `report/claims.md`, or the video script in full.
- Part B may find no edge. The plan covers that case in Story 3.
- The dates are my estimates.
- No plan can make a win certain. About 2,500 projects entered last year.
