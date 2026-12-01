#!/usr/bin/env python3
"""Lab 3.21 - compare le reseau reel a NetBox (interfaces, adresses, descriptions).

Usage :
    export NETBOX_URL=http://127.0.0.1:8000 NETBOX_TOKEN=<jeton>
    export NETCORP_USER=admin NETCORP_PASS='NetCorp!2026'
    python3 controle_ecarts.py [--equipement R3]

Pour chaque equipement actif de NetBox (plateforme cisco-ios), le script lit la
configuration en SSH (adresse principale de NetBox), puis signale :
  - les interfaces configurees avec une adresse mais absentes de NetBox ;
  - les adresses et les descriptions differentes.
Il ne corrige rien : decider qui a raison est une decision humaine.
"""
import argparse
import ipaddress
import os
import re
import sys

import pynetbox
from netmiko import ConnectHandler


def lire_interfaces(texte: str) -> dict:
    """Interfaces d'une configuration IOS : {nom: {"description": ..., "ip": "a.b.c.d/n"}}."""
    res, courante = {}, None
    for ligne in texte.splitlines():
        m = re.match(r"^interface (\S+)", ligne)
        if m:
            courante = res.setdefault(m.group(1), {"description": "", "ip": None})
            continue
        if not ligne.startswith(" "):
            courante = None
        if courante is None:
            continue
        if m := re.match(r"^ description (.+)$", ligne):
            courante["description"] = m.group(1).strip()
        elif m := re.match(r"^ ip address (\S+) (\S+)$", ligne):
            courante["ip"] = str(ipaddress.ip_interface(f"{m.group(1)}/{m.group(2)}"))
    return res


def main():
    parser = argparse.ArgumentParser(description="Ecarts entre NetBox et le reseau reel")
    parser.add_argument("--equipement", help="un seul equipement")
    args = parser.parse_args()
    nb = pynetbox.api(os.environ.get("NETBOX_URL", "http://127.0.0.1:8000"), token=os.environ["NETBOX_TOKEN"])
    user, mdp = os.environ.get("NETCORP_USER", "admin"), os.environ.get("NETCORP_PASS")
    if not mdp:
        sys.exit("NETCORP_PASS n'est pas defini.")

    filtre = {"status": "active", "platform": "cisco-ios"}
    if args.equipement:
        filtre["name"] = args.equipement
    total = 0
    for eq in nb.dcim.devices.filter(**filtre):
        if not eq.primary_ip4:
            print(f"{eq.name} : pas d'adresse principale dans NetBox, ignore")
            continue
        hote = str(ipaddress.ip_interface(eq.primary_ip4.address).ip)
        with ConnectHandler(device_type="cisco_ios", host=hote, username=user, password=mdp) as cnx:
            reel = lire_interfaces(cnx.send_command("show running-config | section ^interface"))

        attendu = {}
        for intf in nb.dcim.interfaces.filter(device_id=eq.id):
            ips = list(nb.ipam.ip_addresses.filter(interface_id=intf.id))
            attendu[intf.name] = {"description": intf.description or "", "ip": ips[0].address if ips else None}

        ecarts = []
        for nom, r in reel.items():
            a = attendu.get(nom)
            if a is None:
                if r["ip"]:
                    ecarts.append((nom, "interface non documentee", f"ip {r['ip']}, « {r['description']} »"))
                continue
            if r["ip"] != a["ip"] and (r["ip"] or a["ip"]):
                ecarts.append((nom, "adresse", f"reseau {r['ip']} / NetBox {a['ip']}"))
            if a["description"] and r["description"] != a["description"]:
                ecarts.append((nom, "description", f"reseau « {r['description']} » / NetBox « {a['description']} »"))
        for nom, a in attendu.items():
            if a["ip"] and nom not in reel:
                ecarts.append((nom, "absente du reseau", f"NetBox {a['ip']}"))

        print(f"\n== {eq.name} ({hote}) : {len(ecarts)} ecart(s)")
        for nom, nature, detail in ecarts:
            print(f"  {nom:<18} {nature:<26} {detail}")
        total += len(ecarts)
    print(f"\nTotal : {total} ecart(s)")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
