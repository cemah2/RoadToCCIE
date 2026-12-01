#!/usr/bin/env python3
"""Injecte une panne au hasard dans un lab sain, sans dire laquelle : pour rejouer les sessions de dépannage.

Usage :
    python3 tools/panne.py tome-2-ccnp/2.05-ospf-multizone                 # choisit une panne, l'applique, écrit le secret
    python3 tools/panne.py tome-2-ccnp/2.05-ospf-multizone --nombre 3      # trois pannes à la fois
    python3 tools/panne.py tome-2-ccnp/2.05-ospf-multizone --lister        # pannes possibles sur ce lab (sans les appliquer)
    python3 tools/panne.py tome-2-ccnp/2.05-ospf-multizone --type mtu,acl  # seulement ces types (pour rejouer une panne sur papier)
    python3 tools/panne.py --reveler                                       # affiche la ou les pannes de la dernière injection

Fonctionnement : les pannes sont construites à partir de configs/solution/ (le réseau sain), par des
transformations génériques (voir PANNES) : mauvaise zone OSPF, masque faux, interface passive de trop,
mot de passe changé, trunk sans le bon VLAN, ACL qui bloque un voisin… Seules celles qui s'appliquent au
lab sont tirées au sort. Les configurations modifiées sont écrites dans configs/panne/<equipement>.cfg : charge-les
dans EVE (ou colle-les), dépanne, puis compare avec --reveler.

Identifiants : jamais demandés ; l'outil ne touche pas aux équipements, seulement aux fichiers.
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRET = ROOT / ".panne-en-cours.json"


# Chaque panne : (nom, description pour la révélation, fonction(texte) -> (texte modifié, détail) ou None si inapplicable)
def _sub_once(text, pattern, repl, flags=re.M):
    m = re.search(pattern, text, flags)
    if not m:
        return None
    new = re.sub(pattern, repl, text, count=1, flags=flags)
    return new, m.group(0).strip()


def p_zone_ospf(t):
    return _sub_once(t, r"^( ip ospf \d+ area )(\d+)$", lambda m: m.group(1) + str(int(m.group(2)) + 1))


def p_network_ospf(t):
    return _sub_once(t, r"^( network \S+ )0\.0\.0\.([1-9]\d*)( area \d+)$", lambda m: m.group(1) + "0.0.0.0" + m.group(3))


def p_passive(t):
    m = re.search(r"^router ospf \d+\n(?: .*\n)*", t, re.M)
    i = re.search(r"^interface (Ethernet\S+)\n(?: .*\n)*? ip address ", t, re.M)
    if not m or not i or "passive-interface default" in m.group(0):
        return None
    block = m.group(0)
    new = block + f" passive-interface {i.group(1)}\n"
    return t.replace(block, new, 1), f"passive-interface {i.group(1)} ajoutée sous router ospf"


def p_masque(t):
    return _sub_once(t, r"^( ip address \d+\.\d+\.\d+\.\d+ 255\.255\.255\.)252$", r"\g<1>248")


def p_mtu(t):
    m = re.search(r"^interface (Ethernet\S+)\n((?: .*\n)*?) ip address ", t, re.M)
    if not m:
        return None
    hdr = f"interface {m.group(1)}\n"
    return t.replace(hdr, hdr + " ip mtu 1400\n", 1), f"ip mtu 1400 sur {m.group(1)}"


def p_shutdown(t):
    m = re.search(r"^interface (Ethernet\d/[1-3])\n((?: .*\n)*?) no shutdown\n", t, re.M)
    if not m:
        return None
    return t.replace(m.group(0), m.group(0).replace(" no shutdown\n", " shutdown\n"), 1), f"shutdown de {m.group(1)}"


def p_hello(t):
    m = re.search(r"^interface (Ethernet\S+)\n(?: .*\n)*? ip ospf \d+ area", t, re.M)
    if not m:
        return None
    hdr = f"interface {m.group(1)}\n"
    return t.replace(hdr, hdr + " ip ospf hello-interval 15\n", 1), f"ip ospf hello-interval 15 sur {m.group(1)}"


def p_eigrp_as(t):
    return _sub_once(t, r"^router eigrp (\d+)$", lambda m: f"router eigrp {int(m.group(1)) + 1}")


def p_bgp_voisin(t):
    return _sub_once(t, r"^( neighbor \d+\.\d+\.\d+\.\d+ remote-as )(\d+)$", lambda m: m.group(1) + str(int(m.group(2)) + 1))


def p_bgp_update_source(t):
    return _sub_once(t, r"^ neighbor \S+ update-source Loopback0\n", "")


def p_secret(t):
    return _sub_once(t, r"^( (?:key-string|authentication pre-share|neighbor \S+ password) )(\S+)$", lambda m: m.group(1) + m.group(2) + "x")


def p_trunk_vlan(t):
    return _sub_once(t, r"^( switchport trunk allowed vlan )(\d+),(\d+)", r"\g<1>\2")


def p_access_vlan(t):
    return _sub_once(t, r"^( switchport access vlan )(\d+)$", lambda m: m.group(1) + str(int(m.group(2)) + 1))


def p_natif(t):
    return _sub_once(t, r"^( switchport trunk native vlan )(\d+)$", lambda m: m.group(1) + str(int(m.group(2)) + 1))


def p_acl_voisin(t):
    m = re.search(r"^interface (Ethernet\S+)\n(?: .*\n)*? ip address (\d+\.\d+\.\d+\.\d+) ", t, re.M)
    if not m or "ACL-PANNE" in t:
        return None
    hdr = f"interface {m.group(1)}\n"
    acl = "ip access-list extended ACL-PANNE\n deny ospf any any\n deny eigrp any any\n deny tcp any any eq bgp\n deny tcp any eq bgp any\n permit ip any any\n!\n"
    new = t.replace(hdr, hdr + " ip access-group ACL-PANNE in\n", 1)
    new = new.replace("!\nline con 0", "!\n" + acl + "line con 0", 1)
    return new, f"ACL-PANNE (bloque OSPF, EIGRP, BGP) en entrée de {m.group(1)}"


def p_dhcp_exclu(t):
    return _sub_once(t, r"^ip dhcp excluded-address (\d+\.\d+\.\d+\.)(\d+) \1(\d+)$", lambda m: f"ip dhcp excluded-address {m.group(1)}{m.group(2)} {m.group(1)}254")


def p_hsrp_prio(t):
    return _sub_once(t, r"^( standby \d+ priority )(\d+)$", lambda m: m.group(1) + ("90" if int(m.group(2)) > 100 else "110"))


def p_nat_inside(t):
    return _sub_once(t, r"^ ip nat inside\n", "")


def p_route_statique(t):
    return _sub_once(t, r"^(ip route \S+ \S+ )(\d+\.\d+\.\d+\.)(\d+)", lambda m: m.group(1) + m.group(2) + str((int(m.group(3)) % 254) + 1))


def p_tunnel_dest(t):
    return _sub_once(t, r"^( tunnel destination \d+\.\d+\.\d+\.)(\d+)$", lambda m: m.group(1) + str((int(m.group(2)) % 254) + 1))


def p_nhrp_key(t):
    return _sub_once(t, r"^( ip nhrp network-id )(\d+)$", lambda m: m.group(1) + str(int(m.group(2)) + 1))


def p_redistribute(t):
    return _sub_once(t, r"^ redistribute (ospf|eigrp|bgp|connected|static)[^\n]*\n", "")


def p_stp_prio(t):
    return _sub_once(t, r"^spanning-tree (vlan \S+|mst \d+) priority \d+$", lambda m: f"spanning-tree {m.group(1)} priority 61440")


PANNES = [
    ("ospf-zone", "Mauvaise zone OSPF sur une interface", p_zone_ospf),
    ("ospf-network", "Masque générique faux dans une commande network OSPF", p_network_ospf),
    ("ospf-passive", "Interface déclarée passive à tort", p_passive),
    ("ospf-hello", "Minuteur hello OSPF modifié d'un côté", p_hello),
    ("masque", "Masque de sous-réseau faux sur un lien point à point", p_masque),
    ("mtu", "MTU IP modifiée d'un côté d'un lien", p_mtu),
    ("shutdown", "Interface éteinte", p_shutdown),
    ("eigrp-as", "Numéro d'AS EIGRP modifié", p_eigrp_as),
    ("bgp-as", "remote-as faux sur un voisin BGP", p_bgp_voisin),
    ("bgp-source", "update-source Loopback0 retiré d'un voisin iBGP", p_bgp_update_source),
    ("secret", "Clé ou mot de passe d'authentification modifié d'un côté", p_secret),
    ("trunk-vlan", "Un VLAN retiré de la liste autorisée d'un trunk", p_trunk_vlan),
    ("access-vlan", "Port d'accès dans le mauvais VLAN", p_access_vlan),
    ("natif", "VLAN natif incohérent sur un trunk", p_natif),
    ("acl", "ACL qui bloque les protocoles de routage sur une interface", p_acl_voisin),
    ("dhcp", "Pool DHCP entièrement exclu", p_dhcp_exclu),
    ("hsrp", "Priorité HSRP inversée", p_hsrp_prio),
    ("nat", "ip nat inside retiré d'une interface", p_nat_inside),
    ("statique", "Prochain saut faux sur une route statique", p_route_statique),
    ("tunnel", "Destination de tunnel fausse", p_tunnel_dest),
    ("nhrp", "network-id NHRP incohérent", p_nhrp_key),
    ("redistribution", "Redistribution retirée", p_redistribute),
    ("stp", "Priorité du pont racine remise au maximum", p_stp_prio),
]


def candidats(lab_dir: Path):
    sol = lab_dir / "configs" / "solution"
    out = []
    for cfg in sorted(sol.glob("*.cfg")):
        t = cfg.read_text(encoding="utf-8")
        if re.search(r"^!.*(hors perimetre|operateur|ne pas modifier|hote|inchange)", t, re.M | re.I):
            continue
        for nom, desc, fn in PANNES:
            r = fn(t)
            if r:
                out.append((cfg.name, nom, desc, fn))
    return out


def main():
    ap = argparse.ArgumentParser(description="Injection de pannes dans un lab")
    ap.add_argument("lab", nargs="?", type=Path)
    ap.add_argument("--nombre", type=int, default=1)
    ap.add_argument("--lister", action="store_true")
    ap.add_argument("--reveler", action="store_true")
    ap.add_argument("--graine", type=int, help="graine aléatoire, pour rejouer la même session")
    ap.add_argument("--type", help="ne tirer que parmi ces types (noms de --lister, séparés par des virgules), ex. --type ospf-zone,mtu")
    a = ap.parse_args()
    if a.reveler:
        if not SECRET.exists():
            sys.exit("Aucune panne en cours.")
        s = json.loads(SECRET.read_text())
        print(f"Lab : {s['lab']}")
        for p in s["pannes"]:
            print(f"  - {p['equipement']} : {p['description']} ({p['detail']})")
        return
    if not a.lab or not (a.lab / "configs" / "solution").exists():
        sys.exit("Indique un dossier de lab qui a un dossier configs/solution/.")
    cands = candidats(a.lab)
    if a.type:
        voulus = {x.strip() for x in a.type.split(",") if x.strip()}
        inconnus = voulus - {n for n, _, _ in PANNES}
        if inconnus:
            sys.exit(f"Type(s) inconnu(s) : {', '.join(sorted(inconnus))}. Types possibles : {', '.join(n for n, _, _ in PANNES)}")
        cands = [c for c in cands if c[1] in voulus]
    if a.lister:
        for eq, nom, desc, _ in cands:
            print(f"  {eq:16} {nom:16} {desc}")
        print(f"{len(cands)} panne(s) possible(s)")
        return
    if not cands:
        sys.exit("Aucune panne applicable à ce lab.")
    rnd = random.Random(a.graine)
    choix, deja = [], set()
    for eq, nom, desc, fn in rnd.sample(cands, len(cands)):
        if eq in deja:  # une panne par équipement
            continue
        choix.append((eq, nom, desc, fn))
        deja.add(eq)
        if len(choix) == a.nombre:
            break
    dest = a.lab / "configs" / "panne"
    dest.mkdir(exist_ok=True)
    for f in dest.glob("*.cfg"):
        f.unlink()
    secret = {"lab": str(a.lab), "pannes": []}
    for cfg in sorted((a.lab / "configs" / "solution").glob("*.cfg")):
        t = cfg.read_text(encoding="utf-8")
        for eq, nom, desc, fn in choix:
            if eq == cfg.name:
                t, detail = fn(t)
                secret["pannes"].append({"equipement": eq[:-4], "nom": nom, "description": desc, "detail": detail})
        t = re.sub(r"^! ?Lab [^\n]*\n", "", t, count=1)
        (dest / cfg.name).write_text(f"!Lab {a.lab.name} - {cfg.stem}, etat avec panne(s) injectee(s)\n" + t, encoding="utf-8")
    SECRET.write_text(json.dumps(secret, ensure_ascii=False, indent=1))
    print(f"{len(choix)} panne(s) injectée(s) dans {dest}/ ({len(cands)} possibles). Charge ces configurations, dépanne,")
    print("puis : python3 tools/panne.py --reveler")


if __name__ == "__main__":
    main()
