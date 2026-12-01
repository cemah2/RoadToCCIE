# Lab 4.22 · Multicast : IGMP snooping et querier, filtres, PIM bidirectionnel, chemins multiples et PIMv6

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 4 h |
| **Blueprint** | CCIE EI v1.1 1.6.a (multicast de couche 2 : IGMPv2/v3, IGMP snooping, querier, filtre, MLD), 1.6.b (RPF), 1.6.c (sparse mode, RP statique, bidir, frontière, PIMv6 anycast RP, chemins multiples), 1.2.b (routage multicast statique) ; ENCOR 3.3.d |
| **Prérequis** | Labs 2.25 (multicast) et 4.05 (multicast avancé) ; lab 2.08 (OSPFv3) pour la partie IPv6 |
| **Technologies** | IGMP snooping et ports mrouter, IGMP querier sur un segment sans routeur, `ip igmp access-group` et `ip igmp limit`, IGMPv3, PIM bidirectionnel (RP, DF, arbres partagés sans arbre source), `ip multicast multipath`, `ip mroute`, MLDv2, PIMv6 avec RP statique, anycast RP IPv6 (RFC 4610) |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : IGMP snooping et ports mrouter · IGMP querier sur un segment sans routeur · `ip igmp access-group` et `ip igmp limit` · IGMPv3 · PIM bidirectionnel (RP, DF, arbres partagés sans arbre source) · `ip multicast multipath` · `ip mroute` · MLDv2 · PIMv6 avec RP statique · anycast RP IPv6 (RFC 4610)
> - **Points du blueprint** : CCIE EI v1.1 1.6.a (multicast de couche 2 : IGMPv2/v3, IGMP snooping, querier, filtre, MLD), 1.6.b (RPF), 1.6.c (sparse mode, RP statique, bidir, frontière, PIMv6 anycast RP, chemins multiples), 1.2.b (routage multicast statique) ; ENCOR 3.3.d
> - **Avant de commencer** : Labs 2.25 (multicast) et 4.05 (multicast avancé) ; lab 2.08 (OSPFv3) pour la partie IPv6
> - **Au programme** : 17 tâches, 10 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 30 min · P2 ≈ 30 min · P3 ≈ 40 min · P4 ≈ 40 min · P5 ≈ 40 min · P6 ≈ 55 min (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Multicast](../../docs/fiches/multicast.md) · [IPv6](../../docs/fiches/ipv6.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Le lab 4.05 a construit les plans de contrôle multicast (BSR, Auto-RP, SSM, MSDP). Ce lab prend le problème par les deux bouts que l'épreuve CCIE aime bien et qu'on oublie : **la couche 2**, où le multicast devient de la diffusion dès qu'un switch ne sait pas qui écoute ; et **les cas particuliers du plan de contrôle** : un segment sans routeur, des groupes « plusieurs vers plusieurs » qui noient le RP, deux chemins RPF de même coût, et IPv6.

Un domaine PIM-SM simple (R1, R2, R3, RP statique sur R1) distribue un flux vidéo (`239.10.1.1`) depuis SRC vers les postes derrière SW1. Trois demandes arrivent :

1. le poste RCV3 reçoit des flux qu'il ne devrait pas, et un collaborateur a « inondé » le réseau en s'abonnant à des centaines de groupes ;
2. un **îlot de couche 2** (SW2, H1, H2, sans aucun routeur) diffuse une vidéo interne : depuis l'activation du snooping, le flux s'arrête au bout de quelques minutes ;
3. une application de **collaboration** (chaque poste émet et reçoit, groupes `239.100.0.0/16`) va remplacer la vidéo : le RP ne tiendra pas le nombre d'arbres source. Et tout cela doit aussi marcher en IPv6.

## Objectifs

- Lire la table IGMP snooping d'un switch, comprendre les ports *mrouter* et le rôle du querier.
- Filtrer et limiter les abonnements IGMP là où ils arrivent.
- Déployer PIM bidirectionnel pour des groupes plusieurs vers plusieurs, et expliquer ce qui disparaît (arbres source, registre, DF).
- Maîtriser le choix du voisin RPF : chemins multiples, route multicast statique.
- Reproduire l'ensemble en IPv6 : MLD, PIMv6, anycast RP sans MSDP.

## Topologie

![Topologie du lab 4.22](topology.svg)

<!-- labgen:resources:start -->
**11 nœuds** : 9 × Routeur IOL-XE 17.15, 2 × Switch IOL-L2-XE 17.15  
**RAM estimée** : ~6.4 Go · Fichier EVE : [`eve/Lab-4-22-Multicast-L2-IPv6.zip`](eve/Lab-4-22-Multicast-L2-IPv6.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **SRC** | Ethernet0/0 | `10.1.10.10/24` | `2001:db8:10::10/64` | R1 e0/2 |
| **R1** | Ethernet0/0 | `10.0.12.1/30` | `2001:db8:12::1/64` | R2 e0/0 |
| **R1** | Ethernet0/1 | `10.0.13.1/30` | `2001:db8:13::1/64` | R3 e0/0 |
| **R1** | Ethernet0/2 | `10.1.10.1/24` | `2001:db8:10::1/64` | SRC e0/0 |
| **R1** | Loopback0 | `10.0.255.1/32` | `2001:db8:ffff::1/128` | Router-ID, RP IPv4 (ASM et bidir) |
| **R1** | Loopback99 | - | `2001:db8:ffff::99/128` | Anycast RP IPv6 |
| **R2** | Ethernet0/0 | `10.0.12.2/30` | `2001:db8:12::2/64` | R1 e0/0 |
| **R2** | Ethernet0/1 | `10.0.23.1/30` | `2001:db8:23::1/64` | R3 e0/1 |
| **R2** | Loopback0 | `10.0.255.2/32` | `2001:db8:ffff::2/128` | Router-ID |
| **R2** | Loopback99 | - | `2001:db8:ffff::99/128` | Anycast RP IPv6 |
| **R3** | Ethernet0/0 | `10.0.13.2/30` | `2001:db8:13::2/64` | R1 e0/1 |
| **R3** | Ethernet0/1 | `10.0.23.2/30` | `2001:db8:23::2/64` | R2 e0/1 |
| **R3** | Ethernet0/2 | `10.3.30.1/24` | `2001:db8:30::1/64` | SW1 e0/0 |
| **R3** | Loopback0 | `10.0.255.3/32` | `2001:db8:ffff::3/128` | Router-ID |
| **SW1** | Ethernet0/0 | - | - | R3 e0/2 |
| **SW1** | Ethernet0/1 | - | - | RCV1 e0/0 |
| **SW1** | Ethernet0/2 | - | - | RCV2 e0/0 |
| **SW1** | Ethernet0/3 | - | - | RCV3 e0/0 |
| **SW1** | Vlan1 | `10.3.30.2/24` | - | Administration |
| **RCV1** | Ethernet0/0 | - | - | SW1 e0/1 |
| **RCV1** | Ethernet0/0 | `10.3.30.11/24` | `2001:db8:30::11/64` | Récepteur |
| **RCV2** | Ethernet0/0 | - | - | SW1 e0/2 |
| **RCV2** | Ethernet0/0 | `10.3.30.12/24` | `2001:db8:30::12/64` | Récepteur |
| **RCV3** | Ethernet0/0 | - | - | SW1 e0/3 |
| **RCV3** | Ethernet0/0 | `10.3.30.13/24` | `2001:db8:30::13/64` | Non autorisé |
| **SW2** | Ethernet0/1 | - | - | H1 e0/0 |
| **SW2** | Ethernet0/2 | - | - | H2 e0/0 |
| **SW2** | Vlan1 | `192.168.20.254/24` | - | Source des requêtes IGMP (querier) |
| **H1** | Ethernet0/0 | - | - | SW2 e0/1 |
| **H1** | Ethernet0/0 | `192.168.20.10/24` | - | Source L2 |
| **H2** | Ethernet0/0 | - | - | SW2 e0/2 |
| **H2** | Ethernet0/0 | `192.168.20.20/24` | - | Récepteur L2 |
<!-- labgen:addressing:end -->

Les hôtes (SRC, RCV1 à RCV3, H1, H2) sont des routeurs IOL utilisés comme postes : ils ont une route par défaut et s'abonnent avec `ip igmp join-group`. Les flux se génèrent avec `ping 239.10.1.1 repeat 1000 timeout 0` (IPv4) et `ping ff08::1 repeat 1000 timeout 0` (IPv6) depuis la source.

## Mise en place

1. Importe [`eve/Lab-4-22-Multicast-L2-IPv6.zip`](eve/Lab-4-22-Multicast-L2-IPv6.zip) et démarre tout.
2. État de départ : OSPF et OSPFv3 convergés, PIM-SM sur tous les liens des routeurs, RP statique `10.0.255.1` pour `239.10.0.0/16`, RCV1 et RCV2 abonnés à `239.10.1.1`, RCV2 aussi à `239.100.1.1`, RCV3 à `239.200.1.1`, H2 à `239.20.1.1`. Les switchs ont leur configuration d'usine plus les ports en accès.
3. Vérifie que `ping 239.10.1.1 repeat 5` depuis SRC obtient des réponses de RCV1 et RCV2.

## Règles

- Pas de route statique unicast, pas de modification des hôtes sauf quand la tâche le demande (version IGMP, abonnement MLD).
- Le RP IPv4 reste `10.0.255.1` ; l'adresse anycast RP IPv6 est `2001:db8:ffff::99`.
- Tout doit survivre à un rechargement.

## Tâches

### Partie 1 : ce que voit le switch

**Tâche 1.** Sur SW1 : `show ip igmp snooping`, `show ip igmp snooping groups`, `show ip igmp snooping mrouter`. Quels ports reçoivent `239.10.1.1` ? Par quel mécanisme le switch a-t-il appris que `e0/0` mène à un routeur ? Que devient le flux `239.10.1.1` si tu désactives le snooping dans le VLAN 1 (`no ip igmp snooping vlan 1`), vu de RCV3 (`show interfaces e0/0 | include packets input` avant et après) ? Remets le snooping.

**Tâche 2.** Sur RCV1, retire l'abonnement (`no ip igmp join-group 239.10.1.1`). Combien de temps le flux continue-t-il d'arriver sur `e0/1` de SW1 ? Configure le switch pour que le départ d'un abonné soit pris en compte immédiatement dans le VLAN 1. Dans quel cas cette option est-elle dangereuse ? Remets l'abonnement.

### Partie 2 : l'îlot sans routeur

**Tâche 3.** Sur H1, lance `ping 239.20.1.1 repeat 100 timeout 0`. H2 répond. Attends cinq minutes (ou force le délai avec `clear ip igmp snooping groups` sur SW2 après avoir patienté), relance : H2 ne répond plus. Explique avec `show ip igmp snooping groups` et `show ip igmp snooping querier` sur SW2.

**Tâche 4.** Configure SW2 pour que le flux fonctionne durablement, sans ajouter de routeur ni désactiver le snooping. L'adresse source des requêtes doit être `192.168.20.254`, et une requête générale doit partir toutes les 60 secondes. Pourquoi faut-il une adresse source, et que se passe-t-il si deux switchs de l'îlot sont querier en même temps ?

### Partie 3 : filtrer et limiter

**Tâche 5.** RCV3 s'abonne à `239.200.1.1`, qui n'est pas un groupe de l'entreprise. Sur R3, n'accepte les rapports IGMP du VLAN des postes que pour `239.10.0.0/16` et `239.100.0.0/16`, en journalisant les refus. Vérifie avec `show ip igmp groups` et `show ip igmp interface e0/2` : le groupe de RCV3 a-t-il disparu ? Qu'est-ce que ce filtre n'empêche **pas** (pense au switch) ?

**Tâche 6.** Limite à 20 le nombre d'états IGMP sur cette interface. Simule l'abus depuis RCV3 avec une boucle d'abonnements (`ip igmp join-group 239.10.1.2` … `239.10.1.30`) : que montre `show ip igmp interface e0/2` quand la limite est atteinte, et lequel des deux mécanismes (filtre, limite) protège contre quoi ?

**Tâche 7.** Passe l'interface `e0/2` de R3 en IGMPv3 et vérifie, avec `debug ip igmp` ou une capture, la différence de format entre un rapport v2 et un rapport v3. Pourquoi IGMPv3 est-il indispensable au SSM, et pas au reste ?

### Partie 4 : PIM bidirectionnel

**Tâche 8.** *(Papier, avant de configurer)* Avec PIM-SM classique, l'application de collaboration crée, pour 50 postes et 10 groupes, combien d'états `(S,G)` au pire sur le RP ? Que change le mode bidirectionnel : quels états restent, qu'est-ce qu'un DF (*designated forwarder*), et pourquoi le trafic remonte-t-il vers le RP sans message *Register* ?

**Tâche 9.** Active PIM bidirectionnel sur R1, R2 et R3, avec `10.0.255.1` comme RP bidir pour `239.100.0.0/16` seulement (le RP ASM existant reste pour `239.10.0.0/16`). Depuis SRC, `ping 239.100.1.1 repeat 5` : RCV2 répond. Vérifie `show ip pim rp mapping`, `show ip mroute 239.100.1.1` (quel drapeau, quels états ?), `show ip pim interface df`. Qui est DF sur `10.0.13.0/30`, et pourquoi ?

**Tâche 10.** Compare, pour `239.10.1.1` (ASM) et `239.100.1.1` (bidir), la sortie de `show ip mroute` sur R1 après un flux depuis SRC. Quelle ligne manque côté bidir ? Que se passe-t-il si tu oublies `ip pim bidir-enable` sur un seul des trois routeurs ?

### Partie 5 : le choix du voisin RPF

**Tâche 11.** R3 a deux chemins de coût égal vers `10.1.10.0/24` (le lien direct vers R1 est à coût 20). Avec `show ip rpf 10.1.10.10` puis `show ip route 10.1.10.10`, quel voisin RPF R3 choisit-il, et selon quelle règle ? Lance un flux et note l'interface d'entrée dans `show ip mroute 239.10.1.1`.

**Tâche 12.** Configure R3 pour répartir les sources entre les deux chemins selon un hachage de `(S,G)`. Vérifie de nouveau `show ip rpf` : a-t-il changé pour cette source ? Pourquoi « pas forcément » ? Quelle est la différence entre les options de hachage `s-g-hash basic` et `s-g-hash next-hop-based` ?

**Tâche 13.** Pour la source `10.1.10.10` uniquement, force le voisin RPF vers R2, sans toucher au routage unicast ni au hachage. Vérifie que `show ip rpf 10.1.10.10` indique une source `mroute` et que le trafic unicast vers `10.1.10.10` passe toujours par le chemin OSPF (`traceroute`). Pourquoi une route multicast statique a-t-elle une distance administrative de 0 par défaut ?

### Partie 6 : IPv6

**Tâche 14.** Active le routage multicast IPv6 sur les trois routeurs. Sans rien configurer d'autre, `show ipv6 pim interface` et `show ipv6 pim neighbor` : qu'est-ce qui s'est activé tout seul, et en quoi est-ce différent d'IPv4 ?

**Tâche 15.** Abonne RCV1 et RCV2 à `ff08::1` (`ipv6 mld join-group`). Sur R3, `show ipv6 mld groups` et `show ipv6 mld interface e0/2` : quelle version de MLD, quel querier ? Fais passer l'interface en MLDv2 et n'accepte que les groupes `ff08::/16` (filtre MLD).

**Tâche 16.** Configure le RP IPv6 **anycast** : l'adresse `2001:db8:ffff::99` portée par une Loopback99 sur R1 **et** R2, annoncée dans OSPFv3, déclarée RP statique pour `ff08::/16` sur les trois routeurs, et un ensemble anycast RP (`ipv6 pim anycast-rp`) qui lie R1 et R2. Depuis SRC, `ping ff08::1 repeat 5` : RCV1 et RCV2 répondent. Que montre `show ipv6 pim anycast-rp` ? Pourquoi n'a-t-on pas besoin de MSDP en IPv6, et que se passe-t-il quand R1 tombe (`shutdown` de Loopback99 sur R1) ?

**Tâche 17.** *(Papier)* L'îlot de couche 2 passe en IPv6. Quel est l'équivalent d'IGMP snooping et du querier ? Quelle adresse source utilise une requête MLD, et pourquoi le switch n'a-t-il pas besoin d'une adresse IPv6 globale pour la générer ?

<!-- labgen:pieges:start -->
## Pièges classiques

> [!WARNING]
> **À lire avant de commencer, à relire quand ça bloque.** Les erreurs ci-dessous reviennent dans neuf dépannages sur dix sur ces technologies.
> - **Multicast** ([fiche](../../docs/fiches/multicast.md))
>   - `ip multicast-routing` **et** `ip pim sparse-mode` sur **toutes** les interfaces du chemin, y compris celle vers la source et celle vers les récepteurs : une interface oubliée = échec RPF silencieux (`show ip mroute count`, compteur RPF failed).
>   - L'échec RPF : le routeur attend le flux par l'interface de sa **meilleure route unicast vers la source** ; en cas de chemin asymétrique, `ip mroute` statique ou MBGP.
>   - Un RP statique doit être configuré sur **tous** les routeurs PIM, y compris le RP lui-même (`ip pim rp-address`) ; Auto-RP a besoin de `autorp listener` (ou dense) pour que les groupes 224.0.1.39/40 se diffusent en sparse.
>   - Sans récepteur enregistré, `show ip mroute` ne montre que `(*,G)` côté RP : un ping vers le groupe depuis la source ne « marche » pas s'il n'y a personne qui a envoyé de *join* ; `ip igmp join-group` sur une interface de test.
>   - IGMP snooping sur un VLAN sans routeur PIM : il faut un **querier** (`ip igmp snooping querier`) sinon les entrées expirent et le flux est coupé après 260 s.
>   - SSM (232/8) ignore le RP : les récepteurs doivent faire des *joins* IGMPv3 (S,G) ; un hôte IGMPv2 ne recevra jamais un flux SSM (sauf `ip igmp ssm-map`).
>   - PIM bidirectionnel : `ip pim bidir-enable` sur tous les routeurs **avant** de déclarer le RP `bidir`, et il n'y a pas de (S,G) : ne cherche pas un arbre de source dans `show ip mroute`.
> - **IPv6** ([fiche](../../docs/fiches/ipv6.md))
>   - `ipv6 unicast-routing` : sans lui, pas de RA envoyés, pas de routage, pas d'OSPFv3. Première chose à vérifier.
>   - SLAAC n'a lieu que si le drapeau **A** du préfixe est à 1 et le préfixe est un /64 : un /120 sur l'interface ne sera jamais autoconfiguré.
>   - Drapeaux M et O (`ipv6 nd managed-config-flag`, `other-config-flag`) : sans O, les hôtes SLAAC n'interrogent pas le DHCPv6 et n'ont pas de DNS.
>   - Une adresse IPv6 statique sur un hôte ou un routeur a besoin d'une route par défaut vers l'adresse **lien-local** du routeur, avec l'interface : `ipv6 route ::/0 e0/0 fe80::1`.
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Vérification | Résultat attendu |
|---|---|
| SW1, `show ip igmp snooping groups` | `239.10.1.1` sur `Et0/1, Et0/2` seulement ; `239.100.1.1` sur `Et0/2` ; mrouter `Et0/0` |
| SW2, `show ip igmp snooping querier` | Querier `192.168.20.254`, version 2 ; H2 répond durablement à H1 |
| R3, `show ip igmp groups` | Aucun groupe `239.200.x.x` ; message de refus dans les journaux |
| R3, `show ip igmp interface e0/2 \| include limit` | Limite 20, compteur d'états en cours |
| R1, `show ip mroute 239.100.1.1` | Entrée `(*, 239.100.1.1)` avec drapeau `B` (bidir), aucune entrée `(S,G)` |
| R3, `show ip pim interface df` | Un DF élu par interface, R1 DF sur `10.0.13.0/30` et `10.0.12.0/30` (métrique 0 vers le RP) |
| R3, `show ip rpf 10.1.10.10` après la tâche 13 | Voisin RPF `10.0.23.1` (R2), `RPF type: multicast (static)` |
| R3, `show ipv6 mld groups` | `ff08::1` sur `Ethernet0/2`, MLDv2 |
| R1 et R2, `show ipv6 pim anycast-rp` | L'ensemble `2001:db8:ffff::99` avec les deux membres |
| SRC, `ping ff08::1 repeat 5` | Réponses de `2001:db8:30::11` et `::12`, y compris après l'arrêt de Loopback99 sur R1 |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] SW1, `show ip igmp snooping groups` → `239.10.1.1` sur `Et0/1, Et0/2` seulement ; `239.100.1.1` sur `Et0/2` ; mrouter `Et0/0`
> - [ ] SW2, `show ip igmp snooping querier` → Querier `192.168.20.254`, version 2 ; H2 répond durablement à H1
> - [ ] R3, `show ip igmp groups` → Aucun groupe `239.200.x.x` ; message de refus dans les journaux
> - [ ] include limit` → Limite 20, compteur d'états en cours
> - [ ] R1, `show ip mroute 239.100.1.1` → Entrée `(*, 239.100.1.1)` avec drapeau `B` (bidir), aucune entrée `(S,G)`
> - [ ] R3, `show ip pim interface df` → Un DF élu par interface, R1 DF sur `10.0.13.0/30` et `10.0.12.0/30` (métrique 0 vers le RP)
> - [ ] R3, `show ip rpf 10.1.10.10` après la tâche 13 → Voisin RPF `10.0.23.1` (R2), `RPF type: multicast (static)`
> - [ ] R3, `show ipv6 mld groups` → `ff08::1` sur `Ethernet0/2`, MLDv2
> - [ ] R1 et R2, `show ipv6 pim anycast-rp` → L'ensemble `2001:db8:ffff::99` avec les deux membres
> - [ ] SRC, `ping ff08::1 repeat 5` → Réponses de `2001:db8:30::11` et `::12`, y compris après l'arrêt de Loopback99 sur R1
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : IGMP snooping et ports mrouter · IGMP querier sur un segment sans routeur · `ip igmp access-group` et `ip igmp limit` · IGMPv3 · PIM bidirectionnel (RP, DF, arbres partagés sans arbre source) · `ip multicast multipath` · `ip mroute` · MLDv2 · PIMv6 avec RP statique · anycast RP IPv6 (RFC 4610).
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 3 : pourquoi ça s'arrête</summary>

Le snooping ne garde une entrée de groupe que tant qu'il voit des rapports IGMP. Les rapports sont envoyés en réponse à des requêtes générales… qu'envoie un routeur. Sans routeur ni querier, plus de requêtes, plus de rapports, plus d'entrées : au bout du délai d'expiration, le switch ne sait plus où envoyer le flux, et le jette (ou l'inonde, selon la plateforme).
</details>

<details>
<summary>Tâche 9 : le DF</summary>

Sur chaque segment, PIM bidir élit un seul routeur chargé de remonter le trafic vers le RP : celui qui a la meilleure métrique unicast vers le RP. Regarde `show ip pim interface df` **sur plusieurs routeurs** : le gagnant est le même vu de partout, sinon il y a une boucle.
</details>

<details>
<summary>Tâche 16 : anycast RP sans MSDP</summary>

En IPv6, les RP d'un ensemble anycast se transmettent directement les messages *Register* (RFC 4610). Chaque RP de l'ensemble doit connaître l'adresse anycast et les adresses **unicast** de tous les membres, lui compris.
</details>

## Pour aller plus loin

- Ajoute `ip igmp snooping tcn flood` et ses variantes sur SW1, puis provoque un changement de topologie : que fait le switch des flux multicast pendant la reconvergence ?
- Active PIM snooping sur SW1 (`ip pim snooping`) et observe la différence avec IGMP snooping quand deux routeurs PIM partagent le VLAN.
- Remplace le RP statique IPv6 par un BSR IPv6 (`ipv6 pim bsr candidate rp`), puis par l'adresse RP embarquée (*embedded RP*, RFC 3956) : laquelle des trois méthodes se passe de toute configuration sur les routeurs intermédiaires ?
- Mesure la convergence multicast : coupe le lien R1–R3 pendant un flux et compare ASM et bidir.

## Questions d'entretien

1. Que fait IGMP snooping, et que se passe-t-il sur un VLAN sans routeur quand on l'active ?
2. À quoi sert le querier IGMP, et qui l'est par défaut ?
3. Comment empêcher un poste de s'abonner à n'importe quel groupe, et comment empêcher qu'il en demande des milliers ?
4. Quand choisir PIM bidirectionnel plutôt que PIM-SM ? Qu'est-ce qu'un DF ?
5. Comment un routeur choisit-il son voisin RPF quand il a deux chemins de même coût ? Comment forcer un chemin pour le multicast seulement ?
6. Quelles différences entre le multicast IPv4 et IPv6 côté plan de contrôle (IGMP/MLD, RP, anycast RP) ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
