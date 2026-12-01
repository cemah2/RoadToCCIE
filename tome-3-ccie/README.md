# Tome 3 · CCIE Enterprise Infrastructure et technologies voisines

Ce tome prépare au **CCIE Enterprise Infrastructure v1.1** et ouvre sur ce qu'un ingénieur réseau rencontre en entreprise en dehors des examens Cisco : pare-feu de plusieurs constructeurs (ASA, FortiGate), centre de données (NX-OS, VXLAN EVPN), SD-WAN, réseau d'opérateur (MPLS, Segment Routing) et automatisation à l'échelle (NetBox, intégration continue, télémétrie).

## Comment travailler ce tome

1. Les blocs sont indépendants : tu peux commencer par celui dont tu as besoin au travail. Dans un bloc, fais les labs dans l'ordre.
2. Les étapes du [fil rouge NetCorp](../fil-rouge-netcorp/) reprennent ici : NC.05 après le lab 3.03, puis NC.06 et NC.07 ; NC.08 après le lab 3.10, NC.09 après le lab 3.16, NC.10 après le lab 3.26.
3. Les énoncés donnent moins d'indices : comme au CCIE, c'est à toi de trouver la commande de vérification qui prouve qu'une exigence est remplie.

Licences : le FortiGate tourne en licence d'essai gratuite, très limitée (3 interfaces, 3 politiques, 3 routes, DES) ; lis [FortiGate-VM en licence d'essai](../docs/fortigate-essai.md) avant le lab 3.03. L'ASAv sans licence est limité en débit, ce qui ne gêne pas les labs.

Budget : les pare-feu demandent 2 à 4 Go chacun, les labs de centre de données 8 à 16 Go par Nexus 9000v, et le SD-WAN complet 24 Go ou plus (budget « L » de [l'installation](../docs/installation-eve.md)).

Avant de commencer : la [méthode de travail](../docs/methode.md) (prévoir, faire sans solution, vérifier, noter, refaire), la [banque de questions](../docs/banque-questions.md) pour réviser à voix haute et l'[index par blueprint](../docs/index-blueprint.md) pour cibler un point d'examen.

## Le parcours en un schéma

Les blocs sont indépendants ; les flèches vers NetCorp indiquent quand reprendre le fil rouge.

```mermaid
flowchart LR
  subgraph A[Pare-feu et interopérabilité]
    direction LR
    a1[3.01 ASAv] --> a2[3.02 ASAv HA] --> a3[3.03 FortiGate] --> a4[3.04 FortiGate SD-WAN] --> a5[3.05 interop]
  end
  a3 --> NC5{{NetCorp 05}}
  subgraph B[Centre de données]
    direction LR
    b1[3.06 vPC] --> b2[3.07 NX-OS] --> b3[3.08 VXLAN] --> b4[3.09 EVPN] --> b5[3.10 multi-locataire]
  end
  b5 --> NC8{{NetCorp 08}}
  subgraph C[SD-WAN]
    direction LR
    c1[3.11 contrôleurs] --> c2[3.12 WAN Edges] --> c3[3.13 politiques] --> c4[3.14 groupes, DIA, QoS, API]
  end
  subgraph D[Opérateur]
    direction LR
    d1[3.15 IS-IS, LDP] --> d2[3.16 L3VPN] --> d3[3.17 L3VPN avancé] --> d4[3.18 L2VPN] --> d5[3.19 SR, TI-LFA] --> d6[3.20 BGP opérateur]
  end
  d2 --> NC9{{NetCorp 09}}
  subgraph E[Automatisation et supervision]
    direction LR
    e1[3.21 NetBox] --> e2[3.22 Ansible, NetBox] --> e3[3.23 CI] --> e4[3.24 télémétrie] --> e5[3.25 NETCONF à l'échelle] --> e6[3.26 LibreNMS]
  end
  e6 --> NC10{{NetCorp 10}}
  F[3.27 campus fabric]
```

## Labs disponibles

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [3.01](3.01-asav-nat-politiques/) | [ASAv : interfaces, niveaux de sécurité, NAT et politiques](3.01-asav-nat-politiques/) | ★★★★☆ | 4 h | Hors CCIE EI · sécurité périmétrique |
| [3.02](3.02-asav-vpn-ha/) | [ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](3.02-asav-vpn-ha/) | ★★★★☆ | 4 h | Hors CCIE EI · sécurité périmétrique |
| [3.03](3.03-fortigate-politiques-vpn/) | [FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](3.03-fortigate-politiques-vpn/) | ★★★★☆ | 4 h | Hors CCIE EI · sécurité périmétrique |
| [3.04](3.04-fortigate-sdwan-profils/) | [FortiGate : SD-WAN à deux opérateurs et profils de sécurité](3.04-fortigate-sdwan-profils/) | ★★★★☆ | 4 h | Hors CCIE EI · SD-WAN et sécurité Fortinet |
| [3.05](3.05-interop-ipsec-bgp/) | [Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](3.05-interop-ipsec-bgp/) | ★★★★☆ | 4 h | CCIE EI 3.3, Hors CCIE EI · multi-constructeur |
| [3.06](3.06-nxos-vpc/) | [NX-OS : prise en main et vPC](3.06-nxos-vpc/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR) |
| [3.07](3.07-nxos-ospf-bgp/) | [NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](3.07-nxos-ospf-bgp/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR), ENCOR 1.1 |
| [3.08](3.08-vxlan-flood-learn/) | [VXLAN en flood and learn : multicast et réplication à la source](3.08-vxlan-flood-learn/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR), ENCOR 2.3.b |
| [3.09](3.09-vxlan-bgp-evpn/) | [VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](3.09-vxlan-bgp-evpn/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR), ENCOR 2.3.b |
| [3.10](3.10-fabric-multi-locataire/) | [Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](3.10-fabric-multi-locataire/) | ★★★★★ | 5 h | Hors CCIE EI · data center (DCCOR), ENCOR 2.3.b |
| [3.11](3.11-sdwan-controleurs/) | [SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle](3.11-sdwan-controleurs/) | ★★★★★ | 5 h | CCIE EI 2.1, CCIE EI 2.2, ENCOR 1.2 |
| [3.12](3.12-sdwan-wan-edges/) | [SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](3.12-sdwan-wan-edges/) | ★★★★★ | 5 h | CCIE EI 2.2, ENCOR 1.2 |
| [3.13](3.13-sdwan-politiques/) | [SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)](3.13-sdwan-politiques/) | ★★★★★ | 4 h | CCIE EI 2.2, ENCOR 1.2 |
| [3.14](3.14-sdwan-config-groups-dia-qos/) | [SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](3.14-sdwan-config-groups-dia-qos/) | ★★★★★ | 4 h | CCIE EI 2.2, ENCOR 1.2 |
| [3.15](3.15-mpls-isis-ldp/) | [Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE](3.15-mpls-isis-ldp/) | ★★★★☆ | 4 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR), ENARSI 2.1 |
| [3.16](3.16-mpls-l3vpn/) | [MPLS L3VPN : TransitNet ouvre ses services](3.16-mpls-l3vpn/) | ★★★★☆ | 5 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR), ENARSI 2.2 |
| [3.17](3.17-l3vpn-avance/) | [L3VPN avancé : hub and spoke, extranet et Internet en VRF](3.17-l3vpn-avance/) | ★★★★★ | 5 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR) |
| [3.18](3.18-l2vpn-vpws-evpn/) | [L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE](3.18-l2vpn-vpws-evpn/) | ★★★★★ | 4 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR) |
| [3.19](3.19-segment-routing-ti-lfa/) | [Segment Routing et TI-LFA sur le cœur de TransitNet](3.19-segment-routing-ti-lfa/) | ★★★★★ | 4 h | Hors CCIE EI · opérateur (SPCOR), CCIE EI 3.2 |
| [3.20](3.20-bgp-operateur/) | [BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI](3.20-bgp-operateur/) | ★★★★★ | 5 h | CCIE EI 1.5, Hors CCIE EI · opérateur (SPCOR) |
| [3.21](3.21-netbox-source-de-verite/) | [NetBox, source de vérité du réseau](3.21-netbox-source-de-verite/) | ★★★★☆ | 4 h | ENCOR 6.7, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.22](3.22-ansible-netbox/) | [Ansible piloté par NetBox](3.22-ansible-netbox/) | ★★★★☆ | 4 h | ENCOR 6.7, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.23](3.23-ci-reseau/) | [Intégration continue réseau : Git, Batfish et pyATS](3.23-ci-reseau/) | ★★★★☆ | 4 h | ENCOR 6.7, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.24](3.24-telemetrie-gnmi/) | [Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana](3.24-telemetrie-gnmi/) | ★★★★☆ | 4 h | ENCOR 4.1, ENCOR 6.3, Hors CCIE EI · automatisation (ENAUTO), CCIE EI 5.3 |
| [3.25](3.25-netconf-restconf-echelle/) | [Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle](3.25-netconf-restconf-echelle/) | ★★★★★ | 4 h | ENCOR 6.2, ENCOR 6.4, ENCOR 6.5, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.26](3.26-supervision-librenms/) | [Supervision : LibreNMS, SNMPv3, Syslog et alertes](3.26-supervision-librenms/) | ★★★★☆ | 4 h | ENCOR 4.1, ENCOR 5.1.a, CCNA 4.4, ENARSI 4.2 |
| [3.27](3.27-campus-fabric-lisp-vxlan/) | [Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](3.27-campus-fabric-lisp-vxlan/) | ★★★★★ | 5 h | ENCOR 1.2, ENCOR 2.3.c, Hors CCIE EI · SD-Access (ENSDA), CCIE EI 2.1 |
<!-- labgen:catalog:end -->
