# Lab 2.08 · OSPFv3 avec familles d'adresses (IPv4 et IPv6)

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | ENCOR v1.2 3.2.b (OSPFv2/v3) ; ENARSI v1.2 1.10.a (familles d'adresses IPv4 et IPv6) ; CCIE EI 1.4 |
| **Prérequis** | Lab 1.12 (IPv6 et OSPFv3), labs 2.05 et 2.06 |
| **Technologies** | `router ospfv3` en mode familles d'adresses, instances (RFC 5838), adresses *link-local*, migration depuis OSPFv2, LSA OSPFv3 (types *Link* et *Intra-Area-Prefix*), zone *stub* et résumé IPv6, authentification IPsec |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : `router ospfv3` en mode familles d'adresses · instances (RFC 5838) · adresses *link-local* · migration depuis OSPFv2 · LSA OSPFv3 (types *Link* et *Intra-Area-Prefix*) · zone *stub* et résumé IPv6 · authentification IPsec
> - **Points du blueprint** : ENCOR v1.2 3.2.b (OSPFv2/v3) ; ENARSI v1.2 1.10.a (familles d'adresses IPv4 et IPv6) ; CCIE EI 1.4
> - **Avant de commencer** : Lab 1.12 (IPv6 et OSPFv3), labs 2.05 et 2.06
> - **Au programme** : 11 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 40 min · P3 ≈ 25 min · P4 ≈ 40 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [OSPFv3](../../docs/fiches/ospf.md) · [IPv6](../../docs/fiches/ipv6.md) · [IPsec, IKEv2 et VTI](../../docs/fiches/ipsec.md) · [Conception et architecture](../../docs/fiches/conception.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le réseau de NetCorp passe en double pile. Aujourd'hui, IPv4 est routé par OSPFv2, et rien ne route IPv6. Plutôt que de faire tourner deux protocoles en parallèle, l'équipe veut un **seul processus OSPFv3** qui porte les deux familles d'adresses. Difficulté : le lien vers l'usine (R3–R4) est fourni par un opérateur qui ne livre que de l'IPv4.

## Objectifs

- Déployer OSPFv3 en mode familles d'adresses pour IPv6, puis pour IPv4.
- Comprendre pourquoi OSPFv3 a besoin d'IPv6 sur l'interface, même pour router de l'IPv4.
- Migrer d'OSPFv2 vers OSPFv3 sans coupure.
- Lire une base OSPFv3 et la comparer à une base OSPFv2.
- Appliquer zones *stub*, résumé et authentification dans ce nouveau modèle.

## Topologie

![Topologie du lab 2.08](topology.svg)

<!-- labgen:resources:start -->
**4 nœuds** : 4 × Routeur IOL-XE 17.15  
**RAM estimée** : ~2.3 Go · Fichier EVE : [`eve/Lab-2-08-OSPFv3-AF.zip`](eve/Lab-2-08-OSPFv3-AF.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **R1** | Ethernet0/0 | `10.1.2.1/24` | `2001:db8:0:12::1/64` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.1.3.1/24` | `2001:db8:0:13::1/64` | R3 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | `2001:db8:ffff::1/128` | Router ID |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | `2001:db8:0:12::2/64` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.2.3.2/24` | `2001:db8:0:23::2/64` | R3 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | `2001:db8:ffff::2/128` | Router ID |
| **R3** | Ethernet0/0 | `10.1.3.3/24` | `2001:db8:0:13::3/64` | R1 e0/1 |
| **R3** | Ethernet0/1 | `10.2.3.3/24` | `2001:db8:0:23::3/64` | R2 e0/1 |
| **R3** | Ethernet0/2 | `10.3.4.3/24` | - | R4 e0/2 |
| **R3** | Loopback0 | `10.255.0.3/32` | `2001:db8:ffff::3/128` | Router ID |
| **R4** | Ethernet0/2 | `10.3.4.4/24` | - | R3 e0/2 |
| **R4** | Loopback0 | `10.255.0.4/32` | `2001:db8:ffff::4/128` | Router ID |
| **R4** | Loopback1 | `192.168.40.1/24` | `2001:db8:1:40::1/64` | LAN 40 |
| **R4** | Loopback2 | `192.168.41.1/24` | `2001:db8:1:41::1/64` | LAN 41 |
<!-- labgen:addressing:end -->

Adresses *link-local* : `fe80::X` sur toutes les interfaces de RX (déjà configurées là où IPv6 existe).

## Mise en place

1. Importe `eve/Lab-2-08-OSPFv3-AF.zip` et démarre tous les nœuds.
2. IPv4 est routé par OSPFv2 (processus 1, zones 0 et 1). Les adresses IPv6 sont configurées, sauf sur le lien R3–R4. Aucun routage IPv6.

## Règles

- Un seul processus `router ospfv3 1`, identifiant de routeur = Loopback0 IPv4.
- À la fin du lab, OSPFv2 est supprimé partout.
- La zone 1 est *stub* pour les deux familles.
- Le reste du réseau ne doit voir qu'**une** route IPv6 pour les deux LAN de R4.
- Le lien R1–R2 est authentifié (IPsec AH, SPI 256, SHA-1, clé `0123456789ABCDEF0123456789ABCDEF01234567`).

## Tâches

### Partie 1 : IPv6

**Tâche 1.** Configure OSPFv3 pour la famille IPv6 sur les quatre routeurs, avec les liens en *point-to-point*. Deux obstacles t'attendent : l'un sur R4, l'autre sur le lien R3–R4. Identifie-les à partir des messages du routeur, et corrige-les sans adresse IPv6 globale sur le lien R3–R4.

**Tâche 2.** Vérifie les voisins (`show ospfv3 neighbor`) et la table IPv6 de R1. Quelle est l'adresse du prochain saut des routes OSPF ? Pourquoi ?

**Tâche 3.** Pingue `2001:db8:1:40::1` depuis R1 en partant de sa Loopback0. Les paquets traversent un lien sans adresse IPv6 globale : est-ce un problème ?

### Partie 2 : IPv4 dans OSPFv3

**Tâche 4.** Ajoute la famille IPv4 au processus OSPFv3, **sans supprimer OSPFv2**. Pendant la migration, les routes d'OSPFv3 doivent être préférées : comment, sans toucher à OSPFv2 ? Vérifie que les routes IPv4 viennent maintenant d'OSPFv3.

**Tâche 5.** Supprime OSPFv2 sur les quatre routeurs, vérifie que rien n'est coupé, puis rends à OSPFv3 sa distance administrative par défaut.

**Tâche 6.** Sur R1, affiche `show ospfv3 interface Ethernet0/0`. Combien d'instances tournent sur cette interface ? Avec quels numéros d'instance ? Sur quelle adresse sont envoyés les paquets OSPF de la famille IPv4 ?

### Partie 3 : lire la base

**Tâche 7.** Sur R3, affiche la base OSPFv3 de la famille IPv6. Trouve où sont les **préfixes** : dans quel type de LSA ? Que contient encore le LSA *Router* ? Que contient le LSA *Link* ?

**Tâche 8.** *(Papier)* Quel est l'avantage d'avoir séparé la topologie (LSA *Router*) des préfixes (LSA *Intra-Area-Prefix*) ?

### Partie 4 : zones, résumé, authentification

**Tâche 9.** Passe la zone 1 en *stub* pour les deux familles. Relève la table de R4 en IPv4 et en IPv6.

**Tâche 10.** Résume les deux LAN IPv6 de R4 en une seule route sur l'ABR. Vérifie sur R1.

**Tâche 11.** Authentifie le lien R1–R2 avec IPsec. Les deux familles sont-elles protégées ? Vérifie.

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **OSPFv3** ([fiche](../../docs/fiches/ospf.md))
>   - OSPFv3 a besoin d'un Router-ID 32 bits : sans adresse IPv4 sur le routeur, il faut le fixer avec `router-id` ou le processus ne démarre pas.
>   - Les adjacences OSPFv3 utilisent les adresses **lien-local** : deux routeurs peuvent être voisins sans aucun préfixe global commun, et un sous-réseau global différent n'est pas une erreur.
>   - `ipv6 unicast-routing` est désactivé par défaut : sans lui, les SVI/interfaces ont des adresses IPv6 mais rien n'est routé ni annoncé.
>   - En mode familles d'adresses (`router ospfv3`), l'instance IPv4 est indépendante de l'instance IPv6 : `ospfv3 1 ipv4 area 0` **et** `ospfv3 1 ipv6 area 0` sur chaque interface.
> - **OSPF** ([fiche](../../docs/fiches/ospf.md))
>   - Adjacence bloquée en `EXSTART`/`EXCHANGE` : presque toujours un écart de **MTU** (`ip ospf mtu-ignore` masque le problème, aligne les MTU à la place).
>   - Pas de voisin du tout : zone, `hello`/`dead`, type de réseau, authentification, masque sur un réseau non-broadcast ou sous-réseau différent. `debug ip ospf adj` dit lequel.
>   - Les deux côtés d'un lien doivent avoir le **même type de réseau** (broadcast ↔ point-to-point : voisins FULL mais routes absentes à cause des LSA de type 2 incohérents).
>   - `network 10.0.0.0 0.0.0.255 area 0` utilise un masque **inversé** ; et une interface comptée dans deux `network` prend le premier qui correspond (le plus précis).
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
> - **IPsec, IKEv2 et VTI** ([fiche](../../docs/fiches/ipsec.md))
>   - Une crypto map ne monte le tunnel qu'au premier paquet **intéressant** (ACL) : `show crypto isakmp sa` vide avant un ping n'est pas une panne.
>   - Les ACL de crypto map doivent être **miroirs** exacts des deux côtés ; un `any` d'un côté et un sous-réseau de l'autre = phase 2 échoue (`proxy identities not supported`).
>   - Le NAT s'applique avant IPsec : exclure le trafic VPN de l'ACL de NAT (`deny ip LAN-A LAN-B` en tête), sinon les paquets sont traduits et ne correspondent plus à l'ACL de chiffrement.
>   - VTI : le trafic est décidé par le **routage** (route statique ou IGP vers le tunnel), plus par une ACL ; oublier la route = tunnel up, rien ne passe.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ospfv3 neighbor` (R3) | 3 voisins `FULL` pour chaque famille (R1, R2, R4) |
| `show ipv6 route ospf` (R1) | `OI 2001:DB8:1:40::/63` via `FE80::3` ; routes `O` vers les Loopback0 |
| `show ip route ospfv3` (R1) | `O IA 192.168.40.0/24` et `192.168.41.0/24` via `10.1.3.3` |
| `show running-config \| section router ospf 1` | Vide |
| `show ipv6 route ospf` (R4) | `OI ::/0` via `FE80::3` seulement |
| `show ospfv3 interface Ethernet0/0` (R1) | Authentification SHA-1, SPI 256 |
| R1 Lo0 → `2001:db8:1:40::1` et `192.168.40.1` | Ping OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ospfv3 neighbor` (R3) → 3 voisins `FULL` pour chaque famille (R1, R2, R4)
> - [ ] `show ipv6 route ospf` (R1) → `OI 2001:DB8:1:40::/63` via `FE80::3` ; routes `O` vers les Loopback0
> - [ ] `show ip route ospfv3` (R1) → `O IA 192.168.40.0/24` et `192.168.41.0/24` via `10.1.3.3`
> - [ ] section router ospf 1` → Vide
> - [ ] `show ipv6 route ospf` (R4) → `OI ::/0` via `FE80::3` seulement
> - [ ] `show ospfv3 interface Ethernet0/0` (R1) → Authentification SHA-1, SPI 256
> - [ ] R1 Lo0 → `2001:db8:1:40::1` et `192.168.40.1` → Ping OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : `router ospfv3` en mode familles d'adresses · instances (RFC 5838) · adresses *link-local* · migration depuis OSPFv2 · LSA OSPFv3 (types *Link* et *Intra-Area-Prefix*) · zone *stub* et résumé IPv6 · authentification IPsec.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : deux obstacles</summary>

Un routeur qui ne route pas IPv6 ne peut pas faire tourner la famille IPv6. Et OSPFv3 dialogue toujours avec les adresses *link-local* : une interface doit au moins avoir IPv6 activé (`ipv6 enable`).
</details>

<details>
<summary>Tâche 4 : deux protocoles, même distance</summary>

OSPFv2 et OSPFv3 ont tous les deux une distance administrative de 110. La commande `distance` existe dans la famille d'adresses OSPFv3.
</details>

<details>
<summary>Tâche 7 : les nouveaux LSA</summary>

`show ospfv3 ipv6 database`, puis `show ospfv3 ipv6 database prefix` et `show ospfv3 ipv6 database link`.
</details>

## Pour aller plus loin

- Remplace l'authentification IPsec par la remorque d'authentification (RFC 7166) avec une *key chain*, si ton image la propose (`ospfv3 1 authentication key-chain`).
- Fais une NSSA de la zone 1 et redistribue une route statique IPv6 sur R4.
- Compare avec la configuration « classique » d'OSPFv3 (`ipv6 router ospf`), encore très répandue.

## Questions d'entretien

1. Quelles différences entre OSPFv2 et OSPFv3 ?
2. Pourquoi OSPFv3 utilise-t-il les adresses *link-local* ?
3. Comment OSPFv3 transporte-t-il IPv4, et que faut-il sur l'interface ?
4. Que sont les LSA de types 8 et 9 ?
5. Comment migrer d'OSPFv2 vers OSPFv3 sans coupure ?
6. Comment OSPFv3 est-il authentifié ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg), [R2](configs/solution/R2.cfg), [R3](configs/solution/R3.cfg) et [R4](configs/solution/R4.cfg).
