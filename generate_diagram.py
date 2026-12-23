"""Sincroniza el diagrama del grafo compilado con el README."""
import argparse
from pathlib import Path

from graph import graph

ROOT = Path(__file__).resolve().parent
BEGIN = "<!-- graph:begin -->"
END = "<!-- graph:end -->"


def mermaid_block() -> str:
    diagram = graph.get_graph().draw_mermaid()
    diagram = diagram[diagram.index("graph TD;"):].strip()
    return f"{BEGIN}\n```mermaid\n{diagram}\n```\n{END}"


def updated_readme() -> str:
    readme = (ROOT / "README.md").read_text(encoding="utf8")
    start = readme.index(BEGIN)
    end = readme.index(END, start) + len(END)
    return readme[:start] + mermaid_block() + readme[end:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verifica Mermaid sin modificar archivos")
    parser.add_argument("--mermaid-only", action="store_true", help="Omite el renderizado PNG")
    args = parser.parse_args()
    readme = ROOT / "README.md"
    updated = updated_readme()
    if args.check:
        if readme.read_text(encoding="utf8") != updated:
            raise SystemExit("Mermaid desactualizado. Ejecutá python generate_diagram.py --mermaid-only")
        print("Mermaid sincronizado.")
        return
    if not args.mermaid_only:
        png = graph.get_graph().draw_mermaid_png()
        destination = ROOT / "docs" / "grafo.png"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(png)
    readme.write_text(updated, encoding="utf8")
    print("README actualizado.")


if __name__ == "__main__":
    main()
