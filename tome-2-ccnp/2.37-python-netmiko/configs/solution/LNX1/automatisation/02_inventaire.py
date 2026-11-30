#!/usr/bin/env python3
"""Lab 2.37, taches 3 et 4 : inventaire de tout le parc, en parallele, en JSON et en CSV."""
import csv
import json
from concurrent.futures import ThreadPoolExecutor

from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

from commun import DOSSIER, charger_inventaire, connexion, identifiants


def collecter(equipement, utilisateur, mot_de_passe):
    fiche = {"nom": equipement["nom"], "adresse": equipement["adresse"], "erreur": ""}
    try:
        with connexion(equipement, utilisateur, mot_de_passe) as session:
            version = session.send_command("show version", use_textfsm=True)
            interfaces = session.send_command("show ip interface brief", use_textfsm=True)
    except NetmikoTimeoutException:
        fiche["erreur"] = "injoignable"
        return fiche
    except NetmikoAuthenticationException:
        fiche["erreur"] = "authentification refusee"
        return fiche
    if isinstance(version, list) and version:
        fiche["version"] = version[0].get("version", "?")
        fiche["uptime"] = version[0].get("uptime", "?")
    if isinstance(interfaces, list):
        fiche["interfaces_actives"] = sum(1 for i in interfaces if i.get("status") == "up")
    return fiche


def main():
    utilisateur, mot_de_passe = identifiants()
    equipements = charger_inventaire()["equipements"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        fiches = list(pool.map(lambda e: collecter(e, utilisateur, mot_de_passe), equipements))

    with open(DOSSIER / "inventaire.json", "w", encoding="utf-8") as f:
        json.dump(fiches, f, indent=2, ensure_ascii=False)
    colonnes = ["nom", "adresse", "version", "uptime", "interfaces_actives", "erreur"]
    with open(DOSSIER / "inventaire.csv", "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=colonnes, restval="")
        ecrivain.writeheader()
        ecrivain.writerows(fiches)

    for fiche in fiches:
        etat = fiche["erreur"] or f"{fiche.get('version', '?')}, {fiche.get('interfaces_actives', '?')} interfaces actives"
        print(f"{fiche['nom']:5} {fiche['adresse']:15} {etat}")


if __name__ == "__main__":
    main()
