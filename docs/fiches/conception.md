# Fiche · Conception et architecture (module Design)

> Retour à [l'index des fiches](README.md).

## L'essentiel

- Toujours partir des **exigences** : métier (applications, continuité, croissance, budget, calendrier), techniques (débits, latence, sécurité, conformité), contraintes (existant, compétences, sites, opérateurs). Une bonne réponse Design cite les exigences qu'elle satisfait et celles qu'elle sacrifie.
- Modèles de campus : **hiérarchique** cœur / distribution / accès (ou **collapsed core** pour un site moyen) ; L2 à l'accès + L3 à la distribution (classique), ou **routed access** (L3 jusqu'à l'accès : pas de STP, convergence IGP), ou fabric **SD-Access** (LISP + VXLAN + SGT, Catalyst Center).
- Redondance : deux de tout aux endroits critiques, sans **point unique** caché (alimentation, gaine, dernier kilomètre, routeur de sortie, DNS, serveur AAA) ; FHRP + racine STP alignés ; liens doublés **et** chemins diversifiés ; `N+1` vs `2N`.
- Adressage **hiérarchique et résumable** par site/fonction (ex. `10.<site>.<fonction>.0/24`), réserve de croissance, IPv6 dès le départ (/48 par site, /64 par VLAN), plan de VLAN cohérent entre sites.
- Routage : un IGP par domaine administratif (OSPF multizone ou IS-IS en campus/cœur, EIGRP si existant), résumés aux frontières, BGP vers l'extérieur et entre domaines ; politique explicite de redistribution (une frontière, étiquettes).
- WAN : MPLS L3VPN opérateur (SLA, pas de chiffrement), Internet + DMVPN/IPsec (coût, flexibilité), **SD-WAN** (routage applicatif, plusieurs transports, politique centrale, DIA), satellite/4G en secours ; QoS de bout en bout sur chaque transport.
- Sécurité par conception : segmentation (VLAN → VRF → SGT), pare-feu entre zones de confiance, NAC (802.1X/MAB), durcissement du plan de gestion (OOB, AAA, CoPP), journalisation ; *zero trust* = identité + contexte, pas seulement le périmètre.
- Datacenter : spine-leaf (ECMP, pas de STP), VXLAN BGP EVPN, vPC/MLAG à l'accès, passerelle anycast distribuée, multi-locataire par VRF/VNI ; interconnexion de sites (DCI) et sortie (border leaf).
- Cloud : raccordement VPN IPsec (rapide) ou circuit dédié (Direct Connect, ExpressRoute, Interconnect) ; BGP vers le fournisseur ; VPC/VNet et leurs tables de routage ; identités et sécurité partagées.
- Exploitation : supervision (SNMP/télémétrie), source de vérité (NetBox), automatisation, procédures (MOP), capacité (seuils, croissance), **plan de migration** par étapes avec retour arrière.

## Grille de réponse (examen ou atelier)

1. Reformuler le besoin et lister les contraintes (3 lignes).
2. Proposer **deux** options avec un tableau avantages / inconvénients / coût / risque.
3. Recommander une option et **justifier** par les exigences.
4. Schéma L3 (sites, zones, adressage résumé, protocoles, redondance).
5. Points de vigilance : migration, exploitation, sécurité, capacité.
6. Ce qu'il faudrait vérifier/questionner avant d'engager (hypothèses).

## Repères chiffrés

| Sujet | Ordre de grandeur |
|---|---|
| Voix | 64–100 kb/s par appel (G.711), latence < 150 ms, gigue < 30 ms, perte < 1 % |
| Visio | 1–4 Mb/s par flux HD ; latence < 200 ms |
| Convergence IGP optimisée | < 1 s (BFD + LFA) ; STP RSTP < 2 s ; HSRP msec < 1 s |
| Ratio de surabonnement | accès : distribution 20:1, distribution : cœur 4:1 (classique) |
| Wi-Fi | −67 dBm pour la voix, 25–30 clients actifs par AP, recouvrement 15–20 % |
| MTU | 1500 Ethernet ; 9216 cœur DC/VXLAN ; 1400 sur tunnels IPsec |
| IPv6 | /48 par site, /64 par segment, /127 ou /64 pour les liens p2p |

## Dans le workbook

<!-- labgen:fiche-labs:start -->
- [1.18 · Réseaux sans fil : notions RF et contrôleur 9800-CL](../../tome-1-ccna/1.18-sans-fil/)
- [NC.02 · NetCorp 02 : la croissance](../../fil-rouge-netcorp/netcorp-02-la-croissance/)
- [NC.03 · NetCorp 03 : le siège de Paris](../../fil-rouge-netcorp/netcorp-03-le-siege/)
- [NC.04 · NetCorp 04 : deux opérateurs](../../fil-rouge-netcorp/netcorp-04-deux-operateurs/)
- [NC.09 · NetCorp 09 : le WAN opérateur](../../fil-rouge-netcorp/netcorp-09-le-wan-operateur/)
- [2.08 · OSPFv3 avec familles d'adresses (IPv4 et IPv6)](../../tome-2-ccnp/2.08-ospfv3-af/)
- [2.09 · EIGRP classique puis nommé : DUAL, partage inégal, stub et résumés](../../tome-2-ccnp/2.09-eigrp/)
- [2.35 · Architectures : conception, SD-Access, SD-WAN et raccordement au cloud](../../tome-2-ccnp/2.35-architectures-cloud/)
- [M.02 · Gérer un changement : MOP, fenêtre de maintenance, retour arrière](../../parcours-metier/m02-gerer-un-changement/)
- [M.05 · Préparer un entretien technique d'ingénieur réseau](../../parcours-metier/m05-entretien-technique/)
- [3.19 · Segment Routing et TI-LFA sur le cœur de TransitNet](../../tome-3-ccie/3.19-segment-routing-ti-lfa/)
- [3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)](../../tome-3-ccie/3.27-campus-fabric-lisp-vxlan/)
- [4.02 · EIGRP en profondeur : mode nommé, stub et leak-map, variance, résumés et filtrage par étiquette](../../tome-4-objectif-ccie/4.02-eigrp-profondeur/)
- [4.11 · Atelier de conception : du besoin à l'architecture (Helios)](../../tome-4-objectif-ccie/4.11-atelier-conception/)
- [4.12 · Migration sans coupure : EIGRP vers OSPF, retrait d'un cœur et procédure écrite](../../tome-4-objectif-ccie/4.12-migration-sans-coupure/)
- [4.14 · Conception SD-WAN : de DMVPN à Catalyst SD-WAN chez Helios](../../tome-4-objectif-ccie/4.14-conception-sdwan/)
- [4.18 · Examen blanc : module Design (3 h) · le groupe Altis](../../tome-4-objectif-ccie/4.18-examen-blanc-design/)
- [4.21 · Examen blanc complet (8 h) : Design, Deploy et Operate (Helios)](../../tome-4-objectif-ccie/4.21-examen-blanc-complet/)
<!-- labgen:fiche-labs:end -->
