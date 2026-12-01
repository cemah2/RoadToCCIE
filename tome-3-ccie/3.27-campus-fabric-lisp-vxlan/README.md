# Lab 3.27 · Campus fabric LISP/VXLAN sur Catalyst 9000v (SD-Access à la main)

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | ENCOR v1.2 1.3 (SD-Access), 2.3.a (LISP), 2.3.b (VXLAN) ; CCIE EI v1.1 2.1 (SD-Access : plans de contrôle et de données, sans Catalyst Center) ; hors CCIE EI : ENSDA |
| **Prérequis** | Labs 3.08 à 3.10 (VXLAN), lab 3.15 (IS-IS) |
| **Technologies** | Fabric de campus construite sans contrôleur : *underlay* IS-IS routé, *overlay* LISP (plan de contrôle : enregistrement, résolution, *map-cache*) et VXLAN (plan de données), rôles *edge*, *control plane* (MS/MR) et *border* (PxTR), VRF de fabric (instance 4099), passerelle *anycast*, `ip local-proxy-arp`, mobilité des hôtes (*dynamic-EID*), sortie de la fabric vers un routeur de fusion en eBGP |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Fabric de campus construite sans contrôleur : *underlay* IS-IS routé · *overlay* LISP (plan de contrôle : enregistrement, résolution, *map-cache*) et VXLAN (plan de données) · rôles *edge* · *control plane* (MS/MR) et *border* (PxTR) · VRF de fabric (instance 4099) · passerelle *anycast* · `ip local-proxy-arp` · mobilité des hôtes (*dynamic-EID*) · sortie de la fabric vers un routeur de fusion en eBGP
> - **Points du blueprint** : ENCOR v1.2 1.3 (SD-Access), 2.3.a (LISP), 2.3.b (VXLAN) ; CCIE EI v1.1 2.1 (SD-Access : plans de contrôle et de données, sans Catalyst Center) ; hors CCIE EI : ENSDA
> - **Avant de commencer** : Labs 3.08 à 3.10 (VXLAN), lab 3.15 (IS-IS)
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 35 min · P2 ≈ 35 min · P3 ≈ 2 h 15 · P4 ≈ 35 min · P5 ≈ 1 h 05 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [BGP](../../docs/fiches/bgp.md) · [Conception et architecture](../../docs/fiches/conception.md) · [MPLS et L3VPN](../../docs/fiches/mpls.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le campus de NetCorp grossit, et ses VLAN étendus sur plusieurs étages finissent par poser les problèmes habituels : boucles, diffusion, mobilité des postes, segmentation difficile. La direction a vu des présentations de **SD-Access** : une *fabric* dans laquelle chaque switch d'accès route, où les postes gardent leur adresse en changeant d'étage, et où les réseaux virtuels sont isolés.

Avant d'acheter Catalyst Center, l'équipe veut comprendre ce qu'il configure : tu construis la fabric **à la main**, sur trois Catalyst 9000v. C'est ce que Catalyst Center génère derrière ses écrans.

## Objectifs

- Construire l'*underlay* et comprendre pourquoi il est entièrement routé.
- Comprendre et configurer les trois rôles LISP de la fabric : *edge*, *control plane*, *border*.
- Suivre un enregistrement, une résolution et un *map-cache*.
- Faire sortir la fabric vers le reste du réseau, et observer la mobilité d'un hôte.

## Topologie

![Topologie du lab 3.27](topology.svg)

<!-- labgen:resources:start -->
**8 nœuds** : 3 × Catalyst 9000v 17.15, 1 × Routeur IOL-XE 17.15, 4 × PC virtuel (VPCS)  
**RAM estimée** : ~47.5 Go · Fichier EVE : [`eve/Lab-3-27-Campus-Fabric.zip`](eve/Lab-3-27-Campus-Fabric.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **BCP1** | GigabitEthernet1/0/1 | `10.250.1.0/31` | EDGE1 Gi1/0/1 |
| **BCP1** | GigabitEthernet1/0/2 | `10.250.1.2/31` | EDGE2 Gi1/0/1 |
| **BCP1** | GigabitEthernet1/0/3 | `10.250.9.1/30` | FUSION e0/0 |
| **BCP1** | GigabitEthernet1/0/3 | `10.250.9.1/30` | Vers FUSION (VRF CAMPUS) |
| **BCP1** | Loopback0 | `10.250.0.1/32` | RLOC |
| **EDGE1** | GigabitEthernet1/0/1 | `10.250.1.1/31` | BCP1 Gi1/0/1 |
| **EDGE1** | GigabitEthernet1/0/3 | - | PC-A1 eth0 |
| **EDGE1** | GigabitEthernet1/0/4 | - | PC-B1 eth0 |
| **EDGE1** | Loopback0 | `10.250.0.2/32` | RLOC |
| **EDGE1** | Vlan10 | `10.60.10.1/24` | Passerelle anycast VLAN 10 (VRF CAMPUS) |
| **EDGE1** | Vlan20 | `10.60.20.1/24` | Passerelle anycast VLAN 20 (VRF CAMPUS) |
| **EDGE2** | GigabitEthernet1/0/1 | `10.250.1.3/31` | BCP1 Gi1/0/2 |
| **EDGE2** | GigabitEthernet1/0/3 | - | PC-A2 eth0 |
| **EDGE2** | GigabitEthernet1/0/4 | - | PC-B2 eth0 |
| **EDGE2** | Loopback0 | `10.250.0.3/32` | RLOC |
| **EDGE2** | Vlan10 | `10.60.10.1/24` | Passerelle anycast VLAN 10 (VRF CAMPUS) |
| **EDGE2** | Vlan20 | `10.60.20.1/24` | Passerelle anycast VLAN 20 (VRF CAMPUS) |
| **FUSION** | Ethernet0/0 | `10.250.9.2/30` | BCP1 Gi1/0/3 |
| **FUSION** | Loopback1 | `198.51.100.1/24` | Services et Internet (simulés) |
| **PC-A1** | eth0 | - | EDGE1 Gi1/0/3 |
| **PC-B1** | eth0 | - | EDGE1 Gi1/0/4 |
| **PC-A2** | eth0 | - | EDGE2 Gi1/0/3 |
| **PC-B2** | eth0 | - | EDGE2 Gi1/0/4 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| *Underlay* | IS-IS niveau 2, liens en `/31`, MTU système 9100 ; RLOC = Loopback0 (`10.250.0.1` à `.3`) |
| *Overlay* | VRF `CAMPUS`, instance LISP **4099**, encapsulation VXLAN |
| Réseaux de la fabric (EID) | VLAN 10 UTILISATEURS `10.60.10.0/24`, VLAN 20 IMPRIMANTES `10.60.20.0/24`, passerelle `.1` sur chaque *edge* |
| Plan de contrôle | BCP1 : *map-server* et *map-resolver*, site `CAMPUS`, clé `Lisp!NC2026`, EID acceptés : `10.60.0.0/16` et plus précis |
| Bordure | BCP1 : PxTR ; eBGP AS 65060 (VRF `CAMPUS`) vers FUSION AS 65100 ; la fabric annonce `10.60.0.0/16`, FUSION envoie la route par défaut et `198.51.100.0/24` |

## Mise en place

1. Importe `eve/Lab-3-27-Campus-Fabric.zip`. Chaque Catalyst 9000v demande 4 vCPU et **18 Go** de RAM, et met une dizaine de minutes à démarrer.
2. Les ports de l'*underlay* sont adressés ; les VLAN existent sur les *edges* ; FUSION est configuré.

## Tâches

### Partie 1 : l'underlay

**Tâche 1.** Configure IS-IS (niveau 2, liens point à point, loopbacks annoncées) sur les trois commutateurs. Vérifie que chaque RLOC joint les autres. Pourquoi une MTU de 9100 ? Pourquoi aucun VLAN ne traverse l'*underlay* ?

### Partie 2 : le plan de contrôle

**Tâche 2.** Sur BCP1, configure le *map-server* et le *map-resolver* : site `CAMPUS`, clé, EID acceptés. Vérifie `show lisp site`.

### Partie 3 : les edges

**Tâche 3.** Sur EDGE1 et EDGE2 : VRF `CAMPUS`, locator-set (Loopback0), service IPv4 en VXLAN vers le MS/MR, instance 4099 avec un *dynamic-EID* par réseau, et les SVI en passerelle *anycast* (même adresse IP et même MAC sur les deux *edges*). Pourquoi la même MAC ?

**Tâche 4.** Fais un `ping` de PC-A1 vers sa passerelle. Que voit BCP1 dans `show lisp site detail` ? Et EDGE1 dans `show lisp instance-id 4099 dynamic-eid` ?

**Tâche 5.** `ping 10.60.10.12` (PC-A2, même réseau, autre *edge*) depuis PC-A1. Le premier paquet est-il perdu ? Lis `show lisp instance-id 4099 ipv4 map-cache` sur EDGE1 avant et après. Pourquoi faut-il `ip local-proxy-arp` dans une fabric sans VLAN étendu ?

**Tâche 6.** Capture le trafic entre BCP1 et EDGE2 pendant un `ping` de PC-B1 vers PC-B2 : en-têtes externes, port UDP, VNI. Quelle instance LISP retrouves-tu dans l'en-tête VXLAN ?

### Partie 4 : la bordure

**Tâche 7.** Sur BCP1 : PxTR, export des enregistrements dans la table de la VRF, eBGP vers FUSION avec un seul agrégat `10.60.0.0/16`. Sur les *edges*, la sortie par défaut vers la bordure (`use-petr`). Vérifie `ping 198.51.100.1` depuis PC-A1 et la table de FUSION.

### Partie 5 : la mobilité

**Tâche 8.** « Déplace » PC-A1 : éteins-le, puis donne son adresse (`10.60.10.11`) à PC-A2, branché sur EDGE2. Que deviennent l'enregistrement sur BCP1 et le *map-cache* de EDGE1 ? Qui prévient EDGE1, et comment (SMR) ? Remets les adresses d'origine.

**Tâche 9.** *(Papier)* Que manque-t-il pour un vrai SD-Access : segmentation par groupes (SGT, politiques), réseau virtuel de niveau 2 (instance `service ethernet`), intégration du Wi-Fi, authentification 802.1X, automatisation par Catalyst Center ? Que change LISP *Pub/Sub* par rapport au modèle ci-dessus ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
>   - En *flood and learn* multicast, chaque VNI doit être associé à un groupe (`mcast-group`) et PIM activé sur **tous** les liens de la fabric, y compris les loopbacks ; en *ingress replication*, les pairs sont listés à la main sur chaque VTEP.
>   - LISP : la résolution d'un EID passe par le MS/MR ; sans route vers le RLOC du site distant dans le sous-jacent, la carte est reçue mais le trafic est jeté (`show lisp … map-cache` montre un RLOC *down*).
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **Conception et architecture** ([fiche](../../docs/fiches/conception.md))
>   - Répondre avec une technologie avant d'avoir listé les **contraintes** (budget, compétences, continuité de service, croissance) : en module Design, la justification vaut plus que le choix.
>   - Oublier le plan de retour arrière et la fenêtre de maintenance dans une migration : une procédure sans critère de succès mesurable ni point de non-retour n'est pas une procédure.
>   - Une redondance qui partage un point unique (deux liens dans la même gaine, deux opérateurs sur le même dernier kilomètre, deux cœurs sur la même alimentation) n'est pas une redondance.
>   - Résumer les routes aux frontières **avant** de dessiner l'adressage : un plan d'adressage non hiérarchique rend tout résumé impossible après coup.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show isis neighbors` (BCP1) | EDGE1 et EDGE2 `UP` |
| `show lisp site` (BCP1) | Site `CAMPUS`, EID `/32` des quatre PC enregistrés par leur *edge* |
| `show lisp instance-id 4099 ipv4 map-cache` (EDGE1, après le *ping*) | `10.60.10.12/32` vers le RLOC `10.250.0.3` |
| `ping 10.60.10.12` (PC-A1) | OK (le premier paquet peut être perdu) |
| `ping 198.51.100.1` (PC-A1) | OK, par la bordure |
| `show ip bgp` (FUSION) | `10.60.0.0/16` seul, appris de BCP1 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show isis neighbors` (BCP1) → EDGE1 et EDGE2 `UP`
> - [ ] `show lisp site` (BCP1) → Site `CAMPUS`, EID `/32` des quatre PC enregistrés par leur *edge*
> - [ ] `show lisp instance-id 4099 ipv4 map-cache` (EDGE1, après le *ping*) → `10.60.10.12/32` vers le RLOC `10.250.0.3`
> - [ ] `ping 10.60.10.12` (PC-A1) → OK (le premier paquet peut être perdu)
> - [ ] `ping 198.51.100.1` (PC-A1) → OK, par la bordure
> - [ ] `show ip bgp` (FUSION) → `10.60.0.0/16` seul, appris de BCP1
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Fabric de campus construite sans contrôleur : *underlay* IS-IS routé · *overlay* LISP (plan de contrôle : enregistrement, résolution, *map-cache*) et VXLAN (plan de données) · rôles *edge* · *control plane* (MS/MR) et *border* (PxTR) · VRF de fabric (instance 4099) · passerelle *anycast* · `ip local-proxy-arp` · mobilité des hôtes (*dynamic-EID*) · sortie de la fabric vers un routeur de fusion en eBGP.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 5 : pas de VLAN étendu</summary>

PC-A1 croit que PC-A2 est sur le même segment et envoie une requête ARP. EDGE2 ne la verra jamais : aucune trame de niveau 2 ne traverse la fabric. C'est la passerelle locale qui doit répondre, puis router le paquet vers le bon RLOC.
</details>

## Pour aller plus loin

- Ajoute un réseau virtuel `INVITES` (instance 4100, VRF à part) et vérifie l'isolation.
- Ajoute l'instance de niveau 2 (`service ethernet`, `eid-table vlan`) pour les applications qui ont besoin de diffusion.
- Remplace le modèle classique par LISP *Pub/Sub* (`route-import`, abonnement des *edges*).

## Questions d'entretien

1. Quels sont les rôles d'une fabric SD-Access, et que fait chacun ?
2. Pourquoi LISP dans le plan de contrôle et VXLAN dans le plan de données ?
3. Qu'est-ce qu'un EID, un RLOC, un *map-cache* ?
4. Comment fonctionne la mobilité d'un hôte dans la fabric ?
5. À quoi sert la bordure, et qu'est-ce qu'un PxTR ?
6. Pourquoi une passerelle *anycast* ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
