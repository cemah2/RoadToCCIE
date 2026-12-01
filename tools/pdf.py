#!/usr/bin/env python3
"""Exporte en PDF les études sur papier (et tout autre lab ou document Markdown), pour les imprimer proprement.

Usage :
    pip install markdown weasyprint          # weasyprint a besoin de Pango/Cairo (apt install libpango-1.0-0 libpangoft2-1.0-0)
    python3 tools/pdf.py --papier                                  # tous les labs « paper: true » -> _pdf/<lab>.pdf
    python3 tools/pdf.py tome-4-objectif-ccie/4.18-examen-blanc-design   # un lab (README + schéma ; --solution pour la solution)
    python3 tools/pdf.py docs/pannes-sur-papier.md docs/fiches/ospf.md  # des documents
    python3 tools/pdf.py --papier --sortie /tmp/pdf

Rendu : A4, marges d'impression, police lisible, tableaux ajustés, code sur fond clair, schémas SVG intégrés, les
encadrés GitHub (> [!NOTE]) rendus en encarts, les blocs <details> ouverts (sur papier on ne clique pas), les
marqueurs labgen retirés. Les liens restent cliquables dans le PDF mais pointent vers le dépôt GitHub.
L'intégration continue (.github/workflows/pdf.yml) produit ces PDF comme artefacts à chaque push.
"""
import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
GITHUB = "https://github.com/cemah2/RoadToCCIE/blob/main/"

CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; @bottom-center { content: "RoadToCCIE · " string(titre) " · page " counter(page) " / " counter(pages); font-size: 8pt; color: #607d8b; } }
html { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.35; color: #212121; }
h1 { string-set: titre content(); font-size: 18pt; border-bottom: 2px solid #37474f; padding-bottom: 3pt; margin-top: 0; }
h2 { font-size: 13.5pt; color: #37474f; border-bottom: 1px solid #b0bec5; margin-top: 16pt; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #455a64; margin-top: 12pt; page-break-after: avoid; }
h4 { font-size: 10.5pt; margin-top: 10pt; }
p, li { orphans: 3; widows: 3; }
code, pre { font-family: "DejaVu Sans Mono", "Liberation Mono", monospace; font-size: 8.4pt; }
pre { background: #f5f7f8; border: 1px solid #cfd8dc; border-radius: 3px; padding: 5pt 7pt; white-space: pre-wrap; word-break: break-word; page-break-inside: avoid; }
code { background: #f1f3f4; padding: 0 2pt; border-radius: 2px; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; font-size: 8.6pt; page-break-inside: auto; }
th, td { border: 1px solid #b0bec5; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #eceff1; }
tr { page-break-inside: avoid; }
img, svg { max-width: 100%; height: auto; }
blockquote { margin: 6pt 0; padding: 4pt 8pt; border-left: 3px solid #90a4ae; background: #fafafa; }
.encart { border: 1px solid #90a4ae; border-left-width: 5px; padding: 5pt 8pt; margin: 8pt 0; background: #fafafa; page-break-inside: avoid; }
.encart.note { border-color: #1976d2; } .encart.tip { border-color: #388e3c; } .encart.important { border-color: #512da8; }
.encart.warning { border-color: #f57c00; } .encart.caution { border-color: #c62828; }
.encart > p:first-child { margin-top: 0; }
details { border: 1px dashed #90a4ae; padding: 4pt 8pt; margin: 6pt 0; } summary { font-weight: bold; }
hr { border: 0; border-top: 1px solid #b0bec5; margin: 12pt 0; }
.schema { text-align: center; margin: 8pt 0; page-break-inside: avoid; }
.sommaire { font-size: 9pt; color: #546e7a; }
"""


def encarts(md: str) -> str:
    out, i, lines = [], 0, md.split("\n")
    while i < len(lines):
        m = re.match(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind = m.group(1).lower()
        i += 1
        corps = []
        while i < len(lines) and lines[i].startswith(">"):
            corps.append(re.sub(r"^> ?", "", lines[i]))
            i += 1
        if corps and re.match(r"^\*\*[^*]+\*\*", corps[0]) and len(corps) > 1 and corps[1].startswith("- "):
            corps.insert(1, "")  # titre en gras puis liste : une ligne vide pour que la liste soit reconnue
        out += [f'<div class="encart {kind}" markdown="1">', ""] + corps + ["", "</div>", ""]
    return "\n".join(out)


def preparer(md: str, base: Path) -> str:
    md = re.sub(r"<!-- labgen:[\w-]+:(start|end) -->\n?", "", md)
    md = encarts(md)
    md = md.replace("<details>", '<details open markdown="1">').replace("<details markdown=\"1\">", '<details open markdown="1">')
    # schémas : SVG inline (le fichier est à côté du README)
    def img(m):
        src = m.group(2)
        p = (base / src).resolve()
        if p.suffix == ".svg" and p.exists():
            return f'<div class="schema">{p.read_text(encoding="utf-8")}</div>'
        if p.exists():
            return f'<img src="file://{p}" alt="{m.group(1)}">'
        return m.group(0)
    md = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", img, md)
    # liens relatifs -> GitHub
    def lien(m):
        txt, href = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#)", href):
            return m.group(0)
        cible = (base / href).resolve()
        try:
            rel = cible.relative_to(ROOT).as_posix()
        except ValueError:
            return m.group(0)
        return f"[{txt}]({GITHUB}{rel})"
    md = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", lien, md)
    return md


def rendre(md_path: Path, out: Path, titre_sup: str | None = None):
    import markdown
    from weasyprint import HTML
    md = md_path.read_text(encoding="utf-8")
    html_body = markdown.markdown(preparer(md, md_path.parent),
                                  extensions=["tables", "fenced_code", "md_in_html", "attr_list", "sane_lists", "toc"])
    if titre_sup:
        html_body = f"<p class='sommaire'>{titre_sup}</p>" + html_body
    html = f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html_body}</body></html>"
    out.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html, base_url=str(md_path.parent)).write_pdf(str(out))
    print(f"[pdf] {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")


def labs_papier():
    for p in sorted(ROOT.glob("*/*/lab.yaml")):
        if yaml.safe_load(p.read_text(encoding="utf-8")).get("paper"):
            yield p.parent


def main():
    ap = argparse.ArgumentParser(description="Export PDF")
    ap.add_argument("cibles", nargs="*", type=Path, help="dossiers de labs ou fichiers .md")
    ap.add_argument("--papier", action="store_true", help="toutes les études sur papier")
    ap.add_argument("--solution", action="store_true", help="exporter aussi SOLUTION.md des labs")
    ap.add_argument("--sortie", type=Path, default=ROOT / "_pdf")
    a = ap.parse_args()
    try:
        import markdown  # noqa: F401
        import weasyprint  # noqa: F401
    except ImportError as e:
        sys.exit(f"Dépendance manquante ({e.name}) : pip install markdown weasyprint")
    cibles = list(a.cibles)
    if a.papier:
        cibles += list(labs_papier())
    if not cibles:
        sys.exit("Indique des cibles ou --papier.")
    for c in cibles:
        c = c.resolve()
        if c.is_dir():
            nom = c.name
            rendre(c / "README.md", a.sortie / f"{nom}.pdf", "Énoncé · à imprimer")
            if a.solution and (c / "SOLUTION.md").exists():
                rendre(c / "SOLUTION.md", a.sortie / f"{nom}-solution.pdf", "Solution · à ne pas ouvrir avant la fin")
            for extra in sorted(c.glob("*.md")):
                if extra.name not in ("README.md", "SOLUTION.md"):
                    rendre(extra, a.sortie / f"{nom}-{extra.stem}.pdf")
        elif c.suffix == ".md":
            rendre(c, a.sortie / (c.stem + ".pdf"))
        else:
            print(f"[pdf] ignoré : {c}")


if __name__ == "__main__":
    main()
