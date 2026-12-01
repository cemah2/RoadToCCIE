#!/usr/bin/env python3
"""Génère une variante renumérotée d'un lab, pour le refaire sans mémoire musculaire.

Usage :
    python3 tools/variante.py tome-2-ccnp/2.05-ospf-multizone              # variante B (décalage par défaut)
    python3 tools/variante.py tome-2-ccnp/2.05-ospf-multizone --variante C # autre décalage, autre variante
    python3 tools/variante.py tome-2-ccnp/2.05-ospf-multizone --sans-solution

Résultat : <lab>/variante-B/ (ignoré par Git) avec README.md, lab.yaml, configs/ et, par labgen, topology.svg et eve/.
Le scénario, les tâches et les vérifications sont identiques ; seuls les **nombres** changent, de façon cohérente
dans tous les fichiers (énoncé, solution, configurations, schéma, lab EVE) :

    10.A.B.C           -> 10.A.(B+d).C          (d = 100 pour B, 50 pour C, 150 pour D ; modulo 256)
    172.16-31.X.Y      -> 172.(16 + (n-16+d/10) mod 16).X.Y
    192.168.X.Y        -> 192.168.(X+d).Y
    2001:db8:XXXX::    -> 2001:db8:(XXXX+d)::
    VLAN n (2..899)    -> VLAN n+d (listes et plages comprises)
    AS 65xxx           -> AS 65(xxx+d) (modulo, reste privé)

Ne changent pas : adresses publiques/documentation (100.64/10, 203.0.113/24, 198.51.100/24, 8.8.8.8…), VLAN 1,
numéros de processus OSPF, zones, AS EIGRP, noms d'équipements, mots de passe. Les captures (.pcap) et images ne sont pas
réécrites : une variante d'un lab d'analyse de captures n'a pas de sens, l'outil le signale.

Limites connues (à garder en tête, voir docs/points-a-verifier.md) : un texte qui calcule à partir d'une adresse
(« le réseau 10.1.0.0/16 couvre… ») reste juste tant que le décalage ne traverse pas la frontière du résumé ; des
VLAN étendus (> 899) et les plages qui passent au-dessus de 1005 ne sont pas décalés ; un masque générique n'est pas
une adresse et n'est pas touché.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECALAGES = {"B": 100, "C": 50, "D": 150, "E": 200}
TEXTES = {".md", ".yaml", ".yml", ".cfg", ".txt", ".py", ".j2", ".json", ".ini", ".conf", ".csv", ".tsv", ".sh", ".xml"}


def transformer(t: str, d: int) -> str:
    # IPv4 privées
    t = re.sub(r"\b10\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b",
               lambda m: f"10.{m.group(1)}.{(int(m.group(2)) + d) % 256}.{m.group(3)}", t)
    t = re.sub(r"\b192\.168\.(\d{1,3})\.(\d{1,3})\b",
               lambda m: f"192.168.{(int(m.group(1)) + d) % 256}.{m.group(2)}", t)
    t = re.sub(r"\b172\.(1[6-9]|2\d|3[01])\.(\d{1,3})\.(\d{1,3})\b",
               lambda m: f"172.{16 + (int(m.group(1)) - 16 + d // 10) % 16}.{m.group(2)}.{m.group(3)}", t)
    # IPv6 documentation
    t = re.sub(r"\b2001:db8:([0-9a-fA-F]{1,4})(?=:)",
               lambda m: f"2001:db8:{(int(m.group(1), 16) + d) % 0x10000:x}", t)

    # VLAN : nombre isolé ou liste/plage
    def vl(n):
        n = int(n)
        return str(n + d) if 2 <= n <= 899 else str(n)

    def liste(s):
        return ",".join("-".join(vl(x) for x in part.split("-")) if re.fullmatch(r"\d+(-\d+)?", part) else part
                        for part in s.split(","))

    t = re.sub(r"(?i)\b(vlan)(\s+)(\d+(?:[-,]\d+)*)\b", lambda m: m.group(1) + m.group(2) + liste(m.group(3)), t)
    t = re.sub(r"\b(Vlan)(\d+)\b", lambda m: m.group(1) + vl(m.group(2)), t)                 # interface Vlan10
    t = re.sub(r"(?i)\b(dot1Q)(\s+)(\d+)\b", lambda m: m.group(1) + m.group(2) + vl(m.group(3)), t)
    t = re.sub(r"(?i)\b(vlan-id:?|vid:?|vlan_id:?)(\s*)(\d+)\b", lambda m: m.group(1) + m.group(2) + vl(m.group(3)), t)
    # AS privés 16 bits
    t = re.sub(r"\b65(\d{3})\b", lambda m: f"65{(int(m.group(1)) + d) % 536:03d}", t)
    return t


def main():
    ap = argparse.ArgumentParser(description="Variante renumérotée d'un lab")
    ap.add_argument("lab", type=Path)
    ap.add_argument("--variante", default="B", choices=sorted(DECALAGES))
    ap.add_argument("--sans-solution", action="store_true", help="ne pas copier SOLUTION.md ni configs/solution/")
    a = ap.parse_args()
    lab = a.lab.resolve()
    if not (lab / "lab.yaml").exists():
        sys.exit(f"{lab}/lab.yaml introuvable")
    if list(lab.rglob("*.pcap")) or list(lab.rglob("*.pcapng")):
        print("[variante] Ce lab contient des captures : elles ne sont pas réécrites, la variante portera seulement sur l'énoncé et les configurations.")
    d = DECALAGES[a.variante]
    dest = lab / f"variante-{a.variante}"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir()
    n = 0
    for src in lab.rglob("*"):
        rel = src.relative_to(lab)
        if rel.parts[0].startswith("variante-") or rel.parts[0] in ("eve",) or src.name.startswith("rapport-examen") \
                or src.name in ("topology.svg", "topology-logique.svg", "inventaire.yaml", "testbed.yaml"):
            continue
        if a.sans_solution and (rel.parts[0] == "SOLUTION.md" or rel.parts[:2] == ("configs", "solution")):
            continue
        cible = dest / rel
        if src.is_dir():
            cible.mkdir(parents=True, exist_ok=True)
            continue
        cible.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix.lower() in TEXTES:
            cible.write_text(transformer(src.read_text(encoding="utf-8"), d), encoding="utf-8")
            n += 1
        else:
            shutil.copy2(src, cible)
    # identifiant distinct, pour qu'EVE n'écrase pas le lab d'origine (nom et UUID différents)
    ly = dest / "lab.yaml"
    yt = ly.read_text(encoding="utf-8")
    yt = re.sub(r'^id:\s*"?([^"\n]+)"?\s*$', lambda m: f'id: "{m.group(1)}{a.variante}"', yt, count=1, flags=re.M)
    yt = re.sub(r'^short:\s*"?([^"\n]+)"?\s*$', lambda m: f'short: "{m.group(1)}-{a.variante}"', yt, count=1, flags=re.M)
    ly.write_text(yt, encoding="utf-8")
    # bandeau dans le README
    r = dest / "README.md"
    if r.exists():
        t = r.read_text(encoding="utf-8")
        t = re.sub(r"^(# [^\n]+)\n", lambda m: m.group(1) + f" · variante {a.variante}\n\n> [!NOTE]\n> **Variante {a.variante}** générée par `tools/variante.py` : "
                   f"même scénario, adresses, VLAN et AS décalés (+{d}). À faire **sans** regarder le lab d'origine ni sa solution ; "
                   f"la solution de la variante est dans ce dossier, à n'ouvrir qu'à la fin.\n", t, count=1, flags=re.M)
        r.write_text(t, encoding="utf-8")
    print(f"[variante] {dest.relative_to(ROOT)} : {n} fichier(s) texte réécrit(s) (décalage {d})")
    # schéma + lab EVE régénérés par labgen
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "labgen.py"), "build", str(dest)], capture_output=True, text=True)
    if res.returncode != 0:
        print("[variante] labgen a échoué sur la variante :\n" + (res.stderr or res.stdout))
        sys.exit(1)
    print("[variante] topology.svg et eve/ générés ; importe eve/*.zip dans EVE-NG. Le catalogue n'est pas modifié (dossier ignoré par Git).")


if __name__ == "__main__":
    main()
