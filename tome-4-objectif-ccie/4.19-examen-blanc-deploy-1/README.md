# Lab 4.19 · Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | 2 h 30, chronométrées |
| **Format** | Six sections, 100 points ; correction par vérification du résultat |
| **Blueprint** | CCIE EI v1.1, module 2 : 1.1 (commutation), 1.2 à 1.4 (routage, redistribution), 3.3 (DMVPN, IPsec), 4.5 (redondance de passerelle) |
| **Prérequis** | [La description d'Helios](../helios.md) ; labs 4.01 à 4.10 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1, module 2 : 1.1 (commutation), 1.2 à 1.4 (routage, redistribution), 3.3 (DMVPN, IPsec), 4.5 (redondance de passerelle)
> - **Avant de commencer** : [La description d'Helios](../helios.md) ; labs 4.01 à 4.10
> - **Au programme** : 9 tests de validation
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Les règles de l'épreuve

- Le réseau ne contient que son **socle** : adresses, VRF Internet des agences, opérateurs configurés. Tout le reste est à construire.
- Respecte **exactement** les noms, numéros et mots de passe donnés : la correction les vérifie.
- Pas de route statique supplémentaire, pas de `network` dans OSPF (activation par interface), pas de modification des opérateurs.
- Chaque exigence est notée sur son résultat vérifiable ; une exigence partiellement remplie ne rapporte rien.
- Lis tout l'énoncé avant de commencer : certaines exigences en conditionnent d'autres.

## Topologie

![Topologie du lab 4.19](topology.svg)

<!-- labgen:resources:start -->
**18 nœuds** : 4 × Routeur opérateur (IOL-XE), 6 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS), 1 × Ubuntu Server 24.04  
**RAM estimée** : ~9.4 Go · Fichier EVE : [`eve/Lab-4-19-Deploy-1.zip`](eve/Lab-4-19-Deploy-1.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP1** | Ethernet0/0 | `100.64.1.1/30` | - | R1 e0/0 |
| **ISP1** | Ethernet0/1 | `100.64.0.1/30` | - | ISP2 e0/1 |
| **ISP1** | Ethernet0/2 | `100.64.11.1/30` | - | BR1 e0/0 |
| **ISP1** | Ethernet0/3 | `100.64.12.1/30` | - | BR2 e0/0 |
| **ISP1** | Loopback1 | `8.8.8.8/24` | `2001:db8:ffff::1/64` | Internet |
| **ISP2** | Ethernet0/0 | `100.64.2.1/30` | - | R2 e0/0 |
| **ISP2** | Ethernet0/1 | `100.64.0.2/30` | - | ISP1 e0/1 |
| **ISP2** | Ethernet0/2 | `100.64.13.1/30` | - | DC1 e0/0 |
| **ISP2** | Loopback1 | `1.1.1.1/24` | - | Internet |
| **PE1** | Ethernet0/0 | `172.16.0.1/30` | - | PE2 e0/0 |
| **PE1** | Ethernet0/1 | - | - | R3 e0/0 |
| **PE1** | Loopback0 | `172.16.255.1/32` | - | Router-ID |
| **R1** | Ethernet0/0 | `100.64.1.2/30` | - | ISP1 e0/0 |
| **R1** | Ethernet0/1 | `10.10.254.1/30` | - | SW1 e0/0 |
| **R1** | Ethernet0/2 | `10.10.254.5/30` | - | SW2 e0/0 |
| **R1** | Loopback0 | `10.10.255.1/32` | - | Router-ID |
| **R1** | Tunnel100 | `10.200.0.1/24` | - | DMVPN (couche dmvpn) |
| **R3** | Ethernet0/0 | - | - | PE1 e0/1 |
| **R3** | Ethernet0/1 | `10.10.254.17/30` | - | SW1 e0/2 |
| **R3** | Ethernet0/2 | `10.10.254.21/30` | - | SW2 e0/2 |
| **R3** | Loopback0 | `10.10.255.3/32` | - | Router-ID |
| **R2** | Ethernet0/0 | `100.64.2.2/30` | - | ISP2 e0/0 |
| **R2** | Ethernet0/1 | `10.10.254.9/30` | - | SW1 e0/1 |
| **R2** | Ethernet0/2 | `10.10.254.13/30` | - | SW2 e0/1 |
| **R2** | Loopback0 | `10.10.255.2/32` | - | Router-ID |
| **R2** | Tunnel100 | `10.200.0.2/24` | - | DMVPN (couche dmvpn) |
| **SW1** | Ethernet0/0 | `10.10.254.2/30` | - | R1 e0/1 |
| **SW1** | Ethernet0/1 | `10.10.254.10/30` | - | R2 e0/1 |
| **SW1** | Ethernet0/2 | `10.10.254.18/30` | - | R3 e0/1 |
| **SW1** | Ethernet0/3 | - | - | SW2 e0/3 |
| **SW1** | Ethernet1/0 | - | - | SW2 e1/0 |
| **SW1** | Ethernet1/1 | - | - | SW3 e0/0 |
| **SW1** | Ethernet1/2 | - | - | SW4 e0/1 |
| **SW1** | Loopback0 | `10.10.255.11/32` | - | Router-ID, RP et BSR |
| **SW1** | Vlan10 | `10.10.10.2/24` | - | UTILISATEURS (VIP .1) |
| **SW1** | Vlan20 | `10.10.20.2/24` | - | VOIX (VIP .1) |
| **SW1** | Vlan99 | `10.10.99.2/24` | - | GESTION (VIP .1) |
| **SW2** | Ethernet0/0 | `10.10.254.6/30` | - | R1 e0/2 |
| **SW2** | Ethernet0/1 | `10.10.254.14/30` | - | R2 e0/2 |
| **SW2** | Ethernet0/2 | `10.10.254.22/30` | - | R3 e0/2 |
| **SW2** | Ethernet0/3 | - | - | SW1 e0/3 |
| **SW2** | Ethernet1/0 | - | - | SW1 e1/0 |
| **SW2** | Ethernet1/1 | - | - | SW4 e0/0 |
| **SW2** | Ethernet1/2 | - | - | SW3 e0/1 |
| **SW2** | Loopback0 | `10.10.255.12/32` | - | Router-ID |
| **SW2** | Vlan10 | `10.10.10.3/24` | - | UTILISATEURS (VIP .1) |
| **SW2** | Vlan20 | `10.10.20.3/24` | - | VOIX (VIP .1) |
| **SW2** | Vlan99 | `10.10.99.3/24` | - | GESTION (VIP .1) |
| **SW3** | Ethernet0/0 | - | - | SW1 e1/1 |
| **SW3** | Ethernet0/1 | - | - | SW2 e1/2 |
| **SW3** | Ethernet0/2 | - | - | PC1 eth0 |
| **SW3** | Ethernet0/3 | - | - | AUTO e0 |
| **SW3** | Vlan99 | `10.10.99.13/24` | - | Gestion |
| **SW4** | Ethernet0/0 | - | - | SW2 e1/1 |
| **SW4** | Ethernet0/1 | - | - | SW1 e1/2 |
| **SW4** | Ethernet0/2 | - | - | PC2 eth0 |
| **SW4** | Vlan99 | `10.10.99.14/24` | - | Gestion |
| **PC1** | eth0 | - | - | SW3 e0/2 |
| **AUTO** | e0 | - | - | SW3 e0/3 |
| **PC2** | eth0 | - | - | SW4 e0/2 |
| **PE2** | Ethernet0/0 | `172.16.0.2/30` | - | PE1 e0/0 |
| **PE2** | Ethernet0/1 | - | - | DC1 e0/1 |
| **PE2** | Loopback0 | `172.16.255.2/32` | - | Router-ID |
| **DC1** | Ethernet0/0 | `100.64.13.2/30` | - | ISP2 e0/2 |
| **DC1** | Ethernet0/1 | - | - | PE2 e0/1 |
| **DC1** | Ethernet0/2 | `10.30.10.1/24` | - | SRV1 eth0 |
| **DC1** | Loopback0 | `10.30.255.1/32` | - | Router-ID |
| **DC1** | Tunnel100 | `10.200.0.13/24` | - | DMVPN (couche dmvpn) |
| **SRV1** | eth0 | `10.30.10.10/24` | - | DC1 e0/2 |
| **BR1** | Ethernet0/0 | `100.64.11.2/30` | - | ISP1 e0/2 |
| **BR1** | Loopback0 | `10.41.255.1/32` | - | Router-ID |
| **BR1** | Loopback1 | `10.41.10.1/24` | - | LAN de Nice |
| **BR1** | Tunnel100 | `10.200.0.11/24` | - | DMVPN (couche dmvpn) |
| **BR2** | Ethernet0/0 | `100.64.12.2/30` | - | ISP1 e0/3 |
| **BR2** | Loopback0 | `10.42.255.1/32` | - | Router-ID |
| **BR2** | Loopback1 | `10.42.10.1/24` | - | LAN de Rennes |
| **BR2** | Tunnel100 | `10.200.0.12/24` | - | DMVPN (couche dmvpn) |
<!-- labgen:addressing:end -->

Le plan complet est dans [la description d'Helios](../helios.md). Les adresses du socle sont déjà configurées.

## Mise en place

Importe `eve/Lab-4-19-Deploy-1.zip` et démarre tout. L'état initial (le socle) est dans [`configs/initial/`](configs/initial/).

## Section 1 · Commutation (20 points)

**1.1 (3 points).** Crée sur SW1, SW2, SW3 et SW4 les VLAN 10 `UTILISATEURS`, 20 `VOIX` et 99 `GESTION`.

**1.2 (3 points).** Tous les liens entre commutateurs sont des trunks 802.1Q, sans négociation DTP.

**1.3 (4 points).** SW1 et SW2 sont reliés par `Port-channel1` (`Ethernet0/3` et `Ethernet1/0`), négocié par LACP des deux côtés.

**1.4 (6 points).** Arbre couvrant MST, région `HELIOS`, révision 1 : instance 1 pour les VLAN 10 et 99, instance 2 pour le VLAN 20. SW1 est racine des instances 0 et 1 et racine de secours de l'instance 2 ; SW2 l'inverse. Utilise les priorités 4096 (racine) et 8192 (secours).

**1.5 (4 points).** Ports d'accès : `Ethernet0/2` de SW3 dans le VLAN 10 (PC1), `Ethernet0/3` de SW3 dans le VLAN 99 (AUTO), `Ethernet0/2` de SW4 dans le VLAN 20 (PC2). Ils passent immédiatement en transmission et se désactivent s'ils reçoivent un BPDU.

## Section 2 · Passerelles et DHCP (12 points)

**2.1 (7 points).** HSRP version 2 sur les SVI de SW1 et SW2 : un groupe par VLAN, de même numéro que le VLAN, adresse virtuelle `.1`. SW1 est actif pour les VLAN 10 et 99, SW2 pour le VLAN 20 (priorité 110 pour l'actif, 100 pour l'autre), et chacun reprend son rôle après une panne.

**2.2 (5 points).** SW1 distribue les adresses des VLAN 10 et 20 (pools `VLAN10` et `VLAN20`) : `.1` à `.20` exclues, passerelle `.1`, DNS `8.8.8.8`, domaine `helios.lab`. PC1 et PC2 obtiennent une adresse.

## Section 3 · OSPF au siège (18 points)

**3.1 (8 points).** OSPF processus 1, aire 0, sur R1, R2, R3, SW1 et SW2 : les liens routés, les loopbacks et les SVI. Activation par interface uniquement. Router-ID = adresse de `Loopback0` ; référence de bande passante 100 Gb/s ; aucune élection de DR sur les liens ; aucune adjacence sur les SVI ni les loopbacks.

**3.2 (6 points).** Authentifie toutes les adjacences en HMAC-SHA-256 avec la chaîne de clés `HELIOS-OSPF`, clé 1, `Ospf!Helios26`.

**3.3 (4 points).** R1 et R2 doivent annoncer une route par défaut dans OSPF dès qu'ils en ont une (elle viendra de BGP dans la partie 2), avec les métriques 10 pour R1 et 20 pour R2, et seulement dans ce cas.

## Section 4 · DMVPN (22 points)

**4.1 (8 points).** IPsec : porte-clés IKEv2 `KR-DMVPN` (tout pair, clé `Dmvpn!Helios26`), profil IKEv2 `IKEV2-DMVPN` (authentification par clé partagée des deux côtés), *transform-set* `TS-DMVPN` (AES-256, SHA-256, mode transport), profil IPsec `IPSEC-DMVPN`. Dans les agences et au datacenter, l'accès Internet est dans la VRF `INET` : le profil doit en tenir compte.

**4.2 (10 points).** `Tunnel100`, DMVPN phase 3, adresses du plan, source `Ethernet0/0` : clé de tunnel 100, NHRP `network-id 100`, authentification NHRP `Helios26`, MTU IP 1400 et MSS 1360. R1 et R2 sont les deux serveurs NHRP ; BR1, BR2 et DC1 s'enregistrent auprès des deux et utilisent la VRF `INET` pour le transport. Les hubs répliquent le multicast vers les agences enregistrées.

**4.3 (4 points).** Le trafic entre agences (et entre une agence et le datacenter) passe en direct après le premier paquet, sans que les agences connaissent les routes précises des autres.

## Section 5 · EIGRP dans le tunnel (14 points)

**5.1 (6 points).** EIGRP nommé `HELIOS`, AS 100, uniquement sur `Tunnel100` (aucune autre interface ne forme d'adjacence), authentifié en HMAC-SHA-256 (`Eigrp!Helios26`). Router-ID = `Loopback0`.

**5.2 (4 points).** BR1, BR2 et DC1 annoncent leurs réseaux (`10.41.0.0/16`, `10.42.0.0/16`, `10.30.0.0/16`) et ne servent jamais de transit.

**5.3 (4 points).** Les hubs n'envoient aux agences que `10.0.0.0/8` (et, dans la partie 2, la route par défaut).

## Section 6 · Redistribution (14 points)

**6.1 (8 points).** R1 et R2 redistribuent :

- d'OSPF vers EIGRP, seulement les préfixes du siège (`10.10.0.0/16` et plus précis) et la route par défaut, marqués de l'étiquette 110, avec la métrique d'amorçage `10000 100 255 1 1400` sur R1 et `10000 1000 255 1 1400` sur R2 ;
- d'EIGRP vers OSPF, en externes de type 2 marquées 100, métrique 100 sur R1 et 200 sur R2.

**6.2 (6 points).** Aucune route ne doit revenir dans le protocole d'où elle vient ; le résumé `10.0.0.0/8` n'entre pas dans OSPF ; les routes marquées 65010 (le datacenter vu par le MPLS, partie 2) n'entrent pas dans EIGRP.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
>   - Croire la configuration plutôt que l'état : `show running-config` dit ce qu'on a voulu, `show … neighbor`, `show ip route`, `show interfaces` disent ce qui est. Dépanne l'état.
>   - Ne pas revenir en arrière après une tentative infructueuse : chaque modification de test doit être annulée si elle n'a rien changé, sinon la « solution » finale en contient trois inutiles (et une future panne).
<!-- labgen:pieges:end -->

## Vérifications de fin d'épreuve

| Vérification | Résultat attendu |
|---|---|
| `show etherchannel summary` (SW1) | `Po1(SU)`, deux ports `(P)` |
| `show spanning-tree mst 2` (SW4) | Racine SW2, `Ethernet0/0` port racine |
| `show standby brief` (SW1, SW2) | SW1 actif pour 10 et 99, SW2 pour 20 |
| `show ip ospf neighbor` (SW1) | R1, R2, R3 `FULL/ -` |
| `show dmvpn` (R1, R2) | BR1, BR2, DC1 `UP` |
| `show ip route` (BR1) | `10.0.0.0/8` par R1 (et R2 en secours), rien de plus précis |
| `show ip route 10.41.10.0` (SW1) | `O E2`, métrique 100, par R1, étiquette 100 |
| `ping 10.30.10.10` (PC1) | OK (par le DMVPN, le MPLS n'est pas encore là) |
| `traceroute 10.42.10.1 source Loopback1` deux fois (BR1) | Direct au second essai |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show etherchannel summary` (SW1) → `Po1(SU)`, deux ports `(P)`
> - [ ] `show spanning-tree mst 2` (SW4) → Racine SW2, `Ethernet0/0` port racine
> - [ ] `show standby brief` (SW1, SW2) → SW1 actif pour 10 et 99, SW2 pour 20
> - [ ] `show ip ospf neighbor` (SW1) → R1, R2, R3 `FULL/ -`
> - [ ] `show dmvpn` (R1, R2) → BR1, BR2, DC1 `UP`
> - [ ] `show ip route` (BR1) → `10.0.0.0/8` par R1 (et R2 en secours), rien de plus précis
> - [ ] `show ip route 10.41.10.0` (SW1) → `O E2`, métrique 100, par R1, étiquette 100
> - [ ] `ping 10.30.10.10` (PC1) → OK (par le DMVPN, le MPLS n'est pas encore là)
> - [ ] `traceroute 10.42.10.1 source Loopback1` deux fois (BR1) → Direct au second essai
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
