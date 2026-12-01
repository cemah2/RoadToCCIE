# NetCorp 03 · Le siège de Paris

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 8 h |
| **Type** | Lab de synthèse, fil rouge (étape 3 sur 10) |
| **Blueprint** | ENCOR v1.2 : 1.1.a, 1.1.b, 3.1, 3.2.b, 3.3.c, 4.4 ; ENARSI v1.2 : 1.5, 1.10 |
| **Prérequis** | [NetCorp 02](../netcorp-02-la-croissance/) et labs 2.01 à 2.09 |
| **À faire après** | Lab 2.09. L'état final de ce lab sert de point de départ à NetCorp 04. |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Parties du cahier des charges** : Réception de la livraison de l'intégrateur · Cœur et bloc de distribution de Paris · OSPF multizone · IPv6 · Services et administration · Migration, recette et documentation
> - **Points du blueprint** : ENCOR v1.2 : 1.1.a, 1.1.b, 3.1, 3.2.b, 3.3.c, 4.4 ; ENARSI v1.2 : 1.5, 1.10
> - **Avant de commencer** : [NetCorp 02](../netcorp-02-la-croissance/) et labs 2.01 à 2.09
> - **Au programme** : un cahier des charges en 6 parties, noté sur 100, 12 tests de validation
> - **Fiches de révision** : [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [IPv6](../../docs/fiches/ipv6.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [OSPF](../../docs/fiches/ospf.md) · [Conception et architecture](../../docs/fiches/conception.md) · [Accès sécurisé et AAA](../../docs/fiches/aaa.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Le contexte client

NetCorp a doublé de taille en deux ans. La direction s'installe à **Paris**, qui devient le **siège** (site 2) ; Lyon reste un site régional. Le bâtiment parisien a été câblé par un intégrateur selon l'architecture validée par le comité technique :

- un **campus à trois niveaux** : un routeur de bordure, deux switchs de cœur, deux switchs de distribution, des switchs d'accès ;
- un **accès Internet** propre à Paris chez ISP1, qui délègue aussi le préfixe IPv6 `2001:db8:2::/48` ;
- une **liaison louée** entre les routeurs de bordure de Lyon et de Paris.

L'intégrateur a livré le matériel avec une configuration partielle. À toi de terminer le siège, de raccorder les deux sites, et de faire évoluer le routage : le comité impose un **OSPF multizone** avec des résumés, pour que chaque site ne voie de l'autre que le strict nécessaire.

Lyon est **en production**. Paris ne l'est pas encore : tu peux y faire ce que tu veux jusqu'à la recette.

Ce lab est noté sur **100 points**. Une exigence non vérifiable par un test n'est pas considérée comme livrée.

## Topologie cible

![Topologie NetCorp 03](topology.svg)

<!-- labgen:resources:start -->
**19 nœuds** : 1 × Routeur opérateur (IOL-XE), 1 × Linux Lubuntu 20.04 (bureau), 2 × Routeur IOL-XE 17.15, 6 × Switch L3 IOL-L2-XE 17.15, 4 × Switch IOL-L2-XE 17.15, 5 × PC virtuel (VPCS)  
**RAM estimée** : ~9.1 Go · Fichier EVE : [`eve/Lab-NC-03-NetCorp-03.zip`](eve/Lab-NC-03-NetCorp-03.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP1** | Ethernet0/1 | `203.0.113.1/30` | `2001:db8:cafe:1::1/64` | LYO-RTR1 e0/1 |
| **ISP1** | Ethernet0/2 | `203.0.113.5/30` | `2001:db8:cafe:2::1/64` | PAR-RTR1 e0/1 |
| **ISP1** | Loopback1 | `198.51.100.1/24` | `2001:db8:cafe::1/64` | Internet (www.example.lab) |
| **ISP1** | Loopback2 | `198.51.100.53/32` | - | DNS de l'opérateur |
| **ISP1** | Loopback3 | `198.51.100.123/32` | - | NTP de l'opérateur |
| **LYO-SRV1** | e0 | `10.1.30.10/24` | `2001:db8:1:30::10/64` | LYO-CORE1 e1/0 |
| **LYO-RTR1** | Ethernet0/0 | `10.1.0.1/30` | `2001:db8:1:f1::1/64` | LYO-CORE1 e0/0 |
| **LYO-RTR1** | Ethernet0/1 | `203.0.113.2/30` | `2001:db8:cafe:1::2/64` | ISP1 e0/1 |
| **LYO-RTR1** | Ethernet0/2 | `10.1.0.5/30` | `2001:db8:1:f2::1/64` | LYO-CORE2 e0/0 |
| **LYO-RTR1** | Ethernet0/3 | `10.0.12.1/30` | `2001:db8:2:f012::1/64` | PAR-RTR1 e0/3 |
| **LYO-RTR1** | Loopback0 | `10.1.255.1/32` | `2001:db8:1:ffff::1/128` | Loopback (zone 1), DHCP et NTP de Lyon |
| **LYO-CORE1** | Ethernet0/0 | `10.1.0.2/30` | `2001:db8:1:f1::2/64` | LYO-RTR1 e0/0 |
| **LYO-CORE1** | Ethernet0/1 | - | - | LYO-SW2 e0/1 |
| **LYO-CORE1** | Ethernet0/2 | - | - | LYO-SW2 e0/2 |
| **LYO-CORE1** | Ethernet0/3 | - | - | LYO-CORE2 e0/3 |
| **LYO-CORE1** | Ethernet1/0 | - | - | LYO-SRV1 e0 |
| **LYO-CORE1** | Ethernet1/1 | - | - | LYO-SW3 e0/1 |
| **LYO-CORE1** | Ethernet1/2 | - | - | LYO-SW3 e0/2 |
| **LYO-CORE1** | Ethernet1/3 | - | - | LYO-CORE2 e1/3 |
| **LYO-CORE1** | Loopback0 | `10.1.255.2/32` | `2001:db8:1:ffff::2/128` | Loopback (zone 1) |
| **LYO-CORE1** | Vlan10 | `10.1.10.252/24` | `2001:db8:1:10::252/64` | VLAN 10 (VIP .254) |
| **LYO-CORE1** | Vlan20 | `10.1.20.252/24` | `2001:db8:1:20::252/64` | VLAN 20 (VIP .254) |
| **LYO-CORE1** | Vlan30 | `10.1.30.252/24` | `2001:db8:1:30::252/64` | VLAN 30 (VIP .254) |
| **LYO-CORE1** | Vlan40 | `10.1.40.252/24` | `2001:db8:1:40::252/64` | VLAN 40 (VIP .254) |
| **LYO-CORE1** | Vlan99 | `10.1.99.252/24` | - | VLAN 99 (VIP .254) |
| **LYO-CORE2** | Ethernet0/0 | `10.1.0.6/30` | `2001:db8:1:f2::3/64` | LYO-RTR1 e0/2 |
| **LYO-CORE2** | Ethernet0/1 | - | - | LYO-SW2 e1/2 |
| **LYO-CORE2** | Ethernet0/2 | - | - | LYO-SW3 e1/2 |
| **LYO-CORE2** | Ethernet0/3 | - | - | LYO-CORE1 e0/3 |
| **LYO-CORE2** | Ethernet1/3 | - | - | LYO-CORE1 e1/3 |
| **LYO-CORE2** | Loopback0 | `10.1.255.3/32` | `2001:db8:1:ffff::3/128` | Loopback (zone 1) |
| **LYO-CORE2** | Vlan10 | `10.1.10.253/24` | `2001:db8:1:10::253/64` | VLAN 10 (VIP .254) |
| **LYO-CORE2** | Vlan20 | `10.1.20.253/24` | `2001:db8:1:20::253/64` | VLAN 20 (VIP .254) |
| **LYO-CORE2** | Vlan30 | `10.1.30.253/24` | `2001:db8:1:30::253/64` | VLAN 30 (VIP .254) |
| **LYO-CORE2** | Vlan40 | `10.1.40.253/24` | `2001:db8:1:40::253/64` | VLAN 40 (VIP .254) |
| **LYO-CORE2** | Vlan99 | `10.1.99.253/24` | - | VLAN 99 (VIP .254) |
| **LYO-SW2** | Ethernet0/1 | - | - | LYO-CORE1 e0/1 |
| **LYO-SW2** | Ethernet0/2 | - | - | LYO-CORE1 e0/2 |
| **LYO-SW2** | Ethernet1/0 | - | - | PC-ADM1 eth0 |
| **LYO-SW2** | Ethernet1/1 | - | - | PC-USR1 eth0 |
| **LYO-SW2** | Ethernet1/2 | - | - | LYO-CORE2 e0/1 |
| **LYO-SW2** | Vlan99 | `10.1.99.12/24` | - | Management |
| **LYO-SW3** | Ethernet0/1 | - | - | LYO-CORE1 e1/1 |
| **LYO-SW3** | Ethernet0/2 | - | - | LYO-CORE1 e1/2 |
| **LYO-SW3** | Ethernet1/0 | - | - | PC-USR2 eth0 |
| **LYO-SW3** | Ethernet1/2 | - | - | LYO-CORE2 e0/2 |
| **LYO-SW3** | Vlan99 | `10.1.99.13/24` | - | Management |
| **PC-ADM1** | eth0 | - | - | LYO-SW2 e1/0 |
| **PC-USR1** | eth0 | - | - | LYO-SW2 e1/1 |
| **PC-USR2** | eth0 | - | - | LYO-SW3 e1/0 |
| **PAR-RTR1** | Ethernet0/0 | `10.2.250.1/30` | `2001:db8:2:f001::1/64` | PAR-CORE1 e0/0 |
| **PAR-RTR1** | Ethernet0/1 | `203.0.113.6/30` | `2001:db8:cafe:2::2/64` | ISP1 e0/2 |
| **PAR-RTR1** | Ethernet0/2 | `10.2.250.5/30` | `2001:db8:2:f002::1/64` | PAR-CORE2 e0/0 |
| **PAR-RTR1** | Ethernet0/3 | `10.0.12.2/30` | `2001:db8:2:f012::2/64` | LYO-RTR1 e0/3 |
| **PAR-RTR1** | Loopback0 | `10.2.255.1/32` | `2001:db8:2:ffff::1/128` | Loopback (zone 0), DHCP et NTP de Paris |
| **PAR-CORE1** | Ethernet0/0 | `10.2.250.2/30` | `2001:db8:2:f001::2/64` | PAR-RTR1 e0/0 |
| **PAR-CORE1** | Ethernet0/1 | `10.2.250.9/30` | `2001:db8:2:f003::1/64` | PAR-CORE2 e0/1 |
| **PAR-CORE1** | Ethernet0/2 | `10.2.250.13/30` | `2001:db8:2:f004::1/64` | PAR-DIST1 e0/0 |
| **PAR-CORE1** | Ethernet0/3 | `10.2.250.17/30` | `2001:db8:2:f005::1/64` | PAR-DIST2 e0/0 |
| **PAR-CORE1** | Loopback0 | `10.2.255.2/32` | `2001:db8:2:ffff::2/128` | Loopback (zone 0) |
| **PAR-CORE2** | Ethernet0/0 | `10.2.250.6/30` | `2001:db8:2:f002::2/64` | PAR-RTR1 e0/2 |
| **PAR-CORE2** | Ethernet0/1 | `10.2.250.10/30` | `2001:db8:2:f003::2/64` | PAR-CORE1 e0/1 |
| **PAR-CORE2** | Ethernet0/2 | `10.2.250.21/30` | `2001:db8:2:f006::1/64` | PAR-DIST1 e0/1 |
| **PAR-CORE2** | Ethernet0/3 | `10.2.250.25/30` | `2001:db8:2:f007::1/64` | PAR-DIST2 e0/1 |
| **PAR-CORE2** | Loopback0 | `10.2.255.3/32` | `2001:db8:2:ffff::3/128` | Loopback (zone 0) |
| **PAR-DIST1** | Ethernet0/0 | `10.2.250.14/30` | `2001:db8:2:f004::2/64` | PAR-CORE1 e0/2 |
| **PAR-DIST1** | Ethernet0/1 | `10.2.250.22/30` | `2001:db8:2:f006::2/64` | PAR-CORE2 e0/2 |
| **PAR-DIST1** | Ethernet0/2 | - | - | PAR-DIST2 e0/2 |
| **PAR-DIST1** | Ethernet0/3 | - | - | PAR-DIST2 e0/3 |
| **PAR-DIST1** | Ethernet1/0 | - | - | PAR-ACC1 e0/1 |
| **PAR-DIST1** | Ethernet1/1 | - | - | PAR-ACC2 e0/1 |
| **PAR-DIST1** | Loopback0 | `10.2.255.4/32` | `2001:db8:2:ffff::4/128` | Loopback (zone 0) |
| **PAR-DIST1** | Vlan10 | `10.2.10.252/24` | `2001:db8:2:10::252/64` | VLAN 10 (VIP .254) |
| **PAR-DIST1** | Vlan20 | `10.2.20.252/24` | `2001:db8:2:20::252/64` | VLAN 20 (VIP .254) |
| **PAR-DIST1** | Vlan40 | `10.2.40.252/24` | `2001:db8:2:40::252/64` | VLAN 40 (VIP .254) |
| **PAR-DIST1** | Vlan99 | `10.2.99.252/24` | - | VLAN 99 (VIP .254) |
| **PAR-DIST2** | Ethernet0/0 | `10.2.250.18/30` | `2001:db8:2:f005::2/64` | PAR-CORE1 e0/3 |
| **PAR-DIST2** | Ethernet0/1 | `10.2.250.26/30` | `2001:db8:2:f007::2/64` | PAR-CORE2 e0/3 |
| **PAR-DIST2** | Ethernet0/2 | - | - | PAR-DIST1 e0/2 |
| **PAR-DIST2** | Ethernet0/3 | - | - | PAR-DIST1 e0/3 |
| **PAR-DIST2** | Ethernet1/0 | - | - | PAR-ACC1 e0/2 |
| **PAR-DIST2** | Ethernet1/1 | - | - | PAR-ACC2 e0/2 |
| **PAR-DIST2** | Loopback0 | `10.2.255.5/32` | `2001:db8:2:ffff::5/128` | Loopback (zone 0) |
| **PAR-DIST2** | Vlan10 | `10.2.10.253/24` | `2001:db8:2:10::253/64` | VLAN 10 (VIP .254) |
| **PAR-DIST2** | Vlan20 | `10.2.20.253/24` | `2001:db8:2:20::253/64` | VLAN 20 (VIP .254) |
| **PAR-DIST2** | Vlan40 | `10.2.40.253/24` | `2001:db8:2:40::253/64` | VLAN 40 (VIP .254) |
| **PAR-DIST2** | Vlan99 | `10.2.99.253/24` | - | VLAN 99 (VIP .254) |
| **PAR-ACC1** | Ethernet0/1 | - | - | PAR-DIST1 e1/0 |
| **PAR-ACC1** | Ethernet0/2 | - | - | PAR-DIST2 e1/0 |
| **PAR-ACC1** | Ethernet1/0 | - | - | PC-PAR1 eth0 |
| **PAR-ACC1** | Vlan99 | `10.2.99.11/24` | - | Management |
| **PAR-ACC2** | Ethernet0/1 | - | - | PAR-DIST1 e1/1 |
| **PAR-ACC2** | Ethernet0/2 | - | - | PAR-DIST2 e1/1 |
| **PAR-ACC2** | Ethernet1/0 | - | - | PC-PAR2 eth0 |
| **PAR-ACC2** | Vlan99 | `10.2.99.12/24` | - | Management |
| **PC-PAR1** | eth0 | - | - | PAR-ACC1 e1/0 |
| **PC-PAR2** | eth0 | - | - | PAR-ACC2 e1/0 |
<!-- labgen:addressing:end -->

### Paris (site 2)

| VLAN | Nom | IPv4 | IPv6 | DIST1 / DIST2 / virtuelle | Adressage des hôtes |
|---|---|---|---|---|---|
| 10 | ADMIN | 10.2.10.0/24 | 2001:db8:2:10::/64 | .252 / .253 / **.254** | DHCP (IPv4), SLAAC (IPv6) |
| 20 | USERS | 10.2.20.0/24 | 2001:db8:2:20::/64 | .252 / .253 / **.254** | DHCP, SLAAC |
| 40 | VOIX | 10.2.40.0/24 | 2001:db8:2:40::/64 | .252 / .253 / **.254** | DHCP, SLAAC |
| 99 | MGMT | 10.2.99.0/24 | *(IPv4 seulement)* | .252 / .253 / **.254** | Fixe (PAR-ACC1 `.11`, PAR-ACC2 `.12`), pas d'accès Internet |
| 666 / 999 | PARKING / NATIF | - | - | - | - |

| Élément | Valeur |
|---|---|
| Liens routés de Paris | `10.2.250.0/24` découpé en /30 (voir le tableau ci-dessus) ; en IPv6, un /64 par lien dans `2001:db8:2:f000::/52` (`f001` à `f007`) |
| Loopbacks de Paris | PAR-RTR1 `10.2.255.1`, PAR-CORE1 `.2`, PAR-CORE2 `.3`, PAR-DIST1 `.4`, PAR-DIST2 `.5` ; en IPv6 `2001:db8:2:ffff::1` à `::5` |
| Link-local à Paris | `FE80::2:1` (PAR-RTR1), `FE80::2:2` et `FE80::2:3` (cœurs), `FE80::2:4` et `FE80::2:5` (distributions) |
| Liaison louée | `10.0.12.0/30` (LYO-RTR1 `.1`, PAR-RTR1 `.2`) ; `2001:db8:2:f012::/64` (`::1`, `::2`) |
| Internet de Paris | `203.0.113.4/30` (ISP1 `.5`, PAR-RTR1 `.6`) ; `2001:db8:cafe:2::/64` (ISP1 `::1`, PAR-RTR1 `::2`) |
| Lyon | Inchangé (voir NetCorp 02) |

**Identifiants** (inchangés) : utilisateur `admin`, mot de passe et enable secret `NetCorp!2026`.

### Architecture OSPF validée

| Zone | Contenu | Particularités |
|---|---|---|
| 0 | PAR-RTR1, cœurs de Paris, liens montants et Loopback0 des distributions, liaison louée (côté LYO-RTR1 aussi) | Liaison louée authentifiée |
| 1 | Tout Lyon : interfaces de LYO-RTR1 vers les cœurs et sa Loopback0, LYO-CORE1, LYO-CORE2 | *Totally stubby* ; Lyon annoncé en un seul préfixe |
| 2 | SVI des distributions de Paris (VLAN 10, 20, 40, 99) | Annoncée en un seul préfixe par chaque distribution |

## Mise en place

1. Importe `eve/Lab-NC-03-NetCorp-03.zip` et démarre tous les nœuds (19 nœuds : prévois le budget « L » de [l'installation](../../docs/installation-eve.md)).
2. **Lyon** démarre avec la configuration finale de NetCorp 02. Le port e0/3 de LYO-RTR1, raccordé à la liaison louée, n'est pas configuré.
3. **ISP1** est prêt : lien vers Paris et route du préfixe `2001:db8:2::/48`. Ne le modifie pas.
4. **Paris**, tel que livré par l'intégrateur :
   - PAR-RTR1, PAR-CORE1 et PAR-CORE2 : socle commun (comptes, SSH, bannière), interfaces décrites et éteintes ;
   - PAR-DIST1 et PAR-DIST2 : niveau 2 seulement (VLAN, Po1 entre eux, trunks vers l'accès), liens vers le cœur éteints ;
   - PAR-ACC1 et PAR-ACC2 : configuration d'accès complète, au standard NetCorp, d'après l'intégrateur.
5. Les clés SSH ne font pas partie des configurations : génère-les sur chaque équipement. LYO-SRV1 repart d'une image vierge : refais sa configuration de NetCorp 02.

## Cahier des charges

### A. Réception de la livraison de l'intégrateur (10 points)

| N° | Exigence | Pts |
|---|---|---|
| A1 | Le niveau 2 de Paris est contrôlé et conforme au standard NetCorp : Po1 en LACP avec **ses deux liens** actifs, tous les trunks avec VLAN natif 999 et VLAN 10, 20, 40, 99 autorisés, aucune incohérence signalée par CDP. Les défauts trouvés sont corrigés. | 6 |
| A2 | Les défauts de la livraison sont consignés dans les réserves du livrable (section 3), avec la preuve et la correction. | 4 |

### B. Cœur et bloc de distribution de Paris (25 points)

| N° | Exigence | Pts |
|---|---|---|
| B1 | Liens routés en /30 et loopbacks conformes au plan, en IPv4 et en IPv6 ; ports inutilisés dans le VLAN 666, éteints, description `INUTILISE`. | 5 |
| B2 | Les distributions routent, avec une SVI par VLAN (`.252` et `.253`). | 3 |
| B3 | HSRP version 2 dans les VLAN 10, 20, 40 et 99 : adresse virtuelle `.254`, groupe = VLAN, *hello* 1 s, *hold* 3 s, préemption partout. DIST1 actif pour 10 et 99, DIST2 pour 20 et 40 (priorité 110, délai de préemption de 30 s). | 6 |
| B4 | Une distribution ne cède ses groupes (décrément de 20) que si elle perd **ses deux** liens vers le cœur. La détection ne doit pas dépendre de l'état des interfaces. | 5 |
| B5 | Spanning tree aligné sur HSRP (racine 4096 et secours 8192) ; Root Guard sur les trunks des distributions vers l'accès. | 3 |
| B6 | Les distributions relaient le DHCP vers la Loopback0 de PAR-RTR1. | 3 |

### C. OSPF multizone (30 points)

| N° | Exigence | Pts |
|---|---|---|
| C1 | Zones conformes à l'architecture validée. Tous les liens routés en `point-to-point`, interfaces passives par défaut. Adjacences uniquement sur les liens routés, la liaison louée et le VLAN 99 (entre cœurs de Lyon, entre distributions de Paris). | 8 |
| C2 | Lyon est migré de la zone 0 vers la zone 1, en production, en suivant ton plan de migration. | 5 |
| C3 | La zone 1 est *totally stubby* : les cœurs de Lyon n'ont qu'une route par défaut et leurs routes intrazone. | 4 |
| C4 | Résumés : Paris ne voit Lyon que sous la forme `10.1.0.0/16` ; le reste du domaine ne voit la zone 2 que sous la forme `10.2.0.0/17`, annoncée par les deux distributions. | 6 |
| C5 | Chaque site sort sur Internet par son propre accès. PAR-RTR1 et LYO-RTR1 annoncent chacun une route par défaut, de métrique 10 et 100 respectivement. | 4 |
| C6 | OSPF est authentifié sur la liaison louée (*key chain* `OSPF-WAN`, HMAC-SHA-256, clé `Wan!NetCorp2026`). | 3 |

### D. IPv6 (15 points)

| N° | Exigence | Pts |
|---|---|---|
| D1 | Plan IPv6 de Paris appliqué, *link-local* manuelles comprises. | 4 |
| D2 | Les postes des VLAN 10, 20 et 40 de Paris obtiennent une adresse par SLAAC. | 2 |
| D3 | OSPFv3, processus 1, mêmes zones, même zone *totally stubby*, mêmes règles d'adjacence. Résumés `2001:db8:1::/48` (Lyon) et `2001:db8:2::/56` (zone 2). | 6 |
| D4 | Routes IPv6 par défaut vers ISP1 sur les deux routeurs de bordure, annoncées avec les mêmes métriques qu'en IPv4. | 3 |

### E. Services et administration (10 points)

| N° | Exigence | Pts |
|---|---|---|
| E1 | DHCP de Paris sur PAR-RTR1 : un pool par VLAN 10, 20 et 40, mêmes options qu'à Lyon. | 2 |
| E2 | PAT pour les VLAN 10, 20 et 40 de Paris sur PAR-RTR1. Le trafic entre les sites n'est jamais traduit. | 3 |
| E3 | NTP : PAR-RTR1 sur ISP1, cœurs et distributions sur PAR-RTR1, accès sur les distributions. Tous les équipements de Paris envoient leurs journaux à LYO-SRV1. | 2 |
| E4 | L'ACL `MGMT-ACCESS` autorise aussi les VLAN 10 et 99 de Paris, sur **tous** les équipements NetCorp des deux sites. | 3 |

### F. Migration, recette et documentation (10 points)

| N° | Exigence | Pts |
|---|---|---|
| F1 | **Avant toute modification de Lyon**, rédige le plan de migration (section 1 de [`LIVRABLE.md`](LIVRABLE.md)) : ordre des étapes, vérifications, retour arrière, coupure estimée. | 4 |
| F2 | Exécute la recette et remplis le procès-verbal (section 2). | 4 |
| F3 | Sauvegarde, export des configurations et nouvelle version dans ton dépôt Git. | 2 |

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
>   - En VTP serveur/client, un switch avec un numéro de révision supérieur écrase la base de VLAN de tout le domaine : passe les nouveaux switches en `transparent` ou remets la révision à zéro (changer le nom de domaine) avant de les raccorder.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
<!-- labgen:pieges:end -->

## Recette (tests de validation)

| N° | Test | Résultat attendu |
|---|---|---|
| R1 | `ip dhcp` sur PC-PAR1 et PC-PAR2 | Adresse dans le bon VLAN, passerelle `.254`, bail visible sur PAR-RTR1 |
| R2 | `ip auto` sur PC-PAR1 et PC-PAR2 | Adresse dans le préfixe IPv6 du VLAN |
| R3 | PC-PAR1 → PC-ADM1 et LYO-SRV1, en IPv4 et en IPv6 | Ping OK |
| R4 | `trace 198.51.100.1` depuis PC-PAR1, puis depuis PC-ADM1 | Sortie par PAR-RTR1 pour l'un, par LYO-RTR1 pour l'autre |
| R5 | `show ip route ospf` sur PAR-CORE1 | Lyon = `O IA 10.1.0.0/16` seulement ; `O*E2 0.0.0.0/0` de métrique 10 |
| R6 | `show ip route ospf` et `show ip ospf database database-summary` sur LYO-CORE1 | Routes intrazone et `O*IA 0.0.0.0/0` uniquement ; aucun LSA de type 5 ni de type 3 hormis le défaut |
| R7 | `show ip route 10.2.0.0 255.255.128.0` sur PAR-RTR1 | Deux chemins (via les deux cœurs) |
| R8 | `show ipv6 route ospf` sur PAR-RTR1 et LYO-RTR1 | `2001:DB8:1::/48` et `2001:DB8:2::/56` résumés |
| R9 | Ping continu PC-PAR1 → LYO-SRV1. Coupe le lien PAR-DIST1 ↔ PAR-CORE1 (les deux côtés), puis le lien PAR-DIST1 ↔ PAR-CORE2 | Après la 1re coupure, DIST1 reste actif. Après la 2e, DIST2 devient actif pour les VLAN 10 et 99. Coupure de quelques secondes au plus à chaque étape |
| R10 | `show ip ospf interface Ethernet0/3` sur les deux routeurs de bordure ; puis clé erronée sur un côté | Authentification HMAC-SHA-256 ; avec une clé fausse, l'adjacence tombe |
| R11 | `ping 10.2.99.11 -P 6 -p 22` depuis PC-PAR1 puis PC-PAR2 ; `ssh admin@10.2.99.11` depuis LYO-SRV1 | OK, **refusé**, OK |
| R12 | `show ntp status` sur PAR-ACC1 ; journaux des équipements de Paris sur LYO-SRV1 | Synchronisé (strate 5) ; journaux reçus |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `ip dhcp` sur PC-PAR1 et PC-PAR2 → Adresse dans le bon VLAN, passerelle `.254`, bail visible sur PAR-RTR1
> - [ ] `ip auto` sur PC-PAR1 et PC-PAR2 → Adresse dans le préfixe IPv6 du VLAN
> - [ ] PC-PAR1 → PC-ADM1 et LYO-SRV1, en IPv4 et en IPv6 → Ping OK
> - [ ] `trace 198.51.100.1` depuis PC-PAR1, puis depuis PC-ADM1 → Sortie par PAR-RTR1 pour l'un, par LYO-RTR1 pour l'autre
> - [ ] `show ip route ospf` sur PAR-CORE1 → Lyon = `O IA 10.1.0.0/16` seulement ; `O*E2 0.0.0.0/0` de métrique 10
> - [ ] `show ip route ospf` et `show ip ospf database database-summary` sur LYO-CORE1 → Routes intrazone et `O*IA 0.0.0.0/0` uniquement ; aucun LSA de type 5 ni de type 3 hormis le défaut
> - [ ] `show ip route 10.2.0.0 255.255.128.0` sur PAR-RTR1 → Deux chemins (via les deux cœurs)
> - [ ] `show ipv6 route ospf` sur PAR-RTR1 et LYO-RTR1 → `2001:DB8:1::/48` et `2001:DB8:2::/56` résumés
> - [ ] Ping continu PC-PAR1 → LYO-SRV1. Coupe le lien PAR-DIST1 ↔ PAR-CORE1 (les deux côtés), puis le lien PAR-DIST1 ↔ PAR-CORE2 → Après la 1re coupure, DIST1 reste actif. Après la 2e, DIST2 devient actif pour les VLAN 10 et 99. Coupure de quelques secondes au plus à chaque étape
> - [ ] `show ip ospf interface Ethernet0/3` sur les deux routeurs de bordure ; puis clé erronée sur un côté → Authentification HMAC-SHA-256 ; avec une clé fausse, l'adjacence tombe
> - [ ] `ping 10.2.99.11 -P 6 -p 22` depuis PC-PAR1 puis PC-PAR2 ; `ssh admin@10.2.99.11` depuis LYO-SRV1 → OK, refusé, OK
> - [ ] `show ntp status` sur PAR-ACC1 ; journaux des équipements de Paris sur LYO-SRV1 → Synchronisé (strate 5) ; journaux reçus
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
>
> **Récapitulatif** : note-toi sur 100 avec le barème du cahier des charges (Réception de la livraison de l'intégrateur · Cœur et bloc de distribution de Paris · OSPF multizone · IPv6 · Services et administration · Migration, recette et documentation) ; en dessous de 80, refais les parties faibles avant de passer à la suite.
<!-- labgen:bilan:end -->

## Conseils

- **Construis Paris à part**, sans la liaison louée : zones 0 et 2, HSRP, DHCP, NAT, IPv6. Tant que la liaison est éteinte, rien ne peut perturber Lyon.
- **L'ordre de la migration de Lyon compte.** Que devient la route par défaut des cœurs de Lyon si la zone 1 est *stub* mais que LYO-RTR1 n'a encore aucune adjacence dans la zone 0 ? (lab 2.07, tâche 1).
- Un changement de zone ou de type de zone fait tomber les adjacences tant que les deux côtés ne sont pas d'accord : prépare les commandes, applique-les vite.
- Avant de modifier `MGMT-ACCESS` à distance, garde une console ouverte.
- Valide chaque couche avant la suivante : niveau 2, liens routés, OSPF zone par zone, résumés, puis services.

## Pour aller plus loin

- Paris et Lyon ont chacun un seul accès Internet. Fais en sorte que Paris sorte par Lyon si son accès tombe : quelles conditions faut-il réunir sur la route par défaut annoncée ? (C'est l'objet de NetCorp 04.)
- Authentifie aussi OSPFv3 sur la liaison louée.
- Ajoute BFD sur la liaison louée et sur les liens du cœur de Paris.

## Solution

[SOLUTION.md](SOLUTION.md) (avec un exemple de plan de migration) et [`configs/solution/`](configs/solution/). Les configurations finales servent de configuration initiale à NetCorp 04.
