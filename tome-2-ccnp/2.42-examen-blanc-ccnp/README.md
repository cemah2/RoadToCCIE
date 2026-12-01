# Lab 2.42 · Examen blanc pratique CCNP : la clinique Saint-Éloi

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | **6 h**, chronométrées |
| **Type** | Examen blanc noté sur 100 points |
| **Blueprint** | ENCOR v1.2 et ENARSI v1.2, programme pratique |
| **Prérequis** | Tout le Tome 2 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Commutation · Passerelles redondantes · OSPF · VPN entre les sites · Redistribution · BGP et Internet · Services et administration · Sécurité · IPv6
> - **Points du blueprint** : ENCOR v1.2 et ENARSI v1.2, programme pratique
> - **Avant de commencer** : Tout le Tome 2
> - **Au programme** : un cahier des charges en 9 parties, noté sur 100, 13 tests de validation
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Les conditions de l'examen

- **Chronomètre** : 5 h 30 pour la configuration (parties A à I), 30 min pour les questions écrites (partie J). Lance le chronomètre à l'import du lab.
- **Sans notes**, sans les énoncés ni les solutions des labs. L'aide de l'IOS (`?`) est autorisée.
- Une exigence ne rapporte des points que si elle est **vérifiable** et **entièrement** satisfaite.
- Note-toi avec le [barème de la solution](SOLUTION.md#barème) seulement à la fin.

Seuil indicatif : **80 points**. En dessous de 65, revois les labs des parties où tu as perdu le plus de points.

## Le contexte

Tu es consultant chez un intégrateur. La clinique Saint-Éloi déménage son réseau sur du matériel neuf : un site principal (site 1) et un centre de consultations (site 2), relié par Internet. Chaque équipement neuf n'a que son nom d'hôte. L'opérateur (ISP) est configuré, et l'ancien routeur des serveurs du site 2 (LEG1, en EIGRP) est conservé tel quel.

## Topologie

![Topologie du lab 2.42](topology.svg)

<!-- labgen:resources:start -->
**10 nœuds** : 1 × Routeur opérateur (IOL-XE), 3 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 1 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-2-42-Examen-blanc-CCNP.zip`](eve/Lab-2-42-Examen-blanc-CCNP.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP** | Ethernet0/0 | `203.0.113.1/30` | - | R1 e0/0 |
| **ISP** | Ethernet0/1 | `203.0.113.5/30` | - | R2 e0/0 |
| **ISP** | Loopback1 | `198.51.100.1/24` | - | Internet, NTP |
| **R1** | Ethernet0/0 | `203.0.113.2/30` | - | ISP e0/0 |
| **R1** | Ethernet0/1 | `10.10.0.1/30` | `2001:db8:10:f1::1/64` | DS1 e0/0 |
| **R1** | Ethernet0/2 | `10.10.0.5/30` | `2001:db8:10:f2::1/64` | DS2 e0/0 |
| **R1** | Loopback0 | `10.10.255.1/32` | `2001:db8:10:ffff::1/128` | Router-ID, DHCP, NTP |
| **R1** | Tunnel0 | `172.31.12.1/30` | - | VTI vers le site 2 (zone 2) |
| **DS1** | Ethernet0/0 | `10.10.0.2/30` | `2001:db8:10:f1::2/64` | R1 e0/1 |
| **DS1** | Ethernet0/1 | - | - | DS2 e0/1 |
| **DS1** | Ethernet0/2 | - | - | DS2 e0/2 |
| **DS1** | Ethernet0/3 | - | - | AS1 e0/0 |
| **DS1** | Loopback0 | `10.10.255.2/32` | - | Router-ID |
| **DS1** | Vlan10 | `10.10.10.252/24` | `2001:db8:10:10::252/64` | VLAN 10 SOINS (VIP .254) |
| **DS1** | Vlan20 | `10.10.20.252/24` | - | VLAN 20 ADMIN (VIP .254) |
| **DS1** | Vlan99 | `10.10.99.252/24` | - | VLAN 99 MGMT (VIP .254) |
| **DS2** | Ethernet0/0 | `10.10.0.6/30` | `2001:db8:10:f2::2/64` | R1 e0/2 |
| **DS2** | Ethernet0/1 | - | - | DS1 e0/1 |
| **DS2** | Ethernet0/2 | - | - | DS1 e0/2 |
| **DS2** | Ethernet0/3 | - | - | AS1 e0/1 |
| **DS2** | Loopback0 | `10.10.255.3/32` | - | Router-ID |
| **DS2** | Vlan10 | `10.10.10.253/24` | `2001:db8:10:10::253/64` | VLAN 10 SOINS (VIP .254) |
| **DS2** | Vlan20 | `10.10.20.253/24` | - | VLAN 20 ADMIN (VIP .254) |
| **DS2** | Vlan99 | `10.10.99.253/24` | - | VLAN 99 MGMT (VIP .254) |
| **AS1** | Ethernet0/0 | - | - | DS1 e0/3 |
| **AS1** | Ethernet0/1 | - | - | DS2 e0/3 |
| **AS1** | Ethernet1/0 | - | - | PC10 eth0 |
| **AS1** | Ethernet1/1 | - | - | PC20 eth0 |
| **AS1** | Vlan99 | `10.10.99.11/24` | - | Gestion |
| **PC10** | eth0 | - | - | AS1 e1/0 |
| **PC20** | eth0 | - | - | AS1 e1/1 |
| **R2** | Ethernet0/0 | `203.0.113.6/30` | - | ISP e0/1 |
| **R2** | Ethernet0/1 | `10.20.10.254/24` | - | PC-S2 eth0 |
| **R2** | Ethernet0/2 | `10.20.250.1/30` | - | LEG1 e0/0 |
| **R2** | Loopback0 | `10.20.255.1/32` | - | Router-ID |
| **R2** | Tunnel0 | `172.31.12.2/30` | - | VTI vers le site 1 (zone 2) |
| **PC-S2** | eth0 | `10.20.10.10/24` | - | R2 e0/1 |
| **LEG1** | Ethernet0/0 | `10.20.250.2/30` | - | R2 e0/2 |
| **LEG1** | Loopback1 | `10.20.60.1/24` | - | Serveurs anciens |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| VLAN | 10 `SOINS` (`10.10.10.0/24`), 20 `ADMIN` (`10.10.20.0/24`), 99 `MGMT` (`10.10.99.0/24`), 999 `NATIF` ; passerelles virtuelles `.254` |
| Clinique | AS 65010, préfixe indépendant `192.0.2.0/24` |
| Opérateur | AS 65100, mot de passe BGP `Bgp!Clinique`, NTP `203.0.113.1` (MD5, clé 1 `NtpIsp!26`) |
| Comptes | `admin` / `NetCorp!2026` (secret `scrypt`), aussi pour `enable` |

## Cahier des charges

### A. Commutation (15 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | VLAN créés et nommés sur DS1, DS2 et AS1. | 2 |
| A2 | DS1 et DS2 reliés par un EtherChannel LACP `Po1` (deux liens), en trunk. | 4 |
| A3 | Tous les trunks : 802.1Q, VLAN natif 999, VLAN autorisés 10, 20 et 99 seulement. | 3 |
| A4 | MST, région `CLINIQUE`, révision 1 : instance 1 = VLAN 10, instance 2 = VLAN 20. DS1 racine des instances 0 et 1, DS2 de l'instance 2, chacun secours de l'autre. | 4 |
| A5 | Ports d'accès de AS1 en `portfast` avec BPDU Guard ; Root Guard sur les ports de DS1 et DS2 vers AS1. | 2 |

### B. Passerelles redondantes (8 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | HSRPv2 sur les VLAN 10, 20 et 99 ; DS1 actif pour 10 et 99, DS2 pour 20 ; préemption. | 4 |
| B2 | Si son lien vers R1 tombe, le routeur actif d'un VLAN cède sa place à l'autre. | 2 |
| B3 | VLAN 10 en double pile : `2001:db8:10:10::/64`, passerelle IPv6 virtuelle HSRP. | 2 |

### C. OSPF (15 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | Zone 0 entre R1, DS1 et DS2 ; liens en point à point ; seuls les liens vers R1 forment des voisins. | 5 |
| C2 | Authentification HMAC-SHA-256 sur les liens de la zone 0 (chaîne de clés `OSPF-CLE`, clé `Ospf!Clinique`). | 3 |
| C3 | Zone 2 : le tunnel vers le site 2 et les réseaux du site 2. Le site 2 est annoncé en zone 0 par un **seul** résumé `10.20.0.0/16`. | 4 |
| C4 | R1 annonce la route par défaut dans OSPF seulement s'il la reçoit de l'opérateur. | 3 |

### D. VPN entre les sites (10 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Tunnel VTI IPsec entre R1 et R2 : IKEv2 (AES-CBC 256, SHA-256, groupe 19, clé `Vpn!Clinique2026`), ESP AES 256 et HMAC SHA-256, DPD. | 6 |
| D2 | MTU 1 400, MSS 1 360. Aucune boucle de routage du tunnel quand OSPF apprend la route par défaut par le tunnel. | 4 |

### E. Redistribution (10 points)

| N° | Exigence | Pts |
|---|---|---|
| E1 | Les réseaux d'EIGRP 100 (LEG1) sont injectés dans OSPF par R2, en type externe 1, avec l'étiquette 100. | 5 |
| E2 | LEG1 ne reçoit d'OSPF **que** la route par défaut. | 5 |

### F. BGP et Internet (12 points)

| N° | Exigence | Pts |
|---|---|---|
| F1 | Session eBGP R1–ISP authentifiée. | 3 |
| F2 | R1 n'accepte que la route par défaut, n'annonce que `192.0.2.0/24` (route d'ancrage), et coupe la session au-delà de 10 préfixes. | 5 |
| F3 | PAT sur R1 pour tous les réseaux internes des deux sites ; le site 2 sort par le site 1. | 4 |

### G. Services et administration (12 points)

| N° | Exigence | Pts |
|---|---|---|
| G1 | R1 serveur DHCP des VLAN 10 et 20 (adresses `.250` à `.254` exclues), relayé par DS1 et DS2. | 4 |
| G2 | NTP authentifié : R1 sur l'opérateur (clé 1), tous les autres sur la Loopback0 de R1 (clé 2 `NtpClinique!26`). | 3 |
| G3 | AAA local, SSHv2 seulement, ACL `MGMT-ACCESS` (VLAN 20 et 99) sur les VTY, déconnexion après 10 minutes. | 3 |
| G4 | SNMPv3 `authPriv` en lecture seule depuis le VLAN 20 ; Syslog vers `10.10.20.50` (niveau *informational*). | 2 |

### H. Sécurité (8 points)

| N° | Exigence | Pts |
|---|---|---|
| H1 | DHCP Snooping sur AS1 pour les VLAN 10 et 20. | 3 |
| H2 | CoPP sur R1 : routage (BGP, OSPF) jamais détruit ; administration et VPN limités ; ICMP limité à 64 kbit/s. | 5 |

### I. IPv6 (5 points)

| N° | Exigence | Pts |
|---|---|---|
| I1 | OSPFv3 (familles d'adresses) en zone 0 entre R1, DS1 et DS2 ; le VLAN 10 et la Loopback0 de R1 annoncés. | 5 |

### J. Questions écrites (5 points, 0,5 point par question)

1. Interprète : `policy-map WAN` / `class VOIX` / `priority percent 20` / `class class-default` / `fair-queue`, appliquée en sortie sans lisseur sur une interface Ethernet à 1 Gbit/s reliée à un accès opérateur de 50 Mbit/s. Que manque-t-il ?
2. Quels sont les trois plans de SD-Access, et quel protocole porte chacun ?
3. Quel composant de SD-WAN distribue les routes et les politiques, et par quel protocole ?
4. Pourquoi faut-il une MTU d'au moins 1 550 octets dans un *underlay* VXLAN ?
5. Quel est le rôle d'un Map-Resolver LISP ?
6. Un appel RESTCONF renvoie 409. Que s'est-il passé ?
7. Cet objet est-il du JSON valide : `{"vlan": 10, "nom": 'SOINS'}` ? Pourquoi ?
8. Écris l'en-tête d'une applet EEM qui se déclenche quand le voisin OSPF `10.10.255.2` tombe.
9. Différence entre NETCONF et RESTCONF (deux différences) ?
10. Quel type de fonction est un pare-feu de nouvelle génération qui identifie les applications et les utilisateurs, par rapport à un pare-feu à états classique ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Méthode de dépannage** ([fiche](../../docs/fiches/depannage.md))
>   - Changer deux choses à la fois : si ça remarche, tu ne sais pas pourquoi ; si ça casse davantage, tu ne sais pas quoi défaire. Une action, une vérification, une note.
>   - Partir de l'hypothèse avant des faits : le ticket dit « le VPN est tombé », la panne est un câble ; commence par `show ip interface brief`, `show cdp neighbors`, `show logging` **avant** toute commande spécifique.
>   - Oublier le chemin de retour : un ping qui échoue se dépanne depuis les **deux** bouts (`traceroute` dans chaque sens) ; la moitié des « routes manquantes » manquent côté destination.
>   - Un `debug` sans `debug condition` ni ACL sur un routeur chargé peut le faire tomber : `terminal monitor`, `logging buffered debugging`, et `undebug all` prêt dans le presse-papiers.
>   - Croire la configuration plutôt que l'état : `show running-config` dit ce qu'on a voulu, `show … neighbor`, `show ip route`, `show interfaces` disent ce qui est. Dépanne l'état.
>   - Ne pas revenir en arrière après une tentative infructueuse : chaque modification de test doit être annulée si elle n'a rien changé, sinon la « solution » finale en contient trois inutiles (et une future panne).
<!-- labgen:pieges:end -->

## Recette

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `show etherchannel summary` (DS1) | `Po1(SU)`, deux ports `(P)` |
| R2 | `show spanning-tree mst` (DS1, DS2) | DS1 racine de MST0 et MST1, DS2 de MST2 |
| R3 | `show standby brief` (DS1) | Actif pour les groupes 10, 16 et 99, en attente pour 20 |
| R4 | `shutdown` de `Ethernet0/0` de DS1 | DS2 devient actif pour le VLAN 10 |
| R5 | `show ip ospf neighbor` (R1) | DS1, DS2 et R2 `FULL` |
| R6 | `show ip route ospf` (DS1) | `O IA 10.20.0.0/16`, `O E1 10.20.60.0/24`, `O*E2 0.0.0.0/0` |
| R7 | `show ip route` (LEG1) | Une seule route EIGRP externe : `0.0.0.0/0` |
| R8 | `show ip bgp neighbors 203.0.113.1 advertised-routes` (R1) | `192.0.2.0/24` seulement |
| R9 | `ip dhcp` (PC10, PC20) | Adresses dans `10.10.10.0/24` et `10.10.20.0/24` |
| R10 | `ping 198.51.100.1` (PC10, PC-S2) | OK |
| R11 | `show ntp associations` (AS1) | Synchronisé sur `10.10.255.1` |
| R12 | `show policy-map control-plane` (R1) | Compteurs dans les classes ROUTAGE, GESTION, ICMP |
| R13 | `show ospfv3 neighbor` (R1) | DS1 et DS2 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show etherchannel summary` (DS1) → `Po1(SU)`, deux ports `(P)`
> - [ ] `show spanning-tree mst` (DS1, DS2) → DS1 racine de MST0 et MST1, DS2 de MST2
> - [ ] `show standby brief` (DS1) → Actif pour les groupes 10, 16 et 99, en attente pour 20
> - [ ] `shutdown` de `Ethernet0/0` de DS1 → DS2 devient actif pour le VLAN 10
> - [ ] `show ip ospf neighbor` (R1) → DS1, DS2 et R2 `FULL`
> - [ ] `show ip route ospf` (DS1) → `O IA 10.20.0.0/16`, `O E1 10.20.60.0/24`, `O*E2 0.0.0.0/0`
> - [ ] `show ip route` (LEG1) → Une seule route EIGRP externe : `0.0.0.0/0`
> - [ ] `show ip bgp neighbors 203.0.113.1 advertised-routes` (R1) → `192.0.2.0/24` seulement
> - [ ] `ip dhcp` (PC10, PC20) → Adresses dans `10.10.10.0/24` et `10.10.20.0/24`
> - [ ] `ping 198.51.100.1` (PC10, PC-S2) → OK
> - [ ] `show ntp associations` (AS1) → Synchronisé sur `10.10.255.1`
> - [ ] `show policy-map control-plane` (R1) → Compteurs dans les classes ROUTAGE, GESTION, ICMP
> - [ ] `show ospfv3 neighbor` (R1) → DS1 et DS2
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Commutation · Passerelles redondantes · OSPF · VPN entre les sites · Redistribution · BGP et Internet · Services et administration · Sécurité · IPv6) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Solution

[SOLUTION.md](SOLUTION.md) (barème, points clés, réponses aux questions) et les configurations complètes dans [`configs/solution/`](configs/solution/).
