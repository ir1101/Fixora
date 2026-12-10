"""Build the Week 2 Word documents from the Markdown sources.

    python tools/build_feasibility_docs.py

Writes, in docs/feasibility/:
  RSMS_Feasibility_Report.docx   chapter 3, Appendix A (interview notes) and Appendix B (interview guide)
  RSMS_Shop_Visit_Pack.docx      printable interview guide, observation checklist and notes sheets

The Markdown files stay the source. Edit them, then run this script again.
Needs python-docx (pip install python-docx).
"""
import datetime
import math
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "feasibility"
AUTHOR = "RSMS project team"
NAVY = RGBColor(0x1F, 0x38, 0x64)
DATE_TEXT = "10 December 2026"
VERSION = "Version 0.1 (draft: shop visit findings to add)"

TEAM = [
    ("1", "Parth Bagwe", "24BDS0284", "Project lead and data modeller"),
    ("2", "Aruhi Sharma", "24BCT0193", "Requirements analyst and tester"),
    ("3", "Shravya Sinha", "24BCE2077", "Project lead and data modeller"),
    ("4", "Dheeraj Rao", "24BCE0972", "System designer"),
    ("5", "Ishu Raj", "24BDS0255", "UI designer and developer"),
    ("6", "Samriddhi Shaw", "24BCE0472", "Requirements analyst and tester"),
]


# ---------------------------------------------------------------- document set-up
def new_document():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    for name, size in [("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)]:
        s = doc.styles[name]
        s.font.name = "Calibri"
        s.font.size = Pt(size)
        s.font.color.rgb = NAVY
        s.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Cm(2.2)
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    page_number_footer(sec)
    return doc


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for tag, txt in [("begin", None), (None, "PAGE"), ("end", None)]:
        if tag:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tag)
            r._r.append(f)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def text_width(section):
    return (section.page_width - section.left_margin - section.right_margin) / 360000  # cm


# ---------------------------------------------------------------- inline Markdown
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def add_inline(p, text, size=None, bold=False, italic=False):
    text = text.replace("[ ]", "☐")
    for part in INLINE.split(text):
        if not part:
            continue
        b, i, code = bold, italic, False
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("`") and part.endswith("`"):
            part, code = part[1:-1], True
        elif part.startswith("[") and "](" in part:
            part = part[1:part.index("](")]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        r = p.add_run(part)
        r.bold, r.italic = b, i
        if code:
            r.font.name = "Consolas"
            r.font.size = Pt((size or 11) - 1.5)
        elif size:
            r.font.size = Pt(size)
    return p


# ---------------------------------------------------------------- block writers
def add_para(doc, text, size=None, bold=False, italic=False, align=None, space_after=6):
    p = doc.add_paragraph()
    add_inline(p, text, size, bold, italic)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_table(doc, headers, rows, size=9.5, writing_space=False, widths=None):
    width = text_width(doc.sections[-1])
    if widths is None:
        # Each column gets room for its longest word, then the spare width goes by content length.
        mins, weights = [], []
        for i, h in enumerate(headers):
            texts = [h] + [r[i] for r in rows if i < len(r)]
            word = max(len(w) for t in texts for w in (t.split() or [""]))
            mins.append(0.21 * max(word, 2) * size / 9.5 + 0.4)
            longest = max(len(t) for t in texts)
            if writing_space and sum(1 for t in texts[1:] if not t.strip()) > len(rows) / 2:
                longest = max(longest, 45)  # mostly blank: leave room to write by hand
            weights.append(min(55, max(4, longest)) ** 0.9)
        spare = width - sum(mins)
        if spare > 0:
            widths = [m + spare * w / sum(weights) for m, w in zip(mins, weights)]
        else:
            widths = [m * width / sum(mins) for m in mins]
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        add_inline(c.paragraphs[0], h, size, bold=True)
        for r in c.paragraphs[0].runs:
            r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, "1F3864")
    for row in rows:
        cells = t.add_row().cells
        for i in range(len(headers)):
            v = row[i] if i < len(row) else ""
            cells[i].text = ""
            add_inline(cells[i].paragraphs[0], v, size)
        if writing_space and any(not v.strip() for v in row):
            t.rows[-1].height = Cm(1.1)
            t.rows[-1].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    trPr = t.rows[0]._tr.get_or_add_trPr()
    h = OxmlElement("w:tblHeader")
    h.set(qn("w:val"), "true")
    trPr.append(h)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
        trPr2 = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        trPr2.append(cs)
    if len(rows) <= 12:
        for row in t.rows[:-1]:
            for c in row.cells:
                for pp in c.paragraphs:
                    pp.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def render_markdown(doc, md, heading_map, skip_first_table=False, table_size=9.5, writing_space=False):
    """Render a Markdown subset: headings, paragraphs, bullets, numbered lists, tables, quotes."""
    lines = md.splitlines()
    i, skipped_table = 0, not skip_first_table
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level, text = heading_map(len(m.group(1)), m.group(2))
            if level is not None:
                hp = doc.add_heading("", level)
                add_inline(hp, text)
                hp.paragraph_format.keep_with_next = True
            i += 1
            continue
        if s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            if not skipped_table:
                skipped_table = True
                continue
            headers = split_row(block[0])
            rows = [split_row(b) for b in block[2:]]
            add_table(doc, headers, rows, size=table_size, writing_space=writing_space)
            continue
        if s.startswith(">"):
            text = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                text.append(lines[i].strip().lstrip(">").strip())
                i += 1
            p = add_para(doc, " ".join(text), italic=True)
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.right_indent = Cm(1.0)
            continue
        if s.startswith("- "):
            while i < len(lines) and lines[i].strip().startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                add_inline(p, lines[i].strip()[2:])
                i += 1
            continue
        if re.match(r"^\d+\.\s", s):
            # Manual numbers, so that each list restarts at 1 in Word.
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i].strip()):
                num, text = lines[i].strip().split(" ", 1)
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.9)
                p.paragraph_format.first_line_indent = Cm(-0.6)
                p.paragraph_format.space_after = Pt(2)
                add_inline(p, f"{num}\t{text}")
                p.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
                i += 1
            doc.add_paragraph().paragraph_format.space_after = Pt(0)
            continue
        text = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||>|- |\d+\.\s)", lines[i].strip()):
            text.append(lines[i].strip())
            i += 1
        p = add_para(doc, " ".join(text))
        j = i
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j < len(lines) and lines[j].strip().startswith(("|", "1.", "- ")):
            p.paragraph_format.keep_with_next = True


# ---------------------------------------------------------------- shared pieces
def cover(doc, subtitle, line2):
    for _ in range(4):
        doc.add_paragraph()
    p = add_para(doc, "Fixora", bold=True, size=32, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    p.runs[0].font.color.rgb = NAVY
    add_para(doc, "Repair Shop Management System (RSMS)", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    add_para(doc, subtitle, size=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, line2, italic=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()
    add_para(doc, "Team number: ____________", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    add_table(doc, ["Member", "Name", "Registration no.", "Role"], TEAM, size=10, widths=[1.8, 4.6, 3.6, 6.5])
    add_para(doc, f"{VERSION}        {DATE_TEXT}", align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()


def contents(doc):
    p = add_para(doc, "Contents", bold=True, size=16, space_after=8)
    p.runs[0].font.color.rgb = NAVY
    p = doc.add_paragraph()
    r = p.add_run()
    for tag, txt in [("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), (None, None), ("end", None)]:
        if tag:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tag)
            r._r.append(f)
        elif txt:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)
        else:
            t = OxmlElement("w:t")
            t.text = "Right-click and choose Update Field to show the contents."
            r._r.append(t)


def references(doc, cited_text):
    """Copy the Harvard entries from chapter 10 that the cited text refers to."""
    ch10 = (DOCS / "chapters" / "10-conclusion.md").read_text(encoding="utf-8")
    refs = ch10.split("## References", 1)[1].strip().split("\n\n")
    doc.add_heading("References", 1)
    for ref in refs:
        key = ref.split(" (")[0]
        first = key.split(",")[0].split(" ")[0]
        year = re.search(r"\((\d{4}|n\.d\.)\)", ref)
        year = year.group(1) if year else ""
        if first in cited_text and (year in cited_text or not year):
            p = add_para(doc, ref, size=10)
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.first_line_indent = Cm(-0.8)


def properties(doc, title, keywords):
    cp = doc.core_properties
    cp.author = AUTHOR
    cp.last_modified_by = AUTHOR
    cp.title = title
    cp.subject = "Fixora: Repair Shop Management System (RSMS)"
    cp.keywords = keywords
    cp.comments = ""
    cp.created = datetime.datetime(2026, 12, 10, 12, 0, 0)
    cp.modified = datetime.datetime(2026, 12, 10, 12, 0, 0)
    cp.revision = 1


def landscape_section(doc):
    first = doc.sections[0]
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = first.page_height, first.page_width
    sec.left_margin = sec.right_margin = Cm(1.6)
    sec.top_margin = sec.bottom_margin = Cm(1.6)
    return sec


# ---------------------------------------------------------------- the two documents
def build_report():
    ch3 = (DOCS / "chapters" / "03-feasibility-study.md").read_text(encoding="utf-8")
    guide = (OUT / "interview-guide.md").read_text(encoding="utf-8")
    doc = new_document()
    cover(doc, "Feasibility Study Report", "Software Engineering Course Project, WBS 2.1, Week 2")
    contents(doc)

    # Document control from the chapter's header table.
    header = [l for l in ch3.splitlines() if l.startswith("|")][:3]
    doc.add_heading("Document control", 1).paragraph_format.page_break_before = True
    add_table(doc, split_row(header[0]), [split_row(header[2])], size=10)

    def ch3_map(level, text):
        if level == 1:
            return 1, "Introduction"
        m = re.match(r"^3\.(\d+)\s+(.*)$", text)
        if m and level == 2:
            return 1, f"{m.group(1)}. {m.group(2)}"
        m = re.match(r"^3\.(\d+\.\d+)\s+(.*)$", text)
        if m:
            return 2, f"{m.group(1)} {m.group(2)}"
        return (1 if level == 2 else level - 1), text

    render_markdown(doc, ch3, ch3_map, skip_first_table=True)
    add_para(doc, "The notes template is in docs/feasibility/interview-notes.md, and a printable copy is in "
                  "RSMS_Shop_Visit_Pack.docx.", italic=True)

    doc.add_page_break()
    counter = {"n": 0}

    def guide_map(level, text):
        if level == 1:
            return 1, "Appendix B: Interview guide and observation checklist"
        if level == 2:
            counter["n"] += 1
            return 2, f"B.{counter['n']} {text}"
        return 3, text

    render_markdown(doc, guide, guide_map, table_size=9)
    doc.add_page_break()
    references(doc, ch3 + guide)
    properties(doc, "RSMS Feasibility Study Report", "RSMS, feasibility study, RAD")
    out = OUT / "RSMS_Feasibility_Report.docx"
    doc.save(out)
    print("saved", out)


def build_pack():
    guide = (OUT / "interview-guide.md").read_text(encoding="utf-8")
    notes = (OUT / "interview-notes.md").read_text(encoding="utf-8")
    doc = new_document()
    cover(doc, "Shop Visit Pack", "Interview guide, observation checklist and notes sheets, Week 2 (14 to 20 December 2026)")

    def guide_map(level, text):
        return (1 if level <= 2 else 2), text

    render_markdown(doc, guide, guide_map, table_size=9)

    landscape_section(doc)

    def notes_map(level, text):
        return min(level, 3), text

    parts = re.split(r"(?m)^(?=## Shop B|## Comparison)", notes)
    for n, part in enumerate(parts):
        if n:
            doc.add_page_break()
        render_markdown(doc, part, notes_map, table_size=9, writing_space=True)
    properties(doc, "RSMS Shop Visit Pack", "RSMS, interviews, observation")
    out = OUT / "RSMS_Shop_Visit_Pack.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build_report()
    build_pack()
