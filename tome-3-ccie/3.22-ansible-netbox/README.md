# Lab 3.22 · Ansible piloté par NetBox

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 6.7 (outils d'orchestration) ; hors CCIE EI : automatisation (DEVCOR, ENAUTO) |
| **Prérequis** | Labs 2.39 (Ansible) et 3.21 (NetBox), même réseau |
| **Technologies** | Collection `netbox.netbox` : inventaire dynamique `nb_inventory` (groupes, `compose`, contextes de configuration en variables), recherche `nb_lookup`, modules d'écriture (`netbox_vlan`, `netbox_prefix`, `netbox_device_interface`, `netbox_ip_address`, `netbox_device`, `netbox_custom_field`) ; modules de ressources `cisco.ios` (`ios_interfaces`, `ios_l3_interfaces`, `ios_vlans`, `ios_l2_interfaces`) ; filtres `ansible.utils` ; génération de configurations par Jinja2 ; flux « NetBox d'abord, puis le réseau » |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Collection `netbox.netbox` : inventaire dynamique `nb_inventory` (groupes, `compose`, contextes de configuration en variables) · recherche `nb_lookup` · modules d'écriture (`netbox_vlan`, `netbox_prefix`, `netbox_device_interface`, `netbox_ip_address`, `netbox_device`, `netbox_custom_field`) ; modules de ressources `cisco.ios` (`ios_interfaces`, `ios_l3_interfaces`, `ios_vlans`, `ios_l2_interfaces`) ; filtres `ansible.utils` ; génération de configurations par Jinja2 ; flux « NetBox d'abord · puis le réseau »
> - **Points du blueprint** : ENCOR v1.2 6.7 (outils d'orchestration) ; hors CCIE EI : automatisation (DEVCOR, ENAUTO)
> - **Avant de commencer** : Labs 2.39 (Ansible) et 3.21 (NetBox), même réseau
> - **Au programme** : 9 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 1 h 20 · P3 ≈ 55 min · P4 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetBox décrit désormais le réseau (lab 3.21), mais l'inventaire Ansible du lab 2.39 en contient toujours une copie : adresses, groupes, serveurs NTP. NetCorp veut une seule règle : **on change NetBox, et Ansible applique**. Plus aucune donnée du réseau dans les fichiers Ansible, seulement la logique.

Première demande à traiter de cette façon : un VLAN 30 VISITEURS à l'agence 3, avec un poste de test (PC33) sur SW1 Ethernet0/3.

## Objectifs

- Remplacer l'inventaire statique par l'inventaire dynamique de NetBox.
- Déployer le standard, les interfaces et les VLAN à partir des données de NetBox.
- Traiter un changement en écrivant d'abord dans NetBox, puis en déployant.
- Faire remonter dans NetBox ce que le réseau sait mieux que lui.
- Générer des configurations complètes à partir de NetBox (pour le lab 3.23).

## Topologie

![Topologie du lab 3.22](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 1 × Ubuntu Server 24.04, 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-3-22-Ansible-NetBox.zip`](eve/Lab-3-22-Ansible-NetBox.zip)  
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
| **R3** | Ethernet0/1.30 | `10.3.30.254/24` | VLAN 30 VISITEURS (déployé par Ansible) |
| **R3** | Loopback0 | `10.255.0.3/32` | Administration |
| **SW1** | Ethernet0/0 | - | R3 e0/1 |
| **SW1** | Ethernet0/1 | - | PC31 eth0 |
| **SW1** | Ethernet0/2 | - | PC32 eth0 |
| **SW1** | Ethernet0/3 | - | PC33 eth0 |
| **SW1** | Vlan99 | `10.3.99.11/24` | Administration |
| **PC31** | eth0 | - | SW1 e0/1 |
| **PC32** | eth0 | - | SW1 e0/2 |
| **PC33** | eth0 | `10.3.30.10/24` | SW1 e0/3 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-3-22-Ansible-NetBox.zip` : les équipements sont dans l'état final du lab 3.21 (écarts corrigés).
2. Sur AUTO : lance [`preparation-auto.sh`](configs/initial/AUTO/preparation-auto.sh) (celui du lab 3.21, plus Ansible et les collections), crée le compte NetBox et un jeton, puis recharge le modèle du lab 3.21 : `python3 netbox/peupler_netbox.py` (dossier [`configs/initial/AUTO/netbox/`](configs/initial/AUTO/netbox/)).
3. Exporte `NETBOX_TOKEN` dans ton shell. Crée le projet Ansible `netcorp-ansible` avec son coffre-fort (`vault.yml`, mot de passe des équipements).

## Tâches

### Partie 1 : l'inventaire vient de NetBox

**Tâche 1.** Écris `netbox.yml` (greffon `netbox.netbox.nb_inventory`) : équipements actifs, groupes par site, rôle et plateforme, contextes de configuration aplatis en variables, `ansible_network_os` déduit de la plateforme. Vérifie avec `ansible-inventory --graph` et `ansible-inventory --host R3`. D'où vient `ansible_host` ?

**Tâche 2.** Lance `01_inventaire.yml` : chaque équipement affiche son adresse, son site, son rôle, ses serveurs NTP et Syslog. Pourquoi le jeton de NetBox ne doit-il jamais être dans `netbox.yml` ?

### Partie 2 : déployer depuis NetBox

**Tâche 3.** `02_standard.yml` applique le standard (domaine, NTP, Syslog, bannière, accès d'administration) à partir des **contextes** de NetBox. Lance-le en `--check --diff`, puis pour de bon, deux fois. Pourquoi R1 ne reçoit-il pas de `ntp server` ?

**Tâche 4.** `03_interfaces.yml` applique les descriptions et les adresses lues dans NetBox (`nb_lookup`), avec `ios_interfaces` et `ios_l3_interfaces` en mode `merged`. Que ferait `overridden` sur R1, et pourquoi est-ce dangereux tant que NetBox n'est pas complet ?

**Tâche 5.** `04_vlans.yml` crée les VLAN du site et configure les ports d'accès et le *trunk* de SW1 d'après NetBox. Vérifie l'idempotence.

### Partie 3 : un changement, de bout en bout

**Tâche 6.** Le VLAN 30 VISITEURS (`10.3.30.0/24`, passerelle `10.3.30.254` sur R3 Ethernet0/1.30, PC33 sur SW1 Ethernet0/3) : enregistre-le **dans NetBox** avec `05_demande_vlan30.yml` (aucun équipement n'est touché). Puis prévisualise (`--check --diff`) et déploie avec `03_interfaces.yml` et `04_vlans.yml`. Depuis PC33, `ping 10.3.30.254` et `ping 10.255.0.1`.

**Tâche 7.** Relance `controle_ecarts.py` du lab 3.21 : zéro écart ? Qu'aurait-il signalé si tu avais d'abord configuré R3 à la main ?

### Partie 4 : dans l'autre sens, et plus loin

**Tâche 8.** `06_retour_netbox.yml` lit les faits des équipements (`ios_facts`) et enregistre dans NetBox le numéro de série et la version (champ personnalisé `version_logicielle`). Pourquoi ces données-là vont-elles du réseau vers NetBox, et pas l'inverse ?

**Tâche 9.** `07_generer_configs.yml` génère la configuration complète de chaque équipement à partir de NetBox et d'un gabarit Jinja2, sans s'y connecter. Compare celle de R3 à sa configuration réelle : qu'est-ce qui manque encore dans NetBox pour que la génération soit complète (DHCP, OSPF…) ?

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
| `ansible-inventory --graph` | R1, R2, R3, SW1 rangés par site, rôle et plateforme |
| `ansible-inventory --host R3` | `ansible_host: 10.255.0.3`, `ansible_network_os: cisco.ios.ios`, `ntp`, `syslog`, `domaine`… |
| Seconde exécution de `02` à `04` | `changed=0` partout |
| `show ip interface brief` (R3) | `Ethernet0/1.30` en `10.3.30.254` |
| `show vlan brief`, `show interfaces trunk` (SW1) | VLAN 30, Ethernet0/3 dans le VLAN 30, *trunk* 10, 20, 30, 99 |
| `ping 10.255.0.1` (PC33) | OK |
| NetBox, R3 | Champ `version_logicielle` et numéro de série renseignés |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ansible-inventory --graph` → R1, R2, R3, SW1 rangés par site, rôle et plateforme
> - [ ] `ansible-inventory --host R3` → `ansible_host: 10.255.0.3`, `ansible_network_os: cisco.ios.ios`, `ntp`, `syslog`, `domaine`…
> - [ ] Seconde exécution de `02` à `04` → `changed=0` partout
> - [ ] `show ip interface brief` (R3) → `Ethernet0/1.30` en `10.3.30.254`
> - [ ] `show vlan brief`, `show interfaces trunk` (SW1) → VLAN 30, Ethernet0/3 dans le VLAN 30, *trunk* 10, 20, 30, 99
> - [ ] `ping 10.255.0.1` (PC33) → OK
> - [ ] NetBox, R3 → Champ `version_logicielle` et numéro de série renseignés
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Collection `netbox.netbox` : inventaire dynamique `nb_inventory` (groupes, `compose`, contextes de configuration en variables) · recherche `nb_lookup` · modules d'écriture (`netbox_vlan`, `netbox_prefix`, `netbox_device_interface`, `netbox_ip_address`, `netbox_device`, `netbox_custom_field`) ; modules de ressources `cisco.ios` (`ios_interfaces`, `ios_l3_interfaces`, `ios_vlans`, `ios_l2_interfaces`) ; filtres `ansible.utils` ; génération de configurations par Jinja2 ; flux « NetBox d'abord · puis le réseau ».
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : les noms des variables</summary>

`ansible-inventory --host R3 -y` montre tout ce que le greffon a créé : c'est là qu'on lit les noms exacts des variables (ils changent un peu d'une version de la collection à l'autre).
</details>

## Pour aller plus loin

- Remplace `03` et `04` par un seul playbook qui génère la configuration (`07`) puis la pousse avec `ios_config` en mode `replace: block`, ou avec `cisco.ios.ios_config` et `diff_against: intended`.
- Ajoute à NetBox les pools DHCP (contexte local d'équipement) et génère-les.
- Mets l'inventaire en cache (`cache: true`) et mesure le gain.

## Questions d'entretien

1. Inventaire statique ou dynamique : avantages et risques ?
2. Qu'est-ce qu'un contexte de configuration aplati ?
3. Différence entre les états `merged`, `replaced`, `overridden` et `deleted` des modules de ressources ?
4. Dans quel ordre traite-t-on un changement quand NetBox est la source de vérité ?
5. Quelles données vont du réseau vers NetBox ?
6. Pourquoi générer des configurations complètes, et que faut-il pour que ce soit possible ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/AUTO/netcorp-ansible/`](configs/solution/AUTO/netcorp-ansible/).
