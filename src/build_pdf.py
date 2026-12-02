"""Build the challenge PDF from verified numbers. (pip install reportlab first)

  python src/build_pdf.py

Every number below is traceable. Headline comparison: report/fairtest.json (four counties,
both years, equal flag budget). Transfer test: report/b7.json. Sizing: fairtest b5. ZIP list:
report/zip_priority.csv. Live log: data/live_log/ and data/truth/.

Voice rules: 11th grade, first person, plain, uneven on purpose. No em-dashes. No "leverage",
"utilize", "robust". No triad lists, no "not X but Y" constructions, no closing aphorisms.
WinAnsi-safe glyphs only (no >=/->/emoji glyphs).

THREE markers must be filled by the student before the final build:
  TEAM_LEADER, VIDEO_URL, TEAM_LEADER_ROLE. final_check.py refuses to pass while they
  contain [[...]] markers.
"""
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

import json

from config import REPORT

OUT = REPORT / "Outage_Ahead_submission.pdf"

# Fill these three before the final build.
TEAM_LEADER = "[[TEAM LEADER: name, school or community group]]"
TEAM_LEADER_ROLE = ("[[TEAM LEADER ROLE: two or three sentences, in your own words, "
                    "on how your Team Leader supported this project]]")
VIDEO_URL = "[[VIDEO LINK: no-password URL]]"

BODY = ParagraphStyle("body", fontName="Times-Roman", fontSize=12, leading=15,
                      spaceAfter=6.5)
H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=18,
                    spaceBefore=6, spaceAfter=7, keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=16,
                    spaceBefore=4, spaceAfter=6, keepWithNext=1)
CAP = ParagraphStyle("cap", fontName="Times-Italic", fontSize=12, leading=14.5,
                     spaceBefore=3, spaceAfter=8, textColor=(0.25, 0.25, 0.25))
TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=21, leading=26,
                       alignment=TA_CENTER, spaceAfter=14)
CTR = ParagraphStyle("ctr", fontName="Times-Roman", fontSize=12, leading=16,
                     alignment=TA_CENTER)
BIG = ParagraphStyle("big", fontName="Helvetica-Bold", fontSize=17, leading=19,
                     alignment=TA_CENTER, spaceAfter=1)
SMALL = ParagraphStyle("small", fontName="Times-Roman", fontSize=12, leading=14,
                       alignment=TA_CENTER, textColor=(0.25, 0.25, 0.25))

styles = getSampleStyleSheet()

# 16-county coverage: every number below is read from committed JSON at build time.
PACKS = json.loads((REPORT / "county_packs.json").read_text(encoding="utf-8"))
WHERE = json.loads((REPORT / "where" / "summary.json").read_text(encoding="utf-8"))
AUDIT = json.loads((REPORT / "b2_county_audit.json").read_text(encoding="utf-8"))
CTY = PACKS["counties"]
FOUR = ["alameda", "contracosta", "santaclara", "sonoma"]
N_CTY = len(CTY)
N_MEASURED = sum(c["label"] == "measured" for c in CTY.values())
N_BASE = N_CTY - N_MEASURED
N_PG = len(AUDIT["counties"])
N_SKIP = N_PG - AUDIT["included_count"]
SKIP_MAX = max(v["events_2024_2025"] for t, v in AUDIT["counties"].items()
               if t not in AUDIT["included"])


def pct(x):
    return f"{round(x * 100)}%"


def four(key):
    return sum(CTY[t][key]["caught"] for t in FOUR), sum(CTY[t]["events"] for t in FOUR)


def P(t, s=BODY):
    return Paragraph(t, s)


def fig(path, w, crop=None):
    src = REPORT / path
    if crop:
        from PIL import Image as PILImage
        im0 = PILImage.open(src)
        x0, y0, x1, y1 = crop
        src = REPORT / ("_crop_" + path)
        im0.crop((x0, y0, im0.width if x1 is None else x1,
                  im0.height if y1 is None else y1)).save(src)
    im = Image(str(src))
    r = im.imageWidth / im.imageHeight
    im.drawWidth = w
    im.drawHeight = w / r
    return im


def figcap(path, w, caption, crop=None):
    """A figure and its caption, never split across a page."""
    return KeepTogether([fig(path, w, crop), P(caption, CAP)])


story = []

# ---------------------------------------------------------------- title page (not counted)
story.append(Spacer(1, 1.55 * inch))
story.append(P("Outage Ahead", TITLE))
story.append(P("Which ten days a county should plan around, and which ZIP codes to check first",
               ParagraphStyle("sub", parent=TITLE, fontSize=13.5, leading=17)))
story.append(Spacer(1, 0.35 * inch))
story.append(P("<i>Official guiding question: &quot;Electricity demand is forecast to soar in "
               "the coming years. How can SI technologies be used to help strengthen the "
               "nation's electric grid?&quot;</i>", CTR))
story.append(Spacer(1, 0.85 * inch))
story.append(P("Aditya Gaur &middot; Grade 12 &middot; Foothill High School &middot; Pleasanton, CA", CTR))
story.append(P("Team Leader: " + TEAM_LEADER, CTR))
story.append(P("Standard Track &middot; Presidential SI Challenge 2026-27", CTR))
story.append(Spacer(1, 0.3 * inch))
story.append(P("Video: " + VIDEO_URL, CTR))
story.append(PageBreak())

# ---------------------------------------------------------------- p2 Summary
story.append(P("Summary", H1))
story.append(P(
    "Two houses down from me, a neighbor runs an oxygen concentrator. When the power goes out the "
    "machine stops, and somebody has to go check on her. During a storm or a Public Safety Power "
    "Shutoff, the people at Alameda County who decide who gets checked first are not short of "
    "data. There are outage maps, weather feeds and a public count of every resident on powered "
    "medical equipment. What they are short of is attention. The county gets 365 days and "
    "somewhere between eight and twenty wind warnings a year, and nobody can brief all of them."))
story.append(P(
    "So I stopped trying to build a better outage map. <b>Outage Ahead</b> is a short list. It "
    "takes the public outage archive from Oak Ridge (EAGLE-I), the public device counts from HHS "
    "emPOWER, and public weather, and it answers two questions. Which ten days this year are "
    "worth the county's attention. And on those days, which ZIP codes to check first."))
story.append(P(
    "On four Bay Area counties, with 2024 and 2025 held out, there were 50 days when more than "
    "10,000 customers lost power. A ten-day briefing list catches <b>42%</b> of them. The warning "
    "feed the county already gets catches <b>18%</b>, with almost the same number of flags (73 "
    "against 80). Then I ran the same frozen code on 12 counties it had never been trained on, "
    "and it held <b>46%</b> of 127 big days."))
story.append(P(
    "I also built a heavier model, because I assumed it would be better. It wasn't, or not by "
    "enough: 8.7 points over a plain logistic regression, and I had written down before the run "
    "that I needed 10. So the model that ships is the simple one, and the table where the heavier "
    "one loses is still in this report."))

# ---------------------------------------------------------------- p3 The Objective
story.append(P("The Objective", H1))
story.append(P(
    "Alameda County's public emPOWER table counts <b>9,447 electricity-dependent devices</b> "
    "among 281,922 Medicare beneficiaries. <b>1,808 of those are home oxygen.</b> Counts are not "
    "people, but they tell you the size of the problem: a few thousand residents whose safety "
    "depends on a battery they may not have charged."))
story.append(P(
    "The user I had in mind is a planner at Alameda County OES or public health, at the start of a "
    "shift. That person has one decision this tool serves: <i>which neighborhoods do we check "
    "first, starting at dawn?</i> Everything that exists today answers a different question. "
    "Utility alerts fire after the shutoff decision is already made. Live outage maps show what "
    "is already dark. Research prototypes predict outage counts and stop there, without joining "
    "them to who is medically dependent. So the join gets done by hand, at 5 a.m., by whoever is "
    "on shift."))
story.append(P(
    "Three things convinced me the gap is real. Utilities' own after-action notes say their "
    "medical registries undercount. PG&amp;E's Medical Baseline program only reaches customers "
    "who already enrolled. And the warning record in these four counties fired 19.5 times per "
    "county in 2024 but only 8.25 times in 2025, while big outage days kept coming. Warnings were "
    "never the bottleneck. Sorting them was."))

# ---------------------------------------------------------------- p4 The Solution
story.append(P("The Solution", H1))
story.append(P(
    "Every morning the tool scores tomorrow for each county, sorts the year's days by expected "
    "impact, and hands back a budgeted list: the top ten days with an expected size for each, "
    "plus the measured ZIP list for where to look. Nothing goes to residents. Nothing happens "
    "automatically. A person reads a short list and decides."))

card = Table([
    [Paragraph("42%", BIG), Paragraph("2.3x", BIG), Paragraph("50", BIG)],
    [Paragraph("of big days caught", SMALL), Paragraph("what the warning feed caught", SMALL),
     Paragraph("held-out big days tested", SMALL)],
], colWidths=[2.33 * inch, 2.33 * inch, 2.33 * inch])
card.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"), ("FONTSIZE", (0, 0), (-1, -1), 12),
    ("BOX", (0, 0), (-1, -1), 0.6, (0.55, 0.6, 0.7)),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, (0.75, 0.78, 0.85)),
    ("BACKGROUND", (0, 0), (-1, -1), (0.95, 0.96, 0.99)),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(card)
story.append(Spacer(1, 6))

story.append(P("The other six methods, same days", H2))
TS = ParagraphStyle("tc", parent=BODY, fontSize=12, leading=14, spaceAfter=0)
TH_ = ParagraphStyle("th", parent=TS, fontName="Helvetica-Bold")


def cell(t, head=False):
    return Paragraph(t, TH_ if head else TS)


cmp_tbl = Table([
    [cell("Method", True), cell("10 days per county-year", True), cell("30 days per county-year", True)],
    [cell("Outage Ahead watchlist"), cell("42% (21/50)"), cell("58% (29/50)")],
    [cell("Warning, then rank inside warnings"), cell("22% (11/50)"), cell("60% (30/50)")],
    [cell("Logistic regression, same features"), cell("40% (20/50)"), cell("52% (26/50)")],
    [cell("Gust above 50 km/h"), cell("32% (16/50)"), cell("52% (26/50)")],
    [cell("Persistence (yesterday was bad)"), cell("34% (17/50)"), cell("38% (19/50)")],
    [cell("Utility warning feed"), cell("18% (9/50)"), cell("26% (13/50)")],
    [cell("Month-of-year climatology"), cell("0% (0/50)"), cell("4% (2/50)")],
], colWidths=[2.7 * inch, 2.15 * inch, 2.15 * inch], repeatRows=1)
cmp_tbl.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
    ("FONTSIZE", (0, 0), (-1, -1), 12), ("LEADING", (0, 0), (-1, -1), 14),
    ("GRID", (0, 0), (-1, -1), 0.4, (0.6, 0.6, 0.6)),
    ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.98)),
    ("BACKGROUND", (0, 1), (-1, 1), (0.90, 0.95, 0.90)),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(cmp_tbl)
story.append(P(
    "Four counties, 2024 and 2025 held out together, 50 days above 10,000 customers out. At ten "
    "days the watchlist and the warning feed fire almost the same number of times (80 against "
    "73), so this is close to a fair fight. At 30 days the warning feed cannot fill the budget at "
    "all, which is why that row is not the headline.", CAP))

story.append(figcap("fig_fairtest.png", 6.9 * inch,
    "The gap holds across budgets and across years. Red is the watchlist, blue is the warning "
    "feed, and red stays above blue everywhere. The 2025 panel was scored after the model was "
    "frozen."))

story.append(P(
    "<b>The result I did not want.</b> My first build was a heavier pooled model, and I expected "
    "it to win. It did not clear the bar I had fixed before the run: 8.7 points over a plain "
    "logistic regression, p = 0.052, against a 10-point bar. The 12 unseen counties say the same "
    "thing. So the shipped model is the simplest one that ties, and this report says the fancier "
    "one was tested and not adopted. The pairing rule is the other honest option. It matches the "
    "watchlist at 30 days (60% against 58%) and falls apart at 10 (22% against 42%), which makes "
    "it the right tool in a year full of warnings and the wrong one in a quiet year."))

# ---------------------------------------------------------------- p5 how it works
story.append(P("How it works", H2))
story.append(P(
    "<b>Data.</b> EAGLE-I gives 15-minute outage snapshots per county. I collapse them to a daily "
    "peak and hours above 500 customers out, and train only on the reporting-comparable era after "
    "2023, because per-utility coverage changed there and training across that line quietly "
    "poisons a model. emPOWER gives ZIP-level device counts; HHS's masking (counts of 1 to 10 "
    "print as 11) is kept exactly as published. Weather comes from three stations per county, "
    "taking the county maximum, because one inland station missed the January 2024 ridge wind and "
    "reported 26 km/h gusts on a day when 15,741 customers lost power."))
story.append(P(
    "<b>Model.</b> Twenty-two features, three gradient-boosted heads. One regression head ranks "
    "tomorrow's expected impact and is the watchlist. Two storm classifiers cross-check it, one on "
    "everything and one on weather only, because a weather-only view can still see a cold-start "
    "storm that the history features pull back toward normal. Trees fit skewed counts without "
    "assuming symmetry and cannot predict a negative. Folds are era-anchored: 2024 trains on 2021 "
    "to 2023, 2025 on 2022 to 2024. The knowledge rule is built into the pipeline instead of "
    "written in a paragraph: a forecast issued at the end of day t sees outages through day t and "
    "tomorrow's weather, and nothing after that."))
story.append(figcap("fig_architecture.png", 6.2 * inch,
    "Three public feeds, one panel, three heads, and a measured ZIP table. The knowledge rule "
    "sits at the top of the pipeline, and the tests assert what each fold is allowed to see."))

# ---------------------------------------------------------------- p6 what a planner opens
story.append(P("What a planner actually opens", H2))
story.append(P(
    "The app has two modes. <b>Replay</b> re-runs any held-out day so a judge can watch the "
    "forecast meet what actually happened. <b>Live</b> pulls tomorrow's 48-hour forecast and "
    "prints the risk level, the expected peak and the pre-stage list, with a plain banner "
    "whenever the outage archive is stale. The ZIP table is measured, not predicted: 48 Alameda "
    "ZIPs ranked by device count, the same list every day. The top five are Union City 94587 (473 "
    "devices), Hayward 94544 (456), Hayward 94541 (424), Alameda 94501 (404) and San Leandro "
    "94577 (403). Ten ZIPs hold about 42% of the county's devices, so the first wave of checks is "
    "short."))
story.append(figcap("shot_live.png", 4.0 * inch,
    "The live tab on a calm day. Risk badge, tomorrow's numbers, the pre-stage list, the "
    "seven-day outlook strip. The banner says out loud that live mode is weather-only and that "
    "the replay tab is where the honest evaluation lives.",
    crop=(0, 120, None, 830)))
story.append(figcap("fig_zip.png", 4.6 * inch,
    "The where is measured, not predicted: devices per ZIP, with the ten that hold about 42% of "
    "them highlighted. The five names on that line come to 2,160 devices, almost a quarter of the "
    "county total."))
story.append(P(
    "It also runs forward. The pipeline wrote dated logs for 12, 13 and 14 November, and the "
    "first two are scored against the same-day Cal OES outage layer. On the 13th the gust rule "
    "fired in all four counties and the model did not. The day peaked at 241 customers in Santa "
    "Clara and 30 in Alameda, so the model was right and the simple rule was wrong. The logs and "
    "the scores are in the repo, including the quiet days."))

# ---------------------------------------------------------------- 16 counties
_name = {t: WHERE[t]["name"] for t in CTY}
_rows = [[cell("County", True), cell("Events", True), cell("k=10", True), cell("k=30", True),
          cell("Persist. k=30", True), cell("Label", True)]]
for t, c in sorted(CTY.items(), key=lambda kv: _name[kv[0]]):
    _rows.append([cell(_name[t]), cell(str(c["events"])),
                  cell(f"{pct(c['model10']['catch'])} ({c['model10']['caught']})"),
                  cell(f"{pct(c['model30']['catch'])} ({c['model30']['caught']})"),
                  cell(pct(c["persistence30"]["catch"])),
                  cell("measured" if c["label"] == "measured" else "baseline level")])
_f10, _fn = four("model10")
_f30, _ = four("model30")
_p10, _ = four("persistence10")
_w10, _ = four("warning10")
_cc = PACKS["crosscheck"]
_dev = sum(v["empower_total_devices"] for v in WHERE.values())
_zips = sum(v["zip_count"] for v in WHERE.values())
_alm = CTY["alameda"]

story.append(P("Sixteen counties, one uniform test", H2))
story.append(P(
    f"The headline above is four counties. After it was frozen I widened coverage to {N_CTY} "
    f"counties under a rule I wrote down first (DECISIONS, 1 December 2026): the {N_CTY} of "
    f"{N_PG} PG&amp;E counties that passed my earlier event-count screen, with no county added or "
    f"dropped for its result. Each county gets the same frozen design fitted on its own earlier "
    f"years, scored on 2024 and 2025 with the forecast as it was issued the day before. A county "
    f"is labelled <b>baseline level</b> if its 30-day catch is not above persistence or it has "
    f"fewer than {PACKS['min_events']} held-out events, and the app then tells the planner to rely on the "
    f"official warning feed. Result: <b>{N_MEASURED} measured, {N_BASE} baseline level</b>."))
_t16 = Table(_rows, colWidths=[1.45 * inch, 0.75 * inch, 1.0 * inch, 1.0 * inch, 1.35 * inch,
                               1.45 * inch], repeatRows=1)
_t16.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
    ("FONTSIZE", (0, 0), (-1, -1), 12), ("LEADING", (0, 0), (-1, -1), 14),
    ("GRID", (0, 0), (-1, -1), 0.4, (0.6, 0.6, 0.6)),
    ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.98)),
    ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(KeepTogether([_t16, P(
    "Events are held-out days above 10,000 customers. The k=10 and k=30 columns are the share "
    "caught with a 10-day and a 30-day budget, with the number caught in brackets. A county "
    "can be baseline level on either rule: Marin beats persistence but has "
    f"{CTY['marin']['events']} events.", CAP)]))
story.append(P(
    f"<b>My own county did not pass.</b> Alameda is baseline level: the model catches "
    f"{_alm['model30']['caught']} of {_alm['events']} big days, and so does persistence, a tie. That "
    f"differs from the four-county headline because the headline used a hand-built "
    f"three-station weather point per county, while this test uses the one weather point inside "
    f"each county. Under this uniform setup the same four counties pooled give "
    f"{pct(_f10 / _fn)} at ten days ({_f10} of {_fn}), against {pct(_p10 / _fn)} for persistence "
    f"and {pct(_w10 / _fn)} for the warning feed. That is below 42%, and the headline stays at "
    f"42% because it was fixed before this test. The {N_CTY - len(FOUR)} counties outside the "
    f"headline reproduce the earlier transfer result: {_cc['new12_caught']} of "
    f"{_cc['new12_events']} big days ({pct(_cc['new12_catch'])}). The other {N_SKIP} PG&amp;E "
    f"counties are not covered: each had {SKIP_MAX} or fewer big days in 2024 and 2025, too few "
    f"to measure, so the app says so instead of guessing. The where half now covers all "
    f"{len(WHERE)} counties: {_dev:,} powered-equipment devices in {_zips} ZIP rows, each with "
    f"the nearest library and fire station."))

# ---------------------------------------------------------------- p7 research
story.append(P("Research and why the alternatives fail", H1))
work = Table([
    [cell("Existing system", True), cell("What it does", True), cell("The gap I fill", True)],
    [cell("Utility PSPS alerts and Medical Baseline"), cell("Notifies enrolled customers once a shutoff is decided"),
     cell("No pre-decision ranking; no ZIP priority")],
    [cell("HHS emPOWER"), cell("Public ZIP counts of electricity-dependent beneficiaries"),
     cell("A lookup during an event, not a forward plan")],
    [cell("Research outage predictors (TAMU ALERT and others)"), cell("Predict outage counts at county or grid scale"),
     cell("Papers and dashboards; no medical join, no briefing budget")],
    [cell("Live outage maps (MassOutage, utility maps)"), cell("Show what is already dark"),
     cell("A snapshot, not a decision made the night before")],
], colWidths=[1.9 * inch, 2.5 * inch, 2.5 * inch], repeatRows=1)
work.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
    ("FONTSIZE", (0, 0), (-1, -1), 12), ("LEADING", (0, 0), (-1, -1), 14),
    ("GRID", (0, 0), (-1, -1), 0.4, (0.6, 0.6, 0.6)),
    ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.98)),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(work)
story.append(P("Every one of those is real and useful. None of them turns a warning into a ranked "
               "list somebody can read out at 5 a.m.", CAP))

by_county = Table([
    [cell("County", True), cell("2024 watchlist", True), cell("2024 warnings", True),
     cell("2025 watchlist", True), cell("2025 warnings", True)],
    [cell("Alameda"), cell("3 of 8"), cell("3 of 8"), cell("1 of 3"), cell("1 of 3")],
    [cell("Contra Costa"), cell("4 of 5"), cell("2 of 5"), cell("0 of 1"), cell("0 of 1")],
    [cell("Santa Clara"), cell("7 of 10"), cell("2 of 10"), cell("6 of 8"), cell("1 of 8")],
    [cell("Sonoma"), cell("4 of 10"), cell("4 of 10"), cell("4 of 5"), cell("0 of 5")],
    [cell("All four"), cell("18 of 33"), cell("11 of 33"), cell("11 of 17"), cell("2 of 17")],
], colWidths=[1.5 * inch, 1.35 * inch, 1.35 * inch, 1.35 * inch, 1.35 * inch], repeatRows=1)
by_county.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
    ("FONTSIZE", (0, 0), (-1, -1), 12), ("LEADING", (0, 0), (-1, -1), 14),
    ("GRID", (0, 0), (-1, -1), 0.4, (0.6, 0.6, 0.6)),
    ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.98)),
    ("BACKGROUND", (0, -1), (-1, -1), (0.94, 0.94, 0.94)),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(by_county)
story.append(P(
    "Both columns get the same 30-day budget inside each year, so the comparison is like for "
    "like. My own county is the worst column. Alameda has the fewest big days (eleven across the "
    "two years), and the same weather now knocks out two to four times fewer customers there than "
    "it used to. I left it in. Picking the county that flatters the method would have been easy "
    "and I did not want to do it.", CAP))

story.append(P(
    "<b>How far ahead it still works.</b> I re-ran the frozen folds with the weather pushed 1, 2, "
    "3 and 5 nights ahead. At five nights the watchlist still catches about a third of big days "
    "at a 30-day budget, while persistence falls to zero. With the archived as-issued forecast "
    "instead of the observed record, the number a planner would actually get is 27% at one to "
    "three nights and 18% at five. Both sets are in the report, because the first is a ceiling "
    "and the second is the job."))
story.append(P(
    "<b>What I killed.</b> The alert score looked like a probability and was not one. Days it "
    "scored above 90% turned out to be big days 2 times out of 8, and its Brier error (0.022) was "
    "worse than climatology (0.016) or persistence (0.015). So the app calls it a score, and this "
    "report quotes no probabilities at all. The same test killed a size-range feature I had "
    "planned. Where the model does add something is inside warning days, ranking which warnings "
    "matter: correlation 0.34 [0.10, 0.56], and average size error 5,514 against 8,411 for "
    "persistence."))
story.append(figcap("fig_leadtime.png", 5.0 * inch,
    "Lead time, measured rather than assumed. What matters is how slowly the watchlist decays "
    "next to persistence, which dies completely by night five."))
story.append(figcap("fig_importance.png", 5.0 * inch,
    "Forecast gust and the 48-hour gust envelope dominate the ranking, then recent outage "
    "history, then seasonal moisture. That is the physics line crews describe, which is the check "
    "that the model learned weather and not a calendar."))

# ---------------------------------------------------------------- p8 Safety
story.append(P("Safety", H1))
story.append(P(
    "<b>Data.</b> Aggregate ZIP counts only. HHS's masking of small counts is preserved rather "
    "than undone, no personal data enters or leaves the pipeline, and the app stores nothing "
    "about an individual. <b>Output.</b> This is an advisory for a trained planner, never an "
    "instruction to a resident. The tool sends nothing to anyone: no alert channel, no chatbot, "
    "no message to the public. A calm forecast does not mean safe."))
story.append(P(
    "<b>Bias, measured.</b> emPOWER counts Medicare beneficiaries only, so children, adults under "
    "65 without Medicare and privately insured residents are missing. I audited the ZIP counts "
    "against the 2024 American Community Survey and flagged where they look thin or rich for the "
    "population: low devices per beneficiary in 94613, 94618, 94706, 94707 and 94720, high in "
    "94603 and 94621. ZCTA 94604 has no published estimate, so it is excluded and never imputed. "
    "A planner should read the list as a floor and check it against local registries."))
story.append(P(
    "<b>Alert fatigue, published instead of tuned away.</b> Of 240 flagged days across the two "
    "held-out years, 32 were big days, 32 were near-misses above 5,000 customers, and 176 were "
    "quiet. A planner who works the whole list spends most of that time on quiet days. That is "
    "why the product is a top-ten briefing list for planners and not a push alert to the public. "
    "The app also carries a drift warning. Measured against a typical day, the error grew about a "
    "quarter between the 2024 and 2025 folds even though the raw error fell, because 2025 was a "
    "much calmer year. A planner can see that before trusting the tool more."))
story.append(P(
    "<b>Misuse, with the guard for each.</b> Reading the ZIP rank as predicted risk is the main "
    "one; the table is labelled measured demand and never mixed with the model. Reading the score "
    "as a probability is the second; calibration failed, so the vocabulary changed. Using the "
    "list to deprioritise anyone is the third; it ranks where to check first, not who deserves "
    "service. Using it outside its counties is the fourth; the four-county and sixteen-county "
    "tests are documented, and a new county needs its own fold before it ships. These map onto "
    "the NIST AI Risk Management Framework (AI RMF 1.0, NIST AI 100-1, January 2023): GOVERN in "
    "the written use rules, MAP in the bias audit, MEASURE in held-out scoring against five "
    "baselines, and MANAGE in the kill rule that removed the probability quotes and the size "
    "ranges."))

# ---------------------------------------------------------------- p9 Learning Achievements
story.append(P("Learning Achievements", H1))
story.append(P(
    "<b>My role.</b> I did the whole build: the data pulls and the panel, the folds, the model, "
    "the baselines, the app, the tests and this report. " + TEAM_LEADER_ROLE))
story.append(P(
    "<b>What I learned, in the order it hurt.</b> First, that &quot;accuracy&quot; was the wrong "
    "target. My first metric was a number I could brag about. Rebuilding it as coverage against "
    "climatology and persistence taught me that a metric is an argument, and it has to survive "
    "the question <i>compared to what?</i> Second, that evaluation design is a physics problem. "
    "EAGLE-I's reporting changed in 2023, and training across that boundary quietly poisons a "
    "model, which is why my folds are era-anchored and why the tests assert what each fold may "
    "see. Third, that the ground truth can move under you. 2025's storms produced two to four "
    "times less outage for the same weather after grid hardening, and the honest move was to keep "
    "the harder year in instead of dropping it."))
story.append(P(
    "<b>How I checked the outputs.</b> Every judge-facing number is produced by a script, and a "
    "claim checker fails the build if a sentence here quotes a number that no result file "
    "contains. Held-out scores use era-anchored folds with a bootstrap interval and a McNemar "
    "test against each baseline. A stress battery feeds the pipeline broken inputs (missing days, "
    "duplicated rows, a frozen archive, a county with no events) and asserts that it fails loudly "
    "instead of guessing. Two features failed their gate and were removed rather than shipped. I used AI coding "
    "assistants (Claude and DeepSeek V4.1 Flash through OpenCode) to write code, run experiments "
    "and draft text under my direction, which is why the automatic checks matter."))
story.append(P(
    "<b>The hardest part</b> was not the model. It was accepting that the heavier model I had "
    "already built did not earn its place, and then putting it in a table where it loses to a "
    "one-page logistic regression. The second hardest was the January 2024 storm that arrived "
    "with 26 km/h gusts at my stations and 15,741 customers out. The fix was a third weather "
    "station, not a new feature."))

# ---------------------------------------------------------------- p10 Next Steps
story.append(P("Next Steps", H1))
story.append(P(
    "<b>With three more weeks</b> I would do three things, in this order. Add PSPS events as "
    "their own label instead of letting them hide inside weather, since a deliberate shutoff is "
    "the one outage a planner can see coming and the model currently treats it as a weather "
    "failure. Fix the weather point so the four-county headline and the sixteen-county test agree, "
    "because Alameda reads differently under each. Then run the quiet pilot: hand the list "
    "to one county OES for a storm season and ask what it would have to say to earn a place in "
    "the shift briefing."))
story.append(P(
    "<b>To make this deployable</b> instead of a strong prototype, four things are missing. A "
    "nightly scheduler with monitoring, so a stale archive fails visibly instead of silently. A "
    "small database, so the daily log and its scores accumulate instead of sitting in dated "
    "files. One page of documentation for a planner who will never read this report. And a "
    "hosting decision, because a Streamlit app on a laptop is not a county service."))
story.append(P(
    "<b>To prove it works</b> the missing evidence is a season of field use with the county, not "
    "more model work. The claim is about attention, so the test that matters is whether a planner "
    "actually changes what they brief. That is also the honest thing to say at a regional round, "
    "where the requirement is progress rather than perfection."))
story.append(P("Where every number in this report comes from", H2))
trace = Table([
    [cell("Claim", True), cell("File that produces it", True)],
    [cell("42% against 18% at a ten-day budget"), cell("report/fairtest.json, curves")],
    [cell("46% of 127 big days on 12 unseen counties"), cell("report/b7.json, both_years_k30")],
    [cell("8.7 points over logistic, p = 0.052"), cell("report/b7.json, loco_vs_logistic")],
    [cell("Sixteen-county table and the uniform four-county numbers"), cell("report/county_packs.json")],
    [cell("Devices and ZIP rows for the sixteen counties"), cell("report/where/summary.json")],
    [cell("Size correlation 0.34, error 5,514 against 8,411"), cell("report/fairtest.json, b5")],
    [cell("Lead-time decay from 1 to 5 nights"), cell("report/leadtime.json")],
    [cell("27% and 18% with the as-issued forecast"), cell("report/realforecast.json")],
    [cell("Calibration failure and Brier comparison"), cell("report/calibration.json")],
    [cell("ZIP device counts and the bias audit"), cell("data/processed/empower_county.json, report/empower_audit.csv")],
    [cell("Daily log and its same-day truth score"), cell("data/live_log/")],
    [cell("That the pipeline fails loudly on bad input"), cell("tests/ and src/stress.py")],
], colWidths=[3.1 * inch, 3.9 * inch], repeatRows=1)
trace.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
    ("FONTSIZE", (0, 0), (-1, -1), 12), ("LEADING", (0, 0), (-1, -1), 14),
    ("GRID", (0, 0), (-1, -1), 0.4, (0.6, 0.6, 0.6)),
    ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.98)),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(trace)

# ---------------------------------------------------------------- p11 References
story.append(PageBreak())
story.append(P("References and Acknowledgements", H1))
refs = [
    "Presidential SI Challenge 2026-27: official rules, scoring guides, guiding questions and "
    "Guidebook for Participation (October 2026), accessed November 2026.",
    "EAGLE-I outage detection system, Oak Ridge National Laboratory and U.S. Department of "
    "Energy: data portal and yearly county files; Bhatraj et al., &quot;EAGLE-I: An open "
    "spatiotemporal dataset of power outages&quot;, Scientific Data 11 (2024).",
    "HHS emPOWER Program, Emergency Planning Outreach Dataset: public REST feature service, "
    "quick-reference guide and job aids (empowerprogram.hhs.gov), pulled November 2026.",
    "NOAA daily climate data and forecasts via the Open-Meteo historical-weather and forecast "
    "APIs (docs.open-meteo.com), 2014 to 2026 pulls.",
    "PG&amp;E Medical Baseline Program and Public Safety Power Shutoff pages (pge.com), accessed "
    "November 2026.",
    "California Governor's Office of Emergency Services, Statewide Power Outages public layer, "
    "used as the same-day truth source for the daily log (caloes.ca.gov), November 2026.",
    "Texas A&amp;M NSF ALERT outage-prediction programme pages and university outage-dashboard "
    "capstone writeups, accessed November 2026.",
    "MassOutage and ODIN live outage-map documentation (mass.gov), accessed November 2026.",
    "ASTHO issue brief, &quot;Leveraging the HHS emPOWER Program for Public Health Emergency "
    "Planning.&quot;",
    "Project repository: code, tests, stress battery, daily logs and every number in this "
    "document (github.com/AdityaGaur77/SI-challenge-26).",
    "NIST AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1, January 2023 "
    "(nist.gov/itl/ai-risk-management-framework).",
    "U.S. Census Bureau: 2023 ZCTA Gazetteer and American Community Survey 2024 five-year "
    "estimates via Census Reporter, used in the bias audit.",
    "OpenStreetMap contributors, ODbL 1.0 (openstreetmap.org/copyright), queried through the "
    "Overpass API.",
    "Iowa Environmental Mesonet VTEC archive (mesonet.agron.iastate.edu) for past warning "
    "polygons; California Public Utilities Commission PSPS event data.",
    "AI tools: AI coding assistants were used heavily, Claude (Anthropic) and free models "
    "through OpenCode (DeepSeek V4.1 Flash), to write code, run experiments and draft text under "
    "my direction. Every number is produced by repository scripts and checked automatically "
    "(src/claims_check.py and tests/test_pdf_claims.py). Software: Python 3.14, pandas, NumPy, scikit-learn, Streamlit, "
    "ReportLab.",
]
for i, r in enumerate(refs, 1):
    story.append(P(f"{i}. {r}",
                   ParagraphStyle("ref", parent=BODY, fontSize=12, leading=14, spaceAfter=3)))
story.append(P(
    "<b>Acknowledgements.</b> Thanks to the open-data teams at DOE/ORNL (EAGLE-I), HHS emPOWER, "
    "NOAA and Open-Meteo, Cal OES, the U.S. Census Bureau and OpenStreetMap contributors. This "
    "project is mostly a join over their public work."))

doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=0.75 * inch,
                        rightMargin=0.75 * inch, topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                        title="Outage Ahead - Presidential SI Challenge submission",
                        author="Aditya Gaur, Foothill High School, Pleasanton CA")


def footer(canvas, doc_):
    canvas.saveState()
    canvas.setFont("Times-Roman", 12)
    canvas.drawCentredString(letter[0] / 2, 0.42 * inch, f"{doc_.page}")
    canvas.restoreState()


doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("built", OUT.name)
