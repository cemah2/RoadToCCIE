#!/usr/bin/env python3
"""Lab 2.38, taches 6 et 7 : creer une interface avec <edit-config>, dans la base candidate, puis valider."""
from ncclient import manager

from commun import ROUTEUR, identifiants

CONFIG = """
<config>
  <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
    <interface>
      <name>Loopback100</name>
      <description>Cree par NETCONF</description>
      <type xmlns:ianaift="urn:ietf:params:xml:ns:yang:iana-if-type">ianaift:softwareLoopback</type>
      <enabled>true</enabled>
      <ipv4 xmlns="urn:ietf:params:xml:ns:yang:ietf-ip">
        <address>
          <ip>10.100.0.1</ip>
          <netmask>255.255.255.255</netmask>
        </address>
      </ipv4>
    </interface>
  </interfaces>
</config>
"""


def main():
    utilisateur, mot_de_passe = identifiants()
    with manager.connect(host=ROUTEUR, port=830, username=utilisateur, password=mot_de_passe,
                         hostkey_verify=False, look_for_keys=False, allow_agent=False) as m:
        with m.locked(target="candidate"):
            m.discard_changes()
            reponse = m.edit_config(target="candidate", config=CONFIG)
            print("edit-config :", "ok" if reponse.ok else reponse)
            m.validate(source="candidate")
            m.commit()
            print("commit : ok")


if __name__ == "__main__":
    main()
