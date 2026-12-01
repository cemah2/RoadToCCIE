# Lab 2.17 · BGP : réflecteurs de routes et MP-BGP IPv6

| | |
|---|---|
| **Niveau** | ★★★★☆ |
| **Durée estimée** | 3 h |
| **Blueprint** | ENARSI v1.2 1.11 (BGP interne, familles d'adresses) ; CCIE EI 1.5 (réflecteurs de routes, MP-BGP) |
| **Prérequis** | Labs 2.13 à 2.16 |
| **Technologies** | Réflecteurs de routes (RR), clients et non-clients, `ORIGINATOR_ID` et `CLUSTER_LIST`, redondance des réflecteurs, *peer-groups*, MP-BGP IPv6, prochain saut IPv6 sur une session IPv4 (adresse IPv4 mappée), OSPFv3 sur des liens en *link-local* seulement |

<!-- labgen:apercu:start -->
> [!NOTE]
> **En un coup d'œil**
> - **Technologies travaillées** : Réflecteurs de routes (RR) · clients et non-clients · `ORIGINATOR_ID` et `CLUSTER_LIST` · redondance des réflecteurs · *peer-groups* · MP-BGP IPv6 · prochain saut IPv6 sur une session IPv4 (adresse IPv4 mappée) · OSPFv3 sur des liens en *link-local* seulement
> - **Points du blueprint** : ENARSI v1.2 1.11 (BGP interne, familles d'adresses) ; CCIE EI 1.5 (réflecteurs de routes, MP-BGP)
> - **Avant de commencer** : Labs 2.13 à 2.16
> - **Au programme** : 9 tâches, 6 tests de validation, 6 questions d'entretien
> - **Rythme conseillé** : P1 ≈ 20 min · P2 ≈ 40 min · P3 ≈ 1 h 00 · P4 ≈ 1 h 00 (au prorata des tâches ; dépasse de moitié, c'est le signal de relire l'énoncé ou d'ouvrir un indice)
> - **Méthode** : prévoir sur papier, faire sans la solution, vérifier chaque tâche, puis [noter](../../docs/modeles/journal-de-lab.md) ce qui a bloqué ([comment apprendre](../../docs/methode.md))
<!-- labgen:apercu:end -->

## Contexte

L'AS 65001 compte maintenant une dizaine de routeurs BGP : le maillage complet (n × (n−1)/2 sessions) devient ingérable. L'équipe a commencé à raccorder les routeurs à un routeur central, RR1… sans rien changer d'autre. Résultat : des routes manquent partout. Tu vas mettre en place deux réflecteurs de routes redondants, puis ajouter IPv6 au bon endroit.

## Objectifs

- Comprendre pourquoi un simple « routeur central » ne suffit pas en iBGP.
- Configurer des réflecteurs de routes et lire les attributs qu'ils ajoutent.
- Rendre les réflecteurs redondants, et comprendre le rôle de l'identifiant de cluster.
- Transporter IPv6 en BGP, et éviter le piège du prochain saut.
- Factoriser la configuration avec des *peer-groups*.

## Topologie

![Topologie du lab 2.17](topology.svg)

<!-- labgen:resources:start -->
**7 nœuds** : 2 × Routeur opérateur (IOL-XE), 5 × Routeur IOL-XE 17.15  
**RAM estimée** : ~4.1 Go · Fichier EVE : [`eve/Lab-2-17-BGP-RR-IPv6.zip`](eve/Lab-2-17-BGP-RR-IPv6.zip)  
**Vue logique** (couche 3, sans les switchs d'accès ni les noms d'interfaces) : [`topology-logique.svg`](topology-logique.svg)
<!-- labgen:resources:end -->

## Plan d'adressage

<!-- labgen:addressing:start -->
| Équipement | Interface | IPv4 | IPv6 | Connecté à / rôle |
|---|---|---|---|---|
| **EXT1** | Ethernet0/0 | `100.64.1.1/30` | `2001:db8:64:1::1/64` | C1 e0/1 |
| **EXT1** | Loopback1 | `100.100.1.1/24` | `2001:db8:a::1/48` | Préfixes de l'AS 65100 |
| **EXT2** | Ethernet0/0 | `100.64.2.1/30` | `2001:db8:64:2::1/64` | C3 e0/1 |
| **EXT2** | Loopback1 | `100.200.1.1/24` | `2001:db8:b::1/48` | Préfixes de l'AS 65200 |
| **C1** | Ethernet0/0 | `10.1.11.11/24` | - | RR1 e0/0 |
| **C1** | Ethernet0/1 | `100.64.1.2/30` | `2001:db8:64:1::2/64` | EXT1 e0/0 |
| **C1** | Ethernet0/2 | `10.2.11.11/24` | - | RR2 e0/2 |
| **C1** | Loopback0 | `10.255.0.11/32` | `2001:db8:ffff::11/128` | iBGP |
| **C2** | Ethernet0/0 | `10.1.12.12/24` | - | RR1 e0/1 |
| **C2** | Ethernet0/1 | `10.2.12.12/24` | - | RR2 e0/1 |
| **C2** | Loopback0 | `10.255.0.12/32` | `2001:db8:ffff::12/128` | iBGP |
| **C2** | Loopback1 | `203.0.113.1/24` | `2001:db8:100::1/48` | Préfixes publics de l'AS 65001 |
| **C3** | Ethernet0/0 | `10.2.13.13/24` | - | RR2 e0/0 |
| **C3** | Ethernet0/1 | `100.64.2.2/30` | `2001:db8:64:2::2/64` | EXT2 e0/0 |
| **C3** | Ethernet0/2 | `10.1.13.13/24` | - | RR1 e0/2 |
| **C3** | Loopback0 | `10.255.0.13/32` | `2001:db8:ffff::13/128` | iBGP |
| **RR1** | Ethernet0/0 | `10.1.11.1/24` | - | C1 e0/0 |
| **RR1** | Ethernet0/1 | `10.1.12.1/24` | - | C2 e0/0 |
| **RR1** | Ethernet0/2 | `10.1.13.1/24` | - | C3 e0/2 |
| **RR1** | Ethernet0/3 | `10.1.2.1/24` | - | RR2 e0/3 |
| **RR1** | Loopback0 | `10.255.0.1/32` | `2001:db8:ffff::1/128` | iBGP |
| **RR2** | Ethernet0/0 | `10.2.13.2/24` | - | C3 e0/0 |
| **RR2** | Ethernet0/1 | `10.2.12.2/24` | - | C2 e0/1 |
| **RR2** | Ethernet0/2 | `10.2.11.2/24` | - | C1 e0/2 |
| **RR2** | Ethernet0/3 | `10.1.2.2/24` | - | RR1 e0/3 |
| **RR2** | Loopback0 | `10.255.0.2/32` | `2001:db8:ffff::2/128` | iBGP |
<!-- labgen:addressing:end -->

Les liens internes n'ont pas d'adresse IPv6 globale : seulement des *link-local* (`ipv6 enable`). OSPFv3 annonce les Loopback0 IPv6.

## Mise en place

1. Importe `eve/Lab-2-17-BGP-RR-IPv6.zip` et démarre tous les nœuds.
2. OSPF et OSPFv3 tournent dans l'AS 65001. Les sessions eBGP (IPv4 et IPv6) de C1 et C3 sont établies. En iBGP, C1, C2 et C3 ont chacun une session IPv4 avec RR1 seulement. RR2 n'a pas de BGP.

## Règles

- Les clients (C1, C2, C3) ne parlent qu'aux réflecteurs, jamais entre eux.
- Les réflecteurs utilisent des *peer-groups* : `CLIENTS` (IPv4) et `CLIENTS6` (IPv6).
- IPv6 est transporté sur des sessions **IPv6** entre loopbacks IPv6.

## Tâches

### Partie 1 : le problème

**Tâche 1.** Sur C3, cherche `100.100.0.0/16` (annoncé par EXT1 à C1) ; sur EXT1, cherche `203.0.113.0/24` (originé par C2). Où les routes s'arrêtent-elles ? Explique avec la règle de l'iBGP.

### Partie 2 : un réflecteur

**Tâche 2.** Fais de RR1 un réflecteur de routes pour C1, C2 et C3. Qu'est-ce qui change sur les clients ? Sur C3, affiche le détail de `100.100.0.0/16` : quels sont les deux nouveaux attributs, et à quoi servent-ils ?

**Tâche 3.** Le prochain saut de `100.100.0.0/16` sur C3 est-il RR1 ou C1 ? Pourquoi est-ce important pour le chemin des paquets ?

### Partie 3 : deux réflecteurs

**Tâche 4.** Ajoute RR2 comme second réflecteur, avec des *peer-groups*. Chaque client a une session avec chaque réflecteur ; RR1 et RR2 ont une session entre eux (non-clients). Combien de chemins C3 voit-il maintenant pour `100.100.0.0/16` ?

**Tâche 5.** Sur RR1, coupe toutes les sessions des clients (`neighbor CLIENTS shutdown`). Le routage est-il affecté ? Rétablis.

**Tâche 6.** *(Papier)* Les deux réflecteurs doivent-ils avoir le même identifiant de cluster ? Donne un avantage et un inconvénient de chaque choix.

### Partie 4 : IPv6

**Tâche 7.** *(Essai)* Sur C1, active la famille IPv6 sur la session **IPv4** existante vers RR1, et fais de même sur RR1 (et vers C3). Sur C3, regarde `2001:db8:a::/48`. Quel est le prochain saut, et pourquoi la route est-elle inutilisable ? Retire ces activations.

**Tâche 8.** Monte les sessions iBGP IPv6 entre les loopbacks IPv6 (clients vers les deux réflecteurs, réflecteurs entre eux), avec réflexion. Vérifie de bout en bout : `ping 2001:db8:a::1 source Loopback1` depuis C2, puis `ping 100.100.1.1 source Loopback1`.

**Tâche 9.** *(Papier)* Un réflecteur ne réannonce que son **meilleur** chemin. Quel problème cela pose-t-il (*path hiding*) ? Quelles solutions existent ?

## Vérifications et résultats attendus

| Commande | Résultat attendu |
|---|---|
| `show bgp ipv4 unicast summary` (C3) | 2 voisins iBGP (RR1, RR2) et EXT2 |
| `show bgp ipv6 unicast summary` (C3) | 2 voisins iBGP IPv6 et EXT2 |
| `show ip bgp 100.100.0.0` (C3) | 2 chemins, prochain saut `10.255.0.11`, `Originator: 10.255.0.11`, `Cluster list` différente pour chacun |
| `show bgp ipv6 unicast 2001:db8:a::/48` (C3) | Prochain saut `2001:DB8:FFFF::11` |
| `show ip bgp 203.0.113.0` (EXT1) | `65001` |
| `ping 2001:db8:a::1 source Loopback1` (C2) | OK |

<!-- labgen:bilan:start -->
## Avant de clore ce lab

> [!IMPORTANT]
> **Tests à faire, dans l'ordre** : coche au fur et à mesure ; un lab n'est terminé que si tout passe.
> - [ ] `show bgp ipv4 unicast summary` (C3) → 2 voisins iBGP (RR1, RR2) et EXT2
> - [ ] `show bgp ipv6 unicast summary` (C3) → 2 voisins iBGP IPv6 et EXT2
> - [ ] `show ip bgp 100.100.0.0` (C3) → 2 chemins, prochain saut `10.255.0.11`, `Originator: 10.255.0.11`, `Cluster list` différente pour chacun
> - [ ] `show bgp ipv6 unicast 2001:db8:a::/48` (C3) → Prochain saut `2001:DB8:FFFF::11`
> - [ ] `show ip bgp 203.0.113.0` (EXT1) → `65001`
> - [ ] `ping 2001:db8:a::1 source Loopback1` (C2) → OK
> - [ ] `write memory` sur tous les équipements (et *Export CFG* dans EVE pour garder l'état)
> - [ ] Les 6 questions d'entretien : répondues **à voix haute** avant d'ouvrir la solution
> - [ ] Configuration comparée à `configs/solution/`, différences comprises
> - [ ] [Journal de lab](../../docs/modeles/journal-de-lab.md) rempli : blocages, commandes découvertes, à revoir
> - [ ] Reprise à l'aveugle planifiée dans trois semaines ([suivi](../../docs/suivi-progression.md))
> - [ ] **Auto-évaluation** notée dans le suivi, pour chaque technologie ci-dessous : **A** je sais le faire sans aide · **B** avec la documentation · **C** pas encore (un C = une reprise à prévoir)
>
> **Récapitulatif** : à la fin de ce lab, tu dois savoir configurer, vérifier et expliquer : Réflecteurs de routes (RR) · clients et non-clients · `ORIGINATOR_ID` et `CLUSTER_LIST` · redondance des réflecteurs · *peer-groups* · MP-BGP IPv6 · prochain saut IPv6 sur une session IPv4 (adresse IPv4 mappée) · OSPFv3 sur des liens en *link-local* seulement.
<!-- labgen:bilan:end -->

## Indices

<details>
<summary>Tâche 2 : les règles de réflexion</summary>

Une route reçue d'un **client** est réfléchie à tous (clients et non-clients). Une route reçue d'un **non-client** n'est réfléchie qu'aux clients. Une route reçue en eBGP est annoncée à tous.
</details>

<details>
<summary>Tâche 7 : une adresse IPv4 déguisée</summary>

Sur une session IPv4, `next-hop-self` en IPv6 met… l'adresse IPv4 du routeur, sous forme d'adresse IPv6 mappée (`::FFFF:a.b.c.d`). Aucune route IPv6 ne mène à cette adresse.
</details>

## Pour aller plus loin

- Active *BGP Add-Path* entre les réflecteurs et les clients pour annoncer deux chemins par préfixe.
- Remplace les réflecteurs par une confédération (deux sous-AS) et compare.
- Sors les réflecteurs du chemin de données : des réflecteurs « hors bande » qui ne transportent aucun trafic.

## Questions d'entretien

1. Pourquoi les réflecteurs de routes existent-ils ? Quelle règle assouplissent-ils ?
2. Quelles sont les règles de réflexion entre clients, non-clients et voisins eBGP ?
3. À quoi servent `ORIGINATOR_ID` et `CLUSTER_LIST` ?
4. Un réflecteur modifie-t-il le prochain saut ? Pourquoi ?
5. Comment transporter IPv6 en BGP ? Quel piège avec une session IPv4 ?
6. Qu'est-ce que le *path hiding* ?

## Solution

[SOLUTION.md](SOLUTION.md) et les configurations de [RR1](configs/solution/RR1.cfg), [RR2](configs/solution/RR2.cfg), [C1](configs/solution/C1.cfg), [C2](configs/solution/C2.cfg) et [C3](configs/solution/C3.cfg).
