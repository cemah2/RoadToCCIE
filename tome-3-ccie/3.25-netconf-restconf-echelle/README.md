# Lab 3.25 · Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 6.2 (Python), 6.4 (NETCONF, RESTCONF), 6.5 (YANG) ; hors CCIE EI : automatisation (DEVCOR, ENAUTO) |
| **Prérequis** | Lab 2.38 (NETCONF, RESTCONF, YANG), lab 2.37 (Python) |
| **Technologies** | NETCONF sur IOS-XE : base candidate (`netconf-yang feature candidate-datastore`), `lock`, `edit-config`, `validate`, `discard-changes`, `commit` confirmé avec `persist`, `cancel-commit` ; transaction sur plusieurs équipements en tout ou rien ; `ncclient` et exécution en parallèle (`ThreadPoolExecutor`) ; RESTCONF avec `requests` (sessions, `PATCH` ciblé, idempotence, nouvel essai) ; modèles natifs et IETF ; gabarits XML Jinja2 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : NETCONF sur IOS-XE : base candidate (`netconf-yang feature candidate-datastore`) · `lock` · `edit-config` · `validate` · `discard-changes` · `commit` confirmé avec `persist` · `cancel-commit` ; transaction sur plusieurs équipements en tout ou rien ; `ncclient` et exécution en parallèle (`ThreadPoolExecutor`) ; RESTCONF avec `requests` (sessions, `PATCH` ciblé, idempotence, nouvel essai) ; modèles natifs et IETF ; gabarits XML Jinja2
> - **Points du blueprint** : ENCOR v1.2 6.2 (Python), 6.4 (NETCONF, RESTCONF), 6.5 (YANG) ; hors CCIE EI : automatisation (DEVCOR, ENAUTO)
> - **Avant de commencer** : Lab 2.38 (NETCONF, RESTCONF, YANG), lab 2.37 (Python)
> - **Au programme** : 10 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 25 min · P3 ≈ 1 h 35 · P4 ≈ 50 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Automatisation](../../docs/fiches/automatisation.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les scripts du lab 2.38 configurent un routeur à la fois, et rien ne garantit que tout le parc finit dans le même état : si le troisième routeur refuse une modification, les deux premiers l'ont déjà appliquée. NetCorp veut des changements **transactionnels** : appliqués partout ou nulle part, et retirés automatiquement si le réseau ne fonctionne plus après coup. Et pour un parc de centaines de routeurs, les opérations doivent tourner **en parallèle**.

## Objectifs

- Activer et utiliser la base candidate et le *commit* confirmé.
- Écrire une transaction NETCONF sur plusieurs équipements, en tout ou rien, avec retour arrière automatique.
- Paralléliser des opérations NETCONF et RESTCONF, et mesurer le gain.
- Écrire des modifications RESTCONF ciblées et idempotentes.

## Topologie

![Topologie du lab 3.25](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 1 × Ubuntu Server 24.04, 3 × Catalyst 8000V 17.9.4a  
**RAM estimée** : ~13.2 Go · Fichier EVE : [`eve/Lab-3-25-NETCONF-Echelle.zip`](eve/Lab-3-25-NETCONF-Echelle.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **AUTO** | e0 | `10.0.99.20/24` | R1 Gi1 |
| **AUTO** | e1 | - | INTERNET (réseau) |
| **R1** | GigabitEthernet1 | `10.0.99.1/24` | AUTO e0 |
| **R1** | GigabitEthernet2 | `10.0.12.1/30` | R2 Gi1 |
| **R1** | GigabitEthernet3 | `10.0.13.1/30` | R3 Gi1 |
| **R1** | Loopback0 | `10.255.0.1/32` | Administration |
| **R2** | GigabitEthernet1 | `10.0.12.2/30` | R1 Gi2 |
| **R2** | Loopback0 | `10.255.0.2/32` | Administration |
| **R3** | GigabitEthernet1 | `10.0.13.2/30` | R1 Gi3 |
| **R3** | Loopback0 | `10.255.0.3/32` | Administration |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Service à déployer | `Loopback100` en `10.100.0.<n>/32` (n = 1, 2, 3), annoncée par OSPF |
| Accès | NETCONF (port 830) et RESTCONF (HTTPS) avec `admin` / `NetCorp!2026` |

## Mise en place

1. Importe `eve/Lab-3-25-NETCONF-Echelle.zip` ; les trois Catalyst 8000V démarrent avec NETCONF et RESTCONF déjà actifs (lab 2.38).
2. Sur AUTO : lance [`preparation-auto.sh`](configs/initial/AUTO/preparation-auto.sh), active l'environnement Python et exporte `NETCORP_PASS`.

## Tâches

### Partie 1 : la base candidate

**Tâche 1.** Lance [`01_capacites.py`](configs/solution/AUTO/programmabilite/01_capacites.py) : quelles capacités de transaction annoncent les routeurs ? Active la base candidate sur les trois routeurs (`netconf-yang feature candidate-datastore`) et relance. Quelles capacités sont apparues ?

**Tâche 2.** Avec la base candidate active, peut-on encore écrire directement dans `running` en NETCONF ? Essaie, et explique le modèle « préparer, valider, publier ».

**Tâche 3.** Sur R1 seul, à la main (script ou `ncclient` interactif) : `lock`, `edit-config` dans `candidate`, `get-config` de `candidate` puis de `running` (différence ?), `discard-changes`, `unlock`.

### Partie 2 : en parallèle

**Tâche 4.** Lance [`02_collecte_parallele.py`](configs/solution/AUTO/programmabilite/02_collecte_parallele.py) : durée séquentielle et parallèle, en NETCONF et en RESTCONF. Extrapole à 500 routeurs. Qu'est-ce qui limite le nombre de connexions simultanées raisonnable ?

### Partie 3 : la transaction

**Tâche 5.** Lis puis lance [`03_transaction.py`](configs/solution/AUTO/programmabilite/03_transaction.py) avec `--erreur R3`. Que se passe-t-il sur R1 et R2, et pourquoi n'ont-ils rien gardé ?

**Tâche 6.** Lance-le sans option : `Loopback100` est créée partout, AUTO joint les trois adresses, la transaction est confirmée. Combien de temps les routeurs auraient-ils attendu la confirmation ?

**Tâche 7.** Supprime les `Loopback100`, puis relance avec `--sans-confirmer` et observe les routeurs pendant 60 secondes (`show ip interface brief`, journaux). Que s'est-il passé, et qu'est-ce que cela protège (pense à une modification qui coupe l'accès au routeur lui-même) ?

**Tâche 8.** Pendant que la transaction attend sa confirmation, lance une seconde fois le script dans un autre terminal : que répond le verrou ?

### Partie 4 : RESTCONF à l'échelle

**Tâche 9.** [`04_restconf_descriptions.py`](configs/solution/AUTO/programmabilite/04_restconf_descriptions.py) applique les descriptions de [`liens.yaml`](configs/solution/AUTO/programmabilite/liens.yaml) en `PATCH`, en parallèle. Lance-le deux fois : que fait la seconde exécution ? Pourquoi `PATCH` sur la feuille `description` plutôt que `PUT` sur l'interface ?

**Tâche 10.** *(Papier)* Que manque-t-il à ce script de transaction pour un vrai parc (journalisation, reprise, sous-ensembles, durée du verrou) ? Que proposent des outils comme Nornir ou les contrôleurs (NSO, Catalyst Center) ?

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
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| `01_capacites.py` après la tâche 1 | `candidate`, `validate`, `confirmed-commit` à `oui` sur les trois routeurs |
| `03_transaction.py --erreur R3` | Échec à la préparation sur R3, abandon partout, aucune `Loopback100` |
| `03_transaction.py` | Préparation, *commit* confirmé, *ping*, confirmation : OK partout |
| `--sans-confirmer` | `Loopback100` présente, puis retirée seule au bout de 60 s |
| Seconde exécution de `04_restconf_descriptions.py` | `rien a changer` sur les trois routeurs |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `01_capacites.py` après la tâche 1 → `candidate`, `validate`, `confirmed-commit` à `oui` sur les trois routeurs
> - [ ] `03_transaction.py --erreur R3` → Échec à la préparation sur R3, abandon partout, aucune `Loopback100`
> - [ ] `03_transaction.py` → Préparation, *commit* confirmé, *ping*, confirmation : OK partout
> - [ ] `--sans-confirmer` → `Loopback100` présente, puis retirée seule au bout de 60 s
> - [ ] Seconde exécution de `04_restconf_descriptions.py` → `rien a changer` sur les trois routeurs
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : NETCONF sur IOS-XE : base candidate (`netconf-yang feature candidate-datastore`) · `lock` · `edit-config` · `validate` · `discard-changes` · `commit` confirmé avec `persist` · `cancel-commit` ; transaction sur plusieurs équipements en tout ou rien ; `ncclient` et exécution en parallèle (`ThreadPoolExecutor`) ; RESTCONF avec `requests` (sessions, `PATCH` ciblé, idempotence, nouvel essai) ; modèles natifs et IETF ; gabarits XML Jinja2.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : où est l'erreur ?</summary>

`10.100.0.300` n'est pas une adresse IPv4 valide : le modèle YANG la refuse dès l'`edit-config`. Le script ne publie rien tant que **tous** les routeurs n'ont pas préparé et validé.
</details>

## Pour aller plus loin

- Réécris la transaction avec Nornir (`nornir_netconf` ou `nornir_scrapli`) et compare.
- Ajoute la sauvegarde de `running` de chaque routeur avant la transaction, et la comparaison après.
- Écris la même modification avec un modèle OpenConfig au lieu du modèle natif.

## Questions d'entretien

1. À quoi sert la base candidate ?
2. Qu'est-ce qu'un *commit* confirmé, et à quoi sert `persist` ?
3. Comment obtenir un changement en tout ou rien sur plusieurs équipements ?
4. NETCONF ou RESTCONF : lequel pour des transactions, lequel pour des lectures simples ?
5. Pourquoi paralléliser, et jusqu'où ?
6. Qu'est-ce qu'une écriture idempotente en RESTCONF ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/AUTO/programmabilite/`](configs/solution/AUTO/programmabilite/).
