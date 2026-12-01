# Lab 4.06 · IPv6 de bout en bout : délégation de préfixe, SLAAC et DHCPv6, sécurité du premier saut, OSPFv3 et tunnel 6in4

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 4.5.c (DHCPv6, SLAAC, délégation de préfixe), 4.2.c (sécurité du premier saut IPv6), 1.4.b (OSPFv3) ; ENARSI 1.10.a, 3.4 ; ENCOR 3.3 |
| **Prérequis** | Labs 1.12, 2.08, 2.19 et 2.30 |
| **Technologies** | DHCPv6-PD et préfixe général, SLAAC, DHCPv6 sans état et avec état, drapeaux M/O/A des annonces de routeur, ACL IPv6 et règles implicites du Neighbor Discovery, OSPFv3 sans adresse IPv4, route par défaut apprise par RA et redistribuée, tunnel IPv6 sur IPv4 (6in4) et MTU, RA Guard et DHCPv6 Guard |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : DHCPv6-PD et préfixe général · SLAAC · DHCPv6 sans état et avec état · drapeaux M/O/A des annonces de routeur · ACL IPv6 et règles implicites du Neighbor Discovery · OSPFv3 sans adresse IPv4 · route par défaut apprise par RA et redistribuée · tunnel IPv6 sur IPv4 (6in4) et MTU · RA Guard et DHCPv6 Guard
> - **Points du blueprint** : CCIE EI v1.1 4.5.c (DHCPv6, SLAAC, délégation de préfixe), 4.2.c (sécurité du premier saut IPv6), 1.4.b (OSPFv3) ; ENARSI 1.10.a, 3.4 ; ENCOR 3.3
> - **Avant de commencer** : Labs 1.12, 2.08, 2.19 et 2.30
> - **Au programme** : 7 tâches, 7 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 10 · P2 ≈ 1 h 45 · P3 ≈ 1 h 10 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [IPv6](../../docs/fiches/ipv6.md) · [OSPFv3](../../docs/fiches/ospf.md) · [Redistribution](../../docs/fiches/redistribution.md) · [ACL](../../docs/fiches/acl.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le siège passe à IPv6. L'opérateur délègue un `/48` par DHCPv6-PD ; l'agence n'a qu'un accès IPv4 et rejoint le siège par un tunnel. L'équipe a tout configuré « d'après la doc » : rien ne marche, et un poste du VLAN 10 se plaint d'une adresse IPv6 étrange.

## Règles

- Pas de route statique IPv6 (les routes par défaut IPv4 de R1 et BR, vers l'opérateur, sont déjà en place).
- **ISP** et **ROGUE** ne sont pas à toi : tu peux les consulter, pas les modifier.
- Le filtrage en entrée de R1 doit rester aussi strict que possible.

## Topologie

![Topologie du lab 4.06](topology.svg)

<!-- labgen:resources:start -->
**9 nœuds** : 1 × Routeur opérateur (IOL-XE), 4 × Routeur IOL-XE 17.15, 2 × PC virtuel (VPCS), 1 × Switch L3 IOL-L2-XE 17.15, 1 × Switch IOL-L2-XE 17.15  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-4-06-IPv6-Bout-En-Bout.zip`](eve/Lab-4-06-IPv6-Bout-En-Bout.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **ISP** | Ethernet0/0 | `198.51.100.1/30` | `2001:db8:f::1/64` | R1 e0/0 |
| **ISP** | Ethernet0/1 | `198.51.100.5/30` | - | BR e0/0 |
| **ISP** | Loopback1 | - | `2001:db8:ffff::1/64` | Internet IPv6 |
| **R1** | Ethernet0/0 | `198.51.100.2/30` | `2001:db8:f::/64 SLAAC` | ISP e0/0 |
| **R1** | Ethernet0/1 | - | `2001:db8:a00:ff::1/64` | SW1 e0/0 |
| **R1** | Loopback0 | - | `2001:db8:a00::1/128` | HQ-PD ::1/128 (préfixe délégué) |
| **R1** | Tunnel0 | - | `2001:db8:a00:fe::1/64` | BR tu0 |
| **BR** | Ethernet0/0 | `198.51.100.6/30` | - | ISP e0/1 |
| **BR** | Ethernet0/1 | - | `2001:db8:a00:30::1/64` | PC2 eth0 |
| **BR** | Loopback0 | - | `2001:db8:a00::3/128` | Router-ID OSPFv3 10.255.0.3 |
| **BR** | Tunnel0 | - | `2001:db8:a00:fe::2/64` | R1 tu0 |
| **PC2** | eth0 | - | `2001:db8:a00:30::/64 SLAAC` | BR e0/1 |
| **SW1** | Ethernet0/0 | - | `2001:db8:a00:ff::2/64` | R1 e0/1 |
| **SW1** | Ethernet0/1 | - | - | SW2 e0/0 |
| **SW1** | Loopback0 | - | `2001:db8:a00::2/128` | Router-ID OSPFv3 10.255.0.2 |
| **SW1** | Vlan10 | - | `2001:db8:a00:10::1/64` | UTILISATEURS : SLAAC et DHCPv6 sans état |
| **SW1** | Vlan20 | - | `2001:db8:a00:20::1/64` | SERVEURS : DHCPv6 avec état |
| **SW2** | Ethernet0/0 | - | - | SW1 e0/1 |
| **SW2** | Ethernet0/1 | - | - | PC1 eth0 |
| **SW2** | Ethernet0/2 | - | - | ROGUE e0/0 |
| **SW2** | Ethernet0/3 | - | - | SRV1 e0/0 |
| **PC1** | eth0 | - | - | SW2 e0/1 |
| **ROGUE** | Ethernet0/0 | - | - | SW2 e0/2 |
| **SRV1** | Ethernet0/0 | - | - | SW2 e0/3 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Préfixe délégué | `2001:db8:a00::/48` (premier préfixe du pool de l'opérateur), nommé `HQ-PD` sur R1 |
| Plan du `/48` | `::/64` loopbacks, `:10::/64` VLAN 10, `:20::/64` VLAN 20, `:30::/64` agence, `:fe::/64` tunnel, `:ff::/64` lien R1–SW1 |
| VLAN 10 UTILISATEURS | SLAAC pour l'adresse, DHCPv6 sans état pour le DNS (`2001:db8:a00:20::53`, `siege.lab`) |
| VLAN 20 SERVEURS | DHCPv6 avec état pour l'adresse, pas de SLAAC |
| OSPFv3 | Processus 1, aire 0, famille IPv6 ; Router-ID `10.255.0.1` (R1), `.2` (SW1), `.3` (BR) |
| Tunnel | R1 `198.51.100.2` ↔ BR `198.51.100.6`, IPv6 dans IPv4 (6in4) |

## Mise en place

Importe `eve/Lab-4-06-IPv6-Bout-En-Bout.zip` et démarre tout. L'état initial est dans [`configs/initial/`](configs/initial/). Sur les VPCS : `show ipv6`, `ping6`, `ip auto` pour relancer la configuration automatique.

## Tâches

### Partie 1 : le lien opérateur

**Tâche 1.** R1 n'obtient ni adresse sur son lien WAN, ni préfixe délégué. Trouve pourquoi, puis réécris `ACL6-WAN-IN` pour que : (a) IPv6 fonctionne sur le lien (adresse, route par défaut, délégation, découverte de la MTU) ; (b) seules les réponses au trafic sortant entrent ; (c) toute source usurpant ton `/48` est rejetée. Faut-il relancer quelque chose une fois l'ACL corrigée ?

**Tâche 2.** Une fois le préfixe obtenu, affiche les adresses de R1 qui en dépendent. Que se passerait-il si l'opérateur te délègue un autre `/48` demain : pour R1, et pour SW1 ?

### Partie 2 : le campus

**Tâche 3.** SW1 n'apparaît pas dans OSPFv3. Trouve la cause dans les journaux et corrige. Fais ensuite annoncer par R1 la route par défaut qu'il a apprise de l'opérateur. D'où vient cette route, et pourquoi n'est-elle pas « statique » au sens des règles ?

**Tâche 4.** Vérifie l'adressage des deux VLAN : PC1 (SLAAC et DNS par DHCPv6) et SRV1 (adresse par DHCPv6). SRV1 a bien une adresse, mais ne joint rien hors de son VLAN. Explique, en t'appuyant sur les drapeaux M, O et A, ce que chaque hôte reçoit et de qui. Corrige.

**Tâche 5.** PC1 a deux adresses globales et deux routeurs par défaut possibles. Trouve l'origine de la seconde. Sur SW2, empêche toute annonce de routeur et toute réponse DHCPv6 venant d'un port d'accès, sans bloquer celles de SW1. Que faut-il faire ensuite sur PC1, et pourquoi le problème ne disparaît-il pas tout seul ?

### Partie 3 : l'agence

**Tâche 6.** Le tunnel est `up/up` des deux côtés, mais OSPFv3 ne monte pas dessus. Trouve pourquoi et corrige en mode 6in4. Quelle est la MTU IPv6 du tunnel, et pourquoi compte-t-elle pour OSPFv3 ? Vérifie que PC2 joint PC1, SRV1 et `2001:db8:ffff::1`.

**Tâche 7.** *(Papier)* Comment numéroter le siège pour qu'un changement de préfixe délégué ne demande aucune intervention sur SW1 ? Compare : délégation en cascade, adresses ULA avec NPTv6 en sortie, préfixe PI. Que faudrait-il pour que des postes **seulement IPv6** joignent des serveurs encore IPv4 ?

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
> - **OSPFv3** ([fiche](../../docs/fiches/ospf.md))
>   - OSPFv3 a besoin d'un Router-ID 32 bits : sans adresse IPv4 sur le routeur, il faut le fixer avec `router-id` ou le processus ne démarre pas.
>   - Les adjacences OSPFv3 utilisent les adresses **lien-local** : deux routeurs peuvent être voisins sans aucun préfixe global commun, et un sous-réseau global différent n'est pas une erreur.
>   - `ipv6 unicast-routing` est désactivé par défaut : sans lui, les SVI/interfaces ont des adresses IPv6 mais rien n'est routé ni annoncé.
>   - En mode familles d'adresses (`router ospfv3`), l'instance IPv4 est indépendante de l'instance IPv6 : `ospfv3 1 ipv4 area 0` **et** `ospfv3 1 ipv6 area 0` sur chaque interface.
> - **Redistribution** ([fiche](../../docs/fiches/redistribution.md))
>   - En redistribuant **dans** EIGRP, sans `default-metric` ou `metric` dans la commande, les routes ne sont pas injectées (métrique infinie) ; OSPF prend 20 par défaut, EIGRP rien.
>   - Redistribution mutuelle en deux points = boucle de routage ou mauvais chemin : marquer (`set tag`) à l'entrée et filtrer (`match tag` + `deny`) au retour, sur les deux routeurs.
>   - Un protocole ne redistribue que les routes **présentes dans la table de routage** par le protocole source : si un préfixe est appris à la fois par EIGRP (distance 90) et OSPF (110), seule l'entrée EIGRP est dans la table, et `redistribute ospf` ne le verra pas ; raisonne toujours en distance administrative.
>   - `redistribute connected` injecte toutes les interfaces, y compris le management et les loopbacks de test : utilise une route map.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ipv6 general-prefix` (R1) | `HQ-PD`, `2001:DB8:A00::/48`, acquis par DHCP PD |
| `show ipv6 route ::/0` (R1) | Route par défaut vers l'adresse *link-local* d'ISP, apprise par RA |
| `show ospfv3 neighbor` (R1) | SW1 sur `Ethernet0/1`, BR sur `Tunnel0`, `FULL` |
| `show ipv6 route ::/0` (SW1, BR) | `OE2`, vers R1 |
| `show ipv6 dhcp binding` (SW1) | Un client (SRV1) avec une adresse de `2001:db8:a00:20::/64` |
| `show ipv6` (PC1) | Une seule adresse globale, dans `2001:db8:a00:10::/64` |
| `ping6 2001:db8:ffff::1` (PC1, PC2) | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ipv6 general-prefix` (R1) → `HQ-PD`, `2001:DB8:A00::/48`, acquis par DHCP PD
> - [ ] `show ipv6 route ::/0` (R1) → Route par défaut vers l'adresse *link-local* d'ISP, apprise par RA
> - [ ] `show ospfv3 neighbor` (R1) → SW1 sur `Ethernet0/1`, BR sur `Tunnel0`, `FULL`
> - [ ] `show ipv6 route ::/0` (SW1, BR) → `OE2`, vers R1
> - [ ] `show ipv6 dhcp binding` (SW1) → Un client (SRV1) avec une adresse de `2001:db8:a00:20::/64`
> - [ ] `show ipv6` (PC1) → Une seule adresse globale, dans `2001:db8:a00:10::/64`
> - [ ] `ping6 2001:db8:ffff::1` (PC1, PC2) → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : DHCPv6-PD et préfixe général · SLAAC · DHCPv6 sans état et avec état · drapeaux M/O/A des annonces de routeur · ACL IPv6 et règles implicites du Neighbor Discovery · OSPFv3 sans adresse IPv4 · route par défaut apprise par RA et redistribuée · tunnel IPv6 sur IPv4 (6in4) et MTU · RA Guard et DHCPv6 Guard.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 1</summary>

Une ACL IPv6 se termine par des autorisations implicites pour le Neighbor Discovery (`nd-na`, `nd-ns`), puis par un refus implicite. Que deviennent ces autorisations si l'ACL se termine par un `deny ipv6 any any` explicite ? Et qu'en est-il des RA et des réponses DHCPv6 ?
</details>

<details>
<summary>Tâche 4</summary>

Une adresse obtenue par DHCPv6 n'est accompagnée d'aucune passerelle : la route par défaut d'un hôte IPv6 vient toujours d'une annonce de routeur.
</details>

## Pour aller plus loin

- Ajoute `ipv6 verify unicast source reachable-via rx` sur les SVI de SW1 et teste avec une adresse usurpée.
- Active le suivi des voisins (*device tracking*) et `ipv6 source-guard` sur SW2.
- Remplace le tunnel 6in4 par un tunnel GRE avec IPsec, et compare la MTU disponible.

## Questions d'entretien

1. Que signifient les drapeaux M, O et A, et quelles combinaisons rencontre-t-on ?
2. Pourquoi DHCPv6 ne fournit-il pas de passerelle par défaut ?
3. Qu'est-ce qu'un préfixe général, et à quoi sert-il avec la délégation de préfixe ?
4. Quels messages ICMPv6 faut-il toujours laisser passer, et pourquoi ?
5. Comment fonctionne RA Guard, et quelles sont ses limites ?
6. Pourquoi OSPFv3 a-t-il besoin d'un Router-ID IPv4 ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
