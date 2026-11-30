# Solution · Lab 2.39 · Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence

> Le projet complet est dans [`configs/solution/ANSIBLE/netcorp-ansible/`](configs/solution/ANSIBLE/netcorp-ansible/). Sorties abrégées, données à titre indicatif.

## Partie 1 : le projet

### Tâche 1

```
$ ansible-inventory --graph
@all:
  |--@ungrouped:
  |--@routeurs:
  |  |--R1
  |  |--R2
  |  |--R3
  |--@switchs:
  |  |--SW1
```

### Tâche 2

```
$ cp group_vars/all/vault.yml.exemple group_vars/all/vault.yml
$ ansible-vault encrypt group_vars/all/vault.yml
New Vault password:
Encryption successful
$ head -2 group_vars/all/vault.yml
$ANSIBLE_VAULT;1.1;AES256
62313365396662343061393464336163383764373764613633653634306231386433626436623361
```

Le fichier ne contient plus qu'un bloc chiffré en AES-256 : il peut être versionné dans Git. On le lit avec `ansible-vault view`, on le modifie avec `ansible-vault edit` (déchiffré en mémoire, rechiffré à l'enregistrement). Convention : les variables du coffre-fort commencent par `vault_`, et `main.yml` les référence (`ansible_password: "{{ vault_mot_de_passe }}"`), pour qu'on voie quelles variables existent sans ouvrir le coffre.

### Tâche 3

```
$ ansible all -m cisco.ios.ios_command -a "commands='show clock'" --ask-vault-pass
R1 | SUCCESS => {"changed": false, "stdout": ["*15:41:07.117 CET Mon Nov 30 2026"]}
R2 | SUCCESS => ...
```

La connexion `network_cli` ouvre une session **SSH** et tape des commandes, comme un administrateur. Le code des modules s'exécute **sur le contrôleur** ; l'équipement n'a besoin que de SSH : c'est le modèle sans agent.

## Partie 2 : lire avant d'écrire

### Tâche 4

```
$ ansible-playbook 01_faits.yml --ask-vault-pass
TASK [Resume par equipement]
ok: [R1] => msg: 'R1 : R1, version 17.15.1, 4 interfaces L3'
ok: [R3] => msg: 'R3 : R3, version 17.15.1, 3 interfaces L3'
...
$ head faits/R3.json
{
    "l3_interfaces": [
        { "name": "Loopback0", "ipv4": [ { "address": "10.255.0.3/32" } ] },
        { "name": "Ethernet0/0", "ipv4": [ { "address": "10.0.13.2/30" } ] },
```

Le module renvoie directement des données structurées, normalisées par la collection : pas de TextFSM à gérer, et le même format quel que soit le modèle d'équipement IOS.

### Tâche 5

```
$ ansible-playbook 02_sauvegarde.yml --ask-vault-pass
changed: [R1]  ...
$ ls sauvegardes/
R1.cfg  R2.cfg  R3.cfg  SW1.cfg
```

## Partie 3 : l'agence 3

### Tâche 6

```
$ ansible-playbook 03_agence3.yml --limit SW1 --check --diff --ask-vault-pass
TASK [VLAN]
vlan 10
name UTILISATEURS
vlan 20
name IMPRIMANTES
changed: [SW1]
TASK [Liaison montante en trunk, VLAN 99 natif]
interface Ethernet0/0
switchport trunk encapsulation dot1q
switchport trunk native vlan 99
switchport trunk allowed vlan 10,20,99
switchport mode trunk
changed: [SW1]
```

La session d'administration de SW1 **passe par** `Ethernet0/0`. Si le port devenait un trunk dont le VLAN natif n'est pas 99, ou si `mode trunk` arrivait avant `native vlan 99`, le trafic d'administration serait étiqueté ou rejeté : SW1 deviendrait injoignable au milieu du *playbook*. Ici, R3 émet en non étiqueté sur `Ethernet0/1` : le VLAN natif 99 préserve l'accès. Bon réflexe : un `reload in 10` sur l'équipement avant ce genre de changement, annulé après vérification.

### Tâche 7

```
$ ansible-playbook 03_agence3.yml --ask-vault-pass
PLAY RECAP
R3   : ok=4  changed=4  unreachable=0  failed=0
SW1  : ok=4  changed=4  unreachable=0  failed=0

PC31> ip dhcp
DDORA IP 10.3.10.1/24 GW 10.3.10.254
PC32> ip dhcp
DDORA IP 10.3.20.1/24 GW 10.3.20.254
```

Les nouveaux réseaux sont annoncés en OSPF sans rien ajouter : la commande `network 10.0.0.0 0.255.255.255 area 0` de R3 les couvre déjà.

### Tâche 8

```
PLAY RECAP
R3   : ok=4  changed=0  unreachable=0  failed=0
SW1  : ok=4  changed=0  unreachable=0  failed=0
```

**Idempotence** : appliquer une fois ou dix fois donne le même résultat ; un deuxième passage ne change rien et le dit (`changed=0`). On peut donc relancer un *playbook* sans crainte (après une panne, en planification régulière), et `changed` devient un **détecteur de dérive** : si quelqu'un a modifié un équipement à la main, le passage suivant le signale et le corrige.

## Partie 4 : le standard et la vérification

### Tâche 9

```
$ ansible-playbook 04_standard.yml --check --diff --ask-vault-pass
TASK [standard : Banniere de connexion]
--- before
+++ after
@@ -0,0 +1 @@
+Acces reserve au personnel autorise de NetCorp.
changed: [R2]
ok: [R1]
ok: [R3]
ok: [SW1]

$ ansible-playbook 04_standard.yml --ask-vault-pass        (puis une deuxième fois)
PLAY RECAP
R1  : ok=5  changed=0
R2  : ok=5  changed=0
...
```

`--check` exécute le *playbook* en simulation, `--diff` affiche ce qui changerait. Seule la bannière de R2 (supprimée à la main) est concernée : le reste du parc est déjà conforme depuis le lab 2.37.

### Tâche 10

```
$ ansible-playbook 05_verification.yml --ask-vault-pass
TASK [Nombre de voisins FULL conforme]
ok: [R1] => msg: 'R1 : 2 voisin(s) FULL'
ok: [R2] => msg: 'R2 : 1 voisin(s) FULL'
ok: [R3] => msg: 'R3 : 1 voisin(s) FULL'
TASK [Ping du coeur depuis chaque passerelle]
ok: [R3] => (item={'vlan': 10, ...})
ok: [R3] => (item={'vlan': 20, ...})
```

### Tâche 11

| Outil | Agent | Modèle | Langage |
|---|---|---|---|
| **Ansible** | Non (SSH, API) | *Push* depuis un contrôleur | YAML (+ Jinja2), modules en Python |
| **Puppet** | Oui | *Pull* : l'agent interroge le serveur | DSL déclaratif propre |
| **Chef** | Oui | *Pull* | Ruby (recettes) |
| **SaltStack** | Oui (*minions*), ou sans agent (*salt-ssh*) | *Push* par bus de messages | YAML (+ Jinja2) |

Dans le réseau, on ne peut généralement pas installer d'agent sur les équipements, et SSH est partout : Ansible fonctionne immédiatement, sur tous les fabricants, avec une courbe d'apprentissage douce. AWX ou Ansible Automation Platform ajoutent une interface web, la gestion des droits (qui peut lancer quel *playbook* sur quels équipements), un coffre-fort des identifiants, la planification, l'historique des exécutions et une API pour déclencher des *playbooks* depuis d'autres outils.

## Réponses aux questions d'entretien

1. Inventaire : la liste des équipements et leurs groupes. *Playbook* : un fichier YAML qui associe des groupes d'équipements à des tâches. Tâche : un appel de module avec ses paramètres. Module : le code qui réalise une action. Rôle : un ensemble réutilisable de tâches, de modèles et de variables.
2. Parce qu'il n'installe rien sur les équipements gérés : il s'y connecte avec les accès existants (SSH, API).
3. La propriété d'une opération qui donne le même résultat qu'on l'exécute une ou plusieurs fois.
4. `merged` : ajoute ou modifie sans rien retirer. `replaced` : remplace la configuration des éléments cités. `overridden` : la configuration devient exactement celle fournie, tout le reste est supprimé. `deleted` : supprime la configuration des éléments cités.
5. Ansible Vault (ou un coffre-fort externe comme HashiCorp Vault), des variables préfixées, jamais de secret en clair dans Git.
6. `--check --diff`, `--limit` sur un équipement de test, un lab (EVE-NG), puis une montée progressive ; et des vérifications automatiques après chaque exécution.
