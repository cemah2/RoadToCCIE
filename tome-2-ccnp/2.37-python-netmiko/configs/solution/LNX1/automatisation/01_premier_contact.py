#!/usr/bin/env python3
"""Lab 2.37, tache 2 : premiere connexion, sortie brute et sortie analysee."""
from commun import charger_inventaire, connexion, identifiants


def main():
    utilisateur, mot_de_passe = identifiants()
    r1 = charger_inventaire()["equipements"][0]
    with connexion(r1, utilisateur, mot_de_passe) as session:
        print("Invite :", session.find_prompt())
        brute = session.send_command("show version")
        print("Sortie brute (texte), premiere ligne :", brute.splitlines()[0])
        analysee = session.send_command("show version", use_textfsm=True)
        if isinstance(analysee, list):
            print("Sortie analysee (liste de dictionnaires) :")
            for cle, valeur in analysee[0].items():
                print(f"  {cle:20} {valeur}")
        else:
            print("Pas de modele TextFSM pour cette sortie : texte brut renvoye.")


if __name__ == "__main__":
    main()
