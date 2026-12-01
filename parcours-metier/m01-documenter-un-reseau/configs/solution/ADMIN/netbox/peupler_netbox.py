#!/usr/bin/env python3
"""Parcours Metier M.01 - charge donnees/durand.yaml dans NetBox, de facon idempotente.

Reprise du script du lab 3.21, avec deux ajouts : plages d'adresses (DHCP) et adresses
non rattachees a une interface (terminaux a adresse fixe), et VLAN natif facultatif.

Usage :
    export NETBOX_URL=http://127.0.0.1:8000
    export NETBOX_TOKEN=<jeton cree dans NetBox>
    python3 peupler_netbox.py [--fichier donnees/durand.yaml]

Chaque objet est cherche, puis cree, ou mis a jour seulement s'il differe :
une seconde execution doit afficher 0 creation et 0 modification.
Ecrit pour NetBox 4.2 et suivantes (prefixes rattaches a un site par "scope").
"""
import argparse
import os
import sys
from collections import Counter

import pynetbox
import yaml

bilan = Counter()


def valeur(champ):
    """Ramene un champ renvoye par pynetbox a une valeur comparable."""
    if hasattr(champ, "id"):           # relation vers un autre objet
        return champ.id
    if hasattr(champ, "value"):        # champ a choix (status, mode...)
        return champ.value
    if isinstance(champ, list):        # relations multiples (tagged_vlans)
        return sorted(valeur(x) for x in champ)
    return champ


def synchroniser(endpoint, filtre: dict, champs: dict, libelle: str, creation: dict | None = None):
    """filtre : recherche de l'objet ; champs : etat voulu ; creation : champs a fournir seulement a la creation."""
    objet = endpoint.get(**filtre)
    if objet is None:
        objet = endpoint.create({**(creation or {}), **champs})
        bilan["cree"] += 1
        print(f"  + {libelle}")
        return objet
    diff = {k: v for k, v in champs.items()
            if valeur(getattr(objet, k, None)) != (sorted(v) if isinstance(v, list) else v)}
    if diff:
        objet.update(diff)
        bilan["modifie"] += 1
        print(f"  ~ {libelle} : {', '.join(diff)}")
    else:
        bilan["inchange"] += 1
    return objet


def main():
    parser = argparse.ArgumentParser(description="Charge le reseau du cabinet Durand dans NetBox")
    parser.add_argument("--fichier", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees", "durand.yaml"))
    args = parser.parse_args()
    jeton = os.environ.get("NETBOX_TOKEN")
    if not jeton:
        sys.exit("NETBOX_TOKEN n'est pas defini.")
    nb = pynetbox.api(os.environ.get("NETBOX_URL", "http://127.0.0.1:8000"), token=jeton)
    d = yaml.safe_load(open(args.fichier, encoding="utf-8"))

    print("== Organisation")
    sites = {s["slug"]: synchroniser(nb.dcim.sites, {"slug": s["slug"]},
                                     {"name": s["name"], "status": "active", "description": s.get("description", "")},
                                     f"site {s['name']}", {"slug": s["slug"]}) for s in d["sites"]}
    fab = {f["slug"]: synchroniser(nb.dcim.manufacturers, {"slug": f["slug"]}, {"name": f["name"]},
                                   f"fabricant {f['name']}", {"slug": f["slug"]}) for f in d["fabricants"]}
    plat = {p["slug"]: synchroniser(nb.dcim.platforms, {"slug": p["slug"]},
                                    {"name": p["name"], "manufacturer": fab[p["fabricant"]].id},
                                    f"plateforme {p['name']}", {"slug": p["slug"]}) for p in d["plateformes"]}
    roles = {r["slug"]: synchroniser(nb.dcim.device_roles, {"slug": r["slug"]}, {"name": r["name"], "color": r["color"]},
                                     f"role {r['name']}", {"slug": r["slug"]}) for r in d["roles"]}

    print("== Types et gabarits d'interfaces")
    types = {}
    for t in d["types"]:
        dt = synchroniser(nb.dcim.device_types, {"slug": t["slug"]},
                          {"model": t["model"], "manufacturer": fab[t["fabricant"]].id},
                          f"type {t['model']}", {"slug": t["slug"]})
        types[t["slug"]] = dt
        for nom in t["interfaces"]:
            synchroniser(nb.dcim.interface_templates, {"device_type_id": dt.id, "name": nom}, {"type": "1000base-t"},
                         f"gabarit {t['model']} {nom}", {"device_type": dt.id, "name": nom})
    # A la creation d'un equipement, NetBox instancie ses interfaces a partir des gabarits du type.

    print("== Equipements")
    equip = {}
    for e in d["equipements"]:
        equip[e["name"]] = synchroniser(
            nb.dcim.devices, {"name": e["name"]},
            {"device_type": types[e["type"]].id, "role": roles[e["role"]].id, "site": sites[e["site"]].id,
             "platform": plat[e["plateforme"]].id, "status": "active"},
            f"equipement {e['name']}", {"name": e["name"]})

    print("== VLAN et prefixes")
    vlans = {}
    for v in d["vlans"]:
        s = sites[v["site"]].id
        vlans[(v["site"], v["vid"])] = synchroniser(nb.ipam.vlans, {"site_id": s, "vid": v["vid"]},
                                                    {"name": v["name"], "status": "active"},
                                                    f"VLAN {v['vid']} {v['name']}", {"site": s, "vid": v["vid"]})
    for p in d["prefixes"]:
        champs = {"description": p.get("description", ""), "status": "active"}
        if "site" in p:
            champs.update(scope_type="dcim.site", scope_id=sites[p["site"]].id)
        if "vlan" in p:
            champs["vlan"] = vlans[(p["site"], p["vlan"])].id
        synchroniser(nb.ipam.prefixes, {"prefix": p["prefix"]}, champs, f"prefixe {p['prefix']}", {"prefix": p["prefix"]})

    print("== Plages et adresses fixes")
    for r in d.get("plages", []):
        synchroniser(nb.ipam.ip_ranges, {"start_address": r["debut"], "end_address": r["fin"]},
                     {"description": r.get("description", ""), "status": "active"},
                     f"plage {r['debut']} - {r['fin']}", {"start_address": r["debut"], "end_address": r["fin"]})
    for a in d.get("adresses", []):
        synchroniser(nb.ipam.ip_addresses, {"address": a["adresse"]},
                     {"description": a.get("description", ""), "status": a.get("statut", "active"),
                      "dns_name": a.get("nom_dns", "")}, f"adresse {a['adresse']}", {"address": a["adresse"]})

    print("== Interfaces et adresses")
    for nom_eq, ifs in d["interfaces"].items():
        eq = equip[nom_eq]
        site = next(slug for slug, o in sites.items() if o.id == eq.site.id)
        principale = None
        for nom_if, i in ifs.items():
            champs = {"description": i.get("description", "")}
            if "parent" in i:
                champs["parent"] = nb.dcim.interfaces.get(device_id=eq.id, name=i["parent"]).id
            if "mode" in i:
                champs["mode"] = i["mode"]
                if "untagged_vlan" in i:
                    champs["untagged_vlan"] = vlans[(site, i["untagged_vlan"])].id
                champs["tagged_vlans"] = [vlans[(site, x)].id for x in i.get("tagged_vlans", [])]
            intf = synchroniser(nb.dcim.interfaces, {"device_id": eq.id, "name": nom_if}, champs, f"{nom_eq} {nom_if}",
                                {"device": eq.id, "name": nom_if, "type": i.get("type", "1000base-t")})
            if "ip" in i:
                ip = synchroniser(nb.ipam.ip_addresses, {"address": i["ip"]},
                                  {"assigned_object_type": "dcim.interface", "assigned_object_id": intf.id,
                                   "status": "active"}, f"adresse {i['ip']}", {"address": i["ip"]})
                if i.get("primaire"):
                    principale = ip
        if principale:
            synchroniser(nb.dcim.devices, {"name": nom_eq}, {"primary_ip4": principale.id}, f"{nom_eq} adresse principale")

    print("== Cables")
    for a, ia, b, ib in d["cables"]:
        ifa, ifb = nb.dcim.interfaces.get(device=a, name=ia), nb.dcim.interfaces.get(device=b, name=ib)
        if ifa.cable or ifb.cable:
            bilan["inchange"] += 1
            continue
        nb.dcim.cables.create(a_terminations=[{"object_type": "dcim.interface", "object_id": ifa.id}],
                              b_terminations=[{"object_type": "dcim.interface", "object_id": ifb.id}], status="connected")
        bilan["cree"] += 1
        print(f"  + cable {a} {ia} - {b} {ib}")

    print("== Contexte de configuration")
    c = d["contexte_standard"]
    synchroniser(nb.extras.config_contexts, {"name": c["name"]}, {"data": c["data"], "weight": 1000},
                 f"contexte {c['name']}", {"name": c["name"]})

    print(f"\nBilan : {bilan['cree']} cree(s), {bilan['modifie']} modifie(s), {bilan['inchange']} inchange(s)")


if __name__ == "__main__":
    main()
