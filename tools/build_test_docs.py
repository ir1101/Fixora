"""Build the Weeks 8 to 10 Word document, Estimation and Testing v1.0, from the Markdown sources.

    python tools/build_test_docs.py

Writes docs/testing/RSMS_Estimation_and_Testing_v1.0.docx: chapter 7 (estimation, schedule and
risk, refined in Week 8), chapter 8 (test plan, test cases, M4 review sheet, basis path test,
defect log and test report, Weeks 9 and 10), and as appendices the function point count from
chapter 5 (section 5.8) and the traceability matrix from chapter 4 (section 4.10), with the
references cited in them.

The Markdown files and the images in diagrams/png/ stay the source. Edit them, then run this
script again. Needs python-docx and Pillow (pip install python-docx pillow).
"""
import datetime

import build_design_docs as design
import build_feasibility_docs as base
import build_requirements_docs as req
import build_srs_docs as srs
from build_feasibility_docs import add_para, contents, cover, new_document, references
from build_feasibility_docs import render_markdown, split_row

DOCS = base.DOCS
OUT = DOCS / "testing"
DATE = datetime.datetime(2026, 12, 13, 22, 0, 0)

# Column widths in cm (the text is 16.6 cm wide), keyed like those in build_srs_docs.py.
srs.WIDTHS.update({
    ("Module", "Estimated KLOC"): [9.0, 4.0, 3.6],
    ("Measure", "Value"): [5.0, 5.6, 6.0],
    ("Scope", "Week 1 estimate (KLOC)"): [4.6, 4.0, 4.0, 4.0],
    ("Quantity", "Formula"): [4.0, 6.0, 6.6],
    ("Quantity", "Formula", "Week 1 (6.0 KLOC)", "Week 8 (5.9 KLOC)"): [4.2, 4.4, 4.0, 4.0],
    ("Item", "Amount (₹)"): [4.0, 3.0, 9.6],
    ("Item", "Cash cost (₹)"): [3.4, 2.6, 10.6],
    ("Item", "Person-months"): [11.6, 5.0],
    ("Node", "Duration"): [4.4, 1.8, 1.6, 1.6, 1.6, 1.6, 1.4, 2.6],
    ("ID", "Risk"): [1.0, 6.0, 2.0, 1.6, 6.0],
    ("Week", "Risk"): [1.2, 1.6, 6.6, 7.2],
    ("Level or technique", "What it covers"): [4.4, 10.8, 1.4],
    ("Item", "Detail"): [3.6, 13.0],
    ("Input", "Valid classes"): [3.4, 6.8, 6.4],
    ("Input", "Limit"): [4.0, 3.6, 4.6, 4.4],
    ("ID", "Requirement and criterion"): [1.1, 1.5, 1.4, 2.7, 3.0, 3.5, 2.2, 1.2],
    ("No.", "Task"): [1.0, 11.0, 4.6],
    ("Finding", "In the build"): [1.6, 10.0, 5.0],
    ("Try", "Start time"): [1.4, 3.6, 3.6, 4.2, 3.8],
    ("Browser and device", "Version"): [4.6, 2.0, 1.2, 1.2, 1.2, 1.2, 1.2, 4.0],
    ("No.", "Screen"): [1.0, 2.0, 1.2, 6.4, 1.8, 1.6, 2.6],
    ("Method", "Working"): [3.4, 10.8, 2.4],
    ("Path", "Nodes"): [1.2, 3.4, 3.6, 3.0, 4.2, 1.2],
    ("Test", "Part covered"): [7.0, 8.2, 1.4],
    ("ID", "Found in"): [1.4, 1.2, 1.8, 5.0, 1.4, 1.4, 2.6, 1.8],
    ("Module", "What it tests"): [3.8, 5.0, 2.8, 1.6, 1.6, 1.4],
    ("Item", "Result"): [3.8, 12.8],
    ("Internal logical file", "Entities (record types)"): [3.4, 4.8, 2.2, 2.2, 2.0, 2.0],
    ("External input", "Requirement"): [4.4, 2.0, 4.4, 2.0, 1.8, 2.0],
    ("External output", "Requirement"): [4.2, 1.8, 4.8, 2.0, 1.8, 2.0],
    ("External inquiry", "Requirement"): [4.4, 2.0, 4.4, 2.0, 1.8, 2.0],
    ("Function type", "Low"): [5.6, 1.8, 2.0, 1.8, 2.0, 3.4],
    ("No.", "Characteristic"): [1.0, 4.6, 1.6, 9.4],
    ("Scope", "Unadjusted"): [6.6, 5.0, 5.0],
})

INTRO = """This document holds the estimation and testing of the Repair Shop Management System, version 1.0. It is chapters 7 and 8 of the project document and keeps their section numbers, so that cross-references from the other chapters still work.

Chapter 7 is the project management chapter refined in Week 8: the first-cut size checked against a function point count and the code of Increment 1, the COCOMO effort and budget, a forward and backward pass over the activity network, and the risk register. Chapter 8 is the testing of Increment 1: the test plan and the black-box test cases (Week 9), the record sheet for the M4 review, and the basis path test, defect log and test report (Week 10).

Appendix G is the function point count from chapter 5, section 5.8, which chapter 7 uses. Appendix H is the traceability matrix from chapter 4, with the test cases filled in. The full output of the test run is in docs/testing/test-run-2026-12-13.txt in the repository.

The tables for the M4 review (section 8.5) and the sign-off are left blank for the team to fill in at the Week 9 demo."""


def properties(doc):
    cp = doc.core_properties
    cp.author = base.AUTHOR
    cp.last_modified_by = base.AUTHOR
    cp.title = "RSMS Estimation and Testing v1.0"
    cp.subject = "Fixora: Repair Shop Management System (RSMS)"
    cp.keywords = ("RSMS, function points, COCOMO, critical path, risk register, test plan, "
                   "equivalence partitioning, boundary values, basis path, defect log, test report")
    cp.comments = ""
    cp.created = DATE
    cp.modified = DATE
    cp.revision = 1


def build():
    ch4_path = DOCS / "chapters" / "04-srs.md"
    ch5_path = DOCS / "chapters" / "05-analysis-models.md"
    ch7_path = DOCS / "chapters" / "07-estimation-and-risk.md"
    ch8_path = DOCS / "chapters" / "08-testing.md"
    ch4 = ch4_path.read_text(encoding="utf-8")
    ch5 = ch5_path.read_text(encoding="utf-8")
    ch7 = ch7_path.read_text(encoding="utf-8")
    ch8 = ch8_path.read_text(encoding="utf-8")

    base.VERSION = "Version 1.0"
    base.DATE_TEXT = "13 December 2026"
    doc = new_document()
    cover(doc, "Estimation and Testing",
          "Software Engineering Course Project, WBS 1.2 and 6.2 to 6.4, Weeks 8 to 10")
    contents(doc)

    doc.add_heading("Document control", 1).paragraph_format.page_break_before = True
    for md in (ch7, ch8):
        table = [line for line in md.splitlines() if line.startswith("|")][:3]
        add_para(doc, md.splitlines()[0].lstrip("# ").strip(), bold=True)
        srs.add_table(doc, split_row(table[0]), [split_row(table[2])], size=9.5,
                      widths=[4.6, 2.4, 1.6, 2.6, 5.4])
        doc.add_paragraph()

    doc.add_heading("About this document", 1)
    for para in INTRO.split("\n\n"):
        add_para(doc, para)

    for path, md in ((ch7_path, ch7), (ch8_path, ch8)):
        doc.add_page_break()
        req.render_with_images(doc, design.chapter_body(md), path, design.chapter_map)

    doc.add_page_break()
    doc.add_heading("Appendix G: Function point count", 1)
    fp = ch5[ch5.index("## 5.8 Function point count"):]
    add_para(doc, "Copied from chapter 5, section 5.8.", italic=True)
    render_markdown(doc, fp.split("\n", 1)[1], design.appendix_map)

    doc.add_page_break()
    doc.add_heading("Appendix H: Traceability matrix", 1)
    matrix = req.section(ch4, "## 4.10 Traceability matrix", "## 4.11 ")
    add_para(doc, "Copied from chapter 4, section 4.10, with the test cases of chapter 8.",
             italic=True)
    render_markdown(doc, matrix.split("\n", 1)[1], design.appendix_map)

    doc.add_page_break()
    references(doc, ch7 + ch8 + fp)
    properties(doc)

    OUT.mkdir(exist_ok=True)
    out = OUT / "RSMS_Estimation_and_Testing_v1.0.docx"
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build()
