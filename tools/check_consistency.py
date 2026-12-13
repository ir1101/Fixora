"""Consistency check across the project documents (WBS 8.2).

    python tools/check_consistency.py

Checks, over the chapters and the other Markdown documents:

1. Citations: every Harvard citation in the text has an entry in the reference list (chapter 10),
   and every entry is cited somewhere.
2. Figures: every "Figure X.Y" mentioned has a caption, and no caption number is used twice.
3. Sections: every "section X.Y" written as "chapter N, section X.Y" or inside chapter X exists
   as a heading.
4. Identifiers: every requirement, business rule, use case, user story, acceptance criterion,
   risk, change, test case and defect named in the text is defined where it should be.
5. Style: no em dashes and no contractions (the project's writing rules).

Prints each problem with its file and line, and exits with 1 if there are any.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CHAPTERS = sorted((DOCS / "chapters").glob("*.md"))
OTHER = [DOCS / "project-plan.md", DOCS / "data-dictionary.md", DOCS / "change-log.md",
         DOCS / "meeting-log.md", DOCS / "requirements" / "persona.md",
         DOCS / "requirements" / "paper-prototype-review.md",
         DOCS / "feasibility" / "secondary-research.md", DOCS / "user-manual" / "user-manual.md",
         ROOT / "README.md", ROOT / "prototype" / "README.md"]
FILES = CHAPTERS + [p for p in OTHER if p.exists()]

problems = []


def report(path, line_no, message):
    problems.append(f"{path.relative_to(ROOT)}:{line_no}: {message}")


def lines_of(path):
    return path.read_text(encoding="utf-8").splitlines()


def prose(line):
    """The line without inline code, links' targets and URLs, which are not prose."""
    line = re.sub(r"`[^`]*`", "", line)
    line = re.sub(r"\]\([^)]*\)", "]", line)
    return re.sub(r"https?://\S+", "", line)


# ---- 1. citations --------------------------------------------------------------------------

ref_text = (DOCS / "chapters" / "10-conclusion.md").read_text(encoding="utf-8")
ref_block = ref_text[ref_text.index("## References"):]
ENTRY = re.compile(r"^(?P<authors>[^\n]+?) \((?P<year>\d{4}[a-z]?|n\.d\.)\)", re.M)
entries = {}
for m in ENTRY.finditer(ref_block):
    authors = m.group("authors").strip()
    first = re.split(r",| and |\(", authors)[0].strip()
    entries[(first, m.group("year"))] = authors
# Acts are cited by title and year, for example "Central Goods and Services Tax Act 2017".
ACT = re.compile(r"^(?P<title>[A-Z][^()\n]*? Act) (?P<year>\d{4})", re.M)
acts = {(m.group("title"), m.group("year")) for m in ACT.finditer(ref_block)}

NAME = r"[A-Z][A-Za-z'&.-]*(?: (?:of )?[A-Z][A-Za-z'&.-]*)*"
CITE_PAREN = re.compile(rf"\(({NAME})(?:,? (?:and|&) {NAME})?(?: et al\.)?, (\d{{4}}[a-z]?|n\.d\.)")
CITE_PAREN_MORE = re.compile(rf"; ({NAME})(?:,? (?:and|&) {NAME})?(?: et al\.)?, (\d{{4}}[a-z]?|n\.d\.)")
CITE_NARR = re.compile(rf"({NAME})(?:,? {NAME})*(?:,? (?:and|&) {NAME})?(?: et al\.)? \((\d{{4}}[a-z]?|n\.d\.)")
NOT_AUTHORS = {"Week", "Figure", "Table", "Version", "Release", "Increment", "Phase", "Rule",
               "Section", "Chapter", "Appendix", "Step", "Path", "Try"}
cited = set()


def first_surname(name):
    """The key a citation is matched on: the first author's name as the reference list gives it."""
    name = name.strip()
    for (first, year) in entries:
        if name == first or name.endswith(" " + first) or first.startswith(name):
            return first
    return name


for path in CHAPTERS + [DOCS / "requirements" / "paper-prototype-review.md",
                        DOCS / "requirements" / "persona.md",
                        DOCS / "feasibility" / "secondary-research.md"]:
    if path.name == "10-conclusion.md":
        text_lines = lines_of(path)[:lines_of(path).index("## References")]
    else:
        text_lines = lines_of(path)
    for n, raw in enumerate(text_lines, 1):
        line = prose(raw)
        found = [(m.group(1), m.group(2)) for m in CITE_PAREN.finditer(line)]
        found += [(m.group(1), m.group(2)) for m in CITE_PAREN_MORE.finditer(line)]
        found += [(m.group(1), m.group(2)) for m in CITE_NARR.finditer(line)]
        for name, year in found:
            words = name.split()
            # a narrative match may start with ordinary words; keep the trailing name words
            candidates = [" ".join(words[i:]) for i in range(len(words))]
            key = None
            for c in candidates:
                k = first_surname(c)
                if (k, year) in entries:
                    key = (k, year)
                    break
            if key:
                cited.add(key)
            elif words[-1] in NOT_AUTHORS or words[0] in NOT_AUTHORS:
                continue
            elif any((t, year) in acts for t in candidates):
                continue
            else:
                report(path, n, f"citation '{name}, {year}' has no reference list entry")

for (first, year), authors in sorted(entries.items()):
    if (first, year) not in cited:
        # entries cited only by a part of the name, such as an organisation's short name
        everywhere = "\n".join(p.read_text(encoding="utf-8") for p in FILES)
        short = first.split(" (")[0]
        if not re.search(re.escape(short) + r"[^\n]{0,80}" + re.escape(year), everywhere.replace(ref_block, "")):
            problems.append(f"docs/chapters/10-conclusion.md: reference '{authors} ({year})' is never cited")

# ---- 2. figures ----------------------------------------------------------------------------

CAPTION = re.compile(r"^Figure (\d+\.\d+):")
captions = {}
for path in CHAPTERS + [DOCS / "requirements" / "paper-prototype-review.md"]:
    for n, line in enumerate(lines_of(path), 1):
        m = CAPTION.match(line.strip())
        if m:
            if m.group(1) in captions:
                report(path, n, f"Figure {m.group(1)} has a second caption (first at {captions[m.group(1)]})")
            captions[m.group(1)] = f"{path.name}:{n}"
for path in FILES:
    for n, raw in enumerate(lines_of(path), 1):
        for m in re.finditer(r"Figures? (\d+\.\d+)(?: (?:to|and) (\d+\.\d+))?", raw):
            for num in filter(None, m.groups()):
                if num not in captions:
                    report(path, n, f"Figure {num} is mentioned but has no caption in the chapters")

# ---- 3. sections ---------------------------------------------------------------------------

headings = set()
for path in CHAPTERS:
    for line in lines_of(path):
        m = re.match(r"^#{2,4} (\d+\.\d+(?:\.\d+)?)\b", line)
        if m:
            headings.add(m.group(1))
for path in FILES:
    chapter = re.match(r"(\d+)-", path.name)
    for n, raw in enumerate(lines_of(path), 1):
        line = prose(raw)
        for m in re.finditer(r"(?:chapter (\d+), )?sections? (\d+\.\d+(?:\.\d+)?)", line):
            num = m.group(2)
            if num.split(".")[0] in {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10"} and \
                    num not in headings and (m.group(1) or chapter):
                report(path, n, f"section {num} does not exist")
            if m.group(1) and num.split(".")[0] != m.group(1):
                report(path, n, f"chapter {m.group(1)} has no section {num}")

# ---- 4. identifiers ------------------------------------------------------------------------

srs = (DOCS / "chapters" / "04-srs.md").read_text(encoding="utf-8")
ch7 = (DOCS / "chapters" / "07-estimation-and-risk.md").read_text(encoding="utf-8")
ch8 = (DOCS / "chapters" / "08-testing.md").read_text(encoding="utf-8")
log = (DOCS / "change-log.md").read_text(encoding="utf-8")
defined = set()
for text in (srs, ch7, ch8, log):
    defined |= set(re.findall(r"^\| ((?:FR|NFR|BR|UC|US|AC|ACN|R|C|TC|DEF-|BP|T|S|A)\d+(?:\.\d+)?) \|", text, re.M))
ID = re.compile(r"\b((?:NFR|FR|BR|UC|US|ACN|AC|TC|BP)\d+(?:\.\d+)?|DEF-\d+|R[1-9]\d?|C[1-9]\d?)\b")
RANGE = re.compile(r"\b([A-Z]+-?)(\d+(?:\.\d+)?) to \1?(\d+(?:\.\d+)?)\b")
for path in FILES:
    for n, raw in enumerate(lines_of(path), 1):
        line = prose(raw)
        line = RANGE.sub(lambda m: f"{m.group(1)}{m.group(2)} {m.group(1)}{m.group(3)}", line)
        for ident in ID.findall(line):
            if re.fullmatch(r"[RC]\d+", ident) and path.name in ("meeting-log.md",):
                continue
            if ident.startswith(("R", "C")) and re.fullmatch(r"[RC]\d+", ident):
                if ident not in defined:
                    report(path, n, f"{ident} is not in the risk register or the change log")
            elif ident not in defined:
                report(path, n, f"{ident} is not defined")

# ---- 5. style ------------------------------------------------------------------------------

CONTRACTION = re.compile(r"\b(?:don't|doesn't|isn't|aren't|can't|won't|wouldn't|shouldn't|"
                         r"couldn't|didn't|hasn't|haven't|it's|that's|there's|we're|they're|"
                         r"you're|let's|we'll|you'll|I'm|we've)\b", re.I)
for path in FILES:
    for n, raw in enumerate(lines_of(path), 1):
        line = prose(raw)
        if "—" in line:
            report(path, n, "em dash")
        m = CONTRACTION.search(line.replace("\u2019", "'"))
        if m:
            report(path, n, f"contraction '{m.group(0)}'")

for p in problems:
    print(p)
print(f"{len(problems)} problem(s) in {len(FILES)} files; {len(entries)} references, "
      f"{len(captions)} figures, {len(headings)} numbered sections checked.")
sys.exit(1 if problems else 0)
