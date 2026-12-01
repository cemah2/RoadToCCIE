# Feuille de route

Plan complet du workbook : 133 labs, tous disponibles (✅). L'ordre proposé est celui du parcours conseillé ; les étapes du [fil rouge NetCorp](../fil-rouge-netcorp/) s'intercalent après les labs indiqués, et les modules du [Parcours Métier](../parcours-metier/) à partir de la fin du Tome 1. Pour suivre **ta** progression, copie plutôt le [suivi de progression](suivi-progression.md) ; pour choisir un point d'entrée selon ton niveau, voir [la méthode](methode.md#0-par-où-commencer).

Les numéros de blueprint renvoient au **CCNA 200-301 v2.0** (premières sessions le 3 février 2027 ; jusque-là l'examen suit la v1.1, dont les sujets sont les mêmes à la numérotation et à la partie IA près), au **CCNP ENCOR 350-401 v1.2** (en vigueur depuis le 19 mars 2026) et **ENARSI 300-410 v1.2**, et au **CCIE Enterprise Infrastructure v1.1** (épreuve pratique : 1.x commutation et routage, 2.x SD-Access et SD-WAN, 3.x transport, 4.x sécurité et services, 5.x automatisation). L'[index par blueprint](index-blueprint.md) donne, pour chaque point, les labs qui le travaillent. La version 1.2 d'ENCOR a retiré le sans-fil (parti dans la filière CCNP Wireless) et renforcé le multicast et l'automatisation.

## Tome 0 · Fondations

| Lab | Titre | Statut |
|---|---|---|
| 0.01 | Prise en main d'EVE-NG et réseau de management | ✅ |
| 0.02 | La CLI Cisco IOS-XE | ✅ |
| 0.03 | Analyser le trafic avec Wireshark | ✅ |
| 0.04 | Linux pour l'ingénieur réseau | ✅ |

## Tome 1 · CCNA

| Lab | Titre | Blueprint CCNA v2.0 | Statut |
|---|---|---|---|
| 1.01 | VLAN, trunks 802.1Q et CDP/LLDP | 2.1, 2.2, 2.3 | ✅ |
| 1.02 | Routage inter-VLAN : router-on-a-stick puis switch L3 | 2.1, 3.1 | ✅ |
| 1.03 | Spanning Tree : Rapid PVST+ et protections | 2.5 | ✅ |
| 1.04 | EtherChannel : LACP, PAgP et statique, en L2 et en L3 | 2.1 | ✅ |
| 1.05 | Adressage IPv4/IPv6 et routage statique | 1.3, 1.4, 3.1, 3.2 | ✅ |
| 1.06 | OSPFv2 en zone unique | 3.1, 3.3 | ✅ |
| 1.07 | Services IP : DHCP et relais, DNS, NTP, Syslog | 1.7, 4.4, 5.6 | ✅ |
| 1.08 | NAT statique, NAT dynamique et PAT | 4.3 | ✅ |
| | **→ NetCorp NC.01 : le premier bureau de Lyon** | | ✅ |
| 1.09 | Listes de contrôle d'accès IPv4 | 4.6 | ✅ |
| 1.10 | Accès sécurisé : SSH, AAA local et RADIUS | 4.1, 4.2 | ✅ |
| 1.11 | Sécurité L2 : DHCP snooping, DAI et port-security | 4.7 | ✅ |
| 1.12 | IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3 | 1.4, 1.7, 3.1 | ✅ |
| 1.13 | Redondance de passerelle : HSRP et VRRP | 3.4 | ✅ |
| | **→ NetCorp NC.02 : la croissance** | | ✅ |
| 1.14 | VPN IPsec site à site : crypto map et VTI | 4.5 | ✅ |
| 1.15 | Un vrai serveur DNS : bind9 | 4.4 | ✅ |
| 1.16 | Supervision : Syslog, SNMP et sauvegarde des configurations | 4.2, 5.4, 5.6 | ✅ |
| 1.17 | Ports d'extrémité et téléphonie IP | 2.2 | ✅ |
| 1.18 | Réseaux sans fil : notions RF et contrôleur 9800-CL | Sans-fil | ✅ |
| 1.19 | Virtualisation et conteneurs : VM, Docker et réseaux virtuels | 1.2 | ✅ |
| 1.20 | Gestion du réseau : JSON, API REST et Ansible | 5.3, 5.5 | ✅ |
| 1.21 | L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger | 5.1, 5.2 | ✅ |
| 1.22 | Dépannage des interfaces et de la couche 2 | 2.4 | ✅ |
| 1.23 | Tickets de dépannage CCNA | Tout | ✅ |
| 1.24 | Examen blanc pratique CCNA : l'agence de Bordeaux | Tout | ✅ |
| **Compléments** | | | |
| 1.25 | Réflexes de dépannage : dix mini-pannes en cinq minutes (à faire avant 1.23) | 2.4, 3.1, 4.3 | ✅ |
| 1.26 | Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux (papier et captures) | 1.5 | ✅ |

## Tome 2 · CCNP Enterprise (ENCOR et ENARSI)

| Lab | Titre | Statut |
|---|---|---|
| **Commutation et campus** | | |
| 2.01 | VLAN et trunks avancés, VTPv3 | ✅ |
| 2.02 | MST (802.1s) | ✅ |
| 2.03 | Optimisation et dépannage de Spanning Tree | ✅ |
| 2.04 | Campus à trois niveaux, HSRP avec suivi, VRRPv3, GLBP | ✅ |
| **Protocoles de routage internes** | | |
| 2.05 | OSPF multizone et types de LSA | ✅ |
| 2.06 | OSPF : zones spéciales et résumés | ✅ |
| 2.07 | OSPF : authentification, filtrage, liens virtuels | ✅ |
| 2.08 | OSPFv3 avec familles d'adresses | ✅ |
| 2.09 | EIGRP classique et nommé | ✅ |
| | **→ NetCorp NC.03 : le siège** | ✅ |
| 2.10 | Redistribution et contrôle des routes | ✅ |
| | **→ NetCorp NC.07 : le rachat** (peut se faire plus tard, après NC.06) | ✅ |
| 2.11 | Policy-Based Routing, IP SLA et suivi d'objets | ✅ |
| 2.12 | VRF-Lite | ✅ |
| **BGP** | | |
| 2.13 | BGP : sessions eBGP et iBGP | ✅ |
| 2.14 | BGP : attributs et choix du meilleur chemin | ✅ |
| 2.15 | BGP : filtrage, prefix-lists, AS-path, communautés | ✅ |
| 2.16 | BGP : double raccordement Internet | ✅ |
| | **→ NetCorp NC.04 : deux opérateurs** | ✅ |
| 2.17 | BGP : route reflectors et MP-BGP IPv6 | ✅ |
| **Services IP et tunnels** | | |
| 2.18 | NAT avancée : NAT dans les VRF et NAT64 | ✅ |
| 2.19 | IPv6 avancé : préfixes délégués, options DHCPv6, tunnel 6in4 | ✅ |
| 2.20 | Tunnels GRE et routage récursif | ✅ |
| 2.21 | DMVPN phases 1, 2 et 3 avec IPsec | ✅ |
| 2.22 | IPsec avancé : VTI, IKEv2, FlexVPN | ✅ |
| 2.23 | Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec | ✅ |
| **QoS, multicast et supervision** | | |
| 2.24 | QoS : classification, marquage, files d'attente et lissage | ✅ |
| 2.25 | Multicast : IGMP, PIM-SM, RPF et SSM | ✅ |
| 2.26 | Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow, debug conditionnel | ✅ |
| 2.27 | Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés | ✅ |
| **Sécurité de l'infrastructure** | | |
| 2.28 | AAA avancé : TACACS+ et RADIUS avec des serveurs Linux | ✅ |
| 2.29 | Protéger l'infrastructure : ACL avancées, uRPF et CoPP | ✅ |
| 2.30 | IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard | ✅ |
| 2.31 | Cisco ISE : déploiement et administration des équipements (TACACS+) | ✅ |
| 2.32 | Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE | ✅ |
| 2.33 | Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones | ✅ |
| | **→ NetCorp NC.06 : la sécurisation** | ✅ |
| **Sans-fil et architectures** | | |
| 2.34 | Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect (hors ENCOR v1.2) | ✅ |
| 2.35 | Architectures : conception, SD-Access, SD-WAN et raccordement au cloud | ✅ |
| 2.36 | Virtualisation du réseau : LISP et VXLAN | ✅ |
| **Automatisation** | | |
| 2.37 | Python et Netmiko : inventaire, sauvegarde, déploiement et conformité | ✅ |
| 2.38 | NETCONF, RESTCONF et YANG | ✅ |
| 2.39 | Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence | ✅ |
| 2.40 | Automatisation embarquée : EEM, Guest Shell et télémétrie | ✅ |
| **Synthèse** | | |
| 2.41 | Tickets de dépannage ENARSI | ✅ |
| 2.42 | Examen blanc pratique CCNP : la clinique Saint-Éloi | ✅ |

## Tome 3 · CCIE Enterprise Infrastructure et technologies voisines

| Lab | Titre | Statut |
|---|---|---|
| **Sécurité périmétrique multi-constructeur** | | |
| 3.01 | ASAv : interfaces, niveaux de sécurité, NAT et politiques | ✅ |
| 3.02 | ASAv : VPN site à site IKEv2 et haute disponibilité (failover) | ✅ |
| 3.03 | FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE | ✅ |
| | **→ NetCorp NC.05 : les agences** (après 2.21 et 3.03) | ✅ |
| 3.04 | FortiGate : SD-WAN à deux opérateurs et profils de sécurité | ✅ |
| 3.05 | Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS | ✅ |
| **Data center** | | |
| 3.06 | NX-OS : prise en main et vPC | ✅ |
| 3.07 | NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure | ✅ |
| 3.08 | VXLAN en flood and learn : multicast et réplication à la source | ✅ |
| 3.09 | VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast | ✅ |
| 3.10 | Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure | ✅ |
| | **→ NetCorp NC.08 : le datacenter** | ✅ |
| **SD-WAN Cisco** | | |
| 3.11 | SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle | ✅ |
| 3.12 | SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V) | ✅ |
| 3.13 | SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif) | ✅ |
| 3.14 | SD-WAN Cisco : groupes de configuration, accès Internet local et QoS | ✅ |
| **L'opérateur TransitNet** | | |
| 3.15 | Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE | ✅ |
| 3.16 | MPLS L3VPN : TransitNet ouvre ses services | ✅ |
| | **→ NetCorp NC.09 : le WAN opérateur** | ✅ |
| 3.17 | L3VPN avancé : hub and spoke, extranet et Internet en VRF | ✅ |
| 3.18 | L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE | ✅ |
| 3.19 | Segment Routing et TI-LFA sur le cœur de TransitNet | ✅ |
| 3.20 | BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI | ✅ |
| **Automatisation et supervision** | | |
| 3.21 | NetBox, source de vérité du réseau | ✅ |
| 3.22 | Ansible piloté par NetBox | ✅ |
| 3.23 | Intégration continue réseau : Git, Batfish et pyATS | ✅ |
| 3.24 | Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana | ✅ |
| 3.25 | Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle | ✅ |
| 3.26 | Supervision : LibreNMS, SNMPv3, Syslog et alertes | ✅ |
| | **→ NetCorp NC.10 : l'automatisation et l'épreuve finale** | ✅ |
| 3.27 | Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main) | ✅ |

## Tome 4 · Objectif CCIE

| Lab | Titre | Statut |
|---|---|---|
| **Approfondissements** | | |
| 4.01 | OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage | ✅ |
| 4.02 | EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette | ✅ |
| 4.03 | BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs | ✅ |
| 4.04 | Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués | ✅ |
| 4.05 | Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines | ✅ |
| 4.06 | IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4 | ✅ |
| 4.07 | QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA | ✅ |
| 4.08 | DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3 | ✅ |
| 4.09 | Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections | ✅ |
| 4.10 | Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF | ✅ |
| **Conception** | | |
| 4.11 | Atelier de conception : du besoin à l'architecture (Helios) | ✅ |
| 4.12 | Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite | ✅ |
| 4.13 | Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC | ✅ |
| 4.14 | Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios | ✅ |
| **Dépannage** | | |
| 4.15 | Session de dépannage 1 (Helios) : campus, OSPF et agences | ✅ |
| 4.16 | Session de dépannage 2 (Helios) : Internet, MPLS et services | ✅ |
| 4.17 | Session de dépannage 3 (Helios) : pannes croisées | ✅ |
| **Examens blancs** | | |
| 4.18 | Examen blanc : module Design (3 h) · le groupe Altis | ✅ |
| 4.19 | Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP | ✅ |
| 4.20 | Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services | ✅ |
| 4.21 | Examen blanc complet (8 h) : Design, Deploy et Operate (Helios) | ✅ |
| **Compléments du blueprint** | | |
| 4.22 | Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6 | ✅ |

## Parcours Métier

Ce qui fait la différence entre un candidat certifié et un ingénieur réseau opérationnel.

| Module | Titre | Statut |
|---|---|---|
| M.01 | Documenter un réseau : schémas, plans d'adressage, NetBox | ✅ |
| M.02 | Gérer un changement : MOP, fenêtre de maintenance, retour arrière | ✅ |
| M.03 | Méthodologie de dépannage et gestion des tickets | ✅ |
| M.04 | Exploitation et conformité : sauvegardes, audits, durcissement | ✅ |
| M.05 | Préparer un entretien technique d'ingénieur réseau | ✅ |
