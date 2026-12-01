# Lab 1.12 · IPv6 : EUI-64, SLAAC, DHCPv6 et OSPFv3

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | CCNA v2.0 : 1.4 (adressage IPv6, EUI-64, SLAAC), 1.7 (DHCP), 3.1 (table de routage). OSPFv3 dépasse le CCNA et prépare l'étape NetCorp NC.02. |
| **Prérequis** | Labs 1.05 et 1.06 |
| **Technologies** | `ipv6 unicast-routing`, types d'adresses, EUI-64, groupes multicast et adresse *solicited-node*, NDP et DAD, annonces de routeur (RA) et drapeaux M/O, SLAAC, DHCPv6 sans état et avec état, relais DHCPv6, OSPFv3 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : `ipv6 unicast-routing` · types d'adresses · EUI-64 · groupes multicast et adresse *solicited-node* · NDP et DAD · annonces de routeur (RA) et drapeaux M/O · SLAAC · DHCPv6 sans état et avec état · relais DHCPv6 · OSPFv3
> - **Points du blueprint** : CCNA v2.0 : 1.4 (adressage IPv6, EUI-64, SLAAC), 1.7 (DHCP), 3.1 (table de routage). OSPFv3 dépasse le CCNA et prépare l'étape NetCorp NC.02.
> - **Avant de commencer** : Labs 1.05 et 1.06
> - **Au programme** : 12 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 00 · P2 ≈ 45 min · P3 ≈ 1 h 15 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPv6](../../docs/fiches/ipv6.md) · [OSPFv3](../../docs/fiches/ospf.md) · [Services IP (DHCP, DNS, NTP)](../../docs/fiches/services-ip.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp prépare le passage en double pile. Avant de toucher à la production, l'équipe monte une maquette 100 % IPv6 à trois sites. Ils serviront à comparer les trois façons de donner une adresse à un poste : SLAAC sur le site 1, DHCPv6 avec état sur le site 2, DHCPv6 relayé vers un serveur central sur le site 3. Le routage entre les sites passera par OSPFv3.

## Objectifs

- Activer le routage IPv6 et comprendre ce que cela change sur un routeur.
- Calculer une adresse EUI-64 à partir d'une adresse MAC.
- Identifier toutes les adresses et tous les groupes multicast d'une interface.
- Choisir entre SLAAC, DHCPv6 sans état et DHCPv6 avec état grâce aux drapeaux des RA.
- Configurer un serveur et un relais DHCPv6 sur IOS-XE.
- Déployer OSPFv3 et expliquer pourquoi les prochains sauts sont des adresses link-local.

## Topologie

![Topologie du lab 1.12](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 1 × PC virtuel (VPCS), 5 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-1-12-IPv6.zip`](eve/Lab-1-12-IPv6.zip)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **PC1** | eth0 | - | `2001:db8:100::/64 SLAAC` | R1 e0/0 |
| **R1** | Ethernet0/0 | - | `2001:db8:100::1/64` | PC1 eth0 |
| **R1** | Ethernet0/1 | - | `2001:db8:12::/64 EUI-64` | R2 e0/1 |
| **R1** | Ethernet0/2 | - | `2001:db8:13::1/64` | R3 e0/2 |
| **R1** | Loopback0 | - | `2001:db8:ffff::1/128` | Loopback |
| **R3** | Ethernet0/0 | - | `2001:db8:300::3/64` | CLIENT3 e0/0 |
| **R3** | Ethernet0/1 | - | `2001:db8:23::3/64` | R2 e0/2 |
| **R3** | Ethernet0/2 | - | `2001:db8:13::3/64` | R1 e0/2 |
| **R3** | Loopback0 | - | `2001:db8:ffff::3/128` | Loopback |
| **CLIENT3** | Ethernet0/0 | - | `2001:db8:300::/64 DHCPv6` | R3 e0/0 |
| **R2** | Ethernet0/0 | - | `2001:db8:200::2/64` | CLIENT2 e0/0 |
| **R2** | Ethernet0/1 | - | `2001:db8:12::2/64` | R1 e0/1 |
| **R2** | Ethernet0/2 | - | `2001:db8:23::2/64` | R3 e0/1 |
| **R2** | Loopback0 | - | `2001:db8:ffff::2/128` | Loopback |
| **CLIENT2** | Ethernet0/0 | - | `2001:db8:200::/64 DHCPv6` | R2 e0/0 |
<!-- labgen:addressing:end -->

Toutes les interfaces des routeurs ont une adresse link-local manuelle `FE80::X` (X = numéro du routeur), sauf R1 e0/1 au départ. Serveur DNS annoncé aux postes : `2001:db8:cafe::53` (fictif).

## Mise en place

1. Importe `eve/Lab-1-12-IPv6.zip` et démarre tous les nœuds.
2. Le lab est **100 % IPv6** : aucune adresse IPv4 n'est configurée.
3. Les adresses des routeurs sont en place, sauf l'adresse globale de R1 e0/1. Le routage IPv6 n'est **pas** activé.
4. **CLIENT2** et **CLIENT3** sont des routeurs IOL qui jouent le rôle de postes : ils ne routent pas, ils n'ont qu'une interface.
5. PC1 est configuré en autoconfiguration (`ip auto`). Sur un VPCS, `show ipv6` affiche ses adresses IPv6.

## Règles

- Pas de route statique entre les routeurs : le routage passe par OSPFv3. Les postes CLIENT2 et CLIENT3 ont droit à une route par défaut statique.
- Ne modifie pas les adresses déjà configurées.

## Tâches

### Partie 1 : les adresses

**Tâche 1.** Sur PC1, relance l'autoconfiguration (`ip auto`). PC1 n'obtient aucune adresse globale. Regarde `show ipv6 interface Ethernet0/0` sur R1 : quelle ligne manque, et quelle commande globale la fait apparaître ? Active-la sur les trois routeurs, puis relance `ip auto` sur PC1.

**Tâche 2.** Sur R1 e0/1, configure l'adresse globale du préfixe `2001:db8:12::/64` en **EUI-64**. **Avant** de valider, relève l'adresse MAC de l'interface et calcule l'adresse que tu vas obtenir. Vérifie ton calcul. Remplace ensuite l'adresse link-local automatique de cette interface par `FE80::1`.

**Tâche 3.** Sur R1, affiche `show ipv6 interface Ethernet0/0`. Pour chaque adresse et chaque groupe multicast, indique son type et son rôle. Que signifie l'adresse `FF02::1:FF00:1` ? À quoi sert-elle lors de l'arrivée d'un nouveau poste (DAD) ?

**Tâche 4.** Depuis R1, pingue l'adresse **link-local** de R3 sur le lien `2001:db8:13::/64`. Que doit-on préciser en plus de l'adresse, et pourquoi ?

### Partie 2 : trois façons d'adresser un poste

**Tâche 5. Site 1 : SLAAC et DHCPv6 sans état.** PC1 construit déjà son adresse par SLAAC. Configure en plus R1 pour qu'il annonce aux postes du LAN 1 le serveur DNS `2001:db8:cafe::53` et le domaine `netcorp.lab`, **sans** leur distribuer d'adresse. Quel drapeau des RA faut-il positionner ? Vérifie-le dans `show ipv6 interface Ethernet0/0`.

**Tâche 6. Site 2 : DHCPv6 avec état.** Sur R2, crée le pool `LAN2` (préfixe `2001:db8:200::/64`, même DNS et même domaine) et sers-le sur le LAN 2. Les RA doivent demander aux postes d'utiliser DHCPv6 pour leur adresse, et leur interdire de construire une adresse SLAAC. Sur CLIENT2, demande une adresse par DHCPv6 et ajoute une route par défaut. Vérifie le bail sur R2. Quel est le préfixe de l'adresse obtenue par CLIENT2, et pourquoi ?

**Tâche 7. Site 3 : DHCPv6 relayé.** R3 ne doit pas héberger de serveur. Il relaie les demandes du LAN 3 vers R2 (`2001:db8:23::2`), qui leur attribue une adresse du pool `LAN3` (préfixe `2001:db8:300::/64`). Configure R3 et R2, puis CLIENT3 sur le modèle de CLIENT2. Sur quelle interface de R2 faut-il activer le pool, et pourquoi ?

### Partie 3 : OSPFv3

**Tâche 8.** Active OSPFv3 (processus 1, zone 0) sur toutes les interfaces de R1, R2 et R3, loopbacks comprises. Les LAN sont passifs. Lis attentivement le premier message d'erreur et corrige.

**Tâche 9.** Vérifie les voisinages et la table de routage OSPFv3. Quelles adresses apparaissent comme prochains sauts ? Pourquoi ?

**Tâche 10.** Teste de bout en bout : depuis PC1, pingue les adresses de CLIENT2 et de CLIENT3, puis la Loopback0 de R3. Depuis CLIENT2, fais un `traceroute` vers CLIENT3.

**Tâche 11.** La liaison R1–R3 doit devenir un lien de secours : le trafic du site 1 vers le site 3 passe normalement par R2. Modifie le coût OSPFv3 nécessaire et vérifie avec un `traceroute` depuis PC1 vers l'adresse de CLIENT3.

**Tâche 12.** Sauvegarde les configurations.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
>   - ICMPv6 ne se filtre pas comme ICMPv4 : bloquer NS/NA/RA (types 133 à 136) casse la résolution de voisins ; une ACL IPv6 contient implicitement `permit icmp nd-na/nd-ns` **seulement** si on n'ajoute pas de `deny ipv6 any any` explicite.
>   - Les ACL IPv6 n'ont pas de masque inversé : `2001:db8::/32`, et `host` devient `/128`.
>   - La délégation de préfixe (PD) attribue un préfixe au routeur client, qui doit encore le **découper** sur ses LAN (`ipv6 address PREFIXE ::1:0:0:0:1/64`).
> - **OSPFv3** ([fiche](../../docs/fiches/ospf.md))
>   - OSPFv3 a besoin d'un Router-ID 32 bits : sans adresse IPv4 sur le routeur, il faut le fixer avec `router-id` ou le processus ne démarre pas.
>   - Les adjacences OSPFv3 utilisent les adresses **lien-local** : deux routeurs peuvent être voisins sans aucun préfixe global commun, et un sous-réseau global différent n'est pas une erreur.
>   - `ipv6 unicast-routing` est désactivé par défaut : sans lui, les SVI/interfaces ont des adresses IPv6 mais rien n'est routé ni annoncé.
>   - En mode familles d'adresses (`router ospfv3`), l'instance IPv4 est indépendante de l'instance IPv6 : `ospfv3 1 ipv4 area 0` **et** `ospfv3 1 ipv6 area 0` sur chaque interface.
> - **Services IP (DHCP, DNS, NTP)** ([fiche](../../docs/fiches/services-ip.md))
>   - Sans `ip helper-address` sur l'interface **côté clients**, le broadcast DHCP ne traverse pas le routeur ; et le serveur doit avoir une route de retour vers le sous-réseau des clients (l'adresse source du relais est l'interface du routeur).
>   - `ip helper-address` relaie aussi TFTP, DNS, NetBIOS, TACACS, etc. (8 ports UDP) : `no ip forward-protocol udp …` pour limiter.
>   - Le pool DHCP du routeur est choisi par le **sous-réseau de l'interface réceptrice** (ou du relais) : un pool dont le `network` ne correspond à aucune interface ne sert jamais.
>   - NTP met plusieurs minutes à se synchroniser (`show ntp associations` : `*` devant le pair) ; `ntp master` sans source externe est une horloge locale, utile en lab, à stratum 8 par défaut.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ipv6 interface Ethernet0/0` (R1) | `Hosts use stateless autoconfig for addresses.` et `Hosts use DHCP to obtain other configuration.` ; groupe `FF02::2` présent |
| `show ipv6 interface Ethernet0/0` (R2) | `Hosts use DHCP to obtain routable addresses.` |
| `show ipv6` (PC1) | Une adresse `2001:db8:100::…` dérivée de la MAC de PC1, routeur par défaut `FE80::1` |
| `show ipv6 dhcp binding` (R2) | Deux clients : un dans `2001:db8:200::/64`, un dans `2001:db8:300::/64` |
| `show ipv6 interface brief` (CLIENT2) | Une adresse globale en `/128` obtenue par DHCPv6 |
| `show ipv6 ospf neighbor` (R2) | Deux voisins en `FULL`, identifiés par `10.255.0.1` et `10.255.0.3` |
| `show ipv6 route ospf` (R1) | Préfixes des LAN 2 et 3 et des loopbacks, prochains sauts en `FE80::` |
| Tâche 11 : `trace` depuis PC1 vers CLIENT3 | Passage par R2 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ipv6 interface Ethernet0/0` (R1) → `Hosts use stateless autoconfig for addresses.` et `Hosts use DHCP to obtain other configuration.` ; groupe `FF02::2` présent
> - [ ] `show ipv6 interface Ethernet0/0` (R2) → `Hosts use DHCP to obtain routable addresses.`
> - [ ] `show ipv6` (PC1) → Une adresse `2001:db8:100::…` dérivée de la MAC de PC1, routeur par défaut `FE80::1`
> - [ ] `show ipv6 dhcp binding` (R2) → Deux clients : un dans `2001:db8:200::/64`, un dans `2001:db8:300::/64`
> - [ ] `show ipv6 interface brief` (CLIENT2) → Une adresse globale en `/128` obtenue par DHCPv6
> - [ ] `show ipv6 ospf neighbor` (R2) → Deux voisins en `FULL`, identifiés par `10.255.0.1` et `10.255.0.3`
> - [ ] `show ipv6 route ospf` (R1) → Préfixes des LAN 2 et 3 et des loopbacks, prochains sauts en `FE80::`
> - [ ] Tâche 11 : `trace` depuis PC1 vers CLIENT3 → Passage par R2
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : `ipv6 unicast-routing` · types d'adresses · EUI-64 · groupes multicast et adresse *solicited-node* · NDP et DAD · annonces de routeur (RA) et drapeaux M/O · SLAAC · DHCPv6 sans état et avec état · relais DHCPv6 · OSPFv3.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : routeur ou hôte ?</summary>

Sans `ipv6 unicast-routing`, un routeur IOS se comporte comme un **hôte** IPv6 : il a des adresses, mais il ne route pas et n'envoie pas d'annonces de routeur (RA). Or SLAAC repose sur ces annonces.
</details>

<details>
<summary>Tâche 2 : la recette EUI-64</summary>

1. Coupe l'adresse MAC en deux : `aabb.cc` | `00.0110`.
2. Insère `FFFE` au milieu : `aabb.ccff.fe00.0110`.
3. Inverse le 7ᵉ bit du premier octet (bit U/L) : `aa` = `1010 1010` devient `1010 1000` = `a8`.
4. Résultat : identifiant d'interface `A8BB:CCFF:FE00:0110`.
</details>

<details>
<summary>Tâches 5 à 7 : les drapeaux des annonces de routeur</summary>

- **A** (dans l'option *prefix*) : le poste peut construire son adresse par SLAAC. Positionné par défaut, retiré avec l'option `no-autoconfig` d'`ipv6 nd prefix`.
- **O** (*other config*) : le poste demande à DHCPv6 « les autres informations » (DNS, domaine) : `ipv6 nd other-config-flag`.
- **M** (*managed*) : le poste demande son adresse à DHCPv6 : `ipv6 nd managed-config-flag`.

DHCPv6 ne fournit **jamais** de passerelle : elle vient toujours des RA. Un routeur IOS qui joue le rôle d'un poste a besoin d'une route par défaut statique.
</details>

<details>
<summary>Tâche 7 : où arrive une requête relayée ?</summary>

Le relais encapsule la requête du poste dans un message *Relay-Forward* envoyé en unicast au serveur. Le serveur IOS choisit le pool à partir de l'interface sur laquelle ce message arrive.
</details>

<details>
<summary>Tâche 8 : un identifiant… IPv4</summary>

OSPFv3 utilise un *router-id* de 32 bits, écrit comme une adresse IPv4. Sans aucune adresse IPv4 sur le routeur, il ne peut pas le choisir tout seul.
</details>

## Pour aller plus loin

- Configure OSPFv3 avec la syntaxe des familles d'adresses (`router ospfv3 1`, `address-family ipv6 unicast`) : c'est le sujet du lab 2.08.
- Ajoute une adresse *unique local* (`fd00::/8`) sur un LAN : dans quels cas l'utiliserait-on ?
- Capture une séquence SLAAC complète sur le LAN 1 (lab 0.03) : RS, RA, puis NS de détection de doublon.
- Remplace la route statique de CLIENT2 par l'apprentissage automatique de la passerelle depuis les RA (`ipv6 nd autoconfig default-route`, selon la version d'IOS).

## Questions d'entretien

1. Quelles sont les différences entre une adresse globale, une link-local et une *unique local* ?
2. Comment un poste obtient-il sa passerelle par défaut en IPv6 ?
3. Que signifient les drapeaux M et O d'une annonce de routeur ?
4. Pourquoi n'y a-t-il plus de diffusion (*broadcast*) en IPv6, et qu'est-ce qui remplace ARP ?
5. Pourquoi OSPFv3 utilise-t-il les adresses link-local comme prochains sauts ?
6. Quelle est la différence entre DHCPv6 avec état et sans état ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg), [CLIENT2](configs/solution/CLIENT2.cfg) et [CLIENT3](configs/solution/CLIENT3.cfg).
