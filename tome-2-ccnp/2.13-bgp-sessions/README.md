# Lab 2.13 · BGP : sessions eBGP et iBGP

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENCOR v1.2 3.2.c (eBGP entre voisins directement connectés) ; ENARSI v1.2 1.11 (BGP interne et externe) ; CCIE EI 1.5 |
| **Prérequis** | Lab 2.05 (OSPF) |
| **Technologies** | eBGP, iBGP en maillage complet sur loopbacks, `update-source`, `next-hop-self`, instruction `network` (correspondance exacte), authentification MD5 des sessions, états d'une session, tables BGP |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : eBGP · iBGP en maillage complet sur loopbacks · `update-source` · `next-hop-self` · instruction `network` (correspondance exacte) · authentification MD5 des sessions · états d'une session · tables BGP
> - **Points du blueprint** : ENCOR v1.2 3.2.c (eBGP entre voisins directement connectés) ; ENARSI v1.2 1.11 (BGP interne et externe) ; CCIE EI 1.5
> - **Avant de commencer** : Lab 2.05 (OSPF)
> - **Au programme** : 9 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 00 · P2 ≈ 1 h 00 · P3 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

> Les labs 2.13, 2.14 et 2.15 partagent la même topologie : l'état final de chacun est l'état initial du suivant.

## Contexte

NetCorp (AS 65001) a obtenu son propre préfixe public, `203.0.113.0/24`, et deux raccordements à Internet : l'opérateur A (AS 65100) côté R1, l'opérateur B (AS 65200) côté R2. Les deux opérateurs sont reliés à un transitaire commun (AS 65300). OSPF tourne déjà à l'intérieur de NetCorp. Il faut maintenant monter BGP : les sessions avec les opérateurs, puis les sessions internes, puis l'annonce du préfixe.

## Objectifs

- Établir des sessions eBGP avec deux opérateurs, dont une authentifiée.
- Monter un maillage iBGP sur les loopbacks.
- Résoudre le problème du prochain saut en iBGP.
- Annoncer un préfixe avec `network`, et comprendre la règle de correspondance exacte.
- Lire `show ip bgp summary`, `show ip bgp` et le détail d'un préfixe.

## Topologie

![Topologie du lab 2.13](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Routeur opérateur (IOL-XE), 3 × Routeur IOL-XE 17.15  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-13-BGP-Sessions.zip`](eve/Lab-2-13-BGP-Sessions.zip)  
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

### Fiches de raccordement des opérateurs

| Opérateur | AS | Adresse de l'opérateur | Adresse NetCorp | Authentification |
|---|---|---|---|---|
| A (fibre) | 65100 | `100.64.1.1` | `100.64.1.2` (R1 e0/1) | MD5, mot de passe `Bgp!IspA` |
| B | 65200 | `100.64.2.1` | `100.64.2.2` (R2 e0/1) | Aucune |

Les opérateurs envoient la table complète (leurs préfixes et ceux du transitaire) et acceptent `203.0.113.0/24`.

## Mise en place

1. Importe `eve/Lab-2-13-BGP-Sessions.zip` et démarre tous les nœuds.
2. Les opérateurs et le transitaire sont configurés. Chez NetCorp, seul OSPF tourne (loopbacks et liens internes, zone 0).

## Règles

- Ne modifie pas les routeurs des opérateurs.
- Identifiant de routeur BGP = Loopback0. Sessions iBGP entre loopbacks.
- Le LAN interne `172.16.10.0/24` ne doit jamais être annoncé aux opérateurs.

## Tâches

### Partie 1 : les sessions eBGP

**Tâche 1.** Sur R2, configure la session avec l'opérateur B. Observe les messages, puis `show ip bgp summary`. Combien de préfixes R2 reçoit-il ? Que signifie la colonne `State/PfxRcd` ?

**Tâche 2.** Sur R1, configure la session avec l'opérateur A, **sans** le mot de passe. Dans quel état reste-t-elle ? Quel message apparaît chez l'opérateur (demande-lui : regarde la console d'ISPA) ? Corrige.

**Tâche 3.** *(Essai)* Sur R1, remplace temporairement l'AS de l'opérateur par `65101`. Quel message obtiens-tu ? Remets la bonne valeur. *(Papier)* Cite dans l'ordre les six états d'une session BGP, et ce qui fait passer de l'un à l'autre.

### Partie 2 : le maillage iBGP

**Tâche 4.** Monte les sessions iBGP entre R1, R2 et R3, sur les Loopback0. Pourquoi les loopbacks ? Que se passe-t-il si tu oublies `update-source` ?

**Tâche 5.** Sur R3, affiche `show ip bgp`. Aucune route n'a le symbole `>`. Affiche le détail de `8.8.8.0/24` et explique. Corrige **sur les routeurs de bordure**, sans annoncer les liens des opérateurs dans OSPF.

**Tâche 6.** *(Papier)* Pourquoi faut-il un maillage complet entre routeurs iBGP ? Quelle règle l'impose ? Quelles alternatives à grande échelle ?

### Partie 3 : annoncer le préfixe

**Tâche 7.** Sur R3, annonce `203.0.113.0/24` avec `network … mask 255.255.254.0`. Le préfixe apparaît-il ? Corrige. Vérifie qu'il est reçu par les deux opérateurs et le transitaire.

**Tâche 8.** Depuis R3, pingue `8.8.8.8`, puis `8.8.8.8 source Loopback1`. Explique la différence.

**Tâche 9.** Sur R3, pour `8.8.8.0/24`, deux chemins existent. Lequel est choisi, et pour quelle raison ? (On approfondira au lab 2.14.) Pour `100.200.0.0/16`, pourquoi R3 ne voit-il qu'un seul chemin, alors que R1 en connaît deux ?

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
| `show ip bgp summary` (R1, R2) | Session opérateur `Established` (nombre de préfixes reçus), 2 sessions iBGP |
| `show ip bgp summary` (R3) | 2 sessions iBGP |
| `show ip bgp` (R3) | Une route `>` pour chaque préfixe ; `203.0.113.0/24` avec le prochain saut `0.0.0.0` |
| `show ip bgp 203.0.113.0` (TRANSIT) | Deux chemins : `65100 65001` et `65200 65001` |
| `ping 8.8.8.8 source Loopback1` (R3) | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp summary` (R1, R2) → Session opérateur `Established` (nombre de préfixes reçus), 2 sessions iBGP
> - [ ] `show ip bgp summary` (R3) → 2 sessions iBGP
> - [ ] `show ip bgp` (R3) → Une route `>` pour chaque préfixe ; `203.0.113.0/24` avec le prochain saut `0.0.0.0`
> - [ ] `show ip bgp 203.0.113.0` (TRANSIT) → Deux chemins : `65100 65001` et `65200 65001`
> - [ ] `ping 8.8.8.8 source Loopback1` (R3) → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : eBGP · iBGP en maillage complet sur loopbacks · `update-source` · `next-hop-self` · instruction `network` (correspondance exacte) · authentification MD5 des sessions · états d'une session · tables BGP.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : le prochain saut ne change pas en iBGP</summary>

Un routeur qui annonce une route eBGP à un voisin iBGP conserve le prochain saut d'origine (l'adresse de l'opérateur). R3 doit pouvoir le joindre par son IGP. `neighbor … next-hop-self` sur les routeurs de bordure le remplace par leur propre adresse.
</details>

<details>
<summary>Tâche 7 : la correspondance exacte</summary>

`network` n'annonce un préfixe que s'il existe **exactement**, avec le même masque, dans la table de routage.
</details>

<details>
<summary>Tâche 9 : ce qu'un routeur iBGP réannonce</summary>

Un routeur n'annonce à ses voisins que son **meilleur** chemin. Et un routeur iBGP ne réannonce pas à un voisin iBGP ce qu'il a appris d'un autre voisin iBGP.
</details>

## Pour aller plus loin

- Ajoute une session eBGP en *multihop* entre les loopbacks de R2 et de l'opérateur B (avec une route statique), et compare avec `ttl-security hops`.
- Active `neighbor … soft-reconfiguration inbound` et compare `received-routes` et `routes`.

## Questions d'entretien

1. Différences entre eBGP et iBGP (TTL, prochain saut, distance administrative, réannonce) ?
2. Pourquoi monter l'iBGP sur des loopbacks ?
3. À quoi sert `next-hop-self` ?
4. Pourquoi une session reste-t-elle en `Active` ? En `Idle` ?
5. Que fait exactement l'instruction `network` en BGP ?
6. Pourquoi faut-il un maillage complet en iBGP ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [R3](configs/solution/R3.cfg).
