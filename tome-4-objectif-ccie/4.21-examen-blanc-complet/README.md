# Lab 4.21 · Examen blanc complet (8 h) : Design, Deploy et Operate (Helios)

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | 8 h : module 1 en 3 h, module 2 en 5 h, avec une pause entre les deux |
| **Format** | Module 1 sur papier (100 points) ; module 2 sur équipements (100 points) |
| **Blueprint** | CCIE EI v1.1, les deux modules |
| **Prérequis** | Labs 4.11 à 4.20 ; [la description d'Helios](../helios.md) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1, les deux modules
> - **Avant de commencer** : Labs 4.11 à 4.20 ; [la description d'Helios](../helios.md)
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## L'épreuve

Le dernier lab du workbook reproduit une journée d'examen :

| Créneau | Module | Contenu |
|---|---|---|
| 8 h 00 – 11 h 00 | **Module 1 : Design** | [Helios rachète Nova](module-1-design.md) : quinze questions sur papier, dans un seul sens |
| 11 h 00 – 11 h 45 | Pause | — |
| 11 h 45 – 16 h 45 | **Module 2 : Deploy et Operate** | Le réseau Helios, à moitié déployé, avec huit pannes : dépanner, puis terminer le déploiement |

Seuils indicatifs : 65 au module 1, 70 au module 2. Le CCIE exige un minimum dans chaque module **et** un total suffisant : un excellent module 2 ne rattrape pas un module 1 raté.

## Module 2 : règles

- L'état initial contient le socle, la commutation, les passerelles, le DHCP, OSPF et le DMVPN… avec **huit pannes**. EIGRP, la redistribution, BGP, MPLS, le multicast, IPv6, la QoS, les services et la sécurité sont à construire.
- Les exigences de construction sont celles des examens blancs [4.19](../4.19-examen-blanc-deploy-1/) (sections 5 et 6) et [4.20](../4.20-examen-blanc-deploy-2/) (toutes les sections) : mêmes noms, mêmes valeurs. Elles ne sont pas recopiées ici : comme le jour J, il faut savoir ce qu'on construit.
- PE1 et PE2 font partie du périmètre ; ISP1 et ISP2 non.
- Pas de `reload`, pas d'effacement de configuration, pas de route statique hors socle (sauf l'ancre IPv6 de R1).
- Conseil de gestion du temps : 1 h 15 pour les pannes, 3 h 15 pour le déploiement, 30 minutes de vérification finale.

## Topologie

![Topologie du lab 4.21](topology.svg)

<!-- labgen:resources:start -->
**18 nœuds** : 4 × Routeur opérateur (IOL-XE), 6 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS), 1 × Ubuntu Server 24.04  
**RAM estimée** : ~9.4 Go · Fichier EVE : [`eve/Lab-4-21-Examen-Complet.zip`](eve/Lab-4-21-Examen-Complet.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP1** | Ethernet0/0 | `100.64.1.1/30` | `2001:db8:ff01::1/64` | R1 e0/0 |
| **ISP1** | Ethernet0/1 | `100.64.0.1/30` | - | ISP2 e0/1 |
| **ISP1** | Ethernet0/2 | `100.64.11.1/30` | - | BR1 e0/0 |
| **ISP1** | Ethernet0/3 | `100.64.12.1/30` | - | BR2 e0/0 |
| **ISP1** | Loopback1 | `8.8.8.8/24` | `2001:db8:ffff::1/64` | Internet |
| **ISP2** | Ethernet0/0 | `100.64.2.1/30` | - | R2 e0/0 |
| **ISP2** | Ethernet0/1 | `100.64.0.2/30` | - | ISP1 e0/1 |
| **ISP2** | Ethernet0/2 | `100.64.13.1/30` | - | DC1 e0/0 |
| **ISP2** | Loopback1 | `1.1.1.1/24` | - | Internet |
| **PE1** | Ethernet0/0 | `172.16.0.1/30` | - | PE2 e0/0 |
| **PE1** | Ethernet0/1 | `172.16.1.1/30` | - | R3 e0/0 |
| **PE1** | Loopback0 | `172.16.255.1/32` | - | Router-ID |
| **R1** | Ethernet0/0 | `100.64.1.2/30` | `2001:db8:ff01::2/64` | ISP1 e0/0 |
| **R1** | Ethernet0/1 | `10.10.254.1/30` | - | SW1 e0/0 |
| **R1** | Ethernet0/2 | `10.10.254.5/30` | - | SW2 e0/0 |
| **R1** | Loopback0 | `10.10.255.1/32` | - | Router-ID |
| **R1** | Tunnel100 | `10.200.0.1/24` | - | DMVPN (couche dmvpn) |
| **R3** | Ethernet0/0 | `172.16.1.2/30` | - | PE1 e0/1 |
| **R3** | Ethernet0/1 | `10.10.254.17/30` | - | SW1 e0/2 |
| **R3** | Ethernet0/2 | `10.10.254.21/30` | - | SW2 e0/2 |
| **R3** | Loopback0 | `10.10.255.3/32` | - | Router-ID |
| **R2** | Ethernet0/0 | `100.64.2.2/30` | - | ISP2 e0/0 |
| **R2** | Ethernet0/1 | `10.10.254.9/30` | - | SW1 e0/1 |
| **R2** | Ethernet0/2 | `10.10.254.13/30` | - | SW2 e0/1 |
| **R2** | Loopback0 | `10.10.255.2/32` | - | Router-ID |
| **R2** | Tunnel100 | `10.200.0.2/24` | - | DMVPN (couche dmvpn) |
| **SW1** | Ethernet0/0 | `10.10.254.2/30` | - | R1 e0/1 |
| **SW1** | Ethernet0/1 | `10.10.254.10/30` | - | R2 e0/1 |
| **SW1** | Ethernet0/2 | `10.10.254.18/30` | - | R3 e0/1 |
| **SW1** | Ethernet0/3 | - | - | SW2 e0/3 |
| **SW1** | Ethernet1/0 | - | - | SW2 e1/0 |
| **SW1** | Ethernet1/1 | - | - | SW3 e0/0 |
| **SW1** | Ethernet1/2 | - | - | SW4 e0/1 |
| **SW1** | Loopback0 | `10.10.255.11/32` | - | Router-ID, RP et BSR |
| **SW1** | Vlan10 | `10.10.10.2/24` | - | UTILISATEURS (VIP .1) |
| **SW1** | Vlan10 | - | `2001:db8:10:10::2/64` | IPv6 (couche ipv6) |
| **SW1** | Vlan20 | `10.10.20.2/24` | - | VOIX (VIP .1) |
| **SW1** | Vlan20 | - | `2001:db8:10:20::2/64` | IPv6 (couche ipv6) |
| **SW1** | Vlan99 | `10.10.99.2/24` | - | GESTION (VIP .1) |
| **SW2** | Ethernet0/0 | `10.10.254.6/30` | - | R1 e0/2 |
| **SW2** | Ethernet0/1 | `10.10.254.14/30` | - | R2 e0/2 |
| **SW2** | Ethernet0/2 | `10.10.254.22/30` | - | R3 e0/2 |
| **SW2** | Ethernet0/3 | - | - | SW1 e0/3 |
| **SW2** | Ethernet1/0 | - | - | SW1 e1/0 |
| **SW2** | Ethernet1/1 | - | - | SW4 e0/0 |
| **SW2** | Ethernet1/2 | - | - | SW3 e0/1 |
| **SW2** | Loopback0 | `10.10.255.12/32` | - | Router-ID |
| **SW2** | Vlan10 | `10.10.10.3/24` | - | UTILISATEURS (VIP .1) |
| **SW2** | Vlan10 | - | `2001:db8:10:10::3/64` | IPv6 (couche ipv6) |
| **SW2** | Vlan20 | `10.10.20.3/24` | - | VOIX (VIP .1) |
| **SW2** | Vlan20 | - | `2001:db8:10:20::3/64` | IPv6 (couche ipv6) |
| **SW2** | Vlan99 | `10.10.99.3/24` | - | GESTION (VIP .1) |
| **SW3** | Ethernet0/0 | - | - | SW1 e1/1 |
| **SW3** | Ethernet0/1 | - | - | SW2 e1/2 |
| **SW3** | Ethernet0/2 | - | - | PC1 eth0 |
| **SW3** | Ethernet0/3 | - | - | AUTO e0 |
| **SW3** | Vlan99 | `10.10.99.13/24` | - | Gestion |
| **SW4** | Ethernet0/0 | - | - | SW2 e1/1 |
| **SW4** | Ethernet0/1 | - | - | SW1 e1/2 |
| **SW4** | Ethernet0/2 | - | - | PC2 eth0 |
| **SW4** | Vlan99 | `10.10.99.14/24` | - | Gestion |
| **PC1** | eth0 | - | - | SW3 e0/2 |
| **AUTO** | e0 | - | - | SW3 e0/3 |
| **PC2** | eth0 | - | - | SW4 e0/2 |
| **PE2** | Ethernet0/0 | `172.16.0.2/30` | - | PE1 e0/0 |
| **PE2** | Ethernet0/1 | `172.16.2.1/30` | - | DC1 e0/1 |
| **PE2** | Loopback0 | `172.16.255.2/32` | - | Router-ID |
| **DC1** | Ethernet0/0 | `100.64.13.2/30` | - | ISP2 e0/2 |
| **DC1** | Ethernet0/1 | `172.16.2.2/30` | - | PE2 e0/1 |
| **DC1** | Ethernet0/2 | `10.30.10.1/24` | - | SRV1 eth0 |
| **DC1** | Loopback0 | `10.30.255.1/32` | - | Router-ID |
| **DC1** | Tunnel100 | `10.200.0.13/24` | - | DMVPN (couche dmvpn) |
| **SRV1** | eth0 | `10.30.10.10/24` | - | DC1 e0/2 |
| **BR1** | Ethernet0/0 | `100.64.11.2/30` | - | ISP1 e0/2 |
| **BR1** | Loopback0 | `10.41.255.1/32` | - | Router-ID |
| **BR1** | Loopback1 | `10.41.10.1/24` | - | LAN de Nice |
| **BR1** | Tunnel100 | `10.200.0.11/24` | - | DMVPN (couche dmvpn) |
| **BR2** | Ethernet0/0 | `100.64.12.2/30` | - | ISP1 e0/3 |
| **BR2** | Loopback0 | `10.42.255.1/32` | - | Router-ID |
| **BR2** | Loopback1 | `10.42.10.1/24` | - | LAN de Rennes |
| **BR2** | Tunnel100 | `10.200.0.12/24` | - | DMVPN (couche dmvpn) |
<!-- labgen:addressing:end -->

## Mise en place

Importe `eve/Lab-4-21-Examen-Complet.zip`, démarre tout et attends trois minutes. Donne à AUTO son adresse (`10.10.99.50/24`, passerelle `10.10.99.1`). L'état initial est dans [`configs/initial/`](configs/initial/) ; ne le lis pas avant la fin.

## Module 2, partie Operate : les tickets (40 points)

| # | Points | Ticket |
|---|---|---|
| 1 | 5 | SW2 et SW3 journalisent des messages CDP d'incohérence sur leur lien. |
| 2 | 5 | AUTO perd sa passerelle par intermittence ; les journaux signalent une adresse en double pour `10.10.99.1`. |
| 3 | 5 | La racine de l'instance MST du VLAN voix n'est pas celle prévue par la conception. |
| 4 | 5 | PC1 n'obtient plus d'adresse ; PC2 si. |
| 5 | 5 | R1 n'a pas d'adjacence OSPF avec SW1. |
| 6 | 5 | Nice (BR1) n'apparaît sur aucun hub DMVPN. |
| 7 | 5 | Rennes (BR2) : la phase IKEv2 réussit, mais aucune association IPsec ne s'établit. |
| 8 | 5 | R2 n'a plus aucun voisin OSPF. |

## Module 2, partie Deploy (60 points)

| Domaine | Points | Exigences |
|---|---|---|
| EIGRP dans le tunnel | 6 | 4.19, section 5 |
| Redistribution | 6 | 4.19, section 6 |
| BGP Internet et NAT | 12 | 4.20, section 1 |
| MPLS L3VPN | 10 | 4.20, section 2 |
| Multicast | 5 | 4.20, section 3 |
| IPv6 | 6 | 4.20, section 4 |
| QoS | 5 | 4.20, section 5 |
| Services et supervision | 5 | 4.20, section 6 |
| Sécurité | 5 | 4.20, section 7 |

Après la correction, remplis le [rapport de score](rapport-de-score.md) : un résultat par domaine du blueprint, les causes d'erreur et les trois labs à refaire avant le prochain essai. C'est lui qui dit si tu es prêt, pas le total.

La correction se fait avec les tableaux de vérification de [4.19](../4.19-examen-blanc-deploy-1/) et de [4.20](../4.20-examen-blanc-deploy-2/), plus un test de résilience : coupe `Ethernet0/0` de R1 ; les agences, le siège et le datacenter doivent continuer de joindre Internet en IPv4 et de se joindre entre eux.

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] Chaque tâche vérifiée avec les commandes `show` indiquées dans l'énoncé
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
>   - SD-Access / SD-WAN ne remplacent pas la compréhension de LISP, VXLAN, OMP, IPsec : à l'examen, on te demande ce qui se passe quand ça ne marche pas.
<!-- labgen:pieges:end -->

## Solution

[SOLUTION.md](SOLUTION.md) (corrigé du module 1, des tickets et du test de résilience) et [`configs/solution/`](configs/solution/) (la référence Helios complète).
