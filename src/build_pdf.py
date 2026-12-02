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
PRO = json.loads((REPORT / "prospective.json").read_text(encoding="utf-8"))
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


def pro(scope, k):
    """Prospective (fixed-in-advance line) pooled result for scope 'headline4' or 'sixteen'."""
    d = PRO[scope]["pooled"]
    x = d[f"k{k}"]
    return dict(n=d["events"], flags=x["flags"], caught=x["caught"], rate=pct(x["rate"]),
                tk=x["topk_caught"], tkflags=x["topk_flags"], tkrate=pct(x["topk_rate"]),
                lo=pct(x["wilson"][0]), hi=pct(x["wilson"][1]),
                wf=(d["warning"] or {}).get("flags"), wc=(d["warning"] or {}).get("caught"))


_h10, _h30, _s10, _s30 = pro("headline4", 10), pro("headline4", 30), pro("sixteen", 10), pro("sixteen", 30)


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
    "On 4 and 5 February 2024 an atmospheric river (gusts to 106 km/h, 37.6 mm of rain) took out power to 28,382 Alameda County "
    "customers at its peak. HHS counts 9,447 electricity-dependent devices in that county. When "
    "the power goes out those machines stop, and somebody has to decide who gets checked first. "
    "The people who make that call are not short of data. There are outage maps, weather feeds and "
    "a public count of Medicare beneficiaries on powered medical equipment (Ref. 3), which "
    "public-health agencies already use for emergency planning (Ref. 9). What they are "
    "short of is attention. Four Bay Area counties averaged 19.5 days a county with a wind, "
    "fire-weather or storm warning in 2024 and 8.25 in 2025, and nobody can brief all of them."))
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
    f"On four Bay Area counties there were {_m50} days in 2024 and 2025 when at least 10,000 "
    f"customers lost power. With the forecast as it was issued the night before, a ten-day "
    f"briefing list per county-year catches <b>{pct(_m21 / _m50)}</b> of them ({_m21} of {_m50}). "
    f"The warning feed the county already gets (the National Weather Service's wind, fire-weather "
    f"and storm warnings, from the Iowa Mesonet archive, Ref. 14) catches <b>{pct(_w9 / _m50)}</b> ({_w9} of "
    f"{_m50}), with almost the same number of flags ({_mfl} against {_wfl}). Those ten days are the year's "
    f"ten highest scores, ranked after the year ends, so this measures how well the score orders days. "
    f"Fixing the alert line in advance from the training years instead, the same four counties flagged "
    f"{_h10['flags']} days and caught {_h10['caught']} of {_h10['n']} ({_h10['rate']}). With {_m50} days the "
    f"95% ranges are wide ({rng(_m21, _m50)} against {rng(_w9, _m50)}), so I call this a strong "
    f"sign and not a settled result. 2024 was my development year and I had already seen the 2025 "
    f"numbers, so this test is not clean. Under the uniform test the app uses, the same four "
    f"counties give {pct(_f10 / _fn)} ({_f10} of {_fn}), still ahead of the warning feed's "
    f"{pct(_w10 / _fn)}. Then I ran the same frozen design, fitted separately to each of 12 other "
    f"counties' earlier years, and at a 30-day budget it caught <b>46%</b> of 127 big days "
    f"(persistence 39%, logistic regression 37%)."))
story.append(P(
    "I also built a heavier pooled model, expecting it to be better. It beat a plain logistic "
    "regression by 8.7 points against a bar of 10 that I wrote down before the run, so I report it as "
    "tested and not adopted. The model that ships is the per-county design, and a plain logistic "
    "regression on the same features comes within 2 points of it at ten days (40% against 42%). AI tools "
    "helped me write the code and the text, I say so in Reference 15, and a script checks every number."))

# ---------------------------------------------------------------- The Objective
story.append(P("The Objective", H1))
story.append(P(
    "Alameda County's public emPOWER table counts <b>9,447 electricity-dependent devices</b> "
    "among 281,922 Medicare beneficiaries. <b>1,808 of them are oxygen services.</b> Counts are not "
    "people, but they show the scale: thousands of devices that stop when the power does."))
story.append(P(
    "The user I had in mind is a planner at Alameda County OES or public health, at the start of a "
    "shift. That person has one decision this tool serves: <i>which neighborhoods do we check "
    "first, starting at dawn?</i> Everything I found answers a different question. "
    "Utility alerts fire after the shutoff decision is already made. Live outage maps show what "
    "is already dark. The research prototypes I read predict outage counts and do not join "
    "them to who is medically dependent. So the join gets done by hand, at 5 a.m., by whoever is "
    "on shift."))
story.append(P(
    "Three things convinced me the gap is real. PG&amp;E's Medical Baseline program only reaches "
    "customers who enrolled (Ref. 5). The emPOWER counts cover Medicare beneficiaries only, so "
    "children, younger adults and privately insured residents are missing, and both lists "
    "undercount. And the National Weather Service warning record in these four counties averaged 19.5 "
    "days a county with a wind, fire-weather or storm warning in 2024 and only 8.25 in 2025. In 2025 "
    "the warnings caught 2 of the 17 big days. Warnings covered few of the big days; sorting is the "
    "part I could test."))

# ---------------------------------------------------------------- The Solution
story.append(P("The Solution", H1))
story.append(P(
    "Every evening the tool scores tomorrow for each county and hands back a budgeted list: ten "
    "days a year, each with an expected size, plus the measured ZIP list for where to look. Nothing goes to residents. Nothing happens "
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
    [cell("National Weather Service warnings (wind, fire-weather, storm)"), cell("18% (9/50)"), cell("26% (13/50)")],
    [cell("Month-of-year climatology"), cell("0% (0/50)"), cell("4% (2/50)")],
], colWidths=[2.7 * inch, 2.15 * inch, 2.15 * inch], repeatRows=1))
cmp_tbl.setStyle(TableStyle([("BACKGROUND", (0, 1), (-1, 1), (0.90, 0.95, 0.90))]))
story.append(card)
story.append(Spacer(1, 6))
story.append(KeepTogether([P("The other six methods, same days", H2), cmp_tbl]))
story.append(P(
    "Four counties, 2024 and 2025 together, 50 days of at least 10,000 customers out. 2024 was my "
    "development year and I had already seen the 2025 numbers, so this is a sanity check and not "
    "a clean test. The one clean test is the 12 other counties in the sixteen-county section below; the 16-county table "
    "reuses these four counties and a label rule I wrote after seeing the 12-county result. At ten days "
    "the watchlist and the warning feed fire almost the same number of times (80 against 73), so "
    "this is close to a fair fight. At 30 days the warning feed cannot fill the budget at all, "
    "which is why that row is not the headline.", CAP))

story.append(P(
    "<b>What the ten days mean.</b> The ten days in this table are the year's ten highest scores, picked "
    "after the year ends. A planner on 5 February cannot know that day is one of the year's ten best until "
    "December, so 42% measures how well the score orders days, not alerts a planner would have received "
    "live. The same rule is used for every row. For a number a planner could use, I fixed an alert line "
    "in advance from each fold's training years (rule pre-registered in DECISIONS) and flagged every "
    f"test-year day at or above it. On these four counties it flagged {_h10['flags']} days and caught "
    f"{_h10['caught']} of {_h10['n']} big days ({_h10['rate']}, range {_h10['lo']} to {_h10['hi']}), "
    f"against {_h10['tk']} ranked after the fact; the warning feed flagged {_h10['wf']} days and caught "
    f"{_h10['wc']}. A 30-day line caught {_h30['caught']} of {_h30['n']} ({_h30['rate']}) on {_h30['flags']} "
    f"flags, against {_h30['tk']} ranked after the fact. Across all 16 counties the ten-day line caught "
    f"{_s10['caught']} of {_s10['n']} ({_s10['rate']}) on {_s10['flags']} flags and the 30-day line "
    f"{_s30['caught']} of {_s30['n']} ({_s30['rate']}) on {_s30['flags']}. The app's Low, Moderate and "
    f"High cut-offs are a different line and are not scored here."))

story.append(P(
    "<b>The result I did not want.</b> My next build was a heavier pooled model, and I expected "
    "it to win. It did not clear the bar I had fixed before the run: 8.7 points over a plain "
    "logistic regression, p = 0.052, against a 10-point bar. The per-county arm that ships also missed that bar (9.5 points, "
    "p = 0.023). So the shipped model is the "
    "per-county design, fitted on each county's own earlier years, and the pooled model is "
    "reported as tested and not adopted. The pairing rule (warning first, then rank) "
    "matches the watchlist at 30 days (60% against 58%) and falls apart at 10 (22% against "
    "42%)."))

story.append(P("How it works", ParagraphStyle("h2s", parent=H2, keepWithNext=0)))
story.append(P(
    "<b>Data.</b> EAGLE-I gives 15-minute outage snapshots per county. I collapse them to a daily "
    "peak and hours above 500 customers out, and train each fold on the three years before the test "
    "year (2021 to 2023 for 2024), not on the full history, because per-utility coverage changed "
    "around 2023 and older rows are not comparable. The 2023 transition year is inside the first "
    "window; I did not test dropping it. emPOWER gives ZIP-level device counts; HHS's masking (counts of 1 to 10 "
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
    "tomorrow's overnight low and 30-day rain, so the "
    "model learned weather and not a calendar."))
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
    "in Santa Clara and 30 in Alameda, so two days is an anecdote and not a test, but it shows the log works: the gust rule over-fired "
    "on a quiet day. The "
    "logs and the scores are in the repository, including the quiet days."))

story.append(figcap("fig_architecture.png", 6.9 * inch,
    "Three public feeds, one panel of 22 features, three heads, and a measured ZIP list. The "
    "knowledge rule applies to everything on the left: a forecast issued at the end of day t sees "
    "nothing later, and the tests assert what each fold is allowed to see."))

story.append(figcap("fig_fairtest_pdf.png", 5.4 * inch,
    "Both years pooled, 50 big days. The watchlist (red) stays above the warning feed (blue) at "
    "every budget. The logistic regression is within 2 points of it at ten days and ties it at "
    "50, and the gust rule comes close at 30 days (26 of 50 against 29)."))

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
    f"fewer than {PACKS['min_events']} held-out events. The label means the model has not shown it does "
    f"better than 'yesterday was bad' there; the app then points the planner to official alerts, and "
    f"the warning feed's own catch rate could be measured in only some of these counties. Result: <b>{N_MEASURED} measured, {N_BASE} baseline level</b>."))
_t16 = grid(Table(_rows, colWidths=[1.45 * inch, 0.75 * inch, 1.0 * inch, 1.0 * inch, 1.35 * inch,
                                    1.45 * inch], repeatRows=1), pad=1)
story.append(KeepTogether([_t16, P(
    "Events are held-out days of at least 10,000 customers, by issue day (Placer's fifth big day fell "
    "on the day before the test year, so it shows 4). Sacramento's outage counts mix SMUD and PG&amp;E "
    "customers. The k=10 and k=30 columns are the share "
    "caught with a 10-day and a 30-day budget, with the number caught in brackets. A county "
    "can be baseline level on either rule: Marin beats persistence but has "
    f"{CTY['marin']['events']} events.", CAP)]))
story.append(P(
    f"<b>My own county did not pass.</b> Alameda is baseline level: the model catches "
    f"{_alm['model30']['caught']} of {_alm['events']} big days, and so does persistence, a tie. "
    f"The National Weather Service warning feed catches {_alm['warning10']['caught']} of {_alm['events']} "
    f"({pct(_alm['warning10']['catch'])}) there, more than the model, which is why the app tells "
    f"planners in Alameda to use official alerts. This differs from the four-county headline because the "
    f"headline used three hand-picked points per county, while this test uses three rule-based "
    f"points around each county's centre. Under this uniform setup the same four counties pooled "
    f"give {pct(_f10 / _fn)} at ten days ({_f10} of {_fn}), against {pct(_p10 / _fn)} for "
    f"persistence and {pct(_w10 / _fn)} for the warning feed. That is below 42%, and the headline "
    f"stays at 42% because it was fixed before this test. The {N_CTY - len(FOUR)} counties "
    f"outside the headline reproduce the earlier transfer result: {_cc['new12_caught']} of "
    f"{_cc['new12_events']} big days ({pct(_cc['new12_catch'])}), from per-county fits, at a "
    f"30-day budget. The other {N_SKIP} PG&amp;E counties are not covered: each had {SKIP_MAX} or "
    f"fewer big days in 2024 and 2025 by outage date, too few to measure, so the app says so instead of "
    f"guessing. I left Alameda in on purpose. The where half covers all {len(WHERE)} counties: {_dev:,} powered-equipment "
    f"devices county-wide ({_zdev:,} of them in {_zips} listed ZIP rows), with the nearest "
    f"library and fire station for each county's five top ZIPs."))
story.append(P(
    "<b>What a family opens.</b> The public website (adityagaur77.github.io/SI-challenge-26) is the "
    "family side. A ZIP lookup gives the county's label, its device count, the nearest library and "
    "fire station, and a one-page checklist to print. A family plan with a battery clock stays in "
    "the browser, and the page opens with no internet after one visit. A live record publishes "
    "every saved forecast, scored against same-day Cal OES outage reports."))

# ---------------------------------------------------------------- research
work = grid(Table([
    [cell("Existing system", True), cell("What it does", True), cell("The gap I fill", True)],
    [cell("Utility PSPS alerts and Medical Baseline"), cell("Notifies enrolled customers once a shutoff is decided"),
     cell("No pre-decision ranking; no ZIP priority")],
    [cell("HHS emPOWER"), cell("Public ZIP counts of electricity-dependent beneficiaries"),
     cell("A lookup during an event, not a forward plan")],
    [cell("Research outage predictors (TAMU ALERT and others, Ref. 7)"), cell("Predict outage counts at county or grid scale"),
     cell("Papers and dashboards; no medical join, no briefing budget")],
    [cell("Live outage maps (MassOutage, utility maps, Ref. 8)"), cell("Show what is already dark"),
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
    "<b>What I killed.</b> The alert score looked like a probability and was not one. In Alameda "
    "(11 big days), days it scored above 90% turned out to be big days 2 times out of 8, and its "
    "Brier error (0.022) was worse than climatology (0.016) or persistence (0.015). So the app calls "
    "it a score and shows no probability, and this report quotes no probabilities at all. Where the "
    "model may add something is inside warning days, ranking which warnings matter. In 2024 (the "
    "development year, 78 warning days) the correlation was 0.34 [0.10, 0.56] and the average size "
    "error 5,514 against 8,411 for the warning-day average. In 2025 the correlation was 0.30 with an "
    "interval of -0.07 to 0.61, which includes zero, on only 2 warning-day big days."))

story.append(figcap("fig_zip.png", 4.4 * inch,
    f"Devices per ZIP in Alameda County, top ten. Orange marks the top five ({int(_z.head(5).sum()):,} "
    f"devices, {round(_z.head(5).sum() / 9447 * 100)}% of the county's 9,447). The ten shown hold "
    f"{int(_z.head(10).sum()):,} devices, {round(_z.head(10).sum() / _z.sum() * 100)}% of the "
    f"{int(_z.sum()):,} in listed ZIPs."))
story.append(figcap("fig_county_map.png", 6.9 * inch,
    f"All {N_CTY} counties, each dot at the county's internal point. Blue dots are the {N_MEASURED} "
    f"measured counties and orange dots the {N_BASE} baseline-level counties, where the app points "
    "to official alerts. The left panel shows the state and the right panel the Bay Area and Central "
    "Coast with every county named."))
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
    "<b>Emotional safety.</b> In this prototype only the person running the app sees a score, and "
    "the plan is that only a planner would, so no family gets a frightening alert from this tool. The app uses calm wording. A county labelled baseline "
    "level is shown in orange and plain words, never in red, and nothing in the app shows a "
    "probability to anyone. A quiet forecast could still falsely reassure, so the app says that "
    "a calm forecast is not an all-clear. A false alarm costs a planner some time, and a missed "
    "day is why the tool says plainly, county by county, when to use official alerts instead."))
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
    "warning: in Alameda, against a typical day the error grew about a quarter from the 2024 to the 2025 "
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
    "<b>AI tools I used.</b> Claude Code with Anthropic's Claude models. Claude Opus planned, "
    "directed and reviewed the work. Claude Sonnet sub-agents wrote most of the code, analysis and "
    "text on 1 December 2026. Claude Haiku wrote the iterations of an overnight coding loop in "
    "late November. DeepSeek V4.1 Flash, a free model run through OpenCode, wrote the "
    "briefing schema fix, the printable checklist pages and the app's accessibility changes; "
    "Claude Opus built the website. Other free models were tried and produced no work I used. I directed "
    "all of it: I chose the question, data, rules and metrics, read the result files, and decided "
    "what each claim could say. Every number is produced by a script in the repository and "
    "checked automatically, as the next paragraph says."))
story.append(P(
    "<b>What I learned, in the order it hurt.</b> First, that &quot;accuracy&quot; was the wrong "
    "target. My first metric was a number I could brag about. Rebuilding it as coverage against "
    "climatology and persistence taught me that a metric is an argument, and it has to survive "
    "the question <i>compared to what?</i> Second, that evaluation design is a physics problem. "
    "EAGLE-I's reporting changed around 2023, so I trained only on a short window of years "
    "before each test year instead of everything I had, and the tests assert what each fold may "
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
    "that it fails loudly. Two app outputs failed their gate and were removed: the probability quotes and the size ranges."))
story.append(P(
    "<b>The hardest part</b> was not the model. It was accepting that the heavier model I had "
    "already built did not earn its place, and reporting it anyway. "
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
    "<b>To make this deployable</b> four things are missing: monitoring for the nightly run (it "
    "now runs on a home PC and publishes the record, but nothing warns when it fails); a small "
    "database for the daily log and its scores; one page of documentation for a planner who will "
    "never read this report; and hosting for the planner app, which still runs on a laptop. Only "
    "the family website is hosted."))
story.append(P(
    "<b>To prove it works</b> the missing evidence is a season of field use with the county, not "
    "more model work. The claim is about attention, so the test that matters is whether a planner "
    "actually changes what they brief."))
story.append(P(
    "<b>Where the numbers come from</b> (files in the project repository). The headline and the "
    "prospective line are in report/fairtest.json and report/prospective.json; the 12-county test and the "
    "8.7-point result in report/b7.json; the sixteen-county table in report/county_packs.json; the ZIP "
    "lists and bias audit in report/where/ and report/empower_audit.csv; lead time and calibration in "
    "report/leadtime.json, realforecast.json and calibration.json; the daily log in data/live_log/."))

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
    "gridded model data, CC BY 4.0), 2014 to 2026 pulls. Past outage-day weather is Open-Meteo model data, not station readings.",
    "PG&amp;E Medical Baseline Program and Public Safety Power Shutoff pages (pge.com), accessed "
    "November 2026.",
    "California Governor's Office of Emergency Services, Statewide Power Outages public layer, "
    "used as the same-day truth source for the daily log (caloes.ca.gov), November 2026.",
    "Texas A&amp;M NSF ALERT outage-prediction programme pages and university outage-dashboard "
    "capstone writeups, accessed November 2026.",
    "MassOutage and ODIN live outage-map documentation (mass.gov), accessed November 2026.",
    "ASTHO issue brief, &quot;Leveraging the HHS emPOWER Program for Public Health Emergency "
    "Planning&quot; (astho.org), accessed in 2026.",
    "Code repository: github.com/AdityaGaur77/SI-challenge-26 (code, tests, stress battery, "
    "daily logs, and the files named in Next Steps). Website: adityagaur77.github.io/SI-challenge-26.",
    "NIST AI Risk Management Framework (AI RMF 1.0), NIST AI 100-1, January 2023 "
    "(nist.gov/itl/ai-risk-management-framework).",
    "U.S. Census Bureau: 2023 ZCTA Gazetteer and American Community Survey 2024 five-year "
    "estimates via Census Reporter, used in the bias audit.",
    "OpenStreetMap contributors, ODbL 1.0 (openstreetmap.org/copyright), queried through the "
    "Overpass API.",
    "Iowa Environmental Mesonet VTEC archive (mesonet.agron.iastate.edu) for past National Weather "
    "Service wind, fire-weather and storm warnings; California Public Utilities Commission PSPS event data.",
    "AI tools: Claude Code with Anthropic Claude models (Opus planned, directed and reviewed; "
    "Sonnet sub-agents wrote most of the code, analysis and text; Haiku wrote the overnight-loop "
    "iterations), Opus also built the website; DeepSeek V4.1 Flash through OpenCode (a bug fix, the checklist pages, app accessibility), and other free OpenCode "
    "models that were tried and produced nothing I used. Uses, direction and checks are "
    "described in Learning Achievements; numbers are checked by src/claims_check.py and "
    "tests/test_pdf_claims.py. The video credits will name the recording and editing tools. "
    "Software: Python 3.14, pandas, NumPy, scikit-learn, Streamlit, matplotlib, ReportLab, "
    "Playwright (app screenshots).",
    "National Weather Service alerts and forecast API (api.weather.gov), U.S. government public "
    "domain: warning flags and a weather fallback in the daily log, November 2026.",
]
for i, r in enumerate(refs, 1):
    story.append(P(f"{i}. {r}",
                   ParagraphStyle("ref", parent=BODY, fontSize=12, leading=14, spaceAfter=3)))
story.append(P(
    "<b>Acknowledgements.</b> Thanks to the open-data teams at DOE/ORNL, HHS emPOWER, Open-Meteo, Cal "
    "OES, the U.S. Census Bureau, the Iowa Environmental Mesonet and OpenStreetMap contributors, "
    "and to my Team Leader for the support described in Learning Achievements."))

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
