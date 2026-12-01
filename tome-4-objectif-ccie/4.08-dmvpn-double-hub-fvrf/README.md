# Lab 4.08 · DMVPN double hub et front-door VRF : IKEv2, BGP dynamique et raccourcis de phase 3

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 3.3 (DMVPN phase 3 double hub, NHRP, IPsec/IKEv2), ENARSI 2.3 |
| **Prérequis** | Labs 2.21 à 2.23 |
| **Technologies** | Front-door VRF (`vrf forwarding`, `tunnel vrf`), IKEv2 (porte-clés, profil, `match fvrf`), IPsec en mode transport, mGRE et NHRP (deux NHS, authentification, `redirect`, `shortcut`), BGP à voisins dynamiques (`bgp listen range`), hubs réflecteurs de routes, `default-originate`, agrégat, préférence locale sortante, redistribution de BGP dans OSPF (`bgp redistribute-internal`), bascule entre hubs |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Front-door VRF (`vrf forwarding`, `tunnel vrf`) · IKEv2 (porte-clés, profil, `match fvrf`) · IPsec en mode transport · mGRE et NHRP (deux NHS, authentification, `redirect`, `shortcut`) · BGP à voisins dynamiques (`bgp listen range`) · hubs réflecteurs de routes · `default-originate` · agrégat · préférence locale sortante · redistribution de BGP dans OSPF (`bgp redistribute-internal`) · bascule entre hubs
> - **Points du blueprint** : CCIE EI v1.1 3.3 (DMVPN phase 3 double hub, NHRP, IPsec/IKEv2), ENARSI 2.3
> - **Avant de commencer** : Labs 2.21 à 2.23
> - **Au programme** : 7 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 25 · P2 ≈ 1 h 25 · P3 ≈ 45 min · P4 ≈ 1 h 25 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [BGP](../../docs/fiches/bgp.md) · [GRE et DMVPN](../../docs/fiches/dmvpn.md) · [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [Redistribution](../../docs/fiches/redistribution.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [OSPF](../../docs/fiches/ospf.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le siège a deux hubs DMVPN sur Internet : H1 en principal, H2 en secours. Pour isoler la table Internet de la table de l'entreprise, chaque routeur DMVPN place son interface Internet dans une VRF `INET` (*front-door VRF*). Le routage dans le tunnel passe par BGP : les hubs acceptent les agences sans les connaître à l'avance. Trois agences sont censées être raccordées ; une seule l'est vraiment, et encore.

## Règles

- **INET** est l'Internet : n'y touche pas.
- **CORE** ne change pas.
- Pas de route statique dans la table globale (les routes par défaut de la VRF `INET` sont déjà en place).
- Les agences ne reçoivent aucune configuration de préférence : tout se décide sur les hubs.

## Topologie

![Topologie du lab 4.08](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 6 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE)  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-08-DMVPN-Double-Hub.zip`](eve/Lab-4-08-DMVPN-Double-Hub.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **CORE** | Ethernet0/0 | `10.1.255.1/30` | H1 e0/1 |
| **CORE** | Ethernet0/1 | `10.1.255.5/30` | H2 e0/1 |
| **CORE** | Loopback0 | `10.1.254.254/32` | Router-ID |
| **CORE** | Loopback1 | `10.1.1.1/24` | Utilisateurs du siège |
| **H1** | Ethernet0/0 | `100.64.1.2/30` | INET e0/0 |
| **H1** | Ethernet0/1 | `10.1.255.2/30` | CORE e0/0 |
| **H1** | Loopback0 | `10.1.254.1/32` | Router-ID |
| **H1** | Tunnel0 | `10.0.0.1/24` | DMVPN (réseau) |
| **H2** | Ethernet0/0 | `100.64.2.2/30` | INET e0/1 |
| **H2** | Ethernet0/1 | `10.1.255.6/30` | CORE e0/1 |
| **H2** | Loopback0 | `10.1.254.2/32` | Router-ID |
| **H2** | Tunnel0 | `10.0.0.2/24` | DMVPN (réseau) |
| **INET** | Ethernet0/0 | `100.64.1.1/30` | H1 e0/0 |
| **INET** | Ethernet0/1 | `100.64.2.1/30` | H2 e0/0 |
| **INET** | Ethernet0/2 | `100.64.11.1/30` | S1 e0/0 |
| **INET** | Ethernet0/3 | `100.64.12.1/30` | S2 e0/0 |
| **INET** | Ethernet1/0 | `100.64.13.1/30` | S3 e0/0 |
| **S1** | Ethernet0/0 | `100.64.11.2/30` | INET e0/2 |
| **S1** | Loopback1 | `10.100.1.1/24` | LAN de l'agence 1 |
| **S1** | Tunnel0 | `10.0.0.11/24` | DMVPN (réseau) |
| **S2** | Ethernet0/0 | `100.64.12.2/30` | INET e0/3 |
| **S2** | Loopback1 | `10.100.2.1/24` | LAN de l'agence 2 |
| **S2** | Tunnel0 | `10.0.0.12/24` | DMVPN (réseau) |
| **S3** | Ethernet0/0 | `100.64.13.2/30` | INET e1/0 |
| **S3** | Loopback1 | `10.100.3.1/24` | LAN de l'agence 3 |
| **S3** | Tunnel0 | `10.0.0.13/24` | DMVPN (réseau) |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| VRF `INET` | Interface `Ethernet0/0` de chaque routeur DMVPN (`100.64.x.2/30`, passerelle `.1`) |
| Tunnel | `Tunnel0`, `10.0.0.0/24` (H1 `.1`, H2 `.2`, S1 `.11`, S2 `.12`, S3 `.13`), clé 100, NHRP `network-id 1`, authentification `NhrpCCIE` |
| NHS | H1 `10.0.0.1` (NBMA `100.64.1.2`), H2 `10.0.0.2` (NBMA `100.64.2.2`) |
| IPsec | IKEv2, clé partagée `Dmvpn!CCIE2026`, AES-256 et SHA-256 en mode transport |
| BGP | AS 65000 ; hubs réflecteurs, voisins dynamiques `10.0.0.0/24` (groupe `AGENCES`), minuteurs 5/15 s |
| Siège | OSPF aire 0 entre CORE, H1 et H2 |
| LAN des agences | `10.100.1.0/24`, `10.100.2.0/24`, `10.100.3.0/24` (agrégat `10.100.0.0/16`) |

## Mise en place

Importe `eve/Lab-4-08-DMVPN-Double-Hub.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : la front-door VRF et IPsec

**Tâche 1.** S2 ne s'enregistre auprès d'aucun hub. Explique, en suivant un paquet NHRP de S2 vers H1, dans quelle table chaque adresse est cherchée. Corrige.

**Tâche 2.** S1 ne monte aucune association IPsec. Diagnostique avec les commandes IKEv2 (et un `debug` ciblé si besoin), puis corrige. Pourquoi le profil, qui accepte pourtant « n'importe quelle » identité, ne convient-il pas ?

### Partie 2 : le routage dans le tunnel

**Tâche 3.** Les agences ne doivent recevoir des hubs que la route par défaut et `10.100.0.0/16`. Elles doivent préférer H1 pour tout, H2 ne servant qu'en secours, **sans aucune configuration sur les agences**.

**Tâche 4.** CORE ne connaît aucune agence. Annonce-lui `10.100.0.0/16` seulement, en préférant H1. Vérifie que CORE apprend réellement la route : sinon, trouve ce qui manque.

### Partie 3 : la phase 3

**Tâche 5.** Depuis S1, lance deux fois `traceroute 10.100.3.1 source Loopback1`, puis depuis S3 deux fois `traceroute 10.100.1.1 source Loopback1`. Explique le premier passage par le hub, puis le chemin direct. Pourquoi le comportement n'est-il pas symétrique ? Corrige, et montre la route installée par NHRP et l'association IPsec directe entre agences.

### Partie 4 : la bascule

**Tâche 6.** Coupe l'interface Internet de H1. Mesure le temps de bascule des agences (un `ping` continu depuis S1 vers `10.1.1.1`), puis vérifie le chemin de retour sur CORE. Que devient le raccourci entre S1 et S3 ? Rétablis H1 : les agences reviennent-elles sur H1 ?

**Tâche 7.** *(Papier)* Le siège hésite entre ce modèle « un nuage, deux hubs » et « deux nuages » (un tunnel et un opérateur par hub). Compare la résilience, la configuration des agences et l'usage de deux accès Internet par agence. Pourquoi la front-door VRF est-elle presque indispensable dès qu'une agence a un accès Internet local ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **BGP** ([fiche](../../docs/fiches/bgp.md))
>   - Session eBGP entre loopbacks : `ebgp-multihop` (ou `ttl-security hops`) **et** une route vers la loopback du voisin, sinon la session reste `Idle`/`Active`.
>   - Session iBGP : les deux routeurs doivent se joindre par l'IGP et `update-source Loopback0` doit être des **deux** côtés ; sinon le TCP arrive d'une autre adresse et est refusé.
>   - Une route iBGP sans `next-hop-self` garde le prochain saut eBGP : apparaît dans `show ip bgp` avec `r` ou sans `>`, invalide tant que le prochain saut n'est pas joignable.
>   - Règle de *split horizon* iBGP : une route apprise d'un pair iBGP n'est pas renvoyée aux autres pairs iBGP ; il faut un maillage complet, des réflecteurs ou une confédération.
>   - `network 203.0.113.0 mask 255.255.255.0` n'annonce que si **exactement** ce préfixe est dans la table de routage (d'où la route statique vers `Null0`).
>   - Après un changement de route map ou de filtre : `clear ip bgp * soft` (ou `soft in`/`out`), jamais `clear ip bgp *` en production (la session tombe).
>   - Les communautés ne partent pas par défaut : `neighbor … send-community [both]` sur **chaque** voisin concerné, sinon la politique de l'opérateur ne voit rien.
>   - Ordre de choix : weight > local pref > local > AS-path le plus court > origine > MED > eBGP sur iBGP > métrique IGP vers le prochain saut > plus ancien > RID le plus bas. Le MED ne se compare qu'entre routes **du même AS voisin** (sauf `bgp always-compare-med`).
>   - Un `aggregate-address` sans `summary-only` annonce le résumé **et** les composants ; avec `as-set`, le résumé hérite de toutes les communautés (dont éventuellement `no-export`).
> - **GRE et DMVPN** ([fiche](../../docs/fiches/dmvpn.md))
>   - **Routage récursif** : annoncer le réseau de l'adresse de destination du tunnel **à travers** le tunnel le fait battre (`%TUN-5-RECURDOWN`) ; la route vers le pair doit toujours passer par le WAN physique (ou une front-door VRF).
>   - MTU du tunnel GRE : 1476 (24 octets d'en-tête) ; avec IPsec, descends à 1400 et `ip tcp adjust-mss 1360`.
>   - DMVPN phase 2 : les spokes doivent voir le **prochain saut d'origine** (EIGRP `no ip next-hop-self`, `no ip split-horizon`, OSPF en `broadcast` avec le hub DR, priorité 0 sur les spokes) ; en phase 3, c'est `ip nhrp redirect` (hub) + `ip nhrp shortcut` (spokes), et les résumés deviennent possibles.
>   - `ip nhrp map multicast dynamic` sur le hub et `ip nhrp map multicast <hub NBMA>` sur les spokes : sans cela, aucun Hello IGP ne traverse le mGRE.
> - **VRF-Lite et segmentation** ([fiche](../../docs/fiches/vrf.md))
>   - Attribuer une interface à une VRF (`vrf forwarding`) **efface son adresse IP** : remets-la juste après, dans la même session.
>   - Chaque protocole doit être lancé dans la VRF : `router ospf 2 vrf CLIENT`, `address-family ipv4 vrf CLIENT` en BGP/EIGRP ; un `network` dans le processus global ne voit pas les interfaces de la VRF.
>   - `ping`, `traceroute`, `telnet`, `show ip route` : tous ont besoin de `vrf NOM` ; un ping sans VRF qui échoue ne prouve rien.
>   - La fuite de routes par `route-target import/export` n'a d'effet que si BGP est configuré avec les `address-family ipv4 vrf` concernées, même sans voisin ; sinon utilise des routes statiques inter-VRF (`ip route vrf A … <next-hop> global`).
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show dmvpn` (H1, H2) | Trois agences, état `UP`, attribut `D` |
| `show crypto ikev2 sa` (S1) | SA `READY` avec `100.64.1.2` et `100.64.2.2`, `fvrf INET` |
| `show ip bgp` (S1) | `0.0.0.0` et `10.100.0.0/16` par H1 (préférence 100) et H2 (50), plus son propre LAN |
| `show ip route 10.100.0.0` (CORE) | `O E2`, métrique 10, par H1 |
| `show ip route nhrp` (S1, après le trafic) | `H 10.100.3.0/24` par `10.0.0.13` |
| `show crypto session` (S1) | Une session avec S3 (`100.64.13.2`) en plus des hubs |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show dmvpn` (H1, H2) → Trois agences, état `UP`, attribut `D`
> - [ ] `show crypto ikev2 sa` (S1) → SA `READY` avec `100.64.1.2` et `100.64.2.2`, `fvrf INET`
> - [ ] `show ip bgp` (S1) → `0.0.0.0` et `10.100.0.0/16` par H1 (préférence 100) et H2 (50), plus son propre LAN
> - [ ] `show ip route 10.100.0.0` (CORE) → `O E2`, métrique 10, par H1
> - [ ] `show ip route nhrp` (S1, après le trafic) → `H 10.100.3.0/24` par `10.0.0.13`
> - [ ] `show crypto session` (S1) → Une session avec S3 (`100.64.13.2`) en plus des hubs
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Front-door VRF (`vrf forwarding`, `tunnel vrf`) · IKEv2 (porte-clés, profil, `match fvrf`) · IPsec en mode transport · mGRE et NHRP (deux NHS, authentification, `redirect`, `shortcut`) · BGP à voisins dynamiques (`bgp listen range`) · hubs réflecteurs de routes · `default-originate` · agrégat · préférence locale sortante · redistribution de BGP dans OSPF (`bgp redistribute-internal`) · bascule entre hubs.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

L'interface tunnel est dans la table globale, mais l'adresse de destination NBMA (`100.64.1.2`) n'est connue que dans la VRF `INET`. Une commande dit au tunnel où chercher.
</details>

<details>
<summary>Tâche 4</summary>

Par défaut, `redistribute bgp` dans un IGP ne reprend pas les routes apprises en iBGP.
</details>

## Pour aller plus loin

- Donne à S3 un accès Internet local (NAT de la table globale vers la VRF `INET`) tout en gardant le reste par le siège.
- Ajoute une QoS par tunnel sur les hubs (`ip nhrp group` côté agences, `ip nhrp map group` côté hubs).
- Passe au modèle à deux nuages et compare la bascule.

## Questions d'entretien

1. Qu'est-ce qu'une front-door VRF, et que règle-t-elle ?
2. Différences entre les phases 1, 2 et 3 de DMVPN ?
3. Comment fonctionnent la redirection et le raccourci NHRP ?
4. Pourquoi un `match fvrf` dans le profil IKEv2 ?
5. Quel intérêt aux voisins BGP dynamiques sur un hub ?
6. Pourquoi les hubs n'envoient-ils qu'un agrégat en phase 3 ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
