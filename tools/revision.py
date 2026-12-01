#!/usr/bin/env python3
"""Outils de révision de RoadToCCIE : banque de questions, index par blueprint, suivi de progression.

Tout est généré à partir des labs (lab.yaml, README.md, SOLUTION.md) :

  python3 tools/revision.py questions   -> docs/banque-questions.md et docs/banque-questions.tsv (Anki)
  python3 tools/revision.py blueprint   -> docs/index-blueprint.md (point du blueprint -> labs)
  python3 tools/revision.py suivi       -> docs/suivi-progression.md (liste à cocher)
  python3 tools/revision.py all

Ces fichiers sont régénérés par « labgen.py build --all ».
"""
import argparse
import csv
import html
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
TOPS = [("tome-0-fondations", "Tome 0 · Fondations"), ("tome-1-ccna", "Tome 1 · CCNA"),
        ("tome-2-ccnp", "Tome 2 · CCNP Enterprise"), ("tome-3-ccie", "Tome 3 · CCIE et au-delà"),
        ("tome-4-objectif-ccie", "Tome 4 · Objectif CCIE"), ("fil-rouge-netcorp", "Fil rouge NetCorp"),
        ("parcours-metier", "Parcours Métier")]
Q_HEAD = r"## Questions d'entretien\n"
A_HEADS = r"## (?:Réponses aux questions d'entretien|Questions d'entretien : éléments de réponse)\n"


def sortkey(lid):
    rang = 2 if lid.startswith("M.") else 1 if lid.startswith("NC.") else 0
    return [rang] + [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", lid)]


def labs():
    out = []
    for p in ROOT.glob("*/*/lab.yaml"):
        y = yaml.safe_load(p.read_text(encoding="utf-8"))
        out.append((p.parent, y))
    out.sort(key=lambda it: sortkey(str(it[1]["id"])))
    return out


def numbered(block):
    """Découpe une liste numérotée Markdown en items (un item peut tenir sur plusieurs lignes)."""
    items, cur = [], None
    for line in block.splitlines():
        m = re.match(r"^(\d+)\. (.*)", line)
        if m:
            if cur is not None:
                items.append(cur.strip())
            cur = m.group(2)
        elif cur is not None and line.strip():
            cur += " " + line.strip()
    if cur is not None:
        items.append(cur.strip())
    return items


def section(text, head_re):
    m = re.search(head_re + r"(.*?)(?=\n## |\Z)", text, re.S)
    return m.group(1) if m else ""


def collect_questions():
    """Rend [(top, lab_dir, lab_id, title, [(question, réponse)])]."""
    res = []
    for d, y in labs():
        r, s = d / "README.md", d / "SOLUTION.md"
        if not r.exists():
            continue
        qs = numbered(section(r.read_text(encoding="utf-8"), Q_HEAD))
        ans = numbered(section(s.read_text(encoding="utf-8"), A_HEADS)) if s.exists() else []
        if not qs:
            continue
        if len(ans) != len(qs):
            print(f"[revision] {d.relative_to(ROOT)} : {len(qs)} question(s), {len(ans)} réponse(s)", file=sys.stderr)
        pairs = [(q, ans[i] if i < len(ans) else "") for i, q in enumerate(qs)]
        res.append((d.parent.name, d, str(y["id"]), y["title"], pairs))
    return res


def md_to_text(md):
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", t)
    return t


def md_to_html(md):
    t = html.escape(md)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    return t


def cmd_questions():
    data = collect_questions()
    out = ["# Banque de questions d'entretien", "",
           "Toutes les questions d'entretien du workbook, avec leur réponse repliée. Générée par "
           "`tools/revision.py questions` à partir des labs : la version de référence reste celle de chaque lab.", "",
           "Comment s'en servir : choisis un tome, lis la question, **réponds à voix haute** avant d'ouvrir la réponse, "
           "puis note la question dans ton [journal](modeles/journal-de-lab.md) si tu as hésité. Le fichier "
           "[`banque-questions.tsv`](banque-questions.tsv) s'importe dans Anki (champs séparés par une tabulation : "
           "question, réponse, étiquettes) pour une révision espacée.", ""]
    total = 0
    counts = {t: sum(len(p) for top, _, _, _, p in data if top == t) for t, _ in TOPS}
    out += ["| Partie | Questions |", "|---|---|"]
    out += [f"| [{label}](#{anchor(label)}) | {counts[t]} |" for t, label in TOPS if counts[t]]
    out.append("")
    for t, label in TOPS:
        rows = [x for x in data if x[0] == t]
        if not rows:
            continue
        out += [f"## {label}", ""]
        for _, d, lid, title, pairs in rows:
            rel = "../" + d.relative_to(ROOT).as_posix()
            out += [f"### {lid} · [{title}]({rel}/)", ""]
            for i, (q, a) in enumerate(pairs, 1):
                total += 1
                out.append(f"{i}. {q}")
                if a:
                    out += ["   <details><summary>Réponse</summary>", "", f"   {a}", "", "   </details>"]
            out += ["", f"[Solution complète]({rel}/SOLUTION.md)", ""]
    (DOCS / "banque-questions.md").write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    with (DOCS / "banque-questions.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL)
        for top, d, lid, title, pairs in data:
            tag = top.split("-")[0] + "-" + top.split("-")[1] if top.startswith("tome") else top.split("-")[0]
            for q, a in pairs:
                w.writerow([md_to_html(q), md_to_html(a) + f"<br><br><i>Lab {lid} · {html.escape(title)}</i>",
                            f"RoadToCCIE::{tag} lab-{lid.replace('.', '-')}"])
    print(f"[revision] {total} questions dans docs/banque-questions.md et .tsv")


def anchor(label):
    a = label.lower()
    a = re.sub(r"[^\w\s-]", "", a.replace("·", ""))
    return re.sub(r"\s+", "-", a.strip())


CERT_ORDER = ["CCNA", "ENCOR", "ENARSI", "CCIE EI"]


def split_cert(c):
    """'ENCOR 3.2.b' -> ('ENCOR', '3.2.b') ; 'CCIE EI 1.4' -> ('CCIE EI', '1.4') ; autre -> ('Autres', c)."""
    for name in CERT_ORDER:
        if c.startswith(name + " "):
            return name, c[len(name) + 1:]
    return "Autres", c


def cmd_blueprint():
    index = defaultdict(lambda: defaultdict(list))
    for d, y in labs():
        rel = "../" + d.relative_to(ROOT).as_posix()
        for c in y.get("certifications", []):
            fam, pt = split_cert(str(c))
            index[fam][pt].append((str(y["id"]), y["title"], rel))
    out = ["# Index par blueprint", "",
           "Pour chaque point d'examen, les labs qui le travaillent. Un point noté `3.3` couvre aussi les labs étiquetés "
           "`3.3.a`, `3.3.b`… quand tu révises : cherche le préfixe. Généré par `tools/revision.py blueprint` à partir "
           "des `lab.yaml` ; les intitulés officiels sont dans les blueprints Cisco (CCNA 200-301 v2.0, ENCOR 350-401 "
           "v1.2, ENARSI 300-410, CCIE EI v1.1).", "",
           "Usage : avant un examen, parcours la colonne de ta certification et refais **sans solution** un lab par "
           "point où tu hésites ; après un échec à l'examen, le rapport de score donne les domaines faibles, cet index "
           "donne les labs à refaire.", "",
           "Couverture (décembre 2026) : les 29 points du CCNA v2.0, les 27 points d'ENCOR v1.2, les 25 points d'ENARSI v1.2 "
           "et les 21 sections de l'épreuve CCIE EI v1.1 ont chacun au moins un lab. Deux limites à connaître : Catalyst Center "
           "(ENCOR 4.5, ENARSI 4.7, CCIE EI 2.1.a) n'a pas d'image de lab gratuite, il est traité sur papier et par son API ; "
           "le SD-Access complet (CCIE EI 2.1) est approché par la fabric LISP/VXLAN du lab 3.27, sans Catalyst Center.", ""]
    for fam in CERT_ORDER + ["Autres"]:
        if fam not in index:
            continue
        out += [f"## {fam}", "", "| Point | Labs |", "|---|---|"]
        pts = sorted(index[fam], key=lambda p: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p)])
        for pt in pts:
            labs_ = sorted(set(index[fam][pt]), key=lambda x: sortkey(x[0]))
            cell = ", ".join(f"[{lid}]({rel}/ \"{title}\")" for lid, title, rel in labs_)
            out.append(f"| {pt} | {cell} |")
        out.append("")
    (DOCS / "index-blueprint.md").write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print(f"[revision] index par blueprint : {sum(len(v) for v in index.values())} points")


def cmd_suivi():
    out = ["# Suivi de progression", "",
           "Copie ce fichier hors du dépôt (ou dans une branche à toi) et coche au fur et à mesure. Trois colonnes à "
           "remplir : la date, ce que tu as obtenu (score d'un examen blanc, temps d'une session de dépannage, ou "
           "simplement « fait sans solution » / « avec solution »), l'auto-évaluation par technologie (A : sans aide, B : avec la "
           "documentation, C : pas encore ; les technologies sont listées dans l'encadré de fin de chaque lab), et ce qu'il reste à refaire. Un lab fait **avec** la "
           "solution n'est pas acquis : prévois de le refaire à l'aveugle deux à quatre semaines plus tard (voir "
           "[la méthode](methode.md)).", ""]
    for t, label in TOPS:
        rows = [(d, y) for d, y in labs() if d.parent.name == t]
        if not rows:
            continue
        out += [f"## {label}", "", "| Fait | Lab | Niveau | Durée prévue | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |",
                "|---|---|---|---|---|---|---|---|"]
        for d, y in rows:
            rel = "../" + d.relative_to(ROOT).as_posix()
            stars = "★" * int(y.get("level", 1)) + "☆" * (5 - int(y.get("level", 1)))
            out.append(f"| ☐ | [{y['id']}]({rel}/) {y['title']} | {stars} | {y.get('duration', '-')} | | | | |")
        out.append("")
    (DOCS / "suivi-progression.md").write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print("[revision] docs/suivi-progression.md")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["questions", "blueprint", "suivi", "all"])
    a = ap.parse_args()
    if a.cmd in ("questions", "all"):
        cmd_questions()
    if a.cmd in ("blueprint", "all"):
        cmd_blueprint()
    if a.cmd in ("suivi", "all"):
        cmd_suivi()


if __name__ == "__main__":
    main()
