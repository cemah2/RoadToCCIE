# RoadToCCIE

**Un workbook de labs pratiques, du premier VLAN au CCIE Enterprise Infrastructure.**

Objectif : devenir un ingénieur réseau opérationnel. Les certifications Cisco (CCNA, CCNP Enterprise, CCIE EI) servent de colonne vertébrale, mais le workbook couvre aussi ce qu'on rencontre en entreprise : pare-feu Fortinet, serveurs RADIUS et TACACS+, Linux, supervision, automatisation, documentation et gestion du changement.

- 🧪 **Pratique avant tout** : chaque lab est un fichier EVE-NG prêt à importer, avec ses configurations initiales.
- 📈 **Progressif** : les premiers labs ciblent 1 à 3 technologies ; les derniers sont de grands scénarios multi-technologies.
- 🧵 **Un fil rouge** : [NetCorp](fil-rouge-netcorp/), une entreprise dont tu construis le réseau du premier bureau jusqu'au datacenter.
- 💼 **Un parcours métier** : [le cabinet Durand](parcours-metier/), pour ce qu'aucune certification n'évalue vraiment : documenter un réseau, mener un changement, traiter des tickets, passer un audit, préparer un entretien.
- 🗺️ **Des schémas partout**, générés à partir de la description de chaque lab.
- ✅ **Des solutions commentées** : configurations complètes, vérifications et réponses aux questions d'entretien.

> Les énoncés sont en français ; les commandes et les termes techniques restent en anglais, comme sur le terrain.

## Le parcours

| Tome | Contenu | Certification | Labs |
|---|---|---|---|
| [Tome 0 · Fondations](tome-0-fondations/) | EVE-NG, CLI IOS-XE, Wireshark, Linux | Prérequis | 4 / 4 |
| [Tome 1 · CCNA](tome-1-ccna/) | Commutation, routage, services IP, sécurité, automatisation | CCNA 200-301 v2.0 | 26 / 26 |
| [Tome 2 · CCNP Enterprise](tome-2-ccnp/) | OSPF, EIGRP, BGP, VPN, QoS, multicast, ISE, automatisation | ENCOR v1.2 + ENARSI | 42 / 42 |
| [Tome 3 · CCIE et au-delà](tome-3-ccie/) | FortiGate, ASA, data center VXLAN, SD-WAN, MPLS, supervision | CCIE EI v1.1 | 27 / 27 |
| [Tome 4 · Objectif CCIE](tome-4-objectif-ccie/) | Approfondissements, conception, dépannage, examens blancs | CCIE EI v1.1 | 22 / 22 |
| [Parcours Métier](parcours-metier/) | Documentation, changements, tickets, exploitation, entretiens | — | 5 / 5 |
| [Fil rouge NetCorp](fil-rouge-netcorp/) | 10 étapes de synthèse, notées sur 100 | Tous niveaux | 10 / 10 |

Le plan détaillé est dans la [feuille de route](docs/roadmap.md).

## Démarrage rapide

1. **Prépare ta plateforme** : EVE-NG Pro (ou Community pour les Tomes 0 et 1), avec les images listées dans [docs/installation-eve.md](docs/installation-eve.md) (et, en bas de cette page, les problèmes classiques et leurs remèdes).
2. **Lis les [conventions](docs/conventions.md)** : nommage, plan d'adressage, règles du jeu et légende des schémas.
3. **Importe un lab** : télécharge le fichier `eve/Lab-*.zip` du lab, puis dans EVE-NG **File manager › Import**.
4. **Suis l'énoncé** (`README.md` du lab), vérifie tes résultats, puis compare avec `SOLUTION.md`.

Commence par le [lab 0.01](tome-0-fondations/0.01-prise-en-main-eve/), même si tu connais déjà EVE-NG : il pose le réseau de management et le cycle de vie des configurations utilisés partout ensuite.

## Comment apprendre (et pas seulement faire)

Un lab fait solution ouverte ne s'apprend pas. La page [**Comment apprendre avec ce workbook**](docs/methode.md) décrit le cycle à suivre (prévoir, faire sans solution, vérifier, comparer, noter, refaire à l'aveugle), le rythme réaliste selon ta situation, les jalons et quoi faire quand on est bloqué. Les outils qui l'accompagnent :

| Outil | Usage |
|---|---|
| [Banque de questions](docs/banque-questions.md) | Les 663 questions d'entretien du workbook, réponses repliées ; export [Anki](docs/banque-questions.tsv) pour la révision espacée |
| [Index par blueprint](docs/index-blueprint.md) | Pour chaque point d'examen (CCNA, ENCOR, ENARSI, CCIE EI), les labs qui le travaillent : révision ciblée avant un examen |
| [Suivi de progression](docs/suivi-progression.md) et [journal de lab](docs/modeles/journal-de-lab.md) | À copier chez toi : ce qui est fait, ce qui est acquis, ce qu'il faut refaire |
| [Commandes de vérification](docs/commandes-de-verification.md) | Les `show` et `debug` qui comptent, par domaine, avec ce qu'il faut y regarder : à garder sous la main en dépannage |
| [Défis sans énoncé](docs/defis.md) | Douze reprises à l'aveugle chronométrées, avec un critère de réussite objectif : la preuve qu'une technologie est acquise |
| [Glossaire anglais-français](docs/glossaire.md) | Les termes qu'on lit en anglais dans la documentation et qu'on dit en français en réunion, avec le lab où chacun apparaît |
| [Fiches de révision](docs/fiches/README.md) | Trente fiches, une par technologie : l'essentiel, l'ordre de configuration, les valeurs par défaut, les `show` et leur lecture, le dépannage en cinq questions ; liées depuis chaque lab |
| **Pièges classiques** (dans chaque lab) | Les erreurs qui reviennent sur les technologies du lab, à lire avant de commencer ; source : [`tools/savoirs.yaml`](tools/savoirs.yaml) |
| [Messages de log](docs/messages-de-log.md) | Ce que dit la console quand ça casse (`%OSPF-4-ERRRCV`, `%SW_MATM-4-MACFLAP_NOTIF`…) : cause probable, commande à taper |
| [Pannes sur papier](docs/pannes-sur-papier.md) | Vingt diagnostics sur sorties `show`, sans lab, dix minutes chacun |
| [Carte des dépendances](docs/carte-des-dependances.md) | Qui suppose quoi, en schéma par tome et en table |
| `tools/revision.py aujourdhui` | Répétition espacée sur ta copie du suivi : les reprises dues aujourd'hui, d'après tes dates et tes notes A/B/C ; `durees` compare tes temps réels aux durées prévues |
| [Site web](https://cemah2.github.io/RoadToCCIE/) et PDF | Le workbook avec recherche plein texte (GitHub Pages, construit par `tools/site.py`) ; études papier, fiches et pannes sur papier en PDF (`tools/pdf.py`, artefact de l'intégration continue) |
| `tools/examen.py`, `tools/variante.py`, `tools/testbed.py` | Mode examen (chronomètre, solution sous scellé, rapport) ; variante renumérotée d'un lab ; inventaire `verif_lab` et testbed pyATS d'un lab |

## Comment est organisé un lab

```
tome-1-ccna/1.06-ospfv2/
├── README.md          énoncé : contexte, tâches, vérifications, indices, questions d'entretien
├── SOLUTION.md        correction commentée
├── topology.svg       schéma
├── lab.yaml           description du lab (source du schéma et du fichier EVE)
├── configs/initial/   configurations de départ (déjà intégrées au fichier EVE)
├── configs/solution/  configurations finales
└── eve/               fichier .unl et archive .zip à importer
```

Détails et générateur : [docs/format-des-labs.md](docs/format-des-labs.md).

## Matériel de référence

Le workbook est construit sur un serveur Xeon E-2378G (8 cœurs / 16 threads), 128 Go de RAM et NVMe, avec Proxmox VE et EVE-NG Pro 7.0. Les Tomes 0 et 1 tournent sur bien moins : les labs basés sur IOL demandent 2 à 6 Go de RAM. Chaque lab indique sa consommation estimée.

## Tous les labs disponibles

<!-- labgen:catalog:start -->
| Lab | Titre | Niveau | Durée | Certifications |
|---|---|---|---|---|
| [0.01](tome-0-fondations/0.01-prise-en-main-eve/) | [Prise en main d'EVE-NG et réseau de management](tome-0-fondations/0.01-prise-en-main-eve/) | ★☆☆☆☆ | 1 h 30 | CCNA 1.2, ENCOR 2.1 |
| [0.02](tome-0-fondations/0.02-cli-ios-xe/) | [La CLI Cisco IOS-XE](tome-0-fondations/0.02-cli-ios-xe/) | ★☆☆☆☆ | 2 h | CCNA 4.1, CCNA 2.4 |
| [0.03](tome-0-fondations/0.03-wireshark/) | [Analyser le trafic avec Wireshark](tome-0-fondations/0.03-wireshark/) | ★☆☆☆☆ | 1 h 30 | CCNA 2.4 |
| [0.04](tome-0-fondations/0.04-linux-reseau/) | [Linux pour l'ingénieur réseau](tome-0-fondations/0.04-linux-reseau/) | ★☆☆☆☆ | 2 h | CCNA 4.2, CCNA 2.4 |
| [1.01](tome-1-ccna/1.01-vlans-trunks/) | [VLAN, trunks 802.1Q et CDP/LLDP](tome-1-ccna/1.01-vlans-trunks/) | ★☆☆☆☆ | 1 h 30 | CCNA 2.1.b, CCNA 2.2.a, CCNA 2.3 |
| [1.02](tome-1-ccna/1.02-inter-vlan/) | [Routage inter-VLAN : router-on-a-stick puis switch L3](tome-1-ccna/1.02-inter-vlan/) | ★☆☆☆☆ | 1 h 30 | CCNA 2.1.a, CCNA 2.1.d, CCNA 3.1 |
| [1.03](tome-1-ccna/1.03-rapid-pvst/) | [Spanning Tree : Rapid PVST+ et protections](tome-1-ccna/1.03-rapid-pvst/) | ★★☆☆☆ | 2 h | CCNA 2.5.a, CCNA 2.5.b, CCNA 2.5.c, CCNA 2.5.d |
| [1.04](tome-1-ccna/1.04-etherchannel/) | [EtherChannel : LACP, PAgP et statique, en L2 et en L3](tome-1-ccna/1.04-etherchannel/) | ★★☆☆☆ | 1 h 30 | CCNA 2.1.a, CCNA 2.1.c |
| [1.05](tome-1-ccna/1.05-adressage-statique/) | [Adressage IPv4/IPv6 et routage statique](tome-1-ccna/1.05-adressage-statique/) | ★★☆☆☆ | 2 h 30 | CCNA 1.3, CCNA 1.4, CCNA 3.1, CCNA 3.2 |
| [1.06](tome-1-ccna/1.06-ospfv2/) | [OSPFv2 en zone unique](tome-1-ccna/1.06-ospfv2/) | ★★☆☆☆ | 2 h | CCNA 3.1, CCNA 3.3.a, CCNA 3.3.b, CCNA 3.3.c, CCNA 3.3.d |
| [1.07](tome-1-ccna/1.07-services-ip/) | [Services IP : DHCP et relais, DNS, NTP, Syslog](tome-1-ccna/1.07-services-ip/) | ★★☆☆☆ | 2 h | CCNA 1.7, CCNA 4.4, CCNA 5.6 |
| [1.08](tome-1-ccna/1.08-nat-pat/) | [NAT statique, NAT dynamique et PAT](tome-1-ccna/1.08-nat-pat/) | ★★☆☆☆ | 1 h 30 | CCNA 4.3 |
| [1.09](tome-1-ccna/1.09-acl/) | [Listes de contrôle d'accès IPv4](tome-1-ccna/1.09-acl/) | ★★☆☆☆ | 2 h 30 | CCNA 4.6 |
| [1.10](tome-1-ccna/1.10-aaa-radius/) | [Accès sécurisé : SSH, AAA local et RADIUS](tome-1-ccna/1.10-aaa-radius/) | ★★★☆☆ | 3 h | CCNA 4.1, CCNA 4.2 |
| [1.11](tome-1-ccna/1.11-securite-l2/) | [Sécurité L2 : DHCP snooping, DAI et port-security](tome-1-ccna/1.11-securite-l2/) | ★★☆☆☆ | 2 h 30 | CCNA 4.7 |
| [1.12](tome-1-ccna/1.12-ipv6/) | [IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3](tome-1-ccna/1.12-ipv6/) | ★★★☆☆ | 3 h | CCNA 1.4, CCNA 3.1, CCNA 1.7 |
| [1.13](tome-1-ccna/1.13-hsrp-vrrp/) | [Redondance de passerelle : HSRP et VRRP](tome-1-ccna/1.13-hsrp-vrrp/) | ★★★☆☆ | 2 h 30 | CCNA 3.4 |
| [1.14](tome-1-ccna/1.14-vpn-ipsec/) | [VPN IPsec site à site : crypto map et VTI](tome-1-ccna/1.14-vpn-ipsec/) | ★★★☆☆ | 3 h | CCNA 4.5, CCNA 4.3 |
| [1.15](tome-1-ccna/1.15-dns-bind9/) | [Un vrai serveur DNS : bind9](tome-1-ccna/1.15-dns-bind9/) | ★★☆☆☆ | 2 h 30 | CCNA 4.4, CCNA 1.7 |
| [1.16](tome-1-ccna/1.16-supervision/) | [Supervision : Syslog, SNMP et sauvegarde des configurations](tome-1-ccna/1.16-supervision/) | ★★★☆☆ | 3 h | CCNA 5.6, CCNA 5.4, CCNA 4.2, ENARSI 4.2 |
| [1.17](tome-1-ccna/1.17-ports-telephonie/) | [Ports d'extrémité et téléphonie IP](tome-1-ccna/1.17-ports-telephonie/) | ★★☆☆☆ | 2 h | CCNA 2.2, CCNA 2.3, CCNA 1.7 |
| [1.18](tome-1-ccna/1.18-sans-fil/) | [Réseaux sans fil : notions RF et contrôleur 9800-CL](tome-1-ccna/1.18-sans-fil/) | ★★★☆☆ | 3 h | CCNA 1.5 |
| [1.19](tome-1-ccna/1.19-virtualisation/) | [Virtualisation et conteneurs : VM, Docker et réseaux virtuels](tome-1-ccna/1.19-virtualisation/) | ★★☆☆☆ | 2 h 30 | CCNA 1.2, ENCOR 2.1 |
| [1.20](tome-1-ccna/1.20-automatisation/) | [Gestion du réseau : JSON, API REST et Ansible](tome-1-ccna/1.20-automatisation/) | ★★★☆☆ | 3 h 30 | CCNA 5.3, CCNA 5.5 |
| [1.21](tome-1-ccna/1.21-ia-ingenieur-reseau/) | [L'IA au service de l'ingénieur réseau : utiliser, vérifier, protéger](tome-1-ccna/1.21-ia-ingenieur-reseau/) | ★★☆☆☆ | 2 h | CCNA 5.1, CCNA 5.2 |
| [1.22](tome-1-ccna/1.22-depannage-l2/) | [Dépannage des interfaces et de la couche 2](tome-1-ccna/1.22-depannage-l2/) | ★★☆☆☆ | 2 h | CCNA 2.4, CCNA 2.1, CCNA 4.7, CCNA 1.1, CCNA 1.6 |
| [1.23](tome-1-ccna/1.23-tickets-ccna/) | [Tickets de dépannage CCNA](tome-1-ccna/1.23-tickets-ccna/) | ★★★☆☆ | 3 h | CCNA 2.4, CCNA 3.3, CCNA 4.3, CCNA 4.6, CCNA 1.7 |
| [1.24](tome-1-ccna/1.24-examen-blanc-ccna/) | [Examen blanc pratique CCNA : l'agence de Bordeaux](tome-1-ccna/1.24-examen-blanc-ccna/) | ★★★☆☆ | 3 h | CCNA (tout le blueprint) |
| [1.25](tome-1-ccna/1.25-reflexes-depannage/) | [Réflexes de dépannage : dix mini-pannes en cinq minutes](tome-1-ccna/1.25-reflexes-depannage/) | ★★☆☆☆ | 1 h 30 | CCNA 2.4, CCNA 3.3, CCNA 4.3, CCNA 4.6, CCNA 1.7 |
| [1.26](tome-1-ccna/1.26-principes-sans-fil/) | [Principes du sans-fil : RF, trames 802.11, sécurité WPA2/WPA3 et plan de canaux](tome-1-ccna/1.26-principes-sans-fil/) | ★★☆☆☆ | 2 h 30 | CCNA 1.5, CCNA 1.1 |
| [2.01](tome-2-ccnp/2.01-trunks-vtp/) | [Trunks et VTP : DTP, VTPv3 et VLAN étendus](tome-2-ccnp/2.01-trunks-vtp/) | ★★★☆☆ | 2 h 30 | ENCOR 3.1.a, CCIE EI 1.1.c |
| [2.02](tome-2-ccnp/2.02-mst/) | [MST : région, instances et interopérabilité avec Rapid PVST+](tome-2-ccnp/2.02-mst/) | ★★★☆☆ | 3 h | ENCOR 3.1.c, CCIE EI 1.1.e |
| [2.03](tome-2-ccnp/2.03-protections-stp/) | [Spanning tree : optimisation, protections et dépannage](tome-2-ccnp/2.03-protections-stp/) | ★★★☆☆ | 2 h 30 | ENCOR 3.1.c, CCIE EI 1.1.e |
| [2.04](tome-2-ccnp/2.04-campus-fhrp/) | [Campus : HSRP avec suivi IP SLA, VRRPv3 et GLBP](tome-2-ccnp/2.04-campus-fhrp/) | ★★★☆☆ | 3 h | ENCOR 3.3.c, ENCOR 1.1.b, ENCOR 4.4, CCIE EI 4.5.a, CCIE EI 4.5 |
| [2.05](tome-2-ccnp/2.05-ospf-multizone/) | [OSPF multizone : rôles des routeurs et types de LSA](tome-2-ccnp/2.05-ospf-multizone/) | ★★★☆☆ | 3 h | ENCOR 3.2.b, ENARSI 1.10, CCIE EI 1.4, ENARSI 1.5 |
| [2.06](tome-2-ccnp/2.06-ospf-zones-speciales/) | [OSPF : zones stub, totally stubby, NSSA et résumés](tome-2-ccnp/2.06-ospf-zones-speciales/) | ★★★☆☆ | 3 h | ENCOR 3.2.b, ENARSI 1.10.c, CCIE EI 1.4 |
| [2.07](tome-2-ccnp/2.07-ospf-securite-filtrage/) | [OSPF : lien virtuel, authentification et filtrage](tome-2-ccnp/2.07-ospf-securite-filtrage/) | ★★★★☆ | 3 h | ENCOR 3.2.b, ENARSI 1.10.b, ENARSI 1.10.c, CCIE EI 1.4 |
| [2.08](tome-2-ccnp/2.08-ospfv3-af/) | [OSPFv3 avec familles d'adresses (IPv4 et IPv6)](tome-2-ccnp/2.08-ospfv3-af/) | ★★★☆☆ | 2 h 30 | ENCOR 3.2.b, ENARSI 1.10.a, CCIE EI 1.4 |
| [2.09](tome-2-ccnp/2.09-eigrp/) | [EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés](tome-2-ccnp/2.09-eigrp/) | ★★★☆☆ | 3 h | ENCOR 3.2.a, ENARSI 1.9, CCIE EI 1.3, ENARSI 1.5 |
| [2.10](tome-2-ccnp/2.10-redistribution/) | [Redistribution mutuelle et contrôle des routes](tome-2-ccnp/2.10-redistribution/) | ★★★★☆ | 3 h | ENARSI 1.1, ENARSI 1.2, ENARSI 1.3, ENARSI 1.4, CCIE EI 1.2 |
| [2.11](tome-2-ccnp/2.11-pbr-ipsla/) | [Deux opérateurs : IP SLA, routes suivies, NAT par route map et PBR](tome-2-ccnp/2.11-pbr-ipsla/) | ★★★☆☆ | 3 h | ENCOR 3.2.d, ENCOR 4.4, ENCOR 3.3.b, ENARSI 1.6, CCIE EI 1.2.c, ENARSI 4.5, CCIE EI 4.6 |
| [2.12](tome-2-ccnp/2.12-vrf-lite/) | [VRF-Lite : tables de routage séparées et fuite de routes](tome-2-ccnp/2.12-vrf-lite/) | ★★★☆☆ | 2 h 30 | ENCOR 2.2.a, ENARSI 1.7, CCIE EI 1.2.d |
| [2.13](tome-2-ccnp/2.13-bgp-sessions/) | [BGP : sessions eBGP et iBGP](tome-2-ccnp/2.13-bgp-sessions/) | ★★★☆☆ | 3 h | ENCOR 3.2.c, ENARSI 1.11, CCIE EI 1.5 |
| [2.14](tome-2-ccnp/2.14-bgp-attributs/) | [BGP : attributs et choix du meilleur chemin](tome-2-ccnp/2.14-bgp-attributs/) | ★★★★☆ | 3 h | ENARSI 1.11, CCIE EI 1.5 |
| [2.15](tome-2-ccnp/2.15-bgp-filtrage/) | [BGP : filtrage, listes de préfixes, AS-path et communautés](tome-2-ccnp/2.15-bgp-filtrage/) | ★★★★☆ | 3 h | ENARSI 1.11, ENARSI 1.2, CCIE EI 1.5 |
| [2.16](tome-2-ccnp/2.16-bgp-double-raccordement/) | [BGP : double raccordement Internet en double pile](tome-2-ccnp/2.16-bgp-double-raccordement/) | ★★★★☆ | 4 h | ENARSI 1.11, ENARSI 1.8, CCIE EI 1.5 |
| [2.17](tome-2-ccnp/2.17-bgp-rr-ipv6/) | [BGP : réflecteurs de routes et MP-BGP IPv6](tome-2-ccnp/2.17-bgp-rr-ipv6/) | ★★★★☆ | 3 h | ENARSI 1.11, CCIE EI 1.5 |
| [2.18](tome-2-ccnp/2.18-nat-avancee/) | [NAT avancée : NAT dans les VRF et NAT64](tome-2-ccnp/2.18-nat-avancee/) | ★★★★☆ | 2 h 30 | ENCOR 3.3.b, ENARSI 1.7, CCIE EI 4.5 |
| [2.19](tome-2-ccnp/2.19-ipv6-avance/) | [IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4](tome-2-ccnp/2.19-ipv6-avance/) | ★★★☆☆ | 3 h | ENARSI 4.4, ENCOR 2.2.b, CCIE EI 4.5 |
| [2.20](tome-2-ccnp/2.20-gre/) | [Tunnels GRE : routage par-dessus, routage récursif et MTU](tome-2-ccnp/2.20-gre/) | ★★★☆☆ | 2 h | ENCOR 2.2.b, ENARSI 2.3, CCIE EI 3.1 |
| [2.21](tome-2-ccnp/2.21-dmvpn/) | [DMVPN : phases 1, 2 et 3, protégé par IPsec](tome-2-ccnp/2.21-dmvpn/) | ★★★★☆ | 4 h | ENARSI 2.3, ENCOR 2.2.b, CCIE EI 3.3 |
| [2.22](tome-2-ccnp/2.22-ipsec-flexvpn/) | [IPsec avancé : VTI, IKEv2 et FlexVPN](tome-2-ccnp/2.22-ipsec-flexvpn/) | ★★★★☆ | 3 h 30 | ENCOR 2.2.b |
| [2.23](tome-2-ccnp/2.23-depannage-vpn/) | [Dépannage des VPN : DMVPN, NHRP, IKEv2 et IPsec](tome-2-ccnp/2.23-depannage-vpn/) | ★★★★☆ | 3 h | ENARSI 2.3, ENCOR 2.2.b, CCIE EI 3.3 |
| [2.24](tome-2-ccnp/2.24-qos/) | [QoS : classification, marquage, files d'attente et lissage](tome-2-ccnp/2.24-qos/) | ★★★★☆ | 3 h 30 | ENCOR 1.4, CCIE EI 4.4 |
| [2.25](tome-2-ccnp/2.25-multicast/) | [Multicast : IGMP, PIM-SM, RPF et SSM](tome-2-ccnp/2.25-multicast/) | ★★★★☆ | 3 h | ENCOR 3.3.d, CCIE EI 1.6 |
| [2.26](tome-2-ccnp/2.26-span-netflow/) | [Observer le trafic : SPAN, RSPAN, ERSPAN, Flexible NetFlow et debug conditionnel](tome-2-ccnp/2.26-span-netflow/) | ★★★☆☆ | 3 h 30 | ENCOR 4.1, ENCOR 4.2, ENCOR 4.3, ENARSI 4.6, CCIE EI 4.7 |
| [2.27](tome-2-ccnp/2.27-gestion-securisee/) | [Gestion sécurisée : VRF de gestion, SSH, NTP authentifié, Syslog et SNMPv3 avancés](tome-2-ccnp/2.27-gestion-securisee/) | ★★★★☆ | 4 h | ENCOR 3.3.a, ENCOR 4.1, ENCOR 5.1.a, ENARSI 4.1, ENARSI 4.3, CCIE EI 4.3 |
| [2.28](tome-2-ccnp/2.28-aaa-tacacs-radius/) | [AAA avancé : TACACS+ et RADIUS avec des serveurs Linux](tome-2-ccnp/2.28-aaa-tacacs-radius/) | ★★★★☆ | 3 h 30 | ENCOR 5.1.b |
| [2.29](tome-2-ccnp/2.29-acl-urpf-copp/) | [Protéger l'infrastructure : ACL avancées, uRPF et CoPP](tome-2-ccnp/2.29-acl-urpf-copp/) | ★★★★☆ | 3 h 30 | ENCOR 5.2.a, ENCOR 5.2.b, ENARSI 3.2, ENARSI 3.3 |
| [2.30](tome-2-ccnp/2.30-ipv6-fhs/) | [IPv6 First Hop Security : RA Guard, DHCPv6 Guard et Source Guard](tome-2-ccnp/2.30-ipv6-fhs/) | ★★★★☆ | 3 h | ENARSI 3.4, CCIE EI 4.2 |
| [2.31](tome-2-ccnp/2.31-ise-premiers-pas/) | [Cisco ISE : déploiement et administration des équipements (TACACS+)](tome-2-ccnp/2.31-ise-premiers-pas/) | ★★★★☆ | 4 h (dont 1 h d'installation) | ENCOR 5.1.b |
| [2.32](tome-2-ccnp/2.32-dot1x-mab-ise/) | [Contrôle d'accès au réseau : 802.1X, MAB et VLAN dynamiques avec ISE](tome-2-ccnp/2.32-dot1x-mab-ise/) | ★★★★☆ | 4 h | ENCOR 5.1.b |
| [2.33](tome-2-ccnp/2.33-segmentation/) | [Segmentation : VRF-Lite, routeur de fusion et pare-feu à zones](tome-2-ccnp/2.33-segmentation/) | ★★★★☆ | 4 h | ENCOR 2.2.a, ENCOR 5.4 |
| [2.34](tome-2-ccnp/2.34-sans-fil-9800/) | [Sans-fil avancé : WPA3, itinérance entre contrôleurs, ancre invités et FlexConnect](tome-2-ccnp/2.34-sans-fil-9800/) | ★★★★☆ | 4 h | CCNP Wireless (hors ENCOR v1.2) |
| [2.35](tome-2-ccnp/2.35-architectures-cloud/) | [Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](tome-2-ccnp/2.35-architectures-cloud/) | ★★★☆☆ | 4 h (2 h de conception, 2 h de pratique) | ENCOR 1.1, ENCOR 1.2, ENCOR 1.3, ENCOR 4.5, ENCOR 2.2.b, ENARSI 4.7 |
| [2.36](tome-2-ccnp/2.36-lisp-vxlan/) | [Virtualisation du réseau : LISP et VXLAN](tome-2-ccnp/2.36-lisp-vxlan/) | ★★★★☆ | 3 h 30 | ENCOR 2.3.a, ENCOR 2.3.b, CCIE EI 2.1 |
| [2.37](tome-2-ccnp/2.37-python-netmiko/) | [Python et Netmiko : inventaire, sauvegarde, déploiement et conformité](tome-2-ccnp/2.37-python-netmiko/) | ★★★☆☆ | 4 h | ENCOR 6.1, ENCOR 6.2, ENCOR 6.7, CCIE EI 5.1 |
| [2.38](tome-2-ccnp/2.38-netconf-restconf-yang/) | [NETCONF, RESTCONF et YANG](tome-2-ccnp/2.38-netconf-restconf-yang/) | ★★★★☆ | 4 h | ENCOR 4.6, ENCOR 6.2, ENCOR 6.3, ENCOR 6.4, ENCOR 6.5, ENCOR 5.3, CCIE EI 5.3 |
| [2.39](tome-2-ccnp/2.39-ansible/) | [Ansible pour le réseau : inventaire, coffre-fort, modules de ressources et idempotence](tome-2-ccnp/2.39-ansible/) | ★★★☆☆ | 4 h | ENCOR 6.7 |
| [2.40](tome-2-ccnp/2.40-eem-guestshell-telemetrie/) | [Automatisation embarquée : EEM, Guest Shell et télémétrie](tome-2-ccnp/2.40-eem-guestshell-telemetrie/) | ★★★★☆ | 3 h 30 | ENCOR 6.6, ENARSI 4.3, CCIE EI 5.2 |
| [2.41](tome-2-ccnp/2.41-tickets-enarsi/) | [Tickets de dépannage ENARSI](tome-2-ccnp/2.41-tickets-enarsi/) | ★★★★☆ | 4 h | ENARSI 1.x, ENARSI 3.x, ENARSI 4.x |
| [2.42](tome-2-ccnp/2.42-examen-blanc-ccnp/) | [Examen blanc pratique CCNP : la clinique Saint-Éloi](tome-2-ccnp/2.42-examen-blanc-ccnp/) | ★★★★★ | 6 h | ENCOR v1.2, ENARSI v1.2 |
| [3.01](tome-3-ccie/3.01-asav-nat-politiques/) | [ASAv : interfaces, niveaux de sécurité, NAT et politiques](tome-3-ccie/3.01-asav-nat-politiques/) | ★★★★☆ | 4 h | Hors CCIE EI · sécurité périmétrique |
| [3.02](tome-3-ccie/3.02-asav-vpn-ha/) | [ASAv : VPN site à site IKEv2 et haute disponibilité (failover)](tome-3-ccie/3.02-asav-vpn-ha/) | ★★★★☆ | 4 h | Hors CCIE EI · sécurité périmétrique |
| [3.03](tome-3-ccie/3.03-fortigate-politiques-vpn/) | [FortiGate : politiques, NAT, publication et VPN IPsec vers IOS-XE](tome-3-ccie/3.03-fortigate-politiques-vpn/) | ★★★★☆ | 4 h | Hors CCIE EI · sécurité périmétrique |
| [3.04](tome-3-ccie/3.04-fortigate-sdwan-profils/) | [FortiGate : SD-WAN à deux opérateurs et profils de sécurité](tome-3-ccie/3.04-fortigate-sdwan-profils/) | ★★★★☆ | 4 h | Hors CCIE EI · SD-WAN et sécurité Fortinet |
| [3.05](tome-3-ccie/3.05-interop-ipsec-bgp/) | [Interopérabilité : IPsec et BGP entre Cisco, FortiGate et VyOS](tome-3-ccie/3.05-interop-ipsec-bgp/) | ★★★★☆ | 4 h | CCIE EI 3.3, Hors CCIE EI · multi-constructeur |
| [3.06](tome-3-ccie/3.06-nxos-vpc/) | [NX-OS : prise en main et vPC](tome-3-ccie/3.06-nxos-vpc/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR) |
| [3.07](tome-3-ccie/3.07-nxos-ospf-bgp/) | [NX-OS : fabric spine-leaf, OSPF, BFD et BGP en bordure](tome-3-ccie/3.07-nxos-ospf-bgp/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR), ENCOR 1.1 |
| [3.08](tome-3-ccie/3.08-vxlan-flood-learn/) | [VXLAN en flood and learn : multicast et réplication à la source](tome-3-ccie/3.08-vxlan-flood-learn/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR), ENCOR 2.3.b |
| [3.09](tome-3-ccie/3.09-vxlan-bgp-evpn/) | [VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast](tome-3-ccie/3.09-vxlan-bgp-evpn/) | ★★★★☆ | 4 h | Hors CCIE EI · data center (DCCOR), ENCOR 2.3.b |
| [3.10](tome-3-ccie/3.10-fabric-multi-locataire/) | [Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure](tome-3-ccie/3.10-fabric-multi-locataire/) | ★★★★★ | 5 h | Hors CCIE EI · data center (DCCOR), ENCOR 2.3.b |
| [3.11](tome-3-ccie/3.11-sdwan-controleurs/) | [SD-WAN Cisco : contrôleurs, autorité de certification et plan de contrôle](tome-3-ccie/3.11-sdwan-controleurs/) | ★★★★★ | 5 h | CCIE EI 2.1, CCIE EI 2.2, ENCOR 1.2 |
| [3.12](tome-3-ccie/3.12-sdwan-wan-edges/) | [SD-WAN Cisco : raccordement des WAN Edges (Catalyst 8000V)](tome-3-ccie/3.12-sdwan-wan-edges/) | ★★★★★ | 5 h | CCIE EI 2.2, ENCOR 1.2 |
| [3.13](tome-3-ccie/3.13-sdwan-politiques/) | [SD-WAN Cisco : politiques centralisées (contrôle, données, routage applicatif)](tome-3-ccie/3.13-sdwan-politiques/) | ★★★★★ | 4 h | CCIE EI 2.2, ENCOR 1.2 |
| [3.14](tome-3-ccie/3.14-sdwan-config-groups-dia-qos/) | [SD-WAN Cisco : groupes de configuration, accès Internet local et QoS](tome-3-ccie/3.14-sdwan-config-groups-dia-qos/) | ★★★★★ | 4 h | CCIE EI 2.2, ENCOR 1.2 |
| [3.15](tome-3-ccie/3.15-mpls-isis-ldp/) | [Cœur MPLS de TransitNet : IS-IS et LDP entre IOS XR et IOS-XE](tome-3-ccie/3.15-mpls-isis-ldp/) | ★★★★☆ | 4 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR), ENARSI 2.1 |
| [3.16](tome-3-ccie/3.16-mpls-l3vpn/) | [MPLS L3VPN : TransitNet ouvre ses services](tome-3-ccie/3.16-mpls-l3vpn/) | ★★★★☆ | 5 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR), ENARSI 2.2 |
| [3.17](tome-3-ccie/3.17-l3vpn-avance/) | [L3VPN avancé : hub and spoke, extranet et Internet en VRF](tome-3-ccie/3.17-l3vpn-avance/) | ★★★★★ | 5 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR) |
| [3.18](tome-3-ccie/3.18-l2vpn-vpws-evpn/) | [L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE](tome-3-ccie/3.18-l2vpn-vpws-evpn/) | ★★★★★ | 4 h | CCIE EI 3.2, Hors CCIE EI · opérateur (SPCOR) |
| [3.19](tome-3-ccie/3.19-segment-routing-ti-lfa/) | [Segment Routing et TI-LFA sur le cœur de TransitNet](tome-3-ccie/3.19-segment-routing-ti-lfa/) | ★★★★★ | 4 h | Hors CCIE EI · opérateur (SPCOR), CCIE EI 3.2 |
| [3.20](tome-3-ccie/3.20-bgp-operateur/) | [BGP opérateur : réflecteurs hiérarchiques, communautés et RPKI](tome-3-ccie/3.20-bgp-operateur/) | ★★★★★ | 5 h | CCIE EI 1.5, Hors CCIE EI · opérateur (SPCOR) |
| [3.21](tome-3-ccie/3.21-netbox-source-de-verite/) | [NetBox, source de vérité du réseau](tome-3-ccie/3.21-netbox-source-de-verite/) | ★★★★☆ | 4 h | ENCOR 6.7, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.22](tome-3-ccie/3.22-ansible-netbox/) | [Ansible piloté par NetBox](tome-3-ccie/3.22-ansible-netbox/) | ★★★★☆ | 4 h | ENCOR 6.7, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.23](tome-3-ccie/3.23-ci-reseau/) | [Intégration continue réseau : Git, Batfish et pyATS](tome-3-ccie/3.23-ci-reseau/) | ★★★★☆ | 4 h | ENCOR 6.7, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.24](tome-3-ccie/3.24-telemetrie-gnmi/) | [Télémétrie : gNMI, MDT, Telegraf, InfluxDB et Grafana](tome-3-ccie/3.24-telemetrie-gnmi/) | ★★★★☆ | 4 h | ENCOR 4.1, ENCOR 6.3, Hors CCIE EI · automatisation (ENAUTO), CCIE EI 5.3 |
| [3.25](tome-3-ccie/3.25-netconf-restconf-echelle/) | [Programmabilité à l'échelle : transactions NETCONF et RESTCONF en parallèle](tome-3-ccie/3.25-netconf-restconf-echelle/) | ★★★★★ | 4 h | ENCOR 6.2, ENCOR 6.4, ENCOR 6.5, Hors CCIE EI · automatisation (DEVCOR, ENAUTO) |
| [3.26](tome-3-ccie/3.26-supervision-librenms/) | [Supervision : LibreNMS, SNMPv3, Syslog et alertes](tome-3-ccie/3.26-supervision-librenms/) | ★★★★☆ | 4 h | ENCOR 4.1, ENCOR 5.1.a, CCNA 4.4, ENARSI 4.2 |
| [3.27](tome-3-ccie/3.27-campus-fabric-lisp-vxlan/) | [Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](tome-3-ccie/3.27-campus-fabric-lisp-vxlan/) | ★★★★★ | 5 h | ENCOR 1.2, ENCOR 2.3.c, Hors CCIE EI · SD-Access (ENSDA), CCIE EI 2.1 |
| [4.01](tome-4-objectif-ccie/4.01-ospf-profondeur/) | [OSPF en profondeur : NSSA, adresse de transfert, aires isolées et filtrage](tome-4-objectif-ccie/4.01-ospf-profondeur/) | ★★★★★ | 4 h 30 | CCIE EI 1.4, ENARSI 1.10 |
| [4.02](tome-4-objectif-ccie/4.02-eigrp-profondeur/) | [EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](tome-4-objectif-ccie/4.02-eigrp-profondeur/) | ★★★★★ | 4 h 30 | CCIE EI 1.3, ENARSI 1.9, ENARSI 1.1 |
| [4.03](tome-4-objectif-ccie/4.03-bgp-profondeur/) | [BGP en profondeur : confédération, local-as, communautés et politiques des opérateurs](tome-4-objectif-ccie/4.03-bgp-profondeur/) | ★★★★★ | 5 h 30 | CCIE EI 1.5, ENARSI 1.11, ENARSI 1.2 |
| [4.04](tome-4-objectif-ccie/4.04-redistribution-multipoint/) | [Redistribution multipoint : étiquettes, distances administratives et domaines imbriqués](tome-4-objectif-ccie/4.04-redistribution-multipoint/) | ★★★★★ | 4 h | CCIE EI 1.2, ENARSI 1.2, ENARSI 1.3 |
| [4.05](tome-4-objectif-ccie/4.05-multicast-avance/) | [Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines](tome-4-objectif-ccie/4.05-multicast-avance/) | ★★★★★ | 5 h | CCIE EI 1.6, ENCOR 3.3.d |
| [4.06](tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/) | [IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4](tome-4-objectif-ccie/4.06-ipv6-bout-en-bout/) | ★★★★★ | 4 h | ENARSI 1.10.a, ENCOR 3.3, CCIE EI 4.5, CCIE EI 4.2, CCIE EI 1.4 |
| [4.07](tome-4-objectif-ccie/4.07-qos-bout-en-bout/) | [QoS de bout en bout : frontière de confiance, marquage, QoS hiérarchique sur tunnel et mesure par IP SLA](tome-4-objectif-ccie/4.07-qos-bout-en-bout/) | ★★★★★ | 4 h | CCIE EI 4.4, ENCOR 1.4 |
| [4.08](tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/) | [DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3](tome-4-objectif-ccie/4.08-dmvpn-double-hub-fvrf/) | ★★★★★ | 5 h | CCIE EI 3.3, ENARSI 2.3 |
| [4.09](tome-4-objectif-ccie/4.09-commutation-mst-pvst/) | [Commutation en profondeur : région MST, frontière avec Rapid PVST+, EtherChannel et protections](tome-4-objectif-ccie/4.09-commutation-mst-pvst/) | ★★★★★ | 4 h 30 | CCIE EI 1.1, ENCOR 3.1.b, ENCOR 3.1.c |
| [4.10](tome-4-objectif-ccie/4.10-securite-infrastructure/) | [Sécurité de l'infrastructure en profondeur : couche 2, plan de gestion, CoPP, iACL et uRPF](tome-4-objectif-ccie/4.10-securite-infrastructure/) | ★★★★★ | 5 h 30 | CCIE EI 4.1, CCIE EI 4.2, ENCOR 5.1, ENARSI 3.1, ENARSI 3.3 |
| [4.11](tome-4-objectif-ccie/4.11-atelier-conception/) | [Atelier de conception : du besoin à l'architecture (Helios)](tome-4-objectif-ccie/4.11-atelier-conception/) | ★★★★★ | 4 h | CCIE EI 1.1, CCIE EI 2.1, CCIE EI 3.2, ENCOR 1.1 |
| [4.12](tome-4-objectif-ccie/4.12-migration-sans-coupure/) | [Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](tome-4-objectif-ccie/4.12-migration-sans-coupure/) | ★★★★★ | 4 h | CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, ENARSI 1.2 |
| [4.13](tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/) | [Haute disponibilité et convergence : HSRP rapide, BFD, LFA et BGP PIC](tome-4-objectif-ccie/4.13-haute-disponibilite-convergence/) | ★★★★★ | 4 h | CCIE EI 1.4, CCIE EI 1.5, CCIE EI 4.5, ENARSI 1.10, ENCOR 3.3.c |
| [4.14](tome-4-objectif-ccie/4.14-conception-sdwan/) | [Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](tome-4-objectif-ccie/4.14-conception-sdwan/) | ★★★★★ | 4 h | CCIE EI 2.1, CCIE EI 2.2, ENCOR 1.2 |
| [4.15](tome-4-objectif-ccie/4.15-depannage-1/) | [Session de dépannage 1 (Helios) : campus, OSPF et agences](tome-4-objectif-ccie/4.15-depannage-1/) | ★★★★★ | 2 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.2, CCIE EI 3.3, CCIE EI 1.6, ENARSI 1.1 |
| [4.16](tome-4-objectif-ccie/4.16-depannage-2/) | [Session de dépannage 2 (Helios) : Internet, MPLS et services](tome-4-objectif-ccie/4.16-depannage-2/) | ★★★★★ | 2 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.2, CCIE EI 3.3, CCIE EI 1.6, ENARSI 1.1 |
| [4.17](tome-4-objectif-ccie/4.17-depannage-3/) | [Session de dépannage 3 (Helios) : pannes croisées](tome-4-objectif-ccie/4.17-depannage-3/) | ★★★★★ | 2 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.2, CCIE EI 3.3, CCIE EI 1.6, ENARSI 1.1 |
| [4.18](tome-4-objectif-ccie/4.18-examen-blanc-design/) | [Examen blanc : module Design (3 h) · le groupe Altis](tome-4-objectif-ccie/4.18-examen-blanc-design/) | ★★★★★ | 3 h | CCIE EI 1.1, CCIE EI 1.5, CCIE EI 2.1, CCIE EI 3.2, CCIE EI 4.4, CCIE EI 4.1 |
| [4.19](tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) | [Examen blanc : Deploy, partie 1 (Helios) : campus, OSPF, DMVPN et EIGRP](tome-4-objectif-ccie/4.19-examen-blanc-deploy-1/) | ★★★★★ | 2 h 30 | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.3, CCIE EI 1.6, CCIE EI 4.5, CCIE EI 4.1 |
| [4.20](tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/) | [Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services](tome-4-objectif-ccie/4.20-examen-blanc-deploy-2/) | ★★★★★ | 2 h 30 | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.3, CCIE EI 1.6, CCIE EI 4.5, CCIE EI 4.1 |
| [4.21](tome-4-objectif-ccie/4.21-examen-blanc-complet/) | [Examen blanc complet (8 h) : Design, Deploy et Operate (Helios)](tome-4-objectif-ccie/4.21-examen-blanc-complet/) | ★★★★★ | 8 h | CCIE EI 1.1, CCIE EI 1.2, CCIE EI 1.3, CCIE EI 1.4, CCIE EI 1.5, CCIE EI 3.3, CCIE EI 1.6, CCIE EI 4.5, CCIE EI 4.1 |
| [4.22](tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/) | [Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6](tome-4-objectif-ccie/4.22-multicast-l2-bidir-ipv6/) | ★★★★★ | 4 h | CCIE EI 1.6, CCIE EI 1.2.b, ENCOR 3.3.d |
| [NC.01](fil-rouge-netcorp/netcorp-01-premier-bureau/) | [NetCorp 01 : le premier bureau de Lyon](fil-rouge-netcorp/netcorp-01-premier-bureau/) | ★★★☆☆ | 4 h | CCNA 2.x, CCNA 1.7, CCNA 4.1, CCNA 4.3, CCNA 5.6 |
| [NC.02](fil-rouge-netcorp/netcorp-02-la-croissance/) | [NetCorp 02 : la croissance](fil-rouge-netcorp/netcorp-02-la-croissance/) | ★★★★☆ | 6 h | CCNA 2.5, CCNA 3.3, CCNA 3.4, CCNA 1.4, CCNA 4.6, CCNA 4.7 |
| [NC.03](fil-rouge-netcorp/netcorp-03-le-siege/) | [NetCorp 03 : le siège de Paris](fil-rouge-netcorp/netcorp-03-le-siege/) | ★★★★☆ | 8 h | ENCOR 3.2.b, ENCOR 3.3.c, ENCOR 1.1.a, ENCOR 4.4, ENARSI 1.10 |
| [NC.04](fil-rouge-netcorp/netcorp-04-deux-operateurs/) | [NetCorp 04 : deux opérateurs](fil-rouge-netcorp/netcorp-04-deux-operateurs/) | ★★★★☆ | 8 h | ENARSI 1.11, ENARSI 1.8, ENCOR 3.2.c, CCIE EI 1.5 |
| [NC.05](fil-rouge-netcorp/netcorp-05-les-agences/) | [NetCorp 05 : les agences](fil-rouge-netcorp/netcorp-05-les-agences/) | ★★★★☆ | 8 h | ENARSI 2.3, ENARSI 1.2, ENCOR 2.2.b, CCIE EI 3.3 |
| [NC.06](fil-rouge-netcorp/netcorp-06-la-securisation/) | [NetCorp 06 : la sécurisation](fil-rouge-netcorp/netcorp-06-la-securisation/) | ★★★★☆ | 8 h | ENCOR 5.1.b, ENCOR 5.2.b, ENCOR 2.2.a, ENCOR 5.4.b, CCIE EI 4.1 |
| [NC.07](fil-rouge-netcorp/netcorp-07-le-rachat/) | [NetCorp 07 : le rachat](fil-rouge-netcorp/netcorp-07-le-rachat/) | ★★★★☆ | 8 h | ENARSI 1.2, ENARSI 1.4, ENARSI 1.1, ENCOR 3.3.b, CCIE EI 1.2 |
| [NC.08](fil-rouge-netcorp/netcorp-08-le-datacenter/) | [NetCorp 08 : le datacenter](fil-rouge-netcorp/netcorp-08-le-datacenter/) | ★★★★★ | 8 h | ENCOR 2.3.b, ENCOR 2.2.a, ENARSI 1.2, ENCOR 4.1, Hors CCIE EI · data center (DCCOR) |
| [NC.09](fil-rouge-netcorp/netcorp-09-le-wan-operateur/) | [NetCorp 09 : le WAN opérateur](fil-rouge-netcorp/netcorp-09-le-wan-operateur/) | ★★★★★ | 8 h | CCIE EI 3.2, ENARSI 1.2, ENARSI 1.11, CCIE EI 1.5, CCIE EI 2.1 |
| [NC.10](fil-rouge-netcorp/netcorp-10-l-automatisation/) | [NetCorp 10 : l'automatisation et l'épreuve finale](fil-rouge-netcorp/netcorp-10-l-automatisation/) | ★★★★★ | 8 h | ENCOR 6.7, ENCOR 4.1, CCIE EI 5.3, CCIE EI 1.5, CCIE EI 3.2 |
| [M.01](parcours-metier/m01-documenter-un-reseau/) | [Documenter un réseau : schémas, plans d'adressage, NetBox](parcours-metier/m01-documenter-un-reseau/) | ★★★☆☆ | 4 h | Métier : documentation, CCNA 2.3, ENCOR 6.7 |
| [M.02](parcours-metier/m02-gerer-un-changement/) | [Gérer un changement : MOP, fenêtre de maintenance, retour arrière](parcours-metier/m02-gerer-un-changement/) | ★★★★☆ | 4 h | Métier : gestion du changement, ENCOR 3.2.b, ENCOR 3.3.b, ENCOR 4.4, ENARSI 1.10 |
| [M.03](parcours-metier/m03-methodologie-depannage/) | [Méthodologie de dépannage et gestion des tickets](parcours-metier/m03-methodologie-depannage/) | ★★★★☆ | 3 h | Métier : support et tickets, ENCOR 3.1.a, ENCOR 4.1, ENARSI 3.2, ENARSI 4.4 |
| [M.04](parcours-metier/m04-exploitation-conformite/) | [Exploitation et conformité : sauvegardes, audits, durcissement](parcours-metier/m04-exploitation-conformite/) | ★★★★☆ | 4 h | Métier : exploitation, ENCOR 3.3.a, ENCOR 4.1, ENCOR 5.1.a, ENARSI 3.1 |
| [M.05](parcours-metier/m05-entretien-technique/) | [Préparer un entretien technique d'ingénieur réseau](parcours-metier/m05-entretien-technique/) | ★★★☆☆ | 3 h | Métier : entretien d'embauche |
<!-- labgen:catalog:end -->

## Avertissement

Projet personnel d'apprentissage, sans lien avec Cisco Systems, Fortinet ou EVE-NG. Les noms de produits appartiennent à leurs propriétaires. Aucune image logicielle n'est fournie : utilise des images obtenues légalement et des licences d'évaluation. Les mots de passe des labs sont volontairement simples et publics : ne les réutilise jamais ailleurs.
