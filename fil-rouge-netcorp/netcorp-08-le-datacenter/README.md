# NetCorp 08 · Le datacenter

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 8 h |
| **Type** | Lab de synthèse, fil rouge (étape 8 sur 10) |
| **Blueprint** | ENCOR v1.2 : 2.2.a (VRF), 2.3.b (VXLAN), 4.1 (Syslog, SNMP) ; ENARSI v1.2 : 1.2 (redistribution) ; hors CCIE EI : data center (DCCOR) |
| **Prérequis** | [NetCorp 07](../netcorp-07-le-rachat/), labs 3.06 à 3.10 (NX-OS, VXLAN BGP EVPN, fabric multi-locataire) |
| **À faire après** | Lab 3.10. L'état final de ce lab sert de point de départ à NetCorp 09. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : La fabric · Le raccordement au campus · Services centralisés et supervision · Migration, recette et documentation
> - **Points du blueprint** : ENCOR v1.2 : 2.2.a (VRF), 2.3.b (VXLAN), 4.1 (Syslog, SNMP) ; ENARSI v1.2 : 1.2 (redistribution) ; hors CCIE EI : data center (DCCOR)
> - **Avant de commencer** : [NetCorp 07](../netcorp-07-le-rachat/), labs 3.06 à 3.10 (NX-OS, VXLAN BGP EVPN, fabric multi-locataire)
> - **Au programme** : un cahier des charges en 4 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [BGP](../../docs/fiches/bgp.md) · [Supervision et gestion](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

Les serveurs de NetCorp sont dispersés : un serveur à Lyon (journaux, fichiers), ISE à Lyon, quelques applications posées sur des PC à Paris. La direction a acheté une petite salle à Paris et quatre Nexus 9000 : ce sera le **datacenter** de l'entreprise.

L'architecte a fixé les grandes lignes :

- une **fabric VXLAN BGP EVPN** à deux spines et deux leaves, avec une seule VRF de production pour l'instant ;
- les serveurs d'applications (VLAN 110) doivent pouvoir changer de leaf **sans changer d'adresse** ;
- la fabric rejoint le campus par **un leaf de bordure**, relié aux deux cœurs de Paris, et le reste de NetCorp ne doit voir le datacenter que sous **un seul préfixe** ;
- le premier service centralisé est la **supervision** : un serveur de journaux et de supervision SNMPv3 pour Paris et le datacenter. Lyon garde une copie des journaux pendant la migration.

Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 08](topology.svg)

<!-- labgen:resources:start -->
**46 nœuds** : 3 × Routeur opérateur (IOL-XE), 2 × Linux Lubuntu 20.04 (bureau), 9 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 13 × PC virtuel (VPCS), 2 × Serveur simulé (IOL-XE), 1 × ASAv 9.22, 1 × Cisco ISE 3.4 (évaluation), 4 × Nexus 9000v NX-OS 10.5, 1 × Ubuntu Server 24.04  
**RAM estimée** : ~68.3 Go · Fichier EVE : [`eve/Lab-NC-08-NetCorp-08.zip`](eve/Lab-NC-08-NetCorp-08.zip)  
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
<!-- labgen:addressing:end -->

### Le datacenter (décidé par l'architecte)

| Élément | Valeur |
|---|---|
| Fabric | AS **65020** (iBGP), spines réflecteurs de route EVPN |
| Underlay | OSPF `UNDERLAY` zone 0, liens en `/31` dans `10.2.248.0/24`, MTU 9216, BFD |
| Loopbacks | `loopback0` (router-id, BGP) `10.2.249.<n>` ; `loopback1` (VTEP) `10.2.249.1<n>` ; `loopback10` (VRF PROD, journaux et NTP) `10.2.127.<n>` ; spines `n` = 1 et 2, leaves 11 et 12 |
| VRF | `PROD`, L3VNI **50020** (VLAN 3020) |
| VLAN et VNI | 100 SUPERVISION `10.2.100.0/24` (VNI 20100) ; 110 APPS `10.2.110.0/24` (VNI 20110) ; 120 BDD `10.2.120.0/24` (VNI 20120) |
| Passerelles | `.254` en *anycast gateway* sur les deux leaves, MAC `0000.2222.3333` |
| Préfixe du datacenter | **`10.2.96.0/19`** |
| Raccordement | PAR-LEAF1 Eth1/7 ↔ PAR-CORE1 e1/2 (`10.2.250.40/30`), Eth1/8 ↔ PAR-CORE2 e1/1 (`10.2.250.44/30`), OSPF zone 0 dans la VRF `PROD` |
| Supervision | PAR-SUP1 `10.2.100.10` ; utilisateur SNMPv3 `supervision`, groupe `SUPERVISION`, SHA et AES 128, mot de passe `Snmp!NC2026` |

## Mise en place

1. Importe `eve/Lab-NC-08-NetCorp-08.zip`. Les Nexus mettent une dizaine de minutes à démarrer ; ISE peut rester éteint (comptes locaux).
2. NetCorp démarre dans l'état final de NetCorp 07. Les quatre Nexus sont en sortie d'usine (nom et compte `admin` seulement) ; les serveurs PAR-APP1, PAR-APP2 et PAR-BDD1 ont déjà leur adresse.
3. PAR-SUP1 : connecte-toi (identifiants de l'image EVE), copie et lance [`configs/initial/PAR-SUP1/preparation-par-sup1.sh`](configs/initial/PAR-SUP1/preparation-par-sup1.sh). Sa seconde interface (Cloud0) ne sert qu'à installer les paquets.
4. Les câbles du datacenter et vers les cœurs sont en place ; côté cœurs, les ports sont encore dans le VLAN PARKING.

## Cahier des charges

### A. La fabric (35 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | Underlay : OSPF `UNDERLAY` point à point entre spines et leaves, MTU 9216, BFD ; les loopbacks 0 et 1 sont joignables partout. | 8 |
| A2 | Overlay : iBGP EVPN des leaves vers les deux spines (réflecteurs), sur `loopback0` ; communautés étendues. | 7 |
| A3 | VLAN 100, 110 et 120 sur les deux leaves, en VNI de niveau 2 (réplication BGP, suppression ARP), passerelle *anycast* `.254` ; PAR-APP1 et PAR-APP2 dans le même VLAN sur deux leaves différents. | 10 |
| A4 | VRF `PROD` avec sa L3VNI ; les trois réseaux et les `loopback10` des leaves sont annoncés en routes de type 5. | 10 |

### B. Le raccordement au campus (30 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | OSPF dans la VRF `PROD` entre PAR-LEAF1 et les deux cœurs, en zone 0, point à point ; ports des cœurs sortis du VLAN PARKING ; aucune autre modification d'OSPF sur les cœurs. | 8 |
| B2 | Le campus ne voit du datacenter que **`10.2.96.0/19`**, en externe, avec l'étiquette **65020**. | 8 |
| B3 | La fabric reçoit la route par défaut et les réseaux de NetCorp (campus, agences, DMZ, Grenoble) ; jamais ses propres préfixes en retour (filtre par préfixes **et** par étiquette). | 8 |
| B4 | Les serveurs d'applications (VLAN 110) sortent sur Internet par la NAT de Paris ; la base de données (VLAN 120), non. | 6 |

### C. Services centralisés et supervision (20 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | PAR-SUP1 reçoit les journaux de **tous** les équipements de Paris, du pare-feu et des leaves, un fichier par équipement, sans polluer ses propres journaux ; chaque message porte le nom de l'équipement ; LYO-SRV1 continue de les recevoir. | 8 |
| C2 | SNMPv3 en `authPriv` sur les routeurs et switchs de Paris : lecture seule, depuis PAR-SUP1 seulement ; *traps* (liens, démarrage, configuration) vers PAR-SUP1. | 8 |
| C3 | Les Nexus suivent le standard NetCorp : bannière, fuseau horaire ; les leaves prennent l'heure sur PAR-RTR1. | 4 |

### D. Migration, recette et documentation (15 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Conception et plan d'intervention rédigés **avant** d'intervenir (sections 1 et 2 de [`LIVRABLE.md`](LIVRABLE.md)) : aucune coupure du campus pendant le raccordement. | 5 |
| D2 | Recette exécutée et procès-verbal rempli (section 3). | 6 |
| D3 | Inventaire de la supervision (section 4) avec ce qui n'est **pas** couvert ; sauvegarde et nouvelle version dans ton dépôt Git. | 4 |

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
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `show ip ospf neighbors` et `show bfd neighbors` sur PAR-LEAF1 | Deux spines, `FULL`, BFD `Up` |
| R2 | `show bgp l2vpn evpn summary` sur PAR-SPINE1 ; `show nve peers` sur PAR-LEAF1 | Deux leaves établis ; pair `10.2.249.112` `Up` |
| R3 | `ping 10.2.110.12` et `ping 10.2.120.21` depuis PAR-APP1 ; `show l2route evpn mac-ip all` sur PAR-LEAF2 | OK ; adresse de PAR-APP1 apprise par BGP |
| R4 | `show ip route vrf PROD` sur PAR-LEAF2 | Défaut et réseaux de NetCorp via `10.2.249.111` ; aucun `10.2.96.0/19` |
| R5 | `show ip route 10.2.96.0 255.255.224.0` et `show ip route \| include 10.2.1[012]` sur PAR-DIST1 | `O E2`, étiquette 65020 ; aucun `/24` du datacenter |
| R6 | `ping 10.2.110.11` depuis PC-PAR1, PC-ADM1 (Lyon) et PC-BDX (agence) | OK |
| R7 | `ping 198.51.100.1` depuis PAR-APP1, puis depuis PAR-BDD1 | OK ; échec |
| R8 | `send log 6 "Recette NC08"` sur PAR-CORE1 ; `ls /var/log/reseau/` et `tail` du fichier sur PAR-SUP1 | Un fichier par équipement ; message reçu avec le nom de PAR-CORE1 |
| R9 | `snmpwalk -v3 -l authPriv …` vers `10.2.255.2` depuis PAR-SUP1 ; même commande en `authNoPriv` | `sysName` ; refus |
| R10 | `show ntp peer-status` sur PAR-LEAF2 | `10.2.255.1` synchronisé (`*`) |
| R11 | Coupure de PAR-CORE1 e1/2, puis d'un lien de PAR-LEAF1 vers un spine | Trafic par PAR-CORE2 ; bascule underlay en moins d'une seconde |
| R12 | Recette de NetCorp 07 | Non-régression |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip ospf neighbors` et `show bfd neighbors` sur PAR-LEAF1 → Deux spines, `FULL`, BFD `Up`
> - [ ] `show bgp l2vpn evpn summary` sur PAR-SPINE1 ; `show nve peers` sur PAR-LEAF1 → Deux leaves établis ; pair `10.2.249.112` `Up`
> - [ ] `ping 10.2.110.12` et `ping 10.2.120.21` depuis PAR-APP1 ; `show l2route evpn mac-ip all` sur PAR-LEAF2 → OK ; adresse de PAR-APP1 apprise par BGP
> - [ ] `show ip route vrf PROD` sur PAR-LEAF2 → Défaut et réseaux de NetCorp via `10.2.249.111` ; aucun `10.2.96.0/19`
> - [ ] include 10.2.1[012]` sur PAR-DIST1 → `O E2`, étiquette 65020 ; aucun `/24` du datacenter
> - [ ] `ping 10.2.110.11` depuis PC-PAR1, PC-ADM1 (Lyon) et PC-BDX (agence) → OK
> - [ ] `ping 198.51.100.1` depuis PAR-APP1, puis depuis PAR-BDD1 → OK ; échec
> - [ ] `send log 6 "Recette NC08"` sur PAR-CORE1 ; `ls /var/log/reseau/` et `tail` du fichier sur PAR-SUP1 → Un fichier par équipement ; message reçu avec le nom de PAR-CORE1
> - [ ] `snmpwalk -v3 -l authPriv …` vers `10.2.255.2` depuis PAR-SUP1 ; même commande en `authNoPriv` → `sysName` ; refus
> - [ ] `show ntp peer-status` sur PAR-LEAF2 → `10.2.255.1` synchronisé (`*`)
> - [ ] Coupure de PAR-CORE1 e1/2, puis d'un lien de PAR-LEAF1 vers un spine → Trafic par PAR-CORE2 ; bascule underlay en moins d'une seconde
> - [ ] Recette de NetCorp 07 → Non-régression
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (La fabric · Le raccordement au campus · Services centralisés et supervision · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Deux processus OSPF sur le leaf de bordure : `UNDERLAY` dans la VRF par défaut, et un second dans la VRF `PROD`, qui ne doivent jamais se rencontrer.
- La MTU de 9216 de l'underlay n'a rien à faire sur les liens vers les cœurs IOL : une MTU différente bloque OSPF en `EXSTART`.
- Sur NX-OS, `vrf member` efface l'adresse IP de l'interface : il vient **avant** `ip address`.
- Les cœurs ont `passive-interface default`, et leur instruction `network` couvre déjà `10.2.250.40/30` et `.44/30` : qu'est-ce qui manque pour le voisinage ?
- NX-OS n'envoie rien hors de la VRF par défaut sans `use-vrf`. Et l'utilisateur SNMPv3 d'IOS n'apparaît pas dans `show running-config`.

## Pour aller plus loin

- Fais de PAR-LEAF2 un second leaf de bordure : la redistribution se fait en deux points, et les étiquettes deviennent indispensables. Montre-le.
- Ajoute une VRF `DEV` dans la fabric, isolée de `PROD`, qui ne rejoint le campus que par PAR-FW1.
- Ajoute un réseau de gestion hors bande (`mgmt0`) pour superviser aussi les spines.

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 09.
