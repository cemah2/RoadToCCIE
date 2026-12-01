# Lab 3.08 · VXLAN en flood and learn : multicast et réplication à la source

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 2.3.b (VXLAN) ; hors CCIE EI : data center (DCCOR) |
| **Prérequis** | Lab 3.07 (fabric), lab 2.25 (multicast) |
| **Technologies** | VXLAN (RFC 7348) : VTEP, interface `nve`, VNI, correspondance VLAN–VNI (`vn-segment`), trafic BUM ; underlay multicast PIM-SM avec RP *anycast* sur les spines ; réplication à la source (*ingress replication*) statique ; apprentissage des adresses MAC par le plan de données ; capture de l'encapsulation |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VXLAN (RFC 7348) : VTEP · interface `nve` · VNI · correspondance VLAN–VNI (`vn-segment`) · trafic BUM ; underlay multicast PIM-SM avec RP *anycast* sur les spines ; réplication à la source (*ingress replication*) statique ; apprentissage des adresses MAC par le plan de données ; capture de l'encapsulation
> - **Points du blueprint** : ENCOR v1.2 2.3.b (VXLAN) ; hors CCIE EI : data center (DCCOR)
> - **Avant de commencer** : Lab 3.07 (fabric), lab 2.25 (multicast)
> - **Au programme** : 8 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 00 · P2 ≈ 1 h 30 · P3 ≈ 1 h 30 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Multicast](../../docs/fiches/multicast.md) · [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Certains serveurs de NetCorp ne savent pas changer d'adresse IP : une application de gestion et son cluster doivent rester dans le **même réseau de niveau 2**, même placés sur deux leaves différents. Sur une fabric routée (lab 3.07), on ne tend plus de VLAN d'un switch à l'autre : on les **transporte dans de l'IP** avec VXLAN.

Ce lab commence par la forme la plus simple de VXLAN, le *flood and learn* : pas de plan de contrôle, les VTEP apprennent comme des switchs, en inondant puis en observant. Le lab 3.09 remplacera ce fonctionnement par BGP EVPN.

## Objectifs

- Comprendre le rôle d'un VTEP et l'encapsulation VXLAN.
- Construire un underlay multicast (PIM-SM, RP *anycast*) pour le trafic BUM.
- Étendre deux VLAN entre deux leaves, l'un par multicast, l'autre par réplication à la source.
- Lire les tables d'un VTEP et capturer l'encapsulation.

## Topologie

![Topologie du lab 3.08](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 4 × Nexus 9000v NX-OS 10.5, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~32.0 Go · Fichier EVE : [`eve/Lab-3-08-VXLAN-FL.zip`](eve/Lab-3-08-VXLAN-FL.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SPINE1** | Ethernet1/1 | `10.70.10.0/31` | LEAF1 Eth1/1 |
| **SPINE1** | Ethernet1/2 | `10.70.10.2/31` | LEAF2 Eth1/1 |
| **SPINE1** | loopback0 | `10.70.0.1/32` | Router-ID |
| **SPINE1** | loopback100 | `10.70.0.100/32` | RP anycast (partagé) |
| **SPINE2** | Ethernet1/1 | `10.70.10.4/31` | LEAF1 Eth1/2 |
| **SPINE2** | Ethernet1/2 | `10.70.10.6/31` | LEAF2 Eth1/2 |
| **SPINE2** | loopback0 | `10.70.0.2/32` | Router-ID |
| **SPINE2** | loopback100 | `10.70.0.100/32` | RP anycast (partagé) |
| **LEAF1** | Ethernet1/1 | `10.70.10.1/31` | SPINE1 Eth1/1 |
| **LEAF1** | Ethernet1/2 | `10.70.10.5/31` | SPINE2 Eth1/1 |
| **LEAF1** | Ethernet1/5 | - | H1 eth0 |
| **LEAF1** | Ethernet1/6 | - | H3 eth0 |
| **LEAF1** | loopback0 | `10.70.0.11/32` | Router-ID |
| **LEAF1** | loopback1 | `10.70.1.11/32` | Source VTEP (nve1) |
| **LEAF2** | Ethernet1/1 | `10.70.10.3/31` | SPINE1 Eth1/2 |
| **LEAF2** | Ethernet1/2 | `10.70.10.7/31` | SPINE2 Eth1/2 |
| **LEAF2** | Ethernet1/5 | - | H2 eth0 |
| **LEAF2** | Ethernet1/6 | - | H4 eth0 |
| **LEAF2** | loopback0 | `10.70.0.12/32` | Router-ID |
| **LEAF2** | loopback1 | `10.70.1.12/32` | Source VTEP (nve1) |
| **H1** | eth0 | - | LEAF1 Eth1/5 |
| **H3** | eth0 | - | LEAF1 Eth1/6 |
| **H2** | eth0 | - | LEAF2 Eth1/5 |
| **H4** | eth0 | - | LEAF2 Eth1/6 |
<!-- labgen:addressing:end -->

| VLAN | VNI | Transport du BUM | Serveurs |
|---|---|---|---|
| 10 SERVEURS-A | 10010 | Multicast, groupe `239.1.1.10` | H1 (LEAF1), H2 (LEAF2), `10.80.10.0/24` |
| 20 SERVEURS-B | 10020 | Réplication à la source vers l'autre VTEP | H3 (LEAF1), H4 (LEAF2), `10.80.20.0/24` |

RP *anycast* : `10.70.0.100` sur les deux spines, pour les groupes `239.1.1.0/24`. Les serveurs n'ont **pas de passerelle** : ce lab ne fait que du niveau 2.

## Mise en place

1. Importe `eve/Lab-3-08-VXLAN-FL.zip` et démarre tous les nœuds (4 Nexus, 32 Go).
2. Les Nexus démarrent avec l'underlay du lab 3.07 (OSPF, BFD, liens en `/31`, MTU 9216), les VLAN 10 et 20 et les ports des serveurs. Si EVE n'applique pas la configuration, colle `configs/initial/`.

## Tâches

### Partie 1 : l'underlay multicast

**Tâche 1.** Active PIM-SM sur les liens de la fabric et les loopbacks, et déclare `10.70.0.100` comme RP pour `239.1.1.0/24` sur les quatre Nexus. Sur les spines, crée la loopback 100 et l'ensemble RP *anycast* (`ip pim anycast-rp`). Vérifie `show ip pim neighbor` et `show ip pim rp`.

**Tâche 2.** *(Papier)* Pourquoi placer le RP sur les spines ? Que ferait un RP unique en cas de panne de son spine ? Comment deux spines peuvent-ils porter la même adresse de RP sans conflit ?

### Partie 2 : VXLAN par multicast

**Tâche 3.** Sur les leaves : active `nv overlay` et `vn-segment-vlan-based`, associe le VLAN 10 au VNI 10010, crée la loopback 1 (source VTEP, annoncée dans OSPF, PIM actif) et l'interface `nve1` avec le VNI 10010 dans le groupe `239.1.1.10`. Vérifie `show nve interface` et `show nve vni`.

**Tâche 4.** Depuis H1, `ping 10.80.10.12`. Puis, sur LEAF1 : `show nve peers`, `show mac address-table vlan 10`, `show ip mroute 239.1.1.10`. Explique comment LEAF1 a appris H2 et LEAF2.

**Tâche 5.** Capture le trafic sur le lien SPINE1–LEAF1 (capture d'EVE, Wireshark) pendant le *ping*. Repère l'en-tête externe, le port UDP, le VNI et la trame interne. Calcule le surcoût de l'encapsulation. À quoi sert le port UDP **source** ?

### Partie 3 : réplication à la source

**Tâche 6.** Associe le VLAN 20 au VNI 10020, cette fois **sans multicast** : chaque leaf réplique le BUM vers l'autre VTEP, déclaré statiquement. Teste `ping 10.80.20.14` depuis H3. Que voit-on dans `show ip mroute` pour ce VNI ?

**Tâche 7.** Éteins SPINE1 dans EVE, vide la table ARP de H1 (`clear arp`) puis pingue H2. Le BUM passe-t-il encore ? Pourquoi ? Rallume SPINE1.

**Tâche 8.** *(Papier)* Limites du *flood and learn* : que se passe-t-il pour une MAC inconnue, pour un ARP, avec 200 leaves et 2 000 VNI ? Où placer la passerelle des serveurs ? Qu'apporte BGP EVPN (lab 3.09) ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Multicast** ([fiche](../../docs/fiches/multicast.md))
>   - `ip multicast-routing` **et** `ip pim sparse-mode` sur **toutes** les interfaces du chemin, y compris celle vers la source et celle vers les récepteurs : une interface oubliée = échec RPF silencieux (`show ip mroute count`, compteur RPF failed).
>   - L'échec RPF : le routeur attend le flux par l'interface de sa **meilleure route unicast vers la source** ; en cas de chemin asymétrique, `ip mroute` statique ou MBGP.
>   - Un RP statique doit être configuré sur **tous** les routeurs PIM, y compris le RP lui-même (`ip pim rp-address`) ; Auto-RP a besoin de `autorp listener` (ou dense) pour que les groupes 224.0.1.39/40 se diffusent en sparse.
>   - Sans récepteur enregistré, `show ip mroute` ne montre que `(*,G)` côté RP : un ping vers le groupe depuis la source ne « marche » pas s'il n'y a personne qui a envoyé de *join* ; `ip igmp join-group` sur une interface de test.
>   - IGMP snooping sur un VLAN sans routeur PIM : il faut un **querier** (`ip igmp snooping querier`) sinon les entrées expirent et le flux est coupé après 260 s.
>   - SSM (232/8) ignore le RP : les récepteurs doivent faire des *joins* IGMPv3 (S,G) ; un hôte IGMPv2 ne recevra jamais un flux SSM (sauf `ip igmp ssm-map`).
>   - PIM bidirectionnel : `ip pim bidir-enable` sur tous les routeurs **avant** de déclarer le RP `bidir`, et il n'y a pas de (S,G) : ne cherche pas un arbre de source dans `show ip mroute`.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip pim rp` (LEAF1) | RP `10.70.0.100` pour `239.1.1.0/24` |
| `show nve vni` (LEAF1) | VNI 10010 : `Up`, groupe `239.1.1.10` ; VNI 10020 : `Up`, `UnicastStatic` |
| `show nve peers` (LEAF1) | `10.70.1.12`, `Up`, appris par le plan de données |
| `show mac address-table vlan 10` (LEAF1) | MAC de H2 sur `nve1(10.70.1.12)` |
| `ping 10.80.10.12` (H1), `ping 10.80.20.14` (H3) | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip pim rp` (LEAF1) → RP `10.70.0.100` pour `239.1.1.0/24`
> - [ ] `show nve vni` (LEAF1) → VNI 10010 : `Up`, groupe `239.1.1.10` ; VNI 10020 : `Up`, `UnicastStatic`
> - [ ] `show nve peers` (LEAF1) → `10.70.1.12`, `Up`, appris par le plan de données
> - [ ] `show mac address-table vlan 10` (LEAF1) → MAC de H2 sur `nve1(10.70.1.12)`
> - [ ] `ping 10.80.10.12` (H1), `ping 10.80.20.14` (H3) → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VXLAN (RFC 7348) : VTEP · interface `nve` · VNI · correspondance VLAN–VNI (`vn-segment`) · trafic BUM ; underlay multicast PIM-SM avec RP *anycast* sur les spines ; réplication à la source (*ingress replication*) statique ; apprentissage des adresses MAC par le plan de données ; capture de l'encapsulation.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : le premier paquet</summary>

H1 commence par un ARP en diffusion : LEAF1 l'encapsule vers le **groupe** du VNI. LEAF2, abonné au groupe, le reçoit, apprend la MAC de H1 derrière la source VTEP `10.70.1.11`, et le délivre à H2.
</details>

## Pour aller plus loin

- Ajoute un troisième leaf et observe l'arbre multicast du groupe `239.1.1.10`.
- Remplace PIM-SM par PIM bidirectionnel pour les groupes VXLAN, plus économe en états.
- Ajoute une passerelle centralisée pour le VLAN 10 sur LEAF2 et mesure le détour du trafic de H1.

## Questions d'entretien

1. Qu'est-ce qu'un VTEP ? Et un VNI ?
2. Quel est le surcoût de VXLAN, et quelle conséquence sur la MTU ?
3. Comment le trafic BUM est-il transporté ? Avantages du multicast et de la réplication à la source ?
4. Comment un VTEP apprend-il les MAC distantes en *flood and learn* ?
5. Pourquoi le port UDP source de VXLAN varie-t-il ?
6. Qu'est-ce qu'un RP *anycast* ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
