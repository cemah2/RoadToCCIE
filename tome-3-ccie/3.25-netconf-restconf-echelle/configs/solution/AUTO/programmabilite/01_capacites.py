#!/usr/bin/env python3
"""Lab 3.25 - capacites NETCONF de tout le parc, en parallele.

Repere les capacites indispensables aux transactions : :candidate, :validate, :confirmed-commit.
"""
from outils import en_parallele, inventaire, netconf

VOULUES = {
    "candidate": "urn:ietf:params:netconf:capability:candidate:1.0",
    "validate": "urn:ietf:params:netconf:capability:validate:1.1",
    "confirmed-commit": "urn:ietf:params:netconf:capability:confirmed-commit:1.1",
    "rollback-on-error": "urn:ietf:params:netconf:capability:rollback-on-error:1.0",
}


def capacites(nom, d):
    with netconf(d["hote"]) as m:
        caps = list(m.server_capabilities)
    return {cle: any(c.startswith(uri) for c in caps) for cle, uri in VOULUES.items()} | {"modeles": len(caps)}


for nom, res in sorted(en_parallele(capacites, inventaire()).items()):
    if isinstance(res, Exception):
        print(f"{nom:4} ERREUR {res}")
        continue
    drapeaux = "  ".join(f"{k}={'oui' if v else 'NON'}" for k, v in res.items() if k != "modeles")
    print(f"{nom:4} {res['modeles']:4} capacites  {drapeaux}")
