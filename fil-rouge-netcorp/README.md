# Fil rouge · NetCorp

NetCorp est une entreprise fictive qui grandit au fil du workbook. Chaque étape est un **lab de synthèse** qui reprend le réseau là où l'étape précédente l'a laissé. Comme en entreprise, tu hérites de ta propre configuration, avec ses qualités et ses défauts.

- Chaque étape fournit la configuration de départ (la solution de l'étape précédente) : tu peux donc reprendre le fil à n'importe quelle étape.
- Chaque étape est notée sur 100 points, avec un cahier des charges, une recette et un livrable, comme une vraie mise en service.
- À partir de l'étape 9, NetCorp rencontre **TransitNet**, l'opérateur que tu construis dans les labs SP du Tome 3, qui lui fournit son WAN MPLS.

## L'histoire

| Étape | Titre | Ce qui change | À faire après | Statut |
|---|---|---|---|---|
| NC.01 | Le premier bureau de Lyon | 1 routeur, 3 switchs, VLAN, EtherChannel, Rapid PVST+, DHCP, PAT, NTP, Syslog, SSH | Lab 1.08 | ✅ Disponible |
| NC.02 | La croissance | Switchs de cœur L3 redondants, HSRP, OSPF interne, IPv6 en double pile, sécurité d'accès, plan de migration | Lab 1.13 | ✅ Disponible |
| NC.03 | Le siège | Second site, campus à trois niveaux, OSPF multizone, résumés, liaison inter-sites | Lab 2.09 | ✅ Disponible |
| NC.04 | Deux opérateurs | Second opérateur, AS et préfixe indépendant, BGP, DMZ, secours croisé entre sites | Lab 2.16 | ✅ Disponible |
| NC.05 | Les agences | Trois agences en DMVPN phase 3 protégé par IPsec, deux hubs, EIGRP redistribué dans OSPF ; pare-feu ASA devant la DMZ | Labs 2.21 et 3.03 | ✅ Disponible |
| NC.06 | La sécurisation | ISE : TACACS+ pour les administrateurs, 802.1X et MAB (Lyon fermé, Paris en surveillance) ; CoPP ; réseau invité en VRF | Lab 2.33 | ✅ Disponible |
| NC.07 | Le rachat | Société de Grenoble sous EIGRP en `10.1.0.0/16` comme Lyon : redistribution mutuelle filtrée et étiquetée, double NAT statique | Lab 2.10 | ✅ Disponible |
| NC.08 | Le datacenter | Fabric VXLAN EVPN à Paris, raccordée au campus en VRF-lite (OSPF, résumé étiqueté) ; supervision centralisée : Syslog et SNMPv3 | Lab 3.10 | ✅ Disponible |
| NC.09 | Le WAN opérateur | VPN MPLS de TransitNet entre Paris, Lyon et Bordeaux (eBGP, étanchéité, secours par la liaison louée et le DMVPN) ; étude de migration vers le SD-WAN | Lab 3.16 | ✅ Disponible |
| NC.10 | L'automatisation et l'épreuve finale | Plateforme NetBox, Ansible et supervision du WAN sur PAR-SUP1 ; épreuve de dépannage de style CCIE (cinq pannes, deux heures) | Lab 3.26 | ✅ Disponible |

## Le parcours en un schéma

Les dix étapes s'intercalent dans les tomes : chaque flèche pointillée indique le lab après lequel l'étape se fait.

```mermaid
flowchart LR
    subgraph T1["Tome 1 · CCNA"]
        a1[1.08 NAT] -.-> N1([NC.01 Lyon])
        a2[1.13 HSRP] -.-> N2([NC.02 Croissance])
    end
    subgraph T2["Tome 2 · CCNP"]
        b1[2.09 EIGRP] -.-> N3([NC.03 Siège])
        b2[2.10 Redistribution] -.-> N7([NC.07 Rachat])
        b3[2.16 BGP double] -.-> N4([NC.04 Deux opérateurs])
        b4[2.21 DMVPN + 3.03] -.-> N5([NC.05 Agences])
        b5[2.33 Segmentation] -.-> N6([NC.06 Sécurisation])
    end
    subgraph T3["Tome 3 · CCIE et au-delà"]
        c1[3.10 VXLAN EVPN] -.-> N8([NC.08 Datacenter])
        c2[3.16 MPLS L3VPN] -.-> N9([NC.09 WAN opérateur])
        c3[3.26 Supervision] -.-> N10([NC.10 Automatisation et épreuve finale])
    end
    N1 --> N2 --> N3 --> N4 --> N5 --> N6 --> N7 --> N8 --> N9 --> N10
```

L'ordre des étapes suit l'histoire de l'entreprise, pas strictement celui des labs : NC.07 (rachat, redistribution) se prépare avec le lab 2.10 mais se joue après NC.06, une fois le réseau sécurisé.

## Conventions propres à NetCorp

- **Nommage** : `<SITE>-<RÔLE><n°>`, par exemple `LYO-RTR1`, `LYO-SW2` ou `PAR-CORE1`. Codes de site : LYO (Lyon), PAR (Paris, siège à partir de l'étape 3), agences BDX, LIL, NTE.
- **Adressage** : `10.<site>.<vlan>.0/24` (Lyon = 1, Paris = 2…), passerelle `.254`. Loopbacks en `10.<site>.255.<n>/32`.
- **VLAN** : 10 ADMIN, 20 USERS, 30 SERVEURS, 40 VOIX (à partir de l'étape 2), 50 INVITES (à partir de l'étape 6), 99 MGMT, 666 PARKING, 999 NATIF.
- **Agences** (à partir de l'étape 5) : sites 11 (Bordeaux), 12 (Lille) et 13 (Nantes), dans `10.8.0.0/13` ; DMVPN en `10.0.100.0/24`.
- **Datacenter** (à partir de l'étape 8) : `10.2.96.0/19` (VLAN 100 SUPERVISION, 110 APPS, 120 BDD), fabric en AS 65020, underlay `10.2.248.0/23`, VRF `PROD`.

## Catalogue

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [NC.01](netcorp-01-premier-bureau/) | [NetCorp 01 : le premier bureau de Lyon](netcorp-01-premier-bureau/) | ★★★☆☆ | 4 h | CCNA 2.x, CCNA 1.7, CCNA 4.1, CCNA 4.3, CCNA 5.6 |
| [NC.02](netcorp-02-la-croissance/) | [NetCorp 02 : la croissance](netcorp-02-la-croissance/) | ★★★★☆ | 6 h | CCNA 2.5, CCNA 3.3, CCNA 3.4, CCNA 1.4, CCNA 4.6, CCNA 4.7 |
| [NC.03](netcorp-03-le-siege/) | [NetCorp 03 : le siège de Paris](netcorp-03-le-siege/) | ★★★★☆ | 8 h | ENCOR 3.2.b, ENCOR 3.3.c, ENCOR 1.1.a, ENCOR 4.4, ENARSI 1.10 |
| [NC.04](netcorp-04-deux-operateurs/) | [NetCorp 04 : deux opérateurs](netcorp-04-deux-operateurs/) | ★★★★☆ | 8 h | ENARSI 1.11, ENARSI 1.8, ENCOR 3.2.c, CCIE EI 1.5 |
| [NC.05](netcorp-05-les-agences/) | [NetCorp 05 : les agences](netcorp-05-les-agences/) | ★★★★☆ | 8 h | ENARSI 2.3, ENARSI 1.2, ENCOR 2.2.b, CCIE EI 3.3 |
| [NC.06](netcorp-06-la-securisation/) | [NetCorp 06 : la sécurisation](netcorp-06-la-securisation/) | ★★★★☆ | 8 h | ENCOR 5.1.b, ENCOR 5.2.b, ENCOR 2.2.a, ENCOR 5.4.b, CCIE EI 4.1 |
| [NC.07](netcorp-07-le-rachat/) | [NetCorp 07 : le rachat](netcorp-07-le-rachat/) | ★★★★☆ | 8 h | ENARSI 1.2, ENARSI 1.4, ENARSI 1.1, ENCOR 3.3.b, CCIE EI 1.2 |
| [NC.08](netcorp-08-le-datacenter/) | [NetCorp 08 : le datacenter](netcorp-08-le-datacenter/) | ★★★★★ | 8 h | ENCOR 2.3.b, ENCOR 2.2.a, ENARSI 1.2, ENCOR 4.1, Hors CCIE EI · data center (DCCOR) |
| [NC.09](netcorp-09-le-wan-operateur/) | [NetCorp 09 : le WAN opérateur](netcorp-09-le-wan-operateur/) | ★★★★★ | 8 h | CCIE EI 3.2, ENARSI 1.2, ENARSI 1.11, CCIE EI 1.5, CCIE EI 2.1 |
| [NC.10](netcorp-10-l-automatisation/) | [NetCorp 10 : l'automatisation et l'épreuve finale](netcorp-10-l-automatisation/) | ★★★★★ | 8 h | ENCOR 6.7, ENCOR 4.1, CCIE EI 5.3, CCIE EI 1.5, CCIE EI 3.2 |
<!-- labgen:catalog:end -->
