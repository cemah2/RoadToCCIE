# Lab 2.37 · Python et Netmiko : inventaire, sauvegarde, déploiement et conformité

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 6.1 (composants de base de Python et scripts), 6.2 (JSON), 6.7 (outils avec ou sans agent) |
| **Prérequis** | Lab 1.20 (JSON, API REST et Ansible), lab 0.04 (Linux) |
| **Technologies** | Environnement virtuel Python, Netmiko (SSH), TextFSM et ntc-templates, YAML (inventaire), JSON et CSV, `concurrent.futures` (parallélisme), `difflib`, Jinja2, `argparse`, expressions régulières, gestion des exceptions, codes de retour |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Environnement virtuel Python · Netmiko (SSH) · TextFSM et ntc-templates · YAML (inventaire) · JSON et CSV · `concurrent.futures` (parallélisme) · `difflib` · Jinja2 · `argparse` · expressions régulières · gestion des exceptions · codes de retour
> - **Points du blueprint** : ENCOR v1.2 6.1 (composants de base de Python et scripts), 6.2 (JSON), 6.7 (outils avec ou sans agent)
> - **Avant de commencer** : Lab 1.20 (JSON, API REST et Ansible), lab 0.04 (Linux)
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 1 h 20 · P3 ≈ 1 h 45 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [Pratiques métier](../../docs/fiches/depannage.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le parc de NetCorp grossit : chaque vérification « à la main » sur tous les équipements prend une matinée, et les écarts de configuration s'accumulent. Tu construis une petite boîte à outils Python, pilotée par un inventaire YAML :

1. un inventaire automatique du parc ;
2. une sauvegarde horodatée des configurations, avec les différences ;
3. un déploiement de la configuration standard, généré à partir d'un modèle ;
4. un contrôle de conformité, utilisable dans une chaîne d'intégration ;
5. un contrôle de santé OSPF.

Trois écarts ont été volontairement laissés sur le parc : à toi de les trouver par script.

## Objectifs

- Structurer des scripts réutilisables (fonctions, modules, inventaire séparé du code).
- Exécuter des commandes et analyser leurs sorties en données structurées.
- Paralléliser, gérer les erreurs, produire du JSON et du CSV.
- Générer et appliquer une configuration avec Jinja2, d'abord en simulation.
- Écrire un contrôle de conformité exploitable par une autre machine (code de retour, rapport JSON).

## Topologie

![Topologie du lab 2.37](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 1 × Linux Lubuntu 20.04 (bureau), 3 × Routeur IOL-XE 17.15, 1 × Switch IOL-L2-XE 17.15  
**RAM estimée** : ~3.8 Go · Fichier EVE : [`eve/Lab-2-37-Python-Netmiko.zip`](eve/Lab-2-37-Python-Netmiko.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **LNX1** | e0 | `10.0.99.20/24` | R1 e0/0 |
| **LNX1** | e1 | - | INTERNET (réseau) |
| **R1** | Ethernet0/0 | `10.0.99.254/24` | LNX1 e0 |
| **R1** | Ethernet0/1 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/2 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Administration |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Administration |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/2 |
| **R3** | Ethernet0/1 | `10.3.99.254/24` | SW1 e0/0 |
| **R3** | Loopback0 | `10.255.0.3/32` | Administration |
| **SW1** | Ethernet0/0 | - | R3 e0/1 |
| **SW1** | Vlan99 | `10.3.99.11/24` | Administration |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-37-Python-Netmiko.zip` et démarre tous les nœuds.
2. Sur R1, R2, R3 et SW1, génère la clé SSH : `crypto key generate rsa general-keys modulus 2048`.
3. Prépare LNX1 avec le script [`preparation-lnx1.sh`](configs/solution/LNX1/preparation-lnx1.sh) : réseau, environnement virtuel `~/netcorp-auto` avec Netmiko, Jinja2 et PyYAML. Active-le dans chaque terminal : `source ~/netcorp-auto/bin/activate`.
4. Vérifie : `ssh admin@10.255.0.1` depuis LNX1.

## Règles

- **Aucun mot de passe dans le code ni dans l'inventaire.** Les scripts lisent les variables d'environnement `NETCORP_USER` et `NETCORP_PASS`, ou les demandent.
- L'inventaire [`inventaire.yaml`](configs/solution/LNX1/automatisation/inventaire.yaml) est la seule source des adresses et des paramètres (rôle, serveur NTP, nombre de voisins OSPF attendus).
- Le standard NetCorp : SSH seulement sur les VTY, ACL `MGMT-ACCESS` sur les VTY, `service password-encryption`, journaux vers `10.0.99.20`, NTP (R1 maître, les autres sur `10.255.0.1`), bannière de connexion.

## Tâches

### Partie 1 : premiers pas

**Tâche 1.** Crée un dossier `automatisation`, l'inventaire YAML, et un module `commun.py` avec trois fonctions : lire l'inventaire, obtenir les identifiants, ouvrir une connexion Netmiko.

**Tâche 2.** Écris `01_premier_contact.py` : connexion à R1, affichage de l'invite, de la première ligne de `show version`, puis de la même commande analysée par TextFSM (`use_textfsm=True`). Quel est le type Python de chaque résultat ?

### Partie 2 : inventaire et sauvegarde

**Tâche 3.** Écris `02_inventaire.py` : pour chaque équipement, la version, la durée de fonctionnement et le nombre d'interfaces actives. Enregistre le résultat en JSON et en CSV. Gère les équipements injoignables sans arrêter le script (teste en éteignant SW1).

**Tâche 4.** Mesure la durée du script (`time python 02_inventaire.py`). Rends-le parallèle avec `ThreadPoolExecutor`. Quel gain ? Pourquoi des fils d'exécution (*threads*) conviennent-ils ici malgré le GIL de Python ?

**Tâche 5.** Écris `03_sauvegarde.py` : sauvegarde horodatée de chaque configuration dans `sauvegardes/<nom>/`, puis différences avec la sauvegarde précédente (`difflib`), en ignorant les lignes qui changent toutes seules. Lance-le deux fois en modifiant une description entre les deux.

### Partie 3 : déploiement et conformité

**Tâche 6.** Écris `05_conformite.py` **avant** de corriger quoi que ce soit : une règle par point du standard, un rapport JSON, et un code de retour 1 s'il y a au moins un écart. Quels écarts trouves-tu ?

**Tâche 7.** Écris le modèle Jinja2 `modeles/standard.j2` et `04_deploiement.py`, qui affiche la configuration générée pour chaque équipement (simulation) et ne l'envoie qu'avec `--appliquer`. Applique-la, puis relance la conformité : le code de retour doit être 0.

**Tâche 8.** Écris `06_sante_ospf.py` : pour chaque routeur, compare le nombre de voisins `FULL` au nombre attendu dans l'inventaire. Coupe le lien R1–R3 côté R3 et relance.

**Tâche 9.** *(Papier)* Comment intégrerais-tu `05_conformite.py` dans une chaîne d'intégration continue (lab 3.23) ? Quelle différence entre un outil avec agent (Puppet, Chef) et sans agent (Ansible, Netmiko) ? Pourquoi les équipements réseau se prêtent-ils mieux au second ?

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
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
> - **Supervision et gestion** ([fiche](../../docs/fiches/services-ip.md))
>   - SNMPv3 : `snmp-server group … v3 priv` **puis** `snmp-server user … v3 auth sha … priv aes 128 …` ; l'utilisateur n'apparaît pas dans la *running-config* (c'est normal), vérifie avec `show snmp user`.
>   - `snmp-server community public RO` sans ACL = lecture de toute la configuration depuis n'importe où ; et SNMPv2c ne chiffre rien.
>   - Avec une VRF de gestion, chaque service doit la connaître : `logging host … vrf MGMT`, `ntp server … vrf MGMT` (ou `ntp source`), `snmp-server host … vrf MGMT`, `ip tftp source-interface`, `ip ssh source-interface`.
>   - SPAN : une session a une seule destination ; le port de destination ne transmet plus de trafic normal ; et RSPAN exige un VLAN `remote-span` sur **tous** les switches traversés.
> - **Pratiques métier** ([fiche](../../docs/fiches/depannage.md))
>   - Un schéma sans date ni version n'est pas une documentation : indique la source de vérité (NetBox, Git) et la date de dernière vérification sur le terrain.
>   - Une MOP sans **critères de succès mesurables** et sans point de non-retour ne permet ni de décider de continuer ni de décider de revenir en arrière.
>   - Documenter après coup : la moitié des informations sont oubliées en 48 h ; le journal se remplit pendant l'intervention, pas le lendemain.
>   - Une sortie d'IA ou de forum se **vérifie** sur un lab avant la production : les commandes inventées (ou d'une autre plateforme) ont une syntaxe plausible et ne fonctionnent pas.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande (sur LNX1) | Résultat attendu |
|---|---|
| `python 02_inventaire.py` | Une ligne par équipement ; `inventaire.json` et `inventaire.csv` créés |
| `python 03_sauvegarde.py` (deuxième passage) | Différences limitées aux lignes réellement modifiées |
| `python 05_conformite.py; echo $?` (avant) | Les écarts de R2 (Telnet, chiffrement), de R3 (Syslog), et la bannière partout ; code 1 |
| `python 04_deploiement.py` | Configuration affichée, rien n'est envoyé |
| `python 04_deploiement.py --appliquer`, puis la conformité | `0 ecart(s)`, code 0 |
| `python 06_sante_ospf.py` | `OK` pour R1, R2 et R3 ; `ANOMALIE` si un lien est coupé |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `python 02_inventaire.py` → Une ligne par équipement ; `inventaire.json` et `inventaire.csv` créés
> - [ ] `python 03_sauvegarde.py` (deuxième passage) → Différences limitées aux lignes réellement modifiées
> - [ ] `python 05_conformite.py; echo $?` (avant) → Les écarts de R2 (Telnet, chiffrement), de R3 (Syslog), et la bannière partout ; code 1
> - [ ] `python 04_deploiement.py` → Configuration affichée, rien n'est envoyé
> - [ ] `python 04_deploiement.py --appliquer`, puis la conformité → `0 ecart(s)`, code 0
> - [ ] `python 06_sante_ospf.py` → `OK` pour R1, R2 et R3 ; `ANOMALIE` si un lien est coupé
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Environnement virtuel Python · Netmiko (SSH) · TextFSM et ntc-templates · YAML (inventaire) · JSON et CSV · `concurrent.futures` (parallélisme) · `difflib` · Jinja2 · `argparse` · expressions régulières · gestion des exceptions · codes de retour.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : TextFSM</summary>

Avec `use_textfsm=True`, Netmiko cherche un modèle dans ntc-templates (installé avec Netmiko). S'il le trouve, il renvoie une liste de dictionnaires ; sinon, le texte brut. Un script robuste vérifie le type.
</details>

<details>
<summary>Tâche 7 : les bannières</summary>

Une bannière sur plusieurs lignes perturbe la détection de l'invite. Écris-la sur une seule ligne avec un délimiteur, et envoie la configuration avec `cmd_verify=False`.
</details>

## Pour aller plus loin

- Écris le script de dépannage des VPN suggéré au lab 2.23 : pour chaque agence, la première couche en panne (transport, IKE, IPsec, NHRP, routage).
- Remplace les expressions régulières de la conformité par `ciscoconfparse2`, qui comprend la hiérarchie des sections.
- Ajoute des tests unitaires (`pytest`) pour `verifier()` à partir de configurations enregistrées.

## Questions d'entretien

1. Pourquoi un environnement virtuel ?
2. Liste, dictionnaire : quand utiliser l'un ou l'autre pour des données réseau ?
3. Pourquoi ne jamais mettre un mot de passe dans un script ?
4. Qu'est-ce que TextFSM ? Pourquoi structurer les sorties ?
5. Comment éviter qu'un script de déploiement fasse des dégâts sur tout le parc ?
6. Différence entre un outil avec et sans agent ?

## Solution

[SOLUTION.md](SOLUTION.md) et les scripts dans [`configs/solution/LNX1/automatisation/`](configs/solution/LNX1/automatisation/).
