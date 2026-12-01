# Lab 4.17 · Session de dépannage 3 (Helios) : pannes croisées

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | 2 h, chronométrées |
| **Format** | Dix tickets, 100 points |
| **Blueprint** | CCIE EI v1.1 : partie *Operate* du module 2 (toutes les technologies d'Helios) |
| **Prérequis** | Labs 4.15 et 4.16 ; [la description d'Helios](../helios.md) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1 : partie *Operate* du module 2 (toutes les technologies d'Helios)
> - **Avant de commencer** : Labs 4.15 et 4.16 ; [la description d'Helios](../helios.md)
> - **Au programme** : 10 tickets
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le principe

La dernière session mélange tout : plan de contrôle sain mais plan de données cassé, pannes qui en masquent d'autres, symptômes intermittents. C'est l'esprit des dernières heures du CCIE : savoir **prouver** où est la panne avant de toucher à quoi que ce soit.

## Règles

- Pas de `reload`, pas d'effacement de configuration, pas de route statique.
- PE1 et PE2 font partie du périmètre ; ISP1 et ISP2 non.
- Pour le ticket 10, donne d'abord à AUTO son adresse (`10.10.99.50/24`, passerelle `10.10.99.1`).
- Consoles ouvertes ; SSH : `admin` / `Admin!Helios26`.

## Topologie

![Topologie du lab 4.17](topology.svg)

<!-- labgen:resources:start -->
**18 nœuds** : 4 × Routeur opérateur (IOL-XE), 6 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS), 1 × Ubuntu Server 24.04  
**RAM estimée** : ~9.4 Go · Fichier EVE : [`eve/Lab-4-17-Depannage-3.zip`](eve/Lab-4-17-Depannage-3.zip)  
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

Importe `eve/Lab-4-17-Depannage-3.zip`, démarre tout et attends trois minutes. Sur PC1 et PC2 : `ip dhcp`. Ne lis pas [`configs/initial/`](configs/initial/) avant d'avoir fini.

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
| 1 | 12 | Le datacenter est injoignable depuis le siège, et le siège depuis le datacenter. Toutes les sessions BGP sont établies, et R3 comme DC1 ont les routes attendues. |
| 2 | 10 | Les flux de Nice vers Rennes passent par le siège ; ceux de Rennes vers Nice vont en direct. |
| 3 | 8 | La QoS par agence est appliquée à Nice et au datacenter, mais pas à Rennes. |
| 4 | 12 | Depuis ce matin, l'arbre couvrant du siège a changé : des ports « frontière » apparaissent entre les commutateurs. |
| 5 | 12 | Coupures aléatoires dans le VLAN 10 ; les journaux signalent une adresse en double pour `10.10.10.1`. |
| 6 | 10 | Le trafic Internet du siège sort par ISP2 alors qu'ISP1 fonctionne. |
| 7 | 10 | Le trafic des agences vers le siège passe par R2 ; leur trafic Internet passe bien par R1. |
| 8 | 8 | PC2 a deux adresses IPv6 globales et son accès IPv6 est intermittent. |
| 9 | 10 | PC2 n'obtient plus d'adresse IPv4 après un redémarrage. |
| 10 | 8 | Le serveur d'automatisation (AUTO) ne peut plus ouvrir de session SSH sur R3 ; il y arrive sur les autres routeurs. |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Ticket 1 (12 pts) résolu et vérifié : Le datacenter est injoignable depuis le siège, et le siège depuis le datacenter. Toutes les sessions BGP sont établies, et R3 comme DC1 ont les routes attendues.
> - [ ] Ticket 2 (10 pts) résolu et vérifié : Les flux de Nice vers Rennes passent par le siège ; ceux de Rennes vers Nice vont en direct.
> - [ ] Ticket 3 (8 pts) résolu et vérifié : La QoS par agence est appliquée à Nice et au datacenter, mais pas à Rennes.
> - [ ] Ticket 4 (12 pts) résolu et vérifié : Depuis ce matin, l'arbre couvrant du siège a changé : des ports « frontière » apparaissent entre les commutateurs.
> - [ ] Ticket 5 (12 pts) résolu et vérifié : Coupures aléatoires dans le VLAN 10 ; les journaux signalent une adresse en double pour `10.10.10.1`.
> - [ ] Ticket 6 (10 pts) résolu et vérifié : Le trafic Internet du siège sort par ISP2 alors qu'ISP1 fonctionne.
> - [ ] Ticket 7 (10 pts) résolu et vérifié : Le trafic des agences vers le siège passe par R2 ; leur trafic Internet passe bien par R1.
> - [ ] Ticket 8 (8 pts) résolu et vérifié : PC2 a deux adresses IPv6 globales et son accès IPv6 est intermittent.
> - [ ] Ticket 9 (10 pts) résolu et vérifié : PC2 n'obtient plus d'adresse IPv4 après un redémarrage.
> - [ ] Ticket 10 (8 pts) résolu et vérifié : Le serveur d'automatisation (AUTO) ne peut plus ouvrir de session SSH sur R3 ; il y arrive sur les autres routeurs.
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

## Conseils

- Ticket 1 : quand le plan de contrôle est parfait, suis un paquet. Où porte-t-il une étiquette, et qui l'accepte ?
- Ticket 9 : il dépend peut-être d'un autre ticket ; note ce que tu observes avant et après tes autres corrections.

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/) (la référence Helios complète).
