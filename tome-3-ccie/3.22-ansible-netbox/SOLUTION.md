# Solution · Lab 3.22 · Ansible piloté par NetBox

> Sorties abrégées, données à titre indicatif. Le projet complet est dans [`configs/solution/AUTO/netcorp-ansible/`](configs/solution/AUTO/netcorp-ansible/).

## Partie 1 : l'inventaire vient de NetBox

### Tâche 1

[`netbox.yml`](configs/solution/AUTO/netcorp-ansible/netbox.yml) et [`ansible.cfg`](configs/solution/AUTO/netcorp-ansible/ansible.cfg) (`inventory = netbox.yml`).

```
(venv) auto$ ansible-inventory --graph
@all:
  |--@ungrouped:
  |--@sites_siege:
  |  |--R1
  |--@sites_agence-2:
  |  |--R2
  |--@sites_agence-3:
  |  |--R3
  |  |--SW1
  |--@device_roles_routeur-agence:
  |  |--R2
  |  |--R3
  ...
(venv) auto$ ansible-inventory --host R3 -y
ansible_host: 10.255.0.3
ansible_network_os: cisco.ios.ios
administration: 10.0.99.0/24
banniere: Acces reserve au personnel autorise de NetCorp.
domaine: netcorp.lab
ntp:
- 10.255.0.1
syslog:
- 10.0.99.20
platforms:
- cisco-ios
...
```

`ansible_host` vient de l'**adresse principale** de l'équipement dans NetBox (sans le masque) : sans adresse principale, l'équipement est dans l'inventaire mais Ansible ne sait pas le joindre. Les noms de groupes contiennent des tirets (les *slugs*) : Ansible le signale, et les playbooks de ce lab s'appuient plutôt sur le rôle lu dans NetBox (`nb_role`, dans `group_vars/all/main.yml`) que sur les noms de groupes.

### Tâche 2

Le jeton est lu dans `NETBOX_TOKEN` : `netbox.yml` est versionné (lab 3.23), un jeton y serait publié avec le code. Pour l'inventaire et les recherches, un jeton en **lecture seule** suffit ; les playbooks qui écrivent dans NetBox (`05`, `06`) utilisent un jeton distinct, en écriture.

## Partie 2 : déployer depuis NetBox

### Tâche 3

```
(venv) auto$ ansible-playbook 02_standard.yml --check --diff
PLAY RECAP
R1   : ok=5  changed=0  skipped=1
R2   : ok=6  changed=0
R3   : ok=6  changed=0
SW1  : ok=6  changed=0
```

Rien ne change : le standard était déjà appliqué par le lab 2.39, et les données de NetBox sont les mêmes. C'est le résultat attendu d'une migration de source : **même état, autre origine**. R1 est lui-même le serveur NTP (`10.255.0.1`, son adresse principale) : la tâche est sautée (`when: ansible_host not in ntp`).

### Tâche 4

`merged` ajoute ou modifie ce qui est décrit, sans toucher au reste. `overridden` rend la configuration de **toutes** les interfaces de l'équipement identique à la liste fournie : sur R1, toute interface absente de la liste perdrait sa description ou son adresse, y compris une interface que NetBox ne connaîtrait pas encore. On ne passe à `overridden` (ou `replaced`) qu'une fois NetBox complet et le contrôle des écarts à zéro.

### Tâche 5

Sur SW1, `ios_vlans` crée les VLAN du site (10, 20, 99), `ios_l2_interfaces` configure les ports d'accès (mode `access` dans NetBox) et le *trunk* (mode `tagged`, VLAN natif et VLAN étiquetés). Seconde exécution : `changed=0`.

## Partie 3 : un changement, de bout en bout

### Tâche 6

```
(venv) auto$ ansible-playbook 05_demande_vlan30.yml
TASK [VLAN 30] ********** changed: [localhost]
TASK [Prefixe] ********** changed: [localhost]
TASK [Sous-interface de R3] ********** changed: [localhost]
TASK [Passerelle] ********** changed: [localhost]
TASK [Port de SW1 pour PC33, et VLAN 30 sur le trunk] ********** changed: [localhost] => (item=...)

(venv) auto$ ansible-playbook 03_interfaces.yml --limit R3 --check --diff
TASK [Sous-interfaces 802.1Q (encapsulation tiree du nom)]
--- before
+++ after
+interface Ethernet0/1.30
+ encapsulation dot1Q 30
TASK [Descriptions] changed: [R3]
TASK [Adresses IPv4] changed: [R3]

(venv) auto$ ansible-playbook 03_interfaces.yml 04_vlans.yml
```

Résultat sur les équipements : voir [R3](configs/solution/R3.cfg) et [SW1](configs/solution/SW1.cfg). PC33 joint sa passerelle et le cœur. Le flux est toujours le même : **demande → NetBox → prévisualisation → déploiement → contrôle**. Le *trunk* de SW1 n'a pas été modifié à la main : NetBox a reçu le VLAN 30 dans les VLAN étiquetés d'Ethernet0/0, et le playbook en a déduit la liste.

### Tâche 7

Zéro écart. Si R3 avait été configuré à la main avant NetBox, le contrôle aurait signalé `Ethernet0/1.30` comme interface non documentée : exactement la situation du lab 3.21.

## Partie 4 : dans l'autre sens, et plus loin

### Tâche 8

Le numéro de série et la version sont des **faits** constatés sur l'équipement, pas des intentions : NetBox les enregistre, il ne les décide pas. (À l'inverse, une adresse ou un VLAN est une décision, prise dans NetBox.) Les modules `netbox.netbox` s'exécutent sur AUTO (`delegate_to: localhost`) : ils parlent à l'API de NetBox, pas aux équipements.

### Tâche 9

La configuration générée de R3 contient le nom, les interfaces, les adresses, OSPF, le standard. Il manque ce que NetBox ne décrit pas encore : les pools DHCP de l'agence 3, les détails d'OSPF propres à un équipement, les comptes locaux (volontairement gérés hors de NetBox). Pour une génération complète, on ajoute ces données dans NetBox (contextes locaux, champs personnalisés, greffons) ; c'est l'étape qui permet ensuite d'analyser une configuration **avant** de la déployer (lab 3.23).

## Réponses aux questions d'entretien

1. Statique : simple, mais une copie de plus à tenir à jour. Dynamique : toujours à jour, mais dépend de la disponibilité de NetBox et de la qualité de ses données.
2. Les données JSON des contextes qui s'appliquent à l'équipement, fusionnées puis transformées en variables d'hôte de premier niveau.
3. `merged` : ajoute ou modifie ; `replaced` : remplace la configuration des objets cités ; `overridden` : remplace celle de tous les objets du type ; `deleted` : supprime.
4. Demande, enregistrement dans NetBox, prévisualisation, déploiement, contrôle (écarts et tests).
5. Les faits constatés : numéros de série, versions, état de fonctionnement, voisins découverts.
6. Pour pouvoir analyser, comparer et tester une configuration avant de la déployer ; il faut que la source de vérité contienne toutes les données qui la composent.
