#!/usr/bin/env python3
"""Lab 2.38, tache 3 : session NETCONF, echange <hello> et capacites annoncees."""
from ncclient import manager

from commun import ROUTEUR, identifiants


def main():
    utilisateur, mot_de_passe = identifiants()
    with manager.connect(host=ROUTEUR, port=830, username=utilisateur, password=mot_de_passe,
                         hostkey_verify=False, look_for_keys=False, allow_agent=False) as m:
        capacites = list(m.server_capabilities)
        print(f"Identifiant de session : {m.session_id}")
        print(f"{len(capacites)} capacites annoncees")
        for c in capacites:
            if c.startswith("urn:ietf:params:netconf:"):
                print("  protocole :", c)
        modeles = [c for c in capacites if "module=" in c]
        print(f"{len(modeles)} modeles YANG, par exemple :")
        for c in modeles:
            if "ietf-interfaces" in c or "Cisco-IOS-XE-native" in c:
                print("  ", c.split("?")[0], "|", c.split("module=")[1].split("&")[0])


if __name__ == "__main__":
    main()
