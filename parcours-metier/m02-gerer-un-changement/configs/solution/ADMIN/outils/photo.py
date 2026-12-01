#!/usr/bin/env python3
"""Parcours Metier M.02 - photos « avant » et « apres » un changement, et leur comparaison.

Usage :
    source ~/venv/bin/activate
    python3 photo.py prendre avant-CHG-2026-014        # releve l'etat de tous les equipements
    python3 photo.py prendre apres-CHG-2026-014
    python3 photo.py comparer avant-CHG-2026-014 apres-CHG-2026-014

Les equipements et leurs adresses sont dans equipements.yaml ; les commandes relevees dependent
du type d'equipement (prefixe du nom : RTR ou SW). Les valeurs qui changent toutes seules (durees,
compteurs, minuteurs) sont masquees avant la comparaison : il ne reste que les vraies differences.

Identifiants : variables RESEAU_UTILISATEUR, RESEAU_MDP, RESEAU_ENABLE, sinon demandes au lancement.
Option --ssh : SSH au lieu de Telnet (a partir du module M.04).
"""
import argparse
import difflib
import getpass
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from netmiko import ConnectHandler

ICI = Path(__file__).resolve().parent
COMMANDES = {
    "RTR": ["show ip interface brief", "show ip route", "show ip protocols", "show ip ospf neighbor",
            "show running-config | include ^ip route|^ip nat|^ track|^track", "show track brief",
            "show ip sla summary", "show crypto session"],
    "SW": ["show ip interface brief", "show ip route", "show ip ospf neighbor", "show vlan brief",
           "show interfaces trunk", "show spanning-tree root"],
}
MASQUES = [  # (expression, remplacement) : ce qui varie sans qu'on ait rien change
    (re.compile(r"\b\d{1,2}:\d{2}:\d{2}(\.\d+)?\b"), "<duree>"),
    (re.compile(r"\b\d+[ywdh]\d+[wdhm]\b"), "<duree>"),
    (re.compile(r"\b\d+ (seconds?|minutes?|hours?|days?) ago\b"), "<il y a>"),
    (re.compile(r"\b\d+ changes?\b"), "<n> change(s)"),
    (re.compile(r"Last change [^\n]*"), "Last change <...>"),
    (re.compile(r"(Last update from \S+ on \S+, )\S+( ago)"), r"\1<duree>\2"),
]


def masquer(texte):
    for exp, rep in MASQUES:
        texte = exp.sub(rep, texte)
    return texte


def identifiants():
    return (os.environ.get("RESEAU_UTILISATEUR") or input("Utilisateur : "),
            os.environ.get("RESEAU_MDP") or getpass.getpass("Mot de passe : "),
            os.environ.get("RESEAU_ENABLE") or getpass.getpass("Mot de passe enable : "))


def relever(nom, ip, ids, ssh, dossier):
    famille = "RTR" if nom.startswith("RTR") else "SW"
    params = {"device_type": "cisco_ios" if ssh else "cisco_ios_telnet", "host": ip, "username": ids[0],
              "password": ids[1], "secret": ids[2], "fast_cli": False, "conn_timeout": 10}
    try:
        with ConnectHandler(**params) as c:
            c.enable()
            blocs = [f"===== {cmd}\n{c.send_command(cmd)}\n" for cmd in COMMANDES[famille]]
    except Exception as e:  # un equipement injoignable ne doit pas arreter la photo
        blocs = [f"===== INJOIGNABLE\n{type(e).__name__}: {e}\n"]
    (dossier / f"{nom}.txt").write_text("".join(blocs), encoding="utf-8")
    return nom, len(blocs)


def prendre(nom_photo, ssh):
    equipements = yaml.safe_load((ICI / "equipements.yaml").read_text())
    dossier = ICI / "photos" / nom_photo
    if dossier.exists():
        sys.exit(f"La photo {nom_photo} existe deja : choisis un autre nom.")
    dossier.mkdir(parents=True)
    ids = identifiants()
    with ThreadPoolExecutor(max_workers=6) as pool:
        for nom, n in pool.map(lambda kv: relever(kv[0], kv[1], ids, ssh, dossier), equipements.items()):
            print(f"  {nom:12} {n} commande(s)")
    print(f"Photo enregistree dans {dossier}")


def decouper(texte):
    """Rend {commande: sortie masquee}."""
    blocs = {}
    for bloc in texte.split("===== ")[1:]:
        cmd, _, sortie = bloc.partition("\n")
        blocs[cmd] = masquer(sortie)
    return blocs


def comparer(avant, apres):
    da, db = ICI / "photos" / avant, ICI / "photos" / apres
    total = 0
    for fa in sorted(da.glob("*.txt")):
        fb = db / fa.name
        if not fb.exists():
            print(f"### {fa.stem} : absent de la photo {apres}")
            continue
        a, b = decouper(fa.read_text()), decouper(fb.read_text())
        for cmd in sorted(set(a) | set(b), key=lambda c: list(a).index(c) if c in a else 99):
            if a.get(cmd) == b.get(cmd):
                continue
            total += 1
            print(f"### {fa.stem} : {cmd}")
            for ligne in difflib.unified_diff(a.get(cmd, "").splitlines(), b.get(cmd, "").splitlines(),
                                              lineterm="", n=0):
                if not ligne.startswith(("---", "+++", "@@")):
                    print(f"    {ligne}")
    print(f"\n{total} sortie(s) differente(s) entre {avant} et {apres}.")


def main():
    ap = argparse.ArgumentParser(description="Photos avant/apres un changement")
    sous = ap.add_subparsers(dest="action", required=True)
    p = sous.add_parser("prendre")
    p.add_argument("nom")
    p.add_argument("--ssh", action="store_true")
    c = sous.add_parser("comparer")
    c.add_argument("avant")
    c.add_argument("apres")
    args = ap.parse_args()
    if args.action == "prendre":
        prendre(args.nom, args.ssh)
    else:
        comparer(args.avant, args.apres)


if __name__ == "__main__":
    main()
