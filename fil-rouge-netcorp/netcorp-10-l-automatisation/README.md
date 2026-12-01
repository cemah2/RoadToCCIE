# NetCorp 10 · L'automatisation et l'épreuve finale

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 8 h (dont 2 h d'épreuve de dépannage chronométrée) |
| **Type** | Lab de synthèse, fil rouge (étape 10 sur 10) |
| **Blueprint** | ENCOR v1.2 : 4.1 (supervision), 6.7 (automatisation) ; CCIE EI v1.1 : 5.x (automatisation, Python, Ansible), 1.5 (BGP), 3.2 (L3VPN) ; dépannage de style CCIE sur l'ensemble du réseau |
| **Prérequis** | [NetCorp 09](../netcorp-09-le-wan-operateur/), labs 3.21 à 3.26 (NetBox, Ansible, intégration continue, télémétrie, supervision) |
| **À faire après** | Lab 3.26. C'est la dernière étape du fil rouge. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : La plateforme d'automatisation · Migration, recette et documentation
> - **Points du blueprint** : ENCOR v1.2 : 4.1 (supervision), 6.7 (automatisation) ; CCIE EI v1.1 : 5.x (automatisation, Python, Ansible), 1.5 (BGP), 3.2 (L3VPN) ; dépannage de style CCIE sur l'ensemble du réseau
> - **Avant de commencer** : [NetCorp 09](../netcorp-09-le-wan-operateur/), labs 3.21 à 3.26 (NetBox, Ansible, intégration continue, télémétrie, supervision)
> - **Au programme** : un cahier des charges en 2 parties, noté sur 100, 9 tests de validation
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

Dix étapes plus tard, NetCorp compte un siège, un site historique, trois agences, une société rachetée, un datacenter et un WAN d'opérateur. L'équipe réseau ne peut plus tout faire à la main, et la direction veut deux choses avant de valider ton poste d'architecte :

- une **plateforme d'automatisation** sur PAR-SUP1 : NetBox décrit les routeurs de bordure et d'agences, Ansible y applique le standard de supervision (Lyon et les agences n'en ont pas encore, réserve de NetCorp 08) et vérifie la conformité, un tableau de bord montre l'état du WAN ;
- une **épreuve de dépannage** : ce matin, le support a reçu cinq signalements. Tu as deux heures, comme à l'épreuve pratique du CCIE.

Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 10](topology.svg)

<!-- labgen:resources:start -->
**49 nœuds** : 3 × Routeur opérateur (IOL-XE), 2 × Linux Lubuntu 20.04 (bureau), 12 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 13 × PC virtuel (VPCS), 2 × Serveur simulé (IOL-XE), 1 × ASAv 9.22, 1 × Cisco ISE 3.4 (évaluation), 4 × Nexus 9000v NX-OS 10.5, 1 × Ubuntu Server 24.04  
**RAM estimée** : ~70.0 Go · Fichier EVE : [`eve/Lab-NC-10-NetCorp-10.zip`](eve/Lab-NC-10-NetCorp-10.zip)  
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

| Élément | Valeur |
|---|---|
| Plateforme | PAR-SUP1 (`10.2.100.10`, 8 Go de RAM) : NetBox (port 8000), Ansible, Telegraf, InfluxDB, Grafana (port 3000), rsyslog (NetCorp 08) |
| Routeurs gérés | PAR-RTR1, PAR-RTR2, LYO-RTR1, BDX-RTR1, NTE-RTR1, LIL-RTR1 (par leur Loopback0) |
| SNMPv3 | Utilisateur `supervision`, groupe `SUPERVISION`, SHA et AES 128, `Snmp!NC2026`, depuis PAR-SUP1 seulement |

## Mise en place

1. Importe `eve/Lab-NC-10-NetCorp-10.zip` (49 nœuds). ISE peut rester éteint ; les Nexus sont nécessaires (signalement n° 2).
2. NetCorp démarre dans l'état de NetCorp 09… plus ce que le support a signalé ce matin.
3. Sur PAR-SUP1 : `preparation-par-sup1.sh` de NetCorp 08 (réseau), puis [`preparation-automatisation.sh`](configs/initial/PAR-SUP1/preparation-automatisation.sh) (Docker, NetBox, Ansible).

## Cahier des charges

### A. La plateforme d'automatisation (40 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | NetBox décrit les six routeurs gérés : sites, rôles (bordure, agence), plateforme, Loopback0 comme adresse principale, interfaces WAN décrites ; un contexte de configuration porte les serveurs de journaux, la destination SNMP et la bannière. Le chargement est **idempotent** (script ou playbook). | 12 |
| A2 | Un playbook applique depuis NetBox le standard de supervision aux six routeurs (journaux vers PAR-SUP1 en plus de LYO-SRV1, SNMPv3 restreint, interruptions, SNMP dans la CoPP des routeurs de bordure) ; seconde exécution sans changement. Un second playbook contrôle la conformité (SSH v2, pas de Telnet, accès restreint, bannière, journaux, pas de SNMPv1/v2c) et produit un rapport. | 16 |
| A3 | Un tableau Grafana montre le débit et l'état des liens WAN (MPLS, Internet, liaison louée, DMVPN) des six routeurs, collectés en SNMPv3 par Telegraf. | 12 |

### B. L'épreuve de dépannage (40 points, 2 heures)

Chaque signalement vaut 8 points : 6 pour la correction (sans contourner le problème : pas de route statique, pas de désactivation d'un contrôle de sécurité), 2 pour la cause écrite dans le livrable (section 3), en une ou deux phrases.

| N° | Signalement reçu par le support |
|---|---|
| B1 | « Depuis Bordeaux, l'application de Lyon est lente. » Un `traceroute` de PC-BDX vers `10.1.10.254` passe par Paris. |
| B2 | « La supervision indique qu'une des deux liaisons du datacenter vers le campus ne transporte plus rien. » |
| B3 | « À Nantes, les postes n'obtiennent plus d'adresse. » |
| B4 | « Notre sonde externe dit que le serveur web est injoignable », alors que les clients s'y connectent normalement. La sonde est un `ping` depuis Internet (ISP1, source `198.51.100.1`). |
| B5 | « À Lille, le Wi-Fi des invités n'a plus Internet. » (PC-INV) |

### C. Migration, recette et documentation (20 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | Livrable ([`LIVRABLE.md`](LIVRABLE.md)) : architecture de la plateforme, procédure d'exploitation (ajouter un routeur, changer un serveur de journaux), causes des pannes B1 à B5. | 8 |
| C2 | Recette exécutée et procès-verbal rempli (section 4). | 8 |
| C3 | Tout le code (données NetBox, playbooks, configurations Telegraf et Grafana) dans un dépôt Git, sans aucun secret en clair. | 4 |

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

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | Seconde exécution du chargement de NetBox | Aucune création, aucune modification |
| R2 | `ansible-inventory --graph` | Six routeurs, groupés par site et par rôle |
| R3 | Seconde exécution de `supervision.yml` | `changed=0` |
| R4 | `conformite.yml` | Rapport : toutes les règles à « oui » pour les six routeurs |
| R5 | `snmpwalk` v3 `authPriv` depuis PAR-SUP1 vers `10.13.255.1` | `sysName` de NTE-RTR1 |
| R6 | Journal reçu sur PAR-SUP1 après un `send log` sur LIL-RTR1 | Présent, avec le nom du routeur |
| R7 | Tableau Grafana, coupure de LYO-RTR1 e1/1 | Le lien MPLS de Lyon passe à « down », le trafic bascule sur la liaison louée |
| R8 | B1 à B5 | Chaque signalement résolu, vérifié du point de vue de l'utilisateur |
| R9 | Recette de NetCorp 09 | Non-régression |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Seconde exécution du chargement de NetBox → Aucune création, aucune modification
> - [ ] `ansible-inventory --graph` → Six routeurs, groupés par site et par rôle
> - [ ] Seconde exécution de `supervision.yml` → `changed=0`
> - [ ] `conformite.yml` → Rapport : toutes les règles à « oui » pour les six routeurs
> - [ ] `snmpwalk` v3 `authPriv` depuis PAR-SUP1 vers `10.13.255.1` → `sysName` de NTE-RTR1
> - [ ] Journal reçu sur PAR-SUP1 après un `send log` sur LIL-RTR1 → Présent, avec le nom du routeur
> - [ ] Tableau Grafana, coupure de LYO-RTR1 e1/1 → Le lien MPLS de Lyon passe à « down », le trafic bascule sur la liaison louée
> - [ ] B1 à B5 → Chaque signalement résolu, vérifié du point de vue de l'utilisateur
> - [ ] Recette de NetCorp 09 → Non-régression
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (La plateforme d'automatisation · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Pour l'épreuve, travaille comme au CCIE : lis tous les signalements, commence par ceux que tu juges rapides, note chaque modification. Le problème est rarement là où l'utilisateur le voit.
- Une ligne de configuration qui « manque » est souvent plus difficile à voir qu'une ligne fausse : compare avec un équipement qui fonctionne.
- L'utilisateur SNMPv3 n'apparaît pas dans la configuration : un playbook naïf le repousse à chaque exécution.

## Pour aller plus loin

- Mets le dépôt sous intégration continue (lab 3.23) : Batfish sur les configurations générées, déploiement après fusion.
- Ajoute à NetBox les cœurs, la distribution et le datacenter, et génère leurs configurations.
- Rejoue l'épreuve B en demandant à quelqu'un d'injecter d'autres pannes.

## Solution

[SOLUTION.md](SOLUTION.md), [`configs/solution/`](configs/solution/) et la [plateforme d'automatisation](configs/solution/PAR-SUP1/automatisation/).
