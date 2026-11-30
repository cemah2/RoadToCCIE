#!/usr/bin/env python3
"""Lab 2.38, tache 5 : <get-config> filtre sur les interfaces, converti en dictionnaire."""
import json

import xmltodict
from ncclient import manager

from commun import ROUTEUR, identifiants

FILTRE = """
<filter>
  <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
    <interface/>
  </interfaces>
</filter>
"""


def main():
    utilisateur, mot_de_passe = identifiants()
    with manager.connect(host=ROUTEUR, port=830, username=utilisateur, password=mot_de_passe,
                         hostkey_verify=False, look_for_keys=False, allow_agent=False) as m:
        reponse = m.get_config(source="running", filter=FILTRE)
    donnees = xmltodict.parse(reponse.data_xml)["data"]["interfaces"]["interface"]
    if isinstance(donnees, dict):  # une seule interface : xmltodict renvoie un dictionnaire, pas une liste
        donnees = [donnees]
    for interface in donnees:
        adresses = (interface.get("ipv4") or {}).get("address") or []
        if isinstance(adresses, dict):
            adresses = [adresses]
        ip = ", ".join(a.get("ip", "") for a in adresses) or "-"
        print(f"{interface['name']:22} {interface.get('enabled', '?'):6} {ip:15} {interface.get('description', '')}")
    with open("interfaces.json", "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=2)
    print("Donnees completes : interfaces.json")


if __name__ == "__main__":
    main()
