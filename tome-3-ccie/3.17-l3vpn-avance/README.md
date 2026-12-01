# Lab 3.17 · L3VPN avancé : hub and spoke, extranet et Internet en VRF

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 3.2 (L3VPN : topologies par RT, extranet, accès Internet) ; hors CCIE EI : opérateur (SPCOR) |
| **Prérequis** | Lab 3.16 (même topologie, dans son état final) |
| **Technologies** | Topologie *hub and spoke* par *route targets* (deux VRF sur le PE du hub, sous-interfaces 802.1Q, `allowas-in`), extranet de services partagés (`export map` et RT additionnel, IOS XR et IOS-XE), table Internet dans une VRF, `import map` pour n'importer que la route par défaut, NAT côté client, contraintes des adresses qui se chevauchent |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Topologie *hub and spoke* par *route targets* (deux VRF sur le PE du hub, sous-interfaces 802.1Q, `allowas-in`) · extranet de services partagés (`export map` et RT additionnel, IOS XR et IOS-XE) · table Internet dans une VRF · `import map` pour n'importer que la route par défaut · NAT côté client · contraintes des adresses qui se chevauchent
> - **Points du blueprint** : CCIE EI v1.1 3.2 (L3VPN : topologies par RT, extranet, accès Internet) ; hors CCIE EI : opérateur (SPCOR)
> - **Avant de commencer** : Lab 3.16 (même topologie, dans son état final)
> - **Au programme** : 12 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 2 h 05 · P2 ≈ 1 h 15 · P3 ≈ 1 h 40 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [VRF-Lite et segmentation](../../docs/fiches/vrf.md) · [MPLS et L3VPN](../../docs/fiches/mpls.md) · [VLAN et trunks](../../docs/fiches/vlan-trunks.md) · [NAT / PAT](../../docs/fiches/nat.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Trois demandes arrivent chez TransitNet :

- **NetCorp** installe un pare-feu central à Paris : tout le trafic entre ses sites doit passer par **CE-PAR**, y compris entre Lyon et Bordeaux. NetCorp a déjà reconfiguré CE-PAR avec deux sous-interfaces (VLAN 100 et 200) et deux sessions BGP.
- TransitNet lance un service de **DNS et NTP** partagé (CE-SVC, `172.30.0.0/24`) pour ses clients, à commencer par Bordeaux (NetCorp) et la gestion de Client B.
- **Client B** achète un accès **Internet** pour son site 2. TransitNet transporte sa table Internet dans une VRF `INTERNET`, raccordée à son transitaire (INET). Client B a obtenu `203.0.113.64/28`, et CE-B2 traduit déjà ses postes vers `203.0.113.65`.

## Objectifs

- Construire une topologie de VPN avec les seuls *route targets*.
- Ouvrir un extranet de façon contrôlée, préfixe par préfixe.
- Donner un accès Internet à un client sans mettre Internet dans la table globale ni dans la VRF du client.
- Expliquer pourquoi les adresses qui se chevauchent limitent les extranets.

## Topologie

![Topologie du lab 3.17](topology.svg)

<!-- labgen:resources:start -->
**13 nœuds** : 2 × IOS XRv 9000 24.3, 10 × Routeur IOL-XE 17.15, 1 × PC virtuel (VPCS)  
**RAM estimée** : ~33.2 Go · Fichier EVE : [`eve/Lab-3-17-L3VPN-Avance.zip`](eve/Lab-3-17-L3VPN-Avance.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **PE1** | GigabitEthernet0/0/0/0 | `172.20.0.0/31` | P1 Gi0/0/0/0 |
| **PE1** | GigabitEthernet0/0/0/1 | `172.20.0.2/31` | P2 e0/0 |
| **PE1** | GigabitEthernet0/0/0/2 | - | CE-PAR e0/0 |
| **PE1** | GigabitEthernet0/0/0/2.100 | `172.21.1.1/30` | VRF NETCORP-HUB-IN |
| **PE1** | GigabitEthernet0/0/0/2.200 | `172.21.1.5/30` | VRF NETCORP-HUB-OUT |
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
| **PE2** | Ethernet0/3 | `172.21.99.1/30` | INET e0/0 |
| **PE2** | Loopback0 | `172.20.255.2/32` | Router-ID, NET 49.0001.1720.2025.5002.00 |
| **PE3** | Ethernet0/0 | `172.20.0.11/31` | P2 e0/3 |
| **PE3** | Ethernet0/1 | `172.21.3.1/30` | CE-BDX e0/0 |
| **PE3** | Ethernet0/2 | `172.21.13.1/30` | CE-B2 e0/0 |
| **PE3** | Ethernet0/3 | `172.21.30.1/30` | CE-SVC e0/0 |
| **PE3** | Loopback0 | `172.20.255.3/32` | Router-ID, NET 49.0001.1720.2025.5003.00 |
| **CE-PAR** | Ethernet0/0 | - | PE1 Gi0/0/0/2 |
| **CE-PAR** | Ethernet0/0.100 | `172.21.1.2/30` | Hub, entrée (VLAN 100) |
| **CE-PAR** | Ethernet0/0.200 | `172.21.1.6/30` | Hub, sortie (VLAN 200) |
| **CE-PAR** | Loopback1 | `10.2.10.1/24` | LAN du site (simulé) |
| **CE-LYO** | Ethernet0/0 | `172.21.2.2/30` | PE2 e0/2 |
| **CE-LYO** | Loopback1 | `10.1.10.1/24` | LAN du site (simulé) |
| **CE-BDX** | Ethernet0/0 | `172.21.3.2/30` | PE3 e0/1 |
| **CE-BDX** | Loopback1 | `10.11.20.1/24` | LAN du site (simulé) |
| **CE-B1** | Ethernet0/0 | `172.21.11.2/30` | PE1 Gi0/0/0/3 |
| **CE-B1** | Loopback1 | `10.1.10.1/24` | LAN du site (simulé) |
| **CE-B2** | Ethernet0/0 | `172.21.13.2/30` | PE3 e0/2 |
| **CE-B2** | Ethernet0/1 | `10.2.20.1/24` | PC-B2 eth0 |
| **CE-B2** | Loopback1 | `10.2.10.1/24` | LAN du site (simulé) |
| **CE-B2** | Loopback2 | `192.168.202.1/24` | Gestion de Client B (unique) |
| **CE-SVC** | Ethernet0/0 | `172.21.30.2/30` | PE3 e0/3 |
| **CE-SVC** | Loopback1 | `172.30.0.1/24` | DNS .53, NTP .123 |
| **INET** | Ethernet0/0 | `172.21.99.2/30` | PE2 e0/3 |
| **INET** | Loopback1 | `198.51.100.1/24` | Internet (simulé) |
| **PC-B2** | eth0 | `10.2.20.10/24` | CE-B2 e0/1 |
<!-- labgen:addressing:end -->

| VRF | PE | RD | Export | Import |
|---|---|---|---|---|
| `NETCORP-HUB-IN` | PE1 | `172.20.255.1:101` | - | `64500:101` |
| `NETCORP-HUB-OUT` | PE1 | `172.20.255.1:102` | `64500:102` | - |
| `NETCORP` (spokes) | PE2, PE3 | `<loopback>:100` | `64500:101` | `64500:102` ; PE3 : aussi `64500:900` |
| `CLIENTB` | PE1, PE3 | `<loopback>:200` | `64500:200` | `64500:200` ; PE3 : aussi `64500:900` et la route par défaut de `64500:999` |
| `SERVICES` | PE3 | `172.20.255.3:900` | `64500:900` | `64500:901` |
| `INTERNET` | PE2 | `172.20.255.2:999` | `64500:999` | `64500:999` |

## Mise en place

1. Importe `eve/Lab-3-17-L3VPN-Avance.zip` : TransitNet démarre dans l'état final du lab 3.16. CE-PAR et CE-B2 ont déjà leur nouvelle configuration ; CE-SVC et INET sont configurés.
2. Les liens vers CE-SVC (PE3 e0/3) et INET (PE2 e0/3) sont adressés, pas encore dans leur VRF.

## Tâches

### Partie 1 : NetCorp en hub and spoke

**Tâche 1.** Avant de toucher à quoi que ce soit : `traceroute 10.11.20.1 source 10.1.10.1` depuis CE-LYO. Par où passe le trafic ? Et pourquoi CE-PAR n'a-t-il plus de session BGP avec PE1 ?

**Tâche 2.** Sur PE1, remplace la VRF `NETCORP` par `NETCORP-HUB-IN` (sous-interface 100) et `NETCORP-HUB-OUT` (sous-interface 200), avec leurs RT. Sur PE2 et PE3, passe `NETCORP` en spoke (export `64500:101`, import `64500:102`).

**Tâche 3.** Vérifie les sessions de CE-PAR : il reçoit les réseaux de Lyon et de Bordeaux sur la session 100. Les renvoie-t-il sur la session 200 ? Que fait PE1 de ces routes, et pourquoi ? Corrige.

**Tâche 4.** Refais le `traceroute` de la tâche 1. Lis `show ip route vrf NETCORP 10.11.20.0` sur PE2 : quel est le *next-hop* BGP, et pourquoi ce n'est pas PE3 ?

**Tâche 5.** *(Papier)* Que se passerait-il si le hub utilisait OSPF plutôt qu'eBGP avec TransitNet ? Et si les spokes importaient aussi `64500:101` ?

### Partie 2 : l'extranet des services partagés

**Tâche 6.** Crée la VRF `SERVICES` sur PE3 (route statique vers `172.30.0.0/24` par CE-SVC), qui exporte `64500:900`. Fais importer `64500:900` par `NETCORP` et `CLIENTB` sur PE3. Depuis CE-BDX, `ping 172.30.0.123 source 10.11.20.1` : la réponse revient-elle ? Pourquoi ?

**Tâche 7.** N'ouvre le retour qu'à des préfixes précis : `10.11.20.0/24` (Bordeaux) et `192.168.202.0/24` (gestion de Client B) reçoivent en plus le RT `64500:901`, importé par `SERVICES`. Vérifie avec `show bgp vpnv4 unicast vrf SERVICES` et des *pings* sourcés.

**Tâche 8.** Pourquoi refuser l'extranet à `10.2.10.0/24` de Client B, et à tout `10.1.0.0/16` ? Que deviendrait la table de `SERVICES` ?

### Partie 3 : Internet dans une VRF

**Tâche 9.** Crée la VRF `INTERNET` sur PE2 et la session eBGP avec INET (AS 65300). Que reçoit PE2 ? Où se trouve cette table, et pourquoi pas dans la table globale de TransitNet ?

**Tâche 10.** Donne à Client B, **sur PE3 seulement**, la route par défaut de `INTERNET` et rien d'autre ; exporte vers `INTERNET` le seul préfixe public de Client B. Vérifie sur CE-B2 (`show ip route`) et sur INET (`show ip bgp`).

**Tâche 11.** Depuis PC-B2, `ping 198.51.100.1`, puis `show ip nat translations` sur CE-B2. Depuis CE-B2, `ping 198.51.100.1 source 10.2.10.1` échoue : pourquoi ?

**Tâche 12.** *(Papier)* Avantages d'une table Internet en VRF pour un opérateur ? Que faudrait-il pour que le site 1 de Client B sorte aussi par Internet ?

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
> - **MPLS et L3VPN** ([fiche](../../docs/fiches/mpls.md))
>   - LDP ne distribue des étiquettes que pour les préfixes **dans la table de routage** par l'IGP : une loopback de PE annoncée en /32 par OSPF mais résumée en /24 quelque part casse le LSP de bout en bout (sans message d'erreur, juste des paquets jetés sur le P).
>   - Le prochain saut d'une route VPNv4 doit être joignable **par une route étiquetée** : `next-hop-self` sur les sessions iBGP VPNv4 si le PE utilise un lien eBGP, et MTU ≥ 1508 sur le cœur pour deux étiquettes.
>   - Le `route-distinguisher` rend les préfixes uniques, le `route-target` décide qui importe : deux VRF avec le même RD et des RT différents fonctionnent, l'inverse aussi ; ne confonds pas en dépannage (`show bgp vpnv4 unicast all`).
>   - Sur IOS XR, rien n'est actif avant `commit` ; et une politique de routage (`route-policy`) est obligatoire sur chaque session **eBGP** sinon aucune route n'est échangée (`pass` au minimum).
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
| `show bgp vrf NETCORP-HUB-OUT` (PE1) | Réseaux de CE-PAR, de Lyon et de Bordeaux, appris de `172.21.1.6`, chemin `65001 64500` |
| `traceroute 10.11.20.1 source 10.1.10.1` (CE-LYO) | Passe par CE-PAR (`172.21.1.6`), puis de nouveau par PE1 (`172.21.1.1`) |
| `show ip route vrf SERVICES` (PE3) | `172.30.0.0/24`, `10.11.20.0/24`, `192.168.202.0/24` seulement |
| `ping 172.30.0.123 source 192.168.202.1` (CE-B2) | OK |
| `show ip route` (CE-B2) | Route par défaut apprise de TransitNet, aucun préfixe d'Internet |
| `show ip bgp` (INET) | `203.0.113.64/28` seul côté clients |
| `ping 198.51.100.1` (PC-B2) | OK, traduit en `203.0.113.65` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show bgp vrf NETCORP-HUB-OUT` (PE1) → Réseaux de CE-PAR, de Lyon et de Bordeaux, appris de `172.21.1.6`, chemin `65001 64500`
> - [ ] `traceroute 10.11.20.1 source 10.1.10.1` (CE-LYO) → Passe par CE-PAR (`172.21.1.6`), puis de nouveau par PE1 (`172.21.1.1`)
> - [ ] `show ip route vrf SERVICES` (PE3) → `172.30.0.0/24`, `10.11.20.0/24`, `192.168.202.0/24` seulement
> - [ ] `ping 172.30.0.123 source 192.168.202.1` (CE-B2) → OK
> - [ ] `show ip route` (CE-B2) → Route par défaut apprise de TransitNet, aucun préfixe d'Internet
> - [ ] `show ip bgp` (INET) → `203.0.113.64/28` seul côté clients
> - [ ] `ping 198.51.100.1` (PC-B2) → OK, traduit en `203.0.113.65`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Topologie *hub and spoke* par *route targets* (deux VRF sur le PE du hub, sous-interfaces 802.1Q, `allowas-in`) · extranet de services partagés (`export map` et RT additionnel, IOS XR et IOS-XE) · table Internet dans une VRF · `import map` pour n'importer que la route par défaut · NAT côté client · contraintes des adresses qui se chevauchent.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : la boucle qui n'en est pas une, encore</summary>

Les routes des spokes reviennent de CE-PAR avec le chemin `65001 64500` : PE1 y voit son propre AS. Ici, pas d'`as-override` possible : c'est le PE qui reçoit qui doit accepter.
</details>

<details>
<summary>Tâche 6 : le chemin retour</summary>

Une VRF qui importe les services sait les joindre ; la VRF `SERVICES` sait-elle joindre Bordeaux ?
</details>

## Pour aller plus loin

- Fais passer **Paris** lui aussi par le pare-feu (trafic entre le LAN de Paris et les spokes) : que faut-il changer sur CE-PAR ?
- Ajoute un second hub (Lyon) pour la redondance, avec des préférences BGP.
- Réalise l'extranet sur PE1 (IOS XR) avec `export route-policy` et `import route-policy`.

## Questions d'entretien

1. Comment construire un *hub and spoke* avec des RT ? Pourquoi deux VRF sur le PE du hub ?
2. Pourquoi `allowas-in` sur le PE du hub ?
3. Qu'est-ce qu'un extranet, et quel est son principal piège ?
4. Différence entre `import map` et `export map` ?
5. Quelles façons de donner Internet à un client L3VPN connais-tu ?
6. Pourquoi mettre la table Internet d'un opérateur dans une VRF ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
