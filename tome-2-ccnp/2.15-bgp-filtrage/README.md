# Lab 2.15 · BGP : filtrage, listes de préfixes, AS-path et communautés

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI v1.2 1.11 (BGP), 1.2 (*route maps*) ; CCIE EI 1.5 |
| **Prérequis** | Lab 2.14 (même topologie : son état final est l'état initial de ce lab) |
| **Technologies** | Listes de préfixes (`ge`, `le`), listes d'accès AS-path et expressions régulières, communautés (`set community`, `send-community`, communautés bien connues), `maximum-prefix`, rafraîchissement des routes |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Listes de préfixes (`ge`, `le`) · listes d'accès AS-path et expressions régulières · communautés (`set community`, `send-community`, communautés bien connues) · `maximum-prefix` · rafraîchissement des routes
> - **Points du blueprint** : ENARSI v1.2 1.11 (BGP), 1.2 (*route maps*) ; CCIE EI 1.5
> - **Avant de commencer** : Lab 2.14 (même topologie : son état final est l'état initial de ce lab)
> - **Au programme** : 10 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 55 min · P3 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

La politique de routage de NetCorp fonctionne, mais un audit de sécurité BGP a relevé trois problèmes :

1. NetCorp réannonce à chaque opérateur des routes apprises de l'autre : en cas de panne chez un opérateur, NetCorp pourrait devenir un **transit** entre les deux, et voir passer leur trafic.
2. Rien n'est filtré en entrée : un opérateur qui se tromperait pourrait injecter n'importe quoi, y compris le préfixe de NetCorp ou des réseaux privés.
3. L'allongement de l'AS-path (lab 2.14) ne suffit pas à faire entrer les clients de l'opérateur B par l'opérateur A.

L'opérateur B propose un service : un client qui marque sa route avec la communauté `65200:80` est utilisé en secours (préférence locale 80). L'opérateur A propose le même service avec `65100:80`.

## Objectifs

- Prouver la fuite de transit, puis l'empêcher avec un filtre d'AS-path.
- Écrire un filtre d'entrée robuste avec des listes de préfixes.
- Remplacer l'allongement de l'AS-path par une communauté.
- Se protéger contre l'avalanche de préfixes.
- Appliquer les changements de politique sans couper les sessions.

## Topologie

![Topologie du lab 2.15](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Routeur opérateur (IOL-XE), 3 × Routeur IOL-XE 17.15  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-15-BGP-Filtrage.zip`](eve/Lab-2-15-BGP-Filtrage.zip)  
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

1. Importe `eve/Lab-2-15-BGP-Filtrage.zip` et démarre tous les nœuds.
2. L'état de départ est l'état final du lab 2.14 : préférences locales et allongement de l'AS-path vers l'opérateur B.

## Règles

- Ne modifie pas les routeurs des opérateurs (sauf pour simuler une panne).
- NetCorp n'annonce aux opérateurs que les préfixes qu'il origine lui-même.
- En entrée, refuse : le préfixe de NetCorp, les réseaux privés (RFC 1918), la route par défaut, et tout préfixe plus long que /24.

## Tâches

### Partie 1 : la fuite de transit

**Tâche 1.** Sur ISPB, affiche les routes reçues de NetCorp (`show ip bgp neighbors 100.64.2.2 routes`). Que reçoit l'opérateur B ? Pourquoi ?

**Tâche 2.** Prouve le danger : coupe le lien entre ISPB et le transitaire (les deux côtés). Depuis ISPB, `traceroute 100.100.1.1 source Loopback1`. Par où passe le trafic de l'opérateur B vers l'opérateur A ? Rétablis le lien.

**Tâche 3.** Sur R1 et R2, n'annonce aux opérateurs que les routes originées par l'AS 65001, avec une liste d'accès AS-path. Quelle expression régulière ? Vérifie sur les deux opérateurs, puis refais le test de la tâche 2.

**Tâche 4.** *(Papier)* Que désignent les expressions `^65100_`, `_65300$`, `^65100$`, `_65200_` et `^[0-9]+$` ?

### Partie 2 : le filtre d'entrée

**Tâche 5.** Écris la liste de préfixes `PL-ENTRANT` et intègre-la aux *route-maps* d'entrée existantes **sans perdre** les réglages de préférence locale du lab 2.14. Pourquoi faut-il faire attention à l'ordre des séquences ?

**Tâche 6.** Teste le filtre : sur ISPA, annonce temporairement `10.99.0.0/16` et `100.100.128.0/25` (routes statiques vers `Null0` et `network`). R1 les reçoit-il ? Les installe-t-il ? Supprime ensuite ces annonces sur ISPA.

**Tâche 7.** Protège chaque session eBGP : au-delà de 1 000 préfixes, la session doit être coupée, avec un avertissement à 80 %.

### Partie 3 : les communautés

**Tâche 8.** Remplace l'allongement de l'AS-path vers l'opérateur B par la communauté `65200:80`. Quelles commandes sont indispensables pour que la communauté parte réellement ? Vérifie sur ISPB : préférence locale de la route de NetCorp, et meilleur chemin.

**Tâche 9.** *(Papier)* Que font les communautés bien connues `no-export`, `no-advertise` et `local-AS` ? Donne un cas d'usage de `no-export` pour NetCorp.

**Tâche 10.** *(Papier)* Différence entre `clear ip bgp *`, `clear ip bgp * soft in` et la capacité *route refresh* ? Pourquoi `soft-reconfiguration inbound` est-il devenu rarement nécessaire ?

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
| `show ip bgp neighbors 100.64.1.2 routes` (ISPA) | `203.0.113.0/24` seulement |
| `show ip bgp neighbors 100.64.2.2 routes` (ISPB) | `203.0.113.0/24` seulement |
| `show ip bgp 203.0.113.0` (ISPB) | Chemin via R2 avec `localpref 80` et `Community: 65200:80` ; meilleur chemin via le transitaire |
| `show ip bgp 203.0.113.0` (TRANSIT) | Meilleur chemin `65100 65001` |
| `show ip bgp neighbors 100.64.1.1 \| include prefixes` (R1) | `Maximum prefixes allowed 1000`, seuil 80 % |
| `traceroute 100.100.1.1 source Loopback1` (ISPB, transitaire coupé) | Échec : NetCorp ne transite plus |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp neighbors 100.64.1.2 routes` (ISPA) → `203.0.113.0/24` seulement
> - [ ] `show ip bgp neighbors 100.64.2.2 routes` (ISPB) → `203.0.113.0/24` seulement
> - [ ] `show ip bgp 203.0.113.0` (ISPB) → Chemin via R2 avec `localpref 80` et `Community: 65200:80` ; meilleur chemin via le transitaire
> - [ ] `show ip bgp 203.0.113.0` (TRANSIT) → Meilleur chemin `65100 65001`
> - [ ] include prefixes` (R1) → `Maximum prefixes allowed 1000`, seuil 80 %
> - [ ] `traceroute 100.100.1.1 source Loopback1` (ISPB, transitaire coupé) → Échec : NetCorp ne transite plus
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Listes de préfixes (`ge`, `le`) · listes d'accès AS-path et expressions régulières · communautés (`set community`, `send-community`, communautés bien connues) · `maximum-prefix` · rafraîchissement des routes.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : on annonce son meilleur chemin</summary>

Un routeur annonce à ses voisins eBGP son meilleur chemin pour **chaque** préfixe, y compris ceux appris en iBGP d'un autre routeur de bordure.
</details>

<details>
<summary>Tâche 3 : l'AS-path vide</summary>

Une route originée dans l'AS a, à l'intérieur de l'AS, un AS-path **vide** : `^$`.
</details>

<details>
<summary>Tâche 8 : les communautés ne partent pas toutes seules</summary>

Par défaut, IOS n'envoie pas les communautés à ses voisins : `neighbor … send-community`. Et pour les lire sous la forme `ASN:valeur`, `ip bgp-community new-format`.
</details>

## Pour aller plus loin

- Accepte de l'opérateur A seulement ses propres préfixes et ceux de ses clients (filtre `^65100(_[0-9]+)*$`), plus une route par défaut : c'est la base du lab 2.16.
- Mets en place la validation de l'origine (RPKI) : quel serait le rôle d'un serveur RPKI pour NetCorp ?

## Questions d'entretien

1. Qu'est-ce qu'une fuite de route (*route leak*) ? Comment un client multiconnecté l'évite-t-il ?
2. Différence entre `ge` et `le` dans une liste de préfixes ?
3. Comment fonctionne une liste d'accès AS-path ? Donne trois expressions utiles.
4. Qu'est-ce qu'une communauté BGP ? Comment l'utiliser avec un opérateur ?
5. À quoi sert `maximum-prefix` ?
6. Comment appliquer une nouvelle politique sans couper une session ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [R3](configs/solution/R3.cfg).
