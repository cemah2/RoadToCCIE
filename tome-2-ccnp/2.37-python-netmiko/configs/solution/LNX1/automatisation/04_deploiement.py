#!/usr/bin/env python3
"""Lab 2.37, tache 6 : configuration standard generee par Jinja2, en simulation puis appliquee."""
import argparse

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from commun import DOSSIER, charger_inventaire, connexion, identifiants


def main():
    parser = argparse.ArgumentParser(description="Deploie la configuration standard de NetCorp.")
    parser.add_argument("--appliquer", action="store_true", help="envoie vraiment la configuration")
    parser.add_argument("--equipement", help="limite a un equipement (nom)")
    args = parser.parse_args()

    inventaire = charger_inventaire()
    env = Environment(loader=FileSystemLoader(DOSSIER / "modeles"), undefined=StrictUndefined)
    modele = env.get_template("standard.j2")
    cibles = [e for e in inventaire["equipements"] if not args.equipement or e["nom"] == args.equipement]

    utilisateur = mot_de_passe = None
    if args.appliquer:
        utilisateur, mot_de_passe = identifiants()
    for equipement in cibles:
        lignes = modele.render(equipement=equipement, syslog=inventaire["syslog"]).splitlines()
        print(f"== {equipement['nom']}")
        print("\n".join(f"   {l}" for l in lignes))
        if args.appliquer:
            with connexion(equipement, utilisateur, mot_de_passe) as session:
                session.send_config_set(lignes, cmd_verify=False)
                session.save_config()
            print("   -> appliquee et sauvegardee")
    if not args.appliquer:
        print("\nSimulation seulement : relance avec --appliquer pour envoyer la configuration.")


if __name__ == "__main__":
    main()
