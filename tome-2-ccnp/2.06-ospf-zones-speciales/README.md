# Lab 2.06 · OSPF : zones stub, totally stubby, NSSA et résumés

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.2.b (zones, résumés, filtrage) ; ENARSI v1.2 1.10.c (types de zones) et 1.5 (résumés) ; CCIE EI 1.4 |
| **Prérequis** | Lab 2.05 |
| **Technologies** | Zones *stub*, *totally stubby*, NSSA et *totally NSSA*, LSA de type 7 et traduction en type 5, route par défaut dans les zones spéciales, résumés interzones (`area range`) et externes (`summary-address`), route de rejet vers `Null0` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Zones *stub* · *totally stubby* · NSSA et *totally NSSA* · LSA de type 7 et traduction en type 5 · route par défaut dans les zones spéciales · résumés interzones (`area range`) et externes (`summary-address`) · route de rejet vers `Null0`
> - **Points du blueprint** : ENCOR v1.2 3.2.b (zones, résumés, filtrage) ; ENARSI v1.2 1.10.c (types de zones) et 1.5 (résumés) ; CCIE EI 1.4
> - **Avant de commencer** : Lab 2.05
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 15 min · P2 ≈ 50 min · P3 ≈ 1 h 05 · P4 ≈ 50 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les petits sites de NetCorp tournent sur des routeurs modestes, reliés au siège par un seul chemin. Pourquoi leur faire porter toute la base OSPF, routes externes comprises, alors qu'ils n'ont qu'une sortie ? Tu vas alléger la zone 10 (un site de production), puis traiter la zone 20, qui a une particularité : elle héberge elle-même des liaisons vers des partenaires, injectées par redistribution. Enfin, tu résumeras les préfixes pour que le backbone ne voie qu'une route par site.

## Objectifs

- Mesurer ce que chaque type de zone retire de la base OSPF et de la table de routage.
- Comprendre pourquoi une zone *stub* ne peut pas contenir d'ASBR, et ce que résout la NSSA.
- Suivre un LSA de type 7 jusqu'à sa traduction en type 5.
- Donner une route par défaut à chaque zone spéciale.
- Résumer des routes interzones et externes, et comprendre la route de rejet.

## Topologie

![Topologie du lab 2.06](topology.svg)

<!-- labgen:resources:start -->
**5 nœuds** : 5 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-06-OSPF-Zones-Speciales.zip`](eve/Lab-2-06-OSPF-Zones-Speciales.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/1 | `10.1.2.1/24` | R2 e0/1 |
| **R1** | Ethernet0/2 | `10.1.3.1/24` | R3 e0/2 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router ID, zone 0 |
| **R1** | Loopback10 | `203.0.113.1/24` | Externe (redistribué) |
| **R2** | Ethernet0/0 | `10.2.4.2/24` | R4 e0/0 |
| **R2** | Ethernet0/1 | `10.1.2.2/24` | R1 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router ID, zone 0 |
| **R3** | Ethernet0/0 | `10.3.5.3/24` | R5 e0/0 |
| **R3** | Ethernet0/2 | `10.1.3.3/24` | R1 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router ID, zone 0 |
| **R4** | Ethernet0/0 | `10.2.4.4/24` | R2 e0/0 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router ID, zone 10 |
| **R4** | Loopback1 | `10.10.0.1/24` | LAN, zone 10 |
| **R4** | Loopback2 | `10.10.1.1/24` | LAN, zone 10 |
| **R4** | Loopback3 | `10.10.2.1/24` | LAN, zone 10 |
| **R4** | Loopback4 | `10.10.3.1/24` | LAN, zone 10 |
| **R5** | Ethernet0/0 | `10.3.5.5/24` | R3 e0/0 |
| **R5** | Loopback0 | `10.255.0.5/32` | Router ID, zone 20 |
| **R5** | Loopback1 | `10.20.0.1/24` | LAN, zone 20 |
| **R5** | Loopback10 | `172.20.0.1/24` | Partenaire (redistribué) |
| **R5** | Loopback11 | `172.20.1.1/24` | Partenaire (redistribué) |
| **R5** | Loopback12 | `172.20.2.1/24` | Partenaire (redistribué) |
| **R5** | Loopback13 | `172.20.3.1/24` | Partenaire (redistribué) |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-06-OSPF-Zones-Speciales.zip` et démarre tous les nœuds.
2. OSPF tourne déjà : trois zones **normales**, liens en type *point-to-point* (pas de DR, donc pas de LSA de type 2). R1 injecte une route par défaut et `203.0.113.0/24` ; R5 injecte les quatre réseaux de partenaires `172.20.0.0/24` à `172.20.3.0/24`.

## Règles

- La zone 10 n'a qu'une sortie (R2) : elle doit porter le moins d'informations possible.
- La zone 20 doit continuer à annoncer les réseaux des partenaires au reste du domaine.
- Le backbone ne doit voir qu'**une** route pour les LAN de la zone 10 et **une** pour les partenaires.
- Toutes les zones doivent pouvoir joindre `203.0.113.1`.

## Tâches

### Partie 1 : l'état de départ

**Tâche 1.** Sur R4 et R5, relève le nombre de LSA de chaque type (`show ip ospf database database-summary`) et le nombre de routes OSPF (`show ip route ospf | count`… ou compte-les). Note aussi ce que R4 utilise pour joindre `203.0.113.1`.

### Partie 2 : la zone 10

**Tâche 2.** Configure la zone 10 en *stub* sur **R2 seulement**, puis attends 40 s. Que devient l'adjacence R2–R4 ? Trouve la cause avec un `debug` adapté, puis termine la configuration.

**Tâche 3.** Relève de nouveau la base et la table de R4. Quels LSA ont disparu ? Comment R4 joint-il maintenant `203.0.113.1` ?

**Tâche 4.** Passe la zone 10 en *totally stubby*. Sur quel(s) routeur(s) la commande est-elle nécessaire ? Relève la base et la table de R4.

### Partie 3 : la zone 20

**Tâche 5.** *(Papier)* Pourquoi la zone 20 ne peut-elle pas devenir *stub* ?

**Tâche 6.** Configure la zone 20 en NSSA. Sur R5, comment apparaissent les réseaux des partenaires dans la base ? Sur R1, comment apparaissent-ils, et qui les annonce ?

**Tâche 7.** R5 joint-il encore `203.0.113.1` ? Corrige sur **R3** en lui faisant injecter une route par défaut dans la zone 20. Quel type de LSA, quel type de route ?

**Tâche 8.** *(Essai)* Ajoute `no-summary` à la NSSA sur R3. Que gagne R5 ? Quelle route par défaut est utilisée, et pourquoi ? Remets ensuite la configuration de la tâche 7.

### Partie 4 : les résumés

**Tâche 9.** Sur l'ABR qui convient, résume les quatre LAN de la zone 10 en une seule route. Vérifie sur R1 et sur R3. Que trouves-tu de nouveau dans la table de R2, et à quoi cela sert-il ?

**Tâche 10.** Résume les quatre réseaux des partenaires en une seule route externe, **sans toucher à R5**. Sur quel routeur, avec quelle commande, et pourquoi pas `area range` ?

**Tâche 11.** Sur R4, éteins `Loopback4` (`10.10.3.0/24`). Le résumé est-il toujours annoncé ? Que se passe-t-il pour un paquet envoyé de R1 vers `10.10.3.1` ? Rallume l'interface.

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

## Vérifications et résultats attendus (fin du lab)

| Commande | Résultat attendu |
|---|---|
| `show ip route ospf` (R4) | Une seule route : `O*IA 0.0.0.0/0` via R2 |
| `show ip ospf database database-summary` (R4) | 2 LSA de type 1, 1 de type 3, aucun de types 4, 5 et 7 |
| `show ip route ospf` (R5) | Routes `O IA`, et `O*N2 0.0.0.0/0` via R3 |
| `show ip ospf database nssa-external` (R5) | 4 LSA de R5 (`172.20.x.0`) et le défaut annoncé par R3 |
| `show ip route ospf` (R1) | `O IA 10.10.0.0/22`, `O E2 172.20.0.0/22` |
| `show ip route 10.10.0.0 255.255.252.0` (R2) | Route vers `Null0` (résumé) |
| R4, R5 → `203.0.113.1` | Ping OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip route ospf` (R4) → Une seule route : `O*IA 0.0.0.0/0` via R2
> - [ ] `show ip ospf database database-summary` (R4) → 2 LSA de type 1, 1 de type 3, aucun de types 4, 5 et 7
> - [ ] `show ip route ospf` (R5) → Routes `O IA`, et `O*N2 0.0.0.0/0` via R3
> - [ ] `show ip ospf database nssa-external` (R5) → 4 LSA de R5 (`172.20.x.0`) et le défaut annoncé par R3
> - [ ] `show ip route ospf` (R1) → `O IA 10.10.0.0/22`, `O E2 172.20.0.0/22`
> - [ ] `show ip route 10.10.0.0 255.255.252.0` (R2) → Route vers `Null0` (résumé)
> - [ ] R4, R5 → `203.0.113.1` → Ping OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Zones *stub* · *totally stubby* · NSSA et *totally NSSA* · LSA de type 7 et traduction en type 5 · route par défaut dans les zones spéciales · résumés interzones (`area range`) et externes (`summary-address`) · route de rejet vers `Null0`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : l'option dans les hellos</summary>

Le type de zone est porté par un bit d'option dans chaque *hello* (bit E pour les zones normales, bit N pour les NSSA). Deux routeurs ne deviennent voisins que si les bits concordent. `debug ip ospf hello`.
</details>

<details>
<summary>Tâche 4 : totally stubby</summary>

`no-summary` ne concerne que l'ABR : c'est lui qui génère (ou non) les LSA de type 3. Les autres routeurs de la zone gardent `area 10 stub`.
</details>

<details>
<summary>Tâche 7 : pas de défaut automatique en NSSA</summary>

Contrairement à la zone *stub*, une NSSA ne reçoit pas de route par défaut automatiquement. `area 20 nssa default-information-originate` sur l'ABR.
</details>

<details>
<summary>Tâche 10 : où résumer une route externe</summary>

`summary-address` résume des LSA externes, sur le routeur qui **génère** les LSA de type 5. Pour une NSSA, c'est l'ABR traducteur qui génère les type 5.
</details>

## Pour aller plus loin

- Ajoute `area 10 range 10.10.0.0 255.255.252.0 not-advertise` : tu filtres au lieu de résumer.
- Filtre un préfixe précis entre zones avec `area 10 filter-list prefix … in|out`.
- Ajoute un second ABR à la zone 20 et observe l'élection du traducteur NSSA (`show ip ospf` : *translator role*).

## Questions d'entretien

1. Quelles différences entre *stub*, *totally stubby*, NSSA et *totally NSSA* ?
2. Pourquoi une zone *stub* ne peut-elle pas contenir d'ASBR ni de lien virtuel ?
3. Qu'est-ce qu'un LSA de type 7 ? Qui le traduit, et en quoi ?
4. Pourquoi un résumé crée-t-il une route vers `Null0` sur le routeur qui le génère ?
5. Différence entre `area range` et `summary-address` ?
6. Quel risque présente un résumé quand l'un des sous-réseaux tombe ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg), [R4](configs/solution/R4.cfg) et [R5](configs/solution/R5.cfg).
