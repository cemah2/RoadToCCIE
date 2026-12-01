# Helios : le réseau de référence du Tome 4

Helios est l'entreprise des sessions de dépannage (labs 4.15 à 4.17) et des examens blancs Deploy (labs 4.19 à 4.21). Son architecture découle de l'[atelier de conception 4.11](4.11-atelier-conception/). Ce document décrit la cible : chaque lab part d'une partie de cette cible, avec ou sans pannes.

## Les sites

| Site | Équipements | Rôle |
|---|---|---|
| Siège de Toulouse | R1, R2 (bordures Internet et hubs DMVPN), R3 (CE MPLS), SW1, SW2 (distribution L3), SW3, SW4 (accès), PC1, PC2, AUTO | Utilisateurs, voix, administration |
| Datacenter de Montpellier | DC1, SRV1 | Serveurs ; MPLS en principal, DMVPN en secours |
| Agences de Nice et Rennes | BR1, BR2 | DMVPN sur Internet, *front-door VRF* |
| Opérateurs | ISP1 (AS 65101), ISP2 (AS 65102), PE1 et PE2 (MPLS, AS 65000) | Hors périmètre, sauf mention contraire |

## Plan d'adressage

| Bloc | Usage |
|---|---|
| `10.10.10.0/24` | VLAN 10 UTILISATEURS (SW1 `.2`, SW2 `.3`, HSRP `.1`) ; IPv6 `2001:db8:10:10::/64` |
| `10.10.20.0/24` | VLAN 20 VOIX (SW1 `.2`, SW2 `.3`, HSRP `.1`) ; IPv6 `2001:db8:10:20::/64` |
| `10.10.99.0/24` | VLAN 99 GESTION (SW1 `.2`, SW2 `.3`, HSRP `.1`, SW3 `.13`, SW4 `.14`, AUTO `.50`) |
| `10.10.254.0/24` | Liens routés du siège (`/30`) : R1–SW1 `.0`, R1–SW2 `.4`, R2–SW1 `.8`, R2–SW2 `.12`, R3–SW1 `.16`, R3–SW2 `.20` (le routeur a `.1`, le commutateur `.2`) |
| `10.10.255.0/24` | Loopbacks du siège : R1 `.1`, R2 `.2`, R3 `.3`, SW1 `.11`, SW2 `.12` |
| `10.30.0.0/16` | Datacenter : LAN `10.30.10.0/24` (DC1 `.1`, SRV1 `.10`), loopback `10.30.255.1` |
| `10.41.0.0/16`, `10.42.0.0/16` | Nice (LAN `10.41.10.0/24`, loopback `10.41.255.1`), Rennes (`10.42.10.0/24`, `10.42.255.1`) |
| `10.200.0.0/24` | DMVPN `Tunnel100` : R1 `.1`, R2 `.2`, BR1 `.11`, BR2 `.12`, DC1 `.13` |
| `100.64.0.0/16` | Accès Internet : R1–ISP1 `100.64.1.0/30`, R2–ISP2 `100.64.2.0/30`, BR1–ISP1 `.11.0/30`, BR2–ISP1 `.12.0/30`, DC1–ISP2 `.13.0/30` (opérateur `.1`, client `.2`) |
| `172.16.0.0/16` | MPLS : PE1–R3 `172.16.1.0/30`, PE2–DC1 `172.16.2.0/30` (PE `.1`, CE `.2`) |
| `203.0.113.0/24` | Préfixe public : NAT de R1 sur `203.0.113.1` (moitié basse), de R2 sur `203.0.113.129` (moitié haute) |
| `2001:db8:10::/48` | IPv6 du siège ; lien R1–ISP1 `2001:db8:ff01::/64`, liens R1–SW1 `2001:db8:10:ff01::/64`, R1–SW2 `2001:db8:10:ff02::/64` |

## La conception, couche par couche

| Couche | Contenu |
|---|---|
| Socle | Adresses, loopbacks, VRF `INET` et route par défaut Internet des agences et du datacenter, ancres BGP (`Null0`) et route d'*underlay* `100.64.0.0/16` des hubs, opérateurs configurés |
| Commutation | VLAN 10, 20, 99 ; trunks 802.1Q sans DTP ; `Port-channel1` LACP entre SW1 et SW2 ; MST région `HELIOS` révision 1, instance 1 = VLAN 10 et 99 (racine SW1), instance 2 = VLAN 20 (racine SW2) ; PortFast et BPDU Guard sur l'accès |
| Passerelles | HSRPv2 : SW1 actif pour 10 et 99, SW2 pour 20 (priorité 110, préemption) ; suivi de la route par défaut (décrément 20) une fois BGP en place |
| DHCP | Serveur sur SW1 (pools `VLAN10` et `VLAN20`, `.1` à `.20` exclus) |
| OSPF | Processus 1, aire 0 au siège, liens point à point, authentification HMAC-SHA-256 (`HELIOS-OSPF`), SVI passives ; R1 et R2 annoncent la route par défaut (métriques 10 et 20) |
| DMVPN | Phase 3 : hubs R1 et R2 (`ip nhrp redirect`), agences et DC1 (`ip nhrp shortcut`, deux NHS) ; IKEv2 et IPsec en mode transport ; *front-door VRF* `INET` sur les agences et DC1 |
| EIGRP | Nommé `HELIOS`, AS 100, sur le tunnel ; hubs : résumé `10.0.0.0/8` ; agences et DC1 : *stub* ; authentification HMAC-SHA-256 |
| Redistribution | Sur R1 et R2 : OSPF → EIGRP (siège et route par défaut, étiquette 110, métrique d'amorçage plus faible sur R1), EIGRP → OSPF (étiquette 100, métrique 100 sur R1, 200 sur R2) ; refus croisés des étiquettes, le résumé `10.0.0.0/8` ne repart pas dans OSPF |
| BGP Internet et NAT | eBGP R1–ISP1, R2–ISP2, iBGP R1–R2 (loopbacks, mot de passe, `next-hop-self`) ; ISP1 préféré (préférence locale 200) ; annonces `/24` et `/25` ; PAT sur R1 et R2 ; route par défaut BGP redistribuée vers les agences |
| MPLS | L3VPN `HELIOS` (RD et RT `65000:10`), `as-override` sur les PE ; R3 et DC1 en eBGP ; R3 annonce `10.10.0.0/16` et redistribue le datacenter dans OSPF (métrique 10, étiquette 65010) |
| Multicast | PIM-SM, RP sur SW1 découvert par BSR, `ip pim nbma-mode` sur les hubs ; BR1 s'abonne à `239.10.10.10` |
| IPv6 | SVI des VLAN 10 et 20, OSPFv3 au siège (SW1, SW2, R1), BGP IPv6 avec ISP1, route par défaut annoncée par R1 |
| QoS | Voix (source `10.10.20.0/24`) marquée EF à l'entrée de R1, R2, R3 ; QoS par tunnel sur les hubs (`ip nhrp group AGENCE-10M`) ; lissage à 20 Mb/s avec file prioritaire vers le MPLS |
| Services | NTP (ISP1, puis R1 et R2), Syslog et SNMPv3 vers AUTO, NetFlow sur R1, IP SLA vers `8.8.8.8` et applet EEM sur R1 |
| Sécurité | AAA local, compte `admin`, SSH v2, VTY limitées au VLAN 99 et aux loopbacks ; DHCP snooping sur SW3 et SW4 |

## Les labs Helios

| Lab | État initial | Objectif |
|---|---|---|
| 4.15, 4.16, 4.17 | Réseau complet avec dix pannes | Dépannage en 2 h |
| 4.19 | Socle seul | Deploy, partie 1 : commutation, passerelles, DHCP, OSPF, DMVPN, EIGRP, redistribution (2 h 30) |
| 4.20 | Solution du 4.19 | Deploy, partie 2 : BGP, NAT, MPLS, multicast, IPv6, QoS, services, sécurité (2 h 30) |
| 4.21 | Socle, commutation, passerelles, DHCP, OSPF et DMVPN déjà là, avec des pannes | Examen complet : module Design, puis Deploy et Operate (8 h) |

## Mise en route d'un lab Helios

- Ressources : 14 nœuds IOL, 3 VPCS et un serveur Ubuntu (AUTO) : environ 6 Go de RAM réellement utilisés.
- Les consoles ne demandent pas de mot de passe (`login authentication CONSOLE`, liste `none`) ; SSH : `admin` / `Admin!Helios26`.
- **AUTO** (Ubuntu) n'a pas de configuration de démarrage : donne-lui `10.10.99.50/24`, passerelle `10.10.99.1` (Netplan). Il sert de serveur Syslog, SNMP et NetFlow et de poste d'automatisation.
- Sur les VPCS : `ip dhcp` (PC1, PC2), `show ip`, `ping`, `trace`.

## Mots de passe du lab (publics, à ne jamais réutiliser)

| Usage | Valeur |
|---|---|
| Comptes locaux | `admin` / `Admin!Helios26` |
| OSPF, EIGRP | `Ospf!Helios26`, `Eigrp!Helios26` |
| iBGP R1–R2 | `Bgp!Helios26` |
| DMVPN | IKEv2 `Dmvpn!Helios26`, NHRP `Helios26` |
| SNMPv3 | utilisateur `supervision`, `Snmp!Helios26` (authentification et chiffrement) |
