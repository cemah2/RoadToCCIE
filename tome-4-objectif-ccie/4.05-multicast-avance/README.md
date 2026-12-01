# Lab 4.05 · Multicast avancé : BSR, Auto-RP, SSM, MSDP et MBGP entre deux domaines

| | |
|---|---|
| **Niveau** | ★★★★★ |
| **Durée estimée** | 5 h |
| **Blueprint** | CCIE EI v1.1 1.6 (multicast), ENCOR 3.3.d |
| **Prérequis** | Lab 2.25 |
| **Technologies** | PIM-SM, BSR (C-BSR, C-RP, priorités et plages de groupes), Auto-RP en mode *sparse* (`autorp listener`, agent de mappage), MSDP entre RP de deux domaines, filtrage des SA, MBGP (famille `ipv4 multicast`) et contrôle RPF, frontières de domaine (`bsr-border`, `ip multicast boundary … filter-autorp`), SSM et IGMPv3 |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : PIM-SM · BSR (C-BSR, C-RP, priorités et plages de groupes) · Auto-RP en mode *sparse* (`autorp listener`, agent de mappage) · MSDP entre RP de deux domaines · filtrage des SA · MBGP (famille `ipv4 multicast`) et contrôle RPF · frontières de domaine (`bsr-border`, `ip multicast boundary … filter-autorp`) · SSM et IGMPv3
> - **Points du blueprint** : CCIE EI v1.1 1.6 (multicast), ENCOR 3.3.d
> - **Avant de commencer** : Lab 2.25
> - **Au programme** : 8 tâches, 8 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 1 h 15 · P2 ≈ 3 h 45 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Fiches de révision** : [Multicast](../../docs/fiches/multicast.md) · [pièges](#pièges-classiques) plus bas
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

Deux entreprises partenaires diffusent des flux multicast : le domaine A (AS 65001) produit des flux, le domaine B (AS 65002) en reçoit une partie. Chaque domaine a choisi sa méthode de découverte du RP : BSR pour A, Auto-RP pour B. Les deux domaines sont reliés par deux liens : l'un ne transporte que de l'unicast, l'autre est prévu pour le multicast. Tu dois faire fonctionner chaque domaine, puis les relier proprement.

## Règles

- Pas de route statique ni de `ip mroute` (sauf les routes par défaut des hôtes, déjà en place).
- Pas de RP statique (`ip pim rp-address`).
- Pas de PIM sur le lien unicast A4–B1 (`Ethernet0/2`).
- Les hôtes (SRCA, RCVA, RCVB) sont des routeurs IOL qui jouent le rôle de PC.

## Topologie

![Topologie du lab 4.05](topology.svg)

<!-- labgen:resources:start -->
**10 nœuds** : 10 × Routeur IOL-XE 17.15  
**RAM estimée** : ~5.9 Go · Fichier EVE : [`eve/Lab-4-05-Multicast-Avance.zip`](eve/Lab-4-05-Multicast-Avance.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | Connecté à / rôle |
|---|---|---|---|
| **SRCA** | Ethernet0/0 | `10.1.10.10/24` | A1 e0/2 |
| **A1** | Ethernet0/0 | `10.1.0.1/30` | A2 e0/0 |
| **A1** | Ethernet0/1 | `10.1.0.5/30` | A3 e0/0 |
| **A1** | Ethernet0/2 | `10.1.10.1/24` | SRCA e0/0 |
| **A1** | Loopback0 | `10.1.255.1/32` | Router-ID |
| **A2** | Ethernet0/0 | `10.1.0.2/30` | A1 e0/0 |
| **A2** | Ethernet0/1 | `10.1.0.9/30` | A4 e0/0 |
| **A2** | Loopback0 | `10.1.255.2/32` | Router-ID, C-RP principal, MSDP |
| **A2** | Loopback2 | `10.1.254.2/32` | C-RP de secours (239.2/16) |
| **A3** | Ethernet0/0 | `10.1.0.6/30` | A1 e0/1 |
| **A3** | Ethernet0/1 | `10.1.0.13/30` | A4 e0/1 |
| **A3** | Ethernet0/2 | `10.1.30.1/24` | RCVA e0/0 |
| **A3** | Loopback0 | `10.1.255.3/32` | Router-ID, C-RP principal |
| **A3** | Loopback2 | `10.1.254.3/32` | C-RP de secours (239.1/16) |
| **RCVA** | Ethernet0/0 | `10.1.30.10/24` | A3 e0/2 |
| **A4** | Ethernet0/0 | `10.1.0.10/30` | A2 e0/1 |
| **A4** | Ethernet0/1 | `10.1.0.14/30` | A3 e0/1 |
| **A4** | Ethernet0/2 | `100.64.0.1/30` | B1 e0/2 |
| **A4** | Ethernet0/3 | `100.64.0.5/30` | B1 e0/3 |
| **A4** | Loopback0 | `10.1.255.4/32` | Router-ID |
| **B1** | Ethernet0/0 | `10.2.0.1/30` | B2 e0/0 |
| **B1** | Ethernet0/1 | `10.2.0.9/30` | B3 e0/1 |
| **B1** | Ethernet0/2 | `100.64.0.2/30` | A4 e0/2 |
| **B1** | Ethernet0/3 | `100.64.0.6/30` | A4 e0/3 |
| **B1** | Loopback0 | `10.2.255.1/32` | Router-ID |
| **B2** | Ethernet0/0 | `10.2.0.2/30` | B1 e0/0 |
| **B2** | Ethernet0/1 | `10.2.0.5/30` | B3 e0/0 |
| **B2** | Loopback0 | `10.2.255.2/32` | Router-ID, RP Auto-RP, MSDP |
| **B3** | Ethernet0/0 | `10.2.0.6/30` | B2 e0/1 |
| **B3** | Ethernet0/1 | `10.2.0.10/30` | B1 e0/1 |
| **B3** | Ethernet0/2 | `10.2.30.1/24` | RCVB e0/0 |
| **B3** | Loopback0 | `10.2.255.3/32` | Router-ID |
| **RCVB** | Ethernet0/0 | `10.2.30.10/24` | B3 e0/2 |
<!-- labgen:addressing:end -->

| Élément | Valeur |
|---|---|
| Domaine A | OSPF aire 0 (`10.1.0.0/16`), PIM-SM, BSR ; A4 annonce une route par défaut |
| Domaine B | OSPF aire 0 (`10.2.0.0/16`), PIM-SM, Auto-RP (B2 RP et agent de mappage pour `239.0.0.0/8`) ; B1 annonce une route par défaut |
| Interconnexion | eBGP A4–B1 sur le lien unicast (`100.64.0.0/30`), agrégats `10.1.0.0/16` et `10.2.0.0/16` ; lien multicast `100.64.0.4/30` (PIM) |
| Flux | `239.1.1.1` : de SRCA vers RCVA et RCVB ; `239.2.2.2` : de SRCA vers RCVA, **jamais** hors du domaine A ; `232.1.1.1` : SSM de SRCA (`10.1.10.10`) vers RCVB |
| RP de secours (domaine A) | `Loopback2` : `10.1.254.2/32` sur A2, `10.1.254.3/32` sur A3 |

Pour tester : `ping 239.1.1.1 repeat 100` depuis SRCA (les récepteurs répondent), `show ip mroute`, `show ip pim rp mapping`.

## Mise en place

Importe `eve/Lab-4-05-Multicast-Avance.zip` et démarre tout. PIM-SM est actif sur les interfaces prévues ; A2 et A3 sont candidats BSR et RP sans réglage ; B2 fait de l'Auto-RP. Voir [`configs/initial/`](configs/initial/).

## Tâches

### Partie 1 : chaque domaine

**Tâche 1.** Domaine A. A2 doit être le RP de `239.1.0.0/16` et A3 celui de `239.2.0.0/16`, chacun servant de secours à l'autre par sa `Loopback2`. A2 est le BSR, A3 son secours. Attention aux priorités : elles ne se comparent pas dans le même sens pour le BSR et pour les RP. Vérifie la table de mappage sur A1. RCVA reçoit-il les deux flux ?

**Tâche 2.** Domaine B. B3 ne connaît aucun RP. Pourquoi, alors que B1 en connaît un ? Corrige sans passer en mode `sparse-dense`.

### Partie 2 : relier les domaines

**Tâche 3.** Établis une session MSDP entre les RP des deux domaines pour `239.1.1.1` (A2 et B2, entre loopbacks). Vérifie le cache SA de B2. RCVB reçoit-il le flux ? Suis l'arbre `(S,G)` de B2 vers la source, routeur par routeur, et trouve l'endroit où il s'arrête.

**Tâche 4.** Sans route statique et sans PIM sur le lien unicast, fais passer le contrôle RPF du domaine B vers la source par le lien multicast. Vérifie avec `show ip rpf 10.1.10.10` sur B1. RCVB reçoit-il maintenant `239.1.1.1` ?

**Tâche 5.** Maintenant que le RPF passe par le lien multicast, compare `show ip pim rp mapping` sur B3 et sur A1 avec ce que tu avais avant la tâche 4. Que s'est-il passé ? Fais de A4 une frontière propre : aucun message BSR ne sort du domaine A, aucun message Auto-RP n'y entre, et `239.2.0.0/16` ne franchit jamais la frontière, dans aucun sens.

**Tâche 6.** Mets en place SSM sur `232.0.0.0/8` dans les deux domaines. RCVB s'abonne à `232.1.1.1` uniquement depuis `10.1.10.10`. Quel est le rôle des RP et de MSDP pour ce flux ?

**Tâche 7.** Coupe A3. A2 devient RP de `239.2.0.0/16` : vérifie qu'aucune SA pour `239.2.0.0/16` ne part vers B2, même dans ce cas. Rallume A3.

**Tâche 8.** *(Papier)* Le domaine A veut deux RP actifs **pour le même groupe** (Anycast RP). Compare Anycast RP avec MSDP et Anycast RP avec PIM (RFC 4610). Quand choisir PIM bidirectionnel ?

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
<!-- labgen:pieges:end -->

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show ip pim bsr-router` (A1) | BSR `10.1.255.2`, priorité 100 |
| `show ip pim rp mapping` (A1) | `239.1.0.0/16` : `10.1.255.2` (priorité 10) et `10.1.254.3` (200) ; `239.2.0.0/16` : `10.1.255.3` (10) et `10.1.254.2` (200) ; aucune entrée Auto-RP |
| `show ip pim rp mapping` (B3) | `239.0.0.0/8` : `10.2.255.2`, Auto-RP ; aucune entrée BSR |
| `show ip msdp sa-cache` (B2) | `(10.1.10.10, 239.1.1.1)`, RP `10.1.255.2` ; rien pour `239.2.0.0/16` |
| `show ip rpf 10.1.10.10` (B1) | Interface `Ethernet0/3`, type `multicast (bgp 65002)` |
| `show ip mroute 232.1.1.1` (B3) | `(10.1.10.10, 232.1.1.1)` seulement, sans `(*,G)` |
| `ping 239.1.1.1 repeat 10` (SRCA) | Réponses de `10.1.30.10` et `10.2.30.10` |
| `ping 239.2.2.2 repeat 10` (SRCA) | Réponses de `10.1.30.10` seulement |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show ip pim bsr-router` (A1) → BSR `10.1.255.2`, priorité 100
> - [ ] `show ip pim rp mapping` (A1) → `239.1.0.0/16` : `10.1.255.2` (priorité 10) et `10.1.254.3` (200) ; `239.2.0.0/16` : `10.1.255.3` (10) et `10.1.254.2` (200) ; aucune entrée Auto-RP
> - [ ] `show ip pim rp mapping` (B3) → `239.0.0.0/8` : `10.2.255.2`, Auto-RP ; aucune entrée BSR
> - [ ] `show ip msdp sa-cache` (B2) → `(10.1.10.10, 239.1.1.1)`, RP `10.1.255.2` ; rien pour `239.2.0.0/16`
> - [ ] `show ip rpf 10.1.10.10` (B1) → Interface `Ethernet0/3`, type `multicast (bgp 65002)`
> - [ ] `show ip mroute 232.1.1.1` (B3) → `(10.1.10.10, 232.1.1.1)` seulement, sans `(*,G)`
> - [ ] `ping 239.1.1.1 repeat 10` (SRCA) → Réponses de `10.1.30.10` et `10.2.30.10`
> - [ ] `ping 239.2.2.2 repeat 10` (SRCA) → Réponses de `10.1.30.10` seulement
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : PIM-SM · BSR (C-BSR, C-RP, priorités et plages de groupes) · Auto-RP en mode *sparse* (`autorp listener`, agent de mappage) · MSDP entre RP de deux domaines · filtrage des SA · MBGP (famille `ipv4 multicast`) et contrôle RPF · frontières de domaine (`bsr-border`, `ip multicast boundary … filter-autorp`) · SSM et IGMPv3.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2</summary>

Les messages Auto-RP sont envoyés à `224.0.1.39` et `224.0.1.40` en mode dense. Un réseau entièrement *sparse* ne les propage pas, sauf instruction contraire.
</details>

<details>
<summary>Tâche 4</summary>

Le contrôle RPF ne consulte pas seulement la table unicast : IOS regarde aussi les routes multicast statiques et les routes BGP de la famille `ipv4 multicast`.
</details>

## Pour aller plus loin

- Transforme A2 et A3 en Anycast RP (même adresse, MSDP entre eux, `ip msdp originator-id`) et mesure la convergence quand l'un tombe.
- Ajoute une source dans le domaine B et fais-la recevoir par RCVA : que faut-il de plus côté A ?
- Remplace MSDP par du SSM pour tous les flux inter-domaines.

## Questions d'entretien

1. Comparer BSR et Auto-RP : transport des messages, sécurité, interopérabilité.
2. Pourquoi faut-il `ip pim autorp listener` dans un réseau en mode *sparse* ?
3. Qu'est-ce que le contrôle RPF, et comment MBGP permet-il de séparer topologies unicast et multicast ?
4. À quoi sert MSDP, et que contient une SA ?
5. Pourquoi SSM n'a-t-il besoin ni de RP ni de MSDP ?
6. Comment délimiter un domaine multicast ?

## Solution

[SOLUTION.md](SOLUTION.md) et [`configs/solution/`](configs/solution/).
