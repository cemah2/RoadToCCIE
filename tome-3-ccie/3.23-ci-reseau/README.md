# Lab 3.23 · Intégration continue réseau : Git, Batfish et pyATS

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | ENCOR v1.2 6.7 ; hors CCIE EI : automatisation (DEVCOR : CI/CD, tests ; ENAUTO) |
| **Prérequis** | Labs 3.21 et 3.22 (même réseau, NetBox et Ansible) |
| **Technologies** | Git (branches, demandes de fusion, protection de branche), Gitea et Gitea Actions (runner, image de tâches, secrets), `yamllint`, analyse de configurations avant déploiement avec Batfish (`pybatfish`, `pytest` : erreurs d'analyse, références, doublons d'adresses, sessions OSPF, `traceroute`, `testFilters`), vérification après déploiement avec pyATS et Genie (banc de test, analyseurs, `pyats learn`, `pyats diff`) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Git (branches, demandes de fusion, protection de branche) · Gitea et Gitea Actions (runner, image de tâches, secrets) · `yamllint` · analyse de configurations avant déploiement avec Batfish (`pybatfish`, `pytest` : erreurs d'analyse, références, doublons d'adresses, sessions OSPF, `traceroute`, `testFilters`) · vérification après déploiement avec pyATS et Genie (banc de test, analyseurs, `pyats learn`, `pyats diff`)
> - **Points du blueprint** : ENCOR v1.2 6.7 ; hors CCIE EI : automatisation (DEVCOR : CI/CD, tests ; ENAUTO)
> - **Avant de commencer** : Labs 3.21 et 3.22 (même réseau, NetBox et Ansible)
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 1 h 20 · P3 ≈ 55 min · P4 ≈ 1 h 50 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Depuis le lab 3.22, les changements passent par NetBox et Ansible. Mais rien n'empêche encore un gabarit faux ou une donnée erronée d'atteindre le réseau : on découvre l'erreur… après. NetCorp met en place une **chaîne d'intégration continue** :

1. le code (Ansible, gabarits, tests) vit dans un dépôt Git, et tout changement passe par une **demande de fusion** ;
2. chaque demande déclenche des contrôles et une **analyse des configurations générées** par Batfish, sans toucher au réseau ;
3. une fusion sur `main` **déploie**, puis **vérifie** le réseau avec pyATS.

## Objectifs

- Versionner un projet d'automatisation réseau et protéger sa branche principale.
- Tester des configurations avant de les déployer, avec un modèle du réseau.
- Vérifier l'état du réseau après un changement, et comparer avant et après.
- Assembler le tout dans une chaîne qui bloque un changement dangereux.

## Topologie

![Topologie du lab 3.23](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 1 × Ubuntu Server 24.04, 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-3-23-CI-Reseau.zip`](eve/Lab-3-23-CI-Reseau.zip)  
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
| **R3** | Ethernet0/1.30 | `10.3.30.254/24` | VLAN 30 VISITEURS |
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

| Service (sur AUTO) | Adresse |
|---|---|
| NetBox | `http://10.0.99.20:8000` |
| Gitea | `http://10.0.99.20:3000` (SSH sur le port 2222) |
| Batfish | `10.0.99.20:9996` |

## Mise en place

1. Importe `eve/Lab-3-23-CI-Reseau.zip` : les équipements sont dans l'état final du lab 3.22.
2. Sur AUTO : copie [`configs/initial/AUTO/`](configs/initial/AUTO/), lance `preparation-auto.sh`, crée le compte et le jeton NetBox, recharge le modèle (`python3 netbox/peupler_netbox.py`, avec le VLAN 30 du lab 3.22), puis lance `preparation-ci.sh` (image des tâches, Gitea, Batfish, pyATS).
3. Termine l'installation de Gitea dans le navigateur (base SQLite, compte administrateur).

## Tâches

### Partie 1 : le dépôt

**Tâche 1.** Crée dans Gitea l'organisation `netcorp` et le dépôt `netcorp-reseau`. Organise-le : `ansible/` (le projet du lab 3.22), `tests/batfish/`, `tests/pyats/`, `.gitea/workflows/`. Écris le `.gitignore` **avant** le premier commit : que ne doit-il jamais contenir ?

**Tâche 2.** Protège `main` : pas de *push* direct, fusion seulement par demande, et seulement si la chaîne est verte. Pourquoi ces deux règles ensemble ?

### Partie 2 : analyser avant de déployer

**Tâche 3.** Génère les configurations (`07_generer_configs.yml`), puis lance `pytest -v tests/batfish` ([`test_configs.py`](configs/solution/AUTO/netcorp-reseau/tests/batfish/test_configs.py)). Que vérifie chaque test, et sur quoi Batfish s'appuie-t-il (indice : il ne se connecte à aucun équipement) ?

**Tâche 4.** Dans le gabarit `ios.j2`, place les routeurs d'agence en zone OSPF 1 (R1 reste en zone 0 sur ses liens). Régénère et relance les tests : lequel échoue, avec quel état de session ? Annule la modification.

**Tâche 5.** Dans NetBox, donne par erreur l'adresse `10.3.20.254/24` à `Ethernet0/1.30` de R3. Que dit Batfish ? Remets la bonne adresse. Ce test aurait-il été déclenché par une demande de fusion ? Que faudrait-il pour qu'une modification de NetBox lance aussi la chaîne ?

### Partie 3 : vérifier après avoir déployé

**Tâche 6.** Avec le banc de test [`testbed.yaml`](configs/solution/AUTO/netcorp-reseau/tests/pyats/testbed.yaml), photographie le réseau : `pyats learn interface ospf --testbed-file tests/pyats/testbed.yaml --output avant`. Éteins SW1 Ethernet0/3 à la main, photographie de nouveau (`--output apres`) et compare (`pyats diff avant apres`). Rallume.

**Tâche 7.** Lance [`verifier.py`](configs/solution/AUTO/netcorp-reseau/tests/pyats/verifier.py) : voisins OSPF, accès du VLAN 30 au cœur, VLAN 30 sur SW1. Pourquoi des analyseurs (`dev.parse`) plutôt que des recherches de texte ?

### Partie 4 : la chaîne

**Tâche 8.** Enregistre le runner (jeton d'enregistrement dans `~/ci/.env`), crée les secrets du dépôt (`NETBOX_TOKEN`, `NETCORP_PASS`) et ajoute [`reseau.yml`](configs/solution/AUTO/netcorp-reseau/.gitea/workflows/reseau.yml). Pourquoi les tâches tournent-elles dans une image locale, sur le réseau de l'hôte ?

**Tâche 9.** Ouvre une demande de fusion qui reprend l'erreur de zone OSPF de la tâche 4. La chaîne bloque-t-elle la fusion ? Où lis-tu la cause ?

**Tâche 10.** Ouvre une demande de fusion utile : ajoute `service timestamps log datetime msec localtime` au standard (gabarit et `02_standard.yml`). Chaîne verte, fusion, puis suis le déploiement et la vérification. Que contient le rapport `pyats diff` ?

**Tâche 11.** *(Papier)* Que tester avant le déploiement, et que tester après ? Comment revenir en arrière si la vérification échoue après le déploiement ?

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
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `pytest -v tests/batfish` (état normal) | Tous les tests passent |
| Tâche 4 | `test_sessions_ospf` échoue : `AREA_MISMATCH` (ou équivalent) sur les sessions R1–R2 et R1–R3 |
| Tâche 5 | `test_adresses_uniques` échoue : `10.3.20.254` sur deux interfaces de R3 |
| `python3 tests/pyats/verifier.py` | `0 echec(s)` |
| Demande de fusion de la tâche 9 | Tâche `verifier` en échec, fusion impossible |
| Fusion de la tâche 10 | Tâches `verifier` puis `deployer` vertes |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `pytest -v tests/batfish` (état normal) → Tous les tests passent
> - [ ] Tâche 4 → `test_sessions_ospf` échoue : `AREA_MISMATCH` (ou équivalent) sur les sessions R1–R2 et R1–R3
> - [ ] Tâche 5 → `test_adresses_uniques` échoue : `10.3.20.254` sur deux interfaces de R3
> - [ ] `python3 tests/pyats/verifier.py` → `0 echec(s)`
> - [ ] Demande de fusion de la tâche 9 → Tâche `verifier` en échec, fusion impossible
> - [ ] Fusion de la tâche 10 → Tâches `verifier` puis `deployer` vertes
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Git (branches, demandes de fusion, protection de branche) · Gitea et Gitea Actions (runner, image de tâches, secrets) · `yamllint` · analyse de configurations avant déploiement avec Batfish (`pybatfish`, `pytest` : erreurs d'analyse, références, doublons d'adresses, sessions OSPF, `traceroute`, `testFilters`) · vérification après déploiement avec pyATS et Genie (banc de test, analyseurs, `pyats learn`, `pyats diff`).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 8 : l'image et le réseau</summary>

Le runner lance chaque tâche dans un conteneur. Avec `network: host`, ce conteneur voit NetBox, Batfish, Gitea et, par la route de AUTO, les équipements du lab ; avec `force_pull: false`, il utilise l'image `netcorp-ci` construite sur place au lieu de la chercher sur Internet.
</details>

## Pour aller plus loin

- Ajoute une tâche qui compare la configuration générée à la configuration réelle (`ios_config` avec `diff_against: intended`) et publie la différence dans la demande de fusion.
- Déclenche la chaîne à chaque modification de NetBox (règle d'événement et *webhook* vers l'API de Gitea, `workflow_dispatch`).
- Ajoute un test Batfish : aucun hôte du VLAN 30 ne doit joindre le VLAN 10.

## Questions d'entretien

1. Qu'apporte Git à l'automatisation réseau, au-delà de la sauvegarde ?
2. Que fait Batfish, et qu'est-ce qu'il ne peut pas voir ?
3. Que fait pyATS (et Genie), et à quel moment l'utiliser ?
4. Qu'est-ce qu'une chaîne d'intégration continue pour un réseau, étape par étape ?
5. Où ranger les secrets d'une chaîne d'intégration ?
6. Comment éviter qu'un changement validé par les tests casse tout de même la production ?

## Solution

[SOLUTION.md](SOLUTION.md) et le dépôt complet : [`configs/solution/AUTO/netcorp-reseau/`](configs/solution/AUTO/netcorp-reseau/).
