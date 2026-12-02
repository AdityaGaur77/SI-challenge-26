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

import pandas as pd

from config import REPORT, wilson95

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
FT = json.loads((REPORT / "fairtest.json").read_text(encoding="utf-8"))["curves"]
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


def ft(method, k="10"):
    """Headline curves pooled over 2024 and 2025: (caught, events, flags)."""
    return (sum(FT[y][method][k]["caught"] for y in FT), sum(FT[y][method][k]["events"] for y in FT),
            sum(FT[y][method][k]["flags"] for y in FT))


def rng(c, n):
    lo, hi = wilson95(c, n)
    return f"{round(lo * 100)}% to {round(hi * 100)}%"


_f10, _fn = four("model10")
_f30, _ = four("model30")
_p10, _ = four("persistence10")
_w10, _ = four("warning10")
_cc = PACKS["crosscheck"]
_dev = sum(v["empower_total_devices"] for v in WHERE.values())
_zips = sum(v["zip_count"] for v in WHERE.values())
_zdev = sum(int(pd.read_csv(f)["Power_Dependent_Devices_DME"].sum())
            for f in (REPORT / "where").glob("*_zip_priority.csv"))
_alm = CTY["alameda"]
_m21, _m50, _mfl = ft("model")
_w9, _, _wfl = ft("warning")
_z = pd.read_csv(REPORT / "zip_priority.csv")["Power_Dependent_Devices_DME"]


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


TS = ParagraphStyle("tc", parent=BODY, fontSize=12, leading=14, spaceAfter=0)
TH_ = ParagraphStyle("th", parent=TS, fontName="Helvetica-Bold")


def cell(t, head=False):
    return Paragraph(t, TH_ if head else TS)


def grid(tbl, last_row_gray=False, pad=None):
    st = [("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
          ("FONTSIZE", (0, 0), (-1, -1), 12), ("LEADING", (0, 0), (-1, -1), 14),
          ("GRID", (0, 0), (-1, -1), 0.4, (0.6, 0.6, 0.6)),
          ("BACKGROUND", (0, 0), (-1, 0), (0.92, 0.94, 0.98)),
          ("VALIGN", (0, 0), (-1, -1), "TOP")]
    if last_row_gray:
        st.append(("BACKGROUND", (0, -1), (-1, -1), (0.94, 0.94, 0.94)))
    if pad is not None:
        st += [("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]
    tbl.setStyle(TableStyle(st))
    return tbl


story = []

# ---------------------------------------------------------------- title page (not counted)
story.append(Spacer(1, 1.55 * inch))
story.append(P("Outage Ahead", TITLE))
story.append(P("Which ten days a county should plan around, where the data supports it, and which "
               "ZIP codes to check first",
               ParagraphStyle("sub", parent=TITLE, fontSize=13.5, leading=17)))
story.append(Spacer(1, 0.35 * inch))
story.append(P("<i>Official guiding question: &quot;Electricity demand is forecast to soar in "
               "the coming years. How can SI technologies be used to help strengthen the "
               "nation's electric grid?&quot;</i>", CTR))
story.append(Spacer(1, 0.85 * inch))
story.append(P("Student team member: Aditya Gaur &middot; Grade 12 &middot; Foothill High School "
               "&middot; Pleasanton, CA", CTR))
story.append(P("Team Leader: " + TEAM_LEADER, CTR))
story.append(P("Standard Track &middot; Presidential SI Challenge 2026-27", CTR))
story.append(Spacer(1, 0.3 * inch))
story.append(P("Video: " + VIDEO_URL, CTR))
story.append(PageBreak())

# ---------------------------------------------------------------- Summary
story.append(P("Summary", H1))
story.append(P(
    "On 4 and 5 February 2024 an atmospheric river took out power to 28,382 Alameda County "
    "customers at its peak. HHS counts 9,447 electricity-dependent devices in that county. When "
    "the power goes out those machines stop, and somebody has to decide who gets checked first. "
    "The people who make that call are not short of data. There are outage maps, weather feeds and "
    "a public count of Medicare beneficiaries on powered medical equipment (Ref. 3). What they are "
    "short of is attention. Four Bay Area counties averaged 19.5 wind-warning days a county in "
    "2024 and 8.25 in 2025, and nobody can brief all of them."))
story.append(P(
    "So I stopped trying to build a better outage map. <b>Outage Ahead</b> is a short list. It "
    "takes the public outage archive from Oak Ridge (EAGLE-I, Ref. 2), the public device counts "
    "from HHS emPOWER, and public weather from Open-Meteo (Ref. 4), and it answers two questions. "
    "Which ten days this year are worth the county's attention. And on those days, which ZIP "
    "codes to check first. The SI method is gradient-boosted decision trees that rank days, and I "
    "judge them against simple baselines. What I think is new is the framing and the test: a "
    "fixed briefing budget, a measured ZIP list, and a comparison against the warning feed, "
    "persistence and a logistic regression."))
story.append(P(
    f"On four Bay Area counties there were {_m50} days in 2024 and 2025 when more than 10,000 "
    f"customers lost power. With the forecast as it was issued the night before, a ten-day "
    f"briefing list per county-year catches <b>{pct(_m21 / _m50)}</b> of them ({_m21} of {_m50}). "
    f"The warning feed the county already gets catches <b>{pct(_w9 / _m50)}</b> ({_w9} of "
    f"{_m50}), with almost the same number of flags ({_mfl} against {_wfl}). With {_m50} days the "
    f"95% ranges are wide ({rng(_m21, _m50)} against {rng(_w9, _m50)}), so I call this a strong "
    f"sign and not a settled result. 2024 was my development year and I had already seen the 2025 "
    f"numbers, so this test is not clean. Under the uniform test the app uses, the same four "
    f"counties give {pct(_f10 / _fn)} ({_f10} of {_fn}), still ahead of the warning feed's "
    f"{pct(_w10 / _fn)}. Then I ran the same frozen design, fitted separately to each of 12 other "
    f"counties' earlier years, and at a 30-day budget it caught <b>46%</b> of 127 big days "
    f"(persistence 39%, logistic regression 37%)."))
story.append(P(
    "I also built a heavier pooled model, because I assumed it would be better. It beat a plain "
    "logistic regression by 8.7 points, and I had written down before the run that I needed 10, "
    "so I report it as tested and not adopted. The model that ships is the per-county design. A "
    "plain logistic regression on the same features comes within 2 points of it at ten days (40% "
    "against 42%), and that table is in this report. Building this also taught me what "
    "responsible use looks like: AI tools helped me write the code and the text, I say so in "
    "Reference 15, and a script checks every number."))

# ---------------------------------------------------------------- The Objective
story.append(P("The Objective", H1))
story.append(P(
    "Alameda County's public emPOWER table counts <b>9,447 electricity-dependent devices</b> "
    "among 281,922 Medicare beneficiaries. <b>1,808 of those are home oxygen.</b> Counts are not "
    "people, but they tell you the size of the problem: a few thousand residents whose safety "
    "depends on a battery they may not have charged."))
story.append(P(
    "The user I had in mind is a planner at Alameda County OES or public health, at the start of a "
    "shift. That person has one decision this tool serves: <i>which neighborhoods do we check "
    "first, starting at dawn?</i> Everything I found answers a different question. "
    "Utility alerts fire after the shutoff decision is already made. Live outage maps show what "
    "is already dark. Research prototypes predict outage counts and stop there, without joining "
    "them to who is medically dependent. So the join gets done by hand, at 5 a.m., by whoever is "
    "on shift."))
story.append(P(
    "Three things convinced me the gap is real. PG&amp;E's Medical Baseline program only reaches "
    "customers who enrolled (Ref. 5). The emPOWER counts cover Medicare beneficiaries only, so "
    "children, younger adults and privately insured residents are missing, and both lists "
    "undercount. And the warning record in these four counties averaged 19.5 wind-warning days "
    "a county in 2024 but only 8.25 in 2025, while big outage days kept coming. Warnings were "
    "never the bottleneck. Sorting them was."))

# ---------------------------------------------------------------- The Solution
story.append(P("The Solution", H1))
story.append(P(
    "Every morning the tool scores tomorrow for each county, sorts the year's days by expected "
    "impact, and hands back a budgeted list: the top ten days with an expected size for each, "
    "plus the measured ZIP list for where to look. Nothing goes to residents. Nothing happens "
    "automatically. A person reads a short list and decides."))

card = Table([
    [Paragraph(pct(_m21 / _m50), BIG), Paragraph("2.3x", BIG), Paragraph(str(_m50), BIG)],
    [Paragraph("of big days caught", SMALL), Paragraph("the warning feed's catch", SMALL),
     Paragraph("big days tested, 2024-25", SMALL)],
], colWidths=[2.33 * inch, 2.33 * inch, 2.33 * inch])
card.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), "Helvetica"), ("FONTSIZE", (0, 0), (-1, -1), 12),
    ("BOX", (0, 0), (-1, -1), 0.6, (0.55, 0.6, 0.7)),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, (0.75, 0.78, 0.85)),
    ("BACKGROUND", (0, 0), (-1, -1), (0.95, 0.96, 0.99)),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))

cmp_tbl = grid(Table([
    [cell("Method", True), cell("10 days per county-year", True), cell("30 days per county-year", True)],
    [cell("Outage Ahead watchlist"), cell("42% (21/50)"), cell("58% (29/50)")],
    [cell("Warning, then rank inside warnings"), cell("22% (11/50)"), cell("60% (30/50)")],
    [cell("Logistic regression, same features"), cell("40% (20/50)"), cell("52% (26/50)")],
    [cell("Gust above 50 km/h"), cell("32% (16/50)"), cell("52% (26/50)")],
    [cell("Persistence (yesterday was bad)"), cell("34% (17/50)"), cell("38% (19/50)")],
    [cell("Utility warning feed"), cell("18% (9/50)"), cell("26% (13/50)")],
    [cell("Month-of-year climatology"), cell("0% (0/50)"), cell("4% (2/50)")],
], colWidths=[2.7 * inch, 2.15 * inch, 2.15 * inch], repeatRows=1))
cmp_tbl.setStyle(TableStyle([("BACKGROUND", (0, 1), (-1, 1), (0.90, 0.95, 0.90))]))
story.append(card)
story.append(Spacer(1, 6))
story.append(KeepTogether([P("The other six methods, same days", H2), cmp_tbl]))
story.append(P(
    "Four counties, 2024 and 2025 together, 50 days above 10,000 customers out. 2024 was my "
    "development year and I had already seen the 2025 numbers, so this is a sanity check and not "
    "a clean test. The clean tests are the 12-county and 16-county sections below. At ten days "
    "the watchlist and the warning feed fire almost the same number of times (80 against 73), so "
    "this is close to a fair fight. At 30 days the warning feed cannot fill the budget at all, "
    "which is why that row is not the headline.", CAP))

story.append(P(
    "<b>The result I did not want.</b> My first build was a heavier pooled model, and I expected "
    "it to win. It did not clear the bar I had fixed before the run: 8.7 points over a plain "
    "logistic regression, p = 0.052, against a 10-point bar. So the shipped model is the "
    "per-county design, fitted on each county's own earlier years, and the pooled model is "
    "reported as tested and not adopted. The pairing rule (warning first, then rank) "
    "matches the watchlist at 30 days (60% against 58%) and falls apart at 10 (22% against "
    "42%)."))

story.append(P("How it works", ParagraphStyle("h2s", parent=H2, keepWithNext=0)))
story.append(P(
    "<b>Data.</b> EAGLE-I gives 15-minute outage snapshots per county. I collapse them to a daily "
    "peak and hours above 500 customers out, and train only on the reporting-comparable era after "
    "2023, because per-utility coverage changed there and training across that line quietly "
    "poisons a model. emPOWER gives ZIP-level device counts; HHS's masking (counts of 1 to 10 "
    "print as 11) is kept exactly as published. Weather comes from Open-Meteo, which serves "
    "gridded model data and not station readings: its historical archive (reanalysis) for past "
    "days, and its forecast and previous-runs interfaces for the forecast as it was issued. I do "
    "not choose a weather model, so Open-Meteo's default blend is used. For each county I take "
    "three grid points and keep the county maximum: hand-picked points for the four headline "
    "counties, and a fixed rule around the county's centre for the 16-county test."))
story.append(P(
    "<b>Model.</b> Twenty-two features, three gradient-boosted heads. One regression head ranks "
    "tomorrow's expected impact and is the watchlist. Two storm classifiers cross-check it, one on "
    "everything and one on weather only, because a weather-only view can still see a cold-start "
    "storm that the history features pull back toward normal.  Folds are era-anchored: 2024 trains on 2021 "
    "to 2023, 2025 on 2022 to 2024. The knowledge rule is built into the pipeline instead of "
    "written in a paragraph: a forecast issued at the end of day t sees outages through day t and "
    "tomorrow's weather, and nothing after that. Permutation importance on the held-out folds "
    "ranks forecast gust and the 48-hour gust envelope first, then today's outage hours, "
    "tomorrow's overnight low and 30-day rain, which is the physics line crews describe, so the "
    "model learned weather and not a calendar."))
story.append(figcap("fig_architecture.png", 6.9 * inch,
    "Three public feeds, one panel of 22 features, three heads, and a measured ZIP list. The "
    "knowledge rule applies to everything on the left: a forecast issued at the end of day t sees "
    "nothing later, and the tests assert what each fold is allowed to see."))

story.append(figcap("fig_fairtest_pdf.png", 5.4 * inch,
    "Both years pooled, 50 big days. The watchlist (red) stays above the warning feed (blue) at "
    "every budget. The logistic regression is within 2 points of it at ten days and ties it at "
    "50, and the gust rule comes close at 30 days (26 of 50 against 29)."))

# ---------------------------------------------------------------- what a planner opens
story.append(P("What a planner actually opens", H2))
story.append(P(
    "The app has two modes. <b>Replay</b> re-runs any held-out day so a judge can watch the "
    "forecast meet what actually happened. <b>Live</b> pulls tomorrow's 48-hour forecast and "
    "prints a risk level, the expected peak and the pre-stage list, with a plain banner "
    "whenever the outage archive is stale. It shows no probability. The ZIP table is measured, "
    "not predicted: 48 Alameda ZIPs ranked by device count, the same list every day. The top "
    "five are Union City 94587 (473 devices), Hayward 94544 (456), Hayward 94541 (424), Alameda "
    "94501 (404) and San Leandro 94577 (403)."))
story.append(P(
    "It also runs forward. The pipeline wrote dated logs for 12, 13 and 14 November, and the "
    "first two are scored against the same-day Cal OES outage layer (Ref. 6). On the 13th the "
    "gust rule fired in all four counties and the model did not. The day peaked at 241 customers "
    "in Santa Clara and 30 in Alameda, so the model was right and the simple rule was wrong. The "
    "logs and the scores are in the repository, including the quiet days."))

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

story.append(P("Sixteen counties, one uniform test", H2))
story.append(P(
    f"The headline above is four counties. After it was frozen I widened coverage to {N_CTY} "
    f"counties under a rule I wrote down first (DECISIONS, 1 December 2026): the {N_CTY} of "
    f"{N_PG} PG&amp;E counties that passed my earlier event-count screen, with no county added or "
    f"dropped for its result. I wrote the rule after the 12-county test and before building the "
    f"{N_CTY} packs. Each county gets the same frozen design fitted on its own earlier "
    f"years, scored on 2024 and 2025 with the forecast as it was issued the day before. A county "
    f"is labelled <b>baseline level</b> if its 30-day catch is not above persistence or it has "
    f"fewer than {PACKS['min_events']} held-out events, and the app then tells the planner to rely on the "
    f"official warning feed. Result: <b>{N_MEASURED} measured, {N_BASE} baseline level</b>."))
_t16 = grid(Table(_rows, colWidths=[1.45 * inch, 0.75 * inch, 1.0 * inch, 1.0 * inch, 1.35 * inch,
                                    1.45 * inch], repeatRows=1), pad=1)
story.append(KeepTogether([_t16, P(
    "Events are held-out days above 10,000 customers. The k=10 and k=30 columns are the share "
    "caught with a 10-day and a 30-day budget, with the number caught in brackets. A county "
    "can be baseline level on either rule: Marin beats persistence but has "
    f"{CTY['marin']['events']} events.", CAP)]))
story.append(P(
    f"<b>My own county did not pass.</b> Alameda is baseline level: the model catches "
    f"{_alm['model30']['caught']} of {_alm['events']} big days, and so does persistence, a tie. "
    f"The official warning feed catches {_alm['warning10']['caught']} of {_alm['events']} "
    f"({pct(_alm['warning10']['catch'])}) there, more than the model, which is why the app tells "
    f"planners in Alameda to rely on it. This differs from the four-county headline because the "
    f"headline used three hand-picked points per county, while this test uses three rule-based "
    f"points around each county's centre. Under this uniform setup the same four counties pooled "
    f"give {pct(_f10 / _fn)} at ten days ({_f10} of {_fn}), against {pct(_p10 / _fn)} for "
    f"persistence and {pct(_w10 / _fn)} for the warning feed. That is below 42%, and the headline "
    f"stays at 42% because it was fixed before this test. The {N_CTY - len(FOUR)} counties "
    f"outside the headline reproduce the earlier transfer result: {_cc['new12_caught']} of "
    f"{_cc['new12_events']} big days ({pct(_cc['new12_catch'])}), from per-county fits, at a "
    f"30-day budget. The other {N_SKIP} PG&amp;E counties are not covered: each had {SKIP_MAX} or "
    f"fewer big days in 2024 and 2025, too few to measure, so the app says so instead of "
    f"guessing. Alameda has the fewest big days of the four headline counties and the weakest "
    f"result, and I left it in, because picking the county that flatters the method would have "
    f"been easy. The where half covers all {len(WHERE)} counties: {_dev:,} powered-equipment "
    f"devices county-wide ({_zdev:,} of them in {_zips} listed ZIP rows), with the nearest "
    f"library and fire station for each county's five top ZIPs."))

story.append(figcap("shot_overview.png", 4.8 * inch,
    f"The app's Overview tab: all {N_CTY} counties on one map. Blue dots are the {N_MEASURED} "
    f"measured counties and orange dots the {N_BASE} baseline-level counties, where the app says "
    "to rely on the official warning feed. The table under the map repeats each label in words.",
    crop=(0, 58, None, None)))
story.append(figcap("fig_zip.png", 4.4 * inch,
    f"Devices per ZIP in Alameda County, top ten. Orange marks the top five ({int(_z.head(5).sum()):,} "
    f"devices, {round(_z.head(5).sum() / 9447 * 100)}% of the county's 9,447). The ten shown hold "
    f"{int(_z.head(10).sum()):,} devices, {round(_z.head(10).sum() / _z.sum() * 100)}% of the "
    f"{int(_z.sum()):,} in listed ZIPs."))
# ---------------------------------------------------------------- research
work = grid(Table([
    [cell("Existing system", True), cell("What it does", True), cell("The gap I fill", True)],
    [cell("Utility PSPS alerts and Medical Baseline"), cell("Notifies enrolled customers once a shutoff is decided"),
     cell("No pre-decision ranking; no ZIP priority")],
    [cell("HHS emPOWER"), cell("Public ZIP counts of electricity-dependent beneficiaries"),
     cell("A lookup during an event, not a forward plan")],
    [cell("Research outage predictors (TAMU ALERT and others)"), cell("Predict outage counts at county or grid scale"),
     cell("Papers and dashboards; no medical join, no briefing budget")],
    [cell("Live outage maps (MassOutage, utility maps)"), cell("Show what is already dark"),
     cell("A snapshot, not a decision made the night before")],
], colWidths=[1.9 * inch, 2.5 * inch, 2.5 * inch], repeatRows=1))
story.append(KeepTogether([P("Research and why the alternatives fail", H2), work, P(
    "Every one of those is real and useful. None of the ones I found turns a warning into a "
    "ranked list somebody can read out at 5 a.m.", CAP)]))

story.append(P(
    "<b>How far ahead it works (Alameda only).</b> I re-ran the frozen folds for Alameda alone "
    "with the weather pushed 1, 2, 3 and 5 nights ahead (11 big days, 30-day budget). With "
    "observed weather the watchlist catches 36% at one night and 36% at five, but that is not a "
    "forecast result. With the as-issued forecast it catches 27% at one to three nights and 18% at "
    "five, the same as month-of-year climatology, so I claim no skill beyond about three nights. "
    "With 11 days, one day moves these numbers by 9 points."))
story.append(P(
    "<b>What I killed.</b> The alert score looked like a probability and was not one. Days it "
    "scored above 90% turned out to be big days 2 times out of 8, and its Brier error (0.022) was "
    "worse than climatology (0.016) or persistence (0.015). So the app calls it a score and shows "
    "no probability, and this report quotes no probabilities at all. Where the model does add something is inside warning days, "
    "ranking which warnings matter: correlation 0.34 [0.10, 0.56], and average size error 5,514 "
    "against 8,411 for the warning-day average."))

# ---------------------------------------------------------------- Safety
story.append(P("Safety", H1))
story.append(P(
    "<b>Data security.</b> Aggregate ZIP counts only. HHS's masking of small counts is preserved "
    "rather than undone, and no personal data enters or leaves the pipeline. The app stores "
    "nothing about a person: no accounts, no logins, no user logs, and the repository holds no "
    "credentials. <b>Output.</b> This is an advisory for a "
    "trained planner, never an instruction to a resident. The tool sends nothing to anyone: no "
    "alert channel, no chatbot, no message to the public."))
story.append(P(
    "<b>Physical safety.</b> This tool is never the only warning for anyone who depends on "
    "medical equipment. Households that use an oxygen concentrator or another powered device "
    "should keep their utility's Medical Baseline enrollment and Public Safety Power Shutoff "
    "alerts (PG&amp;E, Ref. 5) and have their own backup power plan. The tool is not a medical "
    "device and gives no medical advice. A county's list helps it decide where to check first, "
    "and it does not replace those alerts."))
story.append(P(
    "<b>Emotional safety.</b> Nobody outside the planning office sees a score, so no family gets a "
    "frightening alert from this tool. The app uses calm wording. A county labelled baseline "
    "level is shown in orange and plain words, never in red, and nothing in the app shows a "
    "probability to anyone. A quiet forecast could still falsely reassure, so the app says that "
    "a calm forecast is not an all-clear. A false alarm costs a planner some time, and a missed "
    "day is why the tool says plainly when to rely on the official warning feed instead."))
story.append(P(
    "<b>Bias, measured.</b> emPOWER counts Medicare beneficiaries only, so children, adults under "
    "65 without Medicare and privately insured residents are missing. I audited the ZIP counts "
    "against the 2024 American Community Survey and flagged where they look thin or rich for the "
    "population: low devices per beneficiary in 94613, 94618, 94706, 94707 and 94720, high in "
    "94603 and 94621. ZIP 94613 has only 11 beneficiaries (masked), so its flag is not a real "
    "equity signal. ZCTA 94604 has no published estimate, so it is excluded and never imputed. "
    "A planner should read the list as a floor and check it against local registries."))
story.append(P(
    "<b>Alert fatigue, published instead of tuned away.</b> At the ten-day budget the watchlist "
    f"flags {_mfl} days and {_m21} of them were big days, so most flags are not. In the earlier "
    "run with observed weather and a 30-day budget, 240 days were flagged: 32 were big days, 32 "
    "were near-misses above 5,000 customers, and 176 were quiet. That is why the product "
    "is a top-ten briefing list for planners and not a push alert to the public. The app also carries a drift "
    "warning: against a typical day the error grew about a quarter from the 2024 to the 2025 "
    "fold, even though 2025 was a much calmer year."))
story.append(P(
    "<b>Misuse, with the guard for each.</b> Reading the ZIP rank as predicted risk is the main "
    "one; the table is labelled measured demand and never mixed with the model. Reading the score "
    "as a probability is the second; calibration failed, so the vocabulary changed. Using the "
    "list to deprioritise anyone is the third; it ranks where to check first, not who deserves "
    "service. Using it outside its counties is the fourth; a new county needs its own fold "
    "before it ships. These map onto "
    "the NIST AI Risk Management Framework (AI RMF 1.0, Ref. 11): GOVERN in "
    "the written use rules, MAP in the bias audit, MEASURE in held-out scoring against six "
    "baselines, and MANAGE in the kill rule that removed the probability quotes and the size "
    "ranges."))

# ---------------------------------------------------------------- Learning Achievements
story.append(P("Learning Achievements", H1))
story.append(P(
    "<b>My role.</b> I chose the question, the data, the pre-registered rules and the metrics, "
    "and I directed the whole build: the data pulls and the panel, the folds, the model, the "
    "baselines, the app, the tests and this report. AI tools wrote or revised most of the code "
    "and drafted much of the text, as described below. I read the result files and decided what "
    "each claim could say. " + TEAM_LEADER_ROLE))
story.append(P(
    "<b>AI tools I used.</b> Claude Code with Anthropic's Claude models (Opus for planning and "
    "review, Sonnet, and Haiku as the coding fallback in an overnight loop), and free models "
    "through OpenCode: DeepSeek V4.1 Flash did some of the code, and Inkling 2 Small, GLM 5.3 "
    "Flash and MiniMax M3.1 Flash were tried or queued and did no work I used. They wrote or "
    "revised code, ran experiments and drafted this report and the video script, under my "
    "direction. Every number is produced by a script in the repository and checked "
    "automatically, as the next paragraph says."))
story.append(P(
    "<b>What I learned, in the order it hurt.</b> First, that &quot;accuracy&quot; was the wrong "
    "target. My first metric was a number I could brag about. Rebuilding it as coverage against "
    "climatology and persistence taught me that a metric is an argument, and it has to survive "
    "the question <i>compared to what?</i> Second, that evaluation design is a physics problem. "
    "EAGLE-I's reporting changed in 2023, and training across that boundary quietly poisons a "
    "model, which is why my folds are era-anchored and why the tests assert what each fold may "
    "see. Third, that the ground truth can move under you. In Alameda, 2025's storms knocked out "
    "roughly two to four times fewer customers for similar weather (I do not know why; grid "
    "hardening is my guess), and the honest move was to keep the harder year in instead of "
    "dropping it."))
story.append(P(
    "<b>How I checked the outputs.</b> Every judge-facing number is produced by a script. A test "
    "checks that every percentage and every number of 10 or more in this report appears in an "
    "evidence file written from the result files, and I check by hand what each number means. "
    "Held-out scores use era-anchored folds with a bootstrap interval and a McNemar "
    "test against each baseline. A stress battery feeds the pipeline broken inputs and asserts "
    "that it fails loudly. Two features failed their gate and were removed."))
story.append(P(
    "<b>The hardest part</b> was not the model. It was accepting that the heavier model I had "
    "already built did not earn its place, and then putting it in a report where a plain logistic "
    "regression stays within a few points of the model that ships (40% against 42% at ten days). "
    "The second hardest was the 11-12 January 2024 outage (26 km/h gusts, 15,741 customers out). "
    "No weather feature I tried saw it, so I kept it as a miss."))

# ---------------------------------------------------------------- Next Steps
story.append(P("Next Steps", H1))
story.append(P(
    "<b>With three more weeks</b> I would do three things, in this order. Add PSPS events as "
    "their own label instead of letting them hide inside weather, since a deliberate shutoff is "
    "the one outage a planner can see coming and the model currently treats it as a weather "
    "failure. Use one weather-point rule for both the four-county headline and the sixteen-county "
    "test so they agree, because Alameda reads differently under each. Then run the quiet pilot: "
    "hand the list to one county OES for a storm season and ask what it would have to say to earn "
    "a place in the shift briefing."))
story.append(P(
    "<b>To make this deployable</b> four things are missing: a nightly scheduler with "
    "monitoring, so a stale archive fails visibly; a small database for the daily log and its "
    "scores; one page of documentation for a planner who will never read this report; and a "
    "hosting decision, because a Streamlit app on a laptop is not a county service."))
story.append(P(
    "<b>To prove it works</b> the missing evidence is a season of field use with the county, not "
    "more model work. The claim is about attention, so the test that matters is whether a planner "
    "actually changes what they brief."))
story.append(P("<b>Where the numbers come from</b> (files in the code repository):", BODY))
trace = grid(Table([
    [cell("Claim", True), cell("File that produces it", True)],
    [cell("42% against 18% at a ten-day budget, and the 28,382-customer storm"), cell("report/fairtest.json, curves; report/calibration.json")],
    [cell("46% of 127 big days on 12 further counties (30-day budget)"), cell("report/b7.json, both_years_k30")],
    [cell("8.7 points over logistic, p = 0.052"), cell("report/b7.json, loco_vs_logistic")],
    [cell("Sixteen-county table and the uniform four-county numbers"), cell("report/county_packs.json")],
    [cell("Devices and ZIP rows for the sixteen counties; the bias audit"), cell("report/where/summary.json, report/empower_audit.csv")],
    [cell("Size correlation 0.34, error 5,514 against 8,411"), cell("report/fairtest.json, b5")],
    [cell("Lead-time rows (Alameda only); calibration and Brier numbers"), cell("report/leadtime.json, realforecast.json, calibration.json")],
    [cell("Daily log and its same-day truth score; the bad-input tests"), cell("data/live_log/; tests/, src/stress.py")],
], colWidths=[3.1 * inch, 3.9 * inch], repeatRows=1))
story.append(trace)

# ---------------------------------------------------------------- References
story.append(P("References and Acknowledgements", H1))
refs = [
    "Presidential SI Challenge 2026-27: official rules, scoring guides, guiding questions and "
    "Guidebook for Participation (October 2026), accessed November 2026.",
    "EAGLE-I outage detection system, Oak Ridge National Laboratory and U.S. Department of "
    "Energy: data portal and yearly county files; Bhatraj et al., &quot;EAGLE-I: An open "
    "spatiotemporal dataset of power outages&quot;, Scientific Data 11 (2024).",
    "HHS emPOWER Program, Emergency Planning Outreach Dataset: public REST feature service, "
    "quick-reference guide and job aids (empowerprogram.hhs.gov), pulled November to December "
    "2026.",
    "Open-Meteo historical weather (archive), forecast and previous-runs APIs (open-meteo.com; "
    "gridded model data, CC BY 4.0), 2014 to 2026 pulls. I did not use NOAA station data.",
    "PG&amp;E Medical Baseline Program and Public Safety Power Shutoff pages (pge.com), accessed "
    "November 2026.",
    "California Governor's Office of Emergency Services, Statewide Power Outages public layer, "
    "used as the same-day truth source for the daily log (caloes.ca.gov), November 2026.",
    "Texas A&amp;M NSF ALERT outage-prediction programme pages and university outage-dashboard "
    "capstone writeups, accessed November 2026.",
    "MassOutage and ODIN live outage-map documentation (mass.gov), accessed November 2026.",
    "ASTHO issue brief, &quot;Leveraging the HHS emPOWER Program for Public Health Emergency "
    "Planning&quot; (astho.org), accessed in 2026.",
    "Code repository (private; available to judges on request): code, tests, stress battery, "
    "daily logs, and the files named in the table in Next Steps.",
    "NIST AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1, January 2023 "
    "(nist.gov/itl/ai-risk-management-framework).",
    "U.S. Census Bureau: 2023 ZCTA Gazetteer and American Community Survey 2024 five-year "
    "estimates via Census Reporter, used in the bias audit.",
    "OpenStreetMap contributors, ODbL 1.0 (openstreetmap.org/copyright), queried through the "
    "Overpass API.",
    "Iowa Environmental Mesonet VTEC archive (mesonet.agron.iastate.edu) for past warning "
    "polygons; California Public Utilities Commission PSPS event data.",
    "AI tools: Claude Code with Anthropic Claude models (Opus for planning and review, Sonnet, "
    "and Haiku as the coding fallback in an overnight loop) and free models through OpenCode "
    "(DeepSeek V4.1 Flash did some of the code; Inkling 2 Small, GLM 5.3 Flash and MiniMax M3.1 "
    "Flash were tried or queued and did no work I used). Uses, direction and checks are "
    "described in Learning Achievements; numbers are checked by src/claims_check.py and "
    "tests/test_pdf_claims.py. The video's recording and editing tools are named in its credits. "
    "Software: Python 3.14, pandas, NumPy, scikit-learn, Streamlit, matplotlib, ReportLab, "
    "Playwright (app screenshots).",
]
for i, r in enumerate(refs, 1):
    story.append(P(f"{i}. {r}",
                   ParagraphStyle("ref", parent=BODY, fontSize=12, leading=14, spaceAfter=3)))
story.append(P(
    "<b>Acknowledgements.</b> Thanks to the open-data teams at DOE/ORNL (EAGLE-I), HHS emPOWER, "
    "Open-Meteo, Cal OES, the U.S. Census Bureau, the Iowa Environmental Mesonet and "
    "OpenStreetMap contributors. This project is mostly a join over their public work. Thanks "
    "also to my Team Leader for the support described in Learning Achievements."))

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
