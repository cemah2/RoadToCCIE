# NetCorp 09 · Le WAN opérateur

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 8 h |
| **Type** | Lab de synthèse, fil rouge (étape 9 sur 10) |
| **Blueprint** | CCIE EI v1.1 : 3.2 (L3VPN, côté client), 1.5 (BGP), 2.2 (SD-WAN, conception) ; ENARSI v1.2 : 1.2 (redistribution), 1.11 (BGP) |
| **Prérequis** | [NetCorp 08](../netcorp-08-le-datacenter/), labs 3.15 et 3.16 (MPLS, L3VPN), 3.11 à 3.14 (SD-WAN) |
| **À faire après** | Lab 3.16. L'état final de ce lab sert de point de départ à NetCorp 10. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Raccordement et étanchéité · Routage · Étude de migration vers le SD-WAN · Migration, recette et documentation
> - **Points du blueprint** : CCIE EI v1.1 : 3.2 (L3VPN, côté client), 1.5 (BGP), 2.2 (SD-WAN, conception) ; ENARSI v1.2 : 1.2 (redistribution), 1.11 (BGP)
> - **Avant de commencer** : [NetCorp 08](../netcorp-08-le-datacenter/), labs 3.15 et 3.16 (MPLS, L3VPN), 3.11 à 3.14 (SD-WAN)
> - **Au programme** : un cahier des charges en 4 parties, noté sur 100, 10 tests de validation
> - **Fiches de révision** : [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [BGP](../../docs/fiches/bgp.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [MPLS et L3VPN](../../docs/fiches/mpls.md) · [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

Le contrat de la liaison louée Lyon–Paris arrive à échéance, et Bordeaux, l'agence la plus active, se plaint de son VPN sur Internet. NetCorp vient de signer avec **TransitNet** (l'opérateur des labs 3.15 et 3.16) un **VPN MPLS** (L3VPN) qui relie Paris, Lyon et Bordeaux. TransitNet a tout configuré de son côté ; à toi de raccorder NetCorp.

La direction veut :

- que le MPLS devienne le chemin **principal** entre Paris, Lyon et Bordeaux, dans les deux sens ;
- que la liaison louée (jusqu'à sa résiliation) et le DMVPN restent des **secours automatiques** ;
- que rien ne change pour Grenoble, Nantes, Lille et le datacenter ;
- qu'aucune route interne ne parte chez les opérateurs Internet, ni aucune route Internet chez TransitNet.

Enfin, le DSI prépare l'étape suivante : remplacer à terme MPLS, DMVPN et liaison louée par un **SD-WAN**. Il te demande une étude de migration.

Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 09](topology.svg)

<!-- labgen:resources:start -->
**49 nœuds** : 3 × Routeur opérateur (IOL-XE), 2 × Linux Lubuntu 20.04 (bureau), 12 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 13 × PC virtuel (VPCS), 2 × Serveur simulé (IOL-XE), 1 × ASAv 9.22, 1 × Cisco ISE 3.4 (évaluation), 4 × Nexus 9000v NX-OS 10.5, 1 × Ubuntu Server 24.04  
**RAM estimée** : ~70.0 Go · Fichier EVE : [`eve/Lab-NC-09-NetCorp-09.zip`](eve/Lab-NC-09-NetCorp-09.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP1** | Ethernet0/0 | `203.0.113.9/30` | - | BDX-RTR1 e0/0 |
| **ISP1** | Ethernet0/1 | `203.0.113.1/30` | `2001:db8:cafe:1::1/64` | LYO-RTR1 e0/1 |
| **ISP1** | Ethernet0/2 | `203.0.113.5/30` | `2001:db8:cafe:2::1/64` | PAR-RTR1 e0/1 |
| **ISP1** | Ethernet0/3 | `100.66.0.1/30` | - | ISP2 e0/3 |
| **ISP1** | Ethernet1/0 | `203.0.113.13/30` | - | NTE-RTR1 e0/0 |
| **ISP1** | Loopback1 | `198.51.100.1/24` | `2001:db8:cafe::1/64` | Internet (www.example.lab) |
| **ISP1** | Loopback2 | `198.51.100.53/32` | - | DNS de l'opérateur |
| **ISP1** | Loopback3 | `198.51.100.123/32` | - | NTP de l'opérateur |
| **LYO-SRV1** | e0 | `10.1.30.10/24` | `2001:db8:1:30::10/64` | LYO-CORE1 e1/0 |
| **LYO-RTR1** | Ethernet0/0 | `10.1.0.1/30` | `2001:db8:1:f1::1/64` | LYO-CORE1 e0/0 |
| **LYO-RTR1** | Ethernet0/1 | `203.0.113.2/30` | `2001:db8:cafe:1::2/64` | ISP1 e0/1 |
| **LYO-RTR1** | Ethernet0/2 | `10.1.0.5/30` | `2001:db8:1:f2::1/64` | LYO-CORE2 e0/0 |
| **LYO-RTR1** | Ethernet0/3 | `10.0.12.1/30` | `2001:db8:2:f012::1/64` | PAR-RTR1 e0/3 |
| **LYO-RTR1** | Ethernet1/0 | `10.0.21.1/30` | - | GRE-RTR1 e0/0 |
| **LYO-RTR1** | Ethernet1/1 | `172.21.2.2/30` | - | TN-PE2 e0/2 |
| **LYO-RTR1** | Loopback0 | `10.1.255.1/32` | `2001:db8:1:ffff::1/128` | Loopback (zone 1), DHCP et NTP de Lyon |
| **LYO-CORE1** | Ethernet0/0 | `10.1.0.2/30` | `2001:db8:1:f1::2/64` | LYO-RTR1 e0/0 |
| **LYO-CORE1** | Ethernet0/1 | - | - | LYO-SW2 e0/1 |
| **LYO-CORE1** | Ethernet0/2 | - | - | LYO-SW2 e0/2 |
| **LYO-CORE1** | Ethernet0/3 | - | - | LYO-CORE2 e0/3 |
| **LYO-CORE1** | Ethernet1/0 | - | - | LYO-SRV1 e0 |
| **LYO-CORE1** | Ethernet1/1 | - | - | LYO-SW3 e0/1 |
| **LYO-CORE1** | Ethernet1/2 | - | - | LYO-SW3 e0/2 |
| **LYO-CORE1** | Ethernet1/3 | - | - | LYO-CORE2 e1/3 |
| **LYO-CORE1** | Ethernet2/0 | - | - | ISE Gi0 |
| **LYO-CORE1** | Loopback0 | `10.1.255.2/32` | `2001:db8:1:ffff::2/128` | Loopback (zone 1) |
| **LYO-CORE1** | Vlan10 | `10.1.10.252/24` | `2001:db8:1:10::252/64` | VLAN 10 (VIP .254) |
| **LYO-CORE1** | Vlan20 | `10.1.20.252/24` | `2001:db8:1:20::252/64` | VLAN 20 (VIP .254) |
| **LYO-CORE1** | Vlan30 | `10.1.30.252/24` | `2001:db8:1:30::252/64` | VLAN 30 (VIP .254) |
| **LYO-CORE1** | Vlan40 | `10.1.40.252/24` | `2001:db8:1:40::252/64` | VLAN 40 (VIP .254) |
| **LYO-CORE1** | Vlan99 | `10.1.99.252/24` | - | VLAN 99 (VIP .254) |
| **LYO-CORE2** | Ethernet0/0 | `10.1.0.6/30` | `2001:db8:1:f2::3/64` | LYO-RTR1 e0/2 |
| **LYO-CORE2** | Ethernet0/1 | - | - | LYO-SW2 e1/2 |
| **LYO-CORE2** | Ethernet0/2 | - | - | LYO-SW3 e1/2 |
| **LYO-CORE2** | Ethernet0/3 | - | - | LYO-CORE1 e0/3 |
| **LYO-CORE2** | Ethernet1/3 | - | - | LYO-CORE1 e1/3 |
| **LYO-CORE2** | Loopback0 | `10.1.255.3/32` | `2001:db8:1:ffff::3/128` | Loopback (zone 1) |
| **LYO-CORE2** | Vlan10 | `10.1.10.253/24` | `2001:db8:1:10::253/64` | VLAN 10 (VIP .254) |
| **LYO-CORE2** | Vlan20 | `10.1.20.253/24` | `2001:db8:1:20::253/64` | VLAN 20 (VIP .254) |
| **LYO-CORE2** | Vlan30 | `10.1.30.253/24` | `2001:db8:1:30::253/64` | VLAN 30 (VIP .254) |
| **LYO-CORE2** | Vlan40 | `10.1.40.253/24` | `2001:db8:1:40::253/64` | VLAN 40 (VIP .254) |
| **LYO-CORE2** | Vlan99 | `10.1.99.253/24` | - | VLAN 99 (VIP .254) |
| **LYO-SW2** | Ethernet0/1 | - | - | LYO-CORE1 e0/1 |
| **LYO-SW2** | Ethernet0/2 | - | - | LYO-CORE1 e0/2 |
| **LYO-SW2** | Ethernet1/0 | - | - | PC-ADM1 eth0 |
| **LYO-SW2** | Ethernet1/1 | - | - | PC-USR1 eth0 |
| **LYO-SW2** | Ethernet1/2 | - | - | LYO-CORE2 e0/1 |
| **LYO-SW2** | Vlan99 | `10.1.99.12/24` | - | Management |
| **LYO-SW3** | Ethernet0/1 | - | - | LYO-CORE1 e1/1 |
| **LYO-SW3** | Ethernet0/2 | - | - | LYO-CORE1 e1/2 |
| **LYO-SW3** | Ethernet1/0 | - | - | PC-USR2 eth0 |
| **LYO-SW3** | Ethernet1/1 | - | - | LYO-PC3 e0 |
| **LYO-SW3** | Ethernet1/2 | - | - | LYO-CORE2 e0/2 |
| **LYO-SW3** | Vlan99 | `10.1.99.13/24` | - | Management |
| **PC-ADM1** | eth0 | - | - | LYO-SW2 e1/0 |
| **PC-USR1** | eth0 | - | - | LYO-SW2 e1/1 |
| **PC-USR2** | eth0 | - | - | LYO-SW3 e1/0 |
| **PAR-RTR1** | Ethernet0/0 | `10.2.250.1/30` | `2001:db8:2:f001::1/64` | PAR-CORE1 e0/0 |
| **PAR-RTR1** | Ethernet0/1 | `203.0.113.6/30` | `2001:db8:cafe:2::2/64` | ISP1 e0/2 |
| **PAR-RTR1** | Ethernet0/2 | `10.2.250.5/30` | `2001:db8:2:f002::1/64` | PAR-CORE2 e0/0 |
| **PAR-RTR1** | Ethernet0/3 | `10.0.12.2/30` | `2001:db8:2:f012::2/64` | LYO-RTR1 e0/3 |
| **PAR-RTR1** | Ethernet1/0 | `172.21.1.2/30` | - | TN-PE1 e0/2 |
| **PAR-RTR1** | Loopback0 | `10.2.255.1/32` | `2001:db8:2:ffff::1/128` | Loopback (zone 0), DHCP et NTP de Paris |
| **PAR-RTR1** | Tunnel100 | `10.0.100.1/24` | - | DMVPN (réseau) |
| **PAR-RTR2** | Ethernet0/0 | `10.2.250.29/30` | `2001:db8:2:f008::1/64` | PAR-CORE1 e1/0 |
| **PAR-RTR2** | Ethernet0/1 | `100.64.2.2/30` | - | ISP2 e0/0 |
| **PAR-RTR2** | Ethernet0/2 | `10.2.250.33/30` | `2001:db8:2:f009::1/64` | PAR-CORE2 e1/0 |
| **PAR-RTR2** | Loopback0 | `10.2.255.6/32` | `2001:db8:2:ffff::6/128` | Loopback (zone 0), iBGP |
| **PAR-RTR2** | Tunnel100 | `10.0.100.2/24` | - | DMVPN (réseau) |
| **ISP2** | Ethernet0/0 | `100.64.2.1/30` | - | PAR-RTR2 e0/1 |
| **ISP2** | Ethernet0/1 | `100.64.12.1/30` | - | LIL-RTR1 e0/0 |
| **ISP2** | Ethernet0/3 | `100.66.0.2/30` | - | ISP1 e0/3 |
| **ISP2** | Loopback1 | `100.200.1.1/24` | - | Clients d'ISP2 |
| **PAR-WEB** | Ethernet0/0 | `192.0.2.10/26` | - | PAR-FW1 Gi0/1 |
| **PAR-CORE1** | Ethernet0/0 | `10.2.250.2/30` | `2001:db8:2:f001::2/64` | PAR-RTR1 e0/0 |
| **PAR-CORE1** | Ethernet0/1 | `10.2.250.9/30` | `2001:db8:2:f003::1/64` | PAR-CORE2 e0/1 |
| **PAR-CORE1** | Ethernet0/2 | `10.2.250.13/30` | `2001:db8:2:f004::1/64` | PAR-DIST1 e0/0 |
| **PAR-CORE1** | Ethernet0/3 | `10.2.250.17/30` | `2001:db8:2:f005::1/64` | PAR-DIST2 e0/0 |
| **PAR-CORE1** | Ethernet1/0 | `10.2.250.30/30` | `2001:db8:2:f008::2/64` | PAR-RTR2 e0/0 |
| **PAR-CORE1** | Ethernet1/1 | `10.2.250.37/30` | - | PAR-FW1 Gi0/0 |
| **PAR-CORE1** | Ethernet1/2 | `10.2.250.41/30` | - | PAR-LEAF1 Eth1/7 |
| **PAR-CORE1** | Loopback0 | `10.2.255.2/32` | `2001:db8:2:ffff::2/128` | Loopback (zone 0) |
| **PAR-CORE2** | Ethernet0/0 | `10.2.250.6/30` | `2001:db8:2:f002::2/64` | PAR-RTR1 e0/2 |
| **PAR-CORE2** | Ethernet0/1 | `10.2.250.10/30` | `2001:db8:2:f003::2/64` | PAR-CORE1 e0/1 |
| **PAR-CORE2** | Ethernet0/2 | `10.2.250.21/30` | `2001:db8:2:f006::1/64` | PAR-DIST1 e0/1 |
| **PAR-CORE2** | Ethernet0/3 | `10.2.250.25/30` | `2001:db8:2:f007::1/64` | PAR-DIST2 e0/1 |
| **PAR-CORE2** | Ethernet1/0 | `10.2.250.34/30` | `2001:db8:2:f009::2/64` | PAR-RTR2 e0/2 |
| **PAR-CORE2** | Ethernet1/1 | `10.2.250.45/30` | - | PAR-LEAF1 Eth1/8 |
| **PAR-CORE2** | Loopback0 | `10.2.255.3/32` | `2001:db8:2:ffff::3/128` | Loopback (zone 0) |
| **PAR-DIST1** | Ethernet0/0 | `10.2.250.14/30` | `2001:db8:2:f004::2/64` | PAR-CORE1 e0/2 |
| **PAR-DIST1** | Ethernet0/1 | `10.2.250.22/30` | `2001:db8:2:f006::2/64` | PAR-CORE2 e0/2 |
| **PAR-DIST1** | Ethernet0/2 | - | - | PAR-DIST2 e0/2 |
| **PAR-DIST1** | Ethernet0/3 | - | - | PAR-DIST2 e0/3 |
| **PAR-DIST1** | Ethernet1/0 | - | - | PAR-ACC1 e0/1 |
| **PAR-DIST1** | Ethernet1/1 | - | - | PAR-ACC2 e0/1 |
| **PAR-DIST1** | Loopback0 | `10.2.255.4/32` | `2001:db8:2:ffff::4/128` | Loopback (zone 0) |
| **PAR-DIST1** | Vlan10 | `10.2.10.252/24` | `2001:db8:2:10::252/64` | VLAN 10 (VIP .254) |
| **PAR-DIST1** | Vlan20 | `10.2.20.252/24` | `2001:db8:2:20::252/64` | VLAN 20 (VIP .254) |
| **PAR-DIST1** | Vlan40 | `10.2.40.252/24` | `2001:db8:2:40::252/64` | VLAN 40 (VIP .254) |
| **PAR-DIST1** | Vlan99 | `10.2.99.252/24` | - | VLAN 99 (VIP .254) |
| **PAR-DIST2** | Ethernet0/0 | `10.2.250.18/30` | `2001:db8:2:f005::2/64` | PAR-CORE1 e0/3 |
| **PAR-DIST2** | Ethernet0/1 | `10.2.250.26/30` | `2001:db8:2:f007::2/64` | PAR-CORE2 e0/3 |
| **PAR-DIST2** | Ethernet0/2 | - | - | PAR-DIST1 e0/2 |
| **PAR-DIST2** | Ethernet0/3 | - | - | PAR-DIST1 e0/3 |
| **PAR-DIST2** | Ethernet1/0 | - | - | PAR-ACC1 e0/2 |
| **PAR-DIST2** | Ethernet1/1 | - | - | PAR-ACC2 e0/2 |
| **PAR-DIST2** | Loopback0 | `10.2.255.5/32` | `2001:db8:2:ffff::5/128` | Loopback (zone 0) |
| **PAR-DIST2** | Vlan10 | `10.2.10.253/24` | `2001:db8:2:10::253/64` | VLAN 10 (VIP .254) |
| **PAR-DIST2** | Vlan20 | `10.2.20.253/24` | `2001:db8:2:20::253/64` | VLAN 20 (VIP .254) |
| **PAR-DIST2** | Vlan40 | `10.2.40.253/24` | `2001:db8:2:40::253/64` | VLAN 40 (VIP .254) |
| **PAR-DIST2** | Vlan99 | `10.2.99.253/24` | - | VLAN 99 (VIP .254) |
| **PAR-ACC1** | Ethernet0/1 | - | - | PAR-DIST1 e1/0 |
| **PAR-ACC1** | Ethernet0/2 | - | - | PAR-DIST2 e1/0 |
| **PAR-ACC1** | Ethernet1/0 | - | - | PC-PAR1 eth0 |
| **PAR-ACC1** | Vlan99 | `10.2.99.11/24` | - | Management |
| **PAR-ACC2** | Ethernet0/1 | - | - | PAR-DIST1 e1/1 |
| **PAR-ACC2** | Ethernet0/2 | - | - | PAR-DIST2 e1/1 |
| **PAR-ACC2** | Ethernet1/0 | - | - | PC-PAR2 eth0 |
| **PAR-ACC2** | Vlan99 | `10.2.99.12/24` | - | Management |
| **PC-PAR1** | eth0 | - | - | PAR-ACC1 e1/0 |
| **PC-PAR2** | eth0 | - | - | PAR-ACC2 e1/0 |
| **PAR-FW1** | GigabitEthernet0/0 | `10.2.250.38/30` | - | PAR-CORE1 e1/1 |
| **PAR-FW1** | GigabitEthernet0/1 | `192.0.2.1/26` | - | PAR-WEB e0/0 |
| **BDX-RTR1** | Ethernet0/0 | `203.0.113.10/30` | - | ISP1 e0/0 |
| **BDX-RTR1** | Ethernet0/1 | `10.11.20.254/24` | - | PC-BDX eth0 |
| **BDX-RTR1** | Ethernet0/2 | `172.21.3.2/30` | - | TN-PE3 e0/2 |
| **BDX-RTR1** | Loopback0 | `10.11.255.1/32` | - | Loopback0 : EIGRP, services |
| **BDX-RTR1** | Tunnel100 | `10.0.100.11/24` | - | DMVPN (réseau) |
| **PC-BDX** | eth0 | - | - | BDX-RTR1 e0/1 |
| **NTE-RTR1** | Ethernet0/0 | `203.0.113.14/30` | - | ISP1 e1/0 |
| **NTE-RTR1** | Ethernet0/1 | `10.13.20.254/24` | - | PC-NTE eth0 |
| **NTE-RTR1** | Loopback0 | `10.13.255.1/32` | - | Loopback0 : EIGRP, services |
| **NTE-RTR1** | Tunnel100 | `10.0.100.13/24` | - | DMVPN (réseau) |
| **PC-NTE** | eth0 | - | - | NTE-RTR1 e0/1 |
| **LIL-RTR1** | Ethernet0/0 | `100.64.12.2/30` | - | ISP2 e0/1 |
| **LIL-RTR1** | Ethernet0/1 | `10.12.20.254/24` | - | PC-LIL eth0 |
| **LIL-RTR1** | Ethernet0/2 | `10.12.50.254/24` | - | PC-INV eth0 |
| **LIL-RTR1** | Loopback0 | `10.12.255.1/32` | - | Loopback0 : EIGRP, services |
| **LIL-RTR1** | Tunnel100 | `10.0.100.12/24` | - | DMVPN (réseau) |
| **PC-LIL** | eth0 | - | - | LIL-RTR1 e0/1 |
| **ISE** | GigabitEthernet0 | `10.1.30.20/24` | - | LYO-CORE1 e2/0 |
| **LYO-PC3** | e0 | - | - | LYO-SW3 e1/1 |
| **PC-INV** | eth0 | - | - | LIL-RTR1 e0/2 |
| **GRE-RTR1** | Ethernet0/0 | `10.0.21.2/30` | - | LYO-RTR1 e1/0 |
| **GRE-RTR1** | Ethernet0/1 | `10.1.0.1/30` | - | GRE-RTR2 e0/0 |
| **GRE-RTR1** | Ethernet0/2 | `10.1.0.5/30` | - | GRE-RTR3 e0/0 |
| **GRE-RTR1** | Loopback0 | `10.1.255.1/32` | - | Loopback0 (en conflit avec LYO-RTR1) |
| **GRE-RTR2** | Ethernet0/0 | `10.1.0.2/30` | - | GRE-RTR1 e0/1 |
| **GRE-RTR2** | Ethernet0/1 | `10.1.0.9/30` | - | GRE-RTR3 e0/1 |
| **GRE-RTR2** | Ethernet0/2 | `100.80.0.2/30` | - | GRE-ISP e0/0 |
| **GRE-RTR2** | Ethernet0/3 | `10.1.10.254/24` | - | PC-GRE eth0 |
| **GRE-RTR2** | Loopback0 | `10.1.255.2/32` | - | Loopback0 |
| **GRE-RTR3** | Ethernet0/0 | `10.1.0.6/30` | - | GRE-RTR1 e0/2 |
| **GRE-RTR3** | Ethernet0/1 | `10.1.0.10/30` | - | GRE-RTR2 e0/1 |
| **GRE-RTR3** | Ethernet0/2 | `10.1.20.254/24` | - | GRE-SRV e0/0 |
| **GRE-RTR3** | Loopback0 | `10.1.255.3/32` | - | Loopback0 |
| **GRE-RTR3** | Loopback100 | `192.168.100.1/24` | - | ERP de Grenoble (simulé) |
| **GRE-ISP** | Ethernet0/0 | `100.80.0.1/30` | - | GRE-RTR2 e0/2 |
| **GRE-ISP** | Loopback1 | `100.81.1.1/24` | - | Internet de Grenoble |
| **PC-GRE** | eth0 | `10.1.10.10/24` | - | GRE-RTR2 e0/3 |
| **GRE-SRV** | Ethernet0/0 | `10.1.20.10/24` | - | GRE-RTR3 e0/2 |
| **PAR-SPINE1** | Ethernet1/1 | `10.2.248.0/31` | - | PAR-LEAF1 Eth1/1 |
| **PAR-SPINE1** | Ethernet1/2 | `10.2.248.2/31` | - | PAR-LEAF2 Eth1/1 |
| **PAR-SPINE1** | loopback0 | `10.2.249.1/32` | - | Router-ID, BGP EVPN |
| **PAR-SPINE2** | Ethernet1/1 | `10.2.248.4/31` | - | PAR-LEAF1 Eth1/2 |
| **PAR-SPINE2** | Ethernet1/2 | `10.2.248.6/31` | - | PAR-LEAF2 Eth1/2 |
| **PAR-SPINE2** | loopback0 | `10.2.249.2/32` | - | Router-ID, BGP EVPN |
| **PAR-LEAF1** | Ethernet1/1 | `10.2.248.1/31` | - | PAR-SPINE1 Eth1/1 |
| **PAR-LEAF1** | Ethernet1/2 | `10.2.248.5/31` | - | PAR-SPINE2 Eth1/1 |
| **PAR-LEAF1** | Ethernet1/5 | - | - | PAR-SUP1 e0 |
| **PAR-LEAF1** | Ethernet1/6 | - | - | PAR-APP1 eth0 |
| **PAR-LEAF1** | Ethernet1/7 | `10.2.250.42/30` | - | PAR-CORE1 e1/2 |
| **PAR-LEAF1** | Ethernet1/8 | `10.2.250.46/30` | - | PAR-CORE2 e1/1 |
| **PAR-LEAF1** | Vlan100 | `10.2.100.254/24` | - | Passerelle anycast SUPERVISION (VRF PROD) |
| **PAR-LEAF1** | Vlan110 | `10.2.110.254/24` | - | Passerelle anycast APPS (VRF PROD) |
| **PAR-LEAF1** | Vlan120 | `10.2.120.254/24` | - | Passerelle anycast BDD (VRF PROD) |
| **PAR-LEAF1** | loopback0 | `10.2.249.11/32` | - | Router-ID, BGP EVPN |
| **PAR-LEAF1** | loopback1 | `10.2.249.111/32` | - | Source VTEP (nve1) |
| **PAR-LEAF1** | loopback10 | `10.2.127.11/32` | - | Journaux et NTP (VRF PROD) |
| **PAR-LEAF2** | Ethernet1/1 | `10.2.248.3/31` | - | PAR-SPINE1 Eth1/2 |
| **PAR-LEAF2** | Ethernet1/2 | `10.2.248.7/31` | - | PAR-SPINE2 Eth1/2 |
| **PAR-LEAF2** | Ethernet1/5 | - | - | PAR-APP2 eth0 |
| **PAR-LEAF2** | Ethernet1/6 | - | - | PAR-BDD1 eth0 |
| **PAR-LEAF2** | Vlan100 | `10.2.100.254/24` | - | Passerelle anycast SUPERVISION (VRF PROD) |
| **PAR-LEAF2** | Vlan110 | `10.2.110.254/24` | - | Passerelle anycast APPS (VRF PROD) |
| **PAR-LEAF2** | Vlan120 | `10.2.120.254/24` | - | Passerelle anycast BDD (VRF PROD) |
| **PAR-LEAF2** | loopback0 | `10.2.249.12/32` | - | Router-ID, BGP EVPN |
| **PAR-LEAF2** | loopback1 | `10.2.249.112/32` | - | Source VTEP (nve1) |
| **PAR-LEAF2** | loopback10 | `10.2.127.12/32` | - | Journaux et NTP (VRF PROD) |
| **PAR-SUP1** | e0 | `10.2.100.10/24` | - | PAR-LEAF1 Eth1/5 |
| **PAR-SUP1** | e1 | - | - | CLOUD0 (réseau) |
| **PAR-APP1** | eth0 | `10.2.110.11/24` | - | PAR-LEAF1 Eth1/6 |
| **PAR-APP2** | eth0 | `10.2.110.12/24` | - | PAR-LEAF2 Eth1/5 |
| **PAR-BDD1** | eth0 | `10.2.120.21/24` | - | PAR-LEAF2 Eth1/6 |
| **TN-PE1** | Ethernet0/0 | `172.20.0.0/31` | - | TN-PE2 e0/0 |
| **TN-PE1** | Ethernet0/1 | `172.20.0.2/31` | - | TN-PE3 e0/0 |
| **TN-PE1** | Ethernet0/2 | `172.21.1.1/30` | - | PAR-RTR1 e1/0 |
| **TN-PE1** | Loopback0 | `172.20.255.1/32` | - | Loopback TransitNet |
| **TN-PE2** | Ethernet0/0 | `172.20.0.1/31` | - | TN-PE1 e0/0 |
| **TN-PE2** | Ethernet0/1 | `172.20.0.4/31` | - | TN-PE3 e0/1 |
| **TN-PE2** | Ethernet0/2 | `172.21.2.1/30` | - | LYO-RTR1 e1/1 |
| **TN-PE2** | Loopback0 | `172.20.255.2/32` | - | Loopback TransitNet |
| **TN-PE3** | Ethernet0/0 | `172.20.0.3/31` | - | TN-PE1 e0/1 |
| **TN-PE3** | Ethernet0/1 | `172.20.0.5/31` | - | TN-PE2 e0/1 |
| **TN-PE3** | Ethernet0/2 | `172.21.3.1/30` | - | BDX-RTR1 e0/2 |
| **TN-PE3** | Loopback0 | `172.20.255.3/32` | - | Loopback TransitNet |
<!-- labgen:addressing:end -->

### Le contrat TransitNet

| Élément | Valeur |
|---|---|
| Service | L3VPN, VRF `NETCORP` (référence NC-2026-07) |
| AS de TransitNet | 64500 ; NetCorp garde l'AS **65001** sur tous ses sites (TransitNet fait l'`as-override`) |
| Raccordements | Paris : PAR-RTR1 e1/0 ↔ TN-PE1 ; Lyon : LYO-RTR1 e1/1 ↔ TN-PE2 ; Bordeaux : BDX-RTR1 e0/2 ↔ TN-PE3 ; liens `172.21.<site>.0/30`, TransitNet en `.1`, NetCorp en `.2` (site 1 Paris, 2 Lyon, 3 Bordeaux) |
| Sessions | eBGP, mot de passe MD5 `Bgp!Tn2026`, BFD 300 ms × 3 |
| Limite | 100 préfixes par site, au-delà TransitNet coupe la session |

### Ce que chaque site annonce

| Site | Préfixes annoncés à TransitNet |
|---|---|
| Paris | Tous les réseaux de Paris (`10.2.0.0/16`, en détail), le résumé des agences `10.8.0.0/13`, la DMZ `192.0.2.0/26` |
| Lyon | `10.1.0.0/16`, Grenoble tel que NetCorp le voit (`10.21.0.0/16`) et l'ERP `192.168.100.0/24` |
| Bordeaux | `10.11.20.0/24` et sa loopback `10.11.255.1/32` |

## Mise en place

1. Importe `eve/Lab-NC-09-NetCorp-09.zip`. NetCorp démarre dans l'état final de NetCorp 08 ; les trois routeurs de TransitNet sont déjà configurés (ne les modifie pas).
2. Pour économiser la mémoire, ISE et les Nexus peuvent rester éteints jusqu'à la recette finale.
3. Les ports PAR-RTR1 e1/0, LYO-RTR1 e1/1 et BDX-RTR1 e0/2 sont câblés mais éteints.

## Cahier des charges

### A. Raccordement et étanchéité (30 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | Sessions eBGP vers TransitNet sur PAR-RTR1, LYO-RTR1 et BDX-RTR1, conformes au contrat (MD5, BFD) ; NetCorp limite lui aussi le nombre de préfixes reçus. | 8 |
| A2 | Chaque site annonce exactement ses préfixes (tableau ci-dessus) et n'accepte de TransitNet que ceux des **autres** sites ; Bordeaux n'accepte pas le résumé des agences (il joint Nantes et Lille par le DMVPN). | 12 |
| A3 | ISP1 et ISP2 ne reçoivent toujours que le PI `192.0.2.0/24` ; les routes internes ne circulent pas en iBGP (il reste réservé à Internet) ; TransitNet ne reçoit aucune route d'Internet. | 10 |

### B. Routage (35 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | Le MPLS est le chemin principal entre Paris, Lyon et Bordeaux, **dans les deux sens**, pour tous les réseaux de ces sites (datacenter compris) ; explication écrite de ce qui le garantit pour chaque sens. | 15 |
| B2 | Secours automatiques : liaison louée pour Lyon–Paris, DMVPN pour Bordeaux ; retour au MPLS à son rétablissement. | 8 |
| B3 | Grenoble joint toujours Paris et la DMZ ; Lyon joint toujours Nantes et Lille. | 7 |
| B4 | Aucune modification sur les équipements internes des sites (cœurs, distribution, accès, datacenter). | 5 |

### C. Étude de migration vers le SD-WAN (20 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | Architecture cible (section 4 de [`LIVRABLE.md`](LIVRABLE.md)) : contrôleurs et emplacement, transports et couleurs par site, VPN de service, organisation des sites, politiques (topologie, routage applicatif), accès Internet. | 8 |
| C2 | Plan de migration site par site, avec la période de coexistence : par où passe le trafic entre un site migré et un site qui ne l'est pas, et sur quel équipement. | 8 |
| C3 | Ressources de calcul, licences, risques et retour arrière. | 4 |

### D. Migration, recette et documentation (15 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Plan d'intervention rédigé **avant** d'intervenir (section 2) : aucune coupure de plus de quelques secondes entre sites. | 5 |
| D2 | Recette exécutée et procès-verbal rempli (section 3). | 6 |
| D3 | Fiche du contrat TransitNet et nouvelle version dans ton dépôt Git. | 4 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
>   - `ip nhrp network-id` identifie le nuage NHRP **localement** mais doit être cohérent dans la pratique ; et `tunnel key` doit être identique sur tous si on l'utilise (sinon les paquets sont jetés en silence).
>   - Avec IPsec sur DMVPN : `tunnel protection ipsec profile … shared` dès qu'un routeur porte deux tunnels sur la même interface source.
>   - Un spoke derrière un NAT : le hub voit son adresse NBMA traduite ; `show dmvpn detail` et `show ip nhrp` sur le hub montrent `(Claimed NBMA)` différente de l'enregistrée, c'est normal avec NAT-T.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **MPLS et L3VPN** ([fiche](../../docs/fiches/mpls.md))
>   - LDP ne distribue des étiquettes que pour les préfixes **dans la table de routage** par l'IGP : une loopback de PE annoncée en /32 par OSPF mais résumée en /24 quelque part casse le LSP de bout en bout (sans message d'erreur, juste des paquets jetés sur le P).
>   - Le prochain saut d'une route VPNv4 doit être joignable **par une route étiquetée** : `next-hop-self` sur les sessions iBGP VPNv4 si le PE utilise un lien eBGP, et MTU ≥ 1508 sur le cœur pour deux étiquettes.
>   - Le `route-distinguisher` rend les préfixes uniques, le `route-target` décide qui importe : deux VRF avec le même RD et des RT différents fonctionnent, l'inverse aussi ; ne confonds pas en dépannage (`show bgp vpnv4 unicast all`).
>   - Sur IOS XR, rien n'est actif avant `commit` ; et une politique de routage (`route-policy`) est obligatoire sur chaque session **eBGP** sinon aucune route n'est échangée (`pass` au minimum).
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `show ip bgp summary` sur PAR-RTR1, LYO-RTR1, BDX-RTR1 ; `show bfd neighbors` | Session TransitNet établie, nombre de préfixes reçus attendu ; BFD `Up` |
| R2 | `show ip bgp neighbors <TransitNet> advertised-routes` sur chaque site | Exactement les préfixes du tableau |
| R3 | `show ip bgp neighbors <ISP> advertised-routes` sur PAR-RTR1, PAR-RTR2, LYO-RTR1 | `192.0.2.0/24` seul |
| R4 | `show ip route 10.2.10.0` et `show ip route 10.11.20.0` sur LYO-RTR1 ; `show ip route 10.1.0.0` sur PAR-RTR1 | Routes BGP via TransitNet |
| R5 | `traceroute` de PC-ADM1 vers PC-PAR1, puis de PC-PAR1 vers PC-ADM1 | Par `172.21.x.x` dans les deux sens |
| R6 | `traceroute` de PC-BDX vers PC-PAR1 et vers PAR-APP1, et retour | Par le MPLS dans les deux sens |
| R7 | `ping 10.2.10.254` depuis PC-GRE ; `ping 10.13.20.254` depuis PC-USR1 | OK ; OK |
| R8 | `ping` continu de PC-ADM1 vers PC-PAR1, `shutdown` de LYO-RTR1 e1/1 | Bascule par la liaison louée en moins d'une seconde ou deux ; retour au MPLS au `no shutdown` |
| R9 | Même test entre PC-BDX et PC-PAR1, coupure de BDX-RTR1 e0/2 | Bascule par le DMVPN |
| R10 | Recette de NetCorp 08 | Non-régression |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp summary` sur PAR-RTR1, LYO-RTR1, BDX-RTR1 ; `show bfd neighbors` → Session TransitNet établie, nombre de préfixes reçus attendu ; BFD `Up`
> - [ ] `show ip bgp neighbors <TransitNet> advertised-routes` sur chaque site → Exactement les préfixes du tableau
> - [ ] `show ip bgp neighbors <ISP> advertised-routes` sur PAR-RTR1, PAR-RTR2, LYO-RTR1 → `192.0.2.0/24` seul
> - [ ] `show ip route 10.2.10.0` et `show ip route 10.11.20.0` sur LYO-RTR1 ; `show ip route 10.1.0.0` sur PAR-RTR1 → Routes BGP via TransitNet
> - [ ] `traceroute` de PC-ADM1 vers PC-PAR1, puis de PC-PAR1 vers PC-ADM1 → Par `172.21.x.x` dans les deux sens
> - [ ] `traceroute` de PC-BDX vers PC-PAR1 et vers PAR-APP1, et retour → Par le MPLS dans les deux sens
> - [ ] `ping 10.2.10.254` depuis PC-GRE ; `ping 10.13.20.254` depuis PC-USR1 → OK ; OK
> - [ ] `ping` continu de PC-ADM1 vers PC-PAR1, `shutdown` de LYO-RTR1 e1/1 → Bascule par la liaison louée en moins d'une seconde ou deux ; retour au MPLS au `no shutdown`
> - [ ] Même test entre PC-BDX et PC-PAR1, coupure de BDX-RTR1 e0/2 → Bascule par le DMVPN
> - [ ] Recette de NetCorp 08 → Non-régression
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Raccordement et étanchéité · Routage · Étude de migration vers le SD-WAN · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Une route BGP l'emporte sur OSPF par la distance administrative… seulement à longueur de préfixe égale. Regarde ce que chaque routeur connaît déjà par OSPF, et avec quel masque.
- Un routeur qui apprend la même route en eBGP (par TransitNet) et en iBGP (par un autre site) ne choisit pas forcément l'eBGP : relis l'ordre de sélection BGP.
- `match as-path 1` (`^$`) laisse passer **tout** ce que le routeur a lui-même injecté dans BGP, et tout ce qu'il a appris en iBGP. Qu'as-tu injecté depuis NetCorp 04 ?
- Une redistribution ne voit que les routes **installées** par le protocole source. Quand une route OSPF est remplacée par une route BGP, que deviennent les redistributions d'OSPF vers d'autres protocoles ?

## Pour aller plus loin

- Demande à TransitNet un second raccordement pour Paris (sur PAR-RTR2) et répartis la charge.
- Ajoute IPv6 sur le MPLS (6VPE côté TransitNet, eBGP IPv6 côté NetCorp) et résilie la liaison louée.
- Déploie la cible SD-WAN de ta section 4 sur Bordeaux et Paris avec les contrôleurs du lab 3.11.

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 10.
