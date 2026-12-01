#!/usr/bin/env python3
"""Contrôles de cohérence des labs RoadToCCIE.

Usage :
    python3 tools/verifier.py <dossier de lab> [...]
    python3 tools/verifier.py --all          # tous les labs, les README de tête et docs/

Vérifie, pour chaque lab : que les adresses du schéma (lab.yaml) sont bien celles des configurations
(solution, sinon initiale) ; que les fichiers EVE existent et sont lisibles ; que les liens relatifs des
fichiers Markdown pointent vers des fichiers existants ; que les scripts shell ont une syntaxe correcte.
Code de retour 1 s'il y a au moins une erreur : utilisable avant un commit ou dans une chaîne d'intégration.
"""
import ipaddress
import re
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import labgen  # noqa: E402

catalog = labgen.load_catalog()
errors = 0


def err(msg):
    global errors
    errors += 1
    print("  ERREUR :", msg)


def ios_ifaces(text):
    """interface -> liste d'adresses 'a.b.c.d/len' (IPv4) et IPv6."""
    res, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^interface (\S+)", line)
        if m:
            cur = m.group(1)
            res.setdefault(cur, [])
            continue
        if line and not line.startswith(" "):
            cur = None
        if cur is None:
            continue
        m = re.match(r"^\s+ip(?:v4)? address (\d+\.\d+\.\d+\.\d+) (\d+\.\d+\.\d+\.\d+)", line)
        if m:
            net = ipaddress.IPv4Interface(f"{m.group(1)}/{m.group(2)}")
            res[cur].append(str(net.with_prefixlen))
        if re.match(r"^\s+ipv6 address [A-Za-z][\w-]* ::", line):
            res[cur].append("GP")
        m = re.match(r"^\s+ipv6 address (\S+?)(/\d+)", line)
        if m:
            res[cur].append((m.group(1) + m.group(2)).lower())
    return res


def check_addresses(lab):
    for l in lab.y.get("links") or []:
        s = l.get("subnet")
        if not s:
            continue
        net = ipaddress.ip_network(s, strict=False)
        for k in ("a_ip", "b_ip"):
            h = l.get(k)
            if isinstance(h, str) and h.startswith("."):
                a = net.network_address + int(h[1:])
                if a not in net or (net.prefixlen < 31 and a in (net.network_address, net.broadcast_address)):
                    err(f"{l['a']}–{l['b']} : {k} {h} donne {a}, hors de {s} (décalage depuis l'adresse de réseau)")
    for l in lab.links:
        for node, ifc, a4, a6 in ((l["a_node"], l["a_if"], l["a_addr"], l["a_addr6"]),
                                  (l["b_node"], l["b_if"], l["b_addr"], l["b_addr6"])):
            if node.startswith("net:") or (not a4 and not a6):
                continue
            check_one(lab, node, ifc, a4, a6)
    for name, n in lab.nodes.items():
        for a in n.get("addresses") or []:
            if a.get("check", True):  # check: false = adresse d'une étape intermédiaire, absente de la solution
                check_one(lab, name, a["if"], a.get("ipv4"), a.get("ipv6"))


def check_one(lab, node, ifc, a4, a6):
    n = lab.nodes[node]
    kind = n["kind_name"]
    d = lab.dir / "configs"
    if kind == "vpcs":
        f = d / "initial" / f"{node}.cfg"
        if not f.exists():
            err(f"{node}: configuration VPCS absente")
            return
        if a4 and f"ip {a4.split('/')[0]}/" not in f.read_text():
            err(f"{node}: {a4} absent de la configuration VPCS")
        return
    if kind.startswith("linux") or n.get("no_config"):
        return
    f = d / "solution" / f"{node}.cfg"
    if not f.exists():
        f = d / "initial" / f"{node}.cfg"
    if not f.exists():
        return
    text = f.read_text()
    # une interface présente au départ mais retirée par la solution (ex. : sous-interfaces d'un routeur
    # sur bâton remplacé par un switch L3) se vérifie dans la configuration initiale
    fi = d / "initial" / f"{node}.cfg"
    if f.name != fi.name or f.parent != fi.parent:
        if fi.exists() and kind not in ("nxos", "fortigate", "asav", "vyos"):
            long_if0 = labgen.iface_long(kind, ifc)
            if long_if0 not in ios_ifaces(text) and long_if0 in ios_ifaces(fi.read_text()):
                f, text = fi, fi.read_text()
    if kind == "nxos":
        cur, found = None, {}
        for line in text.splitlines():
            m = re.match(r"^interface (\S+)", line)
            if m:
                cur = m.group(1).lower(); found.setdefault(cur, []); continue
            if line and not line.startswith(" "):
                cur = None
            if cur:
                m = re.match(r"^\s+ip address (\d+\.\d+\.\d+\.\d+/\d+)", line)
                if m:
                    found[cur].append(str(ipaddress.IPv4Interface(m.group(1)).with_prefixlen))
        long_if = labgen.iface_long(kind, ifc).lower()
        if long_if not in found:
            err(f"{node}: interface {long_if} absente de {f.relative_to(lab.dir)}")
        elif a4 and str(ipaddress.IPv4Interface(a4).with_prefixlen) not in found[long_if]:
            err(f"{node} {long_if}: attendu {a4}, trouvé {found[long_if]}")
        return
    if kind in ("fortigate", "asav", "vyos"):
        if a4 and a4.split("/")[0] not in text:
            err(f"{node}: {a4} absent de {f.name}")
        return
    ifs = ios_ifaces(text)
    long_if = labgen.iface_long(kind, ifc)
    found = ifs.get(long_if)
    if found is None:
        err(f"{node}: interface {long_if} absente de {f.relative_to(lab.dir)}")
        return
    if a4 and str(ipaddress.IPv4Interface(a4).with_prefixlen) not in found:
        err(f"{node} {long_if}: attendu {a4}, trouvé {found}")
    if a6 and "/" in a6 and " " not in a6 and "GP" not in found and a6.lower() not in found and not a6.lower().startswith("fe80"):
        err(f"{node} {long_if}: attendu {a6}, trouvé {found}")


def check_eve(lab):
    eve = lab.dir / "eve"
    unl = eve / f"{lab.slug}.unl"
    z = eve / f"{lab.slug}.zip"
    if not unl.exists() or not z.exists():
        err("fichiers EVE absents")
        return
    ET.fromstring(unl.read_text())
    with zipfile.ZipFile(z) as zf:
        if zf.testzip() is not None:
            err("zip corrompu")


def check_markdown(lab_dir):
    mds = lab_dir.rglob("*.md") if (lab_dir / "lab.yaml").exists() or lab_dir.name == "docs" else lab_dir.glob("*.md")
    for md in mds:
        text = md.read_text()
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            if re.match(r"^(https?|mailto|computer):", target) or target.startswith("#"):
                continue
            path = target.split("#")[0]
            if path and not (md.parent / path).exists():
                err(f"{md.relative_to(REPO)} : lien cassé {target}")
        if len(re.findall(r"<!-- labgen:\w+:(?:start|end) -->", text)) % 2:
            err(f"{md.relative_to(REPO)} : marqueurs labgen incomplets")


def check_tasks(lab_dir):
    """Chaque **Tâche n.** du README a son titre « ### Tâche n » (ou « Tâches a et b / a à b ») dans SOLUTION.md."""
    readme, sol = lab_dir / "README.md", lab_dir / "SOLUTION.md"
    if not (readme.exists() and sol.exists()):
        return
    asked = {int(n) for n in re.findall(r"\*\*Tâche (\d+)", readme.read_text())}
    answered = set()
    for m in re.finditer(r"^#{2,3} .*?[Tt]âches? (\d+)(?: (et|à) (\d+))?", sol.read_text(), re.M):
        a, b = int(m.group(1)), int(m.group(3) or m.group(1))
        answered |= {a, b} if m.group(2) == "et" else set(range(a, b + 1))
    if asked - answered:
        err(f"{sol.relative_to(REPO)} : tâches sans titre « ### Tâche n » : {sorted(asked - answered)}")


def check_scripts(lab_dir):
    for sh in lab_dir.rglob("*.sh"):
        r = subprocess.run(["bash", "-n", str(sh)], capture_output=True, text=True)
        if r.returncode:
            err(f"{sh.relative_to(REPO)} : {r.stderr.strip()}")


args = sys.argv[1:]
if args == ["--all"]:
    args = [str(d) for d in labgen.all_labs()] + [str(REPO / "docs")] + [str(p.parent) for p in REPO.glob("*/README.md")]
elif not args:
    sys.exit(__doc__)
for arg in args:
    p = Path(arg).resolve()
    print(f"== {p.relative_to(REPO)}")
    if (p / "lab.yaml").exists():
        lab = labgen.Lab(p, catalog)
        if not lab.y.get("paper"):
            check_addresses(lab)
            check_eve(lab)
    check_markdown(p)
    check_tasks(p)
    if (p / "lab.yaml").exists():
        check_scripts(p)

print(f"{errors} erreur(s)")
sys.exit(1 if errors else 0)
