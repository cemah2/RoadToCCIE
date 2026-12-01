# Lab 3.18 · L2VPN : VPWS par LDP et EVPN VPWS entre IOS XR et IOS-XE

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 3.2 (MPLS : services de couche 2, notions) ; hors CCIE EI : opérateur (SPCOR : L2VPN, EVPN) |
| **Prérequis** | Lab 3.15 (même cœur, dans son état final), lab 3.09 (EVPN dans un datacenter) |
| **Technologies** | VPWS (*pseudowire* Ethernet, EoMPLS) signalé par LDP ciblé : `xconnect` sur IOS-XE, `l2vpn xconnect group` et `l2transport` sur IOS XR ; étiquette de circuit virtuel (VC), MTU et type de *pseudowire* ; EVPN VPWS signalé par BGP (famille `l2vpn evpn`, routes de type 1) ; comparaison avec VPLS et EVPN multipoint |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VPWS (*pseudowire* Ethernet, EoMPLS) signalé par LDP ciblé : `xconnect` sur IOS-XE · `l2vpn xconnect group` et `l2transport` sur IOS XR ; étiquette de circuit virtuel (VC) · MTU et type de *pseudowire* ; EVPN VPWS signalé par BGP (famille `l2vpn evpn`, routes de type 1) ; comparaison avec VPLS et EVPN multipoint
> - **Points du blueprint** : CCIE EI v1.1 3.2 (MPLS : services de couche 2, notions) ; hors CCIE EI : opérateur (SPCOR : L2VPN, EVPN)
> - **Avant de commencer** : Lab 3.15 (même cœur, dans son état final), lab 3.09 (EVPN dans un datacenter)
> - **Au programme** : 10 tâches, 5 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 50 min · P3 ≈ 1 h 10 · P4 ≈ 50 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [MPLS et L3VPN](../../docs/fiches/mpls.md) · [NX-OS et datacenter](../../docs/fiches/datacenter.md) · [BGP](../../docs/fiches/bgp.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Trois clients de TransitNet ne veulent pas d'un VPN de niveau 3 : ils veulent un **câble virtuel** entre deux sites, pour y faire passer leur propre routage.

- **Client C** relie ses sites de Lyon (PE2) et Bordeaux (PE3) ;
- **Client D** relie Paris (PE1, IOS XR) et Lyon (PE2, IOS-XE) : un premier service entre les deux systèmes ;
- **Client E** veut la technologie la plus récente : un **EVPN VPWS** entre PE1 et P1. Faute d'un troisième routeur IOS XR, P1 accueille ce client pour le lab.

Chaque paire de CE est configurée dans un même réseau, avec OSPF : quand le service fonctionne, les deux CE deviennent voisins comme s'ils étaient reliés par un câble.

## Objectifs

- Construire des *pseudowires* signalés par LDP, sur IOS-XE et entre IOS XR et IOS-XE.
- Comprendre ce qui doit correspondre aux deux extrémités (identifiant, MTU, type).
- Construire un EVPN VPWS et lire ses routes BGP.
- Situer VPWS, VPLS et EVPN les uns par rapport aux autres.

## Topologie

![Topologie du lab 3.18](topology.svg)

<!-- labgen:resources:start -->
**11 nœuds** : 2 × IOS XRv 9000 24.3, 9 × Routeur IOL-XE 17.15  
**RAM estimée** : ~32.6 Go · Fichier EVE : [`eve/Lab-3-18-L2VPN-VPWS-EVPN.zip`](eve/Lab-3-18-L2VPN-VPWS-EVPN.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PE1** | GigabitEthernet0/0/0/0 | `172.20.0.0/31` | P1 Gi0/0/0/0 |
| **PE1** | GigabitEthernet0/0/0/1 | `172.20.0.2/31` | P2 e0/0 |
| **PE1** | GigabitEthernet0/0/0/2 | - | CE-D1 e0/0 |
| **PE1** | GigabitEthernet0/0/0/3 | - | CE-E1 e0/0 |
| **PE1** | Loopback0 | `172.20.255.1/32` | Router-ID, NET 49.0001.1720.2025.5001.00 |
| **P1** | GigabitEthernet0/0/0/0 | `172.20.0.1/31` | PE1 Gi0/0/0/0 |
| **P1** | GigabitEthernet0/0/0/1 | `172.20.0.4/31` | P2 e0/1 |
| **P1** | GigabitEthernet0/0/0/2 | `172.20.0.6/31` | PE2 e0/0 |
| **P1** | GigabitEthernet0/0/0/3 | - | CE-E2 e0/0 |
| **P1** | Loopback0 | `172.20.255.11/32` | Router-ID, NET 49.0001.1720.2025.5011.00 |
| **P2** | Ethernet0/0 | `172.20.0.3/31` | PE1 Gi0/0/0/1 |
| **P2** | Ethernet0/1 | `172.20.0.5/31` | P1 Gi0/0/0/1 |
| **P2** | Ethernet0/2 | `172.20.0.8/31` | PE2 e0/1 |
| **P2** | Ethernet0/3 | `172.20.0.10/31` | PE3 e0/0 |
| **P2** | Loopback0 | `172.20.255.12/32` | Router-ID, NET 49.0001.1720.2025.5012.00 |
| **PE2** | Ethernet0/0 | `172.20.0.7/31` | P1 Gi0/0/0/2 |
| **PE2** | Ethernet0/1 | `172.20.0.9/31` | P2 e0/2 |
| **PE2** | Ethernet0/2 | - | CE-C1 e0/0 |
| **PE2** | Ethernet0/3 | - | CE-D2 e0/0 |
| **PE2** | Loopback0 | `172.20.255.2/32` | Router-ID, NET 49.0001.1720.2025.5002.00 |
| **PE3** | Ethernet0/0 | `172.20.0.11/31` | P2 e0/3 |
| **PE3** | Ethernet0/1 | - | CE-C2 e0/0 |
| **PE3** | Loopback0 | `172.20.255.3/32` | Router-ID, NET 49.0001.1720.2025.5003.00 |
| **CE-C1** | Ethernet0/0 | `192.168.30.1/24` | PE2 e0/2 |
| **CE-C1** | Loopback0 | `10.30.1.1/32` | Loopback |
| **CE-C2** | Ethernet0/0 | `192.168.30.2/24` | PE3 e0/1 |
| **CE-C2** | Loopback0 | `10.30.2.1/32` | Loopback |
| **CE-D1** | Ethernet0/0 | `192.168.40.1/24` | PE1 Gi0/0/0/2 |
| **CE-D1** | Loopback0 | `10.40.1.1/32` | Loopback |
| **CE-D2** | Ethernet0/0 | `192.168.40.2/24` | PE2 e0/3 |
| **CE-D2** | Loopback0 | `10.40.2.1/32` | Loopback |
| **CE-E1** | Ethernet0/0 | `192.168.50.1/24` | PE1 Gi0/0/0/3 |
| **CE-E1** | Loopback0 | `10.50.1.1/32` | Loopback |
| **CE-E2** | Ethernet0/0 | `192.168.50.2/24` | P1 Gi0/0/0/3 |
| **CE-E2** | Loopback0 | `10.50.2.1/32` | Loopback |
<!-- labgen:addressing:end -->

| Client | Sites (PE, port) | Service | Réseau des CE |
|---|---|---|---|
| C | PE2 e0/2, PE3 e0/1 | VPWS, `pw-id 300` | `192.168.30.0/24` |
| D | PE1 Gi0/0/0/2, PE2 e0/3 | VPWS, `pw-id 400` | `192.168.40.0/24` |
| E | PE1 Gi0/0/0/3, P1 Gi0/0/0/3 | EVPN VPWS, EVI 500, identifiants d'attachement 1 (PE1) et 2 (P1) | `192.168.50.0/24` |

## Mise en place

1. Importe `eve/Lab-3-18-L2VPN-VPWS-EVPN.zip` : le cœur démarre dans l'état final du lab 3.15 (IS-IS, LDP).
2. Les CE sont configurés par les clients ; les ports des PE vers les clients sont actifs mais sans service. Sur PE1, un technicien a déjà « préparé » le port du client D.

## Tâches

### Partie 1 : VPWS entre IOS-XE (Client C)

**Tâche 1.** Crée le *pseudowire* du client C entre PE2 et PE3. Vérifie l'état du circuit et la session LDP ciblée (*targeted*) qui l'accompagne : entre qui, et pourquoi ?

**Tâche 2.** Lis `show mpls l2transport vc 300 detail` sur PE2 : étiquette locale, étiquette distante, MTU, type de *pseudowire*, *control word*. Combien d'étiquettes porte une trame du client dans le cœur ?

**Tâche 3.** Les CE du client C sont-ils voisins OSPF ? Que voit PE2 du client : ses adresses IP ? ses adresses MAC ?

### Partie 2 : VPWS entre IOS XR et IOS-XE (Client D)

**Tâche 4.** Crée le *pseudowire* du client D entre PE1 (IOS XR) et PE2. Le circuit monte-t-il ? Trouve la cause avec `show l2vpn xconnect detail` sur PE1 et `show mpls l2transport vc 400 detail` sur PE2, puis corrige **côté TransitNet**.

**Tâche 5.** Sur IOS XR, à quoi sert `l2transport` sous l'interface ? Peut-on encore y mettre une adresse IP ?

### Partie 3 : EVPN VPWS (Client E)

**Tâche 6.** Établis une session iBGP `l2vpn evpn` entre PE1 et P1 (loopbacks), puis le service EVPN VPWS du client E. Vérifie avec `show l2vpn xconnect` et `show bgp l2vpn evpn`.

**Tâche 7.** Lis la route EVPN reçue par PE1 : type, RD, RT, étiquette. Qui a choisi ces valeurs ? Pourquoi n'y a-t-il plus de session LDP ciblée pour ce service ?

**Tâche 8.** Les CE du client E sont-ils voisins OSPF ? Coupe le lien PE1–P1 : le service survit-il ? Pourquoi ?

### Partie 4 : sur papier

**Tâche 9.** Le client C ouvre un troisième site et veut que les trois se voient au niveau 2. Quelles options ? Compare VPLS (LDP ou BGP) et EVPN multipoint : apprentissage des MAC, diffusion, *multihoming*.

**Tâche 10.** Le client E veut raccorder son site de Paris à **deux** PE, les deux actifs. Que permet EVPN pour cela (ESI, routes de type 1 et 4) que VPWS par LDP ne permet pas ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **MPLS et L3VPN** ([fiche](../../docs/fiches/mpls.md))
>   - LDP ne distribue des étiquettes que pour les préfixes **dans la table de routage** par l'IGP : une loopback de PE annoncée en /32 par OSPF mais résumée en /24 quelque part casse le LSP de bout en bout (sans message d'erreur, juste des paquets jetés sur le P).
>   - Le prochain saut d'une route VPNv4 doit être joignable **par une route étiquetée** : `next-hop-self` sur les sessions iBGP VPNv4 si le PE utilise un lien eBGP, et MTU ≥ 1508 sur le cœur pour deux étiquettes.
>   - Le `route-distinguisher` rend les préfixes uniques, le `route-target` décide qui importe : deux VRF avec le même RD et des RT différents fonctionnent, l'inverse aussi ; ne confonds pas en dépannage (`show bgp vpnv4 unicast all`).
>   - Sur IOS XR, rien n'est actif avant `commit` ; et une politique de routage (`route-policy`) est obligatoire sur chaque session **eBGP** sinon aucune route n'est échangée (`pass` au minimum).
>   - OSPF en PE-CE entre deux sites d'un même client : sans `domain-id` identique, les routes arrivent en externes (E2) ; et un lien de secours direct entre les sites crée la boucle que le bit DN est censé casser.
>   - Segment Routing : le SRGB doit être identique sur tous les nœuds (ou l'index devient une étiquette différente selon le routeur) ; `prefix-sid index` et `absolute` ne se mélangent pas.
> - **NX-OS et datacenter** ([fiche](../../docs/fiches/datacenter.md))
>   - Sur NX-OS, rien n'existe sans `feature …` (`feature ospf`, `feature bgp`, `feature nv overlay`, `feature vn-segment-vlan-based`, `feature interface-vlan`) : la commande « inconnue » est juste une fonctionnalité non activée.
>   - VXLAN : l'interface `nve1` a besoin de `source-interface loopback` **annoncée dans l'IGP**, et la MTU du sous-jacent doit être ≥ 1550 (9216 en pratique) ; le trafic passe sinon pour les petits paquets seulement.
>   - En EVPN, `advertise-pip`/`anycast gateway` : la MAC de passerelle anycast (`fabric forwarding anycast-gateway-mac`) doit être **identique sur tous les leafs**, sinon les hôtes perdent la passerelle en changeant de leaf.
>   - Route de type 5 absente : vérifie `advertise l2vpn evpn` sous la VRF **et** le `vni … l3` associé à la VRF ; le VNI L3 manquant est le cas numéro un.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show mpls l2transport vc` (PE2) | VC 300 vers `172.20.255.3` et VC 400 vers `172.20.255.1`, `UP` |
| `show mpls ldp neighbor` (PE2) | Session ciblée avec PE3 et PE1, en plus des voisins directs |
| `show l2vpn xconnect` (PE1) | `CLIENT-D` et `CLIENT-E` à l'état `UP` |
| `show bgp l2vpn evpn` (PE1) | Une route de type 1 (`[1]…[0]`) reçue de P1, une locale |
| `show ip ospf neighbor` (CE-C1, CE-D1, CE-E1) | Le CE distant, `FULL` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show mpls l2transport vc` (PE2) → VC 300 vers `172.20.255.3` et VC 400 vers `172.20.255.1`, `UP`
> - [ ] `show mpls ldp neighbor` (PE2) → Session ciblée avec PE3 et PE1, en plus des voisins directs
> - [ ] `show l2vpn xconnect` (PE1) → `CLIENT-D` et `CLIENT-E` à l'état `UP`
> - [ ] `show bgp l2vpn evpn` (PE1) → Une route de type 1 (`[1]…[0]`) reçue de P1, une locale
> - [ ] `show ip ospf neighbor` (CE-C1, CE-D1, CE-E1) → Le CE distant, `FULL`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VPWS (*pseudowire* Ethernet, EoMPLS) signalé par LDP ciblé : `xconnect` sur IOS-XE · `l2vpn xconnect group` et `l2transport` sur IOS XR ; étiquette de circuit virtuel (VC) · MTU et type de *pseudowire* ; EVPN VPWS signalé par BGP (famille `l2vpn evpn`, routes de type 1) ; comparaison avec VPLS et EVPN multipoint.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : ce qui doit correspondre</summary>

Les deux extrémités d'un *pseudowire* annoncent leur MTU dans LDP. Elles doivent être identiques, et IOS XR compte la MTU de l'interface **avec** l'en-tête Ethernet.
</details>

## Pour aller plus loin

- Fais passer le client C en mode VLAN (sous-interfaces 802.1Q) : deux *pseudowires* sur le même port physique.
- Active le *control word* d'un côté seulement, puis des deux : quel effet ?
- Remplace la signalisation LDP du client D par EVPN VPWS : que faudrait-il sur PE2 ?

## Questions d'entretien

1. Qu'est-ce qu'un *pseudowire* et comment est-il signalé par LDP ?
2. Pourquoi deux étiquettes pour une trame transportée en VPWS ?
3. Que doit-on vérifier quand un *pseudowire* reste à l'état `DOWN` ?
4. Différence entre VPWS, VPLS et EVPN ?
5. Qu'apporte EVPN par rapport à VPLS ?
6. À quoi sert le *control word* ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
