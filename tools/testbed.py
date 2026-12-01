#!/usr/bin/env python3
"""Génère, pour un lab, l'inventaire de verif_lab.py et/ou un testbed pyATS, à partir de lab.yaml.

Usage :
    python3 tools/testbed.py tome-2-ccnp/2.05-ospf-multizone --eve 192.168.56.10
    python3 tools/testbed.py tome-2-ccnp/2.05-ospf-multizone --eve 192.168.56.10 --pod 1 --format testbed
    python3 tools/testbed.py tome-2-ccnp/2.05-ospf-multizone --mgmt                 # par les adresses de management du lab (SSH)

Deux sorties, écrites dans le dossier du lab (non versionnées, voir .gitignore) :
    inventaire.yaml   pour tools/verif_lab.py --inventaire
    testbed.yaml      pour pyATS / Genie : pyats learn ospf --testbed-file testbed.yaml ; genie diff avant/ apres/

Accès aux équipements :
    --eve HOTE [--pod N]   consoles Telnet d'EVE-NG : port = 32768 + 128 × pod + id du nœud (les ids sont ceux du .unl généré
                           par labgen, donc stables : 1, 2, 3… dans l'ordre de lab.yaml). Pod 0 par défaut (premier utilisateur).
    --mgmt                 SSH vers la première adresse IPv4 d'une interface de management du lab (loopback0 ou interface
                           reliée à ADMIN/Cloud0), quand le lab en a une et que ton poste la joint.

Identifiants : jamais écrits dans les fichiers. Le testbed utilise %ENV{LAB_USER}, %ENV{LAB_MDP}, %ENV{LAB_ENABLE} ;
l'inventaire nomme les variables d'environnement. Exporte-les avant de lancer pyATS ou verif_lab.py.
Les nœuds sans CLI IOS (VPCS, Linux, Windows, contrôleurs web) sont listés en commentaire.
"""
import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# type de nœud EVE (catalogue) -> (device_type Netmiko, os pyATS) ; None = pas de CLI IOS
OS_MAP = {
    "iol-l3": ("cisco_ios_telnet", "ios"), "iol-l2": ("cisco_ios_telnet", "ios"), "iol-isp": ("cisco_ios_telnet", "ios"),
    "csr": ("cisco_xe", "iosxe"), "c8000v": ("cisco_xe", "iosxe"), "cat9kv": ("cisco_xe", "iosxe"), "c9800": ("cisco_xe", "iosxe"),
    "xrv": ("cisco_xr", "iosxr"), "xrv9k": ("cisco_xr", "iosxr"), "nxos": ("cisco_nxos", "nxos"), "n9kv": ("cisco_nxos", "nxos"),
    "asav": ("cisco_asa", "asa"),
}


def charger(lab_dir: Path):
    y = yaml.safe_load((lab_dir / "lab.yaml").read_text(encoding="utf-8"))
    cat = yaml.safe_load((ROOT / "tools" / "eve-images.yaml").read_text(encoding="utf-8"))
    kinds = cat.get("kinds", cat)
    return y, kinds


def os_de(kind_name: str, kind: dict):
    if kind_name in OS_MAP:
        return OS_MAP[kind_name]
    t = kind.get("template", "")
    for k, v in (("iol", ("cisco_ios_telnet", "ios")), ("csr", ("cisco_xe", "iosxe")), ("c8000", ("cisco_xe", "iosxe")),
                 ("cat9", ("cisco_xe", "iosxe")), ("xrv", ("cisco_xr", "iosxr")), ("nxos", ("cisco_nxos", "nxos")),
                 ("n9k", ("cisco_nxos", "nxos")), ("asa", ("cisco_asa", "asa"))):
        if k in kind_name or k in t:
            return v
    return None


def adresse_mgmt(node: dict, links: list, name: str):
    """Première adresse IPv4 plausible de management : loopback0, puis lien vers ADMIN/Cloud0/net:mgmt."""
    for a in node.get("addresses", []) or []:
        if str(a.get("if", "")).lower() in ("lo0", "loopback0") and a.get("ipv4"):
            return a["ipv4"].split("/")[0]
    for l in links:
        ends = [str(l.get("a", "")), str(l.get("b", ""))]
        if any(e.split(":")[0] == name for e in ends) and any(re.search(r"ADMIN|mgmt|Cloud0|management", e, re.I) for e in ends):
            me = 0 if ends[0].split(":")[0] == name else 1
            ip = l.get("a_ip" if me == 0 else "b_ip")
            sub = l.get("subnet")
            if ip and sub:
                base = sub.split("/")[0].rsplit(".", 1)[0]
                return base + ip if str(ip).startswith(".") else str(ip).split("/")[0]
    return None


def main():
    ap = argparse.ArgumentParser(description="Inventaire verif_lab / testbed pyATS d'un lab")
    ap.add_argument("lab", type=Path)
    ap.add_argument("--eve", help="adresse de l'hôte EVE-NG (consoles Telnet)")
    ap.add_argument("--pod", type=int, default=0, help="pod EVE de l'utilisateur (0 par défaut)")
    ap.add_argument("--mgmt", action="store_true", help="SSH vers les adresses de management du lab")
    ap.add_argument("--format", choices=["inventaire", "testbed", "les-deux"], default="les-deux")
    ap.add_argument("--sortie", type=Path, help="dossier de sortie (par défaut : le dossier du lab)")
    a = ap.parse_args()
    if not (a.lab / "lab.yaml").exists():
        sys.exit(f"{a.lab}/lab.yaml introuvable")
    if not a.eve and not a.mgmt:
        sys.exit("Indique --eve HOTE (consoles Telnet) ou --mgmt (SSH sur les adresses de management).")
    y, kinds = charger(a.lab)
    nodes = y.get("nodes") or {}
    links = y.get("links") or []
    out_dir = a.sortie or a.lab
    equipements, ignores = {}, []
    for i, (name, n) in enumerate(nodes.items(), 1):
        kind_name = n.get("kind", "")
        kind = kinds.get(kind_name, {})
        osm = os_de(kind_name, kind)
        if not osm or n.get("no_config"):
            ignores.append((name, kind_name))
            continue
        netmiko, pyats_os = osm
        if a.eve:
            equipements[name] = {"hote": a.eve, "port": 32768 + 128 * a.pod + i, "type": netmiko if netmiko.endswith("telnet") else netmiko + "_telnet",
                                 "os": pyats_os, "protocol": "telnet"}
        else:
            ip = adresse_mgmt(n, links, name)
            if not ip:
                ignores.append((name, kind_name + " (pas d'adresse de management trouvée)"))
                continue
            equipements[name] = {"hote": ip, "port": 22, "type": netmiko.replace("_telnet", ""), "os": pyats_os, "protocol": "ssh"}
    if not equipements:
        sys.exit("Aucun équipement avec une CLI exploitable dans ce lab.")
    if a.format in ("inventaire", "les-deux"):
        inv = {"acces": {"type": "cisco_ios_telnet" if a.eve else "cisco_ios", "mot_de_passe_env": "LAB_MDP", "enable_env": "LAB_ENABLE"},
               "equipements": {k: {"hote": v["hote"], "port": v["port"], "type": v["type"]} for k, v in equipements.items()}}
        if a.mgmt:
            inv["acces"]["utilisateur"] = "admin"
        p = out_dir / "inventaire.yaml"
        p.write_text("# Généré par tools/testbed.py ; mots de passe via LAB_MDP / LAB_ENABLE (jamais ici)\n"
                     + yaml.safe_dump(inv, allow_unicode=True, sort_keys=False), encoding="utf-8")
        print(f"[testbed] {p} ({len(equipements)} équipements)")
    if a.format in ("testbed", "les-deux"):
        tb = {"testbed": {"name": f"roadtoccie-{y['id']}", "credentials": {"default": {"username": "%ENV{LAB_USER}", "password": "%ENV{LAB_MDP}"},
                                                                          "enable": {"password": "%ENV{LAB_ENABLE}"}}},
              "devices": {}}
        for k, v in equipements.items():
            conn = {"protocol": v["protocol"], "ip": v["hote"], "port": v["port"]}
            tb["devices"][k] = {"os": v["os"], "type": "router" if v["os"] != "nxos" else "switch",
                                "connections": {"cli": conn}}
        p = out_dir / "testbed.yaml"
        txt = "# Généré par tools/testbed.py ; identifiants via LAB_USER / LAB_MDP / LAB_ENABLE\n"
        if ignores:
            txt += "# Sans CLI IOS (non inclus) : " + ", ".join(f"{n} ({k})" for n, k in ignores) + "\n"
        txt += yaml.safe_dump(tb, allow_unicode=True, sort_keys=False)
        p.write_text(txt, encoding="utf-8")
        print(f"[testbed] {p} ({len(equipements)} équipements)")
    if ignores:
        print("[testbed] ignorés (pas de CLI IOS) : " + ", ".join(n for n, _ in ignores))
    print("[testbed] Exemple : export LAB_USER=admin LAB_MDP=… LAB_ENABLE=… ; pyats learn ospf --testbed-file "
          f"{out_dir / 'testbed.yaml'} --output avant/ ; … ; genie diff avant/ apres/")


if __name__ == "__main__":
    main()
