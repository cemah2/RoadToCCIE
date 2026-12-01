# Lab 1.05 · Adressage IPv4/IPv6 et routage statique

| | |
|---|---|
| **Niveau** | ★★☆☆☆ |
| **Durée estimée** | 2 h 30 |
| **Blueprint** | CCNA v2.0 : 1.3 (adressage IPv4), 1.4 (adressage IPv6), 3.1 (table de routage), 3.2.a à 3.2.d (routes statiques par défaut, réseau, hôte, flottantes) |
| **Prérequis** | Tome 0 |
| **Technologies** | Calcul de sous-réseaux et VLSM, IPv6 (global, link-local, EUI-64, SLAAC), routes statiques IPv4/IPv6, distance administrative, routes flottantes, routage asymétrique |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Calcul de sous-réseaux et VLSM · IPv6 (global, link-local, EUI-64, SLAAC) · routes statiques IPv4/IPv6 · distance administrative · routes flottantes · routage asymétrique
> - **Points du blueprint** : CCNA v2.0 : 1.3 (adressage IPv4), 1.4 (adressage IPv6), 3.1 (table de routage), 3.2.a à 3.2.d (routes statiques par défaut, réseau, hôte, flottantes)
> - **Avant de commencer** : Tome 0
> - **Au programme** : 17 tâches, 8 tests de validation, 5 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 45 min · P2 ≈ 25 min · P3 ≈ 35 min · P4 ≈ 20 min · P5 ≈ 25 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPv6](../../docs/fiches/ipv6.md) · [Adressage et routage statique](../../docs/fiches/routage-statique.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

NetCorp relie une agence (R1) à son siège, où deux routeurs de cœur (R2, R3) se partagent la connexion à l'opérateur (R4). L'agence a deux liens : un lien principal vers R2 et un lien de secours direct vers R3. Le parc est petit et la direction refuse pour l'instant un protocole de routage. Tu vas donc tout router **en statique**, en IPv4 et en IPv6, et la perte de n'importe quel lien de l'agence doit être absorbée automatiquement.

## Objectifs

- Calculer rapidement réseaux, masques et plages, et découper un bloc en VLSM.
- Adresser des interfaces en IPv6 : adresses globales, link-local manuelles, EUI-64, SLAAC.
- Configurer les quatre types de routes statiques du blueprint : par défaut, réseau, hôte, flottante.
- Lire une table de routage : plus long préfixe, distance administrative, route récursive.
- Constater un routage asymétrique et les limites du statique.

## Topologie

![Topologie du lab 1.05](topology.svg)

<!-- labgen:resources:start -->
**6 nœuds** : 3 × Routeur IOL-XE 17.15, 1 × Routeur opérateur (IOL-XE), 2 × PC virtuel (VPCS)  
**RAM estimée** : ~2.4 Go · Fichier EVE : [`eve/Lab-1-05-Adressage-Statique.zip`](eve/Lab-1-05-Adressage-Statique.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **R1** | Ethernet0/0 | `10.1.2.1/24` | `2001:db8:12::1/64` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.1.3.1/24` | `2001:db8:13::1/64` | R3 e0/0 |
| **R1** | Ethernet0/2 | `192.168.1.254/24` | `2001:db8:100::1/64` | PC1 eth0 |
| **R1** | Loopback0 | `10.255.0.1/32` | `2001:db8:ffff::1/128` | Loopback |
| **R2** | Ethernet0/0 | `10.1.2.2/24` | `2001:db8:12::2/64` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.2.3.2/24` | `2001:db8:23::2/64` | R3 e0/1 |
| **R2** | Loopback0 | `10.255.0.2/32` | `2001:db8:ffff::2/128` | Loopback |
| **R3** | Ethernet0/0 | `10.1.3.3/24` | `2001:db8:13::3/64` | R1 e0/1 |
| **R3** | Ethernet0/1 | `10.2.3.3/24` | `2001:db8:23::3/64` | R2 e0/1 |
| **R3** | Ethernet0/2 | `10.3.4.3/24` | `2001:db8:34::3/64` | R4 e0/2 |
| **R3** | Ethernet0/3 | `192.168.3.254/24` | `2001:db8:300::1/64` | PC2 eth0 |
| **R3** | Loopback0 | `10.255.0.3/32` | `2001:db8:ffff::3/128` | Loopback |
| **R4** | Ethernet0/2 | `10.3.4.4/24` | `2001:db8:34::4/64` | R3 e0/2 |
| **R4** | Loopback0 | `10.255.0.4/32` | `2001:db8:ffff::4/128` | Loopback |
| **R4** | Loopback1 | `198.51.100.1/24` | `2001:db8:cafe::1/64` | Simule Internet |
| **PC1** | eth0 | `192.168.1.10/24` | - | R1 e0/2 |
| **PC2** | eth0 | `192.168.3.10/24` | - | R3 e0/3 |
<!-- labgen:addressing:end -->

**Conventions de ce lab** : sur chaque lien entre routeurs, l'adresse IPv4 hôte et l'identifiant IPv6 sont égaux au numéro du routeur (`.1` / `::1` pour R1). Chaque interface de routeur a **une adresse link-local manuelle** `FE80::<numéro du routeur>`. Les PC obtiennent leur adresse IPv6 par SLAAC.

## Mise en place

1. Importe `eve/Lab-1-05-Adressage-Statique.zip` et démarre tous les nœuds.
2. **R2** et **R4** sont entièrement adressés. R4 est le routeur de l'opérateur : ses routes vers NetCorp sont déjà en place (10.0.0.0/8, 192.168.0.0/16, 2001:db8::/32 via R3), ne le modifie pas.
3. **R1** et **R3** n'ont que leur nom d'hôte. Les PC ont leur adresse IPv4 et sont en autoconfiguration IPv6 (`ip auto`).

## Règles

- Aucun protocole de routage dynamique.
- Pas de route par défaut sur R2 ni sur R3 qui pointerait vers R1.
- Les routes IPv6 vers un voisin direct utilisent **l'interface de sortie et l'adresse link-local** du voisin.

## Tâches

### Partie 1 : calculs (sur papier, sans calculatrice)

**Tâche 1.** Pour l'adresse `10.45.130.77/19`, donne l'adresse du réseau, l'adresse de diffusion, la première et la dernière adresse utilisable, et le nombre d'hôtes.

**Tâche 2.** Découpe `192.168.50.0/24` en VLSM pour : un LAN de 100 hôtes, un LAN de 50 hôtes, un LAN de 20 hôtes et deux liens point à point. Commence par les plus grands besoins et donne chaque préfixe.

**Tâche 3.** Combien de réseaux /24 contient `172.16.32.0/20` ? Quel est le premier ? Le dernier ?

**Tâche 4.** Écris sous forme compressée `2001:0db8:0000:0012:0000:0000:0000:0001`, puis développe `2001:db8::cafe:1`.

**Tâche 5.** Calcule l'identifiant d'interface EUI-64 correspondant à l'adresse MAC `aabb.cc00.0100`.

### Partie 2 : adressage

**Tâche 6.** Adresse complètement R1 et R3 en IPv4 et en IPv6, d'après le plan : interfaces physiques, link-local manuelles et Loopback0. Active le routage IPv6.

**Tâche 7.** Vérifie que PC1 et PC2 ont obtenu une adresse IPv6 globale par SLAAC (`show ipv6`). Retrouve dans cette adresse l'adresse MAC du PC. Quelle passerelle IPv6 le PC a-t-il apprise ?

**Tâche 8.** Vérifie la joignabilité de **chaque voisin direct**, en IPv4 et en IPv6, avant d'écrire la moindre route.

### Partie 3 : routage statique IPv4

**Tâche 9.** Sur **R1** : une route par défaut principale via R2, et une route par défaut **flottante** via R3 (distance administrative 200).

**Tâche 10.** Sur **R2** :
- une route vers le LAN de l'agence (192.168.1.0/24) via R1 ;
- une route vers le LAN du siège (192.168.3.0/24) via R3, de type **entièrement spécifiée** (interface de sortie + adresse du prochain saut) ;
- des routes **d'hôte** vers les Loopback0 de R1 et de R3 ;
- une route par défaut via R3.

**Tâche 11.** Sur **R3** :
- vers le LAN de l'agence : en principal par le lien direct vers R1, en flottant via R2 (distance 200) ;
- des routes d'hôte vers les Loopback0 de R1 et de R2 ;
- une route vers le lien R1–R2 (10.1.2.0/24) via R2 ;
- une route par défaut vers R4.

**Tâche 12.** Depuis PC1, vérifie avec `trace` le chemin vers `198.51.100.1`. Depuis PC2, vérifie le chemin vers PC1. Les chemins aller et retour entre l'agence et Internet sont-ils les mêmes ? Pourquoi ?

### Partie 4 : routage statique IPv6

**Tâche 13.** Reproduis la même logique en IPv6 :
- R1 : `::/0` principal via R2, flottant via R3 ;
- R2 : routes vers 2001:db8:100::/64 (via R1), 2001:db8:300::/64 (via R3), les loopbacks de R1 et R3, et `::/0` via R3 ;
- R3 : vers 2001:db8:100::/64 en principal via R1 et en flottant via R2, routes vers les loopbacks de R1 et R2 et vers 2001:db8:12::/64, et `::/0` vers R4 (adresse globale de R4).

**Tâche 14.** Depuis PC1, pingue `2001:db8:cafe::1` et PC2 (en IPv6).

### Partie 5 : pannes et lecture de la table de routage

**Tâche 15.** Lance un ping continu de PC1 vers `198.51.100.1`. Coupe le lien R1–R2 en désactivant **ses deux extrémités** (R1 e0/0 et R2 e0/0), observe la table de routage de R1 et le trafic, puis rétablis. Fais de même avec le lien R1–R3. Les deux pannes sont-elles absorbées, en IPv4 comme en IPv6 ?

> Dans EVE-NG, un `shutdown` d'un seul côté ne fait pas tomber l'interface d'en face : l'autre routeur garderait sa route active et enverrait le trafic dans le vide. Que nous apprend ce comportement sur les routes statiques ? (Voir la solution.)

**Tâche 16.** Réponds en t'appuyant sur `show ip route` de R2 :
1. Par quelle route un paquet vers `10.255.0.1` est-il acheminé, et pourquoi pas par la route par défaut ?
2. Que signifient les deux nombres entre crochets `[1/0]` d'une route statique ?
3. Si on ajoutait `ip route 192.168.0.0 255.255.0.0 10.2.3.3` sur R2, où iraient les paquets vers 192.168.1.5 ? Et vers 192.168.2.5 ?

**Tâche 17.** Sauvegarde les configurations.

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
> - **Adressage et routage statique** ([fiche](../../docs/fiches/routage-statique.md))
>   - Une route statique vers une interface Ethernet sans prochain saut oblige le routeur à faire un ARP pour chaque destination : préfère `ip route … <next-hop>` ou `… <interface> <next-hop>`.
>   - Une route flottante (`ip route … 10`) ne bascule que si la route principale **disparaît** de la table : un lien qui reste up mais ne transmet plus ne déclenche rien (d'où IP SLA et `track`).
>   - Le routage est bidirectionnel : le ping échoue souvent parce que le **retour** n'a pas de route, pas l'aller. `traceroute` depuis les deux extrémités.
>   - `ip route 0.0.0.0 0.0.0.0` n'est pas annoncé par les IGP sans `default-information originate` (OSPF) ou `redistribute static` / route par défaut en EIGRP.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip route static` (R1) | `S* 0.0.0.0/0 [1/0] via 10.1.2.2` (la flottante n'apparaît pas tant que le principal est là) |
| `show ip route static` (R2) | Les routes vers 192.168.1.0/24, 192.168.3.0/24 (avec `, Ethernet0/1`), 10.255.0.1/32, 10.255.0.3/32 et 0.0.0.0/0 |
| `show ipv6 route static` (R1) | `S ::/0 [1/0] via FE80::2, Ethernet0/0` |
| `show ipv6` (PC1) | Une adresse `2001:db8:100::xxxx:xxff:fexx:xxxx/64` et un routeur `fe80::1` |
| `trace 198.51.100.1` (PC1) | 192.168.1.254 → 10.1.2.2 → 10.2.3.3 → 198.51.100.1 |
| `trace 192.168.1.10` (PC2) | 192.168.3.254 → 10.1.3.1 → 192.168.1.10 (retour direct, chemin asymétrique) |
| Panne R1–R2 | `S* 0.0.0.0/0 [200/0] via 10.1.3.3` sur R1, le ping reprend |
| Panne R1–R3 | Sur R3, la route vers 192.168.1.0/24 passe en `[200/0] via 10.2.3.2` |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip route static` (R1) → `S* 0.0.0.0/0 [1/0] via 10.1.2.2` (la flottante n'apparaît pas tant que le principal est là)
> - [ ] `show ip route static` (R2) → Les routes vers 192.168.1.0/24, 192.168.3.0/24 (avec `, Ethernet0/1`), 10.255.0.1/32, 10.255.0.3/32 et 0.0.0.0/0
> - [ ] `show ipv6 route static` (R1) → `S ::/0 [1/0] via FE80::2, Ethernet0/0`
> - [ ] `show ipv6` (PC1) → Une adresse `2001:db8:100::xxxx:xxff:fexx:xxxx/64` et un routeur `fe80::1`
> - [ ] `trace 198.51.100.1` (PC1) → 192.168.1.254 → 10.1.2.2 → 10.2.3.3 → 198.51.100.1
> - [ ] `trace 192.168.1.10` (PC2) → 192.168.3.254 → 10.1.3.1 → 192.168.1.10 (retour direct, chemin asymétrique)
> - [ ] Panne R1–R2 → `S* 0.0.0.0/0 [200/0] via 10.1.3.3` sur R1, le ping reprend
> - [ ] Panne R1–R3 → Sur R3, la route vers 192.168.1.0/24 passe en `[200/0] via 10.2.3.2`
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 5 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Calcul de sous-réseaux et VLSM · IPv6 (global, link-local, EUI-64, SLAAC) · routes statiques IPv4/IPv6 · distance administrative · routes flottantes · routage asymétrique.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1 : méthode de l'octet intéressant</summary>

Un /19 laisse 3 bits de réseau dans le troisième octet : le pas est de 256 − 224 = 32. Cherche le multiple de 32 inférieur ou égal à 130.
</details>

<details>
<summary>Tâche 6 : adresse link-local manuelle</summary>

`ipv6 address FE80::1 link-local` sur chaque interface. Les adresses link-local n'ont besoin d'être uniques que sur le lien, donc R1 peut avoir `FE80::1` sur toutes ses interfaces.
</details>

<details>
<summary>Tâche 10 : les trois façons d'écrire une route statique</summary>

- Prochain saut seul : `ip route 192.168.1.0 255.255.255.0 10.1.2.1` (route récursive) ;
- Interface seule : `ip route ... Ethernet0/0` (déconseillé sur Ethernet : repose sur le proxy ARP) ;
- Entièrement spécifiée : `ip route ... Ethernet0/1 10.2.3.3`.
</details>

<details>
<summary>Tâche 13 : route IPv6 vers une link-local</summary>

`ipv6 route ::/0 Ethernet0/0 FE80::2` : une adresse link-local n'est significative que sur un lien, donc l'interface de sortie est obligatoire.
</details>

## Pour aller plus loin

- Supprime la route `10.1.2.0/24` de R3, puis pingue `10.1.2.1` depuis R3. Que se passe-t-il entre R3 et R4 ? (Regarde le TTL et pense à la route 10.0.0.0/8 de l'opérateur.)
- Imagine que R2 perde son lien vers R1 **sans que R1 le voie** (un équipement intermédiaire, par exemple). Que devient le trafic ? C'est pour ce genre de panne qu'on utilise le suivi IP SLA (Tome 2) ou un protocole de routage (lab 1.06).
- Remplace les routes vers les Loopback0 par une seule route de résumé. Laquelle ?

## Questions d'entretien

1. Qu'est-ce que la distance administrative ? Citez celles du connecté, du statique et d'OSPF.
2. Comment un routeur choisit-il entre `10.0.0.0/8` et `10.1.0.0/16` pour joindre 10.1.2.3 ?
3. Qu'est-ce qu'une route statique flottante ? Dans quels cas ne bascule-t-elle pas ?
4. Pourquoi une route IPv6 vers une adresse link-local exige-t-elle l'interface de sortie ?
5. SLAAC : comment un hôte obtient-il son préfixe et sa passerelle ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
