# Lab 4.20 · Examen blanc : Deploy, partie 2 (Helios) : BGP, MPLS, multicast, IPv6, QoS et services

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée** | 2 h 30, chronométrées |
| **Format** | Sept sections, 100 points ; correction par vérification du résultat |
| **Blueprint** | CCIE EI v1.1, module 2 : 1.5 (BGP), 1.6 (multicast), 3.2 (MPLS L3VPN), 4.1 (sécurité des équipements), 4.3 à 4.6 (supervision, QoS, services IPv4 et IPv6, IP SLA) |
| **Prérequis** | Lab 4.19 ; [la description d'Helios](../helios.md) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Points du blueprint** : CCIE EI v1.1, module 2 : 1.5 (BGP), 1.6 (multicast), 3.2 (MPLS L3VPN), 4.1 (sécurité des équipements), 4.3 à 4.6 (supervision, QoS, services IPv4 et IPv6, IP SLA)
> - **Avant de commencer** : Lab 4.19 ; [la description d'Helios](../helios.md)
> - **Au programme** : 9 tests de validation
> - **Fiches de révision** : [OSPF](../../docs/fiches/ospf.md) · [EIGRP](../../docs/fiches/eigrp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [QoS](../../docs/fiches/qos.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Les règles de l'épreuve

- L'état initial est la solution de la partie 1 (lab 4.19) : campus, OSPF, DMVPN, EIGRP et redistribution fonctionnent.
- **Dans cette partie, PE1 et PE2 sont à toi** : l'opérateur MPLS te délègue leur configuration. ISP1 et ISP2 restent hors périmètre.
- Respecte exactement les noms, numéros et mots de passe donnés.
- Seule route statique autorisée en plus du socle : l'ancre IPv6 `2001:db8:10::/48` vers `Null0` sur R1.
- Chaque exigence est notée sur son résultat vérifiable ; une exigence partiellement remplie ne rapporte rien.

## Topologie

![Topologie du lab 4.20](topology.svg)

<!-- labgen:resources:start -->
**18 nœuds** : 4 × Routeur opérateur (IOL-XE), 6 × Routeur IOL-XE 17.15, 2 × Switch L3 IOL-L2-XE 17.15, 2 × Switch IOL-L2-XE 17.15, 3 × PC virtuel (VPCS), 1 × Ubuntu Server 24.04  
**RAM estimée** : ~9.4 Go · Fichier EVE : [`eve/Lab-4-20-Deploy-2.zip`](eve/Lab-4-20-Deploy-2.zip)  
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

Le plan complet est dans [la description d'Helios](../helios.md).

## Mise en place

Importe `eve/Lab-4-20-Deploy-2.zip` et démarre tout. Donne à AUTO son adresse (`10.10.99.50/24`, passerelle `10.10.99.1`). L'état initial est dans [`configs/initial/`](configs/initial/).

## Section 1 · BGP Internet et NAT (24 points)

**1.1 (5 points).** eBGP entre R1 et ISP1 (AS 65101), entre R2 et ISP2 (AS 65102) ; Helios est l'AS 65010. iBGP entre R1 et R2, entre loopbacks, protégé par le mot de passe `Bgp!Helios26` ; chacun présente ses routes externes avec lui-même comme prochain saut.

**1.2 (5 points).** R1 et R2 annoncent `203.0.113.0/24` ; R1 annonce en plus `203.0.113.0/25`, R2 `203.0.113.128/25`. Aucun autre préfixe ne doit partir vers les opérateurs (liste `PL-HELIOS-PI`).

**1.3 (4 points).** Tout le trafic sortant d'Helios préfère ISP1 tant qu'il est disponible ; la décision doit valoir pour tous les routeurs BGP d'Helios.

**1.4 (6 points).** PAT : R1 traduit les sources `10.0.0.0/8` vers `203.0.113.1` (pool `NAT-R1`), R2 vers `203.0.113.129` (pool `NAT-R2`). Côté intérieur : les liens vers SW1 et SW2 et le tunnel DMVPN. Vérifie que le retour du trafic traduit par R1 revient bien par R1.

**1.5 (4 points).** Les agences reçoivent la route par défaut par EIGRP (étiquette 110, mêmes métriques d'amorçage que dans la partie 1). La passerelle active de chaque VLAN cède sa place (décrément de 20) si son commutateur perd la route par défaut.

## Section 2 · MPLS L3VPN (20 points)

**2.1 (8 points).** Sur PE1 et PE2 : LDP sur le lien qui les relie (Router-ID LDP = `Loopback0`), VRF `HELIOS` (RD et RT `65000:10`), session iBGP VPNv4 entre loopbacks, sessions eBGP vers les CE (R3 et DC1, AS 65010). Le siège et le datacenter ont le même AS : règle-le du côté de l'opérateur.

**2.2 (8 points).** R3 annonce au MPLS seulement `10.10.0.0/16`, construit à partir des routes OSPF internes du siège ; il redistribue dans OSPF les routes apprises du MPLS, en externes de type 2, métrique 10, étiquette 65010.

**2.3 (4 points).** DC1 annonce `10.30.10.0/24` au MPLS. Le trafic entre le siège et le datacenter passe par le MPLS **dans les deux sens** ; le DMVPN reste le secours.

## Section 3 · Multicast (10 points)

**3.1 (10 points).** PIM-SM sur les liens du siège entre R1, R2, SW1 et SW2, sur les SVI des VLAN 10 et 20, et sur le DMVPN (hubs et agences). Le RP est la `Loopback0` de SW1, découverte par BSR. BR1 s'abonne à `239.10.10.10` sur sa `Loopback1`. Depuis SW2, `ping 239.10.10.10 source Vlan20` doit recevoir une réponse de BR1.

## Section 4 · IPv6 (12 points)

**4.1 (6 points).** Adresses IPv6 des SVI 10 et 20 de SW1 et SW2, des liens R1–SW1, R1–SW2 et R1–ISP1 (plan Helios). OSPFv3 (processus 1, famille IPv6, aire 0) entre R1, SW1 et SW2, sans adjacence sur les SVI.

**4.2 (6 points).** BGP IPv6 entre R1 et ISP1 : R1 annonce `2001:db8:10::/48` et reçoit une route par défaut, qu'il annonce dans OSPFv3. PC1 joint `2001:db8:ffff::1`.

## Section 5 · QoS (12 points)

**5.1 (4 points).** Le trafic venant du VLAN voix (`10.10.20.0/24`) est marqué EF à son entrée dans R1, R2 et R3 (politique `PM-MARQUAGE-SIEGE`).

**5.2 (4 points).** Sur les hubs, chaque agence reçoit une QoS propre : lissage à 10 Mb/s, avec 1 Mb/s de priorité pour EF (politique `PM-AGENCE-10M`), appliquée aux agences qui annoncent le groupe NHRP `AGENCE-10M` (BR1, BR2, DC1).

**5.3 (4 points).** Vers le MPLS, R3 lisse à 20 Mb/s avec 2 Mb/s de priorité pour EF (politique `PM-MPLS-20M`).

## Section 6 · Services et supervision (12 points)

**6.1 (3 points).** NTP : R1 et R2 se synchronisent sur `8.8.8.8` ; R3, SW1, SW2, DC1, BR1 et BR2 sur R1 et R2 (loopbacks).

**6.2 (3 points).** Syslog (niveau `informational`, source `Loopback0`) et SNMPv3 (groupe `SUPERVISION` avec chiffrement, utilisateur `supervision`, `Snmp!Helios26` en SHA et AES-128, notifications) vers AUTO, sur R1, R2, R3, SW1, SW2, DC1, BR1 et BR2.

**6.3 (3 points).** NetFlow sur R1, dans les deux sens de `Ethernet0/0` : adresses, ports, protocole, octets et paquets, exportés vers AUTO (UDP 2055, source `Loopback0`).

**6.4 (3 points).** R1 teste `8.8.8.8` toutes les 10 secondes depuis `Ethernet0/0` ; quand le test échoue, une applet EEM `SURVEILLANCE-ISP1` journalise un avertissement puis le résumé BGP.

## Section 7 · Sécurité (10 points)

**7.1 (6 points).** Sur tous les routeurs et commutateurs d'Helios : AAA local, compte `admin` (niveau 15, secret `scrypt`, `Admin!Helios26`), SSH v2 seulement sur les VTY, accès limité au VLAN 99 et aux loopbacks du siège (`ACL-GESTION`), déconnexion après 10 minutes ; la console reste sans authentification (liste `CONSOLE`).

**7.2 (4 points).** SW3 et SW4 n'acceptent de réponses DHCP que de leurs liens montants, pour les VLAN 10 et 20, sans insérer l'option 82.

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

## Vérifications de fin d'épreuve

| Vérification | Résultat attendu |
|---|---|
| `show ip bgp summary` (R1, R2) | ISP et iBGP établis |
| `show ip route 0.0.0.0` (SW1) | `O*E2`, métrique 10, par R1 |
| `ping 8.8.8.8` et `ping 1.1.1.1` (PC1, PC2) | OK ; traduction sur R1 |
| `show ip route 10.30.10.0` (SW1) | Par R3, métrique 10, étiquette 65010 |
| `show ip route 10.10.10.0` (DC1) | BGP (`10.10.0.0/16`), par le MPLS |
| `ping 239.10.10.10 source Vlan20` (SW2) | Réponse de `10.41.10.1` |
| `ping 2001:db8:ffff::1` (PC1) | OK |
| `show policy-map multipoint Tunnel100` (R1) | Une politique par agence |
| `show ntp associations` (BR1) | Synchronisé |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip bgp summary` (R1, R2) → ISP et iBGP établis
> - [ ] `show ip route 0.0.0.0` (SW1) → `O*E2`, métrique 10, par R1
> - [ ] `ping 8.8.8.8` et `ping 1.1.1.1` (PC1, PC2) → OK ; traduction sur R1
> - [ ] `show ip route 10.30.10.0` (SW1) → Par R3, métrique 10, étiquette 65010
> - [ ] `show ip route 10.10.10.0` (DC1) → BGP (`10.10.0.0/16`), par le MPLS
> - [ ] `ping 239.10.10.10 source Vlan20` (SW2) → Réponse de `10.41.10.1`
> - [ ] `ping 2001:db8:ffff::1` (PC1) → OK
> - [ ] `show policy-map multipoint Tunnel100` (R1) → Une politique par agence
> - [ ] `show ntp associations` (BR1) → Synchronisé
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
<!-- labgen:bilan:end -->

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
