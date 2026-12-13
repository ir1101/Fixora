"""Build the Week 7 Word document, Analysis and Design v1.0, from the Markdown sources.

    python tools/build_design_docs.py

Writes docs/design/RSMS_Analysis_and_Design_v1.0.docx: chapter 5 (analysis models), chapter 6
(design, frozen at M3), and as appendices the data dictionary, the traceability matrix from
chapter 4 (section 4.10) and the database schema in docs/design/rsms-schema.sql, with the
references cited in them.

The Markdown files, the SQL file and the images in diagrams/png/ stay the source. Edit them, then
run this script again. Needs python-docx and Pillow (pip install python-docx pillow).
"""
import datetime

from docx.shared import Pt

import build_feasibility_docs as base
import build_requirements_docs as req
import build_srs_docs as srs
from build_feasibility_docs import add_para, contents, cover, new_document, references
from build_feasibility_docs import render_markdown, split_row

DOCS = base.DOCS
OUT = DOCS / "design"
DATE = datetime.datetime(2026, 12, 13, 18, 0, 0)

# Column widths in cm (the text is 16.6 cm wide), keyed like those in build_srs_docs.py.
srs.WIDTHS.update({
    ("Owner", "Reviewer"): [4.6, 2.4, 1.6, 2.6, 5.4],
    ("Attribute", "Type"): [3.6, 2.6, 2.0, 1.6, 6.8],
    ("Change", "Reason"): [6.0, 10.6],
    ("Entity", "Meaning"): [3.4, 11.0, 2.2],
    ("Relationship", "Cardinality"): [8.0, 8.6],
    ("Attribute", "Values"): [5.0, 11.6],
    ("Setting", "Type"): [3.2, 3.4, 2.8, 7.2],
    ("Data store", "Entities it holds"): [3.4, 13.2],
    ("Item", "Convention"): [3.6, 8.6, 4.4],
    ("Table", "Primary key"): [3.4, 3.0, 3.2, 5.2, 1.8],
    ("Repeating group", "New relation (key)"): [6.6, 10.0],
    ("Relation", "Partial dependency"): [4.4, 6.4, 5.8],
    ("Relation", "Transitive dependency"): [2.4, 6.6, 7.6],
    ("Column", "Why it is kept on the row"): [6.6, 10.0],
    ("Decision", "Reason"): [8.0, 8.6],
    ("Decision", "Reason", "Alternative not chosen"): [4.4, 7.0, 5.2],
    ("Figure", "Screen"): [1.3, 2.6, 4.8, 7.9],
    ("No.", "Item checked"): [1.0, 2.8, 4.6, 4.6, 2.0, 1.6],
    ("Name", "Role"): [3.2, 3.6, 4.4, 2.4, 3.0],
    ("Tier or layer", "Responsibility"): [2.8, 8.4, 5.4],
    ("Class", "Main methods"): [2.4, 11.2, 3.0],
    ("From", "To"): [2.6, 2.6, 3.8, 3.8, 3.8],
    ("Figure", "Flow"): [1.3, 5.2, 5.6, 2.5, 2.0],
})

INTRO = """This document holds the analysis and design of the Repair Shop Management System, version 1.0. It is chapters 5 and 6 of the project document and keeps their section numbers, so that cross-references from the other chapters still work.

Version 1.0 freezes the design (milestone M3). It covers the whole system, all three increments, built from SRS v1.0 (chapter 4). Chapter 5 models what the system does: the data flow diagrams, the use case and activity diagrams and the entity relationship diagram. Chapter 6 says how it is built: the architecture, the class, sequence and state diagrams, the database schema, the wireframes, the component and deployment diagrams, and the design review.

Appendix D is the data dictionary, which decides every name used in both chapters. Appendix E is the traceability matrix from chapter 4, with its design element column filled in by this work. Appendix F is the database schema as SQL."""


def chapter_map(level, text):
    """A chapter file: # becomes Heading 1, ## Heading 2 and ### or deeper Heading 3."""
    return min(level, 3), text


def appendix_map(level, text):
    """An appendix: its # title is written by the caller; ## becomes Heading 2, ### Heading 3."""
    if level == 1:
        return None, text
    return min(level, 3), text


def chapter_body(md):
    """A chapter without its first table (the owner and status table goes in document control)."""
    lines = md.splitlines()
    out, skipped, i = [], False, 0
    while i < len(lines):
        if not skipped and lines[i].startswith("|"):
            while i < len(lines) and lines[i].startswith("|"):
                i += 1
            skipped = True
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def add_code(doc, text):
    """Add an SQL listing in a small monospaced font, one paragraph per line."""
    for line in text.splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(7.5)


def properties(doc):
    cp = doc.core_properties
    cp.author = base.AUTHOR
    cp.last_modified_by = base.AUTHOR
    cp.title = "RSMS Analysis and Design v1.0"
    cp.subject = "Fixora: Repair Shop Management System (RSMS)"
    cp.keywords = ("RSMS, DFD, ER diagram, UML, data dictionary, normalisation, schema, "
                   "wireframes, design review")
    cp.comments = ""
    cp.created = DATE
    cp.modified = DATE
    cp.revision = 1


def build():
    ch4_path = DOCS / "chapters" / "04-srs.md"
    ch5_path = DOCS / "chapters" / "05-analysis-models.md"
    ch6_path = DOCS / "chapters" / "06-design.md"
    dd_path = DOCS / "data-dictionary.md"
    sql_path = OUT / "rsms-schema.sql"
    ch4 = ch4_path.read_text(encoding="utf-8")
    ch5 = ch5_path.read_text(encoding="utf-8")
    ch6 = ch6_path.read_text(encoding="utf-8")
    dd = dd_path.read_text(encoding="utf-8")
    sql = sql_path.read_text(encoding="utf-8")

    base.VERSION = "Version 1.0 (frozen, M3)"
    base.DATE_TEXT = "13 December 2026"
    doc = new_document()
    cover(doc, "Analysis and Design", "Software Engineering Course Project, WBS 3.1 to 3.3 and 4.1 to 4.4, Weeks 5 to 7")
    contents(doc)

    doc.add_heading("Document control", 1).paragraph_format.page_break_before = True
    for path, md in ((ch5_path, ch5), (ch6_path, ch6)):
        table = [line for line in md.splitlines() if line.startswith("|")][:3]
        add_para(doc, md.splitlines()[0].lstrip("# ").strip(), bold=True)
        srs.add_table(doc, split_row(table[0]), [split_row(table[2])], size=9.5)
        doc.add_paragraph()

    doc.add_heading("About this document", 1)
    for para in INTRO.split("\n\n"):
        add_para(doc, para)

    for path, md in ((ch5_path, ch5), (ch6_path, ch6)):
        doc.add_page_break()
        req.render_with_images(doc, chapter_body(md), path, chapter_map)

    doc.add_page_break()
    doc.add_heading("Appendix D: Data dictionary", 1)
    req.render_with_images(doc, dd, dd_path, appendix_map)

    doc.add_page_break()
    doc.add_heading("Appendix E: Traceability matrix", 1)
    matrix = req.section(ch4, "## 4.10 Traceability matrix", "## 4.11 ")
    matrix = matrix.split("\n", 1)[1]
    add_para(doc, "Copied from chapter 4, section 4.10, as it stood when this file was "
                  "built. The test column is filled in from Week 8.", italic=True)
    render_markdown(doc, matrix, appendix_map)

    doc.add_page_break()
    doc.add_heading("Appendix F: Database schema", 1)
    add_para(doc, "The file docs/design/rsms-schema.sql, explained in section 6.5. It loads into "
                  "SQLite as it stands.", italic=True)
    add_code(doc, sql)

    doc.add_page_break()
    references(doc, ch5 + ch6 + dd)
    properties(doc)

    out = OUT / "RSMS_Analysis_and_Design_v1.0.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build()
