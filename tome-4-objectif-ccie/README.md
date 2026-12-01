# Tome 4 · Objectif CCIE

Ce dernier tome prépare directement l'épreuve pratique du **CCIE Enterprise Infrastructure v1.1**. Il ne présente plus de technologies nouvelles : il les pousse jusqu'à leurs interactions, leurs cas limites et leurs pannes, sous la contrainte du temps.

## L'épreuve, en deux mots

L'examen dure huit heures et compte deux modules :

- **Module 1, Design** (3 h) : un scénario d'entreprise présenté par des documents (courriels, schémas, exigences), et des questions de conception à choix, à classer ou à compléter, sans accès aux équipements. On ne peut pas revenir en arrière.
- **Module 2, Deploy, Operate and Optimize** (5 h) : configuration et dépannage sur un réseau virtuel, avec des contraintes (« sans route statique », « sans modifier tel équipement ») ; une partie peut demander de l'automatisation (Python, API).

La note est globale, avec un seuil minimal dans chaque module.

## Comment travailler ce tome

1. **Approfondissements (4.01 à 4.10)** : une technologie à la fois, avec ses interactions et ses pièges. Chaque lab s'ouvre sur un état initial qui fonctionne mal, puis demande des modifications sous contraintes. Fais-les sans regarder la solution, avec un chronomètre.
2. **Conception (4.11 à 4.14)** : des études de cas sur papier (4.11, 4.14) et des opérations réelles sans coupure (4.12, 4.13). Rédige tes réponses avant de lire la solution : la justification compte autant que le choix.
3. **Dépannage (4.15 à 4.17)** : trois sessions de dix pannes sur la même topologie de type CCIE, **Helios**, à résoudre en deux heures chacune.
4. **Examens blancs (4.18 à 4.21)** : un module 1 complet, deux parties de module 2 sur Helios, puis l'examen complet de huit heures.
5. **Compléments du blueprint (4.22 et suivants)** : des labs ajoutés après coup pour les points de l'épreuve que les approfondissements ne couvraient pas assez (multicast de couche 2 et IPv6, PIM bidirectionnel…). Fais-les **après 4.10 et avant les examens blancs** : leur numéro ne reflète que leur date d'ajout.

Helios, l'entreprise des labs 4.15 à 4.21, est décrite une fois pour toutes dans [la description d'Helios](helios.md) : sites, plan d'adressage, conception couche par couche. Son architecture est celle que l'[atelier de conception 4.11](4.11-atelier-conception/) fait dessiner.

Règles générales, sauf mention contraire dans l'énoncé : pas de route statique, pas de route par défaut ajoutée à la main, pas de modification des équipements marqués « hors périmètre », et tout ce qui est demandé doit survivre à un rechargement (`write memory`).

Budget : les approfondissements tiennent en 3 à 6 Go de RAM (routeurs et switchs IOL) ; la topologie Helios (dépannage et examens blancs) demande environ 9,5 Go. Les labs 4.11, 4.14 et 4.18 sont des études sur papier.

Avant de commencer : la [méthode de travail](../docs/methode.md) (prévoir, faire sans solution, vérifier, noter, refaire), la [banque de questions](../docs/banque-questions.md) pour réviser à voix haute et l'[index par blueprint](../docs/index-blueprint.md) pour cibler un point d'examen.

## Le parcours en un schéma

```mermaid
flowchart LR
  T23([Tomes 2 et 3]) --> A
  subgraph A[Approfondissements]
    direction LR
    a1[4.01 OSPF] --> a2[4.02 EIGRP] --> a3[4.03 BGP] --> a4[4.04 redistribution] --> a5[4.05 multicast] --> a6[4.22 multicast L2, bidir, IPv6]
    a6 --> a7[4.06 IPv6] --> a8[4.07 QoS] --> a9[4.08 DMVPN] --> a10[4.09 commutation] --> a11[4.10 sécurité]
  end
  A --> B
  subgraph B[Conception]
    direction LR
    b1[4.11 atelier Helios] --> b2[4.12 migration] --> b3[4.13 haute disponibilité] --> b4[4.14 SD-WAN]
  end
  B --> C
  subgraph C[Dépannage Helios, 2 h chacun]
    direction LR
    c1[4.15] --> c2[4.16] --> c3[4.17]
  end
  C --> D
  subgraph D[Examens blancs]
    direction LR
    d1[4.18 Design 3 h] --> d2[4.19 Deploy 1] --> d3[4.20 Deploy 2] --> d4[4.21 complet 8 h]
  end
  D --> M5{{Métier M.05}}
```

## Labs disponibles

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [4.01](4.01-ospf-profondeur/) | [OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage](4.01-ospf-profondeur/) | ★★★★★ | 4 h 30 | CCIE EI 1.4, ENARSI 1.10 |
| [4.02](4.02-eigrp-profondeur/) | [EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](4.02-eigrp-profondeur/) | ★★★★★ | 4 h 30 | CCIE EI 1.3, ENARSI 1.9, ENARSI 1.1 |
| [4.03](4.03-bgp-profondeur/) | [BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs](4.03-bgp-profondeur/) | ★★★★★ | 5 h 30 | CCIE EI 1.5, ENARSI 1.11, ENARSI 1.2 |
| [4.04](4.04-redistribution-multipoint/) | [Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](4.04-redistribution-multipoint/) | ★★★★★ | 4 h | CCIE EI 1.2, ENARSI 1.2, ENARSI 1.3 |
| [4.05](4.05-multicast-avance/) | [Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines](4.05-multicast-avance/) | ★★★★★ | 5 h | CCIE EI 1.6, ENCOR 3.3.d |
| [4.06](4.06-ipv6-bout-en-bout/) | [IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](4.06-ipv6-bout-en-bout/) | ★★★★★ | 4 h | ENARSI 1.10.a, ENCOR 3.3, CCIE EI 4.5, CCIE EI 4.2, CCIE EI 1.4 |
| [4.07](4.07-qos-bout-en-bout/) | [QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA](4.07-qos-bout-en-bout/) | ★★★★★ | 4 h | CCIE EI 4.4, ENCOR 1.4 |
| [4.08](4.08-dmvpn-double-hub-fvrf/) | [DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](4.08-dmvpn-double-hub-fvrf/) | ★★★★★ | 5 h | CCIE EI 3.3, ENARSI 2.3 |
| [4.09](4.09-commutation-mst-pvst/) | [Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections](4.09-commutation-mst-pvst/) | ★★★★★ | 4 h 30 | CCIE EI 1.1, ENCOR 3.1.b, ENCOR 3.1.c |
| [4.10](4.10-securite-infrastructure/) | [Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](4.10-securite-infrastructure/) | ★★★★★ | 5 h 30 | CCIE EI 4.1, CCIE EI 4.2, ENCOR 5.1, ENARSI 3.1, ENARSI 3.3 |
| [4.11](4.11-atelier-conception/) | [Atelier de conception : du besoin à l'architecture (Helios)](4.11-atelier-conception/) | ★★★★★ | 4 h | CCIE EI 1.1, CCIE EI 2.1, CCIE EI 3.2, ENCOR 1.1 |
| [4.12](4.12-migration-sans-coupure/) | [Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](4.12-migration-sans-coupure/) | ★★★★★ | 4 h | CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, ENARSI 1.2 |
| [4.13](4.13-haute-disponibilite-convergence/) | [Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](4.13-haute-disponibilite-convergence/) | ★★★★★ | 4 h | CCIE EI 1.4, CCIE EI 1.5, CCIE EI 4.5, ENARSI 1.10, ENCOR 3.3.c |
| [4.14](4.14-conception-sdwan/) | [Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](4.14-conception-sdwan/) | ★★★★★ | 4 h | CCIE EI 2.1, CCIE EI 2.2, ENCOR 1.2 |
| [4.15](4.15-depannage-1/) | [Session de dépannage 1 (Helios) : campus, OSPF et agences](4.15-depannage-1/) | ★★★★★ | 2 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.2, CCIE EI 3.3, CCIE EI 1.6, ENARSI 1.1 |
| [4.16](4.16-depannage-2/) | [Session de dépannage 2 (Helios) : Internet, MPLS et services](4.16-depannage-2/) | ★★★★★ | 2 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.2, CCIE EI 3.3, CCIE EI 1.6, ENARSI 1.1 |
| [4.17](4.17-depannage-3/) | [Session de dépannage 3 (Helios) : pannes croisées](4.17-depannage-3/) | ★★★★★ | 2 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.2, CCIE EI 3.3, CCIE EI 1.6, ENARSI 1.1 |
| [4.18](4.18-examen-blanc-design/) | [Examen blanc : module Design (3 h) · le groupe Altis](4.18-examen-blanc-design/) | ★★★★★ | 3 h | CCIE EI 1.1, CCIE EI 1.5, CCIE EI 2.1, CCIE EI 3.2, CCIE EI 4.4, CCIE EI 4.1 |
| [4.19](4.19-examen-blanc-deploy-1/) | [Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP](4.19-examen-blanc-deploy-1/) | ★★★★★ | 2 h 30 | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.3, CCIE EI 1.6, CCIE EI 4.5, CCIE EI 4.1 |
| [4.20](4.20-examen-blanc-deploy-2/) | [Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services](4.20-examen-blanc-deploy-2/) | ★★★★★ | 2 h 30 | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.3, CCIE EI 1.6, CCIE EI 4.5, CCIE EI 4.1 |
| [4.21](4.21-examen-blanc-complet/) | [Examen blanc complet (8 h) : Design, Deploy et Operate (Helios)](4.21-examen-blanc-complet/) | ★★★★★ | 8 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.3, CCIE EI 1.6, CCIE EI 4.5, CCIE EI 4.1 |
| [4.22](4.22-multicast-l2-bidir-ipv6/) | [Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6](4.22-multicast-l2-bidir-ipv6/) | ★★★★★ | 4 h | CCIE EI 1.6, CCIE EI 1.2.b, ENCOR 3.3.d |
<!-- labgen:catalog:end -->
