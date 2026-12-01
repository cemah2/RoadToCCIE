# Lab 2.16 · BGP : double raccordement Internet en double pile

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENARSI v1.2 1.11 (BGP), 1.8 (BFD) ; CCIE EI 1.5 (BGP), 1.2 (BFD) |
| **Prérequis** | Labs 2.13 à 2.15, lab 2.08 (OSPFv3) |
| **Technologies** | eBGP IPv4 et IPv6 (MP-BGP), réception d'une route par défaut et de routes partielles, routes d'ancrage vers `Null0`, route par défaut conditionnelle dans OSPF, filtrage iBGP, BFD, annonce conditionnelle (`advertise-map`, `non-exist-map`) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : eBGP IPv4 et IPv6 (MP-BGP) · réception d'une route par défaut et de routes partielles · routes d'ancrage vers `Null0` · route par défaut conditionnelle dans OSPF · filtrage iBGP · BFD · annonce conditionnelle (`advertise-map`, `non-exist-map`)
> - **Points du blueprint** : ENARSI v1.2 1.11 (BGP), 1.8 (BFD) ; CCIE EI 1.5 (BGP), 1.2 (BFD)
> - **Avant de commencer** : Labs 2.13 à 2.15, lab 2.08 (OSPFv3)
> - **Au programme** : 9 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 55 min · P2 ≈ 55 min · P3 ≈ 1 h 20 · P4 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [IPv6](../../docs/fiches/ipv6.md) · [OSPF](../../docs/fiches/ospf.md) · [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

C'est la configuration Internet la plus répandue dans les entreprises de taille moyenne : deux routeurs de bordure, deux opérateurs, un préfixe public indépendant (PI) en IPv4 et en IPv6, et des opérateurs qui n'envoient **pas** la table complète, seulement une route par défaut et leurs propres préfixes. NetCorp veut :

- **sortir** par l'opérateur A, et par l'opérateur B seulement si A est en panne ;
- **entrer** par l'opérateur A uniquement : en IPv4, le préfixe n'est même pas annoncé à l'opérateur B tant que A fonctionne ; en IPv6, l'opérateur B ne sert qu'en secours ;
- basculer **en moins d'une seconde** quand un lien d'opérateur cesse de transmettre.

## Objectifs

- Monter des sessions eBGP et iBGP dans les deux familles d'adresses.
- Annoncer un préfixe PI de façon stable, quelle que soit la topologie interne.
- Distribuer la sortie Internet dans l'IGP de façon conditionnelle et sans piège.
- Détecter une panne en moins d'une seconde avec BFD.
- Mettre en place une annonce conditionnelle (actif/secours strict).

## Topologie

![Topologie du lab 2.16](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 3 × Routeur opérateur (IOL-XE), 3 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~3.5 Go · Fichier EVE : [`eve/Lab-2-16-BGP-Double-Raccordement.zip`](eve/Lab-2-16-BGP-Double-Raccordement.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **INET** | Ethernet0/1 | `100.65.1.2/30` | `2001:db8:65:1::2/64` | ISPA e0/1 |
| **INET** | Ethernet0/2 | `100.65.2.2/30` | `2001:db8:65:2::2/64` | ISPB e0/1 |
| **INET** | Loopback1 | `8.8.8.8/24` | `2001:db8:8888::8/48` | Service Internet |
| **ISPA** | Ethernet0/0 | `100.64.1.1/30` | `2001:db8:64:1::1/64` | R1 e0/1 |
| **ISPA** | Ethernet0/1 | `100.65.1.1/30` | `2001:db8:65:1::1/64` | INET e0/1 |
| **ISPA** | Loopback1 | `100.100.1.1/24` | `2001:db8:a::1/48` | Clients de l'opérateur A |
| **ISPB** | Ethernet0/0 | `100.64.2.1/30` | `2001:db8:64:2::1/64` | R2 e0/1 |
| **ISPB** | Ethernet0/1 | `100.65.2.1/30` | `2001:db8:65:2::1/64` | INET e0/2 |
| **ISPB** | Loopback1 | `100.200.1.1/24` | `2001:db8:b::1/48` | Clients de l'opérateur B |
| **R1** | Ethernet0/0 | `10.1.3.1/24` | `2001:db8:100:13::1/64` | CORE e0/0 |
| **R1** | Ethernet0/1 | `100.64.1.2/30` | `2001:db8:64:1::2/64` | ISPA e0/0 |
| **R1** | Ethernet0/2 | `10.1.2.1/24` | `2001:db8:100:12::1/64` | R2 e0/2 |
| **R1** | Loopback0 | `10.255.0.1/32` | `2001:db8:100:ffff::1/128` | iBGP, OSPF |
| **R2** | Ethernet0/0 | `10.2.3.2/24` | `2001:db8:100:23::2/64` | CORE e0/1 |
| **R2** | Ethernet0/1 | `100.64.2.2/30` | `2001:db8:64:2::2/64` | ISPB e0/0 |
| **R2** | Ethernet0/2 | `10.1.2.2/24` | `2001:db8:100:12::2/64` | R1 e0/2 |
| **R2** | Loopback0 | `10.255.0.2/32` | `2001:db8:100:ffff::2/128` | iBGP, OSPF |
| **CORE** | Ethernet0/0 | `10.1.3.3/24` | `2001:db8:100:13::3/64` | R1 e0/0 |
| **CORE** | Ethernet0/1 | `10.2.3.3/24` | `2001:db8:100:23::3/64` | R2 e0/0 |
| **CORE** | Ethernet0/2 | `203.0.113.1/26` | `2001:db8:100:10::1/64` | SRV eth0 |
| **CORE** | Loopback0 | `10.255.0.3/32` | `2001:db8:100:ffff::3/128` | OSPF |
| **SRV** | eth0 | `203.0.113.10/26` | `2001:db8:100:10::10/64` | CORE e0/2 |
<!-- labgen:addressing:end -->

| Élément | IPv4 | IPv6 |
|---|---|---|
| Préfixe PI de NetCorp (AS 65001) | `203.0.113.0/24` (DMZ : `203.0.113.0/26`) | `2001:db8:100::/48` (DMZ : `2001:db8:100:10::/64`) |
| Opérateur A (AS 65100) | Session `100.64.1.1` ↔ `100.64.1.2`, envoie `0.0.0.0/0` et `100.100.0.0/16` | Session `2001:db8:64:1::1` ↔ `::2`, envoie `::/0` et `2001:db8:a::/48` |
| Opérateur B (AS 65200) | Session `100.64.2.1` ↔ `100.64.2.2`, envoie `0.0.0.0/0` et `100.200.0.0/16` | Session `2001:db8:64:2::1` ↔ `::2`, envoie `::/0` et `2001:db8:b::/48` |
| Exigences des opérateurs | BFD (300 ms, ×3) sur le lien, NetCorp n'annonce que son PI | Idem |

## Mise en place

1. Importe `eve/Lab-2-16-BGP-Double-Raccordement.zip` et démarre tous les nœuds.
2. À l'intérieur de NetCorp, OSPFv2 et OSPFv3 (famille IPv6) tournent entre R1, R2 et CORE. La DMZ est annoncée. Aucun BGP, aucune route par défaut.
3. Les opérateurs et Internet sont configurés (BFD compris).

## Règles

- Ne modifie pas les routeurs des opérateurs.
- Une session BGP par famille d'adresses avec chaque voisin (IPv4 sur IPv4, IPv6 sur IPv6), et `no bgp default ipv4-unicast`.
- iBGP R1–R2 sur les Loopback0, dans les deux familles.
- CORE ne fait pas de BGP.

## Tâches

### Partie 1 : les sessions

**Tâche 1.** Monte les sessions eBGP et iBGP dans les deux familles. Combien de préfixes chaque bordure reçoit-elle de son opérateur ? Pourquoi un opérateur ne t'envoie-t-il pas la table complète, et quels sont les avantages et les inconvénients de chaque option (défaut seul, routes partielles, table complète) ?

**Tâche 2.** Active BFD sur les liens des opérateurs et associe-le aux sessions. Vérifie avec `show bfd neighbors`.

### Partie 2 : annoncer le PI

**Tâche 3.** Annonce `203.0.113.0/24` et `2001:db8:100::/48` depuis **les deux** bordures, sans dépendre de la DMZ ni d'OSPF. Pourquoi ce choix plutôt qu'une annonce par CORE ? Vérifie sur INET.

**Tâche 4.** Fais en sorte que NetCorp n'annonce **que** son PI aux opérateurs, dans les deux familles.

### Partie 3 : la sortie Internet

**Tâche 5.** Chaque bordure annonce une route par défaut dans OSPF et OSPFv3 **seulement si** elle en reçoit une de son opérateur : métrique 10 pour R1, 100 pour R2. Vérifie sur CORE.

**Tâche 6.** Coupe le lien R1–opérateur A **d'un seul côté** (sur ISPA). Que devient la route par défaut de CORE ? Explique précisément pourquoi R1 continue de l'annoncer, puis corrige **sans** utiliser `always` ni toucher aux opérateurs.

**Tâche 7.** Refais la coupure et chronomètre la bascule, avec puis sans BFD. Comment BFD détecte-t-il une panne que l'interface ne voit pas ?

### Partie 4 : le trafic entrant

**Tâche 8.** En IPv4 : R2 n'annonce le PI à l'opérateur B **que si** l'opérateur A a disparu de la table BGP. Quel marqueur utiliser pour savoir que l'opérateur A est vivant ? Vérifie dans les deux situations sur INET et ISPB.

**Tâche 9.** En IPv6 : R2 annonce toujours le PI, mais avec un AS-path allongé de trois fois. Compare les deux méthodes (disponibilité, délai de bascule, maîtrise).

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
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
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
| `show bgp ipv4 unicast summary` et `show bgp ipv6 unicast summary` (R1) | Opérateur A : 2 préfixes ; R2 : établi |
| `show bfd neighbors` (R1) | Voisin `100.64.1.1` (et IPv6) `Up` |
| `show ip route ospf` (CORE) | `O*E2 0.0.0.0/0 [110/10]` via R1 |
| `show ipv6 route ospf` (CORE) | `OE2 ::/0 [110/10]` via R1 |
| `show ip bgp 203.0.113.0` (INET) | Un seul chemin : `65100 65001` |
| `show bgp ipv6 unicast 2001:db8:100::/48` (INET) | Meilleur chemin `65100 65001` ; l'autre `65200 65001 65001 65001 65001` |
| `ping 8.8.8.8` et `ping 2001:db8:8888::8` (SRV) | OK |
| Après la coupure de l'opérateur A | CORE : défaut via R2 ; INET : `203.0.113.0/24` via `65200 65001` ; bascule en moins d'une seconde avec BFD (plus l'annonce conditionnelle, voir la solution) |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show bgp ipv4 unicast summary` et `show bgp ipv6 unicast summary` (R1) → Opérateur A : 2 préfixes ; R2 : établi
> - [ ] `show bfd neighbors` (R1) → Voisin `100.64.1.1` (et IPv6) `Up`
> - [ ] `show ip route ospf` (CORE) → `O*E2 0.0.0.0/0 [110/10]` via R1
> - [ ] `show ipv6 route ospf` (CORE) → `OE2 ::/0 [110/10]` via R1
> - [ ] `show ip bgp 203.0.113.0` (INET) → Un seul chemin : `65100 65001`
> - [ ] `show bgp ipv6 unicast 2001:db8:100::/48` (INET) → Meilleur chemin `65100 65001` ; l'autre `65200 65001 65001 65001 65001`
> - [ ] `ping 8.8.8.8` et `ping 2001:db8:8888::8` (SRV) → OK
> - [ ] Après la coupure de l'opérateur A → CORE : défaut via R2 ; INET : `203.0.113.0/24` via `65200 65001` ; bascule en moins d'une seconde avec BFD (plus l'annonce conditionnelle, voir la solution)
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : eBGP IPv4 et IPv6 (MP-BGP) · réception d'une route par défaut et de routes partielles · routes d'ancrage vers `Null0` · route par défaut conditionnelle dans OSPF · filtrage iBGP · BFD · annonce conditionnelle (`advertise-map`, `non-exist-map`).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : la route d'ancrage</summary>

`network` n'annonce que ce qui est **exactement** dans la table de routage. Une route statique vers `Null0` pour le préfixe entier le garantit en permanence. Les sous-réseaux plus spécifiques (la DMZ en /26) continuent d'être routés normalement.
</details>

<details>
<summary>Tâche 6 : d'où vient la route par défaut de R1 ?</summary>

Quand l'opérateur A disparaît, R1 a-t-il encore une route par défaut ? Regarde ce que R2 lui envoie en iBGP.
</details>

<details>
<summary>Tâche 8 : l'annonce conditionnelle</summary>

`neighbor <opérateur B> advertise-map <ce qu'on annonce> non-exist-map <la condition>` : la route de l'`advertise-map` n'est annoncée que si aucune route de la `non-exist-map` n'existe dans la table BGP. La condition est vérifiée périodiquement (toutes les 60 s par défaut).
</details>

## Pour aller plus loin

- Ajoute une communauté `no-export` sur une annonce plus spécifique (`203.0.113.0/25`) vers l'opérateur A.
- Remplace l'annonce conditionnelle par la communauté de secours de l'opérateur B (lab 2.15) et compare les délais.
- Réduis les minuteries BGP et compare avec BFD.

## Questions d'entretien

1. Défaut seul, routes partielles ou table complète : comment choisir ?
2. Pourquoi annoncer le PI avec une route statique vers `Null0` ?
3. Comment distribuer la route par défaut d'Internet dans un IGP avec deux sorties ?
4. Qu'est-ce que BFD ? Pourquoi est-il plus rapide que les minuteries BGP ?
5. À quoi sert l'annonce conditionnelle ? Quelle est sa limite ?
6. Quelles différences de configuration entre BGP IPv4 et IPv6 ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg) et [CORE](configs/solution/CORE.cfg).
