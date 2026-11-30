"""Lab 2.37 - fonctions communes a tous les scripts."""
import getpass
import os
from pathlib import Path

import yaml
from netmiko import ConnectHandler

DOSSIER = Path(__file__).resolve().parent


def charger_inventaire(fichier=DOSSIER / "inventaire.yaml"):
    """Renvoie le contenu complet de l'inventaire (dictionnaire)."""
    with open(fichier, encoding="utf-8") as f:
        return yaml.safe_load(f)


def identifiants():
    """Lit les identifiants dans l'environnement, sinon les demande (jamais en clair dans le code)."""
    utilisateur = os.environ.get("NETCORP_USER") or input("Utilisateur : ")
    mot_de_passe = os.environ.get("NETCORP_PASS") or getpass.getpass("Mot de passe : ")
    return utilisateur, mot_de_passe


def connexion(equipement, utilisateur, mot_de_passe):
    """Ouvre une session SSH avec Netmiko (a utiliser avec 'with')."""
    return ConnectHandler(
        device_type=equipement.get("type", "cisco_ios"),
        host=equipement["adresse"],
        username=utilisateur,
        password=mot_de_passe,
        timeout=20,
    )
