"""Check that entity and attribute names match across the design (risk R2, WBS 4.4).

The data dictionary (docs/data-dictionary.md) decides every name. This script reads it and
compares it with:

1. the design schema, docs/design/rsms-schema.sql (tables, columns, NOT NULL against M/O);
2. the ER diagram, diagrams/05-er-diagram.puml (entities, attributes, the * mandatory mark);
3. the class diagram, diagrams/06-class-diagram.puml (classes; attributes other than keys);
4. the DFDs, diagrams/05-dfd-level-*.puml (entity names on flows to and from each data store);
5. the prototype schema, prototype/rsms/data_access/schema.sql (each table it builds must be
   the same as the design schema's table).

Usage: python tools/check_names.py
Prints one line per check and exits with status 1 if any name does not match.
"""
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DICTIONARY = ROOT / "docs" / "data-dictionary.md"
DESIGN_SCHEMA = ROOT / "docs" / "design" / "rsms-schema.sql"
PROTOTYPE_SCHEMA = ROOT / "prototype" / "rsms" / "data_access" / "schema.sql"
ER_DIAGRAM = ROOT / "diagrams" / "05-er-diagram.puml"
CLASS_DIAGRAM = ROOT / "diagrams" / "06-class-diagram.puml"
DFDS = sorted((ROOT / "diagrams").glob("05-dfd-level-*.puml"))


def read_dictionary():
    """Return {entity: {attribute: (key, mandatory)}} and {store: set of entities}."""
    text = DICTIONARY.read_text(encoding="utf-8")
    entities = {}
    entity_section = text.split("## Entities", 1)[1].split("## Relationships", 1)[0]
    for block in re.split(r"^### ", entity_section, flags=re.M)[1:]:
        name, _, body = block.partition("\n")
        name = name.strip()
        rows = re.findall(r"^\| ([a-z_]+) \|[^|]+\|([^|]*)\|([^|]+)\|", body, flags=re.M)
        if rows:
            entities[name] = {attr: (key.strip(), mo.strip()) for attr, key, mo in rows}
    stores = {}
    section = text.split("## Data stores", 1)[1]
    for store, names in re.findall(r"^\| (D\d) [A-Za-z ]+ \| ([^|]+) \|", section, flags=re.M):
        stores[store] = {n.strip() for n in names.split(",")}
    return entities, stores


def schema_tables(path):
    """Return {table: {column: notnull}} for an SQL schema file."""
    db = sqlite3.connect(":memory:")
    db.executescript(path.read_text(encoding="utf-8"))
    tables = {}
    for (table,) in db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"):
        cols = db.execute(f"PRAGMA table_info({table})").fetchall()
        tables[table] = {c[1]: bool(c[3]) or bool(c[5]) for c in cols}
    return tables


def schema_definitions(path):
    """Return {table: normalised CREATE TABLE text} for an SQL schema file."""
    db = sqlite3.connect(":memory:")
    db.executescript(path.read_text(encoding="utf-8"))
    return {name: " ".join(sql.split()) for name, sql in db.execute(
        "SELECT name, sql FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")}


def puml_blocks(path, keyword):
    """Return {name: [attribute lines]} for each `entity` or `class` block in a PlantUML file."""
    text = path.read_text(encoding="utf-8")
    blocks = {}
    for name, body in re.findall(rf"^{keyword} (\w+) \{{\n(.*?)^\}}", text, flags=re.M | re.S):
        blocks[name] = [line.strip() for line in body.splitlines() if line.strip()]
    return blocks


def mandatory(mo):
    """Return True for M, False for O, None for a conditional entry such as "M until erased"."""
    if mo == "M":
        return True
    if mo == "O":
        return False
    return None


def main():
    entities, stores = read_dictionary()
    problems = []
    results = []

    def check(label, found):
        results.append((label, found))
        problems.extend(f"{label}: {p}" for p in found)

    # 1. Design schema.
    tables = schema_tables(DESIGN_SCHEMA)
    found = []
    for name in sorted(set(entities) ^ set(tables)):
        found.append(f"{name} is in {'the dictionary' if name in entities else 'the schema'} only")
    for name in sorted(set(entities) & set(tables)):
        attrs, cols = entities[name], tables[name]
        for a in sorted(set(attrs) ^ set(cols)):
            found.append(f"{name}.{a} is in {'the dictionary' if a in attrs else 'the schema'} only")
        for a in sorted(set(attrs) & set(cols)):
            want = mandatory(attrs[a][1])
            if want is not None and want != cols[a]:
                found.append(f"{name}.{a} is {attrs[a][1]} in the dictionary but "
                             f"{'NOT NULL' if cols[a] else 'nullable'} in the schema")
    check("Design schema (docs/design/rsms-schema.sql)", found)

    # 2. ER diagram.
    er = puml_blocks(ER_DIAGRAM, "entity")
    found = []
    for name in sorted(set(entities) ^ set(er)):
        found.append(f"{name} is in {'the dictionary' if name in entities else 'the ER diagram'} only")
    for name in sorted(set(entities) & set(er)):
        attrs = entities[name]
        lines = [l for l in er[name] if l != "--"]
        drawn = {}
        for line in lines:
            m = re.match(r"(\*\s*)?(\w+)\s*:", line)
            if m:
                drawn[m.group(2)] = bool(m.group(1))
        for a in sorted(set(attrs) ^ set(drawn)):
            found.append(f"{name}.{a} is in {'the dictionary' if a in attrs else 'the ER diagram'} only")
        for a in sorted(set(attrs) & set(drawn)):
            want = mandatory(attrs[a][1])
            if want is not None and want != drawn[a]:
                found.append(f"{name}.{a} is {attrs[a][1]} in the dictionary but "
                             f"{'marked' if drawn[a] else 'not marked'} * in the ER diagram")
    check("ER diagram (Figure 5.6)", found)

    # 3. Class diagram: foreign keys are drawn as associations, so they are left out.
    classes = puml_blocks(CLASS_DIAGRAM, "class")
    found = []
    for name in sorted(set(entities) ^ set(classes)):
        found.append(f"{name} is in {'the dictionary' if name in entities else 'the class diagram'} only")
    for name in sorted(set(entities) & set(classes)):
        attrs = {a for a, (key, _) in entities[name].items() if "FK" not in key}
        drawn = {m.group(1) for line in classes[name]
                 if (m := re.match(r"- (\w+)\s*:", line))}
        for a in sorted(attrs ^ drawn):
            found.append(f"{name}.{a} is in {'the dictionary' if a in attrs else 'the class diagram'} only")
    check("Class diagram (Figure 6.2)", found)

    # 4. DFDs: every entity named on a flow to or from a store belongs to that store.
    found = []
    for path in DFDS:
        text = path.read_text(encoding="utf-8")
        alias = {a: s for s, a in re.findall(r'database "(D\d) [^"]*" as (\w+)', text)}
        for left, right, label in re.findall(r"^(\w+) -+> (\w+) : (.+)$", text, flags=re.M):
            store = alias.get(left) or alias.get(right)
            if store is None:
                continue
            named = {w for w in re.findall(r"\b[A-Z][A-Za-z]+\b", label) if w in entities}
            for w in sorted(named - stores[store]):
                found.append(f"{path.name}: {w} on a flow with {store}, which does not hold it")
    check("DFD flows (Figures 5.2 and 5.3)", found)

    # 5. Prototype schema: each table it builds is the design schema's table.
    design = schema_definitions(DESIGN_SCHEMA)
    proto = schema_definitions(PROTOTYPE_SCHEMA)
    found = []
    for name in sorted(proto):
        if name not in design:
            found.append(f"{name} is not in the design schema")
        elif proto[name] != design[name]:
            found.append(f"{name} differs from the design schema")
    check("Prototype schema (prototype/rsms/data_access/schema.sql)", found)

    for label, found in results:
        print(f"{'OK  ' if not found else 'FAIL'} {label}")
        for p in found:
            print(f"     - {p}")
    print(f"{len(entities)} entities, "
          f"{sum(len(a) for a in entities.values())} attributes checked.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
