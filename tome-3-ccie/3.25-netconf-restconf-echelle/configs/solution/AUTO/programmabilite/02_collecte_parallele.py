#!/usr/bin/env python3
"""Lab 3.25 - etat des interfaces de tout le parc : sequentiel contre parallele, NETCONF et RESTCONF."""
import requests
import urllib3

from outils import MOT_DE_PASSE, UTILISATEUR, Chrono, en_parallele, inventaire, netconf

urllib3.disable_warnings()
FILTRE = """<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
  <interface><name/><oper-status/><statistics><in-octets/><out-octets/></statistics></interface>
</interfaces>"""


def par_netconf(nom, d):
    with netconf(d["hote"]) as m:
        reponse = m.get(filter=("subtree", FILTRE)).data_ele
    ns = {"if": "urn:ietf:params:xml:ns:yang:ietf-interfaces"}
    return {i.findtext("if:name", namespaces=ns): i.findtext("if:oper-status", namespaces=ns)
            for i in reponse.iterfind(".//if:interface", ns)}


def par_restconf(nom, d):
    url = f"https://{d['hote']}/restconf/data/ietf-interfaces:interfaces-state/interface"
    r = requests.get(url, auth=(UTILISATEUR, MOT_DE_PASSE), verify=False, timeout=30,
                     headers={"Accept": "application/yang-data+json"})
    r.raise_for_status()
    return {i["name"]: i.get("oper-status") for i in r.json()["ietf-interfaces:interface"]}


parc = inventaire()
for libelle, fonction in (("NETCONF", par_netconf), ("RESTCONF", par_restconf)):
    with Chrono() as seq:
        for nom, d in parc.items():
            fonction(nom, d)
    with Chrono() as par:
        resultats = en_parallele(fonction, parc)
    print(f"\n== {libelle} : sequentiel {seq.duree:.1f} s, parallele {par.duree:.1f} s")
    for nom, res in sorted(resultats.items()):
        print(f"  {nom} : {res if isinstance(res, Exception) else ', '.join(f'{k}={v}' for k, v in sorted(res.items()))}")
