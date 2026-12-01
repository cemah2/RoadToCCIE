#!/usr/bin/env python3
"""Construit le site statique du workbook (MkDocs Material) : recherche plein texte, navigation par tome, impression propre.

Usage :
    pip install mkdocs-material
    python3 tools/site.py            # prépare _site/src et _site/mkdocs.yml, puis lance « mkdocs build » -> _site/public/
    python3 tools/site.py --servir   # idem puis « mkdocs serve » (http://127.0.0.1:8000)
    python3 tools/site.py --preparer # prépare seulement (pour que l'intégration continue lance mkdocs elle-même)

Le Markdown du dépôt reste la source : rien n'est réécrit dans les tomes. Le script copie le dépôt dans _site/src
(sans .git, caches, dossiers de travail), génère la navigation à partir des lab.yaml (même ordre que les catalogues)
et un mkdocs.yml ; un hook convertit les encadrés GitHub (> [!NOTE]) en admonitions Material et laisse Mermaid aux
diagrammes. Les liens relatifs du dépôt (dossiers de labs, SOLUTION.md, .svg, .cfg) fonctionnent tels quels.
Publié par .github/workflows/pages.yml sur GitHub Pages à chaque push sur main.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
SRC = SITE / "src"
EXCLUS = {".git", ".github", "_site", "__pycache__", ".examen", ".venv", "node_modules", ".pytest_cache"}
EXCLUS_FICHIERS = {".pyc", ".DS_Store"}
TOPS = [("tome-0-fondations", "Tome 0 · Fondations"), ("tome-1-ccna", "Tome 1 · CCNA"),
        ("tome-2-ccnp", "Tome 2 · CCNP Enterprise"), ("tome-3-ccie", "Tome 3 · CCIE et au-delà"),
        ("tome-4-objectif-ccie", "Tome 4 · Objectif CCIE"), ("fil-rouge-netcorp", "Fil rouge NetCorp"),
        ("parcours-metier", "Parcours Métier")]
DOCS_NAV = [("Comment apprendre", "docs/methode.md"), ("Fiches de révision", "docs/fiches/README.md"),
            ("Banque de questions", "docs/banque-questions.md"), ("Index par blueprint", "docs/index-blueprint.md"),
            ("Carte des dépendances", "docs/carte-des-dependances.md"), ("Suivi de progression", "docs/suivi-progression.md"),
            ("Journal de lab (modèle)", "docs/modeles/journal-de-lab.md"), ("Défis sans énoncé", "docs/defis.md"),
            ("Pannes sur papier", "docs/pannes-sur-papier.md"), ("Commandes de vérification", "docs/commandes-de-verification.md"),
            ("Messages de log", "docs/messages-de-log.md"), ("Glossaire", "docs/glossaire.md"),
            ("Roadmap", "docs/roadmap.md"), ("Installation d'EVE-NG", "docs/installation-eve.md"),
            ("FortiGate (essai)", "docs/fortigate-essai.md"), ("Conventions", "docs/conventions.md"),
            ("Format des labs", "docs/format-des-labs.md"), ("Points à vérifier", "docs/points-a-verifier.md"),
            ("Journal des changements", "CHANGELOG.md")]


def sortkey(lid):
    rang = 2 if lid.startswith("M.") else 1 if lid.startswith("NC.") else 0
    return [rang] + [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", lid)]


def copier():
    if SRC.exists():
        shutil.rmtree(SRC)
    SRC.mkdir(parents=True)
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if any(part in EXCLUS or part.startswith("variante-") for part in rel.parts):
            continue
        if p.is_dir():
            continue
        if p.suffix in EXCLUS_FICHIERS or p.name.startswith("rapport-examen"):
            continue
        if p.name in ("inventaire.yaml", "testbed.yaml") and len(rel.parts) == 3:  # fichiers de travail générés à la racine d'un lab
            continue
        dest = SRC / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)
    # page d'accueil = README du dépôt
    (SRC / "index.md").write_text((ROOT / "README.md").read_text(encoding="utf-8"), encoding="utf-8")


def nav():
    labs = []
    for p in ROOT.glob("*/*/lab.yaml"):
        y = yaml.safe_load(p.read_text(encoding="utf-8"))
        labs.append((p.parent, y))
    labs.sort(key=lambda it: sortkey(str(it[1]["id"])))
    n = [{"Accueil": "index.md"}]
    n.append({"Apprendre": [{t: f} for t, f in DOCS_NAV if (ROOT / f).exists()]})
    for top, label in TOPS:
        items = []
        if (ROOT / top / "README.md").exists():
            items.append({"Présentation": f"{top}/README.md"})
        for extra in ("helios.md",):
            if (ROOT / top / extra).exists():
                items.append({"Helios (contexte)": f"{top}/{extra}"})
        for d, y in labs:
            if d.parent.name != top:
                continue
            rel = d.relative_to(ROOT).as_posix()
            sub = [{"Énoncé": f"{rel}/README.md"}]
            if (d / "SOLUTION.md").exists():
                sub.append({"Solution": f"{rel}/SOLUTION.md"})
            for extra in sorted(d.glob("*.md")):
                if extra.name not in ("README.md", "SOLUTION.md"):
                    sub.append({extra.stem.replace("-", " ").capitalize(): f"{rel}/{extra.name}"})
            items.append({f"{y['id']} · {y['title']}": sub})
        if items:
            n.append({label: items})
    return n


def mkdocs_yml():
    cfg = {
        "site_name": "RoadToCCIE",
        "site_description": "Workbook CCNA → CCNP → CCIE Enterprise, en français, sur EVE-NG",
        "site_url": "https://cemah2.github.io/RoadToCCIE/",
        "repo_url": "https://github.com/cemah2/RoadToCCIE",
        "edit_uri": "edit/main/",
        "docs_dir": "src",
        "site_dir": "public",
        "use_directory_urls": True,
        "theme": {"name": "material", "language": "fr",
                  "features": ["navigation.tabs", "navigation.sections", "navigation.indexes", "navigation.top",
                               "search.suggest", "search.highlight", "content.code.copy", "content.tabs.link", "toc.follow"],
                  "palette": [{"scheme": "default", "primary": "blue grey", "accent": "indigo",
                               "toggle": {"icon": "material/brightness-7", "name": "Mode sombre"}},
                              {"scheme": "slate", "primary": "blue grey", "accent": "indigo",
                               "toggle": {"icon": "material/brightness-4", "name": "Mode clair"}}]},
        "markdown_extensions": ["admonition", "attr_list", "md_in_html", "tables", "toc",
                                {"pymdownx.superfences": {"custom_fences": [{"name": "mermaid", "class": "mermaid",
                                                                              "format": "!!python/name:pymdownx.superfences.fence_code_format"}]}},
                                "pymdownx.details", "pymdownx.highlight", "pymdownx.inlinehilite", "pymdownx.tasklist"],
        "plugins": [{"search": {"lang": "fr"}}],
        "hooks": ["hooks.py"],
        "extra_css": ["assets/site.css"],
        "nav": nav(),
    }
    txt = yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False, width=1000)
    txt = txt.replace("'!!python/name:pymdownx.superfences.fence_code_format'", "!!python/name:pymdownx.superfences.fence_code_format")
    (SITE / "mkdocs.yml").write_text(txt, encoding="utf-8")
    (SITE / "hooks.py").write_text(HOOKS, encoding="utf-8")
    (SRC / "assets").mkdir(exist_ok=True)
    (SRC / "assets" / "site.css").write_text(CSS, encoding="utf-8")


HOOKS = r'''"""Hook MkDocs : encadrés GitHub (> [!NOTE] …) -> admonitions Material ; impression des études papier."""
import re

TYPES = {"NOTE": "note", "TIP": "tip", "IMPORTANT": "info", "WARNING": "warning", "CAUTION": "danger"}


def on_page_markdown(md, page, config, files):
    out, i, lines = [], 0, md.split("\n")
    while i < len(lines):
        m = re.match(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        kind = TYPES[m.group(1)]
        i += 1
        corps = []
        while i < len(lines) and (lines[i].startswith(">") ):
            corps.append(re.sub(r"^> ?", "", lines[i]))
            i += 1
        titre = ""
        if corps and re.match(r"^\*\*[^*]+\*\*\s*$", corps[0]):
            titre = corps.pop(0).strip("* ")
        out.append(f'!!! {kind} "{titre}"' if titre else f"!!! {kind}")
        out += ["    " + c if c.strip() else "" for c in corps]
        out.append("")
    md = "\n".join(out)
    # labgen markers : inutiles sur le site
    md = re.sub(r"<!-- labgen:[\w-]+:(start|end) -->\n?", "", md)
    return md
'''

CSS = """
/* RoadToCCIE : lisibilité des tableaux de vérification et impression des études papier */
.md-typeset table:not([class]) { font-size: .72rem; }
.md-typeset table:not([class]) td code { white-space: nowrap; }
.md-typeset .admonition.info > .admonition-title::before { -webkit-mask-image: var(--md-admonition-icon--note); }
@media print {
  .md-header, .md-tabs, .md-sidebar, .md-footer, .md-top, .md-content__button { display: none !important; }
  .md-main__inner { margin: 0; } .md-content { max-width: none; }
  details { page-break-inside: avoid; } details > summary { font-weight: bold; }
  details:not([open]) > *:not(summary) { display: none; }
}
"""


def main():
    ap = argparse.ArgumentParser(description="Site statique du workbook")
    ap.add_argument("--preparer", action="store_true")
    ap.add_argument("--servir", action="store_true")
    a = ap.parse_args()
    copier()
    mkdocs_yml()
    print(f"[site] {SITE / 'mkdocs.yml'} et {SRC} prêts")
    if a.preparer:
        return
    cmd = ["mkdocs", "serve" if a.servir else "build", "-f", str(SITE / "mkdocs.yml")]
    try:
        res = subprocess.run(cmd, cwd=SITE)
    except FileNotFoundError:
        sys.exit("mkdocs introuvable : pip install mkdocs-material")
    if res.returncode:
        sys.exit(res.returncode)
    if not a.servir:
        print(f"[site] site construit dans {SITE / 'public'} (ouvre public/index.html)")


if __name__ == "__main__":
    main()
