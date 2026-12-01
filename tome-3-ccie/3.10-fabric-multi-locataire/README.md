# Lab 3.10 · Fabric VXLAN EVPN multi-locataire : VRF, routes de type 5 et leaf de bordure

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | ENCOR v1.2 2.2.a (VRF) et 2.3.b (VXLAN) ; hors CCIE EI : data center (DCCOR, DCIE) |
| **Prérequis** | Lab 3.09, lab 2.33 (segmentation et routeur de fusion) |
| **Technologies** | Plusieurs VRF dans une fabric EVPN (une L3VNI par locataire), VNI de niveau 2 étendu entre leaves, routes de type 5 (préfixes), `redistribute direct` avec *route-map*, leaf de bordure en VRF-Lite (sous-interfaces 802.1Q, une session eBGP par VRF), route par défaut par locataire, routeur de fusion, prévention de boucle d'AS |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Plusieurs VRF dans une fabric EVPN (une L3VNI par locataire) · VNI de niveau 2 étendu entre leaves · routes de type 5 (préfixes) · `redistribute direct` avec *route-map* · leaf de bordure en VRF-Lite (sous-interfaces 802.1Q, une session eBGP par VRF) · route par défaut par locataire · routeur de fusion · prévention de boucle d'AS
> - **Points du blueprint** : ENCOR v1.2 2.2.a (VRF) et 2.3.b (VXLAN) ; hors CCIE EI : data center (DCCOR, DCIE)
> - **Avant de commencer** : Lab 3.09, lab 2.33 (segmentation et routeur de fusion)
> - **Au programme** : 7 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 25 · P2 ≈ 45 min · P3 ≈ 2 h 50 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [Redistribution](../../docs/fiches/redistribution.md) · [BGP](../../docs/fiches/bgp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

La fabric du lab 3.09 accueille un second **locataire** : une filiale de NetCorp, dont les serveurs ne doivent jamais parler directement à ceux de la maison mère. Chaque locataire a sa VRF de bout en bout dans la fabric, et ne rejoint l'extérieur, ou l'autre locataire, qu'en passant par le **leaf de bordure** et un **routeur de fusion** (demain, un pare-feu).

## Objectifs

- Ajouter un locataire complet (VRF, L3VNI, VLAN, passerelle *anycast*).
- Annoncer des préfixes en routes de type 5 et lire la différence avec les routes de type 2.
- Raccorder chaque VRF à l'extérieur en VRF-Lite sur un leaf de bordure.
- Expliquer comment deux locataires communiquent, et pourquoi seulement par le routeur de fusion.

## Topologie

![Topologie du lab 3.10](topology.svg)

<!-- labgen:resources:start -->
**11 nœuds** : 4 × Nexus 9000v NX-OS 10.5, 6 × PC virtuel (VPCS), 1 × Routeur IOL-XE 17.15  
**RAM estimée** : ~32.6 Go · Fichier EVE : [`eve/Lab-3-10-Fabric-Multi-Locataire.zip`](eve/Lab-3-10-Fabric-Multi-Locataire.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SPINE1** | Ethernet1/1 | `10.70.10.0/31` | LEAF1 Eth1/1 |
| **SPINE1** | Ethernet1/2 | `10.70.10.2/31` | LEAF2 Eth1/1 |
| **SPINE1** | loopback0 | `10.70.0.1/32` | Router-ID |
| **SPINE2** | Ethernet1/1 | `10.70.10.4/31` | LEAF1 Eth1/2 |
| **SPINE2** | Ethernet1/2 | `10.70.10.6/31` | LEAF2 Eth1/2 |
| **SPINE2** | loopback0 | `10.70.0.2/32` | Router-ID |
| **LEAF1** | Ethernet1/1 | `10.70.10.1/31` | SPINE1 Eth1/1 |
| **LEAF1** | Ethernet1/2 | `10.70.10.5/31` | SPINE2 Eth1/1 |
| **LEAF1** | Ethernet1/5 | - | H1 eth0 |
| **LEAF1** | Ethernet1/6 | - | H3 eth0 |
| **LEAF1** | Ethernet1/7 | - | H5 eth0 |
| **LEAF1** | Vlan10 | `10.80.10.1/24` | Passerelle anycast VLAN 10 (VRF TENANT-A) |
| **LEAF1** | Vlan20 | `10.80.20.1/24` | Passerelle anycast VLAN 20 (VRF TENANT-A) |
| **LEAF1** | Vlan30 | `10.90.30.1/24` | Passerelle anycast VLAN 30 (VRF TENANT-B) |
| **LEAF1** | loopback0 | `10.70.0.11/32` | Router-ID |
| **LEAF1** | loopback1 | `10.70.1.11/32` | Source VTEP (nve1) |
| **LEAF2** | Ethernet1/1 | `10.70.10.3/31` | SPINE1 Eth1/2 |
| **LEAF2** | Ethernet1/2 | `10.70.10.7/31` | SPINE2 Eth1/2 |
| **LEAF2** | Ethernet1/5 | - | H2 eth0 |
| **LEAF2** | Ethernet1/6 | - | H4 eth0 |
| **LEAF2** | Ethernet1/7 | - | H6 eth0 |
| **LEAF2** | Ethernet1/8 | - | EXT e0/0 |
| **LEAF2** | Ethernet1/8.100 | `10.90.100.2/30` | Vers EXT, VRF TENANT-A |
| **LEAF2** | Ethernet1/8.200 | `10.90.200.2/30` | Vers EXT, VRF TENANT-B |
| **LEAF2** | Vlan10 | `10.80.10.1/24` | Passerelle anycast VLAN 10 (VRF TENANT-A) |
| **LEAF2** | Vlan20 | `10.80.20.1/24` | Passerelle anycast VLAN 20 (VRF TENANT-A) |
| **LEAF2** | Vlan30 | `10.90.30.1/24` | Passerelle anycast VLAN 30 (VRF TENANT-B) |
| **LEAF2** | loopback0 | `10.70.0.12/32` | Router-ID |
| **LEAF2** | loopback1 | `10.70.1.12/32` | Source VTEP (nve1) |
| **H1** | eth0 | - | LEAF1 Eth1/5 |
| **H3** | eth0 | - | LEAF1 Eth1/6 |
| **H2** | eth0 | - | LEAF2 Eth1/5 |
| **H4** | eth0 | - | LEAF2 Eth1/6 |
| **H5** | eth0 | - | LEAF1 Eth1/7 |
| **H6** | eth0 | - | LEAF2 Eth1/7 |
| **EXT** | Ethernet0/0 | - | LEAF2 Eth1/8 |
| **EXT** | Ethernet0/0.100 | `10.90.100.1/30` | Vers LEAF2, VRF TENANT-A |
| **EXT** | Ethernet0/0.200 | `10.90.200.1/30` | Vers LEAF2, VRF TENANT-B |
| **EXT** | Loopback1 | `198.51.100.1/24` | Internet (simulé) |
<!-- labgen:addressing:end -->

| Locataire | VRF, L3VNI | VLAN, L2VNI | Réseau | Serveurs |
|---|---|---|---|---|
| A (NetCorp) | `TENANT-A`, 50001 (VLAN 3001) | 10 → 10010, 20 → 10020 | `10.80.10.0/24`, `10.80.20.0/24` | H1 à H4 (lab 3.09) |
| B (filiale) | `TENANT-B`, 50002 (VLAN 3002) | 30 → 10030 | `10.90.30.0/24`, passerelle *anycast* `.1` | H5 (LEAF1), H6 (LEAF2) |

| Bordure | Valeur |
|---|---|
| LEAF2 Eth1/8 ↔ EXT e0/0 | Trunk 802.1Q : VLAN 100 pour `TENANT-A` (`10.90.100.0/30`), VLAN 200 pour `TENANT-B` (`10.90.200.0/30`) |
| BGP | Fabric AS 65070, EXT AS 65100 ; une session par VRF ; EXT envoie une route par défaut |
| Annonces vers EXT | `TENANT-A` : `10.80.0.0/16` jusqu'en `/24` ; `TENANT-B` : `10.90.30.0/24` ; jamais de `/32` |

## Mise en place

1. Importe `eve/Lab-3-10-Fabric-Multi-Locataire.zip` et démarre tous les nœuds (4 Nexus).
2. Spines et leaves démarrent dans l'état final du lab 3.09 (locataire A complet). EXT est prêt. LEAF1 Eth1/7, LEAF2 Eth1/7 et Eth1/8 ne sont pas configurés.

## Tâches

### Partie 1 : le second locataire

**Tâche 1.** Sur les deux leaves, crée la VRF `TENANT-B` (L3VNI 50002, VLAN 3002), le VLAN 30 (L2VNI 10030), sa passerelle *anycast* `10.90.30.1` et le port de H5 ou H6. Ajoute les VNI à `nve1` et à `evpn`. Depuis H5, `ping 10.90.30.16` (même VLAN, autre leaf) puis `ping 10.90.30.1`.

**Tâche 2.** Depuis H5, `ping 10.80.10.11` (H1, locataire A). Pourquoi est-ce impossible ? Lis `show ip route vrf TENANT-B` et `show bgp l2vpn evpn` : quel élément empêche les routes de A d'entrer dans B ?

### Partie 2 : les routes de type 5

**Tâche 3.** Dans chaque VRF, redistribue les réseaux des SVI (et eux seuls) dans BGP. Lis `show bgp l2vpn evpn route-type 5` : que contient une route de type 5, et en quoi diffère-t-elle d'une route de type 2 ? Pourquoi a-t-on besoin des deux ?

### Partie 3 : la bordure

**Tâche 4.** Sur LEAF2, configure Eth1/8 et ses deux sous-interfaces, chacune dans sa VRF, puis une session eBGP par VRF vers EXT. N'accepte que la route par défaut ; n'annonce que les réseaux du locataire, sans `/32`. Vérifie `show bgp vrf all summary` sur LEAF2 et `show ip bgp` sur EXT.

**Tâche 5.** Sur LEAF1, `show ip route 0.0.0.0/0 vrf TENANT-A`. D'où vient cette route, et sous quelle forme est-elle arrivée de LEAF2 ? Depuis H1, `ping 198.51.100.1`.

**Tâche 6.** Depuis H5, `ping 10.80.10.11`, puis `trace 10.80.10.11`. Le chemin passe-t-il par EXT ? Pourquoi `TENANT-B` ne reçoit-il pas d'EXT la route précise `10.80.10.0/24`, alors qu'EXT la connaît ?

**Tâche 7.** *(Papier)* Remplace EXT par un pare-feu : où mettre les règles entre locataires ? Quelles autres méthodes de fuite de routes entre VRF existent dans une fabric EVPN, et pourquoi le routeur de fusion reste-t-il le choix le plus courant ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
>   - Pare-feu à zones : tout trafic entre deux zones sans `zone-pair` est **jeté** ; le trafic vers le routeur lui-même (zone `self`) est permis par défaut jusqu'à ce qu'une zone-pair l'implique.
>   - Une interface sans zone ne parle pas à une interface avec zone, même sans politique : affecte toutes les interfaces concernées.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
> - **VLAN et trunks** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Un port en `switchport mode dynamic auto` des deux côtés ne formera **jamais** de trunk : au moins un côté doit être `desirable` ou `trunk`. Vérifie avec `show interfaces trunk`, pas seulement `show vlan`.
>   - Le VLAN natif doit être identique aux deux extrémités d'un trunk (`%CDP-4-NATIVE_VLAN_MISMATCH`) ; sinon le trafic non étiqueté change de VLAN en silence.
>   - Un VLAN qui n'existe pas dans la base du switch n'est pas transporté même s'il est autorisé sur le trunk : `show vlan brief` avant `show interfaces trunk`.
>   - `switchport trunk allowed vlan 10` **remplace** la liste ; pour ajouter, c'est `allowed vlan add 10`. Erreur classique qui coupe tous les autres VLAN.
> - **Routage inter-VLAN** ([fiche](../../docs/fiches/vlan-trunks.md))
>   - Une SVI reste `down/down` tant qu'aucun port actif n'appartient au VLAN (ou qu'un trunk ne l'autorise) : ce n'est pas un problème de configuration de la SVI.
>   - Sur un switch L3, `ip routing` n'est pas activé par défaut sur toutes les plateformes : sans lui, les SVI répondent au ping mais le routage entre VLAN ne se fait pas.
>   - En router-on-a-stick, `encapsulation dot1Q 10` se tape **avant** l'adresse IP sur la sous-interface, et le port physique doit être `no shutdown` sans adresse.
>   - Le VLAN natif en router-on-a-stick se déclare avec `encapsulation dot1Q 1 native` ; sinon le trafic non étiqueté est ignoré.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show nve vni` (LEAF1) | 10010, 10020, 10030 `Up` ; 50001 et 50002 en `L3` |
| `ping 10.90.30.16` (H5) | OK |
| `show bgp l2vpn evpn route-type 5` (LEAF1) | Réseaux des SVI des deux leaves, et `0.0.0.0/0` de LEAF2, dans chaque VRF |
| `show bgp vrf all summary` (LEAF2) | EXT établi dans `TENANT-A` et `TENANT-B` |
| `show ip bgp` (EXT) | `10.80.10.0/24`, `10.80.20.0/24`, `10.90.30.0/24` ; aucun `/32` |
| `trace 10.80.10.11` (H5) | Passe par `10.90.200.1` puis `10.90.100.2` (EXT) |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show nve vni` (LEAF1) → 10010, 10020, 10030 `Up` ; 50001 et 50002 en `L3`
> - [ ] `ping 10.90.30.16` (H5) → OK
> - [ ] `show bgp l2vpn evpn route-type 5` (LEAF1) → Réseaux des SVI des deux leaves, et `0.0.0.0/0` de LEAF2, dans chaque VRF
> - [ ] `show bgp vrf all summary` (LEAF2) → EXT établi dans `TENANT-A` et `TENANT-B`
> - [ ] `show ip bgp` (EXT) → `10.80.10.0/24`, `10.80.20.0/24`, `10.90.30.0/24` ; aucun `/32`
> - [ ] `trace 10.80.10.11` (H5) → Passe par `10.90.200.1` puis `10.90.100.2` (EXT)
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Plusieurs VRF dans une fabric EVPN (une L3VNI par locataire) · VNI de niveau 2 étendu entre leaves · routes de type 5 (préfixes) · `redistribute direct` avec *route-map* · leaf de bordure en VRF-Lite (sous-interfaces 802.1Q, une session eBGP par VRF) · route par défaut par locataire · routeur de fusion · prévention de boucle d'AS.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 6 : la boucle d'AS</summary>

EXT apprend `10.80.10.0/24` de la session `TENANT-A` (chemin d'AS `65070`) et le réannonce à la session `TENANT-B`… qui appartient au même AS 65070.
</details>

## Pour aller plus loin

- Mets une ACL sur EXT qui n'autorise entre locataires que HTTP et le *ping*.
- Ajoute un second leaf de bordure et une seconde session vers EXT : la route par défaut est alors en ECMP dans la fabric.
- Remplace la fuite par EXT par des *route-targets* importés croisés pour un réseau de services partagés (DNS, NTP) seulement.

## Questions d'entretien

1. Combien de L3VNI faut-il, et pourquoi une par VRF ?
2. Différence entre une route EVPN de type 2 et de type 5 ?
3. Qu'est-ce que le VRF-Lite sur un leaf de bordure ?
4. Pourquoi deux locataires d'une même fabric ne se voient-ils pas ?
5. Comment les faire communiquer de façon contrôlée ?
6. Pourquoi filtrer les `/32` vers l'extérieur ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
