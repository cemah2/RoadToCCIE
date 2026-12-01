# NetCorp 07 · Le rachat

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 8 h |
| **Type** | Lab de synthèse, fil rouge (étape 7 sur 10) |
| **Blueprint** | ENARSI v1.2 : 1.1, 1.2, 1.4 (redistribution, filtrage, EIGRP) ; ENCOR v1.2 : 3.3.b (NAT) ; CCIE EI : 1.2 |
| **Prérequis** | [NetCorp 06](../netcorp-06-la-securisation/), labs 2.10 (redistribution) et 2.18 (NAT avancée) |
| **À faire après** | Lab 2.10. L'état final de ce lab sert de point de départ à NetCorp 08. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Audit et mise au standard · Routage · Traduction d'adresses · Migration, recette et documentation
> - **Points du blueprint** : ENARSI v1.2 : 1.1, 1.2, 1.4 (redistribution, filtrage, EIGRP) ; ENCOR v1.2 : 3.3.b (NAT) ; CCIE EI : 1.2
> - **Avant de commencer** : [NetCorp 06](../netcorp-06-la-securisation/), labs 2.10 (redistribution) et 2.18 (NAT avancée)
> - **Au programme** : un cahier des charges en 4 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [NAT / PAT](../../docs/fiches/nat.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

NetCorp rachète une société de logistique de **Grenoble**. Son réseau, installé il y a des années par un prestataire, tourne sous **EIGRP AS 200** et sort sur Internet par son propre opérateur. Une liaison louée **Lyon–Grenoble** vient d'être livrée entre LYO-RTR1 (port e1/0) et le routeur de bordure de Grenoble (port e0/0).

Le problème : Grenoble utilise **`10.1.0.0/16`**, exactement comme Lyon. Mêmes réseaux d'utilisateurs, mêmes liens, mêmes loopbacks. La renumérotation de Grenoble est prévue l'an prochain ; en attendant, la direction veut :

- que Lyon et Paris joignent l'intranet de Grenoble (`10.1.20.10`) et son ERP (`192.168.100.1`) ;
- que les utilisateurs de Grenoble joignent les serveurs de Lyon, de Paris et la DMZ ;
- que **rien ne change** pour Lyon : aucun risque qu'un réseau de Grenoble remplace un réseau lyonnais dans les tables de routage ;
- que Grenoble garde son accès Internet, et que NetCorp ne passe jamais par lui (ni l'inverse) ;
- que les routeurs de Grenoble passent au standard NetCorp.

Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 07](topology.svg)

<!-- labgen:resources:start -->
**38 nœuds** : 3 × Routeur opérateur (IOL-XE), 2 × Linux Lubuntu 20.04 (bureau), 9 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 10 × PC virtuel (VPCS), 2 × Serveur simulé (IOL-XE), 1 × ASAv 9.22, 1 × Cisco ISE 3.4 (évaluation)  
**RAM estimée** : ~35.1 Go · Fichier EVE : [`eve/Lab-NC-07-NetCorp-07.zip`](eve/Lab-NC-07-NetCorp-07.zip)  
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
| **PAR-CORE1** | Loopback0 | `10.2.255.2/32` | `2001:db8:2:ffff::2/128` | Loopback (zone 0) |
| **PAR-CORE2** | Ethernet0/0 | `10.2.250.6/30` | `2001:db8:2:f002::2/64` | PAR-RTR1 e0/2 |
| **PAR-CORE2** | Ethernet0/1 | `10.2.250.10/30` | `2001:db8:2:f003::2/64` | PAR-CORE1 e0/1 |
| **PAR-CORE2** | Ethernet0/2 | `10.2.250.21/30` | `2001:db8:2:f006::1/64` | PAR-DIST1 e0/1 |
| **PAR-CORE2** | Ethernet0/3 | `10.2.250.25/30` | `2001:db8:2:f007::1/64` | PAR-DIST2 e0/1 |
| **PAR-CORE2** | Ethernet1/0 | `10.2.250.34/30` | `2001:db8:2:f009::2/64` | PAR-RTR2 e0/2 |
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
<!-- labgen:addressing:end -->

### Le réseau de Grenoble (relevé par le prestataire)

| Élément | Valeur |
|---|---|
| Routeurs | `grenoble-gw`, `grenoble-r2`, `grenoble-r3`, à renommer GRE-RTR1, GRE-RTR2 et GRE-RTR3 |
| Routage | EIGRP AS 200, `network 10.0.0.0` partout |
| Bureaux | `10.1.10.0/24` (passerelle `.254` sur GRE-RTR2) |
| Intranet | `10.1.20.10` (GRE-SRV), passerelle `.254` sur GRE-RTR3 |
| ERP | `192.168.100.1` (Loopback100 de GRE-RTR3) |
| Internet | Par GRE-RTR2 et l'opérateur local (GRE-ISP), en PAT |
| Accès | Telnet, compte `grenoble` / `Grenoble2019`, *enable* `grenoble` |

### Plan de traduction retenu

| Vu depuis | Réseau réel | Adresse présentée |
|---|---|---|
| NetCorp | Grenoble `10.1.0.0/16` | **`10.21.0.0/16`** (même octets de fin : `10.1.20.10` devient `10.21.20.10`) |
| Grenoble | Lyon `10.1.0.0/16` | **`10.31.0.0/16`** (LYO-SRV1 devient `10.31.30.10`, ISE `10.31.30.20`) |
| Les deux | Paris `10.2.0.0/16`, DMZ `192.0.2.0/26`, ERP `192.168.100.0/24` | Sans traduction |

| Interconnexion | Valeur |
|---|---|
| Liaison louée | `10.0.21.0/30` : LYO-RTR1 `.1`, GRE-RTR1 `.2` |
| EIGRP | AS 200, authentification MD5, trousseau `EIGRP-200`, clé `Eigrp!Gre2026` |

## Mise en place

1. Importe `eve/Lab-NC-07-NetCorp-07.zip` (38 nœuds). Pour économiser 16 Go, tu peux laisser ISE éteint jusqu'à la partie A3 : les comptes locaux prennent le relais.
2. NetCorp démarre dans l'état final de NetCorp 06 ; Grenoble dans l'état livré par son prestataire. GRE-ISP représente l'opérateur de Grenoble : ne le modifie pas.
3. LYO-RTR1 e1/0 et GRE-RTR1 e0/0 sont câblés mais pas configurés.

## Cahier des charges

### A. Audit et mise au standard (20 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | Audit du réseau de Grenoble consigné dans le livrable (section 1) : préfixes, conflits avec NetCorp, écarts de sécurité. | 5 |
| A2 | Les trois routeurs de Grenoble suivent le standard NetCorp : nom, compte `admin` local, SSH seulement, `MGMT-ACCESS` écrite avec les adresses **telles que les voit Grenoble**, bannière, durcissement de NetCorp 06, NTP sur PAR-RTR1, journaux vers LYO-SRV1, ports inutilisés éteints. | 10 |
| A3 | Les trois routeurs sont administrés par ISE (TACACS+), comme le reste de NetCorp. | 5 |

### B. Routage (35 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | EIGRP AS 200 entre LYO-RTR1 et GRE-RTR1 ; authentification MD5 sur tous les liens EIGRP 200 ; instructions `network` précises (plus de `network 10.0.0.0`) ; identifiants de routeur EIGRP **uniques**. | 7 |
| B2 | Redistribution mutuelle sur LYO-RTR1 : vers OSPF, seulement `10.21.0.0/16` et l'ERP (métrique 30, étiquette 200) ; vers EIGRP 200, seulement Paris et la DMZ (étiquette 110) ; ni Lyon, ni les agences, ni ce qui vient de l'autre protocole. | 12 |
| B3 | LYO-RTR1 n'accepte de Grenoble que `10.21.0.0/16` et `192.168.100.0/24`, et GRE-RTR1 ne lui annonce rien d'autre : aucun réseau `10.1.0.0/16` de Grenoble, aucune route par défaut. | 8 |
| B4 | Grenoble ne voit de Paris qu'un résumé `10.2.0.0/16`, plus la DMZ ; Grenoble garde sa route par défaut vers son opérateur. | 8 |

### C. Traduction d'adresses (25 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | NetCorp voit Grenoble en `10.21.0.0/16`. | 10 |
| C2 | Grenoble voit Lyon en `10.31.0.0/16` ; Paris, la DMZ et l'ERP restent en adresses réelles. | 10 |
| C3 | Toute la traduction se fait sur **un seul** équipement, GRE-RTR1 ; l'accès Internet de Grenoble est inchangé. | 5 |

### D. Migration, recette et documentation (20 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Plan d'intervention rédigé **avant** d'intervenir (section 2 de [`LIVRABLE.md`](LIVRABLE.md)) : à aucun moment un préfixe de Grenoble ne doit pouvoir entrer dans le routage de NetCorp. | 8 |
| D2 | Recette exécutée et procès-verbal rempli (section 3). | 8 |
| D3 | Sauvegarde, export, nouvelle version dans ton dépôt Git ; table de correspondance des adresses publiée ; esquisse du plan de renumérotation de Grenoble. | 4 |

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
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **EIGRP** ([fiche](../../docs/fiches/eigrp.md))
>   - Les **valeurs K** doivent être identiques entre voisins ; et le numéro d'AS (ou le `autonomous-system` du mode nommé) aussi : sinon aucun voisin, sans message clair.
>   - Le résumé automatique (`auto-summary`) est désactivé par défaut sur les IOS récents mais pas sur tous : vérifie `show ip protocols` avant de chercher ailleurs une route manquante.
>   - `variance` ne répartit que sur des chemins qui satisfont la **condition de faisabilité** (RD < FD) : un chemin non faisable n'apparaît jamais, quelle que soit la variance.
>   - Un routeur `eigrp stub` n'annonce que ses routes connectées et résumées : si un stub est au milieu d'un chemin (transit), les routes derrière lui disparaissent ; d'où le `leak-map`.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `show ip eigrp neighbors` et `show ip eigrp interfaces detail Ethernet1/0` sur LYO-RTR1 | GRE-RTR1 voisin ; authentification MD5 |
| R2 | `show ip route eigrp` sur LYO-RTR1 | `10.21.0.0/16` et `192.168.100.0/24` seulement |
| R3 | `show ip route 10.21.0.0 255.255.0.0` sur PAR-DIST1 | `O E2`, métrique 30, étiquette 200 |
| R4 | `show ip route` sur GRE-RTR3 | `10.2.0.0/16`, `192.0.2.0/26` et `10.31.0.0/16` via GRE-RTR1 ; défaut via GRE-RTR2 ; aucun réseau d'agence |
| R5 | `ping 10.21.20.10` depuis PC-ADM1 ; `show ip nat translations` sur GRE-RTR1 | OK ; traduction `10.21.20.10` ↔ `10.1.20.10` et `10.1.10.x` ↔ `10.31.10.x` |
| R6 | `ping 10.31.30.10` depuis PC-GRE ; capture sur LYO-SRV1 | OK ; LYO-SRV1 voit la source `10.21.10.10` |
| R7 | `ping 192.168.100.1` et `ping 10.21.10.10` depuis PC-PAR1 | OK |
| R8 | `ping 100.81.1.1` depuis PC-GRE ; `ping 198.51.100.1` depuis PC-GRE | OK ; échec (Grenoble ne sort pas par NetCorp) |
| R9 | `show ip route 0.0.0.0` et `show ip route 10.1.10.0` sur LYO-RTR1 ; `ping 10.1.10.254` depuis PC-USR1 | Défaut BGP d'ISP1 ; route OSPF de Lyon ; OK |
| R10 | SSH `net.admin` vers GRE-RTR2 (`10.21.255.2`) depuis LYO-SRV1 ; *Live Logs* TACACS d'ISE | Accepté ; requête vue de `10.21.255.2` |
| R11 | Coupure de la liaison louée | Les routes de Grenoble quittent OSPF, aucune boucle ; Grenoble garde Internet |
| R12 | Recette de NetCorp 06 | Non-régression |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip eigrp neighbors` et `show ip eigrp interfaces detail Ethernet1/0` sur LYO-RTR1 → GRE-RTR1 voisin ; authentification MD5
> - [ ] `show ip route eigrp` sur LYO-RTR1 → `10.21.0.0/16` et `192.168.100.0/24` seulement
> - [ ] `show ip route 10.21.0.0 255.255.0.0` sur PAR-DIST1 → `O E2`, métrique 30, étiquette 200
> - [ ] `show ip route` sur GRE-RTR3 → `10.2.0.0/16`, `192.0.2.0/26` et `10.31.0.0/16` via GRE-RTR1 ; défaut via GRE-RTR2 ; aucun réseau d'agence
> - [ ] `ping 10.21.20.10` depuis PC-ADM1 ; `show ip nat translations` sur GRE-RTR1 → OK ; traduction `10.21.20.10` ↔ `10.1.20.10` et `10.1.10.x` ↔ `10.31.10.x`
> - [ ] `ping 10.31.30.10` depuis PC-GRE ; capture sur LYO-SRV1 → OK ; LYO-SRV1 voit la source `10.21.10.10`
> - [ ] `ping 192.168.100.1` et `ping 10.21.10.10` depuis PC-PAR1 → OK
> - [ ] `ping 100.81.1.1` depuis PC-GRE ; `ping 198.51.100.1` depuis PC-GRE → OK ; échec (Grenoble ne sort pas par NetCorp)
> - [ ] `show ip route 0.0.0.0` et `show ip route 10.1.10.0` sur LYO-RTR1 ; `ping 10.1.10.254` depuis PC-USR1 → Défaut BGP d'ISP1 ; route OSPF de Lyon ; OK
> - [ ] SSH `net.admin` vers GRE-RTR2 (`10.21.255.2`) depuis LYO-SRV1 ; *Live Logs* TACACS d'ISE → Accepté ; requête vue de `10.21.255.2`
> - [ ] Coupure de la liaison louée → Les routes de Grenoble quittent OSPF, aucune boucle ; Grenoble garde Internet
> - [ ] Recette de NetCorp 06 → Non-régression
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Audit et mise au standard · Routage · Traduction d'adresses · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Configure et vérifie **toute** la protection (filtres, `distribute-list`, *route-maps*) avant d'activer la liaison. Une seule annonce de `10.1.10.0/24` par Grenoble, et LYO-RTR1 la préférerait (distance 90) à la route OSPF de Lyon (110).
- `network 10.0.0.0` sur GRE-RTR1 inclurait la nouvelle liaison dès son adressage : commence par réécrire EIGRP à Grenoble.
- Deux routeurs EIGRP avec le même identifiant ignorent les routes externes l'un de l'autre. Quel identifiant LYO-RTR1 et GRE-RTR1 prendraient-ils par défaut ?
- Pour la NAT, raisonne paquet par paquet : sur GRE-RTR1, dans le sens intérieur vers extérieur, le routage a lieu **avant** la traduction ; dans l'autre sens, **après**.

## Pour aller plus loin

- Ajoute une seconde liaison Grenoble–Paris (vers PAR-RTR2) : la redistribution se fait alors en deux points ; montre la boucle sans étiquettes, puis corrige-la.
- Rédige le plan de renumérotation de Grenoble en `10.21.0.0/16` réel, et la suppression de la NAT.
- Migre l'EIGRP de Grenoble en mode nommé avec une authentification HMAC-SHA-256.

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 08.
