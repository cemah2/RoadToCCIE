#!/usr/bin/env python3
"""Lab 3.14 - interroger l'API REST de SD-WAN Manager (vManage) depuis le poste ADM.

Usage :
    export SDWAN_HOST=10.255.0.1 SDWAN_USER=admin
    read -s SDWAN_PASS; export SDWAN_PASS
    python3 sdwan_api.py devices            # inventaire : hostname, system IP, site, version, joignabilite
    python3 sdwan_api.py bfd EDGE-BDX       # sessions BFD (tunnels) d'un WAN Edge, par couleur
    python3 sdwan_api.py interfaces EDGE-BDX
    python3 sdwan_api.py description EDGE-BDX GigabitEthernet3 "Vers PC-BDX"   # ecriture : description d'interface via le groupe de configuration (PUT)

Authentification de SD-WAN Manager (documentee dans le lab 2.38, tache 8) :
    1. POST /j_security_check (formulaire j_username / j_password) : cookie de session JSESSIONID ;
    2. GET  /dataservice/client/token : jeton XSRF a renvoyer dans l'en-tete X-XSRF-TOKEN pour toute
       requete qui modifie (POST, PUT, DELETE).
Le certificat de Manager est signe par l'autorite du lab (ROOTCA.pem, cree par PKI/creer-ca.sh au lab 3.11) : on le verifie (verify=CA)
au lieu de desactiver la verification.
"""
import json
import os
import sys
from pathlib import Path

import requests

HOST = os.environ.get("SDWAN_HOST", "10.255.0.1")
CA = os.environ.get("SDWAN_CA", str(Path(__file__).resolve().parent.parent / "PKI" / "ROOTCA.pem"))
BASE = f"https://{HOST}"


def session():
    user, pwd = os.environ.get("SDWAN_USER", "admin"), os.environ.get("SDWAN_PASS")
    if not pwd:
        sys.exit("SDWAN_PASS n'est pas defini (read -s SDWAN_PASS; export SDWAN_PASS).")
    s = requests.Session()
    s.verify = CA if Path(CA).exists() else True
    r = s.post(f"{BASE}/j_security_check", data={"j_username": user, "j_password": pwd})
    if r.status_code != 200 or "<html" in r.text.lower():
        sys.exit("Authentification refusee (Manager renvoie la page de connexion).")
    s.headers["X-XSRF-TOKEN"] = s.get(f"{BASE}/dataservice/client/token").text
    s.headers["Content-Type"] = "application/json"
    return s


def devices(s):
    data = s.get(f"{BASE}/dataservice/device").json()["data"]
    print(f"{'hostname':12} {'system-ip':14} {'site':6} {'type':8} {'version':10} {'joignable':10}")
    for d in sorted(data, key=lambda x: x["host-name"]):
        print(f"{d['host-name']:12} {d['system-ip']:14} {d.get('site-id', '-'):6} {d['device-type']:8} "
              f"{d.get('version', '?'):10} {d.get('reachability', '?'):10}")
    return data


def system_ip(s, hostname):
    for d in s.get(f"{BASE}/dataservice/device").json()["data"]:
        if d["host-name"] == hostname:
            return d["system-ip"]
    sys.exit(f"{hostname} inconnu de Manager.")


def bfd(s, hostname):
    ip = system_ip(s, hostname)
    data = s.get(f"{BASE}/dataservice/device/bfd/sessions", params={"deviceId": ip}).json()["data"]
    print(f"{'couleur locale':16} {'couleur distante':16} {'site distant':12} {'system-ip distant':16} {'etat':6} {'uptime'}")
    for b in data:
        print(f"{b['local-color']:16} {b['color']:16} {b['site-id']:12} {b['system-ip']:16} {b['state']:6} {b.get('uptime', '')}")


def interfaces(s, hostname):
    ip = system_ip(s, hostname)
    data = s.get(f"{BASE}/dataservice/device/interface", params={"deviceId": ip}).json()["data"]
    for i in sorted(data, key=lambda x: (x.get("vpn-id", 0), x["ifname"])):
        print(f"VPN {i.get('vpn-id', '?'):>3}  {i['ifname']:22} {i.get('ip-address', '-'):18} {i.get('if-admin-status', '?'):5}/{i.get('if-oper-status', '?'):5} {i.get('desc', '')}")


def description(s, hostname, ifname, desc):
    """Change la description d'une interface dans le groupe de configuration du site, puis deploie."""
    groups = s.get(f"{BASE}/dataservice/v1/config-group").json()
    print(f"{len(groups)} groupe(s) de configuration :")
    for g in groups:
        print(f"  {g['id']}  {g['name']}  ({len(g.get('devices', []))} equipement(s))")
    print("\nLa suite depend de la structure exacte des profils de ton groupe (profil 'service', parcelle 'lan/interface/ethernet').")
    print("Trouve l'identifiant de la parcelle avec : GET /dataservice/v1/feature-profile/sdwan/service/<profileId>")
    print("puis PUT .../lan/interface/ethernet/<parcelId> avec le JSON de la parcelle, champ 'description' modifie,")
    print("et enfin POST /dataservice/v1/config-group/<groupId>/device/deploy pour pousser la configuration.")
    print("Ce script s'arrete ici volontairement : adapte-le a tes identifiants (c'est la tache 11).")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    s = session()
    cmd = sys.argv[1]
    {"devices": lambda: devices(s), "bfd": lambda: bfd(s, sys.argv[2]), "interfaces": lambda: interfaces(s, sys.argv[2]),
     "description": lambda: description(s, sys.argv[2], sys.argv[3], sys.argv[4])}[cmd]()
