# Lab 4.04 · Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 1.2 (redistribution, filtrage, distance administrative), ENARSI 1.2, ENARSI 1.3 |
| **Prérequis** | Labs 2.10, 4.01 et 4.02 |
| **Technologies** | Redistribution mutuelle en deux points, métrique d'amorçage, réinjection et boucles, conditions de course à la convergence, étiquettes de route, distance administrative par préfixe, redistribution EIGRP vers EIGRP, résumé vers un partenaire et routes de rejet, résumé d'ASBR OSPF avec étiquette, `discard-route` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Redistribution mutuelle en deux points · métrique d'amorçage · réinjection et boucles · conditions de course à la convergence · étiquettes de route · distance administrative par préfixe · redistribution EIGRP vers EIGRP · résumé vers un partenaire et routes de rejet · résumé d'ASBR OSPF avec étiquette · `discard-route`
> - **Points du blueprint** : CCIE EI v1.1 1.2 (redistribution, filtrage, distance administrative), ENARSI 1.2, ENARSI 1.3
> - **Avant de commencer** : Labs 2.10, 4.01 et 4.02
> - **Au programme** : 8 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 30 · P2 ≈ 1 h 00 · P3 ≈ 1 h 30 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Redistribution](../../docs/fiches/redistribution.md) · [EIGRP](../../docs/fiches/eigrp.md) · [OSPF](../../docs/fiches/ospf.md) · [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le siège tourne en OSPF, la production en EIGRP, et un partenaire en EIGRP 200. Deux routeurs, R2 et R3, redistribuent entre OSPF et EIGRP, « pour la redondance ». Depuis, certaines routes changent de chemin après chaque redémarrage, et le partenaire reçoit tout le plan d'adressage. Tu dois rendre la redistribution **déterministe**, **sans boucle** et **résiliente**.

## Règles

- Pas de route statique, pas de modification des métriques des interfaces.
- R1, R4 et R5 ne changent pas : tout se joue sur R2, R3 et R6.
- **PART** appartient au partenaire : n'y touche pas.

## Topologie

![Topologie du lab 4.04](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 6 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-04-Redistribution-Multipoint.zip`](eve/Lab-4-04-Redistribution-Multipoint.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **R1** | Ethernet0/0 | `10.0.12.1/30` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.0.13.1/30` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | Router-ID |
| **R1** | Loopback1 | `10.1.1.1/24` | Utilisateurs du siège (OSPF) |
| **R1** | Loopback2 | `10.1.200.1/24` | Laboratoire (connecté, redistribué dans OSPF) |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.0.24.1/30` | R4 e0/0 |
| **R2** | Loopback0 | `10.255.0.2/32` | Router-ID |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | R1 e0/1 |
| **R3** | Ethernet0/1 | `10.0.35.1/30` | R5 e0/0 |
| **R3** | Loopback0 | `10.255.0.3/32` | Router-ID |
| **R4** | Ethernet0/0 | `10.0.24.2/30` | R2 e0/1 |
| **R4** | Ethernet0/1 | `10.0.45.1/30` | R5 e0/1 |
| **R4** | Ethernet0/2 | `10.0.46.1/30` | R6 e0/0 |
| **R4** | Loopback0 | `10.255.0.4/32` | Router-ID |
| **R5** | Ethernet0/0 | `10.0.35.2/30` | R3 e0/1 |
| **R5** | Ethernet0/1 | `10.0.45.2/30` | R4 e0/1 |
| **R5** | Ethernet0/2 | `10.0.56.1/30` | R6 e0/1 |
| **R5** | Loopback0 | `10.255.0.5/32` | Router-ID |
| **R6** | Ethernet0/0 | `10.0.46.2/30` | R4 e0/2 |
| **R6** | Ethernet0/1 | `10.0.56.2/30` | R5 e0/2 |
| **R6** | Ethernet0/2 | `10.0.67.1/30` | PART e0/0 |
| **R6** | Loopback0 | `10.255.0.6/32` | Router-ID |
| **R6** | Loopback1 | `10.6.1.1/24` | Site de production (EIGRP) |
| **R6** | Loopback2 | `10.6.2.1/24` | Site de production (EIGRP) |
| **PART** | Ethernet0/0 | `10.0.67.2/30` | R6 e0/2 |
| **PART** | Loopback1 | `172.20.1.1/24` | Réseau du partenaire |
| **PART** | Loopback2 | `172.20.2.1/24` | Réseau du partenaire |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| OSPF | Processus 1, aire 0 : R1, et les liens R1–R2, R1–R3 ; R1 redistribue `10.1.200.0/24` (connecté) |
| EIGRP 100 | R4, R5, R6, et les liens R2–R4, R3–R5 |
| EIGRP 200 | R6–PART ; le partenaire annonce `172.20.1.0/24` et `172.20.2.0/24` |
| Métrique d'amorçage vers EIGRP | `10000 100 255 1 1500` |
| Étiquettes à utiliser | `100` : route née dans EIGRP 100 ; `110` : route née dans OSPF ; `200` : route du partenaire |

## Mise en place

Importe `eve/Lab-4-04-Redistribution-Multipoint.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : comprendre l'existant

**Tâche 1.** Pour R2 et R3, remplis un tableau : pour `10.1.1.0/24`, `10.1.200.0/24`, `10.6.1.0/24` et `172.20.1.0/24`, donne le protocole, le type de route, la distance administrative et le prochain saut. Dessine le trajet réel de chacun de ces préfixes depuis R4. Qu'est-ce qui est sous-optimal ?

**Tâche 2.** R3 est censé redistribuer OSPF dans EIGRP, mais aucune route OSPF n'en sort. Pourquoi ? Corrige.

**Tâche 3.** Fais `clear ip route *` sur R2, attends la convergence, puis sur R3. Recommence dans l'ordre inverse. Lance à chaque fois un `traceroute 172.20.1.1` depuis R4 et depuis R5. Décris ce que tu observes, et explique le mécanisme : pourquoi le résultat dépend-il de l'ordre ?

### Partie 2 : rendre la redistribution sûre

**Tâche 4.** Une route ne doit jamais revenir dans le domaine où elle est née. Mets en place des étiquettes à chaque point de redistribution, dans les deux sens. Refais l'expérience de la tâche 3 : la boucle a-t-elle disparu ? Le routage est-il optimal ?

**Tâche 5.** R2 et R3 doivent toujours utiliser le chemin **natif** d'une route (par EIGRP pour une route née dans EIGRP, par OSPF pour une route née dans OSPF), l'autre chemin restant un secours. Trouve quelles routes posent encore problème après la tâche 4, et corrige avec une distance administrative ciblée. Teste : coupe le lien R2–R4, puis le lien R1–R3 ; chaque fois, tout doit rester joignable de partout.

### Partie 3 : le partenaire et les résumés

**Tâche 6.** Le partenaire ne doit recevoir qu'une route par défaut. Le domaine EIGRP 100 ne doit accepter du partenaire que des préfixes de `172.20.0.0/16` (jusqu'au `/24`), marqués `200`. Vérifie qu'aucune route par défaut n'apparaît dans EIGRP 100 ou OSPF : explique pourquoi c'est un vrai risque ici.

**Tâche 7.** R1 ne doit plus voir le site de production qu'à travers `10.6.0.0/16`, annoncé par R2 et R3. Une fois fait, lance depuis R1 `ping 10.6.99.1` puis `traceroute 10.6.99.1` (ce sous-réseau n'existe pas). Que se passe-t-il, et pourquoi ? Corrige. Vérifie aussi que le résumé ne repart pas dans EIGRP.

**Tâche 8.** *(Papier)* Écris, en cinq règles au plus, ta méthode pour une redistribution mutuelle en plusieurs points. Quand préférer une redistribution dans un seul sens accompagnée d'une route par défaut ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
>   - Le `subnets` d'OSPF n'existe plus sur IOS XE récent (toujours implicite) mais reste nécessaire sur les IOS classiques : sans lui, seules les routes en classe pleine passent.
>   - Les routes externes OSPF E2 gardent la métrique de redistribution tout au long du domaine : entre deux ASBR qui annoncent le même préfixe avec la même métrique, c'est le **coût vers l'ASBR** qui départage.
> - **EIGRP** ([fiche](../../docs/fiches/eigrp.md))
>   - Les **valeurs K** doivent être identiques entre voisins ; et le numéro d'AS (ou le `autonomous-system` du mode nommé) aussi : sinon aucun voisin, sans message clair.
>   - Le résumé automatique (`auto-summary`) est désactivé par défaut sur les IOS récents mais pas sur tous : vérifie `show ip protocols` avant de chercher ailleurs une route manquante.
>   - `variance` ne répartit que sur des chemins qui satisfont la **condition de faisabilité** (RD < FD) : un chemin non faisable n'apparaît jamais, quelle que soit la variance.
>   - Un routeur `eigrp stub` n'annonce que ses routes connectées et résumées : si un stub est au milieu d'un chemin (transit), les routes derrière lui disparaissent ; d'où le `leak-map`.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **Haute disponibilité et convergence** ([fiche](../../docs/fiches/fhrp.md))
>   - BFD doit être activé dans le protocole (`bfd all-interfaces` ou `neighbor … fall-over bfd`) **en plus** de `bfd interval` sur l'interface : l'un sans l'autre ne crée aucune session (`show bfd neighbors` vide).
>   - BFD en mode écho a besoin que le voisin réponde aux paquets dont la source est l'adresse locale : `no ip redirects` sur l'interface, et uRPF strict le casse.
>   - Les temporisateurs rapides (OSPF `hello 1 dead 3`, HSRP msec) ne servent à rien si le **lien physique** met 5 s à être détecté down (`carrier-delay`), ou si le switch intermédiaire masque la coupure : BFD existe pour ça.
>   - LFA ne protège que si une **alternative sans boucle** existe topologiquement (triangle, pas carré) ; `show ip ospf rib` / `show ip route … repair-paths` le dit, pas la configuration.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip route 172.20.1.0` (R2 / R3) | `D EX`, distance 170, vers R4 / R5 |
| `show ip route 10.1.200.0` (R2 / R3) | `O E2`, distance 110, vers R1 |
| `show ip route 10.6.0.0 255.255.0.0 longer-prefixes` (R1) | `10.6.0.0/16` seul, `O E2`, par R2 et R3, étiquette 100 |
| `show ip route 10.1.1.0` (R4) | `D EX`, étiquette 110 |
| `show ip eigrp topology 172.20.1.0/24` (R4) | Externe, étiquette 200, venue de R6 |
| `show ip route` (PART) | Route par défaut seulement, plus les réseaux propres |
| `traceroute 10.6.99.1` (R1) | Rejeté par R2 ou R3, pas de boucle |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip route 172.20.1.0` (R2 / R3) → `D EX`, distance 170, vers R4 / R5
> - [ ] `show ip route 10.1.200.0` (R2 / R3) → `O E2`, distance 110, vers R1
> - [ ] `show ip route 10.6.0.0 255.255.0.0 longer-prefixes` (R1) → `10.6.0.0/16` seul, `O E2`, par R2 et R3, étiquette 100
> - [ ] `show ip route 10.1.1.0` (R4) → `D EX`, étiquette 110
> - [ ] `show ip eigrp topology 172.20.1.0/24` (R4) → Externe, étiquette 200, venue de R6
> - [ ] `show ip route` (PART) → Route par défaut seulement, plus les réseaux propres
> - [ ] `traceroute 10.6.99.1` (R1) → Rejeté par R2 ou R3, pas de boucle
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Redistribution mutuelle en deux points · métrique d'amorçage · réinjection et boucles · conditions de course à la convergence · étiquettes de route · distance administrative par préfixe · redistribution EIGRP vers EIGRP · résumé vers un partenaire et routes de rejet · résumé d'ASBR OSPF avec étiquette · `discard-route`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3</summary>

Regarde les distances : 170 pour une externe EIGRP, 110 pour une externe OSPF. Quand R2 apprend par OSPF une copie (redistribuée par R3) d'une route qu'il connaît en externe EIGRP, laquelle gagne ? Et que fait-il ensuite de cette route, puisqu'il redistribue OSPF dans EIGRP ?
</details>

<details>
<summary>Tâche 7</summary>

Le résumé crée sur R2 une route de rejet vers `Null0`. Quelle est sa distance administrative, comparée au résumé identique annoncé par R3 ?
</details>

## Pour aller plus loin

- Remplace la distance par préfixe de la tâche 5 par une solution fondée uniquement sur les étiquettes (filtrage en entrée), et compare la résilience.
- Ajoute un troisième point de redistribution (lien R1–R5) et vérifie que ta méthode tient.
- Refais le lab avec BGP à la place d'EIGRP 200 pour le partenaire.

## Questions d'entretien

1. Pourquoi la redistribution mutuelle en plusieurs points crée-t-elle des boucles ?
2. Quelles sont les distances administratives d'EIGRP interne, EIGRP externe, OSPF et eBGP, et en quoi posent-elles problème ici ?
3. Comment les étiquettes empêchent-elles la réinjection ?
4. Pourquoi faut-il une métrique d'amorçage pour redistribuer dans EIGRP ?
5. Qu'est-ce qu'une route de rejet, et quand devient-elle dangereuse ?
6. Comment rendre un comportement de redistribution déterministe ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
