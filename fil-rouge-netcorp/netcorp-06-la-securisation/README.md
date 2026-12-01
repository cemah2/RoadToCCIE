# NetCorp 06 · La sécurisation

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 8 h, dont environ 1 h d'installation d'ISE |
| **Type** | Lab de synthèse, fil rouge (étape 6 sur 10) |
| **Blueprint** | ENCOR v1.2 : 5.1.b (AAA), 5.2.b (CoPP), 2.2.a (VRF), 5.4.b (sécurité des terminaux) ; CCIE EI : 4.1 |
| **Prérequis** | [NetCorp 05](../netcorp-05-les-agences/), labs 2.27 à 2.33 |
| **À faire après** | Lab 2.33. L'état final de ce lab sert de point de départ à NetCorp 07. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Administration centralisée · Contrôle d'accès au réseau · Plan de contrôle et durcissement · Réseau invité de Lille · Migration et recette
> - **Points du blueprint** : ENCOR v1.2 : 5.1.b (AAA), 5.2.b (CoPP), 2.2.a (VRF), 5.4.b (sécurité des terminaux) ; CCIE EI : 4.1
> - **Avant de commencer** : [NetCorp 05](../netcorp-05-les-agences/), labs 2.27 à 2.33
> - **Au programme** : un cahier des charges en 5 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [ACL](../../docs/fiches/acl.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

Un audit de sécurité a rendu ses conclusions sur le réseau de NetCorp :

- **un seul compte**, `admin`, partagé par toute l'équipe sur tous les équipements, sans trace de qui a fait quoi ;
- **n'importe quelle prise** donne accès au réseau des employés ;
- les routeurs de bordure acceptent **tout ce qui leur est adressé**, à n'importe quel débit ;
- les agences veulent un **Wi-Fi invité**, et l'audit exige qu'un invité ne puisse jamais joindre le réseau de l'entreprise.

NetCorp a déployé **Cisco ISE** (licence d'évaluation) dans le VLAN des serveurs de Lyon, et commande :

- l'administration des équipements par **comptes nominatifs** sur ISE (TACACS+), avec deux niveaux de droits ;
- le **contrôle d'accès** des postes (802.1X et MAB) : en vigueur à Lyon, en **mode surveillance** à Paris, pour mesurer avant d'appliquer ;
- la protection du **plan de contrôle** des routeurs de bordure ;
- un **réseau invité** isolé, en pilote à l'agence de Lille.

Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 06](topology.svg)

<!-- labgen:resources:start -->
**32 nœuds** : 2 × Routeur opérateur (IOL-XE), 2 × Linux Lubuntu 20.04 (bureau), 6 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 9 × PC virtuel (VPCS), 1 × Serveur simulé (IOL-XE), 1 × ASAv 9.22, 1 × Cisco ISE 3.4 (évaluation)  
**RAM estimée** : ~32.2 Go · Fichier EVE : [`eve/Lab-NC-06-NetCorp-06.zip`](eve/Lab-NC-06-NetCorp-06.zip)  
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
<!-- labgen:addressing:end -->

### Nouveaux éléments

| Élément | Valeur |
|---|---|
| ISE | `ise.netcorp.lab`, `10.1.30.20/24` (VLAN 30 SERVEURS), sur LYO-CORE1 e2/0 ; DNS `198.51.100.53` (ISP1 a ajouté l'enregistrement), NTP `10.1.255.1` |
| LYO-PC3 | Portable Linux d'un employé, sur LYO-SW3 e1/1 ; sans adresse fixe |
| Réseau invité de Lille | VLAN 50 INVITES (nouveau dans la convention NetCorp) : `10.12.50.0/24`, passerelle `.254` sur LIL-RTR1 e0/2 ; PC-INV simule la borne Wi-Fi |
| Clés | TACACS+ `Tacacs!NC2026` ; RADIUS et CoA `Radius!NC2026` |

### Comptes et droits

| Compte (sur ISE) | Mot de passe | Usage | Droits |
|---|---|---|---|
| `net.admin` | `NetAdmin!2026` | Administration des équipements | Privilège 15, toutes les commandes |
| `net.support` | `NetSupport!2026` | Support de niveau 1 | Privilège 1 : `show`, `ping`, `traceroute` seulement |
| `claire` | `Claire!2026` | Employée (802.1X) | VLAN 20 USERS |
| `marc` | `Marc!2026` | Administrateur poste de travail (802.1X) | VLAN 10 ADMIN |
| `admin` (local, inchangé) | `NetCorp!2026` | **Secours** si ISE est injoignable, et console | Privilège 15 |

### Postes connus par leur adresse MAC (MAB)

| Poste | VLAN attribué |
|---|---|
| PC-ADM1 | 10 ADMIN |
| PC-USR1, PC-USR2 | 20 USERS |
| Tout équipement inconnu | 666 PARKING (sans passerelle) |

## Mise en place

1. Importe `eve/Lab-NC-06-NetCorp-06.zip`. **Démarre ISE en premier** : son installation prend environ une heure (assistant en console, comme au lab 2.31). Puis démarre les autres nœuds (32 nœuds : budget « L », dont 16 Go pour ISE).
2. Tous les équipements démarrent avec la configuration finale de NetCorp 05. ISE est branché sur LYO-CORE1 e2/0, un port encore à configurer ; LYO-PC3 sur LYO-SW3 e1/1, un port éteint.
3. LYO-PC3 : Lubuntu de l'image EVE, en DHCP. Le script [`connexion-8021x.sh`](configs/solution/LYO-PC3/connexion-8021x.sh) crée la connexion 802.1X.
4. Les VPCS ne savent pas faire de 802.1X : ils passeront par MAB. Pour déclencher MAB, il suffit qu'ils émettent (`ip dhcp` ou un *ping*).

## Cahier des charges

### A. Administration centralisée (25 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | ISE installé, joignable par son nom, à l'heure ; service *Device Admin* actif ; équipements déclarés par sous-réseau et par site ; comptes et groupes créés. | 5 |
| A2 | Les 16 routeurs et switchs IOS s'authentifient sur ISE en TACACS+ : connexion, autorisation de l'*exec* et des commandes, comptabilité des sessions et des commandes ; adresse source identique à celle des journaux. Le compte local ne sert que si ISE est injoignable, et la console reste en local. | 8 |
| A3 | Les droits respectent le tableau des comptes ; tout autre compte d'ISE est refusé. | 8 |
| A4 | PAR-FW1 est administré de la même façon, avec son compte local en secours. | 4 |

### B. Contrôle d'accès au réseau (30 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | Les quatre switchs d'accès parlent RADIUS à ISE, acceptent ses changements d'autorisation (CoA) et considèrent ISE comme injoignable au bout d'une trentaine de secondes sans réponse. | 6 |
| B2 | Lyon, mode fermé : 802.1X puis MAB sur les ports des postes, y compris celui de LYO-PC3 ; la sécurité des ports est retirée de ces ports ; si ISE est injoignable, un nouveau poste est autorisé dans le VLAN 20. | 8 |
| B3 | La politique d'ISE attribue les VLAN selon les tableaux ci-dessus, en 802.1X comme en MAB. | 10 |
| B4 | Paris, mode surveillance : les ports des postes sont authentifiés mais jamais bloqués, et ISE ne change pas leur VLAN. | 6 |

### C. Plan de contrôle et durcissement (15 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | CoPP sur les trois routeurs de bordure : protocoles de routage et VPN (BGP, OSPF, EIGRP, BFD, IKE, ESP, GRE) jamais limités ; gestion (SSH des réseaux d'administration, réponses TACACS+, NTP, DHCP, DNS) à 256 kbit/s ; ICMP à 64 kbit/s ; tout le reste à 128 kbit/s. | 10 |
| C2 | Sur les six routeurs : connexions bloquées 120 s après 5 échecs en 60 s, connexions réussies et échouées journalisées, SSH limité à 60 s et 3 essais. | 5 |

### D. Réseau invité de Lille (15 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | VRF `INVITES` sur LIL-RTR1, avec le port e0/2 du réseau invité. | 5 |
| D2 | Les invités reçoivent une adresse en DHCP (DNS d'ISP1, bail de 4 h, `.200` à `.254` exclues) et sortent sur Internet en PAT, par ISP2. | 6 |
| D3 | Un invité ne peut joindre ni NetCorp ni aucune adresse privée, pas même LIL-RTR1 en dehors du DHCP. | 4 |

### E. Migration et recette (15 points)

| N° | Exigence | Pts |
|---|---|---|
| E1 | Plan d'intervention rédigé **avant** d'intervenir (section 1 de [`LIVRABLE.md`](LIVRABLE.md)) : aucun risque de se retrouver bloqué hors d'un équipement, 802.1X et CoPP observés avant d'être appliqués. | 5 |
| E2 | Recette exécutée et procès-verbal rempli (section 2). | 6 |
| E3 | Sauvegarde (y compris d'ISE), export des configurations, nouvelle version dans ton dépôt Git ; **procédure de secours** écrite : comment administrer le réseau si ISE est perdu. | 4 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Accès sécurisé et AAA** ([fiche](../../docs/fiches/aaa.md))
>   - SSH exige `hostname` + `ip domain-name` **avant** `crypto key generate rsa modulus 2048`, puis `login local` et `transport input ssh` sur les lignes VTY.
>   - `aaa new-model` change immédiatement l'authentification de **toutes** les lignes : garde une session ouverte et prépare `aaa authentication login default local` avant de le taper.
>   - La liste de méthodes `group tacacs+ local` ne bascule sur `local` que si le serveur est **injoignable**, pas si le mot de passe est refusé : un mauvais secret partagé = plus personne ne rentre.
>   - `enable secret` est hashé, `enable password` ne l'est pas ; et `service password-encryption` (type 7) se décode en une seconde : utilise les types 8 ou 9 (`algorithm-type scrypt`).
>   - 802.1X sur un port : `authentication port-control auto` **et** `dot1x pae authenticator` ; l'un sans l'autre ne fait rien. Et le port doit être en `access`, jamais en trunk.
>   - Avec MAB, l'adresse MAC est envoyée comme nom d'utilisateur **et** mot de passe en minuscules sans séparateur (`aabbccddeeff`) : vérifie le format attendu côté serveur.
>   - Testez `test aaa group radius utilisateur motdepasse new-code` avant de brancher un vrai port : il dit si le secret partagé et la route de retour sont bons.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `test aaa group ISE-TACACS net.admin NetAdmin!2026 new-code` sur LYO-RTR1 | `User successfully authenticated` |
| R2 | SSH `net.support` sur PAR-DIST1 : `show ip ospf neighbor`, puis `telnet 10.2.255.1` | Accepté ; refusé (`Command authorization failed`) |
| R3 | SSH `net.admin` sur BDX-RTR1 (à travers le DMVPN), une modification, puis *Live Logs* TACACS d'ISE | Accepté ; commandes journalisées dans ISE |
| R4 | ISE coupé (`shutdown` de LYO-CORE1 e2/0) : SSH `admin` puis `net.admin` sur PAR-RTR1 | Le compte local fonctionne, `net.admin` non |
| R5 | LYO-PC3 en 802.1X avec `claire`, puis `marc` ; `show authentication sessions interface Ethernet1/1 details` | `Authorized`, VLAN 20 puis VLAN 10, adresse DHCP du bon VLAN |
| R6 | PC-ADM1 et PC-USR1 : `ip dhcp` | MAB, VLAN 10 et 20, adresses obtenues |
| R7 | LYO-PC3 sans connexion 802.1X (connexion supprimée) | MAB inconnu, VLAN 666, pas d'adresse |
| R8 | ISE coupé, nouvelle connexion de LYO-PC3 | VLAN 20 (*critical*) |
| R9 | PAR-ACC1 : `show authentication sessions` ; *Live Logs* RADIUS | Session MAB de PC-PAR1 ; règle `Paris-surveillance` ; accès inchangé |
| R10 | `ping 203.0.113.6 repeat 2000 size 1400 timeout 0` depuis ISP1 ; `show policy-map control-plane` sur PAR-RTR1 | Pertes dans `COPP-ICMP` ; sessions BGP et BFD toujours établies |
| R11 | PC-INV : `ip dhcp`, `ping 198.51.100.1`, `ping 10.12.20.254`, `ping 10.2.10.254` ; `show ip nat translations vrf INVITES` | Adresse `10.12.50.x` ; Internet OK ; les deux autres échouent ; traductions vers `100.64.12.2` |
| R12 | Recette de NetCorp 05 (R1 à R12) | Non-régression |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `test aaa group ISE-TACACS net.admin NetAdmin!2026 new-code` sur LYO-RTR1 → `User successfully authenticated`
> - [ ] SSH `net.support` sur PAR-DIST1 : `show ip ospf neighbor`, puis `telnet 10.2.255.1` → Accepté ; refusé (`Command authorization failed`)
> - [ ] SSH `net.admin` sur BDX-RTR1 (à travers le DMVPN), une modification, puis *Live Logs* TACACS d'ISE → Accepté ; commandes journalisées dans ISE
> - [ ] ISE coupé (`shutdown` de LYO-CORE1 e2/0) : SSH `admin` puis `net.admin` sur PAR-RTR1 → Le compte local fonctionne, `net.admin` non
> - [ ] LYO-PC3 en 802.1X avec `claire`, puis `marc` ; `show authentication sessions interface Ethernet1/1 details` → `Authorized`, VLAN 20 puis VLAN 10, adresse DHCP du bon VLAN
> - [ ] PC-ADM1 et PC-USR1 : `ip dhcp` → MAB, VLAN 10 et 20, adresses obtenues
> - [ ] LYO-PC3 sans connexion 802.1X (connexion supprimée) → MAB inconnu, VLAN 666, pas d'adresse
> - [ ] ISE coupé, nouvelle connexion de LYO-PC3 → VLAN 20 (*critical*)
> - [ ] PAR-ACC1 : `show authentication sessions` ; *Live Logs* RADIUS → Session MAB de PC-PAR1 ; règle `Paris-surveillance` ; accès inchangé
> - [ ] `ping 203.0.113.6 repeat 2000 size 1400 timeout 0` depuis ISP1 ; `show policy-map control-plane` sur PAR-RTR1 → Pertes dans `COPP-ICMP` ; sessions BGP et BFD toujours établies
> - [ ] PC-INV : `ip dhcp`, `ping 198.51.100.1`, `ping 10.12.20.254`, `ping 10.2.10.254` ; `show ip nat translations vrf INVITES` → Adresse `10.12.50.x` ; Internet OK ; les deux autres échouent ; traductions vers `100.64.12.2`
> - [ ] Recette de NetCorp 05 (R1 à R12) → Non-régression
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Administration centralisée · Contrôle d'accès au réseau · Plan de contrôle et durcissement · Réseau invité de Lille · Migration et recette) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Avant `aaa new-model` sur un équipement, garde une session console ouverte, teste ISE avec `test aaa`, et programme `reload in 10` : si tu te bloques dehors, l'équipement revient seul à sa configuration sauvegardée.
- Seize équipements à configurer de la même façon : c'est le bon moment pour réutiliser Ansible (lab 2.39).
- Commence 802.1X **partout** en mode surveillance (`authentication open`), lis les *Live Logs*, puis ferme Lyon.
- Pour CoPP, mets d'abord toutes les classes en `exceed-action transmit` et observe les compteurs avant de limiter.
- Le compte `admin` local ne disparaît pas : c'est le compte de secours. Où conserver son mot de passe ?

## Pour aller plus loin

- Ajoute un second nœud ISE à Paris (PSN) et déclare-le en second serveur partout.
- Passe Paris en mode fermé, puis remplace les VLAN dynamiques par TrustSec (SGT) comme évoqué au lab 2.33.
- Généralise le réseau invité aux trois agences, puis à Lyon et Paris avec un portail invité d'ISE.

## Solution

[SOLUTION.md](SOLUTION.md), la [configuration d'ISE](configs/solution/ISE.md) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 07.
