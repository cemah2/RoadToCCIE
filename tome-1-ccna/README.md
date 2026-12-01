# Tome 1 · CCNA

Ce tome couvre la partie pratique du **CCNA 200-301 v2.0** : commutation, routage IPv4 et IPv6, services IP, sécurité, puis gestion et automatisation. Chaque lab indique les points du blueprint qu'il traite.

## Comment travailler ce tome

1. Fais les labs dans l'ordre : chacun suppose acquis les précédents.
2. Après le lab 1.08, attaque l'étape [NetCorp NC.01](../fil-rouge-netcorp/netcorp-01-premier-bureau/) : c'est le premier examen de synthèse, sans indices pas à pas. Après le lab 1.13, enchaîne avec [NetCorp NC.02](../fil-rouge-netcorp/netcorp-02-la-croissance/).
3. Pour chaque lab, essaie de répondre aux **questions d'entretien** à voix haute, sans notes. C'est exactement ce qu'on te demandera pour un premier poste.

Budget : la plupart des labs tiennent en 2 à 6 Go de RAM (IOL et VPCS). Les labs 1.10, 1.15, 1.16, 1.18, 1.19 et 1.20 ont besoin d'un accès Internet pour leur poste Linux (réseau Cloud0 d'EVE). Les labs 1.14 (IPsec) et 1.20 (RESTCONF) utilisent des Catalyst 8000V (4 Go chacun), et le lab 1.18 un Catalyst 9800-CL (8 Go, image à récupérer).

Avant de commencer : la [méthode de travail](../docs/methode.md) (prévoir, faire sans solution, vérifier, noter, refaire), la [banque de questions](../docs/banque-questions.md) pour réviser à voix haute et l'[index par blueprint](../docs/index-blueprint.md) pour cibler un point d'examen.

## Le parcours en un schéma

```mermaid
flowchart LR
  T0([Tome 0]) --> A
  subgraph A[Commutation]
    direction LR
    a1[1.01 VLAN] --> a2[1.02 inter-VLAN] --> a3[1.03 STP] --> a4[1.04 EtherChannel]
  end
  A --> B
  subgraph B[Adressage et routage]
    direction LR
    b1[1.05 statique] --> b2[1.06 OSPF] --> b3[1.07 services IP] --> b4[1.08 NAT]
  end
  B --> NC1{{NetCorp 01}} --> C
  subgraph C[Sécurité et redondance]
    direction LR
    c1[1.09 ACL] --> c2[1.10 AAA] --> c3[1.11 sécurité L2] --> c4[1.12 IPv6] --> c5[1.13 HSRP]
  end
  C --> NC2{{NetCorp 02}} --> D
  subgraph D[Services et gestion]
    direction LR
    d1[1.14 VPN] --> d2[1.15 DNS] --> d3[1.16 supervision] --> d4[1.17 téléphonie] --> d5[1.18 Wi-Fi] --> d5b[1.26 RF et 802.11]
    d5b --> d6[1.19 virtualisation] --> d7[1.20 automatisation] --> d8[1.21 IA]
  end
  D --> E
  subgraph E[Dépannage et examen]
    direction LR
    e1[1.22 dépannage L2] --> e0[1.25 réflexes] --> e2[1.23 tickets] --> e3[1.24 examen blanc]
  end
  E --> M1{{Métier M.01, M.03}} --> T2([Tome 2])
```

## Labs disponibles

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [1.01](1.01-vlans-trunks/) | [VLAN, trunks 802.1Q et CDP/LLDP](1.01-vlans-trunks/) | ★☆☆☆☆ | 1 h 30 | CCNA 2.1.b, CCNA 2.2.a, CCNA 2.3 |
| [1.02](1.02-inter-vlan/) | [Routage inter-VLAN : router-on-a-stick puis switch L3](1.02-inter-vlan/) | ★☆☆☆☆ | 1 h 30 | CCNA 2.1.a, CCNA 2.1.d, CCNA 3.1 |
| [1.03](1.03-rapid-pvst/) | [Spanning Tree : Rapid PVST+ et protections](1.03-rapid-pvst/) | ★★☆☆☆ | 2 h | CCNA 2.5.a, CCNA 2.5.b, CCNA 2.5.c, CCNA 2.5.d |
| [1.04](1.04-etherchannel/) | [EtherChannel : LACP, PAgP et statique, en L2 et en L3](1.04-etherchannel/) | ★★☆☆☆ | 1 h 30 | CCNA 2.1.a, CCNA 2.1.c |
| [1.05](1.05-adressage-statique/) | [Adressage IPv4/IPv6 et routage statique](1.05-adressage-statique/) | ★★☆☆☆ | 2 h 30 | CCNA 1.3, CCNA 1.4, CCNA 3.1, CCNA 3.2 |
| [1.06](1.06-ospfv2/) | [OSPFv2 en zone unique](1.06-ospfv2/) | ★★☆☆☆ | 2 h | CCNA 3.1, CCNA 3.3.a, CCNA 3.3.b, CCNA 3.3.c, CCNA 3.3.d |
| [1.07](1.07-services-ip/) | [Services IP : DHCP et relais, DNS, NTP, Syslog](1.07-services-ip/) | ★★☆☆☆ | 2 h | CCNA 1.7, CCNA 4.4, CCNA 5.6 |
| [1.08](1.08-nat-pat/) | [NAT statique, NAT dynamique et PAT](1.08-nat-pat/) | ★★☆☆☆ | 1 h 30 | CCNA 4.3 |
| [1.09](1.09-acl/) | [Listes de contrôle d'accès IPv4](1.09-acl/) | ★★☆☆☆ | 2 h 30 | CCNA 4.6 |
| [1.10](1.10-aaa-radius/) | [Accès sécurisé : SSH, AAA local et RADIUS](1.10-aaa-radius/) | ★★★☆☆ | 3 h | CCNA 4.1, CCNA 4.2 |
| [1.11](1.11-securite-l2/) | [Sécurité L2 : DHCP snooping, DAI et port-security](1.11-securite-l2/) | ★★☆☆☆ | 2 h 30 | CCNA 4.7 |
| [1.12](1.12-ipv6/) | [IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3](1.12-ipv6/) | ★★★☆☆ | 3 h | CCNA 1.4, CCNA 3.1, CCNA 1.7 |
| [1.13](1.13-hsrp-vrrp/) | [Redondance de passerelle : HSRP et VRRP](1.13-hsrp-vrrp/) | ★★★☆☆ | 2 h 30 | CCNA 3.4 |
| [1.14](1.14-vpn-ipsec/) | [VPN IPsec site à site : crypto map et VTI](1.14-vpn-ipsec/) | ★★★☆☆ | 3 h | CCNA 4.5, CCNA 4.3 |
| [1.15](1.15-dns-bind9/) | [Un vrai serveur DNS : bind9](1.15-dns-bind9/) | ★★☆☆☆ | 2 h 30 | CCNA 4.4, CCNA 1.7 |
| [1.16](1.16-supervision/) | [Supervision : Syslog, SNMP et sauvegarde des configurations](1.16-supervision/) | ★★★☆☆ | 3 h | CCNA 5.6, CCNA 5.4, CCNA 4.2, ENARSI 4.2 |
| [1.17](1.17-ports-telephonie/) | [Ports d'extrémité et téléphonie IP](1.17-ports-telephonie/) | ★★☆☆☆ | 2 h | CCNA 2.2, CCNA 2.3, CCNA 1.7 |
| [1.18](1.18-sans-fil/) | [Réseaux sans fil : notions RF et contrôleur 9800-CL](1.18-sans-fil/) | ★★★☆☆ | 3 h | CCNA 1.5 |
| [1.19](1.19-virtualisation/) | [Virtualisation et conteneurs : VM, Docker et réseaux virtuels](1.19-virtualisation/) | ★★☆☆☆ | 2 h 30 | CCNA 1.2, ENCOR 2.1 |
| [1.20](1.20-automatisation/) | [Gestion du réseau : JSON, API REST et Ansible](1.20-automatisation/) | ★★★☆☆ | 3 h 30 | CCNA 5.3, CCNA 5.5 |
| [1.21](1.21-ia-ingenieur-reseau/) | [L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger](1.21-ia-ingenieur-reseau/) | ★★☆☆☆ | 2 h | CCNA 5.1, CCNA 5.2 |
| [1.22](1.22-depannage-l2/) | [Dépannage des interfaces et de la couche 2](1.22-depannage-l2/) | ★★☆☆☆ | 2 h | CCNA 2.4, CCNA 2.1, CCNA 4.7, CCNA 1.1, CCNA 1.6 |
| [1.23](1.23-tickets-ccna/) | [Tickets de dépannage CCNA](1.23-tickets-ccna/) | ★★★☆☆ | 3 h | CCNA 2.4, CCNA 3.3, CCNA 4.3, CCNA 4.6, CCNA 1.7 |
| [1.24](1.24-examen-blanc-ccna/) | [Examen blanc pratique CCNA : l'agence de Bordeaux](1.24-examen-blanc-ccna/) | ★★★☆☆ | 3 h | CCNA (tout le blueprint) |
| [1.25](1.25-reflexes-depannage/) | [Réflexes de dépannage : dix mini-pannes en cinq minutes](1.25-reflexes-depannage/) | ★★☆☆☆ | 1 h 30 | CCNA 2.4, CCNA 3.3, CCNA 4.3, CCNA 4.6, CCNA 1.7 |
| [1.26](1.26-principes-sans-fil/) | [Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux](1.26-principes-sans-fil/) | ★★☆☆☆ | 2 h 30 | CCNA 1.5, CCNA 1.1 |
<!-- labgen:catalog:end -->

## Et ensuite ?

Le tome se termine par deux labs de dépannage (1.22, 1.23) et un **examen blanc** chronométré (1.24). Si tu y obtiens 80 points, tu es prêt pour l'examen CCNA et pour un premier poste. La suite : le Tome 2 (CCNP Enterprise), voir la [feuille de route](../docs/roadmap.md#tome-2--ccnp-enterprise-encor-et-enarsi).
