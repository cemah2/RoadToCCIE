#!/usr/bin/env python3
"""Parcours Metier M.01 - decouverte du reseau de proche en proche, par CDP.

Usage :
    source ~/venv/bin/activate
    python3 decouverte.py 10.10.99.1 [autres graines...] [--ssh] [--perimetre 10.0.0.0/8] [--sortie inventaire]

Part des adresses donnees (les « graines »), se connecte a chaque equipement, releve son identite,
ses adresses et ses voisins CDP, puis visite les voisins qui annoncent une adresse situee dans le
perimetre autorise. Les equipements hors perimetre (operateurs...) sont notes, jamais visites.

Produit, dans le dossier de sortie :
    inventaire.md : equipements, liens, adresses, avertissements ;
    schema.mmd    : schema Mermaid des liens CDP (a coller dans un fichier Markdown ou sur mermaid.live).

Identifiants : variables RESEAU_UTILISATEUR, RESEAU_MDP, RESEAU_ENABLE, sinon demandes au lancement.
Les equipements sont identifies par leur numero de serie, pas par leur nom : deux equipements
peuvent porter le meme nom.
"""
import argparse
import getpass
import ipaddress
import os
import re
from collections import deque
from pathlib import Path

from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

ABREVIATIONS = [("GigabitEthernet", "Gi"), ("FastEthernet", "Fa"), ("Ethernet", "e"), ("Tunnel", "tu"),
                ("Vlan", "vl"), ("Loopback", "lo"), ("Port-channel", "po")]


def court(nom_if):
    for long_, abrege in ABREVIATIONS:
        if nom_if.startswith(long_):
            return abrege + nom_if[len(long_):]
    return nom_if


def lire_cdp(texte):
    """Analyse « show cdp neighbors detail » (un bloc par voisin, separe par une ligne de tirets)."""
    voisins = []
    for bloc in re.split(r"^-{5,}\s*$", texte, flags=re.M):
        nom = re.search(r"Device ID:\s*(\S+)", bloc)
        if not nom:
            continue
        ip = re.search(r"IP(?:v4)? [Aa]ddress:\s*(\d+\.\d+\.\d+\.\d+)", bloc)
        plateforme = re.search(r"Platform:\s*([^,]+),", bloc)
        ifs = re.search(r"Interface:\s*([^,]+),\s*Port ID \(outgoing port\):\s*(\S+)", bloc)
        voisins.append({"nom": nom.group(1).split(".")[0], "ip": ip.group(1) if ip else None,
                        "plateforme": plateforme.group(1).strip() if plateforme else "?",
                        "if_local": court(ifs.group(1).strip()) if ifs else "?",
                        "if_distante": court(ifs.group(2)) if ifs else "?"})
    return voisins


def lire_adresses(texte):
    """Analyse « show ip interface » filtre : interface, etat, adresse/masque."""
    adresses, courante = [], None
    for ligne in texte.splitlines():
        m = re.match(r"^(\S+) is (up|down|administratively down), line protocol is (\w+)", ligne)
        if m:
            courante = {"if": court(m.group(1)), "etat": f"{m.group(2)}/{m.group(3)}"}
            continue
        m = re.search(r"Internet address is (\d+\.\d+\.\d+\.\d+/\d+)", ligne)
        if m and courante:
            adresses.append({**courante, "adresse": m.group(1)})
    return adresses


def relever(ip, args, identifiants):
    """Se connecte a un equipement et rend son identite, ses adresses et ses voisins."""
    params = {"device_type": "cisco_ios" if args.ssh else "cisco_ios_telnet", "host": ip,
              "username": identifiants[0], "password": identifiants[1], "secret": identifiants[2],
              "fast_cli": False, "conn_timeout": 10}
    with ConnectHandler(**params) as c:
        c.enable()
        nom = c.find_prompt().rstrip("#>")
        version = c.send_command("show version")
        eq = {
            "nom": nom, "ip_visitee": ip,
            "version": (re.search(r"Version ([^\s,]+)", version) or [None, "?"])[1],
            "serie": (re.search(r"Processor board ID (\S+)", version) or [None, f"inconnu-{ip}"])[1],
            "modele": (re.search(r"^[Cc]isco (\S+) \(", version, flags=re.M) or [None, "?"])[1],
            "uptime": (re.search(r"uptime is (.+)", version) or [None, "?"])[1].strip(),
            "adresses": lire_adresses(c.send_command("show ip interface | include line protocol|Internet address")),
            "voisins": lire_cdp(c.send_command("show cdp neighbors detail")),
        }
    return eq


def main():
    ap = argparse.ArgumentParser(description="Decouverte du reseau par CDP")
    ap.add_argument("graines", nargs="+", help="adresses de depart")
    ap.add_argument("--ssh", action="store_true", help="SSH au lieu de Telnet")
    ap.add_argument("--perimetre", default="10.0.0.0/8", help="seules ces adresses sont visitees")
    ap.add_argument("--sortie", default="inventaire")
    args = ap.parse_args()
    perimetre = ipaddress.ip_network(args.perimetre)
    identifiants = (os.environ.get("RESEAU_UTILISATEUR") or input("Utilisateur : "),
                    os.environ.get("RESEAU_MDP") or getpass.getpass("Mot de passe : "),
                    os.environ.get("RESEAU_ENABLE") or getpass.getpass("Mot de passe enable : "))

    a_visiter, deja_vu = deque(args.graines), set()
    equipements = {}            # serie -> equipement
    ip_vers_serie = {}          # toute adresse connue -> serie
    hors_perimetre, echecs, avertissements = {}, {}, []

    while a_visiter:
        ip = a_visiter.popleft()
        if ip in deja_vu or ip in ip_vers_serie:
            continue
        deja_vu.add(ip)
        print(f"-> {ip}")
        try:
            eq = relever(ip, args, identifiants)
        except (NetmikoAuthenticationException, NetmikoTimeoutException, OSError) as e:
            echecs[ip] = type(e).__name__
            print(f"   echec : {type(e).__name__}")
            continue
        if eq["serie"] in equipements:      # meme equipement atteint par une autre adresse
            ip_vers_serie[ip] = eq["serie"]
            continue
        equipements[eq["serie"]] = eq
        for a in eq["adresses"]:
            ip_vers_serie[a["adresse"].split("/")[0]] = eq["serie"]
        print(f"   {eq['nom']} ({eq['modele']}, {eq['version']}), {len(eq['voisins'])} voisin(s) CDP")
        for v in eq["voisins"]:
            if not v["ip"]:
                continue
            if ipaddress.ip_address(v["ip"]) in perimetre:
                a_visiter.append(v["ip"])
            else:
                hors_perimetre[v["ip"]] = v

    # avertissements
    noms = {}
    for eq in equipements.values():
        noms.setdefault(eq["nom"], []).append(eq)
    for nom, liste in noms.items():
        if len(liste) > 1:
            avertissements.append(f"Nom en double : `{nom}` porte par {len(liste)} equipements "
                                  f"({', '.join(e['ip_visitee'] for e in liste)}).")
    for eq in equipements.values():
        if eq["nom"].lower() in ("router", "switch") or not re.fullmatch(r"[A-Z0-9-]+", eq["nom"]):
            avertissements.append(f"Nom hors convention : `{eq['nom']}` ({eq['ip_visitee']}).")

    # liens CDP, sans doublon (chaque lien est vu des deux cotes)
    def cle(eq):
        return eq["serie"]

    liens, deja = [], set()
    for eq in equipements.values():
        for v in eq["voisins"]:
            serie_v = ip_vers_serie.get(v["ip"]) if v["ip"] else None
            autre = serie_v or f"externe:{v['nom']}:{v['ip']}"
            k = frozenset([(cle(eq), v["if_local"]), (autre, v["if_distante"])])
            if k in deja:
                continue
            deja.add(k)
            liens.append((eq, v, serie_v))

    # inventaire.md
    sortie = Path(args.sortie)
    sortie.mkdir(exist_ok=True)
    lignes = ["# Inventaire decouvert", "", f"Graines : {', '.join(args.graines)} · perimetre : {perimetre}", "",
              "## Equipements", "", "| Nom | Adresse visitee | Modele | Version | N° de serie | En service depuis |",
              "|---|---|---|---|---|---|"]
    for eq in sorted(equipements.values(), key=lambda e: e["nom"]):
        lignes.append(f"| {eq['nom']} | {eq['ip_visitee']} | {eq['modele']} | {eq['version']} | {eq['serie']} | {eq['uptime']} |")
    lignes += ["", "## Liens (CDP)", "", "| Equipement | Interface | Voisin | Interface du voisin |", "|---|---|---|---|"]
    for eq, v, serie_v in liens:
        nom_v = equipements[serie_v]["nom"] if serie_v else f"{v['nom']} (non visite)"
        lignes.append(f"| {eq['nom']} | {v['if_local']} | {nom_v} | {v['if_distante']} |")
    lignes += ["", "## Adresses", "", "| Equipement | Interface | Adresse | Etat |", "|---|---|---|---|"]
    for eq in sorted(equipements.values(), key=lambda e: e["nom"]):
        for a in eq["adresses"]:
            lignes.append(f"| {eq['nom']} | {a['if']} | `{a['adresse']}` | {a['etat']} |")
    if hors_perimetre:
        lignes += ["", "## Voisins hors perimetre (non visites)", ""]
        lignes += [f"- {v['nom']} ({ip}, {v['plateforme']})" for ip, v in hors_perimetre.items()]
    if echecs:
        lignes += ["", "## Echecs de connexion", ""] + [f"- {ip} : {err}" for ip, err in echecs.items()]
    if avertissements:
        lignes += ["", "## Avertissements", ""] + [f"- {a}" for a in avertissements]
    lignes += ["", "## Limites", "",
               "- CDP ne voit que les voisins directs qui le parlent : rien a travers un tunnel ou un operateur,",
               "  rien des terminaux (PC, imprimantes). Pour eux : tables ARP et MAC.",
               "- Un equipement inaccessible (identifiants, ACL) arrete l'exploration derriere lui."]
    (sortie / "inventaire.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")

    # schema.mmd
    ids = {s: f"n{i}" for i, s in enumerate(equipements)}
    mmd = ["graph TD"]
    for s, eq in equipements.items():
        mmd.append(f'  {ids[s]}["{eq["nom"]}<br/>{eq["ip_visitee"]}"]')
    externes = {}
    for eq, v, serie_v in liens:
        if serie_v:
            cible = ids[serie_v]
        else:
            if (v["nom"], v["ip"]) not in externes:
                externes[(v["nom"], v["ip"])] = f"x{len(externes)}"
                mmd.append(f'  {externes[(v["nom"], v["ip"])]}(["{v["nom"]}<br/>{v["ip"] or "sans IP"}"])')
            cible = externes[(v["nom"], v["ip"])]
        mmd.append(f'  {ids[eq["serie"]]} ---|"{v["if_local"]} · {v["if_distante"]}"| {cible}')
    (sortie / "schema.mmd").write_text("\n".join(mmd) + "\n", encoding="utf-8")

    print(f"\n{len(equipements)} equipement(s), {len(liens)} lien(s). Resultats dans {sortie}/")
    for a in avertissements:
        print(f"  ! {a}")


if __name__ == "__main__":
    main()
