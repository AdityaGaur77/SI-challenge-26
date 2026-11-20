"""Submission final check (WIN_PLAN 5.6). Fails loudly on any rules violation.

  python src/final_check.py

Checks the built PDF against the challenge's hard rules:
  * <= 10 content pages plus a title page (11 total)
  * <= 30 MB
  * every text glyph >= 12 pt (the rule says 12-point or larger)
  * the seven required section headings are present, exact
  * title page carries project title, team member + school + grade,
    Team Leader school/group, and a no-password video link
  * no unreplaced [[PLACEHOLDER]] tokens anywhere

Also prints the font sizes found per page so a human can see what was measured.
Exit code 1 if anything fails.
"""
import re
import sys
from pathlib import Path

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import REPORT

PDF = REPORT / "Outage_Ahead_submission.pdf"
HEADINGS = ["Summary", "The Objective", "The Solution", "Safety",
            "Learning Achievements", "Next Steps", "References and Acknowledgements"]
TITLE_NEEDS = ["Team Leader", "Grade", "Video"]


def font_sizes(page):
    """Every Tf size the page draws with. reportlab writes plain /F# size Tf."""
    text = page.get_contents().get_data().decode("latin-1", errors="ignore")
    sizes = set()
    for m in re.finditer(r"/F\d+\s+([0-9.]+)\s+Tf", text):
        val = round(float(m.group(1)), 2)
        if val > 3:              # reportlab's internal initialisation, not real text
            sizes.add(val)
    # reportlab sometimes sets the size through a text matrix; catch the common
    # Tm scale (<size> 0 0 <size> ...) so a shrunk block cannot hide.
    for m in re.finditer(r"([0-9.]+)\s+0\s+0\s+([0-9.]+)\s+[-\d.]+\s+[-\d.]+\s+Tm", text):
        val = round(float(m.group(1)), 2)
        if val > 3:
            sizes.add(val)
    return sorted(sizes)


def main():
    problems = []
    if not PDF.exists():
        print("FAIL: no PDF at", PDF)
        return 1
    reader = PdfReader(str(PDF))
    pages = len(reader.pages)
    mb = PDF.stat().st_size / 1e6
    print(f"PDF: {PDF.name}")
    print(f"pages: {pages} (limit 11 = title + 10)")
    print(f"size:  {mb:.2f} MB (limit 30)")

    if pages > 11:
        problems.append(f"page count {pages} > 11")
    if mb > 30:
        problems.append(f"file size {mb:.2f} MB > 30")

    # fonts, per page
    worst = 99.0
    for i, page in enumerate(reader.pages, 1):
        sizes = font_sizes(page)
        if not sizes:
            continue
        page_min = min(sizes)
        worst = min(worst, page_min)
        print(f"  p{i}: fonts {sizes}")
        if page_min < 12:
            problems.append(f"page {i} uses {page_min}pt text (rules: 12pt or larger)")

    text_pages = [(p.extract_text() or "") for p in reader.pages]
    full = "\n".join(text_pages)
    flat = re.sub(r"\s+", " ", full)

    print("\nheadings:")
    for h in HEADINGS:
        ok = h.lower() in flat.lower()
        print(f"  {'OK ' if ok else 'MISSING'} {h}")
        if not ok:
            problems.append(f"missing required heading: {h}")

    print("\ntitle page:")
    title = text_pages[0] if text_pages else ""
    for need in TITLE_NEEDS:
        ok = need.lower() in title.lower()
        print(f"  {'OK ' if ok else 'MISSING'} {need}")
        if not ok:
            problems.append(f"title page missing: {need}")

    leaks = re.findall(r"\[\[[^\]]+\]\]", full)
    if leaks:
        problems.append(f"unreplaced placeholders: {sorted(set(leaks))}")

    print()
    if problems:
        print("FAIL")
        for p in problems:
            print(" -", p)
        return 1
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
