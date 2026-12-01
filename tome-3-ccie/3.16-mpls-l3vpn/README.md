# Lab 3.16 · MPLS L3VPN : TransitNet ouvre ses services

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 3.2 (MPLS L3VPN : VRF, RD, RT, MP-BGP VPNv4, routage PE-CE) ; hors CCIE EI : opérateur (SPCOR) |
| **Prérequis** | Lab 3.15 (même cœur), labs 2.12 (VRF-Lite) et 2.15 (BGP) |
| **Technologies** | VRF sur IOS XR et IOS-XE, *route distinguisher*, *route targets*, MP-BGP VPNv4 avec un réflecteur de routes IOS XR, `route-policy` d'IOS XR, routage PE-CE en eBGP, OSPF et statique, redistribution dans la VRF, `as-override`, adresses qui se chevauchent entre clients, pile de deux étiquettes (transport et VPN) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : VRF sur IOS XR et IOS-XE · *route distinguisher* · *route targets* · MP-BGP VPNv4 avec un réflecteur de routes IOS XR · `route-policy` d'IOS XR · routage PE-CE en eBGP · OSPF et statique · redistribution dans la VRF · `as-override` · adresses qui se chevauchent entre clients · pile de deux étiquettes (transport et VPN)
> - **Points du blueprint** : CCIE EI v1.1 3.2 (MPLS L3VPN : VRF, RD, RT, MP-BGP VPNv4, routage PE-CE) ; hors CCIE EI : opérateur (SPCOR)
> - **Avant de commencer** : Lab 3.15 (même cœur), labs 2.12 (VRF-Lite) et 2.15 (BGP)
> - **Au programme** : 12 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 15 · P2 ≈ 1 h 40 · P3 ≈ 50 min · P4 ≈ 1 h 15 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [MPLS et L3VPN](../../docs/fiches/mpls.md) · [BGP](../../docs/fiches/bgp.md) · [Redistribution](../../docs/fiches/redistribution.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [OSPF](../../docs/fiches/ospf.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le cœur de TransitNet (lab 3.15) fonctionne. Les commerciaux ont signé deux premiers clients :

- **NetCorp**, trois sites : Paris (eBGP, AS 65001), Lyon (OSPF : leur équipe ne connaît pas BGP) et Bordeaux (un simple routeur avec une route par défaut) ;
- **Client B**, deux sites, tous deux en AS 65100, et qui utilise les mêmes réseaux que NetCorp.

Les routeurs des clients (CE) sont déjà configurés par les clients eux-mêmes : tout se fait sur les PE et le réflecteur de routes.

## Objectifs

- Construire un service L3VPN complet de bout en bout.
- Expliquer le rôle du RD, des RT et des deux étiquettes.
- Raccorder des clients en eBGP, OSPF et statique, sur IOS XR et IOS-XE.
- Isoler deux clients dont les adresses se chevauchent.

## Topologie

![Topologie du lab 3.16](topology.svg)

<!-- labgen:resources:start -->
**10 nœuds** : 2 × IOS XRv 9000 24.3, 8 × Routeur IOL-XE 17.15  
**RAM estimée** : ~32.0 Go · Fichier EVE : [`eve/Lab-3-16-MPLS-L3VPN.zip`](eve/Lab-3-16-MPLS-L3VPN.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PE1** | GigabitEthernet0/0/0/0 | `172.20.0.0/31` | P1 Gi0/0/0/0 |
| **PE1** | GigabitEthernet0/0/0/1 | `172.20.0.2/31` | P2 e0/0 |
| **PE1** | GigabitEthernet0/0/0/2 | `172.21.1.1/30` | CE-PAR e0/0 |
| **PE1** | GigabitEthernet0/0/0/3 | `172.21.11.1/30` | CE-B1 e0/0 |
| **PE1** | Loopback0 | `172.20.255.1/32` | Router-ID, NET 49.0001.1720.2025.5001.00 |
| **P1** | GigabitEthernet0/0/0/0 | `172.20.0.1/31` | PE1 Gi0/0/0/0 |
| **P1** | GigabitEthernet0/0/0/1 | `172.20.0.4/31` | P2 e0/1 |
| **P1** | GigabitEthernet0/0/0/2 | `172.20.0.6/31` | PE2 e0/0 |
| **P1** | Loopback0 | `172.20.255.11/32` | Router-ID, NET 49.0001.1720.2025.5011.00 |
| **P2** | Ethernet0/0 | `172.20.0.3/31` | PE1 Gi0/0/0/1 |
| **P2** | Ethernet0/1 | `172.20.0.5/31` | P1 Gi0/0/0/1 |
| **P2** | Ethernet0/2 | `172.20.0.8/31` | PE2 e0/1 |
| **P2** | Ethernet0/3 | `172.20.0.10/31` | PE3 e0/0 |
| **P2** | Loopback0 | `172.20.255.12/32` | Router-ID, NET 49.0001.1720.2025.5012.00 |
| **PE2** | Ethernet0/0 | `172.20.0.7/31` | P1 Gi0/0/0/2 |
| **PE2** | Ethernet0/1 | `172.20.0.9/31` | P2 e0/2 |
| **PE2** | Ethernet0/2 | `172.21.2.1/30` | CE-LYO e0/0 |
| **PE2** | Loopback0 | `172.20.255.2/32` | Router-ID, NET 49.0001.1720.2025.5002.00 |
| **PE3** | Ethernet0/0 | `172.20.0.11/31` | P2 e0/3 |
| **PE3** | Ethernet0/1 | `172.21.3.1/30` | CE-BDX e0/0 |
| **PE3** | Ethernet0/2 | `172.21.13.1/30` | CE-B2 e0/0 |
| **PE3** | Loopback0 | `172.20.255.3/32` | Router-ID, NET 49.0001.1720.2025.5003.00 |
| **CE-PAR** | Ethernet0/0 | `172.21.1.2/30` | PE1 Gi0/0/0/2 |
| **CE-PAR** | Loopback1 | `10.2.10.1/24` | LAN du site (simulé) |
| **CE-LYO** | Ethernet0/0 | `172.21.2.2/30` | PE2 e0/2 |
| **CE-LYO** | Loopback1 | `10.1.10.1/24` | LAN du site (simulé) |
| **CE-BDX** | Ethernet0/0 | `172.21.3.2/30` | PE3 e0/1 |
| **CE-BDX** | Loopback1 | `10.11.20.1/24` | LAN du site (simulé) |
| **CE-B1** | Ethernet0/0 | `172.21.11.2/30` | PE1 Gi0/0/0/3 |
| **CE-B1** | Loopback1 | `10.1.10.1/24` | LAN du site (simulé) |
| **CE-B2** | Ethernet0/0 | `172.21.13.2/30` | PE3 e0/2 |
| **CE-B2** | Loopback1 | `10.2.10.1/24` | LAN du site (simulé) |
<!-- labgen:addressing:end -->

| VRF | Client | RD | RT (import et export) | Sites |
|---|---|---|---|---|
| `NETCORP` | NetCorp | `<loopback du PE>:100` | `64500:100` | PE1 (CE-PAR, eBGP), PE2 (CE-LYO, OSPF), PE3 (CE-BDX, statique vers `10.11.20.0/24`) |
| `CLIENTB` | Client B | `<loopback du PE>:200` | `64500:200` | PE1 (CE-B1, eBGP), PE3 (CE-B2, eBGP) |

| Élément | Valeur |
|---|---|
| BGP de TransitNet | AS 64500 ; P1 réflecteur de routes VPNv4 ; sessions sur les Loopback0 |
| Liens PE-CE | `172.21.<site>.0/30` : PE en `.1`, CE en `.2` |

## Mise en place

1. Importe `eve/Lab-3-16-MPLS-L3VPN.zip` : le cœur démarre dans l'état final du lab 3.15, les liens vers les clients sont adressés mais pas encore dans leur VRF.
2. Ne modifie pas les CE (sauf mention contraire) : ils représentent les équipements des clients.

## Tâches

### Partie 1 : le plan de contrôle VPN

**Tâche 1.** Configure MP-BGP VPNv4 : P1 réflecteur de routes, les trois PE clients. Pourquoi un P peut-il être réflecteur VPNv4 sans connaître aucune VRF ? Vérifie les sessions.

**Tâche 2.** Crée les VRF `NETCORP` et `CLIENTB` sur les PE qui en ont besoin, place les interfaces des clients dedans. Sur IOS XR comme sur IOS-XE, que devient l'adresse IP de l'interface quand on la place dans une VRF ?

**Tâche 3.** Pourquoi un RD différent pour chaque PE, et pourquoi le RD ne suffit-il pas à décider qui importe quoi ?

### Partie 2 : NetCorp

**Tâche 4.** Paris : session eBGP de PE1 vers CE-PAR (AS 65001). Que se passe-t-il sur IOS XR sans politique de routage ? Vérifie que PE1 reçoit `10.2.10.0/24`.

**Tâche 5.** Bordeaux : route statique dans la VRF vers le LAN de Bordeaux sur PE3, annoncée dans MP-BGP.

**Tâche 6.** Lyon : OSPF entre PE2 et CE-LYO, dans la VRF. Fais passer les routes dans les deux sens. Sous quelle forme CE-LYO voit-il `10.2.10.0/24` et `10.11.20.0/24` ? Pourquoi ?

**Tâche 7.** Depuis CE-PAR : `ping 10.1.10.1 source 10.2.10.1` et `ping 10.11.20.1 source 10.2.10.1`, puis `traceroute 10.1.10.1 source 10.2.10.1`. Combien d'étiquettes vois-tu, et à quoi sert chacune ?

### Partie 3 : Client B

**Tâche 8.** Raccorde CE-B1 (PE1) et CE-B2 (PE3) en eBGP. Les deux sites reçoivent-ils les routes de l'autre ? Lis `show ip bgp` sur CE-B2 et `show bgp vrf CLIENTB` sur PE3 : que manque-t-il, et pourquoi ? Corrige **côté TransitNet** sans toucher aux CE.

**Tâche 9.** `10.1.10.0/24` existe chez NetCorp (Lyon) et chez Client B (site 1). Montre les deux routes dans `show bgp vpnv4 unicast all` sur PE1 ou P1 : qu'est-ce qui les distingue ? Vérifie que CE-B2 ne joint pas `10.11.20.1` (Bordeaux, NetCorp).

### Partie 4 : sous le capot

**Tâche 10.** Sur PE1, suis `10.1.10.0/24` de NetCorp : route VPNv4 (RD, RT, étiquette VPN, *next-hop*), entrée CEF de la VRF (deux étiquettes). Sur P2, que voit-il de ce trafic ?

**Tâche 11.** Sur PE2, désactive LDP sur ses deux interfaces de cœur (`no mpls ldp igp autoconfig`). Le *ping* entre les loopbacks de PE1 et PE2 fonctionne-t-il encore ? Et le VPN entre CE-PAR et CE-LYO ? Pourquoi ? Rétablis.

**Tâche 12.** *(Papier)* Un client veut que ses deux sites eBGP gardent l'AS 65100 sans `as-override`. Quelle autre solution, de quel côté ? Quels risques ?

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
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show bgp vpnv4 unicast summary` (P1) | PE1, PE2, PE3 établis |
| `show bgp vrf NETCORP` (PE1) | `10.1.10.0/24`, `10.2.10.0/24`, `10.11.20.0/24` et les liens PE-CE |
| `show ip route ospf` (CE-LYO) | `10.2.10.0/24` et `10.11.20.0/24` en `O E2` |
| `ping 10.1.10.1 source 10.2.10.1` (CE-PAR) | OK |
| `ping 10.1.10.1 source 10.2.10.1` (CE-B2) | OK (Client B, site 1), sans jamais atteindre Lyon |
| `ping 10.11.20.1` (CE-B2) | Échec |
| `traceroute 10.1.10.1 source 10.2.10.1` (CE-PAR) | Deux étiquettes au premier saut de TransitNet |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show bgp vpnv4 unicast summary` (P1) → PE1, PE2, PE3 établis
> - [ ] `show bgp vrf NETCORP` (PE1) → `10.1.10.0/24`, `10.2.10.0/24`, `10.11.20.0/24` et les liens PE-CE
> - [ ] `show ip route ospf` (CE-LYO) → `10.2.10.0/24` et `10.11.20.0/24` en `O E2`
> - [ ] `ping 10.1.10.1 source 10.2.10.1` (CE-PAR) → OK
> - [ ] `ping 10.1.10.1 source 10.2.10.1` (CE-B2) → OK (Client B, site 1), sans jamais atteindre Lyon
> - [ ] `ping 10.11.20.1` (CE-B2) → Échec
> - [ ] `traceroute 10.1.10.1 source 10.2.10.1` (CE-PAR) → Deux étiquettes au premier saut de TransitNet
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : VRF sur IOS XR et IOS-XE · *route distinguisher* · *route targets* · MP-BGP VPNv4 avec un réflecteur de routes IOS XR · `route-policy` d'IOS XR · routage PE-CE en eBGP · OSPF et statique · redistribution dans la VRF · `as-override` · adresses qui se chevauchent entre clients · pile de deux étiquettes (transport et VPN).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 4 : IOS XR et eBGP</summary>

IOS XR refuse d'échanger des routes avec un voisin eBGP tant qu'aucune `route-policy` n'est appliquée dans chaque sens (RFC 8212). La session monte, mais rien ne passe.
</details>

<details>
<summary>Tâche 8 : la boucle qui n'en est pas une</summary>

Regarde le chemin d'AS d'une route de Client B quand elle arrive sur l'autre site.
</details>

## Pour aller plus loin

- Ajoute IPv6 (VPNv6, 6VPE) pour NetCorp entre PE1 et PE3.
- Passe la VRF `NETCORP` de PE1 en étiquette par VRF (`label mode per-vrf`) : combien d'étiquettes VPN avant et après ?
- Ajoute un second réflecteur sur P2 (IOS-XE) avec le même *cluster-id*.

## Questions d'entretien

1. Différence entre RD et RT ?
2. Pourquoi deux étiquettes dans un L3VPN ?
3. Pourquoi les P n'ont-ils pas besoin de connaître les routes des clients ?
4. Que fait `as-override`, et quand faut-il `allowas-in` à la place ?
5. Comment éviter une boucle quand un site OSPF est raccordé à deux PE ?
6. Que se passe-t-il si le LSP vers le PE de sortie est cassé ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
