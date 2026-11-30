#!/usr/bin/env python3
"""Lab 2.37, tache 7 : verification de conformite, rapport JSON et code de retour."""
import json
import re
import sys

from commun import DOSSIER, charger_inventaire, connexion, identifiants


def regles(equipement, syslog):
    """Chaque regle : (description, motif qui DOIT etre present ou None, motif qui ne doit PAS l'etre ou None)."""
    ntp = r"^ntp master" if equipement["ntp"] == "master" else rf"^ntp server {re.escape(equipement['ntp'])}"
    return [
        ("SSH seulement sur les lignes VTY", None, r"^ transport input .*telnet"),
        ("Chiffrement des mots de passe", r"^service password-encryption", None),
        ("Journaux vers le serveur Syslog", rf"^logging host {re.escape(syslog)}", None),
        ("Synchronisation NTP", ntp, None),
        ("Banniere de connexion", r"^banner login", None),
        ("ACL sur les lignes VTY", r"^ access-class MGMT-ACCESS in", None),
    ]


def verifier(config, equipement, syslog):
    resultats = []
    for description, present, absent in regles(equipement, syslog):
        ok = True
        if present and not re.search(present, config, re.M):
            ok = False
        if absent and re.search(absent, config, re.M):
            ok = False
        resultats.append({"regle": description, "conforme": ok})
    return resultats


def main():
    utilisateur, mot_de_passe = identifiants()
    inventaire = charger_inventaire()
    rapport, ecarts = {}, 0
    for equipement in inventaire["equipements"]:
        with connexion(equipement, utilisateur, mot_de_passe) as session:
            config = session.send_command("show running-config")
        resultats = verifier(config, equipement, inventaire["syslog"])
        rapport[equipement["nom"]] = resultats
        for r in resultats:
            if not r["conforme"]:
                ecarts += 1
                print(f"NON CONFORME  {equipement['nom']:5} {r['regle']}")
    with open(DOSSIER / "conformite.json", "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)
    print(f"{ecarts} ecart(s). Rapport : conformite.json")
    sys.exit(1 if ecarts else 0)


if __name__ == "__main__":
    main()
