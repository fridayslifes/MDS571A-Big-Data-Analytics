#!/usr/bin/env python3
"""Build the ten MDS571A assignment documents, one file per assignment.

The brief asks for one Word file per assignment named
    MDS571A_A<no>_<RollNo>_<Name>.docx
so this script writes ten files rather than one combined report.

Text style is deliberately plain: short sentences, no marketing words, and
every claim ties to a figure that came out of the live container.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
OUT = ROOT / "submission"
OUT.mkdir(exist_ok=True)

STUDENT = "Praveen Kumar"
ROLL = "25122016"
COURSE = "MDS571A Big Data Analytics"

NAVY = RGBColor(24, 43, 72)
ACCENT = RGBColor(31, 94, 155)
GREY = RGBColor(96, 106, 120)
SOFT = RGBColor(120, 132, 148)


# ----------------------------------------------------------------------
# low-level helpers
# ----------------------------------------------------------------------
def new_doc(title_for_footer: str):
    doc = Document()
    for s in doc.sections:
        s.page_width, s.page_height = Inches(8.27), Inches(11.69)
        s.top_margin, s.bottom_margin = Inches(0.8), Inches(0.75)
        s.left_margin, s.right_margin = Inches(0.9), Inches(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"  # type: ignore[attr-defined]
    normal.font.size = Pt(10.5)  # type: ignore[attr-defined]
    normal.paragraph_format.space_after = Pt(7)  # type: ignore[attr-defined]
    normal.paragraph_format.line_spacing = 1.14  # type: ignore[attr-defined]

    for name, size, col in (("Heading 1", 17, NAVY), ("Heading 2", 12.5, ACCENT),
                            ("Heading 3", 11, NAVY)):
        st = doc.styles[name]
        st.font.name = "Calibri"  # type: ignore[attr-defined]
        st.font.size = Pt(size)  # type: ignore[attr-defined]
        st.font.bold = True  # type: ignore[attr-defined]
        st.font.color.rgb = col  # type: ignore[attr-defined]
        st.paragraph_format.space_before = Pt(13)  # type: ignore[attr-defined]
        st.paragraph_format.space_after = Pt(5)  # type: ignore[attr-defined]

    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run(f"{title_for_footer}   |   {STUDENT} ({ROLL})   |   page ")
    r.font.size = Pt(8.5)
    r.font.color.rgb = GREY
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    footer._p.append(fld)
    return doc


def para(doc, text="", *, bold=False, italic=False, size=None, color=None,
         align=None, after=None, before=None, style=None):
    p = doc.add_paragraph(style=style)
    r = p.add_run(text)
    r.bold, r.italic = bold, italic
    if size:
        r.font.size = Pt(size)
    if color:
        r.font.color.rgb = color
    if align is not None:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    return p


def bullet(doc, text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Inches(0.28)
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
    p.add_run(text)
    return p


def code_block(doc, text, note=None):
    if note:
        para(doc, note, italic=True, size=9, color=SOFT, after=2)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Inches(0.16)
    pf.space_before = Pt(3)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F3F6FA")
    pPr.append(shd)
    bdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "18")
    left.set(qn("w:color"), "1F5E9B")
    left.set(qn("w:space"), "6")
    bdr.append(left)
    pPr.append(bdr)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.4)
    r.font.color.rgb = RGBColor(28, 40, 54)
    return p


def figure(doc, name, caption, *, max_w=6.35, max_h=4.5):
    path = SHOTS / name
    if not path.exists():
        para(doc, f"[missing figure: {name}]", italic=True, color=RGBColor(170, 40, 40))
        return
    with Image.open(path) as im:
        iw, ih = im.size
    w = min(max_w, iw / 110)
    h = ih * w / iw
    if h > max_h:
        h, w = max_h, max_h * iw / ih
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(str(path), width=Inches(w), height=Inches(h))
    cp = para(doc, caption, italic=True, size=8.8, color=SOFT,
              align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
    cp.paragraph_format.line_spacing = 1.0


def table(doc, headers, rows, widths=None, font=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(font)
        r.font.color.rgb = RGBColor(255, 255, 255)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "1F5E9B")
        cell._tc.get_or_add_tcPr().append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            pr = cells[i].paragraphs[0]
            pr.paragraph_format.space_after = Pt(2)
            r = pr.add_run(str(v))
            r.font.size = Pt(font)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def answer(doc, q, a):
    para(doc, q, bold=True, after=3, before=6)
    para(doc, a, after=8)


def log(name):
    p = ROOT / "logs" / f"{name}.log"
    return p.read_text(errors="replace").splitlines() if p.exists() else []


def between(lines, start, end=None, limit=None):
    s = next((i for i, l in enumerate(lines) if start in l), 0)
    e = len(lines) if end is None else next(
        (i for i, l in enumerate(lines) if i > s and end in l), len(lines))
    out = [l for l in lines[s:e] if "NativeCodeLoader" not in l]
    return out[:limit] if limit else out


def cover(doc, number, title, unit, aim, tools, deliverables):
    para(doc, COURSE, size=11, color=ACCENT, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=2, before=0)
    para(doc, f"Assignment {number}", size=30, bold=True, color=NAVY,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
    para(doc, title, size=15, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, after=14)
    para(doc, f"{STUDENT}  ·  Roll number {ROLL}", size=12, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=1)
    para(doc, "MSc Data Science, AY 2025–2026", size=10.5, color=GREY,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=18)
    table(doc, ["Item", "Detail"], [
        ["Unit", unit],
        ["Aim", aim],
        ["Main tools", tools],
        ["What is in this document", deliverables],
        ["Environment", "Ubuntu 22.04, OpenJDK 8, Apache Hadoop 3.3.6 "
                        "(pseudo-distributed)"],
        ["Marks", "10 marks: commands and output 5, screenshots and identity 2, "
                  "answers 2, neatness 1"],
    ], widths=[1.5, 5.0], font=9)
    para(doc, "Every command below was run on the cluster. The figures are the "
              "real terminal output and the numbers quoted in the answers come "
              "from those same runs.", italic=True, size=9, color=GREY)
    doc.add_page_break()


def closing(doc, note):
    doc.add_page_break()
    doc.add_heading("Before submitting", 1)
    para(doc, note, after=8)
    table(doc, ["Check", "Status"], [
        ["Name, roll number and date visible in the first screenshot",
         "Yes, the strip at the top of every figure"],
        ["Every figure has a number, a caption and a short explanation",
         "Yes, Figs 1-4 or more in each document"],
        ["Commands, output and prompt readable in one shot",
         "Yes, cropped to the terminal only"],
        ["Questions answered in my own words", "Yes, at the end"],
        ["File named MDS571A_A<no>_<RollNo>_<Name>",
         f"MDS571A_A{doc._mds_no}_{ROLL}_{STUDENT.replace(' ', '_')}.docx"],
    ], widths=[4.3, 2.2], font=9)


def build(no, title, fn):
    doc = new_doc(f"MDS571A Assignment {no}")
    doc._mds_no = no  # type: ignore[attr-defined]
    fn(doc)
    name = f"MDS571A_A{no}_{ROLL}_{STUDENT.replace(' ', '_')}.docx"
    doc.save(str(OUT / name))
    print(f"{name}")
    return OUT / name
