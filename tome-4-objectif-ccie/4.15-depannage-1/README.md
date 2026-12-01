# Lab 4.15 · Session de dépannage 1 (Helios) : campus, OSPF et agences

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | 2 h, chronométrées |
| **Format** | Dix tickets, 100 points |
| **Blueprint** | CCIE EI v1.1 : partie *Operate* du module 2 (commutation, OSPF, DMVPN, EIGRP, redistribution) |
| **Prérequis** | Lire [la description d'Helios](../helios.md) ; labs 4.01 à 4.10 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1 : partie *Operate* du module 2 (commutation, OSPF, DMVPN, EIGRP, redistribution)
> - **Avant de commencer** : Lire [la description d'Helios](../helios.md) ; labs 4.01 à 4.10
> - **Au programme** : 10 tickets
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le principe

Le réseau d'Helios est complet, mais dix pannes y ont été introduites. Chaque ticket décrit un **symptôme**, tel qu'un utilisateur ou la supervision le rapporte, jamais la cause. Tu dois rétablir le fonctionnement décrit dans [la description d'Helios](../helios.md), en corrigeant la **cause** par la modification la plus simple.

Comme au CCIE :

- un ticket rapporte ses points seulement s'il est entièrement résolu et que rien d'autre n'a été cassé ;
- les tickets sont indépendants, mais une panne peut en cacher une autre ;
- ne passe pas plus de 15 minutes sur un ticket au premier tour : note-le, avance, reviens.

## Règles

- Pas de `reload`, pas d'effacement de configuration, pas de route statique.
- Ne contourne pas une panne : par exemple, ne remplace pas l'authentification OSPF par l'absence d'authentification.
- Les opérateurs (ISP1, ISP2, PE1, PE2) sont hors périmètre dans cette session.
- Les consoles sont ouvertes ; SSH : `admin` / `Admin!Helios26`.

## Topologie

![Topologie du lab 4.15](topology.svg)

<!-- labgen:resources:start -->
**18 nœuds** : 4 × Routeur opérateur (IOL-XE), 6 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS), 1 × Ubuntu Server 24.04  
**RAM estimée** : ~9.4 Go · Fichier EVE : [`eve/Lab-4-15-Depannage-1.zip`](eve/Lab-4-15-Depannage-1.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP1** | Ethernet0/0 | `100.64.1.1/30` | `2001:db8:ff01::1/64` | R1 e0/0 |
| **ISP1** | Ethernet0/1 | `100.64.0.1/30` | - | ISP2 e0/1 |
| **ISP1** | Ethernet0/2 | `100.64.11.1/30` | - | BR1 e0/0 |
| **ISP1** | Ethernet0/3 | `100.64.12.1/30` | - | BR2 e0/0 |
| **ISP1** | Loopback1 | `8.8.8.8/24` | `2001:db8:ffff::1/64` | Internet |
| **ISP2** | Ethernet0/0 | `100.64.2.1/30` | - | R2 e0/0 |
| **ISP2** | Ethernet0/1 | `100.64.0.2/30` | - | ISP1 e0/1 |
| **ISP2** | Ethernet0/2 | `100.64.13.1/30` | - | DC1 e0/0 |
| **ISP2** | Loopback1 | `1.1.1.1/24` | - | Internet |
| **PE1** | Ethernet0/0 | `172.16.0.1/30` | - | PE2 e0/0 |
| **PE1** | Ethernet0/1 | `172.16.1.1/30` | - | R3 e0/0 |
| **PE1** | Loopback0 | `172.16.255.1/32` | - | Router-ID |
| **R1** | Ethernet0/0 | `100.64.1.2/30` | `2001:db8:ff01::2/64` | ISP1 e0/0 |
| **R1** | Ethernet0/1 | `10.10.254.1/30` | - | SW1 e0/0 |
| **R1** | Ethernet0/2 | `10.10.254.5/30` | - | SW2 e0/0 |
| **R1** | Loopback0 | `10.10.255.1/32` | - | Router-ID |
| **R1** | Tunnel100 | `10.200.0.1/24` | - | DMVPN (couche dmvpn) |
| **R3** | Ethernet0/0 | `172.16.1.2/30` | - | PE1 e0/1 |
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
| **SW1** | Vlan10 | - | `2001:db8:10:10::2/64` | IPv6 (couche ipv6) |
| **SW1** | Vlan20 | `10.10.20.2/24` | - | VOIX (VIP .1) |
| **SW1** | Vlan20 | - | `2001:db8:10:20::2/64` | IPv6 (couche ipv6) |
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
| **SW2** | Vlan10 | - | `2001:db8:10:10::3/64` | IPv6 (couche ipv6) |
| **SW2** | Vlan20 | `10.10.20.3/24` | - | VOIX (VIP .1) |
| **SW2** | Vlan20 | - | `2001:db8:10:20::3/64` | IPv6 (couche ipv6) |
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
| **PE2** | Ethernet0/1 | `172.16.2.1/30` | - | DC1 e0/1 |
| **PE2** | Loopback0 | `172.16.255.2/32` | - | Router-ID |
| **DC1** | Ethernet0/0 | `100.64.13.2/30` | - | ISP2 e0/2 |
| **DC1** | Ethernet0/1 | `172.16.2.2/30` | - | PE2 e0/1 |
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

Le plan complet et la conception de référence sont dans [la description d'Helios](../helios.md).

## Mise en place

Importe `eve/Lab-4-15-Depannage-1.zip`, démarre tout et attends trois minutes. Sur PC1 et PC2 : `ip dhcp`. L'état initial est dans [`configs/initial/`](configs/initial/) ; ne le lis pas avant d'avoir fini, ce serait comme lire les pannes.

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

## Les tickets

| # | Points | Ticket |
|---|---|---|
| 1 | 8 | PC1 (VLAN 10, SW3) n'obtient pas d'adresse. |
| 2 | 8 | PC2 (VLAN 20, SW4) obtient une adresse, mais ne joint rien en dehors de son VLAN. |
| 3 | 10 | La supervision signale qu'une adjacence OSPF manque au siège, du côté de SW2. |
| 4 | 12 | Depuis SW2, un `traceroute 10.30.10.10 source Vlan20` passe par R1 ou R2 avant d'arriver à R3. Le chemin attendu est direct, de SW2 à R3. |
| 5 | 8 | Le lien entre SW1 et SW2 ne fonctionne qu'à moitié : la supervision ne compte qu'un seul port actif dans l'agrégat. |
| 6 | 10 | Le trafic du VLAN 20 de SW4 remonte par SW1 pour rejoindre SW2, alors que SW4 a un lien direct vers SW2. |
| 7 | 8 | La passerelle active du VLAN 20 est SW1 ; la conception prévoit SW2. |
| 8 | 12 | L'agence de Rennes (BR2) ne joint plus ni le siège ni le datacenter. |
| 9 | 12 | Nice (BR1) joint le siège, mais le siège ne joint pas le LAN de Nice (`10.41.10.1`). |
| 10 | 12 | Depuis le siège, le trafic vers les agences passe par R2 au lieu de R1. |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Ticket 1 (8 pts) résolu et vérifié : PC1 (VLAN 10, SW3) n'obtient pas d'adresse.
> - [ ] Ticket 2 (8 pts) résolu et vérifié : PC2 (VLAN 20, SW4) obtient une adresse, mais ne joint rien en dehors de son VLAN.
> - [ ] Ticket 3 (10 pts) résolu et vérifié : La supervision signale qu'une adjacence OSPF manque au siège, du côté de SW2.
> - [ ] Ticket 4 (12 pts) résolu et vérifié : Depuis SW2, un `traceroute 10.30.10.10 source Vlan20` passe par R1 ou R2 avant d'arriver à R3. Le chemin attendu est direct, de SW2 à R3.
> - [ ] Ticket 5 (8 pts) résolu et vérifié : Le lien entre SW1 et SW2 ne fonctionne qu'à moitié : la supervision ne compte qu'un seul port actif dans l'agrégat.
> - [ ] Ticket 6 (10 pts) résolu et vérifié : Le trafic du VLAN 20 de SW4 remonte par SW1 pour rejoindre SW2, alors que SW4 a un lien direct vers SW2.
> - [ ] Ticket 7 (8 pts) résolu et vérifié : La passerelle active du VLAN 20 est SW1 ; la conception prévoit SW2.
> - [ ] Ticket 8 (12 pts) résolu et vérifié : L'agence de Rennes (BR2) ne joint plus ni le siège ni le datacenter.
> - [ ] Ticket 9 (12 pts) résolu et vérifié : Nice (BR1) joint le siège, mais le siège ne joint pas le LAN de Nice (`10.41.10.1`).
> - [ ] Ticket 10 (12 pts) résolu et vérifié : Depuis le siège, le trafic vers les agences passe par R2 au lieu de R1.
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

## Méthode conseillée

1. Fais un premier tour rapide : pour chaque ticket, vérifie le symptôme et note une hypothèse.
2. Commence par les couches basses (commutation), puis le routage, puis le WAN : une panne basse peut créer des symptômes hauts.
3. Pour chaque correction, vérifie le symptôme **et** l'absence d'effet de bord (adjacences, chemins).

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/) (la référence Helios complète).
