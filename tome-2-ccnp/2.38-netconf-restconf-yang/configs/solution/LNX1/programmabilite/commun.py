"""Lab 2.38 - parametres communs (identifiants lus dans l'environnement ou demandes)."""
import getpass
import os

ROUTEUR = os.environ.get("NETCORP_ROUTEUR", "10.0.99.1")


def identifiants():
    utilisateur = os.environ.get("NETCORP_USER") or input("Utilisateur : ")
    mot_de_passe = os.environ.get("NETCORP_PASS") or getpass.getpass("Mot de passe : ")
    return utilisateur, mot_de_passe
