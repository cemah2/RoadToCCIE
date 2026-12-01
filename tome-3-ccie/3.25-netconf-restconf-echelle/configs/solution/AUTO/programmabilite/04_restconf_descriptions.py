#!/usr/bin/env python3
"""Lab 3.25 - descriptions normalisees des liens (liens.yaml) poussees en RESTCONF, en parallele.

PATCH sur le modele natif : seules les descriptions changent. Une seconde execution ne modifie rien
(le script compare avant d'ecrire). Avec la base candidate active, RESTCONF valide lui-meme chaque ecriture.
"""
import time

import requests
import urllib3
import yaml

from outils import ICI, MOT_DE_PASSE, UTILISATEUR, en_parallele, inventaire

urllib3.disable_warnings()
ENTETES = {"Accept": "application/yang-data+json", "Content-Type": "application/yang-data+json"}
LIENS = yaml.safe_load((ICI / "liens.yaml").read_text())


def appliquer(nom, d):
    s = requests.Session()
    s.auth, s.verify, s.headers = (UTILISATEUR, MOT_DE_PASSE), False, ENTETES
    changes = []
    for interface, description in LIENS.get(nom, {}).items():
        numero = interface.removeprefix("GigabitEthernet")
        url = f"https://{d['hote']}/restconf/data/Cisco-IOS-XE-native:native/interface/GigabitEthernet={numero}/description"
        actuelle = s.get(url, timeout=30)
        if actuelle.ok and actuelle.json().get("Cisco-IOS-XE-native:description") == description:
            continue
        for essai in range(3):  # reessai simple si le routeur est occupe (409 ou 503)
            r = s.patch(url, json={"Cisco-IOS-XE-native:description": description}, timeout=30)
            if r.status_code not in (409, 503):
                break
            time.sleep(2 * (essai + 1))
        r.raise_for_status()
        changes.append(interface)
    return changes


for nom, res in sorted(en_parallele(appliquer, inventaire()).items()):
    print(f"{nom} : {'ERREUR ' + str(res) if isinstance(res, Exception) else (', '.join(res) or 'rien a changer')}")
