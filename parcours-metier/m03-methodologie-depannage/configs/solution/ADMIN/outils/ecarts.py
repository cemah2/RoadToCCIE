#!/usr/bin/env python3
"""Parcours Metier M.03 - ecarts entre la configuration en cours et la derniere sauvegarde de reference.

Usage :
    source ~/venv/bin/activate
    python3 ecarts.py [--reference ../reference] [--ssh] [EQUIPEMENT...]

Pour chaque equipement de equipements.yaml (ou ceux donnes en argument) : lit la configuration en cours,
la compare a reference/<EQUIPEMENT>.cfg et affiche les lignes ajoutees (+) et retirees (-), chacune
dans son contexte (« interface Ethernet0/3 > switchport trunk allowed vlan 10,20,99 »).

La comparaison porte sur le sens, pas sur la forme : l'ordre des lignes, les numeros de sequence des
ACL, les « no shutdown » et quelques ecritures equivalentes sont normalises, et seules les sections
qui comptent pour l'exploitation sont comparees (voir SECTIONS). Une difference restante peut encore
etre une simple difference d'ecriture : on la lit avant de conclure.

Identifiants : variables RESEAU_UTILISATEUR, RESEAU_MDP, RESEAU_ENABLE, sinon demandes au lancement.
"""
import argparse
import getpass
import os
import re
import sys
from pathlib import Path

import yaml
from netmiko import ConnectHandler

ICI = Path(__file__).resolve().parent
SECTIONS = ("hostname", "interface", "router ", "ip route", "ip nat", "ip access-list", "access-list", "ip sla",
            "track", "spanning-tree", "no spanning-tree", "ip dhcp", "crypto", "username", "enable",
            "route-map", "ntp", "logging", "snmp-server", "aaa", "ip default-gateway", "ip ssh", "archive")
DEFAUTS_IGNORES = {"spanning-tree mode pvst", "spanning-tree extend system-id"}
# Les VLAN ne sont pas compares : en mode VTP serveur (le defaut), ils sont dans vlan.dat et
# n'apparaissent pas dans « show running-config ». On les verifie avec « show vlan brief ».
INTERFACE_VIDE = {"no ip address", "shutdown"}  # interface inutilisee telle qu'IOS l'affiche
NORMALISATIONS = [
    (re.compile(r"^(\s+)\d+ (permit|deny|remark) "), r"\1\2 "),     # numeros de sequence des ACL
    (re.compile(r" password 0 "), " password "),
    (re.compile(r"^(\s+)encr "), r"\1encryption "),
]


def contextualiser(texte):
    """Rend l'ensemble des lignes significatives, chacune avec sa section parente."""
    lignes, parent, enfants = set(), None, {}
    for brute in texte.splitlines():
        if not brute.strip() or brute.startswith(("!", "Building", "Current configuration", "end")):
            continue
        ligne = brute.rstrip()
        for exp, rep in NORMALISATIONS:
            ligne = exp.sub(rep, ligne)
        if not ligne.startswith(" "):
            parent = ligne
            enfants.setdefault(parent, set())
        elif parent:
            enfants[parent].add(ligne.strip())
    for p, e in enfants.items():
        if not p.startswith(SECTIONS) or p in DEFAUTS_IGNORES or p.startswith("line "):
            continue
        e = {x for x in e if x != "no shutdown"}
        lignes.add(p)
        lignes.update(f"{p} > {x}" for x in e)
    return lignes


def ecarts(reference, en_cours):
    ref, cour = contextualiser(reference), contextualiser(en_cours)
    # interface absente de la reference et vide (inutilisee) : ce n'est pas un ecart
    for p in {l for l in cour - ref if l.startswith("interface") and " > " not in l}:
        enfants = {l.split(" > ", 1)[1] for l in cour if l.startswith(p + " > ")}
        if enfants <= INTERFACE_VIDE:
            cour -= {p} | {f"{p} > {x}" for x in enfants}
    return sorted(cour - ref), sorted(ref - cour)


def main():
    ap = argparse.ArgumentParser(description="Ecarts avec la configuration de reference")
    ap.add_argument("equipements", nargs="*")
    ap.add_argument("--reference", default=str(ICI.parent / "reference"))
    ap.add_argument("--ssh", action="store_true")
    args = ap.parse_args()
    inventaire = yaml.safe_load((ICI / "equipements.yaml").read_text())
    noms = args.equipements or list(inventaire)
    ids = (os.environ.get("RESEAU_UTILISATEUR") or input("Utilisateur : "),
           os.environ.get("RESEAU_MDP") or getpass.getpass("Mot de passe : "),
           os.environ.get("RESEAU_ENABLE") or getpass.getpass("Mot de passe enable : "))
    total = 0
    for nom in noms:
        fichier = Path(args.reference) / f"{nom}.cfg"
        if not fichier.exists():
            print(f"### {nom} : pas de reference ({fichier})")
            continue
        params = {"device_type": "cisco_ios" if args.ssh else "cisco_ios_telnet", "host": inventaire[nom],
                  "username": ids[0], "password": ids[1], "secret": ids[2], "fast_cli": False}
        try:
            with ConnectHandler(**params) as c:
                c.enable()
                en_cours = c.send_command("show running-config")
        except Exception as e:
            print(f"### {nom} : injoignable ({type(e).__name__})")
            continue
        ajouts, retraits = ecarts(fichier.read_text(), en_cours)
        print(f"### {nom} : {len(ajouts)} ajout(s), {len(retraits)} retrait(s)")
        for l in retraits:
            print(f"  - {l}")
        for l in ajouts:
            print(f"  + {l}")
        total += len(ajouts) + len(retraits)
    print(f"\n{total} ecart(s) au total.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
