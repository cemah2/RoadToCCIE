# Lab 3.21 · NetBox, source de vérité du réseau

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 6.7 (outils d'automatisation) ; hors CCIE EI : automatisation (DEVCOR, ENAUTO) |
| **Prérequis** | Labs 2.37 (Python), 2.39 (Ansible) : même réseau, dans l'état final du lab 2.39 |
| **Technologies** | NetBox (déployé avec Docker), modèle de données DCIM et IPAM (sites, fabricants, types et gabarits, rôles, plateformes, équipements, interfaces, câbles, VLAN, préfixes, adresses), API REST et jetons, `pynetbox`, chargement idempotent depuis YAML, contextes de configuration, contrôle des écarts entre la source de vérité et le réseau |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : NetBox (déployé avec Docker) · modèle de données DCIM et IPAM (sites, fabricants, types et gabarits, rôles, plateformes, équipements, interfaces, câbles, VLAN, préfixes, adresses) · API REST et jetons · `pynetbox` · chargement idempotent depuis YAML · contextes de configuration · contrôle des écarts entre la source de vérité et le réseau
> - **Points du blueprint** : ENCOR v1.2 6.7 (outils d'automatisation) ; hors CCIE EI : automatisation (DEVCOR, ENAUTO)
> - **Avant de commencer** : Labs 2.37 (Python), 2.39 (Ansible) : même réseau, dans l'état final du lab 2.39
> - **Au programme** : 9 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 1 h 20 · P3 ≈ 25 min · P4 ≈ 1 h 20 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le réseau de l'équipe automatisation est décrit… dans les configurations elles-mêmes, dans un tableur et dans la tête de deux personnes. Chaque script du lab 2.37 et chaque inventaire Ansible du lab 2.39 contient sa propre copie des adresses. Avant d'automatiser davantage, NetCorp veut une **source de vérité** : un endroit unique qui décrit le réseau tel qu'il **doit** être, d'où les outils tirent leurs données (lab 3.22) et contre lequel on contrôle le réseau réel.

Le choix s'est porté sur **NetBox**, installé sur la plateforme AUTO.

## Objectifs

- Déployer NetBox et comprendre son modèle de données.
- Décrire le réseau à la main, puis par l'API et par un script idempotent.
- Rattacher des données de configuration communes (contextes) aux équipements.
- Détecter les écarts entre la source de vérité et le réseau, et décider qui a raison.

## Topologie

![Topologie du lab 3.21](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Ubuntu Server 24.04, 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-3-21-NetBox.zip`](eve/Lab-3-21-NetBox.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **AUTO** | e0 | `10.0.99.20/24` | R1 e0/0 |
| **AUTO** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `10.0.99.254/24` | AUTO e0 |
| **R1** | Ethernet0/1 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/2 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Administration |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Administration |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/2 |
| **R3** | Ethernet0/1 | `10.3.99.254/24` | SW1 e0/0 |
| **R3** | Ethernet0/1.10 | `10.3.10.254/24` | VLAN 10 UTILISATEURS |
| **R3** | Ethernet0/1.20 | `10.3.20.254/24` | VLAN 20 IMPRIMANTES |
| **R3** | Loopback0 | `10.255.0.3/32` | Administration |
| **SW1** | Ethernet0/0 | - | R3 e0/1 |
| **SW1** | Ethernet0/1 | - | PC31 eth0 |
| **SW1** | Ethernet0/2 | - | PC32 eth0 |
| **SW1** | Vlan99 | `10.3.99.11/24` | Administration |
| **PC31** | eth0 | - | SW1 e0/1 |
| **PC32** | eth0 | - | SW1 e0/2 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-3-21-NetBox.zip`. Les équipements sont dans l'état final du lab 2.39… à quelques ajouts près, faits à la main par un collègue pressé.
2. Sur AUTO (Ubuntu Server, 8 Go de RAM), connecte-toi avec les identifiants de l'image EVE, copie [`configs/initial/AUTO/preparation-auto.sh`](configs/initial/AUTO/preparation-auto.sh) et lance-le : réseau, Docker, NetBox, environnement Python.
3. Crée le compte administrateur de NetBox (commande affichée à la fin du script), puis connecte-toi à l'interface web.

## Tâches

### Partie 1 : le modèle de données

**Tâche 1.** Dans l'interface web, crée **à la main** le site `Agence 3`, le fabricant `Cisco`, le type `IOL-XE L3` avec ses quatre interfaces (gabarits), le rôle `Routeur d'agence`, la plateforme `cisco-ios`, puis l'équipement R3. Dans quel ordre est-on obligé de procéder, et pourquoi ? Que se passe-t-il pour les interfaces de R3 à sa création ?

**Tâche 2.** Pour R3, ajoute `Loopback0` (interface virtuelle) et l'adresse `10.255.0.3/32`, puis désigne-la comme adresse principale. Différence entre un préfixe, une plage et une adresse dans l'IPAM ?

### Partie 2 : l'API

**Tâche 3.** Crée un jeton d'API (profil utilisateur). Avec `curl`, liste les équipements (`/api/dcim/devices/`), puis crée le préfixe `10.0.12.0/30` par un `POST`. Où trouver la documentation de l'API dans NetBox ?

**Tâche 4.** Écris (ou lance) [`peupler_netbox.py`](configs/solution/AUTO/netbox/peupler_netbox.py), qui charge tout le réseau depuis [`donnees/netcorp.yaml`](configs/solution/AUTO/netbox/donnees/netcorp.yaml) : sites, types, équipements, VLAN, préfixes, interfaces, adresses, câbles. Lance-le **deux fois** : que doit afficher la seconde exécution ? Qu'est-ce qui le rend idempotent ?

**Tâche 5.** Vérifie dans NetBox : le chemin de câbles de SW1 Ethernet0/0, les VLAN de son *trunk*, les préfixes de l'agence 3 et leur taux d'utilisation.

### Partie 3 : les données de configuration

**Tâche 6.** Le script a créé le contexte `standard-netcorp` (NTP, Syslog, domaine, bannière). Affiche le contexte **rendu** de R3 (onglet *Config Context*, ou `/api/dcim/devices/<id>/` avec `config_context`). Ajoute un contexte de poids plus fort, limité au site `Agence 3`, qui remplace le serveur NTP par `10.255.0.3` : que devient le contexte rendu de SW1 ? et de R1 ?

### Partie 4 : le réseau réel contre la source de vérité

**Tâche 7.** Lance [`controle_ecarts.py`](configs/solution/AUTO/netbox/controle_ecarts.py). Quels écarts trouve-t-il, et sur quels équipements ?

**Tâche 8.** Pour chaque écart, décide qui a raison (le réseau ou NetBox) et corrige du bon côté. Relance le contrôle jusqu'à zéro écart. Quel processus proposerais-tu pour que ces écarts n'apparaissent plus ?

**Tâche 9.** *(Papier)* Différence entre source de vérité (*SoT*) et source d'enregistrement ? Qui doit pouvoir écrire dans NetBox, et qu'est-ce qui ne doit **jamais** y être modifié à la main une fois le réseau automatisé ?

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
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| Seconde exécution de `peupler_netbox.py` | `0 cree(s), 0 modifie(s)` |
| NetBox, R3 | 4 interfaces physiques, `Loopback0`, `Ethernet0/1.10` et `.20` (enfants de `Ethernet0/1`), adresse principale `10.255.0.3/32` |
| NetBox, SW1 Ethernet0/0 | Câblée vers R3 Ethernet0/1 ; mode `tagged`, VLAN natif 99, VLAN 10 et 20 |
| `controle_ecarts.py` avant correction | Deux écarts : `Loopback1` de R2 non documentée, description de R3 `Ethernet0/1.20` |
| `controle_ecarts.py` après correction | `Total : 0 ecart(s)` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Seconde exécution de `peupler_netbox.py` → `0 cree(s), 0 modifie(s)`
> - [ ] NetBox, R3 → 4 interfaces physiques, `Loopback0`, `Ethernet0/1.10` et `.20` (enfants de `Ethernet0/1`), adresse principale `10.255.0.3/32`
> - [ ] NetBox, SW1 Ethernet0/0 → Câblée vers R3 Ethernet0/1 ; mode `tagged`, VLAN natif 99, VLAN 10 et 20
> - [ ] `controle_ecarts.py` avant correction → Deux écarts : `Loopback1` de R2 non documentée, description de R3 `Ethernet0/1.20`
> - [ ] `controle_ecarts.py` après correction → `Total : 0 ecart(s)`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : NetBox (déployé avec Docker) · modèle de données DCIM et IPAM (sites, fabricants, types et gabarits, rôles, plateformes, équipements, interfaces, câbles, VLAN, préfixes, adresses) · API REST et jetons · `pynetbox` · chargement idempotent depuis YAML · contextes de configuration · contrôle des écarts entre la source de vérité et le réseau.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : ce que l'API attend</summary>

Pour **chercher**, l'API accepte des filtres (`device_id`, `site_id`…) ; pour **créer**, elle attend des champs (`device`, `site`…) avec l'identifiant de l'objet lié. Le script sépare les deux.
</details>

## Pour aller plus loin

- Installe le greffon `netbox-topology-views` et affiche la topologie à partir des câbles.
- Ajoute des champs personnalisés (*custom fields*) : numéro de contrat de maintenance, date de fin de support.
- Déclenche un *webhook* (ou un *event rule*) à chaque modification d'une interface, vers un petit serveur Python qui l'affiche.
- Importe la topologie de NetCorp 09 dans NetBox (prélude à NetCorp 10).

## Questions d'entretien

1. Pourquoi une source de vérité, alors que la configuration des équipements existe déjà ?
2. Que contient le DCIM, que contient l'IPAM ?
3. Qu'est-ce qu'un gabarit d'interface, un contexte de configuration ?
4. Comment rendre un script de chargement idempotent ?
5. Que faire d'un écart entre NetBox et le réseau ?
6. Comment sécuriser l'accès à l'API de NetBox ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/AUTO/netbox/`](configs/solution/AUTO/netbox/).
