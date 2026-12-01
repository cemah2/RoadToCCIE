# Lab 1.20 · Gestion du réseau : JSON, API REST et Ansible

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h 30 |
| **Blueprint** | CCNA v2.0 : 5.3 (approches de gestion : traditionnelle, contrôleur, API), 5.5 (Ansible) |
| **Prérequis** | Labs 0.04 et 1.10 |
| **Technologies** | Plans de contrôle, de données et de gestion, contrôleurs et API *northbound* / *southbound*, JSON et YAML, REST (verbes HTTP, codes de retour), modèles YANG, RESTCONF, `curl` et `jq`, Ansible (inventaire, variables, playbooks, modules `ios_*`, idempotence, mode vérification) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Plans de contrôle · de données et de gestion · contrôleurs et API *northbound* / *southbound* · JSON et YAML · REST (verbes HTTP, codes de retour) · modèles YANG · RESTCONF · `curl` et `jq` · Ansible (inventaire, variables, playbooks, modules `ios_*`, idempotence, mode vérification)
> - **Points du blueprint** : CCNA v2.0 : 5.3 (approches de gestion : traditionnelle, contrôleur, API), 5.5 (Ansible)
> - **Avant de commencer** : Labs 0.04 et 1.10
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 15 · P2 ≈ 40 min · P3 ≈ 1 h 35 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Chaque modification chez NetCorp se fait à la main, équipement par équipement : trois routeurs, ça va ; trente, c'est une journée de travail et autant d'occasions d'erreur. Tu vas découvrir les deux grands outils de l'automatisation réseau : les **API** des équipements, qui échangent des données structurées en JSON, et **Ansible**, qui applique la même configuration à tout un parc et ne modifie que ce qui doit l'être.

## Objectifs

- Distinguer gestion traditionnelle, gestion par contrôleur et gestion par API.
- Lire et écrire du JSON et du YAML.
- Interroger et modifier un équipement par RESTCONF, et interpréter les codes HTTP.
- Organiser un projet Ansible : inventaire, variables, playbooks.
- Collecter des informations, lancer des vérifications et pousser une configuration avec Ansible.
- Comprendre l'idempotence et prévisualiser une modification avant de l'appliquer.

## Topologie

![Topologie du lab 1.20](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 1 × Catalyst 8000V 17.9.4a, 1 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15  
**RAM estimée** : ~6.6 Go · Fichier EVE : [`eve/Lab-1-20-Automatisation.zip`](eve/Lab-1-20-Automatisation.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `192.168.100.10/24` | R1 Gi1 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | GigabitEthernet1 | `192.168.100.254/24` | LNX1 e0 |
| **R1** | GigabitEthernet2 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R2** | Ethernet0/0 | `192.168.2.254/24` | SW1 e0/0 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 Gi2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **SW1** | Ethernet0/0 | - | R2 e0/0 |
| **SW1** | Vlan1 | `192.168.2.253/24` | Management |
<!-- labgen:addressing:end -->

**Identifiants** sur les trois équipements : `admin` / `Cisco!Lab`, niveau 15, SSH activé.

## Mise en place

1. Importe `eve/Lab-1-20-Automatisation.zip` et démarre tous les nœuds. R1 est un **Catalyst 8000V** : compte 3 à 5 minutes de démarrage.
2. Les clés SSH sont générées au démarrage. Vérifie avec `show ip ssh` sur chaque équipement. Si SSH est désactivé, tape `crypto key generate rsa modulus 2048` en mode configuration.
3. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : réseau, Ansible, `curl` et `jq`. Vérifie que LNX1 joint les trois équipements en SSH (`ssh admin@192.168.100.254`, `10.255.0.2`, `192.168.2.253`).

## Tâches

### Partie 1 : notions (papier)

**Tâche 1.** Un routeur a trois « plans ». Associe chacun de ces éléments à son plan (données, contrôle, gestion) : une adjacence OSPF, le transfert d'un paquet utilisateur, une session SSH, une requête SNMP, la table ARP, la mise à jour de la table de routage.

**Tâche 2.** Dans une architecture à **contrôleur** (Catalyst Center, SD-WAN, SD-Access…), qu'est-ce qu'une API *northbound* et une API *southbound* ? Donne un exemple de chacune. Quels avantages apporte le contrôleur par rapport à la gestion équipement par équipement ?

**Tâche 3.** Voici une réponse en JSON. Indique le type de chaque valeur (objet, tableau, chaîne, nombre, booléen), puis écris le même contenu en YAML.

```json
{
  "interface": [
    { "name": "GigabitEthernet1", "enabled": true,  "mtu": 1500, "ipv4": ["192.168.100.254/24"] },
    { "name": "GigabitEthernet2", "enabled": false, "mtu": 1500, "ipv4": [] }
  ]
}
```

**Tâche 4.** Associe les opérations CRUD (*Create, Read, Update, Delete*) aux verbes HTTP. Que signifient les codes 200, 201, 204, 400, 401, 404 et 500 ?

### Partie 2 : RESTCONF

**Tâche 5.** Sur R1, active RESTCONF (serveur HTTPS, authentification locale, service RESTCONF).

**Tâche 6.** Depuis LNX1, avec `curl` :
1. lis le nom d'hôte de R1 avec le modèle natif Cisco (`Cisco-IOS-XE-native:native/hostname`) ;
2. lis toutes les interfaces avec le modèle standard `ietf-interfaces`, puis n'affiche que les noms et descriptions grâce à `jq` ;
3. modifie la description de `GigabitEthernet2` avec un **PATCH**. Quel code HTTP reçois-tu ? Vérifie le résultat dans la CLI de R1 ;
4. demande l'interface `GigabitEthernet9`, qui n'existe pas : quel code HTTP ?

### Partie 3 : Ansible

**Tâche 7.** Dans `~/ansible`, crée :
- `ansible.cfg` : inventaire par défaut, pas de vérification des clés d'hôtes SSH ;
- `inventaire.ini` : un groupe `routeurs` (R1, R2), un groupe `switchs` (SW1), un groupe parent `reseau`, et les variables de connexion (`network_cli`, `ios`, identifiants).

Teste avec `ansible reseau -m ios_command -a "commands='show clock'"`.

**Tâche 8.** Écris le playbook `01-inventaire.yml` qui collecte les informations de base de chaque équipement (`ios_facts`) et affiche son modèle et sa version.

**Tâche 9.** Écris `02-verifications.yml` qui lance `show ip interface brief` partout, affiche le résultat, et vérifie que la Loopback0 est active sur les routeurs (et seulement sur eux).

**Tâche 10.** Écris `03-socle.yml` qui applique à tout le parc : serveur NTP et serveur Syslog `192.168.100.10`, niveau `informational`, horodatage à la milliseconde, bannière de connexion, sauvegarde de la configuration seulement si elle a changé. Lance-le d'abord en mode **vérification** (`--check --diff`), puis pour de bon, puis une **seconde fois** : que constates-tu dans le récapitulatif (`changed`) ?

**Tâche 11.** Place les descriptions des interfaces de chaque équipement dans des fichiers de variables (`host_vars/R1.yml`…), puis écris `04-descriptions.yml` qui les applique avec une boucle. Modifie à la main la description d'une interface de R2 et relance le playbook : que se passe-t-il ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Automatisation** ([fiche](../../docs/fiches/automatisation.md))
>   - RESTCONF/NETCONF exigent `ip http secure-server`, `restconf` / `netconf-yang`, un utilisateur **privilège 15** et `aaa authorization exec default local` : l'authentification seule donne un 401 ou un 403 sans détail.
>   - Un *playbook* qui réapplique une configuration n'est idempotent que s'il compare l'état : `ios_config` avec `lines` est idempotent, `ios_command` ne l'est jamais ; `changed` à chaque passage = quelque chose cloche (souvent l'ordre ou les abréviations IOS).
>   - Netmiko : `send_config_set` ne fait pas de `write memory` ; et une commande qui pose une question (`crypto key generate`, `reload`) bloque la lecture sans `expect_string`.
>   - Ne mets **jamais** un secret dans le dépôt : `ansible-vault`, variables d'environnement, `.env` ignoré par Git. Un mot de passe de lab commité sera copié un jour dans une prod.
>   - JSON n'accepte ni commentaires ni virgule finale ; YAML est sensible à l'indentation et `yes`/`no`/`on` sont des booléens (`description: yes` devient `True`) : guillemets dès qu'il y a un doute.
>   - Sur IOS XE, le modèle YANG natif (`Cisco-IOS-XE-native`) change entre versions : un script écrit pour 17.3 peut casser en 17.9 ; valide avec `yang-explorer`/`pyang` et préfère OpenConfig quand il couvre le besoin.
>   - EEM : un applet déclenché par Syslog qui génère lui-même un message Syslog correspondant boucle ; et `action … cli command` a besoin de `enable` puis `configure terminal` explicites.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `curl … /native/hostname` | `{"Cisco-IOS-XE-native:hostname": "R1"}` |
| PATCH de la description | `HTTP 204`, description visible dans `show interfaces description` |
| Interface inexistante | `HTTP 404` |
| `ansible-playbook 01-inventaire.yml` | Trois lignes : modèle et version de R1, R2 et SW1 |
| `ansible-playbook 03-socle.yml` (1ʳᵉ fois) | `changed=2` ou plus sur chaque équipement |
| `ansible-playbook 03-socle.yml` (2ᵉ fois) | `changed=0` partout |
| `04-descriptions.yml` après une modification manuelle | `changed=1` sur R2 seulement, description rétablie |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `curl … /native/hostname` → `{"Cisco-IOS-XE-native:hostname": "R1"}`
> - [ ] PATCH de la description → `HTTP 204`, description visible dans `show interfaces description`
> - [ ] Interface inexistante → `HTTP 404`
> - [ ] `ansible-playbook 01-inventaire.yml` → Trois lignes : modèle et version de R1, R2 et SW1
> - [ ] `ansible-playbook 03-socle.yml` (1ʳᵉ fois) → `changed=2` ou plus sur chaque équipement
> - [ ] `ansible-playbook 03-socle.yml` (2ᵉ fois) → `changed=0` partout
> - [ ] `04-descriptions.yml` après une modification manuelle → `changed=1` sur R2 seulement, description rétablie
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Plans de contrôle · de données et de gestion · contrôleurs et API *northbound* / *southbound* · JSON et YAML · REST (verbes HTTP, codes de retour) · modèles YANG · RESTCONF · `curl` et `jq` · Ansible (inventaire, variables, playbooks, modules `ios_*`, idempotence, mode vérification).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : trois commandes</summary>

`ip http secure-server`, `ip http authentication local`, `restconf`. RESTCONF utilise HTTPS (port 443) et les comptes locaux de niveau 15.
</details>

<details>
<summary>Tâche 6 : en-têtes HTTP de RESTCONF</summary>

`-H "Accept: application/yang-data+json"` pour recevoir du JSON, et `-H "Content-Type: application/yang-data+json"` pour en envoyer. `-k` accepte le certificat autosigné du routeur. Mets le mot de passe entre apostrophes à cause du `!`. Exemples complets : [`restconf.sh`](configs/solution/LNX1/restconf.sh).
</details>

<details>
<summary>Tâche 7 : variables de connexion</summary>

```
[reseau:vars]
ansible_connection=network_cli
ansible_network_os=ios
ansible_user=admin
ansible_password=Cisco!Lab
```
Le projet complet est dans [`configs/solution/LNX1/ansible/`](configs/solution/LNX1/ansible/).
</details>

<details>
<summary>Tâche 9 : conditions et attentes</summary>

`when: "'routeurs' in group_names"` limite une tâche à un groupe. Le paramètre `wait_for` du module `ios_command` fait échouer la tâche si la sortie ne contient pas le texte attendu.
</details>

## Pour aller plus loin

- Remplace le mot de passe en clair de l'inventaire par un coffre chiffré (`ansible-vault`).
- Interroge R1 en **NETCONF** (`netconf-yang`, port 830) avec la bibliothèque Python `ncclient`.
- Écris un script Python qui utilise **Netmiko** pour sauvegarder la configuration de tous les équipements (lab 2.37).
- Versionne ton projet Ansible avec Git, et relis le diff de chaque modification avant de l'appliquer.

## Questions d'entretien

1. Quelle est la différence entre le plan de contrôle et le plan de données ?
2. Qu'est-ce qu'une API REST ? Quels formats de données utilise-t-elle ?
3. Que signifie « Ansible est idempotent » ? Pourquoi est-ce important ?
4. Ansible a-t-il besoin d'un agent sur les équipements réseau ? Comment s'y connecte-t-il ?
5. Quelle est la différence entre RESTCONF et NETCONF ?
6. Quels sont les risques de l'automatisation, et comment les limiter ?

## Solution

[SOLUTION.md](SOLUTION.md), le [projet Ansible](configs/solution/LNX1/ansible/), les [requêtes RESTCONF](configs/solution/LNX1/restconf.sh) et les configurations finales de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [SW1](configs/solution/SW1.cfg).
