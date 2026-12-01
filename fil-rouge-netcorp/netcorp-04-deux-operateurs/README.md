# NetCorp 04 · Deux opérateurs

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 8 h |
| **Type** | Lab de synthèse, fil rouge (étape 4 sur 10) |
| **Blueprint** | ENCOR v1.2 : 3.2.c ; ENARSI v1.2 : 1.8, 1.11 ; CCIE EI : 1.5 |
| **Prérequis** | [NetCorp 03](../netcorp-03-le-siege/) et labs 2.13 à 2.16 |
| **À faire après** | Lab 2.16. L'état final de ce lab sert de point de départ à NetCorp 05. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Raccordement de PAR-RTR2 et DMZ · BGP · Sortie Internet et secours · Migration, recette et documentation
> - **Points du blueprint** : ENCOR v1.2 : 3.2.c ; ENARSI v1.2 : 1.8, 1.11 ; CCIE EI : 1.5
> - **Avant de commencer** : [NetCorp 03](../netcorp-03-le-siege/) et labs 2.13 à 2.16
> - **Au programme** : un cahier des charges en 4 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [IPv6](../../docs/fiches/ipv6.md) · [Conception et architecture](../../docs/fiches/conception.md) · [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

Le procès-verbal de NetCorp 03 avait fixé deux réserves : chaque site dépend d'un seul accès Internet, et tous deux chez le même opérateur. NetCorp a donc :

- obtenu auprès du registre régional son **numéro d'AS (65001)** et un **préfixe indépendant `192.0.2.0/24`**, pour publier ses services sans dépendre d'un opérateur ;
- commandé une fibre chez un **second opérateur, ISP2 (AS 65200)**, livrée à Paris sur un nouveau routeur de bordure, **PAR-RTR2** ;
- ouvert une **DMZ** à Paris, avec un premier serveur web public, **PAR-WEB** (`192.0.2.10`).

ISP1 (AS 65100) passe en BGP sur les deux liens existants (Lyon et Paris). Les opérateurs envoient une route par défaut et leurs propres préfixes.

La direction veut :

- que les utilisateurs de Paris sortent par ISP2, ceux de Lyon par leur lien ISP1 ;
- qu'un site dont l'accès Internet tombe sorte **automatiquement** par l'autre site ;
- que la DMZ reste joignable tant qu'il reste **un** des trois liens, et qu'ISP1 la joigne de préférence par Paris.

Les deux sites sont **en production**. Ce lab est noté sur **100 points**.

## Topologie cible

![Topologie NetCorp 04](topology.svg)

<!-- labgen:resources:start -->
**22 nœuds** : 2 × Routeur opérateur (IOL-XE), 1 × Linux Lubuntu 20.04 (bureau), 3 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 6 × PC virtuel (VPCS)  
**RAM estimée** : ~10.3 Go · Fichier EVE : [`eve/Lab-NC-04-NetCorp-04.zip`](eve/Lab-NC-04-NetCorp-04.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP1** | Ethernet0/1 | `203.0.113.1/30` | `2001:db8:cafe:1::1/64` | LYO-RTR1 e0/1 |
| **ISP1** | Ethernet0/2 | `203.0.113.5/30` | `2001:db8:cafe:2::1/64` | PAR-RTR1 e0/1 |
| **ISP1** | Ethernet0/3 | `100.66.0.1/30` | - | ISP2 e0/3 |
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
| **PAR-RTR2** | Ethernet0/0 | `10.2.250.29/30` | `2001:db8:2:f008::1/64` | PAR-CORE1 e1/0 |
| **PAR-RTR2** | Ethernet0/1 | `100.64.2.2/30` | - | ISP2 e0/0 |
| **PAR-RTR2** | Ethernet0/2 | `10.2.250.33/30` | `2001:db8:2:f009::1/64` | PAR-CORE2 e1/0 |
| **PAR-RTR2** | Loopback0 | `10.2.255.6/32` | `2001:db8:2:ffff::6/128` | Loopback (zone 0), iBGP |
| **ISP2** | Ethernet0/0 | `100.64.2.1/30` | - | PAR-RTR2 e0/1 |
| **ISP2** | Ethernet0/3 | `100.66.0.2/30` | - | ISP1 e0/3 |
| **ISP2** | Loopback1 | `100.200.1.1/24` | - | Clients d'ISP2 |
| **PAR-WEB** | eth0 | `192.0.2.10/26` | - | PAR-CORE1 e1/1 |
| **PAR-CORE1** | Ethernet0/0 | `10.2.250.2/30` | `2001:db8:2:f001::2/64` | PAR-RTR1 e0/0 |
| **PAR-CORE1** | Ethernet0/1 | `10.2.250.9/30` | `2001:db8:2:f003::1/64` | PAR-CORE2 e0/1 |
| **PAR-CORE1** | Ethernet0/2 | `10.2.250.13/30` | `2001:db8:2:f004::1/64` | PAR-DIST1 e0/0 |
| **PAR-CORE1** | Ethernet0/3 | `10.2.250.17/30` | `2001:db8:2:f005::1/64` | PAR-DIST2 e0/0 |
| **PAR-CORE1** | Ethernet1/0 | `10.2.250.30/30` | `2001:db8:2:f008::2/64` | PAR-RTR2 e0/0 |
| **PAR-CORE1** | Ethernet1/1 | `192.0.2.1/26` | - | PAR-WEB eth0 |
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
<!-- labgen:addressing:end -->

### Nouveaux éléments

| Élément | Valeur |
|---|---|
| AS de NetCorp | 65001 |
| Préfixe indépendant (PI) | `192.0.2.0/24` ; DMZ : `192.0.2.0/26` sur PAR-CORE1 e1/1 (`.1`), PAR-WEB `.10` |
| PAR-RTR2 | Loopback0 `10.2.255.6` (`2001:db8:2:ffff::6`) ; liens `10.2.250.28/30` vers PAR-CORE1 et `10.2.250.32/30` vers PAR-CORE2 (IPv6 `2001:db8:2:f008::/64` et `f009::/64`, *link-local* `FE80::2:6`) |

### Fiches des opérateurs

| Opérateur | Session | NetCorp | Authentification | Envoie | Particularités |
|---|---|---|---|---|---|
| ISP1 (AS 65100), Lyon | `203.0.113.1` | `203.0.113.2` (LYO-RTR1) | Aucune | `0.0.0.0/0`, `198.51.100.0/24` | BFD 300 ms ×3 ; communauté `65100:80` = secours |
| ISP1 (AS 65100), Paris | `203.0.113.5` | `203.0.113.6` (PAR-RTR1) | Aucune | Idem | Idem ; ISP1 compare le MED entre les deux liens |
| ISP2 (AS 65200), Paris | `100.64.2.1` | `100.64.2.2` (PAR-RTR2) | MD5 `Bgp!Isp2` | `0.0.0.0/0`, `100.200.0.0/16` | BFD 300 ms ×3 ; communauté `65200:80` = secours |

ISP1 et ISP2 sont interconnectés. IPv6 n'est pas concerné : il reste fourni par ISP1, en routage statique (préfixes délégués `2001:db8:1::/48` et `2001:db8:2::/48`).

**Identifiants** (inchangés) : `admin` / `NetCorp!2026`.

## Mise en place

1. Importe `eve/Lab-NC-04-NetCorp-04.zip` et démarre tous les nœuds (22 nœuds : budget « L »).
2. Tous les équipements de NetCorp démarrent avec la configuration finale de NetCorp 03, sauf **PAR-RTR2**, livré avec le socle de l'intégrateur. ISP1 et ISP2 sont prêts : ne les modifie pas, sauf pour simuler une panne.
3. Clés SSH et LYO-SRV1 : comme dans les étapes précédentes.

## Cahier des charges

### A. Raccordement de PAR-RTR2 et DMZ (15 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | PAR-RTR2 raccordé aux deux cœurs de Paris (liens routés, IPv4 et IPv6, OSPF et OSPFv3 en zone 0) ; port e0/3 éteint, description `INUTILISE`. | 6 |
| A2 | PAR-RTR2 conforme au standard NetCorp : `MGMT-ACCESS`, NTP sur PAR-RTR1, journaux vers LYO-SRV1. | 3 |
| A3 | DMZ : port routé e1/1 de PAR-CORE1, annoncé dans OSPF (interface passive). PAR-WEB joint Internet. | 6 |

### B. BGP (35 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | Trois sessions eBGP conformes aux fiches, avec BFD. | 8 |
| B2 | iBGP en maillage complet entre les trois routeurs de bordure, sur les Loopback0, `next-hop-self`, `no bgp default ipv4-unicast`. | 6 |
| B3 | `192.0.2.0/24` annoncé par les trois routeurs de bordure, grâce à une route d'ancrage. | 5 |
| B4 | En entrée, chaque routeur de bordure refuse le PI de NetCorp, les réseaux privés et tout préfixe plus long que /24 ; il accepte la route par défaut. Au-delà de 1 000 préfixes, la session est coupée (avertissement à 80 %). | 5 |
| B5 | NetCorp n'annonce aux opérateurs que ce qu'il origine. | 5 |
| B6 | ISP1 joint `192.0.2.0/24` par le lien de Paris plutôt que par celui de Lyon. | 6 |

### C. Sortie Internet et secours (30 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | Plus aucune route statique par défaut en IPv4 : les routeurs de bordure utilisent la route par défaut de leur opérateur, et l'annoncent dans OSPF seulement s'ils l'ont, avec les métriques 10 (PAR-RTR2), 20 (PAR-RTR1) et 30 (LYO-RTR1). | 6 |
| C2 | Un routeur de bordure n'utilise jamais la route par défaut d'un autre routeur de bordure apprise en iBGP. | 4 |
| C3 | Les utilisateurs de Paris sortent par ISP2, ceux de Lyon par le lien ISP1 de Lyon. | 4 |
| C4 | PAT sur les trois routeurs de bordure, pour les VLAN utilisateurs **des deux sites** ; le trafic entre les sites n'est jamais traduit. | 6 |
| C5 | Secours croisé : sans son lien ISP1, Lyon sort par Paris ; sans ISP2, Paris sort par PAR-RTR1, puis par Lyon. | 5 |
| C6 | IPv6 fonctionne comme avant (non-régression), et la limite IPv6 est consignée dans les réserves. | 5 |

### D. Migration, recette et documentation (20 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Plan de migration rédigé **avant** d'intervenir (section 1 de [`LIVRABLE.md`](LIVRABLE.md)), qui garantit qu'aucun site ne perd Internet pendant l'introduction de BGP. | 8 |
| D2 | Recette exécutée et procès-verbal rempli (section 2). | 8 |
| D3 | Sauvegarde, export des configurations et nouvelle version dans ton dépôt Git. | 4 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
>   - `network 203.0.113.0 mask 255.255.255.0` n'annonce que si **exactement** ce préfixe est dans la table de routage (d'où la route statique vers `Null0`).
>   - Après un changement de route map ou de filtre : `clear ip bgp * soft` (ou `soft in`/`out`), jamais `clear ip bgp *` en production (la session tombe).
>   - Les communautés ne partent pas par défaut : `neighbor … send-community [both]` sur **chaque** voisin concerné, sinon la politique de l'opérateur ne voit rien.
>   - Ordre de choix : weight > local pref > local > AS-path le plus court > origine > MED > eBGP sur iBGP > métrique IGP vers le prochain saut > plus ancien > RID le plus bas. Le MED ne se compare qu'entre routes **du même AS voisin** (sauf `bgp always-compare-med`).
>   - Un `aggregate-address` sans `summary-only` annonce le résumé **et** les composants ; avec `as-set`, le résumé hérite de toutes les communautés (dont éventuellement `no-export`).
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
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `show ip bgp summary` sur les trois routeurs de bordure | Session eBGP établie (2 préfixes reçus) ; 2 sessions iBGP |
| R2 | `show bfd neighbors` sur les trois routeurs de bordure | Voisin opérateur `Up` |
| R3 | `show ip bgp 192.0.2.0` sur ISP1 | Deux chemins `65001` (MED 10 et 50) ; meilleur via `203.0.113.6` |
| R4 | `show ip bgp neighbors <NetCorp> routes` sur ISP1 et ISP2 | `192.0.2.0/24` seulement |
| R5 | `trace 198.51.100.1` depuis PC-PAR1, puis PC-ADM1 | Sortie par PAR-RTR2 et ISP2 ; sortie par LYO-RTR1 |
| R6 | `ping 192.0.2.10 source Loopback1` sur ISP1 et ISP2 | OK |
| R7 | Ping continu PC-PAR1 → `198.51.100.1`, puis coupure du lien PAR-RTR2–ISP2 **côté ISP2 seulement** | Bascule en quelques secondes par PAR-RTR1 ; ISP2 joint toujours PAR-WEB |
| R8 | Coupure du lien LYO-RTR1–ISP1 côté ISP1 ; `trace 198.51.100.1` depuis PC-ADM1 | Sortie par la liaison louée, puis Paris |
| R9 | `show ip route ospf` sur PAR-DIST1 et LYO-RTR1 | `O*E2 0.0.0.0/0 [110/10]` vers PAR-RTR2 (sur LYO-RTR1 : seulement si son lien ISP1 est coupé) |
| R10 | `show ip bgp` sur LYO-RTR1 | Aucune route par défaut apprise en iBGP |
| R11 | PC-PAR1 et PC-ADM1 → `2001:db8:cafe::1` | Ping OK |
| R12 | Accès SSH à PAR-RTR2 depuis LYO-SRV1 ; journaux de PAR-RTR2 sur LYO-SRV1 | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp summary` sur les trois routeurs de bordure → Session eBGP établie (2 préfixes reçus) ; 2 sessions iBGP
> - [ ] `show bfd neighbors` sur les trois routeurs de bordure → Voisin opérateur `Up`
> - [ ] `show ip bgp 192.0.2.0` sur ISP1 → Deux chemins `65001` (MED 10 et 50) ; meilleur via `203.0.113.6`
> - [ ] `show ip bgp neighbors <NetCorp> routes` sur ISP1 et ISP2 → `192.0.2.0/24` seulement
> - [ ] `trace 198.51.100.1` depuis PC-PAR1, puis PC-ADM1 → Sortie par PAR-RTR2 et ISP2 ; sortie par LYO-RTR1
> - [ ] `ping 192.0.2.10 source Loopback1` sur ISP1 et ISP2 → OK
> - [ ] Ping continu PC-PAR1 → `198.51.100.1`, puis coupure du lien PAR-RTR2–ISP2 côté ISP2 seulement → Bascule en quelques secondes par PAR-RTR1 ; ISP2 joint toujours PAR-WEB
> - [ ] Coupure du lien LYO-RTR1–ISP1 côté ISP1 ; `trace 198.51.100.1` depuis PC-ADM1 → Sortie par la liaison louée, puis Paris
> - [ ] `show ip route ospf` sur PAR-DIST1 et LYO-RTR1 → `O*E2 0.0.0.0/0 [110/10]` vers PAR-RTR2 (sur LYO-RTR1 : seulement si son lien ISP1 est coupé)
> - [ ] `show ip bgp` sur LYO-RTR1 → Aucune route par défaut apprise en iBGP
> - [ ] PC-PAR1 et PC-ADM1 → `2001:db8:cafe::1` → Ping OK
> - [ ] Accès SSH à PAR-RTR2 depuis LYO-SRV1 ; journaux de PAR-RTR2 sur LYO-SRV1 → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Raccordement de PAR-RTR2 et DMZ · BGP · Sortie Internet et secours · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- Une route statique (distance 1) l'emporte sur une route BGP (distance 20) : tu peux monter BGP **sans rien changer** au trafic, et ne basculer qu'au moment voulu.
- Prépare PAR-RTR2 entièrement, **sauf** l'annonce de sa route par défaut dans OSPF : c'est elle qui fera basculer tout Paris.
- Pour que le secours croisé fonctionne, demande-toi où les paquets de Lyon sont traduits quand ils sortent par Paris, et ce qui doit être `ip nat inside`.
- ISP1 reçoit le PI par deux liens du même AS voisin : quel attribut compare-t-il dans ce cas, et seulement dans ce cas ?

## Pour aller plus loin

- Passe IPv6 en BGP aussi : ISP2 accepte d'annoncer `2001:db8:1::/48` et `2001:db8:2::/48` (lettre d'autorisation fournie par ISP1).
- Remplace le MED par la communauté `65100:80` sur le lien de Lyon, et compare.
- La DMZ est joignable par ISP1 via PAR-RTR1, mais répond via PAR-RTR2 : que se passera-t-il avec un pare-feu à état en coupure (NetCorp 05) ?

## Solution

[SOLUTION.md](SOLUTION.md) (avec un exemple de plan de migration) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 05.
