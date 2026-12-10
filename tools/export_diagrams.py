"""Export every PlantUML diagram in diagrams/ to a PNG image in diagrams/png/.

Usage, from the repository root:

    python tools/export_diagrams.py                       all diagrams except the WBS
    python tools/export_diagrams.py 06-class-diagram      only the named diagrams
    python tools/export_diagrams.py --include-wbs         the WBS as well

Needs Java 11 or later and the PlantUML jar at tools/plantuml.jar (not committed). Download
plantuml.jar from https://github.com/plantuml/plantuml/releases (the team uses v1.2026.10,
SHA-256 e9bc9e6b2eb715e8c0c929f3dcb5fc1923be13f37599b09c293c66d354e88686), or set PLANTUML_JAR
to another copy. Graphviz is not needed: the built-in Smetana layout engine is used.

diagrams/png/02-wbs.png is the styled WBS figure from the Phase One document, so the WBS is
skipped unless --include-wbs is given (which replaces it with the plain PlantUML drawing).
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS = ROOT / "diagrams"
OUT = DIAGRAMS / "png"
DPI = 150          # sharp enough for the printed report
KEEP = {"02-wbs"}  # hand-styled images kept unless asked for


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help="diagram names without .puml (default: all)")
    parser.add_argument("--include-wbs", action="store_true", help="also export 02-wbs.puml")
    args = parser.parse_args()

    jar = Path(os.environ.get("PLANTUML_JAR", ROOT / "tools" / "plantuml.jar"))
    if not jar.is_file():
        sys.exit(f"PlantUML jar not found at {jar}. See the notes at the top of this script.")

    if args.names:
        sources = [DIAGRAMS / f"{n.removesuffix('.puml')}.puml" for n in args.names]
        missing = [s.name for s in sources if not s.is_file()]
        if missing:
            sys.exit("No such diagram: " + ", ".join(missing))
    else:
        sources = sorted(p for p in DIAGRAMS.glob("*.puml")
                         if args.include_wbs or p.stem not in KEEP)

    OUT.mkdir(exist_ok=True)
    # PLANTUML_LIMIT_SIZE lifts the default 4096-pixel cap, which would crop wide DFDs.
    cmd = ["java", "-Djava.awt.headless=true", "-DPLANTUML_LIMIT_SIZE=16384", "-jar", str(jar),
           "-tpng", f"-Sdpi={DPI}", "-Playout=smetana", "-failfast2",
           "-charset", "UTF-8", "-o", str(OUT), *map(str, sources)]
    result = subprocess.run(cmd)
    if result.returncode:
        sys.exit(f"PlantUML stopped with exit code {result.returncode}; fix the diagram above.")
    print(f"Exported {len(sources)} diagram(s) to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
