# Lab 2.14 · BGP : attributs et choix du meilleur chemin

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI v1.2 1.11 (BGP : choix du chemin, attributs) ; CCIE EI 1.5 |
| **Prérequis** | Lab 2.13 (même topologie : son état final est l'état initial de ce lab) |
| **Technologies** | Algorithme de choix du meilleur chemin, *weight*, *local preference*, AS-path et *prepend*, origine, MED, `route-map` entrante et sortante, `clear ip bgp … soft` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Algorithme de choix du meilleur chemin · *weight* · *local preference* · AS-path et *prepend* · origine · MED · `route-map` entrante et sortante · `clear ip bgp … soft`
> - **Points du blueprint** : ENARSI v1.2 1.11 (BGP : choix du chemin, attributs) ; CCIE EI 1.5
> - **Avant de commencer** : Lab 2.13 (même topologie : son état final est l'état initial de ce lab)
> - **Au programme** : 9 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 20 min · P3 ≈ 1 h 00 · P4 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Les sessions BGP de NetCorp fonctionnent (lab 2.13), mais personne ne maîtrise par où passe le trafic. La direction a fixé une politique :

- **trafic sortant** : tout par l'opérateur A (fibre), sauf le service de sauvegarde en ligne `9.9.9.0/24`, qui doit sortir par l'opérateur B ;
- **trafic entrant** : Internet doit joindre `203.0.113.0/24` par l'opérateur A, l'opérateur B ne servant qu'en secours.

## Objectifs

- Connaître par cœur l'ordre de l'algorithme de choix du meilleur chemin, et savoir lire pourquoi un chemin a gagné.
- Agir sur le trafic **sortant** avec *weight* et *local preference*, et comprendre leur portée.
- Agir sur le trafic **entrant** avec l'AS-path, et comprendre les limites de cette méthode.
- Connaître le rôle de l'origine et du MED.

## Topologie

![Topologie du lab 2.14](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Routeur opérateur (IOL-XE), 3 × Routeur IOL-XE 17.15  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-14-BGP-Attributs.zip`](eve/Lab-2-14-BGP-Attributs.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **TRANSIT** | Ethernet0/1 | `100.65.1.2/30` | ISPA e0/1 |
| **TRANSIT** | Ethernet0/2 | `100.65.2.2/30` | ISPB e0/1 |
| **TRANSIT** | Loopback1 | `8.8.8.8/24` | Préfixe Internet 8.8.8.0/24 |
| **TRANSIT** | Loopback2 | `9.9.9.9/24` | Préfixe Internet 9.9.9.0/24 |
| **TRANSIT** | Loopback3 | `1.1.1.1/24` | Préfixe Internet 1.1.1.0/24 |
| **ISPA** | Ethernet0/0 | `100.64.1.1/30` | R1 e0/1 |
| **ISPA** | Ethernet0/1 | `100.65.1.1/30` | TRANSIT e0/1 |
| **ISPA** | Loopback1 | `100.100.1.1/24` | Clients de l'opérateur A (100.100.0.0/16) |
| **ISPB** | Ethernet0/0 | `100.64.2.1/30` | R2 e0/1 |
| **ISPB** | Ethernet0/1 | `100.65.2.1/30` | TRANSIT e0/2 |
| **ISPB** | Loopback1 | `100.200.1.1/24` | Clients de l'opérateur B (100.200.0.0/16) |
| **R1** | Ethernet0/0 | `10.1.3.1/24` | R3 e0/0 |
| **R1** | Ethernet0/1 | `100.64.1.2/30` | ISPA e0/0 |
| **R1** | Ethernet0/2 | `10.1.2.1/24` | R2 e0/2 |
| **R1** | Loopback0 | `10.255.0.1/32` | iBGP, OSPF |
| **R2** | Ethernet0/0 | `10.2.3.2/24` | R3 e0/1 |
| **R2** | Ethernet0/1 | `100.64.2.2/30` | ISPB e0/0 |
| **R2** | Ethernet0/2 | `10.1.2.2/24` | R1 e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | iBGP, OSPF |
| **R3** | Ethernet0/0 | `10.1.3.3/24` | R1 e0/0 |
| **R3** | Ethernet0/1 | `10.2.3.3/24` | R2 e0/0 |
| **R3** | Loopback0 | `10.255.0.3/32` | iBGP, OSPF |
| **R3** | Loopback1 | `203.0.113.1/24` | Préfixe public de NetCorp |
| **R3** | Loopback2 | `172.16.10.1/24` | LAN interne (OSPF, jamais annoncé) |
<!-- labgen:addressing:end -->

## Mise en place

1. Importe `eve/Lab-2-14-BGP-Attributs.zip` et démarre tous les nœuds.
2. L'état de départ est l'état final du lab 2.13 : OSPF, sessions eBGP et iBGP établies, `203.0.113.0/24` annoncé par R3.

## Règles

- Ne modifie pas les routeurs des opérateurs.
- La politique doit s'appliquer à **tout** l'AS 65001, pas seulement à un routeur.
- Après chaque modification de politique, rafraîchis les sessions sans les couper.

## Tâches

### Partie 1 : l'algorithme

**Tâche 1.** *(Papier)* Écris dans l'ordre les critères de choix du meilleur chemin BGP sur IOS, au moins jusqu'à l'identifiant de routeur.

**Tâche 2.** Sur R3, pour `8.8.8.0/24` et `1.1.1.0/24`, identifie le critère qui a départagé les deux chemins. Utilise `show ip bgp 8.8.8.0` et justifie à partir de ta liste.

### Partie 2 : weight

**Tâche 3.** Sur R3 seulement, fais préférer le chemin de R2 pour `1.1.1.0/24` avec l'attribut *weight*. Vérifie sur R3, puis sur R1 et R2 : qu'ont-ils remarqué ? Retire ensuite ce réglage.

### Partie 3 : local preference

**Tâche 4.** Applique la politique de sortie avec la *local preference* : 200 pour tout ce qui vient de l'opérateur A, 300 pour `9.9.9.0/24` reçu de l'opérateur B. Sur quels routeurs, dans quel sens ?

**Tâche 5.** Sur R3, relève le chemin de `8.8.8.0/24`, `9.9.9.0/24` et `100.200.0.0/16`. Combien de chemins R3 voit-il pour chacun, maintenant ? Pourquoi R2 n'annonce-t-il plus ses chemins eBGP à R3 pour `8.8.8.0/24` ?

**Tâche 6.** Coupe le lien R1–opérateur A (les deux côtés). Que devient le trafic sortant ? Combien de temps la bascule prend-elle ? Rétablis le lien.

### Partie 4 : le trafic entrant

**Tâche 7.** Fais en sorte que le transitaire joigne `203.0.113.0/24` par l'opérateur A, en allongeant l'AS-path annoncé à l'opérateur B (deux fois de plus). Vérifie sur le transitaire.

**Tâche 8.** Regarde maintenant `show ip bgp 203.0.113.0` sur **ISPB**. Par où l'opérateur B joint-il NetCorp ? Pourquoi l'allongement ne suffit-il pas pour ses propres clients ? (La solution viendra au lab 2.15.)

**Tâche 9.** *(Papier)* Que signifient les codes d'origine `i`, `e` et `?` ? Dans quel cas le MED est-il comparé ? Pourquoi ne peut-on pas l'utiliser ici entre les deux opérateurs ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
>   - `network 203.0.113.0 mask 255.255.255.0` n'annonce que si **exactement** ce préfixe est dans la table de routage (d'où la route statique vers `Null0`).
>   - Après un changement de route map ou de filtre : `clear ip bgp * soft` (ou `soft in`/`out`), jamais `clear ip bgp *` en production (la session tombe).
>   - Les communautés ne partent pas par défaut : `neighbor … send-community [both]` sur **chaque** voisin concerné, sinon la politique de l'opérateur ne voit rien.
>   - Ordre de choix : weight > local pref > local > AS-path le plus court > origine > MED > eBGP sur iBGP > métrique IGP vers le prochain saut > plus ancien > RID le plus bas. Le MED ne se compare qu'entre routes **du même AS voisin** (sauf `bgp always-compare-med`).
>   - Un `aggregate-address` sans `summary-only` annonce le résumé **et** les composants ; avec `as-set`, le résumé hérite de toutes les communautés (dont éventuellement `no-export`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip bgp` (R3) | Meilleur chemin via `10.255.0.1` (R1), `LocPrf 200`, sauf `9.9.9.0/24` via `10.255.0.2`, `LocPrf 300` |
| `show ip bgp 8.8.8.0` (R2) | Meilleur chemin interne via R1 (préférence 200), chemin eBGP présent mais non choisi |
| `show ip bgp 203.0.113.0` (TRANSIT) | Meilleur chemin `65100 65001` ; l'autre est `65200 65001 65001 65001` |
| `traceroute 8.8.8.8 source Loopback1` (R3) | Par R1 et l'opérateur A |
| `traceroute 9.9.9.9 source Loopback1` (R3) | Par R2 et l'opérateur B |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp` (R3) → Meilleur chemin via `10.255.0.1` (R1), `LocPrf 200`, sauf `9.9.9.0/24` via `10.255.0.2`, `LocPrf 300`
> - [ ] `show ip bgp 8.8.8.0` (R2) → Meilleur chemin interne via R1 (préférence 200), chemin eBGP présent mais non choisi
> - [ ] `show ip bgp 203.0.113.0` (TRANSIT) → Meilleur chemin `65100 65001` ; l'autre est `65200 65001 65001 65001`
> - [ ] `traceroute 8.8.8.8 source Loopback1` (R3) → Par R1 et l'opérateur A
> - [ ] `traceroute 9.9.9.9 source Loopback1` (R3) → Par R2 et l'opérateur B
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Algorithme de choix du meilleur chemin · *weight* · *local preference* · AS-path et *prepend* · origine · MED · `route-map` entrante et sortante · `clear ip bgp … soft`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : un moyen mnémotechnique</summary>

« **W**e **L**ove **O**ranges **A**s **O**ranges **M**ean **P**ure **R**efreshment » : Weight, Local preference, Originated locally, AS-path, Origin, MED, Paths (eBGP avant iBGP), Router-ID… avec, entre les deux derniers, le coût IGP vers le prochain saut et l'ancienneté des chemins eBGP.
</details>

<details>
<summary>Tâche 3 : la portée de weight</summary>

*Weight* est propre à Cisco et **n'est jamais transmis** : il n'agit que sur le routeur où il est configuré.
</details>

<details>
<summary>Tâche 4 : agir à l'entrée</summary>

La *local preference* se règle quand la route **entre** dans l'AS, sur le routeur de bordure, avec une *route-map* `in` sur la session eBGP. Elle est ensuite transportée dans tout l'AS par l'iBGP.
</details>

## Pour aller plus loin

- Fais la même politique avec `bgp default local-preference` sur R2 au lieu d'une *route-map* sur R1. Quelle différence ?
- Active `bgp bestpath as-path multipath-relax` et `maximum-paths ibgp 2` sur R3 pour partager la charge entre les deux opérateurs.

## Questions d'entretien

1. Récite l'algorithme de choix du meilleur chemin BGP.
2. Différence entre *weight* et *local preference* ?
3. Comment influencer le trafic sortant ? Le trafic entrant ?
4. Pourquoi le *prepend* est-il une méthode imprécise ?
5. Quand le MED est-il comparé ? Que fait `bgp always-compare-med` ?
6. Pourquoi un routeur n'annonce-t-il qu'un seul chemin par préfixe ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [R3](configs/solution/R3.cfg).
