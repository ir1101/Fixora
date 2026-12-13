"""Build the Week 4 Word document, SRS v1.0, from the Markdown sources.

    python tools/build_srs_docs.py

Writes docs/requirements/RSMS_SRS_v1.0.docx: the whole of chapter 4 (the software requirements
specification, frozen at M2), Appendix B (the shop owner persona), Appendix C (the paper prototype
sketches and the stand-in review) and the references cited in them.

The Markdown files and the images in diagrams/png/ stay the source. Edit them, then run this script
again. Needs python-docx and Pillow (pip install python-docx pillow).
"""
import datetime

from docx.oxml.ns import qn

import build_feasibility_docs as base
import build_requirements_docs as req
from build_feasibility_docs import add_para, contents, cover, new_document, references
from build_feasibility_docs import render_markdown, split_row

DOCS = base.DOCS
OUT = DOCS / "requirements"
DATE = datetime.datetime(2026, 12, 13, 12, 0, 0)

# Column widths in cm (the text is 16.6 cm wide), keyed by the full header row, or else by its
# first two headers. Tables not listed here get the automatic widths of build_feasibility_docs.py.
WIDTHS = {
    ("ID", "Requirement", "Priority", "Increment"): [1.3, 11.3, 1.8, 2.2],
    ("ID", "Requirement", "Acceptance criterion", "Check"): [1.5, 2.5, 11.2, 1.4],
    ("ID", "Rule"): [1.2, 9.0, 2.6, 1.4, 2.4],
    ("ID", "Type"): [1.3, 2.7, 5.4, 7.2],
    ("No.", "Issue"): [1.0, 3.3, 1.5, 4.4, 4.6, 1.8],
    ("No.", "Assumption"): [1.0, 9.0, 6.6],
    ("No.", "Finding in v0.2"): [1.0, 8.4, 7.2],
    ("Candidate", "Seen in or raised by"): [3.0, 2.6, 4.4, 6.6],
    ("Requirement", "Use case"): [2.5, 1.7, 1.8, 2.2, 2.3, 3.4, 2.7],
    ("Module", "Functions"): [4.0, 7.6, 2.4, 2.6],
    ("Interface", "Requirement"): [3.0, 13.6],
    ("Version", "Date"): [1.6, 3.0, 3.4, 8.6],
    ("Member", "Name"): [1.6, 3.0, 5.0, 4.4, 2.6],
    ("ID", "Use case"): [1.2, 4.2, 3.3, 2.7, 3.0, 2.2],
    ("ID", "User story"): [1.1, 9.2, 2.4, 2.1, 1.8],
    ("Field", "Detail"): [3.4, 13.2],
    ("Term", "Meaning"): [3.4, 13.2],
    ("Role", "Use cases it may carry out"): [3.4, 13.2],
    ("Actor", "Role in the system"): [4.4, 12.2],
    ("Result", "Count"): [12.6, 4.0],
}
_auto_table = base.add_table


def add_table(doc, headers, rows, size=9.5, writing_space=False, widths=None):
    widths = widths or WIDTHS.get(tuple(headers)) or WIDTHS.get(tuple(headers[:2]))
    if widths and len(widths) != len(headers):
        widths = req.WIDTHS.get(tuple(headers[:2]))
    if widths and len(widths) != len(headers):
        widths = None
    table = _auto_table(doc, headers, rows, size=size, writing_space=writing_space, widths=widths)
    # Copy the cell widths into the table grid, which fixed-layout tables are drawn from.
    cells = table.rows[0].cells
    for col, cell in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), cells):
        col.set(qn("w:w"), str(int(cell.width.cm * 567)))
    return table


base.add_table = add_table  # render_markdown looks the function up in its own module

INTRO = """This document is the software requirements specification (SRS) for the Repair Shop Management System, version 1.0. It is chapter 4 of the project document and keeps that chapter's section numbers, so that cross-references from the other chapters still work.

Version 1.0 freezes the requirements (milestone M2). It settles the twelve issues that the Week 3 use cases and paper prototype review raised, records the decisions on the five candidate changes (change log C7), and adds external interfaces, a measure for every non-functional requirement, acceptance criteria for every requirement and the traceability matrix. Appendix B describes the shop owner persona and Appendix C holds the paper prototype review.

The project uses no field work (change log C4 and C5). The requirements rest on published research (chapter 3, Appendix A) and on a review by a team member playing the shop owner."""


def properties(doc):
    cp = doc.core_properties
    cp.author = base.AUTHOR
    cp.last_modified_by = base.AUTHOR
    cp.title = "RSMS Software Requirements Specification v1.0"
    cp.subject = "Fixora: Repair Shop Management System (RSMS)"
    cp.keywords = "RSMS, SRS, IEEE 830, MoSCoW, business rules, acceptance criteria, traceability"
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

    base.VERSION = "Version 1.0 (frozen, M2)"
    base.DATE_TEXT = "13 December 2026"
    doc = new_document()
    cover(doc, "Software Requirements Specification", "Software Engineering Course Project, WBS 2.3, 2.4 and 6.1, Week 4")
    contents(doc)

    # Document control: the chapter's header table, then its version history.
    header = [line for line in ch4.splitlines() if line.startswith("|")][:3]
    doc.add_heading("Document control", 1).paragraph_format.page_break_before = True
    add_table(doc, split_row(header[0]), [split_row(header[2])], size=10)
    history = req.section(ch4, "**Version history**", "## 4.1 Introduction")
    render_markdown(doc, history, req.heading_map)

    doc.add_heading("About this document", 1)
    for para in INTRO.split("\n\n"):
        add_para(doc, para)

    req.render_with_images(doc, req.section(ch4, "## 4.1 Introduction", "## Appendix B"), ch4_path,
                           req.heading_map)

    doc.add_page_break()
    req.render_with_images(doc, persona, persona_path, req.appendix_map)
    doc.add_page_break()
    req.render_with_images(doc, review, review_path, req.appendix_map)
    doc.add_page_break()
    references(doc, ch4 + persona + review)
    properties(doc)

    out = OUT / "RSMS_SRS_v1.0.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build()
