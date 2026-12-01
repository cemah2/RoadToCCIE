#!/usr/bin/env python3
"""Joue les vérifications d'un lab contre le réseau réel (EVE-NG), avec Netmiko.

Usage :
    pip install netmiko pyyaml
    python3 tools/verif_lab.py tome-2-ccnp/2.05-ospf-multizone --inventaire mon-inventaire.yaml
    python3 tools/verif_lab.py tome-2-ccnp/2.05-ospf-multizone --inventaire mon-inventaire.yaml --seulement R1,R2
    python3 tools/verif_lab.py tome-2-ccnp/2.05-ospf-multizone --extraire        # affiche les tests trouvés, sans se connecter

Le script lit le tableau « Vérifications et résultats attendus » (ou « Recette ») du README du lab : chaque
ligne dont la colonne de gauche contient une commande entre apostrophes inversées et un ou plusieurs noms
d'équipement entre parenthèses (`show ip ospf neighbor` (R2)) devient un test. Il exécute la commande sur
chaque équipement cité et affiche la sortie **à côté** du résultat attendu ; quand le résultat attendu
contient des fragments entre apostrophes inversées (`FULL/DR`), il vérifie leur présence dans la sortie et
marque le test PASS ou À VÉRIFIER. Il ne remplace pas ta lecture : il te fait gagner les connexions et
garde une trace datée (rapport Markdown dans le dossier du lab, non versionné).

Inventaire (YAML) : comment joindre chaque équipement. Exemple :

    acces:
      type: cisco_ios_telnet        # ou cisco_ios (SSH)
      utilisateur: admin            # facultatif pour les consoles Telnet d'EVE
      mot_de_passe_env: LAB_MDP     # nom de la variable d'environnement qui contient le mot de passe
      enable_env: LAB_ENABLE
    equipements:
      R1: {hote: 192.168.56.10, port: 32769}    # console Telnet d'EVE (port du nœud)
      R2: {hote: 10.255.0.2}                     # ou l'adresse de management du lab
      SW1: {hote: 192.168.56.10, port: 32771, type: cisco_ios_telnet}

Les mots de passe viennent de l'environnement, jamais de l'inventaire ni de la ligne de commande.
"""
import argparse
import datetime
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def extraire_tests(readme: Path):
    t = readme.read_text(encoding="utf-8")
    noeuds = []
    y = readme.parent / "lab.yaml"
    if y.exists():
        noeuds = list((yaml.safe_load(y.read_text(encoding="utf-8")).get("nodes") or {}).keys())
    sec = re.search(r"^## (?:Vérifications|Recette)[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not sec:
        return []
    rows = re.findall(r"^\|(.+)\|$", sec.group(1), re.M)
    tests = []
    for r in rows[2:]:
        cells = [c.strip() for c in r.split("|")]
        if len(cells) < 2 or all(set(c) <= set("-: ") for c in cells):
            continue
        gauche, attendu = cells[-2], cells[-1]
        cmds = re.findall(r"`([^`]+)`", gauche)
        cmds = [c for c in cmds if re.match(r"(show|ping|traceroute|trace|ip |dir|verify)", c)]
        hors_code = re.sub(r"`[^`]*`", " ", gauche)
        eqs = [n for n in noeuds if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", hors_code)]
        if not eqs:  # sans lab.yaml : noms entre parenthèses
            eqs = [e.strip() for grp in re.findall(r"\(([A-Z][A-Z0-9-]*(?:,\s*[A-Z][A-Z0-9-]*)*)\)", gauche) for e in grp.split(",")]
        if not cmds or not eqs:
            continue
        frags = [f for f in re.findall(r"`([^`]+)`", attendu) if len(f) >= 2]
        tests.append({"commandes": cmds, "equipements": eqs, "attendu": re.sub(r"\*\*", "", attendu), "fragments": frags})
    return tests


def connexion(nom, inv):
    from netmiko import ConnectHandler
    acces = inv.get("acces", {})
    e = inv["equipements"].get(nom)
    if not e:
        return None, f"{nom} absent de l'inventaire"
    params = {"device_type": e.get("type", acces.get("type", "cisco_ios_telnet")), "host": e["hote"],
              "port": e.get("port", 22 if "telnet" not in e.get("type", acces.get("type", "")) else 23),
              "username": e.get("utilisateur", acces.get("utilisateur", "")),
              "password": os.environ.get(acces.get("mot_de_passe_env", "LAB_MDP"), ""),
              "secret": os.environ.get(acces.get("enable_env", "LAB_ENABLE"), ""), "fast_cli": False}
    try:
        c = ConnectHandler(**params)
        try:
            c.enable()
        except Exception:
            pass
        return c, None
    except Exception as ex:
        return None, f"{type(ex).__name__}: {ex}"


def main():
    ap = argparse.ArgumentParser(description="Joue les vérifications d'un lab")
    ap.add_argument("lab", type=Path)
    ap.add_argument("--inventaire", type=Path)
    ap.add_argument("--seulement", help="équipements à tester, séparés par des virgules")
    ap.add_argument("--extraire", action="store_true")
    a = ap.parse_args()
    readme = a.lab / "README.md"
    if not readme.exists():
        sys.exit(f"{readme} introuvable")
    tests = extraire_tests(readme)
    if a.extraire or not a.inventaire:
        for i, t in enumerate(tests, 1):
            print(f"{i:2}. {', '.join(t['equipements'])} : {' ; '.join(t['commandes'])}\n    attendu : {t['attendu']}")
        print(f"\n{len(tests)} test(s) exécutable(s) extraits de {readme}")
        if not a.inventaire:
            print("Ajoute --inventaire <fichier.yaml> pour les jouer.")
        return
    inv = yaml.safe_load(a.inventaire.read_text(encoding="utf-8"))
    seulement = set(a.seulement.split(",")) if a.seulement else None
    sessions, rapport = {}, [f"# Vérifications du lab {a.lab.name} · {datetime.datetime.now():%Y-%m-%d %H:%M}", ""]
    n_pass = n_verif = n_err = 0
    for i, t in enumerate(tests, 1):
        for eq in t["equipements"]:
            if seulement and eq not in seulement:
                continue
            if eq not in sessions:
                sessions[eq] = connexion(eq, inv)
            c, err = sessions[eq]
            rapport.append(f"## Test {i} · {eq}\n\n**Attendu** : {t['attendu']}\n")
            if not c:
                rapport.append(f"> connexion impossible : {err}\n")
                print(f"[ERREUR] test {i} {eq} : {err}")
                n_err += 1
                continue
            for cmd in t["commandes"]:
                out = c.send_command(cmd, read_timeout=60)
                ok = [f for f in t["fragments"] if f in out]
                statut = "PASS" if t["fragments"] and len(ok) == len(t["fragments"]) else "À VÉRIFIER"
                if statut == "PASS":
                    n_pass += 1
                else:
                    n_verif += 1
                manque = [f for f in t["fragments"] if f not in out]
                print(f"[{statut:10}] test {i} {eq} : {cmd}" + (f"  (absent : {', '.join(manque)})" if manque else ""))
                rapport.append(f"`{cmd}` → **{statut}**" + (f" (absent : {', '.join('`' + m + '`' for m in manque)})" if manque else "") +
                               f"\n\n```\n{out.strip()}\n```\n")
    for c, _ in sessions.values():
        if c:
            c.disconnect()
    rapport.append(f"\n**Bilan** : {n_pass} PASS, {n_verif} à vérifier à la lecture, {n_err} erreur(s) de connexion.")
    out = a.lab / f"verifications-{datetime.datetime.now():%Y%m%d-%H%M}.md"
    out.write_text("\n".join(rapport), encoding="utf-8")
    print(f"\n{n_pass} PASS, {n_verif} à vérifier, {n_err} erreur(s). Rapport : {out}")


if __name__ == "__main__":
    main()
