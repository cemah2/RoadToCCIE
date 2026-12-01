#!/usr/bin/env python3
"""Mode examen : chronomètre, solution mise sous scellé, rapport de fin prérempli.

Usage :
    python3 tools/examen.py demarrer tome-4-objectif-ccie/4.21-examen-blanc-complet --duree 8h
    python3 tools/examen.py statut
    python3 tools/examen.py pause          /   python3 tools/examen.py reprendre
    python3 tools/examen.py terminer       -> restaure la solution, écrit rapport-examen-<date>.md dans le lab
    python3 tools/examen.py abandonner     -> restaure sans rapport

Ce que « sous scellé » veut dire : SOLUTION.md et configs/solution/ sont déplacés hors du lab, dans .examen/ (ignoré par
Git), jusqu'à « terminer ». Ce n'est pas un coffre-fort : c'est une friction suffisante pour ne pas « jeter un œil ».
Pendant l'examen, ne commite pas (les fichiers déplacés apparaîtraient supprimés) ; « terminer » remet tout en place.

Le rapport de fin reprend les parties et tâches du README, le tableau des vérifications, la durée réelle, les pauses,
et une grille d'auto-notation ; pour un examen blanc qui a un rapport-de-score.md, il y renvoie. Les durées par défaut :
celle de l'en-tête du README (« Durée estimée »).
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ETAT = ROOT / ".examen" / "en-cours.json"


def now():
    return dt.datetime.now().replace(microsecond=0)


def lire_etat():
    if not ETAT.exists():
        sys.exit("Aucun examen en cours (python3 tools/examen.py demarrer <lab>).")
    return json.loads(ETAT.read_text(encoding="utf-8"))


def ecrire_etat(e):
    ETAT.parent.mkdir(exist_ok=True)
    ETAT.write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")


def parse_duree(s):
    m = re.match(r"^\s*(\d+)\s*h\s*(\d{1,2})?\s*(?:min)?\s*$", s or "", re.I)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2) or 0)
    m = re.match(r"^\s*(\d+)\s*(?:min|m)\s*$", s or "", re.I)
    if m:
        return int(m.group(1))
    return None


def fmt(minutes):
    return f"{minutes // 60} h {minutes % 60:02d}"


def temps_ecoule(e, fin=None):
    """Minutes écoulées hors pauses."""
    debut = dt.datetime.fromisoformat(e["debut"])
    fin = fin or now()
    total = (fin - debut).total_seconds() / 60
    for p in e["pauses"]:
        d = dt.datetime.fromisoformat(p["debut"])
        f = dt.datetime.fromisoformat(p["fin"]) if p.get("fin") else fin
        total -= (f - d).total_seconds() / 60
    return int(total)


def sceller(lab: Path, slug: str):
    dest = ROOT / ".examen" / slug
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    deplaces = []
    for nom in ("SOLUTION.md", "configs/solution"):
        src = lab / nom
        if src.exists():
            cible = dest / nom
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(cible))
            deplaces.append(nom)
    return deplaces


def desceller(lab: Path, slug: str):
    dest = ROOT / ".examen" / slug
    for nom in ("SOLUTION.md", "configs/solution"):
        src = dest / nom
        if src.exists():
            cible = lab / nom
            if cible.exists():
                if cible.is_dir():
                    shutil.rmtree(cible)
                else:
                    cible.unlink()
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(cible))
    if dest.exists():
        shutil.rmtree(dest)


def cmd_demarrer(a):
    lab = a.lab.resolve()
    readme = lab / "README.md"
    if not readme.exists():
        sys.exit(f"{lab}/README.md introuvable")
    if ETAT.exists():
        sys.exit("Un examen est déjà en cours : termine-le ou abandonne-le d'abord.")
    t = readme.read_text(encoding="utf-8")
    m = re.search(r"^\| \*\*Durée estimée\*\* \| ([^|]+) \|", t, re.M)
    duree = parse_duree(a.duree) if a.duree else parse_duree(m.group(1) if m else "")
    if not duree:
        sys.exit("Durée inconnue : précise --duree 3h ou --duree 2h30.")
    slug = lab.name
    deplaces = sceller(lab, slug)
    e = {"lab": str(lab.relative_to(ROOT)), "slug": slug, "debut": now().isoformat(), "duree_min": duree,
         "pauses": [], "scelles": deplaces}
    ecrire_etat(e)
    print(f"Examen démarré à {now():%H:%M} · {e['lab']} · durée {fmt(duree)} · fin prévue {(now() + dt.timedelta(minutes=duree)):%H:%M}")
    print("Sous scellé : " + (", ".join(deplaces) if deplaces else "rien (pas de solution dans ce lab)"))
    print("Règles : pas de solution, pas de dépôt Git, documentation Cisco autorisée si l'examen l'autorise. `statut` pour le temps restant.")


def cmd_statut(a):
    e = lire_etat()
    ecoule = temps_ecoule(e)
    reste = e["duree_min"] - ecoule
    en_pause = e["pauses"] and not e["pauses"][-1].get("fin")
    print(f"{e['lab']} · écoulé {fmt(max(ecoule, 0))} / {fmt(e['duree_min'])} · "
          + (f"reste {fmt(reste)}" if reste >= 0 else f"DÉPASSÉ de {fmt(-reste)}")
          + (" · EN PAUSE" if en_pause else "") + f" · {len(e['pauses'])} pause(s)")


def cmd_pause(a):
    e = lire_etat()
    if e["pauses"] and not e["pauses"][-1].get("fin"):
        sys.exit("Déjà en pause.")
    e["pauses"].append({"debut": now().isoformat()})
    ecrire_etat(e)
    print(f"Pause à {now():%H:%M}. Le chronomètre est arrêté ; note-le dans le rapport : à l'examen réel, il n'y a pas de pause.")


def cmd_reprendre(a):
    e = lire_etat()
    if not e["pauses"] or e["pauses"][-1].get("fin"):
        sys.exit("Pas en pause.")
    e["pauses"][-1]["fin"] = now().isoformat()
    ecrire_etat(e)
    cmd_statut(a)


def parties_et_taches(t):
    out = []
    for m in re.finditer(r"^### (Partie \d+[^\n]*)\n(.*?)(?=^### |^## |\Z)", t, re.M | re.S):
        taches = re.findall(r"^\*\*(Tâche \d+)[^*]*\*\*", m.group(2), re.M)
        out.append((m.group(1), taches))
    return out


def verifications(t):
    sec = re.search(r"^## (?:Vérifications|Recette)[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not sec:
        return []
    rows = []
    for r in re.findall(r"^\|(.+)\|$", sec.group(1), re.M)[2:]:
        cells = [c.strip() for c in r.split("|")]
        if len(cells) >= 2 and not all(set(c) <= set("-: ") for c in cells):
            rows.append((cells[-2], cells[-1]))
    return rows


def cmd_terminer(a):
    e = lire_etat()
    fin = now()
    if e["pauses"] and not e["pauses"][-1].get("fin"):
        e["pauses"][-1]["fin"] = fin.isoformat()
    ecoule = temps_ecoule(e, fin)
    lab = ROOT / e["lab"]
    desceller(lab, e["slug"])
    t = (lab / "README.md").read_text(encoding="utf-8")
    titre = re.search(r"^# (.+)$", t, re.M).group(1)
    rapport = lab / f"rapport-examen-{fin:%Y-%m-%d-%H%M}.md"
    L = [f"# Rapport d'examen · {titre}", "",
         f"| | |", "|---|---|",
         f"| **Date** | {fin:%d/%m/%Y} |",
         f"| **Début / fin** | {dt.datetime.fromisoformat(e['debut']):%H:%M} → {fin:%H:%M} |",
         f"| **Durée prévue** | {fmt(e['duree_min'])} |",
         f"| **Durée réelle (hors pauses)** | {fmt(ecoule)} ({'dans les temps' if ecoule <= e['duree_min'] else 'dépassement de ' + fmt(ecoule - e['duree_min'])}) |",
         f"| **Pauses** | {len(e['pauses'])}" + (" (" + ", ".join(f"{dt.datetime.fromisoformat(p['debut']):%H:%M}–{dt.datetime.fromisoformat(p['fin']):%H:%M}" for p in e["pauses"]) + ")" if e["pauses"] else "") + " |",
         "", "> Remplis ce rapport **avant** d'ouvrir la solution, puis complète la colonne « après correction ». "
         "Reporte la durée réelle et l'auto-évaluation dans ton [suivi](../../docs/suivi-progression.md).", ""]
    pt = parties_et_taches(t)
    if pt:
        L += ["## Tâches", "", "| Partie | Tâche | Fait ? | Sûr de moi ? | Après correction (OK / partiel / raté) | Cause si raté |", "|---|---|---|---|---|---|"]
        for partie, taches in pt:
            for tache in taches or ["(sans tâche numérotée)"]:
                L.append(f"| {partie.split(' : ')[0]} | {tache} | ☐ | ☐ | | |")
        L.append("")
    livr = re.findall(r"^\*\*(Livrable \d+)[^*]*\*\*", t, re.M)
    if livr:
        L += ["## Livrables", "", "| Livrable | Rédigé ? | Note / 10 après relecture | Ce qui manquait |", "|---|---|---|---|"]
        L += [f"| {x} | ☐ | | |" for x in livr]
        L.append("")
    vs = verifications(t)
    if vs:
        L += ["## Vérifications de l'énoncé", "", "| Test | Attendu | Résultat obtenu | OK ? |", "|---|---|---|---|"]
        L += [f"| {a_} | {b} | | ☐ |" for a_, b in vs]
        L.append("")
    if (lab / "rapport-de-score.md").exists():
        L += ["## Score", "", f"Cet examen blanc a une grille par domaine : [rapport-de-score.md](rapport-de-score.md). Remplis-la maintenant, puis reporte ici le total : **… / 100**.", ""]
    else:
        L += ["## Score", "", "Tâches réussies / total : **… / …** · Vérifications passées : **… / …** · Verdict (≥ 80 % = acquis) : **…**", ""]
    L += ["## Gestion du temps", "",
          "| Partie | Temps passé | Commentaire (blocage, relecture, erreur de compréhension) |", "|---|---|---|"]
    L += [f"| {p_.split(' : ')[0]} | | |" for p_, _ in pt] or ["| (tout) | | |"]
    L += ["", "## Ce que je refais", "",
          "- [ ] Technologies à reprendre (fiches : `docs/fiches/`) : ",
          "- [ ] Labs à refaire à l'aveugle (dates dans le suivi) : ",
          "- [ ] Pièges tombés (relire l'encadré « Pièges classiques » du lab) : ",
          "- [ ] Prochain examen blanc prévu le : ", ""]
    rapport.write_text("\n".join(L), encoding="utf-8")
    ETAT.unlink()
    print(f"Examen terminé à {fin:%H:%M} · durée réelle {fmt(ecoule)} pour {fmt(e['duree_min'])} prévues.")
    print(f"Solution restaurée. Rapport prérempli : {rapport.relative_to(ROOT)} (remplis-le AVANT d'ouvrir SOLUTION.md).")


def cmd_abandonner(a):
    e = lire_etat()
    desceller(ROOT / e["lab"], e["slug"])
    ETAT.unlink()
    print("Examen abandonné, solution restaurée. Note dans ton journal pourquoi : c'est une information utile.")


def main():
    ap = argparse.ArgumentParser(description="Mode examen")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demarrer")
    d.add_argument("lab", type=Path)
    d.add_argument("--duree", help="ex. 8h, 3h, 2h30 (défaut : durée estimée du README)")
    for n in ("statut", "pause", "reprendre", "terminer", "abandonner"):
        sub.add_parser(n)
    a = ap.parse_args()
    {"demarrer": cmd_demarrer, "statut": cmd_statut, "pause": cmd_pause, "reprendre": cmd_reprendre,
     "terminer": cmd_terminer, "abandonner": cmd_abandonner}[a.cmd](a)


if __name__ == "__main__":
    main()
