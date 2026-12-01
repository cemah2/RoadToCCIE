# Lab 3.09 · VXLAN BGP EVPN : routes de type 2, 3 et 5, passerelle anycast

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | ENCOR v1.2 2.3.b (VXLAN) ; hors CCIE EI : data center (DCCOR, DCIE) |
| **Prérequis** | Lab 3.08 (VXLAN), lab 2.17 (MP-BGP) |
| **Technologies** | BGP EVPN (`l2vpn evpn`), spines réflecteurs de routes, découverte des VTEP (route de type 3) et réplication à la source par BGP, routes de type 2 (MAC et MAC/IP), suppression d'ARP, VRF de locataire et L3VNI, routage symétrique (*symmetric IRB*), passerelle *anycast* distribuée, `rd auto` et `route-target auto` |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : BGP EVPN (`l2vpn evpn`) · spines réflecteurs de routes · découverte des VTEP (route de type 3) et réplication à la source par BGP · routes de type 2 (MAC et MAC/IP) · suppression d'ARP · VRF de locataire et L3VNI · routage symétrique (*symmetric IRB*) · passerelle *anycast* distribuée · `rd auto` et `route-target auto`
> - **Points du blueprint** : ENCOR v1.2 2.3.b (VXLAN) ; hors CCIE EI : data center (DCCOR, DCIE)
> - **Avant de commencer** : Lab 3.08 (VXLAN), lab 2.17 (MP-BGP)
> - **Au programme** : 7 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 1 h 45 · P3 ≈ 1 h 45 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le *flood and learn* (lab 3.08) inonde pour apprendre, et route les serveurs par une passerelle centrale. NetCorp passe au standard de toutes les fabrics modernes : **BGP EVPN**. Chaque leaf **annonce** les serveurs qu'il voit (MAC et IP), chaque leaf est la **passerelle** de ses serveurs, et le trafic entre VLAN est routé dès le premier leaf.

## Objectifs

- Monter l'overlay BGP EVPN avec les spines en réflecteurs de routes.
- Étendre deux VLAN par des L2VNI avec un plan de contrôle, et lire les routes EVPN qui les décrivent.
- Router entre VLAN avec une VRF de locataire, une L3VNI et une passerelle *anycast*.
- Expliquer le routage symétrique et la suppression d'ARP.

## Topologie

![Topologie du lab 3.09](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 4 × Nexus 9000v NX-OS 10.5, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~32.0 Go · Fichier EVE : [`eve/Lab-3-09-VXLAN-EVPN.zip`](eve/Lab-3-09-VXLAN-EVPN.zip)  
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
| **LEAF1** | Vlan10 | `10.80.10.1/24` | Passerelle anycast VLAN 10 (VRF TENANT-A) |
| **LEAF1** | Vlan20 | `10.80.20.1/24` | Passerelle anycast VLAN 20 (VRF TENANT-A) |
| **LEAF1** | loopback0 | `10.70.0.11/32` | Router-ID |
| **LEAF1** | loopback1 | `10.70.1.11/32` | Source VTEP (nve1) |
| **LEAF2** | Ethernet1/1 | `10.70.10.3/31` | SPINE1 Eth1/2 |
| **LEAF2** | Ethernet1/2 | `10.70.10.7/31` | SPINE2 Eth1/2 |
| **LEAF2** | Ethernet1/5 | - | H2 eth0 |
| **LEAF2** | Ethernet1/6 | - | H4 eth0 |
| **LEAF2** | Vlan10 | `10.80.10.1/24` | Passerelle anycast VLAN 10 (VRF TENANT-A) |
| **LEAF2** | Vlan20 | `10.80.20.1/24` | Passerelle anycast VLAN 20 (VRF TENANT-A) |
| **LEAF2** | loopback0 | `10.70.0.12/32` | Router-ID |
| **LEAF2** | loopback1 | `10.70.1.12/32` | Source VTEP (nve1) |
| **H1** | eth0 | - | LEAF1 Eth1/5 |
| **H3** | eth0 | - | LEAF1 Eth1/6 |
| **H2** | eth0 | - | LEAF2 Eth1/5 |
| **H4** | eth0 | - | LEAF2 Eth1/6 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Underlay | Celui du lab 3.07 (OSPF, BFD) ; VTEP : loopback 1 (`10.70.1.11` et `.12`) |
| Overlay | iBGP AS 65070, famille `l2vpn evpn`, sessions entre loopbacks 0 ; SPINE1 et SPINE2 réflecteurs |
| VLAN 10 | L2VNI 10010, `10.80.10.0/24`, passerelle *anycast* `.1` |
| VLAN 20 | L2VNI 10020, `10.80.20.0/24`, passerelle *anycast* `.1` |
| VRF `TENANT-A` | L3VNI 50001 (VLAN 3001) |
| MAC de la passerelle *anycast* | `0000.2222.3333`, identique sur tous les leaves |
| BUM | Réplication à la source, liste de VTEP apprise par BGP |

## Mise en place

1. Importe `eve/Lab-3-09-VXLAN-EVPN.zip` et démarre tous les nœuds (4 Nexus).
2. Les Nexus démarrent avec l'underlay du lab 3.07, les VLAN 10 et 20 et les ports des serveurs. Les serveurs ont pour passerelle `.1`.

## Tâches

### Partie 1 : l'overlay

**Tâche 1.** Active `nv overlay evpn` et BGP sur les quatre Nexus. Monte les sessions iBGP EVPN des leaves vers les deux spines (source loopback 0, communautés standard et étendues), les spines en réflecteurs. Vérifie `show bgp l2vpn evpn summary`. Pourquoi les spines n'ont-ils besoin d'aucun VTEP ?

### Partie 2 : le niveau 2

**Tâche 2.** Sur les leaves : VLAN 10 et 20 associés aux VNI 10010 et 10020, instances `evpn` avec `rd auto` et `route-target … auto`, interface `nve1` en `host-reachability protocol bgp`, réplication à la source **par BGP**. Avant tout trafic, lis `show nve peers` et `show bgp l2vpn evpn route-type 3`. Comment LEAF1 a-t-il découvert LEAF2 ?

**Tâche 3.** Depuis H1, `ping 10.80.10.12`. Lis sur LEAF1 `show bgp l2vpn evpn route-type 2`, `show l2route evpn mac all` et `show mac address-table vlan 10`. Que contiennent les deux routes de type 2 de H2 ? Quel RD et quels RT voit-on ? D'où viennent-ils ?

**Tâche 4.** Active la suppression d'ARP (`suppress-arp`). Vide la table ARP de H1 et pingue de nouveau H2. Lis `show ip arp suppression-cache detail` sur LEAF1. Qui a répondu à l'ARP de H1 ?

### Partie 3 : le niveau 3

**Tâche 5.** Crée la VRF `TENANT-A` (L3VNI 50001, VLAN 3001, `route-target both auto evpn`), la MAC *anycast*, les SVI 10 et 20 en passerelle *anycast* et la SVI 3001. Associe la L3VNI à `nve1`. Depuis H1 : `ping 10.80.10.1`, puis `ping 10.80.20.14` (H4, autre VLAN, autre leaf).

**Tâche 6.** Lis `show ip route vrf TENANT-A` sur LEAF1. D'où viennent les routes `/32` ? Que montre `show bgp l2vpn evpn 10.80.20.14` (étiquettes, attribut *Router MAC*) ? Capture un paquet H1 → H4 sur un lien de la fabric : quel VNI porte-t-il ?

**Tâche 7.** *(Papier)* Routage asymétrique ou symétrique ? Rôle des routes de type 1, 4 et 5 (que ce lab n'utilise pas) ? Que se passe-t-il quand un serveur change de leaf (*MAC mobility*) ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show bgp l2vpn evpn summary` (LEAF1) | SPINE1 et SPINE2 établis, préfixes reçus |
| `show nve peers` (LEAF1) | `10.70.1.12` `Up`, `LearnType CP` |
| `show nve vni` (LEAF1) | 10010 et 10020 `Up`, mode `CP` ; 50001 `Up`, type `L3 [TENANT-A]` |
| `show l2route evpn mac all` (LEAF1) | MAC de H2 et H4 vers `10.70.1.12`, origine `BGP` |
| `ping 10.80.20.14` (H1) | OK |
| `show ip route vrf TENANT-A` (LEAF1) | `10.80.10.12/32` et `10.80.20.14/32` via `10.70.1.12`, `segid: 50001` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show bgp l2vpn evpn summary` (LEAF1) → SPINE1 et SPINE2 établis, préfixes reçus
> - [ ] `show nve peers` (LEAF1) → `10.70.1.12` `Up`, `LearnType CP`
> - [ ] `show nve vni` (LEAF1) → 10010 et 10020 `Up`, mode `CP` ; 50001 `Up`, type `L3 [TENANT-A]`
> - [ ] `show l2route evpn mac all` (LEAF1) → MAC de H2 et H4 vers `10.70.1.12`, origine `BGP`
> - [ ] `ping 10.80.20.14` (H1) → OK
> - [ ] `show ip route vrf TENANT-A` (LEAF1) → `10.80.10.12/32` et `10.80.20.14/32` via `10.70.1.12`, `segid: 50001`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : BGP EVPN (`l2vpn evpn`) · spines réflecteurs de routes · découverte des VTEP (route de type 3) et réplication à la source par BGP · routes de type 2 (MAC et MAC/IP) · suppression d'ARP · VRF de locataire et L3VNI · routage symétrique (*symmetric IRB*) · passerelle *anycast* distribuée · `rd auto` et `route-target auto`.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 6 : symétrique</summary>

Le leaf d'entrée route vers le VNI de la **VRF** (L3VNI), le leaf de sortie route de nouveau vers le VLAN du serveur. Chaque leaf n'a besoin que des VLAN de ses propres serveurs.
</details>

## Pour aller plus loin

- Ajoute un troisième leaf sans le VLAN 10 : reçoit-il les routes du VNI 10010 ? Grâce à quoi ?
- Remplace la réplication à la source par le multicast du lab 3.08 (`mcast-group`).
- Utilise des *templates* de voisins BGP (`template peer`) pour factoriser la configuration des leaves.

## Questions d'entretien

1. Que transporte une route EVPN de type 2 ? De type 3 ? De type 5 ?
2. Pourquoi les spines n'ont-ils pas besoin d'être des VTEP ?
3. Qu'est-ce qu'une passerelle *anycast* distribuée, et pourquoi la même MAC partout ?
4. Différence entre routage symétrique et asymétrique ?
5. À quoi servent la L3VNI et l'attribut *Router MAC* ?
6. Comment fonctionne la suppression d'ARP ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
