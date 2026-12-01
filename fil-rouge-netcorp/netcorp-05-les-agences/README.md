# NetCorp 05 · Les agences

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 8 h |
| **Type** | Lab de synthèse, fil rouge (étape 5 sur 10) |
| **Blueprint** | ENARSI v1.2 : 2.3, 1.2 ; ENCOR v1.2 : 2.2.b ; CCIE EI : 3.3 ; hors blueprint : pare-feu ASA |
| **Prérequis** | [NetCorp 04](../netcorp-04-deux-operateurs/), labs 2.10, 2.21, 3.01 et 3.02 |
| **À faire après** | Lab 3.03. L'état final de ce lab sert de point de départ à NetCorp 06. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Les agences · Le DMVPN · Le pare-feu et la DMZ · Migration, recette et documentation
> - **Points du blueprint** : ENARSI v1.2 : 2.3, 1.2 ; ENCOR v1.2 : 2.2.b ; CCIE EI : 3.3 ; hors blueprint : pare-feu ASA
> - **Avant de commencer** : [NetCorp 04](../netcorp-04-deux-operateurs/), labs 2.10, 2.21, 3.01 et 3.02
> - **Au programme** : un cahier des charges en 4 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [Pare-feu (ASA, FortiGate)](../../docs/fiches/parefeu.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

NetCorp ouvre trois **agences commerciales** : Bordeaux, Nantes et Lille. Chacune a un petit routeur et un accès Internet professionnel : chez ISP1 pour Bordeaux et Nantes, chez ISP2 pour Lille. Pas de liaison louée : les agences rejoignent le réseau de l'entreprise **par Internet**, en **DMVPN** protégé par IPsec, sur les deux routeurs de bordure de Paris.

Le procès-verbal de NetCorp 04 avait aussi relevé que la DMZ n'était protégée par rien : un port routé du cœur, ouvert à tout Internet. NetCorp a acheté un pare-feu **ASAv**, **PAR-FW1**, à placer entre le cœur de Paris et la DMZ, et a remplacé le poste de test de la DMZ par le vrai serveur web, **PAR-WEB**.

La direction veut :

- que les agences joignent tous les sites et se joignent **directement** entre elles, sans que leur trafic remonte par Paris ;
- qu'une agence garde l'accès au siège si l'un des deux routeurs de bordure de Paris, ou l'un des deux opérateurs, tombe ;
- que la DMZ soit protégée selon la matrice de flux ci-dessous, et coupée **le moins longtemps possible**.

Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 05](topology.svg)

Le nuage DMVPN et ses liens en pointillés verts sont **logiques** : ils n'existent pas dans EVE, les tunnels passent par les liens opérateurs.

<!-- labgen:resources:start -->
**29 nœuds** : 2 × Routeur opérateur (IOL-XE), 1 × Linux Lubuntu 20.04 (bureau), 6 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 8 × PC virtuel (VPCS), 1 × Serveur simulé (IOL-XE), 1 × ASAv 9.22  
**RAM estimée** : ~14.7 Go · Fichier EVE : [`eve/Lab-NC-05-NetCorp-05.zip`](eve/Lab-NC-05-NetCorp-05.zip)  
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
| **LYO-RTR1** | Loopback0 | `10.1.255.1/32` | `2001:db8:1:ffff::1/128` | Loopback (zone 1), DHCP et NTP de Lyon |
| **LYO-CORE1** | Ethernet0/0 | `10.1.0.2/30` | `2001:db8:1:f1::2/64` | LYO-RTR1 e0/0 |
| **LYO-CORE1** | Ethernet0/1 | - | - | LYO-SW2 e0/1 |
| **LYO-CORE1** | Ethernet0/2 | - | - | LYO-SW2 e0/2 |
| **LYO-CORE1** | Ethernet0/3 | - | - | LYO-CORE2 e0/3 |
| **LYO-CORE1** | Ethernet1/0 | - | - | LYO-SRV1 e0 |
| **LYO-CORE1** | Ethernet1/1 | - | - | LYO-SW3 e0/1 |
| **LYO-CORE1** | Ethernet1/2 | - | - | LYO-SW3 e0/2 |
| **LYO-CORE1** | Ethernet1/3 | - | - | LYO-CORE2 e1/3 |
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
| **LIL-RTR1** | Loopback0 | `10.12.255.1/32` | - | Loopback0 : EIGRP, services |
| **LIL-RTR1** | Tunnel100 | `10.0.100.12/24` | - | DMVPN (réseau) |
| **PC-LIL** | eth0 | - | - | LIL-RTR1 e0/1 |
<!-- labgen:addressing:end -->

### Nouveaux éléments

| Agence | Routeur | Accès Internet | LAN (VLAN 20 USERS) | Loopback0 | Tunnel100 |
|---|---|---|---|---|---|
| Bordeaux | BDX-RTR1 | ISP1, `203.0.113.10/30` (passerelle `.9`) | `10.11.20.0/24` | `10.11.255.1` | `10.0.100.11` |
| Lille | LIL-RTR1 | ISP2, `100.64.12.2/30` (passerelle `.1`) | `10.12.20.0/24` | `10.12.255.1` | `10.0.100.12` |
| Nantes | NTE-RTR1 | ISP1, `203.0.113.14/30` (passerelle `.13`) | `10.13.20.0/24` | `10.13.255.1` | `10.0.100.13` |

Les agences suivent la convention NetCorp (`10.<site>.<vlan>.0/24`) : les sites 11 à 13 tiennent dans `10.8.0.0/13`, réservé aux agences.

| DMVPN | Valeur |
|---|---|
| Tunnel | `Tunnel100`, `10.0.100.0/24` ; hubs PAR-RTR1 `.1` (NBMA `203.0.113.6`) et PAR-RTR2 `.2` (NBMA `100.64.2.2`) |
| NHRP | `network-id 100`, authentification `Nc!Dmv26`, durée de validité 300 s |
| IPsec | IKEv2, clé prépartagée générique `Dmvpn!NetCorp2026`, ESP AES-256 et SHA-256, mode transport |
| Tunnel | `ip mtu 1400`, `ip tcp adjust-mss 1360`, `bandwidth 10000` |
| Routage | EIGRP AS 100 dans le tunnel (hello 5 s, hold 15 s) |

| Pare-feu PAR-FW1 | Valeur |
|---|---|
| `Gi0/0`, `outside`, niveau 0 | `10.2.250.38/30`, vers PAR-CORE1 e1/1 (`10.2.250.37`) |
| `Gi0/1`, `dmz`, niveau 50 | `192.0.2.1/26` (l'ancienne passerelle de la DMZ) |
| OSPF | Zone 0, *router-id* `10.2.255.7` |

### Matrice de flux de la DMZ

| Source | Destination | Service | Décision |
|---|---|---|---|
| Toute source (Internet, sites, agences) | PAR-WEB | HTTP, HTTPS, *ping* | Autorisé |
| Réseaux d'administration (ceux de `MGMT-ACCESS`) | PAR-WEB | SSH | Autorisé |
| PAR-WEB | PAR-RTR1 (`10.2.255.1`) | NTP | Autorisé |
| PAR-WEB | LYO-SRV1 (`10.1.30.10`) | Syslog | Autorisé |
| PAR-WEB | DNS d'ISP1 (`198.51.100.53`) | DNS | Autorisé |
| PAR-WEB | Internet, hors réseaux internes | HTTP, HTTPS | Autorisé |
| Tout le reste | | | Refusé et journalisé |

**Identifiants** (inchangés) : `admin` / `NetCorp!2026`.

## Mise en place

1. Importe `eve/Lab-NC-05-NetCorp-05.zip` et démarre tous les nœuds (29 nœuds : budget « L »).
2. Les équipements de NetCorp 04 démarrent avec leur configuration finale. Les trois routeurs d'agence sont livrés avec le socle de l'intégrateur, PAR-FW1 vierge, PAR-WEB avec sa seule adresse. ISP1 et ISP2 ont raccordé les agences : ne les modifie pas, sauf pour simuler une panne.
3. **La fenêtre de maintenance commence** : le technicien vient de recâbler la DMZ derrière PAR-FW1. Tant que le pare-feu n'est pas en service, la DMZ est coupée.
4. Clés SSH et LYO-SRV1 : comme dans les étapes précédentes. Sur l'ASA : `crypto key generate rsa modulus 2048`.

## Cahier des charges

### A. Les agences (15 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | Les trois routeurs d'agence suivent le standard NetCorp : `MGMT-ACCESS` sur les VTY, NTP sur PAR-RTR1 et journaux vers LYO-SRV1, avec la Loopback0 pour source ; ports inutilisés éteints. | 5 |
| A2 | Chaque agence distribue ses adresses en DHCP (passerelle `.254`, DNS d'ISP1, domaine `netcorp.lab`, `.200` à `.254` exclues) et sort **localement** vers Internet, en PAT sur son adresse publique. | 5 |
| A3 | Depuis Internet, un routeur d'agence n'accepte que IKE, ESP, les retours de sessions TCP, les réponses DNS d'ISP1 et les messages ICMP utiles (*echo-reply*, *unreachable*, *time-exceeded*) ; le reste est refusé et journalisé. | 5 |

### B. Le DMVPN (35 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | DMVPN conforme aux paramètres : PAR-RTR1 et PAR-RTR2 sont hubs, chaque agence s'enregistre auprès des **deux**. | 8 |
| B2 | Les tunnels sont protégés par IPsec (IKEv2) selon les paramètres. | 6 |
| B3 | EIGRP AS 100 dans le tunnel : les agences sont *stub* et n'annoncent que leurs réseaux ; les hubs ne leur envoient que `10.0.0.0/8`. Les agences préfèrent PAR-RTR1, PAR-RTR2 n'est qu'un secours. | 7 |
| B4 | Lyon et Paris joignent les agences : les hubs injectent dans OSPF les **seuls** réseaux d'agence, résumés en `10.8.0.0/13`, avec une métrique de 20 (PAR-RTR1) et 30 (PAR-RTR2) et l'étiquette 100. | 7 |
| B5 | Le trafic entre agences passe directement d'une agence à l'autre (phase 3), y compris entre deux opérateurs. | 7 |

### C. Le pare-feu et la DMZ (30 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | PAR-FW1 en service : interfaces conformes, voisin OSPF de PAR-CORE1 en zone 0, la DMZ annoncée par le pare-feu et plus par le cœur. | 8 |
| C2 | Flux **vers** la DMZ conformes à la matrice. | 6 |
| C3 | Flux **depuis** la DMZ conformes à la matrice. | 6 |
| C4 | Administration de PAR-FW1 : SSH depuis les réseaux d'administration seulement, comptes locaux, journaux vers LYO-SRV1, NTP sur PAR-RTR1, inspection d'ICMP. | 5 |
| C5 | PAR-WEB : SSH avec compte local, NTP et journaux conformes. La DMZ reste joignable depuis ISP1 et ISP2 (non-régression de NetCorp 04). | 5 |

### D. Migration, recette et documentation (20 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Plan d'intervention rédigé **avant** d'intervenir (section 1 de [`LIVRABLE.md`](LIVRABLE.md)) : il réduit la coupure de la DMZ et ne fait courir aucun risque à Lyon et Paris quand on touche aux routeurs de bordure. | 8 |
| D2 | Recette exécutée et procès-verbal rempli (section 2). | 8 |
| D3 | Sauvegarde, export des configurations et nouvelle version dans ton dépôt Git ; plan d'adressage de NetCorp mis à jour. | 4 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
> - **Pare-feu (ASA, FortiGate)** ([fiche](../../docs/fiches/parefeu.md))
>   - Sur l'ASA, le trafic d'un niveau de sécurité élevé vers un niveau bas passe sans ACL, l'inverse est bloqué ; dès qu'une ACL est appliquée en entrée d'une interface, elle **remplace** la règle de niveau (et le `deny any` implicite).
>   - `same-security-traffic permit inter-interface` est nécessaire entre deux interfaces de même niveau ; `intra-interface` pour le *hairpin* (VPN vers VPN).
>   - Le NAT ASA 8.3+ se dépanne dans l'ordre des sections (manuel, objet auto, manuel après) : `packet-tracer input inside tcp 10.1.1.10 1234 8.8.8.8 80` répond en une commande ; apprends-le par cœur.
>   - ICMP n'est pas inspecté par défaut sur l'ASA : les pings sortent mais les réponses sont bloquées sans `inspect icmp` dans la politique globale.
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `show dmvpn` sur PAR-RTR1 et PAR-RTR2, puis sur une agence | 3 agences `UP` sur chaque hub ; 2 NHS `UP` sur chaque agence |
| R2 | `show crypto ikev2 sa` sur BDX-RTR1 | Deux SA `READY` (les deux hubs) |
| R3 | `show ip route eigrp` sur BDX-RTR1 | `10.0.0.0/8` seulement, via `10.0.100.1` |
| R4 | `show ip route 10.8.0.0 255.248.0.0` sur LYO-RTR1 et PAR-DIST1 | `O E2`, métrique 20, vers PAR-RTR1 |
| R5 | Deux `trace 10.12.20.<x>` successifs depuis PC-BDX ; `show dmvpn detail` sur BDX-RTR1 | Le premier passe par un hub, le second va directement à LIL-RTR1 ; entrée de raccourci vers LIL |
| R6 | `ping 198.51.100.1` depuis PC-NTE ; `show ip nat translations` sur NTE-RTR1 | OK, traduit en `203.0.113.14` |
| R7 | `telnet 192.0.2.10 80 /source-interface Loopback1` sur ISP1 et ISP2 | `Open` |
| R8 | SSH vers PAR-WEB depuis LYO-SRV1, puis depuis PC-USR1 | Accepté ; refusé (journal sur PAR-FW1) |
| R9 | Depuis PAR-WEB : `ping 10.1.30.10`, `show ntp associations` | Échec du *ping* (refus journalisé) ; synchronisé sur `10.2.255.1` |
| R10 | `show ospf neighbor` sur PAR-FW1 ; `show route ospf` | PAR-CORE1 `FULL` ; route par défaut et réseaux internes appris |
| R11 | *Ping* continu PC-BDX → PC-PAR1, puis coupure du lien PAR-RTR1–ISP1 **côté ISP1** | Bascule par PAR-RTR2 en moins de 20 s environ ; Lyon joint toujours les agences (métrique 30) |
| R12 | Recette de NetCorp 04 (R1 à R12) | Non-régression |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show dmvpn` sur PAR-RTR1 et PAR-RTR2, puis sur une agence → 3 agences `UP` sur chaque hub ; 2 NHS `UP` sur chaque agence
> - [ ] `show crypto ikev2 sa` sur BDX-RTR1 → Deux SA `READY` (les deux hubs)
> - [ ] `show ip route eigrp` sur BDX-RTR1 → `10.0.0.0/8` seulement, via `10.0.100.1`
> - [ ] `show ip route 10.8.0.0 255.248.0.0` sur LYO-RTR1 et PAR-DIST1 → `O E2`, métrique 20, vers PAR-RTR1
> - [ ] Deux `trace 10.12.20.<x>` successifs depuis PC-BDX ; `show dmvpn detail` sur BDX-RTR1 → Le premier passe par un hub, le second va directement à LIL-RTR1 ; entrée de raccourci vers LIL
> - [ ] `ping 198.51.100.1` depuis PC-NTE ; `show ip nat translations` sur NTE-RTR1 → OK, traduit en `203.0.113.14`
> - [ ] `telnet 192.0.2.10 80 /source-interface Loopback1` sur ISP1 et ISP2 → `Open`
> - [ ] SSH vers PAR-WEB depuis LYO-SRV1, puis depuis PC-USR1 → Accepté ; refusé (journal sur PAR-FW1)
> - [ ] Depuis PAR-WEB : `ping 10.1.30.10`, `show ntp associations` → Échec du *ping* (refus journalisé) ; synchronisé sur `10.2.255.1`
> - [ ] `show ospf neighbor` sur PAR-FW1 ; `show route ospf` → PAR-CORE1 `FULL` ; route par défaut et réseaux internes appris
> - [ ] *Ping* continu PC-BDX → PC-PAR1, puis coupure du lien PAR-RTR1–ISP1 côté ISP1 → Bascule par PAR-RTR2 en moins de 20 s environ ; Lyon joint toujours les agences (métrique 30)
> - [ ] Recette de NetCorp 04 (R1 à R12) → Non-régression
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Les agences · Le DMVPN · Le pare-feu et la DMZ · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Commence par ce qui ne touche pas la production : les agences, leur DMVPN de test vers un seul hub, et la configuration de PAR-FW1 préparée hors ligne.
- Sur les routeurs de bordure, une ligne `redistribute` sans *route-map* injecterait dans OSPF tout ce que voit EIGRP, y compris le résumé `10.0.0.0/8` du hub lui-même : prépare la *route-map* **avant**.
- PAR-FW1 n'accepte qu'un type de réseau OSPF sur Ethernet : demande-toi lequel, et ce qu'il faut garder sur l'interface de PAR-CORE1.
- Sur l'ASA, prouve chaque flux de la matrice avec `packet-tracer` avant de faire tester.
- Applique l'ACL `WAN-ENTRANT` sur une agence quand le DMVPN fonctionne, puis surveille ses compteurs.

## Pour aller plus loin

- Ajoute un second ASAv en failover avec état (lab 3.02) : la DMZ n'a plus de point unique de défaillance.
- Transporte IPv6 dans le DMVPN (`ipv6 nhrp`) et donne une adresse IPv6 aux agences.
- Remplace BDX-RTR1 par un FortiGate (lab 3.03) qui monte un VPN IPsec vers PAR-RTR1, et compare avec le DMVPN.
- Remplace EIGRP par iBGP dans le DMVPN, avec les hubs en réflecteurs de routes.

## Solution

[SOLUTION.md](SOLUTION.md) (avec un exemple de plan d'intervention) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 06.
