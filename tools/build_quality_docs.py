"""Build the Week 11 Word document, Quality, Maintenance and User Manual v1.0, from Markdown.

    python tools/build_quality_docs.py

Writes docs/user-manual/RSMS_Quality_and_User_Manual_v1.0.docx: chapter 9 (quality metrics,
maintenance plan, configuration management) and, as Appendix I, the user manual in
docs/user-manual/user-manual.md with its screenshots, followed by the references cited.

The Markdown files and the images stay the source. Edit them, then run this script again.
Needs python-docx and Pillow (pip install python-docx pillow).
"""
import datetime
import re

from docx.shared import Pt

import build_design_docs as design
import build_feasibility_docs as base
import build_requirements_docs as req
import build_srs_docs as srs
from build_feasibility_docs import add_para, contents, cover, new_document, references
from build_feasibility_docs import split_row

DOCS = base.DOCS
OUT = DOCS / "user-manual"
DATE = datetime.datetime(2026, 12, 13, 23, 0, 0)
FENCE = re.compile(r"^```.*?$\n(.*?)^```\s*$", re.S | re.M)

srs.WIDTHS.update({
    ("Metric", "Measure"): [3.0, 5.6, 8.0],
    ("Maintenance type", "Example for RSMS"): [2.6, 7.6, 6.4],
    ("Step", "What happens"): [2.8, 10.4, 3.4],
    ("When", "Task"): [4.0, 10.2, 2.4],
    ("ID", "Item"): [1.2, 4.2, 6.0, 5.2],
    ("Baseline", "Milestone"): [2.4, 2.4, 4.6, 4.6, 2.6],
    ("Task", "Front desk"): [7.6, 3.0, 3.0, 3.0],
    ("Message", "What it means"): [5.6, 5.4, 5.6],
})

INTRO = """This document holds the quality, maintenance and configuration management chapter of the Repair Shop Management System project, version 1.0, and the user manual for Increment 1. Chapter 9 keeps its section numbers, so that cross-references from the other chapters still work.

Section 9.1 measures the Increment 1 build: size, complexity, defects, tests and coverage. Section 9.2 plans maintenance after delivery, section 9.3 lists the configuration items and the baselines at each milestone, and Appendix I is the user manual written for the shop's staff, with screenshots taken from demo data.

The effort and milestone rows of section 9.1 are left for the team to fill in from its own records."""


def render_with_code(doc, md, source, hmap):
    """Render Markdown with images, writing fenced code blocks in a monospaced font."""
    pos = 0
    for m in FENCE.finditer(md):
        req.render_with_images(doc, md[pos:m.start()], source, hmap)
        for line in m.group(1).rstrip("\n").splitlines():
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.left_indent = Pt(12)
            run = p.add_run(line if line else " ")
            run.font.name = "Consolas"
            run.font.size = Pt(9)
        doc.add_paragraph().paragraph_format.space_after = Pt(0)
        pos = m.end()
    req.render_with_images(doc, md[pos:], source, hmap)


def properties(doc):
    cp = doc.core_properties
    cp.author = base.AUTHOR
    cp.last_modified_by = base.AUTHOR
    cp.title = "RSMS Quality, Maintenance and User Manual v1.0"
    cp.subject = "Fixora: Repair Shop Management System (RSMS)"
    cp.keywords = ("RSMS, quality metrics, defect density, cyclomatic complexity, maintenance, "
                   "configuration management, baselines, user manual")
    cp.comments = ""
    cp.created = DATE
    cp.modified = DATE
    cp.revision = 1


def build():
    ch9_path = DOCS / "chapters" / "09-quality-and-maintenance.md"
    um_path = OUT / "user-manual.md"
    ch9 = ch9_path.read_text(encoding="utf-8")
    um = um_path.read_text(encoding="utf-8")

    base.VERSION = "Version 1.0"
    base.DATE_TEXT = "13 December 2026"
    doc = new_document()
    cover(doc, "Quality, Maintenance and User Manual",
          "Software Engineering Course Project, WBS 7.1 to 7.4, Week 11")
    contents(doc)

    doc.add_heading("Document control", 1).paragraph_format.page_break_before = True
    table = [line for line in ch9.splitlines() if line.startswith("|")][:3]
    add_para(doc, ch9.splitlines()[0].lstrip("# ").strip(), bold=True)
    srs.add_table(doc, split_row(table[0]), [split_row(table[2])], size=9.5,
                  widths=[4.6, 2.4, 1.6, 2.6, 5.4])
    doc.add_paragraph()

    doc.add_heading("About this document", 1)
    for para in INTRO.split("\n\n"):
        add_para(doc, para)

    doc.add_page_break()
    render_with_code(doc, design.chapter_body(ch9), ch9_path, design.chapter_map)

    doc.add_page_break()
    doc.add_heading("Appendix I: User manual", 1)
    render_with_code(doc, um, um_path, design.appendix_map)

    doc.add_page_break()
    references(doc, ch9 + um)
    properties(doc)

    out = OUT / "RSMS_Quality_and_User_Manual_v1.0.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build()
