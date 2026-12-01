# Lab 2.19 · IPv6 avancé : délégation de préfixe, options DHCPv6 et tunnel 6in4

| | |
|---|---|
| **Niveau** | ★★★☆☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI v1.2 4.4 (DHCP IPv4 et IPv6) ; ENCOR v1.2 2.2.b (tunnels) |
| **Prérequis** | Lab 1.12 (SLAAC, DHCPv6, relais) |
| **Technologies** | DHCPv6 *prefix delegation* (client et serveur), préfixes généraux, `ipv6 address autoconfig default`, drapeaux M et O des annonces de routeur, `ipv6 nd prefix … no-autoconfig`, DHCPv6 sans état et avec état, import des options de l'opérateur, tunnel manuel IPv6 dans IPv4 (6in4) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : DHCPv6 *prefix delegation* (client et serveur) · préfixes généraux · `ipv6 address autoconfig default` · drapeaux M et O des annonces de routeur · `ipv6 nd prefix … no-autoconfig` · DHCPv6 sans état et avec état · import des options de l'opérateur · tunnel manuel IPv6 dans IPv4 (6in4)
> - **Points du blueprint** : ENARSI v1.2 4.4 (DHCP IPv4 et IPv6) ; ENCOR v1.2 2.2.b (tunnels)
> - **Avant de commencer** : Lab 1.12 (SLAAC, DHCPv6, relais)
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 40 min · P2 ≈ 1 h 20 · P3 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPv6](../../docs/fiches/ipv6.md) · [Linux, Wireshark et virtualisation](../../docs/fiches/outils.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Une agence de NetCorp reçoit un accès Internet **IPv6 natif** d'un opérateur qui ne fournit pas de préfixe fixe : il **délègue** un /56 par DHCPv6, et ce préfixe peut changer. Le routeur de l'agence doit le récupérer, le découper en /64 pour ses LAN et le propager. Une petite agence voisine, raccordée par un réseau qui ne connaît qu'IPv4, doit aussi recevoir IPv6, par un tunnel.

## Objectifs

- Obtenir un préfixe délégué et l'utiliser sans l'écrire en dur.
- Choisir, LAN par LAN, entre SLAAC, DHCPv6 sans état et DHCPv6 avec état, et régler les drapeaux des annonces de routeur.
- Reprendre automatiquement les options DNS de l'opérateur.
- Transporter IPv6 à travers un réseau IPv4 avec un tunnel 6in4.
- Comparer les méthodes de transition.

## Topologie

![Topologie du lab 2.19](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 1 × Routeur opérateur (IOL-XE), 4 × Routeur IOL-XE 17.15, 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.9 Go · Fichier EVE : [`eve/Lab-2-19-IPv6-Avance.zip`](eve/Lab-2-19-IPv6-Avance.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP** | Ethernet0/0 | - | `2001:db8:cafe:1::1/64` | R1 e0/1 |
| **ISP** | Loopback1 | - | `2001:db8:cafe::53/128` | DNS de l'opérateur |
| **ISP** | Loopback2 | - | `2001:db8:cafe::80/128` | Serveur web |
| **R1** | Ethernet0/0 | - | `2001:db8:4000:1::1/64` | PC1 eth0 |
| **R1** | Ethernet0/1 | - | `2001:db8:cafe:1::/64 SLAAC` | ISP e0/0 |
| **R1** | Ethernet0/2 | - | `2001:db8:4000:2::1/64` | CLIENT2 e0/0 |
| **R1** | Ethernet0/3 | `10.1.2.1/24` | - | R2 e0/0 |
| **R1** | Loopback0 | `10.255.0.1/32` | - | Extrémité du tunnel |
| **R1** | Tunnel0 | - | `2001:db8:4000:ff::1/64` | Tunnel 6in4 vers R3 |
| **PC1** | eth0 | - | `2001:db8:4000:1::/64 SLAAC` | R1 e0/0 |
| **CLIENT2** | Ethernet0/0 | - | `2001:db8:4000:2::/64 DHCPv6` | R1 e0/2 |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | - | R1 e0/3 |
| **R2** | Ethernet0/1 | `10.2.3.2/24` | - | R3 e0/1 |
| **R3** | Ethernet0/0 | - | `2001:db8:4000:3::1/64` | PC3 eth0 |
| **R3** | Ethernet0/1 | `10.2.3.3/24` | - | R2 e0/1 |
| **R3** | Loopback0 | `10.255.0.3/32` | - | Extrémité du tunnel |
| **R3** | Tunnel0 | - | `2001:db8:4000:ff::3/64` | Tunnel 6in4 vers R1 |
| **PC3** | eth0 | - | `2001:db8:4000:3::/64 SLAAC` | R3 e0/0 |
<!-- labgen:addressing:end -->

Le tunnel 6in4 (non dessiné) relie R1 et R3 entre leurs Loopback0 IPv4, avec le réseau `2001:db8:4000:ff::/64`. Les préfixes `2001:db8:4000:X::/64` supposent que l'opérateur délègue `2001:db8:4000::/56` : c'est le premier préfixe de son pool, donc celui que R1 recevra.

| LAN | Préfixe (dérivé du /56 délégué) | Méthode |
|---|---|---|
| 1 (R1 e0/0) | `…:1::/64` | SLAAC pour l'adresse, DHCPv6 sans état pour le DNS |
| 2 (R1 e0/2) | `…:2::/64` | DHCPv6 avec état, pas de SLAAC |
| 3 (R3 e0/0, derrière le tunnel) | `…:3::/64` | SLAAC |

## Mise en place

1. Importe `eve/Lab-2-19-IPv6-Avance.zip` et démarre tous les nœuds.
2. L'opérateur est prêt (serveur de délégation). Entre R1, R2 et R3, OSPF tourne en IPv4. R2 ne connaît pas IPv6. CLIENT2 est un routeur IOL configuré en poste client DHCPv6.

## Règles

- Le /56 délégué n'est écrit **nulle part** dans la configuration de R1 (sauf là où IOS l'impose, à justifier).
- R1 obtient son adresse WAN et sa route par défaut par SLAAC.
- Les serveurs DNS donnés aux LAN sont ceux fournis par l'opérateur.

## Tâches

### Partie 1 : la délégation de préfixe

**Tâche 1.** Configure le WAN de R1 : adresse et route par défaut par SLAAC, et demande de délégation de préfixe, stockée sous le nom `NETCORP-PD`. Vérifie avec `show ipv6 dhcp interface Ethernet0/1` et `show ipv6 general-prefix`. Quel préfixe as-tu reçu, pour combien de temps ?

**Tâche 2.** Sur l'opérateur, affiche `show ipv6 dhcp binding` et `show ipv6 route static`. Comment l'opérateur sait-il router le /56 vers R1 ?

### Partie 2 : les LAN

**Tâche 3.** Adresse les LAN 1 et 2 à partir de `NETCORP-PD`, avec l'adresse `::1` dans les sous-réseaux `:1::/64` et `:2::/64`. Vérifie les adresses obtenues.

**Tâche 4.** LAN 1 : les postes s'autoconfigurent (SLAAC), et obtiennent le DNS par DHCPv6 sans état. Quel drapeau faut-il dans les annonces de routeur ? Quel *pool* DHCPv6 ? Vérifie sur PC1 (`ip auto`, `show ipv6`).

**Tâche 5.** LAN 2 : les postes obtiennent leur adresse par DHCPv6 avec état, et **ne doivent pas** s'autoconfigurer. Quels réglages des annonces de routeur ? Pourquoi le *pool* oblige-t-il ici à écrire le préfixe ? Vérifie sur CLIENT2.

**Tâche 6.** *(Papier)* Que se passe-t-il pour les postes si l'opérateur délègue demain un autre /56 ? Qu'est-ce qui se met à jour seul, et qu'est-ce qui reste à corriger ?

### Partie 3 : le tunnel

**Tâche 7.** Monte un tunnel 6in4 entre R1 et R3 (Loopback0 à Loopback0). Adresse le LAN 3 de R3 avec un **préfixe général** déclaré à la main, puis route : le LAN 3 vers le tunnel sur R1, la route par défaut vers le tunnel sur R3.

**Tâche 8.** Depuis PC3, pingue `2001:db8:cafe::80`. Avec une capture sur le lien R2–R3, que voit-on (protocole IP numéro 41) ? Quelle est la MTU IPv6 du tunnel ?

**Tâche 9.** *(Papier)* Compare : double pile, tunnels (6in4, GRE, 6rd), traduction (NAT64, 464XLAT). Quand utiliser chacune ?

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
> - **Tunnels et transition IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - Tunnel 6in4 : `tunnel mode ipv6ip`, adresse IPv6 sur le tunnel, et une route IPv6 vers le tunnel ; la MTU est 1480, vérifie avec un ping de taille 1500 `df-bit`.
>   - NAT64 avec état : le préfixe `64:ff9b::/96` doit être **routé** vers le routeur NAT64 depuis le côté IPv6, et un DNS64 doit synthétiser les AAAA ; sans DNS64, seuls les accès par adresse IPv4 littérale fonctionnent.
> - **Linux, Wireshark et virtualisation** ([fiche](../../docs/fiches/outils.md))
>   - Dans EVE-NG, un nœud redémarré **perd** sa configuration si tu n'as pas fait `write memory` (startup-config) ; et *Export CFG* ne capture que la startup : les deux étapes sont nécessaires.
>   - Un filtre d'affichage Wireshark (`ip.addr==`) n'est pas un filtre de capture (`host`) : le premier masque, le second ne capture pas ; en dépannage de volume, capture tout puis filtre.
>   - `ip addr add` et `ip route add` sous Linux ne survivent pas au redémarrage ; passe par Netplan/NetworkManager/`/etc/network/interfaces` dès que c'est définitif.
>   - Un conteneur Docker en réseau `bridge` est derrière un NAT : il sort mais n'est joignable qu'avec `-p` ; en `host`, il partage la pile réseau de la VM (et ses ports).
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ipv6 general-prefix` (R1) | `NETCORP-PD` : `2001:DB8:4000::/56`, durée de vie restante |
| `show ipv6 interface brief` (R1) | e0/0 `2001:DB8:4000:1::1`, e0/2 `2001:DB8:4000:2::1`, e0/1 adresse SLAAC dans `2001:DB8:CAFE:1::/64` |
| `show ipv6 route static` (ISP) | `2001:DB8:4000::/56` via l'adresse *link-local* de R1 |
| `show ipv6 interface Ethernet0/2` (R1) | `Hosts use DHCP to obtain routable addresses.` |
| `show ipv6 dhcp binding` (R1) | Une adresse de `2001:DB8:4000:2::/64` pour CLIENT2 |
| PC1, CLIENT2, PC3 → `2001:db8:cafe::80` | Ping OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ipv6 general-prefix` (R1) → `NETCORP-PD` : `2001:DB8:4000::/56`, durée de vie restante
> - [ ] `show ipv6 interface brief` (R1) → e0/0 `2001:DB8:4000:1::1`, e0/2 `2001:DB8:4000:2::1`, e0/1 adresse SLAAC dans `2001:DB8:CAFE:1::/64`
> - [ ] `show ipv6 route static` (ISP) → `2001:DB8:4000::/56` via l'adresse *link-local* de R1
> - [ ] `show ipv6 interface Ethernet0/2` (R1) → `Hosts use DHCP to obtain routable addresses.`
> - [ ] `show ipv6 dhcp binding` (R1) → Une adresse de `2001:DB8:4000:2::/64` pour CLIENT2
> - [ ] PC1, CLIENT2, PC3 → `2001:db8:cafe::80` → Ping OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : DHCPv6 *prefix delegation* (client et serveur) · préfixes généraux · `ipv6 address autoconfig default` · drapeaux M et O des annonces de routeur · `ipv6 nd prefix … no-autoconfig` · DHCPv6 sans état et avec état · import des options de l'opérateur · tunnel manuel IPv6 dans IPv4 (6in4).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : une adresse « relative » à un préfixe</summary>

`ipv6 address NETCORP-PD ::1:0:0:0:1/64` : IOS combine le préfixe délégué et la partie donnée. `::1:0:0:0:1` place le `1` dans le 4ᵉ groupe (le sous-réseau) et le `1` final dans l'identifiant d'interface.
</details>

<details>
<summary>Tâche 4 : M et O</summary>

O (*other config*) : « demande les autres paramètres par DHCPv6 ». M (*managed*) : « demande ton adresse par DHCPv6 ». Le bit A de chaque préfixe annoncé dit si le poste peut s'autoconfigurer avec.
</details>

<details>
<summary>Tâche 4 : réutiliser le DNS de l'opérateur</summary>

Dans un *pool* DHCPv6, `import dns-server` et `import domain-name` reprennent les options reçues par le client DHCPv6 du même routeur.
</details>

## Pour aller plus loin

- Fais de R1 un serveur de délégation pour R3 (un /60 pris dans son /56), à travers le tunnel.
- Remplace le tunnel 6in4 par un tunnel GRE, et compare les surcoûts.
- Annonce le DNS directement dans les annonces de routeur (option RDNSS) au lieu de DHCPv6.

## Questions d'entretien

1. Qu'est-ce que la délégation de préfixe DHCPv6 ? Qui l'utilise ?
2. Que signifient les drapeaux M et O ? Le bit A ?
3. Différence entre DHCPv6 sans état et avec état ?
4. Pourquoi DHCPv6 ne fournit-il pas de passerelle par défaut ?
5. Qu'est-ce qu'un préfixe général dans IOS ?
6. Quelles méthodes de transition IPv6 connais-tu ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [R1](configs/solution/R1.cfg) et [R3](configs/solution/R3.cfg).
