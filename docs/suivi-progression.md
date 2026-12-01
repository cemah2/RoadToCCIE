# Suivi de progression

Copie ce fichier hors du dépôt (ou dans une branche à toi) et coche au fur et à mesure. Trois colonnes à remplir : la date, ce que tu as obtenu (score d'un examen blanc, temps d'une session de dépannage, ou simplement « fait sans solution » / « avec solution »), l'auto-évaluation par technologie (A : sans aide, B : avec la documentation, C : pas encore ; les technologies sont listées dans l'encadré de fin de chaque lab), et ce qu'il reste à refaire. Un lab fait **avec** la solution n'est pas acquis : prévois de le refaire à l'aveugle deux à quatre semaines plus tard (voir [la méthode](methode.md)).

Deux commandes lisent ta copie remplie : `python3 tools/revision.py aujourdhui mon-suivi.md` propose les reprises du jour (3 jours après un C, 10 jours après un B, 30 jours après un A, puis l'intervalle double à chaque reprise réussie) ; `python3 tools/revision.py durees mon-suivi.md` compare tes durées réelles aux durées prévues et signale les labs à recalibrer. Formats acceptés : date `2026-12-01` ou `01/12/2026`, durée réelle `2h30`, `2 h 30`, `150 min` ; plusieurs passages séparés par `;` dans les colonnes Date et Résultat.

## Tome 0 · Fondations

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [0.01](../tome-0-fondations/0.01-prise-en-main-eve/) Prise en main d'EVE-NG et réseau de management | ★☆☆☆☆ | 1 h 30 | | | | | |
| ☐ | [0.02](../tome-0-fondations/0.02-cli-ios-xe/) La CLI Cisco IOS-XE | ★☆☆☆☆ | 2 h | | | | | |
| ☐ | [0.03](../tome-0-fondations/0.03-wireshark/) Analyser le trafic avec Wireshark | ★☆☆☆☆ | 1 h 30 | | | | | |
| ☐ | [0.04](../tome-0-fondations/0.04-linux-reseau/) Linux pour l'ingénieur réseau | ★☆☆☆☆ | 2 h | | | | | |

## Tome 1 · CCNA

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [1.01](../tome-1-ccna/1.01-vlans-trunks/) VLAN, trunks 802.1Q et CDP/LLDP | ★☆☆☆☆ | 1 h 30 | | | | | |
| ☐ | [1.02](../tome-1-ccna/1.02-inter-vlan/) Routage inter-VLAN : router-on-a-stick puis switch L3 | ★☆☆☆☆ | 1 h 30 | | | | | |
| ☐ | [1.03](../tome-1-ccna/1.03-rapid-pvst/) Spanning Tree : Rapid PVST+ et protections | ★★☆☆☆ | 2 h | | | | | |
| ☐ | [1.04](../tome-1-ccna/1.04-etherchannel/) EtherChannel : LACP, PAgP et statique, en L2 et en L3 | ★★☆☆☆ | 1 h 30 | | | | | |
| ☐ | [1.05](../tome-1-ccna/1.05-adressage-statique/) Adressage IPv4/IPv6 et routage statique | ★★☆☆☆ | 2 h 30 | | | | | |
| ☐ | [1.06](../tome-1-ccna/1.06-ospfv2/) OSPFv2 en zone unique | ★★☆☆☆ | 2 h | | | | | |
| ☐ | [1.07](../tome-1-ccna/1.07-services-ip/) Services IP : DHCP et relais, DNS, NTP, Syslog | ★★☆☆☆ | 2 h | | | | | |
| ☐ | [1.08](../tome-1-ccna/1.08-nat-pat/) NAT statique, NAT dynamique et PAT | ★★☆☆☆ | 1 h 30 | | | | | |
| ☐ | [1.09](../tome-1-ccna/1.09-acl/) Listes de contrôle d'accès IPv4 | ★★☆☆☆ | 2 h 30 | | | | | |
| ☐ | [1.10](../tome-1-ccna/1.10-aaa-radius/) Accès sécurisé : SSH, AAA local et RADIUS | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.11](../tome-1-ccna/1.11-securite-l2/) Sécurité L2 : DHCP snooping, DAI et port-security | ★★☆☆☆ | 2 h 30 | | | | | |
| ☐ | [1.12](../tome-1-ccna/1.12-ipv6/) IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3 | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.13](../tome-1-ccna/1.13-hsrp-vrrp/) Redondance de passerelle : HSRP et VRRP | ★★★☆☆ | 2 h 30 | | | | | |
| ☐ | [1.14](../tome-1-ccna/1.14-vpn-ipsec/) VPN IPsec site à site : crypto map et VTI | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.15](../tome-1-ccna/1.15-dns-bind9/) Un vrai serveur DNS : bind9 | ★★☆☆☆ | 2 h 30 | | | | | |
| ☐ | [1.16](../tome-1-ccna/1.16-supervision/) Supervision : Syslog, SNMP et sauvegarde des configurations | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.17](../tome-1-ccna/1.17-ports-telephonie/) Ports d'extrémité et téléphonie IP | ★★☆☆☆ | 2 h | | | | | |
| ☐ | [1.18](../tome-1-ccna/1.18-sans-fil/) Réseaux sans fil : notions RF et contrôleur 9800-CL | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.19](../tome-1-ccna/1.19-virtualisation/) Virtualisation et conteneurs : VM, Docker et réseaux virtuels | ★★☆☆☆ | 2 h 30 | | | | | |
| ☐ | [1.20](../tome-1-ccna/1.20-automatisation/) Gestion du réseau : JSON, API REST et Ansible | ★★★☆☆ | 3 h 30 | | | | | |
| ☐ | [1.21](../tome-1-ccna/1.21-ia-ingenieur-reseau/) L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger | ★★☆☆☆ | 2 h | | | | | |
| ☐ | [1.22](../tome-1-ccna/1.22-depannage-l2/) Dépannage des interfaces et de la couche 2 | ★★☆☆☆ | 2 h | | | | | |
| ☐ | [1.23](../tome-1-ccna/1.23-tickets-ccna/) Tickets de dépannage CCNA | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.24](../tome-1-ccna/1.24-examen-blanc-ccna/) Examen blanc pratique CCNA : l'agence de Bordeaux | ★★★☆☆ | 3 h | | | | | |
| ☐ | [1.25](../tome-1-ccna/1.25-reflexes-depannage/) Réflexes de dépannage : dix mini-pannes en cinq minutes | ★★☆☆☆ | 1 h 30 | | | | | |
| ☐ | [1.26](../tome-1-ccna/1.26-principes-sans-fil/) Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux | ★★☆☆☆ | 2 h 30 | | | | | |

## Tome 2 · CCNP Enterprise

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [2.01](../tome-2-ccnp/2.01-trunks-vtp/) Trunks et VTP : DTP, VTPv3 et VLAN étendus | ★★★☆☆ | 2 h 30 | | | | | |
| ☐ | [2.02](../tome-2-ccnp/2.02-mst/) MST : région, instances et interopérabilité avec Rapid PVST+ | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.03](../tome-2-ccnp/2.03-protections-stp/) Spanning tree : optimisation, protections et dépannage | ★★★☆☆ | 2 h 30 | | | | | |
| ☐ | [2.04](../tome-2-ccnp/2.04-campus-fhrp/) Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.05](../tome-2-ccnp/2.05-ospf-multizone/) OSPF multizone : rôles des routeurs et types de LSA | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.06](../tome-2-ccnp/2.06-ospf-zones-speciales/) OSPF : zones stub, totally stubby, NSSA et résumés | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.07](../tome-2-ccnp/2.07-ospf-securite-filtrage/) OSPF : lien virtuel, authentification et filtrage | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.08](../tome-2-ccnp/2.08-ospfv3-af/) OSPFv3 avec familles d'adresses (IPv4 et IPv6) | ★★★☆☆ | 2 h 30 | | | | | |
| ☐ | [2.09](../tome-2-ccnp/2.09-eigrp/) EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.10](../tome-2-ccnp/2.10-redistribution/) Redistribution mutuelle et contrôle des routes | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.11](../tome-2-ccnp/2.11-pbr-ipsla/) Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.12](../tome-2-ccnp/2.12-vrf-lite/) VRF-Lite : tables de routage séparées et fuite de routes | ★★★☆☆ | 2 h 30 | | | | | |
| ☐ | [2.13](../tome-2-ccnp/2.13-bgp-sessions/) BGP : sessions eBGP et iBGP | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.14](../tome-2-ccnp/2.14-bgp-attributs/) BGP : attributs et choix du meilleur chemin | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.15](../tome-2-ccnp/2.15-bgp-filtrage/) BGP : filtrage, listes de préfixes, AS-path et communautés | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.16](../tome-2-ccnp/2.16-bgp-double-raccordement/) BGP : double raccordement Internet en double pile | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.17](../tome-2-ccnp/2.17-bgp-rr-ipv6/) BGP : réflecteurs de routes et MP-BGP IPv6 | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.18](../tome-2-ccnp/2.18-nat-avancee/) NAT avancée : NAT dans les VRF et NAT64 | ★★★★☆ | 2 h 30 | | | | | |
| ☐ | [2.19](../tome-2-ccnp/2.19-ipv6-avance/) IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4 | ★★★☆☆ | 3 h | | | | | |
| ☐ | [2.20](../tome-2-ccnp/2.20-gre/) Tunnels GRE : routage par-dessus, routage récursif et MTU | ★★★☆☆ | 2 h | | | | | |
| ☐ | [2.21](../tome-2-ccnp/2.21-dmvpn/) DMVPN : phases 1, 2 et 3, protégé par IPsec | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.22](../tome-2-ccnp/2.22-ipsec-flexvpn/) IPsec avancé : VTI, IKEv2 et FlexVPN | ★★★★☆ | 3 h 30 | | | | | |
| ☐ | [2.23](../tome-2-ccnp/2.23-depannage-vpn/) Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.24](../tome-2-ccnp/2.24-qos/) QoS : classification, marquage, files d'attente et lissage | ★★★★☆ | 3 h 30 | | | | | |
| ☐ | [2.25](../tome-2-ccnp/2.25-multicast/) Multicast : IGMP, PIM-SM, RPF et SSM | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.26](../tome-2-ccnp/2.26-span-netflow/) Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel | ★★★☆☆ | 3 h 30 | | | | | |
| ☐ | [2.27](../tome-2-ccnp/2.27-gestion-securisee/) Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.28](../tome-2-ccnp/2.28-aaa-tacacs-radius/) AAA avancé : TACACS+ et RADIUS avec des serveurs Linux | ★★★★☆ | 3 h 30 | | | | | |
| ☐ | [2.29](../tome-2-ccnp/2.29-acl-urpf-copp/) Protéger l'infrastructure : ACL avancées, uRPF et CoPP | ★★★★☆ | 3 h 30 | | | | | |
| ☐ | [2.30](../tome-2-ccnp/2.30-ipv6-fhs/) IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard | ★★★★☆ | 3 h | | | | | |
| ☐ | [2.31](../tome-2-ccnp/2.31-ise-premiers-pas/) Cisco ISE : déploiement et administration des équipements (TACACS+) | ★★★★☆ | 4 h (dont 1 h d'installation) | | | | | |
| ☐ | [2.32](../tome-2-ccnp/2.32-dot1x-mab-ise/) Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.33](../tome-2-ccnp/2.33-segmentation/) Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.34](../tome-2-ccnp/2.34-sans-fil-9800/) Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.35](../tome-2-ccnp/2.35-architectures-cloud/) Architectures : conception, SD-Access, SD-WAN et raccordement au cloud | ★★★☆☆ | 4 h (2 h de conception, 2 h de pratique) | | | | | |
| ☐ | [2.36](../tome-2-ccnp/2.36-lisp-vxlan/) Virtualisation du réseau : LISP et VXLAN | ★★★★☆ | 3 h 30 | | | | | |
| ☐ | [2.37](../tome-2-ccnp/2.37-python-netmiko/) Python et Netmiko : inventaire, sauvegarde, déploiement et conformité | ★★★☆☆ | 4 h | | | | | |
| ☐ | [2.38](../tome-2-ccnp/2.38-netconf-restconf-yang/) NETCONF, RESTCONF et YANG | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.39](../tome-2-ccnp/2.39-ansible/) Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence | ★★★☆☆ | 4 h | | | | | |
| ☐ | [2.40](../tome-2-ccnp/2.40-eem-guestshell-telemetrie/) Automatisation embarquée : EEM, Guest Shell et télémétrie | ★★★★☆ | 3 h 30 | | | | | |
| ☐ | [2.41](../tome-2-ccnp/2.41-tickets-enarsi/) Tickets de dépannage ENARSI | ★★★★☆ | 4 h | | | | | |
| ☐ | [2.42](../tome-2-ccnp/2.42-examen-blanc-ccnp/) Examen blanc pratique CCNP : la clinique Saint-Éloi | ★★★★★ | 6 h | | | | | |

## Tome 3 · CCIE et au-delà

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [3.01](../tome-3-ccie/3.01-asav-nat-politiques/) ASAv : interfaces, niveaux de sécurité, NAT et politiques | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.02](../tome-3-ccie/3.02-asav-vpn-ha/) ASAv : VPN site à site IKEv2 et haute disponibilité (failover) | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.03](../tome-3-ccie/3.03-fortigate-politiques-vpn/) FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.04](../tome-3-ccie/3.04-fortigate-sdwan-profils/) FortiGate : SD-WAN à deux opérateurs et profils de sécurité | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.05](../tome-3-ccie/3.05-interop-ipsec-bgp/) Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.06](../tome-3-ccie/3.06-nxos-vpc/) NX-OS : prise en main et vPC | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.07](../tome-3-ccie/3.07-nxos-ospf-bgp/) NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.08](../tome-3-ccie/3.08-vxlan-flood-learn/) VXLAN en flood and learn : multicast et réplication à la source | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.09](../tome-3-ccie/3.09-vxlan-bgp-evpn/) VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.10](../tome-3-ccie/3.10-fabric-multi-locataire/) Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure | ★★★★★ | 5 h | | | | | |
| ☐ | [3.11](../tome-3-ccie/3.11-sdwan-controleurs/) SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle | ★★★★★ | 5 h | | | | | |
| ☐ | [3.12](../tome-3-ccie/3.12-sdwan-wan-edges/) SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V) | ★★★★★ | 5 h | | | | | |
| ☐ | [3.13](../tome-3-ccie/3.13-sdwan-politiques/) SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif) | ★★★★★ | 4 h | | | | | |
| ☐ | [3.14](../tome-3-ccie/3.14-sdwan-config-groups-dia-qos/) SD-WAN Cisco : groupes de configuration, accès Internet local et QoS | ★★★★★ | 4 h | | | | | |
| ☐ | [3.15](../tome-3-ccie/3.15-mpls-isis-ldp/) Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.16](../tome-3-ccie/3.16-mpls-l3vpn/) MPLS L3VPN : TransitNet ouvre ses services | ★★★★☆ | 5 h | | | | | |
| ☐ | [3.17](../tome-3-ccie/3.17-l3vpn-avance/) L3VPN avancé : hub and spoke, extranet et Internet en VRF | ★★★★★ | 5 h | | | | | |
| ☐ | [3.18](../tome-3-ccie/3.18-l2vpn-vpws-evpn/) L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE | ★★★★★ | 4 h | | | | | |
| ☐ | [3.19](../tome-3-ccie/3.19-segment-routing-ti-lfa/) Segment Routing et TI-LFA sur le cœur de TransitNet | ★★★★★ | 4 h | | | | | |
| ☐ | [3.20](../tome-3-ccie/3.20-bgp-operateur/) BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI | ★★★★★ | 5 h | | | | | |
| ☐ | [3.21](../tome-3-ccie/3.21-netbox-source-de-verite/) NetBox, source de vérité du réseau | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.22](../tome-3-ccie/3.22-ansible-netbox/) Ansible piloté par NetBox | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.23](../tome-3-ccie/3.23-ci-reseau/) Intégration continue réseau : Git, Batfish et pyATS | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.24](../tome-3-ccie/3.24-telemetrie-gnmi/) Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.25](../tome-3-ccie/3.25-netconf-restconf-echelle/) Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle | ★★★★★ | 4 h | | | | | |
| ☐ | [3.26](../tome-3-ccie/3.26-supervision-librenms/) Supervision : LibreNMS, SNMPv3, Syslog et alertes | ★★★★☆ | 4 h | | | | | |
| ☐ | [3.27](../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/) Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main) | ★★★★★ | 5 h | | | | | |

## Tome 4 · Objectif CCIE

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [4.01](../tome-4-objectif-ccie/4.01-ospf-profondeur/) OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage | ★★★★★ | 4 h 30 | | | | | |
| ☐ | [4.02](../tome-4-objectif-ccie/4.02-eigrp-profondeur/) EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette | ★★★★★ | 4 h 30 | | | | | |
| ☐ | [4.03](../tome-4-objectif-ccie/4.03-bgp-profondeur/) BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs | ★★★★★ | 5 h 30 | | | | | |
| ☐ | [4.04](../tome-4-objectif-ccie/4.04-redistribution-multipoint/) Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués | ★★★★★ | 4 h | | | | | |
| ☐ | [4.05](../tome-4-objectif-ccie/4.05-multicast-avance/) Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines | ★★★★★ | 5 h | | | | | |
| ☐ | [4.06](../tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/) IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4 | ★★★★★ | 4 h | | | | | |
| ☐ | [4.07](../tome-4-objectif-ccie/4.07-qos-bout-en-bout/) QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA | ★★★★★ | 4 h | | | | | |
| ☐ | [4.08](../tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/) DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3 | ★★★★★ | 5 h | | | | | |
| ☐ | [4.09](../tome-4-objectif-ccie/4.09-commutation-mst-pvst/) Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections | ★★★★★ | 4 h 30 | | | | | |
| ☐ | [4.10](../tome-4-objectif-ccie/4.10-securite-infrastructure/) Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF | ★★★★★ | 5 h 30 | | | | | |
| ☐ | [4.11](../tome-4-objectif-ccie/4.11-atelier-conception/) Atelier de conception : du besoin à l'architecture (Helios) | ★★★★★ | 4 h | | | | | |
| ☐ | [4.12](../tome-4-objectif-ccie/4.12-migration-sans-coupure/) Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite | ★★★★★ | 4 h | | | | | |
| ☐ | [4.13](../tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/) Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC | ★★★★★ | 4 h | | | | | |
| ☐ | [4.14](../tome-4-objectif-ccie/4.14-conception-sdwan/) Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios | ★★★★★ | 4 h | | | | | |
| ☐ | [4.15](../tome-4-objectif-ccie/4.15-depannage-1/) Session de dépannage 1 (Helios) : campus, OSPF et agences | ★★★★★ | 2 h | | | | | |
| ☐ | [4.16](../tome-4-objectif-ccie/4.16-depannage-2/) Session de dépannage 2 (Helios) : Internet, MPLS et services | ★★★★★ | 2 h | | | | | |
| ☐ | [4.17](../tome-4-objectif-ccie/4.17-depannage-3/) Session de dépannage 3 (Helios) : pannes croisées | ★★★★★ | 2 h | | | | | |
| ☐ | [4.18](../tome-4-objectif-ccie/4.18-examen-blanc-design/) Examen blanc : module Design (3 h) · le groupe Altis | ★★★★★ | 3 h | | | | | |
| ☐ | [4.19](../tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP | ★★★★★ | 2 h 30 | | | | | |
| ☐ | [4.20](../tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/) Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services | ★★★★★ | 2 h 30 | | | | | |
| ☐ | [4.21](../tome-4-objectif-ccie/4.21-examen-blanc-complet/) Examen blanc complet (8 h) : Design, Deploy et Operate (Helios) | ★★★★★ | 8 h | | | | | |
| ☐ | [4.22](../tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/) Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6 | ★★★★★ | 4 h | | | | | |

## Fil rouge NetCorp

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) NetCorp 01 : le premier bureau de Lyon | ★★★☆☆ | 4 h | | | | | |
| ☐ | [NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/) NetCorp 02 : la croissance | ★★★★☆ | 6 h | | | | | |
| ☐ | [NC.03](../fil-rouge-netcorp/netcorp-03-le-siege/) NetCorp 03 : le siège de Paris | ★★★★☆ | 8 h | | | | | |
| ☐ | [NC.04](../fil-rouge-netcorp/netcorp-04-deux-operateurs/) NetCorp 04 : deux opérateurs | ★★★★☆ | 8 h | | | | | |
| ☐ | [NC.05](../fil-rouge-netcorp/netcorp-05-les-agences/) NetCorp 05 : les agences | ★★★★☆ | 8 h | | | | | |
| ☐ | [NC.06](../fil-rouge-netcorp/netcorp-06-la-securisation/) NetCorp 06 : la sécurisation | ★★★★☆ | 8 h | | | | | |
| ☐ | [NC.07](../fil-rouge-netcorp/netcorp-07-le-rachat/) NetCorp 07 : le rachat | ★★★★☆ | 8 h | | | | | |
| ☐ | [NC.08](../fil-rouge-netcorp/netcorp-08-le-datacenter/) NetCorp 08 : le datacenter | ★★★★★ | 8 h | | | | | |
| ☐ | [NC.09](../fil-rouge-netcorp/netcorp-09-le-wan-operateur/) NetCorp 09 : le WAN opérateur | ★★★★★ | 8 h | | | | | |
| ☐ | [NC.10](../fil-rouge-netcorp/netcorp-10-l-automatisation/) NetCorp 10 : l'automatisation et l'épreuve finale | ★★★★★ | 8 h | | | | | |

## Parcours Métier

| Fait | Lab | Niveau | Durée prévue | Durée réelle | Date | Résultat | Auto-éval. (A/B/C par techno) | À refaire / notes |
|---|---|---|---|---|---|---|---|---|
| ☐ | [M.01](../parcours-metier/m01-documenter-un-reseau/) Documenter un réseau : schémas, plans d'adressage, NetBox | ★★★☆☆ | 4 h | | | | | |
| ☐ | [M.02](../parcours-metier/m02-gerer-un-changement/) Gérer un changement : MOP, fenêtre de maintenance, retour arrière | ★★★★☆ | 4 h | | | | | |
| ☐ | [M.03](../parcours-metier/m03-methodologie-depannage/) Méthodologie de dépannage et gestion des tickets | ★★★★☆ | 3 h | | | | | |
| ☐ | [M.04](../parcours-metier/m04-exploitation-conformite/) Exploitation et conformité : sauvegardes, audits, durcissement | ★★★★☆ | 4 h | | | | | |
| ☐ | [M.05](../parcours-metier/m05-entretien-technique/) Préparer un entretien technique d'ingénieur réseau | ★★★☆☆ | 3 h | | | | | |
