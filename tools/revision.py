#!/usr/bin/env python3
"""Outils de révision de RoadToCCIE : banque de questions, index par blueprint, suivi de progression.

Tout est généré à partir des labs (lab.yaml, README.md, SOLUTION.md) :

  python3 tools/revision.py questions   -> docs/banque-questions.md et docs/banque-questions.tsv (Anki)
  python3 tools/revision.py blueprint   -> docs/index-blueprint.md (point du blueprint -> labs)
  python3 tools/revision.py suivi       -> docs/suivi-progression.md (liste à cocher)
  python3 tools/revision.py dependances -> docs/carte-des-dependances.md (qui suppose quoi, en Mermaid)
  python3 tools/revision.py all

Et, sur TA copie remplie du suivi (hors dépôt) :

  python3 tools/revision.py aujourdhui mon-suivi.md     -> les reprises du jour (répétition espacée)
  python3 tools/revision.py durees mon-suivi.md         -> durée réelle vs prévue, labs à recalibrer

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
           "[la méthode](methode.md)).", "",
           "Deux commandes lisent ta copie remplie : `python3 tools/revision.py aujourdhui mon-suivi.md` propose les "
           "reprises du jour (3 jours après un C, 10 jours après un B, 30 jours après un A, puis l'intervalle double à "
           "chaque reprise réussie) ; `python3 tools/revision.py durees mon-suivi.md` compare tes durées réelles aux "
           "durées prévues et signale les labs à recalibrer. Formats acceptés : date `2026-12-01` ou `01/12/2026`, "
           "durée réelle `2h30`, `2 h 30`, `150 min` ; plusieurs passages séparés par `;` dans les colonnes Date et Résultat.", ""]
    for t, label in TOPS:
        rows = [(d, y) for d, y in labs() if d.parent.name == t]
        if not rows:
            continue
        out += [f"## {label}", "", "| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |",
                "|---|---|---|---|---|---|---|---|---|"]
        for d, y in rows:
            rel = "../" + d.relative_to(ROOT).as_posix()
            stars = "★" * int(y.get("level", 1)) + "☆" * (5 - int(y.get("level", 1)))
            out.append(f"| ☐ | [{y['id']}]({rel}/) {y['title']} | {stars} | {y.get('duration', '-')} | | | | | |")
        out.append("")
    (DOCS / "suivi-progression.md").write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print("[revision] docs/suivi-progression.md")


# --------------------------------------------------------------------------- carte des dépendances

def _ids_depuis_prerequis(txt, tous):
    """Extrait les identifiants de labs d'une ligne Prérequis : 'Labs 2.05 à 2.09', 'lab 1.02', '[NetCorp 02]', 'Modules M.01 à M.03', 'Tome 1'."""
    ids = set()
    txt = txt.replace("\u00a0", " ")
    # plages
    for a, b in re.findall(r"(\d\.\d\d)\s*(?:à|-|–)\s*(\d\.\d\d)", txt):
        ta, na, tb, nb = a.split(".")[0], int(a.split(".")[1]), b.split(".")[0], int(b.split(".")[1])
        if ta == tb:
            ids |= {f"{ta}.{i:02d}" for i in range(na, nb + 1) if f"{ta}.{i:02d}" in tous}
    for a, b in re.findall(r"M\.(\d\d)\s*(?:à|-|–)\s*M\.(\d\d)", txt):
        ids |= {f"M.{i:02d}" for i in range(int(a), int(b) + 1)}
    ids |= {x for x in re.findall(r"\b(\d\.\d\d)\b", txt) if x in tous}
    ids |= {f"M.{x}" for x in re.findall(r"\bM\.(\d\d)\b", txt)}
    ids |= {f"NC.{x}" for x in re.findall(r"NetCorp (\d\d)", txt)}
    for tome in re.findall(r"Tomes? (\d)(?: et (\d))?", txt):
        for n in tome:
            if n:
                ids.add(f"TOME{n}")
    return ids


def cmd_dependances():
    data = labs()
    tous = {str(y["id"]) for _, y in data}
    titres = {str(y["id"]): y["title"] for _, y in data}
    rels = {str(y["id"]): "../" + d.relative_to(ROOT).as_posix() for d, y in data}
    deps = {}
    for d, y in data:
        r = d / "README.md"
        if not r.exists():
            continue
        m = re.search(r"^\| \*\*Prérequis\*\* \| ([^|]+) \|", r.read_text(encoding="utf-8"), re.M)
        if m:
            deps[str(y["id"])] = sorted(_ids_depuis_prerequis(m.group(1), tous) - {str(y["id"])}, key=lambda x: sortkey(x) if not x.startswith("TOME") else [9, x])
    # inverses : qui a besoin de moi
    inverses = defaultdict(list)
    for lid, pre in deps.items():
        for p_ in pre:
            inverses[p_].append(lid)

    def noeud(x):
        return x.replace(".", "_")

    out = ["# Carte des dépendances", "",
           "Qui suppose quoi : pour chaque lab, les labs que son en-tête « Prérequis » cite. Lue de gauche à droite, une "
           "flèche `A --> B` signifie « faire A avant B ». Générée par `tools/revision.py dependances` à partir des README ; "
           "pour corriger une dépendance, corrige la ligne Prérequis du lab concerné.", "",
           "Usage : avant d'attaquer un lab, remonte ses flèches ; si un prérequis est noté C dans ton [suivi](suivi-progression.md), "
           "refais-le d'abord. Un nœud `Tome n` signifie « tout le tome ». Les schémas sont par tome pour rester lisibles ; les "
           "prérequis d'un autre tome apparaissent en pointillé.", ""]
    groupes = [("tome-0-fondations", "Tome 0"), ("tome-1-ccna", "Tome 1 · CCNA"), ("tome-2-ccnp", "Tome 2 · CCNP"),
               ("tome-3-ccie", "Tome 3 · CCIE et au-delà"), ("tome-4-objectif-ccie", "Tome 4 · Objectif CCIE"),
               ("fil-rouge-netcorp", "Fil rouge NetCorp"), ("parcours-metier", "Parcours Métier")]
    dossier = {str(y["id"]): d.parent.name for d, y in data}
    for top, label in groupes:
        membres = [lid for lid in deps if dossier.get(lid) == top]
        if not membres:
            continue
        lignes, externes, styles = [], set(), []
        for lid in membres:
            for p_ in deps[lid]:
                if p_.startswith("TOME"):
                    lignes.append(f"    T{p_[4:]}[Tome {p_[4:]}] -.-> {noeud(lid)}")
                else:
                    if dossier.get(p_) != top:
                        externes.add(p_)
                        lignes.append(f"    {noeud(p_)} -.-> {noeud(lid)}")
                    else:
                        lignes.append(f"    {noeud(p_)} --> {noeud(lid)}")
        if not lignes:
            continue
        out += [f"## {label}", "", "```mermaid", "graph LR"]
        for lid in membres:
            out.append(f"    {noeud(lid)}[\"{lid}\"]")
        for p_ in sorted(externes, key=sortkey):
            out.append(f"    {noeud(p_)}([\"{p_}\"])")
        out += lignes
        out += ["```", ""]
    out += ["## Table", "", "| Lab | Suppose | Sert ensuite à |", "|---|---|---|"]
    for lid in sorted(deps, key=sortkey):
        pre = ", ".join(("Tome " + x[4:]) if x.startswith("TOME") else f"[{x}]({rels[x]}/)" for x in deps[lid]) or "—"
        suiv = ", ".join(f"[{x}]({rels[x]}/)" for x in sorted(inverses.get(lid, []), key=sortkey)) or "—"
        out.append(f"| [{lid}]({rels[lid]}/) {titres[lid]} | {pre} | {suiv} |")
    (DOCS / "carte-des-dependances.md").write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    print(f"[revision] carte des dépendances : {sum(len(v) for v in deps.values())} liens")


# --------------------------------------------------------------------------- lecture d'un suivi rempli

import datetime as _dt


def _parse_date(s):
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%d.%m.%Y"):
        try:
            return _dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def _parse_minutes(s):
    """'2 h 30' / '2h30' / '2h' / '150 min' / '1:45' -> minutes ; None si vide."""
    s = s.strip().lower().replace(",", ".")
    if not s or s == "-":
        return None
    m = re.match(r"^(\d+(?:\.\d+)?)\s*h(?:\s*(\d{1,2}))?\s*(?:min)?$", s)
    if m:
        return int(round(float(m.group(1)) * 60)) + int(m.group(2) or 0)
    m = re.match(r"^(\d+)\s*(?:min|mn|m)$", s)
    if m:
        return int(m.group(1))
    m = re.match(r"^(\d+):(\d{2})$", s)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    return None


def lire_suivi(path):
    """Rend une liste de dict par lab : id, titre, prevu (min), reel (min), passages [(date, resultat)], eval (pire lettre), notes."""
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or cells[0] in ("Fait", "") or set(cells[0]) <= set("-: "):
            continue
        m = re.match(r"\[([^\]]+)\]\([^)]*\)\s*(.*)", cells[1])
        if not m:
            continue
        lid, titre = m.group(1), m.group(2)
        nouveau = len(cells) >= 9  # avec colonne Durée réelle
        prevu = _parse_minutes(cells[3])
        reel = _parse_minutes(cells[4]) if nouveau else None
        dates = [d for d in (_parse_date(x) for x in cells[5 if nouveau else 4].split(";")) if d]
        resultats = [x.strip() for x in cells[6 if nouveau else 5].split(";") if x.strip()]
        segments = [s for s in cells[7 if nouveau else 6].upper().split(";") if s.strip()]
        evals = re.findall(r"\b([ABC])\b", segments[-1]) if segments else []  # le dernier passage compte
        notes = cells[8] if nouveau else cells[7]
        fait = cells[0] not in ("☐", "")
        if resultats and "avec solution" in resultats[-1].lower() and "C" not in evals:
            evals.append("C")
        pire = max(evals) if evals else None  # 'C' > 'B' > 'A'
        rows.append({"id": lid, "titre": titre, "prevu": prevu, "reel": reel, "dates": sorted(dates),
                     "resultats": resultats, "eval": pire, "notes": notes, "fait": fait or bool(dates)})
    return rows


INTERVALLES = {"C": 3, "B": 10, "A": 30}


def cmd_aujourdhui(path, aujourdhui=None, maxi=3):
    today = aujourdhui or _dt.date.today()
    rows = lire_suivi(path)
    faits = [r for r in rows if r["fait"] and r["dates"]]
    dus = []
    for r in faits:
        base = INTERVALLES.get(r["eval"] or "B", 10)
        # chaque reprise déjà faite double l'intervalle (répétition espacée simple)
        intervalle = base * (2 ** max(0, len(r["dates"]) - 1))
        echeance = r["dates"][-1] + _dt.timedelta(days=intervalle)
        retard = (today - echeance).days
        if retard >= 0:
            dus.append((retard, r, echeance))
    dus.sort(key=lambda x: (-x[0], x[1]["eval"] or "B"))
    print(f"Reprises au {today:%d/%m/%Y} : {len(dus)} lab(s) dû(s) sur {len(faits)} fait(s).")
    if not dus:
        prochain = min(((r["dates"][-1] + _dt.timedelta(days=INTERVALLES.get(r["eval"] or "B", 10) * (2 ** max(0, len(r["dates"]) - 1))), r) for r in faits), default=None)
        if prochain:
            print(f"Rien à reprendre aujourd'hui. Prochaine échéance : {prochain[1]['id']} le {prochain[0]:%d/%m/%Y}.")
        else:
            print("Aucun lab daté dans ce suivi : remplis la colonne Date (et l'auto-évaluation) au fil des labs.")
        return
    print("À faire aujourd'hui, à l'aveugle (README seulement, pas de solution), dans cet ordre :\n")
    for retard, r, ech in dus[:maxi]:
        raison = {"C": "noté C (pas acquis)", "B": "noté B (avec la doc)", "A": "noté A (consolidation)"}.get(r["eval"] or "B")
        print(f"  - {r['id']} {r['titre']}  — {raison}, {len(r['dates'])} passage(s), échéance {ech:%d/%m} ({"à l’heure" if retard == 0 else f"{retard} j de retard"})")
        if r["notes"]:
            print(f"      note : {r['notes']}")
    if len(dus) > maxi:
        print(f"\n  … et {len(dus) - maxi} autre(s) en attente : {', '.join(r['id'] for _, r, _ in dus[maxi:])}. Pas plus de {maxi} par jour : la régularité compte plus que le volume.")
    print("\nAprès chaque reprise : nouvelle date (séparée par « ; »), nouvelle lettre. Un A deux fois de suite = lab acquis, l'intervalle double.")
    print("Si une reprise est un C : refais le lab complet dans 3 jours, et relis la fiche de révision avant (docs/fiches/).")


def cmd_durees(path):
    rows = [r for r in lire_suivi(path) if r["prevu"] and r["reel"]]
    if not rows:
        print("Aucune durée réelle renseignée (colonne « Durée réelle », formats : 2h30, 2 h 30, 150 min).")
        return
    ratios = [r["reel"] / r["prevu"] for r in rows]
    moy = sum(ratios) / len(ratios)
    print(f"{len(rows)} lab(s) avec durée réelle. Ratio réel/prévu moyen : {moy:.2f} (1,00 = conforme).")
    if moy > 1.3:
        print("  → Tu mets en moyenne plus de 30 % de plus que prévu : prévois tes sessions avec ce coefficient, ce n'est pas un problème de niveau mais de planning.")
    elif moy < 0.7:
        print("  → Tu vas nettement plus vite que prévu : passe aux défis chronométrés (docs/defis.md) et aux variantes (tools/variante.py) pour garder de la marge de progression.")
    ecarts = sorted(rows, key=lambda r: -(r["reel"] / r["prevu"]))
    gros = [r for r in ecarts if r["reel"] / r["prevu"] > 1.3]
    if gros:
        print("\nLabs nettement plus longs que prévu (> +30 %) : à relire avant de les reprendre, et à noter dans docs/points-a-verifier.md si l'énoncé est en cause.")
        for r in gros:
            print(f"  - {r['id']} {r['titre']} : {r['reel']} min pour {r['prevu']} min prévues (×{r['reel'] / r['prevu']:.1f})")
    courts = [r for r in ecarts if r["reel"] / r["prevu"] < 0.6]
    if courts:
        print("\nLabs nettement plus courts (< 60 %) : vérifie que toutes les parties et toutes les vérifications ont été faites.")
        for r in courts:
            print(f"  - {r['id']} {r['titre']} : {r['reel']} min pour {r['prevu']} min prévues")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["questions", "blueprint", "suivi", "dependances", "all", "aujourdhui", "durees"])
    ap.add_argument("suivi", nargs="?", help="ta copie remplie de docs/suivi-progression.md (pour aujourdhui / durees)")
    ap.add_argument("--date", help="simuler une autre date (AAAA-MM-JJ)")
    a = ap.parse_args()
    if a.cmd in ("aujourdhui", "durees"):
        chemin = a.suivi or (DOCS / "suivi-progression.md")
        if a.cmd == "aujourdhui":
            cmd_aujourdhui(chemin, _parse_date(a.date) if a.date else None)
        else:
            cmd_durees(chemin)
        return
    if a.cmd in ("questions", "all"):
        cmd_questions()
    if a.cmd in ("blueprint", "all"):
        cmd_blueprint()
    if a.cmd in ("suivi", "all"):
        cmd_suivi()
    if a.cmd in ("dependances", "all"):
        cmd_dependances()


if __name__ == "__main__":
    main()
