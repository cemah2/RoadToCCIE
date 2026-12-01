#!/usr/bin/env python3
"""Lab 3.23 - verifications apres deploiement (pyATS et Genie).

    NETCORP_PASS=... python3 tests/pyats/verifier.py
Code de sortie 1 si une verification echoue : la chaine d'integration s'arrete.
"""
import pathlib
import sys

from genie.testbed import load

tb = load(str(pathlib.Path(__file__).with_name("testbed.yaml")))
echecs = []


def verifier(condition, message):
    print(("  OK    " if condition else "  ECHEC ") + message)
    if not condition:
        echecs.append(message)


for nom, attendu in (("R1", 2), ("R2", 1), ("R3", 1)):
    dev = tb.devices[nom]
    dev.connect(log_stdout=False, learn_hostname=True)
    sortie = dev.parse("show ip ospf neighbor")
    pleins = [v for i in sortie.get("interfaces", {}).values() for v in i.get("neighbors", {}).values()
              if v.get("state", "").upper().startswith("FULL")]
    verifier(len(pleins) == attendu, f"{nom} : {len(pleins)} voisin(s) OSPF FULL, {attendu} attendu(s)")

r3 = tb.devices["R3"]
reponse = r3.execute("ping 10.255.0.1 source 10.3.30.254 repeat 5")
verifier("Success rate is 100 percent" in reponse, "R3 : le VLAN 30 joint le cœur (ping depuis 10.3.30.254)")

sw1 = tb.devices["SW1"]
sw1.connect(log_stdout=False, learn_hostname=True)
vlans = sw1.parse("show vlan brief")["vlans"]
verifier("30" in vlans, "SW1 : VLAN 30 present")
verifier("Ethernet0/3" in vlans.get("30", {}).get("interfaces", []), "SW1 : Ethernet0/3 dans le VLAN 30")

for dev in tb.devices.values():
    if dev.is_connected():
        dev.disconnect()
print(f"\n{len(echecs)} echec(s)")
sys.exit(1 if echecs else 0)
