#!/usr/bin/env python3
"""Lab 3.25 - une modification sur tout le parc, en tout ou rien (NETCONF, base candidate).

    python3 03_transaction.py              # Loopback100 = 10.100.0.<n> partout
    python3 03_transaction.py --erreur R3  # adresse invalide sur R3 : rien ne doit changer nulle part
    python3 03_transaction.py --sans-confirmer   # tout est applique puis annule seul au bout de 60 s

Etapes : verrou de la base candidate partout, edit-config, validate ; si tout est bon, commit
confirme (60 s) partout ; verification de bout en bout ; confirmation partout, sinon annulation.
"""
import argparse
import subprocess
import sys

from jinja2 import Template

from outils import ICI, inventaire, netconf

PERSIST = "netcorp-transaction"
MODELE = Template((ICI / "modeles" / "loopback100.xml.j2").read_text())


def phase(libelle, sessions, action):
    """Applique action(nom, session) a chaque routeur ; renvoie la liste des erreurs."""
    erreurs = []
    for nom, m in sessions.items():
        try:
            action(nom, m)
            print(f"  {nom} : {libelle} OK")
        except Exception as exc:
            print(f"  {nom} : {libelle} ECHEC ({str(exc).splitlines()[0]})")
            erreurs.append(nom)
    return erreurs


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--erreur", help="equipement qui recoit une valeur invalide")
    p.add_argument("--sans-confirmer", action="store_true", help="ne pas confirmer : retour arriere automatique")
    args = p.parse_args()
    parc = inventaire()
    sessions = {nom: netconf(d["hote"]) for nom, d in parc.items()}
    try:
        print("== 1. Verrou de la base candidate")
        if phase("verrou", sessions, lambda n, m: m.lock("candidate")):
            sys.exit("Un autre outil modifie le parc : abandon.")

        print("== 2. Modification et validation dans la base candidate")
        def preparer(nom, m):
            adresse = "10.100.0.300" if nom == args.erreur else f"10.100.0.{parc[nom]['n']}"
            m.discard_changes()
            m.edit_config(target="candidate", config=MODELE.render(adresse=adresse))
            m.validate(source="candidate")
        if phase("preparation", sessions, preparer):
            print("== Echec : abandon de la transaction PARTOUT (discard-changes)")
            phase("abandon", sessions, lambda n, m: m.discard_changes())
            sys.exit(1)

        print("== 3. Commit confirme (60 s) sur tous les routeurs")
        if phase("commit confirme", sessions, lambda n, m: m.commit(confirmed=True, timeout="60", persist=PERSIST)):
            phase("annulation", sessions, lambda n, m: m.cancel_commit(persist_id=PERSIST))
            sys.exit(1)

        print("== 4. Verification de bout en bout : AUTO joint chaque Loopback100")
        ko = [nom for nom, d in parc.items()
              if subprocess.run(["ping", "-c", "3", "-W", "2", f"10.100.0.{d['n']}"], capture_output=True).returncode]
        if ko or args.sans_confirmer:
            print(f"  Pas de confirmation ({'echec : ' + ', '.join(ko) if ko else 'demande'}) : retour arriere")
            if args.sans_confirmer:
                print("  Les routeurs reviendront seuls a l'etat precedent dans 60 s.")
            else:
                phase("annulation", sessions, lambda n, m: m.cancel_commit(persist_id=PERSIST))
            sys.exit(1)

        print("== 5. Confirmation sur tous les routeurs")
        phase("confirmation", sessions, lambda n, m: m.commit(persist_id=PERSIST))
    finally:
        for m in sessions.values():
            try:
                m.unlock("candidate")
            except Exception:
                pass
            m.close_session()


if __name__ == "__main__":
    main()
