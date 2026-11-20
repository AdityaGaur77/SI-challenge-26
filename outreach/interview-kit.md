# Outreach and review kit (Phase 4.2 / 4.3)

Everything here is prepared for the student to send. The agent does not contact anyone.
The verified recipient list with one custom email each is `outreach/outreach_list.md`;
this file holds the attachments and the protocol that go with those emails.

Project name: **Outage Ahead** (earlier drafts said "Outage Watch" - corrected everywhere).

---

## 1. One-page brief for planners (attach or paste)

**Outage Ahead - a next-day outage watchlist for Alameda County**

I am a senior at Foothill High School in Pleasanton. I built a tool that answers one
shift-briefing question: **which neighborhoods do we check first, starting at dawn?**

It has two separate halves, and they are never mixed:

- **When.** Every evening, a gradient-boosted model forecasts tomorrow's county-wide
  outage peak from public weather and the public DOE/ORNL EAGLE-I outage archive.
  On a rolling two-year hold-out (2024-2025, 11 storm days at 10,000+ customers), its
  top-30 watchlist caught **36%** of storm days (27% at top-10), against **9.1%** for
  month-of-year climatology and **27%** for "yesterday was bad" persistence.
  Mean absolute error is **1,644 customers** on a median day of 795.
- **Where.** A standing list of the county's 48 ZIP codes ranked by HHS emPOWER's
  published count of Medicare residents who depend on powered medical equipment:
  **9,447 devices county-wide, 9,194 visible at ZIP level, 1,808 home oxygen.**
  The top five are Union City 94587 (473), Hayward 94544 (456), Hayward 94541 (424),
  Alameda 94501 (404), San Leandro 94577 (403). This list is **measured demand**, not
  predicted risk, and it does not change day to day.

**What it is not.** It does not predict a specific person's outage, it does not contact
residents, and it is not a substitute for official alerts. A calm forecast never means
"safe". The hold-out scores above assume perfect weather; re-running on the forecast
that actually existed the evening before gives **27% at 1-3 nights and 18% at 5 nights**,
so live performance will be lower than the headline.

**What I am asking.** Fifteen minutes of your judgment, not an endorsement. Does a ranked
ZIP list fit how you actually task welfare checks and generator staging? What would make
it trustworthy enough for a drill? What would make you reject it?

**Data and safety.** Public, aggregated data only: EAGLE-I (DOE/ORNL), HHS emPOWER
(de-identified ZIP counts, HHS masking preserved), NOAA via Open-Meteo. No names, no
addresses, no account data, nothing stored about individuals. The tool is advisory; all
life-safety decisions stay in official channels.

**Honest limits, stated up front.** 11 hold-out events is a small sample (each event is
9 points). Two of the 11 are PG&E Public Safety Power Shutoff days, which are deliberate
utility decisions, not weather. 2025's grid hardening cut outages for the same weather by
roughly 2-4x, and the app shows that drift. One Pleasanton ZIP (94588) is absent from the
public emPOWER table; it is documented, not patched.

---

## 2. Five-question feedback form (planners)

Please answer in a sentence or two each. Nothing you say will be quoted without your
written permission.

1. Does the ranked ZIP list match the order in which you would actually check
   neighborhoods? Where does it differ, and why?
2. What would you need to see before trusting the next-day forecast in a shift briefing?
3. Which number on the page is most likely to be misread, and what should replace it?
4. What is missing that would make this unusable in a real event?
5. Would you use it in a drill? If yes, what would you need first; if no, what kills it?

Optional: name / role / organization (only if you want to be acknowledged).

---

## 3. Usability test protocol (3 tasks, 3-5 people, 10 minutes each)

**Who:** 3-5 people who are not the student and have never seen the app. Planners are
ideal; classmates are acceptable for finding interface confusion, not for domain feedback.

**Setup:** laptop with the app open in Replay mode, one chosen county and year, a timer,
and the record sheet below. Read this aloud: "This is a student project. There are no
wrong answers. I am testing the interface, not you. Please think aloud. You can stop at
any time; nothing is recorded about you."

**Task 1 - read the call (2 min).** "Show me tomorrow's risk level and expected peak.
Tell me in your own words what the badge and the number mean."
Success: finds the badge and says it is a forecast, not a guarantee.

**Task 2 - use the where list (3 min).** "Find the top three ZIP codes and tell me what
the ranking is based on." Success: names three ZIPs and says "measured device counts",
not "predicted risk".

**Task 3 - make a decision (4 min).** "Pick a flagged day. Would you pre-stage resources?
Name one reason for your answer and one limit of the tool." Success: uses the forecast
plus a stated limit (misses, PSPS, drift, or small sample).

**Record sheet (one row per person):**

| Person | Task 1 | Task 2 | Task 3 | Where they hesitated | Exact words worth keeping |
|---|---|---|---|---|---|
| P1 |  |  |  |  |  |
| P2 |  |  |  |  |  |
| P3 |  |  |  |  |  |
| P4 |  |  |  |  |  |
| P5 |  |  |  |  |  |

**What changed after the test (fill in honestly):**

| Confusion found | Change made | Re-tested? |
|---|---|---|
|  |  |  |

---

## 4. Technical reviewer request (utility engineer, forecaster, or professor)

Subject: 15 minutes on a student outage-forecast validation?

> Dear [Name],
>
> I am a high-school senior in Pleasanton, California. For the Presidential SI Challenge
> I built a next-day county outage forecast paired with a measured ZIP-level list of
> residents on powered medical equipment, using only public data (EAGLE-I, HHS emPOWER,
> NOAA/Open-Meteo). The hold-out design, calibration failure, baselines, and known misses
> are all documented; I am not claiming production readiness.
>
> I would value 15 minutes of technical criticism on three things: (1) whether the
> event-catch metric and the 11-event sample are honest, (2) whether the perfect-weather
> hold-out and the archived-forecast re-run are described correctly, and (3) what you
> would test first if this were yours. I can send a two-page summary and the repository.
>
> Thank you for considering it.
>
> [Name], Foothill High School, Pleasanton CA

**Five technical questions to bring:** Is the event threshold (10,000 customers) the
right one? Is pooled-by-events the right headline, or per-fold means? Does the
perfect-weather/real-forecast split overstate or understate live skill? Is the
false-alarm side (73% of top-30 flags have no 5,000+ event) acceptable for a planner?
What would make the four-county transfer test stronger?

---

## 5. Reply log - rules

Record every reply in `outreach/replies.md` with **date, person, channel, exact words,
and whether written permission to quote was given**. A reply without permission is
summarized, not quoted. If nobody replies, the PDF says exactly that (section 6).

Never write that an interview happened if it did not. Never ask anyone to say more than
they believe.

---

## 6. If nobody replies (4.3) - exact wording for the PDF

Fill the counts and dates; do not soften them:

> Outreach: between [start date] and [end date], I emailed [N] emergency-management
> planners, [M] technical reviewers, and [K] community organizations, each with a
> one-page brief and a five-question form. [R] replied. [If R > 0: "Their feedback is
> summarized in the references; quotes appear only with written permission."] No
> interview or endorsement is claimed beyond those replies.

This paragraph replaces any sentence that implies feedback the project did not receive.

---

## 7. What the tool will and will not do (for any audience)

- Uses only public, aggregated data; keeps no personal records; never contacts residents.
- Advisory only; officials make every life-safety decision through official channels.
- Quotes measured catch rates and ranks, never raw probabilities (calibration failed).
- Publishes its misses, its false-alarm rate, and its drift warning.
