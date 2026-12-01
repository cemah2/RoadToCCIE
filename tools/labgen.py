#!/usr/bin/env python3
"""
labgen.py - générateur des labs RoadToCCIE

À partir du fichier lab.yaml d'un lab, produit :
  * topology.svg          le schéma du lab
  * eve/<Lab>.unl + .zip  le lab EVE-NG prêt à importer (configs initiales intégrées)
  * configs/initial/*.cfg une configuration de base pour chaque équipement qui n'en a pas
  * les blocs générés du README (plan d'adressage, ressources)

Il produit aussi le catalogue des labs dans les README (labgen.py catalog).
Un lab marqué « paper: true » est une étude sur papier : seul le schéma est produit.

Usage :
  python3 tools/labgen.py build tome-1-ccna/1.01-vlans-trunks
  python3 tools/labgen.py build --all
  python3 tools/labgen.py catalog

Dépendance : PyYAML (pip install pyyaml)
"""
from __future__ import annotations

import argparse
import base64
import html
import ipaddress
import math
import re
import sys
import uuid
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG_FILE = ROOT / "tools" / "eve-images.yaml"
UUID_NS = uuid.UUID("5f6b1c2e-6c1a-4f0e-9a51-0c5e2b7d3a10")

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

LINK_STYLES = {
    # nom : (couleur, épaisseur, pointillés, libellé légende)
    "access":   ("#78909c", 2.0, None, "Lien d'accès"),
    "trunk":    ("#3949ab", 3.2, None, "Trunk 802.1Q"),
    "routed":   ("#37474f", 2.4, None, "Lien routé (L3)"),
    "wan":      ("#ef6c00", 2.4, "8 5", "Lien WAN / opérateur"),
    "oob":      ("#8e24aa", 1.6, "4 4", "Management hors bande (OOB)"),
    "disabled": ("#bdbdbd", 2.0, "2 4", "Lien désactivé (shutdown)"),
    "tunnel":   ("#00897b", 2.0, "3 4", "Tunnel (logique, non câblé dans EVE)"),
}

GROUP_COLORS = {
    "teal":   ("#e0f2f1", "#26a69a"),
    "blue":   ("#e3f2fd", "#42a5f5"),
    "purple": ("#f3e5f5", "#ab47bc"),
    "orange": ("#fff3e0", "#ffa726"),
    "green":  ("#e8f5e9", "#66bb6a"),
    "red":    ("#ffebee", "#ef5350"),
    "gray":   ("#f5f5f5", "#9e9e9e"),
}


# --------------------------------------------------------------------------- utils

def die(msg: str) -> None:
    print(f"[labgen] ERREUR : {msg}", file=sys.stderr)
    sys.exit(1)


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def load_catalog() -> dict:
    with CATALOG_FILE.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def iface_index(kind: dict, name: str) -> int:
    """Identifiant EVE d'une interface à partir de son nom court."""
    scheme = kind["iface"]
    if scheme == "iol":
        m = re.fullmatch(r"e(\d+)/(\d+)", name)
        if not m:
            die(f"interface IOL invalide '{name}' (attendu e<x>/<y>)")
        x, y = int(m.group(1)), int(m.group(2))
        if y > 3:
            die(f"interface IOL '{name}' : 4 ports par groupe (y = 0..3)")
        return x + y * 16
    if name in scheme.get("aliases", {}):
        return int(scheme["aliases"][name])
    fmt, first = scheme["format"], scheme.get("first", 0)
    pattern = "^" + re.escape(fmt).replace(r"\{n\}", r"(\d+)") + "$"
    m = re.match(pattern, name)
    if not m:
        die(f"interface '{name}' ne correspond pas au format '{fmt}'")
    return int(m.group(1)) - first


def iface_long(kind_name: str, short: str) -> str:
    """Nom complet affiché dans le plan d'adressage."""
    if kind_name.startswith("iol"):
        rules = [(r"^e(\d+/\d+)(\.\d+)?$", r"Ethernet\1\2"), (r"^lo(\d+)$", r"Loopback\1"),
                 (r"^vl(\d+)$", r"Vlan\1"), (r"^po(\d+)$", r"Port-channel\1"),
                 (r"^tu(\d+)$", r"Tunnel\1")]
        for pat, rep in rules:
            if re.match(pat, short, re.I):
                return re.sub(pat, rep, short, flags=re.I)
    if kind_name == "nxos":
        for pat, rep in ((r"^Eth(\d+/\d+)(\.\d+)?$", r"Ethernet\1\2"), (r"^lo(\d+)$", r"loopback\1"),
                         (r"^vl(\d+)$", r"Vlan\1"), (r"^po(\d+)$", r"port-channel\1"), (r"^nve(\d+)$", r"nve\1")):
            if re.match(pat, short):
                return re.sub(pat, rep, short)
        return short
    for pat, rep in ((r"^Gi(\d+(?:/\d+)*)(\.\d+)?$", r"GigabitEthernet\1\2"), (r"^lo(\d+)$", r"Loopback\1"),
                     (r"^tu(\d+)$", r"Tunnel\1"), (r"^vl(\d+)$", r"Vlan\1")):
        if re.match(pat, short):
            return re.sub(pat, rep, short)
    return short


AUTO6 = {"eui-64": "EUI-64", "slaac": "SLAAC", "dhcpv6": "DHCPv6"}


def combine(prefix: str | None, host: str | None) -> str | None:
    """'10.1.2.0/24' + '.1' -> '10.1.2.1/24' ; '2001:db8:12::/64' + '::1' -> '2001:db8:12::1/64'."""
    if host is None or host == "":
        return None
    if not isinstance(host, str):
        die(f"adresse hôte {host!r} : mets-la entre guillemets dans lab.yaml (ex. b_ip: \".10\")")
    if host.lower() in AUTO6:  # adresse IPv6 obtenue automatiquement (EUI-64, SLAAC, DHCPv6)
        return f"{prefix} {AUTO6[host.lower()]}" if prefix else AUTO6[host.lower()]
    if not host.startswith(".") and not host.startswith("::"):
        return host  # adresse complète fournie
    if not prefix:
        die(f"hôte '{host}' sans sous-réseau associé")
    net = ipaddress.ip_network(prefix, strict=False)
    offset = int(host.lstrip(".:"), 16 if host.startswith("::") else 10)
    return f"{net.network_address + offset}/{net.prefixlen}"


def short_host(addr: str | None) -> str | None:
    """Partie hôte affichée sur le schéma : '10.1.2.1/24' -> '.1'."""
    if not addr:
        return None
    ip = ipaddress.ip_interface(addr)
    if ip.version == 4:
        if ip.network.prefixlen >= 24:
            return "." + str(ip.ip).split(".")[-1]
        return str(ip.ip)
    return str(ip.ip)


def host_label(a4: str | None, a6: str | None) -> str | None:
    """Étiquette d'hôte du schéma : partie hôte IPv4, sinon IPv6 ('::1', 'EUI-64'…)."""
    if a4:
        return short_host(a4)
    if not a6:
        return None
    for v in AUTO6.values():
        if a6.endswith(v):
            return v
    ip = ipaddress.ip_interface(a6)
    host = int(ip.ip) - int(ip.network.network_address)
    if ip.network.prefixlen >= 64 and host < 0x10000:
        return f"::{host:x}"
    return str(ip.ip)


# --------------------------------------------------------------------------- modèle

class Lab:
    def __init__(self, path: Path, catalog: dict):
        self.dir = path
        self.catalog = catalog
        with (path / "lab.yaml").open(encoding="utf-8") as f:
            self.y = yaml.safe_load(f)
        y = self.y
        for key in ("id", "title", "nodes"):
            if key not in y:
                die(f"{path}/lab.yaml : champ '{key}' manquant")
        self.id = str(y["id"])
        self.title = y["title"]
        self.nodes: dict[str, dict] = {}
        for name, n in y["nodes"].items():
            kind_name = n.get("kind")
            if kind_name not in catalog:
                die(f"{path}: nœud {name} : kind '{kind_name}' absent de eve-images.yaml")
            self.nodes[name] = {**n, "name": name, "kind_name": kind_name, "kind": catalog[kind_name]}
        self.networks: dict[str, dict] = {k: {**v, "name": k} for k, v in (y.get("networks") or {}).items()}
        self.links = [self._parse_link(l) for l in (y.get("links") or [])]
        self.groups = y.get("groups") or []

    def _parse_end(self, end: str) -> tuple[str, str | None]:
        if end.startswith("net:"):
            net = end[4:]
            if net not in self.networks:
                die(f"{self.dir}: réseau '{net}' non déclaré")
            return f"net:{net}", None
        if ":" not in end:
            die(f"{self.dir}: extrémité de lien invalide '{end}' (attendu NOEUD:interface)")
        node, ifc = end.split(":", 1)
        if node not in self.nodes:
            die(f"{self.dir}: nœud inconnu '{node}' dans un lien")
        return node, ifc

    def _parse_link(self, l) -> dict:
        if isinstance(l, list):
            l = {"a": l[0], "b": l[1]}
        a_node, a_if = self._parse_end(l["a"])
        b_node, b_if = self._parse_end(l["b"])
        subnet, subnet6 = l.get("subnet"), l.get("ipv6")
        return {
            **l,
            "a_node": a_node, "a_if": a_if, "b_node": b_node, "b_if": b_if,
            "a_addr": combine(subnet, l.get("a_ip")), "b_addr": combine(subnet, l.get("b_ip")),
            "a_addr6": combine(subnet6, l.get("a_ip6")), "b_addr6": combine(subnet6, l.get("b_ip6")),
            "style": l.get("style", "access"),
        }

    def pos(self, ref: str) -> tuple[float, float]:
        if ref.startswith("net:"):
            n = self.networks[ref[4:]]
        else:
            n = self.nodes[ref]
        return float(n["x"]), float(n["y"])

    @property
    def slug(self) -> str:
        return "Lab-" + self.id.replace(".", "-") + "-" + re.sub(r"[^A-Za-z0-9]+", "-", self.y.get("short", self.title)).strip("-")


# --------------------------------------------------------------------------- SVG

def sym_router(x, y, fill="#1565c0", stroke="#0d47a1"):
    r = 24
    a = 11  # demi-longueur des flèches
    s = [f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    # quatre flèches (deux entrantes, deux sortantes) façon pictogramme routeur
    for dx, dy, inward in ((1, 0, False), (-1, 0, True), (0, 1, True), (0, -1, False)):
        x1, y1 = x + dx * 4, y + dy * 4
        x2, y2 = x + dx * (a + 5), y + dy * (a + 5)
        if inward:
            x1, y1, x2, y2 = x2, y2, x1, y1
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>')
        # pointe
        ux, uy = (x2 - x1), (y2 - y1)
        L = math.hypot(ux, uy) or 1
        ux, uy = ux / L, uy / L
        px, py = -uy, ux
        s.append(f'<polygon points="{x2 + ux*2},{y2 + uy*2} {x2 - ux*4 + px*3.5},{y2 - uy*4 + py*3.5} '
                 f'{x2 - ux*4 - px*3.5},{y2 - uy*4 - py*3.5}" fill="#fff"/>')
    return "".join(s), r + 2


def sym_switch(x, y, fill="#00838f", stroke="#006064", l3=False):
    w, h = 60, 38
    s = [f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    for yy, d in ((y - 7, 1), (y + 7, -1)):
        x1, x2 = x - 18 * d, x + 18 * d
        s.append(f'<line x1="{x1}" y1="{yy}" x2="{x2}" y2="{yy}" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>')
        s.append(f'<polygon points="{x2 + 3*d},{yy} {x2 - 4*d},{yy - 4} {x2 - 4*d},{yy + 4}" fill="#fff"/>')
    if l3:
        s.append(f'<circle cx="{x + w/2 - 9}" cy="{y - h/2 + 9}" r="6" fill="#fff"/>'
                 f'<text x="{x + w/2 - 9}" y="{y - h/2 + 12}" font-size="8" font-weight="700" text-anchor="middle" '
                 f'fill="{stroke}" font-family="{FONT}">L3</text>')
    return "".join(s), 30


def sym_firewall(x, y):
    w, h = 56, 40
    s = [f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="4" fill="#c62828" stroke="#8e0000" stroke-width="2"/>']
    for i in range(1, 4):
        yy = y - h / 2 + i * h / 4
        s.append(f'<line x1="{x-w/2}" y1="{yy}" x2="{x+w/2}" y2="{yy}" stroke="#ffcdd2" stroke-width="1.4"/>')
    for row in range(4):
        y1, y2 = y - h / 2 + row * h / 4, y - h / 2 + (row + 1) * h / 4
        offs = (0, 14) if row % 2 == 0 else (7, 21)
        for xx in range(int(x - w / 2) + offs[0] + 7, int(x + w / 2), 28):
            s.append(f'<line x1="{xx}" y1="{y1}" x2="{xx}" y2="{y2}" stroke="#ffcdd2" stroke-width="1.4"/>')
    return "".join(s), 30


def sym_server(x, y, fill="#455a64"):
    w, h = 36, 50
    s = [f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="#263238" stroke-width="2"/>']
    for i in range(3):
        yy = y - h / 2 + 10 + i * 12
        s.append(f'<line x1="{x-11}" y1="{yy}" x2="{x+7}" y2="{yy}" stroke="#cfd8dc" stroke-width="2.2" stroke-linecap="round"/>'
                 f'<circle cx="{x+12}" cy="{yy}" r="1.8" fill="#80cbc4"/>')
    return "".join(s), 27


def sym_pc(x, y):
    s = (f'<rect x="{x-22}" y="{y-20}" width="44" height="30" rx="3" fill="#546e7a" stroke="#37474f" stroke-width="2"/>'
         f'<rect x="{x-17}" y="{y-15}" width="34" height="20" fill="#b3e5fc"/>'
         f'<rect x="{x-4}" y="{y+10}" width="8" height="7" fill="#37474f"/>'
         f'<rect x="{x-14}" y="{y+16}" width="28" height="4" rx="2" fill="#37474f"/>')
    return s, 24


def sym_linux(x, y):
    body, r = sym_server(x, y, fill="#5d4037")
    return body + (f'<text x="{x}" y="{y+22}" font-size="8" font-weight="700" text-anchor="middle" fill="#ffe0b2" '
                   f'font-family="{FONT}">LINUX</text>'), r


def sym_isp(x, y):
    return sym_router(x, y, fill="#616161", stroke="#424242")


def sym_cloud(x, y):
    p = (f"M{x-46},{y+16} C{x-66},{y+16} {x-66},{y-10} {x-44},{y-10} C{x-42},{y-30} {x-14},{y-34} {x-4},{y-20} "
         f"C{x+6},{y-36} {x+38},{y-32} {x+38},{y-12} C{x+62},{y-12} {x+62},{y+16} {x+42},{y+16} Z")
    return f'<path d="{p}" fill="#eceff1" stroke="#90a4ae" stroke-width="2"/>', 40


def sym_wlc(x, y):
    """Contrôleur Wi-Fi : boîtier violet et ondes."""
    b = (f'<rect x="{x-34}" y="{y-22}" width="68" height="44" rx="8" fill="#6a1b9a" stroke="#4a148c" stroke-width="2"/>'
         f'<circle cx="{x}" cy="{y+9}" r="3.2" fill="#ffffff"/>')
    for r in (8, 14, 20):
        b += (f'<path d="M{x-r*0.7:.1f},{y+9-r*0.7:.1f} A{r},{r} 0 0 1 {x+r*0.7:.1f},{y+9-r*0.7:.1f}" '
              f'fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>')
    return b, 36


SYMBOLS = {
    "router": sym_router, "switch": sym_switch, "l3switch": lambda x, y: sym_switch(x, y, "#00695c", "#004d40", True),
    "firewall": sym_firewall, "server": sym_server, "pc": sym_pc, "linux": sym_linux,
    "isp": sym_isp, "cloud": sym_cloud, "wlc": sym_wlc,
}


def text(x, y, s, size=12, weight=400, color="#263238", anchor="middle", halo=False, mono=False):
    fam = "'Consolas', 'DejaVu Sans Mono', monospace" if mono else FONT
    base = (f'x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" font-family="{fam}"')
    out = ""
    if halo:  # contour blanc dessiné sous le texte (compatible avec tous les moteurs SVG)
        out = (f'<text {base} fill="#ffffff" stroke="#ffffff" stroke-width="4" '
               f'stroke-linejoin="round">{esc(s)}</text>')
    return out + f'<text {base} fill="{color}">{esc(s)}</text>'


def text_width(s: str, size: float) -> float:
    return len(s) * size * 0.58


def best_label_side(lab: Lab, name: str) -> str:
    """Choisit le côté (bas, haut, droite, gauche) le plus dégagé des liens du nœud."""
    x, y = lab.pos(name)
    angles = []
    for l in lab.links:
        if name in (l["a_node"], l["b_node"]):
            other = l["b_node"] if l["a_node"] == name else l["a_node"]
            ox, oy = lab.pos(other)
            angles.append(math.degrees(math.atan2(oy - y, ox - x)) % 360)
    if not angles:
        return "bottom"
    best, best_score = "bottom", -1.0
    for side, ang, bonus in (("bottom", 90, 12), ("top", 270, 6), ("right", 0, 0), ("left", 180, 0)):
        score = min(min(abs(a - ang), 360 - abs(a - ang)) for a in angles) + bonus
        if score > best_score:
            best, best_score = side, score
    return best


def render_svg(lab: Lab) -> str:
    y = lab.y
    xs = [float(n["x"]) for n in lab.nodes.values()] + [float(n["x"]) for n in lab.networks.values()]
    ys = [float(n["y"]) for n in lab.nodes.values()] + [float(n["y"]) for n in lab.networks.values()]
    styles_used = sorted({l["style"] for l in lab.links}, key=list(LINK_STYLES).index)
    legend_h = 34 if styles_used else 0
    minx, maxx = min(xs) - 120, max(xs) + 120
    miny, maxy = min(ys) - 118, max(ys) + 80
    for name, n in lab.nodes.items():  # place pour les étiquettes latérales
        side = n.get("label_pos") or best_label_side(lab, name)
        if side in ("left", "right"):
            w = max(text_width(n.get("label", name), 13), text_width(n.get("role", ""), 10.5)) + 50
            if side == "right":
                maxx = max(maxx, float(n["x"]) + w + 20)
            else:
                minx = min(minx, float(n["x"]) - w - 20)
        else:
            w = max(text_width(n.get("label", name), 13), text_width(n.get("role", ""), 10.5)) / 2 + 20
            minx, maxx = min(minx, float(n["x"]) - w), max(maxx, float(n["x"]) + w)
    for g in lab.groups:  # les groupes peuvent déborder
        gx = [float(lab.nodes[n]["x"]) for n in g["nodes"]]
        gy = [float(lab.nodes[n]["y"]) for n in g["nodes"]]
        pad = g.get("pad", 55)
        minx, maxx = min(minx, min(gx) - pad - 10), max(maxx, max(gx) + pad + 10)
        miny, maxy = min(miny, min(gy) - pad - 60), max(maxy, max(gy) + pad + 40)
    W, H = maxx - minx, maxy - miny + legend_h

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx:.0f} {miny:.0f} {W:.0f} {H:.0f}" '
           f'width="{W:.0f}" height="{H:.0f}" role="img" aria-label="{esc("Lab " + lab.id + " : " + lab.title)}">',
           f'<title>{esc("Lab " + lab.id + " - " + lab.title)}</title>',
           f'<rect x="{minx}" y="{miny}" width="{W}" height="{H}" rx="14" fill="#ffffff" stroke="#cfd8dc"/>',
           text(minx + 20, miny + 28, f"Lab {lab.id} · {lab.title}" + (" · vue logique (couche 3)" if getattr(lab, "logical", False) else ""), 16, 700, "#1a237e", "start"),
           text(maxx - 20, miny + 28, "RoadToCCIE", 12, 600, "#90a4ae", "end")]

    # groupes (zones, VLAN, sites)
    for g in lab.groups:
        fill, stroke = GROUP_COLORS.get(g.get("color", "gray"), GROUP_COLORS["gray"])
        gx = [float(lab.nodes[n]["x"]) for n in g["nodes"]]
        gy = [float(lab.nodes[n]["y"]) for n in g["nodes"]]
        pad = g.get("pad", 55)
        x0, y0 = min(gx) - pad, min(gy) - pad - 10
        x1, y1 = max(gx) + pad, max(gy) + pad + 25
        out.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="12" fill="{fill}" '
                   f'stroke="{stroke}" stroke-width="1.6" stroke-dasharray="7 5"/>')
        out.append(text(x0 + 12, y0 + 18, g["name"], 12, 700, stroke, "start"))

    # liens (avec décalage des liens parallèles)
    pairs: dict[tuple, list] = {}
    for l in lab.links:
        key = tuple(sorted((l["a_node"], l["b_node"])))
        pairs.setdefault(key, []).append(l)

    radius = {}
    for name, n in lab.nodes.items():
        radius[name] = SYMBOLS[n["kind"]["symbol"]](0, 0)[1]
    for net in lab.networks:
        radius["net:" + net] = 0

    labels_layer, bundles = [], {}
    for key, ls in pairs.items():
        for i, l in enumerate(ls):
            off = (i - (len(ls) - 1) / 2) * 14
            (ax, ay), (bx, by) = lab.pos(l["a_node"]), lab.pos(l["b_node"])
            # raccordement à un réseau multipoint : point d'attache sur le bus, à l'aplomb du nœud
            for net_end, other in (("a_node", (bx, by)), ("b_node", (ax, ay))):
                if l[net_end].startswith("net:"):
                    netw = lab.networks[l[net_end][4:]]
                    half = 0 if netw.get("shape") == "cloud" else float(netw.get("width", 160)) / 2 - 12
                    nx = min(max(other[0], float(netw["x"]) - half), float(netw["x"]) + half)
                    if net_end == "a_node":
                        ax, ay = nx, float(netw["y"])
                    else:
                        bx, by = nx, float(netw["y"])
            dx, dy = bx - ax, by - ay
            L = math.hypot(dx, dy) or 1
            ux, uy = dx / L, dy / L
            px, py = -uy, ux
            if l["a_node"] > l["b_node"]:  # décalage cohérent quelle que soit l'orientation
                px, py = -px, -py
            ax2, ay2 = ax + px * off, ay + py * off
            bx2, by2 = bx + px * off, by + py * off
            color, width, dash, _ = LINK_STYLES.get(l["style"], LINK_STYLES["access"])
            d = f' stroke-dasharray="{dash}"' if dash else ""
            out.append(f'<line x1="{ax2:.1f}" y1="{ay2:.1f}" x2="{bx2:.1f}" y2="{by2:.1f}" stroke="{color}" '
                       f'stroke-width="{width}"{d} stroke-linecap="round"/>')
            # étiquettes d'interface
            for end, node, ifc, host, sx, sy, sgn in (("a", l["a_node"], l["a_if"], host_label(l["a_addr"], l["a_addr6"]), ax2, ay2, 1),
                                                      ("b", l["b_node"], l["b_if"], host_label(l["b_addr"], l["b_addr6"]), bx2, by2, -1)):
                if not ifc:
                    continue
                dist = radius[node] + 22 + float(l.get(f"{end}_dist", 0))
                tx, ty = sx + ux * sgn * dist, sy + uy * sgn * dist
                side = 1 if off >= 0 else -1
                if off == 0 and abs(uy) < 0.45 and py * side > 0:
                    side = -side  # lien quasi horizontal : étiquette au-dessus du trait
                if f"{end}_side" in l:  # forçage depuis lab.yaml (1 ou -1)
                    side = int(l[f"{end}_side"])
                tx += px * 11 * side
                ty += py * 11 * side + 4
                show_h = bool(host and l.get("show_host", True))
                if getattr(lab, "logical", False):  # vue logique : pas de noms d'interfaces, seulement la partie hôte
                    if show_h:
                        labels_layer.append(text(tx, ty, host, 11, 500, "#1565c0", halo=True))
                    continue
                if py * side < -0.3 and show_h:  # étiquette au-dessus du trait : on empile vers le haut
                    labels_layer.append(text(tx, ty - 13, ifc, 11, 600, "#37474f", halo=True))
                    labels_layer.append(text(tx, ty, host, 11, 400, "#1565c0", halo=True))
                else:
                    labels_layer.append(text(tx, ty, ifc, 11, 600, "#37474f", halo=True))
                    if show_h:
                        labels_layer.append(text(tx, ty + 13, host, 11, 400, "#1565c0", halo=True))
            # étiquette centrale (sous-réseau, VLAN...)
            mid_lines = [s for s in (l.get("label"), l.get("subnet") if l.get("show_subnet", True) else None) if s]
            if l.get("ipv6") and l.get("show_ipv6", True):
                mid_lines.append(l["ipv6"])
            if mid_lines:
                mx, my = (ax2 + bx2) / 2 + px * l.get("label_offset", 0), (ay2 + by2) / 2 + py * l.get("label_offset", 0)
                wbox = max(text_width(s, 10.5) for s in mid_lines) + 14
                hbox = 15 * len(mid_lines) + 6
                labels_layer.append(f'<rect x="{mx-wbox/2:.1f}" y="{my-hbox/2:.1f}" width="{wbox:.1f}" height="{hbox}" '
                                    f'rx="6" fill="#fffde7" stroke="#fbc02d" stroke-width="1"/>')
                for j, s in enumerate(mid_lines):
                    labels_layer.append(text(mx, my - hbox / 2 + 15 + j * 15, s, 10.5, 600 if j == 0 else 400, "#5d4037"))
            if l.get("bundle"):
                bundles.setdefault((key, l["bundle"]), []).append(((ax2 + bx2) / 2, (ay2 + by2) / 2, ux, uy))

    # EtherChannel : ellipse autour des liens groupés
    for (key, name), pts in bundles.items():
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        ux, uy = pts[0][2], pts[0][3]
        ang = math.degrees(math.atan2(uy, ux))
        cx2, cy2 = cx - ux * 38, cy - uy * 38
        out.append(f'<ellipse cx="{cx2:.1f}" cy="{cy2:.1f}" rx="12" ry="{8 + 7*len(pts)}" fill="none" stroke="#3949ab" '
                   f'stroke-width="1.6" transform="rotate({ang:.1f} {cx2:.1f} {cy2:.1f})"/>')
        labels_layer.append(text(cx2 - uy * (22 + 7 * len(pts)), cy2 + ux * (22 + 7 * len(pts)) + 4, name, 11, 700, "#3949ab", halo=True))

    # réseaux multipoints (bus)
    for name, n in lab.networks.items():
        x, yy = float(n["x"]), float(n["y"])
        if n.get("shape") == "cloud":  # nuage : Cloud0 / Internet réel (eve_type pnet0…)
            out.append(sym_cloud(x, yy)[0])
            labels_layer.append(text(x - 4, yy + 2, n.get("label", name), 10.5, 700, "#455a64"))
            if n.get("subnet"):
                labels_layer.append(text(x, yy + 36, n["subnet"], 11, 600, "#455a64", halo=True))
            continue
        w = float(n.get("width", 160))
        color = n.get("color", "#8e24aa")
        out.append(f'<rect x="{x-w/2}" y="{yy-7}" width="{w}" height="14" rx="7" fill="{color}" opacity="0.85"/>')
        labels_layer.append(text(x, yy + 4, n.get("label", name), 10.5, 700, "#ffffff"))
        if n.get("subnet"):
            labels_layer.append(text(x - w / 2 + 8, yy + 24, n["subnet"], 11, 600, color, "start", halo=True))

    # nœuds : le nom est placé du côté le plus éloigné des liens (ou label_pos dans lab.yaml)
    for name, n in lab.nodes.items():
        x, yy = float(n["x"]), float(n["y"])
        body, r = SYMBOLS[n["kind"]["symbol"]](x, yy)
        out.append(body)
        pos = n.get("label_pos") or best_label_side(lab, name)
        title, role = n.get("label", name), n.get("role")
        if pos == "bottom":
            out.append(text(x, yy + r + 16, title, 13, 700, "#212121", halo=True))
            if role:
                out.append(text(x, yy + r + 30, role, 10.5, 400, "#607d8b", halo=True))
        elif pos == "top":
            base_y = yy - r - (22 if role else 8)
            out.append(text(x, base_y, title, 13, 700, "#212121", halo=True))
            if role:
                out.append(text(x, base_y + 14, role, 10.5, 400, "#607d8b", halo=True))
        else:
            sgn = 1 if pos == "right" else -1
            anchor = "start" if pos == "right" else "end"
            out.append(text(x + sgn * (r + 8), yy - 1, title, 13, 700, "#212121", anchor, halo=True))
            if role:
                out.append(text(x + sgn * (r + 8), yy + 13, role, 10.5, 400, "#607d8b", anchor, halo=True))

    out.extend(labels_layer)

    # légende
    if styles_used:
        lx, ly = minx + 20, maxy + legend_h - 14
        for st in styles_used:
            color, width, dash, label = LINK_STYLES[st]
            d = f' stroke-dasharray="{dash}"' if dash else ""
            out.append(f'<line x1="{lx}" y1="{ly-4}" x2="{lx+28}" y2="{ly-4}" stroke="{color}" stroke-width="{width}"{d}/>')
            out.append(text(lx + 34, ly, label, 11, 400, "#455a64", "start"))
            lx += 46 + text_width(label, 11) + 18
    out.append("</svg>")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- EVE .unl

def base_config(node: dict) -> str | None:
    t = node["kind"]["type"]
    name = node["name"]
    if t == "iol":
        return (f"hostname {name}\n!\nno ip domain lookup\n!\nline con 0\n exec-timeout 0 0\n logging synchronous\n"
                f"!\nend\n")
    if t == "vpcs":
        return f"set pcname {name}\n"
    return None


def ensure_initial_configs(lab: Lab) -> list[str]:
    created = []
    d = lab.dir / "configs" / "initial"
    for name, n in lab.nodes.items():
        f = d / f"{name}.cfg"
        if f.exists() or n.get("no_config"):
            continue
        cfg = base_config(n)
        if cfg is None:
            continue
        d.mkdir(parents=True, exist_ok=True)
        f.write_text(cfg, encoding="utf-8")
        created.append(str(f.relative_to(ROOT)))
    return created


def render_unl(lab: Lab) -> str:
    y = lab.y
    lab_uuid = uuid.uuid5(UUID_NS, "roadtoccie-lab-" + lab.id)
    node_ids = {name: i + 1 for i, name in enumerate(lab.nodes)}
    nets: list[dict] = []
    net_ids: dict[str, int] = {}
    for name, n in lab.networks.items():
        if n.get("overlay"):  # réseau logique (DMVPN…) : dessiné, jamais câblé
            continue
        net_ids["net:" + name] = len(nets) + 1
        nets.append({"id": len(nets) + 1, "type": n.get("eve_type", "bridge"), "name": name,
                     "left": int(float(n["x"]) * 1.15 + 60), "top": int(float(n["y"]) * 1.15 + 40), "visibility": 1})
    ifaces: dict[str, list] = {name: [] for name in lab.nodes}
    used: dict[tuple, str] = {}
    for l in lab.links:
        if l["style"] == "tunnel":  # tunnel logique : pas de câble dans EVE
            continue
        ends = [(l["a_node"], l["a_if"]), (l["b_node"], l["b_if"])]
        net_ref = next((e[0] for e in ends if e[0].startswith("net:")), None)
        if net_ref:
            nid = net_ids[net_ref]
        else:
            (ax, ay), (bx, by) = lab.pos(l["a_node"]), lab.pos(l["b_node"])
            nid = len(nets) + 1
            nets.append({"id": nid, "type": "bridge", "name": f"Net-{l['a_node']}-{l['a_if']}".replace("/", "_"),
                         "left": int((ax + bx) / 2 * 1.15 + 60), "top": int((ay + by) / 2 * 1.15 + 40), "visibility": 0})
        for node, ifc in ends:
            if node.startswith("net:"):
                continue
            kind = lab.nodes[node]["kind"]
            idx = iface_index(kind, ifc)
            if (node, idx) in used:
                die(f"{lab.dir}: interface {node}:{ifc} utilisée deux fois")
            used[(node, idx)] = ifc
            ifaces[node].append((idx, ifc, nid))

    lines = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
             f'<lab name="{esc(lab.slug)}" id="{lab_uuid}" version="1" scripttimeout="300" lock="0" author="RoadToCCIE">',
             f'  <description>{esc("Lab " + lab.id + " - " + lab.title)}</description>',
             "  <topology>", "    <nodes>"]
    configs = []
    for name, n in lab.nodes.items():
        k = n["kind"]
        nid = node_ids[name]
        t = k["type"]
        attrs = {"id": nid, "name": name, "type": t, "template": k["template"], "image": k.get("image", "")}
        if t == "iol":
            used_groups = [int(re.fullmatch(r"e(\d+)/\d+", i[1]).group(1)) for i in ifaces[name]]
            attrs.update(ethernet=max([n.get("portgroups", k["ethernet"])] + [g + 1 for g in used_groups]),
                         nvram=k.get("nvram", 1024), ram=n.get("ram", k["ram"]), serial=0)
        elif t == "vpcs":
            attrs.update(ethernet=1)
        elif t == "qemu":
            attrs.update(console=k.get("console", "telnet"), cpu=n.get("cpu", k.get("cpu", 1)),
                         ram=n.get("ram", k["ram"]),
                         ethernet=max([n.get("ethernet", k.get("ethernet", 1))] + [i[0] + 1 for i in ifaces[name]]),
                         uuid=uuid.uuid5(UUID_NS, f"{lab.id}-{name}"))
        cfg_file = lab.dir / "configs" / "initial" / f"{name}.cfg"
        has_cfg = cfg_file.exists() and not n.get("no_config")
        attrs.update(delay=n.get("delay", 0), icon=n.get("icon", k["icon"]), config=1 if has_cfg else 0,
                     left=int(float(n["x"]) * 1.15 + 60), top=int(float(n["y"]) * 1.15 + 40))
        a = " ".join(f'{key}="{esc(v)}"' for key, v in attrs.items())
        if ifaces[name]:
            lines.append(f"      <node {a}>")
            for idx, ifc, net in sorted(ifaces[name]):
                lines.append(f'        <interface id="{idx}" name="{esc(ifc)}" type="ethernet" network_id="{net}"/>')
            lines.append("      </node>")
        else:
            lines.append(f"      <node {a}/>")
        if has_cfg:
            configs.append((nid, base64.b64encode(cfg_file.read_bytes()).decode()))
    lines += ["    </nodes>", "    <networks>"]
    for n in nets:
        lines.append(f'      <network id="{n["id"]}" type="{n["type"]}" name="{esc(n["name"])}" left="{n["left"]}" '
                     f'top="{n["top"]}" visibility="{n["visibility"]}"/>')
    lines += ["    </networks>", "  </topology>"]
    if configs:
        lines += ["  <objects>", "    <configs>"]
        lines += [f'      <config id="{cid}">{data}</config>' for cid, data in configs]
        lines += ["    </configs>", "  </objects>"]
    lines.append("</lab>")
    return "\n".join(lines) + "\n"


def write_zip(path: Path, arcname: str, data: str) -> None:
    info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(info, data)


# --------------------------------------------------------------------------- README

def replace_block(text_: str, tag: str, content: str) -> str:
    start, end = f"<!-- labgen:{tag}:start -->", f"<!-- labgen:{tag}:end -->"
    if start not in text_:
        return text_
    pre, rest = text_.split(start, 1)
    _, post = rest.split(end, 1)
    return f"{pre}{start}\n{content.rstrip()}\n{end}{post}"


def addressing_table(lab: Lab) -> str:
    rows = []
    for l in lab.links:
        for me, my_if, a4, a6, other, other_if in ((l["a_node"], l["a_if"], l["a_addr"], l["a_addr6"], l["b_node"], l["b_if"]),
                                                   (l["b_node"], l["b_if"], l["b_addr"], l["b_addr6"], l["a_node"], l["a_if"])):
            if me.startswith("net:"):
                continue
            peer = other[4:] + " (réseau)" if other.startswith("net:") else f"{other} {other_if}"
            rows.append((me, iface_long(lab.nodes[me]["kind_name"], my_if), a4 or "", a6 or "", peer))
    for name, n in lab.nodes.items():
        for a in n.get("addresses") or []:
            rows.append((name, iface_long(n["kind_name"], a["if"]), a.get("ipv4", ""), a.get("ipv6", ""), a.get("desc", "")))
    order = list(lab.nodes)

    def ifkey(s):
        return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]

    rows.sort(key=lambda r: (order.index(r[0]), ifkey(r[1])))
    has6 = any(r[3] for r in rows)
    if not any(r[2] or r[3] for r in rows) and not rows:
        return "_Aucun adressage IP dans ce lab._"
    head = "| Équipement | Interface | IPv4 |" + (" IPv6 |" if has6 else "") + " Connecté à / rôle |"
    sep = "|---|---|---|" + ("---|" if has6 else "") + "---|"
    out = [head, sep]
    for r in rows:
        cells = [f"**{r[0]}**", r[1], f"`{r[2]}`" if r[2] else "-"]
        if has6:
            cells.append(f"`{r[3]}`" if r[3] else "-")
        cells.append(r[4])
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


L3_SYMBOLS = {"router", "l3switch", "isp", "firewall"}


def wants_logical(lab: Lab) -> bool:
    if "logical_view" in lab.y:
        return bool(lab.y["logical_view"])
    l3 = sum(1 for n in lab.nodes.values() if n["kind"].get("symbol") in L3_SYMBOLS)
    return l3 >= 3 and any(l.get("subnet") for l in lab.links) and not lab.y.get("paper")


def logical_lab(lab: Lab) -> Lab:
    """Copie du lab où les switchs de niveau 2 sont remplacés par des segments, et les interfaces masquées."""
    import copy
    L = copy.copy(lab)
    L.logical = True
    L.nodes = {k: dict(v) for k, v in lab.nodes.items()}
    L.networks = {k: dict(v) for k, v in lab.networks.items()}
    L.groups = [dict(g) for g in lab.groups]
    l2 = {n for n, v in lab.nodes.items() if v["kind"].get("symbol") == "switch"}
    # composantes connexes de switchs L2
    comp = {n: n for n in l2}

    def find(x):
        while comp[x] != x:
            comp[x] = comp[comp[x]]
            x = comp[x]
        return x
    for l in lab.links:
        if l["a_node"] in l2 and l["b_node"] in l2:
            comp[find(l["a_node"])] = find(l["b_node"])
    segs: dict[str, list[str]] = {}
    for n in l2:
        segs.setdefault(find(n), []).append(n)
    seg_of = {}
    for i, (root, members) in enumerate(sorted(segs.items())):
        name = f"SEG{i + 1}"
        xs = [float(lab.nodes[m]["x"]) for m in members]
        ys = [float(lab.nodes[m]["y"]) for m in members]
        vl = sorted({str(x) for m in members for x in re.findall(r"VLAN (\d+)", str(lab.nodes[m].get("role", "")))})
        label = "Segment L2 · " + ", ".join(sorted(members)) + (f" · VLAN {', '.join(vl)}" if vl else "")
        L.networks[name] = {"name": name, "x": sum(xs) / len(xs), "y": sum(ys) / len(ys),
                            "width": max(160, 12 * len(label)), "label": label, "color": "#546e7a"}
        for m in members:
            seg_of[m] = name
            L.nodes.pop(m, None)
    links = []
    for l in lab.links:
        a, b = l["a_node"], l["b_node"]
        if a in l2 and b in l2:
            continue
        nl = dict(l)
        if a in l2:
            nl.update(a_node="net:" + seg_of[a], a_if=None, a_addr=None, a_addr6=None, style="access")
        if b in l2:
            nl.update(b_node="net:" + seg_of[b], b_if=None, b_addr=None, b_addr6=None, style="access")
        if nl["style"] == "trunk":
            nl["style"] = "access"
        if nl["a_node"].startswith("net:") or nl["b_node"].startswith("net:"):
            nl.pop("bundle", None)
            key = (nl["a_node"], nl["b_node"])
            if any((x["a_node"], x["b_node"]) == key for x in links):  # membres d'un agrégat : un seul trait
                continue
        links.append(nl)
    L.links = links
    L.groups = [dict(g, nodes=[n for n in g["nodes"] if n not in l2]) for g in L.groups]
    L.groups = [g for g in L.groups if g["nodes"]]
    return L


def resources_block(lab: Lab) -> str:
    counts: dict[str, int] = {}
    ram = 0
    for n in lab.nodes.values():
        counts[n["kind_name"]] = counts.get(n["kind_name"], 0) + 1
        ram += n["kind"].get("ram_estimate_mb", n["kind"].get("ram", 512))
    parts = [f"{c} × {lab.catalog[k]['label']}" for k, c in counts.items()]
    extra = "  \n**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)" \
        if (lab.dir / "topology-logique.svg").exists() else ""
    return (f"**{len(lab.nodes)} nœuds** : " + ", ".join(parts) +
            f"  \n**RAM estimée** : ~{ram/1024:.1f} Go · Fichier EVE : [`eve/{lab.slug}.zip`](eve/{lab.slug}.zip)" + extra)


# --------------------------------------------------------------------------- encadrés de synthèse

def _split_top(s: str) -> list[str]:
    """Coupe une énumération sur les virgules hors parenthèses et hors `code`."""
    out, cur, depth, code = [], "", 0, False
    for ch in s:
        if ch == "`":
            code = not code
        if not code:
            depth += ch in "(["
            depth -= ch in ")]"
        if ch == "," and depth <= 0 and not code:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return [x for x in out if x]


def _header_row(t: str, label: str) -> str:
    m = re.search(rf"^\| \*\*{re.escape(label)}\*\* \| (.*?) \|$", t, re.M)
    return m.group(1).strip() if m else ""


def _table_after(t: str, heading_re: str) -> list[list[str]]:
    sec = re.search(rf"^## (?:{heading_re})[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    m = re.search(r"((?:^\|[^\n]*\n)+)", sec.group(1), re.M) if sec else None
    if not m:
        return []
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in m.group(1).strip().splitlines()]
    return [r for r in rows[2:] if r and not all(set(c) <= set("-: ") for c in r)]


def _plain(s: str) -> str:
    return re.sub(r"\*\*([^*]+)\*\*", r"\1", s).replace("\\|", "|").strip()


_SAVOIRS = None


def savoirs() -> list[dict]:
    global _SAVOIRS
    if _SAVOIRS is None:
        p = Path(__file__).with_name("savoirs.yaml")
        _SAVOIRS = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else []
    return _SAVOIRS


EXAM_RE = re.compile(r"Examen blanc|Session de dépannage|Tickets de dépannage|épreuve finale", re.I)


def savoirs_du_lab(t: str, lab: Lab, maxi: int = 4) -> list[dict]:
    """Entrées de savoirs.yaml rattachées au lab (titre + ligne Technologies), les plus pertinentes d'abord."""
    techs = _header_row(t, "Technologies")
    corpus = str(lab.y.get("title", "")) + " || " + (techs if techs else t)  # sans ligne Technologies : tout le README
    exclus = set(lab.y.get("pieges_exclure") or [])
    scored = []
    for e in savoirs():
        if e["id"] in exclus:
            continue
        hits = sum(len(re.findall(m, corpus, re.I)) for m in e["motifs"])
        if hits:
            scored.append((hits, e))
    scored.sort(key=lambda x: -x[0])
    if EXAM_RE.search(str(lab.y.get("title", ""))):  # épreuves : la méthode seulement, les fiches font le reste
        voulu = "conception" if re.search(r"Design|conception", str(lab.y.get("title", ""))) else "depannage"
        return [e for e in savoirs() if e["id"] == voulu and e["id"] not in exclus]
    return [e for _, e in scored[:maxi]]


def fiches_line(t: str, lab: Lab) -> str:
    seen, out = set(), []
    entries = savoirs_du_lab(t, lab, maxi=6)
    if EXAM_RE.search(str(lab.y.get("title", ""))):
        entries = [e for e in savoirs() if e["id"] in {"depannage", "ospf", "bgp", "eigrp", "redistribution", "dmvpn", "gre-dmvpn", "multicast", "qos"}][:6]
    for e in entries:
        f = e.get("fiche")
        if f and f not in seen:
            seen.add(f)
            out.append(f"[{e['nom']}](../../docs/fiches/{f})")
    return " · ".join(out)


def pieges_block(t: str, lab: Lab) -> str:
    entries = savoirs_du_lab(t, lab)
    propres = lab.y.get("pieges") or []
    if not entries and not propres:
        return ""
    out = ["## Pièges classiques", "", "> [!WARNING]", "> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies."]
    if propres:
        out.append("> - **Dans ce lab**")
        out += [f">   - {p}" for p in propres]
    for i, e in enumerate(entries):
        out.append(f"> - **{e['nom']}** ([fiche](../../docs/fiches/{e['fiche']}))" if e.get("fiche") else f"> - **{e['nom']}**")
        out += [f">   - {p}" for p in (e["pieges"] if i == 0 else e["pieges"][:4])]
    return "\n".join(out)


def recap_blocks(t: str, lab: Lab) -> tuple[str, str]:
    """Rend (encadré « en un coup d'œil », section « avant de clore »)."""
    techs = _split_top(_header_row(t, "Technologies"))
    blueprint = _header_row(t, "Blueprint")
    prereq = _header_row(t, "Prérequis")
    n_tasks = len(re.findall(r"^\*\*Tâche \d+", t, re.M))
    n_livr = len(re.findall(r"^\*\*Livrable \d+", t, re.M))
    n_qex = len(re.findall(r"^\*\*Q\d+ \(", t, re.M))
    themes = re.findall(r"^### [A-Z]\. (.*?) \(\d+ points\)", t, re.M)
    n_q = len(re.findall(r"^\d+\. ", section_of(t, "Questions d'entretien"), re.M))
    verifs = _table_after(t, "Vérifications|Recette")
    tickets = _table_after(t, "Les tickets") if not verifs else []
    cahier = len(re.findall(r"^### [A-Z]\. .*\(\d+ points\)", t, re.M))
    paper = bool(lab.y.get("paper"))

    if not techs and themes:
        techs = themes
    top = ["> [!NOTE]", "> **En un coup d'œil**"]
    if techs:
        top.append(("> - **Technologies travaillées** : " if not themes else "> - **Parties du cahier des charges** : ") + " · ".join(techs))
    if blueprint:
        top.append("> - **Points du blueprint** : " + blueprint)
    if prereq:
        top.append("> - **Avant de commencer** : " + prereq)
    parts = []
    if n_tasks:
        parts.append(f"{n_tasks} tâches")
    if n_livr:
        parts.append(f"{n_livr} livrables à rédiger")
    if n_qex:
        parts.append(f"{n_qex} questions de type examen")
    if cahier:
        parts.append(f"un cahier des charges en {cahier} parties, noté sur 100")
    if tickets:
        parts.append(f"{len(tickets)} tickets")
    if verifs:
        parts.append(f"{len(verifs)} tests de validation")
    if n_q:
        parts.append(f"{n_q} questions d'entretien")
    if parts:
        top.append("> - **Au programme** : " + ", ".join(parts) + (" · étude sur papier, sans lab EVE" if paper else ""))
    rythme = _rythme(t)
    if rythme:
        top.append("> - **Rythme conseillé** : " + rythme)
    fiches = fiches_line(t, lab)
    if fiches:
        top.append("> - **Fiches de révision** : " + fiches + " · [pièges](#pièges-classiques) plus bas")
    top.append("> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))")

    bot = ["## Avant de clore ce lab", "", "> [!IMPORTANT]", "> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe."]
    for r in verifs:
        if len(r) >= 2:
            test, attendu = _plain(r[-2]), _plain(r[-1])
            bot.append(f"> - [ ] {test} → {attendu}")
    for r in tickets:
        if len(r) >= 3:
            bot.append(f"> - [ ] Ticket {r[0]} ({r[1]} pts) résolu et vérifié : {_plain(r[2])}")
        elif len(r) == 2:
            bot.append(f"> - [ ] Ticket {r[0]} résolu et vérifié : {_plain(r[1])}")
    if not verifs and not tickets and not paper:
        bot.append("> - [ ] Chaque tâche vérifiée avec les commandes `show` indiquées dans l'énoncé")
    if not paper:
        bot.append("> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)")
    if n_q:
        bot.append(f"> - [ ] Les {n_q} questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution")
    bot.append("> - [ ] Configuration comparée à `configs/solution/`, différences comprises" if not paper
               else "> - [ ] Réponses rédigées **avant** d'ouvrir la solution, puis comparées")
    bot.append("> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir")
    bot.append("> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))")
    if techs and not themes:
        bot.append("> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)")
    if techs and not themes:
        bot += [">", "> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : " + " · ".join(techs) + "."]
    elif themes:
        bot += [">", "> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (" + " · ".join(themes) + ") ; en dessous de 80, refais les parties faibles avant de passer à la suite."]
    return "\n".join(top), "\n".join(bot)


def _rythme(t: str) -> str:
    """Répartit la durée estimée entre les parties, au prorata du nombre de tâches."""
    dur = _header_row(t, "Durée estimée")
    m = re.match(r"(\d+) h(?: (\d+))?", dur)
    if not m:
        return ""
    total = int(m.group(1)) * 60 + int(m.group(2) or 0)
    parts = re.findall(r"^### (Partie \d+[^\n]*)\n(.*?)(?=^### |^## |\Z)", t, re.M | re.S)
    counts = [(name.split(" : ")[0], len(re.findall(r"^\*\*Tâche \d+", body, re.M))) for name, body in parts]
    counts = [(n, c) for n, c in counts if c]
    if len(counts) < 2:
        return ""
    tot = sum(c for _, c in counts)
    out = []
    for n, c in counts:
        mn = max(10, int(round(total * c / tot / 5.0)) * 5)
        out.append(f"{n.replace('Partie ', 'P')} ≈ {mn // 60} h {mn % 60:02d}" if mn >= 60 else f"{n.replace('Partie ', 'P')} ≈ {mn} min")
    return " · ".join(out) + " (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)"


def section_of(t: str, title: str) -> str:
    m = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    return m.group(1) if m else ""


def place_recap_markers(t: str) -> str:
    """Ajoute les marqueurs des encadrés s'ils n'existent pas encore."""
    if "<!-- labgen:apercu:start -->" not in t:
        m = re.search(r"^# [^\n]+\n\n(?:\|[^\n]*\n)+", t, re.M)  # titre + tableau d'en-tête
        if m:
            t = t[:m.end()] + "\n<!-- labgen:apercu:start -->\n<!-- labgen:apercu:end -->\n" + t[m.end():]
    if "<!-- labgen:pieges:start -->" not in t:
        for h in ("## Vérifications", "## Recette", "## Les tickets", "## Indices", "## Conseils", "## Questions d'entretien", "## Méthode conseillée", "## Solution"):
            i = t.find("\n" + h)
            if i != -1:
                t = t[:i].rstrip("\n") + "\n\n<!-- labgen:pieges:start -->\n<!-- labgen:pieges:end -->\n\n" + t[i:].lstrip("\n")
                break
    if "<!-- labgen:bilan:start -->" not in t:
        for h in ("## Indices", "## Conseils", "## Pour aller plus loin", "## Questions d'entretien", "## Méthode conseillée", "## Solution"):
            i = t.find("\n" + h + "\n")
            if i == -1:
                i = t.find("\n" + h)
            if i != -1:
                t = t[:i].rstrip("\n") + "\n\n<!-- labgen:bilan:start -->\n<!-- labgen:bilan:end -->\n\n" + t[i:].lstrip("\n")
                break
    return t


def apply_recap(readme: Path, lab: Lab) -> None:
    t = place_recap_markers(readme.read_text(encoding="utf-8"))
    top, bot = recap_blocks(t, lab)
    t = replace_block(t, "apercu", top)
    t = replace_block(t, "bilan", bot)
    t = replace_block(t, "pieges", pieges_block(t, lab))
    t = re.sub(r"\n{3,}<!-- labgen:pieges:start -->", "\n\n<!-- labgen:pieges:start -->", t)
    t = re.sub(r"<!-- labgen:pieges:end -->\n(?!\n)", "<!-- labgen:pieges:end -->\n\n", t)
    t = re.sub(r"\n{3,}<!-- labgen:bilan:start -->", "\n\n<!-- labgen:bilan:start -->", t)
    t = re.sub(r"<!-- labgen:bilan:end -->\n(?!\n)", "<!-- labgen:bilan:end -->\n\n", t)
    readme.write_text(t, encoding="utf-8")


# --------------------------------------------------------------------------- commandes

def build(lab_dir: Path, catalog: dict) -> None:
    lab = Lab(lab_dir, catalog)
    if lab.y.get("paper"):  # étude sur papier : schéma seul, pas de lab EVE
        (lab_dir / "topology.svg").write_text(render_svg(lab), encoding="utf-8")
        readme = lab_dir / "README.md"
        if readme.exists():
            t = readme.read_text(encoding="utf-8")
            t = replace_block(t, "resources", "> Étude sur papier : le schéma décrit le réseau du scénario, il n'y a pas de lab EVE à importer.")
            readme.write_text(t, encoding="utf-8")
            apply_recap(readme, lab)
        print(f"[labgen] Lab {lab.id} : topology.svg (étude sur papier)")
        return
    created = ensure_initial_configs(lab)
    (lab_dir / "topology.svg").write_text(render_svg(lab), encoding="utf-8")
    logical = lab_dir / "topology-logique.svg"
    if wants_logical(lab):
        logical.write_text(render_svg(logical_lab(lab)), encoding="utf-8")
    elif logical.exists():
        logical.unlink()
    eve = lab_dir / "eve"
    eve.mkdir(exist_ok=True)
    unl = render_unl(lab)
    (eve / f"{lab.slug}.unl").write_text(unl, encoding="utf-8")
    write_zip(eve / f"{lab.slug}.zip", f"{lab.slug}.unl", unl)
    readme = lab_dir / "README.md"
    if readme.exists():
        t = readme.read_text(encoding="utf-8")
        t = replace_block(t, "addressing", addressing_table(lab))
        t = replace_block(t, "resources", resources_block(lab))
        readme.write_text(t, encoding="utf-8")
        apply_recap(readme, lab)
    msg = f"[labgen] Lab {lab.id} : topology.svg, eve/{lab.slug}.unl/.zip"
    if created:
        msg += f" (+ {len(created)} config(s) de base)"
    print(msg)


def fiches_cmd(catalog: dict) -> None:
    """Remplit, dans chaque fiche de révision, la liste des labs qui s'y rattachent, et l'index docs/fiches/README.md."""
    fdir = ROOT / "docs" / "fiches"
    if not fdir.exists():
        return
    par_fiche: dict[str, list[tuple[str, str, str]]] = {}
    for d in all_labs():
        lab = Lab(d, catalog)
        readme = d / "README.md"
        if not readme.exists():
            continue
        t = readme.read_text(encoding="utf-8")
        for e in savoirs_du_lab(t, lab, maxi=6):
            f = e.get("fiche")
            if f:
                rel = d.relative_to(ROOT).as_posix()
                par_fiche.setdefault(f, []).append((str(lab.id), str(lab.y.get("title", "")), rel))
    for f, labs in par_fiche.items():
        fp = fdir / f
        if not fp.exists():
            continue
        vus, lignes = set(), []
        labs.sort(key=lambda x: [int(s) if s.isdigit() else s for s in re.split(r"(\d+)", ("2" if x[0].startswith("M.") else "1" if x[0].startswith("NC.") else "0") + x[0])])
        for lid, title, rel in labs:
            if lid in vus:
                continue
            vus.add(lid)
            lignes.append(f"- [{lid} · {title}](../../{rel}/)")
        fp.write_text(replace_block(fp.read_text(encoding="utf-8"), "fiche-labs", "\n".join(lignes)), encoding="utf-8")
    # index
    idx = fdir / "README.md"
    if idx.exists():
        rows = []
        for e in savoirs():
            f = e.get("fiche")
            if not f or any(f == r[0] for r in rows):
                continue
            n = len({x[0] for x in par_fiche.get(f, [])})
            rows.append((f, e["nom"], n))
        body = "| Fiche | Thème | Labs rattachés |\n|---|---|---|\n" + "\n".join(f"| [{f}]({f}) | {nom} | {n} |" for f, nom, n in rows)
        idx.write_text(replace_block(idx.read_text(encoding="utf-8"), "fiches-index", body), encoding="utf-8")
    print(f"[labgen] Fiches de révision : {len(par_fiche)} fiches liées")


def all_labs() -> list[Path]:
    return sorted(p.parent for p in ROOT.glob("*/*/lab.yaml"))


def catalog_cmd(catalog: dict) -> None:
    labs = []
    for d in all_labs():
        with (d / "lab.yaml").open(encoding="utf-8") as f:
            y = yaml.safe_load(f)
        labs.append((d, y))

    def sortkey(item):  # tomes, puis fil rouge (NC.xx), puis Parcours Métier (M.xx)
        lid = str(item[1]["id"])
        rang = 2 if lid.startswith("M.") else 1 if lid.startswith("NC.") else 0
        return [rang] + [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", lid)]

    labs.sort(key=sortkey)

    def row(d, y, base: Path):
        rel = d.relative_to(base).as_posix()
        stars = "★" * int(y.get("level", 1)) + "☆" * (5 - int(y.get("level", 1)))
        certs = ", ".join(y.get("certifications", []))
        return f"| [{y['id']}]({rel}/) | [{y['title']}]({rel}/) | {stars} | {y.get('duration', '-')} | {certs} |"

    head = "| Lab | Titre | Niveau | Durée | Certifications |\n|---|---|---|---|---|"
    # catalogue global
    rd = ROOT / "README.md"
    if rd.exists():
        body = head + "\n" + "\n".join(row(d, y, ROOT) for d, y in labs)
        rd.write_text(replace_block(rd.read_text(encoding="utf-8"), "catalog", body), encoding="utf-8")
    # catalogue par dossier (tome / fil rouge)
    for top in sorted({d.parent for d, _ in labs}):
        r = top / "README.md"
        if r.exists():
            body = head + "\n" + "\n".join(row(d, y, top) for d, y in labs if d.parent == top)
            r.write_text(replace_block(r.read_text(encoding="utf-8"), "catalog", body), encoding="utf-8")
    print(f"[labgen] Catalogue mis à jour ({len(labs)} labs)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Générateur des labs RoadToCCIE")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="génère schéma, lab EVE et blocs README")
    b.add_argument("labs", nargs="*", type=Path)
    b.add_argument("--all", action="store_true")
    sub.add_parser("catalog", help="met à jour les tableaux de labs des README")
    args = ap.parse_args()
    catalog = load_catalog()
    if args.cmd == "build":
        targets = all_labs() if args.all else [p.resolve() for p in args.labs]
        if not targets:
            die("indique un dossier de lab ou --all")
        for t in targets:
            if not (t / "lab.yaml").exists():
                die(f"{t}/lab.yaml introuvable")
            build(t, catalog)
        catalog_cmd(catalog)
        if args.all:
            fiches_cmd(catalog)
            revision_docs()
    elif args.cmd == "catalog":
        catalog_cmd(catalog)
        revision_docs()


def revision_docs() -> None:
    """Régénère les documents de révision (banque de questions, index par blueprint, suivi)."""
    import subprocess
    subprocess.run([sys.executable, str(Path(__file__).with_name("revision.py")), "all"], check=False)


if __name__ == "__main__":
    main()
