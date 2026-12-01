# Lab 3.07 · NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h (dont 15 min de démarrage des quatre Nexus) |
| **Blueprint** | Hors CCIE EI : data center (Cisco DCCOR) ; ENCOR v1.2 1.1 (architectures) |
| **Prérequis** | Lab 3.06 (NX-OS), labs 2.05 (OSPF) et 2.13 (BGP) |
| **Technologies** | Architecture spine-leaf (Clos), liens routés en `/31`, MTU 9216, OSPF nommé en *point-to-point*, ECMP, BFD, SVI de leaf, *leaf* de bordure, eBGP avec *route-maps* obligatoires de NX-OS, agrégat, route par défaut injectée dans OSPF ; papier : underlay eBGP (RFC 7938) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Architecture spine-leaf (Clos) · liens routés en `/31` · MTU 9216 · OSPF nommé en *point-to-point* · ECMP · BFD · SVI de leaf · *leaf* de bordure · eBGP avec *route-maps* obligatoires de NX-OS · agrégat · route par défaut injectée dans OSPF ; papier : underlay eBGP (RFC 7938)
> - **Points du blueprint** : Hors CCIE EI : data center (Cisco DCCOR) ; ENCOR v1.2 1.1 (architectures)
> - **Avant de commencer** : Lab 3.06 (NX-OS), labs 2.05 (OSPF) et 2.13 (BGP)
> - **Au programme** : 7 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 2 h 15 · P2 ≈ 1 h 10 · P3 ≈ 35 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [OSPF](../../docs/fiches/ospf.md) · [BGP](../../docs/fiches/bgp.md) · [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [Routage inter-VLAN](../../docs/fiches/vlan-trunks.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le centre de données de NetCorp ne sera pas un « cœur et distribution » comme les campus, mais une **fabric spine-leaf** : chaque *leaf* (switch des serveurs) est relié à **chaque** *spine*, aucun lien n'est bloqué, et tout serveur est à deux sauts de n'importe quel autre. Ce lab construit le réseau de transport (*underlay*) de la fabric, que les labs 3.08 à 3.10 réutiliseront pour VXLAN. LEAF2 sert aussi de *leaf* de bordure vers l'extérieur.

## Objectifs

- Comprendre la topologie de Clos et ses règles (pas de lien entre spines, ni entre leaves).
- Construire un underlay OSPF rapide (*point-to-point*, BFD) et vérifier l'ECMP.
- Raccorder la fabric à l'extérieur par eBGP, avec les particularités de NX-OS.
- Comparer underlay OSPF et underlay eBGP.

## Topologie

![Topologie du lab 3.07](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 4 × Nexus 9000v NX-OS 10.5, 1 × Routeur IOL-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~32.6 Go · Fichier EVE : [`eve/Lab-3-07-NXOS-Fabric.zip`](eve/Lab-3-07-NXOS-Fabric.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SPINE1** | Ethernet1/1 | `10.70.10.0/31` | LEAF1 Eth1/1 |
| **SPINE1** | Ethernet1/2 | `10.70.10.2/31` | LEAF2 Eth1/1 |
| **SPINE1** | loopback0 | `10.70.0.1/32` | Router-ID |
| **SPINE2** | Ethernet1/1 | `10.70.10.4/31` | LEAF1 Eth1/2 |
| **SPINE2** | Ethernet1/2 | `10.70.10.6/31` | LEAF2 Eth1/2 |
| **SPINE2** | loopback0 | `10.70.0.2/32` | Router-ID |
| **LEAF1** | Ethernet1/1 | `10.70.10.1/31` | SPINE1 Eth1/1 |
| **LEAF1** | Ethernet1/2 | `10.70.10.5/31` | SPINE2 Eth1/1 |
| **LEAF1** | Ethernet1/5 | - | H1 eth0 |
| **LEAF1** | Vlan101 | `10.70.101.1/24` | Passerelle des serveurs de LEAF1 |
| **LEAF1** | loopback0 | `10.70.0.11/32` | Router-ID |
| **LEAF2** | Ethernet1/1 | `10.70.10.3/31` | SPINE1 Eth1/2 |
| **LEAF2** | Ethernet1/2 | `10.70.10.7/31` | SPINE2 Eth1/2 |
| **LEAF2** | Ethernet1/5 | - | H2 eth0 |
| **LEAF2** | Ethernet1/6 | `10.70.20.2/30` | EXT e0/0 |
| **LEAF2** | Vlan102 | `10.70.102.1/24` | Passerelle des serveurs de LEAF2 |
| **LEAF2** | loopback0 | `10.70.0.12/32` | Router-ID |
| **EXT** | Ethernet0/0 | `10.70.20.1/30` | LEAF2 Eth1/6 |
| **EXT** | Loopback1 | `198.51.100.1/24` | Internet (simulé) |
| **H1** | eth0 | - | LEAF1 Eth1/5 |
| **H2** | eth0 | - | LEAF2 Eth1/5 |
<!-- labgen:addressing:end -->

| Plage | Usage |
|---|---|
| `10.70.0.0/24` | Loopbacks : spines `.1` et `.2`, leaves `.11` et `.12` |
| `10.70.10.0/24` | Liens spine-leaf en `/31` (le spine prend l'adresse paire) |
| `10.70.20.0/30` | Lien LEAF2–EXT |
| `10.70.101.0/24`, `10.70.102.0/24` | Serveurs de LEAF1 et LEAF2 (passerelle `.1`) |
| AS | Fabric 65070, EXT 65100 |

## Mise en place

1. Importe `eve/Lab-3-07-NXOS-Fabric.zip` et démarre tous les nœuds : **4 × 8 Go** pour les Nexus.
2. Les Nexus démarrent avec la configuration minimale du lab 3.06 (même procédure si EVE ne l'applique pas). EXT et les VPCS sont prêts.

## Tâches

### Partie 1 : l'underlay

**Tâche 1.** Configure les liens spine-leaf (`/31`, MTU 9216, `no ip redirects`), les loopbacks et OSPF (`router ospf UNDERLAY`, zone 0, réseau *point-to-point*). Vérifie : chaque leaf a deux voisins, chaque spine deux voisins. Pourquoi `/31` ? Pourquoi *point-to-point* ? Pourquoi une MTU de 9216 alors qu'aucun serveur n'envoie de *jumbo frames* ?

**Tâche 2.** Sur LEAF1, `show ip route 10.70.0.12`. Combien de chemins ? Que se passe-t-il si un spine tombe ?

**Tâche 3.** Active BFD pour OSPF sur tous les Nexus. Vérifie `show bfd neighbors`. Coupe SPINE1 Eth1/2 (côté spine) pendant un *ping* continu de LEAF1 vers `10.70.0.12` : combien de paquets perdus, avec et sans BFD ?

**Tâche 4.** Crée les VLAN et SVI des serveurs (passives dans OSPF). Depuis H1, `ping 10.70.102.10` puis `trace 10.70.102.10`. Combien de sauts ? Lis `show routing hash 10.70.101.10 10.70.102.10` sur LEAF1 : quel spine est choisi pour ce flux ?

### Partie 2 : la bordure

**Tâche 5.** Sur LEAF2, monte la session eBGP vers EXT (`10.70.20.1`, AS 65100). N'accepte que la route par défaut, n'annonce que l'agrégat `10.70.0.0/16`. Essaie d'abord `redistribute ospf UNDERLAY` sans *route-map* : que dit NX-OS ?

**Tâche 6.** Injecte la route par défaut dans OSPF depuis LEAF2. Depuis H1, `ping 198.51.100.1`. Sur EXT, vérifie que seul `10.70.0.0/16` est reçu.

### Partie 3 : underlay eBGP (papier)

**Tâche 7.** Rédige la configuration d'un underlay **eBGP** équivalent (RFC 7938) : un AS pour les deux spines, un AS par leaf, sessions sur les liens, annonce des loopbacks, ECMP. Pourquoi les spines partagent-ils un AS ? Qu'apporte `maximum-paths` ? Avantages et inconvénients face à OSPF ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
>   - En *flood and learn* multicast, chaque VNI doit être associé à un groupe (`mcast-group`) et PIM activé sur **tous** les liens de la fabric, y compris les loopbacks ; en *ingress replication*, les pairs sont listés à la main sur chaque VTEP.
>   - LISP : la résolution d'un EID passe par le MS/MR ; sans route vers le RLOC du site distant dans le sous-jacent, la carte est reçue mais le trafic est jeté (`show lisp … map-cache` montre un RLOC *down*).
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **Haute disponibilité et convergence** ([fiche](../../docs/fiches/fhrp.md))
>   - BFD doit être activé dans le protocole (`bfd all-interfaces` ou `neighbor … fall-over bfd`) **en plus** de `bfd interval` sur l'interface : l'un sans l'autre ne crée aucune session (`show bfd neighbors` vide).
>   - BFD en mode écho a besoin que le voisin réponde aux paquets dont la source est l'adresse locale : `no ip redirects` sur l'interface, et uRPF strict le casse.
>   - Les temporisateurs rapides (OSPF `hello 1 dead 3`, HSRP msec) ne servent à rien si le **lien physique** met 5 s à être détecté down (`carrier-delay`), ou si le switch intermédiaire masque la coupure : BFD existe pour ça.
>   - LFA ne protège que si une **alternative sans boucle** existe topologiquement (triangle, pas carré) ; `show ip ospf rib` / `show ip route … repair-paths` le dit, pas la configuration.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip ospf neighbors` (LEAF1) | SPINE1 et SPINE2 `FULL` |
| `show ip route 10.70.0.12` (LEAF1) | Deux chemins égaux, par Eth1/1 et Eth1/2 |
| `show bfd neighbors` (SPINE1) | Deux sessions `Up` |
| `ping 10.70.102.10` (H1) | OK |
| `show ip bgp summary` (LEAF2) | EXT établi, 1 préfixe reçu |
| `show ip bgp neighbors 10.70.20.2 routes` (EXT) | `10.70.0.0/16` seulement |
| `ping 198.51.100.1` (H1) | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbors` (LEAF1) → SPINE1 et SPINE2 `FULL`
> - [ ] `show ip route 10.70.0.12` (LEAF1) → Deux chemins égaux, par Eth1/1 et Eth1/2
> - [ ] `show bfd neighbors` (SPINE1) → Deux sessions `Up`
> - [ ] `ping 10.70.102.10` (H1) → OK
> - [ ] `show ip bgp summary` (LEAF2) → EXT établi, 1 préfixe reçu
> - [ ] `show ip bgp neighbors 10.70.20.2 routes` (EXT) → `10.70.0.0/16` seulement
> - [ ] `ping 198.51.100.1` (H1) → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Architecture spine-leaf (Clos) · liens routés en `/31` · MTU 9216 · OSPF nommé en *point-to-point* · ECMP · BFD · SVI de leaf · *leaf* de bordure · eBGP avec *route-maps* obligatoires de NX-OS · agrégat · route par défaut injectée dans OSPF ; papier : underlay eBGP (RFC 7938).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : redistribution sur NX-OS</summary>

Sur NX-OS, une redistribution sans *route-map* n'est pas acceptée : il faut toujours dire **quoi** redistribuer.
</details>

## Pour aller plus loin

- Passe les liens en `ip unnumbered loopback0` avec `medium p2p` : plus aucun adressage de lien à gérer.
- Remplace l'underlay OSPF par IS-IS, le choix de nombreux opérateurs de centres de données.
- Mets en place l'underlay eBGP de la tâche 7 dans une copie du lab.

## Questions d'entretien

1. Qu'est-ce qu'une architecture spine-leaf ? Pourquoi pas de lien entre spines ?
2. Pourquoi des liens `/31`, et pourquoi le type de réseau OSPF *point-to-point* ?
3. Pourquoi augmenter la MTU de l'underlay avant de déployer VXLAN ?
4. Comment l'ECMP répartit-il le trafic ? Que veut dire « par flux » ?
5. OSPF ou eBGP comme underlay : critères de choix ?
6. Qu'est-ce qu'un leaf de bordure ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
