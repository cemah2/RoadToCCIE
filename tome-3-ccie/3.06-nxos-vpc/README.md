# Lab 3.06 · NX-OS : prise en main et vPC

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 4 h (dont 10 à 15 min de démarrage des Nexus) |
| **Blueprint** | Hors CCIE EI : data center (Cisco DCCOR) ; à rapprocher d'ENCOR v1.2 3.1.c (EtherChannel) et 1.1 (conception) |
| **Prérequis** | Lab 1.04 (EtherChannel), lab 2.04 (HSRP), lab 1.06 (OSPF) |
| **Technologies** | Nexus 9000v, NX-OS 10.5 : `feature`, VRF de gestion, *checkpoint* et *rollback* ; vPC : domaine, *peer-keepalive* dans une VRF, *peer-link*, ports vPC, ports orphelins, cohérence de type 1 et 2, `peer-switch`, `peer-gateway`, `auto-recovery`, `delay restore`, `ip arp synchronize` ; HSRP actif/actif ; SVI de routage entre les deux Nexus |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Nexus 9000v · NX-OS 10.5 : `feature` · VRF de gestion · *checkpoint* et *rollback* ; vPC : domaine · *peer-keepalive* dans une VRF · *peer-link* · ports vPC · ports orphelins · cohérence de type 1 et 2 · `peer-switch` · `peer-gateway` · `auto-recovery` · `delay restore` · `ip arp synchronize` ; HSRP actif/actif ; SVI de routage entre les deux Nexus
> - **Points du blueprint** : Hors CCIE EI : data center (Cisco DCCOR) ; à rapprocher d'ENCOR v1.2 3.1.c (EtherChannel) et 1.1 (conception)
> - **Avant de commencer** : Lab 1.04 (EtherChannel), lab 2.04 (HSRP), lab 1.06 (OSPF)
> - **Au programme** : 11 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 05 · P2 ≈ 1 h 25 · P3 ≈ 1 h 25 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [Haute disponibilité et convergence](../../docs/fiches/fhrp.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [Routage inter-VLAN](../../docs/fiches/vlan-trunks.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp prépare son premier vrai **centre de données**, qui accueillera les serveurs aujourd'hui dispersés à Lyon et à Paris (NetCorp 09). Le standard du secteur est Cisco Nexus sous **NX-OS**, et la brique de base de la redondance d'accès est le **vPC** : deux Nexus qui se présentent comme un seul switch aux équipements raccordés, sans spanning tree qui bloque la moitié des liens.

## Objectifs

- Se repérer dans NX-OS : fonctions à activer, VRF de gestion, différences avec IOS, *checkpoint* et *rollback*.
- Construire un domaine vPC complet et vérifier sa cohérence.
- Assurer la passerelle des serveurs des deux côtés (HSRP actif/actif, `peer-gateway`).
- Prévoir le comportement du vPC dans chaque panne : *keepalive*, *peer-link*, perte d'un Nexus, ports orphelins.

## Topologie

![Topologie du lab 3.06](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur IOL-XE 17.15, 2 × Nexus 9000v NX-OS 10.5, 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~17.2 Go · Fichier EVE : [`eve/Lab-3-06-NXOS-vPC.zip`](eve/Lab-3-06-NXOS-vPC.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **CORE** | Ethernet0/0 | `10.60.0.1/30` | N9K-1 Eth1/6 |
| **CORE** | Ethernet0/1 | `10.60.0.5/30` | N9K-2 Eth1/6 |
| **CORE** | Loopback0 | `10.60.255.1/32` | Router-ID |
| **CORE** | Loopback1 | `10.60.200.1/24` | Réseau du campus (simulé) |
| **N9K-1** | Ethernet1/1 | - | N9K-2 Eth1/1 |
| **N9K-1** | Ethernet1/2 | - | N9K-2 Eth1/2 |
| **N9K-1** | Ethernet1/3 | `10.255.255.1/30` | N9K-2 Eth1/3 |
| **N9K-1** | Ethernet1/4 | - | ACC1 e0/0 |
| **N9K-1** | Ethernet1/5 | - | ORPH eth0 |
| **N9K-1** | Ethernet1/6 | `10.60.0.2/30` | CORE e0/0 |
| **N9K-1** | Vlan10 | `10.60.10.252/24` | VLAN 10 (HSRP .254) |
| **N9K-1** | Vlan20 | `10.60.20.252/24` | VLAN 20 (HSRP .254) |
| **N9K-1** | Vlan3999 | `10.60.0.9/30` | OSPF entre les deux Nexus |
| **N9K-1** | loopback0 | `10.60.255.11/32` | Router-ID |
| **N9K-2** | Ethernet1/1 | - | N9K-1 Eth1/1 |
| **N9K-2** | Ethernet1/2 | - | N9K-1 Eth1/2 |
| **N9K-2** | Ethernet1/3 | `10.255.255.2/30` | N9K-1 Eth1/3 |
| **N9K-2** | Ethernet1/4 | - | ACC1 e0/1 |
| **N9K-2** | Ethernet1/6 | `10.60.0.6/30` | CORE e0/1 |
| **N9K-2** | Vlan10 | `10.60.10.253/24` | VLAN 10 (HSRP .254) |
| **N9K-2** | Vlan20 | `10.60.20.253/24` | VLAN 20 (HSRP .254) |
| **N9K-2** | Vlan3999 | `10.60.0.10/30` | OSPF entre les deux Nexus |
| **N9K-2** | loopback0 | `10.60.255.12/32` | Router-ID |
| **ACC1** | Ethernet0/0 | - | N9K-1 Eth1/4 |
| **ACC1** | Ethernet0/1 | - | N9K-2 Eth1/4 |
| **ACC1** | Ethernet0/2 | - | SRV10 eth0 |
| **ACC1** | Ethernet0/3 | - | PC20 eth0 |
| **ORPH** | eth0 | - | N9K-1 Eth1/5 |
| **SRV10** | eth0 | - | ACC1 e0/2 |
| **PC20** | eth0 | - | ACC1 e0/3 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Domaine vPC | 10 ; N9K-1 primaire (priorité de rôle 10), N9K-2 secondaire (20) |
| *Peer-link* | `port-channel1` = Eth1/1 et Eth1/2, LACP, VLAN 10, 20 et 3999 |
| *Peer-keepalive* | Eth1/3, VRF `KEEPALIVE`, `10.255.255.1` ↔ `.2` |
| vPC 20 | `port-channel20` = Eth1/4 des deux Nexus, vers ACC1 (LACP) |
| VLAN | 10 SERVEURS `10.60.10.0/24`, 20 UTILISATEURS `10.60.20.0/24`, 3999 routage entre Nexus `10.60.0.8/30` |
| HSRP | Groupes 10 et 20, version 2, adresse virtuelle `.254` ; N9K-1 priorité 110 |
| OSPF | Zone 0 ; CORE annonce `10.60.200.0/24` |

## Mise en place

1. Importe `eve/Lab-3-06-NXOS-vPC.zip` et démarre tous les nœuds. Chaque Nexus 9000v demande **8 Go** et met **5 à 10 minutes** à démarrer.
2. Les Nexus reçoivent une configuration minimale (nom, compte `admin` / `NetCorp!2026`). Si EVE ne l'a pas appliquée, réponds `skip` à la question de **POAP**, choisis le mot de passe `NetCorp!2026`, puis colle le contenu de `configs/initial/`.
3. CORE, ACC1 et les VPCS sont prêts : ACC1 a déjà son EtherChannel LACP vers les deux Nexus.

## Tâches

### Partie 1 : NX-OS

**Tâche 1.** Fais le tour du système : `show version`, `show module`, `show interface brief`, `show vrf`, `show ip interface brief vrf all`. Les interfaces sont-elles de niveau 2 ou de niveau 3 par défaut (`show running-config all | include "system default"`) ? Qu'est-ce que `mgmt0` et pourquoi est-il dans une VRF à part ?

**Tâche 2.** Essaie `router ospf 1`. Pourquoi est-ce refusé ? Active les fonctions nécessaires au lab et lis `show feature`.

**Tâche 3.** Crée un *checkpoint* `AVANT-VPC`. Configure Eth1/6, la loopback et OSPF vers CORE ; vérifie avec `show ip ospf neighbors` et `show ip route`. Affiche les différences avec le *checkpoint* (`show diff rollback-patch checkpoint AVANT-VPC running-config`).

### Partie 2 : le vPC

**Tâche 4.** Crée les VLAN, la VRF `KEEPALIVE` et le lien de *keepalive*, puis le domaine vPC et le *peer-link*. Vérifie `show vpc`, `show vpc peer-keepalive` et `show vpc role`. Lequel est primaire, et pourquoi ?

**Tâche 5.** Crée le vPC 20 vers ACC1. Vérifie `show vpc 20` et `show port-channel summary` sur les Nexus, `show etherchannel summary` et `show spanning-tree` sur ACC1. Combien de switchs ACC1 croit-il voir ?

**Tâche 6.** Provoque deux incohérences, l'une après l'autre, et lis `show vpc consistency-parameters vpc 20` :

1. sur N9K-2, `spanning-tree mode mst` ;
2. sur N9K-2, `port-channel20` n'autorise plus que le VLAN 10.

Quelle différence de comportement entre le type 1 et le type 2 ? Corrige.

**Tâche 7.** Crée les SVI, HSRP et le VLAN 3999. Depuis SRV10, `ping 10.60.200.1`. Lequel des Nexus achemine les paquets de SRV10 ? Pourquoi les deux peuvent-ils le faire, alors qu'un seul est HSRP *active* ? À quoi sert `peer-gateway` ?

### Partie 3 : les pannes

Pour chaque panne, prévois d'abord le résultat, puis vérifie, puis rétablis. Garde un *ping* continu de SRV10 vers `10.60.200.1` et de ORPH vers `10.60.20.10`.

**Tâche 8.** Coupe le *keepalive* (Eth1/3 de N9K-2).

**Tâche 9.** *Keepalive* rétabli, coupe le *peer-link* (`port-channel1` de N9K-2). Qu'arrive-t-il aux ports vPC et aux SVI de N9K-2 ? À ORPH ?

**Tâche 10.** Tout rétabli, éteins N9K-1 dans EVE. Que devient N9K-2 ? Redémarre N9K-1 : pourquoi ses ports vPC attendent-ils avant de remonter ?

**Tâche 11.** *(Papier)* Où brancher un serveur orphelin, et que fait `vpc orphan-port suspend` ? Pourquoi un routeur externe ne doit-il pas former d'adjacence de routage **à travers** un port vPC (et ce que change `layer3 peer-router`) ? Compare vPC, VSS et StackWise Virtual.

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
> - **Haute disponibilité et convergence** ([fiche](../../docs/fiches/fhrp.md))
>   - BFD doit être activé dans le protocole (`bfd all-interfaces` ou `neighbor … fall-over bfd`) **en plus** de `bfd interval` sur l'interface : l'un sans l'autre ne crée aucune session (`show bfd neighbors` vide).
>   - BFD en mode écho a besoin que le voisin réponde aux paquets dont la source est l'adresse locale : `no ip redirects` sur l'interface, et uRPF strict le casse.
>   - Les temporisateurs rapides (OSPF `hello 1 dead 3`, HSRP msec) ne servent à rien si le **lien physique** met 5 s à être détecté down (`carrier-delay`), ou si le switch intermédiaire masque la coupure : BFD existe pour ça.
>   - LFA ne protège que si une **alternative sans boucle** existe topologiquement (triangle, pas carré) ; `show ip ospf rib` / `show ip route … repair-paths` le dit, pas la configuration.
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
> - **Routage inter-VLAN** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Une SVI reste `down/down` tant qu'aucun port actif n'appartient au VLAN (ou qu'un trunk ne l'autorise) : ce n'est pas un problème de configuration de la SVI.
>   - Sur un switch L3, `ip routing` n'est pas activé par défaut sur toutes les plateformes : sans lui, les SVI répondent au ping mais le routage entre VLAN ne se fait pas.
>   - En router-on-a-stick, `encapsulation dot1Q 10` se tape **avant** l'adresse IP sur la sous-interface, et le port physique doit être `no shutdown` sans adresse.
>   - Le VLAN natif en router-on-a-stick se déclare avec `encapsulation dot1Q 1 native` ; sinon le trafic non étiqueté est ignoré.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show vpc` (N9K-1) | *Peer status* : `peer adjacency formed ok` ; *keepalive* : `peer is alive` ; vPC 20 `up`, `success` |
| `show vpc role` | N9K-1 `primary`, N9K-2 `secondary` |
| `show etherchannel summary` (ACC1) | `Po1(SU)`, deux membres `P` |
| `show hsrp brief` | Groupes 10 et 20 : N9K-1 `Active`, N9K-2 `Standby` |
| `ping 10.60.200.1` (SRV10) | OK |
| `show ip ospf neighbors` (N9K-1) | CORE et N9K-2 (par Vlan3999) en `FULL` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show vpc` (N9K-1) → *Peer status* : `peer adjacency formed ok` ; *keepalive* : `peer is alive` ; vPC 20 `up`, `success`
> - [ ] `show vpc role` → N9K-1 `primary`, N9K-2 `secondary`
> - [ ] `show etherchannel summary` (ACC1) → `Po1(SU)`, deux membres `P`
> - [ ] `show hsrp brief` → Groupes 10 et 20 : N9K-1 `Active`, N9K-2 `Standby`
> - [ ] `ping 10.60.200.1` (SRV10) → OK
> - [ ] `show ip ospf neighbors` (N9K-1) → CORE et N9K-2 (par Vlan3999) en `FULL`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Nexus 9000v · NX-OS 10.5 : `feature` · VRF de gestion · *checkpoint* et *rollback* ; vPC : domaine · *peer-keepalive* dans une VRF · *peer-link* · ports vPC · ports orphelins · cohérence de type 1 et 2 · `peer-switch` · `peer-gateway` · `auto-recovery` · `delay restore` · `ip arp synchronize` ; HSRP actif/actif ; SVI de routage entre les deux Nexus.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : NX-OS est modulaire</summary>

Sur NX-OS, chaque protocole est un processus qu'on active : `feature ospf`, `feature vpc`… Tant qu'une fonction est inactive, ses commandes n'existent pas.
</details>

<details>
<summary>Tâche 9 : le rôle de chacun</summary>

Quand le *peer-link* tombe alors que le *keepalive* prouve que l'autre est vivant, c'est le **secondaire** qui se sacrifie, pour éviter deux switchs qui transmettraient chacun de leur côté.
</details>

## Pour aller plus loin

- Ajoute un second switch d'accès en vPC 30, puis un serveur Linux avec deux cartes en *bond* LACP directement sur les deux Nexus.
- Remplace HSRP par une passerelle *anycast* : c'est ce que fera le VXLAN EVPN (lab 3.09).
- Lis `show vpc brief` et `show system internal vpc` pendant une panne pour suivre la machine d'états.

## Questions d'entretien

1. Rôle du *peer-link* et du *peer-keepalive* ? Pourquoi ne pas les mettre sur les mêmes liens ?
2. Que se passe-t-il quand le *peer-link* tombe ? Et quand les deux liens tombent ?
3. Différence entre une incohérence de type 1 et de type 2 ?
4. Qu'est-ce qu'un port orphelin ?
5. Pourquoi les deux Nexus routent-ils pour l'adresse HSRP en vPC ?
6. Que font `peer-gateway`, `peer-switch` et `auto-recovery` ?

## Solution

[SOLUTION.md](SOLUTION.md), avec les configurations de [N9K-1](configs/solution/N9K-1.cfg) et [N9K-2](configs/solution/N9K-2.cfg).
