"""Build the Week 3 Word document from the Markdown sources.

    python tools/build_requirements_docs.py

Writes docs/requirements/RSMS_Use_Cases_and_Paper_Prototype.docx: the Week 3 parts of chapter 4
(users and roles, use cases, user stories, the paper prototype review summary and the issues for
SRS v1.0), Appendix B (the shop owner persona), Appendix C (the paper prototype sketches and the
stand-in review) and the references cited in them.

The Markdown files and the sketch images in diagrams/png/ stay the source. Edit them, export the
sketches again if they changed (python tools/export_diagrams.py), then run this script again.
Needs python-docx and Pillow (pip install python-docx pillow).
"""
import datetime
import re
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image

import build_feasibility_docs as base
from build_feasibility_docs import add_para, contents, cover, new_document, references
from build_feasibility_docs import render_markdown, split_row

ROOT = base.ROOT
DOCS = base.DOCS
OUT = DOCS / "requirements"
DATE = datetime.datetime(2026, 12, 12, 12, 0, 0)
IMAGE = re.compile(r"^!\[[^\]]*\]\(([^)]+)\)\s*$")

# Column widths in cm for the wide tables, keyed by their first two headers. The automatic widths
# in build_feasibility_docs.py squeeze the long text columns of these tables.
WIDTHS = {
    ("No.", "Screen"): [1.0, 1.9, 1.3, 5.5, 1.7, 1.7, 4.1],
    ("ID", "User story"): [1.1, 9.6, 2.5, 2.2, 1.8],
    ("No.", "Issue"): [1.0, 6.0, 2.4, 7.8],
    ("Task", "Scenario, as Prakash"): [1.1, 10.0, 3.3, 2.8],
    ("ID", "Use case"): [1.2, 4.4, 3.4, 2.8, 3.0, 2.4],
    ("Screen", "Use cases"): [3.4, 3.0, 3.6, 3.6, 3.6],
    ("When", "Who"): [2.8, 3.6, 10.8],
}
_auto_table = base.add_table


def add_table(doc, headers, rows, size=9.5, writing_space=False, widths=None):
    widths = widths or WIDTHS.get(tuple(headers[:2]))
    if widths and len(widths) != len(headers):
        widths = None  # the table has changed shape since Week 3: use automatic widths
    table = _auto_table(doc, headers, rows, size=size, writing_space=writing_space, widths=widths)
    # Copy the cell widths into the table grid, which fixed-layout tables are drawn from.
    cells = table.rows[0].cells
    for col, cell in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), cells):
        col.set(qn("w:w"), str(int(cell.width.cm * 567)))
    return table


base.add_table = add_table  # render_markdown looks the function up in its own module

INTRO = """This document holds the Week 3 requirements work (WBS 2.2) for the Repair Shop Management System. It is an extract from chapter 4 of the project document, the software requirements specification (SRS), and keeps that chapter's section numbers so that cross-references still work.

It contains the user roles and characteristics (section 4.2), the fifteen use cases (section 4.5), the user stories (section 4.6), a summary of the paper prototype review (section 4.7) and the issues to settle before the SRS is frozen in Week 4 (section 4.8). Appendix B describes the shop owner persona, and Appendix C holds the paper prototype sketches and the full record of the stand-in shop owner review.

The project uses no field work (change log C4 and C5), so a team member who did not draw the sketches played the shop owner, using the persona built from the Week 2 secondary research."""


def heading_map(level, text):
    """Chapter 4: ## becomes Heading 1, ### Heading 2 and #### Heading 3."""
    return max(1, level - 1), text


def appendix_map(level, text):
    """Appendices: the file's # title becomes Heading 1 and ## Heading 2."""
    return min(level, 3), text


def section(md, start, end=None):
    """The Markdown from the heading `start` up to the heading `end` (or the end of the file)."""
    i = md.index(start)
    j = md.index(end, i) if end else len(md)
    return md[i:j]


def add_image(doc, rel_path, source):
    path = (source.parent / rel_path).resolve()
    with Image.open(path) as im:
        w_px, h_px = im.size
        dpi = im.info.get("dpi", (150, 150))[0] or 150
    width = w_px / dpi * 2.54
    height = h_px / dpi * 2.54
    scale = min(1.0, 15.5 / width, 20.0 / height)
    doc.add_picture(str(path), width=Cm(width * scale))
    pic = doc.paragraphs[-1]
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.keep_with_next = True


def render_with_images(doc, md, source, hmap):
    """Render Markdown, placing each image line as a centred picture and its caption below it."""
    chunk, caption_next = [], False
    for line in md.splitlines():
        m = IMAGE.match(line.strip())
        if m:
            render_markdown(doc, "\n".join(chunk), hmap)
            chunk = []
            add_image(doc, m.group(1), source)
            caption_next = True
            continue
        if caption_next and line.strip().startswith("Figure "):
            add_para(doc, line.strip(), italic=True, size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
            caption_next = False
            continue
        if line.strip():
            caption_next = False
        chunk.append(line)
    render_markdown(doc, "\n".join(chunk), hmap)


def properties(doc):
    cp = doc.core_properties
    cp.author = base.AUTHOR
    cp.last_modified_by = base.AUTHOR
    cp.title = "RSMS Use Cases and Paper Prototype"
    cp.subject = "Fixora: Repair Shop Management System (RSMS)"
    cp.keywords = "RSMS, use cases, user stories, persona, paper prototype, heuristic review, Incremental"
    cp.comments = ""
    cp.created = DATE
    cp.modified = DATE
    cp.revision = 1


def build():
    ch4_path = DOCS / "chapters" / "04-srs.md"
    persona_path = OUT / "persona.md"
    review_path = OUT / "paper-prototype-review.md"
    ch4 = ch4_path.read_text(encoding="utf-8")
    persona = persona_path.read_text(encoding="utf-8")
    review = review_path.read_text(encoding="utf-8")

    base.VERSION = "Version 0.1 (draft for review)"
    base.DATE_TEXT = "12 December 2026"
    doc = new_document()
    cover(doc, "Use Cases and Paper Prototype", "Software Engineering Course Project, WBS 2.2, Week 3")
    contents(doc)

    # Document control from the chapter's header table.
    header = [line for line in ch4.splitlines() if line.startswith("|")][:3]
    doc.add_heading("Document control", 1).paragraph_format.page_break_before = True
    add_table(doc, split_row(header[0]), [split_row(header[2])], size=10)

    doc.add_heading("Introduction", 1)
    for para in INTRO.split("\n\n"):
        add_para(doc, para)

    doc.add_heading("4.2 Users and roles", 1)
    render_markdown(doc, section(ch4, "### 4.2.2 User classes", "### 4.2.4 Constraints"), heading_map)
    render_markdown(doc, section(ch4, "## 4.5 Use cases", "## 4.9 Acceptance criteria"), heading_map)

    doc.add_page_break()
    render_with_images(doc, persona, persona_path, appendix_map)
    doc.add_page_break()
    render_with_images(doc, review, review_path, appendix_map)
    doc.add_page_break()
    references(doc, ch4 + persona + review)
    properties(doc)

    out = OUT / "RSMS_Use_Cases_and_Paper_Prototype.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build()
