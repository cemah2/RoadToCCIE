# Tome 2 · CCNP Enterprise (ENCOR et ENARSI)

Ce tome couvre la partie pratique du **CCNP Enterprise** : l'examen commun **ENCOR 350-401** (architecture, virtualisation, infrastructure, assurance, sécurité, automatisation) et l'examen de spécialité **ENARSI 300-410** (routage avancé et services). Le niveau monte nettement : les labs sont plus longs, les topologies plus grandes, et une partie des indices disparaît.

## Comment travailler ce tome

1. Les labs sont regroupés par blocs (commutation, IGP, BGP, services, VPN, sécurité, automatisation). Dans un bloc, fais-les dans l'ordre.
2. Après le lab 2.09, attaque [NetCorp NC.03](../fil-rouge-netcorp/), puis les étapes NC.04, NC.06 et NC.07 au fil des blocs.
3. Chaque lab se termine par des questions d'entretien de niveau ingénieur confirmé : réponds-y à voix haute, puis compare avec la solution.

Budget : la plupart des labs tiennent en 4 à 10 Go de RAM. ISE (labs 2.31 à 2.33) demande 16 Go à lui seul.

Avant de commencer : la [méthode de travail](../docs/methode.md) (prévoir, faire sans solution, vérifier, noter, refaire), la [banque de questions](../docs/banque-questions.md) pour réviser à voix haute et l'[index par blueprint](../docs/index-blueprint.md) pour cibler un point d'examen.

## Le parcours en un schéma

```mermaid
flowchart LR
  T1([Tome 1]) --> A
  subgraph A[Commutation]
    direction LR
    a1[2.01 VTP] --> a2[2.02 MST] --> a3[2.03 protections] --> a4[2.04 FHRP]
  end
  A --> B
  subgraph B[IGP et redistribution]
    direction LR
    b1[2.05 OSPF multizone] --> b2[2.06 zones] --> b3[2.07 sécurité OSPF] --> b4[2.08 OSPFv3] --> b5[2.09 EIGRP] --> b6[2.10 redistribution] --> b7[2.11 PBR, IP SLA] --> b8[2.12 VRF]
  end
  B --> NC3{{NetCorp 03}} --> NC7{{NetCorp 07}} --> C
  subgraph C[BGP]
    direction LR
    c1[2.13 sessions] --> c2[2.14 attributs] --> c3[2.15 filtrage] --> c4[2.16 double raccordement] --> c5[2.17 RR, IPv6]
  end
  C --> NC4{{NetCorp 04}} --> D
  subgraph D[Services, VPN, QoS, multicast]
    direction LR
    d1[2.18 NAT] --> d2[2.19 IPv6] --> d3[2.20 GRE] --> d4[2.21 DMVPN] --> d5[2.22 FlexVPN] --> d6[2.23 dépannage VPN] --> d7[2.24 QoS] --> d8[2.25 multicast] --> d9[2.26 SPAN, NetFlow]
  end
  D --> NC5{{NetCorp 05}} --> E
  subgraph E[Sécurité]
    direction LR
    e1[2.27 gestion] --> e2[2.28 AAA] --> e3[2.29 ACL, CoPP] --> e4[2.30 IPv6 FHS] --> e5[2.31 ISE] --> e6[2.32 802.1X] --> e7[2.33 segmentation]
  end
  E --> NC6{{NetCorp 06}} --> F
  subgraph F[Architecture et automatisation]
    direction LR
    f1[2.34 Wi-Fi] --> f2[2.35 architectures] --> f3[2.36 LISP, VXLAN] --> f4[2.37 Python] --> f5[2.38 NETCONF] --> f6[2.39 Ansible] --> f7[2.40 EEM]
  end
  F --> G
  subgraph G[Évaluation]
    direction LR
    g1[2.41 tickets] --> g2[2.42 examen blanc]
  end
  G --> M2{{Métier M.02, M.04}} --> T3([Tomes 3 et 4])
```

## Labs disponibles

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [2.01](2.01-trunks-vtp/) | [Trunks et VTP : DTP, VTPv3 et VLAN étendus](2.01-trunks-vtp/) | ★★★☆☆ | 2 h 30 | ENCOR 3.1.a, CCIE EI 1.1.c |
| [2.02](2.02-mst/) | [MST : région, instances et interopérabilité avec Rapid PVST+](2.02-mst/) | ★★★☆☆ | 3 h | ENCOR 3.1.c, CCIE EI 1.1.e |
| [2.03](2.03-protections-stp/) | [Spanning tree : optimisation, protections et dépannage](2.03-protections-stp/) | ★★★☆☆ | 2 h 30 | ENCOR 3.1.c, CCIE EI 1.1.e |
| [2.04](2.04-campus-fhrp/) | [Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](2.04-campus-fhrp/) | ★★★☆☆ | 3 h | ENCOR 3.3.c, ENCOR 1.1.b, ENCOR 4.4, CCIE EI 4.5.a, CCIE EI 4.5 |
| [2.05](2.05-ospf-multizone/) | [OSPF multizone : rôles des routeurs et types de LSA](2.05-ospf-multizone/) | ★★★☆☆ | 3 h | ENCOR 3.2.b, ENARSI 1.10, CCIE EI 1.4, ENARSI 1.5 |
| [2.06](2.06-ospf-zones-speciales/) | [OSPF : zones stub, totally stubby, NSSA et résumés](2.06-ospf-zones-speciales/) | ★★★☆☆ | 3 h | ENCOR 3.2.b, ENARSI 1.10.c, CCIE EI 1.4 |
| [2.07](2.07-ospf-securite-filtrage/) | [OSPF : lien virtuel, authentification et filtrage](2.07-ospf-securite-filtrage/) | ★★★★☆ | 3 h | ENCOR 3.2.b, ENARSI 1.10.b, ENARSI 1.10.c, CCIE EI 1.4 |
| [2.08](2.08-ospfv3-af/) | [OSPFv3 avec familles d'adresses (IPv4 et IPv6)](2.08-ospfv3-af/) | ★★★☆☆ | 2 h 30 | ENCOR 3.2.b, ENARSI 1.10.a, CCIE EI 1.4 |
| [2.09](2.09-eigrp/) | [EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés](2.09-eigrp/) | ★★★☆☆ | 3 h | ENCOR 3.2.a, ENARSI 1.9, CCIE EI 1.3, ENARSI 1.5 |
| [2.10](2.10-redistribution/) | [Redistribution mutuelle et contrôle des routes](2.10-redistribution/) | ★★★★☆ | 3 h | ENARSI 1.1, ENARSI 1.2, ENARSI 1.3, ENARSI 1.4, CCIE EI 1.2 |
| [2.11](2.11-pbr-ipsla/) | [Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR](2.11-pbr-ipsla/) | ★★★☆☆ | 3 h | ENCOR 3.2.d, ENCOR 4.4, ENCOR 3.3.b, ENARSI 1.6, CCIE EI 1.2.c, ENARSI 4.5, CCIE EI 4.6 |
| [2.12](2.12-vrf-lite/) | [VRF-Lite : tables de routage séparées et fuite de routes](2.12-vrf-lite/) | ★★★☆☆ | 2 h 30 | ENCOR 2.2.a, ENARSI 1.7, CCIE EI 1.2.d |
| [2.13](2.13-bgp-sessions/) | [BGP : sessions eBGP et iBGP](2.13-bgp-sessions/) | ★★★☆☆ | 3 h | ENCOR 3.2.c, ENARSI 1.11, CCIE EI 1.5 |
| [2.14](2.14-bgp-attributs/) | [BGP : attributs et choix du meilleur chemin](2.14-bgp-attributs/) | ★★★★☆ | 3 h | ENARSI 1.11, CCIE EI 1.5 |
| [2.15](2.15-bgp-filtrage/) | [BGP : filtrage, listes de préfixes, AS-path et communautés](2.15-bgp-filtrage/) | ★★★★☆ | 3 h | ENARSI 1.11, ENARSI 1.2, CCIE EI 1.5 |
| [2.16](2.16-bgp-double-raccordement/) | [BGP : double raccordement Internet en double pile](2.16-bgp-double-raccordement/) | ★★★★☆ | 4 h | ENARSI 1.11, ENARSI 1.8, CCIE EI 1.5 |
| [2.17](2.17-bgp-rr-ipv6/) | [BGP : réflecteurs de routes et MP-BGP IPv6](2.17-bgp-rr-ipv6/) | ★★★★☆ | 3 h | ENARSI 1.11, CCIE EI 1.5 |
| [2.18](2.18-nat-avancee/) | [NAT avancée : NAT dans les VRF et NAT64](2.18-nat-avancee/) | ★★★★☆ | 2 h 30 | ENCOR 3.3.b, ENARSI 1.7, CCIE EI 4.5 |
| [2.19](2.19-ipv6-avance/) | [IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4](2.19-ipv6-avance/) | ★★★☆☆ | 3 h | ENARSI 4.4, ENCOR 2.2.b, CCIE EI 4.5 |
| [2.20](2.20-gre/) | [Tunnels GRE : routage par-dessus, routage récursif et MTU](2.20-gre/) | ★★★☆☆ | 2 h | ENCOR 2.2.b, ENARSI 2.3, CCIE EI 3.1 |
| [2.21](2.21-dmvpn/) | [DMVPN : phases 1, 2 et 3, protégé par IPsec](2.21-dmvpn/) | ★★★★☆ | 4 h | ENARSI 2.3, ENCOR 2.2.b, CCIE EI 3.3 |
| [2.22](2.22-ipsec-flexvpn/) | [IPsec avancé : VTI, IKEv2 et FlexVPN](2.22-ipsec-flexvpn/) | ★★★★☆ | 3 h 30 | ENCOR 2.2.b |
| [2.23](2.23-depannage-vpn/) | [Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](2.23-depannage-vpn/) | ★★★★☆ | 3 h | ENARSI 2.3, ENCOR 2.2.b, CCIE EI 3.3 |
| [2.24](2.24-qos/) | [QoS : classification, marquage, files d'attente et lissage](2.24-qos/) | ★★★★☆ | 3 h 30 | ENCOR 1.4, CCIE EI 4.4 |
| [2.25](2.25-multicast/) | [Multicast : IGMP, PIM-SM, RPF et SSM](2.25-multicast/) | ★★★★☆ | 3 h | ENCOR 3.3.d, CCIE EI 1.6 |
| [2.26](2.26-span-netflow/) | [Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel](2.26-span-netflow/) | ★★★☆☆ | 3 h 30 | ENCOR 4.1, ENCOR 4.2, ENCOR 4.3, ENARSI 4.6, CCIE EI 4.7 |
| [2.27](2.27-gestion-securisee/) | [Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés](2.27-gestion-securisee/) | ★★★★☆ | 4 h | ENCOR 3.3.a, ENCOR 4.1, ENCOR 5.1.a, ENARSI 4.1, ENARSI 4.3, CCIE EI 4.3 |
| [2.28](2.28-aaa-tacacs-radius/) | [AAA avancé : TACACS+ et RADIUS avec des serveurs Linux](2.28-aaa-tacacs-radius/) | ★★★★☆ | 3 h 30 | ENCOR 5.1.b |
| [2.29](2.29-acl-urpf-copp/) | [Protéger l'infrastructure : ACL avancées, uRPF et CoPP](2.29-acl-urpf-copp/) | ★★★★☆ | 3 h 30 | ENCOR 5.2.a, ENCOR 5.2.b, ENARSI 3.2, ENARSI 3.3 |
| [2.30](2.30-ipv6-fhs/) | [IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard](2.30-ipv6-fhs/) | ★★★★☆ | 3 h | ENARSI 3.4, CCIE EI 4.2 |
| [2.31](2.31-ise-premiers-pas/) | [Cisco ISE : déploiement et administration des équipements (TACACS+)](2.31-ise-premiers-pas/) | ★★★★☆ | 4 h (dont 1 h d'installation) | ENCOR 5.1.b |
| [2.32](2.32-dot1x-mab-ise/) | [Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE](2.32-dot1x-mab-ise/) | ★★★★☆ | 4 h | ENCOR 5.1.b |
| [2.33](2.33-segmentation/) | [Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](2.33-segmentation/) | ★★★★☆ | 4 h | ENCOR 2.2.a, ENCOR 5.4 |
| [2.34](2.34-sans-fil-9800/) | [Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](2.34-sans-fil-9800/) | ★★★★☆ | 4 h | CCNP Wireless (hors ENCOR v1.2) |
| [2.35](2.35-architectures-cloud/) | [Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](2.35-architectures-cloud/) | ★★★☆☆ | 4 h (2 h de conception, 2 h de pratique) | ENCOR 1.1, ENCOR 1.2, ENCOR 1.3, ENCOR 4.5, ENCOR 2.2.b, ENARSI 4.7 |
| [2.36](2.36-lisp-vxlan/) | [Virtualisation du réseau : LISP et VXLAN](2.36-lisp-vxlan/) | ★★★★☆ | 3 h 30 | ENCOR 2.3.a, ENCOR 2.3.b, CCIE EI 2.1 |
| [2.37](2.37-python-netmiko/) | [Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](2.37-python-netmiko/) | ★★★☆☆ | 4 h | ENCOR 6.1, ENCOR 6.2, ENCOR 6.7, CCIE EI 5.1 |
| [2.38](2.38-netconf-restconf-yang/) | [NETCONF, RESTCONF et YANG](2.38-netconf-restconf-yang/) | ★★★★☆ | 4 h | ENCOR 4.6, ENCOR 6.2, ENCOR 6.3, ENCOR 6.4, ENCOR 6.5, ENCOR 5.3, CCIE EI 5.3 |
| [2.39](2.39-ansible/) | [Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence](2.39-ansible/) | ★★★☆☆ | 4 h | ENCOR 6.7 |
| [2.40](2.40-eem-guestshell-telemetrie/) | [Automatisation embarquée : EEM, Guest Shell et télémétrie](2.40-eem-guestshell-telemetrie/) | ★★★★☆ | 3 h 30 | ENCOR 6.6, ENARSI 4.3, CCIE EI 5.2 |
| [2.41](2.41-tickets-enarsi/) | [Tickets de dépannage ENARSI](2.41-tickets-enarsi/) | ★★★★☆ | 4 h | ENARSI 1.x, ENARSI 3.x, ENARSI 4.x |
| [2.42](2.42-examen-blanc-ccnp/) | [Examen blanc pratique CCNP : la clinique Saint-Éloi](2.42-examen-blanc-ccnp/) | ★★★★★ | 6 h | ENCOR v1.2, ENARSI v1.2 |
<!-- labgen:catalog:end -->

## Plan du tome

Voir la [feuille de route](../docs/roadmap.md#tome-2--ccnp-enterprise-encor-et-enarsi).
