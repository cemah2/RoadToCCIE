#!/usr/bin/env python3
"""Lab 2.37, tache 5 : sauvegarde horodatee des configurations et differences avec la precedente."""
import difflib
from datetime import datetime

from commun import DOSSIER, charger_inventaire, connexion, identifiants

IGNORER = ("Building configuration", "Current configuration", "! Last configuration change",
           "! NVRAM config last updated", "ntp clock-period")


def nettoyer(texte):
    return [l for l in texte.splitlines() if not l.startswith(IGNORER)]


def main():
    utilisateur, mot_de_passe = identifiants()
    horodatage = datetime.now().strftime("%Y%m%d-%H%M%S")
    for equipement in charger_inventaire()["equipements"]:
        dossier = DOSSIER / "sauvegardes" / equipement["nom"]
        dossier.mkdir(parents=True, exist_ok=True)
        precedentes = sorted(dossier.glob("*.cfg"))
        with connexion(equipement, utilisateur, mot_de_passe) as session:
            config = session.send_command("show running-config")
        fichier = dossier / f"{horodatage}.cfg"
        fichier.write_text(config, encoding="utf-8")
        print(f"== {equipement['nom']} : {fichier.relative_to(DOSSIER)}")
        if precedentes:
            avant = nettoyer(precedentes[-1].read_text(encoding="utf-8"))
            apres = nettoyer(config)
            diff = list(difflib.unified_diff(avant, apres, precedentes[-1].name, fichier.name, lineterm=""))
            print("\n".join(diff) if diff else "   aucune modification")


if __name__ == "__main__":
    main()
