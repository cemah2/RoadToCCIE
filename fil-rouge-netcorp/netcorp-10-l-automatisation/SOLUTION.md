# Solution · NetCorp 10 · L'automatisation et l'épreuve finale

Configurations complètes : [`configs/solution/`](configs/solution/) ; plateforme : [`configs/solution/PAR-SUP1/automatisation/`](configs/solution/PAR-SUP1/automatisation/) (données NetBox, projet Ansible, Telegraf et Grafana).

> Sorties abrégées, données à titre indicatif.

## A. La plateforme d'automatisation

### A1 : NetBox

Les données sont dans [`netcorp-nc10.yaml`](configs/solution/PAR-SUP1/automatisation/netbox/donnees/netcorp-nc10.yaml), chargées par le script idempotent du lab 3.21 ([`peupler_netbox.py`](configs/solution/PAR-SUP1/automatisation/netbox/peupler_netbox.py)) :

```
(venv) par-sup1$ python3 netbox/peupler_netbox.py --fichier netbox/donnees/netcorp-nc10.yaml
...
Bilan : 54 cree(s), 0 modifie(s), 0 inchange(s)
(venv) par-sup1$ python3 netbox/peupler_netbox.py --fichier netbox/donnees/netcorp-nc10.yaml
Bilan : 0 cree(s), 0 modifie(s), 54 inchange(s)
```

Le contexte `supervision-netcorp` porte ce qui est **commun** (serveurs de journaux, destination SNMP, utilisateur, bannière) ; ce qui est propre à un routeur (adresse, site, rôle) est dans ses objets. Le mot de passe SNMP n'est pas dans NetBox : il est dans le coffre-fort d'Ansible.

### A2 : Ansible

[`supervision.yml`](configs/solution/PAR-SUP1/automatisation/ansible/supervision.yml) :

```
(venv) par-sup1$ ansible-playbook supervision.yml --ask-vault-pass
PLAY RECAP
BDX-RTR1  : ok=8  changed=5  ...
LIL-RTR1  : ok=8  changed=5
LYO-RTR1  : ok=9  changed=6
NTE-RTR1  : ok=8  changed=5
PAR-RTR1  : ok=9  changed=1
PAR-RTR2  : ok=9  changed=1
(venv) par-sup1$ ansible-playbook supervision.yml --ask-vault-pass
PLAY RECAP
BDX-RTR1  : ok=7  changed=0  skipped=1
...
```

Paris avait déjà presque tout (NetCorp 08) : seule la CoPP change (SNMP dans `COPP-GESTION`, déjà présent sur PAR-RTR1 et PAR-RTR2, ajouté sur LYO-RTR1). L'utilisateur SNMPv3 n'est créé que s'il manque (`show snmp user`) : sinon `ios_config`, qui compare avec `show running-config`, le pousserait à chaque passage et le playbook ne serait jamais idempotent. `no_log` évite d'afficher le mot de passe.

[`conformite.yml`](configs/solution/PAR-SUP1/automatisation/ansible/conformite.yml) écrit `rapports/conformite.md` :

```
| Routeur | ssh_version_2 | pas_de_telnet | acces_restreint | banniere | journaux | snmp_v3_seulement |
|---|---|---|---|---|---|---|
| BDX-RTR1 | oui | oui | oui | oui | oui | oui |
...
```

Avant `supervision.yml`, la règle `journaux` est à **NON** pour Lyon et les agences (un seul serveur de journaux) : le contrôle de conformité mesure aussi l'avancement d'un déploiement.

### A3 : le tableau du WAN

[`telegraf.conf`](configs/solution/PAR-SUP1/automatisation/telemetrie/telegraf.conf) interroge les six routeurs en SNMPv3 toutes les 30 secondes, avec des OID numériques (aucune MIB à installer) : nom du routeur, nom et description des interfaces en étiquettes, compteurs 64 bits et état en champs. Le tableau [`netcorp-wan.json`](configs/solution/PAR-SUP1/automatisation/telemetrie/grafana/tableaux/netcorp-wan.json) ne retient que les interfaces dont la description contient `MPLS`, `Internet`, `Liaison` ou `DMVPN` : c'est la **description**, tenue à jour par la source de vérité, qui fait le tri. Les routeurs IOL ne parlent pas gNMI : c'est le choix réaliste pour un parc hétérogène, la télémétrie en flux (lab 3.24) venant avec le renouvellement des équipements.

## B. L'épreuve de dépannage

### B1 : Bordeaux vers Lyon passe par Paris

**Cause** : sur BDX-RTR1, la ligne `seq 5 permit 10.1.0.0/16` manque dans `PL-DE-TRANSITNET`. Bordeaux refuse la route de Lyon apprise par le MPLS et suit le résumé EIGRP `10.0.0.0/8` des hubs : DMVPN vers Paris, puis MPLS vers Lyon.

```
BDX-RTR1# show ip route 10.1.10.254
Routing entry for 10.0.0.0/8
  Known via "eigrp 100", distance 90 ...
BDX-RTR1(config)# ip prefix-list PL-DE-TRANSITNET seq 5 permit 10.1.0.0/16
BDX-RTR1# clear ip bgp 172.21.3.1 soft in
```

### B2 : une liaison du datacenter ne transporte plus rien

**Cause** : PAR-LEAF1 Ethernet1/8 a une MTU de 9216, PAR-CORE2 e1/1 de 1500. Les paquets DBD d'OSPF annoncent la MTU : les voisins restent bloqués en `EXSTART`/`EXCHANGE`, et tout le trafic passe par l'autre liaison.

```
PAR-LEAF1# show ip ospf neighbors vrf PROD
 10.2.255.3   1 EXSTART/ -   00:00:31 10.2.250.45  Eth1/8
PAR-LEAF1(config)# interface Ethernet1/8
PAR-LEAF1(config-if)# no mtu
```

La MTU de 9216 ne concerne que l'*underlay* VXLAN (NetCorp 08). On ne contourne **pas** avec `ip ospf mtu-ignore` : les gros paquets seraient perdus en silence sur ce lien.

### B3 : Nantes n'obtient plus d'adresse

**Cause** : `ip dhcp excluded-address 10.13.20.1 10.13.20.254` exclut tout le réseau : le serveur DHCP de NTE-RTR1 n'a plus aucune adresse à donner (`show ip dhcp pool` : 0 adresse libre, compteurs de requêtes sans réponse dans `show ip dhcp server statistics`).

```
NTE-RTR1(config)# no ip dhcp excluded-address 10.13.20.1 10.13.20.254
NTE-RTR1(config)# ip dhcp excluded-address 10.13.20.200 10.13.20.254
```

### B4 : la sonde externe ne joint plus le serveur web

**Cause** : sur PAR-FW1, l'entrée `access-list OUTSIDE-IN extended permit icmp any object SRV-WEB echo` a disparu : le web passe (TCP 80 et 443 autorisés), l'ICMP tombe sur le `deny ip any any log` final. `show access-list OUTSIDE-IN` montre le compteur de la dernière ligne qui augmente à chaque sonde.

```
PAR-FW1(config)# access-list OUTSIDE-IN line 2 extended permit icmp any object SRV-WEB echo
```

L'entrée doit être **avant** le `deny` final : sans numéro de ligne, elle serait ajoutée après et n'aurait aucun effet.

### B5 : les invités de Lille n'ont plus Internet

**Cause** : `ip nat inside` manque sur LIL-RTR1 Ethernet0/2 (VRF `INVITES`). La traduction `ip nat inside source list NAT-INVITES … vrf INVITES overload` ne s'applique qu'au trafic entré par une interface `inside` : les paquets des invités partent vers ISP2 avec une adresse privée, et les réponses ne reviennent jamais.

```
LIL-RTR1(config)# interface Ethernet0/2
LIL-RTR1(config-if)# ip nat inside
```

## C. Documentation

Exemple de procédure d'exploitation, « ajouter une agence » : créer le site et le routeur dans NetBox (données YAML puis chargement, ou interface) ; vérifier son adresse principale ; `ansible-playbook supervision.yml --limit <routeur> --check --diff`, puis sans `--check` ; `conformite.yml` ; ajouter la loopback dans `agents` de Telegraf (ou générer cette liste depuis NetBox) ; commit. Pour changer un serveur de journaux : modifier le contexte dans NetBox, rejouer `supervision.yml` (ajout), puis retirer l'ancien serveur (une tâche `no logging host` à ajouter au playbook).

## Et après ?

NetCorp a parcouru tout le programme : du premier bureau de Lyon (NetCorp 01) à un réseau multisite, sécurisé, à deux opérateurs, avec datacenter, WAN MPLS et plateforme d'automatisation. Le Tome 4 ([feuille de route](../../docs/roadmap.md#tome-4--objectif-ccie)) reprend tout cela sous la forme d'approfondissements et d'épreuves complètes de style CCIE.
