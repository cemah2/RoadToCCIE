# Lab 2.07 · OSPF : lien virtuel, authentification et filtrage

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.2.b (filtrage) ; ENARSI v1.2 1.10.b (voisinage et authentification), 1.10.c (lien virtuel) ; CCIE EI 1.4 |
| **Prérequis** | Labs 2.05 et 2.06 |
| **Technologies** | Lien virtuel à travers une zone de transit, authentification MD5 par zone, HMAC-SHA-256 par *key chain*, authentification du lien virtuel, `area filter-list`, `distribute-list in`, `passive-interface default` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Lien virtuel à travers une zone de transit · authentification MD5 par zone · HMAC-SHA-256 par *key chain* · authentification du lien virtuel · `area filter-list` · `distribute-list in` · `passive-interface default`
> - **Points du blueprint** : ENCOR v1.2 3.2.b (filtrage) ; ENARSI v1.2 1.10.b (voisinage et authentification), 1.10.c (lien virtuel) ; CCIE EI 1.4
> - **Avant de commencer** : Labs 2.05 et 2.06
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 00 · P2 ≈ 1 h 00 · P3 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp a racheté une usine. Son réseau OSPF (zone 2) a été raccordé au routeur R3 du site de transit, lui-même en zone 1. Personne n'a vérifié que la zone 2 touchait la zone 0 : le siège ne voit pas l'usine. Une fois le raccordement réparé, l'équipe sécurité exige que les échanges OSPF soient authentifiés, et que le réseau du laboratoire de l'usine ne soit jamais annoncé hors de la zone 2.

## Objectifs

- Diagnostiquer une zone qui ne touche pas le backbone et la réparer avec un lien virtuel.
- Authentifier OSPF par zone (MD5) et par interface (HMAC-SHA-256), et comprendre le cas particulier du lien virtuel.
- Filtrer des LSA de type 3 sur un ABR, et des routes à l'installation sur un routeur.
- Savoir ce que chaque méthode de filtrage filtre vraiment : le LSA ou la route.

## Topologie

![Topologie du lab 2.07](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 4 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.3 Go · Fichier EVE : [`eve/Lab-2-07-OSPF-Securite-Filtrage.zip`](eve/Lab-2-07-OSPF-Securite-Filtrage.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.1.2.1/24` | R2 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router ID, zone 0 |
| **R1** | Loopback1 | `10.0.1.1/24` | LAN du siège, zone 0 |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.2.3.2/24` | R3 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router ID, zone 0 |
| **R3** | Ethernet0/1 | `10.2.3.3/24` | R2 e0/1 |
| **R3** | Ethernet0/2 | `10.3.4.3/24` | R4 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router ID, zone 1 |
| **R4** | Ethernet0/2 | `10.3.4.4/24` | R3 e0/2 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router ID, zone 2 |
| **R4** | Loopback1 | `192.168.40.1/24` | Production, zone 2 |
| **R4** | Loopback2 | `192.168.41.1/24` | Bureaux, zone 2 |
| **R4** | Loopback3 | `192.168.42.1/24` | Supervision, zone 2 |
| **R4** | Loopback4 | `192.168.43.1/24` | Laboratoire, zone 2 |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-07-OSPF-Securite-Filtrage.zip` et démarre tous les nœuds.
2. OSPF est configuré sur les quatre routeurs (liens en *point-to-point*, interfaces passives par défaut). Aucun lien virtuel, aucune authentification, aucun filtrage.

## Règles

- Clé MD5 de la zone 0 : `Ospf!Backbone` (identifiant 1).
- Clé de la zone 1 : *key chain* `OSPF-ZONE1`, clé 1 `Ospf!Zone1`, HMAC-SHA-256.
- Le laboratoire (`192.168.43.0/24`) ne doit apparaître dans **aucune** base OSPF hors de la zone 2.
- R1 ne doit pas utiliser OSPF pour joindre la supervision de l'usine (`192.168.42.0/24`) : elle passera plus tard par un autre chemin.

## Tâches

### Partie 1 : l'usine invisible

**Tâche 1.** Depuis R1, pingue `192.168.40.1`. Regarde les tables de routage de R1, R2 et R4, puis la sortie de `show ip ospf` sur R3. Explique précisément pourquoi la zone 2 est isolée.

**Tâche 2.** Répare avec un lien virtuel. Entre quels routeurs, à travers quelle zone, en désignant les extrémités par quoi ? Vérifie avec `show ip ospf virtual-links` et `show ip ospf neighbor`.

**Tâche 3.** *(Papier)* Pourquoi le lien virtuel est-il une solution de dépannage et pas une architecture ? Quelle serait la solution propre ici ?

### Partie 2 : l'authentification

**Tâche 4.** Active l'authentification MD5 de la zone 0 sur **R1 et R2** (activation au niveau de la zone, clé sur l'interface). Le voisinage R1–R2 remonte-t-il ? Que devient le lien virtuel ? Explique, puis corrige.

**Tâche 5.** Authentifie le lien R2–R3 (zone 1) en HMAC-SHA-256 avec la *key chain* demandée. Quelle clé protège les paquets du lien virtuel, qui passent pourtant par ce lien ?

**Tâche 6.** Sur R3, remplace temporairement la clé de la *key chain* par une valeur fausse. Combien de temps avant la chute du voisinage ? Quel message obtiens-tu avec `debug ip ospf adj` ? Remets la bonne clé.

### Partie 3 : le filtrage

**Tâche 7.** Empêche le laboratoire (`192.168.43.0/24`) de sortir de la zone 2. Sur quel routeur, avec quelle commande ? Vérifie dans les **bases** OSPF de R2 et R1, pas seulement dans leurs tables de routage.

**Tâche 8.** Sur R1 seulement, empêche l'installation de la route vers la supervision (`192.168.42.0/24`). Compare la base OSPF et la table de routage de R1. Que voit R2 ?

**Tâche 9.** *(Papier)* Pourquoi `distribute-list out` ne marche-t-il pas pour filtrer des routes OSPF internes ? Dans quel cas fonctionne-t-il ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
>   - Dans une zone *stub* ou *totally stubby*, **tous** les routeurs de la zone doivent avoir `area X stub` ; un seul oublié et les adjacences tombent (bit E du Hello).
>   - `default-information originate` n'injecte la route par défaut que si le routeur en possède une ; avec `always`, il l'annonce même sans, ce qui crée un trou noir si l'opérateur tombe.
>   - `passive-interface default` coupe aussi les Hello sur les liens vers les voisins : il faut ensuite `no passive-interface` sur chacun d'eux.
>   - Une route redistribuée en NSSA (type 7) n'est traduite en type 5 que par l'ABR qui a le **plus grand Router-ID** ; et l'adresse de transfert (FA) doit être joignable dans la zone 0, sinon la route est ignorée.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip ospf virtual-links` (R2) | `Virtual Link OSPF_VL0 to router 10.255.0.3 is up`, `Message digest authentication enabled` |
| `show ip ospf neighbor` (R2) | R1, R3 (sur Et0/1) et R3 (sur `OSPF_VL0`), tous `FULL` |
| `show ip ospf interface Ethernet0/1` (R2) | `Cryptographic authentication enabled`, `HMAC-SHA-256`, key chain `OSPF-ZONE1` |
| `show ip route ospf` (R1) | `192.168.40.0/24` et `192.168.41.0/24` ; ni `.42` ni `.43` |
| `show ip ospf database summary 192.168.42.0` (R1) | LSA présent |
| `show ip ospf database summary 192.168.43.0` (R1, R2) | Aucun LSA |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf virtual-links` (R2) → `Virtual Link OSPF_VL0 to router 10.255.0.3 is up`, `Message digest authentication enabled`
> - [ ] `show ip ospf neighbor` (R2) → R1, R3 (sur Et0/1) et R3 (sur `OSPF_VL0`), tous `FULL`
> - [ ] `show ip ospf interface Ethernet0/1` (R2) → `Cryptographic authentication enabled`, `HMAC-SHA-256`, key chain `OSPF-ZONE1`
> - [ ] `show ip route ospf` (R1) → `192.168.40.0/24` et `192.168.41.0/24` ; ni `.42` ni `.43`
> - [ ] `show ip ospf database summary 192.168.42.0` (R1) → LSA présent
> - [ ] `show ip ospf database summary 192.168.43.0` (R1, R2) → Aucun LSA
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Lien virtuel à travers une zone de transit · authentification MD5 par zone · HMAC-SHA-256 par *key chain* · authentification du lien virtuel · `area filter-list` · `distribute-list in` · `passive-interface default`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : être ABR</summary>

Pour Cisco (RFC 3509), un routeur n'agit comme ABR que s'il a une adjacence active dans la zone 0. Un ABR ne prend en compte, pour le routage entre zones, que les LSA de type 3 reçus de la zone 0.
</details>

<details>
<summary>Tâche 2 : les extrémités</summary>

`area <zone de transit> virtual-link <router-id du routeur d'en face>`, sur les deux routeurs. On désigne l'autre extrémité par son **identifiant de routeur**, pas par une adresse IP d'interface.
</details>

<details>
<summary>Tâche 4 : le lien virtuel est dans la zone 0</summary>

Un lien virtuel est une interface de la **zone 0**. `area 0 authentication message-digest` s'applique donc aussi à lui, et il lui faut sa propre clé.
</details>

<details>
<summary>Tâche 7 : filtrer un LSA de type 3</summary>

Seul l'ABR qui génère le LSA de type 3 peut l'empêcher d'exister : `area <zone> filter-list prefix <liste> in|out`.
</details>

## Pour aller plus loin

- Ajoute `ttl-security all-interfaces` (protection contre les paquets OSPF venus de loin) et vérifie que le lien virtuel ne s'en accommode pas sans `ttl-security hops`.
- Active `prefix-suppression` sur R2 et R3 : les réseaux de transit (`10.x.y.0/24`) disparaissent des tables, ce qui réduit la surface d'attaque.
- Remplace le lien virtuel par un tunnel GRE en zone 0 (lab 2.20) : compare les deux approches.

## Questions d'entretien

1. Dans quels cas utilise-t-on un lien virtuel ? Quelles restrictions sur la zone de transit ?
2. Quelles méthodes d'authentification propose OSPFv2 ? Laquelle recommandes-tu, et pourquoi ?
3. Pourquoi l'authentification de la zone 0 casse-t-elle souvent les liens virtuels ?
4. Différence entre `area filter-list`, `distribute-list in` et `area range … not-advertise` ?
5. Pourquoi un `distribute-list in` mal placé peut-il créer un trou noir ?
6. Comment changer une clé d'authentification OSPF sans coupure ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg) et [R4](configs/solution/R4.cfg).
