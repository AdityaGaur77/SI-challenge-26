# Outage Ahead — study guide for the finals ("what would I say if asked")

Written for Aditya, not for the judges. Everything here is true at the time it was written
(Nov 13, 2026). The Part C story choice (Dec 1) may change §0 and the numbers in §3 — each
spot is marked `[PART C]`. If a number here ever disagrees with the current DECISIONS.md,
DECISIONS wins, and study guide needs a sweep.

**Update 2026-12-01.** The project is now framed as a triage layer / briefing budget (Part C,
2026-11-19). Current headline: four counties, ten-day budget, **42% vs 18%** for the warning feed
(`report/fairtest.json`); coverage is 16 counties, **5 measured / 11 baseline level**
(`report/county_packs.md`). The 36% / 55% figures below are the earlier Alameda-first record. Q61-Q70
in §3 cover the 16-county expansion.

---

## §0 The whole project in one breath (the one sentence to memorize)

"I built a tool that reads tomorrow's weather and tells an emergency manager *when* the grid is
likely to get big (evening forecast of county customers out, with a failure-tolerant, ranked
watchlist) and *where* to look first — by paired with a hard count of people who cannot survive
a long outage (HHS emPOWER) — and I can defend every number in it, including the ones that don't
make me look good."

Numbers you will be asked to know:

- **9,447** power-dependent devices, **1,808** home-oxygen users (county layer, HHS emPOWER)
- **36%** of held-back storm days caught at top-30 with *perfect weather* (an upper bound)
- **55% vs logistic regression 58%** — with real as-issued forecasts, the model does NOT beat a
  plain logistic regression at equal budget
- **73%** of a warning year's big storms sit in the model's top-third of warning days (Spearman
  0.34, CI [0.10, 0.56])
- Model's size estimate on warning days is **34% closer** to reality than the warning-day average
  (5,514 vs 8,411 customers error)
- **9 of 11** hold-out storm days are wind-driven; the model is blind to 2 calm ones
- Threshold: **10,000 customers out**; training years 2021–2025; folds 2024←2021–23, 2025←2022–24

`[PART C]` Story choice: Story 2 ("warnings say when, the model says how big and how bad") is
the leading candidate given the evidence; Story 1 is FALSE (pre-registered decision rule, decided
Nov 12). If Part C flips to Story 3, the one-breath sentence and §5–§7 flip too.

---

## §1 Map: what you decided, what the tools built, what you checked

| Area | Aditya (the student) | Tools/agents built | Aditya checked |
|---|---|---|---|
| Problem framing | chose outages near home (Alameda County), chose "when + where" split | drafted research plans | removing the unconfirmed neighbor story; checking every number's meaning |
| Public data | chose sources/terms allowed for a school project; verified each | pulled EAGLE-I national files, emPOWER API, Open-Meteo weather | row counts, spot-checked files, the era break in 2023 |
| Model | chose target (≥10,000), era-anchored folds, threshold never re-tuned, kill rule | wrote `src/model.py`, features, folds, catch metrics, explanations | ablations: alert-leak found and fixed, PSPS head tested-failed, quantile size-ranges failed, probability quotes removed |
| Evaluation | chose the evaluation bar: equal flag budgets, real forecasts, bootstrap CIs, one final pass | fair-test harness (`src/fairtest.py`) | ran it; read the numbers; Story 1 is false — recorded, not hidden |
| Safety | decided plain-language limits, no resident-facing tool, no false alarms without cost | drafted Safety section; NIST RMF mapping | cut Safety to strongest points |
| PDF / video | chose judge-readable story, 10-page limit, 12pt minimum | `src/build_pdf.py` + Typst-like build | final_check.py; font size; page count |
| Judge reviews | decided to run independent agents as fresh judges | — | admits every miss; fixes |
| Outreach | chose planner audience; drafted 28 emails | — | NOT sent yet; no replies yet |
| Your Learning | **you** write this — no tool may do it | n/a | n/a |

---

## §2 The seven-part explanation (each part with the reason)

### 1. Problem
Why outages, why here, why now: storms take out the Bay Area regularly; PG&E gets a lot.
The project never claims the tool replaces PG&E; it *triages* tonight's risk for a planner.
Hook: the real Feb 4-5, 2024 storm (28,382 Alameda customers out at the peak). The earlier neighbor
story was removed because it was unconfirmed and had no consent.

### 2. Data
- **EAGLE-I** (US Dept. of Energy / ORNL): county-level customers out, 15-minute snapshots.
  Honest limits: county-only, per-utility coverage changed ~2023, `sum` column rename in 2023.
- **HHS emPOWER**: de-identified Medicare lives by ZIP — devices (DME), home oxygen. The
  `WHERE` half of the project.
- **Open-Meteo** (gridded model data, not station readings; archive = reanalysis, forecast = its default model blend; no NOAA model is requested): three-point tripod weather; forecast used for live mode; observed
  used for training; **real previous-runs forecast used for the fair test**.
- No private data. No PII. Everything public or permissioned.

### 3. Model
- One county (Alameda), first; then pooled on 16 pre-registered PG&E counties.
- Features: gust, rain, dry-streak, wet-soil × gust, wind-against-dry-fuel, season/day-of-week.
- Era-anchored folds: 2024←2021–23, 2025←2022–24; training never sees the test year.
- Watchlist = impact-ranked (regression head). Detection layer cross-checks with classifiers.
- Perfect-weather design decisions documented and overridden where the data disagrees.

### 4. Evaluation (the part most finals skip)
- Budgets of **flagged days/county-year**: 10, 15, 30, 50 — every method compared at the same
  budget.
- **Real as-issued forecasts** for the test rows (the storm season question, not the history
  question).
- **Failure is honest**: the model does not beat logistic regression (2024, k=30: 55% vs 58%; at ten days across both years 42% vs 40%). The pooled model missed its +10-point bar and is "tested and not adopted". Said out loud.
- Where the model *is* honestly better: rank-order of warning days + tighter size estimates.
  Measured, with a bootstrap CI that excludes 0 (0.34 [0.10, 0.56] in 2024).
- 2025 four-county figures are known-labeled. New — truly clean — test is the 12 added counties.

### 5. Safety
No resident-facing pings; human planner stays in control; ZIP lists are measured counts (not
predictions); probability quotes were removed because calibration FAILED; alert-fatigue view is
published (240 flag-days: 27% useful); tool use is limited to planning triage, not enforcement.

### 6. Learning
Your words only. Real material: the ZIP claim (tri-Valley showed as Hayward — actually Hayward/
Union City), the weather leak in the alert-known feature, the probability quotes that failed
calibration, the PSPS head that lost to the hand rule, the perfect-weather asterisk. The errors
are the *evidence* of how the project learned honesty.

### 7. Next steps
Real ones: (1) multi-county pooled model ships (if B7 wins); (2) same-day Cal OES feed wired
into the live log (done, Dec 1 planner needs it approved); (3) sub-county outage feeds would
need an open circuit-level public dataset; (4) battery-backup thresholds need a cited source;
(5) Spanish translation verified by a native speaker before any public use.

---

## §3 Questions a judge will actually ask, with short true answers

(Where `[PART C]` appears, the answer changes once the story is chosen — check the final version
n=part C week.)

**Q1. What did you build, in one sentence?**
A forecast + a public-data targeting tool: it predicts tomorrow's storm-risk in Alameda (and 15
other PG&E counties) and points responders to the ZIPs with the most electricity-dependent
medical lives.

**Q2. Who is it for?**
One person: a county emergency planner — Alameda County OES (or its peer at PG&E's publics).

**Q3. Why not just watch the weather alerts?**
(Situation) Warnings say *a storm may happen*; they don't say *how big* it will be, *which part* of
the county to triage first, or whether the wind is the dangerous kind. (Finding) In the fair test,
watches caught only 11 of 33 storm days at k=30 with real forecasts (33%), while ranking by the
model inside warning days caught the worst third of the 11 warning-day storm days 73% of the time —
with tighter (~34% closer) size estimates. The pair (warnings + model ordering) beat warnings
alone: +24pp (CI 9–39). So: not "instead of" but "on top of".

**Q4. What did *you* do yourself vs what did the AI tools do?**
I chose the question, the counties, the target, the honesty rules to survive bugs and the
same-day visual risk, the outreach approach, and every kill/keep call at the gates. The tools
built the analysis under my direction; every result file, claim, and test in the repo is one I
ran or inspected. Every number traces to a script-written report. `[PART C]` Story decision is
mine (Dec 1).

**Q5. Why did your first headline number sound low?**
Because we changed the question from "how often is the model right?" to "how often does it beat
a rule a planner already has, at the same number of flag days, using forecasts the planner will
actually see?" Early numbers came from perfect weather; the fair test is lower and honest. 27–36%
under perfect conditions drops to 55% vs 33% warnings under real forecasts... (check §0).

**Q6. Where does it fail?**
Calm-weather giant events (grid operations, heat load) — 2 of 11 hold-out storms had no wind;
model is blind to those. 2025's grid hardening made storms produce fewer outages than the model
trained on. The PSPS days that aren't weather-predictable. County coverage gaps in EAGLE-I.
Warnings-only link needs a live outage feed approval.

**Q7. What would a planner do differently tomorrow?**
Tonight: look at the watchlist only if the PDF says the planner owns it. Realistically: do one
table read (model vs warnings vs gust at equal budget) before any alert fatigue discussion — the
"27% useful" side note tells the planner how many false alarms they're accepting, and the ZIP
list tells them whom to visit *first* (9,447 devices, 1,808 oxygen-dependent people).

**Q8. What's the single most convincing sentence in the project?**
`[PART C]` "Ranked inside official warnings, the model's worst days hold the biggest outages —
73% of warning-day storms sat in the top third in 2024 — and that lets a planner pre-position
generators to the right places before dispatching anyone."

**Q9. What did the model NOT beat?**
Logistic regression (−3pp, p = 1.0). A plain gust-50 rule at rare budgets in 2025 (71% vs 65%).
That's why Story 1 is dead — and why this project doesn't claim the model wins outright.

**Q10. Why Alameda?**
Home. The ZIP list is most useful for the county I live in. Also, EAGLE-I coverage of PG&E is good there.

**Q11. How many storm days are we talking about?**
33 (2024), 17 (2025) — four counties. n is small; every number carries a range. That's why
nothing is quoted as a probability and every strong baseline is in the same table.

**Q12. Why did you cut 2023?**
The EAGLE-I filing changed in 2023 (column rename; added rows). A year whose recording changed
vs its neighbors cannot honestly join either training window or headline.

**Q13. Why 10,000 customers?**
It's ~1% of Alameda's tracked customers and correlates with "big enough to matter to a planner".
It was never re-tuned; the 5,000 sensitivity check exists but stays out of judge-facing copy.

**Q14. What is a "fold"? Why 2021–23 for 2024, 2022–24 for 2025?**
Era-anchored training windows match the reporting regime of the test year. A 2023-style change
was too close; strict closeness rules apply in both folds.

**Q15. What is a "warning day"?**
Days when the NWS issued a watch/warning/advisory (wind/red-flag/fire-weather/severe
thunderstorm) covering the next day at issue time, in pre-registered zones.

**Q16. What is a bootstrap CI?**
Resample the event days 10,000 times; take the 2.5–97.5th percentile of the statistic. It
answers "how wobbly is the estimate given only 17–33 events" honestly.

**Q17. What is a paired McNemar test?**
Compare the two methods' disagreements on the same days; exact two-sided binomial test on the
discordant pairs. It answers "is a difference of X events real or luck?"

**Q18. What does "not calibrated" mean?**
The model's alert score is not a probability you can book a doctor's visit on. Training showed
p≥0.9 days were storms just 2 of 8 times; so probabilities were removed.

**Q19. What would the model need to actually win?**
More storms. More years of post-hardening data, more counties, and actual circuit-level
data or a label for outage cause. Also: a rewrite with monotone + simple families beat the frozen
HGB on nothing — it tied.

**Q20. What is the pair product?**
Warnings say WHEN (every warning day flagged, ordered by model score); model fills the remaining
flag budget with its best non-warning days. At k=30 it caught 19/33 in 2024; at k=10–15 it is
worse than the model alone (warning-first starves the tight budget) — documented, not hidden.

**Q21. Is the opening story about a real neighbor?**
No. The opening is the real 4-5 February 2024 storm (28,382 Alameda customers out at the peak). An earlier
draft used a neighbor; it was unconfirmed and had no consent, so it was removed. Never say it happened.

**Q22. Where did the ZIP list come from?**
Measured HHS emPOWER counts of electricity-dependent devices, per ZIP — 48 public ZIPs, 9,194
ZIP-visible devices (county total 9,447, of which the ~253 gap is HHS masking). Not predictions.

**Q23. Why does the app still exist if the model doesn't win?**
Because the planner tool is honest where complexity wins: the model adds ranking inside warnings;
the ZIP map tells everyone where the devices are. The app is a decision aid, not a predictor of
truth. `[PART C]` If Story 3 wins, the app becomes the centerpiece (best available rule joined
to the emPOWER counts).

**Q24. How do you know the weather data is honest?**
Three grid points per county. The four headline counties use hand-picked points; the 16-county test uses a
fixed rule around the county's internal point. It is gridded model data, not station readings.
Previous-runs archive for the test rows (`_previous_day1`), observed in training (stated limit).

**Q25. What changes live prediction vs backtest?**
Live covers only "right now and tomorrow": outage counts through the last recorded snapshot,
forecast weather for tomorrow. Backtests used observed weather = an upper bound. The live log is the
*only* untouched test; it's running (`data/live_log/`), Nov 12 onward.

**Q26. How do outage counts tie to medical risk?**
They don't directly — power-dependent devices are not equally used by storm outages; emPOWER
counts are the honest proxy for prevalence; actual risk at a ZIP is never claimed.

**Q27. How many ZIPs does the tool track?**
48 Alameda County ZIPs with tight masking rules; 9,194 devices/1,756 oxygen/272,791 Medicare.

**Q28. Why 9,194 vs 9,447?**
County file shows 9,447; ZIP-visible sum is 9,194 because HHS suppresses counts of 1–10 (prints
11) and masks some geography. Both numbers are true for their layer; they never mix.

**Q29. What does the "alert score" mean instead of probability?**
A relative rank among days. 100% isn't certainty, and 0% isn't safety.

**Q30. If I give you tomorrow's weather exactly, what do you get?**
The perfect-weather number applies: 36% top-30 Alameda (2024+2025, 11 events) — but that's an
upper bound, not the expectation.

**Q31. Why only one county in the core tool?**
Alameda is home, and its data and emPOWER base are what let a real planner use it today. 15
other PG&E counties join at the evidence layer through the fair test + LOCO (16 qualified).

**Q32. How did you validate the weather features?**
Per-day triplet max across the three points; gaps reindexed; holes marked NaN, not zero;
interpolation capped to 3 days.

**Q33. What is the dry streak and why does it matter?**
Days since last rain ≥1 mm. Dry vegetation + wind = PSPS-style risk. Tracked but never quoted
as calibrated probabilities.

**Q34. What is wet-soil?**
Dry-then-soaked antecedent rain; wind on saturated soil takes down trees more often. One of the
stronger features in ablations (in the model, unquantified publicly).

**Q35. Why is 2025 so hard?**
PG&E grid hardening reduced outages for the same weather (e.g., the Dec 2025 storm peaked at
6.7k — under the reporting threshold). The "near-miss" pool would rise if the threshold were 5k.

**Q36. Are you saying the model is useless?**
No. It ranks; it times; it sizes better than the warning-day average; it beats climatology
decisively and the gust rule on average. It's just not better than a line of code logistic.

**Q37. What did you learn about evaluation itself?**
Every good thing came from asking "what would break this?" — era breaks, leakage, selective
reporting, small-n overclaiming, confirmation by absence (never reporting a baseline you tied).

**Q38. What is the most honest sentence in your PDF?**
(Pick your own after final build — candidate: the "100% of storms that fail are grid-ops" miss
table, or "this beat nothing; it just told us what's true.")

**Q39. How often does the watchlist think there's a storm and one happens?**
Of 240 top-30 flag-days, 27% were storm days or ≥5,000-customer near-misses. 27% is the coin
in the planner's pocket.

**Q40. What kills this project if wrong?**
If the ZIP priorities mislead a planner away from a ZIP where an ambulance was actually needed;
or if a resident treats the alert score as an order; or if a human cancels a generator run on
"the model said no" and someone's oxygen dips.

**Q41. How is equity handled?**
Every ZIP gets its measured devices; no ZIP is"expected" to be worse because of income. The
audit surfaced actually-low device-per-beneficiary ZIPs (94613 cluster) — flagged for HHS, never
treated as rankings of risk.

**Q42. How was English phrasing chosen?**
Plain words; no jargon that isn't defined; judges who don't know data science should never need
a dictionary, and the Learning section (yours) is written by you.

**Q43. How was the Safety section built?**
Threat model first (misuse, false alarms, no control), then limits (PSPS ambiguity, calm giants),
then human control as the primary design choice, then the specifics that make it legible.

**Q44. What is the NIST RMF mapping?**
GOVERN / MAP / MEASURE / MANAGE mapped to practices this project actually does, not a checkbox.

**Q45. Why no chatbot / alerts to residents?**
The tool advises a trained human planner only; a resident-facing answer needs approvals and
accountability this project doesn't own; it was an explicit exclusion in WIN_PLAN v4.

**Q46. What is the single biggest risk in the model's validity?**
The 2023 reporting change and 2025 hardening waves — both undermine the training regime. Era
anchoring mitigates but cannot eliminate it. Respect is stated; claims are small.

**Q47. Why is truth tracked by day?**
A 15-minute archive by county is the only lower bound that's free and usable; snapshots, not
continuous streams; the snapshot wins are honest because they're one-directional (they can only
miss a storm between snapshots, never invent one).

**Q48. What's the Cal OES feed?**
State-run ArcGIS live feed of utility outage maps, updated ~15 min. It's the same-day scorer
for the live log. (Programmatic query verified Nov 12 — no auth.)

**Q49. How is the Spanish briefing handled?**
Marked as an unreviewed draft in every copy until a native Spanish reader checks it; English is
the controlling language. This is a user-side blocker, not a tool defect.

**Q50. What would win more points next round?**
A multi-year data share contract with PG&E or county circuit files; a validated battery-threshold
study for 8/12-hour outages; and a funded small-scale 5-county live trial with a county OES.

**Q51. What are you not allowed to do here?**
No probabilities presented as facts; no simulating interviews or outreach that never happened; no
changing the story after the judges see it; no adding features after freeze; no submitting; no
publicly posting a demo without the GitHub decision.

**Q52. What would make you kill the model shipped?**
The B7 result flips to logistic/gust beating the model at equal budget in clean counties — the
current candidate story holds iff B7 confirms. If B7 disappoints, Story 3 ships (and the tool
stays; only the claim changes).

**Q53. What are the exact n's?**
33 (2024), 17 (2025) for the four counties. 178 across the 16 qualified counties for both years.
Display every number with n beside it forever.

**Q54. If asked for the raw prediction files, what is there?**
`report/fairtest.json`, `report/b4_variants.json`, `report/one_model_16.json`,
`report/bay_stats.json`, `report/metrics.json` — all script-written; rebuilt with pytest green
(64 tests at last refresh).

**Q55. How is the "neighbor" case handled?**
Resolved. The unconfirmed neighbor story is removed. The PDF and video open with the real Feb 4-5, 2024
storm. A real, consented personal story is optional and only the student can add it.

**Q56. What is your own opinion of the model?**
Honest opinion goes in your Learning section. Tooling factually: it ranks seasonally and on
alertos, it does not generalize to storm-proofed systems.

**Q57. Describe a bug you found through testing.**
The alert-known feature counted alerts issued *after* the issue time — testing caught it, the
feature was fixed before it ever shipped in a headline. That's the pattern: verify, or it
doesn't count.

**Q58. Who would use this first real thing?**
County OES in a storm week; a PG&E public-affairs liaison who wants the early read; a local
newsroom building a live explainer.

**Q59. What did your team do vs collaborators?**
Solo entry, Standard Track, school = Foothill High. All interviews/meetings are with
professionals or officials who actually agreed — none exist yet. People asked = they exist,
listed in outreach files with sent-status.

**Q60. If this loses, what did you learn?**
That a rigorous, honest test of an unglamorous question (can the model beat a warning?) is
worth more than a flashy win — and the answer here is: not outright, but useful.

### 16-county expansion (added 2026-12-01; each answer names the file to check)

**Q61. Was the rule for the 16 counties fixed before you saw any result?**
Yes. The rule is written in `DECISIONS.md` (entry 2026-12-01, "PRE-REGISTERED"): same frozen design,
no re-tuning, which counties, what each card shows, and the label rule. It was committed (`56e6a4c`)
before the per-county numbers commit (`fbfacfc`). Check: `git log --oneline`. Do not claim more than
that: it is a written-in-advance rule, not an outside audit.

**Q62. Which 16 counties, and why those?**
The 16 that passed the B2 rule of 2026-11-12: at least 5 big days (>= 10,000 customers out) in
2024 + 2025 and usable EAGLE-I data in every year 2021-2025. List: `DECISIONS.md` (2026-12-01).
Counts: `report/b2_county_audit.json`. No county was added or dropped because of its score.

**Q63. Why are 11 of the 16 counties labeled "baseline level"?**
The label rule, fixed in advance: a county is "baseline level — rely on the official warning feed"
if its held-out k=30 catch is not above persistence, or it has fewer than 8 held-out events.
Result: 5 measured (Sacramento, San Mateo, Santa Clara, Santa Cruz, Sonoma) and 11 baseline level.
Many of the 11 simply have few events (for example Placer 4, Nevada 5). Check:
`report/county_packs.md`, label column.

**Q64. Alameda is baseline level. Why is it still in your headline?**
Two different tests. The headline pools four counties (50 held-out big days) at a ten-day budget
(42% vs 18% for the warning feed; `report/fairtest.json`). The county pack tests each county alone
with one uniform setup. Alameda alone has 11 events, catches 3 (27.3%, CI 0.0-54.5), and persistence
also gets 27.3%, so the rule labels it baseline level. The setups differ (the headline used three hand-picked weather points per county, the packs use three
rule-based points around the county centre; pooled vs single county), so the numbers are not expected to match (`report/county_packs.md`, cross-check).
The PDF already says Alameda is the weakest county. Do not say the headline is "Alameda's number".

**Q65. What does "persistence" mean?**
A baseline that flags the days that follow a bad day ("yesterday was bad"). It uses only yesterday's
outage count and no weather. If the model cannot beat it, the weather features add nothing at that
budget. Check: `README.md` honesty-rule table; `report/county_packs.md` persist columns.

**Q66. Why are the other 31 PG&E counties left out?**
By the B2 rule they had too few past outage days to measure (0-4 in 2024-25). They are named in the
app, not hidden. The rule did not bend for any score. Check: `DECISIONS.md` (2026-11-12 and
2026-12-01 entries); `report/b2_county_audit.json`.

**Q67. What does the confidence interval (CI) on a county's catch rate mean?**
It is a 95% bootstrap interval: resample that county's big days many times and see how much the
catch rate moves. With 4-18 events it is wide (Alameda 0.0-54.5%; Santa Clara 44.4-88.9%). It says
how unsure the number is. It does not say the model is 95% likely to be right. Check:
`report/county_packs.md` (CI columns and the note on method).

**Q68. Does "measured" mean the model works in those 5 counties?**
No. It means only that its k=30 catch was above persistence and it had at least 8 held-out events.
The CIs are still wide: for Sacramento the lower bound is 15.4% against persistence 19.2%, and for
Sonoma 20.0% against 40.0%. Say "above persistence in these held-out years", not "proven".
Check: `report/county_packs.md`. Also Sacramento's data mixes SMUD and PG&E customers (caveat column).

**Q69. Why does the warning baseline say n/a for 7 counties?**
Only the Bay Area (MTR) warning files from the Iowa Environmental Mesonet are cached. The other
offices were unreachable from this network, and the numbers are never faked. So the warning
baseline exists for 9 of 16 counties. Check: `DATA_CARD.md` (IEM row), `report/b7.md`
(warning-availability note), `report/county_packs.md` (n/a cells).

**Q70. Did the 16-county work change your headline or the B7 verdict?**
No. The pooled model is still "tested and not adopted" (+8.66 and +9.45 points over logistic, below
the pre-registered +10 bar; `report/b7.md`). The 16-county step is coverage with the frozen design,
not a new claim. Check: `DECISIONS.md` (2026-12-01, "Model").


---

## §4 Glossary (say it plainly)

- **County outage**: count of meters without power in a county at a moment; EAGLE-I publishes the max per 15 minutes.
- **Event day**: a day where the county outage peak reached ≥10,000.
- **Fold**: the years a model trains on vs which year it is tested on.
- **Catch / top-k**: of the fold's event days, how many were in the k highest-ranked days.
- **Bootstrap CI**: honest range around a small-n number; 10,000 resamples; middle 95%.
- **Pair (product)**: warning (the WHEN) + model (the how-big/how-bad) as one workflow.
- **LOCO**: leave-one-county-out CV — the model never saw the tested county.
- **Era anchoring**: train on the 3 reporting-comparable years immediately before the test.

---

## §5 What changes after Part C (explicit list)

1. The one-breath §0 sentence — rewrite to the winning story.
2. §3 Q3/Q8/Q52/Q55 — swap framing paragraphs.
3. Video script opening (person/scene/storm — real consent only).
4. PDF Summary (currently stale; rebuilt in Part E).
5. Claims audit (every judge-facing sentence re-checked).
6. App: warning-first tab if Story 2 (or plain tool + counts if Story 3).

## §6 What must NOT change by Part C

- The kill rule, era anchoring, real-forecast labeling, honest misses, no-probability stance,
  n beside every number, the 9,447-vs-9,194 layer rule.
- The claims-check pipeline and its green gate.
- The neighbor honesty: no consent, no story — the neighbor hook is removed; never say "it happened anyway".

---

## §7 The exam drill

Say §0 out loud every morning for a week. Then the §3 list without reading. Then re-derive:
33 events and where they came from (8/5/10/10 in 2024; 3/8/10/5 in 2025 minus the 4 original
counties … wait: using `report/bay_stats.json`, 2024 events by county: alameda 8, contracosta 5,
santaclara 10, sonoma 10 = 33; 2025: 3/1/8/5 = 17), and what `report/fairtest.json` says.
If you can do that without notes, you know this project better than the judges will.

**Q71. Is "42% with ten flags" something a planner could have used live?**
No. The ten days are the year's ten highest scores, ranked after the year ends, with the same rule for every baseline. The fixed-in-advance check (`report/prospective.md`, pre-registered in DECISIONS) takes the alert line from the training years only: four headline counties 22 of 50 (44%, Wilson 31%-58%) on 87 flags vs 21 of 50 after the fact; 16 counties 65 of 177 (37%) on 380 flags vs 60 after the fact. The app's Low/Moderate/High cut-offs are a different line and are not scored.

