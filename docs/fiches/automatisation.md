# Fiche · Automatisation (Python, Ansible, NETCONF/RESTCONF, télémétrie)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Trois niveaux : **CLI pilotée** (Netmiko, pyATS/Genie, Ansible `ios_command`/`ios_config`), **API à modèle** (NETCONF sur SSH 830 avec XML, RESTCONF sur HTTPS avec JSON/XML, gNMI sur gRPC ; modèles **YANG** natifs Cisco-IOS-XE-*, OpenConfig, IETF), **source de vérité + pipeline** (NetBox, Git, CI avec Batfish/pyATS, déploiement).
- Activation IOS XE : `netconf-yang`, `restconf` + `ip http secure-server`, utilisateur **privilège 15** + `aaa authorization exec default local`, `gnxi`/`gnmi-yang` pour gNMI ; `netconf-yang feature candidate-datastore` pour le *candidate*.
- NETCONF : opérations `get`, `get-config`, `edit-config` (sur `running` ou `candidate` puis `commit`), `lock`, filtres XML par sous-arbre ; `ncclient` en Python. RESTCONF : `GET/PUT/PATCH/POST/DELETE` sur `https://R1/restconf/data/Cisco-IOS-XE-native:native/...`, en-têtes `Accept: application/yang-data+json`.
- Formats : **JSON** (API, strict), **YAML** (Ansible, lisible, indentation), **XML** (NETCONF), **Jinja2** (gabarits). `yes/no/on/off` en YAML = booléens : mettre des guillemets.
- **Ansible** : inventaire (groupes, `group_vars`, `host_vars`), modules `cisco.ios.ios_*` (préférer les modules de **ressources** `ios_vlans`, `ios_interfaces`, `ios_ospfv2` avec `state: merged/replaced/overridden`), `ansible-vault` pour les secrets, `--check --diff` avant d'appliquer, idempotence (second passage = `ok`, pas `changed`), `ansible_network_os: cisco.ios.ios`, `ansible_connection: network_cli` ou `netconf`.
- **Python/Netmiko** : `ConnectHandler(device_type="cisco_xe", ...)`, `send_command` (avec `use_textfsm=True` pour des dictionnaires), `send_config_set`, `save_config` ; gestion des exceptions (timeouts, auth) ; concurrence avec `ThreadPoolExecutor` ; jamais de secret en dur : `os.environ`, `getpass`.
- **pyATS/Genie** : *testbed* YAML, `learn ospf`, `parse "show ip route"`, `genie diff` avant/après : la recette automatisée. **Batfish** : analyse hors ligne des configurations (ACL, routage) en CI.
- **Télémétrie** : MDT par abonnement (*dial-out* `telemetry ietf subscription`, *dial-in* gNMI subscribe), chemins XPath, collecteurs Telegraf → InfluxDB → Grafana ; remplace le polling SNMP.
- **EEM** : applets déclenchés par Syslog, track, timer, CLI ; actions CLI, mail, script Tcl/Python (**Guest Shell** : conteneur Linux sur IOS XE, `guestshell enable`, `app-hosting`).
- Hygiène : dépôt Git, revue, `.gitignore` des secrets, environnement virtuel Python, versions épinglées, test en lab avant production, journaliser ce que le script change.

## Extraits

```yaml
# inventaire Ansible (hosts.yml)
all:
  children:
    routeurs:
      hosts:
        R1: {ansible_host: 10.10.99.1}
      vars:
        ansible_network_os: cisco.ios.ios
        ansible_connection: ansible.netcommon.network_cli
        ansible_user: "{{ lookup('env', 'RESEAU_USER') }}"
        ansible_password: "{{ lookup('env', 'RESEAU_PASS') }}"
```

```yaml
# tâche idempotente
- name: VLAN de référence
  cisco.ios.ios_vlans:
    config:
      - {vlan_id: 10, name: UTILISATEURS}
      - {vlan_id: 20, name: VOIX}
    state: merged
```

```python
# Netmiko minimal
from netmiko import ConnectHandler
import os
r1 = {"device_type": "cisco_xe", "host": "10.10.99.1",
      "username": os.environ["RESEAU_USER"], "password": os.environ["RESEAU_PASS"]}
with ConnectHandler(**r1) as c:
    voisins = c.send_command("show ip ospf neighbor", use_textfsm=True)
    for v in voisins:
        print(v["neighbor_id"], v["state"])
```

```
# RESTCONF
curl -k -u admin:$RESEAU_PASS -H "Accept: application/yang-data+json" \
  https://10.10.99.1/restconf/data/ietf-interfaces:interfaces/interface=Loopback0
```

## Vérifier

| Commande / action | Bon signe |
|---|---|
| `show netconf-yang sessions` / `show netconf-yang statistics` | sessions établies, RPC sans erreur |
| `show restconf-yang`… (`show platform software yang-management process`) | processus `Running` (confd, nesd, syncfd, …) |
| `ssh -p 830 admin@R1 -s netconf` | bannière `<hello>` avec les capacités |
| `ansible-playbook site.yml --check --diff` | diff lisible, puis `changed=0` au second passage réel |
| `ansible-inventory --graph` / `ansible all -m ping` (ou `ios_facts`) | hôtes joignables |
| `pyats learn ospf --testbed-file tb.yaml --output avant/` puis `genie diff avant/ apres/` | diff vide ou attendu |
| `show telemetry ietf subscription all` / `… receiver` | `Valid`, connexion `Connected` |
| `show event manager policy registered` / `debug event manager action cli` | applet enregistré, actions exécutées |
| `show app-hosting list` / `guestshell run python3 -V` | Guest Shell `RUNNING` |

## Dépanner en cinq questions

1. **401/403 ou refus NETCONF ?** Utilisateur sans privilège 15, `aaa authorization exec` manquant, `ip http secure-server` absent (RESTCONF), ACL sur VTY/HTTP.
2. **`changed` à chaque passage ?** Commande non idempotente (`ios_command`), différence de casse/abréviation entre YAML et running-config, ordre des lignes ; passe aux modules de ressources.
3. **Script qui pend ?** Prompt inattendu (question `[confirm]`, pagination sans `terminal length 0`), `expect_string` manquant, timeouts.
4. **Erreur YANG `unknown element` ?** Mauvais modèle/version, chemin erroné : récupère le schéma (`get-schema`) ou regarde `show yang module` ; teste d'abord un `GET`.
5. **Télémétrie sans données ?** XPath invalide (vérifie avec `show telemetry ietf subscription N detail`), collecteur non joignable depuis la bonne VRF, encodage (`kvgpb`) différent côté Telegraf.

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [0.04 · Linux pour l'ingénieur réseau](../../tome-0-fondations/0.04-linux-reseau/)
- [1.20 · Gestion du réseau : JSON, API REST et Ansible](../../tome-1-ccna/1.20-automatisation/)
- [2.37 · Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](../../tome-2-ccnp/2.37-python-netmiko/)
- [2.38 · NETCONF, RESTCONF et YANG](../../tome-2-ccnp/2.38-netconf-restconf-yang/)
- [2.39 · Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence](../../tome-2-ccnp/2.39-ansible/)
- [2.40 · Automatisation embarquée : EEM, Guest Shell et télémétrie](../../tome-2-ccnp/2.40-eem-guestshell-telemetrie/)
- [M.01 · Documenter un réseau : schémas, plans d'adressage, NetBox](../../parcours-metier/m01-documenter-un-reseau/)
- [3.14 · SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](../../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/)
- [3.21 · NetBox, source de vérité du réseau](../../tome-3-ccie/3.21-netbox-source-de-verite/)
- [3.22 · Ansible piloté par NetBox](../../tome-3-ccie/3.22-ansible-netbox/)
- [3.23 · Intégration continue réseau : Git, Batfish et pyATS](../../tome-3-ccie/3.23-ci-reseau/)
- [3.24 · Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana](../../tome-3-ccie/3.24-telemetrie-gnmi/)
- [3.25 · Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle](../../tome-3-ccie/3.25-netconf-restconf-echelle/)
- [3.26 · Supervision : LibreNMS, SNMPv3, Syslog et alertes](../../tome-3-ccie/3.26-supervision-librenms/)
<!-- labgen:fiche-labs:end -->
