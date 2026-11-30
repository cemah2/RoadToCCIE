#!/usr/bin/env python3
"""Lab 2.40 - script execute DANS le Guest Shell de R1 (/bootflash/guest-share/rapport.py).

Le module 'cli' du Guest Shell envoie des commandes a IOS-XE et renvoie leur sortie.
"""
from cli import cli


def main():
    interfaces = cli("show ip interface brief")
    actives = [l.split()[0] for l in interfaces.splitlines()[1:] if l.split() and l.split()[-1] == "up"]
    voisins = cli("show ip ospf neighbor")
    full = sum(1 for l in voisins.splitlines() if "FULL" in l)
    print(f"Interfaces actives : {len(actives)} ({', '.join(actives)})")
    print(f"Voisins OSPF FULL  : {full}")
    if full == 0:
        print("ALERTE : aucun voisin OSPF")


if __name__ == "__main__":
    main()
