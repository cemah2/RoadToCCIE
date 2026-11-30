#!/usr/bin/env python3
"""Lab 2.38, tache 4 : recuperer un modele YANG depuis le routeur (<get-schema>)."""
import sys

from ncclient import manager

from commun import ROUTEUR, identifiants


def main():
    modules = sys.argv[1:] or ["ietf-interfaces", "ietf-ip"]
    utilisateur, mot_de_passe = identifiants()
    with manager.connect(host=ROUTEUR, port=830, username=utilisateur, password=mot_de_passe,
                         hostkey_verify=False, look_for_keys=False, allow_agent=False) as m:
        for module in modules:
            schema = m.get_schema(module)
            with open(f"{module}.yang", "w", encoding="utf-8") as f:
                f.write(schema.data)
            print(f"{module}.yang enregistre")
    print("Ensuite : pyang -f tree ietf-interfaces.yang")


if __name__ == "__main__":
    main()
