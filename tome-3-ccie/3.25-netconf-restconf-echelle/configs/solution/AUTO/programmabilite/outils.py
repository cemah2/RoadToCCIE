"""Lab 3.25 - fonctions communes : inventaire, identifiants, execution en parallele."""
import os
import pathlib
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import yaml
from ncclient import manager

ICI = pathlib.Path(__file__).resolve().parent
UTILISATEUR = os.environ.get("NETCORP_USER", "admin")
MOT_DE_PASSE = os.environ.get("NETCORP_PASS", "")


def inventaire() -> dict:
    return yaml.safe_load((ICI / "equipements.yaml").read_text())


def netconf(hote: str):
    """Session NETCONF vers un routeur IOS-XE (port 830)."""
    return manager.connect(host=hote, port=830, username=UTILISATEUR, password=MOT_DE_PASSE,
                           hostkey_verify=False, device_params={"name": "iosxe"}, timeout=60)


def en_parallele(fonction, equipements: dict, travailleurs: int = 10) -> dict:
    """Applique fonction(nom, donnees) a chaque equipement en parallele ; renvoie {nom: resultat ou exception}."""
    resultats = {}
    with ThreadPoolExecutor(max_workers=travailleurs) as pool:
        futurs = {pool.submit(fonction, nom, d): nom for nom, d in equipements.items()}
        for f in as_completed(futurs):
            nom = futurs[f]
            try:
                resultats[nom] = f.result()
            except Exception as exc:  # une erreur sur un equipement ne doit pas arreter les autres
                resultats[nom] = exc
    return resultats


class Chrono:
    def __enter__(self):
        self.debut = time.perf_counter()
        return self

    def __exit__(self, *_):
        self.duree = time.perf_counter() - self.debut
