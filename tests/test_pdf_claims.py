"""Every percentage and every integer >= 10 in the submission PDF must trace to
report/claims_evidence.txt (written by src/claims_check.py from the committed result files)
or sit in the ALLOW list below, where each entry names its source.

Run claims_check.py and build_pdf.py first if the evidence or the PDF is stale.
"""
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "report" / "Outage_Ahead_submission.pdf"
EVIDENCE = ROOT / "report" / "claims_evidence.txt"

# Integers that are not results. Each entry: source.
ALLOW = {
    365: "days in a calendar year (Summary), a calendar fact",
}


def evidence_numbers():
    text = EVIDENCE.read_text(encoding="utf-8")
    vals = set()
    for m in re.finditer(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?", text):
        try:
            vals.add(float(m.group().replace(",", "")))
        except ValueError:
            pass
    return vals


def pdf_text():
    r = PdfReader(str(PDF))
    return "\n".join(p.extract_text() or "" for p in r.pages)


def untraced():
    ev = evidence_numbers()
    text = pdf_text()
    bad = []
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s?%", text):
        s = m.group(1).replace(",", "")
        v, d = float(s), (len(s.split(".")[1]) if "." in s else 0)
        ok = v in ev or any(round(x * 100, d) == v for x in ev if 0 <= x <= 1) or \
            any(round(x, d) == v for x in ev)
        if not ok:
            bad.append(m.group(0))
    stripped = re.sub(r"\d[\d,]*(?:\.\d+)?\s?%", " ", text)
    stripped = re.sub(r"\d+\.\d+", " ", stripped)           # decimals are checked only as percents
    for m in re.finditer(r"(?<![\w-])\d[\d,]*", stripped):
        n = int(m.group().replace(",", ""))
        if n >= 10 and float(n) not in ev and n not in ALLOW:
            bad.append(m.group())
    return sorted(set(bad))


def test_every_number_in_pdf_is_traced():
    assert PDF.exists() and EVIDENCE.exists()
    assert untraced() == []
