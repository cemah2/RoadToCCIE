#!/usr/bin/env python3
"""Lab 2.37, tache 8 : controle de sante OSPF avec gestion des erreurs."""
import sys

from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

from commun import charger_inventaire, connexion, identifiants


def main():
    utilisateur, mot_de_passe = identifiants()
    problemes = 0
    for equipement in charger_inventaire()["equipements"]:
        attendus = equipement.get("voisins_ospf")
        if attendus is None:
            continue
        try:
            with connexion(equipement, utilisateur, mot_de_passe) as session:
                voisins = session.send_command("show ip ospf neighbor", use_textfsm=True)
        except (NetmikoTimeoutException, NetmikoAuthenticationException) as erreur:
            print(f"ERREUR {equipement['nom']} : {type(erreur).__name__}")
            problemes += 1
            continue
        if not isinstance(voisins, list):
            voisins = []
        complets = [v for v in voisins if str(v.get("state", "")).upper().startswith("FULL")]
        etat = "OK" if len(complets) == attendus else "ANOMALIE"
        if etat != "OK":
            problemes += 1
        print(f"{etat:8} {equipement['nom']:5} {len(complets)}/{attendus} voisin(s) FULL")
    sys.exit(1 if problemes else 0)


if __name__ == "__main__":
    main()
